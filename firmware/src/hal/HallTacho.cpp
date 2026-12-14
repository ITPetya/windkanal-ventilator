// SPDX-License-Identifier: MIT
// Hall sensor speed measurement.
#include "HallTacho.h"

#include <Arduino.h>
#include <esp_timer.h>

#include <algorithm>

#include "Pins.h"

namespace wk {
namespace {

// Es gibt genau einen Hall-Sensor; ein Dateisingleton haelt den ISR
// kurz und vermeidet eine Indirektion im Interrupt.
portMUX_TYPE g_mux = portMUX_INITIALIZER_UNLOCKED;
volatile int64_t g_last_us = 0;
volatile uint32_t g_periods_us[HallTacho::kMaxAverage] = {0};
volatile uint8_t g_write_idx = 0;
volatile uint32_t g_count = 0;
volatile uint32_t g_glitches = 0;
volatile uint32_t g_min_interval_us = 2000;

void IRAM_ATTR hallIsr() {
  const int64_t now = esp_timer_get_time();
  portENTER_CRITICAL_ISR(&g_mux);
  const int64_t last = g_last_us;
  const int64_t delta = now - last;
  if (last != 0 && delta < static_cast<int64_t>(g_min_interval_us)) {
    // Prellen oder Stoerimpuls: verwerfen, Zeitstempel NICHT setzen,
    // damit ein Stoerburst die Periodenmessung nicht verschiebt.
    ++g_glitches;
  } else {
    if (last != 0) {
      g_periods_us[g_write_idx] = static_cast<uint32_t>(delta);
      g_write_idx = static_cast<uint8_t>((g_write_idx + 1) % HallTacho::kMaxAverage);
      ++g_count;
    }
    g_last_us = now;
  }
  portEXIT_CRITICAL_ISR(&g_mux);
}

}  // namespace

void HallTacho::configure(float pulses_per_rev, int average,
                          uint32_t min_interval_us, uint32_t timeout_ms) {
  ppr_ = (pulses_per_rev > 0.0f) ? pulses_per_rev : 1.0f;
  average_ = std::min(std::max(average, 1), kMaxAverage);
  timeout_ms_ = timeout_ms;
  portENTER_CRITICAL(&g_mux);
  g_min_interval_us = min_interval_us;
  portEXIT_CRITICAL(&g_mux);
}

bool HallTacho::begin(int pin, float pulses_per_rev, int average,
                      uint32_t min_interval_us, uint32_t timeout_ms) {
  pin_ = pin;
  configure(pulses_per_rev, average, min_interval_us, timeout_ms);
  portENTER_CRITICAL(&g_mux);
  g_last_us = 0;
  g_write_idx = 0;
  g_count = 0;
  g_glitches = 0;
  for (int i = 0; i < kMaxAverage; ++i) g_periods_us[i] = 0;
  portEXIT_CRITICAL(&g_mux);

  // GPIO34 bis 39 des klassischen ESP32 haben KEINE internen Pull-ups
  // und auch keine Pull-downs. pinMode(INPUT_PULLUP) wird dort still
  // ignoriert - der Pull-up von 10 kOhm sitzt deshalb auf dem
  // Lochraster (docs/Elektroschema.md 4.1). Pins::HALL_INTERNAL_PULLUP
  // sagt, was gilt; so faellt es auf, wenn der Pin je wechselt.
  pinMode(pin_, pins::HALL_INTERNAL_PULLUP ? INPUT_PULLUP : INPUT);
  // Fallende Flanke: der Open-Collector-Hall zieht bei Magnet auf LOW.
  attachInterrupt(digitalPinToInterrupt(pin_), hallIsr, FALLING);
  return true;
}

void HallTacho::end() {
  if (pin_ >= 0) detachInterrupt(digitalPinToInterrupt(pin_));
  pin_ = -1;
}

void HallTacho::update() {
  uint32_t periods[kMaxAverage];
  uint8_t widx = 0;
  uint32_t count = 0;
  int64_t last_us = 0;

  portENTER_CRITICAL(&g_mux);
  for (int i = 0; i < kMaxAverage; ++i) {
    periods[i] = g_periods_us[i];
  }
  widx = g_write_idx;
  count = g_count;
  last_us = g_last_us;
  glitches_ = g_glitches;
  portEXIT_CRITICAL(&g_mux);

  total_pulses_ = count;

  const int64_t now = esp_timer_get_time();
  const int64_t age_us = (last_us == 0) ? INT64_MAX : (now - last_us);
  age_ms_ = (age_us == INT64_MAX)
                ? 0xFFFFFFFFu
                : static_cast<uint32_t>(std::min<int64_t>(age_us / 1000, 0xFFFFFFFE));

  if (last_us == 0 || age_us > static_cast<int64_t>(timeout_ms_) * 1000) {
    rpm_ = 0.0f;
    valid_ = false;
    return;
  }

  // Die jungsten `average_` Perioden mitteln (ringweise rueckwaerts).
  const int n = std::min<int>(average_, static_cast<int>(std::min<uint32_t>(
                                            count, kMaxAverage)));
  if (n <= 0) {
    rpm_ = 0.0f;
    valid_ = false;
    return;
  }
  double sum = 0.0;
  int used = 0;
  for (int k = 1; k <= n; ++k) {
    const int idx = (static_cast<int>(widx) - k + kMaxAverage) % kMaxAverage;
    const uint32_t p = periods[idx];
    if (p == 0) continue;
    sum += static_cast<double>(p);
    ++used;
  }
  if (used == 0) {
    rpm_ = 0.0f;
    valid_ = false;
    return;
  }
  const double mean_us = sum / used;
  // n = 60 / (T * ppr)  mit T in Sekunden
  rpm_ = static_cast<float>(60.0 * 1e6 / (mean_us * ppr_));
  valid_ = true;
}

}  // namespace wk

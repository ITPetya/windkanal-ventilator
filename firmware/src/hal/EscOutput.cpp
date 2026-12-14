// SPDX-License-Identifier: MIT
// The ESC servo pulse: LEDC hardware timer, silent during boot.
#include "EscOutput.h"

#include <Arduino.h>

#include <algorithm>
#include <cmath>

namespace wk {

float EscOutput::percentToUs(float pct) {
  const float p = std::min(std::max(pct, 0.0f), 100.0f);
  return kIdleUs + (kFullUs - kIdleUs) * p / 100.0f;
}

bool EscOutput::begin(int pin, uint8_t ledc_channel) {
  pin_ = pin;
  channel_ = ledc_channel;

  // Schritt 1: Pin definiert auf LOW, bevor irgendein Timer laeuft.
  pinMode(pin_, OUTPUT);
  digitalWrite(pin_, LOW);

  // Schritt 2: LEDC einrichten und SOFORT mit Leerlauf starten.
  if (ledcSetup(channel_, static_cast<double>(kFreqHz), kResolutionBits) == 0) {
    ready_ = false;
    return false;
  }
  ledcAttachPin(pin_, channel_);
  ready_ = true;
  writeMicroseconds(kIdleUs);
  return true;
}

void EscOutput::writePercent(float pct) { writeMicroseconds(percentToUs(pct)); }

void EscOutput::writeMicroseconds(float us) {
  if (!std::isfinite(us)) us = kIdleUs;
  us = std::min(std::max(us, kIdleUs), kFullUs);
  last_us_ = us;
  last_pct_ = (us - kIdleUs) / (kFullUs - kIdleUs) * 100.0f;
  if (!ready_) return;
  const uint32_t max_duty = (1UL << kResolutionBits) - 1UL;
  const uint32_t duty = static_cast<uint32_t>(
      std::lround(us * static_cast<double>(max_duty) / kPeriodUs));
  ledcWrite(channel_, std::min(duty, max_duty));
}

}  // namespace wk

// SPDX-License-Identifier: MIT
// Hall sensor speed measurement.
// =====================================================================
// Drehzahlmessung mit dem Hall-Sensor (1 Impuls je Umdrehung)
//
// Verfahren: Periodenmessung, nicht Impulszaehlung. Bei einem Impuls je
// Umdrehung kaeme eine Zaehlung ueber 1 s auf eine Auflösung von
// 60 1/min - viel zu grob fuer einen Regler, der auf +-1 % regeln soll.
// Die Periodendauer bei 5500 1/min betraegt 10,9 ms und wird mit
// esp_timer_get_time() auf 1 us genau erfasst: Auflösung 0,5 1/min.
//
// Der Interrupt macht nur das Minimum (Zeitstempel ablegen, entprellen);
// gemittelt und gerechnet wird in update(). Zugriff auf die geteilten
// Variablen ueber portMUX, weil der ISR auf dem anderen Core laufen
// kann.
//
// Gueltigkeit: Kommt laenger als `timeout_ms` kein Impuls, liefert
// rpm() 0 und valid() false. Die Sicherheitsueberwachung macht daraus
// nur dann einen Fehler, wenn der Motor unter Gas steht.
// =====================================================================
#pragma once

#include <cstdint>

namespace wk {

class HallTacho {
 public:
  static constexpr int kMaxAverage = 32;

  /// `pulses_per_rev`  Magnete im Rotoradapter (hier 1)
  /// `average`         gleitender Mittelwert ueber so viele Perioden
  /// `min_interval_us` Entprellung: kuerzere Impulsabstaende werden
  ///                   verworfen (2000 us => bis 30000 1/min messbar)
  bool begin(int pin, float pulses_per_rev, int average,
             uint32_t min_interval_us, uint32_t timeout_ms);
  void end();

  /// Rechnet die gesammelten Perioden in eine Drehzahl um. Im
  /// Regeltakt aufrufen.
  void update();

  float rpm() const { return rpm_; }
  bool valid() const { return valid_; }
  uint32_t pulseCount() const { return total_pulses_; }
  uint32_t glitchCount() const { return glitches_; }
  /// Alter des letzten Impulses in ms (fuer die Diagnoseanzeige).
  uint32_t ageMs() const { return age_ms_; }

  void configure(float pulses_per_rev, int average, uint32_t min_interval_us,
                 uint32_t timeout_ms);

 private:
  int pin_ = -1;
  float ppr_ = 1.0f;
  int average_ = 4;
  uint32_t timeout_ms_ = 500;
  float rpm_ = 0.0f;
  bool valid_ = false;
  uint32_t total_pulses_ = 0;
  uint32_t glitches_ = 0;
  uint32_t age_ms_ = 0;
};

}  // namespace wk

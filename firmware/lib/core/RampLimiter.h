// SPDX-License-Identifier: MIT
// Rate limiter: no step change ever reaches the motor.
// =====================================================================
// Rampenbegrenzung des Sollwerts (sanftes Anlaufen und Abbremsen)
//
// Drei Steigungen:
//   up_rpm_s        Hochfahren im Normalbetrieb      (Standard 500 1/min/s)
//   down_rpm_s      Herunterfahren / Stopp           (Standard 800 1/min/s)
//   traverse_rpm_s  Durchfahren eines Sperrbereichs  (Standard 1500 1/min/s)
//
// Begruendung der Startwerte: 500 1/min/s entspricht einem Anlauf von
// 0 auf Nenndrehzahl in 11 s. Das Beschleunigungsmoment bleibt damit
// klein gegen das Lastmoment (J*dOmega/dt = 1,9e-4 * 52,4 = 0,010 N*m
// gegen 0,205 N*m im Nennpunkt, s. Auslegungsbericht 13), der
// Anlaufstrom steigt also nur um einige Prozent. Herunterfahren darf
// schneller sein, weil die Luftlast bremst. Beim Durchfahren eines
// Sperrbereichs gilt die hoechste Steigung: dort soll die Verweilzeit
// moeglichst kurz sein - 1500 1/min/s heisst, ein 300 1/min breites
// Band wird in 0,2 s durchlaufen.
// =====================================================================
#pragma once

namespace wk {

struct RampConfig {
  float up_rpm_s = 500.0f;
  float down_rpm_s = 800.0f;
  float traverse_rpm_s = 1500.0f;
  float up_pct_s = 8.0f;     ///< Betriebsart Gasvorgabe: %/s hoch
  float down_pct_s = 15.0f;  ///< Betriebsart Gasvorgabe: %/s runter
};

class RampLimiter {
 public:
  void configure(float rate_up, float rate_down) {
    rate_up_ = rate_up;
    rate_down_ = rate_down;
  }
  void reset(float value) { value_ = value; }
  float value() const { return value_; }

  /// Fuehrt den Wert um maximal `rate * dt` an `target` heran.
  /// `rate_override` > 0 ersetzt beide Steigungen (zum Durchfahren von
  /// Sperrbereichen).
  float update(float target, float dt, float rate_override = 0.0f);

  /// true, wenn der Zielwert erreicht ist (innerhalb `tol`).
  bool atTarget(float target, float tol) const;

 private:
  float value_ = 0.0f;
  float rate_up_ = 500.0f;
  float rate_down_ = 800.0f;
};

}  // namespace wk

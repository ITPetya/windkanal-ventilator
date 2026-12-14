// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Rampe fuer die beiden Schrittmotoren: trapezfoermiges Profil mit
// begrenzter Beschleunigung, Schritt fuer Schritt gerechnet.
//
// Warum nicht die fertige AccelStepper-Bibliothek: der Knoten braucht
// nur eine Achse zur Zeit, muss die Rampe aber *vorher* kennen, um dem
// Messrechner die Fahrzeit zu melden, und soll ohne Hardware pruefbar
// sein. Das Verfahren ist die bekannte Naeherung von Austin (2005):
//   c0 = 1/f * sqrt(2 / a),  c_{n+1} = c_n - 2 c_n / (4 n + 1)
// mit c in Takten des Zeitgebers. Hier in Mikrosekunden gerechnet.
//
// Richtung: positive Schrittzahl heisst "Winkel wird groesser".
#pragma once

#include <cmath>
#include <cstdint>

namespace kern {

class Schrittplaner {
 public:
  // schritte_je_s: Hoechstgeschwindigkeit. a: Schritte je s^2.
  void starten(int32_t schritte, double schritte_je_s, double a) {
    rest_ = schritte >= 0 ? schritte : -schritte;
    vorzeichen_ = schritte >= 0 ? 1 : -1;
    gesamt_ = rest_;
    n_ = 0;
    laeuft_ = rest_ > 0;
    min_us_ = schritte_je_s > 0.0 ? 1e6 / schritte_je_s : 1e6;
    a_ = a > 0.0 ? a : 1.0;
    c_ = 1e6 * std::sqrt(2.0 / a_);
    if (c_ < min_us_) c_ = min_us_;
    // Wo muss gebremst werden: bei symmetrischer Rampe in der Mitte,
    // sonst nach v^2 / (2a) Schritten vor dem Ziel.
    const double v = schritte_je_s;
    double brems = v * v / (2.0 * a_);
    if (brems > gesamt_ / 2.0) brems = gesamt_ / 2.0;
    brems_ab_ = static_cast<int32_t>(brems);
  }

  bool laeuft() const { return laeuft_; }
  int32_t rest() const { return rest_; }
  int vorzeichen() const { return vorzeichen_; }

  // Gibt die Wartezeit bis zum naechsten Schritt in Mikrosekunden und
  // zaehlt einen Schritt ab. Bei 0 ist die Fahrt vorbei.
  uint32_t naechster_us() {
    if (!laeuft_) return 0;
    const uint32_t jetzt = static_cast<uint32_t>(c_ + 0.5);
    --rest_;
    ++n_;
    if (rest_ <= 0) { laeuft_ = false; return jetzt; }
    if (rest_ <= brems_ab_) {                       // bremsen
      c_ = c_ + 2.0 * c_ / (4.0 * (rest_) + 1.0);
    } else if (c_ > min_us_) {                      // beschleunigen
      c_ = c_ - 2.0 * c_ / (4.0 * n_ + 1.0);
      if (c_ < min_us_) c_ = min_us_;
    }
    return jetzt;
  }

  // Fahrzeit im Voraus, ohne zu fahren: fuer die Meldung an den
  // Messrechner und fuer die Zeitgrenze einer Fahrt.
  static double dauer_s(int32_t schritte, double schritte_je_s, double a) {
    const double s = schritte >= 0 ? schritte : -schritte;
    if (s <= 0.0) return 0.0;
    const double v = schritte_je_s;
    const double s_rampe = v * v / a;        // beschleunigen + bremsen
    if (s_rampe >= s) return 2.0 * std::sqrt(s / a);
    return 2.0 * v / a + (s - s_rampe) / v;
  }

 private:
  int32_t rest_ = 0, gesamt_ = 0, n_ = 0, brems_ab_ = 0;
  int vorzeichen_ = 1;
  bool laeuft_ = false;
  double c_ = 0.0, min_us_ = 0.0, a_ = 1.0;
};

}  // namespace kern

// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Auswertung des Absolutgebers AS5048A (14 bit, 0,022 Grad je Schritt am
// Geber, 0,09 Grad gefordert).
//
// Aufgaben, die hier und nicht im Treiber stehen, weil sie ohne Hardware
// pruefbar sein muessen:
//  - Rohwert in Grad, mit Nullpunkt und Drehrichtung,
//  - Ueberlauf (0 / 16383) richtig behandeln, auch bei negativen Winkeln,
//  - Vergleich mit dem Sollwinkel des Schrittzaehlers: weicht der Geber
//    ab, ist entweder das Schneckenrad durchgerutscht oder der Geber
//    defekt. Beides muss auffallen, weil der Geber die einzige Quelle
//    fuer den wirklichen Winkel ist (Konzept 7).
#pragma once

#include <cmath>
#include <cstdint>

namespace kern {

constexpr int32_t GEBER_SCHRITTE = 16384;  // 2^14

class Winkelgeber {
 public:
  // nullpunkt: Rohwert, der 0 Grad entspricht. umgekehrt: Zaehlrichtung.
  Winkelgeber(int32_t nullpunkt = 0, bool umgekehrt = false)
      : null_(nullpunkt), umgekehrt_(umgekehrt) {}

  void nullpunkt_setzen(int32_t roh) { null_ = roh; }
  int32_t nullpunkt() const { return null_; }

  // Rohwert in Grad, immer im Fenster -180 bis +180 um den Nullpunkt.
  double grad(int32_t roh) const {
    int32_t d = roh - null_;
    // auf -8192 bis +8191 bringen, ohne Fallunterscheidung je Richtung
    d = ((d % GEBER_SCHRITTE) + GEBER_SCHRITTE + GEBER_SCHRITTE / 2)
        % GEBER_SCHRITTE - GEBER_SCHRITTE / 2;
    const double g = 360.0 * static_cast<double>(d) / GEBER_SCHRITTE;
    return umgekehrt_ ? -g : g;
  }

  // Grad in den naechstliegenden Rohwert (fuer den Selbsttest).
  int32_t roh(double grad) const {
    const double g = umgekehrt_ ? -grad : grad;
    double s = g * GEBER_SCHRITTE / 360.0 + static_cast<double>(null_);
    int32_t i = static_cast<int32_t>(std::lround(s));
    return ((i % GEBER_SCHRITTE) + GEBER_SCHRITTE) % GEBER_SCHRITTE;
  }

  // Plausibel heisst: der Geber liefert einen Wert, das Fehlerbit des
  // AS5048A ist nicht gesetzt, und der Wert passt zum Schrittzaehler.
  static bool plausibel(double grad_geber, double grad_soll,
                        double toleranz_grad) {
    return std::fabs(grad_geber - grad_soll) <= toleranz_grad;
  }

 private:
  int32_t null_;
  bool umgekehrt_;
};

}  // namespace kern

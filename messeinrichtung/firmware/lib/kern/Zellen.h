// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Waegezellen: Rohwert des HX711 in Newton, Nullpunkt, Messbereich.
//
// Die Kennlinie ist bewusst nur Nullpunkt und Steigung. Eine Entkopplung
// der drei Achsen (Uebersprechen) macht der Messrechner mit der
// Kalibriermatrix, nicht der Knoten: der Knoten soll Rohwerte liefern,
// die sich nachtraeglich neu auswerten lassen (Konzept 4.3). Was der
// Knoten selbst braucht, ist allein die Ueberlastpruefung, denn die muss
// in Millisekunden wirken und darf nicht am Messrechner haengen.
#pragma once

#include <cmath>
#include <cstdint>

#include "Festwerte.h"

namespace kern {

struct Zellenkennlinie {
  int32_t null = 0;        // Rohwert ohne Last
  double n_je_zaehler = 0.0;  // Newton je Zaehlschritt, aus der Kalibrierung
  double bereich_n = ZELLE_500_FS_N;

  double newton(int32_t roh) const {
    return (static_cast<double>(roh - null)) * n_je_zaehler;
  }
  double anteil(int32_t roh) const {
    return bereich_n > 0.0 ? std::fabs(newton(roh)) / bereich_n : 0.0;
  }
};

// Zustand der drei Zellen in einem Datensatz.
struct Zellenwerte {
  double y1_n = 0.0, y2_n = 0.0, x_n = 0.0;
  double anteil_max = 0.0;   // groesster Anteil am Messbereich
  bool ueberlast = false;    // >= ZELLE_ABBRUCH
  bool nahe_grenze = false;  // >= ZELLE_WARNUNG
};

class Waage {
 public:
  Zellenkennlinie y1{0, 1.0, ZELLE_500_FS_N};
  Zellenkennlinie y2{0, 1.0, ZELLE_500_FS_N};
  Zellenkennlinie x{0, 1.0, ZELLE_100_FS_N};

  Zellenwerte werte(int32_t r1, int32_t r2, int32_t rx) const {
    Zellenwerte w;
    w.y1_n = y1.newton(r1);
    w.y2_n = y2.newton(r2);
    w.x_n = x.newton(rx);
    const double a1 = y1.anteil(r1), a2 = y2.anteil(r2), ax = x.anteil(rx);
    w.anteil_max = a1 > a2 ? (a1 > ax ? a1 : ax) : (a2 > ax ? a2 : ax);
    w.ueberlast = w.anteil_max >= ZELLE_ABBRUCH;
    w.nahe_grenze = w.anteil_max >= ZELLE_WARNUNG;
    return w;
  }

  // Der Nullpunkt wird auf die gemessenen Mittelwerte gesetzt. Rueckgabe
  // ist die Verschiebung gegenueber dem alten Nullpunkt: wandert sie
  // staerker als erwartet, ist etwas verklemmt (Abnahme S9).
  double nullpunkt_setzen(double m1, double m2, double mx) {
    const double d1 = m1 - y1.null, d2 = m2 - y2.null, dx = mx - x.null;
    y1.null = static_cast<int32_t>(std::lround(m1));
    y2.null = static_cast<int32_t>(std::lround(m2));
    x.null = static_cast<int32_t>(std::lround(mx));
    const double n1 = std::fabs(d1 * y1.n_je_zaehler);
    const double n2 = std::fabs(d2 * y2.n_je_zaehler);
    const double nx = std::fabs(dx * x.n_je_zaehler);
    return n1 > n2 ? (n1 > nx ? n1 : nx) : (n2 > nx ? n2 : nx);
  }
};

}  // namespace kern

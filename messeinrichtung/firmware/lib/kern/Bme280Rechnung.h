// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Umrechnung der Rohwerte des BME280 in Temperatur, Druck und Feuchte.
//
// Der Code ist 1:1 die Vorlage aus dem Datenblatt (Bosch BME280,
// Abschnitt 4.2.3, Ganzzahlvariante) in C++ gegossen. Absichtlich nicht
// umgeschrieben und nicht "verbessert": die Reihenfolge der
// Verschiebungen gehoert zum Verfahren, jede Umstellung aendert die
// letzte Stelle.
//
// Warum eigener Code und keine Bibliothek: der Knoten soll ohne
// Fremdbibliotheken uebersetzen (eine Abhaengigkeit weniger, die am
// Pruefungstag nicht aufloest), und die Umrechnung muss ohne Hardware
// pruefbar sein.
//
// Was damit NICHT geprueft ist: ob die Kalibrierwerte richtig aus dem
// Sensor gelesen werden (das macht der Treiber) und ob der Sensor
// richtig anzeigt. Beides steht auf der Messliste: Vergleich gegen ein
// Thermometer und gegen den Luftdruck des Wetterdienstes.
#pragma once

#include <cstdint>

namespace kern {

struct Bme280Kalibrierung {
  uint16_t T1 = 0; int16_t T2 = 0, T3 = 0;
  uint16_t P1 = 0; int16_t P2 = 0, P3 = 0, P4 = 0, P5 = 0, P6 = 0,
                          P7 = 0, P8 = 0, P9 = 0;
  uint8_t H1 = 0; int16_t H2 = 0; uint8_t H3 = 0;
  int16_t H4 = 0, H5 = 0; int8_t H6 = 0;
};

struct Bme280Werte {
  double t_c = 0.0;
  double p_hpa = 0.0;
  double rh_pct = 0.0;
  bool gueltig = false;
};

class Bme280Rechnung {
 public:
  explicit Bme280Rechnung(const Bme280Kalibrierung& k = {}) : k_(k) {}
  void kalibrierung(const Bme280Kalibrierung& k) { k_ = k; }

  // adc_* sind die Rohwerte: 20 bit fuer T und P, 16 bit fuer H.
  Bme280Werte rechnen(int32_t adc_T, int32_t adc_P, int32_t adc_H) {
    Bme280Werte w;
    // 0x80000 bzw. 0x8000 heisst "Kanal abgeschaltet oder noch kein Wert"
    if (adc_T == 0x80000) return w;

    int32_t var1 = ((((adc_T >> 3) - (static_cast<int32_t>(k_.T1) << 1))) *
                    static_cast<int32_t>(k_.T2)) >> 11;
    int32_t var2 = (((((adc_T >> 4) - static_cast<int32_t>(k_.T1)) *
                      ((adc_T >> 4) - static_cast<int32_t>(k_.T1))) >> 12) *
                    static_cast<int32_t>(k_.T3)) >> 14;
    t_fine_ = var1 + var2;
    w.t_c = ((t_fine_ * 5 + 128) >> 8) / 100.0;

    if (adc_P != 0x80000) {
      int64_t v1 = static_cast<int64_t>(t_fine_) - 128000;
      int64_t v2 = v1 * v1 * static_cast<int64_t>(k_.P6);
      v2 = v2 + ((v1 * static_cast<int64_t>(k_.P5)) << 17);
      v2 = v2 + (static_cast<int64_t>(k_.P4) << 35);
      v1 = ((v1 * v1 * static_cast<int64_t>(k_.P3)) >> 8) +
           ((v1 * static_cast<int64_t>(k_.P2)) << 12);
      v1 = (((static_cast<int64_t>(1) << 47) + v1)) *
           static_cast<int64_t>(k_.P1) >> 33;
      if (v1 != 0) {
        int64_t p = 1048576 - adc_P;
        p = (((p << 31) - v2) * 3125) / v1;
        v1 = (static_cast<int64_t>(k_.P9) * (p >> 13) * (p >> 13)) >> 25;
        v2 = (static_cast<int64_t>(k_.P8) * p) >> 19;
        p = ((p + v1 + v2) >> 8) + (static_cast<int64_t>(k_.P7) << 4);
        w.p_hpa = static_cast<double>(p) / 256.0 / 100.0;  // Q24.8 Pa
      }
    }

    if (adc_H != 0x8000) {
      int32_t h = t_fine_ - 76800;
      h = (((((adc_H << 14) - (static_cast<int32_t>(k_.H4) << 20) -
              (static_cast<int32_t>(k_.H5) * h)) + 16384) >> 15) *
           (((((((h * static_cast<int32_t>(k_.H6)) >> 10) *
                (((h * static_cast<int32_t>(k_.H3)) >> 11) + 32768)) >> 10) +
              2097152) * static_cast<int32_t>(k_.H2) + 8192) >> 14));
      h = h - ((((((h >> 15) * (h >> 15)) >> 7) *
                 static_cast<int32_t>(k_.H1)) >> 4));
      if (h < 0) h = 0;
      if (h > 419430400) h = 419430400;
      w.rh_pct = static_cast<double>(static_cast<uint32_t>(h) >> 12) / 1024.0;
    }
    w.gueltig = true;
    return w;
  }

  int32_t t_fine() const { return t_fine_; }

 private:
  Bme280Kalibrierung k_;
  int32_t t_fine_ = 0;
};

}  // namespace kern

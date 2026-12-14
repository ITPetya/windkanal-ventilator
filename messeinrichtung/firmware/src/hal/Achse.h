// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Eine Achse: Schrittmotor an einem TMC2209, dazu Endschalter.
//
// Die Treiber laufen im **Standalone-Betrieb**: Mikroschritte ueber MS1
// und MS2 auf dem Treiberbrettchen (16), Strom ueber das Potentiometer
// bzw. VREF. Die UART-Leitungen sind verdrahtet (GPIO16/17), werden aber
// in dieser Fassung nicht benutzt. Grund: fuer die Register des TMC2209
// (IHOLD_IRUN, CHOPCONF, Pruefsumme der Datagramme) habe ich kein
// Datenblatt zur Hand, und erfundene Registerwerte sind schlimmer als
// ein Jumper. Was UART braeuchte (StallGuard als Endschalterersatz,
// Stromabsenkung im Stillstand), ist nicht noetig: die Endschalter sind
// da, und die Treiber werden im Messtakt ganz abgeschaltet.
//
// Takt: `bedienen()` wird in der Hauptschleife aufgerufen und setzt
// hoechstens einen Schritt je Aufruf. Bei 16 Mikroschritten und 1,8 Grad
// Schrittwinkel sind das 177,8 Schritte je Grad am Modell; eine Fahrt
// ueber 2 Grad sind 356 Schritte, bei 2000 Schritten/s also 0,18 s.
#pragma once

#include <Arduino.h>

#include "Festwerte.h"
#include "Schrittplaner.h"

class Achse {
 public:
  Achse(int schritt, int richtung, int referenz, double schritte_je_einheit,
        bool referenz_invertiert = false)
      : p_schritt_(schritt), p_richtung_(richtung), p_referenz_(referenz),
        je_einheit_(schritte_je_einheit), ref_inv_(referenz_invertiert) {}

  void anfangen() {
    pinMode(p_schritt_, OUTPUT);
    pinMode(p_richtung_, OUTPUT);
    digitalWrite(p_schritt_, LOW);
    if (p_referenz_ >= 0) pinMode(p_referenz_, INPUT_PULLUP);
  }

  bool am_referenzschalter() const {
    if (p_referenz_ < 0) return false;
    const bool low = digitalRead(p_referenz_) == LOW;
    return ref_inv_ ? !low : low;
  }

  // Ziel in der Einheit der Achse (Grad bzw. mm am Hebelende).
  void fahren(double ziel, double v_schritte_je_s, double a_schritte_je_s2) {
    const long soll = lround(ziel * je_einheit_);
    const long d = soll - lage_schritte_;
    if (d == 0) return;
    digitalWrite(p_richtung_, d > 0 ? HIGH : LOW);
    planer_.starten(static_cast<int32_t>(d), v_schritte_je_s, a_schritte_je_s2);
    naechster_us_ = micros();
  }

  void anhalten() { planer_.starten(0, 1.0, 1.0); }
  bool faehrt() const { return planer_.laeuft(); }
  double lage() const { return lage_schritte_ / je_einheit_; }
  void lage_setzen(double wert) {
    lage_schritte_ = lround(wert * je_einheit_);
  }

  // Einen Schritt setzen, wenn die Zeit dafuer gekommen ist.
  void bedienen() {
    if (!planer_.laeuft()) return;
    const uint32_t jetzt = micros();
    if (static_cast<int32_t>(jetzt - naechster_us_) < 0) return;
    const int richtung = planer_.vorzeichen();
    const uint32_t warte = planer_.naechster_us();
    digitalWrite(p_schritt_, HIGH);
    delayMicroseconds(3);            // TMC2209: mindestens 100 ns
    digitalWrite(p_schritt_, LOW);
    lage_schritte_ += richtung;
    naechster_us_ = jetzt + warte;
  }

 private:
  int p_schritt_, p_richtung_, p_referenz_;
  double je_einheit_;
  bool ref_inv_;
  long lage_schritte_ = 0;
  uint32_t naechster_us_ = 0;
  kern::Schrittplaner planer_;
};

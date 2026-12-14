// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Treiber fuer den HX711, von Hand getaktet.
//
// Keine Bibliothek, weil der Knoten drei Module mit *gemeinsamem* Takt
// liest: das spart zwei Pins und macht die drei Kanaele gleichzeitig, was
// bei einer schwingenden Waage der Punkt ist. Die ueblichen
// Bibliotheken takten je Modul und lesen damit zeitversetzt.
//
// Ablauf (Datenblatt HX711, Abschnitt "Serial Interface"): DOUT geht auf
// low, wenn ein Wert bereitsteht. 24 Takte schieben den Wert heraus, MSB
// zuerst, Zweierkomplement. Weitere Takte waehlen Kanal und
// Verstaerkung: 25 Takte = Kanal A, Verstaerkung 128. Ein Takt dauert
// mindestens 0,2 us; Pegel laenger als 60 us hoch schalten den Baustein
// ab.
#pragma once

#include <Arduino.h>
#include <cstdint>

class Hx711Drei {
 public:
  Hx711Drei(int takt, int d1, int d2, int d3)
      : takt_(takt), d_{d1, d2, d3} {}

  void anfangen() {
    pinMode(takt_, OUTPUT);
    digitalWrite(takt_, LOW);
    for (int i = 0; i < 3; ++i) pinMode(d_[i], INPUT);
  }

  bool bereit() const {
    return digitalRead(d_[0]) == LOW && digitalRead(d_[1]) == LOW &&
           digitalRead(d_[2]) == LOW;
  }

  // Liest alle drei Kanaele in einem Durchlauf. Rueckgabe false heisst:
  // nicht alle Module waren bereit, die Werte sind unbrauchbar.
  bool lesen(int32_t& w1, int32_t& w2, int32_t& w3) {
    if (!bereit()) return false;
    uint32_t r[3] = {0, 0, 0};
    noInterrupts();
    for (int b = 0; b < 24; ++b) {
      digitalWrite(takt_, HIGH);
      delayMicroseconds(1);
      for (int i = 0; i < 3; ++i)
        r[i] = (r[i] << 1) | static_cast<uint32_t>(digitalRead(d_[i]) == HIGH);
      digitalWrite(takt_, LOW);
      delayMicroseconds(1);
    }
    // 25. Takt: Kanal A, Verstaerkung 128
    digitalWrite(takt_, HIGH);
    delayMicroseconds(1);
    digitalWrite(takt_, LOW);
    interrupts();
    w1 = vorzeichen(r[0]);
    w2 = vorzeichen(r[1]);
    w3 = vorzeichen(r[2]);
    return true;
  }

 private:
  // 24 bit Zweierkomplement auf 32 bit erweitern.
  static int32_t vorzeichen(uint32_t r) {
    return (r & 0x800000u) ? static_cast<int32_t>(r | 0xFF000000u)
                           : static_cast<int32_t>(r);
  }
  int takt_;
  int d_[3];
};

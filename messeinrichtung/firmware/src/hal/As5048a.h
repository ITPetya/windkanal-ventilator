// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Winkelgeber AS5048A ueber SPI.
//
// Datenblatt: 14 bit, SPI Modus 1 (Ruhepegel des Takts low, Daten mit
// der fallenden Flanke), bis 10 MHz, Nachrichten sind 16 bit mit
// gerader Paritaet in Bit 15 und einem Fehlerbit in Bit 14. Der Wert
// einer Leseanfrage kommt mit der *naechsten* Nachricht, deshalb wird
// zweimal uebertragen.
//
// Befehl zum Lesen des Winkels: Register 0x3FFF mit gesetztem Lesebit
// (Bit 14) ergibt 0x7FFF, mit gerader Paritaet 0xFFFF.
#pragma once

#include <Arduino.h>
#include <SPI.h>
#include <cstdint>

class As5048a {
 public:
  explicit As5048a(int cs) : cs_(cs) {}

  void anfangen() {
    pinMode(cs_, OUTPUT);
    digitalWrite(cs_, HIGH);
    SPI.begin();
  }

  // Rueckgabe false heisst: Fehlerbit gesetzt oder Paritaet falsch.
  bool winkel(int32_t& roh) {
    uint16_t a = uebertragen(0xFFFF);  // Leseanfrage Winkel
    (void)a;
    uint16_t b = uebertragen(0x0000);  // Antwort abholen
    if (b & 0x4000) return false;      // Fehlerbit
    if (!paritaet_gerade(b)) return false;
    roh = static_cast<int32_t>(b & 0x3FFF);
    return true;
  }

 private:
  uint16_t uebertragen(uint16_t aus) {
    SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
    digitalWrite(cs_, LOW);
    const uint16_t ein = SPI.transfer16(aus);
    digitalWrite(cs_, HIGH);
    SPI.endTransaction();
    delayMicroseconds(1);  // Datenblatt: mindestens 350 ns zwischen CS
    return ein;
  }
  static bool paritaet_gerade(uint16_t w) {
    uint16_t x = w;
    int n = 0;
    while (x) { n += x & 1u; x >>= 1; }
    return (n % 2) == 0;
  }
  int cs_;
};

// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Pruefsumme und Umrechnung fuer die Sensirion-Sensoren (SDP810).
//
// CRC-8 nach Sensirion: Polynom 0x31 (x^8 + x^5 + x^4 + 1), Startwert
// 0xFF, kein Endausschluss. Pruefvektor aus dem Datenblatt: die zwei
// Bytes 0xBE 0xEF ergeben 0x92. Genau dieser Vektor steht im Test, damit
// ein Vertippen im Polynom auffaellt.
//
// Skalierung: Der SDP810-500Pa liefert den Differenzdruck als
// vorzeichenbehaftete 16-bit-Zahl, die durch den Skalierungsfaktor 60
// geteilt wird (Pa). ANNAHME 40: Faktor und Startbefehl sind am Sensor
// zu pruefen, der Sensor liefert den Faktor im dritten Wort mit.
#pragma once

#include <cstddef>
#include <cstdint>

namespace kern {

inline uint8_t crc8_sensirion(const uint8_t* daten, size_t n) {
  uint8_t crc = 0xFF;
  for (size_t i = 0; i < n; ++i) {
    crc ^= daten[i];
    for (int b = 0; b < 8; ++b)
      crc = (crc & 0x80) ? static_cast<uint8_t>((crc << 1) ^ 0x31)
                         : static_cast<uint8_t>(crc << 1);
  }
  return crc;
}

inline bool crc8_passt(const uint8_t* daten, size_t n, uint8_t soll) {
  return crc8_sensirion(daten, n) == soll;
}

// Zwei Bytes mit Pruefsumme in einen Zahlenwert. Rueckgabe false heisst:
// Pruefsumme falsch, Wert nicht verwenden.
inline bool wort_lesen(const uint8_t* drei, int16_t& wert) {
  if (!crc8_passt(drei, 2, drei[2])) return false;
  wert = static_cast<int16_t>((static_cast<uint16_t>(drei[0]) << 8) | drei[1]);
  return true;
}

inline double sdp_pascal(int16_t roh, int16_t skalierung) {
  return skalierung != 0 ? static_cast<double>(roh) / skalierung
                         : static_cast<double>(roh) / 60.0;
}

}  // namespace kern

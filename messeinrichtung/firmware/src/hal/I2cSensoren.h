// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// I2C-Seite des Knotens: BME280 (Umgebung), TCA9548A (Umschalter) und
// bis zu drei SDP810 (Differenzdruck).
//
// Warum ein Umschalter: die SDP810 haben eine feste Adresse (0x25) und
// koennen nicht umgeschaltet werden. Drei Stueck am selben Bus geht nur
// ueber einen TCA9548A, der je Kanal einen eigenen Bus schaltet
// (Konzept 10.1).
//
// Kanaele: 0 = Staudruck der Duese, 1 = Nachlaufsonde, 2 = Gehaeusedruck.
#pragma once

#include <Arduino.h>
#include <Wire.h>

#include "Bme280Rechnung.h"
#include "Sensirion.h"

class Umschalter {
 public:
  explicit Umschalter(uint8_t adresse = 0x70) : a_(adresse) {}
  bool kanal(int k) {
    Wire.beginTransmission(a_);
    Wire.write(static_cast<uint8_t>(k >= 0 ? (1u << k) : 0u));
    return Wire.endTransmission() == 0;
  }
 private:
  uint8_t a_;
};

class Sdp810 {
 public:
  explicit Sdp810(uint8_t adresse = 0x25) : a_(adresse) {}

  // Dauermessung mit Temperaturkompensation starten (0x361E).
  bool anfangen() {
    Wire.beginTransmission(a_);
    Wire.write(0x36);
    Wire.write(0x1E);
    return Wire.endTransmission() == 0;
  }

  // Liefert den Differenzdruck in Pa. Rueckgabe false: keine Antwort
  // oder Pruefsumme falsch.
  bool lesen(double& pa) {
    uint8_t b[9];
    const uint8_t n = Wire.requestFrom(a_, static_cast<uint8_t>(9));
    if (n != 9) return false;
    for (int i = 0; i < 9; ++i) b[i] = Wire.read();
    int16_t roh = 0, skala = 0;
    if (!kern::wort_lesen(&b[0], roh)) return false;
    if (!kern::wort_lesen(&b[6], skala)) skala = 60;  // Vorgabe SDP810-500Pa
    pa = kern::sdp_pascal(roh, skala);
    return true;
  }

 private:
  uint8_t a_;
};

class Bme280 {
 public:
  explicit Bme280(uint8_t adresse = 0x76) : a_(adresse) {}

  bool anfangen() {
    if (lies8(0xD0) != 0x60) return false;          // Kennung des BME280
    kalibrierung_lesen();
    schreiben(0xF2, 0x01);                          // Feuchte, 1-fach
    // F4: Temperatur und Druck 16-fach ueberlagert, Dauerbetrieb
    schreiben(0xF4, (0x05 << 5) | (0x05 << 2) | 0x03);
    schreiben(0xF5, (0x04 << 5));                   // Filter, Standby 0,5 ms
    rechnung_.kalibrierung(k_);
    da_ = true;
    return true;
  }

  bool lesen(kern::Bme280Werte& w) {
    if (!da_) return false;
    uint8_t b[8];
    if (!lies(0xF7, b, 8)) return false;
    const int32_t p = (static_cast<int32_t>(b[0]) << 12) |
                      (static_cast<int32_t>(b[1]) << 4) | (b[2] >> 4);
    const int32_t t = (static_cast<int32_t>(b[3]) << 12) |
                      (static_cast<int32_t>(b[4]) << 4) | (b[5] >> 4);
    const int32_t h = (static_cast<int32_t>(b[6]) << 8) | b[7];
    w = rechnung_.rechnen(t, p, h);
    return w.gueltig;
  }

 private:
  void kalibrierung_lesen() {
    uint8_t b[26];
    lies(0x88, b, 26);
    k_.T1 = u16(b[0], b[1]); k_.T2 = s16(b[2], b[3]); k_.T3 = s16(b[4], b[5]);
    k_.P1 = u16(b[6], b[7]); k_.P2 = s16(b[8], b[9]);
    k_.P3 = s16(b[10], b[11]); k_.P4 = s16(b[12], b[13]);
    k_.P5 = s16(b[14], b[15]); k_.P6 = s16(b[16], b[17]);
    k_.P7 = s16(b[18], b[19]); k_.P8 = s16(b[20], b[21]);
    k_.P9 = s16(b[22], b[23]);
    k_.H1 = b[25];
    uint8_t c[7];
    lies(0xE1, c, 7);
    k_.H2 = s16(c[0], c[1]);
    k_.H3 = c[2];
    k_.H4 = static_cast<int16_t>((static_cast<int16_t>(c[3]) << 4) | (c[4] & 0x0F));
    k_.H5 = static_cast<int16_t>((static_cast<int16_t>(c[5]) << 4) | (c[4] >> 4));
    k_.H6 = static_cast<int8_t>(c[6]);
  }
  static uint16_t u16(uint8_t l, uint8_t h) {
    return static_cast<uint16_t>(l | (static_cast<uint16_t>(h) << 8));
  }
  static int16_t s16(uint8_t l, uint8_t h) {
    return static_cast<int16_t>(u16(l, h));
  }
  void schreiben(uint8_t reg, uint8_t wert) {
    Wire.beginTransmission(a_);
    Wire.write(reg);
    Wire.write(wert);
    Wire.endTransmission();
  }
  uint8_t lies8(uint8_t reg) {
    uint8_t b = 0;
    lies(reg, &b, 1);
    return b;
  }
  bool lies(uint8_t reg, uint8_t* ziel, uint8_t n) {
    Wire.beginTransmission(a_);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0) return false;
    if (Wire.requestFrom(a_, n) != n) return false;
    for (uint8_t i = 0; i < n; ++i) ziel[i] = Wire.read();
    return true;
  }

  uint8_t a_;
  bool da_ = false;
  kern::Bme280Kalibrierung k_;
  kern::Bme280Rechnung rechnung_;
};

// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Pinbelegung des Messknotens (ESP32-DevKitC V4, WROOM-32, 4 MB).
// Begruendung jeder Wahl: docs/Elektroschema_Messknoten.md, Abschnitt 4.
//
// Regeln, nach denen belegt wurde:
//  - GPIO6 bis 11 liegen am Flash und sind nicht benutzbar.
//  - GPIO34 bis 39 sind nur Eingaenge (kein Pull-up im Chip): dort
//    liegen die drei HX711-Datenleitungen und ein Referenzschalter, alle
//    mit Pull-up auf der Platine.
//  - Strapping-Pins (0, 2, 5, 12, 15) moeglichst vermeiden. GPIO5 (CS des
//    Gebers) und GPIO2 (Fensterschalter) sind belegt, beide unkritisch:
//    CS liegt im Ruhezustand hoch, der Fensterschalter zieht nur GPIO2
//    nach Masse, waehrend GPIO0 seinen Pull-up behaelt. GPIO12 bleibt
//    frei, weil ein High beim Start die Flash-Spannung umschalten kann.
//  - ADC2 (GPIO0, 2, 4, 12 bis 15, 25 bis 27) ist mit WLAN nicht nutzbar.
//    Macht nichts: der Knoten misst nichts analog.
#pragma once

namespace pin {

// Kraft: drei HX711, gemeinsamer Takt, je eine Datenleitung
constexpr int HX_TAKT      = 33;  // SCK aller drei Module
constexpr int HX_DATEN_Y1  = 34;  // nur Eingang
constexpr int HX_DATEN_Y2  = 35;  // nur Eingang
constexpr int HX_DATEN_X   = 36;  // nur Eingang

// I2C: BME280, TCA9548A, dahinter die Drucksensoren
constexpr int I2C_SDA      = 21;
constexpr int I2C_SCL      = 22;

// Winkelgeber AS5048A (SPI, Modus 1)
constexpr int SPI_SCK      = 18;
constexpr int SPI_MISO     = 19;
constexpr int SPI_MOSI     = 23;
constexpr int GEBER_CS     = 5;

// Schrittmotoren: TMC2209, gemeinsame UART, gemeinsame Freigabe
constexpr int ALPHA_SCHRITT    = 26;
constexpr int ALPHA_RICHTUNG   = 27;
constexpr int TRAVERSE_SCHRITT = 14;
constexpr int TRAVERSE_RICHTUNG= 13;
constexpr int TREIBER_FREI     = 4;   // EN, low = bestromt, Pull-up auf 3V3
constexpr int TMC_TX           = 17;  // UART2 zu beiden Treibern
constexpr int TMC_RX           = 16;

// Schalter und Beruehrungserkennung, alle mit Pull-up, low = angesprochen
constexpr int REF_ALPHA        = 39;  // nur Eingang
constexpr int REF_TRAVERSE     = 25;
constexpr int BERUEHRUNG_SCHEIBE = 32;  // Ringe in Decke und Boden
constexpr int BERUEHRUNG_SONDE   = 15;  // Traversenarm
constexpr int FENSTER          = 2;   // Reedkontakt, geschlossen = zu

// frei fuer spaeter: GPIO0 (Taster BOOT), GPIO12 (nicht belegen)

}  // namespace pin

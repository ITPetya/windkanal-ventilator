// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Festwerte des Messknotens. Alles, was mit der Mechanik zusammenhaengt,
// steht hier mit Quelle, damit kein Zahlenwert zweimal im Code auftaucht.
// Quelle ist durchweg messeinrichtung/params/parameters.py; Abweichungen
// zwischen beiden Dateien sind ein Fehler.
#pragma once

#include <cstdint>

namespace kern {

// --- Mechanik -------------------------------------------------------------
constexpr double PROFILTIEFE_MM   = 40.0;   // params.C_PROFIL
constexpr double SPANNWEITE_MM    = 100.0;  // params.MS["h"]
constexpr double SCHNECKE_UEBER   = 20.0;   // params.SCHNECKE["z_rad"], 1:20
constexpr double MOTOR_SCHRITT_GRAD = 1.8;  // params.MOTOR["step_deg"]
constexpr int    MIKROSCHRITTE    = 16;     // TMC2209, am Treiber gesetzt
constexpr double TRAVERSE_RADIUS_MM = 100.0; // params.TRAVERSE["radius"]
constexpr double TRAVERSE_SWEEP_GRAD = 13.0; // params.TRAVERSE["sweep"]

// Schritte je Grad Modellwinkel: Getriebe mal Schritte je Motorumdrehung.
constexpr double SCHRITTE_JE_GRAD_ALPHA =
    SCHNECKE_UEBER * MIKROSCHRITTE / MOTOR_SCHRITT_GRAD;      // 177,78
// Die Traverse laeuft ohne Getriebe auf der Welle Ø6 (ANNAHME 39).
constexpr double SCHRITTE_JE_GRAD_TRAVERSE =
    MIKROSCHRITTE / MOTOR_SCHRITT_GRAD;                        // 8,89

// --- Grenzen (Konzept 4.4, 10.2) -----------------------------------------
constexpr double ALPHA_MIN_GRAD   = -12.0;  // 2 Grad ueber dem Messbereich
constexpr double ALPHA_MAX_GRAD   =  22.0;
constexpr double TRAVERSE_MAX_MM  =  22.5;  // params.TRAVERSE["sweep_y"]
constexpr double ZELLE_500_FS_N   = 4.90;   // params.ZELLE_500["fs_n"]
constexpr double ZELLE_100_FS_N   = 0.98;   // params.ZELLE_100["fs_n"]
constexpr double ZELLE_WARNUNG    = 0.60;   // Anteil des Messbereichs
constexpr double ZELLE_ABBRUCH    = 0.80;   // Konzept 10.2, Punkt 6
constexpr double GEBER_AUFLOESUNG_GRAD = 0.09;  // params.ALPHA["resolution"]
constexpr double GEBER_TOLERANZ_GRAD   = 0.50;  // Soll gegen Ist
constexpr uint32_t ENTPRELLUNG_MS      = 10;    // Konzept 4.4
constexpr uint32_t GEBER_STILLE_MS     = 200;   // ohne Antwort: unplausibel

// --- Takte ----------------------------------------------------------------
constexpr uint32_t HX711_RATE_HZ  = 80;     // Modul auf 80 Werte/s gebrueckt
constexpr uint32_t MESSTAKT_HZ    = 10;     // Datensaetze an den Messrechner
constexpr uint32_t SERIELL_BAUD   = 921600;

}  // namespace kern

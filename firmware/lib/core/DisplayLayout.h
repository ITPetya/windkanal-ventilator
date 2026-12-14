// SPDX-License-Identifier: MIT
// Shared geometry and colours of the panel, so driver and preview agree.
// =====================================================================
// DisplayLayout - wo auf der Anzeige was steht
//
// Diese Zahlen werden von zwei Stellen gebraucht: vom Treiber im Geraet
// (src/hal/DisplayPanel.cpp) und von der Vorschau auf dem Rechner
// (test/display_preview.cpp). Lagen sie zweimal da, waere die Vorschau
// nach der ersten Aenderung eine Vorschau auf etwas anderes - und damit
// schlimmer als keine.
//
// Hier stehen deshalb nur Geometrie und Farben, kein Zeichnen.
// =====================================================================
#pragma once

#include <cstddef>
#include <cstdint>

namespace wk {
namespace layout {

constexpr int kWidth = 480;
constexpr int kHeight = 320;

/// Hoehe eines Zeichenstreifens. 480 x 40 x 2 Byte = 38,4 kB; acht
/// davon ergeben ein Bild. 80 Zeilen waeren 76,8 kB fuer halb so viele
/// SPI-Transfers - bei 5 Bildern je Sekunde lohnt das nicht.
constexpr int kBandHeight = 40;

// --- Statuszeile -----------------------------------------------------
constexpr int kStatusH = 46;

// --- Werteliste ------------------------------------------------------
constexpr int kLineH = 28;
constexpr int kValuesTop = kStatusH + 6;
constexpr int kValueRight = 380;    ///< rechter Rand der Zahlen
constexpr int kUnitLeft = 390;      ///< Einheit beginnt dahinter
constexpr int kMargin = 8;

// --- Dialogfeld der Nachfrage ----------------------------------------
// Grosszuegig: Am Kasten wird mit dem Finger gedrueckt, nicht mit einem
// Stift, und unter Umstaenden mit Handschuhen.
constexpr int kDlgX = 40;
// Das Dialogfeld ist mit dem Berstgefahr-Hinweis hoeher geworden: Es
// traegt jetzt zwei Zeilen mehr. Vorher 70..250, jetzt 56..304 - also
// fast die ganze Hoehe, aber immer noch unter der Statuszeile (46).
constexpr int kDlgY = 56;
constexpr int kDlgW = 400;
constexpr int kDlgH = 248;

// --- Zeilen im Dialogfeld, als Abstand von kDlgY ---------------------
//
// Diese Werte stehen hier und nicht zweimal im Quelltext. Treiber und
// Vorschau zeichnen dasselbe Feld; liefen die Zahlen auseinander, saehe
// die Vorschau richtig aus und das Geraet falsch - und die Vorschau
// gibt es gerade, damit das nicht passiert.
constexpr int kDlgPadX = 14;
constexpr int kDlgTitleY = 10;     ///< Schriftgroesse 2
constexpr int kDlgWhoY = 32;       ///< Schriftgroesse 2
constexpr int kDlgHazard1Y = 58;   ///< Schriftgroesse 2
constexpr int kDlgHazard2Y = 76;   ///< Schriftgroesse 2
constexpr int kDlgDetailY = 100;   ///< Schriftgroesse 3
constexpr int kBtnH = 56;
constexpr int kBtnY = kDlgY + kDlgH - 70;
constexpr int kBtnOkX = kDlgX + 20;
constexpr int kBtnOkW = 170;
constexpr int kBtnNoX = kDlgX + kDlgW - 190;
constexpr int kBtnNoW = 170;

/// Breite einer Zeichenzelle bei Schriftgroesse 1. Die eingebaute
/// Schrift von LovyanGFX ist 5 Punkte breit plus ein Punkt Abstand;
/// bei Groesse n ist eine Zelle n-mal so breit.
constexpr int kCharW = 6;

/// Wie viele Zeichen bei Groesse 2 in das Dialogfeld passen.
/// Gerechnet und nicht geraten: Der Name des Anfordernden ragte sonst
/// ueber den Rand hinaus (aufgefallen an test/display_preview.sh).
constexpr int kPromptTextW = kDlgW - 2 * kDlgPadX;
constexpr std::size_t kPromptMaxChars = kPromptTextW / (kCharW * 2);

/// Liegt ein Druck in dieser Flaeche?
constexpr bool inBox(int x, int y, int bx, int by, int bw, int bh) {
  return x >= bx && x < bx + bw && y >= by && y < by + bh;
}

// Die Schaltflaechen duerfen sich nicht ueberlappen - sonst traefe ein
// Druck im Zweifel die falsche, und das waere beim "Bestaetigen" die
// schlechtere Richtung.
static_assert(kBtnOkX + kBtnOkW <= kBtnNoX,
              "Bestaetigen und Ablehnen duerfen sich nicht ueberlappen");
static_assert(kBtnY + kBtnH <= kDlgY + kDlgH,
              "Die Schaltflaechen muessen im Dialogfeld liegen");
// Die Berstgefahr-Zeilen duerfen weder in die Schaltflaechen noch
// uebereinander laufen. Schriftgroesse 3 ist 21 Pixel hoch.
static_assert(kDlgDetailY + 21 <= kBtnY - kDlgY,
              "Die Restzeit laeuft in die Schaltflaechen");
static_assert(kDlgHazard2Y + 14 <= kDlgDetailY,
              "Die zweite Gefahrenzeile laeuft in die Restzeit");
static_assert(kDlgHazard1Y + 14 <= kDlgHazard2Y,
              "Die Gefahrenzeilen ueberlappen");
static_assert(kDlgWhoY + 14 <= kDlgHazard1Y,
              "Der Geraetename laeuft in die Gefahrenzeile");
static_assert(kDlgY >= kStatusH,
              "Das Dialogfeld verdeckt die Statuszeile");

static_assert(kDlgX + kDlgW <= kWidth && kDlgY + kDlgH <= kHeight,
              "Das Dialogfeld muss auf die Anzeige passen");
static_assert(kValuesTop + 8 * kLineH <= kHeight - 16,
              "Acht Wertezeilen muessen unter die Statuszeile passen");
static_assert(kPromptMaxChars >= 20,
              "Im Dialogfeld muss ein Geraetename lesbar Platz finden");

// --- Farben (RGB565) -------------------------------------------------
// Dunkler Grund: Der Kasten steht in einem Raum, in dem gemessen wird,
// und eine helle Flaeche von 94 x 60 mm blendet beim Hinsehen.
constexpr uint16_t kBg = 0x0000;      ///< schwarz
constexpr uint16_t kFg = 0xFFFF;      ///< weiss
constexpr uint16_t kMuted = 0x8410;   ///< grau: Striche, Einheiten, Beschriftung
constexpr uint16_t kGood = 0x07E0;    ///< gruen
constexpr uint16_t kWarn = 0xFD20;    ///< orange
constexpr uint16_t kBad = 0xF800;     ///< rot
constexpr uint16_t kInfo = 0x041F;    ///< blau

/// RGB565 in die drei Kanaele zerlegen - fuer die Vorschau, die in
/// 8 Bit je Kanal schreibt.
constexpr uint8_t red8(uint16_t c) { return static_cast<uint8_t>((c >> 8) & 0xF8); }
constexpr uint8_t green8(uint16_t c) { return static_cast<uint8_t>((c >> 3) & 0xFC); }
constexpr uint8_t blue8(uint16_t c) { return static_cast<uint8_t>((c << 3) & 0xF8); }

}  // namespace layout
}  // namespace wk

// SPDX-License-Identifier: MIT
// Serial console: which characters are commands, and the burst rule.
// =====================================================================
// Console - die Regeln der seriellen Konsole, auf dem Rechner pruefbar
//
// WARUM ES DIESE DATEI GIBT
// Im seriellen Monitor standen Dutzende Statuszeilen mit demselben
// Zeitstempel. Die Konsole beantwortet jedes angenommene Kommando mit
// einer Statuszeile, und am USB-Anschluss haengt nicht nur ein Mensch:
// Der ModemManager eines Linux-Rechners greift ungefragt nach jedem
// neuen seriellen Geraet und schickt AT-Befehlsfolgen hinein. Darin
// stecken Zeichen, die hier Kommandos sind - '+' zum Beispiel. Ein
// offenes Terminal, in das jemand eine Zeile einfuegt, tut dasselbe.
//
// WAS DARAN GEFAEHRLICH IST
// 'g' ist Start. Ein Byte aus einer fremden Quelle darf keinen Motor
// anlaufen lassen. Es bliebe zwar an der Freigabe haengen, die am
// Geraet bestaetigt werden muss - aber sich darauf zu verlassen, dass
// die zweite Sicherung haelt, ist keine Bauweise.
//
// DIE REGEL
// Wer tippt, tippt einzeln. Liegen mehr als kBurstMax Zeichen auf
// einmal im Puffer, ist es kein Tippen, sondern ein Schwall: Dann wird
// der Puffer geleert und NICHTS ausgefuehrt.
//
// Diese Datei steht in lib/core und nicht in main.cpp, damit die Regel
// auf dem Rechner geprueft werden kann - test_console.cpp wirft die
// Sondierungsfolgen des ModemManager dagegen.
// =====================================================================
#pragma once

#include <cstddef>

namespace wk {
namespace console {

/// So viele Zeichen auf einmal gehen noch als Tippen durch.
///
/// Drei, nicht eines: Ein schneller Tipper bringt in den 5 ms eines
/// Schleifendurchlaufs durchaus zwei Zeichen unter, und ein
/// Zeilenende zaehlt mit. Die kuerzeste Sondierung des ModemManager
/// ("AT\r") hat genau drei - sie enthaelt aber kein Kommandozeichen
/// und wird ohnehin stumm verworfen.
constexpr int kBurstMax = 3;

/// Ist das ein Zeichen, das die Konsole als Kommando kennt?
///
/// Alles andere faellt still durch - ohne Statuszeile, ohne Sperre.
/// Die Liste steht hier und in main.cpp nicht noch einmal.
constexpr bool isCommand(int ch) {
  return ch == 's' || ch == 'm' || ch == 'i' || ch == 'e' || ch == 'c' ||
         ch == 'p' || ch == 't' || ch == 'k' || ch == '?' || ch == 'f' ||
         ch == 'd' || ch == 'g' || ch == 'h' || ch == 'x' || ch == 'q' ||
         ch == '+' || ch == '-' || ch == 'y' || ch == 'b' || ch == 'a' || ch == 'r';
}

/// Loest dieses Kommando eine Bewegung aus oder gibt eine Freigabe?
///
/// Nur zur Pruefung und zur Dokumentation: Diese Zeichen sind der
/// Grund fuer die Burst-Regel. Die Konsole selbst unterscheidet nicht
/// danach - sie verwirft einen Schwall vollstaendig.
constexpr bool isMotionCommand(int ch) {
  return ch == 'f' || ch == 'g' || ch == '+' || ch == '-';
}

/// Wuerde diese Zeichenfolge, in einem Rutsch hereingeworfen, ein
/// Kommando ausfuehren?
///
/// Bildet nach, was handleConsole() tut: Ein Schwall ueber kBurstMax
/// wird vollstaendig verworfen; was kuerzer ist, wird Zeichen fuer
/// Zeichen abgearbeitet.
inline bool burstWouldExecute(const char* text, std::size_t len) {
  if (text == nullptr) return false;
  if (static_cast<int>(len) > kBurstMax) return false;
  for (std::size_t i = 0; i < len; ++i) {
    if (isCommand(static_cast<unsigned char>(text[i]))) return true;
  }
  return false;
}

}  // namespace console
}  // namespace wk

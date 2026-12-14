// SPDX-License-Identifier: MIT
// What the panel shows: status, value lines, pages, prompt.
// =====================================================================
// DisplayModel - was auf der Anzeige am Steuerkasten steht
//
// Konzept: docs/Display-Konzept.md.
//
// Diese Klasse rechnet aus Reglerzustand, Freigabe, Messwerten und
// Konfiguration aus, WAS angezeigt wird: Statuszeile, Werteliste,
// Nachfrage, Zustandsfarbe. Sie zeichnet nichts.
//
// WARUM GETRENNT VOM ZEICHNEN
// Zwei Gruende, beide praktisch:
//
// 1. So laesst sich der Inhalt auf dem Rechner pruefen. Die
//    Entscheidung, ob bei fehlendem Sensor "-" oder "0" dasteht, ist
//    wichtiger als jede Schriftgroesse - und ein Fehler darin faellt am
//    Geraet erst auf, wenn jemand die 0 fuer eine Messung haelt.
//
// 2. Welcher Anzeigebaustein verbaut ist (ILI9486 oder ST7796S) und ob
//    der Touch resistiv oder kapazitiv ist, steht noch nicht fest. Was
//    angezeigt wird, haengt davon nicht ab.
//
// DIE WICHTIGSTE REGEL
// Was nicht gemessen wird, steht als "-" da, nicht als 0. In Stufe 1
// gibt es keine Drehzahl, keinen Strom, keine Temperatur. Eine 0 an
// diesen Stellen waere keine fehlende Angabe, sondern eine falsche.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "Config.h"
#include "DisplayLayout.h"
#include "FanController.h"
#include "ReleaseGate.h"
#include "Types.h"

namespace wk {

/// Farbe der RGB-LED. Nicht als RGB-Wert, damit die Zuordnung an einer
/// Stelle steht und auf dem Rechner geprueft werden kann.
enum class StatusColor : uint8_t {
  Off = 0,
  White,    ///< KEIN AUFTRAG - Steuerung laeuft, nichts angefordert
  Blue,     ///< ANFORDERUNG - wartet auf Bestaetigung am Geraet
  Green,    ///< BEREIT oder LAEUFT
  Yellow,   ///< BESTAETIGEN oder FAEHRT HERUNTER
  Red,      ///< STOERUNG
};

const char* toString(StatusColor c);

/// Eine Zeile der Werteliste.
struct ValueLine {
  std::string key;    ///< Kennung, z. B. "thr" - auch die Kennung in der
                      ///< Konfiguration
  std::string label;  ///< Beschriftung, z. B. "Gas"
  std::string value;  ///< formatierter Wert oder "-"
  std::string unit;   ///< Einheit, leer wenn keine
  bool measured = true;   ///< false: gibt es in dieser Ausbaustufe nicht
};

/// Alles, was ein Bild braucht.
struct Screen {
  // --- Statuszeile ---
  std::string status;        ///< "LAEUFT", "KEIN AUFTRAG", ...
  std::string detail;        ///< Zusatz, z. B. Restzeit oder Fehlertext
  bool is_fault = false;     ///< Statuszeile rot
  StatusColor color = StatusColor::Off;

  // --- Nachfrage (blinkendes Dialogfeld) ---
  bool prompt = false;
  bool prompt_reconfirm = false;
  std::string prompt_title;  ///< "Freigabe anfordern"
  /// Wer angefordert hat - eigene Zeile, nicht an den Titel geklebt.
  /// In einer Zeile wurde daraus "Freigabe anfordern von Geraet
  /// 192.168.1.42", und das ragte ueber den Rand des Dialogfelds
  /// hinaus. Aufgefallen ist das an der Vorschau
  /// (test/display_preview.sh), nicht am Geraet.
  std::string prompt_who;
  std::string prompt_detail; ///< "noch 23 s"

  /// Kurzform des Berstgefahr-Hinweises, zwei Zeilen zu je hoechstens
  /// kPromptMaxChars Zeichen.
  ///
  /// Warum so kurz: Der volle Hinweis hat 230 Zeichen. In das
  /// Dialogfeld passen zwei Zeilen zu 31. Den vollen Text in winziger
  /// Schrift hineinzuquetschen hiesse, ihn unlesbar zu machen - und
  /// einen Hinweis, den niemand liest, haette man auch weglassen
  /// koennen. Die lange Fassung steht in der Oberflaeche, wo sie
  /// hinpasst und wo sie beim Anfordern bestaetigt wird. Hier steht
  /// das, was jemand im Vorbeigehen noch aufnimmt.
  std::string prompt_hazard1;
  std::string prompt_hazard2;
  uint32_t prompt_seconds = 0;
  bool blink_on = false;     ///< aktueller Blinkzustand

  // --- Werteliste ---
  std::vector<ValueLine> values;
  int page = 0;              ///< angezeigte Seite, von 0
  int pages = 1;             ///< wie viele es gibt
};

/// Alles, was die Anzeige von aussen braucht.
struct DisplayInput {
  ControllerStatus ctrl{};
  SensorSnapshot sensors{};
  ReleaseState release = ReleaseState::NoJob;
  ReleasePrompt prompt{};
  /// Restzeit der laufenden Freigabefrist (ReleaseGate::remainingMs).
  /// Steht getrennt von `prompt`, weil es auch eine Frist OHNE
  /// Nachfrage gibt: die Minute im Stillstand, in der angefahren
  /// werden muss.
  uint32_t release_remaining_s = 0;
  uint32_t uptime_s = 0;
  uint32_t run_seconds = 0;     ///< Laufzeit des aktuellen Laufs
  std::string boot_cause;       ///< Klartext des letzten Startgrunds
  uint32_t restarts = 0;
  bool wifi_connected = false;
  int wifi_clients = 0;
  std::string wifi_ip;
  float energy_wh = -1.0f;      ///< negativ = nicht vorhanden
  float tunnel_mps = -1.0f;     ///< vom Messrechner, negativ = keine Angabe
  bool simulating = false;
};

/// Wie viele Werte auf eine Seite passen. Bei 480 x 320 und der
/// gewaehlten Schrift bleiben unter der Statuszeile rund 250 px; eine
/// Zeile ist 28 px hoch, also neun Zeilen. Acht, damit unten Luft fuer
/// die Seitenpunkte bleibt.
constexpr int kLinesPerPage = 8;

/// Kuerzt Text auf `max_chars` Zeichen und haengt bei Bedarf "..."
/// an. Zaehlt Zeichen, nicht Bytes - sonst zerschnitte es ein
/// Mehrbytezeichen in der Mitte, und auf der Anzeige stuende ein
/// Kaestchen.
std::string ellipsize(const std::string& text, std::size_t max_chars);

using layout::kPromptMaxChars;

class DisplayModel {
 public:
  explicit DisplayModel(const Config& cfg) : cfg_(&cfg) {}

  /// Baut das Bild. `t_ms` nur fuer das Blinken.
  Screen build(const DisplayInput& in, uint32_t t_ms) const;

  /// Seite weiterblaettern (Wischen). Bleibt stehen, wenn es keine
  /// weitere gibt - ein Wisch ins Leere soll nicht zur ersten Seite
  /// zurueckspringen, sonst verliert man beim Lesen die Orientierung.
  void nextPage(int count);
  void prevPage();
  int page() const { return page_; }
  void setPage(int p) { page_ = (p < 0) ? 0 : p; }

  /// Alle Werte, die diese Ausbaustufe ueberhaupt kennt, in der
  /// eingebauten Reihenfolge. Fuer die Auswahlliste in der
  /// Weboberflaeche.
  static std::vector<std::string> allKeys();
  static const char* labelFor(const std::string& key);

 private:
  ValueLine lineFor(const std::string& key, const DisplayInput& in) const;

  const Config* cfg_;
  mutable int page_ = 0;
};

}  // namespace wk

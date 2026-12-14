// SPDX-License-Identifier: MIT
// First-boot credentials: random passwords instead of a shared default.
// =====================================================================
// Zugangsdaten beim ersten Start.
//
// Bis zur Veroeffentlichung stand hier ein Standardpasswort
// ("windkanal24"). Fuer ein Einzelstueck war das vertretbar. Fuer ein
// Projekt zum Nachbauen ist es das nicht: Ein Standardpasswort, das im
// Quelltext auf GitHub steht, ist dasselbe wie gar keines. Wer ein
// Nachbaugeraet im WLAN findet, kennt sein Passwort - und darf damit
// einen Motor starten.
//
// Deshalb wuerfelt jedes Geraet beim ersten Start seine eigenen
// Passwoerter und zeigt sie auf der seriellen Konsole und auf der
// Anzeige. Der erste Anmeldevorgang verlangt eine Aenderung.
//
// Warum die Passwoerter lesbar sein muessen:
// Sie werden von einer seriellen Konsole oder einem 4-Zoll-Display
// abgelesen und auf einem Handy eingetippt. Ein Passwort aus
// Zufallsbytes waere sicherer und wuerde doch das Gegenteil bewirken -
// es wuerde abgeschrieben, falsch eingetippt, und am Ende klebte ein
// Zettel mit "windkanal24" am Kasten. Also: kleine Buchstaben und
// Ziffern ohne verwechselbare Zeichen, in Vierergruppen.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

namespace credentials {

/// Quelle fuer Zufall. Auf dem Geraet `esp_random`, im Test ein
/// vorhersagbarer Zaehler - sonst liesse sich nichts pruefen.
using RandomFn = uint32_t (*)();

/// Zeichenvorrat: kleine Buchstaben und Ziffern OHNE die Zeichen, die
/// man beim Abschreiben verwechselt.
///
/// Weggelassen: i, l, o (gegen 1 und 0), 0, 1.
/// Nicht weggelassen, obwohl man es erwartet: b und 6 sowie g und 9 -
/// die sind in jeder Schrift, die auf einem Display oder in einer
/// Konsole laeuft, deutlich verschieden. Grossbuchstaben fehlen ganz:
/// Die Umschalttaste auf einem Handy ist der haeufigste Tippfehler,
/// und die Laenge gleicht den kleineren Vorrat mehr als aus.
constexpr const char* kAlphabet = "abcdefghjkmnpqrstuvwxyz23456789";
constexpr unsigned kAlphabetSize = 31;

/// Laenge in Zeichen, ohne die Trenner.
/// 12 Zeichen aus 31 sind rund 59 Bit - fuer ein Geraet im eigenen
/// WLAN, das Anmeldeversuche nach fuenf Fehlversuchen sperrt, mehr als
/// genug. WPA2 verlangt mindestens 8 Zeichen; mit den Trennern sind es
/// hier 14, also sicher darueber.
constexpr unsigned kPasswordChars = 12;

/// Nach je vier Zeichen ein Bindestrich: "abcd-efgh-jkmn".
/// Der Bindestrich gehoert zum Passwort und muss mit eingegeben
/// werden. Er traegt nichts zur Staerke bei, aber viel zum richtigen
/// Abschreiben - und 14 Zeichen in drei Gruppen liest man einmal und
/// tippt sie richtig, 12 am Stueck nicht.
constexpr unsigned kGroupSize = 4;
constexpr char kGroupSeparator = '-';

/// Wuerfelt ein Passwort.
///
/// Gleichverteilt durch Verwerfen: `rnd() % 31` waere um 4 von 2^32
/// verzerrt, also praktisch nichts - aber "praktisch nichts" ist bei
/// Zufall fuer Passwoerter die falsche Antwort, und das Verwerfen
/// kostet nichts.
std::string randomPassword(RandomFn rnd, unsigned chars = kPasswordChars);

/// Sind alle Zeichen aus dem Vorrat und die Trenner an ihrem Platz?
/// Dient dem Test und der Pruefung geladener Konfigurationen.
bool looksGenerated(const std::string& password);

/// Taugt das Passwort, das jemand neu setzen will?
///
/// Absichtlich knapp gehalten: Mindestlaenge und ein paar Woerter, die
/// erfahrungsgemaess jeder zuerst probiert. Eine lange Sperrliste oder
/// Regeln nach Art von "ein Sonderzeichen" erzeugen erwiesenermassen
/// schlechtere Passwoerter, nicht bessere.
struct PasswordCheck {
  bool ok = true;
  const char* reason_de = "";
  const char* reason_en = "";
};
PasswordCheck checkNewPassword(const std::string& password);

/// Mindestlaenge fuer ein selbst gesetztes Passwort.
constexpr unsigned kMinUserPasswordLength = 8;

/// Alle drei Passwoerter eines frischen Geraets.
struct Initial {
  std::string ui;
  std::string ap;
  std::string ota;
};

/// Wuerfelt die Passwoerter, die beim ersten Start fehlen.
///
/// `had_*` sagt, was schon gesetzt war - ein Geraet, das nur sein
/// OTA-Passwort verloren hat, soll nicht auch ein neues
/// Anmeldepasswort bekommen.
Initial makeInitial(RandomFn rnd, bool need_ui, bool need_ap, bool need_ota);

}  // namespace credentials

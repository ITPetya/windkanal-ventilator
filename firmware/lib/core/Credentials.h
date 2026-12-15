// SPDX-License-Identifier: MIT
// Default passwords for a device that has to be usable before it is secure.
// =====================================================================
// Zugangsdaten.
//
// Dieses Projekt hatte drei Zustaende:
//
//  1. Standardpasswoerter im Quelltext ("windkanal", "windkanal24").
//  2. Vor der Veroeffentlichung: jedes Geraet wuerfelt beim ersten
//     Start seine eigenen und verlangt beim ersten Anmelden eine
//     Aenderung, bevor es irgendetwas tut.
//  3. Wieder Standardpasswoerter, mit einem Hinweis in der
//     Oberflaeche.
//
// Warum zurueck? Stufe 2 war in der Theorie richtig und in der Praxis
// unbrauchbar. Wer die Firmware aufspielt, loescht dabei die
// Konfiguration; das Geraet wuerfelt ein neues Passwort, das nur auf
// der seriellen Konsole steht. Wer die Konsole in dem Moment nicht
// offen hatte, kommt nicht mehr hinein - und der Zwangsdialog laesst
// ihn auch nicht weiter. Aus einer Sicherheitsmassnahme wurde eine
// Tuerverriegelung von innen.
//
// Die Abwaegung dahinter:
//
//   Das Geraet haengt an einem eigenen Zugangspunkt oder in einem
//   privaten WLAN. Wer in Funkreichweite ist, steht neben dem
//   Ventilator und kann den netzseitigen Not-Aus-Zwischenstecker
//   ziehen. Der Schutz vor dem Nachbarn im selben WLAN ist also
//   schwaecher als der Schutz davor, dass der Betreiber bei laufendem
//   Geraet nicht an die Oberflaeche kommt.
//
//   Wer das Geraet ausserhalb dieser Lage betreibt, aendert das
//   Passwort - die Oberflaeche sagt es, die Anleitung sagt es, und
//   geaendert ist es in zehn Sekunden.
//
// Was von Stufe 2 bleibt:
//   - Das OTA-Passwort wird weiterhin gewuerfelt. Es wird nicht
//     eingetippt, sondern steht in der Konfiguration; ein
//     Standardwert haette hier nur Nachteile.
//   - randomPassword() und looksGenerated() bleiben: das erste fuer
//     OTA, das zweite, um gewuerfelte Altbestaende zu erkennen und
//     beim Start auf den Standardwert zurueckzusetzen.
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
/// Nur noch zwei Bedingungen: mindestens acht Zeichen, und nicht
/// ausschliesslich Leerraum.
///
/// Die Sperrliste naheliegender Woerter ist weg. Sie verbot unter
/// anderem "windkanal" - also genau den Standardwert, den jemand nach
/// einem Fehlversuch wieder einstellen wollte, und das wortlos, weil
/// die Fehlermeldung im Zwangsdialog nicht zu sehen war. Lange
/// Sperrlisten und Regeln nach Art von "ein Sonderzeichen" erzeugen
/// ohnehin erwiesenermassen schlechtere Passwoerter, nicht bessere.
/// Die Laenge bleibt, weil WPA2 sie verlangt.
struct PasswordCheck {
  bool ok = true;
  const char* reason_de = "";
  const char* reason_en = "";
};
PasswordCheck checkNewPassword(const std::string& password);

/// Mindestlaenge fuer ein selbst gesetztes Passwort.
constexpr unsigned kMinUserPasswordLength = 8;

/// Standardpasswort der Oberflaeche.
///
/// Neun Zeichen, also ueber der Mindestlaenge, und es laesst sich
/// ansagen, ohne es zu buchstabieren.
constexpr const char* kDefaultUiPassword = "windkanal";

/// Standardpasswort des eigenen Zugangspunkts.
///
/// Elf Zeichen - WPA2 verlangt mindestens acht, sonst nimmt der
/// Zugangspunkt das Passwort gar nicht erst an.
constexpr const char* kDefaultApPassword = "windkanal24";

/// Alle drei Passwoerter eines frischen Geraets.
struct Initial {
  std::string ui;
  std::string ap;
  std::string ota;
};

/// Setzt die Passwoerter, die beim ersten Start fehlen.
///
/// Oberflaeche und Zugangspunkt bekommen den Standardwert, OTA bekommt
/// einen gewuerfelten. `need_*` sagt, was fehlt - ein Geraet, das nur
/// sein OTA-Passwort verloren hat, soll nicht auch ein neues
/// Anmeldepasswort bekommen.
Initial makeInitial(RandomFn rnd, bool need_ui, bool need_ap, bool need_ota);

}  // namespace credentials

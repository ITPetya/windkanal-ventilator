// SPDX-License-Identifier: MIT
// Project identity and version - the single place that names this project.
#pragma once

#include <string>

/// Projektkennung an EINER Stelle.
///
/// Name, Geraetename, Titel der Oberflaeche und Version stehen hier und
/// sonst nirgends. Wer das Projekt nachbaut und umbenennen will, aendert
/// diese Datei (oder uebersetzt mit `-DWK_PROJECT_NAME=...`) und ist
/// fertig - er muss nicht durch Oberflaeche, mDNS-Namen, Anzeige und
/// Dokumentation suchen.
///
/// Warum nicht in die Konfigurationsdatei: Der Geraetename darf dort
/// stehen und tut es auch (`net.hostname`, `net.ap_ssid`); die Vorgaben
/// dafuer kommen aber von hier. Die Versionsnummer gehoert dagegen fest
/// in die Firmware. Eine Version, die sich per JSON aendern laesst, ist
/// keine Version mehr, sondern eine Behauptung - und beim Suchen eines
/// Fehlers waere sie die erste falsche Spur.

// --- Von aussen ueberschreibbar (platformio.ini: -DWK_PROJECT_NAME=...) --
#ifndef WK_PROJECT_NAME
#define WK_PROJECT_NAME "Windkanal-Ventilator"
#endif
#ifndef WK_PROJECT_NAME_EN
#define WK_PROJECT_NAME_EN "Wind Tunnel Fan"
#endif
#ifndef WK_DEVICE_NAME
#define WK_DEVICE_NAME "windkanal"
#endif
#ifndef WK_VERSION
#define WK_VERSION "0.9.0-beta"
#endif
#ifndef WK_PROJECT_URL
#define WK_PROJECT_URL "https://github.com/windkanal-ventilator/windkanal-ventilator"
#endif

namespace project {

/// Anzeigename, deutsch. Oberflaeche, Anzeige, serielle Konsole.
inline const char* name() { return WK_PROJECT_NAME; }

/// Anzeigename, englisch.
inline const char* nameEn() { return WK_PROJECT_NAME_EN; }

/// Geraetename: mDNS-Hostname und Grundlage des Access-Point-Namens.
/// Kleinbuchstaben, keine Leerzeichen - das verlangt mDNS.
inline const char* deviceName() { return WK_DEVICE_NAME; }

/// Vorgabe fuer den Namen des eigenen Zugangspunkts.
inline const char* apSsidDefault() { return WK_PROJECT_NAME; }

/// Version der Firmware.
inline const char* version() { return WK_VERSION; }

/// Wo das Projekt liegt. Steht in der Oberflaeche und im Lizenzhinweis.
inline const char* url() { return WK_PROJECT_URL; }

/// Lizenz der Firmware. Konstruktion und Dokumentation stehen unter
/// CC BY-SA 4.0 - das ist nicht dasselbe und steht deshalb getrennt
/// in den LICENSE-Dateien.
inline const char* license() { return "MIT"; }

/// Ist das eine Vorabversion?
///
/// Nicht aus der Versionsnummer geraten, sondern danebengeschrieben:
/// Die Oberflaeche und die Anzeige tragen davon ein Kennzeichen, und
/// das soll nicht daran haengen, ob jemand den Bindestrich in
/// "0.9.0-beta" richtig trifft.
inline bool isBeta() { return true; }

/// Kennzeichen fuer Oberflaeche und Anzeige, oder leer.
inline const char* betaTag() { return isBeta() ? "BETA" : ""; }

/// Was die Vorabversion bedeutet - einmal formuliert, damit es in
/// Oberflaeche, Anzeige und Dokumentation gleich lautet.
inline const char* betaNoticeDe() {
  return "Vorabversion: Diese Steuerung ist erprobt, aber nicht "
         "abgenommen. Niemals unbeaufsichtigt betreiben.";
}
inline const char* betaNoticeEn() {
  return "Pre-release: this controller has been tested, but not "
         "certified. Never operate it unattended.";
}

}  // namespace project

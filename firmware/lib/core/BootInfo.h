// SPDX-License-Identifier: MIT
// Reset reason, boot id and restart counter - restart diagnosis.
// =====================================================================
// Startdiagnose: Warum lief der ESP32 neu an?
//
// Anlass (beobachtet beim ersten Motorlauf ohne Laufrad): Die Sitzung
// der Weboberflaeche lief alle paar Sekunden ab, dazu Meldungen "kein
// Lebenszeichen". Eine Anmeldung gilt 12 Stunden - wenn sie nach
// Sekunden weg ist, ist nicht die Sitzung abgelaufen, sondern der
// ESP32 neu gestartet; die Sitzungen liegen im RAM und sind damit fort.
//
// Die wahrscheinlichste Ursache beim Motoranlauf ist ein
// Spannungseinbruch (Brownout). Diese Datei macht den Unterschied
// sichtbar, statt ihn raten zu lassen:
//
//   * Der Startgrund kommt aus esp_reset_reason() und steht im
//     Ereignisprotokoll, in der Statusanzeige und auf der Konsole.
//   * Ein Zaehler im NVS sagt, wie oft seit dem letzten ECHTEN
//     Einschalten neu gestartet wurde. Nach Netz-Aus faengt er bei
//     null an, ein Brownout-Karussell zaehlt hoch.
//   * Eine Boot-Kennung (Zufallszahl je Start) laesst die Oberflaeche
//     einen Neustart erkennen, ohne auf die Laufzeit zu schliessen.
//
// Die Zuordnung der Zahlenwerte ist hier als freie Funktion abgelegt
// und nicht in einem #include <esp_system.h> vergraben, damit sie auf
// dem Rechner pruefbar ist.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

namespace wk {

/// Startgrund, unabhaengig von der ESP-IDF.
enum class ResetCause {
  Unknown = 0,
  PowerOn,       ///< Spannung angelegt - der normale Fall
  ExternalPin,   ///< Reset-Pin (beim ESP32 nicht belegt)
  Software,      ///< esp_restart(), z. B. nach OTA oder ueber die Oberflaeche
  Panic,         ///< Ausnahme im Programm (Absturz)
  InterruptWdt,  ///< Interrupt-Wachhund
  TaskWdt,       ///< Task-Wachhund
  OtherWdt,      ///< sonstiger Wachhund
  DeepSleep,     ///< Aufwachen aus dem Tiefschlaf (hier nicht benutzt)
  Brownout,      ///< Spannungseinbruch - der Verdaechtige beim Motoranlauf
  Sdio
};

/// Zuordnung der Werte aus `esp_reset_reason()` (ESP-IDF
/// `esp_reset_reason_t`, 0 bis 10 in dieser Reihenfolge).
ResetCause resetCauseFromEsp(int esp_reset_reason);

/// Kurzkennung fuer API und Protokoll, z. B. "brownout".
const char* resetCauseCode(ResetCause c);

/// Klartext fuer Anzeige und Protokoll.
const char* resetCauseText(ResetCause c);

/// true, wenn der Grund auf einen Fehler hindeutet und nicht auf
/// normales Ein- oder Umschalten. Nur diese Gruende rechtfertigen einen
/// Warneintrag; ein Einschalten ist keine Stoerung.
bool resetCauseIsSuspicious(ResetCause c);

/// Was beim Start einmal ermittelt und danach nur noch gelesen wird.
struct BootInfo {
  ResetCause cause = ResetCause::Unknown;

  /// Zufallszahl, bei jedem Start neu. Die Oberflaeche erkennt daran
  /// einen Neustart auch dann, wenn sie die Laufzeit gerade nicht
  /// vergleichen kann (erste Verbindung, Seite neu geladen).
  uint32_t boot_id = 0;

  /// Neustarts seit dem letzten Einschalten (aus dem NVS).
  /// 0 = dies ist der erste Start nach dem Einschalten.
  uint32_t restarts_since_power_on = 0;

  const char* code() const { return resetCauseCode(cause); }
  const char* text() const { return resetCauseText(cause); }
  bool suspicious() const { return resetCauseIsSuspicious(cause); }

  /// Zeile fuer Protokoll und Konsole.
  std::string summary() const;

  /// Wie der Zaehler nach diesem Start weiterzufuehren ist.
  /// Beim Einschalten faengt er bei 0 an, sonst zaehlt er hoch. So
  /// unterscheidet sich "einmal eingeschaltet" von "zum sechsten Mal
  /// neu gestartet, ohne dass jemand den Schalter angefasst hat".
  static uint32_t nextCounter(ResetCause cause, uint32_t stored);

  /// Deutet die Lage auf ein Versorgungsproblem hin? Das ist der Fall,
  /// wenn dieser Start ein Brownout war oder wenn es seit dem
  /// Einschalten schon mehrere Neustarts gab.
  bool looksLikeSupplyProblem() const {
    return cause == ResetCause::Brownout || restarts_since_power_on >= 2;
  }
};

}  // namespace wk

// SPDX-License-Identifier: MIT
// Optional guard interlock input (containment, inlet and outlet guards).
// =====================================================================
// Schutzeinrichtungen: montiert oder nicht?
//
// Gedacht fuer eine Reihenschaltung von Reedkontakten an Containment-
// blech und Schutzgittern. Alle geschlossen heisst: alles montiert.
//
// **Vorgabe: abgeschaltet.** In Stufe 1 gibt es die Kontakte nicht, und
// ein Eingang, der nicht angeschlossen ist, darf nichts sperren -
// sonst faehrt der vorhandene Aufbau nach diesem Update nicht mehr.
// Wer die Kontakte nachruestet, schaltet den Eingang in der
// Konfiguration ein und hat dann die Sperre.
//
// Was dieser Baustein ausdruecklich NICHT ist: ein Not-Aus. Der
// Not-Aus ist der netzseitige Zwischenstecker und bleibt es. Reed-
// kontakte an einem GPIO sind eine Verriegelung, kein Sicherheits-
// schalter nach Norm - sie koennen kleben, und die Firmware, die sie
// abfragt, kann abstuerzen. Deshalb faehrt ein offener Kontakt den
// Ventilator mit der normalen Rampe herunter und loest keine
// Notbremsung aus: Eine Notbremsung bei einem klebenden Kontakt waere
// haeufiger als der Fall, fuer den sie gedacht ist.
// =====================================================================
#pragma once

#include <cstdint>

namespace wk {

/// Einstellungen des Eingangs.
struct GuardConfig {
  /// Vorgabe aus. Siehe oben.
  bool enabled = false;

  /// Welcher Pegel "montiert" bedeutet.
  ///
  /// true (Vorgabe): Kontakte in Reihe nach Masse, Eingang mit
  /// Pull-up. Geschlossen = LOW = montiert. Das ist die richtige
  /// Richtung: Ein gerissenes Kabel, ein abgezogener Stecker und ein
  /// offener Kontakt sehen gleich aus, und alle drei heissen "nicht
  /// montiert".
  bool closed_means_mounted = true;

  /// Wie lange "offen" anliegen muss, bevor es gilt.
  ///
  /// Reedkontakte prellen, und eine Leitung quer durch einen Kasten mit
  /// einem ESC hat Stoerungen drauf. 150 ms sind lang genug, um beides
  /// zu ueberstehen, und kurz genug, dass niemand in der Zeit in den
  /// Rotor fasst - dafuer ist ohnehin nicht die Firmware zustaendig,
  /// sondern das Blech.
  uint32_t open_confirm_ms = 150;

  /// Wie lange "geschlossen" anliegen muss, bevor wieder freigegeben
  /// werden darf.
  ///
  /// Deutlich laenger als umgekehrt, und das mit Absicht: Ein
  /// wackelnder Kontakt soll nicht zwischen "gesperrt" und "frei"
  /// flattern. In die sichere Richtung schnell, in die unsichere
  /// langsam.
  uint32_t close_confirm_ms = 1000;
};

/// Zustand des Eingangs, entprellt.
class GuardInput {
 public:
  void begin(const GuardConfig& cfg, uint32_t now_ms);

  /// Rohwert vom Pin (oder aus dem Test). `closed` ist der elektrische
  /// Zustand der Kontaktkette, nicht schon die Deutung.
  void setRaw(bool closed, uint32_t now_ms);

  /// Kein Rohwert mehr gekommen - der Eingang wird nicht gelesen.
  /// Zaehlt wie "nicht montiert", solange der Eingang eingeschaltet
  /// ist: Ein Eingang, von dem nichts kommt, ist kein Nachweis.
  void noteStale(uint32_t now_ms);

  void setConfig(const GuardConfig& cfg);
  const GuardConfig& config() const { return cfg_; }

  /// Darf gefahren werden?
  ///
  /// Abgeschalteter Eingang heisst true - dann traegt der Aufbau die
  /// Verantwortung, nicht die Firmware, und das steht so in der
  /// Dokumentation.
  bool mounted() const;

  /// Nur fuer die Anzeige: Was der Eingang gerade sieht, unabhaengig
  /// davon, ob er eingeschaltet ist.
  bool rawClosed() const { return raw_closed_; }
  bool enabled() const { return cfg_.enabled; }

  /// Hat sich etwas geaendert, das ins Protokoll gehoert?
  struct Note {
    bool valid = false;
    bool warn = false;
    const char* code = "";
    const char* text_de = "";
    const char* text_en = "";
  };
  Note takeNote();

 private:
  GuardConfig cfg_{};
  bool raw_closed_ = false;
  bool stable_mounted_ = false;
  bool have_reading_ = false;
  uint32_t since_ms_ = 0;
  bool pending_ = false;        ///< Rohwert weicht vom stabilen ab
  Note note_{};
  void setNote(bool warn, const char* code, const char* de, const char* en);
};

}  // namespace wk

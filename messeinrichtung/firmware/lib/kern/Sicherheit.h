// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Ueberwachung im Knoten. Was hier entschieden wird, muss in
// Millisekunden wirken und darf nicht am Messrechner oder am Netz
// haengen. Alles, was warten kann, entscheidet der Messrechner.
//
// Der Not-Aus des Ventilators ist davon unberuehrt: er bleibt der
// Zwischenstecker (Konzept 10.3). Der Knoten schaltet nur seine beiden
// Schrittmotoren ab und meldet.
#pragma once

#include <cstdint>

#include "Festwerte.h"
#include "Zellen.h"

namespace kern {

// Bits, die in jedem Datensatz mitlaufen (Konzept 10.4: Flags je Punkt).
enum Flagge : uint16_t {
  F_KEINE            = 0,
  F_BERUEHRUNG_SCHEIBE = 1u << 0,  // Endscheibe an der Tasche
  F_BERUEHRUNG_SONDE   = 1u << 1,  // Traversenarm an Wand oder Profil
  F_ZELLE_WARNUNG      = 1u << 2,  // >= 60 % des Messbereichs
  F_ZELLE_UEBERLAST    = 1u << 3,  // >= 80 %, Abbruch
  F_FENSTER_OFFEN      = 1u << 4,
  F_GEBER_UNPLAUSIBEL  = 1u << 5,  // Geber gegen Schrittzaehler
  F_GEBER_STILL        = 1u << 6,  // keine Antwort vom AS5048A
  F_REFERENZ_FEHLT     = 1u << 7,  // noch nie referenziert
  F_ENDLAGE_ALPHA      = 1u << 8,
  F_ENDLAGE_TRAVERSE   = 1u << 9,
  F_DRUCK_FEHLT        = 1u << 10, // Drucksensor antwortet nicht
  F_UMWELT_FEHLT       = 1u << 11, // BME280 antwortet nicht
};

struct Eingaenge {
  bool beruehrung_scheibe = false;  // entprellt
  bool beruehrung_sonde = false;
  bool fenster_offen = false;
  bool referenziert = false;
  bool geber_antwortet = true;
  bool geber_plausibel = true;
  bool druck_da = true;
  bool umwelt_da = true;
  double alpha_grad = 0.0;
  double traverse_mm = 0.0;
  Zellenwerte zellen;
};

struct Urteil {
  uint16_t flaggen = F_KEINE;
  bool motoren_sperren = false;   // Treiber stromlos schalten
  bool messung_ungueltig = false; // Punkt als ungueltig kennzeichnen
};

inline Urteil bewerten(const Eingaenge& e) {
  Urteil u;
  if (e.beruehrung_scheibe) u.flaggen |= F_BERUEHRUNG_SCHEIBE;
  if (e.beruehrung_sonde) u.flaggen |= F_BERUEHRUNG_SONDE;
  if (e.zellen.nahe_grenze) u.flaggen |= F_ZELLE_WARNUNG;
  if (e.zellen.ueberlast) u.flaggen |= F_ZELLE_UEBERLAST;
  if (e.fenster_offen) u.flaggen |= F_FENSTER_OFFEN;
  if (!e.geber_antwortet) u.flaggen |= F_GEBER_STILL;
  if (!e.geber_plausibel) u.flaggen |= F_GEBER_UNPLAUSIBEL;
  if (!e.referenziert) u.flaggen |= F_REFERENZ_FEHLT;
  if (!e.druck_da) u.flaggen |= F_DRUCK_FEHLT;
  if (!e.umwelt_da) u.flaggen |= F_UMWELT_FEHLT;
  if (e.alpha_grad <= ALPHA_MIN_GRAD || e.alpha_grad >= ALPHA_MAX_GRAD)
    u.flaggen |= F_ENDLAGE_ALPHA;
  if (e.traverse_mm <= -TRAVERSE_MAX_MM || e.traverse_mm >= TRAVERSE_MAX_MM)
    u.flaggen |= F_ENDLAGE_TRAVERSE;

  // Fahren wird gesperrt, sobald die Lage unbekannt oder gefaehrlich ist.
  // Das Fenster sperrt ausdruecklich auch das Fahren: wer die Hand in der
  // Messstrecke hat, soll den Winkelantrieb nicht an den Finger bekommen.
  u.motoren_sperren =
      (u.flaggen & (F_ZELLE_UEBERLAST | F_FENSTER_OFFEN | F_GEBER_STILL |
                    F_GEBER_UNPLAUSIBEL | F_ENDLAGE_ALPHA |
                    F_ENDLAGE_TRAVERSE)) != 0;
  // Ungueltig ist der Punkt, wenn der Kraftfluss nicht mehr nur ueber die
  // Zellen laeuft oder die Zellen am Anschlag sind (Konzept 4.4).
  u.messung_ungueltig =
      (u.flaggen & (F_BERUEHRUNG_SCHEIBE | F_BERUEHRUNG_SONDE |
                    F_ZELLE_UEBERLAST | F_GEBER_UNPLAUSIBEL |
                    F_GEBER_STILL)) != 0;
  return u;
}

// Darf die Achse in diese Richtung fahren? Verhindert, dass eine
// Endlage mit sich selbst blockiert: aus der Endlage heraus geht es.
inline bool fahrt_erlaubt(const Urteil& u, double lage, double ziel,
                          double min_wert, double max_wert) {
  if (u.motoren_sperren) {
    const bool nur_endlage =
        (u.flaggen & ~(F_ENDLAGE_ALPHA | F_ENDLAGE_TRAVERSE |
                       F_ZELLE_WARNUNG | F_BERUEHRUNG_SCHEIBE |
                       F_BERUEHRUNG_SONDE | F_REFERENZ_FEHLT |
                       F_DRUCK_FEHLT | F_UMWELT_FEHLT)) == 0;
    if (!nur_endlage) return false;
    // In der Endlage nur noch zurueck in den erlaubten Bereich.
    if (lage >= max_wert && ziel >= lage) return false;
    if (lage <= min_wert && ziel <= lage) return false;
  }
  return ziel >= min_wert && ziel <= max_wert;
}

}  // namespace kern

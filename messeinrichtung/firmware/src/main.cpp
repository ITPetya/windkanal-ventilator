// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Messknoten der Messeinrichtung: ESP32-DevKitC V4.
//
// Aufgabe: drei Waegezellen, drei Differenzdrucksensoren, Umgebungs-
// sensor, Absolutgeber, zwei Schrittmotoren, Endschalter,
// Fensterschalter und Beruehrungserkennung. Der Knoten rechnet nichts in
// Beiwerte um; er liefert Rohwerte, Lage und Zustand an den Messrechner
// (Protokoll: lib/kern/Protokoll.h).
//
// Der Not-Aus des Ventilators ist nicht Sache des Knotens und bleibt der
// Zwischenstecker (Konzept 10.3). Was der Knoten selbst abschalten kann,
// sind seine beiden Schrittmotoren.
//
// Aufbau der Schleife: nicht blockierend. Jede Fahrt wird Schritt fuer
// Schritt in `bedienen()` gesetzt, waehrend die Zellen weiterlaufen.
// Blockierende Fahrten waren der erste Entwurf und waren falsch: der
// Messrechner braucht waehrend einer Fahrt weiter Datensaetze, sonst
// sieht er eine Beruehrung erst, wenn die Fahrt vorbei ist.

#include <Arduino.h>

#include "Entprellung.h"
#include "Festwerte.h"
#include "Mittelwert.h"
#include "Protokoll.h"
#include "Sicherheit.h"
#include "Winkelgeber.h"
#include "Zellen.h"
#include "hal/Achse.h"
#include "hal/As5048a.h"
#include "hal/Hx711.h"
#include "hal/I2cSensoren.h"
#include "hal/Pins.h"

namespace {

constexpr char FW_VERSION[] = "0.9.0-beta";

Hx711Drei zellen_hw(pin::HX_TAKT, pin::HX_DATEN_Y1, pin::HX_DATEN_Y2,
                    pin::HX_DATEN_X);
As5048a geber_hw(pin::GEBER_CS);
Umschalter umschalter;
Sdp810 druck_hw;
Bme280 umwelt_hw;

Achse alpha(pin::ALPHA_SCHRITT, pin::ALPHA_RICHTUNG, pin::REF_ALPHA,
            kern::SCHRITTE_JE_GRAD_ALPHA);
Achse traverse(pin::TRAVERSE_SCHRITT, pin::TRAVERSE_RICHTUNG,
               pin::REF_TRAVERSE,
               kern::SCHRITTE_JE_GRAD_TRAVERSE * kern::TRAVERSE_RADIUS_MM /
                   57.29577951308232);  // Schritte je mm am Sondenort

kern::Waage waage;
kern::Winkelgeber geber;
kern::Entprellung e_scheibe(kern::ENTPRELLUNG_MS);
kern::Entprellung e_sonde(kern::ENTPRELLUNG_MS);
kern::Entprellung e_fenster(kern::ENTPRELLUNG_MS, true);

kern::Mittelwert m_y1, m_y2, m_x;
kern::Bme280Werte umwelt;

struct Zustand {
  int32_t roh_y1 = 0, roh_y2 = 0, roh_x = 0;
  int32_t geber_roh = 0;
  bool geber_ok = false;
  double druck[3] = {0.0, 0.0, 0.0};
  bool druck_ok[3] = {false, false, false};
  bool referenziert = false;
  bool treiber_frei = true;     // true = stromlos
  bool strom_an = false;        // Datensaetze von selbst senden
  uint32_t strom_takt_ms = 100;
  uint32_t letzter_satz_ms = 0;
  uint32_t letzte_umwelt_ms = 0;
  uint32_t letzter_druck_ms = 0;
  uint32_t geber_still_seit_ms = 0;
  double alpha_soll = 0.0;
  long befehl_nr = -1;
  uint16_t flaggen = 0;
  // Mittelung auf Anforderung
  bool mittelt = false;
  uint32_t mittel_bis_ms = 0;
  bool nullpunkt_danach = false;
} z;

char puffer[512];

void treiber(bool frei) {
  z.treiber_frei = frei;
  digitalWrite(pin::TREIBER_FREI, frei ? HIGH : LOW);  // EN ist low-aktiv
}

kern::Eingaenge eingaenge_sammeln() {
  kern::Eingaenge e;
  e.beruehrung_scheibe = e_scheibe.hat_angesprochen();
  e.beruehrung_sonde = e_sonde.hat_angesprochen();
  e.fenster_offen = !e_fenster.zustand();  // Reed geschlossen = Fenster zu
  e.referenziert = z.referenziert;
  e.geber_antwortet = z.geber_ok;
  e.alpha_grad = geber.grad(z.geber_roh);
  e.geber_plausibel =
      !z.geber_ok ? false
                  : kern::Winkelgeber::plausibel(e.alpha_grad, alpha.lage(),
                                                 kern::GEBER_TOLERANZ_GRAD);
  e.traverse_mm = traverse.lage();
  e.druck_da = z.druck_ok[0];
  e.umwelt_da = umwelt.gueltig;
  e.zellen = waage.werte(z.roh_y1, z.roh_y2, z.roh_x);
  return e;
}

void satz_senden(long nr, const kern::Eingaenge& e, const kern::Urteil& u) {
  kern::Zeile zl(puffer, sizeof puffer);
  zl.auf("m", nr);
  zl.feld_ganz("ms", millis());
  zl.feld_drei("roh", z.roh_y1, z.roh_y2, z.roh_x, 0);
  zl.feld_drei("n", e.zellen.y1_n, e.zellen.y2_n, e.zellen.x_n, 6);
  zl.feld("anteil", e.zellen.anteil_max, 3);
  zl.feld("alpha", e.alpha_grad, 3);
  zl.feld("alpha_soll", alpha.lage(), 3);
  zl.feld("y", e.traverse_mm, 3);
  zl.feld_drei("q", z.druck[0], z.druck[1], z.druck[2], 3);
  zl.feld("t", umwelt.t_c, 2);
  zl.feld("p", umwelt.p_hpa, 2);
  zl.feld("rh", umwelt.rh_pct, 1);
  zl.feld_ganz("flags", u.flaggen);
  zl.feld_wahr("ungueltig", u.messung_ungueltig);
  zl.feld_wahr("faehrt", alpha.faehrt() || traverse.faehrt());
  zl.feld_wahr("ref", z.referenziert);
  zl.feld_wahr("stromlos", z.treiber_frei);
  if (m_y1.anzahl() > 0) {
    zl.feld_ganz("mn", m_y1.anzahl());
    zl.feld_drei("mittel", m_y1.mittel(), m_y2.mittel(), m_x.mittel(), 1);
    zl.feld_drei("streu", m_y1.streuung(), m_y2.streuung(), m_x.streuung(), 2);
  }
  Serial.println(zl.zu());
}

void ok_senden(long nr, const char* was) {
  kern::Zeile zl(puffer, sizeof puffer);
  zl.auf("ok", nr).feld_text("was", was);
  Serial.println(zl.zu());
}

void fehler_senden(long nr, const char* grund) {
  kern::Zeile zl(puffer, sizeof puffer);
  zl.auf("fehler", nr).feld_text("grund", grund);
  Serial.println(zl.zu());
}

void hallo_senden(long nr) {
  kern::Zeile zl(puffer, sizeof puffer);
  zl.auf("hallo", nr)
      .feld_text("fw", FW_VERSION)
      .feld_text("knoten", "windkanal-messknoten")
      .feld("tiefe_mm", kern::PROFILTIEFE_MM, 1)
      .feld("spannweite_mm", kern::SPANNWEITE_MM, 1)
      .feld("alpha_min", kern::ALPHA_MIN_GRAD, 1)
      .feld("alpha_max", kern::ALPHA_MAX_GRAD, 1)
      .feld("traverse_max", kern::TRAVERSE_MAX_MM, 1)
      .feld_wahr("zellen", true)
      .feld_wahr("druck_nachlauf", true)
      .feld_wahr("umwelt", umwelt.gueltig)
      .feld_wahr("geber", z.geber_ok);
  Serial.println(zl.zu());
}

void befehl_ausfuehren(const char* zeile) {
  kern::Nachricht n(zeile);
  const long nr = static_cast<long>(n.zahl_oder("i", -1));
  const kern::Eingaenge e = eingaenge_sammeln();
  const kern::Urteil u = kern::bewerten(e);

  if (n.ist("hallo")) { hallo_senden(nr); return; }
  if (n.ist("lies")) { satz_senden(nr, e, u); return; }
  if (n.ist("status")) { satz_senden(nr, e, u); return; }

  if (n.ist("strom")) {
    z.strom_an = n.wahrheit("an", true);
    const double hz = n.zahl_oder("hz", kern::MESSTAKT_HZ);
    z.strom_takt_ms = hz > 0.0 ? static_cast<uint32_t>(1000.0 / hz) : 100;
    ok_senden(nr, "strom");
    return;
  }

  if (n.ist("alpha")) {
    double ziel = 0.0;
    if (!n.zahl("grad", ziel)) { fehler_senden(nr, "grad fehlt"); return; }
    if (!kern::fahrt_erlaubt(u, alpha.lage(), ziel, kern::ALPHA_MIN_GRAD,
                             kern::ALPHA_MAX_GRAD)) {
      fehler_senden(nr, "Fahrt gesperrt");
      return;
    }
    treiber(false);
    alpha.fahren(ziel, 2000.0, 8000.0);
    z.alpha_soll = ziel;
    ok_senden(nr, "alpha");
    return;
  }

  if (n.ist("traverse")) {
    double ziel = 0.0;
    if (!n.zahl("mm", ziel)) { fehler_senden(nr, "mm fehlt"); return; }
    if (!kern::fahrt_erlaubt(u, traverse.lage(), ziel, -kern::TRAVERSE_MAX_MM,
                             kern::TRAVERSE_MAX_MM)) {
      fehler_senden(nr, "Fahrt gesperrt");
      return;
    }
    treiber(false);
    traverse.fahren(ziel, 800.0, 4000.0);
    ok_senden(nr, "traverse");
    return;
  }

  if (n.ist("stopp")) {
    alpha.anhalten();
    traverse.anhalten();
    treiber(true);
    ok_senden(nr, "stopp");
    return;
  }

  if (n.ist("frei")) {
    treiber(n.wahrheit("an", true));
    ok_senden(nr, "frei");
    return;
  }

  if (n.ist("null")) {
    const double s = n.zahl_oder("s", 5.0);
    m_y1.zuruecksetzen(); m_y2.zuruecksetzen(); m_x.zuruecksetzen();
    z.mittelt = true;
    z.nullpunkt_danach = true;
    z.mittel_bis_ms = millis() + static_cast<uint32_t>(s * 1000.0);
    ok_senden(nr, "null");
    return;
  }

  if (n.ist("mitteln")) {
    const double s = n.zahl_oder("s", 5.0);
    m_y1.zuruecksetzen(); m_y2.zuruecksetzen(); m_x.zuruecksetzen();
    z.mittelt = true;
    z.nullpunkt_danach = false;
    z.mittel_bis_ms = millis() + static_cast<uint32_t>(s * 1000.0);
    ok_senden(nr, "mitteln");
    return;
  }

  if (n.ist("loeschen")) {       // Beruehrungsgedaechtnis loeschen
    e_scheibe.loeschen();
    e_sonde.loeschen();
    ok_senden(nr, "loeschen");
    return;
  }

  if (n.ist("referenz")) {
    // Referenzfahrt: langsam gegen den Schalter, dort Nullpunkt setzen.
    // Der Winkel wird danach aus dem Absolutgeber uebernommen, der
    // Schalter legt nur fest, wo 0 ungefaehr liegt.
    if (e.fenster_offen) { fehler_senden(nr, "Fenster offen"); return; }
    treiber(false);
    if (!alpha.am_referenzschalter())
      alpha.fahren(kern::ALPHA_MIN_GRAD, 400.0, 2000.0);
    if (!traverse.am_referenzschalter())
      traverse.fahren(-kern::TRAVERSE_MAX_MM, 200.0, 1000.0);
    ok_senden(nr, "referenz");
    return;
  }

  if (n.ist("kennlinie")) {
    const int welche = static_cast<int>(n.zahl_oder("zelle", 0));
    const double k = n.zahl_oder("n_je_zaehler", 0.0);
    if (k == 0.0) { fehler_senden(nr, "n_je_zaehler fehlt"); return; }
    if (welche == 1) waage.y1.n_je_zaehler = k;
    else if (welche == 2) waage.y2.n_je_zaehler = k;
    else if (welche == 3) waage.x.n_je_zaehler = k;
    else { fehler_senden(nr, "zelle 1 bis 3"); return; }
    ok_senden(nr, "kennlinie");
    return;
  }

  if (n.ist("geber_null")) {
    geber.nullpunkt_setzen(z.geber_roh);
    alpha.lage_setzen(0.0);
    z.referenziert = true;
    ok_senden(nr, "geber_null");
    return;
  }

  fehler_senden(nr, "unbekannter Befehl");
}

void zeile_lesen() {
  static char zeile[256];
  static size_t i = 0;
  while (Serial.available()) {
    const char c = static_cast<char>(Serial.read());
    if (c == '\n' || c == '\r') {
      if (i > 0) {
        zeile[i] = '\0';
        befehl_ausfuehren(zeile);
        i = 0;
      }
    } else if (i + 1 < sizeof zeile) {
      zeile[i++] = c;
    } else {
      i = 0;  // zu lang: verwerfen, sonst entsteht aus zwei Zeilen eine
    }
  }
}

}  // namespace

void setup() {
  Serial.begin(kern::SERIELL_BAUD);
  pinMode(pin::TREIBER_FREI, OUTPUT);
  treiber(true);                     // stromlos starten
  pinMode(pin::BERUEHRUNG_SCHEIBE, INPUT_PULLUP);
  pinMode(pin::BERUEHRUNG_SONDE, INPUT_PULLUP);
  pinMode(pin::FENSTER, INPUT_PULLUP);
  zellen_hw.anfangen();
  geber_hw.anfangen();
  alpha.anfangen();
  traverse.anfangen();
  Wire.begin(pin::I2C_SDA, pin::I2C_SCL, 100000);
  umwelt_hw.anfangen();
  umschalter.kanal(0);
  druck_hw.anfangen();
  // Vorgabe der Kennlinien: 1 Zaehler = 1 N ist absichtlich falsch und
  // wird vom Messrechner gesetzt. So faellt eine fehlende Kalibrierung
  // sofort auf, statt plausibel aussehende Zahlen zu liefern.
  hallo_senden(-1);
}

void loop() {
  const uint32_t jetzt = millis();

  zeile_lesen();
  alpha.bedienen();
  traverse.bedienen();

  // Zellen, so schnell sie kommen (80 Werte/s)
  int32_t a = 0, b = 0, c = 0;
  if (zellen_hw.lesen(a, b, c)) {
    z.roh_y1 = a; z.roh_y2 = b; z.roh_x = c;
    if (z.mittelt) { m_y1.dazu(a); m_y2.dazu(b); m_x.dazu(c); }
  }

  // Schalter entprellen
  e_scheibe.dazu(digitalRead(pin::BERUEHRUNG_SCHEIBE) == LOW, jetzt);
  e_sonde.dazu(digitalRead(pin::BERUEHRUNG_SONDE) == LOW, jetzt);
  e_fenster.dazu(digitalRead(pin::FENSTER) == LOW, jetzt);

  // Winkelgeber
  int32_t roh = 0;
  if (geber_hw.winkel(roh)) {
    z.geber_roh = roh;
    z.geber_ok = true;
    z.geber_still_seit_ms = jetzt;
  } else if (jetzt - z.geber_still_seit_ms > kern::GEBER_STILLE_MS) {
    z.geber_ok = false;
  }

  // Druck: der Reihe nach ueber den Umschalter, je Kanal 20 ms
  if (jetzt - z.letzter_druck_ms >= 20) {
    static int k = 0;
    z.letzter_druck_ms = jetzt;
    if (umschalter.kanal(k)) {
      double pa = 0.0;
      z.druck_ok[k] = druck_hw.lesen(pa);
      if (z.druck_ok[k]) z.druck[k] = pa;
    } else {
      z.druck_ok[k] = false;
    }
    k = (k + 1) % 3;
  }

  // Umgebung: 1 Hz reicht, die Luft aendert sich langsam
  if (jetzt - z.letzte_umwelt_ms >= 1000) {
    z.letzte_umwelt_ms = jetzt;
    umwelt_hw.lesen(umwelt);
  }

  const kern::Eingaenge e = eingaenge_sammeln();
  const kern::Urteil u = kern::bewerten(e);
  z.flaggen = u.flaggen;

  // Sofortmassnahme: was gesperrt gehoert, wird hier gesperrt, nicht
  // erst, wenn der Messrechner reagiert.
  if (u.motoren_sperren && (alpha.faehrt() || traverse.faehrt())) {
    alpha.anhalten();
    traverse.anhalten();
    treiber(true);
  }
  // Nach der Fahrt stromlos: das ist der Grund, warum die Zellen
  // ueberhaupt ruhig messen koennen (kein Haltestrom, keine Waerme,
  // keine Erregung im Rahmen).
  if (!alpha.faehrt() && !traverse.faehrt() && !z.treiber_frei) treiber(true);

  // Mittelung beenden
  if (z.mittelt && static_cast<int32_t>(jetzt - z.mittel_bis_ms) >= 0) {
    z.mittelt = false;
    if (z.nullpunkt_danach) {
      const double wandert =
          waage.nullpunkt_setzen(m_y1.mittel(), m_y2.mittel(), m_x.mittel());
      kern::Zeile zl(puffer, sizeof puffer);
      zl.auf("null", z.befehl_nr)
          .feld_ganz("n", m_y1.anzahl())
          .feld_drei("mittel", m_y1.mittel(), m_y2.mittel(), m_x.mittel(), 1)
          .feld_drei("streu", m_y1.streuung(), m_y2.streuung(), m_x.streuung(), 2)
          .feld("wanderung_n", wandert, 6);
      Serial.println(zl.zu());
    } else {
      satz_senden(-1, e, u);
    }
  }

  // Datensaetze von selbst senden
  if (z.strom_an && jetzt - z.letzter_satz_ms >= z.strom_takt_ms) {
    z.letzter_satz_ms = jetzt;
    satz_senden(-1, e, u);
  }
}

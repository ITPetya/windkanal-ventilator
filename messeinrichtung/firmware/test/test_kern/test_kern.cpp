// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Tests der hardwareunabhaengigen Logik des Messknotens.
//
// Aufruf:
//   pio test -e native                (braucht einen Uebersetzer, g++)
//   test/run_host_tests.sh            (nimmt, was da ist)
//
// Eigenes, kleines Pruefgeruest statt Unity: der Test soll sich auch
// ohne PlatformIO mit einem einzigen Aufruf uebersetzen lassen.

#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>

#include "Bme280Rechnung.h"
#include "Entprellung.h"
#include "Festwerte.h"
#include "Mittelwert.h"
#include "Protokoll.h"
#include "Schrittplaner.h"
#include "Sensirion.h"
#include "Sicherheit.h"
#include "Winkelgeber.h"
#include "Zellen.h"

namespace {

int gelaufen = 0, gefallen = 0;
const char* gruppe = "";

void pruefe(bool bedingung, const char* was) {
  ++gelaufen;
  if (!bedingung) {
    ++gefallen;
    std::printf("  FEHLER  %s: %s\n", gruppe, was);
  }
}

void pruefe_nah(double ist, double soll, double toleranz, const char* was) {
  ++gelaufen;
  if (!(std::fabs(ist - soll) <= toleranz)) {
    ++gefallen;
    std::printf("  FEHLER  %s: %s (ist %.9g, soll %.9g +- %.3g)\n", gruppe, was,
                ist, soll, toleranz);
  }
}

// ---------------------------------------------------------------- Festwerte
void test_festwerte() {
  gruppe = "Festwerte";
  // 1:20 Schneckentrieb, 1,8 Grad Schrittwinkel, 16 Mikroschritte
  pruefe_nah(kern::SCHRITTE_JE_GRAD_ALPHA, 177.7777778, 1e-5,
             "Schritte je Grad Anstellwinkel");
  // Eine Winkelaufloesung von 0,09 Grad (Geber) braucht weniger als
  // 16 Schritte; die Mechanik ist also feiner als die Messung.
  pruefe(1.0 / kern::SCHRITTE_JE_GRAD_ALPHA < kern::GEBER_AUFLOESUNG_GRAD,
         "ein Mikroschritt ist feiner als die Geberauflösung");
  pruefe(kern::ALPHA_MIN_GRAD < -10.0 && kern::ALPHA_MAX_GRAD > 20.0,
         "Fahrbereich umfasst den Messbereich -10 bis +20 Grad");
}

// --------------------------------------------------------------- Mittelwert
void test_mittelwert() {
  gruppe = "Mittelwert";
  kern::Mittelwert m;
  const double werte[] = {2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0};
  for (double w : werte) m.dazu(w);
  pruefe(m.anzahl() == 8, "Anzahl");
  pruefe_nah(m.mittel(), 5.0, 1e-12, "Mittelwert");
  // Stichprobenstreuung dieser Lehrbuchreihe: sqrt(32/7) = 2,13809
  pruefe_nah(m.streuung(), std::sqrt(32.0 / 7.0), 1e-12, "Streuung");
  pruefe_nah(m.streuung_mittel(), std::sqrt(32.0 / 7.0) / std::sqrt(8.0), 1e-12,
             "Streuung des Mittelwerts");
  pruefe_nah(m.kleinster(), 2.0, 0.0, "kleinster");
  pruefe_nah(m.groesster(), 9.0, 0.0, "groesster");

  // Grosse Zahlen: 24-bit-Rohwerte um 8 Millionen mit 1 Zaehler Rauschen.
  // Die naive Summe der Quadrate scheitert hier, Welford nicht.
  kern::Mittelwert g;
  for (int i = 0; i < 1000; ++i) g.dazu(8388000.0 + (i % 2));
  pruefe_nah(g.mittel(), 8388000.5, 1e-6, "Mittelwert bei grossen Zahlen");
  pruefe_nah(g.streuung(), 0.5002501876, 1e-6, "Streuung bei grossen Zahlen");

  kern::Mittelwert e;
  pruefe_nah(e.mittel(), 0.0, 0.0, "leer: Mittelwert 0");
  pruefe_nah(e.streuung(), 0.0, 0.0, "leer: Streuung 0");
  e.dazu(1.0);
  pruefe_nah(e.streuung(), 0.0, 0.0, "ein Wert: Streuung 0");
}

// -------------------------------------------------------------- Entprellung
void test_entprellung() {
  gruppe = "Entprellung";
  kern::Entprellung e(10);
  e.dazu(true, 0);
  pruefe(!e.zustand(), "kurzer Kontakt wird nicht sofort uebernommen");
  e.dazu(true, 9);
  pruefe(!e.zustand(), "nach 9 ms noch nicht");
  e.dazu(true, 10);
  pruefe(e.zustand(), "nach 10 ms uebernommen");
  pruefe(e.hat_angesprochen(), "Gedaechtnis gesetzt");

  // Prellen: der Eingang klappert, der Zustand bleibt ruhig.
  kern::Entprellung p(10);
  for (uint32_t t = 0; t < 40; ++t) p.dazu((t % 2) == 0, t);
  pruefe(!p.zustand(), "prellender Eingang bleibt unten");

  // Ein Kontakt von 20 ms mitten in einer langen Mittelung darf nicht
  // verloren gehen, auch wenn er beim Auslesen schon offen ist.
  kern::Entprellung k(10);
  k.dazu(true, 100);
  k.dazu(true, 120);
  k.dazu(false, 121);
  k.dazu(false, 200);
  pruefe(!k.zustand(), "Kontakt wieder offen");
  pruefe(k.hat_angesprochen(), "Gedaechtnis haelt den kurzen Kontakt");
  k.loeschen();
  pruefe(!k.hat_angesprochen(), "Loeschen wirkt");
}

// -------------------------------------------------------------- Winkelgeber
void test_winkelgeber() {
  gruppe = "Winkelgeber";
  kern::Winkelgeber g(1000);
  pruefe_nah(g.grad(1000), 0.0, 1e-12, "Nullpunkt");
  pruefe_nah(g.grad(1000 + 4096), 90.0, 1e-9, "Viertelumdrehung");
  pruefe_nah(g.grad(1000 - 4096), -90.0, 1e-9, "negative Viertelumdrehung");
  // Ueberlauf: 100 Schritte vor dem Nullpunkt, aber jenseits von 0
  kern::Winkelgeber u(50);
  pruefe_nah(u.grad(16334), -360.0 * 100 / 16384, 1e-9, "Ueberlauf unter 0");
  pruefe_nah(u.grad(150), 360.0 * 100 / 16384, 1e-9, "Ueberlauf ueber 0");

  // Hin und zurueck, auch ueber den Ueberlauf
  for (double a = -20.0; a <= 20.0; a += 0.5)
    pruefe_nah(u.grad(u.roh(a)), a, 0.025, "hin und zurueck");

  kern::Winkelgeber i(1000, true);
  pruefe_nah(i.grad(1000 + 4096), -90.0, 1e-9, "umgekehrte Zaehlrichtung");

  pruefe(kern::Winkelgeber::plausibel(4.02, 4.0, 0.5), "kleine Abweichung ok");
  pruefe(!kern::Winkelgeber::plausibel(4.8, 4.0, 0.5),
         "durchgerutschtes Rad faellt auf");
}

// ------------------------------------------------------------------ Zellen
void test_zellen() {
  gruppe = "Zellen";
  kern::Waage w;
  // Kennlinie aus der Kalibrierung: 500-g-Zelle, 1 mV/V, 3,0 V Erregung,
  // Verstaerkung 128, 24 bit -> etwa 2,3e-6 N je Zaehler.
  w.y1 = {0, 2.3e-6, kern::ZELLE_500_FS_N};
  w.y2 = {0, 2.3e-6, kern::ZELLE_500_FS_N};
  w.x = {0, 2.3e-6, kern::ZELLE_100_FS_N};

  auto v = w.werte(100000, 100000, 1000);
  pruefe_nah(v.y1_n, 0.23, 1e-9, "Newton aus Rohwert");
  pruefe(!v.ueberlast && !v.nahe_grenze, "kleine Last ist unauffaellig");

  // 60 Prozent von 4,90 N sind 2,94 N, also 1278260 Zaehler
  auto warn = w.werte(1278261, 0, 0);
  pruefe(warn.nahe_grenze, "Warnung bei 60 Prozent");
  pruefe(!warn.ueberlast, "noch kein Abbruch");
  // 80 Prozent von 0,98 N an der Widerstandszelle
  auto ueber = w.werte(0, 0, static_cast<int32_t>(0.80 * 0.98 / 2.3e-6) + 10);
  pruefe(ueber.ueberlast, "Abbruch bei 80 Prozent der 100-g-Zelle");

  // Vorzeichen: Zug und Druck
  pruefe(w.werte(-100000, 0, 0).y1_n < 0.0, "negative Last");

  // Nullpunkt setzen und Wanderung melden
  kern::Waage n;
  n.y1 = {0, 1e-5, 4.9};
  n.y2 = {0, 1e-5, 4.9};
  n.x = {0, 1e-5, 0.98};
  const double wandert = n.nullpunkt_setzen(500.0, -200.0, 50.0);
  pruefe_nah(wandert, 500 * 1e-5, 1e-12, "groesste Wanderung");
  pruefe(n.y1.null == 500, "Nullpunkt uebernommen");
  pruefe_nah(n.y1.newton(500), 0.0, 1e-12, "nach dem Nullen ist 0 N");
}

// ------------------------------------------------------------ Schrittplaner
void test_schrittplaner() {
  gruppe = "Schrittplaner";
  kern::Schrittplaner p;
  p.starten(1000, 2000.0, 8000.0);
  int n = 0;
  double t = 0.0;
  double letzte = 1e9;
  bool monoton_auf = true;
  while (p.laeuft() && n < 100000) {
    const uint32_t us = p.naechster_us();
    if (n < 100 && us > letzte) monoton_auf = false;  // Anlauf wird schneller
    letzte = us;
    t += us * 1e-6;
    ++n;
  }
  pruefe(n == 1000, "alle Schritte gesetzt");
  pruefe(monoton_auf, "Anlauf wird schneller, nicht langsamer");
  const double soll = kern::Schrittplaner::dauer_s(1000, 2000.0, 8000.0);
  pruefe_nah(t, soll, 0.25 * soll, "Fahrzeit passt zur Vorausrechnung");

  // Richtung
  kern::Schrittplaner r;
  r.starten(-50, 1000.0, 4000.0);
  pruefe(r.vorzeichen() == -1, "negative Richtung");
  int m = 0;
  while (r.laeuft()) { r.naechster_us(); ++m; }
  pruefe(m == 50, "Schritte der Rueckfahrt");

  // Keine Fahrt
  kern::Schrittplaner k;
  k.starten(0, 1000.0, 1000.0);
  pruefe(!k.laeuft(), "0 Schritte ist keine Fahrt");
  pruefe(k.naechster_us() == 0, "0 Schritte liefert 0 us");

  // Kurze Fahrt erreicht die Hoechstgeschwindigkeit nicht: dreieckiges
  // Profil, Dauer 2 sqrt(s/a)
  pruefe_nah(kern::Schrittplaner::dauer_s(10, 10000.0, 1000.0),
             2.0 * std::sqrt(10.0 / 1000.0), 1e-9, "dreieckiges Profil");
  // Lange Fahrt: 2 v/a + (s - v^2/a)/v
  pruefe_nah(kern::Schrittplaner::dauer_s(10000, 2000.0, 8000.0),
             2.0 * 2000.0 / 8000.0 + (10000.0 - 500.0) / 2000.0, 1e-9,
             "trapezfoermiges Profil");

  // Eine Winkelfahrt von 2 Grad dauert weniger als eine Sekunde: das
  // begruendet die Mittelungszeiten im Ablauf des Messrechners.
  const double schritte = 2.0 * kern::SCHRITTE_JE_GRAD_ALPHA;
  pruefe(kern::Schrittplaner::dauer_s(static_cast<int32_t>(schritte), 2000.0,
                                      8000.0) < 1.0,
         "2 Grad in unter 1 s");
}

// -------------------------------------------------------------- Sicherheit
void test_sicherheit() {
  gruppe = "Sicherheit";
  kern::Eingaenge e;
  e.zellen.anteil_max = 0.1;
  kern::Urteil u = kern::bewerten(e);
  pruefe(u.flaggen == (kern::F_REFERENZ_FEHLT), "frisch: nur Referenz fehlt");
  pruefe(!u.motoren_sperren, "fehlende Referenz sperrt nicht das Fahren");
  pruefe(!u.messung_ungueltig, "fehlende Referenz macht die Messung nicht ungueltig");

  e.referenziert = true;
  e.beruehrung_scheibe = true;
  u = kern::bewerten(e);
  pruefe((u.flaggen & kern::F_BERUEHRUNG_SCHEIBE) != 0, "Beruehrung gemeldet");
  pruefe(u.messung_ungueltig, "Beruehrung macht den Punkt ungueltig");
  pruefe(!u.motoren_sperren,
         "Beruehrung sperrt das Fahren nicht: man muss herausfahren koennen");

  e.beruehrung_scheibe = false;
  e.zellen.ueberlast = true;
  u = kern::bewerten(e);
  pruefe(u.motoren_sperren && u.messung_ungueltig, "Ueberlast sperrt und verwirft");

  e.zellen.ueberlast = false;
  e.fenster_offen = true;
  u = kern::bewerten(e);
  pruefe(u.motoren_sperren, "offenes Fenster sperrt das Fahren");
  pruefe(!u.messung_ungueltig,
         "offenes Fenster macht eine schon gemessene Kraft nicht falsch");

  e.fenster_offen = false;
  e.geber_plausibel = false;
  u = kern::bewerten(e);
  pruefe(u.motoren_sperren && u.messung_ungueltig,
         "unplausibler Geber sperrt und verwirft");

  // Endlage: heraus darf man, hinein nicht
  kern::Eingaenge l;
  l.referenziert = true;
  l.alpha_grad = kern::ALPHA_MAX_GRAD + 0.1;
  kern::Urteil ul = kern::bewerten(l);
  pruefe((ul.flaggen & kern::F_ENDLAGE_ALPHA) != 0, "Endlage erkannt");
  pruefe(!kern::fahrt_erlaubt(ul, l.alpha_grad, kern::ALPHA_MAX_GRAD + 1.0,
                              kern::ALPHA_MIN_GRAD, kern::ALPHA_MAX_GRAD),
         "weiter in die Endlage ist verboten");
  pruefe(kern::fahrt_erlaubt(ul, l.alpha_grad, 0.0, kern::ALPHA_MIN_GRAD,
                             kern::ALPHA_MAX_GRAD),
         "aus der Endlage heraus ist erlaubt");

  // Ausserhalb des Bereichs wird nie gefahren
  kern::Eingaenge f;
  f.referenziert = true;
  kern::Urteil uf = kern::bewerten(f);
  pruefe(!kern::fahrt_erlaubt(uf, 0.0, 99.0, kern::ALPHA_MIN_GRAD,
                              kern::ALPHA_MAX_GRAD),
         "Ziel ausserhalb des Bereichs");
  pruefe(kern::fahrt_erlaubt(uf, 0.0, 15.0, kern::ALPHA_MIN_GRAD,
                             kern::ALPHA_MAX_GRAD),
         "Ziel im Bereich");
}

// --------------------------------------------------------------- Sensirion
void test_sensirion() {
  gruppe = "Sensirion";
  // Pruefvektor des Herstellers: 0xBE 0xEF ergibt 0x92
  const uint8_t v[] = {0xBE, 0xEF};
  pruefe(kern::crc8_sensirion(v, 2) == 0x92, "Pruefvektor BEEF -> 92");
  const uint8_t drei[] = {0xBE, 0xEF, 0x92};
  int16_t wert = 0;
  pruefe(kern::wort_lesen(drei, wert), "Wort mit richtiger Pruefsumme");
  pruefe(wert == static_cast<int16_t>(0xBEEF), "Wert richtig zusammengesetzt");
  const uint8_t falsch[] = {0xBE, 0xEF, 0x93};
  pruefe(!kern::wort_lesen(falsch, wert), "falsche Pruefsumme faellt auf");

  // Skalierung: 500-Pa-Sensor, Faktor 60
  pruefe_nah(kern::sdp_pascal(600, 60), 10.0, 1e-12, "600 Zaehler sind 10 Pa");
  pruefe_nah(kern::sdp_pascal(-600, 60), -10.0, 1e-12, "negativer Druck");
  pruefe_nah(kern::sdp_pascal(600, 0), 10.0, 1e-12, "Faktor 0 nimmt die Vorgabe");
  // Der Arbeitspunkt des Kanals: 484 Pa sind 29040 Zaehler, also noch im
  // 16-bit-Bereich. Das rechtfertigt den 500-Pa-Sensor.
  pruefe(484.0 * 60 < 32767.0, "Arbeitspunkt passt in den Messbereich");
}

// ----------------------------------------------------------------- BME280
void test_bme280() {
  gruppe = "BME280";
  // Kalibrierwerte eines wirklichen Bausteins liegen nicht vor; geprueft
  // wird deshalb nur, was ohne Datenblattzahlen pruefbar ist: dass die
  // Rechnung mit der Rohtemperatur steigt, dass abgeschaltete Kanaele
  // erkannt werden und dass die Feuchte begrenzt wird.
  kern::Bme280Kalibrierung k;
  k.T1 = 28000; k.T2 = 26000; k.T3 = 50;
  k.P1 = 36000; k.P2 = -10000; k.P3 = 3000; k.P4 = 6000; k.P5 = -100;
  k.P6 = -7; k.P7 = 15000; k.P8 = -14000; k.P9 = 6000;
  k.H1 = 75; k.H2 = 360; k.H3 = 0; k.H4 = 300; k.H5 = 50; k.H6 = 30;
  kern::Bme280Rechnung r(k);

  const auto a = r.rechnen(500000, 400000, 30000);
  const auto b = r.rechnen(520000, 400000, 30000);
  pruefe(a.gueltig && b.gueltig, "Werte gueltig");
  pruefe(b.t_c > a.t_c, "hoeherer Rohwert gibt hoehere Temperatur");

  const auto aus = r.rechnen(0x80000, 0x80000, 0x8000);
  pruefe(!aus.gueltig, "abgeschalteter Temperaturkanal wird erkannt");

  const auto h = r.rechnen(500000, 0x80000, 0x8000);
  pruefe(h.gueltig, "nur Temperatur reicht fuer einen gueltigen Satz");
  pruefe_nah(h.p_hpa, 0.0, 0.0, "abgeschalteter Druckkanal bleibt 0");
  pruefe_nah(h.rh_pct, 0.0, 0.0, "abgeschalteter Feuchtekanal bleibt 0");

  const auto nass = r.rechnen(500000, 400000, 65535);
  pruefe(nass.rh_pct <= 100.0001, "Feuchte wird auf 100 Prozent begrenzt");
  pruefe(nass.rh_pct >= 0.0, "Feuchte nicht negativ");
}

// --------------------------------------------------------------- Protokoll
void test_protokoll_lesen() {
  gruppe = "Protokoll lesen";
  kern::Nachricht n("{\"c\":\"alpha\",\"i\":7,\"grad\":-4.25,\"an\":true}");
  char b[24];
  pruefe(n.befehl(b, sizeof b) && std::strcmp(b, "alpha") == 0, "Befehlsname");
  pruefe(n.ist("alpha"), "ist()");
  pruefe(!n.ist("traverse"), "ist() unterscheidet");
  double w = 0.0;
  pruefe(n.zahl("grad", w) && std::fabs(w + 4.25) < 1e-12, "negative Zahl");
  pruefe_nah(n.zahl_oder("i", -1), 7.0, 0.0, "Befehlsnummer");
  pruefe_nah(n.zahl_oder("fehlt", 42.0), 42.0, 0.0, "Vorgabe bei fehlendem Feld");
  pruefe(n.wahrheit("an", false), "true gelesen");
  pruefe(!n.wahrheit("fehlt", false), "Vorgabe bei fehlender Wahrheit");
  pruefe(n.hat("grad") && !n.hat("mm"), "hat()");

  kern::Nachricht e("");
  pruefe(!e.ist("alpha"), "leere Zeile ist kein Befehl");
  kern::Nachricht m("{\"c\":\"traverse\"}");
  pruefe(!m.zahl("mm", w), "fehlender Wert wird nicht erfunden");
  kern::Nachricht x("{\"c\":\"strom\",\"an\":false,\"hz\":2.5}");
  pruefe(!x.wahrheit("an", true), "false gelesen");
  pruefe_nah(x.zahl_oder("hz", 0.0), 2.5, 0.0, "Dezimalzahl");
  // Ein Name, der in einem anderen enthalten ist, darf nicht passen
  kern::Nachricht p("{\"c\":\"x\",\"alpha_soll\":3.0,\"alpha\":1.0}");
  pruefe_nah(p.zahl_oder("alpha", 0.0), 1.0, 0.0, "exakter Feldname");
  pruefe_nah(p.zahl_oder("alpha_soll", 0.0), 3.0, 0.0, "laengerer Feldname");
}

void test_protokoll_schreiben() {
  gruppe = "Protokoll schreiben";
  char puffer[256];
  kern::Zeile z(puffer, sizeof puffer);
  z.auf("m", 3)
      .feld_ganz("ms", 1234)
      .feld("alpha", -4.125, 3)
      .feld_drei("n", 0.1, 0.2, 0.003, 4)
      .feld_wahr("ungueltig", false)
      .feld_text("was", "lies");
  const std::string s = z.zu();
  pruefe(s.find("\"t\":\"m\"") != std::string::npos, "Art der Nachricht");
  pruefe(s.find("\"i\":3") != std::string::npos, "Befehlsnummer");
  pruefe(s.find("\"ms\":1234") != std::string::npos, "Ganzzahl");
  pruefe(s.find("\"alpha\":-4.125") != std::string::npos, "Dezimalzahl");
  pruefe(s.find("\"n\":[0.1000,0.2000,0.0030]") != std::string::npos, "Feld");
  pruefe(s.find("\"ungueltig\":false") != std::string::npos, "Wahrheit");
  pruefe(s.find("\"was\":\"lies\"") != std::string::npos, "Text");
  pruefe(s.front() == '{' && s.back() == '}', "Klammern");
  pruefe(!z.abgeschnitten(), "nicht abgeschnitten");

  // Hin und zurueck: was geschrieben wurde, muss wieder lesbar sein
  kern::Nachricht n(s.c_str());
  pruefe_nah(n.zahl_oder("alpha", 0.0), -4.125, 1e-12, "wieder lesbar");

  // Zu kleiner Puffer: abgeschnitten, aber kein Ueberlauf
  char klein[20];
  kern::Zeile k(klein, sizeof klein);
  k.auf("m", 1).feld("alpha", 1.0, 3).feld("beta", 2.0, 3);
  const char* ks = k.zu();
  pruefe(std::strlen(ks) < sizeof klein, "Puffer nicht ueberschrieben");
  pruefe(k.abgeschnitten(), "Abschneiden wird gemeldet");

  // Nicht darstellbare Zahlen werden null, nicht nan: nan ist kein JSON
  char nb[64];
  kern::Zeile nz(nb, sizeof nb);
  nz.auf("m").feld("x", std::nan(""), 3).feld("y", 1.0 / 0.0, 3);
  const std::string ns = nz.zu();
  pruefe(ns.find("\"x\":null") != std::string::npos, "nan wird null");
  pruefe(ns.find("\"y\":null") != std::string::npos, "unendlich wird null");
  pruefe(ns.find("nan") == std::string::npos, "kein nan im JSON");
}

}  // namespace

int main() {
  std::printf("Tests des Messknotens\n");
  test_festwerte();
  test_mittelwert();
  test_entprellung();
  test_winkelgeber();
  test_zellen();
  test_schrittplaner();
  test_sicherheit();
  test_sensirion();
  test_bme280();
  test_protokoll_lesen();
  test_protokoll_schreiben();
  std::printf("%d Pruefungen, %d Fehler\n", gelaufen, gefallen);
  return gefallen == 0 ? 0 : 1;
}

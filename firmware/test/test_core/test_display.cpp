// SPDX-License-Identifier: MIT
// Host tests for display.
// =====================================================================
// Inhalt der Anzeige am Steuerkasten
//
// Geprueft wird vor allem eines: dass nicht gemessene Groessen als
// Strich erscheinen und nicht als 0. Eine 0 an der Stelle einer
// fehlenden Drehzahl ist keine fehlende Angabe, sondern eine falsche -
// und die Anzeige am Kasten ist genau der Ort, an dem jemand sie fuer
// eine Messung haelt.
// =====================================================================
#include <string>

#include "Config.h"
#include "DisplayModel.h"
#include "test_support.h"

using namespace wk;

namespace {

const std::string kStrich = "\xE2\x80\x93";   // Gedankenstrich, UTF-8

/// Sucht eine Zeile. Nicht gefunden = leere Kennung.

/// Alle Seiten einsammeln, damit auch Werte auf Seite 2 pruefbar sind.
std::vector<ValueLine> allLines(DisplayModel& m, const DisplayInput& in) {
  std::vector<ValueLine> out;
  m.setPage(0);
  Screen s = m.build(in, 0);
  for (int p = 0; p < s.pages; ++p) {
    m.setPage(p);
    s = m.build(in, 0);
    for (const ValueLine& v : s.values) out.push_back(v);
  }
  m.setPage(0);
  return out;
}

ValueLine findAll(DisplayModel& m, const DisplayInput& in,
                  const std::string& key) {
  for (const ValueLine& v : allLines(m, in)) {
    if (v.key == key) return v;
  }
  return ValueLine{};
}

}  // namespace

void run_display_tests() {
  std::printf("Inhalt der Anzeige\n");

  // -------------------------------------------------------------------
  // Strich statt Null
  // -------------------------------------------------------------------

  WK_CASE("Stufe 1: Drehzahl ist ein Strich, keine Null") {
    Config cfg;
    cfg.features = Features::none();
    DisplayModel m(cfg);
    DisplayInput in;
    const ValueLine n = findAll(m, in, "n");
    CHECK(n.key == "n");
    CHECK(!n.measured);
    CHECK(n.value == kStrich);
    CHECK(n.value != "0");
    // Ohne Messung auch keine Einheit - "– 1/min" sieht aus, als
    // fehlte nur die Zahl.
    CHECK(n.unit.empty());
  }

  WK_CASE("Stufe 1: Strom, Spannung, Leistung, Temperatur sind Striche") {
    Config cfg;
    cfg.features = Features::none();
    DisplayModel m(cfg);
    DisplayInput in;
    // Das Gemeine an diesem Fall: Der Sensor liefert bei fehlender
    // Hardware 0, und 0 V sieht aus wie eine Messung.
    in.sensors.voltage_v = 0.0f;
    in.sensors.current_a = 0.0f;
    const char* keys[] = {"u", "i", "p", "temp", "vib"};
    for (const char* k : keys) {
      const ValueLine v = findAll(m, in, k);
      CHECK(v.key == std::string(k));
      CHECK(!v.measured);
      CHECK(v.value == kStrich);
    }
  }

  WK_CASE("Stufe 2 mit Messung: echte Zahlen") {
    Config cfg;
    cfg.features = Features::all();
    DisplayModel m(cfg);
    DisplayInput in;
    in.sensors.n_valid = true;
    in.sensors.n_rpm = 4200.0f;
    in.sensors.power_valid = true;
    in.sensors.voltage_v = 23.8f;
    in.sensors.current_a = 12.34f;
    in.sensors.power_w = 294.0f;
    CHECK(findAll(m, in, "n").value == "4200");
    CHECK(findAll(m, in, "u").value == "23.8");
    CHECK(findAll(m, in, "i").value == "12.34");
    CHECK(findAll(m, in, "p").value == "294");
  }

  WK_CASE("Stufe 2 ohne Antwort des Sensors: auch ein Strich") {
    Config cfg;
    cfg.features = Features::all();
    DisplayModel m(cfg);
    DisplayInput in;
    // Sensor vorgesehen, aber n_valid false: Die Anlage hat ihn, er
    // antwortet nur nicht. Auch dann keine Zahl.
    in.sensors.n_valid = false;
    in.sensors.n_rpm = 4200.0f;     // Altwert im Puffer
    CHECK(findAll(m, in, "n").value == kStrich);
  }

  WK_CASE("Das Gas gibt es immer - es ist ein Stellwert, keine Messung") {
    Config cfg;
    cfg.features = Features::none();
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.throttle_pct = 42.3f;
    const ValueLine t = findAll(m, in, "thr");
    CHECK(t.measured);
    CHECK(t.value == "42.3");
    CHECK(t.unit == "%");
  }

  WK_CASE("Die Messstrecke ist ein Strich, solange niemand sie liefert") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    CHECK(findAll(m, in, "tunnel").value == kStrich);
    in.tunnel_mps = 12.5f;
    const ValueLine v = findAll(m, in, "tunnel");
    CHECK(v.value == "12.50");
    CHECK(v.unit == "m/s");
  }

  WK_CASE("Die Laufzeit zaehlt nur, solange er laeuft") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.run_seconds = 125;
    // Steht er, gibt es keine Laufzeit - eine stehengebliebene Zahl
    // waere schlimmer als gar keine.
    in.ctrl.state = FanState::Ready;
    CHECK(findAll(m, in, "runtime").value == kStrich);
    in.ctrl.state = FanState::Running;
    CHECK(findAll(m, in, "runtime").value == "2:05");
  }

  WK_CASE("Dauern werden mit Doppelpunkt geschrieben, nicht in Sekunden") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.uptime_s = 3725;             // 1 h 2 min 5 s
    CHECK(findAll(m, in, "uptime").value == "1:02:05");
    in.uptime_s = 65;
    CHECK(findAll(m, in, "uptime").value == "1:05");
  }

  // -------------------------------------------------------------------
  // Statuszeile
  // -------------------------------------------------------------------

  WK_CASE("Statuszeile: ohne Freigabe kein Auftrag") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Locked;
    in.release = ReleaseState::NoJob;
    const Screen s = m.build(in, 0);
    CHECK(s.status == "KEIN AUFTRAG");
    CHECK(!s.is_fault);
    CHECK(s.color == StatusColor::White);
  }

  WK_CASE("Statuszeile: laeuft") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Running;
    in.release = ReleaseState::GrantedRunning;
    in.release_remaining_s = 180;
    const Screen s = m.build(in, 0);
    CHECK(s.status == "LAEUFT");
    CHECK(s.color == StatusColor::Green);
    // Wann die naechste Bestaetigung faellig ist, gehoert dorthin.
    CHECK(s.detail.find("3:00") != std::string::npos);
  }

  WK_CASE("Statuszeile: Stoerung im Klartext, nicht als Kennung") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Fault;
    in.ctrl.fault.code = FaultCode::OverSpeed;
    const Screen s = m.build(in, 0);
    CHECK(s.status == "STOERUNG");
    CHECK(s.is_fault);
    CHECK(s.color == StatusColor::Red);
    // Nicht "overspeed": Wer am Kasten steht, soll nicht nachschlagen
    // muessen.
    CHECK(s.detail != std::string(toString(FaultCode::OverSpeed)));
    CHECK(s.detail == std::string(faultText(FaultCode::OverSpeed)));
    CHECK(s.detail.size() > 5);
  }

  WK_CASE("Statuszeile: Herunterfahren hat Vorrang vor der Freigabe") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Stopping;
    in.release = ReleaseState::GrantedRunning;
    const Screen s = m.build(in, 0);
    CHECK(s.status == "FAEHRT HERUNTER");
    CHECK(s.color == StatusColor::Yellow);
  }

  WK_CASE("Statuszeile: erloschene Freigabe faehrt herunter") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Running;     // noch
    in.release = ReleaseState::Lapsing;
    const Screen s = m.build(in, 0);
    CHECK(s.status == "FAEHRT HERUNTER");
    CHECK(s.detail.find("erloschen") != std::string::npos);
  }

  WK_CASE("Statuszeile: Armieren wird erklaert, nicht verschwiegen") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Arming;
    in.ctrl.arming_remaining_ms = 1400;
    in.release = ReleaseState::GrantedIdle;
    const Screen s = m.build(in, 0);
    CHECK(s.status == "ARMIERT");
    // Zwei Sekunden Stillstand ohne Erklaerung sehen aus wie ein
    // Haenger.
    CHECK(s.detail.find("armiert") != std::string::npos);
  }

  WK_CASE("Simulationsbetrieb steht ganz oben") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.simulating = true;
    in.ctrl.state = FanState::Running;
    in.release = ReleaseState::GrantedRunning;
    const Screen s = m.build(in, 0);
    // Nicht in einer Fussnote: Am Kasten sieht man sonst einen
    // laufenden Ventilator, der gar nicht laeuft.
    CHECK(s.detail.find("SIMULATION") != std::string::npos);
  }

  // -------------------------------------------------------------------
  // Nachfrage
  // -------------------------------------------------------------------

  WK_CASE("Nachfrage nennt den Anfordernden") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.release = ReleaseState::Requested;
    in.prompt.active = true;
    in.prompt.who = "Geraet 192.168.1.42";
    in.prompt.remaining_ms = 47000;
    const Screen s = m.build(in, 0);
    CHECK(s.prompt);
    CHECK(!s.prompt_reconfirm);
    // Der Name steht in prompt_who, nicht im Titel - s. "Der Name
    // passt ins Dialogfeld".
    CHECK(s.prompt_who.find("192.168.1.42") != std::string::npos);
    CHECK(s.prompt_seconds == 47);
  }

  WK_CASE("Der Name passt ins Dialogfeld") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.release = ReleaseState::Requested;
    in.prompt.active = true;
    in.prompt.who = "Geraet 192.168.1.42";
    in.prompt.remaining_ms = 47000;
    const Screen s = m.build(in, 0);
    // Titel und Name stehen getrennt. Zusammen in einer Zeile ragten
    // sie ueber den Rand des Dialogfelds hinaus - aufgefallen an der
    // Vorschau, nicht am Geraet.
    CHECK(s.prompt_title == "Freigabe anfordern");
    CHECK(s.prompt_who == "Geraet 192.168.1.42");
    CHECK(s.prompt_title.size() <= layout::kPromptMaxChars);
    CHECK(s.prompt_who.size() <= layout::kPromptMaxChars);
  }

  WK_CASE("Ein zu langer Name wird gekuerzt, nicht abgeschnitten") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = true;
    in.prompt.who = "Messrechner im Labor zwei neben dem Fenster hinten";
    const Screen s = m.build(in, 0);
    CHECK(s.prompt_who.size() <= layout::kPromptMaxChars);
    // Mit Punkten, damit sichtbar ist, dass etwas fehlt.
    CHECK(s.prompt_who.size() >= 3);
    CHECK(s.prompt_who.substr(s.prompt_who.size() - 3) == "...");
  }

  WK_CASE("Gekuerzt wird nach Zeichen, nicht nach Bytes") {
    // Ein in der Mitte zerschnittenes Mehrbytezeichen wird auf der
    // Anzeige zu einem Kaestchen.
    const std::string lang = "Messplatz Ã¼" "ber dem Kanal, hinten links im Raum";
    const std::string kurz = ellipsize(lang, 20);
    CHECK(kurz.size() <= lang.size());
    // Kein angeschnittenes Folgebyte am Ende (vor den Punkten).
    const std::string ohne = kurz.substr(0, kurz.size() - 3);
    CHECK(ohne.empty() ||
          (static_cast<unsigned char>(ohne[ohne.size() - 1]) & 0xC0) != 0x80);
  }

  WK_CASE("Kurze Namen bleiben unveraendert") {
    CHECK(ellipsize("Handy", 20) == "Handy");
    CHECK(ellipsize("", 20).empty());
  }

  WK_CASE("Die Nachbestaetigung ist als solche erkennbar") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.release = ReleaseState::Reconfirm;
    in.prompt.active = true;
    in.prompt.is_reconfirm = true;
    in.prompt.remaining_ms = 30000;
    const Screen s = m.build(in, 0);
    CHECK(s.prompt);
    CHECK(s.prompt_reconfirm);
    CHECK(s.prompt_seconds == 30);
  }

  WK_CASE("Der Countdown rundet auf, nicht ab") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = true;
    in.prompt.remaining_ms = 400;
    // Bei 0,4 s Rest soll "1 s" dastehen. Eine Null, bei der noch
    // etwas geht, ist verwirrend.
    CHECK(m.build(in, 0).prompt_seconds == 1);
    in.prompt.remaining_ms = 0;
    CHECK(m.build(in, 0).prompt_seconds == 0);
  }

  WK_CASE("Die Nachfrage blinkt") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = true;
    in.prompt.remaining_ms = 30000;
    CHECK(m.build(in, 0).blink_on);
    CHECK(!m.build(in, 600).blink_on);
    CHECK(m.build(in, 1100).blink_on);
  }

  WK_CASE("Ohne Nachfrage kein Dialogfeld") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.release = ReleaseState::GrantedRunning;
    CHECK(!m.build(in, 0).prompt);
  }

  // -------------------------------------------------------------------
  // Seiten und Reihenfolge
  // -------------------------------------------------------------------

  WK_CASE("Ohne eigene Vorgabe die eingebaute Reihenfolge") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    const Screen s = m.build(in, 0);
    CHECK(!s.values.empty());
    // Das Gas zuerst: Es ist der Wert, der waehrend eines Laufs am
    // haeufigsten gebraucht wird.
    CHECK(s.values[0].key == "thr");
  }

  WK_CASE("Die Reihenfolge aus der Konfiguration wird eingehalten") {
    Config cfg;
    cfg.features = Features::all();
    cfg.release.values = {"p", "i", "u"};
    DisplayModel m(cfg);
    DisplayInput in;
    const Screen s = m.build(in, 0);
    CHECK(s.values.size() == 3);
    CHECK(s.values[0].key == "p");
    CHECK(s.values[1].key == "i");
    CHECK(s.values[2].key == "u");
    CHECK(s.pages == 1);
  }

  WK_CASE("Unbekannte Kennungen werden uebergangen, nicht angezeigt") {
    Config cfg;
    cfg.release.values = {"thr", "gibtsnicht", "uptime"};
    DisplayModel m(cfg);
    DisplayInput in;
    const Screen s = m.build(in, 0);
    // Lieber eine Zeile weniger als eine Zeile "?".
    CHECK(s.values.size() == 2);
    CHECK(s.values[0].key == "thr");
    CHECK(s.values[1].key == "uptime");
  }

  WK_CASE("Mehr Werte als eine Seite fasst ergeben mehrere Seiten") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    const Screen s = m.build(in, 0);
    // 18 eingebaute Werte, 8 je Seite -> 3 Seiten.
    CHECK(s.pages == 3);
    CHECK(static_cast<int>(s.values.size()) == kLinesPerPage);
  }

  WK_CASE("Blaettern zeigt andere Werte") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    const Screen s0 = m.build(in, 0);
    m.nextPage(s0.pages);
    const Screen s1 = m.build(in, 0);
    CHECK(s1.page == 1);
    CHECK(s1.values[0].key != s0.values[0].key);
  }

  WK_CASE("Ein Wisch ueber die letzte Seite hinaus bleibt stehen") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    const int pages = m.build(in, 0).pages;
    for (int i = 0; i < 20; ++i) m.nextPage(pages);
    // Nicht zurueck auf Seite 1: Wer liest, verliert sonst die
    // Orientierung.
    CHECK(m.page() == pages - 1);
    for (int i = 0; i < 20; ++i) m.prevPage();
    CHECK(m.page() == 0);
  }

  WK_CASE("Die letzte Seite ist nicht leer") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    const int pages = m.build(in, 0).pages;
    m.setPage(pages - 1);
    const Screen s = m.build(in, 0);
    CHECK(!s.values.empty());
  }

  WK_CASE("Weniger Werte zieht die Seitenzahl nach") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    m.setPage(2);
    CHECK(m.build(in, 0).page == 2);
    // Jemand kuerzt die Liste in der Oberflaeche auf zwei Werte,
    // waehrend Seite 3 angezeigt wird.
    cfg.release.values = {"thr", "uptime"};
    const Screen s = m.build(in, 0);
    CHECK(s.pages == 1);
    CHECK(s.page == 0);
    CHECK(!s.values.empty());
  }

  // -------------------------------------------------------------------
  // Kennungen und Beschriftungen
  // -------------------------------------------------------------------

  WK_CASE("Jede Kennung hat eine Beschriftung") {
    for (const std::string& k : DisplayModel::allKeys()) {
      CHECK(std::string(DisplayModel::labelFor(k)) != "?");
    }
    CHECK(std::string(DisplayModel::labelFor("gibtsnicht")) == "?");
  }

  WK_CASE("Jede Kennung ergibt auch eine Zeile") {
    // Sonst stuende eine Kennung in der Auswahlliste der Oberflaeche,
    // die auf der Anzeige nie erscheint.
    Config cfg;
    cfg.features = Features::all();
    cfg.release.values = DisplayModel::allKeys();
    DisplayModel m(cfg);
    DisplayInput in;
    const auto lines = allLines(m, in);
    CHECK(lines.size() == DisplayModel::allKeys().size());
  }

  WK_CASE("Jede Zustandsfarbe hat einen Namen") {
    const StatusColor all[] = {StatusColor::Off,    StatusColor::White,
                               StatusColor::Blue,   StatusColor::Green,
                               StatusColor::Yellow, StatusColor::Red};
    for (StatusColor c : all) CHECK(std::string(toString(c)) != "?");
  }
}

// =====================================================================
// Berstgefahr im Dialogfeld
// =====================================================================
void run_display_hazard_tests() {
  std::printf("Anzeige: Berstgefahr im Dialogfeld\n");

  WK_CASE("Der Hinweis steht bei jeder Anforderung") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = true;
    in.prompt.is_reconfirm = false;
    in.prompt.who = "Geraet 192.168.1.42";
    in.prompt.remaining_ms = 47000;
    const Screen s = m.build(in, 0);
    CHECK(s.prompt);
    CHECK(!s.prompt_hazard1.empty());
    CHECK(!s.prompt_hazard2.empty());
    CHECK(s.prompt_hazard1.find("BERSTGEFAHR") != std::string::npos);
  }

  WK_CASE("Und auch bei der Nachbestaetigung im Lauf") {
    // Gerade dann: Da dreht der Rotor schon.
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = true;
    in.prompt.is_reconfirm = true;
    in.prompt.remaining_ms = 17000;
    const Screen s = m.build(in, 0);
    CHECK(s.prompt_hazard1.find("BERSTGEFAHR") != std::string::npos);
    CHECK(!s.prompt_hazard2.empty());
  }

  WK_CASE("Die Zeilen passen in das Dialogfeld") {
    // Der Fehler, den die PNG-Vorschau schon einmal gefunden hat: Text,
    // der ueber den Rahmen hinauslaeuft. Hier als Test, damit es nicht
    // vom Hinsehen abhaengt.
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = true;
    in.prompt.who = "Geraet 192.168.1.42";
    const Screen s = m.build(in, 0);
    CHECK(s.prompt_hazard1.size() <= kPromptMaxChars);
    CHECK(s.prompt_hazard2.size() <= kPromptMaxChars);
    CHECK(s.prompt_who.size() <= kPromptMaxChars);
    CHECK(s.prompt_title.size() <= kPromptMaxChars);
  }

  WK_CASE("Ohne Dialogfeld steht da nichts") {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.prompt.active = false;
    const Screen s = m.build(in, 0);
    CHECK(!s.prompt);
    CHECK(s.prompt_hazard1.empty());
    CHECK(s.prompt_hazard2.empty());
  }
}

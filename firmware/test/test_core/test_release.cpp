// SPDX-License-Identifier: MIT
// Host tests for release.
// =====================================================================
// Freigabe mit Bestaetigung am Geraet
//
// Geprueft werden alle Fristen, Ablehnung, Countdown, Ausfall der
// Anzeige, Neustart und Stopp waehrend der Nachfrage - also genau die
// Faelle, in denen eine Freigabe faelschlich bestehen bleiben koennte.
//
// Die Zeit kommt von aussen. Eine Frist von fuenf Minuten laesst sich
// damit in einer Zeile durchfahren, statt fuenf Minuten zu warten.
// =====================================================================
#include <string>

#include "Config.h"
#include "ReleaseGate.h"
#include "test_support.h"

using namespace wk;

namespace {

/// Rahmen: haelt die Zeit und das Lebenszeichen der Anzeige.
struct Rig {
  ReleaseGate gate;
  uint32_t t = 1000;        // nicht bei 0 anfangen: 0 ist ein Sonderwert
  bool display = true;

  Rig() {
    gate.begin(t);
    gate.takeNote();
    tick(0);
  }

  /// Zeit vorstellen und dabei die Anzeige am Leben halten. Das
  /// Lebenszeichen kommt in Schritten von 100 ms, damit die
  /// Ueberwachung nicht einfach uebersprungen wird.
  void tick(uint32_t ms) {
    const uint32_t target = t + ms;
    while (t < target) {
      const uint32_t step = std::min<uint32_t>(100, target - t);
      t += step;
      if (display) gate.displayAlive(t);
      gate.update(t);
    }
    if (ms == 0) {
      if (display) gate.displayAlive(t);
      gate.update(t);
    }
  }

  void sec(double s) { tick(static_cast<uint32_t>(s * 1000.0)); }
};

}  // namespace

void run_release_tests() {
  std::printf("Freigabe mit Bestaetigung am Geraet\n");

  // -------------------------------------------------------------------
  // Grundzustand
  // -------------------------------------------------------------------

  WK_CASE("Nach dem Start: kein Auftrag, keine Freigabe") {
    Rig r;
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
    CHECK(!r.gate.wantsRampDown());
  }

  WK_CASE("Der Wiederanlaufschutz steht im Protokoll") {
    ReleaseGate g;
    g.begin(0);
    const auto n = g.takeNote();
    CHECK(n.valid);
    CHECK(n.code == "release.locked");
    // Und nur einmal: Beim zweiten Abholen ist nichts mehr da.
    CHECK(!g.takeNote().valid);
  }

  WK_CASE("Neustart loescht eine bestehende Freigabe") {
    Rig r;
    r.gate.request("Messrechner", r.t);
    r.gate.confirm(r.t);
    CHECK(r.gate.releaseGranted());
    // begin() ist, was nach einem Neustart geschieht.
    r.gate.begin(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
    CHECK(r.gate.lastEnd() == ReleaseEnd::Restart);
  }

  // -------------------------------------------------------------------
  // Anforderung und Bestaetigung
  // -------------------------------------------------------------------

  WK_CASE("Anfordern allein gibt noch nichts frei") {
    Rig r;
    CHECK(r.gate.request("Handy im Labor", r.t));
    CHECK(r.gate.state() == ReleaseState::Requested);
    // Das ist der Kern der ganzen Sache: Die Anforderung aus der
    // Oberflaeche erzeugt KEINE Freigabe.
    CHECK(!r.gate.releaseGranted());
  }

  WK_CASE("Der Name des Anfordernden steht in der Nachfrage") {
    Rig r;
    r.gate.request("Handy im Labor", r.t);
    const auto p = r.gate.prompt(r.t);
    CHECK(p.active);
    CHECK(!p.is_reconfirm);
    CHECK(p.who == "Handy im Labor");
  }

  WK_CASE("Ein Anfordernder ohne Namen heisst 'unbekannt'") {
    Rig r;
    r.gate.request("", r.t);
    CHECK(r.gate.prompt(r.t).who == "unbekannt");
  }

  WK_CASE("Erst die Bestaetigung am Geraet gibt frei") {
    Rig r;
    r.gate.request("Handy", r.t);
    CHECK(r.gate.confirm(r.t));
    CHECK(r.gate.state() == ReleaseState::GrantedIdle);
    CHECK(r.gate.releaseGranted());
  }

  WK_CASE("Zweite Anforderung waehrend einer laufenden wird abgewiesen") {
    Rig r;
    CHECK(r.gate.request("A", r.t));
    // Sonst liesse sich die Frist beliebig verlaengern, ohne dass
    // jemand hinsieht.
    CHECK(!r.gate.request("B", r.t));
    CHECK(r.gate.prompt(r.t).who == "A");
  }

  WK_CASE("Anforderung bei bestehender Freigabe wird abgewiesen") {
    Rig r;
    r.gate.request("A", r.t);
    r.gate.confirm(r.t);
    CHECK(!r.gate.request("B", r.t));
  }

  WK_CASE("Bestaetigen ins Leere erzeugt keine Freigabe") {
    Rig r;
    // Wichtig: Sonst koennte ein Tastendruck auf Vorrat die naechste
    // Anforderung ohne Hinsehen bestaetigen.
    CHECK(!r.gate.confirm(r.t));
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
  }

  WK_CASE("Ablehnen ins Leere tut nichts") {
    Rig r;
    CHECK(!r.gate.reject(r.t));
    CHECK(r.gate.state() == ReleaseState::NoJob);
  }

  // -------------------------------------------------------------------
  // Ablehnung
  // -------------------------------------------------------------------

  WK_CASE("Ablehnen am Geraet beendet die Anforderung") {
    Rig r;
    r.gate.request("Handy", r.t);
    CHECK(r.gate.reject(r.t));
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
    CHECK(r.gate.lastEnd() == ReleaseEnd::Rejected);
  }

  WK_CASE("Abgelehnt und verfallen sind verschiedene Vorgaenge") {
    // Fuer den Anfordernden sieht beides gleich aus - einmal hat
    // jemand nein gesagt, einmal hat niemand hingesehen. Das gehoert
    // unterschieden.
    Rig a;
    a.gate.request("Handy", a.t);
    a.gate.reject(a.t);
    CHECK(a.gate.lastEnd() == ReleaseEnd::Rejected);

    Rig b;
    b.gate.request("Handy", b.t);
    b.sec(61.0);
    CHECK(b.gate.lastEnd() == ReleaseEnd::RequestExpired);

    CHECK(std::string(releaseEndCode(ReleaseEnd::Rejected)) !=
          std::string(releaseEndCode(ReleaseEnd::RequestExpired)));
  }

  // -------------------------------------------------------------------
  // Frist der Anforderung: 60 s
  // -------------------------------------------------------------------

  WK_CASE("Anforderung verfaellt nach 60 s") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.sec(59.0);
    CHECK(r.gate.state() == ReleaseState::Requested);
    r.sec(2.0);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(r.gate.lastEnd() == ReleaseEnd::RequestExpired);
  }

  WK_CASE("Die Restzeit der Anforderung zaehlt herunter") {
    Rig r;
    r.gate.request("Handy", r.t);
    CHECK(r.gate.prompt(r.t).remaining_ms == 60000);
    r.sec(20.0);
    const uint32_t left = r.gate.prompt(r.t).remaining_ms;
    CHECK(left > 39000 && left <= 40000);
    // Und laeuft nicht unter null durch (sonst stuenden dort 49 Tage).
    r.sec(100.0);
    CHECK(r.gate.remainingMs(r.t) == 0);
  }

  // -------------------------------------------------------------------
  // Frist im Stillstand: 60 s
  // -------------------------------------------------------------------

  WK_CASE("Freigabe im Stillstand verfaellt, wenn nicht angefahren wird") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.sec(59.0);
    CHECK(r.gate.releaseGranted());
    r.sec(2.0);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(r.gate.lastEnd() == ReleaseEnd::IdleExpired);
    // Ein stehender Ventilator wird dabei NICHT heruntergefahren - er
    // steht ja schon.
    CHECK(!r.gate.wantsRampDown());
  }

  WK_CASE("Anfahren innerhalb der Frist haelt die Freigabe") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.sec(30.0);
    r.gate.noteStarted(r.t);
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);
    // Jetzt gilt die Laufzeitfrist, nicht mehr die Stillstandsfrist.
    r.sec(60.0);
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);
    CHECK(r.gate.releaseGranted());
  }

  WK_CASE("Anfahren ohne Freigabe aendert nichts") {
    Rig r;
    r.gate.noteStarted(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
  }

  // -------------------------------------------------------------------
  // Nachbestaetigung im Lauf: alle 5 min, Countdown 30 s
  // -------------------------------------------------------------------

  WK_CASE("Nach 5 min Lauf wird nachgefragt") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(299.0);
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);
    r.sec(2.0);
    CHECK(r.gate.state() == ReleaseState::Reconfirm);
    // Der Ventilator laeuft waehrend der Nachfrage weiter.
    CHECK(r.gate.releaseGranted());
    CHECK(!r.gate.wantsRampDown());
  }

  WK_CASE("Die Nachfrage ist als solche erkennbar") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    const auto p = r.gate.prompt(r.t);
    CHECK(p.active);
    CHECK(p.is_reconfirm);     // nicht dieselbe Nachfrage wie am Anfang
    // Die Nachfrage begann bei 300 s, wir stehen bei 301 s - also sind
    // rund 29 s uebrig, nicht 30. Genau das soll der Countdown zeigen:
    // die Restzeit, nicht die Gesamtfrist.
    CHECK(p.remaining_ms <= 29000 && p.remaining_ms >= 28900);
  }

  WK_CASE("Nachbestaetigen setzt die 5 min neu") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    CHECK(r.gate.state() == ReleaseState::Reconfirm);
    CHECK(r.gate.confirm(r.t));
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);
    // Weitere 4 Minuten ohne neue Nachfrage.
    r.sec(240.0);
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);
    // Dann wieder.
    r.sec(70.0);
    CHECK(r.gate.state() == ReleaseState::Reconfirm);
  }

  WK_CASE("Ohne Nachbestaetigung faehrt der Ventilator herunter") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    CHECK(r.gate.state() == ReleaseState::Reconfirm);
    r.sec(31.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    CHECK(r.gate.wantsRampDown());
    CHECK(r.gate.lastEnd() == ReleaseEnd::NotReconfirmed);
    // Die Freigabe ist weg - aber erst, wenn er steht, ist der Vorgang
    // zu Ende.
    CHECK(!r.gate.releaseGranted());
    r.gate.noteStopped(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.wantsRampDown());
  }

  WK_CASE("Ablehnen im Lauf faehrt herunter, statt sofort abzuschalten") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    CHECK(r.gate.reject(r.t));
    // Normale Rampe, keine Notbremsung: Ein abgelehnter Zeitgeber ist
    // kein Grund, das Laufrad hart abzubremsen.
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    CHECK(r.gate.wantsRampDown());
  }

  WK_CASE("Das Herunterfahren wird nicht durch einen Zeitgeber abgebrochen") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    r.sec(31.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    // Auch nach zehn Minuten noch: Lapsing endet, wenn der Ventilator
    // steht, nicht nach Ablauf einer Frist. Sonst stuende die Rampe
    // mittendrin ohne Zustand da.
    r.sec(600.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    CHECK(r.gate.wantsRampDown());
  }

  // -------------------------------------------------------------------
  // Stopp hat Vorrang
  // -------------------------------------------------------------------

  WK_CASE("Stopp waehrend der Anforderung") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.webStop(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.prompt(r.t).active);   // Dialogfeld verschwindet
  }

  WK_CASE("Stopp waehrend der Nachfrage im Lauf") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    CHECK(r.gate.state() == ReleaseState::Reconfirm);
    r.gate.webStop(r.t);
    // Stopp geht direkt auf KEIN AUFTRAG, nicht ueber Lapsing: Den
    // Herunterlauf steuert in diesem Fall der Regler, nicht die
    // Freigabe.
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
    CHECK(r.gate.lastEnd() == ReleaseEnd::StoppedByWeb);
  }

  WK_CASE("Stopp wirkt aus jedem Zustand und scheitert nie") {
    for (int phase = 0; phase < 5; ++phase) {
      Rig r;
      if (phase >= 1) r.gate.request("Handy", r.t);
      if (phase >= 2) r.gate.confirm(r.t);
      if (phase >= 3) r.gate.noteStarted(r.t);
      if (phase >= 4) r.sec(301.0);
      r.gate.webStop(r.t);
      CHECK(!r.gate.releaseGranted());
    }
  }

  WK_CASE("Stoerung loescht die Freigabe") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.gate.noteFault(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(r.gate.lastEnd() == ReleaseEnd::Fault);
    const auto n = r.gate.takeNote();
    CHECK(n.valid && n.warn);     // als Warnung, nicht als Hinweis
  }

  WK_CASE("Eine Freigabe ueberlebt den Stillstand nicht") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(60.0);
    // Jemand haelt in der Oberflaeche an, der Ventilator kommt zum
    // Stehen. Die Freigabe darf jetzt nicht bestehen bleiben - sonst
    // liesse sich ohne neue Bestaetigung wieder anfahren.
    r.gate.noteStopped(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
  }

  // -------------------------------------------------------------------
  // Ausfall der Anzeige
  // -------------------------------------------------------------------

  WK_CASE("Ohne Anzeige ist keine Anforderung moeglich") {
    ReleaseGate g;
    g.begin(0);
    g.update(1000);
    // Es hat sich nie eine Anzeige gemeldet.
    CHECK(!g.displayPresent(1000));
    CHECK(!g.request("Handy", 1000));
    CHECK(g.state() == ReleaseState::NoJob);
  }

  WK_CASE("Ausfall im Lauf faehrt herunter") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(10.0);
    CHECK(r.gate.releaseGranted());
    // Ab jetzt kein Lebenszeichen mehr - ein eingefrorenes Bild sieht
    // aus wie ein gueltiges.
    r.display = false;
    r.sec(1.5);
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);  // noch nicht
    r.sec(1.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    CHECK(r.gate.wantsRampDown());
    CHECK(r.gate.lastEnd() == ReleaseEnd::DisplayLost);
  }

  WK_CASE("Ausfall im Stillstand loescht die Freigabe ohne Rampe") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.display = false;
    r.sec(3.0);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.wantsRampDown());    // er steht ja
    CHECK(r.gate.lastEnd() == ReleaseEnd::DisplayLost);
  }

  WK_CASE("Ausfall waehrend der Anforderung bricht sie ab") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.display = false;
    r.sec(3.0);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.prompt(r.t).active);
  }

  WK_CASE("Der Ausfall steht als Warnung im Protokoll") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.takeNote();
    r.display = false;
    r.sec(3.0);
    const auto n = r.gate.takeNote();
    CHECK(n.valid && n.warn);
    CHECK(n.code == "release.display_lost");
  }

  WK_CASE("Mit 'Freigabe ohne Anzeige' geht es auch ohne") {
    ReleaseGate g;
    g.setAllowWithoutDisplay(true);
    g.begin(0);
    // Keine Anzeige, kein Lebenszeichen - und trotzdem bedienbar.
    // Das ist der ausdrueckliche Pruefbetrieb, Vorgabe ist aus.
    CHECK(g.displayPresent(1000));
    CHECK(g.request("Pruefstand", 1000));
    CHECK(g.confirm(1000));
    CHECK(g.releaseGranted());
    g.noteStarted(1000);
    g.update(600000);
    // Die Fristen gelten trotzdem.
    CHECK(g.state() == ReleaseState::Reconfirm);
  }

  WK_CASE("Das Herunterfahren wird vom Anzeigeausfall nicht gestoert") {
    Rig r;
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(301.0);
    r.sec(31.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    // Faellt die Anzeige jetzt auch noch aus, aendert das nichts: Er
    // faehrt schon herunter, mehr ist nicht zu tun.
    r.display = false;
    r.sec(5.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
    CHECK(r.gate.wantsRampDown());
  }

  // -------------------------------------------------------------------
  // Fristen und ihre Grenzen
  // -------------------------------------------------------------------

  WK_CASE("Die Vorgabefristen sind die beauftragten") {
    ReleaseTimings t;
    CHECK(t.request_ms == 60000);      // 60 s Anforderung
    CHECK(t.idle_ms == 60000);         // 1 min Stillstand
    CHECK(t.running_ms == 300000);     // 5 min Lauf
    CHECK(t.reconfirm_ms == 30000);    // 30 s Countdown
  }

  WK_CASE("Fristen werden auf sinnvolle Grenzen begrenzt") {
    ReleaseTimings t;
    t.running_ms = 3600000;            // eine Stunde
    CHECK(t.clamp());
    CHECK(t.running_ms == ReleaseTimings::kRunningMax);   // 10 min
    CHECK(t.running_ms == 600000);

    ReleaseTimings u;
    u.running_ms = 1000;               // eine Sekunde
    CHECK(u.clamp());
    CHECK(u.running_ms == 60000);      // 1 min
  }

  WK_CASE("Der Countdown bleibt kuerzer als der Abstand") {
    // Sonst stuende die naechste Nachfrage an, bevor die vorige
    // beantwortet ist - eine Nachfrage, die man nicht gewinnen kann.
    ReleaseTimings t;
    t.running_ms = 60000;
    t.reconfirm_ms = 60000;
    CHECK(t.clamp());
    CHECK(t.reconfirm_ms < t.running_ms);
  }

  WK_CASE("Sinnvolle Fristen bleiben unveraendert") {
    ReleaseTimings t;
    CHECK(!t.clamp());
    ReleaseTimings u;
    u.running_ms = 120000;             // 2 min, erlaubt
    CHECK(!u.clamp());
    CHECK(u.running_ms == 120000);
  }

  WK_CASE("Geaenderte Fristen werden auch benutzt") {
    Rig r;
    ReleaseTimings t;
    t.running_ms = 60000;              // 1 min statt 5
    t.reconfirm_ms = 10000;            // 10 s Countdown
    CHECK(!t.clamp());
    r.gate.setTimings(t);
    r.gate.request("Handy", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.sec(61.0);
    CHECK(r.gate.state() == ReleaseState::Reconfirm);
    r.sec(11.0);
    CHECK(r.gate.state() == ReleaseState::Lapsing);
  }

  // -------------------------------------------------------------------
  // Benennung
  // -------------------------------------------------------------------

  WK_CASE("Jeder Zustand hat Kennung und Klartext") {
    const ReleaseState all[] = {
        ReleaseState::NoJob,          ReleaseState::Requested,
        ReleaseState::GrantedIdle,    ReleaseState::GrantedRunning,
        ReleaseState::Reconfirm,      ReleaseState::Lapsing};
    for (ReleaseState s : all) {
      CHECK(std::string(toString(s)) != "?");
      CHECK(std::string(releaseStateText(s)) != "?");
      CHECK(std::string(releaseStateText(s)).size() > 3);
    }
  }

  WK_CASE("Jedes Ende hat Kennung und Klartext") {
    const ReleaseEnd all[] = {
        ReleaseEnd::None,           ReleaseEnd::Rejected,
        ReleaseEnd::RequestExpired, ReleaseEnd::IdleExpired,
        ReleaseEnd::NotReconfirmed, ReleaseEnd::StoppedByWeb,
        ReleaseEnd::Fault,          ReleaseEnd::DisplayLost,
        ReleaseEnd::Restart};
    for (ReleaseEnd e : all) {
      CHECK(std::string(releaseEndCode(e)) != "?");
      CHECK(std::string(releaseEndText(e)) != "?");
    }
  }

  // -------------------------------------------------------------------
  // Ein vollstaendiger Messlauf
  // -------------------------------------------------------------------

  WK_CASE("Ein Messlauf ueber 12 Minuten mit zwei Nachbestaetigungen") {
    Rig r;
    CHECK(r.gate.request("Messrechner", r.t));
    r.sec(8.0);                               // jemand geht zum Kasten
    CHECK(r.gate.confirm(r.t));
    r.sec(5.0);
    r.gate.noteStarted(r.t);

    for (int i = 0; i < 2; ++i) {
      r.sec(301.0);
      CHECK(r.gate.state() == ReleaseState::Reconfirm);
      CHECK(r.gate.releaseGranted());         // laeuft weiter
      r.sec(12.0);                            // Weg zum Kasten
      CHECK(r.gate.confirm(r.t));
      CHECK(r.gate.state() == ReleaseState::GrantedRunning);
    }

    r.sec(60.0);
    CHECK(r.gate.releaseGranted());
    // Messung zu Ende, Stopp in der Oberflaeche.
    r.gate.webStop(r.t);
    r.gate.noteStopped(r.t);
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(!r.gate.releaseGranted());
  }
}

// =====================================================================
// Die Freigabe in der Konfiguration
// =====================================================================
void run_release_config_tests() {
  std::printf("Freigabe in der Konfiguration\n");

  WK_CASE("Vorgabe: Freigabe ohne Anzeige ist AUS") {
    Config cfg;
    // Das ist die wichtigste Vorgabe dieses ganzen Blocks.
    CHECK(!cfg.release.allow_without_display);
  }

  WK_CASE("Vorgabe: Controller wird erkannt") {
    Config cfg;
    CHECK(cfg.release.controller == "auto");
  }

  WK_CASE("Unsinnige Fristen werden begrenzt und angemerkt") {
    Config cfg;
    cfg.release.timings.running_ms = 7200000;   // zwei Stunden
    std::vector<std::string> notes;
    cfg.validate(&notes);
    CHECK(cfg.release.timings.running_ms == ReleaseTimings::kRunningMax);
    CHECK(!notes.empty());
  }

  WK_CASE("Ein unbekannter Controller faellt auf 'auto' zurueck") {
    Config cfg;
    cfg.release.controller = "ili9341";         // gibt es hier nicht
    std::vector<std::string> notes;
    cfg.validate(&notes);
    CHECK(cfg.release.controller == "auto");
    CHECK(!notes.empty());
  }

  WK_CASE("Freigabe ohne Anzeige wird bei jedem Laden angemerkt") {
    Config cfg;
    cfg.release.allow_without_display = true;
    std::vector<std::string> notes;
    cfg.validate(&notes);
    // Wer ohne bestaetigende Anzeige faehrt, soll es jedes Mal lesen.
    bool warnt = false;
    for (const std::string& n : notes) {
      if (n.find("ohne Anzeige") != std::string::npos) warnt = true;
    }
    CHECK(warnt);
  }

  WK_CASE("Die Freigabe ueberlebt den Weg durch JSON") {
    Config a;
    a.release.timings.running_ms = 120000;      // 2 min
    a.release.timings.reconfirm_ms = 20000;
    a.release.allow_without_display = true;
    a.release.controller = "st7796s";
    a.release.backlight_pct = 55.0f;
    a.release.values = {"thr", "u", "i", "p"};
    const std::string json = a.toJson(false);

    Config b;
    CHECK(b.fromJson(json, nullptr));
    CHECK(b.release.timings.running_ms == 120000);
    CHECK(b.release.timings.reconfirm_ms == 20000);
    CHECK(b.release.allow_without_display);
    CHECK(b.release.controller == "st7796s");
    CHECK_NEAR(b.release.backlight_pct, 55.0f, 0.01);
    CHECK(b.release.values.size() == 4);
    CHECK(b.release.values[0] == "thr");
    CHECK(b.release.values[3] == "p");
  }

  WK_CASE("Der Schalter laesst sich auch wieder ausschalten") {
    // JSON mit `| default` liest false als "nicht gesetzt", wenn man
    // nicht aufpasst - dann liesse sich ein einmal gesetzter Schalter
    // nie wieder loeschen. Hier wird genau das geprueft.
    Config a;
    a.release.allow_without_display = true;
    const std::string on = a.toJson(false);

    Config b;
    b.release.allow_without_display = true;
    CHECK(b.fromJson(on, nullptr));
    CHECK(b.release.allow_without_display);

    a.release.allow_without_display = false;
    const std::string off = a.toJson(false);
    CHECK(b.fromJson(off, nullptr));
    CHECK(!b.release.allow_without_display);
  }

  WK_CASE("Die Grenzen stehen im JSON, damit die Oberflaeche sie kennt") {
    Config a;
    const std::string json = a.toJson(false);
    // Die Oberflaeche soll die Schieberbereiche nicht selbst mit
    // Zahlen fuellen, die hier schon stehen.
    CHECK(json.find("running_min") != std::string::npos);
    CHECK(json.find("running_max") != std::string::npos);
  }
}

// =====================================================================
// Berstgefahr und Schutzeinrichtungen
//
// Beides kam mit der Veroeffentlichung dazu. Der Rotor besteht aus
// 3D-gedruckten Teilen; wer ihn nachbaut, soll vor jeder Freigabe
// daran erinnert werden, und wer Reedkontakte nachruestet, soll sich
// darauf verlassen koennen.
// =====================================================================
void run_release_safety_tests() {
  std::printf("Freigabe: Berstgefahr und Schutzeinrichtungen\n");

  // --- Berstgefahr ---------------------------------------------------

  WK_CASE("Ohne bestaetigte Berstgefahr keine Anforderung") {
    Rig r;
    CHECK(!r.gate.request("Messrechner", r.t, false));
    CHECK(r.gate.state() == ReleaseState::NoJob);
    const ReleaseGate::Note n = r.gate.takeNote();
    CHECK(n.valid);
    CHECK(n.warn);
    CHECK(n.code == "release.hazard_unack");
  }

  WK_CASE("Mit Bestaetigung geht die Anforderung durch") {
    Rig r;
    CHECK(r.gate.request("Messrechner", r.t, true));
    CHECK(r.gate.state() == ReleaseState::Requested);
  }

  WK_CASE("Eine abgelehnte Anforderung blockiert die naechste nicht") {
    // Sonst waere ein vergessenes Feld im Messrechnerprogramm ein
    // Geraet, das sich bis zum Neustart nicht mehr anfordern laesst.
    Rig r;
    CHECK(!r.gate.request("Messrechner", r.t, false));
    r.gate.takeNote();
    CHECK(r.gate.request("Messrechner", r.t, true));
  }

  // --- Schutzeinrichtungen -------------------------------------------

  WK_CASE("Offene Schutzeinrichtungen lassen nicht anfordern") {
    Rig r;
    r.gate.setGuardsOk(false);
    CHECK(!r.gate.request("Handy im Labor", r.t));
    CHECK(r.gate.state() == ReleaseState::NoJob);
    const ReleaseGate::Note n = r.gate.takeNote();
    CHECK(n.valid);
    CHECK(n.warn);
    CHECK(n.code == "release.guards_open");
  }

  WK_CASE("Oeffnen im Stillstand loescht die Freigabe") {
    Rig r;
    r.gate.request("Handy im Labor", r.t);
    r.gate.confirm(r.t);
    CHECK(r.gate.releaseGranted());
    r.gate.setGuardsOk(false);
    r.tick(0);
    CHECK(!r.gate.releaseGranted());
    CHECK(r.gate.lastEnd() == ReleaseEnd::GuardsOpen);
  }

  WK_CASE("Oeffnen im Lauf faehrt mit der normalen Rampe herunter") {
    // Keine Notbremsung. Reedkontakte koennen kleben und Leitungen
    // stoeren; eine Notbremsung waere haeufiger als der Fall, fuer den
    // sie gedacht ist. Das Blech haelt den Rotor, nicht die Rampe.
    Rig r;
    r.gate.request("Handy im Labor", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.tick(1000);
    CHECK(r.gate.state() == ReleaseState::GrantedRunning);

    r.gate.setGuardsOk(false);
    r.tick(0);
    CHECK(r.gate.wantsRampDown());
    CHECK(!r.gate.releaseGranted());
    CHECK(r.gate.lastEnd() == ReleaseEnd::GuardsOpen);

    // Die Freigabe erlischt erst mit dem Stillstand, nicht durch eine
    // Frist - sonst risse sie mitten in der Rampe ab.
    r.tick(30000);
    CHECK(r.gate.wantsRampDown());
    r.gate.noteStopped(r.t);
    CHECK(!r.gate.wantsRampDown());
    CHECK(r.gate.state() == ReleaseState::NoJob);
  }

  WK_CASE("Wieder geschlossen heisst nicht wieder freigegeben") {
    // Die Freigabe kommt nicht von selbst zurueck. Jemand muss sie neu
    // anfordern und am Geraet bestaetigen - genau dann sieht naemlich
    // wieder jemand hin.
    Rig r;
    r.gate.request("Handy im Labor", r.t);
    r.gate.confirm(r.t);
    r.gate.setGuardsOk(false);
    r.tick(0);
    CHECK(!r.gate.releaseGranted());
    r.gate.setGuardsOk(true);
    r.tick(5000);
    CHECK(!r.gate.releaseGranted());
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(r.gate.request("Handy im Labor", r.t));
  }

  WK_CASE("Der Grund steht im Protokoll, nicht nur die Wirkung") {
    // Fehlende Anzeige und offene Schutzeinrichtungen enden beide mit
    // einer erloschenen Freigabe. Beim Nachlesen ist der Unterschied
    // genau das, was man braucht.
    Rig a;
    a.gate.request("x", a.t);
    a.gate.confirm(a.t);
    a.gate.setGuardsOk(false);
    a.tick(0);
    CHECK(std::string(releaseEndCode(a.gate.lastEnd())) == "guards_open");

    Rig b;
    b.gate.request("x", b.t);
    b.gate.confirm(b.t);
    b.display = false;
    b.tick(5000);
    CHECK(std::string(releaseEndCode(b.gate.lastEnd())) == "display_lost");
  }

  WK_CASE("Stopp in der Oberflaeche behaelt Vorrang") {
    // Auch wenn gerade wegen der Schutzeinrichtungen heruntergefahren
    // wird: Ein Stopp aus der Oberflaeche bleibt der kuerzeste Weg und
    // wird nicht von der Rampe ueberstimmt.
    Rig r;
    r.gate.request("x", r.t);
    r.gate.confirm(r.t);
    r.gate.noteStarted(r.t);
    r.gate.setGuardsOk(false);
    r.tick(0);
    CHECK(r.gate.wantsRampDown());
    r.gate.webStop(r.t);
    CHECK(!r.gate.wantsRampDown());
    CHECK(r.gate.state() == ReleaseState::NoJob);
    CHECK(r.gate.lastEnd() == ReleaseEnd::StoppedByWeb);
  }
}

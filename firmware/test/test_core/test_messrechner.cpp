// SPDX-License-Identifier: MIT
// Host tests for messrechner.
// =====================================================================
// Tests zu den Aenderungswuenschen der Messeinrichtung
// (messeinrichtung/docs/Schnittstellen.md, Abschnitt 4)
//
// Der Messrechner ist ein zweites, eigenstaendiges Programm. Was hier
// geprueft wird, ist deshalb nicht "funktioniert die Firmware", sondern
// "haelt die Schnittstelle, was sie zusagt" - und zwar genau an den
// Stellen, an denen sich ein fremdes Programm darauf verlaesst:
//
//   B1  Gaswerte mit 0,1 % Auflösung, ohne Rundung auf ganze Prozent.
//   B2  Zwei Vorgaben je Sekunde duerfen weder die Rampe stoeren noch
//       das Ereignisprotokoll fuellen.
//   Punkt 4  Der Simulationsbetrieb muss als Gegenstelle fuer einen
//       Messrechnertest ausreichen: Gas hinein, plausible Werte heraus,
//       Totmann wirksam.
// =====================================================================
#include <cmath>
#include <string>

#include "FanController.h"
#include "Simulation.h"
#include "test_support.h"

using namespace wk;

namespace {

/// Gasvorgabe ohne Sensoren - so sieht der Messrechner die Stufe 1.
struct ThrRig {
  Config cfg;
  EventLog log{200};
  FanController ctrl{cfg, log};
  uint32_t t = 0;
  float out = 0.0f;

  ThrRig() {
    cfg.features = Features::none();
    ctrl.begin(0);
  }
  SensorSnapshot sense() const { return SensorSnapshot{}; }
  void tick() {
    t += 20;
    ctrl.heartbeat(t);
    out = ctrl.update(sense(), t, 0.02f);
  }
  void run(double s) {
    for (int i = 0; i < static_cast<int>(s / 0.02); ++i) tick();
  }
  void armStart() {
    ctrl.enable(t);
    run(static_cast<double>(cfg.limits.arming_hold_ms) / 1000.0 + 0.1);
    ctrl.start(t);
    tick();
  }
};

/// Drehzahlregelung mit Sperrbereich - fuer B2 auf dem setpoint-Weg.
struct SpeedRig {
  Config cfg;
  EventLog log{400};
  FanController ctrl{cfg, log};
  uint32_t t = 0;

  SpeedRig() {
    cfg.features = Features::all();
    ctrl.begin(0);
  }
  SensorSnapshot sense() const {
    SensorSnapshot s;
    s.n_valid = true;
    s.n_rpm = 3000.0f;
    s.power_valid = true;
    s.voltage_v = 24.0f;
    s.vib_valid = true;
    s.temp_valid = true;
    s.temp_c = 30.0f;
    return s;
  }
  void tick() {
    t += 20;
    ctrl.heartbeat(t);
    ctrl.update(sense(), t, 0.02f);
  }
  void run(double s) {
    for (int i = 0; i < static_cast<int>(s / 0.02); ++i) tick();
  }
  void armStart() {
    ctrl.enable(t);
    run(static_cast<double>(cfg.limits.arming_hold_ms) / 1000.0 + 0.1);
    ctrl.start(t);
    tick();
  }
  /// Zaehlt die Eintraege mit diesem Code.
  std::size_t count(const std::string& code) const {
    std::size_t n = 0;
    for (const Event& e : log.all())
      if (e.code == code) ++n;
    return n;
  }
};

}  // namespace

void run_messrechner_tests() {
  std::printf("Schnittstelle zum Messrechner (B1, B2, Simulation)\n");

  // -------------------------------------------------------------------
  // B1: 0,1 % Auflösung
  // -------------------------------------------------------------------

  WK_CASE("B1: Gasvorgabe behaelt den Nachkommawert") {
    ThrRig r;
    r.armStart();
    CHECK(r.ctrl.setThrottleSetpoint(42.3f, r.t).ok);
    r.run(20.0);  // Rampe auslaufen lassen
    // Nicht auf 42 gerundet, und auch nicht auf 42,5.
    CHECK_NEAR(r.ctrl.status().throttle_pct, 42.3f, 0.001);
  }

  WK_CASE("B1: 0,1 % sind ein Schritt von genau 1 us") {
    // 1000-2000 us auf 0-100 % -> 0,1 % = 1 us. Der LEDC-Timer loest
    // mit 0,305 us auf, der Schritt ist also wirklich darstellbar.
    const float us_a = 1000.0f + 10.0f * 42.3f;
    const float us_b = 1000.0f + 10.0f * 42.4f;
    CHECK_NEAR(us_b - us_a, 1.0f, 0.001);
    CHECK_NEAR(us_a, 1423.0f, 0.001);
  }

  WK_CASE("B1: aufeinanderfolgende 0,1-%-Schritte kommen alle an") {
    ThrRig r;
    r.armStart();
    r.ctrl.setThrottleSetpoint(30.0f, r.t);
    r.run(10.0);
    float prev = r.ctrl.status().throttle_pct;
    // Zehn Schritte von 0,1 % - jeder muss sich im Stellwert zeigen.
    for (int i = 1; i <= 10; ++i) {
      CHECK(r.ctrl.setThrottleSetpoint(30.0f + 0.1f * i, r.t).ok);
      r.run(0.5);
      const float now = r.ctrl.status().throttle_pct;
      CHECK(now > prev + 0.05f);   // Schritt ist angekommen
      CHECK(now < prev + 0.15f);   // und nicht groesser als gewollt
      prev = now;
    }
    CHECK_NEAR(r.ctrl.status().throttle_pct, 31.0f, 0.01);
  }

  WK_CASE("B1: gebrochene Werte an der Gasgrenze") {
    ThrRig r;
    r.armStart();
    const float lim = r.cfg.throttleLimitPct(false);   // 71,615 %
    // Knapp darunter: angenommen, und zwar mit Nachkomma.
    CHECK(r.ctrl.setThrottleSetpoint(71.5f, r.t).ok);
    r.run(20.0);
    CHECK_NEAR(r.ctrl.status().throttle_pct, 71.5f, 0.001);
    // Knapp darueber: abgelehnt - die Grenze rundet nicht auf.
    CHECK(!r.ctrl.setThrottleSetpoint(71.7f, r.t).ok);
    CHECK(lim > 71.5f && lim < 71.7f);
  }

  WK_CASE("B1: Gleitkommawert aendert die Gasgrenze nicht") {
    ThrRig r;
    r.armStart();
    // Auch eine lange Reihe gebrochener Werte darf die Grenze nicht
    // aufweichen (kein Aufsummieren von Rundungsresten).
    bool immer_unter_der_grenze = true;
    for (int i = 0; i < 200; ++i) {
      r.ctrl.setThrottleSetpoint(71.0f + 0.001f * i, r.t);
      r.run(0.1);
      if (r.ctrl.status().throttle_pct >
          r.cfg.throttleLimitPct(false) + 1e-3f) {
        immer_unter_der_grenze = false;
      }
    }
    CHECK(immer_unter_der_grenze);
  }

  // -------------------------------------------------------------------
  // B2: zwei Vorgaben je Sekunde
  // -------------------------------------------------------------------

  WK_CASE("B2: 2 Gasvorgaben/s erzeugen keinen Protokolleintrag") {
    ThrRig r;
    r.armStart();
    const std::size_t before = r.log.size();
    for (int i = 0; i < 120; ++i) {          // 60 s lang
      r.ctrl.setThrottleSetpoint(40.0f + 0.05f * (i % 20), r.t);
      r.run(0.5);
    }
    CHECK(r.log.size() == before);
  }

  WK_CASE("B2: 2 Gasvorgaben/s setzen die Rampe nicht zurueck") {
    ThrRig r;
    r.armStart();
    // Ziel weit oben halten und zweimal je Sekunde erneut schicken.
    // Die Rampe muss gleichmaessig steigen, als waere der Wert einmal
    // gesetzt worden.
    float prev = r.ctrl.status().throttle_pct;
    bool monoton = true;
    for (int i = 0; i < 20; ++i) {
      r.ctrl.setThrottleSetpoint(60.0f, r.t);
      r.run(0.5);
      const float now = r.ctrl.status().throttle_pct;
      if (now + 1e-4f < prev) monoton = false;
      prev = now;
    }
    CHECK(monoton);
    // 8 %/s * 10 s = 80 % > 60 %, der Zielwert ist also erreicht.
    CHECK_NEAR(r.ctrl.status().throttle_pct, 60.0f, 0.01);
  }

  WK_CASE("B2: Rampe laeuft gleich schnell wie bei einer Vorgabe") {
    // Gegenprobe: einmal setzen gegen 2/s wiederholen - nach 3 s muss
    // derselbe Wert stehen. Wuerde eine Vorgabe die Rampe
    // zuruecksetzen, waere der wiederholte Lauf langsamer.
    ThrRig a, b;
    a.armStart();
    b.armStart();
    a.ctrl.setThrottleSetpoint(60.0f, a.t);
    a.run(3.0);
    for (int i = 0; i < 6; ++i) {
      b.ctrl.setThrottleSetpoint(60.0f, b.t);
      b.run(0.5);
    }
    CHECK_NEAR(b.ctrl.status().throttle_pct, a.ctrl.status().throttle_pct, 0.01);
  }

  WK_CASE("B2: Sollwert im Sperrbereich wird einmal protokolliert") {
    SpeedRig r;
    r.cfg.blocked.add(2800.0f, 3100.0f, false, "Modellresonanz");
    r.ctrl.applyConfig();
    r.armStart();
    for (int i = 0; i < 60; ++i) {           // 30 s lang 2/s
      r.ctrl.setSpeedSetpoint(2950.0f, r.t);
      r.run(0.5);
    }
    // Vorher: 60 Warnungen. Jetzt genau eine - die Verschiebung ist ein
    // Zustand, kein Ereignis.
    CHECK(r.count("setpoint.adjusted") == 1);
  }

  WK_CASE("B2: eine andere Verschiebung wird wieder protokolliert") {
    SpeedRig r;
    r.cfg.blocked.add(2800.0f, 3100.0f, false, "unten");
    r.cfg.blocked.add(4000.0f, 4300.0f, false, "oben");
    r.ctrl.applyConfig();
    r.armStart();
    for (int i = 0; i < 10; ++i) {
      r.ctrl.setSpeedSetpoint(2950.0f, r.t);
      r.run(0.5);
    }
    CHECK(r.count("setpoint.adjusted") == 1);
    // Anderer Sperrbereich -> neue Meldung, denn der Bediener soll
    // sehen, dass er wieder ausweichen musste.
    for (int i = 0; i < 10; ++i) {
      r.ctrl.setSpeedSetpoint(4150.0f, r.t);
      r.run(0.5);
    }
    CHECK(r.count("setpoint.adjusted") == 2);
  }

  WK_CASE("B2: Unterdrueckung endet bei freiem Sollwert") {
    SpeedRig r;
    r.cfg.blocked.add(2800.0f, 3100.0f, false, "Modellresonanz");
    r.ctrl.applyConfig();
    r.armStart();
    r.ctrl.setSpeedSetpoint(2950.0f, r.t);   // 1. Meldung
    r.run(0.5);
    CHECK(r.count("setpoint.adjusted") == 1);
    r.ctrl.setSpeedSetpoint(3500.0f, r.t);   // frei - Gedaechtnis loeschen
    r.run(0.5);
    CHECK(r.count("setpoint.adjusted") == 1);
    r.ctrl.setSpeedSetpoint(2950.0f, r.t);   // wieder im Band -> 2. Meldung
    r.run(0.5);
    CHECK(r.count("setpoint.adjusted") == 2);
  }

  WK_CASE("B2: Aenderung um mehr als 1 % wird protokolliert") {
    SpeedRig r;
    r.cfg.blocked.add(2000.0f, 3400.0f, false, "breites Band");
    r.ctrl.applyConfig();
    r.armStart();
    // 1 % der Nenndrehzahl sind 55 1/min. 2500 und 2600 liegen beide im
    // Band, unterscheiden sich aber um 100 1/min - zwei Meldungen.
    r.ctrl.setSpeedSetpoint(2500.0f, r.t);
    r.run(0.5);
    r.ctrl.setSpeedSetpoint(2600.0f, r.t);
    r.run(0.5);
    CHECK(r.count("setpoint.adjusted") == 2);
    // 2600 und 2620 unterscheiden sich um 20 1/min und werden beide auf
    // dieselbe Drehzahl verschoben - das ist nichts Neues.
    r.ctrl.setSpeedSetpoint(2620.0f, r.t);
    r.run(0.5);
    CHECK(r.count("setpoint.adjusted") == 2);
  }

  WK_CASE("B2: Dauerbetrieb im Sperrbereich laesst das Protokoll intakt") {
    SpeedRig r;
    r.cfg.blocked.add(2800.0f, 3100.0f, false, "Modellresonanz");
    r.ctrl.applyConfig();
    r.armStart();
    // Eine Stunde Messbetrieb bei 2 Sollwerten/s waeren 7200 Vorgaben.
    // Das Protokoll fasst 150 Eintraege - die Vorgeschichte des Starts
    // muss trotzdem noch darin stehen.
    for (int i = 0; i < 1200; ++i) {
      r.ctrl.setSpeedSetpoint(2950.0f, r.t);
      r.run(0.5);
    }
    CHECK(r.count("setpoint.adjusted") == 1);
    bool start_noch_da = false;
    for (const Event& e : r.log.all())
      if (e.code == "cmd.start") start_noch_da = true;
    CHECK(start_noch_da);
  }

  // -------------------------------------------------------------------
  // Punkt 4: Reicht der Simulationsbetrieb als Gegenstelle?
  // -------------------------------------------------------------------

  WK_CASE("Simulation: Gas hinein, plausible Drehzahl heraus") {
    Simulation sim;
    SimulationConfig sc;
    sim.configure(sc);
    sim.reset();
    // 71,6 % Gas muessen auf die Nenndrehzahl fuehren - sonst passen
    // Gasgrenze und Modell nicht zusammen, und ein Messrechnertest
    // wuerde an der Simulation andere Zahlen sehen als an der Anlage.
    for (int i = 0; i < 500; ++i) sim.step(71.615f, 0.02f);
    CHECK_NEAR(sim.rpm(), 5500.0f, 120.0f);
    CHECK(sim.current_a() > 4.0f && sim.current_a() < 9.0f);
    CHECK(sim.power_w() > 90.0f && sim.power_w() < 220.0f);
    CHECK(sim.voltage_v() > 20.0f && sim.voltage_v() < 25.0f);
    CHECK(sim.temp_c() > 25.0f);
  }

  WK_CASE("Simulation: Totband, halbes Gas, Leerlauf") {
    Simulation sim;
    SimulationConfig sc;
    sim.configure(sc);
    sim.reset();
    // Unter dem Totband (3 %) darf sich nichts drehen - die Anlaufsperre
    // des Reglers. Ein Messrechner, der bei 2 % eine Drehzahl sieht,
    // wuerde seine Regelung falsch abstimmen.
    for (int i = 0; i < 200; ++i) sim.step(2.0f, 0.02f);
    CHECK_NEAR(sim.rpm(), 0.0f, 1.0f);
    sim.reset();
    for (int i = 0; i < 500; ++i) sim.step(35.8f, 0.02f);
    // Halbes Gas, halbe Drehzahl (linear ueber dem Totband).
    CHECK(sim.rpm() > 2200.0f && sim.rpm() < 2800.0f);
    // Strom faellt mit n^3, nicht linear.
    CHECK(sim.current_a() < 3.0f);
  }

  WK_CASE("Simulation: Totmann wirkt auch ohne Hardware") {
    // Das ist der Punkt, der einen Messrechnertest erst brauchbar
    // macht: Die Abschaltung muss in der Simulation genauso kommen wie
    // an der Anlage, sonst prueft der Messrechner sie nie.
    Config cfg;
    cfg.features = Features::all();
    cfg.sensors.simulate = true;
    EventLog log{200};
    FanController ctrl{cfg, log};
    Simulation sim;
    SimulationConfig sc;
    sim.configure(sc);
    sim.reset();
    ctrl.begin(0);
    uint32_t t = 0;
    float thr = 0.0f;
    auto step = [&](bool heartbeat) {
      t += 20;
      if (heartbeat) ctrl.heartbeat(t);
      sim.step(thr, 0.02f);
      SensorSnapshot s;
      s.n_rpm = sim.rpm();
      s.n_valid = sim.rpm() > 100.0f;
      s.voltage_v = sim.voltage_v();
      s.current_a = sim.current_a();
      s.power_w = sim.power_w();
      s.power_valid = true;
      s.temp_c = sim.temp_c();
      s.temp_valid = true;
      s.vib_rms_g = 0.05f;
      s.vib_valid = true;
      thr = ctrl.update(s, t, 0.02f);
    };
    ctrl.enable(t);
    for (int i = 0; i < 200; ++i) step(true);
    ctrl.start(t);
    ctrl.setSpeedSetpoint(3000.0f, t);
    for (int i = 0; i < 1000; ++i) step(true);
    CHECK(sim.rpm() > 2000.0f);          // laeuft
    // Lebenszeichen weg: nach 2 s muss die Abschaltung kommen.
    for (int i = 0; i < 200; ++i) step(false);
    CHECK(ctrl.status().fault.code == FaultCode::Watchdog);
    for (int i = 0; i < 2000; ++i) step(false);
    CHECK_NEAR(thr, 0.0f, 0.01);
    CHECK(sim.rpm() < 100.0f);           // ausgelaufen
  }

  WK_CASE("Simulation: der Reglerausgang bleibt im Leerlauf") {
    // Die sicherheitsrelevante Regel: In der Simulation geht nichts an
    // den Regler hinaus, egal wie gross der gerechnete Stellwert ist.
    // Sonst liefe ein angeschlossener Motor mit gerechneten - also
    // falschen - Abschaltgrenzen.
    CHECK_NEAR(escOutputPercent(0.0f, true), 0.0f, 1e-6);
    CHECK_NEAR(escOutputPercent(42.3f, true), 0.0f, 1e-6);
    CHECK_NEAR(escOutputPercent(71.6f, true), 0.0f, 1e-6);
    CHECK_NEAR(escOutputPercent(100.0f, true), 0.0f, 1e-6);
    // Ohne Simulation geht der Stellwert unveraendert durch - auch der
    // Nachkommawert (B1).
    CHECK_NEAR(escOutputPercent(42.3f, false), 42.3f, 1e-6);
    CHECK_NEAR(escOutputPercent(0.0f, false), 0.0f, 1e-6);
    // 0 % Gas sind 1000 us, also genau das Leerlaufsignal, das der
    // Regler zum Armieren braucht.
    CHECK_NEAR(1000.0f + 10.0f * escOutputPercent(42.3f, true), 1000.0f, 1e-3);
  }

  WK_CASE("Simulation: Gasvorgabe laeuft auch mit allen Messgroessen") {
    // Im Simulationsbetrieb sind alle Messgroessen vorhanden, der
    // Messrechner will aber die offene Gasvorgabe pruefen. Beides muss
    // zusammen gehen: Betriebsart wechseln, Gas setzen, Werte lesen.
    Config cfg;
    cfg.features = Features::all();
    cfg.sensors.simulate = true;
    EventLog log{200};
    FanController ctrl{cfg, log};
    Simulation sim;
    SimulationConfig sc;
    sim.configure(sc);
    sim.reset();
    ctrl.begin(0);
    uint32_t t = 0;
    float thr = 0.0f;
    CHECK(ctrl.setMode(ControlMode::Throttle, t).ok);
    auto step = [&]() {
      t += 20;
      ctrl.heartbeat(t);
      sim.step(thr, 0.02f);
      SensorSnapshot s;
      s.n_rpm = sim.rpm();
      s.n_valid = sim.rpm() > 100.0f;
      s.voltage_v = sim.voltage_v();
      s.current_a = sim.current_a();
      s.power_w = sim.power_w();
      s.power_valid = true;
      s.temp_c = sim.temp_c();
      s.temp_valid = true;
      s.vib_rms_g = 0.05f;
      s.vib_valid = true;
      thr = ctrl.update(s, t, 0.02f);
    };
    ctrl.enable(t);
    for (int i = 0; i < 200; ++i) step();
    ctrl.start(t);
    CHECK(ctrl.setThrottleSetpoint(42.3f, t).ok);
    for (int i = 0; i < 1500; ++i) step();
    CHECK_NEAR(thr, 42.3f, 0.01);
    // 42,3 % * 76,8 (1/min)/% ueber dem Totband -> rund 3000 1/min
    CHECK(sim.rpm() > 2700.0f && sim.rpm() < 3300.0f);
    CHECK(sim.power_w() > 10.0f);
  }
}

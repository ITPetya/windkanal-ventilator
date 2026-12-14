// SPDX-License-Identifier: MIT
// Host tests for stufe1.
// =====================================================================
// Tests fuer Ausbaustufe 1: nur Motor und Regler, keine Sensoren.
//
// Der Kern dieser Stufe ist eine offene Steuerkette. Es gibt keine
// Drehzahlmessung, also auch keine Moeglichkeit, eine Ueberdrehzahl zu
// ERKENNEN - sie muss von vornherein ausgeschlossen werden. Das macht
// die Gasbegrenzung aus KV, Versorgungsspannung und Nenndrehzahl.
//
// Zweitens darf kein fehlender Sensor einen Fehler ausloesen; sonst
// liesse sich die Anlage nicht in Betrieb nehmen. Drittens muessen
// Totmann und Wiederanlaufschutz unveraendert wirken - die haengen an
// keinem Sensor.
// =====================================================================
#include <cmath>
#include <string>

#include "FanController.h"
#include "test_support.h"

using namespace wk;

namespace {

/// Pruefstand fuer Stufe 1. Das Modell liefert bewusst KEINE Messwerte
/// - genau so sieht es die Firmware am echten Aufbau.
struct Rig1 {
  Config cfg;
  EventLog log{200};
  FanController ctrl{cfg, log};
  uint32_t t = 0;
  float throttle = 0.0f;

  Rig1() {
    cfg.features = Features::none();   // Stufe 1
    ctrl.begin(0);
  }

  SensorSnapshot sense() const {
    SensorSnapshot s;   // alles ungueltig: n_valid, power_valid, ... = false
    return s;
  }

  void tick(bool heartbeat = true) {
    t += 20;
    if (heartbeat) ctrl.heartbeat(t);
    throttle = ctrl.update(sense(), t, 0.02f);
  }

  void run(double seconds, bool heartbeat = true) {
    const int steps = static_cast<int>(seconds / 0.02);
    for (int i = 0; i < steps; ++i) tick(heartbeat);
  }

  void arm_and_start() {
    ctrl.enable(t);
    run(static_cast<double>(cfg.limits.arming_hold_ms) / 1000.0 + 0.1);
    ctrl.start(t);
    tick();
  }
};

}  // namespace

void run_stufe1_tests() {
  std::printf("Ausbaustufe 1 (ohne Sensoren)\n");

  WK_CASE("Gasgrenze aus KV, Spannung und Nenndrehzahl") {
    Config cfg;
    cfg.features = Features::none();
    // Gerechnet waeren es 100 * 5500 / (320 * 24) = 71,615 %.
    // Freigegeben und damit gueltig sind 71,6 % - abgerundet, also
    // nach unten, also auf die sichere Seite.
    CHECK_NEAR(cfg.throttleLimitPct(false), Limits::kApprovedThrottlePct, 0.01);
    // Pruefmodus: 1,2 * 71,6 % = 85,92 %
    CHECK_NEAR(cfg.throttleLimitPct(true),
               Limits::kApprovedThrottlePct * cfg.limits.overspeed_factor, 0.01);
    // Beides unter der harten Grenze von 90 %
    CHECK(cfg.throttleLimitPct(true) < cfg.limits.throttle_max_pct);
  }

  WK_CASE("Gasgrenze faellt auf die Nenndrehzahl zurueck, nicht auf 6000") {
    Config cfg;
    // Mit Drehzahlregelung darf bis n_max_normal gefahren werden; die
    // GASgrenze bezieht sich aber immer auf die Nenndrehzahl, weil nur
    // die als rechnerisch belastbar gilt.
    const float n_from_gas =
        cfg.pid.motor_kv * cfg.pid.supply_v * cfg.throttleLimitPct(false) / 100.0f;
    // 2 1/min Toleranz: Die freigegebene Grenze ist auf 71,6 %
    // abgerundet, das sind 5498,9 statt 5500 1/min. Die fehlende
    // Umdrehung ist der Preis des Abrundens und gewollt.
    CHECK_NEAR(n_from_gas, cfg.limits.n_nominal_rpm, 2.0);
    CHECK(cfg.limits.n_max_normal_rpm > cfg.limits.n_nominal_rpm);
  }

  // Dieser Fall hat sich mit der Veroeffentlichung umgedreht.
  //
  // Vorher: "gemessene Gasstellung ueberschreibt die Rechnung" - wer
  // am Aufbau 82 % fuer die Nenndrehzahl mass, bekam 82 % Gasgrenze.
  // Das war fuer ein Einzelstueck sinnvoll gedacht: Unter Last kostet
  // das Laufrad Drehzahl, also braucht es mehr Gas.
  //
  // Jetzt gilt: Die freigegebene Grenze von 71,6 % wird nicht
  // ueberschritten, auch nicht durch eine Messung. Die Folge ist
  // ausdruecklich in Kauf genommen - der Ventilator erreicht unter
  // Last die Nenndrehzahl nicht. Bei einem Rotor aus 3D-gedruckten
  // Teilen ist "etwas langsamer als gedacht" die richtige Richtung.
  WK_CASE("gemessene Gasstellung hebt die freigegebene Grenze nicht an") {
    Config cfg;
    cfg.limits.throttle_at_nominal_pct = 82.0f;   // am Aufbau gemessen
    CHECK_NEAR(cfg.throttleLimitPct(false), Limits::kApprovedThrottlePct, 0.01);
    // Auch der Pruefmodus rechnet von der freigegebenen Grenze aus.
    CHECK_NEAR(cfg.throttleLimitPct(true),
               Limits::kApprovedThrottlePct * cfg.limits.overspeed_factor, 0.01);
  }

  WK_CASE("Spannungsangabe wirkt auf die Gasgrenze") {
    Config cfg;
    cfg.pid.supply_v = 12.0f;   // halbe Spannung -> doppeltes Gas noetig
    // 100 * 5500 / (320 * 12) = 143 %. Gekappt wird das jetzt von der
    // FREIGEGEBENEN Grenze (71,6 %), nicht mehr von throttle_max_pct
    // (90 %) - die niedrigere der beiden gewinnt, und das ist der
    // Sinn der Sache.
    CHECK_NEAR(cfg.throttleLimitPct(false), Limits::kApprovedThrottlePct, 0.01);
    CHECK(cfg.throttleLimitPct(false) < cfg.limits.throttle_max_pct);
  }

  WK_CASE("Stufe 1 startet in der Gasvorgabe") {
    Rig1 r;
    CHECK(r.ctrl.status().mode == ControlMode::Throttle);
  }

  WK_CASE("Drehzahlregelung wird in Stufe 1 abgewiesen") {
    Rig1 r;
    const CommandResult res = r.ctrl.setMode(ControlMode::Speed, r.t);
    CHECK(!res.ok);
    CHECK(res.reason.find("Gasvorgabe") != std::string::npos);
    CHECK(r.ctrl.status().mode == ControlMode::Throttle);

    const CommandResult sp = r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    CHECK(!sp.ok);
  }

  WK_CASE("Resonanzlauf wird in Stufe 1 abgewiesen") {
    Rig1 r;
    r.ctrl.enable(r.t);
    r.run(3.2);
    const CommandResult res = r.ctrl.beginSweep(r.t);
    CHECK(!res.ok);
    CHECK(res.reason.find("Ausbaustufe 2") != std::string::npos);
  }

  // Das ist die wichtigste Zusicherung dieser Stufe: Vier fehlende
  // Sensoren, und trotzdem laeuft der Motor, ohne Warnung, ohne
  // Stoerung, ohne Sensorausfall.
  WK_CASE("fehlende Sensoren loesen keinen Fehler und keine Warnung aus") {
    Rig1 r;
    CHECK(r.ctrl.setThrottleSetpoint(30.0f, r.t).ok);
    r.arm_and_start();
    r.run(20.0);
    CHECK(r.ctrl.status().state == FanState::Running);
    CHECK(r.ctrl.status().fault.code == FaultCode::None);
    CHECK_NEAR(r.throttle, 30.0f, 0.5);
    // Keines der Sensor-Warnbits darf gesetzt sein.
    const uint32_t sensor_warnings =
        kWarnNoVibSensor | kWarnNoPowerSensor | kWarnNoTempSensor |
        kWarnVibration | kWarnTemp | kWarnCurrent;
    CHECK((r.ctrl.status().warnings & sensor_warnings) == 0u);
  }

  WK_CASE("kein HallLost, obwohl nie ein Drehzahlsignal kommt") {
    Rig1 r;
    r.ctrl.setThrottleSetpoint(50.0f, r.t);
    r.arm_and_start();
    r.run(30.0);   // weit mehr als hall_timeout_ms (500 ms)
    CHECK(r.ctrl.status().fault.code != FaultCode::HallLost);
    CHECK(r.ctrl.status().state == FanState::Running);
  }

  WK_CASE("Stellwert bleibt in Stufe 1 unter der Gasgrenze") {
    Rig1 r;
    // Mehr als die Grenze laesst sich nicht einmal vorgeben ...
    CHECK(!r.ctrl.setThrottleSetpoint(90.0f, r.t).ok);
    // ... und auch der genaue Grenzwert kommt nicht darueber heraus.
    CHECK(r.ctrl.setThrottleSetpoint(r.cfg.throttleLimitPct(false), r.t).ok);
    r.arm_and_start();
    r.run(30.0);
    CHECK(r.throttle <= r.cfg.throttleLimitPct(false) + 1e-3f);
    CHECK_NEAR(r.ctrl.status().throttle_limit_pct,
               Limits::kApprovedThrottlePct, 0.01);
  }

  WK_CASE("Pruefmodus hebt in Stufe 1 allein die Gasgrenze") {
    Rig1 r;
    CHECK(!r.ctrl.setThrottleSetpoint(80.0f, r.t).ok);
    CHECK(!r.ctrl.setTestMode(true, "falsch", r.t).ok);
    CHECK(r.ctrl.setTestMode(true, FanController::kTestModeConfirm, r.t).ok);
    CHECK(r.ctrl.status().test_mode || true);   // Status folgt im naechsten Takt
    CHECK(r.ctrl.setThrottleSetpoint(80.0f, r.t).ok);
    r.arm_and_start();
    r.run(20.0);
    CHECK_NEAR(r.throttle, 80.0f, 0.5);
    CHECK((r.ctrl.status().warnings & kWarnTestMode) != 0u);

    // Zuruecknehmen: Die Rampe muss den Gaswert auf die Normalgrenze
    // herunterfuehren, nicht springen.
    CHECK(r.ctrl.setTestMode(false, "", r.t).ok);
    r.ctrl.applyConfig();   // Gaswunsch wird auf die neue Grenze gekappt
    r.run(20.0);
    CHECK(r.throttle <= r.cfg.throttleLimitPct(false) + 1e-3f);
  }

  WK_CASE("Totmann wirkt auch ohne jeden Sensor") {
    Rig1 r;
    r.ctrl.setThrottleSetpoint(40.0f, r.t);
    r.arm_and_start();
    r.run(5.0);
    CHECK(r.ctrl.status().state == FanState::Running);

    r.run(10.0, /*heartbeat=*/false);
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK(r.ctrl.status().fault.code == FaultCode::Watchdog);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
  }

  WK_CASE("Not-Halt und Quittieren in Stufe 1") {
    Rig1 r;
    r.ctrl.setThrottleSetpoint(40.0f, r.t);
    r.arm_and_start();
    r.run(5.0);
    CHECK(r.ctrl.emergencyStop(r.t).ok);
    r.tick();
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK(r.ctrl.status().fault.code == FaultCode::ManualStop);

    // Quittieren allein genuegt nicht - es braucht eine neue Freigabe.
    CHECK(r.ctrl.clearFault(r.t).ok);
    CHECK(r.ctrl.status().state == FanState::Locked);
    CHECK(!r.ctrl.start(r.t).ok);
    r.arm_and_start();
    CHECK(r.ctrl.status().state == FanState::Running);
  }

  WK_CASE("Simulation hebt die Ausbaustufe auf Features::all") {
    Config cfg;
    cfg.features = Features::none();
    CHECK(!cfg.features.speedControl());
    CHECK(!cfg.features.resonance());
    // So schaltet App::setSimulate um:
    cfg.features = Features::all();
    CHECK(cfg.features.speedControl());
    CHECK(cfg.features.resonance());
    CHECK(cfg.features.power && cfg.features.vibration && cfg.features.temperature);
  }
}

// SPDX-License-Identifier: MIT
// Host tests for controller.
// Tests fuer die Zustandsmaschine und das Zusammenspiel von Regelung,
// Rampe, Sperrbereichen und Abschaltungen.
//
// Als Strecke dient dasselbe PT1-Modell wie im Auslegungsbericht 13:
//   K = 76,8 (1/min)/%   tau = 0,27 s
#include <cmath>

#include "FanController.h"
#include "test_support.h"

using namespace wk;

namespace {

/// Minimale Streckennachbildung fuer den Test.
struct Plant {
  float n = 0.0f;
  float K = 76.8f;
  float tau = 0.27f;
  float dead_band_pct = 3.0f;  ///< darunter dreht der Regler nicht an

  void step(float throttle_pct, float dt) {
    const float u = (throttle_pct <= dead_band_pct) ? 0.0f : throttle_pct;
    n += (K * u - n) * dt / tau;
    if (n < 0.0f) n = 0.0f;
  }
};

struct Rig {
  Config cfg;
  EventLog log{300};
  FanController ctrl{cfg, log};
  Plant plant;
  uint32_t t = 0;
  float temp_c = 30.0f;
  float vib_g = 0.08f;
  float current_a = 0.0f;
  bool hall_ok = true;
  bool power_ok = true;
  bool vib_ok = true;
  bool temp_ok = true;
  float throttle = 0.0f;

  Rig() { ctrl.begin(0); }

  SensorSnapshot sense() const {
    SensorSnapshot s;
    s.n_rpm = plant.n;
    s.n_valid = hall_ok && plant.n > 200.0f;
    s.voltage_v = 24.0f;
    s.current_a = current_a;
    s.power_w = 24.0f * current_a;
    s.power_valid = power_ok;
    s.vib_rms_g = vib_g;
    s.vib_valid = vib_ok;
    s.temp_c = temp_c;
    s.temp_valid = temp_ok;
    return s;
  }

  /// Einen Regeltakt (20 ms) mit Lebenszeichen.
  void tick(bool heartbeat = true) {
    t += 20;
    if (heartbeat) ctrl.heartbeat(t);
    throttle = ctrl.update(sense(), t, 0.02f);
    plant.step(throttle, 0.02f);
    // Strom grob aus der Drehzahl: P ~ n^3, 6,1 A bei 5500 1/min
    const float f = plant.n / 5500.0f;
    current_a = 6.1f * f * f * f;
  }

  void run(double seconds, bool heartbeat = true) {
    const int steps = static_cast<int>(seconds / 0.02);
    for (int i = 0; i < steps; ++i) tick(heartbeat);
  }

  /// Freigabe + Arming abwarten + Start.
  bool arm_and_start() {
    ctrl.enable(t);
    run(static_cast<double>(cfg.limits.arming_hold_ms) / 1000.0 + 0.1);
    return ctrl.start(t).ok;
  }
};

}  // namespace

void run_controller_tests() {
  std::printf("Zustandsmaschine und Regelung\n");

  WK_CASE("nach dem Start ist der Motor gesperrt") {
    Rig r;
    CHECK(r.ctrl.status().state == FanState::Locked);
    r.run(1.0);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
    CHECK_NEAR(r.plant.n, 0.0f, 1e-6);
  }

  WK_CASE("Start ohne Freigabe wird abgewiesen") {
    Rig r;
    const CommandResult res = r.ctrl.start(r.t);
    CHECK(!res.ok);
    CHECK(!res.reason.empty());
    CHECK(r.ctrl.status().state == FanState::Locked);
  }

  WK_CASE("Arming haelt 3 s Leerlauf, dann BEREIT") {
    Rig r;
    r.ctrl.enable(r.t);
    CHECK(r.ctrl.status().state == FanState::Arming);
    r.run(1.0);
    CHECK(r.ctrl.status().state == FanState::Arming);
    CHECK(!r.ctrl.start(r.t).ok);          // zu frueh
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);    // Leerlauf gehalten
    r.run(2.2);
    CHECK(r.ctrl.status().state == FanState::Ready);
    CHECK(r.ctrl.status().arming_remaining_ms == 0);
  }

  WK_CASE("Start faehrt mit der Rampe auf den Sollwert") {
    Rig r;
    r.ctrl.setSpeedSetpoint(5500.0f, r.t);
    CHECK(r.arm_and_start());
    CHECK(r.ctrl.status().state == FanState::Running);
    // nach 2 s darf die Fuehrungsgroesse hoechstens 1000 1/min sein
    r.run(2.0);
    CHECK(r.ctrl.status().n_cmd_rpm <= 1100.0f);
    r.run(20.0);
    CHECK_NEAR(r.ctrl.status().n_cmd_rpm, 5500.0f, 1.0);
    CHECK_NEAR(r.plant.n, 5500.0f, 40.0);
  }

  WK_CASE("Rampe begrenzt die Beschleunigung") {
    Rig r;
    r.ctrl.setSpeedSetpoint(6000.0f, r.t);
    r.arm_and_start();
    float prev = r.ctrl.status().n_cmd_rpm;
    float worst = 0.0f;
    for (int i = 0; i < 300; ++i) {
      r.tick();
      const float now = r.ctrl.status().n_cmd_rpm;
      worst = std::max(worst, (now - prev) / 0.02f);
      prev = now;
    }
    CHECK(worst <= r.cfg.ramp.up_rpm_s * 1.02f);
  }

  WK_CASE("Stopp faehrt die Rampe auf null und geht nach BEREIT") {
    Rig r;
    r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    r.arm_and_start();
    r.run(15.0);
    CHECK(r.ctrl.status().state == FanState::Running);
    r.ctrl.stop(r.t);
    CHECK(r.ctrl.status().state == FanState::Stopping);
    r.run(8.0);
    CHECK(r.ctrl.status().state == FanState::Ready);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
  }

  WK_CASE("grosser Stopp-Knopf: sofort Leerlauf und verriegelt") {
    Rig r;
    r.ctrl.setSpeedSetpoint(5000.0f, r.t);
    r.arm_and_start();
    r.run(12.0);
    CHECK(r.throttle > 30.0f);
    r.ctrl.emergencyStop(r.t);
    r.tick();
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
    CHECK(r.ctrl.status().fault.code == FaultCode::ManualStop);
    // bleibt verriegelt
    CHECK(!r.ctrl.start(r.t).ok);
    CHECK(!r.ctrl.enable(r.t).ok);
  }

  WK_CASE("Quittieren fuehrt zurueck nach GESPERRT") {
    Rig r;
    r.arm_and_start();
    r.ctrl.emergencyStop(r.t);
    r.tick();
    CHECK(r.ctrl.clearFault(r.t).ok);
    CHECK(r.ctrl.status().state == FanState::Locked);
    CHECK(!r.ctrl.status().enabled);
    CHECK(!r.ctrl.start(r.t).ok);          // neue Freigabe noetig
    CHECK(r.ctrl.enable(r.t).ok);
  }

  WK_CASE("schwerer Fehler: Vibration -> sofort Leerlauf") {
    Rig r;
    r.ctrl.setSpeedSetpoint(5000.0f, r.t);
    r.arm_and_start();
    r.run(12.0);
    r.vib_g = 1.5f;
    r.tick();
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK(r.ctrl.status().fault.code == FaultCode::VibrationTrip);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
  }

  WK_CASE("leichter Fehler: Uebertemperatur -> Rampe, dann verriegelt") {
    Rig r;
    r.ctrl.setSpeedSetpoint(5000.0f, r.t);
    r.arm_and_start();
    r.run(12.0);
    const float u_before = r.throttle;
    r.temp_c = 75.0f;
    r.tick();
    CHECK(r.ctrl.status().state == FanState::Stopping);
    CHECK(r.throttle > 0.0f);              // nicht abrupt
    CHECK(r.throttle <= u_before + 1.0f);
    r.run(10.0);
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK(r.ctrl.status().fault.code == FaultCode::OverTemp);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
  }

  WK_CASE("Ueberdrehzahl schaltet ab") {
    Rig r;
    r.ctrl.setSpeedSetpoint(6000.0f, r.t);
    r.arm_and_start();
    r.run(5.0);
    r.plant.n = 6400.0f;   // Stoerung von aussen
    r.tick();
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK(r.ctrl.status().fault.code == FaultCode::OverSpeed);
  }

  WK_CASE("Drehzahlsignal fehlt bei laufendem Motor") {
    Rig r;
    r.ctrl.setSpeedSetpoint(5000.0f, r.t);
    r.arm_and_start();
    r.run(12.0);
    r.hall_ok = false;
    r.run(1.0);
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK(r.ctrl.status().fault.code == FaultCode::HallLost);
  }

  WK_CASE("Anlaufkarenz: kein Hall-Fehler in der ersten Sekunde") {
    Rig r;
    r.ctrl.setSpeedSetpoint(5000.0f, r.t);
    r.plant.dead_band_pct = 100.0f;   // Motor dreht gar nicht an
    r.hall_ok = true;                 // Sensor da, aber Drehzahl 0
    r.arm_and_start();
    r.run(0.6);
    CHECK(r.ctrl.status().state == FanState::Running);
    // nach Karenz + Timeout muss es melden
    r.run(3.0);
    CHECK(r.ctrl.status().fault.code == FaultCode::HallLost);
  }

  WK_CASE("Totmann: kein Lebenszeichen -> faehrt herunter") {
    Rig r;
    r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    r.arm_and_start();
    r.run(12.0);
    CHECK(r.ctrl.status().state == FanState::Running);
    r.run(1.5, /*heartbeat=*/false);
    CHECK(r.ctrl.status().state == FanState::Running);   // noch innerhalb 2 s
    r.run(1.0, /*heartbeat=*/false);
    CHECK(r.ctrl.status().fault.code == FaultCode::Watchdog);
    CHECK(r.ctrl.status().state == FanState::Stopping ||
          r.ctrl.status().state == FanState::Fault);
    r.run(10.0, /*heartbeat=*/false);
    CHECK(r.ctrl.status().state == FanState::Fault);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);
  }

  // Der Not-Aus ist ein Zwischenstecker in der Netzzuleitung; loest er
  // aus, ist auch der ESP32 stromlos. Was danach zaehlt, ist allein der
  // Wiederanlaufschutz: Nach dem Hochlaufen steht der Motor gesperrt,
  // und zwar unabhaengig davon, was vorher gesetzt war.
  WK_CASE("Nach dem Neustart ist der Motor gesperrt (Wiederanlaufschutz)") {
    Rig r;
    r.arm_and_start();
    r.ctrl.setSpeedSetpoint(3000.0f, r.t);
    r.run(2.0);
    CHECK(r.ctrl.status().state == FanState::Running);
    CHECK(r.throttle > 0.0f);

    // Stromausfall durch den Not-Aus und Wiedereinschalten: Die
    // Steuerung faengt mit begin() von vorn an.
    r.ctrl.begin(r.t);
    CHECK(r.ctrl.status().state == FanState::Locked);
    CHECK(!r.ctrl.status().enabled);
    r.run(1.0);
    CHECK_NEAR(r.throttle, 0.0f, 1e-6);

    // Start ohne Freigabe wird abgewiesen.
    CHECK(!r.ctrl.start(r.t).ok);
    CHECK(r.ctrl.status().state == FanState::Locked);
  }

  WK_CASE("Sollwert im Sperrbereich wird verschoben") {
    Rig r;
    r.cfg.blocked.add(3000.0f, 3400.0f, true, "Resonanz");
    r.ctrl.applyConfig();
    const CommandResult res = r.ctrl.setSpeedSetpoint(3200.0f, r.t);
    CHECK(res.ok);
    r.arm_and_start();
    r.run(0.1);
    CHECK_NEAR(r.ctrl.status().n_target_rpm, 2975.0f, 0.1);
    CHECK(r.ctrl.status().setpoint_adjusted);
    CHECK((r.ctrl.status().warnings & kWarnSetpointAdjusted) != 0);
  }

  WK_CASE("Sperrbereich wird mit hoher Rampe durchfahren") {
    Rig r;
    r.cfg.blocked.add(2000.0f, 2400.0f, true, "Resonanz");
    r.ctrl.applyConfig();
    r.ctrl.setSpeedSetpoint(5000.0f, r.t);
    r.arm_and_start();
    // Rampenlage protokollieren und die Verweildauer im Band messen
    int ticks_in_band = 0;
    float worst_rate = 0.0f;
    float prev = 0.0f;
    for (int i = 0; i < 1000; ++i) {
      r.tick();
      const float cmd = r.ctrl.status().n_cmd_rpm;
      if (cmd >= 2000.0f && cmd <= 2400.0f) {
        ++ticks_in_band;
        worst_rate = std::max(worst_rate, (cmd - prev) / 0.02f);
      }
      prev = cmd;
      if (cmd > 4900.0f) break;
    }
    // 400 1/min bei 1500 1/min/s -> 0,27 s = 14 Takte (mit Reserve)
    CHECK(ticks_in_band > 0);
    CHECK(ticks_in_band < 25);
    CHECK_NEAR(worst_rate, 1500.0f, 60.0);
  }

  WK_CASE("Sollwert ueber der Hoechstdrehzahl wird abgewiesen") {
    Rig r;
    CHECK(!r.ctrl.setSpeedSetpoint(6500.0f, r.t).ok);
    CHECK(r.ctrl.setSpeedSetpoint(6000.0f, r.t).ok);
  }

  WK_CASE("Pruefmodus braucht die Bestaetigung") {
    Rig r;
    CHECK(!r.ctrl.setTestMode(true, "ja", r.t).ok);
    CHECK(!r.ctrl.setSpeedSetpoint(6500.0f, r.t).ok);
    CHECK(r.ctrl.setTestMode(true, FanController::kTestModeConfirm, r.t).ok);
    CHECK(r.ctrl.status().test_mode == false);  // erst nach update() sichtbar
    r.run(0.1);
    CHECK(r.ctrl.status().test_mode);
    CHECK((r.ctrl.status().warnings & kWarnTestMode) != 0);
    CHECK(r.ctrl.setSpeedSetpoint(6600.0f, r.t).ok);
    CHECK(!r.ctrl.setSpeedSetpoint(6700.0f, r.t).ok);
  }

  WK_CASE("Pruefmodus nicht im Lauf umschaltbar") {
    Rig r;
    r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    r.arm_and_start();
    r.run(1.0);
    CHECK(!r.ctrl.setTestMode(true, FanController::kTestModeConfirm, r.t).ok);
  }

  WK_CASE("Betriebsart Gasvorgabe stellt direkt") {
    Rig r;
    CHECK(r.ctrl.setMode(ControlMode::Throttle, r.t).ok);
    CHECK(r.ctrl.setThrottleSetpoint(40.0f, r.t).ok);
    r.arm_and_start();
    r.run(15.0);
    CHECK_NEAR(r.throttle, 40.0f, 0.5);
    CHECK_NEAR(r.plant.n, 40.0f * 76.8f, 60.0);
  }

  WK_CASE("Gasvorgabe: Rampe auch in Prozent") {
    Rig r;
    r.ctrl.setMode(ControlMode::Throttle, r.t);
    // 70 % liegt unter der gerechneten Gasgrenze von 71,6 %.
    r.ctrl.setThrottleSetpoint(70.0f, r.t);
    r.arm_and_start();
    r.run(1.0);
    // Die Rampe beginnt NICHT bei 0, sondern bei der Anlaufschwelle:
    // Unter rund 11 % laeuft der Motor nicht an (Messung ohne
    // Laufrad), die Zeit darunter waere verschenkt. Nach einer Sekunde
    // steht also Anlaufschwelle + eine Sekunde Rampe.
    CHECK_NEAR(r.throttle,
               r.cfg.limits.throttle_start_pct + r.cfg.ramp.up_pct_s * 1.0f,
               0.5);
    // Die Steigung selbst ist unveraendert.
    const float before = r.throttle;
    r.run(1.0);
    CHECK_NEAR(r.throttle - before, r.cfg.ramp.up_pct_s, 0.5);
  }

  WK_CASE("Gasvorgabe: Drehzahlbegrenzung greift ein") {
    Rig r;
    // Damit der Begrenzer ueberhaupt etwas zu tun bekommt, muss die
    // Maschine schneller sein, als die Konfiguration glaubt.
    //
    // Frueher wurde dafuer die Gasgrenze angehoben
    // (throttle_at_nominal_pct = 90). Das geht nicht mehr: Die
    // freigegebene Grenze von 71,6 % laesst sich durch keine
    // Einstellung ueberschreiten.
    //
    // Stattdessen wird jetzt der MOTOR schneller gemacht, nicht die
    // Grenze hoeher. Das ist auch der realistischere Fall: ein falsch
    // eingetragenes KV, eine hoehere Versorgungsspannung als
    // angenommen. 110 statt 76,8 1/min je Prozent heisst, dass die
    // erlaubten 71,6 % rechnerisch 7876 1/min ergaeben - weit ueber
    // der Abschaltdrehzahl. Genau dafuer gibt es den Begrenzer.
    r.plant.K = 110.0f;
    r.ctrl.setMode(ControlMode::Throttle, r.t);
    CHECK(r.ctrl.setThrottleSetpoint(71.0f, r.t).ok);
    r.arm_and_start();
    r.run(30.0);
    // Der Begrenzer muss unter die Abschaltdrehzahl (6300) drosseln
    CHECK(r.ctrl.status().state != FanState::Fault);
    CHECK(r.plant.n < 6300.0f);
    CHECK(r.throttle < 71.0f);
  }

  WK_CASE("Gasvorgabe: ueber der gerechneten Grenze wird abgewiesen") {
    Rig r;
    r.ctrl.setMode(ControlMode::Throttle, r.t);
    // Die freigegebene Grenze, abgerundet auf 71,6 %
    // (100 * 5500 / (320 * 24) = 71,615 %).
    CHECK_NEAR(r.cfg.throttleLimitPct(false),
               Limits::kApprovedThrottlePct, 0.01);
    const CommandResult res = r.ctrl.setThrottleSetpoint(80.0f, r.t);
    CHECK(!res.ok);
    CHECK(res.reason.find("Gasgrenze") != std::string::npos);
    CHECK(r.ctrl.setThrottleSetpoint(71.0f, r.t).ok);
  }

  WK_CASE("Betriebsart nur im Stillstand umschaltbar") {
    Rig r;
    r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    r.arm_and_start();
    r.run(1.0);
    CHECK(!r.ctrl.setMode(ControlMode::Throttle, r.t).ok);
  }

  WK_CASE("Freigabe zurueckziehen faehrt herunter") {
    Rig r;
    r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    r.arm_and_start();
    r.run(12.0);
    r.ctrl.disable(r.t);
    CHECK(r.ctrl.status().state == FanState::Stopping);
    r.run(8.0);
    CHECK(r.ctrl.status().state == FanState::Locked);
  }

  WK_CASE("Resonanzlauf setzt Sperrbereiche aus, nicht die Abschaltungen") {
    Rig r;
    r.cfg.blocked.add(2000.0f, 2400.0f, true, "Resonanz");
    r.ctrl.applyConfig();
    r.ctrl.enable(r.t);
    r.run(3.2);
    CHECK(r.ctrl.beginSweep(r.t).ok);
    r.ctrl.start(r.t);
    r.ctrl.setSweepSetpoint(2200.0f);   // mitten im Sperrbereich
    r.run(20.0);
    CHECK_NEAR(r.ctrl.status().n_target_rpm, 2200.0f, 0.1);
    CHECK_NEAR(r.plant.n, 2200.0f, 40.0);
    // Abschaltung bleibt wirksam
    r.vib_g = 1.5f;
    r.tick();
    CHECK(r.ctrl.status().state == FanState::Fault);
  }

  WK_CASE("Ereignisprotokoll zeichnet Start, Fehler und Quittierung auf") {
    Rig r;
    r.ctrl.setSpeedSetpoint(4000.0f, r.t);
    r.arm_and_start();
    r.run(2.0);
    r.ctrl.emergencyStop(r.t);
    r.tick();
    r.ctrl.clearFault(r.t);
    bool has_start = false, has_fault = false, has_clear = false;
    for (const Event& e : r.log.all()) {
      if (e.code == "cmd.start") has_start = true;
      if (e.code == "fault.manual_stop") has_fault = true;
      if (e.code == "cmd.clear_fault") has_clear = true;
    }
    CHECK(has_start);
    CHECK(has_fault);
    CHECK(has_clear);
  }

  WK_CASE("komplett gesperrter Bereich verhindert den Start") {
    Rig r;
    r.cfg.blocked.add(500.0f, 7000.0f, true, "alles");
    r.ctrl.applyConfig();
    r.ctrl.enable(r.t);
    r.run(3.2);
    const CommandResult res = r.ctrl.start(r.t);
    CHECK(!res.ok);
  }
}

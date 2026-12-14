// SPDX-License-Identifier: MIT
// Host tests for integration.
// =====================================================================
// Durchgaengiger Test: Zustandsmaschine + Regelung + Messkette
// (Streckenmodell aus Simulation.h) + Resonanzlauf + Uebernahme der
// Sperrbereiche.
//
// Das ist derselbe Weg, den die Firmware auf dem ESP32 im
// Simulationsbetrieb geht - nur ohne FreeRTOS und ohne Webserver.
// =====================================================================
#include <cmath>
#include <vector>

#include "FanController.h"
#include "ResonanceRunner.h"
#include "Simulation.h"
#include "SignalAnalysis.h"
#include "test_support.h"

using namespace wk;

namespace {

/// Nachbau der Messkette: Streckenmodell -> Vibrationszeitreihe ->
/// dieselbe Auswertung (RMS, Goertzel-Ordnungen) wie auf dem Geraet.
struct SimRig {
  Config cfg;
  EventLog log{400};
  FanController ctrl{cfg, log};
  ResonanceRunner runner{ctrl, cfg, log};
  Simulation sim;
  VibrationAccumulator accu;
  uint32_t t = 0;
  float throttle = 0.0f;
  SensorSnapshot snap;

  SimRig() {
    cfg.sensors.simulate = true;
    // Diese Tests pruefen die Auswertekette bei voller Abtastrate,
    // einschliesslich der Schaufelordnung. Mit der Verdrahtung der
    // Stufe 2 (I2C, 100 kHz) sind nur 800 Hz moeglich - der Fall wird
    // weiter unten eigens geprueft. 400 kHz Bustakt lassen 3200 Hz zu
    // (s. Config::validate).
    cfg.sensors.i2c_hz = 400000;
    cfg.sensors.adxl_odr_hz = 3200.0f;
    cfg.sensors.adxl_window = 1024;
    cfg.validate();
    ctrl.begin(0);
    SimulationConfig sc;
    sc.n_nominal_rpm = cfg.limits.n_nominal_rpm;
    sc.blade_count = cfg.sensors.blade_count;
    sim.configure(sc);
    sim.reset();
    accu.configure(cfg.sensors.adxl_window, cfg.sensors.adxl_odr_hz,
                   cfg.sensors.blade_count);
  }

  void tick() {
    t += 20;
    ctrl.heartbeat(t);

    // 1. Strecke rechnen
    sim.step(throttle, 0.02f);

    // 2. Vibration: 64 Abtastwerte je 20 ms bei 3200 Hz
    static float ax[64], ay[64], az[64];
    const float f_rot = sim.rpm() / 60.0f;
    sim.fillVibration(ax, ay, az, 64, cfg.sensors.adxl_odr_hz);
    accu.push(ax, ay, az, 64, f_rot);

    // 3. Snapshot bauen
    snap.n_rpm = sim.rpm();
    snap.n_valid = sim.rpm() > 100.0f;
    snap.voltage_v = sim.voltage_v();
    snap.current_a = sim.current_a();
    snap.power_w = sim.power_w();
    snap.power_valid = true;
    snap.temp_c = sim.temp_c();
    snap.temp_valid = true;
    const VibrationResult& v = accu.result();
    snap.vib_rms_g = v.rms_g;
    snap.vib_peak_g = v.peak_g;
    snap.vib_order1_g = v.order1_g;
    snap.vib_order9_g = v.order_blade_g;
    snap.vib_valid = accu.hasResult();

    // 4. Regelschritt und Resonanzlauf
    throttle = ctrl.update(snap, t, 0.02f);
    runner.update(t, snap, ctrl.status());
  }

  void run(double seconds) {
    const int steps = static_cast<int>(seconds / 0.02);
    for (int i = 0; i < steps; ++i) tick();
  }

  void runUntilSweepDone(double max_seconds) {
    const int steps = static_cast<int>(max_seconds / 0.02);
    for (int i = 0; i < steps; ++i) {
      tick();
      if (!runner.active()) return;
    }
  }

  bool armAndReady() {
    ctrl.enable(t);
    run(static_cast<double>(cfg.limits.arming_hold_ms) / 1000.0 + 0.2);
    return ctrl.status().state == FanState::Ready;
  }
};

}  // namespace

void run_integration_tests() {
  std::printf("Durchgaengiger Lauf (Simulationsmodell)\n");

  WK_CASE("Simulationsmodell haelt die Nenndrehzahl") {
    SimRig r;
    r.ctrl.setSpeedSetpoint(5500.0f, r.t);
    CHECK(r.armAndReady());
    CHECK(r.ctrl.start(r.t).ok);
    r.run(25.0);
    CHECK(r.ctrl.status().state == FanState::Running);
    CHECK_NEAR(r.sim.rpm(), 5500.0f, 60.0);
    // Strom und Leistung plausibel (Auslegung: 6,1 A bei 5500 1/min)
    CHECK_NEAR(r.snap.current_a, 6.35f, 0.6);
    CHECK(r.snap.power_w > 100.0f);
    CHECK(r.snap.temp_c > 25.0f);
  }

  WK_CASE("Messkette liefert Ordnungen bei Nenndrehzahl") {
    SimRig r;
    r.ctrl.setSpeedSetpoint(5500.0f, r.t);
    r.armAndReady();
    r.ctrl.start(r.t);
    r.run(30.0);
    CHECK(r.snap.vib_valid);
    CHECK(r.accu.result().orders_valid);
    // Unwucht bei 5500 1/min: 0,12 g * (n/n_nenn)^2 * Resonanzfaktor
    CHECK(r.snap.vib_order1_g > 0.05f);
    CHECK(r.snap.vib_order9_g > 0.01f);
    CHECK(r.snap.vib_rms_g > 0.0f);
  }

  WK_CASE("9. Ordnung liegt bei 825 Hz und ist aliasfrei messbar") {
    SimRig r;
    r.ctrl.setSpeedSetpoint(5500.0f, r.t);
    r.armAndReady();
    r.ctrl.start(r.t);
    r.run(30.0);
    std::vector<float> spec;
    float bin = 0.0f;
    CHECK(r.accu.spectrum(&spec, &bin));
    // Maximum oberhalb von 500 Hz suchen -> muss bei 825 Hz liegen
    std::size_t kmax = 0;
    const std::size_t k_from = static_cast<std::size_t>(500.0f / bin);
    for (std::size_t k = k_from; k < spec.size(); ++k) {
      if (spec[k] > spec[kmax == 0 ? k_from : kmax]) kmax = k;
    }
    CHECK_NEAR(kmax * bin, 9.0f * 5500.0f / 60.0f, 3.0 * bin);
  }

  WK_CASE("Resonanzlauf findet die beiden Modellresonanzen") {
    SimRig r;
    // Lauf verkuerzen, damit der Test schnell bleibt: 200er Schritte,
    // kuerzere Fenster. Die Erkennung selbst bleibt unveraendert.
    r.cfg.resonance.n_from_rpm = 2000.0f;
    r.cfg.resonance.n_to_rpm = 5600.0f;
    r.cfg.resonance.n_step_rpm = 200.0f;
    r.cfg.resonance.settle_ms = 600;
    r.cfg.resonance.measure_ms = 600;
    r.cfg.resonance.abort_vib_g = 1.0f;
    r.cfg.validate();
    r.ctrl.applyConfig();

    CHECK(r.armAndReady());
    const CommandResult start = r.runner.start(r.t);
    CHECK(start.ok);
    r.runUntilSweepDone(400.0);

    CHECK(r.runner.phase() == SweepPhase::Done);
    CHECK(r.runner.hasResult());
    const ResonanceAnalysis& a = r.runner.analysis();
    CHECK(a.steps.size() >= 15);
    CHECK(a.baseline_rms_g > 0.0f);
    CHECK(!a.bands.empty());

    // Die Baender muessen 2900 und 4700 1/min einschliessen
    bool covers_2900 = false;
    bool covers_4700 = false;
    for (const BlockedRange& b : a.bands.all()) {
      if (b.contains(2900.0f)) covers_2900 = true;
      if (b.contains(4700.0f)) covers_4700 = true;
    }
    CHECK(covers_2900);
    CHECK(covers_4700);

    // ... und duerfen nicht den gesamten Bereich sperren
    float blocked_width = 0.0f;
    for (const BlockedRange& b : a.bands.all()) blocked_width += b.width();
    CHECK(blocked_width < 3000.0f);
  }

  WK_CASE("Ergebnis uebernehmen und Sollwert wird verschoben") {
    SimRig r;
    r.cfg.resonance.n_from_rpm = 2000.0f;
    r.cfg.resonance.n_to_rpm = 3600.0f;
    r.cfg.resonance.n_step_rpm = 200.0f;
    r.cfg.resonance.settle_ms = 600;
    r.cfg.resonance.measure_ms = 600;
    r.cfg.validate();
    r.ctrl.applyConfig();

    r.armAndReady();
    r.runner.start(r.t);
    r.runUntilSweepDone(300.0);
    CHECK(r.runner.hasResult());
    CHECK(r.cfg.blocked.empty());            // noch nicht uebernommen
    CHECK(r.runner.applyResult(true, r.t).ok);
    CHECK(!r.cfg.blocked.empty());

    // Ein Sollwert in der gefundenen Resonanz muss verschoben werden
    r.run(5.0);
    r.ctrl.setSpeedSetpoint(2900.0f, r.t);
    r.run(0.1);
    CHECK(r.ctrl.status().setpoint_adjusted);
    CHECK(!r.cfg.blocked.isBlocked(r.ctrl.status().n_target_rpm));
  }

  WK_CASE("Resonanzlauf bricht bei zu hoher Vibration ab, Daten bleiben") {
    SimRig r;
    r.cfg.resonance.n_from_rpm = 2000.0f;
    r.cfg.resonance.n_to_rpm = 5600.0f;
    r.cfg.resonance.n_step_rpm = 200.0f;
    r.cfg.resonance.settle_ms = 400;
    r.cfg.resonance.measure_ms = 400;
    r.cfg.resonance.abort_vib_g = 0.05f;   // bewusst sehr niedrig
    r.cfg.validate();
    r.ctrl.applyConfig();

    r.armAndReady();
    r.runner.start(r.t);
    r.runUntilSweepDone(200.0);
    CHECK(r.runner.phase() == SweepPhase::Aborted);
    CHECK(!r.runner.sweep().abortReason().empty());
    // Die Anlage selbst darf dabei NICHT in Stoerung gegangen sein -
    // der Lauf bricht geregelt ab.
    CHECK(r.ctrl.status().state != FanState::Fault);
  }

  WK_CASE("Resonanzlauf ohne Freigabe wird abgewiesen") {
    SimRig r;
    const CommandResult res = r.runner.start(r.t);
    CHECK(!res.ok);
    CHECK(!r.runner.active());
  }

  WK_CASE("Abschaltung waehrend des Laufs beendet ihn") {
    SimRig r;
    r.cfg.resonance.n_from_rpm = 2000.0f;
    r.cfg.resonance.n_to_rpm = 5600.0f;
    r.cfg.resonance.settle_ms = 400;
    r.cfg.resonance.measure_ms = 400;
    r.cfg.validate();
    r.ctrl.applyConfig();
    r.armAndReady();
    r.runner.start(r.t);
    r.run(10.0);
    r.ctrl.emergencyStop(r.t);
    r.run(0.2);
    CHECK(!r.runner.active());
    CHECK(r.ctrl.status().state == FanState::Fault);
  }

  WK_CASE("Anlauf und Auslauf bleiben innerhalb der Rampen") {
    SimRig r;
    r.ctrl.setSpeedSetpoint(5500.0f, r.t);
    r.armAndReady();
    r.ctrl.start(r.t);
    float prev = 0.0f;
    float worst_up = 0.0f;
    for (int i = 0; i < 1200; ++i) {
      r.tick();
      const float c = r.ctrl.status().n_cmd_rpm;
      worst_up = std::max(worst_up, (c - prev) / 0.02f);
      prev = c;
    }
    CHECK(worst_up <= r.cfg.ramp.up_rpm_s * 1.02f);

    r.ctrl.stop(r.t);
    float worst_down = 0.0f;
    for (int i = 0; i < 1200; ++i) {
      r.tick();
      const float c = r.ctrl.status().n_cmd_rpm;
      worst_down = std::max(worst_down, (prev - c) / 0.02f);
      prev = c;
    }
    CHECK(worst_down <= r.cfg.ramp.down_rpm_s * 1.02f);
    CHECK(r.ctrl.status().state == FanState::Ready);
  }

  // ------------------------------------------------------------------
  // Stufe 2 wie wirklich verdrahtet: ADXL345 ueber I2C, 100 kHz, also
  // 800 Hz Abtastrate. Die 1. Ordnung muss messbar bleiben, die
  // Schaufelordnung ehrlich mit 0 beantwortet werden.
  // ------------------------------------------------------------------
  WK_CASE("Stufe 2 ueber I2C: 1. Ordnung ja, Schaufelordnung nein") {
    Config cfg;
    cfg.sensors.simulate = true;
    cfg.sensors.i2c_hz = 100000;
    cfg.sensors.adxl_odr_hz = 800.0f;
    cfg.sensors.adxl_window = 512;
    cfg.validate();
    CHECK_NEAR(cfg.sensors.adxl_odr_hz, 800.0f, 0.1);

    Simulation sim;
    SimulationConfig sc;
    sc.n_nominal_rpm = cfg.limits.n_nominal_rpm;
    sc.blade_count = cfg.sensors.blade_count;
    sim.configure(sc);
    sim.reset();

    VibrationAccumulator accu;
    accu.configure(cfg.sensors.adxl_window, cfg.sensors.adxl_odr_hz,
                   cfg.sensors.blade_count);

    // 16 Abtastwerte je 20 ms sind 800 Hz.
    float ax[16], ay[16], az[16];
    bool complete = false;
    for (int i = 0; i < 400; ++i) {
      sim.step(71.6f, 0.02f);   // Gasgrenze der Stufe 1 -> ~5500 1/min
      const float f_rot = sim.rpm() / 60.0f;
      sim.fillVibration(ax, ay, az, 16, cfg.sensors.adxl_odr_hz);
      if (accu.push(ax, ay, az, 16, f_rot)) complete = true;
    }
    CHECK(complete);

    const VibrationResult v = accu.result();
    CHECK(v.rms_g > 0.0f);
    // 1. Ordnung bei etwa 91 Hz, weit unter Nyquist (400 Hz)
    CHECK(v.order1_g > 0.02f);
    // 9. Ordnung bei 825 Hz: ueber Nyquist. SignalAnalysis liefert
    // dafuer 0 und setzt orders_valid NICHT - lieber keine Zahl als
    // eine falsche.
    CHECK_NEAR(v.order_blade_g, 0.0f, 1e-6);
  }
}

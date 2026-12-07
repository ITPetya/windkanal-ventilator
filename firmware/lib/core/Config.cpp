#include "Config.h"

#include <algorithm>
#include <cmath>

namespace wk {

namespace {

template <typename T>
void clampNote(T& value, T lo, T hi, const char* name,
               std::vector<std::string>* notes) {
  const T before = value;
  value = std::min(std::max(value, lo), hi);
  if (value != before && notes != nullptr) {
    notes->push_back(std::string(name) + " begrenzt");
  }
}

void orderNote(float& lo, float& hi, const char* name,
               std::vector<std::string>* notes) {
  if (hi < lo) {
    std::swap(lo, hi);
    if (notes != nullptr) notes->push_back(std::string(name) + " vertauscht");
  }
}

}  // namespace

void Config::validate(std::vector<std::string>* notes) {
  Limits& L = limits;

  clampNote(L.n_max_test_rpm, 1000.0f, Limits::kAbsMaxRpm, "n_max_test", notes);
  clampNote(L.n_max_normal_rpm, 1000.0f, L.n_max_test_rpm, "n_max_normal", notes);
  clampNote(L.n_nominal_rpm, 500.0f, L.n_max_normal_rpm, "n_nominal", notes);
  clampNote(L.n_min_run_rpm, 200.0f, L.n_nominal_rpm, "n_min_run", notes);
  clampNote(L.n_trip_margin_pct, 1.0f, 20.0f, "n_trip_margin", notes);

  clampNote(L.vib_rms_trip_g, 0.05f, Limits::kAbsMaxVibG, "vib_rms_trip", notes);
  clampNote(L.vib_rms_warn_g, 0.01f, L.vib_rms_trip_g, "vib_rms_warn", notes);
  clampNote(L.vib_jump_g, 0.02f, Limits::kAbsMaxVibG, "vib_jump", notes);
  clampNote(L.vib_jump_window_ms, 200u, 10000u, "vib_jump_window", notes);

  clampNote(L.temp_trip_c, 30.0f, Limits::kAbsMaxTempC, "temp_trip", notes);
  clampNote(L.temp_warn_c, 20.0f, L.temp_trip_c, "temp_warn", notes);

  clampNote(L.current_trip_a, 1.0f, Limits::kAbsMaxCurrentA, "current_trip", notes);
  clampNote(L.current_warn_a, 0.5f, L.current_trip_a, "current_warn", notes);
  clampNote(L.voltage_min_v, 5.0f, 30.0f, "voltage_min", notes);
  clampNote(L.voltage_max_v, 10.0f, 36.0f, "voltage_max", notes);
  orderNote(L.voltage_min_v, L.voltage_max_v, "Spannungsgrenzen", notes);

  clampNote(L.hall_timeout_ms, 100u, 5000u, "hall_timeout", notes);
  clampNote(L.watchdog_ms, 200u, Limits::kAbsMaxWatchdogMs, "watchdog", notes);
  clampNote(L.arming_hold_ms, 1000u, 20000u, "arming_hold", notes);
  clampNote(L.sensor_timeout_ms, 300u, 10000u, "sensor_timeout", notes);

  clampNote(L.throttle_max_pct, 10.0f, Limits::kAbsMaxThrottlePct, "throttle_max",
            notes);
  clampNote(L.throttle_min_pct, 0.0f, 20.0f, "throttle_min", notes);

  // --- Regler --------------------------------------------------------
  clampNote(pid.kp, 0.0f, 1.0f, "pid.kp", notes);
  clampNote(pid.ki, 0.0f, 5.0f, "pid.ki", notes);
  clampNote(pid.kd, 0.0f, 0.1f, "pid.kd", notes);
  clampNote(pid.d_filter_tau_s, 0.0f, 2.0f, "pid.d_filter_tau", notes);
  clampNote(pid.motor_kv, 10.0f, 5000.0f, "pid.motor_kv", notes);
  clampNote(pid.supply_v, 5.0f, 36.0f, "pid.supply_v", notes);
  clampNote(pid.ff_scale, 0.3f, 3.0f, "pid.ff_scale", notes);

  // --- Rampen --------------------------------------------------------
  clampNote(ramp.up_rpm_s, 20.0f, 4000.0f, "ramp.up", notes);
  clampNote(ramp.down_rpm_s, 20.0f, 6000.0f, "ramp.down", notes);
  clampNote(ramp.traverse_rpm_s, 100.0f, 10000.0f, "ramp.traverse", notes);
  // Durchfahren darf nie langsamer sein als normales Hochfahren.
  if (ramp.traverse_rpm_s < ramp.up_rpm_s) {
    ramp.traverse_rpm_s = ramp.up_rpm_s;
    if (notes != nullptr) notes->push_back("ramp.traverse auf ramp.up angehoben");
  }
  clampNote(ramp.up_pct_s, 0.5f, 100.0f, "ramp.up_pct", notes);
  clampNote(ramp.down_pct_s, 0.5f, 200.0f, "ramp.down_pct", notes);

  // --- Resonanzlauf --------------------------------------------------
  clampNote(resonance.n_from_rpm, L.n_min_run_rpm, L.n_max_normal_rpm,
            "res.n_from", notes);
  clampNote(resonance.n_to_rpm, L.n_min_run_rpm, L.n_max_normal_rpm, "res.n_to",
            notes);
  orderNote(resonance.n_from_rpm, resonance.n_to_rpm, "res-Grenzen", notes);
  clampNote(resonance.n_step_rpm, 25.0f, 500.0f, "res.n_step", notes);
  clampNote(resonance.settle_ms, 200u, 20000u, "res.settle", notes);
  clampNote(resonance.measure_ms, 300u, 20000u, "res.measure", notes);
  clampNote(resonance.detect_factor, 1.1f, 10.0f, "res.detect_factor", notes);
  clampNote(resonance.detect_abs_g, 0.005f, 2.0f, "res.detect_abs", notes);
  clampNote(resonance.band_margin_rpm, 25.0f, 600.0f, "res.band_margin", notes);
  clampNote(resonance.baseline_window_steps, 2, 40, "res.baseline_window", notes);
  clampNote(resonance.abort_vib_g, 0.05f, L.vib_rms_trip_g, "res.abort_vib", notes);

  // --- Messkette -----------------------------------------------------
  // Nur 1600 oder 3200 Hz sind beim ADXL345 fuer die 9. Ordnung
  // brauchbar; alles andere wird auf 3200 Hz gesetzt.
  if (sensors.adxl_odr_hz != 1600.0f && sensors.adxl_odr_hz != 3200.0f) {
    sensors.adxl_odr_hz = 3200.0f;
    if (notes != nullptr) notes->push_back("adxl_odr auf 3200 Hz gesetzt");
  }
  clampNote(sensors.adxl_window, 256u, 4096u, "adxl_window", notes);
  clampNote(sensors.hall_pulses_per_rev, 1.0f, 12.0f, "hall_ppr", notes);
  clampNote(sensors.hall_average, 1u, 32u, "hall_average", notes);
  clampNote(sensors.hall_min_interval_us, 200u, 50000u, "hall_min_interval", notes);
  clampNote(sensors.shunt_mohm, 0.1f, 100.0f, "shunt", notes);
  clampNote(sensors.blade_count, 2, 40, "blade_count", notes);

  // Aliasing-Pruefung: die hoechste zu messende Ordnung muss unter der
  // Nyquist-Grenze liegen.
  const float f_order_max =
      sensors.blade_count * L.n_max_test_rpm / 60.0f;
  if (f_order_max > 0.5f * sensors.adxl_odr_hz && notes != nullptr) {
    notes->push_back("Abtastrate zu niedrig fuer die Schaufelpassierfrequenz");
  }

  // --- Netz ----------------------------------------------------------
  clampNote(net.telemetry_hz, 1u, 25u, "telemetry_hz", notes);
  clampNote(net.csv_hz, 1u, 50u, "csv_hz", notes);
  clampNote(net.csv_rows, 100u, 20000u, "csv_rows", notes);
  if (net.hostname.empty()) net.hostname = "windkanal";
  if (net.ap_ssid.empty()) net.ap_ssid = "Windkanal-Ventilator";
  if (net.ap_pass.size() < 8) {
    net.ap_pass = "windkanal24";
    if (notes != nullptr) notes->push_back("AP-Passwort zu kurz, Standard gesetzt");
  }

  blocked.sanitize();
}

}  // namespace wk

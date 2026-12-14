// SPDX-License-Identifier: MIT
// Reading and writing the configuration as JSON.
// =====================================================================
// JSON-Serialisierung der Konfiguration (ArduinoJson 7).
// Getrennt von Config.cpp, damit die Validierung ohne JSON-Bibliothek
// lesbar bleibt.
//
// Geheimnisse (WLAN-Passwoerter, Passworthash, OTA-Passwort) werden nur
// geschrieben, wenn `include_secrets` gesetzt ist - also in die Datei im
// Flash, aber nie in eine API-Antwort.
// =====================================================================
#include <ArduinoJson.h>

#include "Config.h"

namespace wk {

namespace {

void limitsTo(JsonObject o, const Limits& L) {
  o["n_nominal_rpm"] = L.n_nominal_rpm;
  o["n_max_normal_rpm"] = L.n_max_normal_rpm;
  o["n_max_test_rpm"] = L.n_max_test_rpm;
  o["n_min_run_rpm"] = L.n_min_run_rpm;
  o["n_trip_margin_pct"] = L.n_trip_margin_pct;
  o["overspeed_factor"] = L.overspeed_factor;
  o["vib_rms_warn_g"] = L.vib_rms_warn_g;
  o["vib_rms_trip_g"] = L.vib_rms_trip_g;
  o["vib_jump_g"] = L.vib_jump_g;
  o["vib_jump_window_ms"] = L.vib_jump_window_ms;
  o["temp_warn_c"] = L.temp_warn_c;
  o["temp_trip_c"] = L.temp_trip_c;
  o["current_warn_a"] = L.current_warn_a;
  o["current_trip_a"] = L.current_trip_a;
  o["voltage_min_v"] = L.voltage_min_v;
  o["voltage_max_v"] = L.voltage_max_v;
  o["hall_timeout_ms"] = L.hall_timeout_ms;
  o["watchdog_ms"] = L.watchdog_ms;
  o["arming_hold_ms"] = L.arming_hold_ms;
  o["sensor_timeout_ms"] = L.sensor_timeout_ms;
  o["throttle_max_pct"] = L.throttle_max_pct;
  o["throttle_at_nominal_pct"] = L.throttle_at_nominal_pct;
  // Totband des Reglers (gemessen, s. ThrottleCurve.h)
  o["throttle_min_run_pct"] = L.throttle_min_run_pct;
  o["throttle_start_pct"] = L.throttle_start_pct;
  o["throttle_start_kick_ms"] = L.throttle_start_kick_ms;
  o["throttle_min_pct"] = L.throttle_min_pct;
}

void limitsFrom(JsonObjectConst o, Limits& L) {
  if (o.isNull()) return;
  L.n_nominal_rpm = o["n_nominal_rpm"] | L.n_nominal_rpm;
  L.n_max_normal_rpm = o["n_max_normal_rpm"] | L.n_max_normal_rpm;
  L.n_max_test_rpm = o["n_max_test_rpm"] | L.n_max_test_rpm;
  L.n_min_run_rpm = o["n_min_run_rpm"] | L.n_min_run_rpm;
  L.n_trip_margin_pct = o["n_trip_margin_pct"] | L.n_trip_margin_pct;
  L.overspeed_factor = o["overspeed_factor"] | L.overspeed_factor;
  L.vib_rms_warn_g = o["vib_rms_warn_g"] | L.vib_rms_warn_g;
  L.vib_rms_trip_g = o["vib_rms_trip_g"] | L.vib_rms_trip_g;
  L.vib_jump_g = o["vib_jump_g"] | L.vib_jump_g;
  L.vib_jump_window_ms = o["vib_jump_window_ms"] | L.vib_jump_window_ms;
  L.temp_warn_c = o["temp_warn_c"] | L.temp_warn_c;
  L.temp_trip_c = o["temp_trip_c"] | L.temp_trip_c;
  L.current_warn_a = o["current_warn_a"] | L.current_warn_a;
  L.current_trip_a = o["current_trip_a"] | L.current_trip_a;
  L.voltage_min_v = o["voltage_min_v"] | L.voltage_min_v;
  L.voltage_max_v = o["voltage_max_v"] | L.voltage_max_v;
  L.hall_timeout_ms = o["hall_timeout_ms"] | L.hall_timeout_ms;
  L.watchdog_ms = o["watchdog_ms"] | L.watchdog_ms;
  L.arming_hold_ms = o["arming_hold_ms"] | L.arming_hold_ms;
  L.sensor_timeout_ms = o["sensor_timeout_ms"] | L.sensor_timeout_ms;
  L.throttle_max_pct = o["throttle_max_pct"] | L.throttle_max_pct;
  L.throttle_at_nominal_pct =
      o["throttle_at_nominal_pct"] | L.throttle_at_nominal_pct;
  L.throttle_min_run_pct = o["throttle_min_run_pct"] | L.throttle_min_run_pct;
  L.throttle_start_pct = o["throttle_start_pct"] | L.throttle_start_pct;
  L.throttle_start_kick_ms =
      o["throttle_start_kick_ms"] | L.throttle_start_kick_ms;
  L.throttle_min_pct = o["throttle_min_pct"] | L.throttle_min_pct;
}

}  // namespace

std::string Config::toJson(bool include_secrets) const {
  JsonDocument doc;
  doc["version"] = 1;

  limitsTo(doc["limits"].to<JsonObject>(), limits);

  JsonObject p = doc["pid"].to<JsonObject>();
  p["kp"] = pid.kp;
  p["ki"] = pid.ki;
  p["kd"] = pid.kd;
  p["d_filter_tau_s"] = pid.d_filter_tau_s;
  p["feed_forward"] = pid.feed_forward;
  p["motor_kv"] = pid.motor_kv;
  p["supply_v"] = pid.supply_v;
  p["ff_scale"] = pid.ff_scale;

  JsonObject r = doc["ramp"].to<JsonObject>();
  r["up_rpm_s"] = ramp.up_rpm_s;
  r["down_rpm_s"] = ramp.down_rpm_s;
  r["traverse_rpm_s"] = ramp.traverse_rpm_s;
  r["up_pct_s"] = ramp.up_pct_s;
  r["down_pct_s"] = ramp.down_pct_s;

  JsonObject s = doc["resonance"].to<JsonObject>();
  s["n_from_rpm"] = resonance.n_from_rpm;
  s["n_to_rpm"] = resonance.n_to_rpm;
  s["n_step_rpm"] = resonance.n_step_rpm;
  s["settle_ms"] = resonance.settle_ms;
  s["measure_ms"] = resonance.measure_ms;
  s["detect_factor"] = resonance.detect_factor;
  s["detect_abs_g"] = resonance.detect_abs_g;
  s["band_margin_rpm"] = resonance.band_margin_rpm;
  s["baseline_window_steps"] = resonance.baseline_window_steps;
  s["abort_vib_g"] = resonance.abort_vib_g;
  s["include_order_criterion"] = resonance.include_order_criterion;

  JsonObject c = doc["sensors"].to<JsonObject>();
  c["i2c_hz"] = sensors.i2c_hz;
  c["adxl_odr_hz"] = sensors.adxl_odr_hz;
  c["adxl_window"] = sensors.adxl_window;
  c["hall_pulses_per_rev"] = sensors.hall_pulses_per_rev;
  c["hall_average"] = sensors.hall_average;
  c["hall_min_interval_us"] = sensors.hall_min_interval_us;
  c["shunt_mohm"] = sensors.shunt_mohm;
  c["ina_max_current_a"] = sensors.ina_max_current_a;
  c["blade_count"] = sensors.blade_count;
  c["simulate"] = sensors.simulate;

  JsonObject n = doc["net"].to<JsonObject>();
  n["hostname"] = net.hostname;
  n["sta_ssid"] = net.sta_ssid;
  n["sta_ssid2"] = net.sta_ssid2;
  n["ap_ssid"] = net.ap_ssid;
  n["telemetry_hz"] = net.telemetry_hz;
  n["csv_rows"] = net.csv_rows;
  n["csv_hz"] = net.csv_hz;
  n["ui_pass_set"] = !net.ui_pass_hash.empty();
  n["ui_pass_initial"] = net.ui_pass_initial;
  n["language"] = net.language;
  if (include_secrets) {
    n["sta_pass"] = net.sta_pass;
    n["sta_pass2"] = net.sta_pass2;
    n["ap_pass"] = net.ap_pass;
    n["ui_pass_hash"] = net.ui_pass_hash;
    n["ui_pass_salt"] = net.ui_pass_salt;
    n["ota_pass"] = net.ota_pass;
  }

  doc["variant"] = variant;

  JsonObject g = doc["guards"].to<JsonObject>();
  g["enabled"] = guards.enabled;
  g["closed_means_mounted"] = guards.closed_means_mounted;
  g["open_confirm_ms"] = guards.open_confirm_ms;
  g["close_confirm_ms"] = guards.close_confirm_ms;

  JsonArray b = doc["blocked"].to<JsonArray>();
  for (const BlockedRange& range : blocked.all()) {
    JsonObject e = b.add<JsonObject>();
    e["lo"] = range.lo_rpm;
    e["hi"] = range.hi_rpm;
    e["auto"] = range.automatic;
    e["label"] = range.label;
  }

  JsonObject rel = doc["release"].to<JsonObject>();
  rel["request_ms"] = release.timings.request_ms;
  rel["idle_ms"] = release.timings.idle_ms;
  rel["running_ms"] = release.timings.running_ms;
  rel["reconfirm_ms"] = release.timings.reconfirm_ms;
  rel["display_timeout_ms"] = release.timings.display_timeout_ms;
  rel["allow_without_display"] = release.allow_without_display;
  rel["controller"] = release.controller;
  rel["backlight_pct"] = release.backlight_pct;
  rel["backlight_max_pct"] = Limits::kBacklightMaxPct;
  JsonArray rtc = rel["touch_cal"].to<JsonArray>();
  for (uint16_t v : release.touch_cal) rtc.add(v);
  // Die Grenzen mitsenden: Die Oberflaeche soll die Schieber nicht
  // selbst mit Zahlen fuellen, die hier schon stehen.
  JsonObject rl = rel["limits"].to<JsonObject>();
  rl["request_min"] = ReleaseTimings::kRequestMin;
  rl["request_max"] = ReleaseTimings::kRequestMax;
  rl["idle_min"] = ReleaseTimings::kIdleMin;
  rl["idle_max"] = ReleaseTimings::kIdleMax;
  rl["running_min"] = ReleaseTimings::kRunningMin;
  rl["running_max"] = ReleaseTimings::kRunningMax;
  rl["reconfirm_min"] = ReleaseTimings::kReconfirmMin;
  rl["reconfirm_max"] = ReleaseTimings::kReconfirmMax;
  JsonArray rv = rel["values"].to<JsonArray>();
  for (const std::string& v : release.values) rv.add(v);

  // Gas-Drehzahl-Kennlinie (Messung ohne Laufrad). Reine Anzeigedaten -
  // die Gasgrenze haengt NICHT daran, s. Config::throttleLimitPct.
  JsonArray cv = doc["curve"].to<JsonArray>();
  for (std::size_t i = 0; i < curve.size(); ++i) {
    JsonObject e = cv.add<JsonObject>();
    e["pct"] = curve.at(i).pct;
    e["rpm"] = curve.at(i).rpm;
  }

  std::string out;
  serializeJson(doc, out);
  return out;
}

bool Config::fromJson(const std::string& json, std::vector<std::string>* notes) {
  JsonDocument doc;
  const DeserializationError err = deserializeJson(doc, json);
  if (err) {
    if (notes != nullptr) {
      notes->push_back(std::string("JSON-Fehler: ") + err.c_str());
    }
    return false;
  }

  limitsFrom(doc["limits"].as<JsonObjectConst>(), limits);

  JsonObjectConst p = doc["pid"].as<JsonObjectConst>();
  if (!p.isNull()) {
    pid.kp = p["kp"] | pid.kp;
    pid.ki = p["ki"] | pid.ki;
    pid.kd = p["kd"] | pid.kd;
    pid.d_filter_tau_s = p["d_filter_tau_s"] | pid.d_filter_tau_s;
    pid.feed_forward = p["feed_forward"] | pid.feed_forward;
    pid.motor_kv = p["motor_kv"] | pid.motor_kv;
    pid.supply_v = p["supply_v"] | pid.supply_v;
    pid.ff_scale = p["ff_scale"] | pid.ff_scale;
  }

  JsonObjectConst r = doc["ramp"].as<JsonObjectConst>();
  if (!r.isNull()) {
    ramp.up_rpm_s = r["up_rpm_s"] | ramp.up_rpm_s;
    ramp.down_rpm_s = r["down_rpm_s"] | ramp.down_rpm_s;
    ramp.traverse_rpm_s = r["traverse_rpm_s"] | ramp.traverse_rpm_s;
    ramp.up_pct_s = r["up_pct_s"] | ramp.up_pct_s;
    ramp.down_pct_s = r["down_pct_s"] | ramp.down_pct_s;
  }

  JsonObjectConst s = doc["resonance"].as<JsonObjectConst>();
  if (!s.isNull()) {
    resonance.n_from_rpm = s["n_from_rpm"] | resonance.n_from_rpm;
    resonance.n_to_rpm = s["n_to_rpm"] | resonance.n_to_rpm;
    resonance.n_step_rpm = s["n_step_rpm"] | resonance.n_step_rpm;
    resonance.settle_ms = s["settle_ms"] | resonance.settle_ms;
    resonance.measure_ms = s["measure_ms"] | resonance.measure_ms;
    resonance.detect_factor = s["detect_factor"] | resonance.detect_factor;
    resonance.detect_abs_g = s["detect_abs_g"] | resonance.detect_abs_g;
    resonance.band_margin_rpm = s["band_margin_rpm"] | resonance.band_margin_rpm;
    resonance.baseline_window_steps =
        s["baseline_window_steps"] | resonance.baseline_window_steps;
    resonance.abort_vib_g = s["abort_vib_g"] | resonance.abort_vib_g;
    resonance.include_order_criterion =
        s["include_order_criterion"] | resonance.include_order_criterion;
  }

  JsonObjectConst c = doc["sensors"].as<JsonObjectConst>();
  if (!c.isNull()) {
    sensors.i2c_hz = c["i2c_hz"] | sensors.i2c_hz;
    sensors.adxl_odr_hz = c["adxl_odr_hz"] | sensors.adxl_odr_hz;
    sensors.adxl_window = c["adxl_window"] | sensors.adxl_window;
    sensors.hall_pulses_per_rev =
        c["hall_pulses_per_rev"] | sensors.hall_pulses_per_rev;
    sensors.hall_average = c["hall_average"] | sensors.hall_average;
    sensors.hall_min_interval_us =
        c["hall_min_interval_us"] | sensors.hall_min_interval_us;
    sensors.shunt_mohm = c["shunt_mohm"] | sensors.shunt_mohm;
    sensors.ina_max_current_a = c["ina_max_current_a"] | sensors.ina_max_current_a;
    sensors.blade_count = c["blade_count"] | sensors.blade_count;
    sensors.simulate = c["simulate"] | sensors.simulate;
  }

  variant = doc["variant"] | variant;

  JsonObjectConst g = doc["guards"].as<JsonObjectConst>();
  if (!g.isNull()) {
    guards.enabled = g["enabled"] | guards.enabled;
    guards.closed_means_mounted =
        g["closed_means_mounted"] | guards.closed_means_mounted;
    guards.open_confirm_ms = g["open_confirm_ms"] | guards.open_confirm_ms;
    guards.close_confirm_ms = g["close_confirm_ms"] | guards.close_confirm_ms;
  }

  JsonObjectConst n = doc["net"].as<JsonObjectConst>();
  if (!n.isNull()) {
    net.hostname = n["hostname"] | net.hostname;
    net.sta_ssid = n["sta_ssid"] | net.sta_ssid;
    net.sta_pass = n["sta_pass"] | net.sta_pass;
    net.sta_ssid2 = n["sta_ssid2"] | net.sta_ssid2;
    net.sta_pass2 = n["sta_pass2"] | net.sta_pass2;
    net.ap_ssid = n["ap_ssid"] | net.ap_ssid;
    net.ap_pass = n["ap_pass"] | net.ap_pass;
    net.ui_pass_hash = n["ui_pass_hash"] | net.ui_pass_hash;
    net.ui_pass_salt = n["ui_pass_salt"] | net.ui_pass_salt;
    net.ota_pass = n["ota_pass"] | net.ota_pass;
    net.telemetry_hz = n["telemetry_hz"] | net.telemetry_hz;
    net.csv_rows = n["csv_rows"] | net.csv_rows;
    net.csv_hz = n["csv_hz"] | net.csv_hz;
    net.ui_pass_initial = n["ui_pass_initial"] | net.ui_pass_initial;
    net.language = n["language"] | net.language;
  }

  JsonArrayConst b = doc["blocked"].as<JsonArrayConst>();
  if (!b.isNull()) {
    blocked.clearAll();
    for (JsonObjectConst e : b) {
      blocked.add(e["lo"] | 0.0f, e["hi"] | 0.0f, e["auto"] | false,
                  std::string(e["label"] | ""));
    }
  }

  JsonObjectConst rel = doc["release"].as<JsonObjectConst>();
  if (!rel.isNull()) {
    ReleaseTimings& rt = release.timings;
    rt.request_ms = rel["request_ms"] | rt.request_ms;
    rt.idle_ms = rel["idle_ms"] | rt.idle_ms;
    rt.running_ms = rel["running_ms"] | rt.running_ms;
    rt.reconfirm_ms = rel["reconfirm_ms"] | rt.reconfirm_ms;
    rt.display_timeout_ms = rel["display_timeout_ms"] | rt.display_timeout_ms;
    release.allow_without_display =
        rel["allow_without_display"] | release.allow_without_display;
    release.controller =
        std::string(rel["controller"] | release.controller.c_str());
    release.backlight_pct = rel["backlight_pct"] | release.backlight_pct;
    // backlight_max_pct wird NICHT gelesen: Die Grenze steht im
    // Quelltext und wird mitgesendet, damit die Oberflaeche sie
    // anzeigen kann. Liesse sie sich zurueckschreiben, waere sie
    // keine Grenze.
    JsonArrayConst rtc = rel["touch_cal"].as<JsonArrayConst>();
    if (!rtc.isNull()) {
      release.touch_cal.clear();
      for (JsonVariantConst v : rtc) {
        if (v.is<unsigned>() || v.is<int>()) {
          const long raw = v.as<long>();
          release.touch_cal.push_back(
              static_cast<uint16_t>(raw < 0 ? 0 : (raw > 65535 ? 65535 : raw)));
        }
      }
    }
    JsonArrayConst rv = rel["values"].as<JsonArrayConst>();
    if (!rv.isNull()) {
      release.values.clear();
      for (JsonVariantConst v : rv) {
        const char* name = v.as<const char*>();
        if (name != nullptr && name[0] != '\0') release.values.push_back(name);
      }
    }
  }

  JsonArrayConst cv = doc["curve"].as<JsonArrayConst>();
  if (!cv.isNull()) {
    curve.clear();
    for (JsonObjectConst e : cv) {
      curve.add(e["pct"] | -1.0f, e["rpm"] | -1.0f);
    }
  }

  validate(notes);
  return true;
}

}  // namespace wk

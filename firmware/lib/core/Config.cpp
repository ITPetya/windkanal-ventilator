// SPDX-License-Identifier: MIT
// All limits and settings in one place, with validation.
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

float Config::throttleLimitPct(bool test_mode) const {
  const float n_ref = limits.n_nominal_rpm;
  const float n_wanted =
      test_mode ? n_ref * limits.overspeed_factor : n_ref;

  float pct;
  if (limits.throttle_at_nominal_pct > 0.0f && n_ref > 1.0f) {
    // Gemessen: linear mitskalieren, weil n ~ Gas.
    pct = limits.throttle_at_nominal_pct * (n_wanted / n_ref);
  } else {
    const float kv_u = pid.motor_kv * pid.supply_v;
    // Ohne brauchbare Motordaten bleibt nur die harte Grenze. Das ist
    // kein stiller Ausfall: validate() haelt KV und Spannung in
    // sinnvollen Bereichen, dieser Zweig greift also praktisch nie.
    pct = (kv_u > 1.0f) ? (100.0f * n_wanted / kv_u) : limits.throttle_max_pct;
  }

  if (pct > limits.throttle_max_pct) pct = limits.throttle_max_pct;

  // --- Die freigegebene Grenze, zuletzt und ohne Ausnahme ------------
  //
  // Alles darueber kam aus Werten, die in der Oberflaeche stehen:
  // throttle_at_nominal_pct, n_nominal_rpm, motor_kv, supply_v,
  // throttle_max_pct. Jeder davon konnte die Grenze anheben. Diese
  // Zeilen stehen deshalb NACH allen anderen und kennen keinen
  // Sonderfall.
  //
  // Im Pruefmodus gilt dieselbe Zahl mal overspeed_factor - der
  // Ueberdrehzahl-Test ist ausdruecklich freigegeben, aber auch er
  // rechnet von der freigegebenen Grenze aus und nicht von einer
  // Wunschdrehzahl.
  const float approved =
      test_mode ? Limits::kApprovedThrottlePct * limits.overspeed_factor
                : Limits::kApprovedThrottlePct;
  if (pct > approved) pct = approved;

  if (pct > Limits::kAbsMaxThrottlePct) pct = Limits::kAbsMaxThrottlePct;
  if (pct < limits.throttle_min_pct) pct = limits.throttle_min_pct;
  return pct;
}

float Config::estimatedRpm(float throttle_pct) const {
  // Gemessene Kennlinie, wenn vorhanden - sie kennt auch das Totband.
  if (curve.usable()) {
    return curve.rpmAt(throttle_pct, limits.throttle_min_run_pct);
  }
  // Sonst die Leerlaufbeziehung. Unter dem Mindestgas steht der Motor;
  // das gilt unabhaengig davon, woher die Zahl kommt.
  if (throttle_pct < limits.throttle_min_run_pct) return 0.0f;
  return pid.motor_kv * pid.supply_v * throttle_pct / 100.0f;
}

void Config::validate(std::vector<std::string>* notes) {
  Limits& L = limits;

  clampNote(L.n_max_test_rpm, 1000.0f, Limits::kAbsMaxRpm, "n_max_test", notes);
  clampNote(L.n_max_normal_rpm, 1000.0f, L.n_max_test_rpm, "n_max_normal", notes);
  clampNote(L.n_nominal_rpm, 500.0f, L.n_max_normal_rpm, "n_nominal", notes);
  clampNote(L.n_min_run_rpm, 200.0f, L.n_nominal_rpm, "n_min_run", notes);
  clampNote(L.n_trip_margin_pct, 1.0f, 20.0f, "n_trip_margin", notes);
  // Der Pruefmodus darf hoechstens so weit gehen, wie die Auslegung
  // tragt (Containment-Faktor 1,2) - und mindestens bis zur
  // Nenndrehzahl, sonst waere er sinnlos.
  clampNote(L.overspeed_factor, 1.0f, 1.2f, "overspeed_factor", notes);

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
  // 0 bleibt 0 ("rechnen"); ein eingetragener Wert muss plausibel sein.
  if (L.throttle_at_nominal_pct != 0.0f) {
    clampNote(L.throttle_at_nominal_pct, 10.0f, Limits::kAbsMaxThrottlePct,
              "throttle_at_nominal", notes);
  }

  // --- Totband -------------------------------------------------------
  // Obergrenze 40 %: Ein Mindestgas darueber waere kein Totband mehr,
  // sondern eine Betriebsart, in der der Ventilator nicht langsam
  // laufen kann.
  clampNote(L.throttle_min_run_pct, 0.0f, 40.0f, "throttle_min_run", notes);
  clampNote(L.throttle_start_pct, 0.0f, 50.0f, "throttle_start", notes);
  // Der Anlaufstoss muss ueber dem Mindestgas liegen, sonst stoesst er
  // nicht an: Er soll den Motor aus dem Stillstand holen, und dafuer
  // braucht es mehr als das Gas, bei dem er gerade noch weiterlaeuft.
  if (L.throttle_start_pct < L.throttle_min_run_pct) {
    L.throttle_start_pct = L.throttle_min_run_pct;
    if (notes != nullptr) {
      notes->push_back(
          "throttle_start auf throttle_min_run angehoben - der Anlaufstoss "
          "muss mindestens so gross sein wie das Mindestgas");
    }
  }
  // Der Anlaufstoss darf die Gasgrenze nicht aushebeln.
  // Wer ueber die freigegebene Grenze hinaus will, bekommt kein
  // stilles Begrenzen, sondern eine Anmerkung im Ereignisprotokoll.
  // throttleLimitPct() haelt die Grenze ohnehin ein - aber jemand, der
  // 90 % eintraegt und 71,6 % bekommt, soll erfahren warum und nicht
  // glauben, die Eingabe sei angekommen.
  // throttle_max_pct wird hier absichtlich NICHT angemerkt. Das Feld
  // deckt auch den Pruefmodus ab (85,9 % bei 1,2-facher Drehzahl), muss
  // also ueber der normalen Grenze liegen - eine Anmerkung dazu waere
  // auf den Vorgabewerten immer da und damit wertlos. Begrenzt wird es
  // ohnehin in throttleLimitPct().
  if (L.throttle_at_nominal_pct > Limits::kApprovedThrottlePct &&
      notes != nullptr) {
    notes->push_back(
        "gemessenes Gas bei Nenndrehzahl liegt ueber der freigegebenen "
        "Gasgrenze - die Nenndrehzahl wird unter Last nicht erreicht, "
        "und das bleibt so");
  }

  const float lim = throttleLimitPct(false);
  if (L.throttle_start_pct > lim) {
    L.throttle_start_pct = lim;
    if (notes != nullptr) {
      notes->push_back("throttle_start auf die Gasgrenze begrenzt");
    }
  }
  clampNote(L.throttle_start_kick_ms, 0u, 3000u, "throttle_start_kick", notes);

  // --- Freigabe ------------------------------------------------------
  if (release.timings.clamp() && notes != nullptr) {
    notes->push_back("Fristen der Freigabe auf ihre Grenzen begrenzt");
  }
  clampNote(release.backlight_pct, 10.0f, Limits::kBacklightMaxPct,
            "release.backlight", notes);
  // Die Kalibrierung ist entweder vollstaendig oder gar nicht da.
  // Vier von acht Werten ergeben eine Abbildung, die irgendwohin
  // zeigt - und zwar so, dass die Schaltflaeche "Ablehnen" dort
  // liegen kann, wo man "Bestaetigen" drueckt.
  if (!release.touch_cal.empty() && release.touch_cal.size() != 8) {
    release.touch_cal.clear();
    if (notes != nullptr) {
      notes->push_back(
          "release.touch_cal hat nicht acht Werte - verworfen, es "
          "gelten die Eckwerte des Treibers");
    }
  }
  if (release.controller != "auto" && release.controller != "ili9486" &&
      release.controller != "st7796s") {
    release.controller = "auto";
    if (notes != nullptr) {
      notes->push_back("release.controller unbekannt - auf \"auto\" gesetzt");
    }
  }
  // Der Schalter wird NICHT stillschweigend hingenommen: Wer ohne
  // bestaetigende Anzeige faehrt, soll es bei jedem Laden der
  // Konfiguration lesen.
  if (release.allow_without_display && notes != nullptr) {
    notes->push_back(
        "ACHTUNG: Freigabe ohne Anzeige ist eingeschaltet - es "
        "bestaetigt niemand am Geraet, dass der Kanal frei ist");
  }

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
  // Der I2C-Takt bleibt in dem Rahmen, den die Verdrahtung tragt
  // (4,7 kOhm Pull-up, 0,6 m Leitung).
  clampNote(sensors.i2c_hz, 50000u, 400000u, "i2c_hz", notes);
  // Nur Stufen, die der ADXL345 kann. Hoeher als 800 Hz ist ueber I2C
  // bei 100 kHz nicht uebertragbar (Adxl345.h): 1600 und 3200 Hz
  // werden deshalb nur mit entsprechend hoeherem Bustakt zugelassen.
  {
    const float allowed[] = {100.0f, 200.0f, 400.0f, 800.0f, 1600.0f, 3200.0f};
    float best = allowed[0];
    for (const float a : allowed) {
      if (std::fabs(a - sensors.adxl_odr_hz) < std::fabs(best - sensors.adxl_odr_hz)) {
        best = a;
      }
    }
    if (best != sensors.adxl_odr_hz && notes != nullptr) {
      notes->push_back("adxl_odr auf Geraetestufe gerundet");
    }
    sensors.adxl_odr_hz = best;
    // Buszeit je Messwert: Start, Adresse+W, Registeradresse,
    // Wiederholstart, Adresse+R, 6 Datenbytes - mit den Quittungsbits
    // rund 83 Bitzeiten, bei 100 kHz also 0,83 ms. Bei 800 Hz sind das
    // 66 % Buslast. Die restlichen 25 % der hier erlaubten 75 %
    // tragen den INA226 (3 Register, 10mal je Sekunde: unter 1 %) und
    // den Jitter der Abfrage.
    const float per_sample_bits = 83.0f;
    const float max_hz = 0.75f * static_cast<float>(sensors.i2c_hz) / per_sample_bits;
    while (sensors.adxl_odr_hz > max_hz && sensors.adxl_odr_hz > 100.0f) {
      sensors.adxl_odr_hz /= 2.0f;
      if (notes != nullptr) {
        notes->push_back("adxl_odr gesenkt: I2C-Takt zu niedrig");
      }
    }
  }
  clampNote(sensors.adxl_window, 128u, 4096u, "adxl_window", notes);
  clampNote(sensors.hall_pulses_per_rev, 1.0f, 12.0f, "hall_ppr", notes);
  clampNote(sensors.hall_average, 1u, 32u, "hall_average", notes);
  clampNote(sensors.hall_min_interval_us, 200u, 50000u, "hall_min_interval", notes);
  clampNote(sensors.shunt_mohm, 0.1f, 100.0f, "shunt", notes);
  clampNote(sensors.blade_count, 2, 40, "blade_count", notes);

  // Aliasing wird hier NICHT als Korrektur gemeldet: Dass die
  // Schaufelordnung (9., 825 1/min bei Nenndrehzahl) ueber I2C nicht
  // messbar ist, ist eine bekannte Eigenschaft der Verdrahtung und
  // keine verpfuschte Einstellung. `notes` bedeutet "die Firmware hat
  // etwas geaendert" - eine Meldung bei jedem Speichern waere Laerm.
  // Gemeldet wird es beim Hochlaufen im Ereignisprotokoll
  // (SensorHub::begin) und in /api/info angezeigt. SignalAnalysis
  // liefert fuer eine Ordnung oberhalb von Nyquist 0 statt eines
  // gefalteten Werts.

  // --- Netz ----------------------------------------------------------
  clampNote(net.telemetry_hz, 1u, 5u, "telemetry_hz", notes);  // mehr belastet den Speicher (16.12.2026)
  clampNote(net.csv_hz, 1u, 50u, "csv_hz", notes);
  clampNote(net.csv_rows, 100u, 1500u, "csv_rows", notes);  // 3000 x 56 B = 170 kB ist schon zu viel neben WLAN, Webserver und Anzeige
  if (net.hostname.empty()) net.hostname = project::deviceName();
  if (net.ap_ssid.empty()) net.ap_ssid = project::apSsidDefault();

  // Das Zugangspunkt-Passwort wird hier NICHT repariert.
  //
  // Bis zur Veroeffentlichung stand hier: ist es kuerzer als 8 Zeichen,
  // setze "windkanal24". Das war der gefaehrlichste Satz in dieser
  // Datei. Er machte jedes Geraet mit fehlendem oder zu kurzem Passwort
  // stillschweigend zu einem Geraet mit dem Passwort, das im Quelltext
  // auf GitHub steht - und meldete es als harmlose Anmerkung.
  //
  // Ein zu kurzes Passwort ist kein Wert, den man falten kann. Es ist
  // ein fehlendes Passwort. Also wird es geleert, und der Start setzt
  // den Standardwert (WebServerApp::begin, Credentials.h). WPA2
  // verlangt mindestens 8 Zeichen; mit weniger kommt der Zugangspunkt
  // gar nicht hoch, es geht hier also nicht um Bequemlichkeit.
  //
  // Dass dabei wieder "windkanal24" herauskommt, ist seit der
  // Rueckkehr zu Standardpasswoertern kein stilles Aufweichen mehr,
  // sondern der dokumentierte Ausgangszustand - und die Anmerkung
  // sagt es.
  if (!net.ap_pass.empty() && net.ap_pass.size() < 8) {
    net.ap_pass.clear();
    if (notes != nullptr) {
      notes->push_back(
          "AP-Passwort zu kurz - beim Start gilt wieder der "
          "Standardwert");
    }
  }
  if (net.language != "de" && net.language != "en") {
    if (notes != nullptr && !net.language.empty()) {
      notes->push_back("Sprache unbekannt, auf \"de\" gesetzt");
    }
    net.language = "de";
  }

  // --- Stromversorgung (nur informativ) -----------------------------
  if (!variant.empty() && variant != "builtin" && variant != "external") {
    if (notes != nullptr) {
      notes->push_back("Unbekannte Variante der Stromversorgung - geleert");
    }
    variant.clear();
  }

  // --- Schutzeinrichtungen ------------------------------------------
  // Die Entprellzeiten in Grenzen, und die Richtung erhalten: schnell
  // sperren, langsam freigeben. Waere es umgekehrt eingetragen, wuerde
  // ein flatternder Kontakt zwischen "frei" und "gesperrt" springen.
  clampNote(guards.open_confirm_ms, 20u, 2000u, "guards.open_confirm", notes);
  clampNote(guards.close_confirm_ms, 100u, 10000u, "guards.close_confirm",
            notes);
  if (guards.close_confirm_ms < guards.open_confirm_ms) {
    guards.close_confirm_ms = guards.open_confirm_ms;
    if (notes != nullptr) {
      notes->push_back(
          "guards.close_confirm war kuerzer als open_confirm - "
          "angeglichen, sonst flattert ein wackelnder Kontakt");
    }
  }

  blocked.sanitize();
}

}  // namespace wk

// Tests fuer Konfiguration, Validierung, JSON und Ereignisprotokoll.
#include "Config.h"
#include "EventLog.h"
#include "TelemetryRing.h"
#include "Types.h"
#include "test_support.h"

using namespace wk;

void run_config_tests() {
  std::printf("Konfiguration, Protokoll, CSV\n");

  WK_CASE("Standardwerte sind gueltig") {
    Config c;
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(notes.empty());
    CHECK_NEAR(c.limits.n_nominal_rpm, 5500.0f, 0.1);
    CHECK_NEAR(c.limits.n_max_normal_rpm, 6000.0f, 0.1);
    CHECK_NEAR(c.limits.n_max_test_rpm, 6600.0f, 0.1);
    CHECK_NEAR(c.limits.watchdog_ms, 2000, 0);
    CHECK_NEAR(c.pid.kp, 0.007f, 1e-6);
    CHECK_NEAR(c.pid.ki, 0.026f, 1e-6);
  }

  WK_CASE("Drehzahlgrenzen werden auf die absolute Grenze gekappt") {
    Config c;
    c.limits.n_max_test_rpm = 12000.0f;
    c.limits.n_max_normal_rpm = 11000.0f;
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK_NEAR(c.limits.n_max_test_rpm, Limits::kAbsMaxRpm, 0.1);
    CHECK(c.limits.n_max_normal_rpm <= c.limits.n_max_test_rpm);
    CHECK(!notes.empty());
  }

  WK_CASE("Warnschwelle kann nicht ueber die Abschaltschwelle") {
    Config c;
    c.limits.vib_rms_warn_g = 2.0f;
    c.limits.vib_rms_trip_g = 1.0f;
    c.validate();
    CHECK(c.limits.vib_rms_warn_g <= c.limits.vib_rms_trip_g);
    Config d;
    d.limits.temp_warn_c = 90.0f;
    d.limits.temp_trip_c = 70.0f;
    d.validate();
    CHECK(d.limits.temp_warn_c <= d.limits.temp_trip_c);
  }

  WK_CASE("Totmannzeit kann nicht beliebig lang gesetzt werden") {
    Config c;
    c.limits.watchdog_ms = 60000;
    c.validate();
    CHECK(c.limits.watchdog_ms <= Limits::kAbsMaxWatchdogMs);
  }

  WK_CASE("Stellbereich bleibt unter 95 %") {
    Config c;
    c.limits.throttle_max_pct = 100.0f;
    c.validate();
    CHECK(c.limits.throttle_max_pct <= Limits::kAbsMaxThrottlePct);
  }

  WK_CASE("Durchfahrrampe nie langsamer als Hochfahrrampe") {
    Config c;
    c.ramp.up_rpm_s = 900.0f;
    c.ramp.traverse_rpm_s = 300.0f;
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.ramp.traverse_rpm_s >= c.ramp.up_rpm_s);
    CHECK(!notes.empty());
  }

  WK_CASE("Abtastrate wird auf 3200 Hz korrigiert") {
    Config c;
    c.sensors.adxl_odr_hz = 800.0f;
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK_NEAR(c.sensors.adxl_odr_hz, 3200.0f, 0.1);
    CHECK(!notes.empty());
  }

  WK_CASE("1600 Hz wird als Aliasing-Risiko gemeldet") {
    Config c;
    c.sensors.adxl_odr_hz = 1600.0f;   // zulaessig, aber grenzwertig
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK_NEAR(c.sensors.adxl_odr_hz, 1600.0f, 0.1);
    bool warned = false;
    for (const std::string& n : notes) {
      if (n.find("Abtastrate") != std::string::npos) warned = true;
    }
    CHECK(warned);
  }

  WK_CASE("vertauschte Spannungsgrenzen werden getauscht") {
    Config c;
    c.limits.voltage_min_v = 30.0f;
    c.limits.voltage_max_v = 20.0f;
    c.validate();
    CHECK(c.limits.voltage_min_v < c.limits.voltage_max_v);
  }

  WK_CASE("zu kurzes AP-Passwort wird ersetzt") {
    Config c;
    c.net.ap_pass = "123";
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.net.ap_pass.size() >= 8);
    CHECK(!notes.empty());
  }

  WK_CASE("JSON: Rundlauf erhaelt alle Werte") {
    Config a;
    a.limits.n_max_normal_rpm = 5800.0f;
    a.pid.kp = 0.009f;
    a.ramp.up_rpm_s = 420.0f;
    a.sensors.blade_count = 9;
    a.net.hostname = "pruefstand";
    a.net.sta_ssid = "SchulWLAN";
    a.net.sta_pass = "geheim";
    a.blocked.add(2800.0f, 3400.0f, true, "Resonanz 1");
    a.blocked.add(4600.0f, 4900.0f, false, "manuell");
    a.validate();

    const std::string json = a.toJson(/*include_secrets=*/true);
    Config b;
    std::vector<std::string> notes;
    CHECK(b.fromJson(json, &notes));
    CHECK_NEAR(b.limits.n_max_normal_rpm, 5800.0f, 0.1);
    CHECK_NEAR(b.pid.kp, 0.009f, 1e-6);
    CHECK_NEAR(b.ramp.up_rpm_s, 420.0f, 0.1);
    CHECK_EQ_STR(b.net.hostname, "pruefstand");
    CHECK_EQ_STR(b.net.sta_ssid, "SchulWLAN");
    CHECK_EQ_STR(b.net.sta_pass, "geheim");
    CHECK(b.blocked.size() == 2);
    CHECK_NEAR(b.blocked.at(0).lo_rpm, 2800.0f, 0.1);
    CHECK(b.blocked.at(0).automatic);
    CHECK(!b.blocked.at(1).automatic);
  }

  WK_CASE("JSON ohne Geheimnisse enthaelt keine Passwoerter") {
    Config a;
    a.net.sta_pass = "geheim123";
    a.net.ui_pass_hash = "deadbeef";
    const std::string json = a.toJson(/*include_secrets=*/false);
    CHECK(json.find("geheim123") == std::string::npos);
    CHECK(json.find("deadbeef") == std::string::npos);
    CHECK(json.find("ui_pass_set") != std::string::npos);
  }

  WK_CASE("beschaedigtes JSON wird abgewiesen, Werte bleiben") {
    Config c;
    const float before = c.limits.n_max_normal_rpm;
    std::vector<std::string> notes;
    CHECK(!c.fromJson("{ das ist kein json", &notes));
    CHECK_NEAR(c.limits.n_max_normal_rpm, before, 0.1);
    CHECK(!notes.empty());
  }

  WK_CASE("JSON mit gefaehrlichen Werten wird begrenzt") {
    Config c;
    std::vector<std::string> notes;
    CHECK(c.fromJson(
        "{\"limits\":{\"n_max_test_rpm\":20000,\"current_trip_a\":500,"
        "\"throttle_max_pct\":100,\"watchdog_ms\":999999}}",
        &notes));
    CHECK(c.limits.n_max_test_rpm <= Limits::kAbsMaxRpm);
    CHECK(c.limits.current_trip_a <= Limits::kAbsMaxCurrentA);
    CHECK(c.limits.throttle_max_pct <= Limits::kAbsMaxThrottlePct);
    CHECK(c.limits.watchdog_ms <= Limits::kAbsMaxWatchdogMs);
  }

  WK_CASE("fehlende Felder behalten ihren Wert") {
    Config c;
    c.pid.kp = 0.012f;
    CHECK(c.fromJson("{\"limits\":{\"n_nominal_rpm\":5000}}"));
    CHECK_NEAR(c.pid.kp, 0.012f, 1e-6);
    CHECK_NEAR(c.limits.n_nominal_rpm, 5000.0f, 0.1);
  }

  WK_CASE("Ereignisprotokoll: Ringpuffer und laufende Nummer") {
    EventLog log(5);
    for (int i = 0; i < 8; ++i) {
      log.info("test", "Eintrag " + std::to_string(i), 1000u * i);
    }
    CHECK(log.size() == 5);
    CHECK(log.lastSeq() == 8);
    CHECK_EQ_STR(log.at(0).text, "Eintrag 3");
    CHECK_EQ_STR(log.at(4).text, "Eintrag 7");
  }

  WK_CASE("Ereignisprotokoll: Uhrzeit und Stufen") {
    EventLog log;
    log.setClock([] { return static_cast<int64_t>(1764000000000LL); });
    log.error("fault.test", "Fehler", 1234);
    CHECK(log.at(0).epoch_ms == 1764000000000LL);
    CHECK(log.at(0).level == EventLevel::Error);
    const std::string line = EventLog::toLine(log.at(0));
    CHECK(line.find("error") != std::string::npos);
    CHECK(line.find("fault.test") != std::string::npos);
    CHECK(line.back() == '\n');
  }

  WK_CASE("Ereignisprotokoll: nur Warn/Error gehen in die Datei") {
    EventLog log;
    int sunk = 0;
    log.setSink([&sunk](const Event&) { ++sunk; });
    log.info("i", "info", 0);
    log.warn("w", "warnung", 0);
    log.error("e", "fehler", 0);
    CHECK(sunk == 2);
  }

  WK_CASE("Ereignisprotokoll: JSON nur das Neue") {
    EventLog log;
    for (int i = 0; i < 5; ++i) log.info("x", "t" + std::to_string(i), 0);
    const std::string all = log.toJson(0, 100);
    const std::string tail = log.toJson(3, 100);
    CHECK(all.find("t0") != std::string::npos);
    CHECK(tail.find("t0") == std::string::npos);
    CHECK(tail.find("t4") != std::string::npos);
  }

  WK_CASE("CSV-Ringpuffer: Kopf, Zeilen, Begrenzung") {
    TelemetryRing ring(3);
    for (int i = 0; i < 5; ++i) {
      TelemetryRow r;
      r.uptime_ms = 1000u * static_cast<unsigned>(i);
      r.n_act_rpm = 100.0f * static_cast<float>(i);
      r.state = static_cast<uint8_t>(FanState::Running);
      r.mode = static_cast<uint8_t>(ControlMode::Speed);
      r.fault = static_cast<uint8_t>(FaultCode::None);
      ring.push(r);
    }
    CHECK(ring.size() == 3);
    const std::string csv = ring.toCsv();
    CHECK(csv.find("sep=;") == 0);
    CHECK(csv.find("n_ist_rpm") != std::string::npos);
    CHECK(csv.find("400.0") != std::string::npos);
    CHECK(csv.find("running") != std::string::npos);
    CHECK(csv.find("100.0") == std::string::npos);   // herausgefallen
  }
}

// SPDX-License-Identifier: MIT
// Host tests for config.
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

  WK_CASE("Abtastrate wird auf eine Geraetestufe gerundet") {
    Config c;
    c.sensors.adxl_odr_hz = 777.0f;   // keine Stufe des ADXL345
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK_NEAR(c.sensors.adxl_odr_hz, 800.0f, 0.1);
    CHECK(!notes.empty());
  }

  // Der I2C-Bus und nicht der Sensor setzt die Obergrenze: Ein Messwert
  // braucht rund 83 Bitzeiten, mehr als 75 % Buslast wird nicht
  // zugelassen.
  WK_CASE("Abtastrate wird am I2C-Takt gekappt") {
    Config c;
    c.sensors.i2c_hz = 100000;
    c.sensors.adxl_odr_hz = 3200.0f;   // bei 100 kHz unmoeglich
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK_NEAR(c.sensors.adxl_odr_hz, 800.0f, 0.1);
    bool warned = false;
    for (const std::string& n : notes) {
      if (n.find("I2C-Takt") != std::string::npos) warned = true;
    }
    CHECK(warned);
  }

  WK_CASE("hoeherer I2C-Takt erlaubt eine hoehere Abtastrate") {
    Config c;
    c.sensors.i2c_hz = 400000;
    c.sensors.adxl_odr_hz = 1600.0f;
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK_NEAR(c.sensors.adxl_odr_hz, 1600.0f, 0.1);
  }

  WK_CASE("Standardabtastrate traegt die Ordnungen 1 bis 4") {
    Config c;
    c.validate();
    // Nyquist bei 800 Hz ist 400 Hz; Drehfrequenz bei Nenndrehzahl
    // 91,7 Hz. 4 * 91,7 = 367 Hz < 400 Hz, 5 * 91,7 = 458 Hz > 400 Hz.
    const float f_rot = c.limits.n_nominal_rpm / 60.0f;
    const float nyquist = 0.5f * c.sensors.adxl_odr_hz;
    CHECK(4.0f * f_rot < nyquist);
    CHECK(5.0f * f_rot > nyquist);
    // Die Schaufelordnung ist ueber I2C nicht messbar - bekannt und
    // dokumentiert (src/hal/Adxl345.h).
    CHECK(c.sensors.blade_count * f_rot > nyquist);
  }

  WK_CASE("vertauschte Spannungsgrenzen werden getauscht") {
    Config c;
    c.limits.voltage_min_v = 30.0f;
    c.limits.voltage_max_v = 20.0f;
    c.validate();
    CHECK(c.limits.voltage_min_v < c.limits.voltage_max_v);
  }

  // Die Standardpasswoerter sind zurueck - aber nicht hier.
  //
  // validate() laeuft beim Laden jeder Konfiguration und setzt nie ein
  // Passwort ein: Ein zu kurzes wird geleert, und damit sichtbar
  // fehlend. Welcher Wert dann gilt, entscheidet eine einzige Stelle
  // beim Start (WebServerApp::begin), und die schreibt es ins
  // Ereignisprotokoll.
  //
  // Zwei Stellen, die Passwoerter einsetzen, waeren eine zu viel:
  // Eine davon tut es irgendwann stillschweigend.
  WK_CASE("zu kurzes AP-Passwort wird geleert, nicht ersetzt") {
    Config c;
    c.net.ap_pass = "123";
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.net.ap_pass.empty());
    CHECK(!notes.empty());
  }

  WK_CASE("validate denkt sich nie ein Passwort aus") {
    // Der Gegentest zum vorigen Fall. Faellt jemand in Versuchung,
    // "der Einfachheit halber" die Vorgabe schon hier einzusetzen,
    // faellt es auf - egal welche.
    for (const char* start : {"", "123", "kurz", "windkanal24"}) {
      Config c;
      c.net.ap_pass = start;
      c.validate();
      CHECK(c.net.ap_pass.empty() || c.net.ap_pass == std::string(start));
      CHECK(c.net.ap_pass != "windkanal24" || std::string(start) == "windkanal24");
    }
    Config fresh;
    CHECK(fresh.net.ap_pass.empty());
    CHECK(fresh.net.ota_pass.empty());
  }

  WK_CASE("unbekannte Sprache faellt auf Deutsch zurueck") {
    Config c;
    c.net.language = "kl";
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.net.language == "de");
    CHECK(!notes.empty());

    Config d;
    d.net.language = "en";
    std::vector<std::string> n2;
    d.validate(&n2);
    CHECK(d.net.language == "en");
    CHECK(n2.empty());
  }

  WK_CASE("JSON: Rundlauf erhaelt alle Werte") {
    Config a;
    a.limits.n_max_normal_rpm = 5800.0f;
    a.pid.kp = 0.009f;
    a.ramp.up_rpm_s = 420.0f;
    a.sensors.blade_count = 9;
    a.net.hostname = "pruefstand";
    a.net.sta_ssid = "Messnetz";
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
    CHECK_EQ_STR(b.net.sta_ssid, "Messnetz");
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

  // -------------------------------------------------------------------
  // Anzeige: Helligkeit und Touch-Kalibrierung
  //
  // Die Helligkeitsgrenze schuetzt kein Laufrad, sondern den
  // DC/DC-Wandler. Sie ist trotzdem eine Grenze, und eine Grenze, die
  // sich ueber die Konfigurationsdatei umgehen laesst, ist keine.
  // -------------------------------------------------------------------
  WK_CASE("Helligkeit: Vorgabe ist gedimmt und liegt unter der Grenze") {
    Config c;
    CHECK(c.release.backlight_pct == Limits::kBacklightDefaultPct);
    CHECK(c.release.backlight_pct < Limits::kBacklightMaxPct);
    CHECK(Limits::kBacklightMaxPct < 100.0f);
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.release.backlight_pct == Limits::kBacklightDefaultPct);
  }

  WK_CASE("Helligkeit: validate klemmt auf die Grenze") {
    Config c;
    c.release.backlight_pct = 100.0f;
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.release.backlight_pct == Limits::kBacklightMaxPct);
    CHECK(!notes.empty());
  }

  WK_CASE("Helligkeit: auch am Formular vorbei nicht ueber die Grenze") {
    // Der Weg, der zaehlt: JSON direkt auf das Geraet, ohne
    // Eingabefeld und ohne dessen max-Attribut.
    Config c;
    std::vector<std::string> notes;
    CHECK(c.fromJson("{\"release\":{\"backlight_pct\":100}}", &notes));
    CHECK(c.release.backlight_pct <= Limits::kBacklightMaxPct);
  }

  WK_CASE("Helligkeit: zu dunkel wird ebenfalls geklemmt") {
    Config c;
    c.release.backlight_pct = 0.0f;
    c.validate();
    CHECK(c.release.backlight_pct >= 10.0f);
  }

  WK_CASE("Touch-Kalibrierung: leer ist gueltig") {
    Config c;
    CHECK(c.release.touch_cal.empty());
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.release.touch_cal.empty());
  }

  WK_CASE("Touch-Kalibrierung: acht Werte bleiben stehen") {
    Config c;
    c.release.touch_cal = {300, 400, 310, 3800, 3900, 410, 3890, 3810};
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.release.touch_cal.size() == 8);
    CHECK(c.release.touch_cal[0] == 300);
    CHECK(c.release.touch_cal[7] == 3810);
  }

  WK_CASE("Touch-Kalibrierung: halbe Kalibrierung wird verworfen") {
    // Vier von acht Werten ergeben eine Abbildung, die irgendwohin
    // zeigt - und zwar moeglicherweise so, dass "Ablehnen" dort liegt,
    // wo man "Bestaetigen" drueckt.
    Config c;
    c.release.touch_cal = {300, 400, 310, 3800};
    std::vector<std::string> notes;
    c.validate(&notes);
    CHECK(c.release.touch_cal.empty());
    CHECK(!notes.empty());
  }

  WK_CASE("Touch-Kalibrierung: ueberlebt JSON hin und zurueck") {
    Config a;
    a.release.touch_cal = {301, 402, 303, 3804, 3905, 406, 3807, 3808};
    a.release.backlight_pct = 55.0f;
    const std::string json = a.toJson(false);
    Config b;
    CHECK(b.fromJson(json));
    CHECK(b.release.touch_cal.size() == 8);
    CHECK(b.release.touch_cal[3] == 3804);
    CHECK(b.release.backlight_pct == 55.0f);
  }

  WK_CASE("Die Helligkeitsgrenze laesst sich nicht zurueckschreiben") {
    // backlight_max_pct wird gesendet, damit die Oberflaeche den
    // Schieber begrenzen kann - gelesen wird sie nicht. Sonst stuende
    // die Grenze in der Datei, die sie begrenzen soll.
    Config c;
    std::vector<std::string> notes;
    CHECK(c.fromJson(
        "{\"release\":{\"backlight_max_pct\":100,\"backlight_pct\":100}}",
        &notes));
    CHECK(c.release.backlight_pct <= Limits::kBacklightMaxPct);
    const std::string json = c.toJson(false);
    CHECK(json.find("backlight_max_pct") != std::string::npos);
  }
}

// SPDX-License-Identifier: MIT
// Host tests for safety.
// Tests fuer die Sicherheitsueberwachung: jede Abschaltbedingung einzeln.
#include "SafetySupervisor.h"
#include "test_support.h"

using namespace wk;

namespace {

SensorSnapshot healthy(float n_rpm = 5500.0f) {
  SensorSnapshot s;
  s.n_rpm = n_rpm;
  s.n_valid = true;
  s.voltage_v = 24.0f;
  s.current_a = 6.0f;
  s.power_w = 144.0f;
  s.power_valid = true;
  s.vib_rms_g = 0.10f;
  s.vib_valid = true;
  s.temp_c = 35.0f;
  s.temp_valid = true;
  return s;
}

}  // namespace

void run_safety_tests() {
  std::printf("Sicherheitsueberwachung\n");

  Limits L;

  WK_CASE("gesunder Zustand meldet keinen Fehler") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    const Fault f = s.evaluate(healthy(), 100, true, true, 6000.0f);
    CHECK(!f.active());
    CHECK(s.warnings() == kWarnNone);
  }

  WK_CASE("Lebenszeichen juenger als der Pruefzeitpunkt loest nicht aus") {
    // Die Web-Task stempelt das Lebenszeichen mit millis(), nachdem die
    // Regelung ihren Zeitstempel schon genommen hat.
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(1000);
    s.heartbeat(1005);
    CHECK(s.heartbeatAgeMs(1000) == 0u);
    const Fault f = s.evaluate(healthy(), 1000, true, true, 6000.0f);
    CHECK(f.code != FaultCode::Watchdog);
    // echtes Ausbleiben loest weiterhin aus
    const Fault g = s.evaluate(healthy(), 1005 + L.watchdog_ms + 10, true, true, 6000.0f);
    CHECK(g.code == FaultCode::Watchdog);
  }

  WK_CASE("Ueberdrehzahl hat die hoechste Prioritaet") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy(6400.0f);
    x.temp_c = 99.0f;      // auch das waere ein Fehler
    x.current_a = 19.0f;   // und das auch
    const Fault f = s.evaluate(x, 100, true, true, 6000.0f);
    CHECK(f.code == FaultCode::OverSpeed);
    CHECK(f.severity == FaultSeverity::Hard);
  }

  WK_CASE("Ueberdrehzahl bei Grenze + 5 %") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    // Normalbetrieb: Grenze 6000 -> Abschaltung ab 6300
    CHECK(!s.evaluate(healthy(6290.0f), 100, true, true, 6000.0f).active());
    const Fault f = s.evaluate(healthy(6310.0f), 120, true, true, 6000.0f);
    CHECK(f.code == FaultCode::OverSpeed);
    CHECK(f.severity == FaultSeverity::Hard);
    CHECK_NEAR(f.limit, 6300.0f, 0.1);
  }

  WK_CASE("Ueberdrehzahl im Pruefmodus erst bei 6930") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    CHECK(!s.evaluate(healthy(6600.0f), 100, true, true, 6600.0f).active());
    const Fault f = s.evaluate(healthy(6950.0f), 120, true, true, 6600.0f);
    CHECK(f.code == FaultCode::OverSpeed);
  }

  WK_CASE("Vibrationsgrenzwert") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.vib_rms_g = 1.05f;
    const Fault f = s.evaluate(x, 100, true, true, 6000.0f);
    CHECK(f.code == FaultCode::VibrationTrip);
    CHECK(f.severity == FaultSeverity::Hard);
  }

  WK_CASE("Vibrationswarnung ohne Abschaltung") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.vib_rms_g = 0.6f;
    const Fault f = s.evaluate(x, 100, true, true, 6000.0f);
    CHECK(!f.active());
    CHECK((s.warnings() & kWarnVibration) != 0);
  }

  WK_CASE("ploetzlicher Vibrationsanstieg") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    // 1,2 s ruhig (Fenster 1 s), dann Sprung um 0,4 g
    uint32_t t = 0;
    for (int i = 0; i < 60; ++i) {
      t += 20;
      SensorSnapshot x = healthy();
      x.vib_rms_g = 0.10f;
      s.heartbeat(t);
      CHECK(!s.evaluate(x, t, true, true, 6000.0f).active());
    }
    t += 20;
    SensorSnapshot x = healthy();
    x.vib_rms_g = 0.55f;    // +0,45 g > 0,30 g, aber unter 1,0 g
    s.heartbeat(t);
    const Fault f = s.evaluate(x, t, true, true, 6000.0f);
    CHECK(f.code == FaultCode::VibrationJump);
    CHECK(f.severity == FaultSeverity::Hard);
  }

  WK_CASE("langsamer Anstieg loest keinen Sprungfehler aus") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    uint32_t t = 0;
    bool tripped = false;
    // in 10 s von 0,10 auf 0,60 g -> 0,05 g/s, Fenster 1 s
    for (int i = 0; i < 500; ++i) {
      t += 20;
      SensorSnapshot x = healthy();
      x.vib_rms_g = 0.10f + 0.001f * static_cast<float>(i);
      s.heartbeat(t);
      if (s.evaluate(x, t, true, true, 6000.0f).code ==
          FaultCode::VibrationJump) {
        tripped = true;
      }
    }
    CHECK(!tripped);
  }

  WK_CASE("Anlauf meldet keinen Sprung (Fenster noch nicht gefuellt)") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    // erster Messwert direkt hoch
    SensorSnapshot x = healthy();
    x.vib_rms_g = 0.8f;
    const Fault f = s.evaluate(x, 20, true, true, 6000.0f);
    CHECK(f.code != FaultCode::VibrationJump);
  }

  WK_CASE("Ueberstrom") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.current_a = 15.5f;
    const Fault f = s.evaluate(x, 100, true, true, 6000.0f);
    CHECK(f.code == FaultCode::OverCurrent);
    CHECK(f.severity == FaultSeverity::Hard);
  }

  WK_CASE("fehlendes Drehzahlsignal erst nach 500 ms") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    uint32_t t = 0;
    bool seen = false;
    for (int i = 0; i < 20; ++i) {   // 400 ms
      t += 20;
      SensorSnapshot x = healthy();
      x.n_valid = false;
      s.heartbeat(t);
      if (s.evaluate(x, t, true, true, 6000.0f).code == FaultCode::HallLost) {
        seen = true;
      }
    }
    CHECK(!seen);
    for (int i = 0; i < 10; ++i) {   // bis 600 ms
      t += 20;
      SensorSnapshot x = healthy();
      x.n_valid = false;
      s.heartbeat(t);
      if (s.evaluate(x, t, true, true, 6000.0f).code == FaultCode::HallLost) {
        seen = true;
      }
    }
    CHECK(seen);
  }

  WK_CASE("fehlendes Drehzahlsignal im Stillstand ist kein Fehler") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    uint32_t t = 0;
    for (int i = 0; i < 200; ++i) {  // 4 s
      t += 20;
      SensorSnapshot x = healthy();
      x.n_valid = false;
      s.heartbeat(t);
      // motor_energized = false
      CHECK(!s.evaluate(x, t, false, false, 6000.0f).active());
    }
  }

  WK_CASE("Uebertemperatur ist ein leichter Fehler (Rampe)") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.temp_c = 72.0f;
    const Fault f = s.evaluate(x, 100, true, true, 6000.0f);
    CHECK(f.code == FaultCode::OverTemp);
    CHECK(f.severity == FaultSeverity::Soft);
  }

  WK_CASE("Temperaturwarnung ab 60 Grad") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.temp_c = 62.0f;
    CHECK(!s.evaluate(x, 100, true, true, 6000.0f).active());
    CHECK((s.warnings() & kWarnTemp) != 0);
  }

  WK_CASE("Unter- und Ueberspannung") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.voltage_v = 18.0f;
    CHECK(s.evaluate(x, 100, true, true, 6000.0f).code == FaultCode::UnderVoltage);
    s.reset(0);
    s.heartbeat(0);
    x.voltage_v = 28.0f;
    CHECK(s.evaluate(x, 100, true, true, 6000.0f).code == FaultCode::OverVoltage);
  }

  WK_CASE("Spannungsfehler nur bei laufendem Motor") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    SensorSnapshot x = healthy();
    x.voltage_v = 0.0f;   // 24 V noch nicht eingeschaltet
    CHECK(!s.evaluate(x, 100, false, false, 6000.0f).active());
  }

  WK_CASE("Totmann nach 2 s ohne Lebenszeichen") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    CHECK(!s.heartbeatLost(1900));
    CHECK(!s.evaluate(healthy(), 1900, true, true, 6000.0f).active());
    CHECK(s.heartbeatLost(2100));
    const Fault f = s.evaluate(healthy(), 2100, true, true, 6000.0f);
    CHECK(f.code == FaultCode::Watchdog);
    CHECK(f.severity == FaultSeverity::Soft);
  }

  WK_CASE("Totmann greift nicht, wenn kein Lauf aktiv ist") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    s.heartbeat(0);
    CHECK(!s.evaluate(healthy(), 10000, false, false, 6000.0f).active());
  }

  WK_CASE("Lebenszeichen verlaengert die Frist") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    for (uint32_t t = 0; t < 20000; t += 500) {
      s.heartbeat(t);
      CHECK(!s.evaluate(healthy(), t + 100, true, true, 6000.0f).active());
    }
  }

  WK_CASE("Sensorausfall meldet erst nach 2 s") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    uint32_t t = 0;
    bool seen = false;
    for (int i = 0; i < 80; ++i) {   // 1,6 s
      t += 20;
      SensorSnapshot x = healthy();
      x.power_valid = false;
      s.heartbeat(t);
      if (s.evaluate(x, t, true, true, 6000.0f).code == FaultCode::SensorFail) {
        seen = true;
      }
    }
    CHECK(!seen);
    for (int i = 0; i < 40; ++i) {
      t += 20;
      SensorSnapshot x = healthy();
      x.power_valid = false;
      s.heartbeat(t);
      if (s.evaluate(x, t, true, true, 6000.0f).code == FaultCode::SensorFail) {
        seen = true;
      }
    }
    CHECK(seen);
  }

  WK_CASE("fehlende Sensoren im Stillstand nur als Warnung") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    SensorSnapshot x = healthy();
    x.power_valid = false;
    x.vib_valid = false;
    x.temp_valid = false;
    for (uint32_t t = 20; t < 10000; t += 20) {
      s.heartbeat(t);
      CHECK(!s.evaluate(x, t, false, false, 6000.0f).active());
    }
    CHECK((s.warnings() & kWarnNoPowerSensor) != 0);
    CHECK((s.warnings() & kWarnNoVibSensor) != 0);
    CHECK((s.warnings() & kWarnNoTempSensor) != 0);
  }

  WK_CASE("Grundlinie der Vibration") {
    SafetySupervisor s;
    s.configure(L, Features::all());
    s.reset(0);
    uint32_t t = 0;
    for (int i = 0; i < 20; ++i) {
      t += 20;
      SensorSnapshot x = healthy();
      x.vib_rms_g = 0.2f + 0.01f * static_cast<float>(i);
      s.heartbeat(t);
      s.evaluate(x, t, true, true, 6000.0f);
    }
    CHECK_NEAR(s.vibrationBaseline(), 0.2f, 1e-5);
  }
}

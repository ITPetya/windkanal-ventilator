// =====================================================================
// Windkanal-Axialventilator - Steuerung
// ESP32-S3, Arduino-Framework auf ESP-IDF 4.4
//
// Aufbau:
//   Core 1, Prioritaet 6  Vibrationstask (ADXL345-FIFO, 3200 Hz)
//   Core 1, Prioritaet 5  Regeltask, 50 Hz, esp_timer-getaktet
//   Core 0, Prioritaet 1  Arduino loop(): Netzwerk, Weboberflaeche,
//                         serielle Diagnosekonsole
//
// Die Regelung haengt bewusst NICHT an loop(). Ein langsamer
// HTTP-Aufruf, ein WLAN-Wiederverbinden oder ein Flashzugriff kann den
// Regeltakt damit nicht verzoegern.
// =====================================================================
#include <Arduino.h>

#include "App.h"
#include "net/WebServerApp.h"
#include "net/WifiManager.h"

using namespace wk;

namespace {

App g_app;
WifiManager g_wifi;
WebServerApp g_web;

uint32_t g_last_print_ms = 0;
bool g_print_status = false;

void printHelp() {
  Serial.println(F(
      "\n--- Diagnosekonsole ---------------------------------------\n"
      "  s        Status einmal ausgeben\n"
      "  m        laufende Statusausgabe an/aus (1 Hz)\n"
      "  f        Freigabe erteilen\n"
      "  d        Freigabe zurueckziehen\n"
      "  g        Start\n"
      "  h        Stopp (Rampe)\n"
      "  x        NOT-HALT (sofort Leerlauf)\n"
      "  q        Stoerung quittieren\n"
      "  +/-      Solldrehzahl um 100 1/min aendern\n"
      "  i        Netzwerk- und Sensordiagnose\n"
      "  e        letzte Ereignisse\n"
      "  c        Konfiguration als JSON\n"
      "  ?        diese Hilfe\n"
      "-----------------------------------------------------------\n"
      "Die Konsole ist nur fuer die Inbetriebnahme. Im Betrieb wird\n"
      "ueber die Weboberflaeche bedient; der Totmann gilt dort.\n"));
}

void printStatus() {
  const ControllerStatus& st = g_app.controller().status();
  const SensorSnapshot& s = g_app.sensors().snapshot();
  Serial.printf(
      "[%6lus] %-8s %-8s n_soll %5.0f  n_fuehr %5.0f  n_ist %5.0f  "
      "Gas %5.1f%%  %5.2fV %5.2fA %6.1fW  vib %5.3fg (O1 %5.3f O9 %5.3f)  "
      "%4.1fC  %s%s\n",
      static_cast<unsigned long>(millis() / 1000), toString(st.state),
      toString(st.mode), static_cast<double>(st.n_target_rpm),
      static_cast<double>(st.n_cmd_rpm),
      static_cast<double>(s.n_valid ? s.n_rpm : 0.0f),
      static_cast<double>(st.throttle_pct), static_cast<double>(s.voltage_v),
      static_cast<double>(s.current_a), static_cast<double>(s.power_w),
      static_cast<double>(s.vib_rms_g), static_cast<double>(s.vib_order1_g),
      static_cast<double>(s.vib_order9_g), static_cast<double>(s.temp_c),
      st.fault.active() ? faultText(st.fault.code) : "-",
      g_app.sensors().simulating() ? "  [SIMULATION]" : "");
}

void printDiagnostics() {
  const SensorDiagnostics& d = g_app.sensors().diagnostics();
  const RuntimeStats& r = g_app.stats();
  Serial.printf(
      "\nSensoren:  INA226 %s (CAL %u)   ADXL345 %s (%.0f Hz, Ordnung %d "
      "aliasfrei bis %.0f 1/min)   DS18B20 %s %s\n",
      d.ina_present ? "ja" : "NEIN", d.ina_calibration,
      d.adxl_present ? "ja" : "NEIN", static_cast<double>(d.adxl_odr_hz),
      g_app.config().sensors.blade_count,
      static_cast<double>(d.adxl_max_aliasfree_rpm),
      d.ds18b20_present ? "ja" : "NEIN", d.ds18b20_rom);
  Serial.printf(
      "Drehzahl:  %lu Impulse, %lu verworfen, letzter vor %lu ms\n",
      static_cast<unsigned long>(d.hall_pulses),
      static_cast<unsigned long>(d.hall_glitches),
      static_cast<unsigned long>(d.hall_age_ms));
  Serial.printf("Vibration: %lu Fenster, %lu FIFO-Ueberlaeufe\n",
                static_cast<unsigned long>(d.vib_windows),
                static_cast<unsigned long>(d.vib_overruns));
  Serial.printf(
      "Laufzeit:  %lu Takte, %lu Ueberschreitungen, max %lu us, Heap %lu "
      "(min %lu)\n",
      static_cast<unsigned long>(r.control_ticks),
      static_cast<unsigned long>(r.control_overruns),
      static_cast<unsigned long>(r.max_tick_us),
      static_cast<unsigned long>(r.free_heap),
      static_cast<unsigned long>(r.min_free_heap));
  Serial.printf("Netz:      %s\n", g_wifi.describe().c_str());
  Serial.printf("Flash:     %lu von %lu kB belegt\n",
                static_cast<unsigned long>(g_app.storage().usedBytes() / 1024),
                static_cast<unsigned long>(g_app.storage().totalBytes() / 1024));
  Serial.println();
}

void printEvents() {
  Serial.println(F("\n--- letzte Ereignisse ---"));
  const auto& all = g_app.log().all();
  std::size_t skip = (all.size() > 25) ? all.size() - 25 : 0;
  for (const Event& e : all) {
    if (skip-- > 0) continue;
    Serial.print(EventLog::toLine(e).c_str());
  }
  Serial.println();
}

void handleConsole() {
  if (!Serial.available()) return;
  const int ch = Serial.read();
  const uint32_t t = millis();
  CommandResult res = CommandResult::accept();

  switch (ch) {
    case 's': printStatus(); return;
    case 'm':
      g_print_status = !g_print_status;
      Serial.printf("Statusausgabe %s\n", g_print_status ? "an" : "aus");
      return;
    case 'i': printDiagnostics(); return;
    case 'e': printEvents(); return;
    case 'c':
      Serial.println(g_app.config().toJson(false).c_str());
      return;
    case '?': printHelp(); return;
    case '\r':
    case '\n':
      return;
    default: break;
  }

  if (!g_app.lock(100)) {
    Serial.println(F("Steuerung belegt - noch einmal versuchen"));
    return;
  }
  switch (ch) {
    case 'f': res = g_app.controller().enable(t); break;
    case 'd': res = g_app.controller().disable(t); break;
    case 'g': res = g_app.controller().start(t); break;
    case 'h': res = g_app.controller().stop(t); break;
    case 'x': res = g_app.controller().emergencyStop(t); break;
    case 'q': res = g_app.controller().clearFault(t); break;
    case '+':
    case '-': {
      const float step = (ch == '+') ? 100.0f : -100.0f;
      const float now_rpm = g_app.controller().status().n_request_rpm;
      res = g_app.controller().setSpeedSetpoint(now_rpm + step, t);
      if (res.ok) {
        Serial.printf("Sollwert %.0f 1/min\n", static_cast<double>(now_rpm + step));
      }
      break;
    }
    default:
      Serial.println(F("unbekannt - '?' fuer Hilfe"));
      g_app.unlock();
      return;
  }
  // Die Konsole gilt als Lebenszeichen, solange jemand daran sitzt.
  g_app.controller().heartbeat(t);
  g_app.unlock();

  if (!res.ok) {
    Serial.printf("abgelehnt: %s\n", res.reason.c_str());
  } else {
    printStatus();
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println(F("\n\n=== Windkanal-Ventilatorsteuerung ==="));
  Serial.printf("Firmware %s %s, Chip %s, %lu kB Flash\n", __DATE__, __TIME__,
                ESP.getChipModel(),
                static_cast<unsigned long>(ESP.getFlashChipSize() / 1024));

  app = &g_app;
  g_app.begin();          // ESC-Leerlauf, Dateisystem, Konfiguration, Sensoren
  g_app.startControlTask();

  g_wifi.begin(g_app.config(), g_app.log());
  g_web.begin(g_app, g_wifi);

  Serial.println(g_wifi.describe().c_str());
  printHelp();
  printStatus();
}

void loop() {
  handleConsole();
  g_wifi.loop();
  g_web.loop();
  g_app.persistResonanceIfNew();

  if (g_print_status && millis() - g_last_print_ms >= 1000) {
    g_last_print_ms = millis();
    printStatus();
  }
  delay(5);
}

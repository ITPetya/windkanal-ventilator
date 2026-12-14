// SPDX-License-Identifier: MIT
// Entry point: brings up storage, control task, panel, network.
// =====================================================================
// Windkanal-Axialventilator - Steuerung
// ESP32-DevKitC V4 (WROOM-32), Arduino-Framework auf ESP-IDF 4.4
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
#include "Console.h"
#include "Credentials.h"
#include "ProjectInfo.h"
#include "hal/Pins.h"
#include "net/WebServerApp.h"
#include "net/WifiManager.h"

using namespace wk;

namespace {

App g_app;
WifiManager g_wifi;
WebServerApp g_web;

uint32_t g_last_print_ms = 0;
bool g_print_status = false;

void resetUiPassword();     // weiter unten, braucht g_web
void calibrateTouch();      // weiter unten, braucht g_app
void displaySelfTest();     // weiter unten, braucht g_app

// --- Konsole gegen Rauschen und fremde Schreiber ---------------------
//
// Die Regeln stehen in lib/core/Console.h - welche Zeichen Kommandos
// sind und ab wann ein Schwall kein Tippen mehr ist. Dort, weil sie
// sich dort auf dem Rechner pruefen lassen: test_console.cpp wirft die
// Sondierungsfolgen des ModemManager dagegen. Die Begruendung steht
// ebenfalls dort.
using wk::console::isCommand;
using wk::console::kBurstMax;

uint32_t g_noise_dropped = 0;     ///< verworfene Zeichen, fuer `i`
uint32_t g_noise_last_ms = 0;     ///< letzte Meldung darueber
uint32_t g_unknown_last_ms = 0;   ///< letzter "unbekannt"-Hinweis
bool g_selftest_running = false;  ///< lief der Selbsttest im letzten Durchlauf?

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
      "  +/-      Gas um 1 % bzw. Solldrehzahl um 100 1/min aendern\n"
      "           (je nach Betriebsart; Stufe 1 kennt nur Gas)\n"
      "  y        Simulationsbetrieb an/aus (nur im Stillstand)\n"
      "  i        Netzwerk- und Sensordiagnose\n"
      "  e        letzte Ereignisse\n"
      "  c        Konfiguration als JSON\n"
      "  p        Anmeldepasswort neu wuerfeln (zweimal druecken)\n"
      "  t        Anzeige pruefen: Selbsttest (nur bei gesperrtem Motor)\n"
      "  k        Touch kalibrieren (nur bei gesperrtem Motor)\n"
      "  ?        diese Hilfe\n"
      "-----------------------------------------------------------\n"
      "Die Konsole ist nur fuer die Inbetriebnahme. Im Betrieb wird\n"
      "ueber die Weboberflaeche bedient; der Totmann gilt dort.\n"));
}

void printStatus() {
  const ControllerStatus& st = g_app.controller().status();
  const SensorSnapshot& s = g_app.sensors().snapshot();
  const Features& f = g_app.config().features;
  Serial.printf("[%6lus] %-8s %-8s ", static_cast<unsigned long>(millis() / 1000),
                toString(st.state), toString(st.mode));
  if (f.speed) {
    Serial.printf("n_soll %5.0f  n_fuehr %5.0f  n_ist %5.0f  ",
                  static_cast<double>(st.n_target_rpm),
                  static_cast<double>(st.n_cmd_rpm),
                  static_cast<double>(s.n_valid ? s.n_rpm : 0.0f));
  }
  // Gas und Gasgrenze stehen in jeder Ausbaustufe: In Stufe 1 sind sie
  // die einzige Groesse, die den Betriebspunkt beschreibt.
  Serial.printf("Gas %5.1f/%4.1f%%  ", static_cast<double>(st.throttle_pct),
                static_cast<double>(st.throttle_limit_pct));
  if (f.power) {
    Serial.printf("%5.2fV %5.2fA %6.1fW  ", static_cast<double>(s.voltage_v),
                  static_cast<double>(s.current_a),
                  static_cast<double>(s.power_w));
  }
  if (f.vibration) {
    Serial.printf("vib %5.3fg (O1 %5.3f", static_cast<double>(s.vib_rms_g),
                  static_cast<double>(s.vib_order1_g));
    // Die Schaufelordnung nur zeigen, wenn sie wirklich gemessen wurde -
    // sonst stuende dort eine 0, die wie eine Messung aussieht.
    if (s.vib_blade_valid) {
      Serial.printf(" O%d %5.3f", g_app.config().sensors.blade_count,
                    static_cast<double>(s.vib_order9_g));
    } else {
      Serial.print(F(" O9 ---"));
    }
    Serial.print(F(")  "));
  }
  if (f.temperature) Serial.printf("%4.1fC  ", static_cast<double>(s.temp_c));
  Serial.printf("%s%s\n", st.fault.active() ? faultText(st.fault.code) : "-",
                g_app.sensors().simulating() ? "  [SIMULATION]" : "");
}

/// Status ausgeben, aber hoechstens einmal je Sekunde.
///
/// Fuer die Zeile NACH einem Kommando. Ein ausdrueckliches 's' geht
/// weiterhin sofort durch - wer danach fragt, soll eine Antwort
/// bekommen; was gedrosselt wird, ist die ungefragte Zeile.
void printStatusThrottled() {
  const uint32_t t = millis();
  if (t - g_last_print_ms < 1000) return;
  g_last_print_ms = t;
  printStatus();
}

void printDiagnostics() {
  const SensorDiagnostics& d = g_app.sensors().diagnostics();
  const RuntimeStats& r = g_app.stats();
  // "nicht bestueckt" heisst: der Treiber ist gar nicht einkompiliert.
  // Das ist keine Stoerung, sondern die Ausbaustufe.
  auto state = [](bool built, bool present) {
    return built ? (present ? "ja" : "NEIN") : "nicht bestueckt";
  };
  Serial.printf("\nAusbaustufe %d (%s)%s\n", d.build_stage,
                Features::buildEnv(),
                d.simulating ? "  [SIMULATION: alle Messgroessen aus dem Modell]"
                             : "");
  const BootInfo& b = g_app.boot();
  Serial.printf("Start:     %s (%s), %lu Neustarts seit dem Einschalten, "
                "Boot-Kennung %08lX\n",
                b.text(), b.code(),
                static_cast<unsigned long>(b.restarts_since_power_on),
                static_cast<unsigned long>(b.boot_id));
  Serial.printf("Sensoren:  Hall %s   INA226 %s (CAL %u)   DS18B20 %s %s\n",
                state(d.hall_built, d.hall_pulses > 0 || d.hall_age_ms < 2000),
                state(d.ina_built, d.ina_present), d.ina_calibration,
                state(d.ds18b20_built, d.ds18b20_present), d.ds18b20_rom);
  Serial.printf(
      "ADXL345:   %s (I2C 0x%02X, %.0f Hz, %u kHz Bus); Ordnung %d aliasfrei "
      "bis %.0f 1/min -> %s\n",
      state(d.adxl_built, d.adxl_present), d.adxl_address,
      static_cast<double>(d.adxl_odr_hz), d.i2c_hz / 1000,
      g_app.config().sensors.blade_count,
      static_cast<double>(d.adxl_max_aliasfree_rpm),
      d.blade_order_measurable ? "messbar" : "NICHT messbar, wird nicht gewertet");
  Serial.printf("Gasgrenze: %.1f %% normal, %.1f %% im Pruefmodus "
                "(KV %.0f, %.1f V, Nenndrehzahl %.0f 1/min)\n",
                static_cast<double>(g_app.config().throttleLimitPct(false)),
                static_cast<double>(g_app.config().throttleLimitPct(true)),
                static_cast<double>(g_app.config().pid.motor_kv),
                static_cast<double>(g_app.config().pid.supply_v),
                static_cast<double>(g_app.config().limits.n_nominal_rpm));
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
  // Anzeige: Was der Selbsttest zuletzt gesehen hat. Ohne ihn steht
  // hier, dass er noch nicht gelaufen ist - und nicht etwa eine Null,
  // die wie ein Messwert aussaehe.
#if WK_WITH_DISPLAY
  {
    const SelfTestResult st = g_app.displaySelfTestResult();
    if (g_app.displaySelfTestPending()) {
      Serial.println(F("Anzeige:   Selbsttest laeuft"));
    } else if (!st.valid) {
      Serial.println(F(
          "Anzeige:   Selbsttest noch nicht gelaufen - Taste 't'"));
    } else {
      Serial.printf(
          "Anzeige:   %s (%s), 0xD3 %06lX, 0x04 %06lX, Streifenpuffer %s, "
          "Kalibrierung %s\n",
          toString(st.kind), st.kind_read ? "Kennung gelesen" : "ANNAHME",
          static_cast<unsigned long>(st.id_d3),
          static_cast<unsigned long>(st.id_04),
          st.sprite ? "ja" : "nein", st.calibrated ? "ja" : "nein");
      if (st.touch_samples == 0) {
        Serial.printf(
            "           Selbsttest vor %lu s: KEIN Touch-Rohwert in 10 s - "
            "Ader 12/13/14 oder Pull-up an T_IRQ\n",
            static_cast<unsigned long>((millis() - st.finished_ms) / 1000u));
      } else {
        Serial.printf(
            "           Selbsttest vor %lu s: %u Touch-Rohwerte, x %u..%u, "
            "y %u..%u\n",
            static_cast<unsigned long>((millis() - st.finished_ms) / 1000u),
            st.touch_samples, st.x_min, st.x_max, st.y_min, st.y_max);
      }
    }
  }
#else
  Serial.println(F("Anzeige:   nicht bestueckt (Ausbaustufe ohne Anzeige)"));
#endif
  if (g_noise_dropped > 0) {
    Serial.printf(
        "Konsole:   %lu Zeichen als Schwall verworfen (fremder Schreiber "
        "auf der seriellen Schnittstelle?)\n",
        static_cast<unsigned long>(g_noise_dropped));
  }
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
  const int pending = Serial.available();
  if (pending <= 0) return;
  const uint32_t t = millis();

  // (1) Schwall? Dann ist es kein Tippen. Puffer leeren, nichts
  // ausfuehren - Begruendung oben bei kBurstMax.
  if (pending > kBurstMax) {
    uint32_t n = 0;
    while (Serial.available() > 0) {
      Serial.read();
      ++n;
    }
    g_noise_dropped += n;
    // Die Meldung selbst darf nicht zur Flut werden: hoechstens eine
    // alle fuenf Sekunden.
    if (g_noise_last_ms == 0 || t - g_noise_last_ms >= 5000) {
      g_noise_last_ms = t;
      Serial.printf(
          "[Konsole] %lu Zeichen auf einmal - verworfen, nichts "
          "ausgefuehrt (bisher %lu). Fremder Schreiber auf der "
          "Schnittstelle?\n",
          static_cast<unsigned long>(n),
          static_cast<unsigned long>(g_noise_dropped));
    }
    return;
  }

  const int ch = Serial.read();

  // (2) Kein Kommando? Dann faellt es durch - ohne Statuszeile, ohne
  // Sperre, ohne Lebenszeichen. Zeilenenden und Steuerzeichen bleiben
  // voellig stumm; ein sichtbares Zeichen bekommt hoechstens einmal je
  // Sekunde einen Hinweis, damit ein Tippfehler nicht unsichtbar ist.
  if (!isCommand(ch)) {
    const bool sichtbar = (ch >= 0x21 && ch <= 0x7E);
    if (sichtbar && (g_unknown_last_ms == 0 ||
                     t - g_unknown_last_ms >= 1000)) {
      g_unknown_last_ms = t;
      Serial.println(F("unbekannt - '?' fuer Hilfe"));
    }
    return;
  }

  CommandResult res = CommandResult::accept();

  switch (ch) {
    case 's':
      g_last_print_ms = t;
      printStatus();
      return;
    case 'm':
      g_print_status = !g_print_status;
      Serial.printf("Statusausgabe %s\n", g_print_status ? "an" : "aus");
      return;
    case 'i': printDiagnostics(); return;
    case 'e': printEvents(); return;
    case 'c':
      Serial.println(g_app.config().toJson(false).c_str());
      return;
    case 'p': resetUiPassword(); return;
    case 't': displaySelfTest(); return;
    case 'k': calibrateTouch(); return;
    case '?': printHelp(); return;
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
      // Was verstellt wird, haengt an der Betriebsart: In Stufe 1 gibt
      // es keinen Drehzahlsollwert, dort geht es um Gas - und zwar in
      // 1-%-Schritten, wie es die Inbetriebnahme ohne Laufrad verlangt.
      const ControllerStatus& st = g_app.controller().status();
      if (st.mode == ControlMode::Throttle) {
        const float step = (ch == '+') ? 1.0f : -1.0f;
        const float want = st.throttle_request_pct + step;
        res = g_app.controller().setThrottleSetpoint(want, t);
        if (res.ok) Serial.printf("Gas %.1f %%\n", static_cast<double>(want));
      } else {
        const float step = (ch == '+') ? 100.0f : -100.0f;
        const float want = st.n_request_rpm + step;
        res = g_app.controller().setSpeedSetpoint(want, t);
        if (res.ok) {
          Serial.printf("Sollwert %.0f 1/min\n", static_cast<double>(want));
        }
      }
      break;
    }

    case 'y': {
      // Simulation nur im Stillstand - dieselbe Regel wie in der
      // Oberflaeche.
      const FanState state = g_app.controller().status().state;
      if (state == FanState::Running || state == FanState::Stopping) {
        res = CommandResult::reject("nur im Stillstand umschaltbar");
      } else {
        const bool on = !g_app.sensors().simulating();
        g_app.setSimulate(on);
        Serial.printf("Simulation %s\n", on ? "EIN" : "aus");
        res = CommandResult::accept();
      }
      break;
    }
    default:
      // Kann nicht mehr vorkommen: isCommand() hat oben aussortiert,
      // und der erste switch hat alles abgefangen, was nicht in diesen
      // gehoert. Die Sperre trotzdem zurueckgeben.
      g_app.unlock();
      return;
  }
  // Die Konsole gilt als Lebenszeichen, solange jemand daran sitzt.
  g_app.controller().heartbeat(t);
  g_app.unlock();

  if (!res.ok) {
    Serial.printf("abgelehnt: %s\n", res.reason.c_str());
  } else {
    printStatusThrottled();
  }
}

/// Anmeldepasswort neu wuerfeln - fuer den Fall, dass niemand es mehr
/// kennt.
///
/// Wer an dieser Konsole sitzt, hat das Gehaeuse offen und ein Kabel am
/// ESP32. Gegen jemanden, der so weit gekommen ist, schuetzt kein
/// Passwort mehr - also ist das hier keine Luecke, sondern der Ersatz
/// fuer das Zuruecksetzen auf Werkseinstellungen, das es sonst braeuchte.
///
/// Zweimal druecken: Ein 'p', das versehentlich in ein Terminal
/// geraet, soll niemanden aussperren.
/// Vierpunkt-Kalibrierung des Touch anstossen.
///
/// Die Kalibrierung laeuft in der Anzeigetask (App::displayStep) und
/// blockiert sie, bis alle vier Marken angetippt sind. Deshalb ist sie
/// nur bei gesperrtem Motor erlaubt - App::requestTouchCalibration
/// prueft das und prueft es gleich noch einmal, wenn es losgeht.
void calibrateTouch() {
  if (!g_app.requestTouchCalibration()) {
    Serial.println(F(
        "\n  Kalibrieren geht nur bei gesperrtem Motor und ohne\n"
        "  laufende Freigabe - und nur, wenn eine Anzeige antwortet.\n"));
    return;
  }
  Serial.println(F(
      "\n  Kalibrierung laeuft: die vier Marken auf der Anzeige\n"
      "  nacheinander antippen. Die acht Rohwerte stehen danach im\n"
      "  Ereignisprotokoll (Taste `e`) und in der Konfiguration\n"
      "  (release.touch_cal) - sie werden gespeichert.\n"));
}

/// Selbsttest der Anzeige anstossen.
///
/// Er laeuft in der Anzeigetask und dauert rund 19 Sekunden
/// (3 x 2 s Hintergrundlicht, 3 s Farben, 10 s Touch). Die
/// Touch-Rohwerte holt loop() ab und gibt sie hier aus - die
/// Anzeigetask druckt nichts: Zwei Tasks auf einer seriellen
/// Schnittstelle ergeben zerhackte Zeilen.
void displaySelfTest() {
  if (!g_app.requestDisplaySelfTest()) {
    Serial.println(F(
        "\n  Der Selbsttest geht nur bei gesperrtem Motor und ohne\n"
        "  laufende Freigabe - und nur, wenn eine Anzeige antwortet.\n"
        "  Laeuft er schon, muss er erst zu Ende sein.\n"));
    return;
  }
  Serial.println(F(
      "\n  Selbsttest laeuft, rund 19 Sekunden:\n"
      "    1. Hintergrundlicht 0 / 50 / 100 %, je 2 s\n"
      "       (das BILD bleibt dabei stehen - nur das Licht aendert sich)\n"
      "    2. Farbflaechen rot / gruen / blau / orange / weiss / grau, 3 s\n"
      "    3. Touch, 10 s: die vier Ecken und die Mitte antippen.\n"
      "       Die Rohwerte erscheinen hier, ungefiltert.\n"
      "  Das Ergebnis steht danach in der Diagnose (Taste 'i') und im\n"
      "  Ereignisprotokoll (Taste 'e').\n"));
}

void resetUiPassword() {
  static uint32_t armed_until_ms = 0;
  const uint32_t t = millis();
  if (armed_until_ms == 0 || static_cast<int32_t>(t - armed_until_ms) > 0) {
    armed_until_ms = t + 5000;
    Serial.println(F(
        "\n  Anmeldepasswort neu wuerfeln? Dann innerhalb von 5 Sekunden\n"
        "  noch einmal 'p' druecken. Alle Sitzungen werden beendet."));
    return;
  }
  armed_until_ms = 0;
  const std::string fresh = credentials::randomPassword(&esp_random);
  NetConfig& net = g_app.config().net;
  net.ui_pass_salt = g_web.newSalt();
  net.ui_pass_hash = g_web.hashPassword(net.ui_pass_salt, fresh);
  net.ui_pass_initial = true;
  g_app.storage().saveConfig(g_app.config(), g_app.log());
  g_web.forgetSessionsAfterPasswordReset(fresh);
  g_app.log().warn("web.password_reset",
                   "Anmeldepasswort ueber die serielle Konsole neu "
                   "gewuerfelt", t);
  Serial.printf(
      "\n  Neues Anmeldepasswort: %s\n"
      "  Beim naechsten Anmelden verlangt die Oberflaeche eine\n"
      "  Aenderung. Bis dahin faehrt das Geraet nicht.\n\n",
      fresh.c_str());
}

/// Die beim ersten Start gewuerfelten Zugangsdaten auf die Konsole.
///
/// Das ist die einzige Stelle, an der sie im Klartext erscheinen - also
/// auffaellig, mit Rahmen, und nicht zwischen zwei Statuszeilen
/// versteckt. Wer das Gehaeuse schon zugeschraubt hat, findet sie
/// ausserdem auf der Anzeige.
void printInitialCredentials() {
  const std::string& ui = g_web.initialUiPassword();
  const std::string& ap = g_web.initialApPassword();
  if (ui.empty() && ap.empty()) {
    if (g_web.passwordIsInitial()) {
      // Geraet lief schon, Passwort aber nie geaendert. Den Klartext
      // haben wir nicht mehr - also nicht so tun, als haetten wir ihn.
      Serial.println(F(
          "\n  !! Das Anmeldepasswort steht noch auf dem Erstwert vom\n"
          "     ersten Start. Steht er nirgends mehr, hilft nur\n"
          "     'passwort' auf dieser Konsole oder 'reset' (setzt alles\n"
          "     zurueck und wuerfelt neu).\n"));
    }
    return;
  }
  Serial.println(F(
      "\n"
      "  +---------------------------------------------------------+\n"
      "  |  ERSTER START - ZUGANGSDATEN DIESES GERAETS              |\n"
      "  |                                                          |\n"
      "  |  Jetzt abschreiben. Sie erscheinen NUR HIER und auf der   |\n"
      "  |  Anzeige, und nur bis das Passwort geaendert ist.         |\n"
      "  +---------------------------------------------------------+"));
  if (!ap.empty()) {
    Serial.printf("     WLAN \"%s\"\n     Passwort:  %s\n",
                  g_app.config().net.ap_ssid.c_str(), ap.c_str());
  }
  if (!ui.empty()) {
    Serial.printf("     Oberflaeche http://%s.local\n     Passwort:  %s\n",
                  g_app.config().net.hostname.c_str(), ui.c_str());
  }
  Serial.println(F(
      "\n     Beim ersten Anmelden verlangt die Oberflaeche ein neues\n"
      "     Passwort. Bis dahin faehrt das Geraet nicht.\n"));
}

}  // namespace

void setup() {
  // ---------------------------------------------------------------------
  // ALLERERSTE ANWEISUNG: Reglereingang auf LOW.
  //
  // GPIO25 ist beim Reset ein hochohmiger Eingang. Bis diese Zeile
  // laeuft, haengt die Leitung zum Regler also in der Luft; ein
  // externer Pull-down nach GND (Elektroschema, R1) haelt sie
  // waehrenddessen unten. Hier wird sie aktiv auf LOW gelegt, bevor
  // irgendetwas anderes passiert - insbesondere vor Serial.begin() und
  // dem Dateisystem, die beide Zeit brauchen.
  //
  // Dauer-LOW ist KEIN gueltiger Servopuls: Der Regler bleibt
  // unarmiert und laeuft nicht an. Das gueltige Leerlaufsignal
  // (1000 us) setzt erst App::begin() ueber den LEDC, und zwar
  // ebenfalls vor allem anderen.
  // ---------------------------------------------------------------------
  pinMode(pins::ESC_PWM, OUTPUT);
  digitalWrite(pins::ESC_PWM, LOW);

  Serial.begin(115200);
  delay(200);
  Serial.printf("\n\n=== %s - Steuerung ===\n", project::name());
  Serial.printf("Version %s%s  (Lizenz %s)\n", project::version(),
                project::isBeta() ? "  *** VORABVERSION ***" : "",
                project::license());
  if (project::isBeta()) Serial.printf("%s\n", project::betaNoticeDe());
  Serial.printf("Uebersetzt %s %s, Chip %s, %lu kB Flash\n", __DATE__,
                __TIME__, ESP.getChipModel(),
                static_cast<unsigned long>(ESP.getFlashChipSize() / 1024));

  Serial.printf("Ausbaustufe %d (%s)\n", wk::Features::buildStage(),
                wk::Features::buildEnv());

  app = &g_app;
  g_app.begin();          // ESC-Leerlauf, Dateisystem, Konfiguration, Sensoren

  // Startgrund sofort auf die Konsole - wer wegen staendiger Neustarts
  // das Kabel angeschlossen hat, soll es in der ersten Zeile sehen und
  // nicht erst nach `i`.
  const wk::BootInfo& b = g_app.boot();
  Serial.printf("Start:     %s (%s), Neustarts seit Einschalten: %lu\n",
                b.text(), b.code(),
                static_cast<unsigned long>(b.restarts_since_power_on));
  if (b.looksLikeSupplyProblem()) {
    Serial.println(F(
        "  ACHTUNG: sieht nach einem Versorgungsproblem aus. Pruefen:\n"
        "  DC/DC-Wandler, gemeinsame Masse, Leitungsquerschnitt.\n"
        "  docs/Steuerung-Hardware.md, Abschnitt 9 'Fehlersuche Neustart'"));
  }

  g_app.startControlTask();

  // Die Anzeige NACH der Regelung und VOR dem WLAN: Sie soll schon
  // stehen, wenn das Funkmodul seine Stromspitzen zieht - sonst faellt
  // der Anlauf der Beleuchtung mit dem Verbinden zusammen, und das ist
  // genau der Lastwechsel, den man nicht will (Pins.h).
  g_app.startDisplayTask();

  g_wifi.begin(g_app.config(), g_app.log());
  g_web.begin(g_app, g_wifi);

  Serial.println(g_wifi.describe().c_str());
  printInitialCredentials();
  printHelp();
  g_last_print_ms = millis();
  printStatus();
}

void loop() {
  handleConsole();
  g_wifi.loop();
  g_web.loop();
  // Netzzustand an die Anwendung, damit die Anzeige ihn kennt. Der
  // Webserver weiss es, die Anwendung nicht - also wird es gereicht
  // und nicht doppelt ermittelt.
  g_app.setNetState(g_wifi.connected(), static_cast<int>(g_web.clients()),
                    g_wifi.ip());
  g_app.persistResonanceIfNew();

  // Touch-Rohwerte des Selbsttests ausgeben - hier, in der
  // Konsolentask, und nirgends sonst.
  {
    wk::TouchRaw raw;
    while (g_app.nextTouchRaw(raw)) {
      Serial.printf("  touch roh:  x %5u   y %5u    (%lu ms)\n", raw.x, raw.y,
                    static_cast<unsigned long>(raw.t_ms));
    }
    const bool running = g_app.displaySelfTestPending();
    if (g_selftest_running && !running) {
      Serial.println(F("  Selbsttest fertig - Ergebnis mit 'i'.\n"));
    }
    g_selftest_running = running;
  }

  if (g_print_status && millis() - g_last_print_ms >= 1000) {
    g_last_print_ms = millis();
    printStatus();
  }
  delay(5);
}

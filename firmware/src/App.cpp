// SPDX-License-Identifier: MIT
// Ties everything together: control task, sensors, release, panel, logging.
#include "App.h"

#include <Arduino.h>
#include <Preferences.h>
#include <esp_heap_caps.h>
#include <esp_random.h>
#include <esp_system.h>
#include <esp_timer.h>
#include <freertos/task.h>

#include <ctime>
#include <new>

#include "hal/Pins.h"

namespace wk {

App* app = nullptr;

namespace {

SemaphoreHandle_t g_tick_sem = nullptr;

void IRAM_ATTR tickTimerCb(void*) {
  if (g_tick_sem != nullptr) xSemaphoreGive(g_tick_sem);
}

void controlTaskEntry(void* arg) {
  App* self = static_cast<App*>(arg);
  while (true) {
    if (g_tick_sem != nullptr) {
      xSemaphoreTake(g_tick_sem, pdMS_TO_TICKS(100));
    } else {
      vTaskDelay(pdMS_TO_TICKS(App::kControlPeriodMs));
    }
    self->controlStep();
  }
}

}  // namespace

App::App()
    : ctrl_(cfg_, log_), runner_(ctrl_, cfg_, log_) {}

void App::begin() {
  mutex_ = xSemaphoreCreateMutex();

  // --- 1. ESC: Leerlaufsignal, so frueh wie moeglich -----------------
  // Der Regler muss beim Einschalten der 24 V ein gueltiges
  // Leerlaufsignal sehen (docs/Steuerung-Hardware.md, Abschnitt 5).
  esc_.begin(pins::ESC_PWM);

  // --- 2. Uhrzeitquelle fuer das Protokoll ---------------------------
  log_.setClock([]() -> int64_t {
    const time_t now = time(nullptr);
    // Vor der SNTP-Synchronisierung liefert time() Werte um 1970.
    if (now < 1600000000) return 0;
    return static_cast<int64_t>(now) * 1000;
  });

  // --- 2a. Startgrund ermitteln --------------------------------------
  // Vor dem Dateisystem, damit der Grund auch dann feststeht, wenn
  // LittleFS Aerger macht. Der Zaehler liegt im NVS und nicht im
  // Dateisystem: Er muss auch einen Absturz mitten im Schreiben
  // ueberstehen, und das NVS ist dafuer gemacht.
  readBootInfo();

  // --- 3. Dateisystem und Konfiguration -----------------------------
  storage_.begin(log_);
  storage_.loadConfig(cfg_, log_);
  // Die Ausbaustufe kommt aus der Build-Option, nicht aus der Datei:
  // Wer keinen Sensor angeschlossen hat, soll ihn nicht per JSON
  // herbeireden koennen. Nur die Simulation hebt sie (setSimulate).
  cfg_.features = cfg_.sensors.simulate ? Features::all() : Features::fromBuild();
  cfg_.validate();
  log_.setSink([this](const Event& e) { storage_.appendEvent(e); });

  csv_.setCapacity(cfg_.net.csv_rows);

  // --- 4. Messkette --------------------------------------------------
  sensors_.begin(cfg_, log_);

  // --- 5. Regelung ---------------------------------------------------
  ctrl_.begin(millis());

  // --- 6. Startgrund ins Protokoll -----------------------------------
  // Erst hier, weil das Protokoll jetzt eine Senke im Dateisystem hat
  // und der Eintrag damit einen Neustart ueberlebt - genau darum geht
  // es ja. Ein Einschalten ist eine Information, ein Brownout eine
  // Warnung.
  logBootInfo();

  // Freigabe: nach jedem Neustart KEIN AUFTRAG. Das steht hier und
  // nicht im Regelschritt, damit der Wiederanlaufschutz der Freigabe
  // genauso frueh gilt wie der des Reglers.
  release_.setTimings(cfg_.release.timings);
  release_.setAllowWithoutDisplay(cfg_.release.allow_without_display);
  release_.begin(millis());
  guards_.begin(cfg_.guards, millis());
#if WK_TARGET_ESP32
  if (cfg_.guards.enabled) {
    // Kein interner Pull-up auf GPIO34-39 - der 10-kOhm-Widerstand
    // gehoert nach aussen (Pins.h). pinMode(INPUT) ist hier also alles,
    // was zu tun ist; INPUT_PULLUP waere eine stille Luege.
    pinMode(pins::GUARDS, INPUT);
    log_.info("guards.enabled",
              "Eingang Schutzeinrichtungen eingeschaltet (GPIO" +
                  std::to_string(pins::GUARDS) + ")",
              millis());
  }
#endif
  drainReleaseNotes(millis());
}

void App::readBootInfo() {
  boot_.cause = resetCauseFromEsp(static_cast<int>(esp_reset_reason()));
  // Zufallszahl je Start. esp_random() liefert erst nach dem Start des
  // HF-Teils echte Zufallszahlen; fuer eine Kennung, die sich nur von
  // der vorigen unterscheiden muss, genuegt das allemal. 0 ist
  // reserviert fuer "unbekannt", deshalb ausgeschlossen.
  boot_.boot_id = esp_random();
  if (boot_.boot_id == 0) boot_.boot_id = 1;

  Preferences nvs;
  if (nvs.begin("wk-boot", false)) {
    const uint32_t stored = nvs.getUInt("restarts", 0);
    boot_.restarts_since_power_on = BootInfo::nextCounter(boot_.cause, stored);
    if (boot_.restarts_since_power_on != stored) {
      nvs.putUInt("restarts", boot_.restarts_since_power_on);
    }
    nvs.end();
  }
}

void App::logBootInfo() {
  const std::string text = boot_.summary();
  if (boot_.suspicious()) {
    log_.warn("boot.reason", text, millis());
  } else {
    log_.info("boot.reason", text, millis());
  }

  // Ein Hinweis, der die Suche abkuerzt. Er steht bewusst getrennt vom
  // Startgrund: Der Grund ist eine Tatsache, dies eine Vermutung.
  if (boot_.looksLikeSupplyProblem()) {
    log_.warn("boot.supply",
              "Hinweis: Das sieht nach einem Versorgungsproblem aus. "
              "Pruefen: DC/DC-Wandler, gemeinsame Masse, Leitungsquerschnitt "
              "(docs/Steuerung-Hardware.md, Abschnitt 9 \"Fehlersuche "
              "Neustart\")",
              millis());
  }
}

void App::startControlTask() {
  g_tick_sem = xSemaphoreCreateBinary();
  const esp_timer_create_args_t args = {
      .callback = &tickTimerCb,
      .arg = nullptr,
      .dispatch_method = ESP_TIMER_TASK,
      .name = "ctl_tick",
      .skip_unhandled_events = true,
  };
  esp_timer_handle_t timer = nullptr;
  if (esp_timer_create(&args, &timer) == ESP_OK) {
    esp_timer_start_periodic(timer, kControlPeriodMs * 1000ULL);
  }
  // Prioritaet 5 auf Core 1; das Netzwerk laeuft auf Core 0.
  xTaskCreatePinnedToCore(controlTaskEntry, "control", 8192, this, 5, nullptr, 1);
}

#if WK_WITH_DISPLAY

namespace {

void displayTaskEntry(void* arg) {
  App* app = static_cast<App*>(arg);
  // 5 Bilder je Sekunde. Fuer Zahlen genug - abgelesen wird ohnehin
  // langsamer. Der Touch wird haeufiger abgefragt (s. unten), damit ein
  // Druck nicht bis zu 200 ms auf seine Wirkung wartet.
  for (;;) {
    app->displayStep();
    vTaskDelay(pdMS_TO_TICKS(40));
  }
}

}  // namespace

void App::startDisplayTask() {
  const uint16_t* cal = cfg_.release.touch_cal.size() == 8
                            ? cfg_.release.touch_cal.data()
                            : nullptr;
  if (!panel_.begin(cfg_.release.controller, cal)) {
    // Ohne Anzeige keine Freigabe - also auch kein Betrieb. Das ist
    // eine Stoerung und keine Randnotiz.
    log_.warn("display.missing",
              "Anzeige am Steuerkasten antwortet nicht - keine Freigabe "
              "moeglich. Verdrahtung pruefen (docs/Display-Konzept.md, "
              "Abschnitt 2)",
              millis());
    return;
  }
  log_.info("display.ready",
            std::string("Anzeige bereit: ") + toString(panel_.kind()) +
                (panel_.kindWasRead()
                     ? " (Kennung gelesen)"
                     : " (ANNAHME - Kennung nicht lesbar, ggf. "
                       "release.controller eintragen)"),
            millis());
  if (!panel_.touchCalibrated()) {
    log_.info("display.touch",
              "Touch ohne gespeicherte Kalibrierung - Eckwerte des "
              "Treibers. Reicht fuer die Schaltflaechen; genauer wird "
              "es mit der Taste `k` an der seriellen Konsole",
              millis());
  }
  panel_.setBacklight(cfg_.release.backlight_pct);
  // Prioritaet 1 auf Core 0, 4 kB Stapel. Begruendung in App.h.
  xTaskCreatePinnedToCore(displayTaskEntry, "display", 4096, this, 1, nullptr,
                          0);
}

bool App::requestTouchCalibration() {
  if (!panel_.present()) return false;
  // Nur bei gesperrtem Motor. Die Kalibrierung blockiert die
  // Anzeigetask, bis vier Marken angetippt sind - in dieser Zeit
  // zeichnet sie nichts, liest keinen Touch und koennte eine
  // Nachfrage weder zeigen noch ablehnen. Waehrend einer Fahrt waere
  // das ein blindes Geraet.
  bool locked = false;
  if (lock(50)) {
    locked = (ctrl_.status().state == FanState::Locked) &&
             (release_.state() == ReleaseState::NoJob);
    unlock();
  }
  if (!locked) return false;
  calibrate_touch_ = true;
  return true;
}

bool App::touchCalibrationPending() const { return calibrate_touch_; }

bool App::requestDisplaySelfTest() {
  if (!panel_.present()) return false;
  if (panel_.selfTestRunning() || selftest_request_) return false;
  // Dieselbe Bedingung wie bei der Kalibrierung, aus demselben Grund:
  // Waehrend des Tests zeigt die Anzeige Farbflaechen statt Messwerte
  // und nimmt keine Bestaetigung an. Das ist bei gesperrtem Motor
  // belanglos und waehrend einer Fahrt ein blindes Geraet.
  bool locked = false;
  if (lock(50)) {
    locked = (ctrl_.status().state == FanState::Locked) &&
             (release_.state() == ReleaseState::NoJob);
    unlock();
  }
  if (!locked) return false;
  selftest_request_ = true;
  return true;
}

bool App::displaySelfTestPending() const {
  return selftest_request_ || panel_.selfTestRunning();
}

SelfTestResult App::displaySelfTestResult() const {
  return panel_.selfTestResult();
}

bool App::nextTouchRaw(TouchRaw& out) { return panel_.nextRawSample(out); }

void App::displayStep() {
  if (!panel_.present()) return;
  const uint32_t now = millis();

  // Laeuft der Selbsttest, geht er vor - und das Lebenszeichen laeuft
  // weiter. Gezeichnet wird in dieser Zeit nichts anderes: Zwei
  // Schreiber auf demselben Panel ergaeben ein Bild aus beiden.
  if (panel_.selfTestRunning()) {
    release_.displayAlive(now);
    if (!panel_.selfTestStep(now)) {
      const SelfTestResult r = panel_.selfTestResult();
      std::string text = std::string("Baustein ") + toString(r.kind) +
                         (r.kind_read ? " (Kennung gelesen)" : " (ANNAHME)") +
                         ", 0xD3=" + std::to_string(r.id_d3) +
                         ", 0x04=" + std::to_string(r.id_04) +
                         ", Streifenpuffer " + (r.sprite ? "ja" : "nein") +
                         ", Kalibrierung " + (r.calibrated ? "ja" : "nein") +
                         ", Touch-Rohwerte " + std::to_string(r.touch_samples);
      if (r.touch_samples > 0) {
        text += " (x " + std::to_string(r.x_min) + ".." +
                std::to_string(r.x_max) + ", y " + std::to_string(r.y_min) +
                ".." + std::to_string(r.y_max) + ")";
      }
      // Kein Touch-Wert in zehn Sekunden ist kein Erfolg. Das gehoert
      // als Warnung ins Protokoll und nicht als Zeile unter vielen -
      // ohne Touch traegt niemand die Freigabe am Geraet.
      if (r.touch_samples == 0) {
        log_.warn("display.selftest",
                  text + " - KEIN Touch: Ader 12/13/14 oder der Pull-up "
                         "an T_IRQ (Elektroschema 9.4)",
                  now);
      } else {
        log_.info("display.selftest", text, now);
      }
    }
    return;
  }

  if (selftest_request_) {
    selftest_request_ = false;
    // Zustand noch einmal pruefen - zwischen dem Anstossen und diesem
    // Durchlauf liegen bis zu 40 ms.
    bool still_locked = false;
    if (lock(50)) {
      still_locked = (ctrl_.status().state == FanState::Locked) &&
                     (release_.state() == ReleaseState::NoJob);
      unlock();
    }
    if (still_locked && panel_.selfTestStart(now)) {
      log_.info("display.selftest", "Selbsttest gestartet", now);
    } else {
      log_.warn("display.selftest",
                "Selbsttest abgebrochen: der Motor ist nicht mehr gesperrt",
                now);
    }
    return;
  }

  if (calibrate_touch_) {
    calibrate_touch_ = false;
    // Zustand noch einmal pruefen: Zwischen dem Anstossen und diesem
    // Durchlauf liegen bis zu 40 ms, und in 40 ms kann jemand eine
    // Freigabe angefordert haben.
    bool still_locked = false;
    if (lock(50)) {
      still_locked = (ctrl_.status().state == FanState::Locked) &&
                     (release_.state() == ReleaseState::NoJob);
      unlock();
    }
    if (still_locked) {
      uint16_t cal[8] = {0};
      if (panel_.calibrateTouch(cal)) {
        std::string text = "Touch kalibriert:";
        if (lock(200)) {
          cfg_.release.touch_cal.assign(cal, cal + 8);
          unlock();
        }
        for (uint16_t v : cal) text += " " + std::to_string(v);
        if (applyAndSaveConfig()) {
          log_.info("display.touch_cal", text + " (gespeichert)", millis());
        } else {
          // Nicht gespeichert heisst: nach dem naechsten Neustart
          // ist die Kalibrierung weg. Das muss dastehen, sonst
          // kalibriert jemand dreimal und wundert sich.
          log_.warn("display.touch_cal",
                    text + " - NICHT gespeichert, geht beim Neustart "
                           "verloren",
                    millis());
        }
      }
    } else {
      log_.warn("display.touch_cal",
                "Kalibrierung abgebrochen: der Motor ist nicht mehr "
                "gesperrt",
                millis());
    }
    return;
  }

  // Lebenszeichen NUR, wenn das Panel wirklich antwortet. Daran haengt
  // die Freigabe: Ein eingefrorenes Bild sieht aus wie ein gueltiges,
  // und wer hier aus Bequemlichkeit immer meldet, hebelt die
  // Ausfallerkennung aus.
  release_.displayAlive(now);

  DisplayInput in;
  if (lock(20)) {
    in.ctrl = ctrl_.status();
    in.sensors = sensors_.snapshot();
    in.release = release_.state();
    in.prompt = release_.prompt(now);
    in.release_remaining_s = release_.remainingMs(now) / 1000u;
    in.simulating = sensors_.simulating();
    unlock();
  } else {
    // Sperre nicht bekommen: lieber das Bild auslassen als mit halb
    // gelesenen Werten zeichnen. Das naechste kommt in 40 ms.
    return;
  }

  // Laufzeit des aktuellen Laufs. Nicht in der Anzeige rechnen waere
  // sauberer, aber der Regler fuehrt sie nicht - und sie nur fuer die
  // Anzeige in den Regelschritt zu legen, waere mehr Aufwand als Nutzen.
  if (in.ctrl.state == FanState::Running) {
    if (run_started_ms_ == 0) run_started_ms_ = now;
    in.run_seconds = (now - run_started_ms_) / 1000u;
  } else if (in.ctrl.state != FanState::Stopping) {
    run_started_ms_ = 0;
  } else if (run_started_ms_ != 0) {
    in.run_seconds = (now - run_started_ms_) / 1000u;
  }

  in.uptime_s = now / 1000u;
  in.boot_cause = resetCauseText(boot_.cause);
  in.restarts = boot_.restarts_since_power_on;
  in.wifi_connected = net_connected_;
  in.wifi_clients = net_clients_;
  in.wifi_ip = net_ip_;
  in.energy_wh = energyWh();
  in.tunnel_mps = tunnel_mps_;

  // Bild nur alle 200 ms neu bauen und zeichnen (5 Bilder je Sekunde,
  // wie oben beschrieben); der Touch wird weiter alle 40 ms abgefragt.
  // Fehler 16.12.2026: Das Bild wurde 25-mal je Sekunde gebaut. Jeder Bau
  // legt Dutzende Zeichenketten auf dem Heap an. Waehrend der Webserver
  // Dateien auslieferte, war kein Block mehr frei, operator new warf
  // std::bad_alloc in DisplayModel::build und die Steuerung startete neu
  // (dabei zuckte der Motor). Ein Bild auszulassen ist harmlos, ein
  // Neustart nicht.
  static Screen s;
  static uint32_t last_build_ms = 0;
  static bool have_screen = false;
  static bool low_heap_noted = false;
  if (!have_screen || now - last_build_ms >= 200u) {
    const size_t largest = heap_caps_get_largest_free_block(MALLOC_CAP_8BIT);
    if (largest < 12u * 1024u) {
      if (!low_heap_noted) {
        Serial.printf("[Anzeige] wenig Speicher (groesster Block %u B) - Bild ausgelassen\n",
                      static_cast<unsigned>(largest));
        low_heap_noted = true;
      }
    } else {
      try {
        s = display_.build(in, now);
        have_screen = true;
        low_heap_noted = false;
        last_build_ms = now;
        panel_.draw(s);
      } catch (const std::bad_alloc&) {
        Serial.println("[Anzeige] Speicher voll beim Bildaufbau - Bild ausgelassen");
      }
    }
  }
  if (!have_screen) return;

  const TouchEvent ev = panel_.poll(s, now);
  switch (ev.kind) {
    case TouchEvent::Kind::Confirm:
      if (lock(50)) {
        release_.confirm(now);
        drainReleaseNotes(now);
        unlock();
      }
      break;
    case TouchEvent::Kind::Reject:
      if (lock(50)) {
        release_.reject(now);
        drainReleaseNotes(now);
        unlock();
      }
      break;
    case TouchEvent::Kind::PageNext:
      display_.nextPage(s.pages);
      break;
    case TouchEvent::Kind::PagePrev:
      display_.prevPage();
      break;
    case TouchEvent::Kind::None:
      break;
  }
}

#else   // WK_WITH_DISPLAY

void App::startDisplayTask() {}
void App::displayStep() {}
bool App::requestTouchCalibration() { return false; }
bool App::touchCalibrationPending() const { return false; }
bool App::requestDisplaySelfTest() { return false; }
bool App::displaySelfTestPending() const { return false; }
SelfTestResult App::displaySelfTestResult() const { return SelfTestResult{}; }
bool App::nextTouchRaw(TouchRaw&) { return false; }

#endif  // WK_WITH_DISPLAY

bool App::lock(uint32_t timeout_ms) {
  if (mutex_ == nullptr) return true;
  return xSemaphoreTake(mutex_, pdMS_TO_TICKS(timeout_ms)) == pdTRUE;
}

void App::unlock() {
  if (mutex_ != nullptr) xSemaphoreGive(mutex_);
}

void App::applyRelease(uint32_t now) {
  // --- Schutzeinrichtungen zuerst lesen ------------------------------
  //
  // Vor release_.update(), damit die Freigabe im selben Takt auf einen
  // offenen Kontakt reagiert und nicht erst 100 ms spaeter.
  //
  // Auf dem Geraet wird der Pin gelesen; ohne Hardware (Rechnertests,
  // Simulation) kommt nichts - und "nichts" heisst bei eingeschaltetem
  // Eingang "offen", nicht "in Ordnung". Deshalb wird im
  // Simulationsbetrieb gemeldet, dass die Kontakte geschlossen sind:
  // Sonst liesse sich eine Anlage mit eingeschaltetem Eingang nicht
  // mehr am Schreibtisch pruefen, und man schaltete ihn zum Pruefen ab
  // - also genau dann, wenn es darauf ankaeme.
#if WK_TARGET_ESP32
  if (cfg_.guards.enabled) {
    if (cfg_.sensors.simulate) {
      guards_.setRaw(cfg_.guards.closed_means_mounted, now);
    } else {
      guards_.setRaw(digitalRead(pins::GUARDS) == LOW, now);
    }
  }
#endif
  release_.setGuardsOk(guards_.mounted());
  drainGuardNotes(now);

  release_.update(now);

  const FanState fs = ctrl_.status().state;

  // Dem Freigabewerk sagen, was der Antrieb tut. Es fuehrt daraus seine
  // eigenen Fristen - etwa die 5 Minuten, die erst ab dem Anfahren
  // zaehlen.
  if (fs == FanState::Running) {
    release_.noteStarted(now);
  } else if (fs == FanState::Fault) {
    release_.noteFault(now);
  } else if (fs == FanState::Ready || fs == FanState::Locked ||
             fs == FanState::Arming) {
    // Der Antrieb steht. Fuer das Freigabewerk ist damit ein
    // Herunterlauf zu Ende - und eine Freigabe, die den Stillstand
    // nicht ueberlebt, erlischt hier.
    release_.noteStopped(now);
  }

  if (!releaseGateActive()) {
    // Programm ohne Anzeige: Die Freigabe laeuft wie bisher ueber die
    // Oberflaeche. Das Freigabewerk wird mitgefuehrt (damit die
    // Oberflaeche etwas anzeigen kann), greift aber nicht ein.
    drainReleaseNotes(now);
    return;
  }

  // --- Ab hier wirkt die Freigabe --------------------------------
  if (release_.wantsRampDown()) {
    // Normale Rampe, keine Notbremsung: Ein abgelaufener Zeitgeber ist
    // kein Grund, das Laufrad hart abzubremsen (Konzept, Abschnitt 1.1).
    if (fs == FanState::Running) ctrl_.stop(now);
  } else if (!release_.releaseGranted()) {
    // Keine Freigabe und der Antrieb steht: verriegeln. Laeuft er noch,
    // faehrt er erst herunter - disable() wuerde den Stellwert hart auf
    // null setzen.
    if (fs == FanState::Running) {
      ctrl_.stop(now);
    } else if (fs == FanState::Ready || fs == FanState::Arming) {
      ctrl_.disable(now);
    }
  } else {
    // Freigabe liegt vor: armieren, falls noch verriegelt.
    if (fs == FanState::Locked) ctrl_.enable(now);
  }

  drainReleaseNotes(now);
}

void App::drainReleaseNotes(uint32_t now) {
  const ReleaseGate::Note n = release_.takeNote();
  if (!n.valid) return;
  if (n.warn) {
    log_.warn(n.code, n.text, now);
  } else {
    log_.info(n.code, n.text, now);
  }
}

void App::drainGuardNotes(uint32_t now) {
  const GuardInput::Note n = guards_.takeNote();
  if (!n.valid) return;
  if (n.warn) {
    log_.warn(n.code, n.text_de, now);
  } else {
    log_.info(n.code, n.text_de, now);
  }
}

void App::controlStep() {
  const int64_t t0 = esp_timer_get_time();
  const uint32_t now = millis();

  if (!lock(10)) {
    // Sperre nicht bekommen: lieber den Takt auslassen als den
    // Stellwert unkontrolliert stehen zu lassen - der ESC haelt den
    // letzten Wert, und der naechste Takt kommt in 20 ms.
    ++stats_.control_overruns;
    return;
  }

  // Das Streckenmodell bekommt den Stellwert des VORIGEN Takts - so wie
  // der Regler ihn an den ESC gegeben hat. Nicht `esc_.lastPercent()`:
  // Im Simulationsbetrieb steht der Pin still (s. unten), das Modell
  // wuerde dann nie anlaufen.
  // Die Freigabe VOR dem Regelschritt: Entzieht sie gerade die
  // Freigabe, soll der Regler schon in diesem Takt herunterfahren und
  // nicht erst im naechsten.
  applyRelease(now);

  sensors_.update(now, last_throttle_pct_, kControlDt);
  const float throttle = ctrl_.update(sensors_.snapshot(), now, kControlDt);
  last_throttle_pct_ = throttle;

  // Im Simulationsbetrieb bleibt der Ausgang im Leerlauf - die Regel
  // und ihre Begruendung stehen bei escOutputPercent() in Types.h,
  // damit sie auf dem Rechner geprueft werden kann.
  //
  // `esc_us` in der Telemetrie zeigt dabei weiter den echten
  // Pinzustand (1000 us), `thr` den gerechneten Stellwert. Die
  // Abweichung ist gewollt und der verlaesslichste Hinweis darauf,
  // dass nichts hinausgeht.
  esc_.writePercent(escOutputPercent(throttle, sensors_.simulating()));
  // Energie mitzaehlen, solange die Leistungsmessung antwortet.
  // Hier und nicht in der Anzeige: Sonst haenge der Zaehler an der
  // Bildrate, und bei abgeschaltetem Bild zaehlte er gar nicht.
  {
    const SensorSnapshot& sn = sensors_.snapshot();
    if (cfg_.features.power && sn.power_valid && sn.power_w > 0.0f) {
      energy_wh_ += sn.power_w * kControlDt / 3600.0f;
    }
  }

  runner_.update(now, sensors_.snapshot(), ctrl_.status());
  if (runner_.hasResult() && resonance_saved_ && !runner_.active()) {
    resonance_saved_ = false;   // beim naechsten Durchlauf speichern
  }

  // --- Messwerte in den CSV-Ringpuffer -------------------------------
  const uint32_t csv_period =
      (cfg_.net.csv_hz > 0) ? 1000u / cfg_.net.csv_hz : 100u;
  if (now - last_csv_ms_ >= csv_period) {
    last_csv_ms_ = now;
    const SensorSnapshot& s = sensors_.snapshot();
    const ControllerStatus& st = ctrl_.status();
    TelemetryRow row;
    row.uptime_ms = now;
    row.epoch_ms = 0;
    const time_t tnow = time(nullptr);
    if (tnow >= 1600000000) row.epoch_ms = static_cast<int64_t>(tnow) * 1000;
    row.n_set_rpm = st.n_target_rpm;
    row.n_cmd_rpm = st.n_cmd_rpm;
    row.n_act_rpm = s.n_valid ? s.n_rpm : 0.0f;
    row.throttle_pct = st.throttle_pct;
    row.voltage_v = s.voltage_v;
    row.current_a = s.current_a;
    row.power_w = s.power_w;
    row.vib_rms_g = s.vib_rms_g;
    row.vib_order1_g = s.vib_order1_g;
    row.vib_blade_g = s.vib_order9_g;
    row.temp_c = s.temp_c;
    row.state = static_cast<uint8_t>(st.state);
    row.mode = static_cast<uint8_t>(st.mode);
    row.fault = static_cast<uint8_t>(st.fault.code);
    // Fehler 16.12.2026: Der Ringpuffer war auf 6000 Zeilen eingestellt
    // (ca. 340 kB) - mehr, als der ESP32 ueberhaupt frei hat. Er wuchs nach
    // dem Start, bis nach gut einer Minute kein Speicher mehr frei war und
    // die Steuerung an beliebiger Stelle mit bad_alloc neu startete. Jetzt
    // hoert er auf zu wachsen, sobald der Speicher knapp wird, und behaelt
    // ab dann nur die neuesten Zeilen.
    if (csv_.size() >= 100 && csv_.size() >= csv_.capacity() / 4 &&
        heap_caps_get_largest_free_block(MALLOC_CAP_8BIT) < 24u * 1024u &&
        csv_.capacity() > csv_.size()) {
      csv_.setCapacity(csv_.size());
      Serial.printf("[CSV] Speicher knapp: Ringpuffer auf %u Zeilen begrenzt\n",
                    static_cast<unsigned>(csv_.size()));
    }
    csv_.push(row);
  }

  unlock();

  const uint32_t dur = static_cast<uint32_t>(esp_timer_get_time() - t0);
  ++stats_.control_ticks;
  if (dur > stats_.max_tick_us) stats_.max_tick_us = dur;
  if (dur > kControlPeriodMs * 1000u) ++stats_.control_overruns;
  stats_.free_heap = ESP.getFreeHeap();
  stats_.min_free_heap = ESP.getMinFreeHeap();
  stats_.uptime_s = now / 1000;
}

void App::setSimulate(bool on) {
  const bool changed = (sensors_.simulating() != on);
  sensors_.setSimulate(on);
  if (changed) {
    if (on) {
      log_.warn("sim.on",
                "Simulationsbetrieb EIN - alle Messwerte sind gerechnet, "
                "der Reglerausgang bleibt im Leerlauf (1000 us)",
                millis());
    } else {
      log_.info("sim.off",
                "Simulationsbetrieb aus - Messwerte und Reglerausgang "
                "wieder echt",
                millis());
    }
  }
  // Im Simulationsbetrieb liefert das Modell alle Messgroessen, also
  // sind auch Drehzahlregelung und Resonanzlauf verfuegbar - sonst
  // liesse sich die Oberflaeche ohne Hardware nicht bedienen.
  cfg_.features = sensors_.effectiveFeatures();
  ctrl_.applyConfig();
}

bool App::applyAndSaveConfig() {
  // Die Ausbaustufe bleibt, was sie ist: Build-Vorgabe oder Simulation.
  cfg_.features = sensors_.effectiveFeatures();
  cfg_.validate();
  ctrl_.applyConfig();
  sensors_.applyConfig();
  release_.setTimings(cfg_.release.timings);
  release_.setAllowWithoutDisplay(cfg_.release.allow_without_display);
  guards_.setConfig(cfg_.guards);
#if WK_TARGET_ESP32
  if (cfg_.guards.enabled) pinMode(pins::GUARDS, INPUT);
#endif
  csv_.setCapacity(cfg_.net.csv_rows);
  return storage_.saveConfig(cfg_, log_);
}

void App::persistResonanceIfNew() {
  if (resonance_saved_) return;
  resonance_saved_ = true;
  const std::string json = resonanceToJson(runner_.analysis(), runner_.phase(),
                                           runner_.progress());
  storage_.saveResonance(json);
  log_.info("sweep.saved", "Ergebnis des Resonanzlaufs gespeichert", millis());
}

}  // namespace wk

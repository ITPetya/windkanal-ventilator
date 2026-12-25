// SPDX-License-Identifier: MIT
// Collects every sensor into one snapshot per control cycle.
#include "SensorHub.h"

#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>
#include <freertos/task.h>

#include <cmath>
#include <string>

#include "Pins.h"

#if WK_WITH_ADXL345 || WK_WITH_INA226
#include <Wire.h>
#define WK_USE_I2C 1
#else
#define WK_USE_I2C 0
#endif

namespace wk {
namespace {

SemaphoreHandle_t g_vib_mutex = nullptr;   ///< schuetzt den Akkumulator
SemaphoreHandle_t g_i2c_mutex = nullptr;   ///< schuetzt den I2C-Bus

void vibrationTaskEntry(void* arg) {
  static_cast<SensorHub*>(arg)->vibrationTaskBody();
}

/// Werte je Durchlauf. 16 entspricht 20 ms bei 800 Hz.
constexpr std::size_t kBlock = 16;

std::string i2(int v) { return std::to_string(v); }

/// RAII fuer den Busmutex. Kein Mutex (Stufe 1) heisst: immer frei.
struct I2cLock {
  bool held = false;
  explicit I2cLock(uint32_t wait_ms) {
    if (g_i2c_mutex == nullptr) {
      held = true;
      return;
    }
    held = (xSemaphoreTake(g_i2c_mutex, pdMS_TO_TICKS(wait_ms)) == pdTRUE);
  }
  ~I2cLock() {
    if (held && g_i2c_mutex != nullptr) xSemaphoreGive(g_i2c_mutex);
  }
  I2cLock(const I2cLock&) = delete;
  I2cLock& operator=(const I2cLock&) = delete;
};

}  // namespace

void SensorHub::begin(Config& cfg, EventLog& log) {
  cfg_ = &cfg;
  log_ = &log;
  simulate_ = cfg.sensors.simulate;

  const uint32_t t = millis();

  diag_.build_stage = Features::buildStage();
  diag_.hall_built = (WK_WITH_HALL != 0);
  diag_.ina_built = (WK_WITH_INA226 != 0);
  diag_.adxl_built = (WK_WITH_ADXL345 != 0);
  diag_.ds18b20_built = (WK_WITH_DS18B20 != 0);

  log_->info("stage",
             "Ausbaustufe " + i2(diag_.build_stage) + ": Hall " +
                 (diag_.hall_built ? "ja" : "nein") + ", INA226 " +
                 (diag_.ina_built ? "ja" : "nein") + ", ADXL345 " +
                 (diag_.adxl_built ? "ja" : "nein") + ", DS18B20 " +
                 (diag_.ds18b20_built ? "ja" : "nein"),
             t);

#if WK_USE_I2C
  g_i2c_mutex = xSemaphoreCreateMutex();
  Wire.begin(pins::I2C_SDA, pins::I2C_SCL, cfg.sensors.i2c_hz);
  diag_.i2c_hz = cfg.sensors.i2c_hz;
#endif

  // --- Drehzahl -------------------------------------------------------
#if WK_WITH_HALL
  hall_.begin(pins::HALL, cfg.sensors.hall_pulses_per_rev,
              static_cast<int>(cfg.sensors.hall_average),
              cfg.sensors.hall_min_interval_us, cfg.limits.hall_timeout_ms);
#endif

  // --- Leistung -------------------------------------------------------
#if WK_WITH_INA226
  {
    I2cLock lock(50);
    diag_.ina_present =
        ina_.begin(Ina226::kDefaultAddress, cfg.sensors.shunt_mohm,
                   cfg.sensors.ina_max_current_a);
    diag_.ina_calibration = ina_.calibration();
  }
  if (diag_.ina_present) {
    log_->info("sensor.ina226",
               "INA226 erkannt, CAL = " + i2(ina_.calibration()), t);
  } else if (!simulate_) {
    log_->warn("sensor.ina226", "INA226 antwortet nicht (I2C 0x40)", t);
  }
#endif

  // --- Vibration ------------------------------------------------------
#if WK_WITH_ADXL345
  {
    I2cLock lock(50);
    diag_.adxl_present = adxl_.begin(cfg.sensors.adxl_odr_hz);
    diag_.adxl_address = adxl_.address();
    diag_.adxl_odr_hz = adxl_.odrHz();
    diag_.adxl_max_aliasfree_rpm =
        adxl_.maxAliasFreeRpm(cfg.sensors.blade_count);
  }
  diag_.blade_order_measurable =
      diag_.adxl_max_aliasfree_rpm >= cfg.limits.n_max_normal_rpm;
  if (diag_.adxl_present) {
    log_->info("sensor.adxl345",
               "ADXL345 erkannt auf 0x" +
                   std::string(diag_.adxl_address == 0x53 ? "53" : "1D") +
                   (adxl_.isClone() ? " (Nachbau, Kennung 0xE6)" : "") +
                   (adxl_.repeatedStart() ? ", Wiederholstart" : ", Lesen mit STOP") + ", " +
                   i2(static_cast<int>(adxl_.odrHz())) + " Hz",
               t);
    if (!diag_.blade_order_measurable) {
      // Keine Stoerung, sondern eine Eigenschaft der Verdrahtung: Durch
      // die 8-polige Buchse passt nur I2C, und I2C traegt bei 100 kHz
      // keine 3200 Hz. Die 1. bis 4. Ordnung bleiben messbar.
      log_->warn("sensor.adxl345",
                 "Schaufelordnung (" + i2(cfg.sensors.blade_count) +
                     ". Ordnung) nur bis " +
                     i2(static_cast<int>(diag_.adxl_max_aliasfree_rpm)) +
                     " 1/min messbar - darueber wird sie NICHT ausgewertet "
                     "(I2C-Grenze, s. src/hal/Adxl345.h)",
                 t);
    }
  } else if (!simulate_) {
    char buf[160];
    if (adxl_.ackLow() || adxl_.ackHigh()) {
      // Ein Baustein quittiert, liefert aber nicht die Kennung 0xE5:
      // meist ein Nachbau oder ein anderer Sensor auf der Adresse.
      snprintf(buf, sizeof(buf),
               "ADXL345: Adresse antwortet, aber Kennung falsch "
               "(0x53: %s ID 0x%02X, 0x1D: %s ID 0x%02X, erwartet 0xE5/0xE6)",
               adxl_.ackLow() ? "ja" : "nein", adxl_.idLow(),
               adxl_.ackHigh() ? "ja" : "nein", adxl_.idHigh());
    } else {
      snprintf(buf, sizeof(buf),
               "ADXL345 antwortet nicht (I2C 0x53/0x1D, keine Quittung) - "
               "CS an VCC? SDA/SCL? Versorgung?");
    }
    log_->warn("sensor.adxl345", buf, t);
  }
#endif

  // --- Temperatur -----------------------------------------------------
#if WK_WITH_DS18B20
  diag_.ds18b20_present = ds_.begin(pins::ONEWIRE);
  diag_.ds18b20_rom = ds_.romId();
  if (diag_.ds18b20_present) {
    log_->info("sensor.ds18b20", std::string("DS18B20 erkannt, ROM ") + ds_.romId(),
               t);
  } else if (!simulate_) {
    log_->warn("sensor.ds18b20", "DS18B20 antwortet nicht (1-Wire)", t);
  }
#endif

  // --- Simulation -----------------------------------------------------
  SimulationConfig sc;
  sc.supply_v = cfg.pid.supply_v;
  sc.n_nominal_rpm = cfg.limits.n_nominal_rpm;
  sc.blade_count = cfg.sensors.blade_count;
  sim_.configure(sc);
  sim_.reset();

  accu_.configure(cfg.sensors.adxl_window, cfg.sensors.adxl_odr_hz,
                  cfg.sensors.blade_count);

  // --- Vibrationstask -------------------------------------------------
  // Wird in jeder Ausbaustufe angelegt: In Stufe 1 fuettert sie im
  // Simulationsbetrieb das Modell in denselben Akkumulator, und ohne
  // Simulation kehrt sie sofort zurueck.
  g_vib_mutex = xSemaphoreCreateMutex();
  running_ = true;
  // Prioritaet 4, also UNTER der Regelung (5). Begruendung im Header:
  // ein Block ueber I2C dauert rund 14 ms und darf den Regeltakt nicht
  // verdraengen.
  xTaskCreatePinnedToCore(vibrationTaskEntry, "vib", 4096, this, 4, nullptr, 1);

  if (simulate_) {
    log_->warn("sim.on",
               "SIMULATIONSBETRIEB - Messwerte sind berechnet, kein Motor", t);
  }
}

void SensorHub::applyConfig() {
  if (cfg_ == nullptr) return;
#if WK_WITH_HALL
  hall_.configure(cfg_->sensors.hall_pulses_per_rev,
                  static_cast<int>(cfg_->sensors.hall_average),
                  cfg_->sensors.hall_min_interval_us,
                  cfg_->limits.hall_timeout_ms);
#endif
  accu_.configure(cfg_->sensors.adxl_window, cfg_->sensors.adxl_odr_hz,
                  cfg_->sensors.blade_count);
  SimulationConfig sc = sim_.config();
  sc.supply_v = cfg_->pid.supply_v;
  sc.n_nominal_rpm = cfg_->limits.n_nominal_rpm;
  sc.blade_count = cfg_->sensors.blade_count;
  sim_.configure(sc);
}

void SensorHub::setSimulate(bool on) {
  if (simulate_ == on) return;
  simulate_ = on;
  if (cfg_ != nullptr) cfg_->sensors.simulate = on;
  sim_.reset();
  if (g_vib_mutex != nullptr &&
      xSemaphoreTake(g_vib_mutex, pdMS_TO_TICKS(50)) == pdTRUE) {
    accu_.reset();
    xSemaphoreGive(g_vib_mutex);
  }
  // Beim Umschalten sind die alten Werte ungueltig - sonst stehen nach
  // dem Abschalten der Simulation gerechnete Zahlen in der Anzeige.
  snapshot_ = SensorSnapshot{};
  vib_ = VibrationResult{};
  if (log_ != nullptr) {
    if (on) {
      log_->warn("sim.on",
                 "SIMULATIONSBETRIEB eingeschaltet - keine echten Messwerte, "
                 "alle Messgroessen kommen aus dem Modell",
                 millis());
    } else {
      log_->info("sim.off", "Simulationsbetrieb ausgeschaltet", millis());
    }
  }
}

void SensorHub::update(uint32_t now_ms, float throttle_pct, float dt_s) {
  throttle_pct_ = throttle_pct;

  if (simulate_) {
    sim_.step(throttle_pct, dt_s);
    snapshot_.n_rpm = sim_.rpm();
    snapshot_.n_valid = sim_.rpm() > 100.0f;
    snapshot_.voltage_v = sim_.voltage_v();
    snapshot_.current_a = sim_.current_a();
    snapshot_.power_w = sim_.power_w();
    snapshot_.power_valid = true;
    snapshot_.temp_c = sim_.temp_c();
    snapshot_.temp_valid = true;
  } else {
#if WK_WITH_HALL
    hall_.update();
    snapshot_.n_rpm = hall_.rpm();
    snapshot_.n_valid = hall_.valid();
#else
    snapshot_.n_rpm = 0.0f;
    snapshot_.n_valid = false;
#endif

#if WK_WITH_INA226
    // INA226 liefert alle ca. 35 ms einen neuen Wert; haeufigeres Lesen
    // schadet nicht (dann derselbe Wert), kostet aber I2C-Zeit.
    if (now_ms - last_ina_ms_ >= 30) {
      // Kurze Wartezeit: Laeuft gerade ein ADXL-Block (bis 14 ms),
      // wird dieser Takt uebersprungen und im naechsten (20 ms spaeter)
      // erneut versucht - `last_ina_ms_` bleibt dafuer stehen. Lange
      // blockieren waere schlimmer: Es wuerde den Regeltakt verzoegern.
      I2cLock lock(2);
      if (lock.held) {
        last_ina_ms_ = now_ms;
        if (ina_.read()) {
          snapshot_.voltage_v = ina_.voltage_v();
          snapshot_.current_a = ina_.current_a();
          snapshot_.power_w = ina_.power_w();
          snapshot_.power_valid = true;
        } else {
          snapshot_.power_valid = false;
        }
      }
    }
#else
    snapshot_.power_valid = false;
#endif

#if WK_WITH_DS18B20
    ds_.update(now_ms);
    snapshot_.temp_c = ds_.celsius();
    snapshot_.temp_valid = ds_.valid();
#else
    snapshot_.temp_valid = false;
#endif
  }

  f_rot_hz_ = snapshot_.n_valid ? snapshot_.n_rpm / 60.0f : 0.0f;

  // --- Vibrationsergebnis uebernehmen ---------------------------------
  if (g_vib_mutex != nullptr &&
      xSemaphoreTake(g_vib_mutex, pdMS_TO_TICKS(2)) == pdTRUE) {
    vib_ = accu_.result();
    const bool have = accu_.hasResult();
    xSemaphoreGive(g_vib_mutex);
    snapshot_.vib_rms_g = vib_.rms_g;
    snapshot_.vib_peak_g = vib_.peak_g;
    snapshot_.vib_order1_g = vib_.orders_valid ? vib_.order1_g : 0.0f;
    snapshot_.vib_order9_g = vib_.blade_order_valid ? vib_.order_blade_g : 0.0f;
    snapshot_.vib_blade_valid = vib_.blade_order_valid;
    // Gueltig, sobald ein Fenster vorliegt und der Sensor (bzw. die
    // Simulation) laeuft.
    const bool sensor_live = simulate_ || diag_.adxl_present;
    snapshot_.vib_valid = have && sensor_live;
  }

  diag_.simulating = simulate_;
#if WK_WITH_HALL
  diag_.hall_pulses = hall_.pulseCount();
  diag_.hall_glitches = hall_.glitchCount();
  diag_.hall_age_ms = hall_.ageMs();
#endif
  diag_.vib_windows = vib_windows_;
#if WK_WITH_ADXL345
  diag_.vib_overruns = vib_overruns_ + adxl_.overruns();
#else
  diag_.vib_overruns = vib_overruns_;
#endif
}

std::size_t SensorHub::readVibrationBlock(float f_rot_hz) {
  static float ax[kBlock];
  static float ay[kBlock];
  static float az[kBlock];

  std::size_t n = 0;
  if (simulate_) {
    const uint32_t now = millis();
    const float fs = cfg_->sensors.adxl_odr_hz;
    if (last_vib_ms_ == 0) last_vib_ms_ = now;
    const uint32_t dt_ms = now - last_vib_ms_;
    // so viele Werte erzeugen, wie in der verstrichenen Zeit angefallen
    // waeren, hoechstens einen Block
    std::size_t want = static_cast<std::size_t>(fs * dt_ms / 1000.0f);
    if (want == 0) return 0;
    if (want > kBlock) want = kBlock;
    last_vib_ms_ = now;
    sim_.fillVibration(ax, ay, az, want, fs);
    n = want;
  } else {
#if WK_WITH_ADXL345
    if (!diag_.adxl_present) return 0;
    // Der Busmutex wird hier EINMAL je Block genommen - innerhalb von
    // Adxl345::readFifo liegen sonst 16 einzelne Sperrzyklen, und
    // zwischen zwei Werten muss der FIFO ohnehin nachruecken. 20 ms
    // Wartezeit: Der INA226 haelt den Bus nie laenger als 1 ms.
    I2cLock lock(20);
    if (!lock.held) return 0;
    n = adxl_.readFifo(ax, ay, az, kBlock);
#else
    return 0;
#endif
  }
  if (n == 0) return 0;

  if (g_vib_mutex != nullptr &&
      xSemaphoreTake(g_vib_mutex, pdMS_TO_TICKS(5)) == pdTRUE) {
    if (accu_.push(ax, ay, az, n, f_rot_hz)) ++vib_windows_;
    xSemaphoreGive(g_vib_mutex);
  }
  return n;
}

void SensorHub::vibrationTaskBody() {
  last_vib_ms_ = millis();
  TickType_t wake = xTaskGetTickCount();
  while (running_) {
    // Ohne Vibrationsmessung und ohne Simulation gibt es nichts zu tun;
    // dann schlaeft die Task lange und kostet nur ihren Stack.
#if WK_WITH_ADXL345
    const bool sensor_live = diag_.adxl_present;
#else
    const bool sensor_live = false;
#endif
    const bool active = simulate_ || sensor_live;
    if (!active) {
      vTaskDelay(pdMS_TO_TICKS(200));
      wake = xTaskGetTickCount();
      continue;
    }
    // Es gibt keine Interruptleitung (kein Pin in der GX16-8), also
    // wird im Rhythmus eines halben FIFO-Inhalts abgefragt.
    // Fester Takt (DelayUntil) statt "20 ms Pause nach dem Lesen": Ein
    // Block dauert selbst bis 14 ms, mit Pause danach kamen nur rund
    // 460 von 800 Werten je Sekunde an. Der FIFO lief dauerhaft ueber,
    // die Fenster bestanden aus Bruchstuecken und der Effektivwert war
    // falsch (am Projektaufbau 25.12.2026: konstant 0,116 g).
    // Danach den FIFO leeren, solange volle Bloecke kommen.
    vTaskDelayUntil(&wake, pdMS_TO_TICKS(simulate_ ? 8 : 20));
    for (int k = 0; k < 3; ++k) {
      if (readVibrationBlock(f_rot_hz_) < kBlock) break;
    }
  }
  vTaskDelete(nullptr);
}

bool SensorHub::spectrum(std::vector<float>* out, float* bin_hz) {
  bool ok = false;
  if (g_vib_mutex != nullptr &&
      xSemaphoreTake(g_vib_mutex, pdMS_TO_TICKS(20)) == pdTRUE) {
    ok = accu_.spectrum(out, bin_hz);
    xSemaphoreGive(g_vib_mutex);
  }
  return ok;
}


std::string SensorHub::adxlBusTest() {
#if WK_WITH_ADXL345
  I2cLock lock(500);
  if (!lock.held) return "I2C-Bus belegt - noch einmal versuchen\n";
  return std::string("ADXL345-Bustest (je 20 Versuche):\n") + adxl_.busTest(20);
#else
  return "ADXL345 nicht in dieser Ausbaustufe\n";
#endif
}

std::string SensorHub::adxlRawDump() {
#if WK_WITH_ADXL345
  if (!diag_.adxl_present) return "ADXL345 beim Start nicht erkannt\n";
  I2cLock lock(500);
  if (!lock.held) return "I2C-Bus belegt - noch einmal versuchen\n";
  char hdr[160];
  snprintf(hdr, sizeof(hdr),
           "ADXL345-Rohdaten (Fenster bisher %lu; letztes Fenster: RMS x %.3f "
           "y %.3f z %.3f, gesamt %.3f g):\n",
           static_cast<unsigned long>(vib_windows_),
           static_cast<double>(vib_.rms_x_g), static_cast<double>(vib_.rms_y_g),
           static_cast<double>(vib_.rms_z_g), static_cast<double>(vib_.rms_g));
  std::string s = hdr;
  return s + adxl_.rawDump();
#else
  return "ADXL345 nicht in dieser Ausbaustufe\n";
#endif
}

std::string SensorHub::scanI2c() {
#if WK_WITH_ADXL345 || WK_WITH_INA226
  I2cLock lock(200);
  if (!lock.held) return "I2C-Bus belegt - noch einmal versuchen\n";
  std::string out = "I2C-Suche (SDA GPIO21, SCL GPIO22):\n";
  int found = 0;
  for (uint8_t a = 0x08; a < 0x78; ++a) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() != 0) continue;
    ++found;
    char line[96];
    const char* what = "";
    if (a == 0x40) what = " (INA226)";
    if (a == 0x53 || a == 0x1D) what = " (ADXL345)";
    snprintf(line, sizeof(line), "  0x%02X gefunden%s", a, what);
    out += line;
    if (a == 0x53 || a == 0x1D) {
      uint8_t id = 0;
      Wire.beginTransmission(a);
      Wire.write(static_cast<uint8_t>(0x00));
      if (Wire.endTransmission(true) == 0 &&
          Wire.requestFrom(a, static_cast<uint8_t>(1)) == 1) {
        id = static_cast<uint8_t>(Wire.read());
      }
      snprintf(line, sizeof(line), ", Kennung 0x%02X%s", id,
               id == 0xE5 ? " ok" : (id == 0xE6 ? " ok (Nachbau)" : " (erwartet 0xE5 oder 0xE6)"));
      out += line;
    }
    out += "\n";
  }
  if (found == 0) out += "  nichts gefunden\n";
  return out;
#else
  return "Kein I2C-Sensor in dieser Ausbaustufe\n";
#endif
}

}  // namespace wk

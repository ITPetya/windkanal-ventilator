#include "SensorHub.h"

#include <Arduino.h>
#include <Wire.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>
#include <freertos/task.h>

#include <cmath>

#include "Pins.h"

namespace wk {
namespace {

SemaphoreHandle_t g_vib_sem = nullptr;
SemaphoreHandle_t g_vib_mutex = nullptr;
SensorHub* g_hub = nullptr;

void IRAM_ATTR adxlIsr() {
  if (g_vib_sem != nullptr) {
    BaseType_t woken = pdFALSE;
    xSemaphoreGiveFromISR(g_vib_sem, &woken);
    if (woken == pdTRUE) portYIELD_FROM_ISR();
  }
}

void vibrationTaskEntry(void* arg) {
  static_cast<SensorHub*>(arg)->vibrationTaskBody();
}

constexpr std::size_t kBlock = 32;

}  // namespace

void SensorHub::begin(Config& cfg, EventLog& log) {
  cfg_ = &cfg;
  log_ = &log;
  simulate_ = cfg.sensors.simulate;

  const uint32_t t = millis();

  // --- Not-Aus-Rueckmeldung ------------------------------------------
  if (pins::ESTOP_SENSE_ENABLED) {
    pinMode(pins::ESTOP_SENSE, INPUT_PULLUP);
  }

  // --- Drehzahl -------------------------------------------------------
  hall_.begin(pins::HALL, cfg.sensors.hall_pulses_per_rev,
              static_cast<int>(cfg.sensors.hall_average),
              cfg.sensors.hall_min_interval_us, cfg.limits.hall_timeout_ms);

  // --- Leistung -------------------------------------------------------
  Wire.begin(pins::I2C_SDA, pins::I2C_SCL, 400000);
  diag_.ina_present =
      ina_.begin(Ina226::kDefaultAddress, cfg.sensors.shunt_mohm,
                 cfg.sensors.ina_max_current_a);
  diag_.ina_calibration = ina_.calibration();
  if (diag_.ina_present) {
    log_->info("sensor.ina226",
               "INA226 erkannt, CAL = " + std::to_string(ina_.calibration()), t);
  } else if (!simulate_) {
    log_->warn("sensor.ina226", "INA226 antwortet nicht (I2C 0x40)", t);
  }

  // --- Vibration ------------------------------------------------------
  diag_.adxl_present =
      adxl_.begin(pins::ADXL_CS, pins::SPI_SCLK, pins::SPI_MISO, pins::SPI_MOSI,
                  pins::ADXL_INT1, cfg.sensors.adxl_odr_hz);
  diag_.adxl_odr_hz = adxl_.odrHz();
  diag_.adxl_max_aliasfree_rpm = adxl_.maxAliasFreeRpm(cfg.sensors.blade_count);
  if (diag_.adxl_present) {
    log_->info("sensor.adxl345",
               "ADXL345 erkannt, " + std::to_string(static_cast<int>(adxl_.odrHz())) +
                   " Hz, Ordnung " + std::to_string(cfg.sensors.blade_count) +
                   " aliasfrei bis " +
                   std::to_string(static_cast<int>(diag_.adxl_max_aliasfree_rpm)) +
                   " 1/min",
               t);
    if (diag_.adxl_max_aliasfree_rpm < cfg.limits.n_max_test_rpm) {
      log_->warn("sensor.adxl345",
                 "Abtastrate zu niedrig: Schaufelpassierfrequenz oberhalb von " +
                     std::to_string(static_cast<int>(diag_.adxl_max_aliasfree_rpm)) +
                     " 1/min nicht mehr eindeutig messbar",
                 t);
    }
  } else if (!simulate_) {
    log_->warn("sensor.adxl345", "ADXL345 antwortet nicht (SPI)", t);
  }

  // --- Temperatur -----------------------------------------------------
  diag_.ds18b20_present = ds_.begin(pins::ONEWIRE);
  diag_.ds18b20_rom = ds_.romId();
  if (diag_.ds18b20_present) {
    log_->info("sensor.ds18b20", std::string("DS18B20 erkannt, ROM ") + ds_.romId(),
               t);
  } else if (!simulate_) {
    log_->warn("sensor.ds18b20", "DS18B20 antwortet nicht (1-Wire)", t);
  }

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
  g_hub = this;
  g_vib_sem = xSemaphoreCreateBinary();
  g_vib_mutex = xSemaphoreCreateMutex();
  if (diag_.adxl_present && pins::ADXL_INT1 >= 0) {
    attachInterrupt(digitalPinToInterrupt(pins::ADXL_INT1), adxlIsr, RISING);
  }
  running_ = true;
  // Prioritaet 6: hoeher als die Regelung (5), weil die Task nur kurz
  // laeuft (ca. 0,3 ms je 7,8 ms) und der FIFO sonst ueberlaeuft.
  xTaskCreatePinnedToCore(vibrationTaskEntry, "vib", 4096, this, 6, nullptr, 1);

  if (simulate_) {
    log_->warn("sim.on",
               "SIMULATIONSBETRIEB - Messwerte sind berechnet, kein Motor", t);
  }
}

void SensorHub::applyConfig() {
  if (cfg_ == nullptr) return;
  hall_.configure(cfg_->sensors.hall_pulses_per_rev,
                  static_cast<int>(cfg_->sensors.hall_average),
                  cfg_->sensors.hall_min_interval_us,
                  cfg_->limits.hall_timeout_ms);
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
  accu_.reset();
  if (log_ != nullptr) {
    if (on) {
      log_->warn("sim.on",
                 "SIMULATIONSBETRIEB eingeschaltet - keine echten Messwerte",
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
    snapshot_.estop_ok = true;
  } else {
    hall_.update();
    snapshot_.n_rpm = hall_.rpm();
    snapshot_.n_valid = hall_.valid();

    // INA226 liefert alle ca. 35 ms einen neuen Wert; haeufigeres Lesen
    // schadet nicht (dann derselbe Wert), kostet aber I2C-Zeit.
    static uint32_t last_ina_ms = 0;
    if (now_ms - last_ina_ms >= 30) {
      last_ina_ms = now_ms;
      if (ina_.read()) {
        snapshot_.voltage_v = ina_.voltage_v();
        snapshot_.current_a = ina_.current_a();
        snapshot_.power_w = ina_.power_w();
        snapshot_.power_valid = true;
      } else {
        snapshot_.power_valid = false;
      }
    }

    ds_.update(now_ms);
    snapshot_.temp_c = ds_.celsius();
    snapshot_.temp_valid = ds_.valid();

    if (pins::ESTOP_SENSE_ENABLED) {
      // Ruhestromprinzip: LOW = betriebsbereit
      snapshot_.estop_ok = (digitalRead(pins::ESTOP_SENSE) == LOW);
    } else {
      snapshot_.estop_ok = true;
    }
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
    snapshot_.vib_order1_g = vib_.order1_g;
    snapshot_.vib_order9_g = vib_.order_blade_g;
    // Gueltig, sobald ein Fenster vorliegt und der Sensor (bzw. die
    // Simulation) laeuft.
    snapshot_.vib_valid = have && (simulate_ || diag_.adxl_present);
  }

  diag_.simulating = simulate_;
  diag_.hall_pulses = hall_.pulseCount();
  diag_.hall_glitches = hall_.glitchCount();
  diag_.hall_age_ms = hall_.ageMs();
  diag_.vib_windows = vib_windows_;
  diag_.vib_overruns = vib_overruns_;
}

void SensorHub::readVibrationBlock(float f_rot_hz) {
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
    if (want == 0) return;
    if (want > kBlock) want = kBlock;
    last_vib_ms_ = now;
    sim_.fillVibration(ax, ay, az, want, fs);
    n = want;
  } else {
    if (!diag_.adxl_present) return;
    const uint8_t level = adxl_.fifoLevel();
    if (level >= Adxl345::kFifoDepth) ++vib_overruns_;
    n = adxl_.readFifo(ax, ay, az, kBlock);
  }
  if (n == 0) return;

  if (g_vib_mutex != nullptr &&
      xSemaphoreTake(g_vib_mutex, pdMS_TO_TICKS(5)) == pdTRUE) {
    if (accu_.push(ax, ay, az, n, f_rot_hz)) ++vib_windows_;
    xSemaphoreGive(g_vib_mutex);
  }
}

void SensorHub::vibrationTaskBody() {
  last_vib_ms_ = millis();
  while (running_) {
    // Auf den Watermark-Interrupt warten; ohne INT1-Leitung oder im
    // Simulationsbetrieb laeuft es ueber den Timeout weiter.
    if (g_vib_sem != nullptr) {
      xSemaphoreTake(g_vib_sem, pdMS_TO_TICKS(simulate_ ? 8 : 20));
    } else {
      vTaskDelay(pdMS_TO_TICKS(8));
    }
    readVibrationBlock(f_rot_hz_);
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

}  // namespace wk

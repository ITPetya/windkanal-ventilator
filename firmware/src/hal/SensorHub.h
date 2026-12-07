// =====================================================================
// Messkette: fuehrt alle Sensoren zu einem SensorSnapshot zusammen
//
// Aufteilung auf zwei Takte, weil die Sensoren sehr unterschiedlich
// schnell sind:
//
//   Regeltakt (50 Hz, Core 1):   Hall-Drehzahl, INA226, DS18B20,
//                                Not-Aus-Rueckmeldung
//   Vibrationstask (Core 1):     ADXL345 ueber INT1/FIFO
//
// Warum eine eigene Task fuer die Vibration: Der FIFO des ADXL345 ist
// 32 Werte tief. Bei 3200 Hz ist er nach 10 ms voll - im 20-ms-
// Regeltakt wuerde also die Haelfte der Werte verloren gehen. Die Task
// wird vom Watermark-Interrupt (25 Werte, 7,8 ms) geweckt und holt die
// Werte ab; ein Timeout von 20 ms sorgt dafuer, dass sie auch ohne
// angeschlossene INT1-Leitung laeuft (dann pollend).
//
// Im Simulationsbetrieb erzeugt dieselbe Task echte Zeitreihen aus dem
// Modell in Simulation.h; die Auswertung (RMS, Ordnungen, FFT) ist
// dieselbe wie an der Anlage.
// =====================================================================
#pragma once

#include <cstdint>

#include "Adxl345.h"
#include "Config.h"
#include "Ds18b20.h"
#include "EventLog.h"
#include "HallTacho.h"
#include "Ina226.h"
#include "SignalAnalysis.h"
#include "Simulation.h"
#include "Types.h"

namespace wk {

struct SensorDiagnostics {
  bool ina_present = false;
  bool adxl_present = false;
  bool ds18b20_present = false;
  bool simulating = false;
  float adxl_odr_hz = 0.0f;
  float adxl_max_aliasfree_rpm = 0.0f;
  uint32_t hall_pulses = 0;
  uint32_t hall_glitches = 0;
  uint32_t hall_age_ms = 0;
  uint32_t vib_windows = 0;
  uint32_t vib_overruns = 0;
  uint16_t ina_calibration = 0;
  const char* ds18b20_rom = "";
};

class SensorHub {
 public:
  void begin(Config& cfg, EventLog& log);
  void applyConfig();

  /// Im Regeltakt aufrufen. `throttle_pct` wird nur im
  /// Simulationsbetrieb gebraucht (Streckenmodell).
  void update(uint32_t now_ms, float throttle_pct, float dt_s);

  const SensorSnapshot& snapshot() const { return snapshot_; }
  const VibrationResult& vibration() const { return vib_; }
  const SensorDiagnostics& diagnostics() const { return diag_; }

  bool simulating() const { return simulate_; }
  /// Umschalten im Betrieb (nur im Stillstand sinnvoll; die
  /// Betriebslogik erlaubt es nur dort).
  void setSimulate(bool on);

  /// Spektrum des letzten Fensters fuer die Anzeige.
  bool spectrum(std::vector<float>* out, float* bin_hz);

  /// Wird von der Vibrationstask aufgerufen (public, damit die
  /// Task-Funktion ausserhalb der Klasse liegen kann).
  void vibrationTaskBody();

 private:
  void readVibrationBlock(float f_rot_hz);

  Config* cfg_ = nullptr;
  EventLog* log_ = nullptr;

  HallTacho hall_;
  Ina226 ina_;
  Adxl345 adxl_;
  Ds18b20 ds_;
  Simulation sim_;
  VibrationAccumulator accu_;

  SensorSnapshot snapshot_{};
  VibrationResult vib_{};
  SensorDiagnostics diag_{};

  bool simulate_ = false;
  float throttle_pct_ = 0.0f;
  float f_rot_hz_ = 0.0f;
  uint32_t last_vib_ms_ = 0;
  uint32_t vib_windows_ = 0;
  uint32_t vib_overruns_ = 0;
  bool running_ = false;
};

}  // namespace wk

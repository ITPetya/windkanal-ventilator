// SPDX-License-Identifier: MIT
// Collects every sensor into one snapshot per control cycle.
// =====================================================================
// Messkette: fuehrt alle Sensoren zu einem SensorSnapshot zusammen
//
// AUSBAUSTUFEN
// Welche Treiber ueberhaupt uebersetzt werden, entscheiden die
// Build-Schalter WK_WITH_HALL, WK_WITH_INA226, WK_WITH_ADXL345 und
// WK_WITH_DS18B20 (platformio.ini). In Stufe 1 ist keiner davon
// gesetzt: Es wird kein I2C gestartet, kein 1-Wire abgefragt und
// nichts vermisst - und genau deshalb auch nichts gemeldet.
//
// AUFTEILUNG AUF ZWEI TAKTE
//   Regeltakt (50 Hz, Core 1, Prio 5): Hall-Drehzahl, INA226, DS18B20
//   Vibrationstask (Core 1, Prio 4):   ADXL345 ueber I2C
//
// Warum die Vibrationstask UNTER der Regelung liegt (frueher darueber):
// Mit SPI war ein Block von 25 Werten in 0,3 ms gelesen - das durfte
// die Regelung unterbrechen. Ueber I2C mit 100 kHz braucht ein
// einzelner Messwert 0,83 ms, ein Block von 16 Werten also rund 14 ms.
// Eine Task mit dieser Laufzeit darf den 20-ms-Regeltakt nicht
// verdraengen, sonst stottert die Regelung. Umgekehrt ist es
// unkritisch: Der FIFO des ADXL345 haelt 32 Werte, bei 800 Hz also
// 40 ms - genug, um auf die Luecken zwischen den Regeltakten zu warten.
//
// Der I2C-Bus wird von zwei Tasks benutzt (ADXL345 aus der
// Vibrationstask, INA226 aus dem Regeltakt). Ein eigener Mutex
// schuetzt ihn. Die Vibrationstask haelt ihn fuer einen ganzen Block
// (bis 14 ms); der Regeltakt wartet darauf hoechstens 2 ms und
// ueberspringt seinen INA226-Zugriff sonst - beim naechsten Takt
// (20 ms spaeter) wird er wiederholt. Laenger zu warten waere
// schaedlich: Der Regeltakt darf nicht um 14 ms verrutschen, und ein
// um 20 ms verspaeteter Spannungswert ist voellig unkritisch.
//
// Im Simulationsbetrieb erzeugt dieselbe Task echte Zeitreihen aus dem
// Modell in Simulation.h; die Auswertung (RMS, Ordnungen, FFT) ist
// dieselbe wie an der Anlage. Das gilt auch in Stufe 1 - dort ist die
// Simulation die einzige Moeglichkeit, die ganze Oberflaeche zu
// bedienen.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

#include "Config.h"
#include "EventLog.h"
#include "Features.h"
#include "SignalAnalysis.h"
#include "Simulation.h"
#include "Types.h"

#if WK_WITH_ADXL345
#include "Adxl345.h"
#endif
#if WK_WITH_DS18B20
#include "Ds18b20.h"
#endif
#if WK_WITH_HALL
#include "HallTacho.h"
#endif
#if WK_WITH_INA226
#include "Ina226.h"
#endif

namespace wk {

struct SensorDiagnostics {
  int build_stage = 0;        ///< WK_STAGE aus der Build-Option
  bool hall_built = false;    ///< Treiber ist einkompiliert
  bool ina_built = false;
  bool adxl_built = false;
  bool ds18b20_built = false;

  bool ina_present = false;   ///< Baustein antwortet
  bool adxl_present = false;
  bool ds18b20_present = false;
  bool simulating = false;

  unsigned i2c_hz = 0;
  uint8_t adxl_address = 0;
  float adxl_odr_hz = 0.0f;
  float adxl_max_aliasfree_rpm = 0.0f;
  bool blade_order_measurable = false;  ///< Schaufelordnung unter Nyquist?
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
  /// Sucht alle Adressen am I2C-Bus ab (Diagnose, Konsole 'b').
  std::string scanI2c();
  /// ADXL345: beide Leseverfahren probieren (Konsole 'a').
  std::string adxlBusTest();
  /// ADXL345: Register und Rohwerte (Konsole 'r').
  std::string adxlRawDump();
  void applyConfig();

  /// Im Regeltakt aufrufen. `throttle_pct` wird nur im
  /// Simulationsbetrieb gebraucht (Streckenmodell).
  void update(uint32_t now_ms, float throttle_pct, float dt_s);

  const SensorSnapshot& snapshot() const { return snapshot_; }
  const VibrationResult& vibration() const { return vib_; }
  const SensorDiagnostics& diagnostics() const { return diag_; }

  bool simulating() const { return simulate_; }
  /// Umschalten im Betrieb (nur im Stillstand sinnvoll; die
  /// Betriebslogik erlaubt es nur dort). Im Simulationsbetrieb liefert
  /// das Modell ALLE Messgroessen, also hebt der Aufrufer (App) die
  /// Ausbaustufe auf Features::all().
  void setSimulate(bool on);

  /// Messgroessen, die jetzt tatsaechlich verfuegbar sind: die
  /// Build-Vorgabe, oder im Simulationsbetrieb alles.
  Features effectiveFeatures() const {
    return simulate_ ? Features::all() : Features::fromBuild();
  }

  /// Spektrum des letzten Fensters fuer die Anzeige.
  bool spectrum(std::vector<float>* out, float* bin_hz);

  /// Wird von der Vibrationstask aufgerufen (public, damit die
  /// Task-Funktion ausserhalb der Klasse liegen kann).
  void vibrationTaskBody();

 private:
  std::size_t readVibrationBlock(float f_rot_hz);

  Config* cfg_ = nullptr;
  EventLog* log_ = nullptr;

#if WK_WITH_HALL
  HallTacho hall_;
#endif
#if WK_WITH_INA226
  Ina226 ina_;
#endif
#if WK_WITH_ADXL345
  Adxl345 adxl_;
#endif
#if WK_WITH_DS18B20
  Ds18b20 ds_;
#endif
  Simulation sim_;
  VibrationAccumulator accu_;

  SensorSnapshot snapshot_{};
  VibrationResult vib_{};
  SensorDiagnostics diag_{};

  bool simulate_ = false;
  float throttle_pct_ = 0.0f;
  float f_rot_hz_ = 0.0f;
  uint32_t last_vib_ms_ = 0;
  uint32_t last_ina_ms_ = 0;
  uint32_t vib_windows_ = 0;
  uint32_t vib_overruns_ = 0;
  bool running_ = false;
};

}  // namespace wk

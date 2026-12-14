// SPDX-License-Identifier: MIT
// Simulated fan, so the firmware runs and is testable without hardware.
// =====================================================================
// Simulationsbetrieb ohne Hardware
//
// Zweck: Die gesamte Weboberflaeche, die Zustandsmaschine, der
// Resonanzlauf und die Abschaltungen lassen sich auf einem nackten
// ESP32 (oder dem Entwicklungsboard auf dem Schreibtisch) ohne
// Motor, Netzteil und Sensoren ausprobieren. Einschalten ueber
// `sensors.simulate` in der Konfiguration oder den Schalter in der
// Oberflaeche; der Zustand wird dort deutlich angezeigt
// (kWarnSimulation).
//
// Modell:
//  * Drehzahl: PT1 mit K = 76,8 (1/min)/% und tau = 0,27 s, dazu ein
//    Totband von 3 % Gas (Anlaufsperre des Reglers).
//    Herleitung: docs/Auslegungsbericht.md Abschnitt 13.
//  * Strom: P_el = dp*Q/(eta) ~ n^3; 6,1 A bei 5500 1/min und 24 V
//    (Auslegungsbericht Abschnitt 8), plus Leerlaufanteil.
//  * Temperatur: PT1 auf eine Beharrungstemperatur, die mit der
//    Verlustleistung steigt (25 C + 45 C bei Nennlast, tau = 180 s).
//  * Vibration: Grundrauschen 0,04 g, Unwuchtanteil ~ n^2 (Fliehkraft),
//    dazu zwei kuenstliche Resonanzen (Standard 2900 und 4700 1/min)
//    als Vergroesserungsfunktionen eines Einmassenschwingers - damit
//    der Resonanzlauf etwas zu finden hat und sein Ergebnis pruefbar
//    ist. Die Guete ist mit 8 bzw. 10 bewusst niedrig gewaehlt
//    (Kunststoffbauteile): Halbwertsbreite 362 bzw. 470 1/min, also mit
//    100 1/min Schrittweite sicher auflösbar.
//  * Erzeugt echte Zeitreihen der drei Achsen mit Drehfrequenz und
//    9-facher Drehfrequenz, sodass dieselbe Ordnungsanalyse wie an der
//    echten Anlage laeuft (kein Vortaeuschen von Ergebniswerten).
// =====================================================================
#pragma once

#include <cstddef>
#include <cstdint>

namespace wk {

struct SimulationConfig {
  float gain_rpm_per_pct = 76.8f;
  float tau_s = 0.27f;
  float dead_band_pct = 3.0f;
  float supply_v = 24.0f;
  float current_at_nominal_a = 6.1f;
  float n_nominal_rpm = 5500.0f;
  float noise_g = 0.04f;
  float unbalance_g_at_nominal = 0.12f;
  float blade_g_at_nominal = 0.05f;
  float resonance1_rpm = 2900.0f;
  float resonance1_gain = 6.0f;    ///< Vergroesserung im Scheitel
  float resonance1_q = 8.0f;       ///< Guete -> Halbwertsbreite n_res/Q
  float resonance2_rpm = 4700.0f;
  float resonance2_gain = 4.0f;
  float resonance2_q = 10.0f;
  float temp_ambient_c = 25.0f;
  float temp_rise_at_nominal_c = 45.0f;
  float temp_tau_s = 180.0f;
  int blade_count = 9;
};

class Simulation {
 public:
  void configure(const SimulationConfig& cfg) { cfg_ = cfg; }
  const SimulationConfig& config() const { return cfg_; }
  void reset();

  /// Einen Zeitschritt rechnen. `throttle_pct` ist der Stellwert, den
  /// die Steuerung ausgegeben hat.
  void step(float throttle_pct, float dt_s);

  float rpm() const { return n_rpm_; }
  float voltage_v() const;
  float current_a() const { return current_a_; }
  float power_w() const { return voltage_v() * current_a_; }
  float temp_c() const { return temp_c_; }

  /// Erzeugt `n` Abtastwerte der drei Achsen fuer die Vibration, als
  /// waeren sie vom ADXL345 gekommen (einschliesslich Erdbeschleunigung
  /// in z und Rauschen).
  void fillVibration(float* ax, float* ay, float* az, std::size_t n,
                     float fs_hz);

  /// Verstaerkungsfaktor der Resonanzkurven bei der aktuellen Drehzahl
  /// (nur fuer die Anzeige/Pruefung).
  float resonanceFactor() const;

 private:
  SimulationConfig cfg_{};
  float n_rpm_ = 0.0f;
  float current_a_ = 0.0f;
  float temp_c_ = 25.0f;
  double phase_rot_ = 0.0;
  double phase_blade_ = 0.0;
  uint32_t rng_ = 0x12345678u;

  float noise();
};

}  // namespace wk

// SPDX-License-Identifier: MIT
// Simulated fan, so the firmware runs and is testable without hardware.
#include "Simulation.h"

#include <algorithm>
#include <cmath>

namespace wk {
namespace {
constexpr double kTwoPi = 6.283185307179586;

/// Resonanzkurve eines Einmassenschwingers.
///
///   mag(r) = 1 / sqrt((1 - r^2)^2 + (r/Q)^2)     mit r = n / n_res
///
/// Das ist die Vergroesserungsfunktion mit Daempfungsmass
/// zeta = 1/(2Q); bei r = 1 wird mag = Q. Auf den Scheitelwert
/// normiert und mit `gain` skaliert ergibt sich ein Faktor, der bei
/// n << n_res gegen 1 geht und im Scheitel genau `gain` erreicht.
/// Die Halbwertsbreite betraegt n_res/Q - mit Q = 8 bei 2900 1/min
/// also 362 1/min, was ein Resonanzlauf mit 100 1/min Schrittweite
/// sicher auflöst. Fuer die Kunststoffbauteile (SLS-PA12, FDM-PETG)
/// dieses Laufrads ist eine so starke Daempfung realistisch; ein
/// Stahlrotor haette Q = 100 und mehr und waere mit 100 1/min
/// Schrittweite gar nicht zu finden.
float resonanceCurve(float n, float n_res, float gain, float q) {
  if (n_res <= 0.0f || q <= 0.5f) return 1.0f;
  const float r = n / n_res;
  const float a = 1.0f - r * r;
  const float b = r / q;
  const float denom = std::sqrt(a * a + b * b);
  if (denom < 1e-6f) return gain;
  const float mag = 1.0f / denom;   // 1 bei n << n_res, Q im Scheitel
  // Auf [1, gain] abbilden: mag = 1 -> 1, mag = Q -> gain.
  const float shaped = (mag - 1.0f) / (q - 1.0f);
  return 1.0f + (gain - 1.0f) * std::min(std::max(shaped, 0.0f), 1.0f);
}
}  // namespace

void Simulation::reset() {
  n_rpm_ = 0.0f;
  current_a_ = 0.0f;
  temp_c_ = cfg_.temp_ambient_c;
  phase_rot_ = 0.0;
  phase_blade_ = 0.0;
}

float Simulation::noise() {
  // Xorshift32 - schnell und ohne Abhaengigkeiten
  rng_ ^= rng_ << 13;
  rng_ ^= rng_ >> 17;
  rng_ ^= rng_ << 5;
  // gleichverteilt in [-1, 1)
  return static_cast<float>(static_cast<int32_t>(rng_)) / 2147483648.0f;
}

void Simulation::step(float throttle_pct, float dt_s) {
  if (!(dt_s > 0.0f)) return;
  const float u = (throttle_pct <= cfg_.dead_band_pct) ? 0.0f : throttle_pct;
  const float n_target = cfg_.gain_rpm_per_pct * u;
  n_rpm_ += (n_target - n_rpm_) * dt_s / std::max(cfg_.tau_s, 1e-3f);
  if (n_rpm_ < 0.0f) n_rpm_ = 0.0f;

  // Strom: Leerlaufanteil + Luefterlast ~ n^3
  const float f = (cfg_.n_nominal_rpm > 0.0f) ? n_rpm_ / cfg_.n_nominal_rpm : 0.0f;
  const float i_load = cfg_.current_at_nominal_a * f * f * f;
  const float i_idle = (n_rpm_ > 50.0f) ? 0.25f : 0.0f;
  current_a_ = i_idle + i_load;

  // Temperatur: Beharrungswert steigt mit der Verlustleistung
  const float t_final =
      cfg_.temp_ambient_c + cfg_.temp_rise_at_nominal_c * f * f;
  temp_c_ += (t_final - temp_c_) * dt_s / std::max(cfg_.temp_tau_s, 1e-3f);
}

float Simulation::voltage_v() const {
  // Leichter Einbruch unter Last (Netzteil + Leitung, ca. 40 mOhm)
  return cfg_.supply_v - 0.04f * current_a_;
}

float Simulation::resonanceFactor() const {
  const float a = resonanceCurve(n_rpm_, cfg_.resonance1_rpm,
                                 cfg_.resonance1_gain, cfg_.resonance1_q);
  const float b = resonanceCurve(n_rpm_, cfg_.resonance2_rpm,
                                 cfg_.resonance2_gain, cfg_.resonance2_q);
  return std::max(a, b);
}

void Simulation::fillVibration(float* ax, float* ay, float* az, std::size_t n,
                               float fs_hz) {
  if (!(fs_hz > 0.0f)) return;
  const float f_rot = n_rpm_ / 60.0f;
  const float factor = resonanceFactor();
  const float f = (cfg_.n_nominal_rpm > 0.0f) ? n_rpm_ / cfg_.n_nominal_rpm : 0.0f;

  // Unwucht waechst mit n^2 (Fliehkraft), Schaufelanteil ebenfalls
  const float amp_rot = cfg_.unbalance_g_at_nominal * f * f * factor;
  const float amp_blade = cfg_.blade_g_at_nominal * f * f * factor;

  const double d_rot = kTwoPi * static_cast<double>(f_rot) / fs_hz;
  const double d_blade = d_rot * cfg_.blade_count;

  for (std::size_t i = 0; i < n; ++i) {
    phase_rot_ += d_rot;
    phase_blade_ += d_blade;
    if (phase_rot_ > kTwoPi) phase_rot_ -= kTwoPi;
    if (phase_blade_ > kTwoPi) phase_blade_ -= kTwoPi;

    const float rot = amp_rot * static_cast<float>(std::sin(phase_rot_));
    const float blade = amp_blade * static_cast<float>(std::sin(phase_blade_));
    const float nx = cfg_.noise_g * noise();
    const float ny = cfg_.noise_g * noise();
    const float nz = cfg_.noise_g * noise();

    // x, y radial (Unwucht wirkt dort, 90 Grad versetzt),
    // z axial (Schaufelanteil + Erdbeschleunigung)
    if (ax != nullptr) ax[i] = rot + 0.3f * blade + nx;
    if (ay != nullptr) {
      ay[i] = amp_rot * static_cast<float>(std::cos(phase_rot_)) * 0.7f + ny;
    }
    if (az != nullptr) az[i] = 1.0f + blade + nz;
  }
}

}  // namespace wk

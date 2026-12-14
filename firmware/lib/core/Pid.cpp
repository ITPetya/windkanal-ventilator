// SPDX-License-Identifier: MIT
// PID controller for closed-loop speed control (stage 2).
#include "Pid.h"

#include <algorithm>
#include <cmath>

namespace wk {

void Pid::reset(float integrator_preset) {
  integ_ = integrator_preset;
  prev_meas_ = 0.0f;
  have_prev_ = false;
  d_state_ = 0.0f;
  last_ = PidTerms{};
}

float Pid::feedForward(float n_set_rpm) const {
  if (!cfg_.feed_forward) return 0.0f;
  const float denom = cfg_.motor_kv * cfg_.supply_v;
  if (denom <= 1.0f) return 0.0f;
  return cfg_.ff_scale * 100.0f * n_set_rpm / denom;
}

PidTerms Pid::update(float n_set_rpm, float n_act_rpm, float dt, float out_min,
                     float out_max) {
  PidTerms t;
  if (!(dt > 0.0f) || !std::isfinite(dt)) {
    t = last_;
    return t;
  }
  if (!std::isfinite(n_act_rpm)) n_act_rpm = n_set_rpm;

  const float e = n_set_rpm - n_act_rpm;

  t.ff = feedForward(n_set_rpm);
  t.p = cfg_.kp * e;

  // --- D-Anteil auf den gefilterten Istwert ---------------------------
  if (cfg_.kd != 0.0f) {
    float dmeas = 0.0f;
    if (have_prev_) dmeas = (n_act_rpm - prev_meas_) / dt;
    const float tau = std::max(cfg_.d_filter_tau_s, 0.0f);
    const float alpha = (tau > 0.0f) ? dt / (tau + dt) : 1.0f;
    d_state_ += (dmeas - d_state_) * alpha;
    t.d = -cfg_.kd * d_state_;
  } else {
    d_state_ = 0.0f;
    t.d = 0.0f;
  }
  prev_meas_ = n_act_rpm;
  have_prev_ = true;

  // --- I-Anteil mit Anti-Windup ---------------------------------------
  // Verfahren: Ruecksetzen auf die Begrenzungskante (Back-Calculation).
  // i_hi bzw. i_lo ist der Integratorwert, bei dem der Ausgang GENAU auf
  // der Stellgrenze liegt. Der Integrator darf bis dorthin wachsen, aber
  // nicht darueber hinaus. Mit max(integ_, i_hi) bzw. min(integ_, i_lo)
  // wird er zugleich nicht vom P- oder Vorsteueranteil zurueckgedrueckt:
  // ein grosser P-Anteil soll den ueber die Zeit aufgebauten I-Anteil
  // nicht loeschen.
  //
  // Eine blosse "bedingte Integration" (Schritt ganz verwerfen, wenn er
  // in die Begrenzung fuehrt) waere einfacher, laesst den Ausgang aber um
  // bis zu Ki*e*dt unter der Stellgrenze haengen - bei den Startwerten
  // sind das 3,1 % Gas, die im Anlauf fehlen wuerden.
  const float span = out_max - out_min;
  const float i_limit = (span > 0.0f) ? span : 0.0f;
  const float without_i = t.ff + t.p + t.d;
  float candidate = integ_;
  if (cfg_.ki != 0.0f) {
    candidate = integ_ + cfg_.ki * e * dt;
    const float i_hi = out_max - without_i;
    const float i_lo = out_min - without_i;
    if (candidate > integ_ && candidate > i_hi) {
      candidate = std::max(integ_, i_hi);
    } else if (candidate < integ_ && candidate < i_lo) {
      candidate = std::min(integ_, i_lo);
    }
    candidate = std::min(std::max(candidate, -i_limit), i_limit);
  }
  integ_ = candidate;
  t.i = integ_;

  t.out_unclamped = without_i + t.i;
  t.out = std::min(std::max(t.out_unclamped, out_min), out_max);
  // "In der Begrenzung" heisst: der Stellwert liegt auf einer Grenze.
  // Nicht "out != out_unclamped" - durch das Anti-Windup oben trifft der
  // Ausgang die Grenze genau, ohne abgeschnitten zu werden.
  const float kEdge = 1e-4f;
  t.saturated = (t.out >= out_max - kEdge) || (t.out <= out_min + kEdge);

  last_ = t;
  return t;
}

}  // namespace wk

// SPDX-License-Identifier: MIT
// Rate limiter: no step change ever reaches the motor.
#include "RampLimiter.h"

#include <cmath>

namespace wk {

float RampLimiter::update(float target, float dt, float rate_override) {
  if (!(dt > 0.0f) || !std::isfinite(dt) || !std::isfinite(target)) return value_;

  const bool going_up = target > value_;
  float rate = going_up ? rate_up_ : rate_down_;
  if (rate_override > 0.0f) rate = rate_override;
  if (!(rate > 0.0f)) return value_;  // Steigung 0 => Wert bleibt stehen

  const float step = rate * dt;
  if (std::fabs(target - value_) <= step) {
    value_ = target;
  } else {
    value_ += going_up ? step : -step;
  }
  return value_;
}

bool RampLimiter::atTarget(float target, float tol) const {
  return std::fabs(target - value_) <= tol;
}

}  // namespace wk

// SPDX-License-Identifier: MIT
// Measured throttle/speed curve and the ESC dead band.
#include "ThrottleCurve.h"

#include <cmath>

namespace wk {

void ThrottleCurve::setDefaults() {
  count_ = 0;
  // Nur die beiden Punkte, die als gesichert gelten (Messung
  // 14. Dezember 2026, ohne Laufrad).
  add(35.0f, 2400.0f);
  add(71.5f, 5421.0f);
}

bool ThrottleCurve::add(float pct, float rpm) {
  if (count_ >= kMaxPoints) return false;
  if (!std::isfinite(pct) || !std::isfinite(rpm)) return false;
  if (pct < 0.0f || pct > 100.0f || rpm < 0.0f) return false;

  // Einfuegeposition suchen; doppelte Gasstellungen abweisen.
  std::size_t i = 0;
  while (i < count_ && pts_[i].pct < pct) ++i;
  if (i < count_ && std::fabs(pts_[i].pct - pct) < 1e-3f) return false;

  for (std::size_t k = count_; k > i; --k) pts_[k] = pts_[k - 1];
  pts_[i] = CurvePoint{pct, rpm};
  ++count_;
  return true;
}

float ThrottleCurve::rpmAt(float pct, float min_run_pct) const {
  if (!std::isfinite(pct)) return 0.0f;
  // Unter dem Mindestgas steht der Motor - das ist keine Interpolation,
  // sondern eine Messung.
  if (pct < min_run_pct) return 0.0f;
  if (count_ == 0) return 0.0f;
  if (count_ == 1) return pts_[0].rpm;

  // Ausserhalb: mit der Steigung des Randabschnitts verlaengern. Das
  // ist genau die Hochrechnung, die bei 100 % auf rund 7800 1/min
  // fuehrt - sie soll sichtbar sein, nicht abgeschnitten.
  if (pct <= pts_[0].pct) {
    const float m = (pts_[1].rpm - pts_[0].rpm) / (pts_[1].pct - pts_[0].pct);
    const float v = pts_[0].rpm + m * (pct - pts_[0].pct);
    return (v > 0.0f) ? v : 0.0f;
  }
  const std::size_t last = count_ - 1;
  if (pct >= pts_[last].pct) {
    const float m = (pts_[last].rpm - pts_[last - 1].rpm) /
                    (pts_[last].pct - pts_[last - 1].pct);
    const float v = pts_[last].rpm + m * (pct - pts_[last].pct);
    return (v > 0.0f) ? v : 0.0f;
  }

  for (std::size_t i = 0; i + 1 < count_; ++i) {
    if (pct >= pts_[i].pct && pct <= pts_[i + 1].pct) {
      const float span = pts_[i + 1].pct - pts_[i].pct;
      if (span <= 0.0f) return pts_[i].rpm;
      const float f = (pct - pts_[i].pct) / span;
      const float v = pts_[i].rpm + f * (pts_[i + 1].rpm - pts_[i].rpm);
      return (v > 0.0f) ? v : 0.0f;
    }
  }
  return 0.0f;
}

float ThrottleCurve::pctFor(float rpm) const {
  if (!usable() || !std::isfinite(rpm)) return 0.0f;
  const std::size_t last = count_ - 1;

  if (rpm <= pts_[0].rpm) {
    const float m = (pts_[1].rpm - pts_[0].rpm) / (pts_[1].pct - pts_[0].pct);
    if (std::fabs(m) < 1e-6f) return pts_[0].pct;
    const float v = pts_[0].pct + (rpm - pts_[0].rpm) / m;
    return (v > 0.0f) ? v : 0.0f;
  }
  if (rpm >= pts_[last].rpm) {
    const float m = (pts_[last].rpm - pts_[last - 1].rpm) /
                    (pts_[last].pct - pts_[last - 1].pct);
    if (std::fabs(m) < 1e-6f) return pts_[last].pct;
    return pts_[last].pct + (rpm - pts_[last].rpm) / m;
  }
  for (std::size_t i = 0; i + 1 < count_; ++i) {
    if (rpm >= pts_[i].rpm && rpm <= pts_[i + 1].rpm) {
      const float span = pts_[i + 1].rpm - pts_[i].rpm;
      if (span <= 0.0f) return pts_[i].pct;
      const float f = (rpm - pts_[i].rpm) / span;
      return pts_[i].pct + f * (pts_[i + 1].pct - pts_[i].pct);
    }
  }
  return pts_[last].pct;
}

float applyThrottleDeadBand(float ramp_pct, float min_run_pct) {
  if (!std::isfinite(ramp_pct) || ramp_pct <= 0.0f) return 0.0f;
  if (min_run_pct <= 0.0f) return ramp_pct;
  return (ramp_pct < min_run_pct) ? 0.0f : ramp_pct;
}

}  // namespace wk

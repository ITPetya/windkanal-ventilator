// SPDX-License-Identifier: MIT
// Resonance measurement run and its evaluation.
#include "Resonance.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "SignalAnalysis.h"

namespace wk {

const char* toString(SweepPhase p) {
  switch (p) {
    case SweepPhase::Idle: return "idle";
    case SweepPhase::Approach: return "approach";
    case SweepPhase::Settle: return "settle";
    case SweepPhase::Measure: return "measure";
    case SweepPhase::Done: return "done";
    case SweepPhase::Aborted: return "aborted";
  }
  return "?";
}

void ResonanceSweep::reset() {
  phase_ = SweepPhase::Idle;
  plan_.clear();
  results_.clear();
  index_ = 0;
  setpoint_ = 0.0f;
  abort_reason_.clear();
}

bool ResonanceSweep::begin(uint32_t t_ms, float n_from, float n_to) {
  const float from = (n_from > 0.0f) ? n_from : cfg_.n_from_rpm;
  const float to = (n_to > 0.0f) ? n_to : cfg_.n_to_rpm;
  const float step = cfg_.n_step_rpm;
  if (!(step > 0.0f) || !(to > from)) return false;

  reset();
  for (float n = from; n <= to + 0.5f; n += step) plan_.push_back(n);
  if (plan_.empty()) return false;
  // Der Endpunkt soll immer dabei sein, auch wenn er nicht auf das
  // Raster faellt.
  if (plan_.back() < to - 0.5f) plan_.push_back(to);

  index_ = 0;
  setpoint_ = plan_[0];
  toPhase(SweepPhase::Approach, t_ms);
  return true;
}

void ResonanceSweep::abort(const std::string& why, uint32_t t_ms) {
  if (phase_ == SweepPhase::Done || phase_ == SweepPhase::Aborted) return;
  abort_reason_ = why;
  toPhase(SweepPhase::Aborted, t_ms);
}

void ResonanceSweep::toPhase(SweepPhase p, uint32_t t_ms) {
  phase_ = p;
  phase_started_ms_ = t_ms;
}

float ResonanceSweep::progress() const {
  if (plan_.empty()) return 0.0f;
  if (phase_ == SweepPhase::Done) return 1.0f;
  return static_cast<float>(index_) / static_cast<float>(plan_.size());
}

SweepTick ResonanceSweep::tick(uint32_t t_ms, float n_act_rpm, bool n_valid) {
  SweepTick out;
  if (!active()) return out;

  const uint32_t elapsed = t_ms - phase_started_ms_;

  switch (phase_) {
    case SweepPhase::Approach: {
      const bool reached =
          n_valid && std::fabs(n_act_rpm - setpoint_) <= kReachedTolRpm;
      if (reached) {
        toPhase(SweepPhase::Settle, t_ms);
      } else if (elapsed > kApproachTimeoutMs) {
        // Stufe nicht erreichbar: ueberspringen statt den Lauf
        // abzubrechen. Das passiert z. B., wenn die Stellgrenze
        // erreicht ist.
        ResonanceStep skipped;
        skipped.n_set_rpm = setpoint_;
        skipped.n_act_rpm = n_valid ? n_act_rpm : 0.0f;
        skipped.reason = "nicht erreicht";
        completeStep(skipped, t_ms);
        out.finished = (phase_ == SweepPhase::Done);
      }
      break;
    }
    case SweepPhase::Settle:
      if (elapsed >= cfg_.settle_ms) {
        toPhase(SweepPhase::Measure, t_ms);
        out.begin_measure = true;
      }
      break;
    case SweepPhase::Measure:
      if (elapsed >= cfg_.measure_ms) {
        out.end_measure = true;
      }
      break;
    default:
      break;
  }
  return out;
}

void ResonanceSweep::completeStep(const ResonanceStep& step, uint32_t t_ms) {
  if (phase_ == SweepPhase::Done || phase_ == SweepPhase::Aborted) return;
  results_.push_back(step);
  ++index_;
  if (index_ >= plan_.size()) {
    setpoint_ = 0.0f;
    toPhase(SweepPhase::Done, t_ms);
    return;
  }
  setpoint_ = plan_[index_];
  toPhase(SweepPhase::Approach, t_ms);
}

// ---------------------------------------------------------------------
// Auswertung
// ---------------------------------------------------------------------

namespace {

std::string f2(float v, int digits = 3) {
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.*f", digits, static_cast<double>(v));
  return buf;
}

std::string f0(float v) {
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.0f", static_cast<double>(v));
  return buf;
}

bool exceeds(float value, float baseline, float factor, float absolute) {
  return (value > factor * baseline) && (value > baseline + absolute);
}

/// Gleitender Median ueber +-`half` Nachbarn. An den Raendern wird das
/// Fenster einseitig beschnitten - fuer einen Median unkritisch.
std::vector<float> movingMedian(const std::vector<float>& x, int half) {
  std::vector<float> out(x.size(), 0.0f);
  if (x.empty()) return out;
  if (half < 1) half = 1;
  for (std::size_t i = 0; i < x.size(); ++i) {
    const std::size_t lo =
        (i > static_cast<std::size_t>(half)) ? i - static_cast<std::size_t>(half) : 0;
    const std::size_t hi =
        std::min(x.size() - 1, i + static_cast<std::size_t>(half));
    out[i] = median(std::vector<float>(x.begin() + static_cast<long>(lo),
                                       x.begin() + static_cast<long>(hi) + 1));
  }
  return out;
}

}  // namespace

ResonanceAnalysis analyseResonance(const std::vector<ResonanceStep>& steps,
                                   const ResonanceConfig& cfg) {
  ResonanceAnalysis a;
  a.steps = steps;
  if (steps.empty()) return a;

  // Uebersprungene Stufen (nicht erreichbar) bleiben aussen vor: sie
  // haetten als Nullwerte die Grundlinie verfaelscht.
  std::vector<std::size_t> idx;
  std::vector<float> rms, o1, ob;
  for (std::size_t i = 0; i < steps.size(); ++i) {
    const ResonanceStep& s = steps[i];
    if (!s.reason.empty() && s.vib_rms_g <= 0.0f) continue;
    idx.push_back(i);
    rms.push_back(s.vib_rms_g);
    o1.push_back(s.order1_g);
    ob.push_back(s.order_blade_g);
  }
  if (rms.empty()) return a;

  // Median ueber den ganzen Lauf - nur fuer die Anzeige.
  a.baseline_rms_g = median(rms);
  a.baseline_order1_g = median(o1);
  a.baseline_blade_g = median(ob);

  // Bewertungsgrundlage: gleitender Median (s. Erlaeuterung im Header).
  const int win = cfg.baseline_window_steps;
  const std::vector<float> base_rms = movingMedian(rms, win);
  const std::vector<float> base_o1 = movingMedian(o1, win);
  const std::vector<float> base_ob = movingMedian(ob, win);

  for (std::size_t k = 0; k < idx.size(); ++k) {
    ResonanceStep& s = a.steps[idx[k]];
    s.flagged = false;
    s.reason.clear();
    s.baseline_g = base_rms[k];
    if (exceeds(s.vib_rms_g, base_rms[k], cfg.detect_factor, cfg.detect_abs_g)) {
      s.flagged = true;
      s.reason = "RMS " + f2(s.vib_rms_g) + " g (Grundlinie " +
                 f2(base_rms[k]) + " g)";
    }
    if (cfg.include_order_criterion) {
      if (exceeds(s.order1_g, base_o1[k], cfg.detect_factor, cfg.detect_abs_g)) {
        s.flagged = true;
        s.reason += (s.reason.empty() ? "" : ", ");
        s.reason += "1. Ordnung " + f2(s.order1_g) + " g";
      }
      if (exceeds(s.order_blade_g, base_ob[k], cfg.detect_factor,
                  cfg.detect_abs_g)) {
        s.flagged = true;
        s.reason += (s.reason.empty() ? "" : ", ");
        s.reason += "Schaufelordnung " + f2(s.order_blade_g) + " g";
      }
    }
  }

  // --- benachbarte auffaellige Stufen zu Baendern zusammenfassen ------
  const float half_step = 0.5f * cfg.n_step_rpm;
  std::size_t i = 0;
  while (i < a.steps.size()) {
    if (!a.steps[i].flagged) {
      ++i;
      continue;
    }
    std::size_t j = i;
    float worst = a.steps[i].vib_rms_g;
    while (j + 1 < a.steps.size() && a.steps[j + 1].flagged) {
      ++j;
      worst = std::max(worst, a.steps[j].vib_rms_g);
    }
    const float lo = std::max(0.0f, a.steps[i].n_set_rpm - half_step -
                                        cfg.band_margin_rpm);
    const float hi = a.steps[j].n_set_rpm + half_step + cfg.band_margin_rpm;
    a.bands.add(lo, hi, true,
                "Resonanz " + f0(a.steps[i].n_set_rpm) + "-" +
                    f0(a.steps[j].n_set_rpm) + " 1/min, max " + f2(worst) + " g");
    i = j + 1;
  }
  return a;
}

}  // namespace wk

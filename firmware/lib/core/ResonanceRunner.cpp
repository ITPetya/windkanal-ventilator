// SPDX-License-Identifier: MIT
// Driving a resonance run step by step.
#include "ResonanceRunner.h"

#include <algorithm>
#include <cstdio>

namespace wk {
namespace {
std::string f0(float v) {
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.0f", static_cast<double>(v));
  return buf;
}
std::string f3(float v) {
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.3f", static_cast<double>(v));
  return buf;
}
}  // namespace

ResonanceRunner::ResonanceRunner(FanController& controller, Config& config,
                                 EventLog& log)
    : ctrl_(controller), cfg_(config), log_(log) {}

void ResonanceRunner::resetAccumulator() {
  samples_ = 0;
  sum_rms_ = sum_o1_ = sum_ob_ = sum_i_ = sum_p_ = sum_t_ = sum_u_ = sum_n_ = 0.0;
  peak_ = 0.0f;
}

CommandResult ResonanceRunner::start(uint32_t t_ms, float n_from, float n_to) {
  if (sweep_.active()) return CommandResult::reject("Resonanzlauf laeuft schon");

  const CommandResult begin = ctrl_.beginSweep(t_ms);
  if (!begin.ok) return begin;

  sweep_.configure(cfg_.resonance);
  if (!sweep_.begin(t_ms, n_from, n_to)) {
    ctrl_.endSweep(t_ms);
    return CommandResult::reject("Drehzahlbereich des Laufs ist unsinnig");
  }
  has_result_ = false;
  measuring_ = false;
  analysis_ = ResonanceAnalysis{};
  resetAccumulator();

  ctrl_.setSweepSetpoint(sweep_.setpointRpm());
  const CommandResult st = ctrl_.start(t_ms);
  if (!st.ok) {
    sweep_.reset();
    ctrl_.endSweep(t_ms);
    return st;
  }
  log_.info("sweep.plan",
            "Resonanzlauf: " + std::to_string(sweep_.stepCount()) + " Stufen von " +
                f0(sweep_.plan().front()) + " bis " + f0(sweep_.plan().back()) +
                " 1/min, je " + std::to_string(cfg_.resonance.settle_ms) +
                " ms beruhigen und " + std::to_string(cfg_.resonance.measure_ms) +
                " ms messen",
            t_ms);
  return CommandResult::accept();
}

void ResonanceRunner::abort(const std::string& why, uint32_t t_ms) {
  if (!sweep_.active()) return;
  sweep_.abort(why, t_ms);
  measuring_ = false;
  log_.warn("sweep.abort", "Resonanzlauf abgebrochen: " + why, t_ms);
  ctrl_.endSweep(t_ms);
  ctrl_.stop(t_ms);
  // Auch ein abgebrochener Lauf wird ausgewertet - die bis dahin
  // gemessenen Stufen sind brauchbar.
  if (!sweep_.results().empty()) {
    analysis_ = analyseResonance(sweep_.results(), cfg_.resonance);
    has_result_ = true;
  }
}

void ResonanceRunner::finish(uint32_t t_ms) {
  analysis_ = analyseResonance(sweep_.results(), cfg_.resonance);
  has_result_ = true;
  ctrl_.endSweep(t_ms);
  ctrl_.stop(t_ms);
  log_.info("sweep.result",
            "Resonanzlauf fertig: Grundlinie " + f3(analysis_.baseline_rms_g) +
                " g, " + std::to_string(analysis_.bands.size()) +
                " auffaellige Bereiche gefunden",
            t_ms);
  for (const BlockedRange& b : analysis_.bands.all()) {
    log_.warn("sweep.band",
              "Vorschlag Sperrbereich " + f0(b.lo_rpm) + "-" + f0(b.hi_rpm) +
                  " 1/min (" + b.label + ")",
              t_ms);
  }
}

void ResonanceRunner::update(uint32_t t_ms, const SensorSnapshot& sensors,
                             const ControllerStatus& status) {
  if (!sweep_.active()) return;

  // Ein Fehler der Anlage beendet den Lauf in jedem Fall.
  if (status.state == FanState::Fault || status.state == FanState::Stopping) {
    abort("Anlage hat abgeschaltet (" + std::string(faultText(status.fault.code)) +
              ")",
          t_ms);
    return;
  }

  // Eigene, niedrigere Abbruchschwelle des Laufs: Der Lauf soll enden,
  // bevor die Anlage abschaltet, damit die Messreihe erhalten bleibt
  // und der Rotor geregelt heruntergefahren wird.
  if (sensors.vib_valid && sensors.vib_rms_g > cfg_.resonance.abort_vib_g) {
    abort("Vibration " + f3(sensors.vib_rms_g) + " g ueber der Abbruchschwelle " +
              f3(cfg_.resonance.abort_vib_g) + " g",
          t_ms);
    return;
  }

  ctrl_.setSweepSetpoint(sweep_.setpointRpm());

  const SweepTick tick =
      sweep_.tick(t_ms, sensors.n_rpm, sensors.n_valid);

  if (tick.begin_measure) {
    measuring_ = true;
    resetAccumulator();
  }

  if (measuring_) {
    ++samples_;
    sum_rms_ += sensors.vib_rms_g;
    sum_o1_ += sensors.vib_order1_g;
    sum_ob_ += sensors.vib_order9_g;
    sum_i_ += sensors.current_a;
    sum_p_ += sensors.power_w;
    sum_t_ += sensors.temp_c;
    sum_u_ += status.throttle_pct;
    sum_n_ += sensors.n_rpm;
    peak_ = std::max(peak_, sensors.vib_peak_g);
  }

  if (tick.end_measure) {
    measuring_ = false;
    ResonanceStep step;
    step.n_set_rpm = sweep_.setpointRpm();
    const double k = (samples_ > 0) ? 1.0 / samples_ : 0.0;
    step.n_act_rpm = static_cast<float>(sum_n_ * k);
    step.vib_rms_g = static_cast<float>(sum_rms_ * k);
    step.vib_peak_g = peak_;
    step.order1_g = static_cast<float>(sum_o1_ * k);
    step.order_blade_g = static_cast<float>(sum_ob_ * k);
    step.current_a = static_cast<float>(sum_i_ * k);
    step.power_w = static_cast<float>(sum_p_ * k);
    step.temp_c = static_cast<float>(sum_t_ * k);
    step.throttle_pct = static_cast<float>(sum_u_ * k);
    sweep_.completeStep(step, t_ms);
    resetAccumulator();

    if (sweep_.phase() == SweepPhase::Done) {
      finish(t_ms);
    } else {
      ctrl_.setSweepSetpoint(sweep_.setpointRpm());
    }
    return;
  }

  // Eine uebersprungene Stufe kann den Lauf im tick() beendet haben.
  if (sweep_.phase() == SweepPhase::Done) finish(t_ms);
}

CommandResult ResonanceRunner::applyResult(bool replace_automatic,
                                           uint32_t t_ms) {
  if (!has_result_) return CommandResult::reject("kein Ergebnis vorhanden");
  if (replace_automatic) cfg_.blocked.clearAutomatic();
  const std::size_t before = cfg_.blocked.size();
  cfg_.blocked.merge(analysis_.bands);
  cfg_.blocked.sanitize();
  ctrl_.applyConfig();
  log_.info("sweep.apply",
            "Ergebnis uebernommen: " + std::to_string(before) + " -> " +
                std::to_string(cfg_.blocked.size()) + " Sperrbereiche",
            t_ms);
  return CommandResult::accept();
}

}  // namespace wk

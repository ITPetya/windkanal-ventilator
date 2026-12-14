// SPDX-License-Identifier: MIT
// The state machine that drives the fan: ramps, limits, faults.
#include "FanController.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

namespace wk {

namespace {

/// Drehzahlbegrenzer der Betriebsart Gasvorgabe.
///
/// In dieser Betriebsart gibt der Bediener das Gas direkt vor; bei 90 %
/// wuerde der Motor rund 6900 1/min erreichen und damit die
/// Ueberdrehzahlabschaltung ausloesen. Statt abzuschalten begrenzt die
/// Firmware weich auf n_limit. Drei Massnahmen zusammen, weil keine
/// allein reicht:
///   1. Die Gasrampe wird angehalten, solange die Drehzahl ueber der
///      Grenze liegt (sie darf nur noch fallen). Ohne das arbeitet der
///      Begrenzer gegen eine mit up_pct_s weiter steigende Vorgabe.
///   2. Ein P-Anteil greift sofort ein (grobe Streckenverstaerkung
///      77 (1/min)/% -> 0,05 %/(1/min) entspricht etwa einem Viertel
///      der notwendigen Korrektur pro Takt, also gut gedaempft).
///   3. Ein I-Anteil haelt den Arbeitspunkt, wenn die Vorgabe dauerhaft
///      zu hoch ist, und wird mit 2 %/s abgebaut, sobald die Drehzahl
///      wieder darunter liegt.
constexpr float kOverspeedKp = 0.05f;    // %/(1/min)
constexpr float kOverspeedKi = 0.10f;    // %/(1/min * s)
constexpr float kOverspeedDecay = 2.0f;  // %/s

std::string fmt(const char* f, float v) {
  char buf[96];
  std::snprintf(buf, sizeof(buf), f, static_cast<double>(v));
  return buf;
}

}  // namespace

FanController::FanController(Config& config, EventLog& log)
    : cfg_(config), log_(log) {}

void FanController::begin(uint32_t t_ms) {
  applyConfig();
  state_ = FanState::Locked;
  enabled_ = false;
  test_mode_ = false;
  sweep_active_ = false;
  // Ohne Drehzahlmessung gibt es nichts zu regeln: Stufe 1 startet in
  // der Gasvorgabe. Die Oberflaeche zeigt dann keine Betriebsartwahl.
  mode_ = cfg_.features.speedControl() ? ControlMode::Speed : ControlMode::Throttle;
  n_request_ = 0.0f;
  throttle_request_ = 0.0f;
  throttle_out_ = 0.0f;
  overspeed_offset_pct_ = 0.0f;
  adjust_logged_request_ = -1.0f;
  adjust_logged_target_ = -1.0f;
  pending_fault_ = Fault{};
  stopping_due_to_fault_ = false;
  energized_since_ms_ = 0;
  speed_ramp_.reset(0.0f);
  throttle_ramp_.reset(0.0f);
  kick_until_ms_ = 0;
  pid_.reset(0.0f);
  safety_.reset(t_ms);
  status_ = ControllerStatus{};
  status_.state = state_;
  // Der Status muss schon vor dem ersten Regeltakt stimmen - die
  // Oberflaeche fragt ihn direkt nach dem Hochlaufen ab.
  status_.mode = mode_;
  status_.n_limit_rpm = currentSpeedLimit();
  status_.n_trip_rpm = cfg_.limits.tripSpeed(status_.n_limit_rpm);
  status_.throttle_limit_pct = currentThrottleLimit();
  log_.info("boot.locked",
            "Steuerung gestartet - Motor gesperrt, Freigabe erforderlich", t_ms);
}

void FanController::applyConfig() {
  pid_.configure(cfg_.pid);
  speed_ramp_.configure(cfg_.ramp.up_rpm_s, cfg_.ramp.down_rpm_s);
  throttle_ramp_.configure(cfg_.ramp.up_pct_s, cfg_.ramp.down_pct_s);
  safety_.configure(cfg_.limits, cfg_.features);
  // Faellt die Drehzahlmessung durch eine Konfigurationsaenderung weg
  // (Simulation aus), darf keine Drehzahlregelung stehen bleiben.
  if (!cfg_.features.speedControl() && mode_ == ControlMode::Speed) {
    mode_ = ControlMode::Throttle;
    throttle_request_ = 0.0f;
  }
  // Ein schon gesetzter Gaswunsch darf die neue Grenze nicht ueberschreiten.
  const float max_pct = currentThrottleLimit();
  if (throttle_request_ > max_pct) throttle_request_ = max_pct;
}

float FanController::currentSpeedLimit() const {
  return cfg_.speedLimitRpm(test_mode_);
}

float FanController::currentThrottleLimit() const {
  return cfg_.throttleLimitPct(test_mode_);
}

bool FanController::motorEnergized(uint32_t t_ms) const {
  if (throttle_out_ <= kEnergizedThrottlePct) return false;
  if (energized_since_ms_ == 0) return false;
  return (t_ms - energized_since_ms_) >= kEnergizedGraceMs;
}

void FanController::toState(FanState next, uint32_t t_ms) {
  if (state_ == next) return;
  // Der Anlaufstoss gilt nur im Lauf. Wer den Zustand verlaesst, laesst
  // ihn hier liegen - an einer Stelle statt an sieben, und damit ohne
  // die Frage, ob eine davon vergessen wurde.
  if (next != FanState::Running) kick_until_ms_ = 0;
  state_ = next;
  status_.state = next;
  log_.info(std::string("state.") + toString(next),
            std::string("Zustand: ") + toString(next), t_ms);
}

void FanController::raiseFault(const Fault& f, uint32_t t_ms) {
  if (state_ == FanState::Fault) return;
  status_.fault = f;
  const std::string detail =
      std::string(faultText(f.code)) + " (Wert " + fmt("%.2f", f.value) +
      ", Grenze " + fmt("%.2f", f.limit) + ")";
  log_.error(std::string("fault.") + toString(f.code), detail, t_ms);

  if (f.severity == FaultSeverity::Hard) {
    // Sofort Leerlauf: kein Rampenlauf, kein weiterer Regelschritt.
    throttle_out_ = 0.0f;
    throttle_ramp_.reset(0.0f);
    speed_ramp_.reset(0.0f);
    pid_.reset(0.0f);
    pending_fault_ = Fault{};
    stopping_due_to_fault_ = false;
    enabled_ = false;
    sweep_active_ = false;
    toState(FanState::Fault, t_ms);
  } else {
    // Geregelt herunterfahren, danach verriegeln.
    pending_fault_ = f;
    stopping_due_to_fault_ = true;
    sweep_active_ = false;
    toState(FanState::Stopping, t_ms);
  }
}

// ---------------------------------------------------------------------
// Bedienbefehle
// ---------------------------------------------------------------------

CommandResult FanController::enable(uint32_t t_ms) {
  if (state_ == FanState::Fault) {
    return CommandResult::reject("Stoerung liegt an - erst quittieren");
  }
  if (enabled_ && (state_ == FanState::Ready || state_ == FanState::Running)) {
    return CommandResult::accept();
  }
  enabled_ = true;
  arming_started_ms_ = t_ms;
  safety_.reset(t_ms);
  toState(FanState::Arming, t_ms);
  log_.info("cmd.enable", "Freigabe erteilt - Regler armiert", t_ms);
  return CommandResult::accept();
}

CommandResult FanController::disable(uint32_t t_ms) {
  enabled_ = false;
  sweep_active_ = false;
  if (state_ == FanState::Running) {
    stopping_due_to_fault_ = false;
    toState(FanState::Stopping, t_ms);
    log_.warn("cmd.disable", "Freigabe zurueckgezogen - faehrt herunter", t_ms);
  } else if (state_ != FanState::Fault) {
    throttle_out_ = 0.0f;
    speed_ramp_.reset(0.0f);
    throttle_ramp_.reset(0.0f);
    toState(FanState::Locked, t_ms);
    log_.info("cmd.disable", "Freigabe zurueckgezogen", t_ms);
  }
  return CommandResult::accept();
}

CommandResult FanController::start(uint32_t t_ms) {
  switch (state_) {
    case FanState::Running:
      return CommandResult::accept();
    case FanState::Locked:
      return CommandResult::reject("keine Freigabe erteilt");
    case FanState::Arming: {
      const uint32_t waited = t_ms - arming_started_ms_;
      const uint32_t need = cfg_.limits.arming_hold_ms;
      return CommandResult::reject(
          "Regler armiert noch (" +
          std::to_string((need > waited) ? (need - waited) / 100 * 100 : 0) +
          " ms)");
    }
    case FanState::Fault:
      return CommandResult::reject("Stoerung liegt an - erst quittieren");
    case FanState::Stopping:
      return CommandResult::reject("faehrt gerade herunter");
    case FanState::Ready:
      break;
  }

  if (mode_ == ControlMode::Speed) {
    computeTarget();
    if (!(status_.n_target_rpm > 0.0f)) {
      return CommandResult::reject(
          "kein zulaessiger Sollwert - Sperrbereiche pruefen");
    }
  }
  speed_ramp_.reset(0.0f);
  // Anlaufstoss: Der Regler des BULLET 4108-320 laesst den Motor erst
  // ab rund 11 % Gas anlaufen (Messung ohne Laufrad). Eine Rampe, die
  // bei 0 beginnt, verbringt die erste Sekunde im Totband - der Motor
  // steht, der Regler brummt, und wer zusieht, haelt es fuer einen
  // Fehler. Darum beginnt die Rampe bei der Anlaufschwelle, und diese
  // wird kurz gehalten (kickUntil), bis der Motor wirklich dreht.
  //
  // Nur dann, wenn ueberhaupt gefahren werden soll: Bei Gas 0 bleibt
  // auch der Stoss aus.
  const bool will_run = (mode_ == ControlMode::Speed)
                            ? (status_.n_target_rpm > 0.0f)
                            : (throttle_request_ >= cfg_.limits.throttle_min_run_pct);
  if (will_run && cfg_.limits.throttle_start_pct > 0.0f) {
    throttle_ramp_.reset(cfg_.limits.throttle_start_pct);
    kick_until_ms_ = t_ms + cfg_.limits.throttle_start_kick_ms;
  } else {
    throttle_ramp_.reset(0.0f);
    kick_until_ms_ = 0;
  }
  overspeed_offset_pct_ = 0.0f;
  pid_.reset(0.0f);
  safety_.reset(t_ms);
  energized_since_ms_ = 0;
  stopping_due_to_fault_ = false;
  toState(FanState::Running, t_ms);
  log_.info("cmd.start",
            "Start - Betriebsart " + std::string(toString(mode_)) +
                (mode_ == ControlMode::Speed
                     ? ", Sollwert " + fmt("%.0f", status_.n_target_rpm) + " 1/min"
                     : ", Gas " + fmt("%.1f", throttle_request_) + " %"),
            t_ms);
  return CommandResult::accept();
}

CommandResult FanController::stop(uint32_t t_ms) {
  if (state_ == FanState::Fault) return CommandResult::accept();
  sweep_active_ = false;
  if (state_ == FanState::Running) {
    stopping_due_to_fault_ = false;
    toState(FanState::Stopping, t_ms);
    log_.info("cmd.stop", "Stopp - faehrt ueber die Rampe herunter", t_ms);
  }
  return CommandResult::accept();
}

CommandResult FanController::emergencyStop(uint32_t t_ms) {
  raiseFault(Fault{FaultCode::ManualStop, FaultSeverity::Hard, 0.0f, 0.0f}, t_ms);
  return CommandResult::accept();
}

CommandResult FanController::clearFault(uint32_t t_ms) {
  if (state_ != FanState::Fault) return CommandResult::accept();
  status_.fault = Fault{};
  pending_fault_ = Fault{};
  stopping_due_to_fault_ = false;
  enabled_ = false;
  test_mode_ = false;
  throttle_out_ = 0.0f;
  speed_ramp_.reset(0.0f);
  throttle_ramp_.reset(0.0f);
  kick_until_ms_ = 0;
  pid_.reset(0.0f);
  safety_.reset(t_ms);
  toState(FanState::Locked, t_ms);
  log_.info("cmd.clear_fault",
            "Stoerung quittiert - Motor gesperrt, neue Freigabe erforderlich",
            t_ms);
  return CommandResult::accept();
}

CommandResult FanController::setMode(ControlMode mode, uint32_t t_ms) {
  if (mode == mode_) return CommandResult::accept();
  if (state_ == FanState::Running || state_ == FanState::Stopping) {
    return CommandResult::reject("Betriebsart nur im Stillstand umschalten");
  }
  if (mode == ControlMode::Speed && !cfg_.features.speedControl()) {
    return CommandResult::reject(
        "ohne Drehzahlmessung ist nur Gasvorgabe moeglich (Ausbaustufe 1)");
  }
  mode_ = mode;
  throttle_request_ = 0.0f;
  adjust_logged_request_ = -1.0f;
  adjust_logged_target_ = -1.0f;
  pid_.reset(0.0f);
  log_.info("cmd.mode", std::string("Betriebsart: ") + toString(mode), t_ms);
  return CommandResult::accept();
}

CommandResult FanController::setSpeedSetpoint(float n_rpm, uint32_t t_ms) {
  if (!std::isfinite(n_rpm) || n_rpm < 0.0f) {
    return CommandResult::reject("ungueltiger Sollwert");
  }
  if (sweep_active_) return CommandResult::reject("Resonanzlauf aktiv");
  if (!cfg_.features.speedControl()) {
    return CommandResult::reject(
        "keine Drehzahlmessung vorhanden - Gasvorgabe benutzen (Ausbaustufe 1)");
  }
  const float limit = currentSpeedLimit();
  if (n_rpm > limit + 0.5f) {
    return CommandResult::reject("ueber der Hoechstdrehzahl (" +
                                 fmt("%.0f", limit) + " 1/min)");
  }
  n_request_ = n_rpm;
  const SnapResult snap = cfg_.blocked.nearestAllowed(
      std::min(std::max(n_rpm, cfg_.limits.n_min_run_rpm), limit),
      cfg_.limits.n_min_run_rpm, limit);
  if (!snap.ok) {
    return CommandResult::reject(
        "im erlaubten Bereich gibt es keine zulaessige Drehzahl");
  }
  if (snap.adjusted) {
    // Nur protokollieren, wenn es etwas Neues zu sagen gibt. Ein
    // Messrechner haelt seinen Sollwert ueber Minuten und schickt ihn
    // dabei zweimal je Sekunde (Schnittstellen.md B2); die Verschiebung
    // ist dann ein Zustand, kein Ereignis. Zwei Warnungen je Sekunde
    // wuerden das Ringpuffer-Protokoll in 75 s leerraeumen und die
    // Vorgeschichte einer Stoerung mitnehmen - also genau das
    // vernichten, wofuer das Protokoll da ist.
    //
    // Neu ist es, wenn sich der Wunsch um mindestens 1 % der
    // Nenndrehzahl aendert ODER die Firmware auf eine andere Drehzahl
    // ausweicht. Die zweite Bedingung ist die wichtigere: Sie faengt
    // den Fall, dass ein neu eingetragener Sperrbereich den Sollwert
    // woanders hinschiebt, obwohl der Wunsch derselbe blieb.
    const float tol_rpm = 0.01f * cfg_.limits.n_nominal_rpm;
    const bool same_request =
        adjust_logged_request_ >= 0.0f &&
        std::fabs(n_rpm - adjust_logged_request_) < tol_rpm;
    const bool same_target =
        std::fabs(snap.n_rpm - adjust_logged_target_) < 1.0f;
    if (!(same_request && same_target)) {
      log_.warn("setpoint.adjusted",
                "Sollwert " + fmt("%.0f", n_rpm) + " 1/min liegt im Sperrbereich - " +
                    "verschoben auf " + fmt("%.0f", snap.n_rpm) + " 1/min",
                t_ms);
      adjust_logged_request_ = n_rpm;
      adjust_logged_target_ = snap.n_rpm;
    }
  } else {
    // Sollwert wieder frei: Das Gedaechtnis wird geloescht, damit die
    // naechste Verschiebung wieder eine Zeile bekommt.
    adjust_logged_request_ = -1.0f;
    adjust_logged_target_ = -1.0f;
  }
  return CommandResult::accept();
}

CommandResult FanController::setThrottleSetpoint(float pct, uint32_t t_ms) {
  if (!std::isfinite(pct) || pct < 0.0f) {
    return CommandResult::reject("ungueltiger Gaswert");
  }
  if (mode_ != ControlMode::Throttle) {
    return CommandResult::reject("nur in der Betriebsart Gasvorgabe");
  }
  const float max_pct = currentThrottleLimit();
  if (pct > max_pct + 0.01f) {
    return CommandResult::reject("ueber der Gasgrenze (" + fmt("%.1f", max_pct) +
                                 " %, entspricht " +
                                 fmt("%.0f", test_mode_
                                                 ? cfg_.limits.n_nominal_rpm *
                                                       cfg_.limits.overspeed_factor
                                                 : cfg_.limits.n_nominal_rpm) +
                                 " 1/min)");
  }
  // Totband: Zwischen 0 und dem Mindestgas gibt es keinen Betrieb,
  // dort steht der Motor (gemessen: Weiterlauf bis 10 %). So ein Wunsch
  // wird deshalb als "aus" verstanden und nicht als "ganz langsam" -
  // sonst stuende in der Anzeige ein Gaswert, waehrend die Welle steht.
  const float want = std::min(std::max(pct, 0.0f), max_pct);
  throttle_request_ =
      (want < cfg_.limits.throttle_min_run_pct) ? 0.0f : want;
  return CommandResult::accept();
}

CommandResult FanController::setTestMode(bool on, const std::string& confirm,
                                         uint32_t t_ms) {
  if (!on) {
    if (test_mode_) {
      test_mode_ = false;
      log_.info("cmd.testmode_off", "Pruefmodus abgeschaltet", t_ms);
      // Sollwert faellt automatisch auf die Normalgrenze (siehe
      // computeTarget) - kein Sprung, die Rampe fuehrt ihn herunter.
    }
    return CommandResult::accept();
  }
  if (confirm != kTestModeConfirm) {
    return CommandResult::reject(
        std::string("Bestaetigung fehlt - genau \"") + kTestModeConfirm +
        "\" eingeben");
  }
  if (state_ == FanState::Running || state_ == FanState::Stopping) {
    return CommandResult::reject("Pruefmodus nur im Stillstand freischalten");
  }
  if (state_ == FanState::Fault) {
    return CommandResult::reject("Stoerung liegt an");
  }
  if (cfg_.features.speedControl()) {
    if (cfg_.limits.n_max_test_rpm <= cfg_.limits.n_max_normal_rpm) {
      return CommandResult::reject("kein Pruefbereich konfiguriert");
    }
  } else if (cfg_.limits.overspeed_factor <= 1.0f) {
    // Stufe 1: Der Pruefmodus hebt allein die Gasgrenze. Ohne
    // Ueberdrehzahlfaktor gaebe es nichts zu heben.
    return CommandResult::reject("kein Pruefbereich konfiguriert");
  }
  test_mode_ = true;
  log_.warn("cmd.testmode_on",
            "PRUEFMODUS freigeschaltet - Hoechstdrehzahl " +
                fmt("%.0f", cfg_.limits.n_max_test_rpm) +
                " 1/min, Containment und Sicherheitsabstand erforderlich",
            t_ms);
  return CommandResult::accept();
}

// ---------------------------------------------------------------------
// Resonanzlauf
// ---------------------------------------------------------------------

CommandResult FanController::beginSweep(uint32_t t_ms) {
  if (state_ != FanState::Ready && state_ != FanState::Running) {
    return CommandResult::reject("erst Freigabe erteilen");
  }
  if (!cfg_.features.resonance()) {
    return CommandResult::reject(
        "Resonanzlauf braucht Drehzahl- und Vibrationsmessung (Ausbaustufe 2)");
  }
  if (mode_ != ControlMode::Speed) {
    return CommandResult::reject("Resonanzlauf nur mit Drehzahlregelung");
  }
  sweep_active_ = true;
  sweep_setpoint_ = cfg_.resonance.n_from_rpm;
  log_.info("sweep.begin",
            "Resonanzlauf gestartet - Sperrbereiche sind waehrend des Laufs "
            "ausgesetzt, Abschaltungen bleiben aktiv",
            t_ms);
  return CommandResult::accept();
}

void FanController::endSweep(uint32_t t_ms) {
  if (!sweep_active_) return;
  sweep_active_ = false;
  log_.info("sweep.end", "Resonanzlauf beendet", t_ms);
}

void FanController::setSweepSetpoint(float n_rpm) {
  if (!sweep_active_ || !std::isfinite(n_rpm)) return;
  sweep_setpoint_ =
      std::min(std::max(n_rpm, 0.0f), cfg_.limits.n_max_normal_rpm);
}

// ---------------------------------------------------------------------
// Sollwertbildung
// ---------------------------------------------------------------------

void FanController::computeTarget() {
  const float limit = currentSpeedLimit();
  status_.n_limit_rpm = limit;
  status_.n_trip_rpm = cfg_.limits.tripSpeed(limit);
  status_.n_request_rpm = sweep_active_ ? sweep_setpoint_ : n_request_;
  status_.setpoint_adjusted = false;

  if (sweep_active_) {
    // Waehrend des Resonanzlaufs bewusst OHNE Sperrbereichskorrektur.
    status_.n_target_rpm = std::min(std::max(sweep_setpoint_, 0.0f), limit);
    return;
  }

  const float wanted =
      std::min(std::max(n_request_, cfg_.limits.n_min_run_rpm), limit);
  const SnapResult snap =
      cfg_.blocked.nearestAllowed(wanted, cfg_.limits.n_min_run_rpm, limit);
  if (snap.ok) {
    status_.n_target_rpm = snap.n_rpm;
    status_.setpoint_adjusted = snap.adjusted;
  } else {
    status_.n_target_rpm = 0.0f;
    status_.setpoint_adjusted = true;
  }
}

// ---------------------------------------------------------------------
// Regeltakt
// ---------------------------------------------------------------------

float FanController::update(const SensorSnapshot& sensors, uint32_t t_ms,
                            float dt) {
  if (!(dt > 0.0f)) dt = 0.02f;

  status_.mode = mode_;
  status_.enabled = enabled_;
  status_.test_mode = test_mode_;
  status_.sweep_active = sweep_active_;
  status_.n_act_rpm = sensors.n_valid ? sensors.n_rpm : 0.0f;
  status_.throttle_request_pct = throttle_request_;
  status_.heartbeat_age_ms = safety_.heartbeatAgeMs(t_ms);

  computeTarget();

  // --- Sicherheitsabfrage ---------------------------------------------
  const bool running = (state_ == FanState::Running);
  const bool energized = motorEnergized(t_ms);
  const bool require_hb = running || (state_ == FanState::Stopping && !stopping_due_to_fault_);
  const Fault f = safety_.evaluate(sensors, t_ms, energized, require_hb,
                                   status_.n_limit_rpm);
  status_.warnings = safety_.warnings();
  if (test_mode_) status_.warnings |= kWarnTestMode;
  if (cfg_.sensors.simulate) status_.warnings |= kWarnSimulation;
  if (status_.setpoint_adjusted) status_.warnings |= kWarnSetpointAdjusted;

  if (f.active() && state_ != FanState::Fault) {
    // Ein Fehler im Zustand Locked (z. B. ein Sensor, der beim
    // Einschalten noch keinen Wert geliefert hat) soll nicht
    // verriegeln - dort gibt es ohnehin kein Gas.
    const bool relevant = running || state_ == FanState::Stopping ||
                          state_ == FanState::Arming || state_ == FanState::Ready;
    if (relevant) raiseFault(f, t_ms);
  }

  // --- Zustandsabhaengige Stellwertbildung ----------------------------
  switch (state_) {
    case FanState::Locked:
    case FanState::Fault:
      throttle_out_ = 0.0f;
      speed_ramp_.reset(0.0f);
      throttle_ramp_.reset(0.0f);
      overspeed_offset_pct_ = 0.0f;
      pid_.reset(0.0f);
      break;

    case FanState::Arming: {
      throttle_out_ = 0.0f;
      const uint32_t waited = t_ms - arming_started_ms_;
      status_.arming_remaining_ms =
          (waited >= cfg_.limits.arming_hold_ms)
              ? 0
              : (cfg_.limits.arming_hold_ms - waited);
      if (status_.arming_remaining_ms == 0) {
        toState(FanState::Ready, t_ms);
        log_.info("arming.done",
                  "Regler armiert - Start moeglich", t_ms);
      }
      break;
    }

    case FanState::Ready:
      throttle_out_ = 0.0f;
      status_.arming_remaining_ms = 0;
      speed_ramp_.reset(0.0f);
      throttle_ramp_.reset(0.0f);
      pid_.reset(0.0f);
      break;

    case FanState::Running:
    case FanState::Stopping: {
      const bool stopping = (state_ == FanState::Stopping);

      if (mode_ == ControlMode::Speed) {
        const float target = stopping ? 0.0f : status_.n_target_rpm;
        // Durchfahren eines Sperrbereichs: Steigung anheben, damit dort
        // nicht verweilt wird. Geprueft wird die aktuelle Rampenlage,
        // nicht der Sollwert.
        const bool in_band = cfg_.blocked.isBlocked(speed_ramp_.value());
        status_.traversing = in_band && !sweep_active_;
        if (status_.traversing) status_.warnings |= kWarnTraversing;
        const float override_rate =
            status_.traversing ? cfg_.ramp.traverse_rpm_s : 0.0f;

        const float n_cmd = speed_ramp_.update(target, dt, override_rate);
        status_.n_cmd_rpm = n_cmd;

        if (n_cmd <= 1.0f && stopping) {
          throttle_out_ = 0.0f;
          pid_.reset(0.0f);
        } else {
          // Auch der Regler bekommt die gerechnete Gasgrenze: Sie ist
          // die letzte Sicherung, wenn die Drehzahlmessung luegt.
          const PidTerms terms =
              pid_.update(n_cmd, sensors.n_valid ? sensors.n_rpm : 0.0f, dt,
                          cfg_.limits.throttle_min_pct, currentThrottleLimit());
          status_.pid = terms;
          throttle_out_ = terms.out;
        }
      } else {
        // --- Betriebsart Gasvorgabe (Diagnose) ------------------------
        // Sperrbereiche werden hier NICHT erzwungen (das ist der Zweck
        // der Betriebsart); die Drehzahlbegrenzung dagegen schon, und
        // die Ueberdrehzahlabschaltung ebenfalls.
        const float over =
            sensors.n_valid ? (status_.n_act_rpm - status_.n_limit_rpm) : -1.0f;
        const bool limiting = (over > 0.0f);

        float target = stopping ? 0.0f : throttle_request_;
        if (limiting && !stopping) {
          // Rampe anhalten: sie darf nur noch nach unten laufen.
          target = std::min(target, throttle_ramp_.value());
        }
        float u_ramp = throttle_ramp_.update(target, dt);

        // Anlaufstoss halten, bis der Motor dreht. Ohne das faellt die
        // Rampe sofort wieder unter die Anlaufschwelle, wenn der
        // Sollwert darunter liegt - der Motor kaeme gar nicht erst in
        // Gang. Beim Herunterfahren gilt der Stoss nicht mehr.
        if (!stopping && kick_until_ms_ != 0) {
          if (static_cast<int32_t>(t_ms - kick_until_ms_) < 0) {
            u_ramp = std::max(u_ramp, cfg_.limits.throttle_start_pct);
          } else {
            kick_until_ms_ = 0;
          }
        }
        status_.n_cmd_rpm = 0.0f;
        status_.traversing = false;

        if (limiting) {
          overspeed_offset_pct_ += kOverspeedKi * over * dt;
        } else {
          overspeed_offset_pct_ -= kOverspeedDecay * dt;
        }
        const float max_pct = currentThrottleLimit();
        overspeed_offset_pct_ =
            std::min(std::max(overspeed_offset_pct_, 0.0f), max_pct);
        const float p_part = limiting ? kOverspeedKp * over : 0.0f;

        throttle_out_ =
            std::min(std::max(u_ramp - overspeed_offset_pct_ - p_part,
                              cfg_.limits.throttle_min_pct),
                     max_pct);
      }

      if (stopping) {
        const bool at_zero = (throttle_out_ <= 0.01f) &&
                             (mode_ == ControlMode::Speed
                                  ? speed_ramp_.value() <= 1.0f
                                  : throttle_ramp_.value() <= 0.01f);
        if (at_zero) {
          if (stopping_due_to_fault_ && pending_fault_.active()) {
            status_.fault = pending_fault_;
            pending_fault_ = Fault{};
            stopping_due_to_fault_ = false;
            toState(FanState::Fault, t_ms);
            log_.error("fault.latched",
                       "Verriegelt nach geregeltem Herunterfahren", t_ms);
          } else {
            toState(enabled_ ? FanState::Ready : FanState::Locked, t_ms);
          }
        }
      }
      break;
    }
  }

  // --- Anlaufkarenz fuer die Hall-Ueberwachung nachhalten -------------
  if (throttle_out_ > kEnergizedThrottlePct) {
    if (energized_since_ms_ == 0) energized_since_ms_ = (t_ms == 0) ? 1 : t_ms;
  } else {
    energized_since_ms_ = 0;
  }

  // Letzte Klammer um alles: Auch wenn oben etwas schiefgeht, verlaesst
  // kein Stellwert ueber der gerechneten Gasgrenze diese Funktion.
  const float hard_max =
      std::min(currentThrottleLimit(), Limits::kAbsMaxThrottlePct);
  throttle_out_ = std::min(std::max(throttle_out_, 0.0f), hard_max);

  // Totband: Unter dem Mindestgas laeuft der Motor nicht (gemessen:
  // Weiterlauf bis 10 %). Ein Stellwert von 4 % bewirkt nichts, sieht
  // in der Anzeige aber nach Betrieb aus - deshalb wird daraus eine
  // klare Null. Das gilt erst ganz am Ende, damit Rampe und Regler
  // oben ungestoert in ihrer eigenen Groesse rechnen koennen.
  throttle_out_ =
      applyThrottleDeadBand(throttle_out_, cfg_.limits.throttle_min_run_pct);

  status_.throttle_limit_pct = hard_max;
  status_.throttle_pct = throttle_out_;
  status_.state = state_;
  return throttle_out_;
}

}  // namespace wk

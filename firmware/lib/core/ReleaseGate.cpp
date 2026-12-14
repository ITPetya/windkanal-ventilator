// SPDX-License-Identifier: MIT
// Release state machine: requested in the browser, confirmed at the box.
#include "ReleaseGate.h"

#include <algorithm>

namespace wk {

namespace {

template <typename T>
bool clampTo(T& v, T lo, T hi) {
  const T before = v;
  v = std::min(std::max(v, lo), hi);
  return v != before;
}

/// Restzeit einer Frist, ohne Unterlauf. Die Zeit kommt als
/// vorzeichenlose Millisekunden; eine Subtraktion in der falschen
/// Richtung ergaebe sonst 49 Tage statt 0.
uint32_t leftOf(uint32_t start, uint32_t span, uint32_t now) {
  const uint32_t gone = now - start;
  return (gone >= span) ? 0u : (span - gone);
}

bool elapsed(uint32_t start, uint32_t span, uint32_t now) {
  return (now - start) >= span;
}

}  // namespace

const char* toString(ReleaseState s) {
  switch (s) {
    case ReleaseState::NoJob: return "no_job";
    case ReleaseState::Requested: return "requested";
    case ReleaseState::GrantedIdle: return "granted_idle";
    case ReleaseState::GrantedRunning: return "granted_running";
    case ReleaseState::Reconfirm: return "reconfirm";
    case ReleaseState::Lapsing: return "lapsing";
  }
  return "?";
}

const char* releaseStateText(ReleaseState s) {
  switch (s) {
    case ReleaseState::NoJob: return "KEIN AUFTRAG";
    case ReleaseState::Requested: return "ANFORDERUNG";
    case ReleaseState::GrantedIdle: return "BEREIT";
    case ReleaseState::GrantedRunning: return "LAEUFT";
    case ReleaseState::Reconfirm: return "BESTAETIGEN";
    case ReleaseState::Lapsing: return "FAEHRT HERUNTER";
  }
  return "?";
}

const char* releaseEndCode(ReleaseEnd e) {
  switch (e) {
    case ReleaseEnd::None: return "none";
    case ReleaseEnd::Rejected: return "rejected";
    case ReleaseEnd::RequestExpired: return "request_expired";
    case ReleaseEnd::IdleExpired: return "idle_expired";
    case ReleaseEnd::NotReconfirmed: return "not_reconfirmed";
    case ReleaseEnd::StoppedByWeb: return "stopped_by_web";
    case ReleaseEnd::Fault: return "fault";
    case ReleaseEnd::DisplayLost: return "display_lost";
    case ReleaseEnd::Restart: return "restart";
    case ReleaseEnd::GuardsOpen: return "guards_open";
  }
  return "?";
}

const char* releaseEndText(ReleaseEnd e) {
  switch (e) {
    case ReleaseEnd::None:
      return "keine";
    case ReleaseEnd::Rejected:
      return "an der Anzeige abgelehnt";
    case ReleaseEnd::RequestExpired:
      return "Anforderung nicht beantwortet";
    case ReleaseEnd::IdleExpired:
      return "Freigabe verfallen - nicht angefahren";
    case ReleaseEnd::NotReconfirmed:
      return "Nachbestaetigung ausgeblieben";
    case ReleaseEnd::StoppedByWeb:
      return "Stopp in der Bedienoberflaeche";
    case ReleaseEnd::Fault:
      return "Stoerung";
    case ReleaseEnd::DisplayLost:
      return "Anzeige meldet sich nicht mehr";
    case ReleaseEnd::Restart:
      return "Neustart der Steuerung";
    case ReleaseEnd::GuardsOpen:
      return "Schutzeinrichtungen nicht montiert";
  }
  return "?";
}

bool ReleaseTimings::clamp() {
  bool changed = false;
  changed |= clampTo(request_ms, kRequestMin, kRequestMax);
  changed |= clampTo(idle_ms, kIdleMin, kIdleMax);
  changed |= clampTo(running_ms, kRunningMin, kRunningMax);
  changed |= clampTo(reconfirm_ms, kReconfirmMin, kReconfirmMax);
  // Die Anzeigefrist ist keine Bedienfrist, sondern eine
  // Ueberwachungsfrist - sie bleibt zwischen 1 und 10 s.
  changed |= clampTo(display_timeout_ms, 1000u, 10000u);
  // Der Countdown muss kuerzer sein als der Abstand, sonst steht die
  // naechste Nachfrage schon an, bevor die vorige beantwortet ist.
  if (reconfirm_ms >= running_ms) {
    reconfirm_ms = running_ms / 2;
    changed = true;
  }
  return changed;
}

void ReleaseGate::begin(uint32_t t_ms) {
  state_ = ReleaseState::NoJob;
  since_ms_ = t_ms;
  last_confirm_ms_ = 0;
  display_seen_ms_ = 0;
  display_ever_seen_ = false;
  who_.clear();
  last_end_ = ReleaseEnd::Restart;
  note(false, "release.locked",
       "Nach dem Start keine Freigabe - Wiederanlaufschutz");
}

void ReleaseGate::note(bool warn, const std::string& code,
                       const std::string& text) {
  // Nur die juengste Meldung wird gehalten. Wer sie nicht abholt, hat
  // einen Fehler im Aufrufer - ein Ringpuffer hier waere ein zweites
  // Ereignisprotokoll neben dem echten.
  note_.valid = true;
  note_.warn = warn;
  note_.code = code;
  note_.text = text;
}

ReleaseGate::Note ReleaseGate::takeNote() {
  Note out = note_;
  note_ = Note{};
  return out;
}

void ReleaseGate::enter(ReleaseState next, uint32_t t_ms) {
  if (state_ == next) return;
  state_ = next;
  since_ms_ = t_ms;
}

void ReleaseGate::end(ReleaseEnd why, uint32_t t_ms) {
  last_end_ = why;
  // Lief der Ventilator, muss er geordnet herunterfahren - sonst waere
  // der Wegfall der Freigabe eine Notbremsung, und das ist er nicht.
  const bool was_running = (state_ == ReleaseState::GrantedRunning ||
                            state_ == ReleaseState::Reconfirm);
  if (was_running && why != ReleaseEnd::StoppedByWeb &&
      why != ReleaseEnd::Fault) {
    enter(ReleaseState::Lapsing, t_ms);
  } else {
    enter(ReleaseState::NoJob, t_ms);
    who_.clear();
  }
}

bool ReleaseGate::request(const std::string& who, uint32_t t_ms,
                          bool hazard_ack) {
  // Ohne bestaetigte Berstgefahr keine Anforderung. Zuerst geprueft,
  // weil es die billigste Pruefung ist und die wichtigste Aussage.
  if (!hazard_ack) {
    note(true, "release.hazard_unack",
         "Freigabe ohne Bestaetigung der Berstgefahr angefordert - "
         "abgelehnt");
    return false;
  }
  // Schutzeinrichtungen offen: Es hat keinen Sinn, jemanden am Geraet
  // bestaetigen zu lassen, was ohnehin nicht gefahren werden darf.
  if (!guards_ok_) {
    note(true, "release.guards_open",
         "Freigabe angefordert, aber die Schutzeinrichtungen sind nicht "
         "montiert - abgelehnt");
    return false;
  }
  // Eine zweite Anforderung waehrend einer laufenden waere nur ein
  // neuer Zeitgeber auf demselben Dialogfeld - und ein Weg, die Frist
  // beliebig zu verlaengern, ohne dass jemand hinsieht.
  if (state_ != ReleaseState::NoJob) return false;
  // Ohne Anzeige kann niemand bestaetigen. Die Anforderung dann
  // anzunehmen und 60 s spaeter verfallen zu lassen, waere eine
  // Irrefuehrung: Es sieht aus, als haette jemand nicht reagiert.
  if (!displayPresent(t_ms) && !allow_without_display_) return false;
  who_ = who.empty() ? std::string("unbekannt") : who;
  enter(ReleaseState::Requested, t_ms);
  note(false, "release.requested",
       "Freigabe angefordert von " + who_ + " - Bestaetigung am Geraet");
  return true;
}

bool ReleaseGate::confirm(uint32_t t_ms) {
  switch (state_) {
    case ReleaseState::Requested:
      enter(ReleaseState::GrantedIdle, t_ms);
      last_end_ = ReleaseEnd::None;
      note(false, "release.granted",
           "Freigabe am Geraet bestaetigt (angefordert von " + who_ + ")");
      return true;
    case ReleaseState::Reconfirm:
      // Zurueck in den Lauf, Zeitgeber von vorn.
      enter(ReleaseState::GrantedRunning, t_ms);
      last_confirm_ms_ = t_ms;
      note(false, "release.reconfirmed", "Freigabe am Geraet nachbestaetigt");
      return true;
    default:
      // Ein Druck ins Leere erzeugt keine Freigabe. Das ist wichtig:
      // Sonst koennte ein Tastendruck auf Vorrat die naechste
      // Anforderung ohne Hinsehen bestaetigen.
      return false;
  }
}

bool ReleaseGate::reject(uint32_t t_ms) {
  if (state_ != ReleaseState::Requested && state_ != ReleaseState::Reconfirm) {
    return false;
  }
  const bool was_running = (state_ == ReleaseState::Reconfirm);
  note(false, "release.rejected",
       was_running ? "Am Geraet abgelehnt - Ventilator faehrt herunter"
                   : "Freigabe am Geraet abgelehnt");
  end(ReleaseEnd::Rejected, t_ms);
  return true;
}

void ReleaseGate::webStop(uint32_t t_ms) {
  // Vorrang, aus jedem Zustand. Auch aus NoJob - dann passiert nichts,
  // und das ist richtig so: Stopp darf nie scheitern.
  if (state_ == ReleaseState::NoJob) return;
  note(false, "release.stopped", "Stopp in der Bedienoberflaeche - "
                                 "Freigabe erloschen");
  last_end_ = ReleaseEnd::StoppedByWeb;
  enter(ReleaseState::NoJob, t_ms);
  who_.clear();
}

void ReleaseGate::noteStarted(uint32_t t_ms) {
  if (state_ != ReleaseState::GrantedIdle) return;
  enter(ReleaseState::GrantedRunning, t_ms);
  last_confirm_ms_ = t_ms;
}

void ReleaseGate::noteStopped(uint32_t t_ms) {
  // Das Herunterfahren ist zu Ende. Aus Lapsing wird damit KEIN
  // AUFTRAG; aus einem Lauf, den jemand ueber die Oberflaeche beendet
  // hat, ebenfalls - eine Freigabe ueberlebt den Stillstand nicht.
  if (state_ == ReleaseState::Lapsing) {
    enter(ReleaseState::NoJob, t_ms);
    who_.clear();
    return;
  }
  if (state_ == ReleaseState::GrantedRunning ||
      state_ == ReleaseState::Reconfirm) {
    note(false, "release.ended", "Ventilator steht - Freigabe erloschen");
    last_end_ = ReleaseEnd::StoppedByWeb;
    enter(ReleaseState::NoJob, t_ms);
    who_.clear();
  }
}

void ReleaseGate::noteFault(uint32_t t_ms) {
  if (state_ == ReleaseState::NoJob) return;
  note(true, "release.fault", "Stoerung - Freigabe erloschen");
  last_end_ = ReleaseEnd::Fault;
  enter(ReleaseState::NoJob, t_ms);
  who_.clear();
}

void ReleaseGate::displayAlive(uint32_t t_ms) {
  display_seen_ms_ = (t_ms == 0) ? 1 : t_ms;
  display_ever_seen_ = true;
}

bool ReleaseGate::displayPresent(uint32_t t_ms) const {
  if (allow_without_display_) return true;
  if (!display_ever_seen_) return false;
  return !elapsed(display_seen_ms_, timings_.display_timeout_ms, t_ms);
}

void ReleaseGate::update(uint32_t t_ms) {
  // Die Anzeige zuerst: Ohne sie kann niemand bestaetigen, und dann
  // sind alle anderen Fristen gegenstandslos.
  if (!displayPresent(t_ms) && state_ != ReleaseState::NoJob &&
      state_ != ReleaseState::Lapsing) {
    note(true, "release.display_lost",
         "Anzeige meldet sich nicht mehr - Freigabe erloschen");
    end(ReleaseEnd::DisplayLost, t_ms);
    return;
  }

  // Schutzeinrichtungen: wie die Anzeige behandelt, mit einem
  // Unterschied in der Begruendung. Eine fehlende Anzeige heisst "es
  // kann niemand bestaetigen"; offene Schutzeinrichtungen heissen "es
  // darf nicht gefahren werden". Das Ergebnis ist dasselbe, der
  // Protokolleintrag nicht - und beim Nachlesen ist genau das der
  // Unterschied, den man braucht.
  if (!guards_ok_ && state_ != ReleaseState::NoJob &&
      state_ != ReleaseState::Lapsing) {
    note(true, "release.guards_open",
         "Schutzeinrichtungen offen - Freigabe erloschen, Ventilator "
         "faehrt mit der normalen Rampe herunter");
    end(ReleaseEnd::GuardsOpen, t_ms);
    return;
  }

  switch (state_) {
    case ReleaseState::NoJob:
    case ReleaseState::Lapsing:
      // Lapsing endet nicht durch Zeitablauf, sondern wenn der
      // Ventilator steht (noteStopped). Ein Zeitgeber hier wuerde die
      // Freigabe mitten in der Rampe loeschen.
      break;

    case ReleaseState::Requested:
      if (elapsed(since_ms_, timings_.request_ms, t_ms)) {
        note(false, "release.expired",
             "Anforderung von " + who_ + " verfallen - nicht beantwortet");
        end(ReleaseEnd::RequestExpired, t_ms);
      }
      break;

    case ReleaseState::GrantedIdle:
      if (elapsed(since_ms_, timings_.idle_ms, t_ms)) {
        note(false, "release.expired",
             "Freigabe verfallen - innerhalb der Frist nicht angefahren");
        end(ReleaseEnd::IdleExpired, t_ms);
      }
      break;

    case ReleaseState::GrantedRunning:
      if (elapsed(last_confirm_ms_, timings_.running_ms, t_ms)) {
        enter(ReleaseState::Reconfirm, t_ms);
        note(false, "release.reconfirm_due",
             "Nachbestaetigung am Geraet erforderlich");
      }
      break;

    case ReleaseState::Reconfirm:
      if (elapsed(since_ms_, timings_.reconfirm_ms, t_ms)) {
        note(true, "release.not_reconfirmed",
             "Nicht nachbestaetigt - Ventilator faehrt herunter");
        end(ReleaseEnd::NotReconfirmed, t_ms);
      }
      break;
  }
}

ReleasePrompt ReleaseGate::prompt(uint32_t t_ms) const {
  ReleasePrompt p;
  if (state_ == ReleaseState::Requested) {
    p.active = true;
    p.is_reconfirm = false;
    p.remaining_ms = leftOf(since_ms_, timings_.request_ms, t_ms);
    p.who = who_;
  } else if (state_ == ReleaseState::Reconfirm) {
    p.active = true;
    p.is_reconfirm = true;
    p.remaining_ms = leftOf(since_ms_, timings_.reconfirm_ms, t_ms);
    p.who = who_;
  }
  return p;
}

uint32_t ReleaseGate::remainingMs(uint32_t t_ms) const {
  switch (state_) {
    case ReleaseState::Requested:
      return leftOf(since_ms_, timings_.request_ms, t_ms);
    case ReleaseState::GrantedIdle:
      return leftOf(since_ms_, timings_.idle_ms, t_ms);
    case ReleaseState::GrantedRunning:
      return leftOf(last_confirm_ms_, timings_.running_ms, t_ms);
    case ReleaseState::Reconfirm:
      return leftOf(since_ms_, timings_.reconfirm_ms, t_ms);
    default:
      return 0;
  }
}

}  // namespace wk

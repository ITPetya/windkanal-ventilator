// SPDX-License-Identifier: MIT
// The state machine that drives the fan: ramps, limits, faults.
// =====================================================================
// Zustandsmaschine und Regelung des Ventilators
//
// Diese Klasse kennt keine Hardware. Sie bekommt bei jedem Takt einen
// SensorSnapshot und liefert einen Stellwert in Prozent Gas zurueck;
// das Umrechnen in Mikrosekunden und das Ausgeben macht
// src/hal/EscOutput. Dadurch laeuft die komplette Betriebslogik
// einschliesslich aller Abschaltungen im Unit-Test auf dem PC
// (test/test_core/test_controller.cpp).
//
// Grundregeln, die hier fest verdrahtet sind und nicht konfiguriert
// werden koennen:
//   1. Nach jedem Neustart ist der Motor GESPERRT (FanState::Locked).
//      Ohne ausdrueckliche Freigabe gibt es kein Gas.
//      (Es gibt keinen "Autostart"-Schalter - mit Absicht.)
//   2. Jeder Uebergang zu Gas > Leerlauf laeuft ueber die Rampe.
//   3. Ein schwerer Fehler setzt den Stellwert in demselben Takt auf
//      Leerlauf; ein leichter Fehler fuehrt die Rampe auf null und
//      verriegelt danach.
//   4. Ein verriegelter Fehler erfordert Quittieren UND eine neue
//      Freigabe.
//   5. Ein Sollwert in einem Sperrbereich wird auf die naechste
//      zulaessige Drehzahl verschoben (und das gemeldet); im
//      Sperrbereich wird nie verweilt, durchfahren wird mit der
//      hoechsten zulaessigen Rampe.
//   6. Der Stellwert ueberschreitet nie die gerechnete Gasgrenze
//      (Config::throttleLimitPct). In Ausbaustufe 1 - ohne
//      Drehzahlmessung - ist sie die einzige Drehzahlbegrenzung, die
//      es gibt, und gilt deshalb auch fuer den Reglerausgang.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

#include "BlockedRanges.h"
#include "Config.h"
#include "EventLog.h"
#include "Pid.h"
#include "RampLimiter.h"
#include "SafetySupervisor.h"
#include "ThrottleCurve.h"
#include "Types.h"

namespace wk {

/// Antwort auf einen Bedienbefehl.
struct CommandResult {
  bool ok = false;
  std::string reason;  ///< Klartext, warum der Befehl abgelehnt wurde

  static CommandResult accept() { return CommandResult{true, ""}; }
  static CommandResult reject(const std::string& why) {
    return CommandResult{false, why};
  }
};

struct ControllerStatus {
  FanState state = FanState::Locked;
  ControlMode mode = ControlMode::Speed;
  bool enabled = false;          ///< Freigabe erteilt
  bool test_mode = false;        ///< Pruefmodus (Ueberdrehzahl) freigeschaltet
  bool sweep_active = false;     ///< Resonanzlauf fuehrt den Sollwert

  float n_request_rpm = 0.0f;    ///< Wunsch des Bedieners
  float n_target_rpm = 0.0f;     ///< nach Begrenzung und Sperrbereichskorrektur
  float n_cmd_rpm = 0.0f;        ///< Ausgang der Rampe (Fuehrungsgroesse des PID)
  float n_act_rpm = 0.0f;
  float n_limit_rpm = 0.0f;      ///< aktuell gueltige Hoechstdrehzahl
  float n_trip_rpm = 0.0f;       ///< Abschaltdrehzahl

  float throttle_pct = 0.0f;     ///< Stellwert an den Regler
  float throttle_request_pct = 0.0f;  ///< Wunsch in der Betriebsart Gasvorgabe
  float throttle_limit_pct = 0.0f;    ///< gerechnete Gasgrenze (Config::throttleLimitPct)

  Fault fault{};
  uint32_t warnings = kWarnNone;
  PidTerms pid{};
  bool traversing = false;       ///< faehrt gerade durch einen Sperrbereich
  bool setpoint_adjusted = false;
  uint32_t arming_remaining_ms = 0;
  uint32_t heartbeat_age_ms = 0;
};

class FanController {
 public:
  /// Stellwert, ab dem der Motor als "unter Gas" gilt. Darunter wird ein
  /// fehlendes Hall-Signal nicht als Fehler gewertet (der Regler dreht
  /// im Leerlauf-Totband gar nicht).
  static constexpr float kEnergizedThrottlePct = 5.0f;
  /// Anlaufkarenz: so lange nach dem Ueberschreiten von
  /// kEnergizedThrottlePct wird das Hall-Signal noch nicht erwartet.
  static constexpr uint32_t kEnergizedGraceMs = 1000;
  /// Toleranz, ab der die Rampe als "am Ziel" gilt.
  static constexpr float kAtTargetRpm = 15.0f;
  /// Bestaetigungswort fuer den Ueberdrehzahl-Pruefmodus.
  static constexpr const char* kTestModeConfirm = "UEBERDREHZAHL";

  FanController(Config& config, EventLog& log);

  void begin(uint32_t t_ms);
  void applyConfig();  ///< nach jeder Konfigurationsaenderung aufrufen

  // --- Bedienbefehle -------------------------------------------------
  CommandResult enable(uint32_t t_ms);    ///< Freigabe erteilen
  CommandResult disable(uint32_t t_ms);   ///< Freigabe zurueckziehen
  CommandResult start(uint32_t t_ms);
  CommandResult stop(uint32_t t_ms);
  /// Grosser Stopp-Knopf: sofort Leerlaufsignal, verriegelt.
  CommandResult emergencyStop(uint32_t t_ms);
  CommandResult clearFault(uint32_t t_ms);
  CommandResult setMode(ControlMode mode, uint32_t t_ms);
  CommandResult setSpeedSetpoint(float n_rpm, uint32_t t_ms);
  CommandResult setThrottleSetpoint(float pct, uint32_t t_ms);
  /// Pruefmodus bis 6600 1/min. `confirm` muss kTestModeConfirm sein.
  CommandResult setTestMode(bool on, const std::string& confirm, uint32_t t_ms);

  void heartbeat(uint32_t t_ms) { safety_.heartbeat(t_ms); }

  // --- Schnittstelle fuer den Resonanzlauf ---------------------------
  /// Der Resonanzlauf fuehrt den Sollwert selbst. Solange er aktiv ist,
  /// werden Sperrbereiche NICHT auf den Sollwert angewandt - gerade die
  /// gesperrten Baender muessen vermessen werden. Die Abschaltungen
  /// (Vibration, Drehzahl, Strom, Temperatur) bleiben vollstaendig
  /// wirksam.
  CommandResult beginSweep(uint32_t t_ms);
  void endSweep(uint32_t t_ms);
  void setSweepSetpoint(float n_rpm);
  bool sweepActive() const { return sweep_active_; }

  // --- Takt ----------------------------------------------------------
  /// Ein Regelschritt. `dt` in Sekunden (nominell 0,02 s).
  /// Rueckgabe: Stellwert in Prozent (0 = Leerlaufsignal).
  float update(const SensorSnapshot& sensors, uint32_t t_ms, float dt);

  const ControllerStatus& status() const { return status_; }
  const SafetySupervisor& safety() const { return safety_; }

 private:
  void toState(FanState next, uint32_t t_ms);
  void raiseFault(const Fault& f, uint32_t t_ms);
  float currentSpeedLimit() const;
  float currentThrottleLimit() const;
  void computeTarget();
  bool motorEnergized(uint32_t t_ms) const;

  Config& cfg_;
  EventLog& log_;
  Pid pid_;
  RampLimiter speed_ramp_;
  RampLimiter throttle_ramp_;
  SafetySupervisor safety_;

  ControllerStatus status_{};
  FanState state_ = FanState::Locked;
  ControlMode mode_ = ControlMode::Speed;
  bool enabled_ = false;
  bool test_mode_ = false;
  bool sweep_active_ = false;
  float sweep_setpoint_ = 0.0f;

  float n_request_ = 0.0f;
  float throttle_request_ = 0.0f;
  float throttle_out_ = 0.0f;
  float overspeed_offset_pct_ = 0.0f;  ///< Begrenzer in der Betriebsart Gasvorgabe

  // Gedaechtnis gegen Protokollfluten (Messrechner B2): Ein Client, der
  // zweimal je Sekunde denselben Sollwert in einen Sperrbereich legt,
  // erzeugte sonst zwei Warnungen je Sekunde. Das Protokoll fasst 150
  // Eintraege - die echte Vorgeschichte waere nach 75 s verdraengt, und
  // jede Zeile geht zusaetzlich in die Datei im Flash.
  // -1 heisst "nichts gemerkt".
  float adjust_logged_request_ = -1.0f;
  float adjust_logged_target_ = -1.0f;

  /// Bis wann der Anlaufstoss gehalten wird (0 = kein Stoss aktiv).
  /// Der Regler laesst den Motor erst ab rund 11 % Gas anlaufen; eine
  /// Rampe aus dem Stillstand braucht deshalb einen Anstoss, der lange
  /// genug steht.
  uint32_t kick_until_ms_ = 0;

  uint32_t arming_started_ms_ = 0;
  uint32_t energized_since_ms_ = 0;
  Fault pending_fault_{};   ///< leichter Fehler, Rampe laeuft noch
  bool stopping_due_to_fault_ = false;
};

}  // namespace wk

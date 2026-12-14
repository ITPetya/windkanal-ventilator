// SPDX-License-Identifier: MIT
// Driving a resonance run step by step.
// =====================================================================
// Ablauf des Resonanzlaufs: verbindet ResonanceSweep mit dem
// FanController und der Messkette
//
// Der Runner
//   * fuehrt den Sollwert des Controllers (ueber setSweepSetpoint),
//   * mittelt die Messwerte je Stufe ueber das Messfenster,
//   * bricht ab, wenn die Vibration die Abbruchschwelle des Laufs
//     erreicht (deutlich unterhalb der Abschaltschwelle der Anlage),
//   * wertet am Ende aus und bietet das Ergebnis zur Uebernahme als
//     Sperrbereiche an.
//
// Die Uebernahme ist ein getrennter Schritt: Der Bediener sieht die
// Messreihe und die vorgeschlagenen Baender erst in der Oberflaeche und
// bestaetigt dann. Ein Lauf veraendert also nie unbemerkt die
// Sperrbereiche.
//
// Hardwarefrei und damit vollstaendig im Host-Test pruefbar - inklusive
// des Zusammenspiels mit dem Streckenmodell aus Simulation.h, in dem
// zwei kuenstliche Resonanzen stecken.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

#include "Config.h"
#include "EventLog.h"
#include "FanController.h"
#include "Resonance.h"
#include "Types.h"

namespace wk {

class ResonanceRunner {
 public:
  ResonanceRunner(FanController& controller, Config& config, EventLog& log);

  /// Startet den Lauf. `n_from`/`n_to` = 0 heisst: Werte aus der
  /// Konfiguration.
  CommandResult start(uint32_t t_ms, float n_from = 0.0f, float n_to = 0.0f);
  void abort(const std::string& why, uint32_t t_ms);

  bool active() const { return sweep_.active(); }
  bool hasResult() const { return has_result_; }

  /// Im Regeltakt NACH FanController::update() aufrufen.
  void update(uint32_t t_ms, const SensorSnapshot& sensors,
              const ControllerStatus& status);

  const ResonanceSweep& sweep() const { return sweep_; }
  const ResonanceAnalysis& analysis() const { return analysis_; }

  /// Uebernimmt die gefundenen Baender in die Konfiguration.
  /// `replace_automatic`: vorherige automatische Baender vorher loeschen.
  CommandResult applyResult(bool replace_automatic, uint32_t t_ms);

  /// Fortschritt 0..1 und Klartextphase fuer die Anzeige.
  float progress() const { return sweep_.progress(); }
  SweepPhase phase() const { return sweep_.phase(); }

 private:
  void resetAccumulator();
  void finish(uint32_t t_ms);

  FanController& ctrl_;
  Config& cfg_;
  EventLog& log_;
  ResonanceSweep sweep_;
  ResonanceAnalysis analysis_{};
  bool has_result_ = false;
  bool measuring_ = false;

  // Mittelwertbildung ueber das Messfenster
  uint32_t samples_ = 0;
  double sum_rms_ = 0.0;
  double sum_o1_ = 0.0;
  double sum_ob_ = 0.0;
  double sum_i_ = 0.0;
  double sum_p_ = 0.0;
  double sum_t_ = 0.0;
  double sum_u_ = 0.0;
  double sum_n_ = 0.0;
  float peak_ = 0.0f;
};

}  // namespace wk

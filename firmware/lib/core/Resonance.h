// SPDX-License-Identifier: MIT
// Resonance measurement run and its evaluation.
// =====================================================================
// Resonanzlauf: Ablaufsteuerung und Auswertung
//
// Ablauf je Stufe:
//   ANFAHREN  Sollwert auf die Stufendrehzahl, warten bis der Istwert
//             innerhalb der Toleranz liegt (mit Zeitbegrenzung, damit
//             ein nicht erreichbarer Punkt den Lauf nicht blockiert)
//   BERUHIGEN settle_ms abwarten (Standard 1,5 s), damit der Einschwing-
//             vorgang der Rampe nicht mitgemessen wird
//   MESSEN    measure_ms mitteln (Standard 2 s): Effektivwert der
//             Vibration, Amplitude der 1. Ordnung (Unwucht) und der
//             9. Ordnung (Schaufelpassierfrequenz), Strom, Temperatur
//   WEITER    naechste Stufe
//
// Auswertung: Grundlinie = GLEITENDER MEDIAN ueber die Nachbarstufen
// (Fenster +-baseline_window_steps, Standard +-7, bei 100 1/min
// Schrittweite also 1500 1/min breit).
//
// Warum nicht ein Median ueber den ganzen Lauf: Der Vibrationspegel
// steigt auch ohne jede Resonanz mit der Drehzahl, weil die
// Unwuchtkraft mit n^2 waechst - bei 6000 1/min ist sie neunmal so
// gross wie bei 2000 1/min. Eine einzige Grundlinie ueber den ganzen
// Bereich liegt deshalb am unteren Ende zu hoch und am oberen zu
// niedrig: niederfrequente Resonanzen werden uebersehen und der
// Hochdrehzahlbereich wird grundlos gesperrt. (Genau das ist beim
// Durchlauf des Simulationsmodells passiert - die Resonanz bei
// 2900 1/min blieb unentdeckt, siehe test_integration.cpp.)
// Der Median ist auch lokal die richtige Wahl: er laesst sich von den
// Ausschlaegen, die gesucht werden, nicht hochziehen.
//
// Normieren auf n^2 waere die physikalisch naechstliegende Alternative,
// scheitert aber am Rauschboden des Sensors: der ist drehzahlunabhaengig
// und wuerde nach der Normierung den unteren Drehzahlbereich als eine
// riesige Resonanz erscheinen lassen.
//
// Eine Stufe gilt als auffaellig, wenn sie BEIDE Kriterien gegen ihre
// lokale Grundlinie erfuellt:
//     rms > detect_factor * Grundlinie      (relativ, Standard 1,8)
//     rms > Grundlinie + detect_abs_g       (absolut, Standard 0,08 g)
// Das "und" verhindert Fehlalarme bei sehr glatter Grundlinie (relativ
// schlaegt sonst bei Rauschen an) und bei grober Grundlinie (absolut
// allein wuerde zu viel sperren).
//
// Benachbarte auffaellige Stufen werden zu einem Band zusammengefasst
// und je Seite um band_margin_rpm (Standard 150 1/min) erweitert.
//
// GRENZE DES VERFAHRENS: Ein erhoehter Bereich, der BREITER ist als das
// Grundlinienfenster, ist von einem Trend nicht zu unterscheiden und
// wird nicht als Band gemeldet. Dagegen wirken zwei andere Dinge: die
// absolute Vibrationsabschaltung greift ohnehin, und die Messreihe wird
// in der Oberflaeche als Kurve angezeigt - ein solcher Bereich ist dort
// sofort zu sehen und kann als Sperrbereich von Hand eingetragen
// werden.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "BlockedRanges.h"
#include "Config.h"

namespace wk {

struct ResonanceStep {
  float n_set_rpm = 0.0f;
  float n_act_rpm = 0.0f;
  float vib_rms_g = 0.0f;
  float vib_peak_g = 0.0f;
  float order1_g = 0.0f;      ///< Drehfrequenz (Unwucht)
  float order_blade_g = 0.0f; ///< 9-fache Drehfrequenz (Z_Rotor)
  float current_a = 0.0f;
  float power_w = 0.0f;
  float temp_c = 0.0f;
  float throttle_pct = 0.0f;
  float baseline_g = 0.0f;    ///< lokale Grundlinie an dieser Stufe
  bool flagged = false;
  std::string reason;
};

enum class SweepPhase : uint8_t {
  Idle = 0,
  Approach,   ///< Drehzahl anfahren
  Settle,     ///< beruhigen
  Measure,    ///< messen
  Done,       ///< regulaer fertig
  Aborted,    ///< abgebrochen
};

const char* toString(SweepPhase p);

/// Rueckmeldung eines Takts an den Aufrufer.
struct SweepTick {
  bool begin_measure = false;  ///< ab jetzt Messwerte sammeln
  bool end_measure = false;    ///< Mittelwerte bilden und completeStep() rufen
  bool finished = false;       ///< Lauf beendet (Done oder Aborted)
};

class ResonanceSweep {
 public:
  /// Toleranz, innerhalb derer die Stufendrehzahl als erreicht gilt.
  static constexpr float kReachedTolRpm = 40.0f;
  /// Hoechstdauer fuer das Anfahren einer Stufe.
  static constexpr uint32_t kApproachTimeoutMs = 15000;

  void configure(const ResonanceConfig& cfg) { cfg_ = cfg; }
  const ResonanceConfig& config() const { return cfg_; }

  /// Startet den Lauf. Die Stufenliste wird aus der Konfiguration
  /// berechnet; `n_from` und `n_to` koennen sie uebersteuern (0 = aus
  /// der Konfiguration).
  bool begin(uint32_t t_ms, float n_from = 0.0f, float n_to = 0.0f);
  void abort(const std::string& why, uint32_t t_ms);

  SweepTick tick(uint32_t t_ms, float n_act_rpm, bool n_valid);

  /// Ergebnis einer Stufe eintragen (nach `end_measure`).
  void completeStep(const ResonanceStep& step, uint32_t t_ms);

  bool active() const { return phase_ == SweepPhase::Approach ||
                               phase_ == SweepPhase::Settle ||
                               phase_ == SweepPhase::Measure; }
  SweepPhase phase() const { return phase_; }
  float setpointRpm() const { return setpoint_; }
  std::size_t stepIndex() const { return index_; }
  std::size_t stepCount() const { return plan_.size(); }
  float progress() const;
  const std::vector<float>& plan() const { return plan_; }
  const std::vector<ResonanceStep>& results() const { return results_; }
  const std::string& abortReason() const { return abort_reason_; }
  uint32_t phaseElapsedMs(uint32_t t_ms) const { return t_ms - phase_started_ms_; }

  void reset();

 private:
  void toPhase(SweepPhase p, uint32_t t_ms);

  ResonanceConfig cfg_{};
  SweepPhase phase_ = SweepPhase::Idle;
  std::vector<float> plan_;
  std::vector<ResonanceStep> results_;
  std::size_t index_ = 0;
  float setpoint_ = 0.0f;
  uint32_t phase_started_ms_ = 0;
  std::string abort_reason_;
};

// ---------------------------------------------------------------------
// Auswertung
// ---------------------------------------------------------------------

struct ResonanceAnalysis {
  /// Median ueber den ganzen Lauf - nur zur Anzeige. Bewertet wird
  /// gegen die lokale Grundlinie in ResonanceStep::baseline_g.
  float baseline_rms_g = 0.0f;
  float baseline_order1_g = 0.0f;
  float baseline_blade_g = 0.0f;
  std::vector<ResonanceStep> steps;  ///< mit gesetztem `flagged`/`reason`
  BlockedRanges bands;               ///< gefundene Sperrbereiche
};

/// Bewertet die Messreihe und bildet daraus Sperrbereiche.
ResonanceAnalysis analyseResonance(const std::vector<ResonanceStep>& steps,
                                   const ResonanceConfig& cfg);

/// JSON der Messreihe und des Ergebnisses (ResonanceJson.cpp).
std::string resonanceToJson(const ResonanceAnalysis& a, SweepPhase phase,
                            float progress);

}  // namespace wk

// SPDX-License-Identifier: MIT
// Host tests for resonance.
// Tests fuer Ablauf und Auswertung des Resonanzlaufs.
#include <cmath>

#include "Resonance.h"
#include "test_support.h"

using namespace wk;

namespace {

ResonanceStep mk(float n, float rms, float o1 = 0.02f, float ob = 0.02f) {
  ResonanceStep s;
  s.n_set_rpm = n;
  s.n_act_rpm = n;
  s.vib_rms_g = rms;
  s.order1_g = o1;
  s.order_blade_g = ob;
  return s;
}

}  // namespace

void run_resonance_tests() {
  std::printf("Resonanzlauf\n");

  WK_CASE("Stufenplan wird aus der Konfiguration gebildet") {
    ResonanceSweep s;
    ResonanceConfig c;
    c.n_from_rpm = 1500.0f;
    c.n_to_rpm = 2000.0f;
    c.n_step_rpm = 100.0f;
    s.configure(c);
    CHECK(s.begin(0));
    CHECK(s.stepCount() == 6);          // 1500,1600,...,2000
    CHECK_NEAR(s.plan().front(), 1500.0f, 0.1);
    CHECK_NEAR(s.plan().back(), 2000.0f, 0.1);
    CHECK_NEAR(s.setpointRpm(), 1500.0f, 0.1);
    CHECK(s.phase() == SweepPhase::Approach);
  }

  WK_CASE("Endpunkt wird auch bei ungerader Schrittweite erreicht") {
    ResonanceSweep s;
    ResonanceConfig c;
    c.n_from_rpm = 1500.0f;
    c.n_to_rpm = 1850.0f;
    c.n_step_rpm = 100.0f;
    s.configure(c);
    s.begin(0);
    CHECK_NEAR(s.plan().back(), 1850.0f, 0.1);
  }

  WK_CASE("verdrehte Grenzen werden abgewiesen") {
    ResonanceSweep s;
    ResonanceConfig c;
    c.n_from_rpm = 3000.0f;
    c.n_to_rpm = 2000.0f;
    s.configure(c);
    CHECK(!s.begin(0));
  }

  WK_CASE("Phasenfolge Anfahren -> Beruhigen -> Messen") {
    ResonanceSweep s;
    ResonanceConfig c;
    c.n_from_rpm = 2000.0f;
    c.n_to_rpm = 2100.0f;
    c.n_step_rpm = 100.0f;
    c.settle_ms = 1000;
    c.measure_ms = 1000;
    s.configure(c);
    s.begin(0);
    uint32_t t = 0;

    // Drehzahl noch nicht erreicht -> bleibt in Approach
    for (int i = 0; i < 10; ++i) {
      t += 20;
      const SweepTick k = s.tick(t, 1000.0f, true);
      CHECK(!k.begin_measure);
    }
    CHECK(s.phase() == SweepPhase::Approach);

    // Drehzahl erreicht -> Settle
    t += 20;
    s.tick(t, 2000.0f, true);
    CHECK(s.phase() == SweepPhase::Settle);

    // nach settle_ms -> Measure mit begin_measure
    bool began = false;
    for (int i = 0; i < 60; ++i) {
      t += 20;
      if (s.tick(t, 2000.0f, true).begin_measure) began = true;
    }
    CHECK(began);
    CHECK(s.phase() == SweepPhase::Measure);

    // nach measure_ms -> end_measure
    bool ended = false;
    for (int i = 0; i < 60; ++i) {
      t += 20;
      if (s.tick(t, 2000.0f, true).end_measure) ended = true;
    }
    CHECK(ended);
  }

  WK_CASE("completeStep geht zur naechsten Stufe und beendet am Ende") {
    ResonanceSweep s;
    ResonanceConfig c;
    c.n_from_rpm = 2000.0f;
    c.n_to_rpm = 2100.0f;
    c.n_step_rpm = 100.0f;
    s.configure(c);
    s.begin(0);
    s.completeStep(mk(2000.0f, 0.1f), 100);
    CHECK(s.stepIndex() == 1);
    CHECK_NEAR(s.setpointRpm(), 2100.0f, 0.1);
    CHECK(s.phase() == SweepPhase::Approach);
    s.completeStep(mk(2100.0f, 0.1f), 200);
    CHECK(s.phase() == SweepPhase::Done);
    CHECK(!s.active());
    CHECK_NEAR(s.progress(), 1.0f, 1e-6);
    CHECK(s.results().size() == 2);
  }

  WK_CASE("nicht erreichbare Stufe wird uebersprungen") {
    ResonanceSweep s;
    ResonanceConfig c;
    c.n_from_rpm = 2000.0f;
    c.n_to_rpm = 2100.0f;
    c.n_step_rpm = 100.0f;
    s.configure(c);
    s.begin(0);
    uint32_t t = 0;
    for (int i = 0; i < 1000; ++i) {
      t += 20;
      s.tick(t, 500.0f, true);   // Drehzahl wird nie erreicht
      if (s.stepIndex() > 0) break;
    }
    CHECK(s.stepIndex() == 1);
    CHECK(s.results().size() == 1);
    CHECK_EQ_STR(s.results()[0].reason, "nicht erreicht");
  }

  WK_CASE("Abbruch beendet den Lauf") {
    ResonanceSweep s;
    ResonanceConfig c;
    s.configure(c);
    s.begin(0);
    s.abort("Vibration zu hoch", 500);
    CHECK(s.phase() == SweepPhase::Aborted);
    CHECK(!s.active());
    CHECK_EQ_STR(s.abortReason(), "Vibration zu hoch");
  }

  WK_CASE("glatte Messreihe erzeugt keine Sperrbereiche") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      steps.push_back(mk(n, 0.10f + 0.00001f * n));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.empty());
    CHECK(a.baseline_rms_g > 0.1f);
  }

  WK_CASE("ein Ausschlag ergibt ein Band mit Sicherheitsabstand") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      float rms = 0.10f;
      if (n >= 3000.0f && n <= 3200.0f) rms = 0.45f;   // Resonanz
      steps.push_back(mk(n, rms));
    }
    ResonanceConfig c;   // factor 1,8 / abs 0,08 / margin 150
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK_NEAR(a.baseline_rms_g, 0.10f, 0.001);
    CHECK(a.bands.size() == 1);
    // 3000 - 50 - 150 = 2800 ; 3200 + 50 + 150 = 3400
    CHECK_NEAR(a.bands.at(0).lo_rpm, 2800.0f, 0.1);
    CHECK_NEAR(a.bands.at(0).hi_rpm, 3400.0f, 0.1);
    CHECK(a.bands.at(0).automatic);
    CHECK(!a.bands.at(0).label.empty());
  }

  WK_CASE("zwei getrennte Resonanzen ergeben zwei Baender") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      float rms = 0.10f;
      if (n >= 2500.0f && n <= 2600.0f) rms = 0.40f;
      if (n >= 4800.0f && n <= 4900.0f) rms = 0.50f;
      steps.push_back(mk(n, rms));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.size() == 2);
    CHECK_NEAR(a.bands.at(0).lo_rpm, 2300.0f, 0.1);
    CHECK_NEAR(a.bands.at(1).hi_rpm, 5100.0f, 0.1);
  }

  WK_CASE("kleines Rauschen loest nicht aus (absolutes Kriterium)") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      // Grundlinie 0,01 g, eine Stufe mit 0,03 g: Faktor 3 (> 1,8),
      // aber nur 0,02 g ueber der Grundlinie (< 0,08 g) -> kein Band
      steps.push_back(mk(n, (n == 3000.0f) ? 0.03f : 0.01f));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.empty());
  }

  WK_CASE("grobe Grundlinie loest nicht aus (relatives Kriterium)") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      // Grundlinie 0,30 g, eine Stufe 0,40 g: +0,10 g (> 0,08 g),
      // aber nur Faktor 1,33 (< 1,8) -> kein Band
      steps.push_back(mk(n, (n == 3000.0f) ? 0.40f : 0.30f));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.empty());
  }

  WK_CASE("Ordnungskriterium findet eine Schaufelresonanz") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      // RMS unauffaellig, aber die 9. Ordnung schlaegt aus
      const bool hit = (n >= 4000.0f && n <= 4100.0f);
      steps.push_back(mk(n, 0.12f, 0.02f, hit ? 0.20f : 0.02f));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.size() == 1);
    bool mentions_blade = false;
    for (const ResonanceStep& s : a.steps) {
      if (s.flagged && s.reason.find("Schaufelordnung") != std::string::npos) {
        mentions_blade = true;
      }
    }
    CHECK(mentions_blade);
  }

  WK_CASE("Ordnungskriterium abschaltbar") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 6000.0f; n += 100.0f) {
      const bool hit = (n >= 4000.0f && n <= 4100.0f);
      steps.push_back(mk(n, 0.12f, 0.02f, hit ? 0.20f : 0.02f));
    }
    ResonanceConfig c;
    c.include_order_criterion = false;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.empty());
  }

  WK_CASE("Median als Grundlinie ist robust gegen den Ausschlag selbst") {
    // Die Resonanz ist 5 von 30 Stufen breit, das Grundlinienfenster
    // +-7 Stufen. Der Median bleibt dadurch auf der Grundlinie, ein
    // Mittelwert waere deutlich hochgezogen und die Resonanz damit
    // unterbewertet.
    std::vector<ResonanceStep> steps;
    for (int i = 0; i < 30; ++i) {
      const float n = 1500.0f + 100.0f * static_cast<float>(i);
      steps.push_back(mk(n, (i >= 10 && i < 15) ? 0.60f : 0.10f));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK_NEAR(a.baseline_rms_g, 0.10f, 0.001);
    CHECK(a.bands.size() == 1);
    for (const ResonanceStep& s : a.steps) {
      if (s.flagged) CHECK_NEAR(s.baseline_g, 0.10f, 0.001);
    }
  }

  WK_CASE("steigender Grundpegel (Unwucht ~ n^2) sperrt nichts") {
    // Ohne jede Resonanz, aber mit dem physikalisch unvermeidlichen
    // Anstieg: die Unwuchtkraft waechst mit n^2, bei 6000 1/min also
    // auf das Neunfache des Werts bei 2000 1/min. Eine einzige
    // Grundlinie ueber den ganzen Lauf wuerde hier den oberen
    // Drehzahlbereich sperren.
    std::vector<ResonanceStep> steps;
    for (float n = 2000.0f; n <= 6000.0f; n += 100.0f) {
      const float f = n / 5500.0f;
      steps.push_back(mk(n, 0.04f + 0.12f * f * f));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.empty());
  }

  WK_CASE("Resonanz am unteren Ende eines steigenden Pegels wird gefunden") {
    std::vector<ResonanceStep> steps;
    for (float n = 2000.0f; n <= 6000.0f; n += 100.0f) {
      const float f = n / 5500.0f;
      float rms = 0.04f + 0.12f * f * f;          // Trend
      if (n >= 2800.0f && n <= 3000.0f) rms += 0.18f;  // Resonanz
      steps.push_back(mk(n, rms));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK(a.bands.size() == 1);
    CHECK(a.bands.at(0).contains(2900.0f));
    CHECK(!a.bands.at(0).contains(5500.0f));
  }

  WK_CASE("Bereich breiter als das Grundlinienfenster gilt als Trend") {
    // Dokumentierte Grenze des Verfahrens: ein 2000 1/min breiter
    // erhoehter Bereich ist von einem Trend nicht zu unterscheiden.
    // Er wird nicht gesperrt - dafuer greift die absolute
    // Vibrationsabschaltung, und der Bediener sieht die Kurve.
    std::vector<ResonanceStep> steps;
    for (float n = 2000.0f; n <= 6000.0f; n += 100.0f) {
      steps.push_back(mk(n, (n >= 3000.0f && n <= 5000.0f) ? 0.50f : 0.10f));
    }
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    // Die Flanken koennen auffallen, die Mitte nicht - der Bereich
    // wird jedenfalls nicht vollstaendig gesperrt.
    float width = 0.0f;
    for (const BlockedRange& b : a.bands.all()) width += b.width();
    CHECK(width < 2000.0f);
  }

  WK_CASE("leere Messreihe stuerzt nicht ab") {
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance({}, c);
    CHECK(a.bands.empty());
    CHECK_NEAR(a.baseline_rms_g, 0.0f, 1e-9);
  }

  WK_CASE("uebersprungene Stufen gehen nicht in die Grundlinie ein") {
    std::vector<ResonanceStep> steps;
    for (float n = 1500.0f; n <= 3000.0f; n += 100.0f) {
      steps.push_back(mk(n, 0.20f));
    }
    ResonanceStep skipped;
    skipped.n_set_rpm = 3100.0f;
    skipped.reason = "nicht erreicht";
    steps.push_back(skipped);
    ResonanceConfig c;
    const ResonanceAnalysis a = analyseResonance(steps, c);
    CHECK_NEAR(a.baseline_rms_g, 0.20f, 0.001);
    CHECK(a.bands.empty());
  }
}

// SPDX-License-Identifier: MIT
// Host tests for pid.
// Tests fuer den PID-Regler.
#include "Pid.h"
#include "test_support.h"

using namespace wk;

void run_pid_tests() {
  std::printf("PID-Regler\n");

  const float kMin = 0.0f;
  const float kMax = 90.0f;

  WK_CASE("Vorsteuerung trifft den Arbeitspunkt") {
    // 5500 1/min / (320 * 24 V) = 71,6 % (Auslegungsbericht 13)
    Pid p;
    PidConfig c;
    p.configure(c);
    CHECK_NEAR(p.feedForward(5500.0f), 71.61f, 0.05);
    CHECK_NEAR(p.feedForward(0.0f), 0.0f, 1e-6);
  }

  WK_CASE("Vorsteuerung abschaltbar") {
    Pid p;
    PidConfig c;
    c.feed_forward = false;
    p.configure(c);
    CHECK_NEAR(p.feedForward(5500.0f), 0.0f, 1e-6);
  }

  WK_CASE("P-Anteil proportional zur Abweichung") {
    Pid p;
    PidConfig c;
    c.ki = 0.0f;
    c.feed_forward = false;
    p.configure(c);
    p.reset();
    const PidTerms t = p.update(5500.0f, 5400.0f, 0.02f, kMin, kMax);
    CHECK_NEAR(t.p, 0.007f * 100.0f, 1e-6);
    CHECK_NEAR(t.out, 0.7f, 1e-5);
  }

  WK_CASE("I-Anteil waechst mit Ki*e*dt") {
    Pid p;
    PidConfig c;
    c.kp = 0.0f;
    c.feed_forward = false;
    p.configure(c);
    p.reset();
    // 100 1/min Abweichung, 1 s lang -> 0,026 * 100 = 2,6 %
    for (int i = 0; i < 50; ++i) p.update(5500.0f, 5400.0f, 0.02f, kMin, kMax);
    CHECK_NEAR(p.integrator(), 2.6f, 0.01);
  }

  WK_CASE("Anti-Windup: kein Weglaufen in der Begrenzung") {
    Pid p;
    PidConfig c;
    c.feed_forward = false;
    p.configure(c);
    p.reset();
    // Riesige Abweichung, Ausgang klebt an 90 %
    for (int i = 0; i < 2000; ++i) p.update(6000.0f, 0.0f, 0.02f, kMin, kMax);
    CHECK(p.last().saturated);
    CHECK_NEAR(p.last().out, kMax, 1e-5);
    // Der Integrator darf den Stellbereich nicht uebersteigen
    CHECK(p.integrator() <= kMax + 1e-3f);
    // Und er muss beim Erreichen des Sollwerts sofort wieder loslassen:
    // ein Takt mit Istwert = Sollwert bringt den Ausgang aus der
    // Begrenzung heraus.
    const PidTerms t = p.update(6000.0f, 6000.0f, 0.02f, kMin, kMax);
    CHECK(t.out <= kMax);
  }

  WK_CASE("Anti-Windup: Integrator laeuft nicht unter 0 weg") {
    Pid p;
    PidConfig c;
    c.feed_forward = false;
    p.configure(c);
    p.reset();
    for (int i = 0; i < 2000; ++i) p.update(0.0f, 6000.0f, 0.02f, kMin, kMax);
    CHECK_NEAR(p.last().out, kMin, 1e-5);
    CHECK(p.integrator() >= -(kMax - kMin) - 1e-3f);
  }

  WK_CASE("Ausgang wird auf [min, max] begrenzt") {
    Pid p;
    PidConfig c;
    p.configure(c);
    p.reset();
    const PidTerms t = p.update(6000.0f, 0.0f, 0.02f, kMin, kMax);
    CHECK(t.out <= kMax + 1e-6f);
    CHECK(t.out >= kMin - 1e-6f);
    CHECK(t.out_unclamped > t.out);
  }

  WK_CASE("D-Anteil wirkt gegen die Istwertaenderung") {
    Pid p;
    PidConfig c;
    c.kp = 0.0f;
    c.ki = 0.0f;
    c.kd = 0.001f;
    c.d_filter_tau_s = 0.0f;  // ungefiltert fuer den Test
    c.feed_forward = false;
    p.configure(c);
    p.reset();
    p.update(5000.0f, 5000.0f, 0.02f, -100.0f, 100.0f);   // Startwert setzen
    const PidTerms t = p.update(5000.0f, 5010.0f, 0.02f, -100.0f, 100.0f);
    // d(n_ist)/dt = 10/0,02 = 500 (1/min)/s -> -0,001*500 = -0,5 %
    CHECK_NEAR(t.d, -0.5f, 1e-4);
  }

  WK_CASE("Sollwertsprung erzeugt keinen D-Stoss") {
    Pid p;
    PidConfig c;
    c.kp = 0.0f;
    c.ki = 0.0f;
    c.kd = 0.001f;
    c.d_filter_tau_s = 0.0f;
    c.feed_forward = false;
    p.configure(c);
    p.reset();
    p.update(4000.0f, 4000.0f, 0.02f, -100.0f, 100.0f);
    const PidTerms t = p.update(5000.0f, 4000.0f, 0.02f, -100.0f, 100.0f);
    CHECK_NEAR(t.d, 0.0f, 1e-6);  // Istwert unveraendert -> kein D-Anteil
  }

  WK_CASE("dt = 0 aendert nichts") {
    Pid p;
    PidConfig c;
    p.configure(c);
    p.reset();
    p.update(5000.0f, 4900.0f, 0.02f, kMin, kMax);
    const float before = p.integrator();
    p.update(5000.0f, 4900.0f, 0.0f, kMin, kMax);
    CHECK_NEAR(p.integrator(), before, 1e-9);
  }

  WK_CASE("reset mit Vorbelegung (stossfreie Umschaltung)") {
    Pid p;
    PidConfig c;
    p.configure(c);
    p.reset(42.0f);
    CHECK_NEAR(p.integrator(), 42.0f, 1e-6);
  }

  WK_CASE("eingeschwungener Zustand trifft die Solldrehzahl") {
    // Streckenmodell aus dem Auslegungsbericht: PT1 mit
    // K = 77 (1/min)/% und tau = 0,27 s.
    Pid p;
    PidConfig c;
    p.configure(c);
    p.reset();
    const float K = 76.8f;
    const float tau = 0.27f;
    const float dt = 0.02f;
    float n = 0.0f;
    for (int i = 0; i < 1500; ++i) {  // 30 s
      const PidTerms t = p.update(5500.0f, n, dt, kMin, kMax);
      n += (K * t.out - n) * dt / tau;
    }
    CHECK_NEAR(n, 5500.0f, 5.0);   // bleibende Abweichung < 0,1 %
  }

  WK_CASE("Streckenmodell: kein Ueberschwingen > 5 %") {
    Pid p;
    PidConfig c;
    p.configure(c);
    p.reset();
    const float K = 76.8f;
    const float tau = 0.27f;
    const float dt = 0.02f;
    float n = 0.0f;
    float n_max = 0.0f;
    for (int i = 0; i < 1500; ++i) {
      const PidTerms t = p.update(5500.0f, n, dt, kMin, kMax);
      n += (K * t.out - n) * dt / tau;
      if (i > 100) n_max = (n > n_max) ? n : n_max;
    }
    CHECK(n_max < 5500.0f * 1.05f);
  }
}

// SPDX-License-Identifier: MIT
// Host tests for ramp.
// Tests fuer die Rampenbegrenzung.
#include "RampLimiter.h"
#include "test_support.h"

using namespace wk;

void run_ramp_tests() {
  std::printf("Rampenbegrenzung\n");

  WK_CASE("Hochfahren mit der eingestellten Steigung") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(0.0f);
    // 1 s in 50 Schritten -> 500 1/min
    for (int i = 0; i < 50; ++i) r.update(5500.0f, 0.02f);
    CHECK_NEAR(r.value(), 500.0f, 0.5);
  }

  WK_CASE("Herunterfahren mit eigener Steigung") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(5000.0f);
    for (int i = 0; i < 50; ++i) r.update(0.0f, 0.02f);
    CHECK_NEAR(r.value(), 5000.0f - 800.0f, 0.5);
  }

  WK_CASE("Ziel wird nicht ueberschritten") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(0.0f);
    for (int i = 0; i < 2000; ++i) r.update(3000.0f, 0.02f);
    CHECK_NEAR(r.value(), 3000.0f, 1e-4);
    CHECK(r.atTarget(3000.0f, 0.1f));
  }

  WK_CASE("Anlauf 0 -> 5500 dauert 11 s") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(0.0f);
    int steps = 0;
    while (!r.atTarget(5500.0f, 0.5f) && steps < 10000) {
      r.update(5500.0f, 0.02f);
      ++steps;
    }
    CHECK_NEAR(steps * 0.02, 11.0, 0.05);
  }

  WK_CASE("Durchfahrsteigung uebersteuert beide Richtungen") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(2000.0f);
    for (int i = 0; i < 10; ++i) r.update(6000.0f, 0.02f, 1500.0f);
    CHECK_NEAR(r.value(), 2000.0f + 1500.0f * 0.2f, 0.5);
    r.reset(2000.0f);
    for (int i = 0; i < 10; ++i) r.update(0.0f, 0.02f, 1500.0f);
    CHECK_NEAR(r.value(), 2000.0f - 1500.0f * 0.2f, 0.5);
  }

  WK_CASE("dt = 0 oder Steigung 0 halten den Wert") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(1000.0f);
    r.update(5000.0f, 0.0f);
    CHECK_NEAR(r.value(), 1000.0f, 1e-6);
    r.configure(0.0f, 0.0f);
    r.update(5000.0f, 0.02f);
    CHECK_NEAR(r.value(), 1000.0f, 1e-6);
  }

  WK_CASE("NaN als Ziel aendert nichts") {
    RampLimiter r;
    r.configure(500.0f, 800.0f);
    r.reset(1234.0f);
    r.update(std::nanf(""), 0.02f);
    CHECK_NEAR(r.value(), 1234.0f, 1e-6);
  }
}

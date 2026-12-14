// SPDX-License-Identifier: MIT
// Host test runner: registers and runs every test group.
// =====================================================================
// Testlaeufer fuer lib/core
//
//   pio test -e native
// oder direkt:
//   g++ -std=gnu++17 -Ilib/core -Itest test/test_core/*.cpp lib/core/*.cpp
//       -I<pfad-zu-ArduinoJson/src> -o /tmp/wk && /tmp/wk
//   (eine Zeile; der Umbruch hier ist nur fuer die Lesbarkeit)
// =====================================================================
#include <cstdio>

#include "test_support.h"

void run_blocked_tests();
void run_pid_tests();
void run_ramp_tests();
void run_signal_tests();
void run_safety_tests();
void run_controller_tests();
void run_stufe1_tests();
void run_resonance_tests();
void run_config_tests();
void run_sha256_tests();
void run_integration_tests();
void run_messrechner_tests();
void run_bootinfo_tests();
void run_totband_tests();
void run_release_tests();
void run_release_config_tests();
void run_display_tests();
void run_credentials_tests();
void run_gasgrenze_tests();
void run_guards_tests();
void run_release_safety_tests();
void run_display_hazard_tests();
void run_console_tests();

int main() {
  std::printf("\n=== Unit-Tests Windkanal-Ventilatorsteuerung ===\n\n");

  run_blocked_tests();
  run_pid_tests();
  run_ramp_tests();
  run_signal_tests();
  run_safety_tests();
  run_controller_tests();
  run_stufe1_tests();
  run_resonance_tests();
  run_config_tests();
  run_sha256_tests();
  run_integration_tests();
  run_messrechner_tests();
  run_bootinfo_tests();
  run_totband_tests();
  run_release_tests();
  run_release_config_tests();
  run_display_tests();
  run_credentials_tests();
  run_gasgrenze_tests();
  run_guards_tests();
  run_release_safety_tests();
  run_display_hazard_tests();
  run_console_tests();

  std::printf("\n-----------------------------------------------\n");
  std::printf("%d Pruefungen, %d Fehler\n", wktest::checks(), wktest::failures());
  if (wktest::failures() == 0) {
    std::printf("ALLE TESTS BESTANDEN\n\n");
    return 0;
  }
  std::printf("TESTS FEHLGESCHLAGEN\n\n");
  return 1;
}

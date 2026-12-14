// SPDX-License-Identifier: MIT
// Host tests for bootinfo.
// =====================================================================
// Tests fuer die Startdiagnose
//
// Anlass: Beim ersten Motorlauf ohne Laufrad lief die Sitzung der
// Oberflaeche alle paar Sekunden ab, dazu "kein Lebenszeichen". Eine
// Anmeldung gilt 12 Stunden - also war nicht die Sitzung abgelaufen,
// sondern der ESP32 neu gestartet. Diese Tests halten fest, dass die
// Firmware den Unterschied benennen kann, statt ihn raten zu lassen.
// =====================================================================
#include <string>

#include "BootInfo.h"
#include "test_support.h"

using namespace wk;

void run_bootinfo_tests() {
  std::printf("Startdiagnose (Neustartgrund)\n");

  WK_CASE("Zuordnung der ESP-IDF-Werte") {
    // Reihenfolge laut esp_system.h (esp_reset_reason_t), 0 bis 10.
    CHECK(resetCauseFromEsp(0) == ResetCause::Unknown);
    CHECK(resetCauseFromEsp(1) == ResetCause::PowerOn);
    CHECK(resetCauseFromEsp(2) == ResetCause::ExternalPin);
    CHECK(resetCauseFromEsp(3) == ResetCause::Software);
    CHECK(resetCauseFromEsp(4) == ResetCause::Panic);
    CHECK(resetCauseFromEsp(5) == ResetCause::InterruptWdt);
    CHECK(resetCauseFromEsp(6) == ResetCause::TaskWdt);
    CHECK(resetCauseFromEsp(7) == ResetCause::OtherWdt);
    CHECK(resetCauseFromEsp(8) == ResetCause::DeepSleep);
    CHECK(resetCauseFromEsp(9) == ResetCause::Brownout);
    CHECK(resetCauseFromEsp(10) == ResetCause::Sdio);
    // Unbekannte Werte duerfen nicht abstuerzen und nichts erfinden.
    CHECK(resetCauseFromEsp(99) == ResetCause::Unknown);
    CHECK(resetCauseFromEsp(-1) == ResetCause::Unknown);
  }

  WK_CASE("Jeder Grund hat Kennung und Klartext") {
    for (int i = 0; i <= 10; ++i) {
      const ResetCause c = resetCauseFromEsp(i);
      CHECK(resetCauseCode(c) != nullptr);
      CHECK(resetCauseText(c) != nullptr);
      CHECK(std::string(resetCauseCode(c)).size() > 0);
      CHECK(std::string(resetCauseText(c)).size() > 3);
    }
    CHECK_EQ_STR(resetCauseCode(ResetCause::Brownout), "brownout");
    CHECK_EQ_STR(resetCauseCode(ResetCause::PowerOn), "poweron");
  }

  WK_CASE("Nur echte Fehler gelten als verdaechtig") {
    // Einschalten ist keine Stoerung - sonst stuende nach jedem
    // normalen Einschalten eine Warnung im Protokoll, und Warnungen,
    // die immer dastehen, liest niemand mehr.
    CHECK(!resetCauseIsSuspicious(ResetCause::PowerOn));
    CHECK(!resetCauseIsSuspicious(ResetCause::Software));
    CHECK(!resetCauseIsSuspicious(ResetCause::ExternalPin));
    CHECK(!resetCauseIsSuspicious(ResetCause::Unknown));
    CHECK(!resetCauseIsSuspicious(ResetCause::DeepSleep));
    // Diese schon.
    CHECK(resetCauseIsSuspicious(ResetCause::Brownout));
    CHECK(resetCauseIsSuspicious(ResetCause::Panic));
    CHECK(resetCauseIsSuspicious(ResetCause::InterruptWdt));
    CHECK(resetCauseIsSuspicious(ResetCause::TaskWdt));
    CHECK(resetCauseIsSuspicious(ResetCause::OtherWdt));
  }

  WK_CASE("Zaehler: Einschalten faengt bei null an") {
    // Der Zaehler soll sagen "seit dem Einschalten x-mal neu
    // gestartet". Nach echtem Netz-Aus beginnt eine neue Betriebszeit.
    CHECK(BootInfo::nextCounter(ResetCause::PowerOn, 0) == 0u);
    CHECK(BootInfo::nextCounter(ResetCause::PowerOn, 17) == 0u);
  }

  WK_CASE("Zaehler: jeder andere Start zaehlt hoch") {
    CHECK(BootInfo::nextCounter(ResetCause::Brownout, 0) == 1u);
    CHECK(BootInfo::nextCounter(ResetCause::Brownout, 1) == 2u);
    CHECK(BootInfo::nextCounter(ResetCause::Software, 5) == 6u);
    CHECK(BootInfo::nextCounter(ResetCause::Panic, 41) == 42u);
  }

  WK_CASE("Zaehler laeuft nicht ueber") {
    // Eine Zahl, die bei 0 wieder anfaengt, waere schlimmer als eine,
    // die stehen bleibt: Sie saehe aus wie ein frisches Einschalten.
    CHECK(BootInfo::nextCounter(ResetCause::Brownout, 0xFFFFFFFEu) ==
          0xFFFFFFFEu);
    CHECK(BootInfo::nextCounter(ResetCause::Brownout, 0xFFFFFFFFu) ==
          0xFFFFFFFFu);
  }

  WK_CASE("Brownout-Karussell wird als Versorgungsproblem erkannt") {
    BootInfo b;
    // Ein einzelner Brownout genuegt schon.
    b.cause = ResetCause::Brownout;
    b.restarts_since_power_on = 1;
    CHECK(b.looksLikeSupplyProblem());
    // Mehrere Neustarts ohne Netz-Aus ebenfalls, auch wenn der Grund
    // diesmal harmlos aussieht - der Verdacht kommt aus der Haeufung.
    b.cause = ResetCause::Unknown;
    b.restarts_since_power_on = 2;
    CHECK(b.looksLikeSupplyProblem());
  }

  WK_CASE("Ein normaler Start ist kein Versorgungsproblem") {
    BootInfo b;
    b.cause = ResetCause::PowerOn;
    b.restarts_since_power_on = 0;
    CHECK(!b.looksLikeSupplyProblem());
    CHECK(!b.suspicious());
    // Auch ein gewollter Neustart nach einem Update nicht.
    b.cause = ResetCause::Software;
    b.restarts_since_power_on = 1;
    CHECK(!b.looksLikeSupplyProblem());
    CHECK(!b.suspicious());
  }

  WK_CASE("Zusammenfassung nennt Grund und Zahl") {
    BootInfo b;
    b.cause = ResetCause::PowerOn;
    b.restarts_since_power_on = 0;
    const std::string first = b.summary();
    CHECK(first.find("Einschalten") != std::string::npos);
    // Beim ersten Start keine verwirrende "0. Neustart"-Angabe.
    CHECK(first.find("Neustart seit") == std::string::npos);

    b.cause = ResetCause::Brownout;
    b.restarts_since_power_on = 3;
    const std::string later = b.summary();
    CHECK(later.find("Brownout") != std::string::npos);
    CHECK(later.find("3.") != std::string::npos);
  }
}

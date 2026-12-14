// SPDX-License-Identifier: MIT
// Host tests for the serial console rules.
// =====================================================================
// Tests fuer die Regeln der seriellen Konsole
//
// Anlass: Im Monitor standen Dutzende Statuszeilen mit demselben
// Zeitstempel. Ursache war nicht die Firmware allein, sondern ein
// fremder Schreiber auf der Schnittstelle - auf einem Linux-Rechner
// greift der ModemManager nach jedem neuen seriellen Geraet und
// schickt AT-Befehlsfolgen hinein.
//
// Was hier geprueft wird, ist die Gegenmassnahme: Ein Schwall ist kein
// Tippen. Die Folgen unten sind die echten Sondierungen des
// ModemManager; keine davon darf etwas ausloesen.
// =====================================================================
#include <cstdio>
#include <cstring>

#include "Console.h"
#include "test_support.h"

using namespace wk::console;

namespace {

bool wuerdeAusfuehren(const char* s) {
  return burstWouldExecute(s, std::strlen(s));
}

}  // namespace

void run_console_tests() {
  std::printf("-- Serielle Konsole --\n");

  WK_CASE("Sondierungen des ModemManager loesen nichts aus") {
    // Alle enthalten Kommandozeichen ('+' zum Beispiel) und alle sind
    // laenger als kBurstMax - also werden sie als Schwall verworfen.
    const char* proben[] = {
        "AT\r\n",      "ATI\r\n",       "AT+GCAP\r\n",  "AT+GMM\r\n",
        "AT+CGMM\r\n", "AT+CGMI\r\n",   "ATZ\r\n",      "AT+CPIN?\r\n",
        "AT+GMI\r\n",  "AT+CGDCONT?\r\n", "ATE0\r\n",   "AT&F\r\n",
    };
    for (const char* p : proben) {
      CHECK(!wuerdeAusfuehren(p));
    }
  }

  WK_CASE("Eine eingefuegte Zeile loest nichts aus") {
    // Der zweite haeufige Fall: Jemand fuegt versehentlich Text in das
    // Terminal ein. Darin steckt fast sicher ein 'g' oder ein '+'.
    CHECK(!wuerdeAusfuehren("git status\n"));
    CHECK(!wuerdeAusfuehren("pio run -e esp32_display\n"));
    CHECK(!wuerdeAusfuehren("ja, geht\n"));
  }

  WK_CASE("Tippen geht weiterhin") {
    // Die Regel darf die Konsole nicht unbenutzbar machen.
    CHECK(wuerdeAusfuehren("g"));
    CHECK(wuerdeAusfuehren("s"));
    CHECK(wuerdeAusfuehren("t"));
    CHECK(wuerdeAusfuehren("k"));
    // Mit Zeilenende, wie es ein Terminal schickt.
    CHECK(wuerdeAusfuehren("g\r"));
    CHECK(wuerdeAusfuehren("g\r\n"));
  }

  WK_CASE("Grossbuchstaben sind keine Kommandos") {
    // Die AT-Folgen bestehen fast nur daraus. Faellt diese Pruefung,
    // hat jemand ein Kommando auf einen Grossbuchstaben gelegt - und
    // damit die Konsole wieder fuer den ModemManager geoeffnet.
    for (int c = 'A'; c <= 'Z'; ++c) CHECK(!isCommand(c));
  }

  WK_CASE("Steuerzeichen sind keine Kommandos") {
    // Rauschen auf einer Leitung ohne Gegenstelle besteht zum guten
    // Teil daraus, und ein \0 oder \r darf nicht einmal einen Hinweis
    // drucken.
    for (int c = 0; c < 0x20; ++c) CHECK(!isCommand(c));
    CHECK(!isCommand(0x7F));
    CHECK(!isCommand('\r'));
    CHECK(!isCommand('\n'));
  }

  WK_CASE("Jedes Bewegungskommando ist ein Kommando") {
    // Buchhaltung: Die Liste der Bewegungskommandos darf nicht an der
    // Kommandoliste vorbeilaufen - sonst prueft der Test oben etwas,
    // das die Konsole gar nicht kennt.
    for (int c = 0; c < 128; ++c) {
      if (isMotionCommand(c)) CHECK(isCommand(c));
    }
    CHECK(isMotionCommand('g'));   // Start
    CHECK(isMotionCommand('f'));   // Freigabe
    CHECK(!isMotionCommand('h'));  // Stopp ist keine Bewegung
    CHECK(!isMotionCommand('x'));  // NOT-HALT erst recht nicht
  }

  WK_CASE("Stopp bleibt ein Kommando") {
    // Die Burst-Regel verwirft einen Schwall vollstaendig, also auch
    // ein darin enthaltenes 'h' oder 'x'. Das ist hinnehmbar: Der
    // Not-Aus ist der netzseitige Zwischenstecker, und die Oberflaeche
    // hat ihren eigenen Stopp. Einzeln getippt geht beides weiterhin.
    CHECK(wuerdeAusfuehren("h"));
    CHECK(wuerdeAusfuehren("x"));
  }

  WK_CASE("Die Grenze liegt bei drei Zeichen") {
    CHECK(kBurstMax == 3);
    CHECK(wuerdeAusfuehren("gg"));
    CHECK(wuerdeAusfuehren("ggg"));
    CHECK(!wuerdeAusfuehren("gggg"));
  }

  WK_CASE("Ein Schwall ohne Kommandozeichen ebenfalls nicht") {
    CHECK(!wuerdeAusfuehren("AAAAAAAA"));
    CHECK(!wuerdeAusfuehren(""));
    CHECK(!burstWouldExecute(nullptr, 0));
  }
}

// SPDX-License-Identifier: MIT
// Host tests for credentials.
#include <cstring>
#include <set>
#include <string>

#include "Credentials.h"
#include "test_support.h"

#include <cstdio>

namespace {

/// Vorhersagbarer Zufall fuer den Test.
uint32_t g_state = 0;
uint32_t counterRng() {
  g_state = g_state * 1664525u + 1013904223u;
  return g_state;
}

/// Eine Quelle, die immer dasselbe liefert - der kaputte Fall.
uint32_t stuckRng() { return 7; }

/// Eine Quelle, die nur Werte oberhalb der Verwerfungsgrenze liefert.
uint32_t highRng() { return 0xFFFFFFFFu; }

}  // namespace

void run_credentials_tests() {
  std::printf("Zugangsdaten beim ersten Start\n");
  using namespace credentials;

  WK_CASE("Form") {
    g_state = 12345;
    const std::string p = randomPassword(counterRng);
    // 12 Zeichen + 2 Trenner
    CHECK(p.size() == 14u);
    CHECK(p[4] == '-');
    CHECK(p[9] == '-');
    CHECK(looksGenerated(p));
  }

  WK_CASE("Zeichenvorrat") {
    g_state = 999;
    for (int i = 0; i < 200; ++i) {
      const std::string p = randomPassword(counterRng);
      for (char c : p) {
        if (c == '-') continue;
        CHECK(std::strchr(kAlphabet, c) != nullptr);
      }
    }
  }

  WK_CASE("Die verwechselbaren Zeichen kommen NICHT vor") {
    g_state = 4242;
    std::string all;
    for (int i = 0; i < 300; ++i) all += randomPassword(counterRng);
    for (char bad : std::string("ilo01IOL")) {
      CHECK(all.find(bad) == std::string::npos);
    }
    CHECK(all.find_first_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ") ==
              std::string::npos);
  }

  WK_CASE("Zwei Geraete bekommen nicht dasselbe Passwort") {
    g_state = 1;
    std::set<std::string> seen;
    for (int i = 0; i < 500; ++i) seen.insert(randomPassword(counterRng));
    CHECK(seen.size() == 500u);
  }

  WK_CASE("Jedes Zeichen des Vorrats kommt irgendwann vor") {
    g_state = 777;
    std::set<char> seen;
    for (int i = 0; i < 2000; ++i) {
      for (char c : randomPassword(counterRng)) {
        if (c != '-') seen.insert(c);
      }
    }
    CHECK(seen.size() == (std::size_t)kAlphabetSize);
  }

  WK_CASE("Laenge einstellbar") {
    g_state = 5;
    CHECK(randomPassword(counterRng, 4).size() == 4u);
    CHECK(randomPassword(counterRng, 8).size() == 9u);
    CHECK(randomPassword(counterRng, 0).empty());
    CHECK(randomPassword(nullptr).empty());
  }

  WK_CASE("Kaputte Zufallsquellen haengen nicht") {
    const std::string p = randomPassword(highRng);
    CHECK(p.size() == 14u);
    const std::string q = randomPassword(stuckRng);
    CHECK(q.size() == 14u);
  }

  WK_CASE("looksGenerated erkennt Fremdes") {
    CHECK(!looksGenerated(""));
    CHECK(!looksGenerated("meinPasswort1"));
    CHECK(!looksGenerated("Abcd-efgh-jkmn"));
    CHECK(!looksGenerated("abcl-efgh-jkmn"));
    CHECK(!looksGenerated("abc-defgh-jkmn"));
    CHECK(!looksGenerated("abcd-efgh-"));
    CHECK(looksGenerated("abcd-efgh-jkmn"));
    CHECK(looksGenerated("abcdefgh"));
  }

  WK_CASE("Pruefung eines selbst gesetzten Passworts") {
    CHECK(!checkNewPassword("kurz12").ok);
    CHECK(checkNewPassword("achtzehn").ok);
    CHECK(!checkNewPassword("windkanal24").ok);
    CHECK(!checkNewPassword("Windkanal24").ok);
    CHECK(!checkNewPassword("         ").ok);
    CHECK(checkNewPassword("Rotor-dreht-leise").ok);
    CHECK(std::string(checkNewPassword("kurz").reason_en).find("characters") !=
              std::string::npos);
  }

  WK_CASE("makeInitial wuerfelt nur, was fehlt") {
    g_state = 31337;
    Initial a = makeInitial(counterRng, true, true, true);
    CHECK(!a.ui.empty() && !a.ap.empty() && !a.ota.empty());
    CHECK(a.ui != a.ap && a.ap != a.ota && a.ui != a.ota);

    Initial b = makeInitial(counterRng, false, true, false);
    CHECK(b.ui.empty() && !b.ap.empty() && b.ota.empty());
  }
}

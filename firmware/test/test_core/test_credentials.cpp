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

  WK_CASE("Gewuerfelte Passwoerter wiederholen sich nicht (OTA)") {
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

  WK_CASE("Pruefung eines selbst gesetzten Passworts: nur die Laenge") {
    CHECK(!checkNewPassword("kurz12").ok);
    CHECK(!checkNewPassword("").ok);
    CHECK(checkNewPassword("achtzehn").ok);
    CHECK(checkNewPassword("Rotor-dreht-leise").ok);
    CHECK(std::string(checkNewPassword("kurz").reason_en).find("characters") !=
              std::string::npos);
  }

  WK_CASE("Nur Leerraum ist kein Passwort") {
    CHECK(!checkNewPassword("         ").ok);
    CHECK(!checkNewPassword("\t\t\t\t\t\t\t\t").ok);
    // Leerzeichen IN einem Passwort sind erlaubt.
    CHECK(checkNewPassword("drei kleine worte").ok);
  }

  WK_CASE("Die Sperrliste ist fort - auch der Standardwert geht") {
    // Genau dieser Fall liess niemanden mehr durch: Der Zwangsdialog
    // verlangte ein neues Passwort und verbot zugleich den
    // Standardwert, den die Anleitung nannte.
    CHECK(checkNewPassword(kDefaultUiPassword).ok);
    CHECK(checkNewPassword(kDefaultApPassword).ok);
    CHECK(checkNewPassword("windkanal").ok);
    CHECK(checkNewPassword("windkanal24").ok);
    CHECK(checkNewPassword("passwort").ok);
    CHECK(checkNewPassword("12345678").ok);
  }

  WK_CASE("Die Standardwerte taugen als Passwoerter") {
    const std::string ui = kDefaultUiPassword;
    const std::string ap = kDefaultApPassword;
    // WPA2 verlangt mindestens 8 Zeichen - sonst kommt der
    // Zugangspunkt gar nicht erst hoch.
    CHECK(ap.size() >= 8u);
    CHECK(ui.size() >= kMinUserPasswordLength);
    CHECK(ui != ap);
    // Sie duerfen nicht nach gewuerfelten Werten aussehen: Sonst
    // wuerde WebServerApp::begin() sie bei jedem Start fuer einen
    // Altbestand halten und wieder zuruecksetzen.
    CHECK(!looksGenerated(ui));
    CHECK(!looksGenerated(ap));
  }

  WK_CASE("makeInitial: Standardwerte fuer Oberflaeche und Zugangspunkt") {
    g_state = 31337;
    Initial a = makeInitial(counterRng, true, true, true);
    CHECK(a.ui == std::string(kDefaultUiPassword));
    CHECK(a.ap == std::string(kDefaultApPassword));
    // OTA bleibt gewuerfelt: Es wird nicht eingetippt.
    CHECK(looksGenerated(a.ota));
    CHECK(a.ota != a.ui && a.ota != a.ap);

    // Zwei Geraete bekommen jetzt dasselbe Anmeldepasswort - genau das
    // ist die Entscheidung, und der Test haelt sie fest.
    Initial c = makeInitial(counterRng, true, true, true);
    CHECK(c.ui == a.ui);
    CHECK(c.ap == a.ap);
    CHECK(c.ota != a.ota);
  }

  WK_CASE("makeInitial setzt nur, was fehlt") {
    g_state = 4711;
    Initial b = makeInitial(counterRng, false, true, false);
    CHECK(b.ui.empty() && !b.ap.empty() && b.ota.empty());
    Initial d = makeInitial(counterRng, false, false, false);
    CHECK(d.ui.empty() && d.ap.empty() && d.ota.empty());
  }
}

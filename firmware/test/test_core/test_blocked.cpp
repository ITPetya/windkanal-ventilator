// SPDX-License-Identifier: MIT
// Host tests for blocked.
// Tests fuer die Sperrbereiche.
#include "BlockedRanges.h"
#include "test_support.h"

using namespace wk;

void run_blocked_tests() {
  std::printf("Sperrbereiche\n");

  WK_CASE("hinzufuegen und sortieren") {
    BlockedRanges b;
    CHECK(b.add(4000, 4300, false, "manuell B"));
    CHECK(b.add(2500, 2800, true, "auto A"));
    CHECK(b.size() == 2);
    CHECK_NEAR(b.at(0).lo_rpm, 2500, 0.01);
    CHECK_NEAR(b.at(1).lo_rpm, 4000, 0.01);
  }

  WK_CASE("unsinnige Eingaben werden abgewiesen") {
    BlockedRanges b;
    CHECK(!b.add(3000, 3000, false, ""));   // Breite 0
    CHECK(!b.add(3200, 3000, false, ""));   // verdreht
    CHECK(!b.add(-100, 500, false, ""));    // negativ
    CHECK(b.empty());
  }

  WK_CASE("ueberlappende Baender verschmelzen") {
    BlockedRanges b;
    b.add(2500, 2900, true, "A");
    b.add(2800, 3200, true, "B");
    CHECK(b.size() == 1);
    CHECK_NEAR(b.at(0).lo_rpm, 2500, 0.01);
    CHECK_NEAR(b.at(0).hi_rpm, 3200, 0.01);
  }

  WK_CASE("zu enge Luecke wird geschlossen") {
    // Zwischen 3000 und 3010 ist kein Sollwert mit Sicherheitsabstand
    // moeglich -> beide Baender werden eins.
    BlockedRanges b;
    b.add(2500, 3000, true, "A");
    b.add(3010, 3400, true, "B");
    CHECK(b.size() == 1);
    CHECK_NEAR(b.at(0).hi_rpm, 3400, 0.01);
  }

  WK_CASE("ausreichende Luecke bleibt erhalten") {
    BlockedRanges b;
    b.add(2500, 3000, true, "A");
    b.add(3200, 3400, true, "B");
    CHECK(b.size() == 2);
  }

  WK_CASE("isBlocked an den Kanten") {
    BlockedRanges b;
    b.add(3000, 3400, false, "");
    CHECK(!b.isBlocked(2999.9f));
    CHECK(b.isBlocked(3000.0f));
    CHECK(b.isBlocked(3200.0f));
    CHECK(b.isBlocked(3400.0f));
    CHECK(!b.isBlocked(3400.1f));
  }

  WK_CASE("naechste zulaessige Drehzahl, unten naeher") {
    BlockedRanges b;
    b.add(3000, 3400, false, "");
    const SnapResult r = b.nearestAllowed(3050, 1200, 6000);
    CHECK(r.ok);
    CHECK(r.adjusted);
    CHECK_NEAR(r.n_rpm, 3000 - BlockedRanges::kSnapMargin, 0.01);
  }

  WK_CASE("naechste zulaessige Drehzahl, oben naeher") {
    BlockedRanges b;
    b.add(3000, 3400, false, "");
    const SnapResult r = b.nearestAllowed(3380, 1200, 6000);
    CHECK(r.ok);
    CHECK_NEAR(r.n_rpm, 3400 + BlockedRanges::kSnapMargin, 0.01);
  }

  WK_CASE("Gleichstand waehlt die kleinere Drehzahl") {
    BlockedRanges b;
    b.add(3000, 3400, false, "");
    const SnapResult r = b.nearestAllowed(3200, 1200, 6000);
    CHECK(r.ok);
    CHECK_NEAR(r.n_rpm, 3000 - BlockedRanges::kSnapMargin, 0.01);
  }

  WK_CASE("Sollwert ausserhalb des Sperrbereichs bleibt") {
    BlockedRanges b;
    b.add(3000, 3400, false, "");
    const SnapResult r = b.nearestAllowed(5500, 1200, 6000);
    CHECK(r.ok);
    CHECK(!r.adjusted);
    CHECK_NEAR(r.n_rpm, 5500, 0.01);
  }

  WK_CASE("Band an der Bereichsuntergrenze weicht nach oben aus") {
    BlockedRanges b;
    b.add(1000, 1500, false, "");
    const SnapResult r = b.nearestAllowed(1300, 1200, 6000);
    CHECK(r.ok);
    CHECK_NEAR(r.n_rpm, 1500 + BlockedRanges::kSnapMargin, 0.01);
  }

  WK_CASE("Band an der Bereichsobergrenze weicht nach unten aus") {
    BlockedRanges b;
    b.add(5800, 6500, false, "");
    const SnapResult r = b.nearestAllowed(5950, 1200, 6000);
    CHECK(r.ok);
    CHECK_NEAR(r.n_rpm, 5800 - BlockedRanges::kSnapMargin, 0.01);
  }

  WK_CASE("komplett gesperrter Bereich meldet Fehler") {
    BlockedRanges b;
    b.add(500, 7000, false, "alles");
    const SnapResult r = b.nearestAllowed(3000, 1200, 6000);
    CHECK(!r.ok);
  }

  WK_CASE("ueber mehrere Baender hinweg ausweichen") {
    BlockedRanges b;
    b.add(2000, 2500, false, "A");
    b.add(2600, 3000, false, "B");   // Luecke 100 < 2*25? nein, 100 > 50
    CHECK(b.size() == 2);
    // 2450 liegt in A; unten -> 1975, oben -> 2525 (frei, da Luecke)
    const SnapResult r = b.nearestAllowed(2450, 1200, 6000);
    CHECK(r.ok);
    CHECK_NEAR(r.n_rpm, 2525, 0.01);
  }

  WK_CASE("automatische Baender einzeln loeschen") {
    BlockedRanges b;
    b.add(2000, 2200, true, "auto");
    b.add(4000, 4200, false, "manuell");
    b.clearAutomatic();
    CHECK(b.size() == 1);
    CHECK(!b.at(0).automatic);
  }

  WK_CASE("Hoechstzahl der Baender wird eingehalten") {
    BlockedRanges b;
    for (int i = 0; i < 20; ++i) {
      b.add(1000.0f + i * 300.0f, 1100.0f + i * 300.0f, false, "x");
    }
    CHECK(b.size() <= BlockedRanges::kMaxRanges);
  }

  WK_CASE("replaceAt und removeAt") {
    BlockedRanges b;
    b.add(2000, 2200, false, "A");
    b.add(4000, 4200, false, "B");
    CHECK(b.replaceAt(0, 2500, 2700, false, "A2"));
    CHECK_NEAR(b.at(0).lo_rpm, 2500, 0.01);
    CHECK(!b.replaceAt(9, 1, 2, false, ""));
    CHECK(b.removeAt(0));
    CHECK(b.size() == 1);
    CHECK(!b.removeAt(5));
  }
}

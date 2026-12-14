// SPDX-License-Identifier: MIT
// Host tests for guards.
// =====================================================================
// Tests fuer den Eingang "Schutzeinrichtungen montiert"
//
// Vorbereitung fuer Stufe 2: Reedkontakte an Containmentblech und
// Schutzgittern, in Reihe. Die Hardware gibt es noch nicht, die Logik
// und ihre Fallen schon.
//
// Die wichtigste Eigenschaft steht gleich im ersten Fall: Ein
// abgeschalteter Eingang sperrt nichts. Sonst wuerde dieses Update den
// bereits fertigen Aufbau stillegen, der die Kontakte nicht hat.
// =====================================================================
#include <cstdio>

#include "Guards.h"
#include "test_support.h"

using namespace wk;

namespace {

struct Rig {
  GuardConfig cfg;
  GuardInput in;
  uint32_t t = 1000;

  explicit Rig(bool enabled = true) {
    cfg.enabled = enabled;
    in.begin(cfg, t);
  }
  void advance(uint32_t ms, bool closed) {
    // In 10-ms-Schritten, wie es der Regeltakt taete.
    for (uint32_t i = 0; i < ms; i += 10) {
      t += 10;
      in.setRaw(closed, t);
    }
  }
};

}  // namespace

void run_guards_tests() {
  std::printf("Schutzeinrichtungen (Eingang, Stufe 2)\n");

  WK_CASE("Abgeschaltet sperrt nichts") {
    Rig r(false);
    CHECK(r.in.mounted());
    r.advance(5000, false);          // Kontakte offen
    CHECK(r.in.mounted());           // trotzdem frei
    CHECK(!r.in.enabled());
  }

  WK_CASE("Eingeschaltet und nie gelesen heisst gesperrt") {
    // Der Fall, der am leichtesten zu uebersehen ist: Eingang
    // eingeschaltet, Hardware nicht da, nichts liest den Pin. Dann darf
    // nicht "montiert" herauskommen.
    Rig r(true);
    CHECK(!r.in.mounted());
  }

  WK_CASE("Geschlossene Kontakte geben frei") {
    Rig r(true);
    r.advance(1200, true);           // laenger als close_confirm_ms
    CHECK(r.in.mounted());
  }

  WK_CASE("Freigeben dauert laenger als Sperren") {
    Rig r(true);
    r.advance(500, true);            // weniger als 1000 ms
    CHECK(!r.in.mounted());          // noch nicht
    r.advance(600, true);
    CHECK(r.in.mounted());           // jetzt
  }

  WK_CASE("Oeffnen wirkt nach 150 ms") {
    Rig r(true);
    r.advance(1200, true);
    CHECK(r.in.mounted());
    r.advance(100, false);
    CHECK(r.in.mounted());           // 100 ms: noch Prellen
    r.advance(100, false);
    CHECK(!r.in.mounted());          // 200 ms: gilt
  }

  WK_CASE("Kurzes Prellen sperrt nicht") {
    // Ein Reedkontakt, der beim Anlaufen des Motors einmal 50 ms
    // aufmacht, darf keinen Messlauf abbrechen.
    Rig r(true);
    r.advance(1200, true);
    CHECK(r.in.mounted());
    r.advance(50, false);
    r.advance(1200, true);
    CHECK(r.in.mounted());
  }

  WK_CASE("Ein flatternder Kontakt gibt nicht wieder frei") {
    // Wechsel alle 200 ms: Das reicht, um zu sperren (150 ms), aber
    // nicht, um wieder freizugeben (1000 ms). Ergebnis muss "gesperrt"
    // sein - in die sichere Richtung schnell, in die andere langsam.
    Rig r(true);
    r.advance(1200, true);
    CHECK(r.in.mounted());
    for (int i = 0; i < 10; ++i) {
      r.advance(200, false);
      r.advance(200, true);
    }
    CHECK(!r.in.mounted());
  }

  WK_CASE("Umgekehrte Logik") {
    Rig r(true);
    r.cfg.closed_means_mounted = false;
    r.in.setConfig(r.cfg);
    r.advance(1200, false);          // offen = montiert
    CHECK(r.in.mounted());
    r.advance(300, true);
    CHECK(!r.in.mounted());
  }

  WK_CASE("Nichts mehr gelesen gilt wie offen") {
    Rig r(true);
    r.advance(1200, true);
    CHECK(r.in.mounted());
    r.in.noteStale(r.t);
    CHECK(!r.in.mounted());
  }

  WK_CASE("Einschalten erbt keinen alten Zustand") {
    // Jemand faehrt mit abgeschaltetem Eingang, schaltet ihn dann ein.
    // Der Eingang darf nicht "war ja bisher in Ordnung" sagen.
    Rig r(false);
    r.advance(2000, true);
    CHECK(r.in.mounted());           // weil abgeschaltet
    r.cfg.enabled = true;
    r.in.setConfig(r.cfg);
    CHECK(!r.in.mounted());          // jetzt erst nachweisen
    r.advance(1200, true);
    CHECK(r.in.mounted());
  }

  WK_CASE("Meldungen kommen zweisprachig und nur einmal") {
    Rig r(true);
    r.advance(1200, true);
    GuardInput::Note n = r.in.takeNote();
    CHECK(n.valid);
    CHECK(!n.warn);
    CHECK(std::string(n.code) == "guards.mounted");
    CHECK(std::string(n.text_en).find("fitted") != std::string::npos);
    CHECK(!r.in.takeNote().valid);   // abgeholt ist abgeholt

    r.advance(300, false);
    n = r.in.takeNote();
    CHECK(n.valid);
    CHECK(n.warn);                   // offen ist eine Warnung
    CHECK(std::string(n.code) == "guards.open");
    CHECK(std::string(n.text_de).find("herunter") != std::string::npos);
  }

  WK_CASE("Abgeschaltet meldet nichts") {
    // Sonst stuende das Protokoll eines Aufbaus ohne Kontakte voll
    // Meldungen ueber Kontakte, die es nicht gibt.
    Rig r(false);
    r.advance(2000, true);
    CHECK(!r.in.takeNote().valid);
    r.advance(2000, false);
    CHECK(!r.in.takeNote().valid);
  }

  WK_CASE("Der Rohwert bleibt sichtbar") {
    // Fuer die Inbetriebnahme: Wer die Kontakte anschliesst, will
    // sehen, ob der Pin wackelt, auch bevor er den Eingang einschaltet.
    Rig r(false);
    r.advance(100, true);
    CHECK(r.in.rawClosed());
    r.advance(100, false);
    CHECK(!r.in.rawClosed());
  }
}

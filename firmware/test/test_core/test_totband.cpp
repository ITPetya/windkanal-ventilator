// SPDX-License-Identifier: MIT
// Host tests for totband.
// =====================================================================
// Totband des Reglers und gemessene Gas-Drehzahl-Kennlinie
//
// Messung am BULLET 4108-320 ohne Laufrad (14. Dezember 2026):
//   Anlauf ab 11 % Gas, Weiterlauf bis 10 %, darunter Stillstand.
//   35,0 % -> 2400 1/min,  71,5 % -> 5421 1/min
//
// Was hier geprueft wird, ist vor allem eines: dass die Messung die
// Gasgrenze NICHT anhebt. Sie wurde ohne Laufrad aufgenommen und
// ergaebe fuer die Nenndrehzahl mehr Gas als die Rechnung - eine
// Messung ohne Last darf eine Sicherheitsgrenze nicht nach oben
// verschieben.
// =====================================================================
#include <cmath>
#include <string>

#include "Config.h"
#include "FanController.h"
#include "ThrottleCurve.h"
#include "test_support.h"

using namespace wk;

namespace {

/// Gasvorgabe ohne Sensoren (Stufe 1) - so steht der Pruefstand heute.
struct Rig {
  Config cfg;
  EventLog log{200};
  FanController ctrl{cfg, log};
  uint32_t t = 0;
  float out = 0.0f;

  Rig() {
    cfg.features = Features::none();
    ctrl.begin(0);
  }
  void tick() {
    t += 20;
    ctrl.heartbeat(t);
    out = ctrl.update(SensorSnapshot{}, t, 0.02f);
  }
  void run(double s) {
    for (int i = 0; i < static_cast<int>(s / 0.02); ++i) tick();
  }
  void armStart() {
    ctrl.enable(t);
    run(static_cast<double>(cfg.limits.arming_hold_ms) / 1000.0 + 0.1);
    ctrl.start(t);
    tick();
  }
};

}  // namespace

void run_totband_tests() {
  std::printf("Totband und Gas-Drehzahl-Kennlinie\n");

  // -------------------------------------------------------------------
  // Kennlinie
  // -------------------------------------------------------------------

  WK_CASE("Kennlinie: die beiden gemessenen Punkte sind vorbelegt") {
    Config cfg;
    CHECK(cfg.curve.usable());
    CHECK(cfg.curve.size() == 2);
    CHECK_NEAR(cfg.curve.at(0).pct, 35.0f, 0.01);
    CHECK_NEAR(cfg.curve.at(0).rpm, 2400.0f, 0.01);
    CHECK_NEAR(cfg.curve.at(1).pct, 71.5f, 0.01);
    CHECK_NEAR(cfg.curve.at(1).rpm, 5421.0f, 0.01);
  }

  WK_CASE("Kennlinie: trifft die Messpunkte genau") {
    Config cfg;
    CHECK_NEAR(cfg.curve.rpmAt(35.0f, 10.0f), 2400.0f, 0.5);
    CHECK_NEAR(cfg.curve.rpmAt(71.5f, 10.0f), 5421.0f, 0.5);
  }

  WK_CASE("Kennlinie: interpoliert linear dazwischen") {
    Config cfg;
    // Mitte zwischen 35 und 71,5 ist 53,25 % -> Mittel der Drehzahlen.
    CHECK_NEAR(cfg.curve.rpmAt(53.25f, 10.0f), (2400.0f + 5421.0f) / 2.0f, 1.0);
  }

  WK_CASE("Kennlinie: 100 % waeren rund 7800 1/min") {
    Config cfg;
    // Steigung (5421-2400)/(71,5-35) = 82,77 (1/min)/%
    // 100 %: 5421 + 28,5 * 82,77 = 7780
    const float n100 = cfg.curve.rpmAt(100.0f, 10.0f);
    CHECK(n100 > 7600.0f && n100 < 7950.0f);
    // Das ist der Grund fuer die Gasgrenze: weit ueber der
    // Pruefdrehzahl von 6600 1/min.
    CHECK(n100 > cfg.limits.n_max_test_rpm);
  }

  WK_CASE("Kennlinie: unter dem Mindestgas ist die Drehzahl 0") {
    Config cfg;
    // Nicht "ein bisschen", sondern null - der Motor steht dort.
    CHECK_NEAR(cfg.curve.rpmAt(0.0f, 10.0f), 0.0f, 0.001);
    CHECK_NEAR(cfg.curve.rpmAt(5.0f, 10.0f), 0.0f, 0.001);
    CHECK_NEAR(cfg.curve.rpmAt(9.99f, 10.0f), 0.0f, 0.001);
    CHECK(cfg.curve.rpmAt(10.0f, 10.0f) >= 0.0f);
  }

  WK_CASE("Kennlinie: keine negativen Drehzahlen") {
    // Unterhalb des ersten Punktes laeuft die Gerade ins Negative -
    // das darf nicht herauskommen.
    ThrottleCurve c;
    c.setDefaults();
    for (float p = 0.0f; p <= 100.0f; p += 0.5f) {
      CHECK(c.rpmAt(p, 0.0f) >= 0.0f);
    }
  }

  WK_CASE("Kennlinie: Stuetzpunkte bleiben sortiert") {
    ThrottleCurve c;
    CHECK(c.add(71.5f, 5421.0f));
    CHECK(c.add(20.0f, 1200.0f));
    CHECK(c.add(35.0f, 2400.0f));
    CHECK(c.size() == 3);
    CHECK_NEAR(c.at(0).pct, 20.0f, 0.01);
    CHECK_NEAR(c.at(1).pct, 35.0f, 0.01);
    CHECK_NEAR(c.at(2).pct, 71.5f, 0.01);
  }

  WK_CASE("Kennlinie: Unsinn wird abgewiesen") {
    ThrottleCurve c;
    CHECK(!c.add(-1.0f, 1000.0f));
    CHECK(!c.add(101.0f, 1000.0f));
    CHECK(!c.add(50.0f, -5.0f));
    CHECK(!c.add(std::nanf(""), 1000.0f));
    CHECK(c.size() == 0);
    // Doppelte Gasstellung ebenfalls - sonst waere die Kennlinie an
    // einer Stelle zweideutig.
    CHECK(c.add(35.0f, 2400.0f));
    CHECK(!c.add(35.0f, 9999.0f));
    CHECK(c.size() == 1);
  }

  // -------------------------------------------------------------------
  // Die wichtigste Eigenschaft: keine Anhebung der Gasgrenze
  // -------------------------------------------------------------------

  WK_CASE("Die Messung hebt die Gasgrenze NICHT an") {
    Config cfg;
    // Die Kennlinie wuerde fuer 5500 1/min mehr Gas vorschlagen ...
    const float aus_kennlinie = cfg.curve.pctFor(cfg.limits.n_nominal_rpm);
    CHECK(aus_kennlinie > 72.0f);     // rund 72,5 %
    // ... die Grenze bleibt trotzdem bei den freigegebenen 71,6 %.
    CHECK_NEAR(cfg.throttleLimitPct(false), Limits::kApprovedThrottlePct, 0.01);
    CHECK(cfg.throttleLimitPct(false) < aus_kennlinie);
  }

  WK_CASE("Bei der Gasgrenze bleibt die gemessene Drehzahl unter Nenn") {
    Config cfg;
    // 71,6 % ergeben gemessen 5421 1/min (ohne Last) - unter der
    // Nenndrehzahl. Mit Laufrad wird es weniger. Die Grenze liegt also
    // auf der sicheren Seite.
    const float n = cfg.curve.rpmAt(cfg.throttleLimitPct(false),
                                    cfg.limits.throttle_min_run_pct);
    CHECK(n < cfg.limits.n_nominal_rpm);
    CHECK(n > 5300.0f);               // aber auch nicht unnoetig weit weg
  }

  // -------------------------------------------------------------------
  // Totband
  // -------------------------------------------------------------------

  WK_CASE("Totband: unter dem Mindestgas kommt 0 heraus") {
    CHECK_NEAR(applyThrottleDeadBand(0.0f, 10.0f), 0.0f, 1e-6);
    CHECK_NEAR(applyThrottleDeadBand(4.0f, 10.0f), 0.0f, 1e-6);
    CHECK_NEAR(applyThrottleDeadBand(9.9f, 10.0f), 0.0f, 1e-6);
    // Ab dem Mindestgas unveraendert durch.
    CHECK_NEAR(applyThrottleDeadBand(10.0f, 10.0f), 10.0f, 1e-6);
    CHECK_NEAR(applyThrottleDeadBand(42.3f, 10.0f), 42.3f, 1e-6);
  }

  WK_CASE("Totband: ohne Mindestgas aendert sich nichts") {
    CHECK_NEAR(applyThrottleDeadBand(4.0f, 0.0f), 4.0f, 1e-6);
  }

  WK_CASE("Gaswunsch unter dem Mindestgas bedeutet Stopp") {
    Rig r;
    r.armStart();
    // 5 % liegen im Totband: Dort steht der Motor. Der Wunsch wird
    // angenommen, bedeutet aber "aus" - nicht "ganz langsam".
    CHECK(r.ctrl.setThrottleSetpoint(5.0f, r.t).ok);
    r.tick();   // status() wird erst im Regelschritt nachgefuehrt
    CHECK_NEAR(r.ctrl.status().throttle_request_pct, 0.0f, 0.001);
    r.run(5.0);
    CHECK_NEAR(r.out, 0.0f, 0.001);
  }

  WK_CASE("Gaswunsch ab dem Mindestgas wird gefahren") {
    Rig r;
    r.armStart();
    CHECK(r.ctrl.setThrottleSetpoint(10.0f, r.t).ok);
    r.tick();
    CHECK_NEAR(r.ctrl.status().throttle_request_pct, 10.0f, 0.001);
    r.run(5.0);
    CHECK_NEAR(r.out, 10.0f, 0.1);
  }

  WK_CASE("Die Grenze des Totbands liegt genau beim Mindestgas") {
    // Gegenprobe zu den beiden Faellen oben: Knapp darunter aus,
    // genau darauf an. Ohne diesen Test koennte der Vergleich
    // umgekehrt sein, ohne dass es auffiele.
    Rig r;
    r.armStart();
    const float min_run = r.cfg.limits.throttle_min_run_pct;
    r.ctrl.setThrottleSetpoint(min_run - 0.1f, r.t);
    r.tick();
    CHECK_NEAR(r.ctrl.status().throttle_request_pct, 0.0f, 0.001);
    r.ctrl.setThrottleSetpoint(min_run, r.t);
    r.tick();
    CHECK_NEAR(r.ctrl.status().throttle_request_pct, min_run, 0.001);
  }

  WK_CASE("Der Stellwert durchlaeuft das Totband nicht") {
    Rig r;
    r.ctrl.setThrottleSetpoint(40.0f, r.t);
    r.armStart();
    // Ueber den ganzen Hochlauf darf nie ein Wert zwischen 0 und dem
    // Mindestgas am Ausgang stehen: Der waere wirkungslos und wuerde in
    // der Anzeige Betrieb vortaeuschen.
    bool im_totband = false;
    for (int i = 0; i < 400; ++i) {
      r.tick();
      if (r.out > 0.001f && r.out < r.cfg.limits.throttle_min_run_pct - 0.001f) {
        im_totband = true;
      }
    }
    CHECK(!im_totband);
    CHECK_NEAR(r.out, 40.0f, 0.5);
  }

  // -------------------------------------------------------------------
  // Anlaufstoss
  // -------------------------------------------------------------------

  WK_CASE("Start springt auf die Anlaufschwelle") {
    Rig r;
    r.ctrl.setThrottleSetpoint(40.0f, r.t);
    r.armStart();
    // Schon im ersten Takt muss der Stellwert ueber der Anlaufschwelle
    // liegen - nicht erst nach einer Sekunde Rampe durch das Totband.
    CHECK(r.out >= r.cfg.limits.throttle_start_pct - 0.01f);
    CHECK(r.out <= r.cfg.limits.throttle_start_pct + 1.0f);
  }

  WK_CASE("Anlaufstoss wird gehalten, auch wenn der Sollwert kleiner ist") {
    Rig r;
    // Sollwert 10 % liegt UNTER der Anlaufschwelle von 12 %. Ohne
    // Haltezeit faellt die Rampe sofort darunter und der Motor liefe
    // gar nicht erst an.
    r.ctrl.setThrottleSetpoint(10.0f, r.t);
    r.armStart();
    CHECK_NEAR(r.out, r.cfg.limits.throttle_start_pct, 0.1);
    // Nach der Haltezeit darf er auf den Sollwert fallen.
    r.run(1.5);
    CHECK_NEAR(r.out, 10.0f, 0.2);
  }

  WK_CASE("Ohne Fahrwunsch kein Anlaufstoss") {
    Rig r;
    r.ctrl.setThrottleSetpoint(0.0f, r.t);
    r.armStart();
    r.run(1.0);
    // Start mit Gas 0: Der Motor soll stehen bleiben, nicht kurz
    // anruckeln.
    CHECK_NEAR(r.out, 0.0f, 0.001);
  }

  WK_CASE("Der Anlaufstoss haelt die Gasgrenze ein") {
    Config cfg;
    cfg.features = Features::none();
    // Unsinnig hohe Anlaufschwelle eintragen ...
    cfg.limits.throttle_start_pct = 95.0f;
    std::vector<std::string> notes;
    cfg.validate(&notes);
    // ... validate() zieht sie auf die Gasgrenze zurueck.
    CHECK(cfg.limits.throttle_start_pct <= cfg.throttleLimitPct(false) + 0.01f);
    CHECK(!notes.empty());
  }

  WK_CASE("Anlaufschwelle unter dem Mindestgas wird angehoben") {
    Config cfg;
    cfg.limits.throttle_min_run_pct = 15.0f;
    cfg.limits.throttle_start_pct = 11.0f;
    std::vector<std::string> notes;
    cfg.validate(&notes);
    // Ein Anlaufstoss, der kleiner ist als das Gas zum Weiterlaufen,
    // kann den Motor nicht aus dem Stillstand holen.
    CHECK(cfg.limits.throttle_start_pct >= cfg.limits.throttle_min_run_pct);
    CHECK(!notes.empty());
  }

  // -------------------------------------------------------------------
  // Drehzahlschaetzung fuer die Anzeige
  // -------------------------------------------------------------------

  WK_CASE("Drehzahlschaetzung nimmt die Messung, nicht das Typenschild") {
    Config cfg;
    CHECK(cfg.rpmEstimateIsMeasured());
    // Gemessen bei 35 %: 2400. Die KV-Rechnung ergaebe 320*24*0,35 =
    // 2688 - also deutlich daneben. Die Messung gewinnt.
    CHECK_NEAR(cfg.estimatedRpm(35.0f), 2400.0f, 1.0);
    CHECK(std::fabs(cfg.estimatedRpm(35.0f) - 2688.0f) > 200.0f);
  }

  WK_CASE("Ohne Kennlinie faellt die Schaetzung auf KV zurueck") {
    Config cfg;
    cfg.curve.clear();
    CHECK(!cfg.rpmEstimateIsMeasured());
    CHECK_NEAR(cfg.estimatedRpm(35.0f),
               cfg.pid.motor_kv * cfg.pid.supply_v * 0.35f, 1.0);
    // Das Totband gilt trotzdem.
    CHECK_NEAR(cfg.estimatedRpm(5.0f), 0.0f, 0.001);
  }

  WK_CASE("Kennlinie ueberlebt den Weg durch JSON") {
    Config a;
    const std::string json = a.toJson(false);
    Config b;
    b.curve.clear();
    CHECK(b.fromJson(json, nullptr));
    CHECK(b.curve.size() == a.curve.size());
    CHECK_NEAR(b.curve.rpmAt(50.0f, 10.0f), a.curve.rpmAt(50.0f, 10.0f), 0.5);
    // Und die Totbandwerte auch.
    CHECK_NEAR(b.limits.throttle_min_run_pct, a.limits.throttle_min_run_pct,
               0.001);
    CHECK_NEAR(b.limits.throttle_start_pct, a.limits.throttle_start_pct, 0.001);
  }
}

// =====================================================================
// Die freigegebene Gasgrenze
//
// Angelass: Vor der Veroeffentlichung war die Gasgrenze aus Werten
// gerechnet, die alle in der Oberflaeche stehen. Wer throttle_max_pct
// auf 95 stellte, bekam 95 % Gas - rund 7400 1/min bei einem Rotor aus
// 3D-gedruckten Teilen. Diese Tests halten fest, dass das nicht mehr
// geht, auf keinem der Wege.
// =====================================================================
void run_gasgrenze_tests() {
  std::printf("Freigegebene Gasgrenze\n");

  WK_CASE("Die Vorgabe liegt auf der freigegebenen Grenze") {
    Config c;
    CHECK_NEAR(c.throttleLimitPct(false), Limits::kApprovedThrottlePct, 0.05);
  }

  WK_CASE("throttle_max_pct hebt die Grenze nicht an") {
    Config c;
    c.limits.throttle_max_pct = 95.0f;
    c.validate();
    CHECK(c.throttleLimitPct(false) <= Limits::kApprovedThrottlePct + 0.05f);
    // Eine Anmerkung gibt es hier bewusst nicht: throttle_max_pct deckt
    // auch den Pruefmodus ab und muss darum ueber der normalen Grenze
    // liegen. Eine Anmerkung waere schon auf den Vorgabewerten da.
  }

  WK_CASE("Eine gemessene Gasstellung hebt die Grenze nicht an") {
    // Der realistische Fall: Unter Last braucht 5500 1/min mehr Gas als
    // im Leerlauf, etwa 78 %. Die Versuchung waere, die Grenze
    // mitzuziehen. Die Antwort des Projekts ist: Dann dreht der
    // Ventilator eben langsamer als die Nenndrehzahl - und das ist die
    // sichere Seite.
    Config c;
    c.limits.throttle_at_nominal_pct = 78.0f;
    c.validate();
    CHECK(c.throttleLimitPct(false) <= Limits::kApprovedThrottlePct + 0.05f);
  }

  WK_CASE("Eine erfundene Nenndrehzahl hebt die Grenze nicht an") {
    Config c;
    c.limits.n_max_test_rpm = 6600.0f;
    c.limits.n_max_normal_rpm = 6600.0f;
    c.limits.n_nominal_rpm = 6500.0f;
    c.validate();
    CHECK(c.throttleLimitPct(false) <= Limits::kApprovedThrottlePct + 0.05f);
  }

  WK_CASE("Auch eine hoehere Versorgungsspannung hebt sie nicht an") {
    Config c;
    c.pid.supply_v = 30.0f;
    c.validate();
    CHECK(c.throttleLimitPct(false) <= Limits::kApprovedThrottlePct + 0.05f);
  }

  WK_CASE("Und ein hoeheres KV auch nicht") {
    Config c;
    c.pid.motor_kv = 500.0f;
    c.validate();
    CHECK(c.throttleLimitPct(false) <= Limits::kApprovedThrottlePct + 0.05f);
  }

  WK_CASE("Der Pruefmodus rechnet von der freigegebenen Grenze aus") {
    Config c;
    c.validate();
    const float test_lim = c.throttleLimitPct(true);
    CHECK_NEAR(test_lim,
               Limits::kApprovedThrottlePct * c.limits.overspeed_factor, 0.1);
    // ... und bleibt unter der harten Schranke.
    CHECK(test_lim <= Limits::kAbsMaxThrottlePct);
    // ... und liegt ueber der normalen Grenze, sonst waere der
    // Ueberdrehzahl-Test sinnlos.
    CHECK(test_lim > c.throttleLimitPct(false));
  }

  WK_CASE("Die Grenze laesst sich auch per JSON nicht anheben") {
    // Der Weg, der die Oberflaeche umgeht: eine Konfiguration direkt
    // in das Geraet schreiben.
    Config c;
    std::vector<std::string> notes;
    const bool ok = c.fromJson(
        "{\"limits\":{\"throttle_max_pct\":99,\"throttle_at_nominal_pct\":95,"
        "\"n_nominal_rpm\":6400},\"pid\":{\"motor_kv\":600,\"supply_v\":48}}",
        &notes);
    CHECK(ok);
    c.validate();
    CHECK(c.throttleLimitPct(false) <= Limits::kApprovedThrottlePct + 0.05f);
  }

  WK_CASE("Die freigegebene Grenze passt zur freigegebenen Drehzahl") {
    // Wenn jemand eine der beiden Zahlen aendert und die andere
    // vergisst, faellt es hier auf: 5500 / (320 * 24) = 71,6 %.
    const float computed =
        100.0f * Limits::kApprovedRpm / (320.0f * 24.0f);
    CHECK_NEAR(Limits::kApprovedThrottlePct, computed, 0.2);
  }
}

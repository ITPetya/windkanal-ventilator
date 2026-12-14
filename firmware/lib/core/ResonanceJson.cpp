// SPDX-License-Identifier: MIT
// Serialising resonance results.
#include <ArduinoJson.h>

#include "Resonance.h"

namespace wk {

std::string resonanceToJson(const ResonanceAnalysis& a, SweepPhase phase,
                            float progress) {
  JsonDocument doc;
  doc["phase"] = toString(phase);
  doc["progress"] = progress;
  doc["baseline_rms_g"] = a.baseline_rms_g;
  doc["baseline_order1_g"] = a.baseline_order1_g;
  doc["baseline_blade_g"] = a.baseline_blade_g;

  JsonArray steps = doc["steps"].to<JsonArray>();
  for (const ResonanceStep& s : a.steps) {
    JsonObject o = steps.add<JsonObject>();
    o["n_set"] = s.n_set_rpm;
    o["n_act"] = s.n_act_rpm;
    o["rms"] = s.vib_rms_g;
    o["peak"] = s.vib_peak_g;
    o["o1"] = s.order1_g;
    o["ob"] = s.order_blade_g;
    o["i"] = s.current_a;
    o["p"] = s.power_w;
    o["t"] = s.temp_c;
    o["u"] = s.throttle_pct;
    o["base"] = s.baseline_g;
    o["flag"] = s.flagged;
    if (!s.reason.empty()) o["why"] = s.reason;
  }

  JsonArray bands = doc["bands"].to<JsonArray>();
  for (const BlockedRange& b : a.bands.all()) {
    JsonObject o = bands.add<JsonObject>();
    o["lo"] = b.lo_rpm;
    o["hi"] = b.hi_rpm;
    o["label"] = b.label;
  }

  std::string out;
  serializeJson(doc, out);
  return out;
}

}  // namespace wk

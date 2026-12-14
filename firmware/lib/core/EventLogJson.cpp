// SPDX-License-Identifier: MIT
// Serialising the event log for the web interface.
#include <ArduinoJson.h>

#include "EventLog.h"

namespace wk {

std::string EventLog::toJson(uint32_t since, std::size_t limit) const {
  JsonDocument doc;
  JsonArray arr = doc.to<JsonArray>();
  std::size_t count = 0;
  // neueste zuerst
  for (auto it = events_.rbegin(); it != events_.rend(); ++it) {
    if (it->seq <= since) break;
    if (count++ >= limit) break;
    JsonObject o = arr.add<JsonObject>();
    o["seq"] = it->seq;
    o["uptime_ms"] = it->uptime_ms;
    if (it->epoch_ms > 0) o["epoch_ms"] = it->epoch_ms;
    o["level"] = toString(it->level);
    o["code"] = it->code;
    o["text"] = it->text;
  }
  std::string out;
  serializeJson(doc, out);
  return out;
}

}  // namespace wk

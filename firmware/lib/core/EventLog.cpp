// SPDX-License-Identifier: MIT
// Timestamped event log, the record of what the controller did.
#include "EventLog.h"

#include <cstdio>

namespace wk {

const char* toString(EventLevel l) {
  switch (l) {
    case EventLevel::Info: return "info";
    case EventLevel::Warn: return "warn";
    case EventLevel::Error: return "error";
  }
  return "?";
}

const Event& EventLog::add(EventLevel level, const std::string& code,
                           const std::string& text, uint32_t uptime_ms) {
  Event e;
  e.seq = ++seq_;
  e.uptime_ms = uptime_ms;
  e.epoch_ms = clock_ ? clock_() : 0;
  e.level = level;
  e.code = code;
  e.text = text;

  events_.push_back(std::move(e));
  while (events_.size() > capacity_) events_.pop_front();

  const Event& stored = events_.back();
  if (sink_ && level != EventLevel::Info) sink_(stored);
  return stored;
}

std::string EventLog::toLine(const Event& e) {
  char buf[64];
  if (e.epoch_ms > 0) {
    const long long s = e.epoch_ms / 1000;
    const int ms = static_cast<int>(e.epoch_ms % 1000);
    std::snprintf(buf, sizeof(buf), "%lld.%03d", s, ms);
  } else {
    std::snprintf(buf, sizeof(buf), "+%u.%03u", e.uptime_ms / 1000,
                  e.uptime_ms % 1000);
  }
  std::string line = buf;
  line += '\t';
  line += toString(e.level);
  line += '\t';
  line += e.code;
  line += '\t';
  line += e.text;
  line += '\n';
  return line;
}

}  // namespace wk

// SPDX-License-Identifier: MIT
// Timestamped event log, the record of what the controller did.
// =====================================================================
// Ereignisprotokoll mit Zeitstempel
//
// Ringpuffer im RAM (Standard 150 Eintraege). Jeder Eintrag hat
//   * eine laufende Nummer (damit die Oberflaeche nur Neues nachlaedt),
//   * die Laufzeit in ms seit dem Start (immer vorhanden),
//   * die Uhrzeit als Unix-Zeit in ms (0, solange keine Zeit per SNTP
//     geholt werden konnte - im AP-Betrieb ohne Internet der Normalfall),
//   * eine Stufe, einen maschinenlesbaren Code und Klartext.
//
// Dauerhaft gesichert wird zusaetzlich: FanController schreibt jeden
// Eintrag der Stufe Warn/Error ueber einen Rueckruf nach
// /events.log (LittleFS, siehe src/net/Storage.cpp).
// =====================================================================
#pragma once

#include <cstdint>
#include <deque>
#include <functional>
#include <string>

namespace wk {

enum class EventLevel : uint8_t { Info = 0, Warn, Error };

const char* toString(EventLevel l);

struct Event {
  uint32_t seq = 0;
  uint32_t uptime_ms = 0;
  int64_t epoch_ms = 0;    ///< 0 = Uhrzeit unbekannt
  EventLevel level = EventLevel::Info;
  std::string code;        ///< z. B. "fault.overspeed", "cmd.start"
  std::string text;        ///< Klartext fuer die Oberflaeche
};

class EventLog {
 public:
  using Sink = std::function<void(const Event&)>;

  explicit EventLog(std::size_t capacity = 150) : capacity_(capacity) {}

  /// Setzt die Quelle fuer die Unix-Zeit (0 = unbekannt).
  void setClock(std::function<int64_t()> clock) { clock_ = std::move(clock); }

  /// Zusaetzlicher Empfaenger fuer dauerhafte Speicherung.
  void setSink(Sink sink) { sink_ = std::move(sink); }

  const Event& add(EventLevel level, const std::string& code,
                   const std::string& text, uint32_t uptime_ms);

  void info(const std::string& code, const std::string& text, uint32_t t_ms) {
    add(EventLevel::Info, code, text, t_ms);
  }
  void warn(const std::string& code, const std::string& text, uint32_t t_ms) {
    add(EventLevel::Warn, code, text, t_ms);
  }
  void error(const std::string& code, const std::string& text, uint32_t t_ms) {
    add(EventLevel::Error, code, text, t_ms);
  }

  std::size_t size() const { return events_.size(); }
  bool empty() const { return events_.empty(); }
  uint32_t lastSeq() const { return seq_; }
  const Event& at(std::size_t i) const { return events_[i]; }
  const std::deque<Event>& all() const { return events_; }
  void clear() { events_.clear(); }

  /// JSON-Array der Eintraege mit `seq > since`, hoechstens `limit`
  /// Stueck, neueste zuerst. Implementierung in EventLogJson.cpp.
  std::string toJson(uint32_t since = 0, std::size_t limit = 150) const;

  /// Eine Zeile fuer die Textdatei im Flash.
  static std::string toLine(const Event& e);

 private:
  std::size_t capacity_;
  std::deque<Event> events_;
  uint32_t seq_ = 0;
  std::function<int64_t()> clock_;
  Sink sink_;
};

}  // namespace wk

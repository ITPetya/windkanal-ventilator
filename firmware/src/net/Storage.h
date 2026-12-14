// SPDX-License-Identifier: MIT
// Configuration and event log on the LittleFS file system.
// =====================================================================
// Dauerhafte Ablage in LittleFS
//
//   /config.json        Grenzwerte, Reglerparameter, Sperrbereiche, Netz
//   /config.bak         vorige Fassung (wird vor jedem Schreiben angelegt)
//   /events.log         Ereignisprotokoll (nur Warn/Error), rollierend
//   /resonance.json     letztes Ergebnis eines Resonanzlaufs
//
// Schreiben der Konfiguration ist zweistufig (erst /config.new, dann
// umbenennen), damit ein Stromausfall mitten im Schreiben keine halbe
// Datei hinterlaesst. Laesst sich /config.json nicht lesen oder nicht
// auswerten, wird /config.bak versucht und danach mit den
// Standardwerten weitergearbeitet - die Anlage bleibt in jedem Fall
// bedienbar, und der Vorfall steht im Ereignisprotokoll.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

#include "Config.h"
#include "EventLog.h"

namespace wk {

class Storage {
 public:
  static constexpr const char* kConfigPath = "/config.json";
  static constexpr const char* kConfigBackup = "/config.bak";
  static constexpr const char* kConfigTemp = "/config.new";
  static constexpr const char* kEventPath = "/events.log";
  static constexpr const char* kResonancePath = "/resonance.json";
  /// Ab dieser Groesse wird /events.log auf die zweite Haelfte gekuerzt.
  static constexpr size_t kEventMaxBytes = 128 * 1024;

  bool begin(EventLog& log);
  bool mounted() const { return mounted_; }

  bool loadConfig(Config& cfg, EventLog& log);
  bool saveConfig(const Config& cfg, EventLog& log);

  /// Haengt eine Zeile an /events.log an und kuerzt die Datei, wenn sie
  /// zu gross wird.
  void appendEvent(const Event& e);

  /// Ereignisdatei als Text (fuer den Download), hoechstens
  /// `max_bytes` vom Ende.
  std::string readEvents(size_t max_bytes = 64 * 1024);
  void clearEvents();

  bool saveResonance(const std::string& json);
  std::string loadResonance();

  size_t totalBytes() const;
  size_t usedBytes() const;

 private:
  bool writeFileAtomic(const char* path, const std::string& content);
  void rotateEvents();

  bool mounted_ = false;
  size_t event_bytes_ = 0;
};

}  // namespace wk

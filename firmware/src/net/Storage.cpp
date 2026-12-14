// SPDX-License-Identifier: MIT
// Configuration and event log on the LittleFS file system.
#include "Storage.h"

#include <Arduino.h>
#include <LittleFS.h>

namespace wk {

bool Storage::begin(EventLog& log) {
  // true = bei fehlendem/kaputtem Dateisystem formatieren
  mounted_ = LittleFS.begin(true);
  if (!mounted_) {
    log.error("fs.mount", "LittleFS konnte nicht eingebunden werden", millis());
    return false;
  }
  File f = LittleFS.open(kEventPath, FILE_READ);
  event_bytes_ = f ? f.size() : 0;
  if (f) f.close();
  log.info("fs.mount",
           "LittleFS eingebunden, " + std::to_string(usedBytes() / 1024) + " von " +
               std::to_string(totalBytes() / 1024) + " kB belegt",
           millis());
  return true;
}

size_t Storage::totalBytes() const { return mounted_ ? LittleFS.totalBytes() : 0; }
size_t Storage::usedBytes() const { return mounted_ ? LittleFS.usedBytes() : 0; }

bool Storage::writeFileAtomic(const char* path, const std::string& content) {
  if (!mounted_) return false;
  File f = LittleFS.open(kConfigTemp, FILE_WRITE);
  if (!f) return false;
  const size_t written = f.write(reinterpret_cast<const uint8_t*>(content.data()),
                                 content.size());
  f.close();
  if (written != content.size()) {
    LittleFS.remove(kConfigTemp);
    return false;
  }
  if (LittleFS.exists(path)) {
    LittleFS.remove(kConfigBackup);
    LittleFS.rename(path, kConfigBackup);
  }
  return LittleFS.rename(kConfigTemp, path);
}

bool Storage::loadConfig(Config& cfg, EventLog& log) {
  if (!mounted_) return false;
  const uint32_t t = millis();

  for (const char* path : {kConfigPath, kConfigBackup}) {
    if (!LittleFS.exists(path)) continue;
    File f = LittleFS.open(path, FILE_READ);
    if (!f) continue;
    std::string json;
    json.reserve(f.size());
    while (f.available()) json.push_back(static_cast<char>(f.read()));
    f.close();

    std::vector<std::string> notes;
    if (cfg.fromJson(json, &notes)) {
      log.info("cfg.load", std::string("Konfiguration geladen aus ") + path, t);
      for (const std::string& n : notes) {
        log.warn("cfg.clamp", "Konfiguration korrigiert: " + n, t);
      }
      return true;
    }
    log.error("cfg.load",
              std::string("Konfiguration in ") + path + " unlesbar" +
                  (notes.empty() ? "" : (": " + notes.front())),
              t);
  }
  log.warn("cfg.default",
           "Keine gueltige Konfiguration gefunden - Standardwerte aktiv", t);
  return false;
}

bool Storage::saveConfig(const Config& cfg, EventLog& log) {
  const uint32_t t = millis();
  const std::string json = cfg.toJson(/*include_secrets=*/true);
  if (!writeFileAtomic(kConfigPath, json)) {
    log.error("cfg.save", "Konfiguration konnte nicht gespeichert werden", t);
    return false;
  }
  log.info("cfg.save",
           "Konfiguration gespeichert (" + std::to_string(json.size()) + " Byte)",
           t);
  return true;
}

void Storage::rotateEvents() {
  // Die hintere Haelfte behalten: die neuen Eintraege sind die
  // wichtigen, und so bleibt die Datei ohne Zusatzspeicher begrenzt.
  File in = LittleFS.open(kEventPath, FILE_READ);
  if (!in) return;
  const size_t size = in.size();
  in.seek(size / 2);
  // bis zum naechsten Zeilenende vorspulen
  while (in.available() && in.read() != '\n') {
  }
  File out = LittleFS.open("/events.tmp", FILE_WRITE);
  if (!out) {
    in.close();
    return;
  }
  uint8_t buf[512];
  while (in.available()) {
    const size_t n = in.read(buf, sizeof(buf));
    out.write(buf, n);
  }
  in.close();
  out.close();
  LittleFS.remove(kEventPath);
  LittleFS.rename("/events.tmp", kEventPath);
  File f = LittleFS.open(kEventPath, FILE_READ);
  event_bytes_ = f ? f.size() : 0;
  if (f) f.close();
}

void Storage::appendEvent(const Event& e) {
  if (!mounted_) return;
  const std::string line = EventLog::toLine(e);
  File f = LittleFS.open(kEventPath, FILE_APPEND);
  if (!f) return;
  f.write(reinterpret_cast<const uint8_t*>(line.data()), line.size());
  f.close();
  event_bytes_ += line.size();
  if (event_bytes_ > kEventMaxBytes) rotateEvents();
}

std::string Storage::readEvents(size_t max_bytes) {
  if (!mounted_) return "";
  File f = LittleFS.open(kEventPath, FILE_READ);
  if (!f) return "";
  const size_t size = f.size();
  if (size > max_bytes) {
    f.seek(size - max_bytes);
    while (f.available() && f.read() != '\n') {
    }
  }
  std::string out;
  out.reserve(f.available());
  uint8_t buf[512];
  while (f.available()) {
    const size_t n = f.read(buf, sizeof(buf));
    out.append(reinterpret_cast<const char*>(buf), n);
  }
  f.close();
  return out;
}

void Storage::clearEvents() {
  if (!mounted_) return;
  LittleFS.remove(kEventPath);
  event_bytes_ = 0;
}

bool Storage::saveResonance(const std::string& json) {
  if (!mounted_) return false;
  File f = LittleFS.open(kResonancePath, FILE_WRITE);
  if (!f) return false;
  f.write(reinterpret_cast<const uint8_t*>(json.data()), json.size());
  f.close();
  return true;
}

std::string Storage::loadResonance() {
  if (!mounted_ || !LittleFS.exists(kResonancePath)) return "";
  File f = LittleFS.open(kResonancePath, FILE_READ);
  if (!f) return "";
  std::string out;
  out.reserve(f.size());
  while (f.available()) out.push_back(static_cast<char>(f.read()));
  f.close();
  return out;
}

}  // namespace wk

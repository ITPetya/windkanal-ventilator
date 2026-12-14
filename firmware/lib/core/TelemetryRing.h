// SPDX-License-Identifier: MIT
// Ring buffer of telemetry samples for the CSV download.
// =====================================================================
// Ringpuffer der Messwerte fuer den CSV-Download
//
// Haelt die letzten N Zeilen im RAM (Standard 6000 = 10 Minuten bei
// 10 Hz). Der Download liest den Puffer in einem Stueck; eine Datei im
// Flash wird dafuer nicht gebraucht, und der Flash wird nicht durch
// Dauerschreiben verschlissen. Der Resonanzlauf wird zusaetzlich als
// JSON-Datei gesichert (siehe src/net/Storage.cpp).
//
// Trennzeichen ist das Semikolon und das Dezimalkomma wird NICHT
// verwendet: Punkt als Dezimaltrenner, damit die Datei ohne Umwege in
// Python/pandas, Octave oder gnuplot einliest. Fuer Excel mit deutscher
// Ländereinstellung enthaelt die erste Zeile "sep=;".
// =====================================================================
#pragma once

#include <cstdint>
#include <deque>
#include <string>

namespace wk {

struct TelemetryRow {
  uint32_t uptime_ms = 0;
  int64_t epoch_ms = 0;
  float n_set_rpm = 0.0f;
  float n_cmd_rpm = 0.0f;
  float n_act_rpm = 0.0f;
  float throttle_pct = 0.0f;
  float voltage_v = 0.0f;
  float current_a = 0.0f;
  float power_w = 0.0f;
  float vib_rms_g = 0.0f;
  float vib_order1_g = 0.0f;
  float vib_blade_g = 0.0f;
  float temp_c = 0.0f;
  uint8_t state = 0;
  uint8_t mode = 0;
  uint8_t fault = 0;
};

class TelemetryRing {
 public:
  explicit TelemetryRing(std::size_t capacity = 6000) : capacity_(capacity) {}

  void setCapacity(std::size_t capacity);
  void push(const TelemetryRow& row);
  void clear() { rows_.clear(); }
  std::size_t size() const { return rows_.size(); }
  std::size_t capacity() const { return capacity_; }
  const TelemetryRow& at(std::size_t i) const { return rows_[i]; }

  static const char* csvHeader();
  static std::string csvRow(const TelemetryRow& r);

  /// Gesamter Puffer als CSV (Kopfzeilen + Daten).
  std::string toCsv() const;

 private:
  std::size_t capacity_;
  std::deque<TelemetryRow> rows_;
};

}  // namespace wk

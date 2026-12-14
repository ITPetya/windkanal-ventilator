// SPDX-License-Identifier: MIT
// Ring buffer of telemetry samples for the CSV download.
#include "TelemetryRing.h"

#include <cstdio>

#include "Types.h"

namespace wk {

void TelemetryRing::setCapacity(std::size_t capacity) {
  if (capacity < 10) capacity = 10;
  capacity_ = capacity;
  while (rows_.size() > capacity_) rows_.pop_front();
}

void TelemetryRing::push(const TelemetryRow& row) {
  rows_.push_back(row);
  while (rows_.size() > capacity_) rows_.pop_front();
}

const char* TelemetryRing::csvHeader() {
  return "sep=;\n"
         "uptime_s;zeit_unix_ms;n_soll_rpm;n_fuehrung_rpm;n_ist_rpm;gas_pct;"
         "spannung_V;strom_A;leistung_W;vib_rms_g;vib_o1_g;vib_schaufel_g;"
         "temp_C;zustand;betriebsart;stoerung\n";
}

std::string TelemetryRing::csvRow(const TelemetryRow& r) {
  char buf[320];
  std::snprintf(
      buf, sizeof(buf),
      "%.3f;%lld;%.1f;%.1f;%.1f;%.2f;%.3f;%.3f;%.2f;%.4f;%.4f;%.4f;%.2f;%s;%s;%s\n",
      r.uptime_ms / 1000.0, static_cast<long long>(r.epoch_ms),
      static_cast<double>(r.n_set_rpm), static_cast<double>(r.n_cmd_rpm),
      static_cast<double>(r.n_act_rpm), static_cast<double>(r.throttle_pct),
      static_cast<double>(r.voltage_v), static_cast<double>(r.current_a),
      static_cast<double>(r.power_w), static_cast<double>(r.vib_rms_g),
      static_cast<double>(r.vib_order1_g), static_cast<double>(r.vib_blade_g),
      static_cast<double>(r.temp_c),
      toString(static_cast<FanState>(r.state)),
      toString(static_cast<ControlMode>(r.mode)),
      toString(static_cast<FaultCode>(r.fault)));
  return buf;
}

std::string TelemetryRing::toCsv() const {
  std::string out;
  out.reserve(rows_.size() * 120 + 160);
  out += csvHeader();
  for (const TelemetryRow& r : rows_) out += csvRow(r);
  return out;
}

}  // namespace wk

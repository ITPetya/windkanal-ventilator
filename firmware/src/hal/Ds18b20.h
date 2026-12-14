// SPDX-License-Identifier: MIT
// DS18B20 temperature sensors over 1-Wire.
// =====================================================================
// DS18B20: Motortemperatur (1-Wire)
//
// Die Wandlung dauert bei 12 bit 750 ms. Blockierendes Warten ist
// ausgeschlossen - der Regeltakt betraegt 20 ms. Deshalb:
//   requestTemperatures() ohne Warten anstossen, nach >= 800 ms das
//   Ergebnis abholen, dann neu anstossen. Wirksame Abtastrate ca. 1 Hz,
//   mehr als ausreichend fuer eine Motortemperatur.
//
// Fehlerbehandlung: Liefert der Fuehler DEVICE_DISCONNECTED_C oder
// einen unplausiblen Wert, bleibt valid() false; nach
// Limits::sensor_timeout_ms macht die Sicherheitsueberwachung daraus
// einen Fehler, aber nur bei laufendem Motor.
// =====================================================================
#pragma once

#include <cstdint>

class OneWire;
class DallasTemperature;

namespace wk {

class Ds18b20 {
 public:
  static constexpr uint32_t kConversionMs = 800;
  static constexpr float kPlausibleMin = -40.0f;
  static constexpr float kPlausibleMax = 125.0f;

  bool begin(int pin);

  /// Im Regeltakt aufrufen; macht selbst nur etwas, wenn es Zeit ist.
  void update(uint32_t now_ms);

  float celsius() const { return celsius_; }
  bool valid() const { return valid_; }
  bool present() const { return present_; }
  uint32_t errorCount() const { return errors_; }
  /// Adresse des ersten gefundenen Fuehlers als Hex-Text (Diagnose).
  const char* romId() const { return rom_id_; }

 private:
  OneWire* wire_ = nullptr;
  DallasTemperature* dallas_ = nullptr;
  bool present_ = false;
  bool valid_ = false;
  bool pending_ = false;
  float celsius_ = 0.0f;
  uint32_t requested_ms_ = 0;
  uint32_t errors_ = 0;
  char rom_id_[20] = {0};
};

}  // namespace wk

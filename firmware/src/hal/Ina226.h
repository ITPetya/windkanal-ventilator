// SPDX-License-Identifier: MIT
// INA226 current, voltage and power measurement over I2C.
// =====================================================================
// INA226: Spannung, Strom, Leistung (I2C)
//
// Beschaltung und Kalibrierung: docs/Steuerung-Hardware.md 4.3 und
// docs/Auslegungsbericht.md Abschnitt 13.
//   Shunt 2 mOhm  ->  Messbereich 81,92 mV / 2 mOhm = 40,96 A
//   Current_LSB = 40,96 A / 32768 = 1,25 mA
//   CAL = 0,00512 / (Current_LSB * R) = 2048
//   Power_LSB = 25 * Current_LSB = 31,25 mW
//   Bus_LSB = 1,25 mV
// Mittelung 16x, Wandlungszeit je 1,1 ms, kontinuierlich
//   -> neuer Messwert alle 16*2*1,1 ms = 35 ms
//
// Die Register werden direkt angesprochen; eine Fremdbibliothek bringt
// hier nichts, da nur fuenf Register gebraucht werden, und die
// Kalibrierung soll nachvollziehbar im Quelltext stehen.
// =====================================================================
#pragma once

#include <cstdint>

namespace wk {

class Ina226 {
 public:
  static constexpr uint8_t kDefaultAddress = 0x40;
  static constexpr uint16_t kManufacturerId = 0x5449;  // "TI"
  static constexpr uint16_t kDieId = 0x2260;

  /// `shunt_mohm`     Wert des eingebauten Shunts
  /// `max_current_a`  gewuenschter Messbereich (bestimmt Current_LSB)
  bool begin(uint8_t address, float shunt_mohm, float max_current_a);

  /// Liest Spannung, Strom und Leistung. false, wenn der Baustein nicht
  /// antwortet.
  bool read();

  float voltage_v() const { return voltage_v_; }
  float current_a() const { return current_a_; }
  float power_w() const { return power_w_; }
  float shuntVoltage_mv() const { return shunt_mv_; }
  bool present() const { return present_; }
  uint16_t calibration() const { return cal_; }
  float currentLsb_a() const { return current_lsb_; }

  /// Fuer die Diagnoseanzeige: Hersteller- und Typkennung.
  bool identify(uint16_t* manufacturer, uint16_t* die);

 private:
  bool write16(uint8_t reg, uint16_t value);
  bool read16(uint8_t reg, uint16_t* value);

  uint8_t addr_ = kDefaultAddress;
  bool present_ = false;
  float current_lsb_ = 1.25e-3f;
  float power_lsb_ = 31.25e-3f;
  uint16_t cal_ = 2048;
  float voltage_v_ = 0.0f;
  float current_a_ = 0.0f;
  float power_w_ = 0.0f;
  float shunt_mv_ = 0.0f;
};

}  // namespace wk

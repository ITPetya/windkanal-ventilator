// SPDX-License-Identifier: MIT
// INA226 current, voltage and power measurement over I2C.
#include "Ina226.h"

#include <Arduino.h>
#include <Wire.h>

#include <cmath>

namespace wk {
namespace {

constexpr uint8_t kRegConfig = 0x00;
constexpr uint8_t kRegShuntV = 0x01;
constexpr uint8_t kRegBusV = 0x02;
constexpr uint8_t kRegPower = 0x03;
constexpr uint8_t kRegCurrent = 0x04;
constexpr uint8_t kRegCalib = 0x05;
constexpr uint8_t kRegManufacturer = 0xFE;
constexpr uint8_t kRegDie = 0xFF;

// bit15 RST=0 | bits14-12 = 0b100 (fest) | AVG=16 (0b010)
// | VBUSCT=1,1 ms (0b100) | VSHCT=1,1 ms (0b100) | MODE=0b111
constexpr uint16_t kConfigValue = (0b100u << 12) | (0b010u << 9) |
                                  (0b100u << 6) | (0b100u << 3) | 0b111u;

constexpr float kBusLsbV = 1.25e-3f;
constexpr float kShuntLsbV = 2.5e-6f;

}  // namespace

bool Ina226::write16(uint8_t reg, uint16_t value) {
  Wire.beginTransmission(addr_);
  Wire.write(reg);
  Wire.write(static_cast<uint8_t>(value >> 8));
  Wire.write(static_cast<uint8_t>(value & 0xFF));
  return Wire.endTransmission() == 0;
}

bool Ina226::read16(uint8_t reg, uint16_t* value) {
  Wire.beginTransmission(addr_);
  Wire.write(reg);
  if (Wire.endTransmission(true) != 0) return false;   // STOP, s. Adxl345.cpp
  if (Wire.requestFrom(static_cast<int>(addr_), 2) != 2) return false;
  const uint16_t hi = static_cast<uint16_t>(Wire.read());
  const uint16_t lo = static_cast<uint16_t>(Wire.read());
  *value = static_cast<uint16_t>((hi << 8) | lo);
  return true;
}

bool Ina226::identify(uint16_t* manufacturer, uint16_t* die) {
  uint16_t m = 0, d = 0;
  if (!read16(kRegManufacturer, &m)) return false;
  if (!read16(kRegDie, &d)) return false;
  if (manufacturer != nullptr) *manufacturer = m;
  if (die != nullptr) *die = d;
  return true;
}

bool Ina226::begin(uint8_t address, float shunt_mohm, float max_current_a) {
  addr_ = address;
  present_ = false;

  uint16_t manufacturer = 0;
  if (!identify(&manufacturer, nullptr)) return false;
  if (manufacturer != kManufacturerId) return false;

  const float r_ohm = (shunt_mohm > 0.0f) ? shunt_mohm / 1000.0f : 0.002f;
  const float i_max = (max_current_a > 0.0f) ? max_current_a : 40.96f;

  current_lsb_ = i_max / 32768.0f;
  // CAL = 0,00512 / (Current_LSB * R_Shunt), auf 16 bit begrenzt
  float cal = 0.00512f / (current_lsb_ * r_ohm);
  if (cal > 65535.0f) cal = 65535.0f;
  if (cal < 1.0f) cal = 1.0f;
  cal_ = static_cast<uint16_t>(std::lround(cal));
  // Tatsaechliches Current_LSB aus dem gerundeten CAL-Wert
  current_lsb_ = 0.00512f / (static_cast<float>(cal_) * r_ohm);
  power_lsb_ = 25.0f * current_lsb_;

  if (!write16(kRegConfig, kConfigValue)) return false;
  if (!write16(kRegCalib, cal_)) return false;
  present_ = true;
  return true;
}

bool Ina226::read() {
  uint16_t bus = 0, cur = 0, pwr = 0, shunt = 0;
  if (!read16(kRegBusV, &bus)) {
    present_ = false;
    return false;
  }
  if (!read16(kRegCurrent, &cur)) {
    present_ = false;
    return false;
  }
  if (!read16(kRegPower, &pwr)) {
    present_ = false;
    return false;
  }
  if (!read16(kRegShuntV, &shunt)) {
    present_ = false;
    return false;
  }
  present_ = true;

  voltage_v_ = static_cast<float>(bus) * kBusLsbV;
  current_a_ = static_cast<float>(static_cast<int16_t>(cur)) * current_lsb_;
  power_w_ = static_cast<float>(pwr) * power_lsb_;
  shunt_mv_ = static_cast<float>(static_cast<int16_t>(shunt)) * kShuntLsbV * 1000.0f;
  return true;
}

}  // namespace wk

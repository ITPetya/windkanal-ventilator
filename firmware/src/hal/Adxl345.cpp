// SPDX-License-Identifier: MIT
// ADXL345 accelerometer over I2C (vibration, stage 2).
#include "Adxl345.h"

#include <Arduino.h>
#include <Wire.h>

#include <cmath>

namespace wk {
namespace {

constexpr uint8_t kRegDevId = 0x00;
constexpr uint8_t kRegBwRate = 0x2C;
constexpr uint8_t kRegPowerCtl = 0x2D;
constexpr uint8_t kRegIntEnable = 0x2E;
constexpr uint8_t kRegDataFormat = 0x31;
constexpr uint8_t kRegDataX0 = 0x32;
constexpr uint8_t kRegFifoCtl = 0x38;
constexpr uint8_t kRegFifoStatus = 0x39;

/// BW_RATE-Code und tatsaechliche Rate fuer die hier sinnvollen Stufen.
struct RateCode {
  float hz;
  uint8_t code;
};
constexpr RateCode kRates[] = {
    {100.0f, 0x0A}, {200.0f, 0x0B}, {400.0f, 0x0C},
    {800.0f, 0x0D}, {1600.0f, 0x0E}, {3200.0f, 0x0F},
};

}  // namespace

void Adxl345::writeRegister(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(addr_);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

uint8_t Adxl345::readRegister(uint8_t reg) {
  uint8_t value = 0;
  readBuffer(reg, &value, 1);
  return value;
}

bool Adxl345::readBuffer(uint8_t reg, uint8_t* dst, std::size_t len) {
  Wire.beginTransmission(addr_);
  Wire.write(reg);
  // Mit STOP statt Wiederholstart: Der ADXL-Nachbau (Kennung 0xE6) und
  // der ESP32-Arduino-Kern scheitern beim Wiederholstart sporadisch
  // ("i2cWriteReadNonStop returned Error -1"). Der Registerzeiger
  // bleibt ueber das STOP erhalten (so lesen auch gaengige Bibliotheken).
  if (Wire.endTransmission(true) != 0) return false;
  const std::size_t got = Wire.requestFrom(addr_, static_cast<uint8_t>(len));
  if (got != len) {
    // Rest verwerfen, damit der naechste Zugriff nicht verschoben liest
    while (Wire.available()) Wire.read();
    return false;
  }
  for (std::size_t i = 0; i < len; ++i) dst[i] = static_cast<uint8_t>(Wire.read());
  return true;
}

bool Adxl345::begin(float odr_hz) {
  // Naechstliegende zulaessige Rate waehlen - und nie mehr, als der Bus
  // tragt. Bei 100 kHz braucht ein Wert 0,83 ms; ueber 800 Hz wuerde
  // der FIFO dauerhaft ueberlaufen.
  uint8_t code = 0x0D;
  odr_hz_ = 800.0f;
  float best = 1e9f;
  for (const RateCode& r : kRates) {
    const float d = std::fabs(r.hz - odr_hz);
    if (d < best) {
      best = d;
      odr_hz_ = r.hz;
      code = r.code;
    }
  }

  // Beide moeglichen Adressen probieren.
  present_ = false;
  ack_low_ = ack_high_ = false;
  id_low_ = id_high_ = 0;
  for (const uint8_t a : {kAddrLow, kAddrHigh}) {
    addr_ = a;
    uint8_t id = 0;
    const bool ack = readBuffer(kRegDevId, &id, 1);
    if (a == kAddrLow) { ack_low_ = ack; id_low_ = id; }
    else { ack_high_ = ack; id_high_ = id; }
    if (ack && idOk(id)) {
      present_ = true;
      break;
    }
  }
  if (!present_) return false;

  writeRegister(kRegPowerCtl, 0x00);   // Messung aus
  // FULL_RES (bit3) + Bereich +-16 g (bits1:0 = 11). Bit 6 (SPI) bleibt
  // 0 - im I2C-Betrieb ohne Bedeutung.
  writeRegister(kRegDataFormat, 0x0B);
  writeRegister(kRegBwRate, code);
  // FIFO im Stream-Modus (0b10 << 6). Watermark ist ohne INT1-Leitung
  // belanglos; der Interrupt wird nicht freigegeben.
  writeRegister(kRegFifoCtl, 0x80);
  writeRegister(kRegIntEnable, 0x00);
  writeRegister(kRegPowerCtl, 0x08);   // Messung ein
  return true;
}

uint8_t Adxl345::fifoLevel() {
  return static_cast<uint8_t>(readRegister(kRegFifoStatus) & 0x3F);
}

std::size_t Adxl345::readFifo(float* ax, float* ay, float* az,
                              std::size_t max) {
  if (!present_) return 0;
  uint8_t level = fifoLevel();
  if (level >= kFifoDepth) ++overruns_;   // voll: es ist etwas verloren
  if (level > kFifoDepth) level = kFifoDepth;

  std::size_t n = 0;
  while (level > 0 && n < max) {
    uint8_t raw[6];
    if (!readBuffer(kRegDataX0, raw, sizeof(raw))) break;
    const int16_t x = static_cast<int16_t>((raw[1] << 8) | raw[0]);
    const int16_t y = static_cast<int16_t>((raw[3] << 8) | raw[2]);
    const int16_t z = static_cast<int16_t>((raw[5] << 8) | raw[4]);
    if (ax != nullptr) ax[n] = static_cast<float>(x) * kLsbG;
    if (ay != nullptr) ay[n] = static_cast<float>(y) * kLsbG;
    if (az != nullptr) az[n] = static_cast<float>(z) * kLsbG;
    ++n;
    --level;
    // Datenblatt: zwischen zwei FIFO-Lesevorgaengen mindestens 5 us
    // Pause, damit der naechste Wert nachruecken kann. Bei I2C ist das
    // durch die Buszeit ohnehin erfuellt - der Vollstaendigkeit wegen.
    delayMicroseconds(5);
  }
  return n;
}

float Adxl345::maxAliasFreeRpm(int order) const {
  if (order <= 0) return 0.0f;
  // order * n/60 < fs/2
  return 60.0f * nyquistHz() / static_cast<float>(order);
}

}  // namespace wk

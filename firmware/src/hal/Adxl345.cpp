#include "Adxl345.h"

#include <Arduino.h>
#include <SPI.h>

namespace wk {
namespace {

constexpr uint8_t kRegDevId = 0x00;
constexpr uint8_t kRegBwRate = 0x2C;
constexpr uint8_t kRegPowerCtl = 0x2D;
constexpr uint8_t kRegIntEnable = 0x2E;
constexpr uint8_t kRegIntMap = 0x2F;
constexpr uint8_t kRegDataFormat = 0x31;
constexpr uint8_t kRegDataX0 = 0x32;
constexpr uint8_t kRegFifoCtl = 0x38;
constexpr uint8_t kRegFifoStatus = 0x39;

constexpr uint8_t kReadFlag = 0x80;
constexpr uint8_t kMultiFlag = 0x40;

// Mode 3 (CPOL=1, CPHA=1), MSB zuerst, 5 MHz (Datenblatt: max 5 MHz;
// fuer ODR >= 800 Hz empfiehlt das Datenblatt mindestens 2 MHz).
SPISettings spiSettings(5000000, MSBFIRST, SPI_MODE3);

}  // namespace

void Adxl345::writeRegister(uint8_t reg, uint8_t value) {
  SPI.beginTransaction(spiSettings);
  digitalWrite(cs_, LOW);
  SPI.transfer(reg & 0x3F);
  SPI.transfer(value);
  digitalWrite(cs_, HIGH);
  SPI.endTransaction();
}

uint8_t Adxl345::readRegister(uint8_t reg) {
  SPI.beginTransaction(spiSettings);
  digitalWrite(cs_, LOW);
  SPI.transfer(static_cast<uint8_t>((reg & 0x3F) | kReadFlag));
  const uint8_t value = SPI.transfer(0x00);
  digitalWrite(cs_, HIGH);
  SPI.endTransaction();
  return value;
}

void Adxl345::readBuffer(uint8_t reg, uint8_t* dst, std::size_t len) {
  SPI.beginTransaction(spiSettings);
  digitalWrite(cs_, LOW);
  SPI.transfer(static_cast<uint8_t>((reg & 0x3F) | kReadFlag | kMultiFlag));
  for (std::size_t i = 0; i < len; ++i) dst[i] = SPI.transfer(0x00);
  digitalWrite(cs_, HIGH);
  SPI.endTransaction();
}

bool Adxl345::begin(int cs_pin, int sclk, int miso, int mosi, int int1_pin,
                    float odr_hz) {
  cs_ = cs_pin;
  int1_ = int1_pin;
  odr_hz_ = (odr_hz == 1600.0f) ? 1600.0f : 3200.0f;

  pinMode(cs_, OUTPUT);
  digitalWrite(cs_, HIGH);
  if (int1_ >= 0) pinMode(int1_, INPUT);
  SPI.begin(sclk, miso, mosi, cs_pin);

  present_ = (readRegister(kRegDevId) == kDeviceId);
  if (!present_) return false;

  // Messung aus, damit die Konfiguration sicher uebernommen wird
  writeRegister(kRegPowerCtl, 0x00);
  // FULL_RES (bit3) + Bereich +-16 g (bits1:0 = 11), SPI 4-Draht
  writeRegister(kRegDataFormat, 0x0B);
  // Abtastrate: 0x0F = 3200 Hz, 0x0E = 1600 Hz
  writeRegister(kRegBwRate, (odr_hz_ == 3200.0f) ? 0x0F : 0x0E);
  // FIFO: Stream-Modus (0b10) + Watermark
  writeRegister(kRegFifoCtl, static_cast<uint8_t>(0x80 | (kWatermark & 0x1F)));
  // Watermark-Interrupt auf INT1 (INT_MAP bit1 = 0)
  writeRegister(kRegIntMap, 0x00);
  writeRegister(kRegIntEnable, 0x02);
  // Messung ein
  writeRegister(kRegPowerCtl, 0x08);
  return true;
}

uint8_t Adxl345::fifoLevel() {
  return static_cast<uint8_t>(readRegister(kRegFifoStatus) & 0x3F);
}

std::size_t Adxl345::readFifo(float* ax, float* ay, float* az,
                              std::size_t max) {
  if (!present_) return 0;
  std::size_t n = 0;
  uint8_t level = fifoLevel();
  if (level > kFifoDepth) level = kFifoDepth;
  while (level > 0 && n < max) {
    uint8_t raw[6];
    readBuffer(kRegDataX0, raw, sizeof(raw));
    const int16_t x = static_cast<int16_t>((raw[1] << 8) | raw[0]);
    const int16_t y = static_cast<int16_t>((raw[3] << 8) | raw[2]);
    const int16_t z = static_cast<int16_t>((raw[5] << 8) | raw[4]);
    if (ax != nullptr) ax[n] = static_cast<float>(x) * kLsbG;
    if (ay != nullptr) ay[n] = static_cast<float>(y) * kLsbG;
    if (az != nullptr) az[n] = static_cast<float>(z) * kLsbG;
    ++n;
    --level;
    // Datenblatt: zwischen zwei FIFO-Lesevorgaengen mindestens 5 us
    // Pause, damit der FIFO nachruecken kann.
    delayMicroseconds(6);
  }
  return n;
}

float Adxl345::maxAliasFreeRpm(int order) const {
  if (order <= 0) return 0.0f;
  // order * n/60 < fs/2
  return 60.0f * nyquistHz() / static_cast<float>(order);
}

}  // namespace wk

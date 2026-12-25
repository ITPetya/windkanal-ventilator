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

bool Adxl345::readOnce(uint8_t reg, uint8_t* dst, std::size_t len, bool rs) {
  Wire.beginTransmission(addr_);
  Wire.write(reg);
  // rs = true: Wiederholstart (Datenblatt). rs = false: STOP dazwischen.
  // Der Nachbau mit Kennung 0xE6 verhaelt sich nicht bei beiden gleich;
  // begin() stellt fest, welches Verfahren er beherrscht.
  if (Wire.endTransmission(!rs) != 0) return false;
  const std::size_t got = Wire.requestFrom(addr_, static_cast<uint8_t>(len));
  if (got != len) {
    // Rest verwerfen, damit der naechste Zugriff nicht verschoben liest
    while (Wire.available()) Wire.read();
    return false;
  }
  for (std::size_t i = 0; i < len; ++i) dst[i] = static_cast<uint8_t>(Wire.read());
  return true;
}

bool Adxl345::readBuffer(uint8_t reg, uint8_t* dst, std::size_t len) {
  if (readOnce(reg, dst, len, rs_)) return true;
  // Ein Wiederholungsversuch im selben Verfahren - einzelne Aussetzer
  // auf dem langen Kabel zur Turbine sollen keinen Block kosten.
  ++read_retries_;
  if (readOnce(reg, dst, len, rs_)) return true;
  ++read_errors_;
  return false;
}

std::string Adxl345::busTest(int n) {
  std::string out;
  char line[128];
  const uint8_t keep = addr_;
  for (const uint8_t a : {kAddrLow, kAddrHigh}) {
    addr_ = a;
    for (const bool rs : {true, false}) {
      int id_ok = 0, id_read = 0, burst_ok = 0;
      uint8_t last_id = 0;
      for (int k = 0; k < n; ++k) {
        uint8_t id = 0;
        if (readOnce(kRegDevId, &id, 1, rs)) {
          ++id_read;
          last_id = id;
          if (idOk(id)) ++id_ok;
        }
        uint8_t raw[6];
        if (readOnce(kRegDataX0, raw, 6, rs)) ++burst_ok;
        delay(2);
      }
      snprintf(line, sizeof(line),
               "  0x%02X %-14s Kennung gelesen %2d/%d, davon richtig %2d "
               "(zuletzt 0x%02X), 6 Byte am Stueck %2d/%d\n",
               a, rs ? "Wiederholstart" : "mit STOP", id_read, n, id_ok,
               last_id, burst_ok, n);
      out += line;
    }
  }
  addr_ = keep;
  snprintf(line, sizeof(line),
           "  im Betrieb: %s, Adresse 0x%02X, Wiederholungen %lu, Fehler %lu\n",
           rs_ ? "Wiederholstart" : "mit STOP", addr_,
           static_cast<unsigned long>(read_retries_),
           static_cast<unsigned long>(read_errors_));
  out += line;
  return out;
}

std::string Adxl345::rawDump() {
  std::string out;
  char line[160];
  uint8_t r[5] = {0, 0, 0, 0, 0};
  const uint8_t regs[5] = {kRegBwRate, kRegPowerCtl, kRegDataFormat,
                           kRegFifoCtl, kRegFifoStatus};
  for (int k = 0; k < 5; ++k) r[k] = readRegister(regs[k]);
  snprintf(line, sizeof(line),
           "  Register: BW_RATE 0x%02X (soll 0x0D)  POWER_CTL 0x%02X (soll 0x08)  "
           "DATA_FORMAT 0x%02X (soll 0x0B)  FIFO_CTL 0x%02X (soll 0x80)  "
           "FIFO_STATUS 0x%02X\n",
           r[0], r[1], r[2], r[3], r[4]);
  out += line;
  out += "  Rohwerte direkt aus DATAX0..DATAZ1 (g), alle 20 ms:\n";
  for (int k = 0; k < 10; ++k) {
    uint8_t raw[6] = {0, 0, 0, 0, 0, 0};
    const bool ok = readBuffer(kRegDataX0, raw, 6);
    const int16_t x = static_cast<int16_t>((raw[1] << 8) | raw[0]);
    const int16_t y = static_cast<int16_t>((raw[3] << 8) | raw[2]);
    const int16_t z = static_cast<int16_t>((raw[5] << 8) | raw[4]);
    const uint8_t lvl = readRegister(kRegFifoStatus);
    snprintf(line, sizeof(line),
             "   %s x %+7.3f  y %+7.3f  z %+7.3f   roh %02X %02X %02X %02X %02X %02X  FIFO %u\n",
             ok ? "  " : "!!", x * kLsbG, y * kLsbG, z * kLsbG, raw[0], raw[1],
             raw[2], raw[3], raw[4], raw[5], static_cast<unsigned>(lvl & 0x3F));
    out += line;
    delay(20);
  }
  // Derselbe Weg wie im Betrieb: ueber den FIFO
  float fx[16], fy[16], fz[16];
  const std::size_t n = readFifo(fx, fy, fz, 16);
  snprintf(line, sizeof(line), "  %u Werte ueber den FIFO (wie im Betrieb):\n",
           static_cast<unsigned>(n));
  out += line;
  for (std::size_t k = 0; k < n; ++k) {
    snprintf(line, sizeof(line), "     x %+7.3f  y %+7.3f  z %+7.3f\n",
             fx[k], fy[k], fz[k]);
    out += line;
  }

  // Ein ganzes Stueck am Stueck ueber den FIFO: Ausreisser zaehlen.
  // Einzelne kaputte Werte (Lesefehler) treiben den Effektivwert hoch,
  // ohne dass man sie in 16 Werten sieht.
  constexpr std::size_t kN = 256;
  static float bx[kN], by[kN], bz[kN];
  std::size_t got = 0;
  const uint32_t t0 = millis();
  while (got < kN && millis() - t0 < 1500) {
    got += readFifo(bx + got, by + got, bz + got, kN - got);
    delay(4);
  }
  snprintf(line, sizeof(line), "  %u Werte am Stueck in %lu ms:\n",
           static_cast<unsigned>(got), static_cast<unsigned long>(millis() - t0));
  out += line;
  if (got < 8) return out;
  float* ax[3] = {bx, by, bz};
  const char* nm[3] = {"x", "y", "z"};
  float mean[3];
  for (int a = 0; a < 3; ++a) {
    double sum = 0, sq = 0;
    float mn = 1e9f, mx = -1e9f;
    for (std::size_t k = 0; k < got; ++k) {
      sum += ax[a][k];
      if (ax[a][k] < mn) mn = ax[a][k];
      if (ax[a][k] > mx) mx = ax[a][k];
    }
    mean[a] = static_cast<float>(sum / got);
    for (std::size_t k = 0; k < got; ++k) {
      const double d = ax[a][k] - mean[a];
      sq += d * d;
    }
    snprintf(line, sizeof(line),
             "   %s: Mittel %+7.3f  min %+7.3f  max %+7.3f  RMS %6.3f g\n", nm[a],
             mean[a], mn, mx, std::sqrt(sq / got));
    out += line;
  }
  int shown = 0, outliers = 0;
  for (std::size_t k = 0; k < got; ++k) {
    const float dx = bx[k] - mean[0], dy = by[k] - mean[1], dz = bz[k] - mean[2];
    if (std::fabs(dx) > 0.15f || std::fabs(dy) > 0.15f || std::fabs(dz) > 0.15f) {
      ++outliers;
      if (shown < 10) {
        snprintf(line, sizeof(line),
                 "   Ausreisser #%u: x %+7.3f  y %+7.3f  z %+7.3f\n",
                 static_cast<unsigned>(k), bx[k], by[k], bz[k]);
        out += line;
        ++shown;
      }
    }
  }
  snprintf(line, sizeof(line), "  Ausreisser (> 0,15 g vom Mittel): %d von %u\n",
           outliers, static_cast<unsigned>(got));
  out += line;
  return out;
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
  // Je Adresse beide Leseverfahren, je dreimal: Der Nachbau (0xE6)
  // beantwortet mal das eine, mal das andere zuverlaessig. Das erste
  // Verfahren, das dreimal hintereinander die richtige Kennung liefert,
  // gilt fuer den Betrieb.
  for (const uint8_t a : {kAddrLow, kAddrHigh}) {
    addr_ = a;
    for (const bool rs : {true, false}) {
      int good = 0;
      for (int k = 0; k < 3; ++k) {
        uint8_t id = 0;
        const bool ack = readOnce(kRegDevId, &id, 1, rs);
        if (ack) {
          if (a == kAddrLow) { ack_low_ = true; id_low_ = id; }
          else { ack_high_ = true; id_high_ = id; }
        }
        if (ack && idOk(id)) ++good;
        delay(2);
      }
      if (good == 3) {
        rs_ = rs;
        present_ = true;
        break;
      }
    }
    if (present_) break;
  }
  if (present_) {
    // Die gefundene Adresse fuer die Meldungen festhalten
    if (addr_ == kAddrLow) ack_low_ = true; else ack_high_ = true;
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
  // Die juengsten zwei Eintraege stehen lassen und erst im naechsten
  // Durchlauf holen. Am Projektaufbau (Nachbau, Kennung 0xE6) waren
  // Werte aus einem fast leeren FIFO um bis zu 0,25 g verfaelscht,
  // Werte aus einem gefuellten FIFO dagegen sauber (25.12.2026,
  // Konsole 'r'). Kostet nur 2,5 ms Verzoegerung bei 800 Hz.
  constexpr uint8_t kKeep = 2;
  if (level <= kKeep) return 0;
  level = static_cast<uint8_t>(level - kKeep);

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

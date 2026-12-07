// =====================================================================
// ADXL345: Vibration, SPI, 3200 Hz ueber den internen FIFO
//
// Warum 3200 Hz und nicht 1600 Hz (ausfuehrlich in
// docs/Steuerung-Hardware.md 4.4): Die Schaufelpassierfrequenz ist die
// 9. Ordnung und erreicht bei 6600 1/min 990 Hz. Bei 1600 Hz Abtastung
// liegt Nyquist bei 800 Hz - die 9. Ordnung wuerde ab 5333 1/min in das
// Nutzband zurueckfalten und die Resonanzmessung verfaelschen.
//
// Datenweg: FIFO im Stream-Modus mit Watermark 25. INT1 meldet sich
// damit alle 25/3200 s = 7,8 ms; je Interrupt werden 25 x 6 Byte
// gelesen (bei 5 MHz SPI rund 0,3 ms). Ohne FIFO muesste alle 312 us
// ein Einzelwert geholt werden - das waere eine unnoetig harte
// Echtzeitanforderung.
//
// Messbereich +-16 g im FULL_RES-Modus: 3,9 mg/LSB unabhaengig vom
// Bereich.
// =====================================================================
#pragma once

#include <cstddef>
#include <cstdint>

namespace wk {

class Adxl345 {
 public:
  static constexpr uint8_t kDeviceId = 0xE5;
  static constexpr float kLsbG = 0.0039f;   // FULL_RES: 3,9 mg/LSB
  static constexpr uint8_t kWatermark = 25;
  static constexpr std::size_t kFifoDepth = 32;

  /// `odr_hz` 3200 oder 1600 (alles andere wird auf 3200 gesetzt)
  bool begin(int cs_pin, int sclk, int miso, int mosi, int int1_pin,
             float odr_hz);

  /// Liest alle anstehenden FIFO-Eintraege. Die Beschleunigungen werden
  /// in g geschrieben. Rueckgabe: Anzahl gelesener Werte.
  std::size_t readFifo(float* ax, float* ay, float* az, std::size_t max);

  /// Anzahl der Werte im FIFO (0-32).
  uint8_t fifoLevel();

  bool present() const { return present_; }
  float odrHz() const { return odr_hz_; }
  /// Nyquist-Grenze der aktuellen Abtastrate.
  float nyquistHz() const { return 0.5f * odr_hz_; }
  /// Hoechste Drehzahl, bei der die `order`-te Ordnung noch aliasfrei
  /// messbar ist.
  float maxAliasFreeRpm(int order) const;

  uint8_t readRegister(uint8_t reg);
  void writeRegister(uint8_t reg, uint8_t value);

 private:
  void readBuffer(uint8_t reg, uint8_t* dst, std::size_t len);

  int cs_ = -1;
  int int1_ = -1;
  bool present_ = false;
  float odr_hz_ = 3200.0f;
};

}  // namespace wk

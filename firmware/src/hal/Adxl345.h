// SPDX-License-Identifier: MIT
// ADXL345 accelerometer over I2C (vibration, stage 2).
// =====================================================================
// ADXL345: Vibration, I2C
//
// WARUM I2C UND NICHT SPI
// Der Sensor sitzt am Ventilator, die Steuerung im Kasten; dazwischen
// liegt eine 8-polige GX12-Buchse (docs/Elektroschema.md 4.1). Von
// deren acht Pins gehen zwei an den Regler, einer ist 3,3 V und einer
// Masse. Fuer SPI braeuchte man vier Signalleitungen plus Masse - das
// passt nicht. Mit I2C reichen zwei, und der INA226 im Kasten haengt
// ohnehin am selben Bus.
//
// WAS DAS KOSTET
// 1. Keine Interruptleitung. In der GX16-8 ist kein Pin fuer INT1
//    uebrig, also wird der FIFO abgefragt statt gemeldet.
// 2. Eine viel niedrigere Abtastrate. Ein Messwert sind 6 Byte; mit
//    Registeradresse und Quittungsbits sind das rund 83 Bitzeiten,
//    bei 100 kHz also 0,83 ms. Mehr als etwa 1200 Werte je Sekunde
//    gibt der Bus nicht her. Mit Reserve bleiben 800 Hz - das ist der
//    Standardwert (SensorConfig::adxl_odr_hz).
//
// FOLGE FUER DIE AUSWERTUNG
// Bei 800 Hz liegt Nyquist bei 400 Hz. Bei Nenndrehzahl (5500 1/min,
// Drehfrequenz 91,7 Hz) sind damit die 1. bis 4. Ordnung messbar. Die
// Schaufelpassierfrequenz - 9. Ordnung, 825 Hz - ist mit I2C ueber
// diese Buchse grundsaetzlich nicht messbar. SignalAnalysis lehnt eine
// Ordnung oberhalb von Nyquist von sich aus ab und liefert dafuer 0,
// statt einen gefalteten Wert zu erfinden.
//
// Wer die Schaufelordnung braucht, kommt um eine Aenderung an der
// Hardware nicht herum (mehr Pins fuer SPI oder ein eigener
// Mikrocontroller am Sensor).
//
// Messbereich +-16 g im FULL_RES-Modus: 3,9 mg/LSB unabhaengig vom
// Bereich. Der FIFO laeuft weiter im Stream-Modus - er fuellt die
// Luecken zwischen zwei Abfragen, auch ohne Interruptleitung.
// =====================================================================
#pragma once

#include <cstddef>
#include <cstdint>
#include <string>

namespace wk {

class Adxl345 {
 public:
  static constexpr uint8_t kDeviceId = 0xE5;
  /// Kennung verbreiteter Nachbauten (GY-291-Module): gleiche Register,
  /// aber 0xE6 in DEVID. Am Projektmodul so gemessen (25.12.2026).
  static constexpr uint8_t kDeviceIdClone = 0xE6;
  static bool idOk(uint8_t id) { return id == kDeviceId || id == kDeviceIdClone; }
  bool isClone() const { return present_ && (addr_ == kAddrLow ? id_low_ : id_high_) == kDeviceIdClone; }
  static constexpr float kLsbG = 0.0039f;   // FULL_RES: 3,9 mg/LSB
  static constexpr std::size_t kFifoDepth = 32;
  /// Standardadresse (SDO/ALT ADDRESS auf GND, so sind die ueblichen
  /// Breakout-Platinen beschaltet). 0x1D gilt bei SDO auf 3,3 V;
  /// begin() probiert beide.
  static constexpr uint8_t kAddrLow = 0x53;
  static constexpr uint8_t kAddrHigh = 0x1D;

  /// Erwartet einen bereits gestarteten I2C-Bus (Wire.begin).
  /// `odr_hz` wird auf den naechsten zulaessigen Wert des Bausteins
  /// gelegt (100, 200, 400, 800, 1600, 3200 Hz).
  bool begin(float odr_hz);

  /// Liest alle anstehenden FIFO-Eintraege, hoechstens `max`.
  /// Beschleunigungen in g. Rueckgabe: Anzahl gelesener Werte.
  std::size_t readFifo(float* ax, float* ay, float* az, std::size_t max);

  /// Anzahl der Werte im FIFO (0-32).
  uint8_t fifoLevel();

  bool present() const { return present_; }
  uint8_t address() const { return addr_; }
  /// Ergebnis der letzten Suche in begin(): hat die Adresse quittiert,
  /// und welche Kennung (Register 0x00) kam zurueck? Fuer die Meldung,
  /// wenn ein Nachbau eine andere Kennung als 0xE5 liefert.
  bool ackLow() const { return ack_low_; }
  bool ackHigh() const { return ack_high_; }
  uint8_t idLow() const { return id_low_; }
  uint8_t idHigh() const { return id_high_; }
  float odrHz() const { return odr_hz_; }
  /// Nyquist-Grenze der aktuellen Abtastrate.
  float nyquistHz() const { return 0.5f * odr_hz_; }
  /// Hoechste Drehzahl, bei der die `order`-te Ordnung noch aliasfrei
  /// messbar ist.
  float maxAliasFreeRpm(int order) const;
  /// Zaehler fuer FIFO-Ueberlaeufe (Bus zu langsam oder Takt zu spaet).
  uint32_t overruns() const { return overruns_; }
  /// Fehlgeschlagene Lesezugriffe (nach Wiederholung) und Zugriffe, die
  /// erst im zweiten Verfahren gelangen.
  uint32_t readErrors() const { return read_errors_; }
  uint32_t readRetries() const { return read_retries_; }
  /// true: Lesen mit Wiederholstart, false: mit STOP dazwischen.
  bool repeatedStart() const { return rs_; }
  /// Diagnose (Konsole 'a'): beide Leseverfahren je n-mal probieren.
  std::string busTest(int n);
  /// Diagnose (Konsole 'r'): Register zuruecklesen, Rohwerte direkt.
  std::string rawDump();

  uint8_t readRegister(uint8_t reg);
  void writeRegister(uint8_t reg, uint8_t value);

 private:
  bool readBuffer(uint8_t reg, uint8_t* dst, std::size_t len);
  bool readOnce(uint8_t reg, uint8_t* dst, std::size_t len, bool rs);
  bool rs_ = true;
  uint32_t read_errors_ = 0;
  uint32_t read_retries_ = 0;

  uint8_t addr_ = kAddrLow;
  bool ack_low_ = false;
  bool ack_high_ = false;
  uint8_t id_low_ = 0;
  uint8_t id_high_ = 0;
  bool present_ = false;
  float odr_hz_ = 800.0f;
  uint32_t overruns_ = 0;
};

}  // namespace wk

// SPDX-License-Identifier: MIT
// The ESC servo pulse: LEDC hardware timer, silent during boot.
// =====================================================================
// Servosignal fuer den integrierten Regler des BULLET 4108-320
//
// 50 Hz, 1000-2000 us, erzeugt vom LEDC-Hardwaretimer des ESP32 mit
// 16 bit Auflösung: 20000 us / 65536 = 0,305 us je Schritt. Der Puls
// entsteht damit vollstaendig in Hardware - eine blockierte Task oder
// ein langer Netzwerkaufruf kann ihn nicht verzerren.
//
// Arming (docs/Steuerung-Hardware.md, Abschnitt 5):
//   * Der Pin wird zuerst als Ausgang auf LOW gelegt, damit beim Booten
//     keine undefinierten Impulse entstehen.
//   * Danach startet der LEDC-Kanal unmittelbar mit dem Leerlaufwert
//     1000 us und haelt ihn, bis die Betriebslogik etwas anderes
//     verlangt. Der Regler sieht beim Einschalten der 24 V also immer
//     ein gueltiges Leerlaufsignal.
//   * Der Stellwert kommt als Prozentwert 0-100 herein und wird linear
//     auf 1000-2000 us abgebildet. 0 % ist Leerlauf.
// =====================================================================
#pragma once

#include <cstdint>

namespace wk {

class EscOutput {
 public:
  static constexpr uint32_t kFreqHz = 50;
  static constexpr uint8_t kResolutionBits = 16;
  static constexpr uint32_t kPeriodUs = 1000000UL / kFreqHz;  // 20000
  static constexpr float kIdleUs = 1000.0f;
  static constexpr float kFullUs = 2000.0f;

  /// Legt den Pin still (LOW) und startet den LEDC-Kanal mit
  /// Leerlaufsignal. Muss als eines der ersten Dinge in setup()
  /// aufgerufen werden.
  bool begin(int pin, uint8_t ledc_channel = 0);

  /// Stellwert in Prozent (0 = Leerlauf). Wird auf [0, 100] begrenzt.
  void writePercent(float pct);

  /// Direkt in Mikrosekunden, begrenzt auf [1000, 2000].
  void writeMicroseconds(float us);

  /// Sofort Leerlauf. Wird bei jedem schweren Fehler aufgerufen.
  void idle() { writeMicroseconds(kIdleUs); }

  float lastUs() const { return last_us_; }
  float lastPercent() const { return last_pct_; }
  bool ready() const { return ready_; }

  /// Umrechnung ohne Ausgabe (fuer Anzeige und Simulation).
  static float percentToUs(float pct);

 private:
  int pin_ = -1;
  uint8_t channel_ = 0;
  bool ready_ = false;
  float last_us_ = kIdleUs;
  float last_pct_ = 0.0f;
};

}  // namespace wk

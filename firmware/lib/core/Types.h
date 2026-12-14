// SPDX-License-Identifier: MIT
// Shared enums and small value types.
// =====================================================================
// Grundtypen der Ventilatorsteuerung - frei von Arduino/ESP-IDF,
// damit alles in lib/core auf dem PC getestet werden kann.
// =====================================================================
#pragma once

#include <cstdint>

namespace wk {

/// Zustandsmaschine des Ventilators.
enum class FanState : uint8_t {
  Locked = 0,   ///< GESPERRT - nach jedem Neustart; keine Freigabe erteilt
  Arming,       ///< ARMIERT - Leerlaufsignal wird gehalten, Regler armiert
  Ready,        ///< BEREIT - Freigabe erteilt, Regler armiert, Motor steht
  Running,      ///< LAEUFT
  Stopping,     ///< FAEHRT HERUNTER - Rampe auf null
  Fault,        ///< STOERUNG - verriegelt, Quittierung erforderlich
};

/// Betriebsart.
enum class ControlMode : uint8_t {
  Speed = 0,    ///< Drehzahlregelung (PID)
  Throttle,     ///< direkte Gasvorgabe (Diagnose)
};

/// Schwere eines Fehlers.
enum class FaultSeverity : uint8_t {
  None = 0,
  Soft,         ///< geregeltes Herunterfahren ueber die Rampe
  Hard,         ///< sofort Leerlaufsignal (1000 us)
};

/// Fehlerursachen. Reihenfolge = Prioritaet (erste gewinnt).
enum class FaultCode : uint8_t {
  None = 0,
  // Es gibt bewusst keinen Not-Aus-Fehler: Der Not-Aus ist ein
  // Zwischenstecker in der Netzzuleitung. Loest er aus, ist die ganze
  // Anlage stromlos - der ESP32 eingeschlossen -, und es gibt niemanden
  // mehr, der einen Fehler melden koennte. Den Wiederanlaufschutz
  // uebernimmt der Zustand Locked nach jedem Neustart.
  OverSpeed,      ///< Drehzahl ueber Abschaltgrenze
  VibrationTrip,  ///< Vibrationsgrenzwert ueberschritten
  VibrationJump,  ///< ploetzlicher Vibrationsanstieg
  OverCurrent,    ///< Strom ueber Abschaltgrenze
  HallLost,       ///< kein Drehzahlsignal bei laufendem Motor
  OverTemp,       ///< Uebertemperatur
  UnderVoltage,   ///< Versorgungsspannung zu niedrig
  OverVoltage,    ///< Versorgungsspannung zu hoch
  Watchdog,       ///< Totmann: kein Lebenszeichen
  SensorFail,     ///< Messkette ausgefallen (INA226/ADXL345/DS18B20)
  ManualStop,     ///< Not-Halt ueber die Oberflaeche
};

/// Warnungen (kein Abschaltgrund), als Bitmaske.
enum WarningBits : uint32_t {
  kWarnNone = 0,
  kWarnVibration = 1u << 0,
  kWarnTemp = 1u << 1,
  kWarnCurrent = 1u << 2,
  kWarnSetpointAdjusted = 1u << 3,  ///< Sollwert lag im Sperrbereich
  kWarnTraversing = 1u << 4,        ///< Sperrbereich wird gerade durchfahren
  kWarnNoVibSensor = 1u << 5,
  kWarnNoPowerSensor = 1u << 6,
  kWarnNoTempSensor = 1u << 7,
  kWarnTestMode = 1u << 8,          ///< Pruefmodus (Ueberdrehzahl) freigeschaltet
  kWarnSimulation = 1u << 9,        ///< Simulationsbetrieb, keine echte Hardware
};

/// Ein Fehlerereignis.
struct Fault {
  FaultCode code = FaultCode::None;
  FaultSeverity severity = FaultSeverity::None;
  float value = 0.0f;   ///< gemessener Wert, der ausgeloest hat
  float limit = 0.0f;   ///< verletzte Grenze

  bool active() const { return code != FaultCode::None; }
};

/// Satz aller Messwerte zu einem Zeitpunkt. `*_valid` ist false, wenn der
/// zugehoerige Sensor nicht antwortet oder noch keinen Wert geliefert hat.
struct SensorSnapshot {
  float n_rpm = 0.0f;
  bool n_valid = false;

  float voltage_v = 0.0f;
  float current_a = 0.0f;
  float power_w = 0.0f;
  bool power_valid = false;

  float vib_rms_g = 0.0f;    ///< Effektivwert (Vektorbetrag, Gleichanteil entfernt)
  float vib_order1_g = 0.0f; ///< Amplitude bei Drehfrequenz
  float vib_order9_g = 0.0f; ///< Amplitude bei 9-facher Drehfrequenz (Z_Rotor = 9)
  float vib_peak_g = 0.0f;
  bool vib_valid = false;
  /// false, wenn die Schaufelordnung ueber Nyquist liegt und deshalb
  /// NICHT gemessen wurde (ADXL345 ueber I2C: immer). `vib_order9_g`
  /// ist dann 0 und keine Messung.
  bool vib_blade_valid = false;

  float temp_c = 0.0f;
  bool temp_valid = false;
};

const char* toString(FanState s);
const char* toString(ControlMode m);
const char* toString(FaultCode c);
const char* toString(FaultSeverity s);

/// Deutscher Klartext fuer die Oberflaeche und das Ereignisprotokoll.
const char* faultText(FaultCode c);

// =====================================================================
// Was geht wirklich an den Regler?
// =====================================================================

/// Stellwert, der auf den ESC-Pin gehoert.
///
/// Im Simulationsbetrieb ist das **immer Leerlauf**, unabhaengig vom
/// gerechneten Stellwert. Grund: In der Simulation kommen Drehzahl,
/// Strom, Vibration und Temperatur aus einem Modell. Gaebe der Pin
/// trotzdem den Stellwert aus, liefe ein angeschlossener Motor wirklich
/// an - aber Ueberdrehzahl-, Ueberstrom-, Vibrations- und
/// Temperaturabschaltung saehen die gerechneten Werte und nicht die des
/// laufenden Motors. Der Motor liefe ohne Schutznetz.
///
/// Die Simulation prueft deshalb alles ausser der Leistung:
/// Zustandsmaschine, Rampen, Regler, Abschaltungen, Oberflaeche und
/// Schnittstelle. Wer den Motor drehen will, schaltet sie ab; die
/// offene Gasvorgabe der Stufe 1 ist dafuer da.
///
/// Als freie Funktion und nicht als `if` in App::controlStep, damit die
/// Regel auf dem Rechner pruefbar ist - sie ist sicherheitsrelevant.
inline float escOutputPercent(float computed_pct, bool simulating) {
  return simulating ? 0.0f : computed_pct;
}

}  // namespace wk

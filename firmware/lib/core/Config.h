// =====================================================================
// Konfiguration: alle Grenzwerte, Reglerparameter und Netzdaten an
// einer Stelle. Wird als JSON in LittleFS (/config.json) gehalten und
// ist ueber die Weboberflaeche einsehbar.
//
// Grenzwerte werden beim Laden immer validiert (clamp + Meldung), damit
// eine beschaedigte oder von Hand verpfuschte Datei nie zu einem
// gefaehrlichen Zustand fuehrt. Schlaegt das Laden fehl, gelten die
// Standardwerte dieses Headers.
// =====================================================================
#pragma once

#include <string>
#include <vector>

#include "BlockedRanges.h"
#include "Pid.h"
#include "RampLimiter.h"

namespace wk {

/// Sicherheitsgrenzen. Alle Werte sind harte Obergrenzen; die
/// Validierung laesst nichts Groesseres zu als die hier genannten
/// `kAbs*`-Konstanten.
struct Limits {
  // --- Drehzahl ------------------------------------------------------
  float n_nominal_rpm = 5500.0f;     ///< Nenndrehzahl (Auslegungspunkt)
  float n_max_normal_rpm = 6000.0f;  ///< Hoechstdrehzahl im Normalbetrieb
  float n_max_test_rpm = 6600.0f;    ///< nur im freigeschalteten Pruefmodus
  float n_min_run_rpm = 1200.0f;     ///< darunter kein geregelter Betrieb
  float n_trip_margin_pct = 5.0f;    ///< Abschaltdrehzahl = Grenze * (1+x/100)

  // --- Vibration (ADXL345, g) ---------------------------------------
  float vib_rms_warn_g = 0.50f;
  float vib_rms_trip_g = 1.00f;
  float vib_jump_g = 0.30f;          ///< Anstieg innerhalb des Fensters
  unsigned vib_jump_window_ms = 1000;

  // --- Temperatur (DS18B20, Grad C) ---------------------------------
  float temp_warn_c = 60.0f;
  float temp_trip_c = 70.0f;

  // --- Strom und Spannung (INA226) ----------------------------------
  float current_warn_a = 12.0f;
  float current_trip_a = 15.0f;
  float voltage_min_v = 20.0f;
  float voltage_max_v = 26.5f;

  // --- Zeiten --------------------------------------------------------
  unsigned hall_timeout_ms = 500;    ///< kein Impuls bei laufendem Motor
  unsigned watchdog_ms = 2000;       ///< Totmann (Vorgabe: 2 s)
  unsigned arming_hold_ms = 3000;    ///< Leerlauf halten, bis der Regler armiert
  unsigned sensor_timeout_ms = 2000; ///< Messkette gilt als ausgefallen

  // --- Stellbereich --------------------------------------------------
  float throttle_max_pct = 90.0f;    ///< Ausgangsbegrenzung des Reglers
  float throttle_min_pct = 0.0f;

  // --- Absolute Obergrenzen (nicht ueber die Oberflaeche aenderbar) --
  static constexpr float kAbsMaxRpm = 6600.0f;
  static constexpr float kAbsMaxCurrentA = 20.0f;
  static constexpr float kAbsMaxTempC = 85.0f;
  static constexpr float kAbsMaxVibG = 4.0f;
  static constexpr float kAbsMaxThrottlePct = 95.0f;
  static constexpr unsigned kAbsMaxWatchdogMs = 5000;

  /// Abschaltdrehzahl fuer eine Betriebsgrenze.
  float tripSpeed(float limit_rpm) const {
    return limit_rpm * (1.0f + n_trip_margin_pct / 100.0f);
  }
};

/// Ablauf des Resonanzlaufs.
struct ResonanceConfig {
  float n_from_rpm = 1500.0f;
  float n_to_rpm = 6000.0f;
  float n_step_rpm = 100.0f;
  unsigned settle_ms = 1500;    ///< Beruhigen nach dem Drehzahlschritt
  unsigned measure_ms = 2000;   ///< Messdauer je Stufe
  float detect_factor = 1.8f;   ///< Ausschlag > Faktor * Grundlinie
  float detect_abs_g = 0.08f;   ///< ... und mindestens so viel ueber der Grundlinie
  float band_margin_rpm = 150.0f;  ///< Sicherheitsabstand je Bandseite
  /// Halbe Fensterbreite des gleitenden Medians, der als Grundlinie
  /// dient (in Stufen). 7 heisst: +-7 Nachbarstufen, bei 100 1/min
  /// Schrittweite also 1500 1/min. Begruendung in Resonance.h.
  int baseline_window_steps = 7;
  float abort_vib_g = 1.00f;    ///< Abbruch des Laufs (nicht der Anlage)
  bool include_order_criterion = true;  ///< auch Ordnung 1 und 9 bewerten
};

/// Messkette.
struct SensorConfig {
  float adxl_odr_hz = 3200.0f;   ///< 3200 Hz: 9. Ordnung bis 6600 1/min aliasfrei
  unsigned adxl_window = 1024;   ///< Analysefenster (Samples)
  float hall_pulses_per_rev = 1.0f;
  unsigned hall_average = 4;     ///< gleitender Mittelwert ueber n Perioden
  unsigned hall_min_interval_us = 2000;  ///< Entprellung (=> max 30000 1/min)
  float shunt_mohm = 2.0f;
  float ina_max_current_a = 40.96f;
  int blade_count = 9;           ///< Z_Rotor, bestimmt die Hauptordnung
  bool simulate = false;         ///< Simulationsbetrieb ohne Hardware
};

/// Netz und Zugriff.
struct NetConfig {
  std::string hostname = "windkanal";
  std::string sta_ssid;          ///< bekanntes Netz (leer = nur AP)
  std::string sta_pass;
  std::string sta_ssid2;         ///< zweites bekanntes Netz
  std::string sta_pass2;
  std::string ap_ssid = "Windkanal-Ventilator";
  std::string ap_pass = "windkanal24";   ///< ANNAHME, beim ersten Start aendern
  std::string ui_pass_hash;      ///< SHA-256(salt + Passwort), hex
  std::string ui_pass_salt;
  std::string ota_pass = "windkanal24";  ///< ANNAHME, beim ersten Start aendern
  unsigned telemetry_hz = 10;
  unsigned csv_rows = 6000;      ///< Ringpuffer fuer den CSV-Download
  unsigned csv_hz = 10;
};

struct Config {
  Limits limits{};
  PidConfig pid{};
  RampConfig ramp{};
  ResonanceConfig resonance{};
  SensorConfig sensors{};
  NetConfig net{};
  BlockedRanges blocked{};

  /// Begrenzt alle Werte auf sinnvolle Bereiche. Jede Korrektur wird in
  /// `notes` als Klartext vermerkt (fuer das Ereignisprotokoll).
  void validate(std::vector<std::string>* notes = nullptr);

  /// Serialisierung. Implementierung in ConfigJson.cpp (ArduinoJson).
  std::string toJson(bool include_secrets = false) const;
  /// Gibt false zurueck, wenn der Text kein gueltiges JSON ist. Felder,
  /// die fehlen, behalten ihren bisherigen Wert.
  bool fromJson(const std::string& json, std::vector<std::string>* notes = nullptr);
};

}  // namespace wk

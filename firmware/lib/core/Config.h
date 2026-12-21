// SPDX-License-Identifier: MIT
// All limits and settings in one place, with validation.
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
#include "Features.h"
#include "Guards.h"
#include "Pid.h"
#include "ProjectInfo.h"
#include "RampLimiter.h"
#include "ReleaseGate.h"
#include "ThrottleCurve.h"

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
  /// Pruefmodus: zulaessige Ueberdrehzahl als Faktor der Nenndrehzahl.
  /// 1,2 ist der Containment-Faktor der Auslegung
  /// (params/parameters.py: N_OVERSPEED_FACTOR).
  float overspeed_factor = 1.2f;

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
  float throttle_max_pct = 90.0f;    ///< harte Ausgangsbegrenzung des Reglers
  float throttle_min_pct = 0.0f;

  /// Totband des Reglers, gemessen am BULLET 4108-320 ohne Laufrad
  /// (14. Dezember 2026): Anlauf ab 11 %, Weiterlauf bis 10 %.
  ///
  /// `throttle_min_run_pct` ist das kleinste Gas, bei dem der Motor
  /// ueberhaupt weiterlaeuft. Alles darunter ist Stillstand - solche
  /// Stellwerte werden als "aus" behandelt, nicht als "ganz langsam".
  /// Mit 10 % steht der Wert genau auf dem gemessenen Rand; wer
  /// Sicherheit will, setzt ihn hoeher, nicht tiefer.
  float throttle_min_run_pct = 10.0f;
  /// Gas, auf das beim Start kurz gesprungen wird. 12 % liegt ueber
  /// den gemessenen 11 % Anlaufgas, mit einem Prozentpunkt Luft fuer
  /// Exemplarstreuung und die Reibung eines montierten Laufrads.
  float throttle_start_pct = 12.0f;
  /// Wie lange dieser Anlaufstoss gehalten wird. Ohne Haltezeit wuerde
  /// die Rampe sofort wieder darunter fallen, bevor der Motor
  /// angelaufen ist.
  unsigned throttle_start_kick_ms = 500;
  /// Gemessene Gasstellung, bei der der Ventilator die Nenndrehzahl
  /// erreicht. 0 heisst "aus KV und Versorgungsspannung rechnen"
  /// (s. Config::throttleLimitPct). Sobald die Drehzahl einmal
  /// gemessen wurde, gehoert der wirkliche Wert hierher - er ist
  /// immer groesser als der gerechnete, weil die Last Drehzahl kostet.
  float throttle_at_nominal_pct = 0.0f;

  // --- Absolute Obergrenzen (nicht ueber die Oberflaeche aenderbar) --

  /// **Die freigegebene Gasgrenze. Diese Zahl ist die Zusage dieses
  /// Projekts, und sie wird von keiner Einstellung ueberschritten.**
  ///
  /// Woher sie kommt: Nenndrehzahl laut Auslegung 5500 1/min bei
  /// KV 320 und 24 V, also rechnerisch 5500 / (320 * 24) = 71,6 %.
  /// Die Messung ohne Laufrad ergab bei 71,5 % genau 5421 1/min - mit
  /// Laufrad wird es weniger, die Zahl liegt also auf der sicheren
  /// Seite.
  ///
  /// Bei 100 % waeren es hochgerechnet rund 7800 1/min. Der Rotor
  /// besteht aus 3D-gedruckten Teilen. Der Abstand zwischen 71,6 % und
  /// 100 % ist kein Reglerspielraum, sondern der Grund, warum das
  /// Laufrad ganz bleibt.
  ///
  /// **Warum das hier als feste Zahl steht und nicht in der
  /// Konfiguration:** Bis zur Veroeffentlichung war die Grenze aus
  /// `throttle_max_pct`, `throttle_at_nominal_pct`, `n_nominal_rpm`,
  /// `motor_kv` und `supply_v` gerechnet - alles Werte, die in der
  /// Oberflaeche stehen. Wer `throttle_max_pct` auf 95 stellte, bekam
  /// 95 % Gas und damit rund 7400 1/min, ohne dass irgendetwas
  /// widersprochen haette. Fuer ein Einzelstueck, das sein Erbauer
  /// bedient, war das vertretbar. Fuer ein Projekt zum Nachbauen ist
  /// es das nicht.
  ///
  /// Wer einen anderen Rotor hat, aendert diese Zahl im Quelltext,
  /// uebersetzt neu und weiss dann, was er getan hat. Genau das ist
  /// der Unterschied zu einem Eingabefeld.
  static constexpr float kApprovedThrottlePct = 71.6f;

  /// Drehzahl, auf die sich die freigegebene Gasgrenze bezieht.
  /// Steht hier, damit die Oberflaeche "71,6 % = 5500 1/min" schreiben
  /// kann, ohne es nachzurechnen.
  static constexpr float kApprovedRpm = 5500.0f;

  /// Obergrenze der Hintergrundbeleuchtung in Prozent.
  ///
  /// NICHT 100, und der Grund ist der Strom, nicht der Geschmack.
  ///
  /// Der DC/DC-Wandler 24 V -> 5 V ist der verbaute 1-A-Typ und wird
  /// vorerst nicht getauscht (die Teileliste fordert laengst >= 2 A,
  /// das Teil liegt noch nicht vor). Die Hintergrundbeleuchtung ist
  /// der groesste einzelne Verbraucher am 5-V-Zweig: rund 120 mA
  /// typisch, 160 mA im schlechtesten Fall bei voller Helligkeit.
  /// Dazu der ESP32 mit Spitzen bis 350 mA beim Senden.
  ///
  /// Bei 70 % bleibt die Spitze bei rund 0,5 A - die Haelfte dessen,
  /// was auf dem Wandler steht. Das ist der Abstand, den ein billiges
  /// 1-A-Modul im geschlossenen Kasten neben einem 350-W-Netzteil
  /// braucht: Sein Nennstrom gilt bei Raumtemperatur und mit
  /// Kuehlflaeche, und beides ist dort nicht gegeben.
  ///
  /// **Diese Grenze darf steigen, sobald der >= 2-A-Wandler verbaut
  /// ist** - anders als die Gasgrenze schuetzt sie kein Laufrad,
  /// sondern ein Bauteil. Wer sie anhebt, traegt den Wandlertausch
  /// in docs/Steuerung-Hardware.md Abschnitt 3 (E12) nach.
  static constexpr float kBacklightMaxPct = 70.0f;

  /// Vorgabe der Helligkeit. Gedimmt, aus demselben Grund - und weil
  /// eine Anzeige im Kastendeckel eines abgedunkelten Messraums bei
  /// voller Helligkeit blendet.
  static constexpr float kBacklightDefaultPct = 60.0f;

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
  /// I2C-Takt. 100 kHz passt zu den 4,7-kOhm-Pull-ups und den 0,6 m
  /// Leitung der GX16-8 (docs/Elektroschema.md 4.1). Mehr braucht
  /// kleinere Pull-ups - Hardwareaenderung, nicht Konfiguration.
  unsigned i2c_hz = 100000;
  /// Abtastrate des ADXL345. Ueber I2C sind bei 100 kHz rund 1200
  /// Werte je Sekunde moeglich; 800 Hz lassen Reserve fuer den INA226
  /// am selben Bus. Nyquist 400 Hz heisst: bei Nenndrehzahl sind die
  /// 1. bis 4. Ordnung messbar, die Schaufelordnung (9., 825 Hz)
  /// nicht. Begruendung in src/hal/Adxl345.h.
  float adxl_odr_hz = 800.0f;
  /// Analysefenster. 512 Werte bei 800 Hz sind 0,64 s Messzeit und
  /// 1,56 Hz Frequenzaufloesung - fuer die 1. Ordnung (91,7 Hz bei
  /// Nenndrehzahl) reichlich.
  unsigned adxl_window = 512;
  float hall_pulses_per_rev = 2.0f;   ///< Rev. 11 (D3): 2 Magnete gegenueber im Rotoradapter
  unsigned hall_average = 4;     ///< gleitender Mittelwert ueber n Perioden
  unsigned hall_min_interval_us = 2000;  ///< Entprellung (=> max 30000 1/min)
  float shunt_mohm = 1.5f;       ///< 21.12.2026: gekaufter Shunt 50 A / 75 mV = 1,5 mOhm
  float ina_max_current_a = 54.6f;  ///< 81,92 mV / 1,5 mOhm
  int blade_count = 9;           ///< Z_Rotor, bestimmt die Hauptordnung
  bool simulate = false;         ///< Simulationsbetrieb ohne Hardware
};

/// Netz und Zugriff.
struct NetConfig {
  /// Geraetename fuer mDNS (http://<hostname>.local). Vorgabe aus
  /// ProjectInfo.h - dort umbenennen, nicht hier.
  std::string hostname = project::deviceName();
  std::string sta_ssid;          ///< bekanntes Netz (leer = nur AP)
  std::string sta_pass;
  std::string sta_ssid2;         ///< zweites bekanntes Netz
  std::string sta_pass2;
  std::string ap_ssid = project::apSsidDefault();

  /// Passwort des eigenen Zugangspunkts.
  ///
  /// **Leer heisst: beim Start auf den Standardwert setzen**
  /// ("windkanal24", siehe Credentials.h). Wer das Geraet ausserhalb
  /// eines privaten Netzes betreibt, aendert es in der Oberflaeche;
  /// solange es gilt, weist die Oberflaeche darauf hin.
  std::string ap_pass;
  std::string ui_pass_hash;      ///< SHA-256(salt + Passwort), hex
  std::string ui_pass_salt;
  /// Passwort fuer OTA-Updates. Leer heisst ebenfalls: wuerfeln.
  std::string ota_pass;

  /// Nur noch fuer die Rueckwanderung: Geraete aus der Zwischenfassung
  /// tragen hier `true` und ein gewuerfeltes Anmeldepasswort, das
  /// niemand mehr kennt. WebServerApp::begin() setzt sie beim Start
  /// auf den Standardwert zurueck und loescht das Merkmal.
  ///
  /// Ob der Standardwert gilt, wird nicht hier gefuehrt, sondern aus
  /// dem Hash gerechnet (WebServerApp::usesDefaultPassword) - ein
  /// zweiter Schalter waere ein zweiter Zustand, der auseinanderlaeuft.
  bool ui_pass_initial = false;

  /// Sprache der Oberflaeche beim ersten Oeffnen: "de" oder "en".
  /// Jeder Browser merkt sich danach seine eigene Wahl; das hier ist
  /// nur die Vorgabe fuer ein frisches Geraet.
  std::string language = "de";
  unsigned telemetry_hz = 4;   ///< an die Oberflaeche; 10 Hz erzeugten zu viel Speicherverkehr (16.12.2026)
  unsigned csv_rows = 300;       ///< Ringpuffer fuer den CSV-Download (fest belegt, 300 x 56 B = 17 kB = 30 s bei 10 Hz; 6000 passten nicht in den Speicher)
  unsigned csv_hz = 10;
};

/// Freigabe mit Bestaetigung an der Anzeige.
/// Fristen und Grenzen stehen in ReleaseTimings; hier steht, was
/// darueber hinaus einstellbar ist.
struct ReleaseConfig {
  ReleaseTimings timings{};

  /// Darf ohne bestaetigende Anzeige gefahren werden?
  ///
  /// **Vorgabe aus, und das ist keine Formalie.** Die Freigabe an der
  /// Anzeige bezeugt, dass jemand am Geraet steht und hinsieht - dass
  /// der Kanal frei ist und niemand die Haende drin hat. Wer diesen
  /// Schalter anlegt, nimmt genau diese Bezeugung heraus.
  ///
  /// Gedacht ist er fuer Pruefzwecke am Schreibtisch, mit abgezogenem
  /// Motor. Ist er an, traegt die Oberflaeche einen roten Dauerstreifen
  /// und jeder Start steht so im Ereignisprotokoll - damit niemand
  /// vergisst, dass er an ist.
  bool allow_without_display = false;

  /// Welcher Anzeigebaustein verbaut ist. "auto" erkennt ihn beim
  /// Start; viele guenstige Module lassen sich aber nicht auslesen
  /// (MISO nicht belegt), dann wird hier von Hand eingetragen.
  /// Erlaubt: "auto", "ili9486", "st7796s".
  std::string controller = "auto";

  /// Helligkeit der Hintergrundbeleuchtung in Prozent. Geklemmt auf
  /// Limits::kBacklightMaxPct - dort steht, warum.
  float backlight_pct = Limits::kBacklightDefaultPct;

  /// Kalibrierung des resistiven Touch: acht Rohwerte (vier Ecken,
  /// je x und y), wie sie DisplayPanel::calibrateTouch liefert. Leer
  /// heisst: die Eckwerte des Treibers. Die reichen, um die beiden
  /// grossen Schaltflaechen im Freigabe-Dialogfeld zu treffen, aber
  /// nicht fuer mehr.
  ///
  /// Warum nicht automatisch beim ersten Start kalibrieren: Eine
  /// Kalibrierung verlangt, dass jemand vier Marken antippt. Ein
  /// Geraet, das beim Einschalten darauf wartet, startet nicht - und
  /// das faellt frueher oder spaeter mit angeschlossenem Motor auf.
  /// Angestossen wird sie deshalb von Hand (serielle Konsole, Taste
  /// `t`), und nur bei gesperrtem Motor.
  std::vector<uint16_t> touch_cal;

  /// Reihenfolge der angezeigten Werte, als Kennungen. Leer heisst:
  /// die eingebaute Reihenfolge.
  std::vector<std::string> values;
};

struct Config {
  /// Ausbaustufe. Kommt aus der Build-Option und wird nicht aus der
  /// Konfigurationsdatei gelesen - wer keinen Sensor angeschlossen hat,
  /// soll ihn nicht per JSON herbeireden koennen. Nur der
  /// Simulationsbetrieb hebt sie auf Features::all().
  Features features = Features::fromBuild();

  Limits limits{};
  PidConfig pid{};
  RampConfig ramp{};
  ResonanceConfig resonance{};
  SensorConfig sensors{};
  NetConfig net{};
  BlockedRanges blocked{};
  ReleaseConfig release{};

  /// Eingang "Schutzeinrichtungen montiert" (Stufe 2, Vorgabe aus).
  GuardConfig guards{};

  /// Welche Stromversorgung verbaut ist.
  ///
  /// **Rein informativ.** Die Elektronik hinter dem Netzteil ist in
  /// beiden Varianten dieselbe, und die Regelung kennt den Unterschied
  /// nicht. Was sich unterscheidet, sind die Hinweise: Wer ein
  /// eingebautes Netzteil hat, muss bei Arbeiten im Kasten an die
  /// Netzspannung denken; wer ein Tischnetzteil hat, zieht den Stecker.
  ///
  /// Erlaubt: "" (nicht angegeben), "builtin" (Netzteil im Sockel,
  /// LRS-350-24), "external" (externes 24-V-Tischnetzteil).
  ///
  /// Seit Rev. 9 (14.12.2026) sind beide Varianten konstruktiv da:
  ///
  /// * "builtin"  - Netzteil **LRS-350-24 im Steuerkasten 22**, 230 V
  ///                im Geraet, Beruehrungsschutz 28. Verdrahtung nur
  ///                durch oder mit Abnahme einer Elektrofachkraft.
  ///                `docs/Elektroschema.md` Abschnitte 1 bis 7.
  /// * "external" - **Tischnetzteil Mean Well GST280A24-C6P**
  ///                ausserhalb des Geraets, Steuerkasten 40 ohne
  ///                230 V. `docs/Elektroschema.md` Abschnitt 8.
  ///
  /// **Die Elektronik dahinter ist dieselbe, und die Firmware
  /// unterscheidet nicht.** Der Wert ist rein informativ: Er
  /// entscheidet, welche Hinweise die Oberflaeche zeigt, und sonst
  /// nichts. Es gibt bewusst keine Logik, die daran haengt - eine
  /// Sicherheitsfunktion, die von einem frei eintragbaren Textfeld
  /// abhaengt, waere keine.
  ///
  /// Die Vorgabe bleibt "" (nicht angegeben). Ein Geraet soll nicht
  /// behaupten, mit 230 V im Inneren gebaut zu sein, nur weil das die
  /// aeltere Variante ist - wer es wissen muss, traegt es ein.
  std::string variant;

  /// Gemessene Gas-Drehzahl-Kennlinie (ohne Laufrad). Dient der
  /// Anzeige und der Abschaetzung - NICHT der Gasgrenze, s. dort.
  /// Vorbelegt mit den beiden gesicherten Messpunkten.
  ThrottleCurve curve = [] {
    ThrottleCurve c;
    c.setDefaults();
    return c;
  }();

  /// Hoechstdrehzahl der aktuellen Betriebsart.
  float speedLimitRpm(bool test_mode) const {
    return test_mode ? limits.n_max_test_rpm : limits.n_max_normal_rpm;
  }

  /// Gasgrenze in Prozent.
  ///
  /// In der offenen Steuerkette (Stufe 1, keine Drehzahlmessung) ist
  /// das die einzige Drehzahlbegrenzung, die es gibt. Sie wird aus der
  /// Leerlaufbeziehung des Motors gerechnet:
  ///
  ///     n = KV * U * Gas/100        ->    Gas = 100 * n / (KV * U)
  ///
  /// Mit KV = 320 1/min/V, U = 24 V und n = 5500 1/min (Nenndrehzahl
  /// Rev. 5) ergibt das 71,6 % - entsprechend 1716 us Pulsbreite.
  ///
  /// Diese Beziehung gilt ohne Last und liefert damit die HOECHSTE
  /// Drehzahl, die eine Gasstellung ueberhaupt erzeugen kann. Mit
  /// Laufrad wird es weniger. Die Grenze ist also konservativ: Die
  /// Nenndrehzahl kann rechnerisch nicht ueberschritten werden, der
  /// Ventilator erreicht sie bei dieser Gasstellung aber womoeglich
  /// noch nicht ganz. Das ist die richtige Richtung - ohne Messung
  /// wird nach unten geirrt, nicht nach oben.
  ///
  /// Sobald die Drehzahl einmal gemessen wurde, tragt man die
  /// gemessene Gasstellung in `limits.throttle_at_nominal_pct` ein;
  /// dann wird von dort aus linear skaliert.
  ///
  /// Im Pruefmodus gilt die `overspeed_factor`-fache Nenndrehzahl.
  /// Die harte Grenze `throttle_max_pct` wird nie ueberschritten.
  ///
  /// **Die gemessene Kennlinie (`curve`) geht hier bewusst NICHT ein.**
  /// Sie wurde ohne Laufrad aufgenommen und ergaebe fuer 5500 1/min
  /// rund 72,5 % - also MEHR als die gerechneten 71,6 %. Eine Messung
  /// ohne Last darf eine Grenze nicht nach oben verschieben: Mit
  /// Laufrad ist dieselbe Gasstellung langsamer, aber der Motor ist
  /// derselbe, und was ihn zerlegt, ist die Drehzahl im Leerlauf -
  /// etwa wenn das Laufrad sich loest. Die Kennlinie dient der
  /// Anzeige, nicht der Begrenzung.
  float throttleLimitPct(bool test_mode) const;

  /// Rechnerische Drehzahl zu einer Gasstellung, fuer die Anzeige.
  /// Nimmt die gemessene Kennlinie, wenn es sie gibt, sonst die
  /// Leerlaufbeziehung aus KV und Versorgungsspannung.
  float estimatedRpm(float throttle_pct) const;

  /// true, wenn `estimatedRpm` auf einer Messung beruht und nicht auf
  /// dem Typenschild. Die Oberflaeche schreibt das dazu.
  bool rpmEstimateIsMeasured() const { return curve.usable(); }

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

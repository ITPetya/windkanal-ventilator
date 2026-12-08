// =====================================================================
// Zentrale Pinbelegung - ESP32-DevKitC V4 (WROOM-32, klassisch)
//
// Massgeblich ist docs/Elektroschema.md, Abschnitt 4.1 (Belegung der
// GX12-8). Diese Datei bildet sie ab und wird nicht eigenmaechtig
// geaendert.
//
// Pin 1 der GX12-8 ist das Reglersignal, Pin 2 dessen Masse; die
// Pins 3 bis 8 sind in Stufe 1 frei und in Stufe 2 mit den Sensoren
// belegt. Die Pull-ups sitzen auf dem Lochraster im Steuerkasten,
// nicht im ESP32 - GPIO34 bis 39 haben gar keine internen.
// =====================================================================
#pragma once

#include <cstdint>

namespace pins {

// --- Motoransteuerung (GX12-8 Pin 1 und 2) ---------------------------
// GPIO25: kein Strapping-Pin, nicht am Flash beteiligt, beim Reset
// hochohmiger Eingang. Damit am Reglereingang waehrend des Bootens
// kein undefinierter Pegel und erst recht kein gueltiger Servopuls
// anliegt, gehoert ein Pull-down nach GND an diesen Pin (Elektroschema,
// Hinweis zu R1). Die Firmware zieht den Pin ausserdem als allererste
// Anweisung in setup() auf LOW.
constexpr int ESC_PWM = 25;        // 330 Ohm in Reihe -> GX12-8 Pin 1

// --- Drehzahl (Stufe 2, GX12-8 Pin 6) --------------------------------
// GPIO34 ist reiner Eingang ohne internen Pull-up; 10 kOhm extern.
constexpr int HALL = 34;
constexpr bool HALL_INTERNAL_PULLUP = false;

// --- I2C: ADXL345 ueber die GX12-8 (Pin 4/5) und INA226 im Kasten ----
// Der ADXL345 haengt in Stufe 2 am I2C-Bus, nicht an SPI: durch die
// 8-polige Buchse passt kein SPI (Elektroschema 4.1). Folge: kein
// INT1-Pin, also Abtastung durch Abfragen (Polling), und eine deutlich
// niedrigere Abtastrate - s. SensorConfig::adxl_odr_hz.
constexpr int I2C_SDA = 21;        // 4,7 kOhm Pull-up
constexpr int I2C_SCL = 22;        // 4,7 kOhm Pull-up
constexpr int INA_ALERT = 36;      // nur Eingang; INA226 sitzt im Kasten
constexpr int ADXL_INT1 = -1;      // nicht verdrahtet: kein Pin in der GX12-8

// --- 1-Wire (Stufe 2, GX12-8 Pin 7) ----------------------------------
constexpr int ONEWIRE = 27;        // 4,7 kOhm Pull-up

// --- Anzeige ---------------------------------------------------------
// In Stufe 1 ist nichts bestueckt. -1 heisst "nicht vorhanden"; die
// Stueckliste des Steuerkastens kennt weder Summer noch RGB-LED, und
// der DevKitC V4 hat nur eine Betriebs-LED ohne GPIO.
constexpr int BUZZER = -1;
constexpr int LED_RGB = -1;

// Hinweis: Der Not-Aus ist ein Zwischenstecker in der Netzzuleitung.
// Bei Not-Aus ist die ganze Anlage stromlos, der ESP32 eingeschlossen.
// Es gibt deshalb weder einen Not-Aus-Eingang noch ein Relais. Den
// Wiederanlaufschutz uebernehmen der Zwischenstecker (mechanisch) und
// die Firmware (Zustand GESPERRT nach jedem Neustart).

}  // namespace pins

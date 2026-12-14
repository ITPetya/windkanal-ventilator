// SPDX-License-Identifier: MIT
// Build options: which sensors exist, which stage, which environment.
// =====================================================================
// Ausbaustufe: welche Messgroessen die Anlage ueberhaupt besitzt
//
// Warum ueberhaupt Schalter?
// Stufe 1 hat nur Motor und Regler. Ohne Drehzahlmessung gibt es keine
// Drehzahlregelung, ohne ADXL345 keinen Resonanzlauf, ohne INA226
// keine Strom- und Spannungsueberwachung. Diese Funktionen bleiben
// vollstaendig im Code - sie werden nur nicht erwartet.
//
// Der Unterschied ist wichtig: Ein Sensor, der erwartet wird und nicht
// antwortet, ist eine Stoerung (SensorFail) und verhindert den Betrieb.
// Ein Sensor, der gar nicht vorgesehen ist, darf weder eine Warnung
// noch eine Stoerung ausloesen - sonst waere Stufe 1 nicht bedienbar.
//
// Die Vorgaben kommen aus der Build-Option (platformio.ini). Zur
// Laufzeit kann nur der Simulationsbetrieb sie heben: dort liefert das
// Modell alle Groessen, damit sich die ganze Oberflaeche ohne Hardware
// bedienen laesst.
// =====================================================================
#pragma once

#ifndef WK_WITH_HALL
#define WK_WITH_HALL 1
#endif
#ifndef WK_WITH_INA226
#define WK_WITH_INA226 1
#endif
#ifndef WK_WITH_ADXL345
#define WK_WITH_ADXL345 1
#endif
#ifndef WK_WITH_DS18B20
#define WK_WITH_DS18B20 1
#endif
#ifndef WK_STAGE
#define WK_STAGE 2
#endif

// Anzeige am Steuerkasten. Vorgabe AUS, und das aus einem bestimmten
// Grund: Im heutigen Aufbau ist keine Anzeige bestueckt. Waere die
// Anzeige ab sofort Pflicht fuer die Freigabe, liesse sich der fertige
// Windkanal nach dem naechsten Update nicht mehr fahren. Ein Update,
// das die Anlage stillegt, ist kein Sicherheitsgewinn.
//
// In einem Programm OHNE diese Option bleibt die Freigabe wie bisher:
// in der Oberflaeche erteilt, nach jedem Neustart gesperrt.
// Mit der Option gilt die Regel vollstaendig - ohne bestaetigende
// Anzeige kein Betrieb. Siehe docs/Display-Konzept.md, Abschnitt 1.4.
#ifndef WK_WITH_DISPLAY
#define WK_WITH_DISPLAY 0
#endif

namespace wk {

struct Features {
  bool speed = false;        ///< Hall-Sensor vorhanden
  bool power = false;        ///< INA226 vorhanden
  bool vibration = false;    ///< ADXL345 vorhanden
  bool temperature = false;  ///< DS18B20 vorhanden
  bool display = false;      ///< Anzeige am Steuerkasten vorhanden

  /// Drehzahlregelung setzt eine Drehzahlmessung voraus. Ohne sie
  /// bleibt nur die Gasvorgabe - und die Gasbegrenzung aus KV und
  /// Versorgungsspannung, weil sonst nichts die Drehzahl begrenzt.
  bool speedControl() const { return speed; }

  /// Der Resonanzlauf braucht beides: die Drehzahl, um Stufen
  /// anzufahren, und die Vibration, um sie zu bewerten.
  bool resonance() const { return speed && vibration; }

  /// Ob es ueberhaupt etwas zu messen gibt. Die Anzeige zaehlt hier
  /// bewusst NICHT mit: Sie ist keine Messgroesse, und eine Anlage mit
  /// Anzeige, aber ohne Sensoren, ist immer noch Stufe 1.
  bool any() const { return speed || power || vibration || temperature; }

  /// Vorgabe aus der Build-Option.
  static Features fromBuild() {
    Features f;
    f.speed = (WK_WITH_HALL != 0);
    f.power = (WK_WITH_INA226 != 0);
    f.vibration = (WK_WITH_ADXL345 != 0);
    f.temperature = (WK_WITH_DS18B20 != 0);
    f.display = (WK_WITH_DISPLAY != 0);
    return f;
  }

  /// Alles vorhanden - im Simulationsbetrieb, und in den Unit-Tests,
  /// die die volle Ausbaustufe pruefen.
  /// Alles vorhanden. Die Anzeige bleibt auch hier aus: Ob sie da ist,
  /// entscheidet die Bauoption und nicht der Simulationsbetrieb - sonst
  /// verlangte eine Simulation ohne Anzeige deren Bestaetigung.
  static Features all() { return Features{true, true, true, true, false}; }

  /// Stufe 1: nur Motor und Regler.
  static Features none() {
    return Features{false, false, false, false, false};
  }

  /// Nummer der Ausbaustufe aus der Build-Option, nur fuer die Anzeige.
  static int buildStage() { return WK_STAGE; }

  /// Name der PlatformIO-Umgebung, aus der dieses Programm stammt.
  ///
  /// Hinweistexte wie "pio run -e ... -t uploadfs" haben den Namen
  /// frueher fest einkompiliert. Nach der Umstellung von esp32s3 auf
  /// die Ausbaustufen standen dort Umgebungen, die es nicht mehr gibt -
  /// ein Hinweis, der in die Irre fuehrt, ist schlimmer als keiner.
  /// Darum wird der Name hier aus der Bauvorgabe abgeleitet.
  static const char* buildEnv() {
    return (WK_STAGE == 1) ? "esp32_stufe1" : "esp32_stufe2";
  }
  static const char* buildEnvOta() {
    return (WK_STAGE == 1) ? "esp32_stufe1-ota" : "esp32_stufe2-ota";
  }
};

}  // namespace wk

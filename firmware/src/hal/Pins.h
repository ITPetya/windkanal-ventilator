// SPDX-License-Identifier: MIT
// GPIO assignment, with static assertions against collisions.
// =====================================================================
// Zentrale Pinbelegung - ESP32 (WROOM-32, klassisch)
//
// Massgeblich ist docs/Elektroschema.md, Abschnitt 4.1 (Belegung der
// GX16-8). Diese Datei bildet sie ab und wird nicht eigenmaechtig
// geaendert.
//
// VERBAUT IST EIN 30-POLIGES DEVKIT (2 x 15), nicht der DevKitC V4
// (2 x 19). Gemessen am Aufbau 14.12.2026. Fuer die Firmware aendert
// das nichts - alle hier belegten Pins sind auf dem Board
// herausgefuehrt -, aber die Aufdrucke heissen anders, und danach
// loetet jemand:
//
//   GPIO16 -> Aufdruck "RX2"      GPIO17 -> Aufdruck "TX2"
//   GPIO39 -> Aufdruck "VN"       GPIO36 -> Aufdruck "VP"
//
// RX2/TX2 sind nur Aufdrucke (UART2 waere dort moeglich). UART2 wird
// nicht benutzt; die Konsole laeuft ueber UART0 am USB. Die beiden
// Pins sind hier gewoehnliche Ausgaenge fuer die Anzeige.
//
// Der 30-polige Aufbau hat ausserdem **keinen Pin "5V"**, sondern
// "VIN". Dorthin gehen die 5 V aus dem DC/DC (Elektroschema 9.6).
//
// Nicht herausgefuehrt sind auf diesem Board GPIO0 und GPIO6-11
// (Flash). Keiner davon wird hier benutzt. Die Reserve GPIO4, 13, 14
// ist vorhanden (Aufdrucke D4, D13, D14).
//
// Pin 1 der GX16-8 ist das Reglersignal, Pin 2 dessen Masse; die
// Pins 3 bis 8 sind in Stufe 1 frei und in Stufe 2 mit den Sensoren
// belegt. Die Pull-ups sitzen auf dem Lochraster im Steuerkasten,
// nicht im ESP32 - GPIO34 bis 39 haben gar keine internen.
// =====================================================================
#pragma once

#include <cstdint>

namespace pins {

// --- Motoransteuerung (GX16-8 Pin 1 und 2) ---------------------------
// GPIO25: kein Strapping-Pin, nicht am Flash beteiligt, beim Reset
// hochohmiger Eingang. Damit am Reglereingang waehrend des Bootens
// kein undefinierter Pegel und erst recht kein gueltiger Servopuls
// anliegt, gehoert ein Pull-down nach GND an diesen Pin (Elektroschema,
// Hinweis zu R1). Die Firmware zieht den Pin ausserdem als allererste
// Anweisung in setup() auf LOW.
constexpr int ESC_PWM = 25;        // 330 Ohm in Reihe -> GX16-8 Pin 1

// --- Drehzahl (Stufe 2, GX16-8 Pin 6) --------------------------------
// GPIO34 ist reiner Eingang ohne internen Pull-up; 10 kOhm extern.
constexpr int HALL = 34;
constexpr bool HALL_INTERNAL_PULLUP = false;

// --- I2C: ADXL345 ueber die GX16-8 (Pin 4/5) und INA226 im Kasten ----
// Der ADXL345 haengt in Stufe 2 am I2C-Bus, nicht an SPI: durch die
// 8-polige Buchse passt kein SPI (Elektroschema 4.1). Folge: kein
// INT1-Pin, also Abtastung durch Abfragen (Polling), und eine deutlich
// niedrigere Abtastrate - s. SensorConfig::adxl_odr_hz.
constexpr int I2C_SDA = 21;        // 4,7 kOhm Pull-up
constexpr int I2C_SCL = 22;        // 4,7 kOhm Pull-up
constexpr int INA_ALERT = 36;      // nur Eingang (Aufdruck VP); INA226 im Kasten
constexpr int ADXL_INT1 = -1;      // nicht verdrahtet: kein Pin in der GX16-8

// --- 1-Wire (Stufe 2, GX16-8 Pin 7) ----------------------------------
constexpr int ONEWIRE = 27;        // 4,7 kOhm Pull-up

// --- Anzeige im Kastendeckel (4,0", 480 x 320, SPI) -------------------
// Belegung und Begruendung: docs/Display-Konzept.md, Abschnitt 2.
// Geprueft gegen alles oben: keine Ueberschneidung.
//
// GPIO26 statt des naheliegenden GPIO5 fuer LCD_CS: GPIO5 ist ein
// Strapping-Pin. Ein CS ruht zwar HIGH und passt damit zufaellig -
// aber diese Leitung geht ueber einen Stecker in den Kastendeckel. Ein
// abgezogener Stecker, ein Pull-down auf der Anzeigeplatine oder ein
// Verdrahtungsfehler zieht sie LOW, und dann bootet der ESP32 anders
// oder gar nicht. Niemand sucht den Fehler dann beim Display-CS.
// GPIO26 ist frei, kein Strapping-Pin und kostet nichts.
constexpr int LCD_SCK = 18;        // VSPI
constexpr int LCD_MOSI = 23;       // VSPI
constexpr int LCD_MISO = 19;       // nur fuer Touch und Kennungsabfrage
constexpr int LCD_CS = 26;
constexpr int LCD_DC = 16;         // Aufdruck RX2 auf dem 30-pol. Board
constexpr int LCD_RST = 17;        // Aufdruck TX2 auf dem 30-pol. Board
constexpr int LCD_BL = 32;         // LEDC, s. unten

// Touch. GPIO39 ist reiner Eingang OHNE internen Pull-up - die
// 10 kOhm extern sind Pflicht, sonst flattert der Eingang. Sie sind
// seit dem 14.12.2026 geloetet, nach 3,3 V auf der Lochrasterplatine
// im Kasten (Elektroschema 9.4).
constexpr int TOUCH_CS = 33;
constexpr int TOUCH_IRQ = 39;      // Aufdruck VN auf dem 30-pol. Board
constexpr bool TOUCH_IRQ_INTERNAL_PULLUP = false;

// --- Schutzeinrichtungen montiert (Stufe 2, Vorgabe abgeschaltet) ----
//
// Reihenschaltung von Reedkontakten an Containmentblech und
// Schutzgittern, gegen Masse. Alle geschlossen = LOW = montiert.
//
// GPIO35 passt hier: Er kann nur Eingang sein, und genau das wird
// gebraucht. (Bis zum Wegfall der RGB-LED war er sogar der letzte
// freie Pin; seitdem sind GPIO4, 13 und 14 wieder Reserve. Der
// Eingang bleibt trotzdem auf GPIO35 - er ist so verdrahtet,
// dokumentiert und mit einem externen Pull-up in der Teileliste.)
//
// **Kein interner Pull-up.** GPIO34 bis 39 haben keinen - wie bei
// TOUCH_IRQ muss er nach aussen, 10 kOhm nach 3V3. Ohne ihn
// schwimmt der Eingang, und ein schwimmender Eingang liest je nach
// Tageslaune "montiert". Deshalb meldet die Firmware einen Eingang,
// von dem nichts kommt, wie "offen" und nicht wie "in Ordnung"
// (Guards.h).
//
// Der Eingang ist in der Vorgabe ABGESCHALTET. Stufe 1 hat die
// Kontakte nicht; ein Eingang, der nicht angeschlossen ist, darf nichts
// sperren, sonst faehrt der fertige Aufbau nach diesem Update nicht
// mehr.
constexpr int GUARDS = 35;
constexpr bool GUARDS_INTERNAL_PULLUP = false;

// --- Zustandsanzeige -------------------------------------------------
//
// ES GIBT KEINE SEPARATE RGB-LED.
//
// In frueheren Staenden standen hier LED_R = 4, LED_G = 13, LED_B = 14.
// Der Grund war ein Missverstaendnis: "RGB" in der Beschreibung des
// Anzeigemoduls meinte das **Farbdisplay**, nicht eine zusaetzliche
// Leuchtdiode. Eine solche LED war nie bestellt und nie verbaut.
//
// Die Zustandsfarbe traegt jetzt allein die Anzeige: die Statuszeile
// oben faerbt sich (DisplayPanel::drawStatus, Farben in
// DisplayLayout.h). Das ist ohnehin die bessere Anzeige - eine Farbe
// ohne Text sagt nur, dass etwas ist, nicht was.
//
// **GPIO4, GPIO13 und GPIO14 sind damit frei** und die einzige
// Reserve dieses Aufbaus. Wer sie belegt, traegt es hier ein; alle
// drei koennen Ein- und Ausgang und haben einen internen Pull-up
// (anders als GPIO34-39).
//
// Die Konstanten LED_R, LED_G, LED_B und LED_RGB sind **ersatzlos
// entfallen** - nicht auf -1 gesetzt. Wer sie noch benutzt, bekommt
// einen Uebersetzungsfehler und liest diesen Abschnitt. Ein stilles
// -1 haette er uebersehen.

// Summer: weiterhin nicht bestueckt (-1 = nicht vorhanden). Die
// Stueckliste des Steuerkastens kennt keinen, und der DevKitC V4 hat
// nur eine Betriebs-LED ohne GPIO.
constexpr int BUZZER = -1;

// --- LEDC-Zeitgeber --------------------------------------------------
// DIE WICHTIGSTE FESTLEGUNG DIESER DATEI.
//
// LEDC-Kanaele teilen sich Zeitgeber, und ein Zeitgeber hat genau eine
// Frequenz und eine Aufloesung. Der Reglerausgang braucht 50 Hz bei
// 16 Bit (20 ms Periode, 0,305 µs je Schritt). Benutzte die
// Hintergrundbeleuchtung denselben Zeitgeber, veraenderte sie die
// Pulsbreite am Regler - und damit die Drehzahl, waehrend jemand nur
// das Bild heller stellt.
//
// Deshalb bekommt jeder Verbraucher seinen eigenen Zeitgeber.
//
// WIE DER ZEITGEBER GEWAEHLT WIRD
// Gar nicht - er folgt aus der Kanalnummer. Die Arduino-Schnittstelle
// `ledcSetup(kanal, freq, bits)` kennt keinen Zeitgeberparameter;
// der ESP32 ordnet je zwei Kanaele einem Zeitgeber zu:
//
//   Kanal 0,1 -> Zeitgeber 0      Kanal 4,5 -> Zeitgeber 2
//   Kanal 2,3 -> Zeitgeber 1      Kanal 6,7 -> Zeitgeber 3
//
// Kanal 0 bis 7 sind die schnelle Gruppe, 8 bis 15 die langsame; beide
// haben eigene Zeitgeber, ein Kanal 8 stoert also Kanal 0 nicht.
//
// Daraus folgt die Belegung unten. Wer spaeter etwas ergaenzt, nimmt
// einen Kanal ab 8 - und auf keinen Fall 0 oder 1, denn die haengen
// am Zeitgeber des Reglersignals.
constexpr int LEDC_CH_ESC = 0;         // -> schneller Zeitgeber 0
constexpr int LEDC_CH_BACKLIGHT = 4;   // -> schneller Zeitgeber 2
// Die Kanaele 8 bis 10 trugen bis Dezember 2026 die RGB-LED. Sie ist
// entfallen (s. oben); die Kanaele sind frei.

/// Kanaele, die den Zeitgeber des Reglersignals benutzen und deshalb
/// von niemandem sonst angefasst werden duerfen.
constexpr bool ledcChannelTouchesEsc(int channel) {
  return channel == 0 || channel == 1;
}

constexpr unsigned LEDC_FREQ_BACKLIGHT_HZ = 5000;
constexpr unsigned LEDC_BITS_BACKLIGHT = 10;

// Hochfahren der Beleuchtung statt Einschalten als Sprung. Ein Sprung
// von 0 auf rund 150 mA im selben Moment, in dem das WLAN sich
// verbindet, ist genau der Lastwechsel, den man beim ersten Motorlauf
// schon einmal hatte (docs/Steuerung-Hardware.md, Abschnitt 9).
constexpr unsigned BACKLIGHT_FADE_MS = 200;

// Die Zusage aus dem Konzept, vom Uebersetzer geprueft. Wer eine der
// Kanalnummern oben aendert und dabei auf dem Zeitgeber des
// Reglersignals landet, bekommt hier einen Fehler - und nicht
// irgendwann einen Motor, der beim Helligkeitsstellen die Drehzahl
// wechselt.
static_assert(ledcChannelTouchesEsc(LEDC_CH_ESC),
              "Der Reglerkanal soll auf Zeitgeber 0 liegen");
static_assert(!ledcChannelTouchesEsc(LEDC_CH_BACKLIGHT),
              "Die Beleuchtung darf nicht am Zeitgeber des Reglers haengen");

// Und dass keine zwei Verbraucher auf demselben Pin liegen.
static_assert(ESC_PWM != LCD_CS && ESC_PWM != LCD_DC && ESC_PWM != LCD_RST &&
                  ESC_PWM != LCD_BL && ESC_PWM != LCD_SCK &&
                  ESC_PWM != LCD_MOSI && ESC_PWM != LCD_MISO &&
                  ESC_PWM != TOUCH_CS && ESC_PWM != TOUCH_IRQ,
              "Die Anzeige darf nicht auf dem Reglerpin liegen");
static_assert(LCD_CS != I2C_SDA && LCD_CS != I2C_SCL && LCD_DC != I2C_SDA &&
                  LCD_DC != I2C_SCL && LCD_RST != I2C_SDA &&
                  LCD_RST != I2C_SCL && LCD_BL != I2C_SDA &&
                  LCD_BL != I2C_SCL && LCD_SCK != I2C_SDA &&
                  LCD_SCK != I2C_SCL && LCD_MOSI != I2C_SDA &&
                  LCD_MOSI != I2C_SCL && LCD_MISO != I2C_SDA &&
                  LCD_MISO != I2C_SCL,
              "Die Anzeige darf nicht auf dem I2C-Bus liegen");
static_assert(LCD_MISO != HALL && TOUCH_CS != HALL && TOUCH_IRQ != HALL &&
                  LCD_CS != HALL && LCD_DC != HALL && LCD_RST != HALL &&
                  LCD_BL != HALL && LCD_SCK != HALL && LCD_MOSI != HALL,
              "Die Anzeige darf nicht auf dem Hall-Eingang liegen");
static_assert(LCD_CS != ONEWIRE && LCD_DC != ONEWIRE && LCD_RST != ONEWIRE &&
                  LCD_BL != ONEWIRE && LCD_SCK != ONEWIRE &&
                  LCD_MOSI != ONEWIRE && LCD_MISO != ONEWIRE &&
                  TOUCH_CS != ONEWIRE && TOUCH_IRQ != ONEWIRE,
              "Die Anzeige darf nicht auf der 1-Wire-Leitung liegen");
static_assert(LCD_CS != INA_ALERT && LCD_DC != INA_ALERT &&
                  LCD_RST != INA_ALERT && LCD_BL != INA_ALERT &&
                  LCD_SCK != INA_ALERT && LCD_MOSI != INA_ALERT &&
                  LCD_MISO != INA_ALERT && TOUCH_CS != INA_ALERT &&
                  TOUCH_IRQ != INA_ALERT,
              "Die Anzeige darf nicht auf dem INA226-Alarm liegen");

// GPIO34 bis 39 koennen nicht treiben. Was dort haengt, ist ein
// Eingang - und TOUCH_IRQ ist der einzige, der dort hingehoert.
static_assert(LCD_CS < 34 && LCD_DC < 34 && LCD_RST < 34 && LCD_BL < 34 &&
                  LCD_SCK < 34 && LCD_MOSI < 34 && TOUCH_CS < 34,
              "Ein Ausgang auf GPIO34-39 kann nicht treiben");

// Der Eingang der Schutzeinrichtungen darf mit nichts zusammenfallen.
// Er ist der letzte freie Pin - umso wichtiger, dass das hier geprueft
// wird und nicht beim Loeten auffaellt.
static_assert(GUARDS != ESC_PWM && GUARDS != I2C_SDA && GUARDS != I2C_SCL &&
                  GUARDS != HALL && GUARDS != ONEWIRE &&
                  GUARDS != INA_ALERT,
              "Schutzeinrichtungs-Eingang kollidiert mit Stufe 1");
static_assert(GUARDS != LCD_SCK && GUARDS != LCD_MOSI && GUARDS != LCD_MISO &&
                  GUARDS != LCD_CS && GUARDS != LCD_DC && GUARDS != LCD_RST &&
                  GUARDS != LCD_BL && GUARDS != TOUCH_CS &&
                  GUARDS != TOUCH_IRQ,
              "Schutzeinrichtungs-Eingang kollidiert mit der Anzeige");
static_assert(GUARDS >= 34,
              "Der Schutzeinrichtungs-Eingang soll ein reiner Eingang "
              "sein - er wird nie getrieben");
static_assert(!GUARDS_INTERNAL_PULLUP,
              "GPIO34-39 haben keinen internen Pull-up; der 10-kOhm-"
              "Widerstand gehoert nach aussen");

// Hinweis: Der Not-Aus ist ein Zwischenstecker in der Netzzuleitung.
// Bei Not-Aus ist die ganze Anlage stromlos, der ESP32 eingeschlossen.
// Es gibt deshalb weder einen Not-Aus-Eingang noch ein Relais. Den
// Wiederanlaufschutz uebernehmen der Zwischenstecker (mechanisch) und
// die Firmware (Zustand GESPERRT nach jedem Neustart).

}  // namespace pins

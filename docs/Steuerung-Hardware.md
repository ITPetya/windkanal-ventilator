# Steuerung: Schaltplan, Pinbelegung, Aufbau

Steuergeraet fuer den Axialventilator des Schul-Windkanals.
Rechner: **ESP32-S3** (DevKitC-1, N16R8 - 16 MB Flash, 8 MB PSRAM).
Gehoert zu `firmware/` (PlatformIO). Mechanik und Aerodynamik siehe
`docs/Auslegungsbericht.md`.

> **ANNAHME** (durchgaengig in diesem Dokument): Verwendet wird das
> Espressif-Entwicklungsboard *ESP32-S3-DevKitC-1 v1.1* mit dem Modul
> ESP32-S3-WROOM-1 **N16R8**. Bei anderen Modulen (insbesondere mit
> Octal-PSRAM, z. B. N8R8 in der *Octal*-Variante) sind GPIO33-37
> belegt; die hier gewaehlten Pins meiden diesen Bereich trotzdem
> vollstaendig, damit die Belegung auf allen S3-Modulen gilt.

---

## 1. Uebersicht der Leistungs- und Signalpfade

```
                            HARDWARE-NOT-AUS (netzseitig, 2-polig)
                            unabhaengig vom ESP32
                                     |
  230 V AC ---[ Netzschalter ]---[ NOT-AUS-Schlagtaster ]---+
                                                            |
                                                   +--------v---------+
                                                   | Netzteil 24 V DC |
                                                   |  >= 15 A (360 W) |
                                                   +---+----------+---+
                                                     +24V          GND
                                                       |            |
                               +-----------------------+            |
                               |                                    |
                        [ Vorladewiderstand/           +------------+-----------+
                          Soft-Start optional ]        |                        |
                               |                       |                        |
                      +--------v-----------+           |                        |
                      |  INA226  (High-Side)|          |                        |
                      |  Shunt 2 mOhm / 3 W |          |                        |
                      +--------+-----------+           |                        |
                               | Motor +                |                       |
                      +--------v-----------------------+v------+                |
                      |  D-Power BULLET 4108-320              |                |
                      |  (Motor + integrierter Regler)        |                |
                      |  Servo-Signal: Puls / GND / (+5V BEC) |                |
                      +----------+-------------+--------------+                |
                                 | Puls        | GND                           |
                                 |             |                               |
             +-------------------v-------------v-------------------------------v-----+
             |                         ESP32-S3-DevKitC-1                            |
             |  GPIO4 ESC-Puls   GPIO5 Hall   I2C 8/9   SPI 11-14   GPIO16 1-Wire   |
             +----+--------+---------+-----------+------------+---------------------+
                  |        |         |           |            |
            Hall-Sensor  DS18B20   INA226     ADXL345    Not-Aus-Rueckmeldung
            (A3144/      (Motor-   (I2C)      (SPI)      (Hilfskontakt, GPIO17)
             US5881)      unterseite)
```

**Wichtig:** Der Not-Aus trennt die **Netzseite** des 24-V-Netzteils und
wirkt damit vollkommen unabhaengig von der Firmware. Der ESP32 bekommt
lediglich eine *Rueckmeldung* ueber einen Hilfskontakt (GPIO17), damit er
den Zustand anzeigen und protokollieren kann - er ist nie Teil der
Abschaltkette.

Die Versorgung des ESP32 erfolgt **getrennt** (USB-C am Entwicklungs-
board oder ein eigener 24-V->5-V-Wandler, >= 1 A). Grund: Der Regler darf
beim Einschalten der 24 V schon ein gueltiges Leerlaufsignal sehen (siehe
Abschnitt 5, Arming), und ein Zusammenbrechen der 24 V darf den Rechner
nicht mitnehmen.

---

## 2. Pinbelegung ESP32-S3

| GPIO | Richtung | Funktion | Beschaltung |
|---|---|---|---|
| **4** | OUT | **ESC-Servosignal** 50 Hz, 1000-2000 µs (LEDC-Kanal 0) | 330 Ohm in Reihe, direkt an die Signalader des Motorkabels |
| **5** | IN | **Hall-Sensor** Drehzahl, 1 Impuls/Umdrehung | Open-Collector-Hall (A3144) mit 10 kOhm Pull-up auf 3,3 V; 100 nF nach GND am Pin |
| **8** | I/O | **I2C SDA** (INA226) | 4,7 kOhm Pull-up auf 3,3 V |
| **9** | OUT | **I2C SCL** (INA226) | 4,7 kOhm Pull-up auf 3,3 V |
| **7** | IN | INA226 **ALERT** (optional, Ueberstrom-Latch in Hardware) | Open-Drain, 10 kOhm Pull-up |
| **11** | OUT | **SPI MOSI** (ADXL345 SDI) | FSPI |
| **12** | OUT | **SPI SCLK** (ADXL345 SCL) | FSPI, 5 MHz |
| **13** | IN | **SPI MISO** (ADXL345 SDO) | FSPI |
| **10** | OUT | **ADXL345 CS** | 10 kOhm Pull-up auf 3,3 V (Ruhepegel high) |
| **15** | IN | **ADXL345 INT1** (FIFO-Watermark) | direkt |
| **16** | I/O | **DS18B20 Daten** (1-Wire) | 4,7 kOhm Pull-up auf 3,3 V |
| **17** | IN | **Not-Aus-Rueckmeldung** (Hilfskontakt) | Schliesser gegen GND, interner Pull-up; LOW = Not-Aus ausgeloest/Netz getrennt |
| **18** | OUT | Summer (optional, aktiv-high) | Transistor/Treiber |
| **48** | OUT | Status-LED (RGB WS2812 des DevKitC-1) | onboard |
| 0, 3, 45, 46 | - | **frei halten** | Strapping-Pins |
| 19, 20 | - | **frei halten** | USB D-/D+ (nativer USB-Anschluss) |
| 26-37 | - | **frei halten** | SPI-Flash/PSRAM des Moduls |
| 43, 44 | - | **frei halten** | UART0 (Serielle Konsole) |

Alle Pins sind in `firmware/src/hal/Pins.h` an einer Stelle definiert
und dort aenderbar.

### Warum diese Pins

* GPIO4 (ESC) und GPIO5 (Hall) liegen auf dem DevKitC-1 nebeneinander
  und sind weder Strapping- noch Flash-Pins. Nach dem Reset sind sie
  hochohmig; der 330-Ohm-Widerstand und der definierte LEDC-Start
  (Abschnitt 5) verhindern Fehlimpulse.
* Fuer das Hall-Signal wird **kein** ADC-Pin benoetigt (digitaler
  Schaltausgang), deshalb ist die Wahl frei.
* I2C auf 8/9 entspricht der Default-Belegung von `Wire` auf dem S3.
* SPI auf 11/12/13 entspricht dem FSPI-Default des S3; so laesst sich
  der Hardware-SPI-Controller ohne GPIO-Matrix-Umweg nutzen - wichtig
  fuer die 3200-Hz-Abtastung des ADXL345.

---

## 3. Teileliste Elektronik

| Pos | Teil | Wert / Typ | Bemerkung |
|---|---|---|---|
| E1 | Rechner | ESP32-S3-DevKitC-1 N16R8 | 16 MB Flash fuer 2 OTA-Slots + LittleFS |
| E2 | Netzteil | 24 V DC, >= 15 A, Schutzklasse I | Metallgehaeuse, PE angeschlossen |
| E3 | Not-Aus | Schlagtaster, rastend, 2-polig, 230 V | **netzseitig** vor dem Netzteil |
| E4 | Netzschalter | 230 V, beleuchtet | |
| E5 | Strommessung | INA226-Modul (I2C) | Adresse 0x40 (A0=A1=GND) |
| E6 | Shunt | 2 mOhm, >= 3 W, Kelvin-Anschluss | 81,92 mV / 2 mOhm = 40,96 A |
| E7 | Vibration | ADXL345-Breakout | SPI-Betrieb (4-Draht), +-16 g |
| E8 | Drehzahl | Hall-Schalter A3144 oder US5881 | + Magnet Ø2x2 im Rotoradapter |
| E9 | Temperatur | DS18B20 (wasserdichte Ausfuehrung) | am Motoradapter/Motorunterseite |
| E10 | Pegelanpassung | 330 Ohm (ESC), 2x 4,7 kOhm (I2C), 4,7 kOhm (1-Wire), 10 kOhm (Hall, CS, ALERT) | |
| E11 | Entstoerung | 470 µF/35 V Elko + 100 nF am Motoranschluss | nahe am Regler |
| E12 | 24 V -> 5 V | DC/DC-Wandler, >= 1 A, galvanisch nicht getrennt ausreichend | nur wenn der ESP32 nicht per USB versorgt wird |
| E13 | Sicherung | 20 A KFZ-Flachsicherung in der +24-V-Leitung | zwischen Netzteil und Shunt |

---

## 4. Verdrahtung im Detail

### 4.1 Motor / Regler (D-Power BULLET 4108-320)

```
Netzteil +24V ---[ 20 A Sicherung ]---+--- Shunt-Anschluss IN+ (INA226 V_bus / IN+)
                                       |
                            Shunt 2 mOhm (Kelvin)
                                       |
                                      IN- --- Motor ROT (+)
Netzteil GND --------------------------------- Motor SCHWARZ (-)  --- ESP32 GND

Motorkabel Servo-Stecker (3-polig):
  braun/schwarz  GND    -----> ESP32 GND            (gemeinsame Masse, Pflicht)
  rot            +5 V   -----> NICHT anschliessen   (BEC, siehe Warnung)
  orange/weiss   Puls   --[330 Ohm]--> GPIO4
```

> **Warnung:** Die rote Ader (+5 V BEC) des Signalkabels **nicht** mit
> dem 3,3-V-Netz oder dem 5-V-Pin des ESP32 verbinden. Entweder offen
> lassen (ESP32 per USB/DC-Wandler versorgt) oder einzeln isolieren.

> **Drehrichtung** wird am Motor mit dem Reverse-Schalter eingestellt,
> nicht in Software (`docs/Auslegungsbericht.md`, Abschnitt 13). Die
> Firmware hat keine Richtungsumschaltung.

### 4.2 Hall-Sensor (Drehzahl)

```
3,3 V --+---[10 kOhm]---+
        |               |
      Hall VCC        Hall OUT ---> GPIO5
        |               |
      Hall GND      [100 nF]
        |               |
       GND ------------+
```
Der A3144 ist fuer 4,5-24 V spezifiziert; der **US5881** oder
**A1104/TLE4905** laeuft ab 3,0 V und ist deshalb vorzuziehen.
**ANNAHME:** US5881 bei 3,3 V. Soll ein A3144 verwendet werden, wird er
mit 5 V versorgt und der Ausgang mit dem Pull-up auf **3,3 V** (nicht
5 V) hochgezogen - der Open-Collector-Ausgang vertraegt das.

Luftspalt Magnet - Sensor: 1,5-3 mm (`SENSOR.sensor_r` in
`params/parameters.py`). Bei 6600 1/min betraegt die Impulsrate 110 Hz;
die Pulsbreite haengt von der Magnetbreite ab und liegt typisch bei
0,3-1 ms - unkritisch fuer die Interrupt-Erfassung.

### 4.3 INA226

```
INA226-Modul      ESP32-S3
  VCC    <------  3,3 V
  GND    <------  GND
  SDA    <------  GPIO8    (4,7 kOhm Pull-up auf 3,3 V)
  SCL    <------  GPIO9    (4,7 kOhm Pull-up auf 3,3 V)
  ALERT  ------>  GPIO7    (optional)
  IN+    <------  Shunt, netzteilseitig
  IN-    <------  Shunt, motorseitig
  VBUS   <------  +24 V    (zulaessig bis 36 V)
```
Konfiguration (Firmware): Mittelung 16x, Wandlungszeit 1,1 ms
(Shunt und Bus), kontinuierlicher Modus - neuer Messwert ca. alle 35 ms.
Kalibrierung: Current_LSB = 1,25 mA, CAL-Register = 2048,
Power_LSB = 31,25 mW (Herleitung im Auslegungsbericht, Abschnitt 13).

> **ANNAHME:** Viele guenstige INA226-Breakouts haben einen 100-mOhm-
> Shunt aufgeloetet (nur 0,8 A Messbereich!). Dieser muss entfernt und
> durch den externen 2-mOhm-Shunt ersetzt werden, oder es wird ein
> Modul ohne Shunt verwendet. Beim ersten Einschalten den Messwert
> gegen ein Strommesszange/Multimeter pruefen.

### 4.4 ADXL345 (Vibration, SPI)

```
ADXL345           ESP32-S3
  VCC    <------  3,3 V
  GND    <------  GND
  CS     <------  GPIO10   (10 kOhm Pull-up auf 3,3 V)
  SDO    ------>  GPIO13   (MISO)
  SDA/SDI <-----  GPIO11   (MOSI)
  SCL    <------  GPIO12   (SCLK, 5 MHz)
  INT1   ------>  GPIO15   (FIFO-Watermark)
```

**Abtastrate: 3200 Hz** (ODR), nicht 1600 Hz. Begruendung:
Die Schaufelpassierfrequenz ist die **9. Ordnung** (Z_Rotor = 9) und
betraegt bei 6000 1/min 900 Hz, bei 6600 1/min 990 Hz. Bei 1600 Hz
Abtastung liegt die Nyquist-Grenze bei 800 Hz - die 9. Ordnung wuerde
oberhalb von 5333 1/min in das Nutzband zurueckfalten (Aliasing) und die
Resonanzmessung verfaelschen. Mit 3200 Hz (Nyquist 1600 Hz) ist die
9. Ordnung im gesamten Betriebsbereich einschliesslich Pruefmodus
eindeutig messbar. Der ADXL345 begrenzt dabei intern auf 1600 Hz
Bandbreite. Die Firmware erlaubt 1600 Hz als Notbetrieb, warnt dann aber
im Ereignisprotokoll.

Datenweg: FIFO im Stream-Modus, Watermark 25 Werte -> INT1 alle 7,8 ms
-> 25 x 6 Byte per SPI auslesen -> Ringpuffer -> Analyse (RMS,
Ordnungsanalyse, FFT).

**Montage:** Der Sensor muss **steif** am Gehaeuse sitzen, moeglichst
nahe am Lager und mit der x-Achse radial, der z-Achse axial. Doppel-
klebeband daempft und verfaelscht oberhalb von ca. 500 Hz - daher
verschrauben (M3) oder mit Sekundenkleber/Heisskleber flaechig fixieren.
Die Messwerte sind nur **relativ** vergleichbar; es geht um das
Auffinden von Resonanzen, nicht um absolute Schwinggeschwindigkeiten
nach DIN ISO 10816.

### 4.5 DS18B20 (Motortemperatur)

```
3,3 V ---+---[4,7 kOhm]---+
         |                |
      DS18B20 VDD     DS18B20 DQ ---> GPIO16
         |                |
      DS18B20 GND -------+--- GND
```
Normalbetrieb (nicht parasitaer). Fuehler mit Waermeleitpaste in die
Tasche am Motoradapter (FDM-PETG) bzw. mit Kaptonband an der
Motorunterseite. Aufloesung 12 bit, Wandlungszeit 750 ms -> Abfrage
im Sekundentakt, asynchron (kein Blockieren des Regeltakts).

### 4.6 Not-Aus-Rueckmeldung

```
Hilfskontakt des Not-Aus (Schliesser, potentialfrei!)
GPIO17 ---+--- Kontakt --- GND          (interner Pull-up aktiv)
```
Geschlossen (= GPIO17 LOW... siehe unten) bedeutet "Not-Aus nicht
gedrueckt". Die Firmware liest invertiert:
**LOW = betriebsbereit, HIGH (offen) = Not-Aus ausgeloest.**
Damit fuehrt auch ein abgerissenes Kabel zur Anzeige "ausgeloest"
(Ruhestromprinzip). Ist kein Hilfskontakt vorhanden, wird
`ESTOP_SENSE_ENABLED` in `firmware/src/hal/Pins.h` auf `false` gesetzt;
dann entfaellt nur die Anzeige, nicht die Schutzfunktion.

---

## 5. Arming des Reglers (Einschaltreihenfolge)

Der integrierte Regler des BULLET 4108-320 verhaelt sich wie ein
Modellbau-ESC: Er startet nur, wenn beim Anlegen der Betriebsspannung
ueber mehrere Sekunden ein **gueltiges Leerlaufsignal** (1000 µs)
anliegt. Liegt ein hoeheres Signal an, verweigert er den Start (und
piept) - das ist die eingebaute Anlaufsperre und wird von der Firmware
nicht umgangen.

Ablauf, den die Firmware erzwingt (`firmware/src/hal/EscOutput.*`):

1. **Reset/Boot:** GPIO4 wird als Ausgang mit LOW initialisiert, noch
   bevor der LEDC-Timer laeuft. Es entstehen keine Zufallsimpulse.
2. **Sofort nach dem Boot** startet der LEDC-Kanal mit genau
   `pwm_idle_us` = 1000 µs und wird kontinuierlich gehalten.
3. **24 V einschalten.** Der Regler sieht Leerlauf und armiert.
4. Der Zustand bleibt `GESPERRT` (`LOCKED`), bis in der Oberflaeche
   ausdruecklich freigegeben wird. Nach jedem Neustart des ESP32 ist der
   Motor wieder gesperrt - das ist nicht abschaltbar.
5. Nach der Freigabe haelt die Firmware weitere `arming_hold_ms`
   = 3000 ms Leerlauf, bevor ein Start moeglich ist
   (Zustand `ARMING` -> `BEREIT`).
6. Erst `START` verlaesst den Leerlauf, und zwar immer ueber die Rampe.

**Einschaltreihenfolge am Pruefstand:**
`ESP32 (USB/5 V) ein` -> warten bis die Status-LED gruen blinkt ->
`Netzschalter 230 V ein` -> Not-Aus entriegelt -> Weboberflaeche
-> `Freigabe` -> `Start`.

Ausschalten in umgekehrter Reihenfolge: `Stopp` -> Drehzahl 0 ->
`230 V aus` -> ESP32 aus.

---

## 6. Masseführung und Stoerfestigkeit

* **Ein** Massepunkt am Netzteil (Sternpunkt). Die ESP32-Masse wird
  mit einer eigenen Leitung dorthin gefuehrt, nicht ueber die
  Motor-Minusleitung angehaengt - der Motorstrom (bis 11 A, mit
  Schaltrippel) wuerde sonst ueber die Signalmasse fliessen.
* Motorleitungen (AWG 12) verdrillt und raeumlich getrennt von den
  Sensorleitungen fuehren; Sensorleitungen moeglichst geschirmt,
  Schirm nur am ESP32-Ende auflegen.
* 470 µF/35 V Elko direkt am Reglereingang, dazu 100 nF.
* Der Hall-Eingang hat ein RC-Glied (10 kOhm/100 nF -> ca. 1 ms);
  die Firmware entprellt zusaetzlich in Software
  (`min_pulse_interval_us`).

---

## 7. KiCad

Die Schaltung ist so klein, dass sie als Textschaltplan (oben) und
Pinbelegungstabelle vollstaendig beschrieben ist; ein geaetztes
Platinenlayout ist nicht geplant (Aufbau auf Lochraster/Steckboard im
Schaltkasten). Eine KiCad-Datei wurde deshalb bewusst **nicht**
erzeugt - sie waere ein zweiter, zu pflegender Stand derselben
Information. Wird sie spaeter gebraucht (z. B. fuer eine Platine),
ist diese Datei die Quelle fuer Netzliste und Bauteilwerte.

---

## 8. Sicherheitshinweise zum Aufbau

1. Die 230-V-Seite (Netzschalter, Not-Aus, Netzteil-Eingang) gehoert in
   ein geschlossenes Gehaeuse und wird von einer fachkundigen Person
   verdrahtet. Schutzleiter an das Netzteilgehaeuse.
2. Der Not-Aus muss **ohne** Firmware und **ohne** ESP32 wirken. Das
   wird vor dem ersten Lauf gepruefte: bei laufendem Motor Not-Aus
   druecken, der Motor muss austrudeln.
3. Laufrad nie ohne Schutzgitter und Containment-Ring betreiben
   (`docs/Auslegungsbericht.md`, Abschnitt 9/10).
4. Der Ueberdrehzahl-Pruefmodus (6600 1/min) wird nur mit montiertem
   Containment und aus sicherer Entfernung gefahren.

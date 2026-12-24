# Steuerung: Schaltplan, Pinbelegung, Aufbau

> **Stand Rev. 5, Ausbaustufe 1.** Steuerrechner ist das klassische
> ESP32-DevKitC V4 (WROOM-32, 4 MB). Die Verdrahtung im Steuerkasten
> und die Belegung der GX16-8 stehen in
> [Elektroschema.md](Elektroschema.md); diese Datei beschreibt die
> Pinbelegung des ESP32 und die Sensorbeschaltung. Bei Widerspruch
> gilt das Elektroschema.

Steuergeraet fuer den Axialventilator des Windkanals.
Rechner: **klassisches ESP32-DevKitC V4** (WROOM-32, 4 MB Flash).
Gehoert zu `firmware/` (PlatformIO). Mechanik und Aerodynamik siehe
`docs/Auslegungsbericht.md`.

> **ANNAHME** (durchgaengig in diesem Dokument): Verwendet wird das
> Espressif-Entwicklungsboard *ESP32-DevKitC V4* mit dem Modul
> ESP32-WROOM-32 (4 MB Flash, ohne PSRAM), PlatformIO-Board
> `esp32dev`. Die gewaehlten Pins meiden GPIO16/17, damit die Belegung
> auch auf WROVER-Modulen mit PSRAM gilt.

**Ausbaustufen.** Stufe 1 hat nur Motor und Regler; Stufe 2 bringt
Hall, INA226, ADXL345 und DS18B20. Die Firmware uebersetzt per
Build-Option fuer beide (`firmware/platformio.ini`); was nicht
bestueckt ist, loest keine Meldung aus. Die Abschnitte 2 bis 4
beschreiben die volle Belegung einschliesslich Stufe 2.

---

## 1. Uebersicht der Leistungs- und Signalpfade

> **Rev. 4 Nachtrag (Elektroniksockel, Stufe 1):** Die ganze Elektronik
> sitzt im Sockel unter dem Ventilator. Ins Geraet geht nur ein
> Kaltgeraetekabel; der Not-Aus ist ein fertiger **Not-Aus-Zwischenstecker**
> in der Schuko-Zuleitung und trennt das ganze Geraet vom Netz. Netzteil
> Mean Well **LRS-350-24** (im Sockel verdrahtet, 230 V nur unter der
> Beruehrungsschutzhaube), Steuerung **klassisches ESP32-DevKit**.
> Leistungsrelais und Not-Aus-Rueckmeldung (Rev. 4) entfallen. Vollstaendiger
> Schaltplan mit Querschnitten, Sicherungen und den noetigen
> Firmware-Aenderungen: **`docs/Elektroschema.md`**.

```
 Steckdose -> [Not-Aus-Zwischenstecker] -> Kaltgeraetekabel -> [C14 + Schalter + T5A]
                                                                    | L, N, PE (unter Haube 28)
                                                      [LRS-350-24  24 V / 14,6 A]
                                         +V/-V (Klemme 9/4) |          | +V/-V (Klemme 8/5)
                                                  AWG 12    |       [F2 2 A]
                                                            |          |
                                   [XT60] Motor + Regler BULLET   [DC/DC 24->5 V]
                                            ^                          |
                                            | Puls/GND                 v
                                   [GX12] <---- 330 Ohm <---- GPIO25  ESP32-DevKit (USB vorn)
```

Der Motor und der ESP32 haengen am selben Netzteil; der Not-Aus
schaltet beide ab. Nach dem Wiedereinschalten startet die Firmware
gesperrt (Abschnitt 5), der Regler armiert erst mit dem Leerlaufsignal.
Die Versorgung des ESP32 laeuft ueber einen eigenen Wandler mit eigener
2-A-Sicherung; ein Kurzschluss im Motorpfad bringt das Netzteil in den
Hiccup-Betrieb, der ESP32 startet danach neu und bleibt gesperrt.

Stufe 2 (INA226 mit Shunt, Hall, ADXL345, DS18B20) ist im Sockel und
in der GX16-8 vorbereitet, aber nicht bestueckt. Die Firmware dafuer
ist vorhanden und wird mit `pio run -e esp32_stufe2` uebersetzt.

---

## 2. Pinbelegung ESP32 (verbaut: 30-poliges DevKit, 4 MB)

Massgeblich ist [Elektroschema.md](Elektroschema.md), Abschnitt 4.1
(GX16-8) und 9 (Anzeige). Diese Tabelle bildet beides ab. **GX16-8-Belegung so verdrahtet am 24.12.2026** (Nutzer).

**Verbaut ist ein 30-poliges DevKit** (2 x 15), kein DevKitC V4
(2 x 19) - gemessen am Aufbau 14.12.2026. Fuer die Firmware aendert
das nichts, alle belegten Pins sind herausgefuehrt. Die Aufdrucke
heissen aber anders, und danach loetet jemand: s. die kleine Tabelle
hinter der Pinbelegung.

| GPIO | Richtung | Funktion | GX16-8 | Beschaltung |
|---|---|---|---|---|
| **25** | OUT | **ESC-Servosignal** 50 Hz, 1000-2000 µs (LEDC-Kanal 0) | Pin 3 | 330 Ohm in Reihe; **10 kOhm Pull-down nach GND** (s. unten) |
| GND | - | Masse Regler und Sensoren (gemeinsam) | Pin 2 | - |
| 3V3 | - | Sensorversorgung (Stufe 2) | Pin 1 | max. 50 mA aus dem DevKit |
| **21** | I/O | **I2C SDA** (ADXL345 ueber GX16-8, INA226 im Kasten) | Pin 7 | 4,7 kOhm Pull-up auf 3,3 V |
| **22** | OUT | **I2C SCL** | Pin 6 | 4,7 kOhm Pull-up auf 3,3 V |
| **34** | IN | **Hall-Sensor** Drehzahl, 2 Impulse/Umdrehung (2 Magnete, Stufe 2) | Pin 5 | **nur Eingang, kein interner Pull-up**: 10 kOhm extern auf 3,3 V; 100 nF nach GND am Pin |
| **27** | I/O | **DS18B20 Daten** (1-Wire, Stufe 2) | Pin 4 | 4,7 kOhm Pull-up auf 3,3 V |
| - | - | frei (24.12.2026: Kabel 7-adrig, alle Massen auf Pin 2) | Pin 8 | Schirm nur kastenseitig auflegen |
| **36** | IN | INA226 **ALERT** (optional) | - | nur Eingang; Open-Drain, 10 kOhm Pull-up |
| **18** | OUT | **LCD SCK** (SPI, 27 MHz) | X4 | Begleitmasse im Flachbandkabel |
| **23** | OUT | **LCD MOSI** | X4 | Begleitmasse im Flachbandkabel |
| **19** | IN | **LCD MISO** (Touch, Kennungsabfrage) | X4 | - |
| **26** | OUT | **LCD CS** | X4 | **nicht GPIO5**, s. unten |
| **16** | OUT | **LCD DC** | X4 | s. Hinweis WROOM/WROVER unten |
| **17** | OUT | **LCD RST** | X4 | s. Hinweis WROOM/WROVER unten |
| **32** | OUT | **LCD Beleuchtung** (PWM 5 kHz, LEDC-Kanal 4) | X4 | eigener Zeitgeber, s. unten |
| **33** | OUT | **Touch CS** | X4 | - |
| **39** | IN | **Touch IRQ** | X4 | **nur Eingang, kein interner Pull-up**: 10 kOhm extern nach 3,3 V, **geloetet 14.12.2026** |
| 3V3 | - | **Versorgung der Anzeige** (Ader 1) | X4 | aus dem Regler des DevKit; traegt Logik **und** Beleuchtung, s. Elektroschema 9.7 |
| 4 | - | **frei** (Reserve) | - | war RGB-LED rot - es gibt keine, s. unten |
| 13 | - | **frei** (Reserve) | - | war RGB-LED gruen |
| 14 | - | **frei** (Reserve) | - | war RGB-LED blau |
| 6-11 | - | **frei halten** | - | SPI-Flash des Moduls |
| 1, 3 | - | **frei halten** | - | UART0 (serielle Konsole, USB-Bruecke) |
| 0, 2, 5, 12, 15 | - | **frei halten** | - | Strapping-Pins (Bootmodus); 0 ist auf dem 30-pol. Board gar nicht herausgefuehrt |
| **35** | IN | **Schutzeinrichtungen montiert** (optional, Vorgabe aus) | X5 | nur Eingang, **kein interner Pull-up**: 10 kOhm extern |

### Aufdrucke auf dem 30-poligen Board

Vier der belegten Pins heissen auf dem Board nicht so, wie sie in der
Tabelle oben stehen. Wer nach "GPIO16" sucht, findet nichts:

| GPIO | Aufdruck | Funktion hier |
|---|---|---|
| 16 | `RX2` | LCD DC |
| 17 | `TX2` | LCD RST |
| 39 | `VN` | Touch IRQ |
| 36 | `VP` | INA226 ALERT |

`RX2`/`TX2` sind **nur Aufdrucke**. Dort laege UART2, wenn man ihn
benutzte; die Konsole laeuft ueber UART0 am USB, und UART2 wird
nirgends eingeschaltet. Die beiden Pins sind hier gewoehnliche
Ausgaenge.

`VP`/`VN` sind die alten Namen der beiden ADC-Eingaenge (GPIO36/39).
Beide koennen **nur Eingang** und haben keinen internen Pull-up.

Ausserdem: **Das 30-polige Board hat keinen Pin "5V", sondern
"VIN"**. Dorthin gehen die 5 V aus dem DC/DC-Wandler. Und es fuehrt
GPIO0 sowie GPIO6-11 nicht heraus - keiner davon wird gebraucht, die
Reserve GPIO4/13/14 ist vorhanden (Aufdrucke `D4`, `D13`, `D14`).

### Es gibt keine RGB-LED

Bis Dezember 2026 standen hier drei Pins fuer eine RGB-Leuchtdiode im
Kastendeckel. Der Grund war ein Missverstaendnis: **"RGB" in der
Beschreibung des Anzeigemoduls meinte das Farbdisplay**, nicht eine
zusaetzliche LED. Eine solche LED war nie bestellt und nie verbaut.

Die Zustandsfarbe traegt deshalb allein die Anzeige - die Statuszeile
oben faerbt sich. Das ist ohnehin die bessere Anzeige: Eine Farbe ohne
Text sagt nur, dass etwas ist, nicht was.

**GPIO4, GPIO13 und GPIO14 sind damit frei.** Sie sind die einzige
Reserve dieses Aufbaus und koennen Ein- und Ausgang; anders als
GPIO34-39 haben sie einen internen Pull-up. Wer sie belegt, traegt es
in `firmware/src/hal/Pins.h` ein - dort stehen auch die Zusicherungen
gegen Kollisionen.

Ohne diese drei waeren **alle brauchbaren Pins belegt**: Frei blieben
nur die Strapping-Pins (0, 2, 5, 12, 15), und die sind es aus gutem
Grund - ein Pegel daran beim Einschalten entscheidet, ob der ESP32
ueberhaupt startet. Wer mehr braucht als die drei, braucht einen
I2C-Portbaustein (der Bus liegt ohnehin an) oder ein groesseres Modul.

### Schutzeinrichtungen (GPIO35, Stufe 2)

Reihenschaltung von Reedkontakten an Containmentblech und
Schutzgittern, gegen Masse. Alle geschlossen = LOW = montiert.

**Vorgabe: abgeschaltet** (`guards.enabled = false`). Stufe 1 hat die
Kontakte nicht, und ein Eingang, der nicht angeschlossen ist, darf
nichts sperren - sonst faehrt ein fertiger Aufbau nach einem Update
nicht mehr.

Vier Dinge, die man dabei wissen muss:

1. **Der Pull-up gehoert nach aussen.** GPIO34 bis 39 haben keinen
   internen. Ohne ihn schwimmt der Eingang und liest je nach
   Tageslaune "montiert".
2. **Kein Nachweis heisst offen.** Ist der Eingang eingeschaltet und
   kommt kein Messwert, gilt das als "nicht montiert" - nicht als "in
   Ordnung".
3. **Offen faehrt mit der normalen Rampe herunter**, nicht mit einer
   Notbremsung. Reedkontakte koennen kleben, und eine Leitung quer
   durch einen Kasten mit einem ESC hat Stoerungen drauf; eine
   Notbremsung waere haeufiger als der Fall, fuer den sie gedacht ist.
   Den Rotor haelt das Blech, nicht die Rampe.
4. **Das ist kein Not-Aus.** Reedkontakte an einem GPIO sind eine
   Verriegelung, kein Sicherheitsschalter nach Norm. Der Not-Aus ist
   und bleibt der netzseitige Zwischenstecker.

Entprellt wird unsymmetrisch: "offen" gilt nach 150 ms, "geschlossen"
erst nach 1000 ms. In die sichere Richtung schnell, in die unsichere
langsam - sonst flattert ein wackelnder Kontakt zwischen gesperrt und
frei.

Summer weiterhin nicht bestueckt (`BUZZER = -1`). Entfallen sind der
Not-Aus-Eingang und das Leistungsrelais des Rev.-4-Stands
(Abschnitt 4.6) sowie die SPI-Pins fuer den ADXL345 - der haengt in
Stufe 2 am I2C-Bus.

> ### ⚠ GPIO16 und 17: dieses Projekt braucht ein WROOM, kein WROVER
>
> Bis zum Einbau der Anzeige standen GPIO16 und 17 in dieser Tabelle
> als "frei halten - PSRAM bei WROVER-Modulen". Die Anzeige belegt sie
> jetzt mit DC und RST.
>
> Das ist bewusst und auf dem verbauten **WROOM-32** unbedenklich: Das
> Modul hat kein PSRAM, die beiden Pins sind dort gewoehnliche GPIO.
> Nach der Anzeige blieb nur noch GPIO35 (nur Eingang) uebrig, und der
> ist inzwischen der Eingang der Schutzeinrichtungen. Es gab also keine
> schmerzfreie Ausweichmoeglichkeit, und es gibt jetzt gar keine mehr.
>
> **Folge:** Ein ESP32-**WROVER**-Modul darf hier nicht eingesetzt
> werden. Dort haengen 16 und 17 am PSRAM; die Anzeige wuerde nicht
> gehen und das Modul moeglicherweise gar nicht starten. Beim Ersatz
> des DevKits also auf WROOM achten (das DevKitC **V4** ist ein
> WROOM-Board).

Alle Pins sind in `firmware/src/hal/Pins.h` an einer Stelle definiert.

### Warum diese Pins

* **GPIO25 fuer das ESC-Signal.** Kein Strapping-Pin, nicht am Flash
  beteiligt, und beim Reset hochohmiger Eingang - er kann also beim
  Einschalten keinen Pegel treiben. Genau das ist aber auch das
  Problem: Eine hochohmige Leitung ist keine definierte Leitung.
  Deshalb gehoert ein **10-kOhm-Pull-down nach GND** an den Pin
  (Elektroschema, R1). Dauer-LOW ist kein gueltiger Servopuls, der
  Regler bleibt unarmiert. Die Firmware legt den Pin zusaetzlich als
  allererste Anweisung in `setup()` auf LOW, noch vor der seriellen
  Schnittstelle, und setzt das gueltige Leerlaufsignal erst danach
  (Abschnitt 5).
* **GPIO34 fuer den Hall-Sensor.** GPIO34 bis 39 des klassischen ESP32
  sind reine Eingaenge **ohne interne Pull-ups und Pull-downs**. Das
  ist hier kein Nachteil - der Open-Collector-Hall braucht ohnehin
  einen externen Pull-up -, aber es ist eine Falle: `pinMode(pin,
  INPUT_PULLUP)` wird auf diesen Pins **still ignoriert**. Ohne den
  10-kOhm-Widerstand auf dem Lochraster gibt es kein Signal, und zwar
  ohne Fehlermeldung. `pins::HALL_INTERNAL_PULLUP = false` haelt das
  im Code fest.
* **I2C auf 21/22** ist die Standardbelegung von `Wire` beim
  klassischen ESP32.
* **Kein SPI.** Durch die 8-polige GX12 passen die vier
  SPI-Signalleitungen nicht; der ADXL345 laeuft deshalb am I2C-Bus.
  Was das fuer die Messung bedeutet, steht in Abschnitt 4.4.
* **GPIO36 fuer ALERT**, weil der INA226 im Kasten sitzt und keinen Pin
  der GX16-8 braucht; ein reiner Eingangspin genuegt.

---

## 3. Teileliste Elektronik

| Pos | Teil | Wert / Typ | Bemerkung |
|---|---|---|---|
| E1 | Rechner | ESP32-DevKitC V4 (WROOM-32, 4 MB Flash) | PlatformIO-Board `esp32dev`; USB ueber CP2102/CH340 |
| E2 | Netzteil | Mean Well LRS-350-24, 24 V / 14,6 A, im Sockel | C14-Einbaustecker mit Schalter und Sicherung T5A |
| E3 | Not-Aus | Not-Aus-Zwischenstecker Schuko, rastend, mit Wiederanlaufschutz | trennt das ganze Geraet vom Netz |
| E4 | (entfaellt) | Leistungsrelais (Rev. 4) | mit dem Zwischenstecker nicht mehr noetig |
| E5 | Strommessung | INA226-Modul (I2C) | Adresse 0x40 (A0=A1=GND) |
| E6 | Shunt | 2 mOhm, >= 3 W, Kelvin-Anschluss | 81,92 mV / 2 mOhm = 40,96 A |
| E7 | Vibration | ADXL345-Breakout | **I2C-Betrieb** (SDO auf GND = 0x53, CS auf 3,3 V), +-16 g |
| E8 | Drehzahl | Hall-Schalter A3144 oder US5881 | + Magnet Ø2x2 im Rotoradapter |
| E9 | Temperatur | DS18B20 (wasserdichte Ausfuehrung) | am Motoradapter/Motorunterseite |
| E10 | Pegelanpassung | 330 Ohm (ESC), **10 kOhm Pull-down (ESC-Pin nach GND)**, 2x 4,7 kOhm (I2C), 4,7 kOhm (1-Wire), 10 kOhm (Hall, ALERT) | der ESC-Pull-down haelt die Leitung waehrend des Bootens definiert |
| E11 | Entstoerung | 470 µF/35 V Elko + 100 nF am Motoranschluss | nahe am Regler |
| E12 | 24 V -> 5 V | DC/DC-Wandler, **>= 2 A**, galvanisch nicht getrennt ausreichend | **noch nicht beschafft - verbaut ist der 1-A-Typ.** Solange das so ist, faehrt die Beleuchtung gedimmt (Vorgabe 60 %, Grenze 70 %): 178 mA Mittel, bis 488 mA Spitze. Rechnung und Messauftrag: Elektroschema 9.7/9.8 |
| E13 | Sicherungen | T 5 A H 5 x 20 im Einbaustecker; 3 A Mini-Flachsicherung DC/DC | Hauptleitung AWG 12 durch die Strombegrenzung des Netzteils geschuetzt |
| E14 | Motorstecker | XT60 (Einbaubuchse in der Anschlussplatte des Sockels) | Ventilator ohne Werkzeug trennbar; Signal getrennt ueber GX12 |
| E15 | Anzeige | **"4.0 TFT SPI 480X320 V1.1"**, rote Platine, 14-polige Stiftleiste; Flaeche 94,0 x 60,5 mm, 4 x Ø3 auf 102,0 x 55,0 mm | Controller **ST7796S** (ANNAHME, ILI9486 ebenso unterstuetzt), Touch **XPT2046**; **Versorgung 3,3 V, `J1` geschlossen - 5 V zerstoeren das Modul.** Foto `docs/img/display_rueckseite.jpg`, Anschluss Elektroschema 9 |
| E16 | Anzeigekabel | Flachband **14-adrig (2 x 7)**, 1,27 mm, ca. 150 mm, 2 x Pfostenbuchse 2x7 | Wannenstecker **mit Nase**: verpolt gesteckt liegt die Versorgung auf MISO, einem Eingang. Aderbelegung: Elektroschema 9.5 |
| E16b | Adapterplatine Deckel | Lochraster, Wannenstecker 2x7 + Buchsenleiste 14-polig, drei Draht-Bruecken | `T_CLK`->`SCK`, `T_DIN`->`MOSI`, `T_DO`->`MISO`; Elektroschema 9.3 |
| E17 | Stuetzung Anzeige | 220 µF / 10 V | **im Deckel**, auf der Adapterplatine dicht an der Stiftleiste - die Beleuchtung schaltet rund 100 mA mit 5 kHz, und zwar auf derselben 3,3-V-Schiene, von der der ESP32 lebt (Elektroschema 9.7 b) |
| E18 | ~~Zustands-LED~~ | **entfaellt** | "RGB" in der Modulbeschreibung meinte das Farbdisplay, nicht eine LED. Die Zustandsfarbe traegt die Statuszeile der Anzeige; GPIO4/13/14 sind Reserve |
| E19 | Pull-up Touch-IRQ | 10 kOhm nach **3,3 V** | **geloetet 14.12.2026**, auf der Lochrasterplatine im Kasten. Dort bleibt er, auch wenn der Deckel jetzt 3,3 V fuehrt: So ist der Eingang auch bei abgezogenem Deckelkabel definiert (Elektroschema 9.4) |
| E20 | DevKit | **30-polig (2 x 15)**, kein DevKitC V4 | Aufdrucke `RX2` = GPIO16, `TX2` = GPIO17, `VN` = GPIO39, `VP` = GPIO36; **kein Pin "5V", sondern "VIN"**. Der 3,3-V-Regler des Boards traegt jetzt auch die Anzeige - Messauftrag M9 (Elektroschema 9.8) |
| E20 | Schutzkontakte (optional, Stufe 2) | Reedkontakte + Magnete, 1 Satz je Schutzeinrichtung, in Reihe | Containmentblech und beide Schutzgitter; Vorgabe abgeschaltet |
| E21 | Pull-up Schutzkontakte | 10 kOhm | GPIO35 hat keinen internen |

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
  orange/weiss   Puls   --[330 Ohm]--> GPIO25  (+ 10 kOhm nach GND)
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
      Hall VCC        Hall OUT ---> GPIO34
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
INA226-Modul      ESP32-DevKitC V4
  VCC    <------  3,3 V
  GND    <------  GND
  SDA    <------  GPIO21   (4,7 kOhm Pull-up auf 3,3 V)
  SCL    <------  GPIO22   (4,7 kOhm Pull-up auf 3,3 V)
  ALERT  ------>  GPIO36   (optional)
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

### 4.4 ADXL345 (Vibration, I2C)

```
ADXL345                  ESP32-DevKitC V4
  VCC    <------  GX12 Pin 3  ------  3,3 V
  GND    <------  GX12 Pin 8  ------  GND
  SDA    <-----> GX12 Pin 4  ------  GPIO21   (4,7 kOhm Pull-up)
  SCL    <------ GX12 Pin 5  ------  GPIO22   (4,7 kOhm Pull-up)
  SDO    <------ GND am Sensor  (I2C-Adresse 0x53)
  CS     <------ 3,3 V am Sensor (I2C-Betrieb statt SPI)
  INT1          nicht verdrahtet - in der GX16-8 ist kein Pin frei
```

**Warum I2C und nicht SPI.** Der Sensor sitzt am Ventilator, die
Steuerung im Kasten, dazwischen liegt eine 8-polige Buchse. Zwei ihrer
Pins gehen an den Regler, einer ist 3,3 V, einer Masse - fuer SPI
braeuchte man vier Signalleitungen plus Masse, das passt nicht. Mit
I2C reichen zwei, und der INA226 im Kasten haengt ohnehin am selben
Bus.

**Was das kostet.** Ein Messwert sind 6 Byte; mit Registeradresse,
Wiederholstart und Quittungsbits rund 83 Bitzeiten, bei 100 kHz also
**0,83 ms**. Der Bus traegt damit etwa 1200 Werte je Sekunde; mit
Reserve fuer den INA226 bleiben **800 Hz**. Die Firmware rechnet das
nach (`Config::validate`) und senkt eine zu hoch eingestellte
Abtastrate von selbst.

**Folge fuer die Auswertung.** Bei 800 Hz liegt Nyquist bei 400 Hz. Bei
Nenndrehzahl (5500 1/min, Drehfrequenz 91,7 Hz) sind damit die
**1. bis 4. Ordnung** messbar - also Unwucht und ihre ersten
Harmonischen, worum es bei einer Resonanzsuche zuerst geht. Die
**Schaufelpassierfrequenz (9. Ordnung, 825 Hz)** ist ueber diese
Buchse **grundsaetzlich nicht messbar**, auch nicht mit einem
schnelleren Bustakt bei dieser Leitungslaenge.

Die Firmware erfindet dafuer keinen Wert: `analyseWindow` prueft jede
Ordnung einzeln gegen Nyquist, liefert fuer eine nicht messbare 0 und
setzt `blade_order_valid = false`. Oberflaeche und Konsole zeigen dann
"-" statt "0,000 g". Ein gefalteter Wert waere schlimmer als keiner -
er saehe aus wie eine Messung.

Wer die Schaufelordnung braucht, kommt um eine Hardwareaenderung nicht
herum: mehr Pins fuer SPI (groesserer Steckverbinder) oder ein eigener
kleiner Mikrocontroller am Sensor, der vorverarbeitet. Fuer Stufe 2
ist das bewusst nicht vorgesehen.

Datenweg: FIFO im Stream-Modus (32 Werte = 40 ms bei 800 Hz), alle
20 ms abgefragt. Ohne INT1-Leitung wird gepollt, nicht gemeldet; der
FIFO fuellt die Luecken. Die Vibrationstask laeuft mit **Prioritaet 4,
also UNTER der Regelung (5)**: Ein Block von 16 Werten dauert rund
14 ms und darf den 20-ms-Regeltakt nicht verdraengen.

**Hoeherer Bustakt?** 400 kHz wuerde rund 2900 Werte je Sekunde
tragen, also 1600 Hz Abtastung und damit die Ordnungen 1 bis 8. Dafuer
muessten die Pull-ups von 4,7 kOhm auf etwa 2,2 kOhm verkleinert
werden: Bei 0,6 m Leitung (ca. 60-100 pF) erlaubt die I2C-Spezifikation
im Fast Mode nur 300 ns Anstiegszeit, und 4,7 kOhm sind dafuer zu
schwach. Das ist eine Aenderung am Lochraster, keine an der Firmware -
`sensors.i2c_hz` ist einstellbar, aber ohne die kleineren Pull-ups
nicht zu empfehlen. Die 9. Ordnung erreicht man auch damit nicht.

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
      DS18B20 VDD     DS18B20 DQ ---> GPIO27
         |                |
      DS18B20 GND -------+--- GND
```
Normalbetrieb (nicht parasitaer). Fuehler mit Waermeleitpaste in die
Tasche am Motoradapter (FDM-PETG) bzw. mit Kaptonband an der
Motorunterseite. Aufloesung 12 bit, Wandlungszeit 750 ms -> Abfrage
im Sekundentakt, asynchron (kein Blockieren des Regeltakts).

### 4.6 Not-Aus - kein Eingang, kein Relais

Der Not-Aus ist ein **Zwischenstecker in der Netzzuleitung** mit
Wiederanlaufschutz (Elektroschema, S0). Loest er aus, ist die ganze
Anlage stromlos: Netzteil, Regler **und ESP32**. Der Motor trudelt aus
(Haltezeit des Netzteils typ. 16 ms).

Daraus folgt, dass es weder eine Not-Aus-Rueckmeldung noch ein
Leistungsrelais gibt, und auch nicht geben kann: Es ist niemand mehr
da, der eine Meldung abgeben koennte. Die Firmware hat deshalb keinen
Fehlercode `estop` mehr und keinen Pin dafuer - beides ist mit Rev. 5
entfallen.

Was an die Stelle tritt, ist der **Wiederanlaufschutz**, und zwar
doppelt:

1. **Mechanisch:** Der Zwischenstecker schaltet nach Netzausfall oder
   Entriegeln erst nach erneutem Druck auf "Ein" wieder ein.
2. **In der Firmware:** Nach jedem Hochlaufen steht die Steuerung im
   Zustand GESPERRT. Der Motor laeuft erst nach einer ausdruecklichen
   Freigabe in der Oberflaeche. Das ist nicht konfigurierbar und durch
   einen Unit-Test festgehalten
   ("Nach dem Neustart ist der Motor gesperrt").

Das Entriegeln des Not-Aus kann den Ventilator also nicht anlaufen
lassen - auch dann nicht, wenn vorher mit Freigabe und Sollwert
gefahren wurde.

---

## 5. Arming des Reglers (Einschaltreihenfolge)

### 5.1 Totband und Kennlinie (gemessen 14. Dezember 2026)

Gemessen am BULLET 4108-320 **ohne Laufrad**:

| Gas | Verhalten |
|---|---|
| unter 10 % | Stillstand |
| 10 % | Weiterlauf, wenn er schon dreht |
| 11 % | Anlauf aus dem Stillstand |
| 35,0 % | 2400 1/min |
| 71,5 % | 5421 1/min |

Die Werte bei 15 % und 20 % waren vermutlich doppelt gezaehlt
(Frequenzverdopplung) und sind **nicht** eingetragen - eine Kennlinie
mit einem falschen Stuetzpunkt ist schlimmer als eine grobe, weil sie
glaubwuerdig aussieht. Sie werden nachgeliefert.

Aus den beiden gesicherten Punkten:

```
Steigung  (5421 - 2400) / (71,5 - 35,0) = 82,8 (1/min)/%
```

Daraus folgt ein wirksamer Pulsbereich von etwa **1100 bis 1900 µs**
statt der nominellen 1000 bis 2000 µs - der Regler nutzt die Raender
nicht.

**Was die Firmware daraus macht** (`lib/core/ThrottleCurve.*`,
`limits.throttle_min_run_pct` = 10 %, `throttle_start_pct` = 12 %):

* Ein Gaswunsch zwischen 0 und 10 % bedeutet **Stopp**, nicht "ganz
  langsam". Dort steht der Motor ohnehin; ein Stellwert von 4 % wuerde
  in der Anzeige Betrieb vortaeuschen, waehrend die Welle steht.
* Beim Start springt der Stellwert kurz auf **12 %** (ein Prozentpunkt
  ueber dem gemessenen Anlaufgas, fuer Exemplarstreuung und die
  Reibung eines montierten Laufrads) und geht dann auf den Sollwert.
  Ohne diesen Stoss verbraechte die Rampe die erste Sekunde im
  Totband.
* Der Schieber in der Oberflaeche kennt **0 (Aus)** und dann **ab
  10 %** - dazwischen gibt es nichts zu stellen.
* Die Drehzahlanzeige in Stufe 1 rechnet seitdem mit der **gemessenen
  Kennlinie** statt mit KV und Versorgungsspannung und schreibt "aus
  Messung ohne Last" dazu.

### ⚠ Die Gasgrenze darf nicht erhoeht werden

Die Gasgrenze bleibt bei **71,6 %**. Das ist der aus KV und
Versorgungsspannung gerechnete Wert fuer die Nenndrehzahl; gemessen
ergeben sich dort 5421 1/min, also **unter** den 5500 1/min
Nenndrehzahl. Mit Laufrad wird es weniger. Die Grenze liegt damit auf
der sicheren Seite.

Die gemessene Kennlinie wuerde fuer 5500 1/min rund **72,5 %**
vorschlagen - also mehr. **Sie wird deshalb bewusst nicht zur
Festlegung der Grenze benutzt** (`Config::throttleLimitPct`, mit Test
in `test_totband.cpp`). Eine Messung ohne Last darf eine
Sicherheitsgrenze nicht nach oben verschieben: Mit Laufrad ist dieselbe
Gasstellung langsamer, aber der Motor ist derselbe - und was ihn
zerlegt, ist die Drehzahl im Leerlauf, etwa wenn das Laufrad sich
loest.

Hochgerechnet mit 82,8 (1/min)/% ergaebe **Vollgas rund 7800 1/min**.
Das liegt weit ueber der Nenndrehzahl (5500) und ueber der
Pruefdrehzahl (6600), fuer die das Containment ausgelegt ist. Die
Gasgrenze ist also kein Schoenheitsfehler, sondern das, was den
Ventilator ganz haelt.

### 5.2 Einschaltreihenfolge

Der integrierte Regler des BULLET 4108-320 verhaelt sich wie ein
Modellbau-ESC: Er startet nur, wenn beim Anlegen der Betriebsspannung
ueber mehrere Sekunden ein **gueltiges Leerlaufsignal** (1000 µs)
anliegt. Liegt ein hoeheres Signal an, verweigert er den Start (und
piept) - das ist die eingebaute Anlaufsperre und wird von der Firmware
nicht umgangen.

Ablauf, den die Firmware erzwingt (`firmware/src/hal/EscOutput.*`):

1. **Reset/Boot:** GPIO25 ist beim Reset ein hochohmiger Eingang. Fuer
   diese Zeit haelt der **externe 10-kOhm-Pull-down** die Leitung auf
   LOW. Die allererste Anweisung in `setup()` - noch vor der seriellen
   Schnittstelle und dem Dateisystem - legt den Pin dann aktiv auf LOW.
   Dauer-LOW ist kein gueltiger Servopuls: Der Regler bleibt unarmiert.
   Es entstehen keine Zufallsimpulse.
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
Not-Aus-Zwischenstecker entriegelt und eingeschaltet -> Netzschalter am
Sockel ein (Netzteil, ESP32 und Regler bekommen gleichzeitig Spannung;
die Firmware gibt sofort nach dem Boot Leerlauf aus, der Regler armiert)
-> Weboberflaeche -> `Freigabe` -> `Start`.

Ausschalten in umgekehrter Reihenfolge: `Stopp` -> Drehzahl 0 ->
`Sperren` -> Netzschalter aus. Im Notfall: Not-Aus-Zwischenstecker.

Hinweis: Weil der Regler jetzt gleichzeitig mit dem ESP32 Spannung
bekommt, muss das Leerlaufsignal innerhalb der Armierzeit des Reglers
(einige Sekunden) anliegen; der ESP32 bootet in < 1 s.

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

1. Rev. 4 Nachtrag: Im Sockel liegt 230 V (Einbaustecker -> Netzteil),
   nur unter der Beruehrungsschutzhaube. **230-V-Verdrahtung nur durch
   eine Elektrofachkraft oder unter ihrer Abnahme** (Pruefung nach
   `docs/Elektroschema.md` Abschnitt 6). Vor dem ersten Einschalten den
   115/230-V-Schalter des Netzteils auf 230 V stellen.
2. Der Not-Aus (Zwischenstecker) wirkt **ohne** Firmware und **ohne**
   ESP32. Vor dem ersten Lauf pruefen: bei laufendem Motor Not-Aus
   druecken, der Motor muss austrudeln; nach dem Entriegeln laeuft er
   nicht von selbst wieder an.
3. Laufrad nie ohne Schutzgitter und Containment-Ring betreiben
   (`docs/Auslegungsbericht.md`, Abschnitt 9/10).
4. Der Ueberdrehzahl-Pruefmodus (6600 1/min) wird nur mit montiertem
   Containment und aus sicherer Entfernung gefahren.

---

## 9. Fehlersuche Neustart

Beobachtet beim ersten Motorlauf ohne Laufrad: Die Sitzung der
Weboberflaeche lief **alle paar Sekunden** ab, dazu Meldungen "kein
Lebenszeichen".

Das war keine abgelaufene Sitzung. Eine Anmeldung gilt **12 Stunden**;
wenn sie nach Sekunden weg ist, hat der ESP32 neu gestartet - die
Sitzungen liegen im RAM und verschwinden mit ihm. Der naheliegende
Verdaechtige beim Motoranlauf ist ein **Spannungseinbruch**
(Brownout): Der Anlaufstrom des Motors zieht die 24 V kurz herunter,
der DC/DC-Wandler folgt, und bei rund 2,8 V schaltet der ESP32 sich
selbst ab.

Seit Dezember 2026 muss man das nicht mehr erraten.

### Was die Firmware von sich aus sagt

| Ort | Was dort steht |
|---|---|
| Serielle Konsole beim Start | `Start: <Grund> (<kennung>), Neustarts seit Einschalten: <n>` |
| Serielle Konsole, Taste `i` | dasselbe, dazu die Boot-Kennung |
| Ereignisprotokoll | `boot.reason`, bei verdaechtigen Gruenden als **Warnung**; dazu `boot.supply` mit dem Hinweis auf die Versorgung |
| Oberflaeche, Reiter *System* | Laufzeit, letzter Start, Neustarts seit dem Einschalten |
| Oberflaeche, oben | Hinweisstreifen "Steuerung wurde neu gestartet (Grund: …)" |
| `GET /api/alive` | ohne Anmeldung abrufbar: Boot-Kennung, Laufzeit, Grund, Zaehler |

Der **Zaehler** ist der aussagekraeftigste Wert. Er wird im NVS
gefuehrt und faengt nur beim echten Einschalten bei 0 an. Steht dort
nach zehn Minuten Betrieb eine 7, liegt kein Zufall mehr vor.

Moegliche Gruende und was sie bedeuten:

| Grund | Kennung | Bedeutung |
|---|---|---|
| Einschalten | `poweron` | normal - Spannung wurde angelegt |
| Spannungseinbruch | `brownout` | **der Verdaechtige beim Motoranlauf** |
| Absturz im Programm | `panic` | Fehler in der Firmware, Stapelspeicher auslesen |
| Task-Wachhund | `task_wdt` | eine Task kam nicht mehr zum Zug |
| Neustart aus dem Programm | `sw` | gewollt, z. B. nach einem Update |
| Reset-Taste | `ext` | jemand hat gedrueckt |

### Vorgehen bei haeufigen Neustarts

1. **Serielle Konsole anschliessen** und mitlesen:
   ```bash
   pio device monitor -b 115200
   ```
   Dann den Motor anfahren lassen. Die Zeile `Start: …` nach dem
   Aussetzer nennt den Grund. Ohne Konsole geht es auch: Das
   Ereignisprotokoll liegt im Flash und ueberlebt den Neustart
   (Reiter *Protokoll*, oder `GET /api/events.log`).

2. **Steht dort `brownout`, ist es die Versorgung.** Der Reihe nach:

   * **Speist der ESP32 aus dem DC/DC-Wandler oder aus USB?** Beides
     gleichzeitig ist keine gute Idee. Fuer die Fehlersuche ist USB
     allein aufschlussreich: Bleibt der ESP32 dann stabil, waehrend der
     Motor laeuft, liegt es am 24-V-Zweig.
   * **Gemeinsame Masse.** Regler-GND und ESP32-GND muessen verbunden
     sein, und zwar sternfoermig am Netzteil, nicht in Reihe hinter dem
     Motorstrom (Abschnitt 6). Liegt die Signalmasse im Motorrueckstrom,
     hebt sie sich beim Anlauf um einige hundert Millivolt an - und
     genau das sieht der ESP32 als Einbruch.
   * **Leitungsquerschnitt im 24-V-Zweig.** 14,6 A Dauerstrom; der
     Anlaufstrom ist kurzzeitig hoeher. Zu duenne Leitung heisst
     Spannungsabfall genau im Anlaufmoment.
   * **Stuetzkondensator am Regler.** Die 470 µF/35 V aus der
     Teileliste (E11) gehoeren **dicht an den Regler**, nicht ans
     Netzteil. Fehlen sie, holt sich der Regler den Anlaufstrom ueber
     die ganze Leitung.
   * **Eigener Stuetzkondensator am DC/DC-Eingang**, z. B. 220 µF.
     Er entkoppelt die Steuerung vom Motorzweig und ist die wirksamste
     Einzelmassnahme, wenn alles andere stimmt.

3. **Steht dort `panic` oder `task_wdt`**, ist es die Firmware und
   nicht die Versorgung. Dann hilft der Coredump in der eigenen
   Partition (64 kB, s. `partitions_4mb.csv`).

4. **Steht dort `poweron`**, hat wirklich jemand die Spannung
   weggenommen - Not-Aus, Netzschalter oder ein Wackelkontakt in der
   Zuleitung.

### Was NICHT auf einen Neustart hindeutet

Zwei Dinge sehen in der Oberflaeche aehnlich aus und sind harmlos:

* **Abgerissene WLAN-Verbindung.** Der Verbindungspunkt oben wird grau,
  die Oberflaeche verbindet sich nach 1,5 s neu. Die Steuerung laeuft
  durch; Laufzeit und Boot-Kennung bleiben gleich. Die Oberflaeche sagt
  in diesem Fall ausdruecklich, dass die Steuerung durchgelaufen ist.
* **Handy im Hintergrund.** Browser drosseln Zeitgeber in nicht
  sichtbaren Seiten auf bis zu einmal je Minute. Das Lebenszeichen
  bleibt dann aus, und der Ventilator faehrt nach 2 s herunter. Das ist
  die Totmann-Funktion und richtig so. Die Oberflaeche meldet es beim
  Zurueckkommen im Klartext, damit es nicht fuer einen Fehler gehalten
  wird.

Der Unterschied laesst sich immer an derselben Stelle ablesen: Aendert
sich die **Boot-Kennung**, war es ein Neustart. Bleibt sie gleich, war
es die Verbindung.

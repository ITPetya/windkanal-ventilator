<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Elektroschema Messknoten (Etappe M2, Rev. 1)

Verdrahtung der Messeinrichtung. **Nur Kleinspannung**: 12 V aus einem
Steckernetzteil fuer die beiden Schrittmotoren, 5 V aus dem USB-Kabel
des Messrechners fuer Rechner und Sensoren. Im Messknoten liegt
**keine Netzspannung**, es gibt hier nichts, was eine Elektrofachkraft
abnehmen muesste.

Der **Not-Aus bleibt unveraendert** der Zwischenstecker am
Ventilatorkasten (`docs/Elektroschema.md`, Abschnitt 1, Pos. S0). Der
Messknoten hat keinen Eingriff in den Ventilator und keinen eigenen
Not-Aus; was er abschalten kann, sind seine zwei Schrittmotoren.

Mechanische Lage der Teile: `scripts/baugruppe.py`, Teile 101 bis 125.
Aufgaben und Bausteine: `docs/Konzept.md`, Abschnitt 10.1.
Firmware: `firmware/`, Pinbelegung in `firmware/src/hal/Pins.h`.

---

## 1. Uebersicht

```
 Messrechner (Raspberry Pi oder Laptop)
    |
    |  USB-Kabel, 2 m, geschirmt  (Daten UND Versorgung des Knotens)
    |  5 V / max. 500 mA
    v
 [A10] Knotenplatine (Lochraster 80 x 100) auf dem Tisch neben der Messstrecke
    |     [F10] Polyfuse 500 mA  -- 5 V --> ESP32-DevKitC V4 (Pin 5V)
    |                                   |
    |                                   +--> [U10] LDO 3,3 V / 250 mA  --> "ruhiger Zweig"
    |                                   |          |
    |                                   |          +--> 3 x HX711 (VCC) und die drei Bruecken
    |                                   |
    |                                   +--> 3V3 des DevKits --> AS5048A, BME280,
    |                                        TCA9548A, 3 x SDP810, Pull-ups
    |
    |  Signale zum Messrahmen, 14 Litzen AWG30, lange Schlaufen
    +-- [X11] 16-pol. Stiftleiste ------------------------+
    |                                                     |
    |                                              Messrahmen (im Waagengehaeuse):
    |                                              3 x HX711, AS5048A mit Magnet,
    |                                              2 Ringe Alu-Klebeband (Beruehrung)
    |
    +-- [X15] 4-pol. I2C ---> TCA9548A ---> Kanal 0: SDP810 Staudruck Duese
    |                                       Kanal 1: SDP810 Nachlaufsonde
    |                                       Kanal 2: SDP810 Gehaeusedruck
    |
    +-- [X14] 2-pol. ---> Reedkontakt am Kniehebel des Seitenfensters
    |
    +-- [X12] 4-pol. ---> TMC2209 Nr. 1 ---> NEMA14, Winkelantrieb (1:20 Schnecke)
    +-- [X13] 4-pol. ---> TMC2209 Nr. 2 ---> NEMA17, Nachlauftraverse
         ^
         |  12 V (nur Motoren und Treiber)
    [F11] Polyfuse 2 A + [D10] Schottky gegen Verpolung
         ^
    [X10] Hohlsteckerbuchse 5,5 / 2,1 mm
         ^
    [G10] Steckernetzteil 12 V / 2 A, CE, Schutzklasse II
```

Bezeichnungen wie in `docs/Elektroschema.md`: A = Baugruppe,
D = Diode, F = Sicherung, G = Netzteil, U = Wandler,
X = Steckverbinder.

**Zwei getrennte Versorgungen, ein Sternpunkt.** Das ist die wichtigste
Festlegung dieses Schemas:

- Die **Motoren** haengen am Steckernetzteil. Sie ziehen Stromspitzen im
  Kilohertzbereich (Chopper des TMC2209) und duerfen damit nicht in die
  Naehe der Bruecken.
- **Rechner und Sensoren** haengen am USB-Kabel. Das Kabel ist fuer die
  Daten ohnehin da; 5 V und 120 mA sind fuer jeden USB-Anschluss kein
  Thema.
- Die beiden Massen treffen sich an **einem** Punkt auf der
  Knotenplatine (Loetauge "GND-Stern", 10 mm neben dem DevKit). Nicht
  am Motor, nicht am Rahmen, nicht zweimal.

Vorteil, der nicht nur elektrisch ist: zur Kalibrierung der Waage wird
das Steckernetzteil **gezogen**. Dann kann sich kein Motor bewegen, und
die Waage haengt an einem System ohne jede Stellenergie. Das ist
einfacher und sicherer als jede Freigabelogik.

---

## 2. Leistungsbedarf

| Verbraucher | Spannung | Strom | Quelle der Zahl |
|---|---|---|---|
| ESP32-DevKitC, WLAN **aus** | 5 V | 60 mA typ., 120 mA Spitze | Datenblatt ESP32, Dauerbetrieb ohne Funk (ANNAHME 41, am Geraet messen) |
| 3 x HX711 mit Bruecke je 1000 Ohm | 3,3 V | 3 x (1,5 + 3,3) = 14 mA | HX711-Datenblatt 1,5 mA, Bruecke 3,3 V / 1000 Ohm |
| AS5048A | 3,3 V | 15 mA | Datenblatt (ANNAHME 42) |
| BME280 | 3,3 V | < 1 mA | Datenblatt, Dauerbetrieb mit Filter |
| 3 x SDP810 | 3,3 V | 3 x 6 = 18 mA | ANNAHME 43, Datenblatt pruefen |
| TCA9548A und Pull-ups | 3,3 V | < 2 mA | - |
| **Summe am USB** | 5 V | **etwa 120 mA** | 60 mA + 50 mA / 0,85 (LDO-Verluste sind Waerme, kein Strom) |
| NEMA14 am TMC2209, 0,3 A je Phase | 12 V | 0,25 A | Rechnung unten |
| NEMA17 am TMC2209, 0,5 A je Phase | 12 V | 0,45 A | dito |
| **Summe am Steckernetzteil** | 12 V | **0,7 A**, nie beide zugleich | Es fahrt immer nur eine Achse |

**Warum 0,3 A am Winkelantrieb reichen.** Das noetige Moment am
Modell ist das Nickmoment, 9,1 mNm (Konzept 3.2), geteilt durch die
Uebersetzung 20, dazu Lagerreibung: unter 2 mNm. Der NEMA14 hat
100 mNm Haltemoment bei Nennstrom (etwa 1 A). Bei 0,3 A bleiben rund
30 mNm, also der fuenfzehnfache Bedarf. Der kleine Strom ist hier kein
Sparen, sondern Absicht: weniger Strom heisst weniger Waerme im
Waagengehaeuse, und Waerme im Gehaeuse ist Nullpunktdrift.

Verlustleistung im LDO: (5 V - 3,3 V) x 50 mA = **85 mW**. Das braucht
kein Kuehlblech; ein SOT-223-Gehaeuse im freien Luftstrom bleibt
handwarm.

---

## 3. Sicherungen und Schutz

| Pos | Ort | Wert | Bemessung |
|---|---|---|---|
| F10 | 5 V hinter dem USB-Eingang | Polyfuse 500 mA (rueckstellend) | Bedarf 120 mA; der USB-Anschluss des Rechners schaltet selbst bei 500 mA ab, die Polyfuse kommt ihm zuvor und schuetzt vor allem die Leitung zum Rahmen |
| F11 | 12 V hinter der Hohlsteckerbuchse | Polyfuse 2 A (rueckstellend) | Bedarf 0,7 A; das Netzteil liefert 2 A, ein Kurzschluss in der Motorleitung soll nicht am Netzteil haengen bleiben |
| D10 | 12 V, in Reihe | Schottky SS34 (3 A, 0,5 V) | Verpolungsschutz. Ein verpolter Hohlstecker zerstoert sonst beide TMC2209. Die 0,5 V Abfall sind an 12 V bedeutungslos |
| C10, C11 | je TMC2209, direkt an VM | 100 uF / 25 V Elektrolyt | Pflicht laut Treiberbrettchen: ohne Pufferkondensator zerstoert die Rueckinduktion beim Abschalten den Treiber |
| - | Motorleitungen | keine Sicherung | Der TMC2209 begrenzt den Strom selbst; er ist der Schutz |

**Reihenfolge beim Einschalten und Ausschalten.** Erst USB, dann 12 V;
beim Ausschalten umgekehrt. Grund: Ein TMC2209, dessen Logikseite
spannungslos ist, waehrend VM anliegt, ist ein bekannter Weg, den
Treiber zu verlieren. Die Firmware startet die Treiber ausserdem
**stromlos** (EN hoch, Pull-up 10 kOhm auf 3,3 V), sodass beim
Einschalten nichts anlaeuft.

---

## 4. Pinbelegung ESP32-DevKitC V4

Belegt wird nach vier Regeln: GPIO6 bis 11 liegen am Flash und sind
gesperrt; GPIO34 bis 39 koennen nur Eingang sein; Strapping-Pins (0, 2,
5, 12, 15) moeglichst meiden; ADC2 ist mit WLAN unbrauchbar, was hier
nichts kostet, weil nichts analog gemessen wird.

| Pin | Funktion | Richtung | Beschaltung |
|---|---|---|---|
| 33 | HX711 Takt, alle drei Module | aus | 100 Ohm in Reihe gegen Flanken |
| 34 | HX711 Daten Auftriebszelle 1 | **nur ein** | 10 kOhm Pull-up auf 3,3 V |
| 35 | HX711 Daten Auftriebszelle 2 | nur ein | 10 kOhm Pull-up |
| 36 | HX711 Daten Widerstandszelle | nur ein | 10 kOhm Pull-up |
| 21 | I2C SDA | beides | 4,7 kOhm Pull-up, 100 kHz |
| 22 | I2C SCL | beides | 4,7 kOhm Pull-up |
| 18 | SPI SCK (AS5048A) | aus | - |
| 19 | SPI MISO | ein | - |
| 23 | SPI MOSI | aus | - |
| 5 | AS5048A CS | aus | 10 kOhm Pull-up; Strapping-Pin, im Ruhezustand hoch, deshalb unkritisch |
| 26 | Winkelantrieb STEP | aus | - |
| 27 | Winkelantrieb DIR | aus | - |
| 14 | Traverse STEP | aus | - |
| 13 | Traverse DIR | aus | - |
| 4 | EN beider TMC2209 (low = bestromt) | aus | **10 kOhm Pull-up auf 3,3 V**: stromlos, solange der ESP32 nicht laeuft |
| 17 | TMC2209 UART TX (verdrahtet, nicht benutzt) | aus | 1 kOhm in Reihe zu PDN_UART beider Treiber |
| 16 | TMC2209 UART RX (verdrahtet, nicht benutzt) | ein | - |
| 39 | Referenzschalter Winkel | nur ein | 10 kOhm Pull-up, Schliesser nach Masse |
| 25 | Referenzschalter Traverse | beides | 10 kOhm Pull-up |
| 32 | Beruehrung Endscheiben (beide Ringe parallel) | beides | 10 kOhm Pull-up, 100 nF gegen Masse |
| 15 | Beruehrung Traversenarm | beides | 10 kOhm Pull-up, 100 nF; Strapping-Pin MTDO, ein Low beim Start unterdrueckt nur die Bootmeldungen |
| 2 | Fensterschalter (Reed, geschlossen = Fenster zu) | beides | 10 kOhm Pull-up; Strapping-Pin, unkritisch solange GPIO0 seinen Pull-up behaelt |
| 0, 12 | **frei lassen** | - | GPIO0 ist der BOOT-Taster; ein High an GPIO12 beim Start kann die Flash-Spannung umschalten |

Dass die beiden Deckenringe auf **einem** Eingang liegen, ist eine
Entscheidung und kein Platzmangel: Fuer die Messung ist nur wichtig,
**dass** eine Scheibe anliegt, nicht welche. Welche es ist, sieht man
bei der Inbetriebnahme mit dem Finger (Konzept 4.4, letzter Absatz).

---

## 5. Leitungen

| Strecke | Leitung | Querschnitt | Laenge | Bemerkung |
|---|---|---|---|---|
| Messrechner -> Knoten | USB-A auf Micro-USB, geschirmt | - | 2 m | tragt auch die Versorgung |
| Knotenplatine -> Messrahmen (14 Adern) | Silikonlitze AWG30, einzeln | 0,05 mm² | 400 mm | **lange Schlaufen, alle senkrecht zur Widerstandsrichtung**, mitkalibriert (Konzept 4.3) |
| Waegezelle -> HX711 | Zellenleitung ab Werk, geschirmt | 0,14 mm² | 200 mm | Schirm nur am HX711 auflegen |
| Knoten -> SDP810 (je Sensor 4 Adern) | LiYCY 4 x 0,14 geschirmt | 0,14 mm² | <= 1 m | SDA und SCL verdrillt; 100 kHz bei 1 m ist unkritisch |
| Knoten -> TMC2209 Nr. 1 und 2 | LiYY 4 x 0,25 | 0,25 mm² | 300 mm | STEP, DIR, EN, GND |
| TMC2209 -> Motor | Motorleitung ab Werk, 4-adrig | 0,2 mm² | 600 mm | die beiden Phasenpaare **getrennt verdrillen** |
| Knoten -> Fensterschalter | LiYY 2 x 0,14 | 0,14 mm² | 1,5 m | Reedkontakt, kein Schirm noetig |
| Knoten -> Beruehrungsringe | LiYY 2 x 0,14 | 0,14 mm² | 500 mm | an den Alu-Klebebandring geloetet, mit Kaptonband gesichert |

**Verlegung.** Motorleitungen und Zellenleitungen laufen **nicht**
parallel und kreuzen sich nur im rechten Winkel. Die 14 Litzen zum
Rahmen sind der heikelste Punkt des ganzen Aufbaus: sie sind ein
mechanischer Parallelpfad zur Waage. Sie werden in langen, weichen
Schlaufen gelegt, senkrecht zur Widerstandsrichtung, und nach dem
Verlegen **nicht mehr angefasst**; danach wird kalibriert, nicht
vorher.

---

## 6. Masse und Schirme

- **Ein Sternpunkt** auf der Knotenplatine. Dorthin gehen: USB-Masse,
  12-V-Masse, Masse der Zellenleitungen (ueber die HX711), Masse der
  Signalleitungen, Schirme der I2C-Leitungen.
- Der Messrahmen, die Welle und die Endscheiben liegen ueber die Lager
  auf dieser Masse. Genau das macht die Beruehrungserkennung moeglich
  (Konzept 4.4).
- Die Schirme der I2C-Leitungen werden **nur knotenseitig** aufgelegt.
  Beidseitig aufgelegt waeren sie eine Masseschleife durch den halben
  Aufbau.
- Der Aluminiumrahmen der Messstrecke wird **nicht** zur Masse
  verwendet. Er liegt zwar ueber die Lager am gleichen Potential, ist
  aber kein Leiter, auf dessen Widerstand man sich verlassen will.
- Ob der Ventilatorkasten und der Messknoten eine Schleife bilden
  (Schutzleiter des Ventilators, USB-Masse des Rechners), haengt davon
  ab, ob der Messrechner am Netz oder am Akku laeuft. Das steht auf der
  Messliste: Rauschen der Zellen einmal mit Netzteil am Laptop und
  einmal ohne.

---

## 7. Stueckliste Elektrik

| Pos | Teil | Anzahl | Bemerkung |
|---|---|---|---|
| A10 | Lochrasterplatine 80 x 100, Raster 2,54 | 1 | mit Buchsenleisten fuer das DevKit |
| A11 | ESP32-DevKitC V4 (WROOM-32, 4 MB) | 1 | vorhanden |
| A12 | HX711-Brettchen (grün, mit Schraubklemmen) | 3 | auf dem Messrahmen |
| A13 | AS5048A-Brettchen mit Diametralmagnet Ø6 x 2,5 | 1 | Luftspalt 1,0 mm (`params.GEBER`) |
| A14 | BME280-Brettchen (I2C, 3,3 V) | 1 | im Raum, nicht im Luftstrom |
| A15 | TCA9548A-Brettchen | 1 | auf der Knotenplatine |
| A16 | SDP810-500Pa | 3 | Differenzdruck, I2C, feste Adresse 0x25 |
| A17 | TMC2209-Brettchen (Standalone, MS1/MS2 auf 16) | 2 | mit Kuehlkoerper |
| G10 | Steckernetzteil 12 V / 2 A, Hohlstecker 5,5/2,1 | 1 | CE, Schutzklasse II |
| U10 | LDO 3,3 V / 250 mA, SOT-223 (z. B. AMS1117-3.3) | 1 | mit 10 uF ein, 22 uF aus |
| F10 | Polyfuse 500 mA | 1 | - |
| F11 | Polyfuse 2 A | 1 | - |
| D10 | Schottky SS34 | 1 | - |
| C10, C11 | Elektrolyt 100 uF / 25 V | 2 | je TMC2209 |
| X10 | Hohlsteckerbuchse 5,5/2,1, Einbau | 1 | - |
| X11 | Stiftleiste 16-pol. mit Rastgehaeuse | 1 | zum Messrahmen |
| X12..X15 | JST-XH 4-pol. | 4 | Motoren und I2C |
| X14 | JST-XH 2-pol. | 1 | Fensterschalter |
| - | Widerstaende 10 kOhm (9), 4,7 kOhm (2), 1 kOhm (2), 100 Ohm (1) | - | Metallschicht |
| - | Kondensatoren 100 nF (4), 10 uF (1), 22 uF (1) | - | - |
| - | Reedkontakt mit Magnet | 1 | am Kniehebel des Seitenfensters |
| - | Aluminium-Klebeband 50 mm | 1 Rolle | Beruehrungsringe, Konzept 4.4 |
| - | Silikonlitze AWG30, 5 Farben | je 2 m | 14 Adern zum Rahmen |

Kosten: in `docs/Konzept.md`, Abschnitt 12, Stufe 1 enthalten.

---

## 8. Pruefung vor dem ersten Einschalten

Kleinspannung, also ohne Elektrofachkraft, aber in dieser Reihenfolge:

1. **Ohne alles**: Durchgang der 14 Adern zum Rahmen einzeln messen,
   Kurzschluss gegen Nachbarader und gegen Masse pruefen.
2. **Nur USB**: 3,30 V +- 0,1 V am LDO-Ausgang, 3,3 V an jedem HX711,
   3,3 V am AS5048A. Stromaufnahme am USB-Messadapter unter 200 mA.
3. **Nur USB**: Rohwerte der drei HX711 ansehen
   (`{"c":"strom","an":true}`). Jeder Kanal muss sich bewegen, wenn man
   mit dem Finger leicht an die zugehoerige Zelle drueckt, und sonst
   ruhig stehen. Streuung je Kanal notieren: sie ist der Vergleichswert
   fuer alle spaeteren Messungen.
4. **Nur USB**: Winkelgeber. Rohwert muss bei Drehung von Hand monoton
   laufen, ohne Spruenge. Ueber eine ganze Umdrehung 16384 Schritte.
5. **Nur USB**: Beruehrungserkennung mit einem Draht von Hand gegen den
   Ring; das Bit muss in jedem Datensatz erscheinen und gesetzt bleiben,
   bis es geloescht wird.
6. **Nur USB**: Fensterschalter. Fenster zu = Kontakt geschlossen.
   Richtung pruefen, nicht annehmen.
7. **Nur USB**: Drucksensoren. Beide Anschluesse offen, beide Ports auf
   gleichem Druck: Anzeige 0 +- 0,2 Pa. Dann mit dem Mund vorsichtig
   Ueberdruck geben (wenige hundert Pascal) und das Vorzeichen pruefen.
8. **Jetzt 12 V dazu**: Stromaufnahme im Stillstand muss **null** sein
   (Treiber stromlos). Ist sie es nicht, stimmt die Logik von EN nicht.
9. **12 V, Motoren frei, Kupplung geloest**: eine Achse langsam fahren
   (`{"c":"alpha","grad":1}`). Drehrichtung pruefen und notfalls in
   `Pins.h` tauschen, **nicht** die Motorleitung umstecken.
10. **12 V, Mechanik montiert**: Referenzfahrt, dann den Winkel ueber
    den ganzen Bereich fahren und den Geber gegen den Schrittzaehler
    vergleichen. Abweichung unter 0,5 Grad, sonst rutscht das
    Schneckenrad.
11. **Dauerlauf 30 min**: Temperatur am Waagengehaeuse und
    Nullpunktdrift der Zellen notieren (Abnahme S9 in `Montage.md`,
    Grenze 5 mN in 10 min).

## 9. Was dieses Schema offen laesst

- **Stromeinstellung der TMC2209** (Potentiometer oder VREF): wird am
  Geraet eingestellt, Zielwert 0,3 A bzw. 0,5 A je Phase (ANNAHME 44). Die Zahl
  steht auf der Messliste, weil sie vom Motor abhaengt, den es dann
  wirklich gibt.
- **UART der Treiber**: verdrahtet, nicht benutzt
  (`firmware/README.md`, Abschnitt 4).
- **Ersatz des Steckernetzteils** durch den 24-V-Zweig des
  Ventilatorkastens: ausdruecklich **nicht** vorgesehen. Der Ventilator
  bleibt elektrisch getrennt, und der Messknoten soll ohne laufenden
  Ventilator arbeiten koennen (Kalibrierung, Nullpunkt, Einweisung).
- **Gehaeuse des Knotens**: offene Lochrasterplatine auf Abstandsbolzen
  in einer gedruckten Wanne. Kein Bauteil, das noetiger waere als die
  Teile, die noch fehlen.

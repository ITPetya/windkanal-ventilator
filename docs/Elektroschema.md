# Elektroschema Steuerkasten, Stufe 1 (Rev. 6, Rev. 9: Variante Plug and Play)

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Es gibt zwei Varianten der Stromversorgung:

- **Budget** (Abschnitte 1–7): Netzteil LRS-350-24 im Steuerkasten 22, 230 V im
  Gerät, Berührungsschutz 28. Verdrahtung nur durch oder mit Abnahme einer
  Elektrofachkraft. Diese Variante bleibt unverändert.
- **Plug and Play** (Abschnitt 8, Rev. 9): fertiges 24-V-Tischnetzteil
  Mean Well GST280A24 außerhalb des Geräts, Steuerkasten 40 ohne 230 V.
  Gleiche Elektronik, gleicher Deckel 23 mit Display.

Verdrahtung im Steuerkasten (22) neben dem Ventilator: Kaltgeraete-
Einbaustecker mit Schalter und Sicherung, Netzteil Mean Well LRS-350-24,
DC/DC-Wandler, ESP32 auf seiner Lochrasterplatine 40 x 60, Steckverbinder zum Ventilator
(XT60 und GX16-8 in der Rueckwand). Mechanische Lage: `scripts/_sockel.py`,
Teile 21-30 und 33 (Not-Aus-Platte, Rev. 6). Parameter: `params/parameters.py` (`KASTEN`, `PSU`, `INLET`,
`HOOD`, `CTRL`, `CONN`, `ELECTRICS`, `NOTAUS`).
Datenblaetter: Mean Well LRS-350-SPEC (Stand 2025-09-12) und
Installationsanleitung "Enclosed Type".

Dieses Schema ersetzt den Rev.-4-Stand mit Netzteil GST360, Leistungs-
relais und Not-Aus am Geraet. **Stufe 2** (Strommessung INA226 mit Shunt,
Sensoren Hall/ADXL345/DS18B20) ist mechanisch vorbereitet (Platz,
Befestigungspunkte, freie Pins der GX16-8), aber nicht bestueckt.

> **230-V-Verdrahtung nur durch eine Elektrofachkraft oder unter ihrer
> Abnahme.** Vor dem ersten Einschalten: Wahlschalter 115/230 V am Netzteil
> auf **230 V** stellen (Aufkleber neben dem Einbaustecker und auf dem Kastendeckel). Bei Stellung 115 V an 230 V
> wird das Netzteil zerstoert.

---

## 1. Uebersicht

```
 Wandsteckdose 230 V
    |
 Schuko-Verlaengerung 3G1,5 mm2 (<= 5 m, Kabeltrommel ganz abgewickelt, keine Mehrfachsteckdosen-Kaskade)
    |
 [S0] Not-Aus-Zwischenstecker (Schuko, rastend, Wiederanlaufschutz)
    |   Rev. 6: fest am Geraet auf der Not-Aus-Platte (33) an der Bedienseite;
    |   230 V nur im Gehaeuse des Not-Aus, Zuleitung und Kaltgeraetekabel an der Platte zugentlastet
    |
 Kaltgeraetekabel 3G1,0 mm2 (Schuko -> C13), um die hintere Kastenecke zum C14
    |
 [X0] C14-Einbaustecker mit 2-pol. Netzschalter S1 und Sicherungslade F1 (T 5 A H, 5 x 20)
    |  L (braun) ---- 1,0 mm2 ---- Klemme 1  AC/L  \
    |  N (blau)  ---- 1,0 mm2 ---- Klemme 2  AC/N   |  unter der Haube 28 (IP2X)
    |  PE (gn-ge) --- 1,0 mm2 ---- Klemme 3  FG    /   FG = Netzteilgehaeuse
    |
 [G1] Mean Well LRS-350-24  (Wahlschalter 115/230 V -> 230 V!)
    |  Klemme 9 +V -- AWG 12 rot ------------------------------- [X2] XT60 (+)  Rueckwand 
    |  Klemme 4 -V -- AWG 12 schwarz --------------------------- [X2] XT60 (-)        |
    |                                                                                 | Motorleitung 12 AWG
    |  Klemme 8 +V -- 0,5 mm2 -- [F2] 2 A --+                                         v
    |  Klemme 5 -V -- 0,5 mm2 --------------|--+                              BULLET 4108-320
    |                                       |  |                              (Motor + Regler)
    |                                  [U1] DC/DC 24 -> 5 V                           ^
    |                                       |  |                                      | Puls + GND
    |                                  5 V -+  +- GND                                 |
    |                                       |  |                                      |
    |                                 [A1] Lochraster: ESP32-DevKit 5V/GND            |
    |                                       GPIO25 --[R1 330 Ohm]-- [X3] GX16-8 Pin 1 --+
    |                                       GND -------------------- [X3] GX16-8 Pin 2
    |
 USB (Micro-USB am DevKit) durch die Vorderwand, ohne Demontage erreichbar
```

Bezeichnungen: S = Schalter, F = Sicherung, G = Netzteil, U = Wandler,
A = Baugruppe, X = Steckverbinder, R = Widerstand.

**Not-Aus.** Rev. 6: Der Zwischenstecker haengt nicht mehr an der
Wandsteckdose, sondern ist auf die Not-Aus-Platte (33) geschraubt, die
werkzeuglos am Steuerkasten verrastet ist (Montageanleitung 29a-29c). Er
sitzt damit immer direkt am Bedienplatz. Die Verlaengerung zur
Wandsteckdose liegt **vor** dem Not-Aus: Ziehen am Verlaengerungskabel
zieht an der Zugentlastung der Platte, nicht am Not-Aus.
Der Not-Aus-Zwischenstecker trennt das ganze Geraet vom Netz
(Netzteil, Steuerung, Motor). Der Motor trudelt aus (Haltezeit des
Netzteils typ. 16 ms bei 230 V). Der Zwischenstecker muss einen
**Wiederanlaufschutz** haben: Nach Netzausfall oder Entriegeln schaltet
er erst nach erneutem Druck auf "Ein" ein. Zusaetzlich muss die Firmware
nach dem Einschalten im Zustand "gesperrt" starten, der Motor laeuft
erst nach einer Freigabe in der Oberflaeche (Abschnitt 7).

---

## 2. Netzteil LRS-350-24 (Datenblatt)

| Groesse | Wert |
|---|---|
| Ausgang | 24 V, 14,6 A, 350,4 W; einstellbar 21,6-28,8 V |
| Eingang | 90-132 / 180-264 VAC **per Wahlschalter**, 47-63 Hz |
| Eingangsstrom (Volllast, typ.) | 3,4 A bei 230 VAC (6,8 A bei 115 VAC) |
| Einschaltstrom (Kaltstart, typ.) | 60 A bei 230 VAC |
| Ableitstrom | < 2 mA bei 240 VAC |
| Wirkungsgrad (24 V, typ.) | 88 % |
| Ueberlast | 110-140 % -> Hiccup; Spitzenlast 150 % fuer max. 1 s |
| Kuehlung | **eingebauter Luefter**, temperaturgesteuert (an >= 50 °C, aus <= 40 °C); Luftrichtung laut Zeichnung von oben (Luftergitter) durch das Gehaeuse |
| Derating (waagerecht) | 100 % bis 50 °C, 60 % bei 70 °C |
| Klemmen | 1 AC/L, 2 AC/N, 3 FG, 4-6 -V, 7-9 +V; Schraube M3,5, 0,78-0,98 N·m (8-10 kgf·cm, Installationsanleitung) |
| Befestigung | Boden 4 x M4, Einschraubtiefe max. 3 mm; Seiten je 4 x M4, max. 5 mm |
| Masse | 215 x 115 x 30 mm, 0,76 kg |

Nicht im Datenblatt (ANNAHME, am Geraet pruefen): genaue Lage des
115/230-V-Schalters (Seitenansicht: Fenster in der Laengsseite),
Belastbarkeit einer einzelnen Klemme (Barriereklemme 9,5 mm Raster,
typ. >= 20 A), Dauer der Einschaltstromspitze (hier 3 ms).

**Leistungsbedarf:** Auslegungspunkt 147 W elektrisch, bei Ueberdrehzahl
255 W (Bericht Abschnitt 3); das Netzteil laeuft mit 42-73 % Last.

---

## 3. Sicherungen

| Pos | Ort | Wert | Bemessung |
|---|---|---|---|
| F1 | Sicherungslade im C14-Einbaustecker | **T 5 A H 250 V, 5 x 20 mm, Keramik** (+ Ersatz) | Nennstrom >= 1,25 x 3,4 A = 4,25 A, mit Minderung 0,9 fuer ca. 40 °C im Sockel: 4,5 A ✓. Einschaltstoss 60 A, 3 ms: I²t ≈ 60² x 0,003 / 2 = 5,4 A²s <= 0,3 x 40 A²s (Schmelzintegral T5A, ANNAHME - Herstellertabelle pruefen) ✓. Traege Sicherung, weil der Einschaltstoss sonst ausloest. Ausschaltvermoegen H (1500 A) fuer die Netzseite. |
| F2 | Inline-Halter in der DC/DC-Zuleitung | **Mini-Flachsicherung 2 A** | Die DC/DC-Zuleitung (0,5 mm²) ist duenner als die Hauptleitung; das Netzteil liefert im Kurzschluss bis 140 % = 20 A. 2 A > Eingangsstrom des Wandlers (5 V x 1 A / 0,85 / 24 V = 0,25 A) und < Belastbarkeit 0,5 mm². |
| - | Hauptleitung AWG 12 | keine Schmelzsicherung | Das Netzteil begrenzt selbst: Ueberlast 110-140 % = max. 20,4 A dauernd (Hiccup), 21,9 A fuer max. 1 s. AWG 12 ist laut Mean Well Installationsanleitung fuer 16-25 A ausgelegt, XT60 fuer 30 A. |
| - | Netzteil intern | Eingangssicherung (Wert nicht im Datenblatt) | - |

---

## 4. Leitungen und Querschnitte

| Strecke | Strom | Leitung | Querschnitt | Enden |
|---|---|---|---|---|
| Wandsteckdose -> Not-Aus (Rev. 6: Verlaengerung) | <= 3,4 A | Schuko-Verlaengerung H05VV-F 3G1,5, <= 5 m (fertig) | 1,5 mm² | Schuko / Schuko-Kupplung |
| Not-Aus -> C14 | <= 3,4 A | Kaltgeraetekabel H05VV-F 3G1,0 (fertig) | 1,0 mm² | Schuko / C13 |
| C14 -> Netzteil L, N | <= 3,4 A | H07V-K braun / blau | **1,0 mm²** | vollisolierte Flachsteckhuelsen 4,8 x 0,8 / isolierte Gabelkabelschuhe M3,5 |
| C14 PE -> Netzteil FG | Schutzleiter | H07V-K gruen-gelb | **1,0 mm²** (= Zuleitung) | vollisolierte Flachsteckhuelse / Gabelkabelschuh M3,5 |
| Netzteil +V (9), -V (4) -> XT60 | <= 14,6 A (max. 20,4 A Begrenzung) | Silikonlitze rot / schwarz | **AWG 12 (3,3 mm²)** | Gabelkabelschuh M3,5 fuer 4-6 mm² / XT60 geloetet |
| XT60 -> Motor | <= 14,6 A | Silikon 12 AWG (am Motor, 600 mm) | 3,3 mm² | XT60 |
| Netzteil +V (8), -V (5) -> F2 -> DC/DC | < 0,3 A | LiYY | 0,5 mm² | Gabelkabelschuh M3,5 / Schraubklemme |
| DC/DC -> Lochraster (5 V, GND) | < 0,5 A | LiYY | 0,5 mm² | Schraubklemme 5 mm |
| ESP32 GPIO25 -> 330 Ohm -> GX16, GND | Signal | LiYY 2 x 0,25 verdrillt | 0,25 mm² | Loetkelch GX16 |
| GX16 -> Regler (Puls, GND) | Signal | LiYY 2 x 0,25 / Servokabel | 0,25 mm² | GX16-Kabelstecker |
| Reserve Stufe 2: Sensoren | Signal | LiYCY 8 x 0,25 geschirmt | 0,25 mm² | GX16-8 Pins 3-8 |

Spannungsfall bei 14,6 A: 2 x 0,25 m AWG 12 = 0,04 V; Motorleitung
2 x 0,6 m = 0,09 V; zusammen < 1 % von 24 V.

**Verlegung und Trennung**
- **230 V** (L, N, PE) liegt nur unter der Haube 28 in der hinteren
  Ecke an der Ventilatorseite: vom Einbaustecker (liegend in der
  Rueckwand) 15-20 mm nach vorn, dann im Bogen (Radius >= 8 mm, ohne
  Knick) zu den Klemmen 1-3. Die Innenwand der Haube sitzt in der
  Barriere zwischen Klemme 3 und 4. Zugentlastung: Kabelbinder an der
  Bruecke im Boden hinter dem Einbaustecker. Die Haube hat nur oben
  Schlitze (3 mm, IP2X).
- **SELV** (24 V, 5 V, Signal) verlaesst das Netzteil an den Klemmen 4-9
  vor der Haube. AWG 12 laeuft im Kabelkanal 25 Nr. 2 **oben auf der
  Haube** zur XT60 in der Rueckwand (Kabelbinder am Kanalende). Die
  DC/DC-Zuleitung laeuft frei im Steuerraum zur Mulde (Kabelbinder an der
  Bruecke), die Signale im Bodenkanal 25 Nr. 1 vom Lochraster zur GX16-8.
- 230-V- und SELV-Leitungen werden nicht zusammen gefuehrt; die Haube
  trennt sie raeumlich.
- Vom Kasten zum Ventilator: Kanaele 25 Nr. 3/4 auf dem Kastendeckel,
  dann je eine lose Schlaufe zu den Zugentlastungen 27 am
  Ventilatortraeger (Motor und Signal getrennt). Die Schlaufe darf die
  Schwingungsentkopplung nicht ueberbruecken.
- Abnehmen ohne Werkzeug: nur GX16-8 und XT60 ziehen, dann den Kasten
  nach Loesen des Rastarms von der Fussplatte abziehen.

### 4.1 Belegung GX16-8 (X3), Stufe 1 und Stufe 2

Eine 8-polige Buchse fuer alle Signale; die Motorleistung geht nur ueber
die XT60. GPIO fuer den klassischen ESP32 (esp32dev), Pull-ups auf dem
Lochraster.

| Pin | Stufe 1 | Stufe 2 | ESP32 | Beschaltung |
|---|---|---|---|---|
| 1 | Regler-Puls | Regler-Puls | GPIO25 | 330 Ohm in Reihe |
| 2 | GND Regler | GND Regler | GND | - |
| 3 | frei | +3,3 V Sensoren | 3V3 | aus dem DevKit, max. 50 mA |
| 4 | frei | I2C SDA (ADXL345) | GPIO21 | 4,7 kOhm Pull-up, 100 kHz (Leitung ca. 0,6 m) |
| 5 | frei | I2C SCL (ADXL345) | GPIO22 | 4,7 kOhm Pull-up |
| 6 | frei | Hall (Drehzahl) | GPIO34 | 10 kOhm Pull-up (nur Eingang) |
| 7 | frei | DS18B20 (1-Wire) | GPIO27 | 4,7 kOhm Pull-up |
| 8 | frei | GND Sensoren, Schirm | GND | Schirm nur kastenseitig auflegen |

Der INA226 mit Shunt sitzt in Stufe 2 im Kasten (Mulde und Shunt-Augen im
Steuerraum) und haengt am selben I2C-Bus. Er braucht keinen Pin der
GX16-8. ANNAHME: Der ADXL345 laeuft in Stufe 2 ueber I2C, nicht ueber SPI,
weil SPI nicht ueber die 8-polige Buchse reicht. Die Abtastrate sinkt
dadurch auf ca. 800 Hz; das reicht fuer die 1. bis 3. Drehordnung
(92-275 Hz).

---

## 5. Steckverbinder und Bauteile

| Pos | Teil | Typ / Wert |
|---|---|---|
| S0 | Not-Aus-Zwischenstecker | Schuko 230 V / 16 A, Pilztaster rastend, **mit Wiederanlaufschutz** (Kaufteil; Rev. 6: auf der Not-Aus-Platte 33 am Geraet, 2x M3 x 12 Senkkopf von unten) |
| - | Netzkabel | Kaltgeraetekabel Schuko -> C13, 3G1,0 mm², ca. 2 m |
| X0 | Einbaustecker | IEC C14 mit 2-pol. Netzschalter und Sicherungslade 5 x 20 mm; Ausschnitt 47,2 x 27,5 (+0,2) mm, Frontrahmen 50 x 30,8 mm, Einbautiefe ca. 29,7 mm, Flachstecker 4,8 x 0,8 mm; liegend in der Rueckwand, Wanddicke am Ausschnitt `INLET["panel_t"]` (Pruefteil 30) |
| F1 | Geraetesicherung | T 5 A H 250 V, 5 x 20 mm (2 Stueck: eingesetzt + Ersatz) |
| G1 | Netzteil | Mean Well LRS-350-24 |
| F2 | DC/DC-Sicherung | Mini-Flachsicherung 2 A + Inline-Halter 0,5-1 mm² |
| U1 | DC/DC | Step-down 24 -> 5 V, der vorhandene (Rev. 10 gemessen: Platine 24 x 43, Ausleger mit 2 Loechern M3 im Abstand 47; Hoehe ANNAHME 15 mm), auf 2 Augen mit Gewindeeinsatz |
| A1 | Steuerung | ESP32 auf Lochrasterplatine 40 x 60 mm geloetet (Rev. 10 gemessen; Loecher 34 x 54, USB an einer 40-mm-Seite); darauf R1 330 Ohm, Schraubklemmen 5 mm (5 V, GND, Signal) und Wannenstecker 2 x 7 (gewinkelt) fuer das Display |
| X5 | Display | Modul "4.0 TFT SPI 480X320 V1.1" (Stiftleiste 1 x 14: T_IRQ, T_DO, T_DIN, T_CS, T_CLK, SDO(MISO), LED, SCK, SDI(MOSI), DC/RS, RESET, CS, GND, VCC); Flachbandkabel 14-pol. zu A1 (Buchsengehaeuse 1 x 14 am Display, Pfostenbuchse 2 x 7 an A1). Hintergrundlicht ueber Transistor Q1 auf dem Modul, Touch-Controller XPT2046 auf dem Modul (Foto `docs/img/display_rueckseite.jpg`); Pinbelegung am ESP32 legt die Steuerungssoftware fest |
| X2 | XT60 Einbaubuchse | **Amass XT60BE-F bzw. XT60E-F** (female, Netzteilseite), Flansch mit **2 M3-Senkschrauben + Muttern** (Lieferumfang): von aussen durch Senkungen Ø3,1 / 90° auf Ø6,7, Muttern innen; Koerperausschnitt 16,2 x 8,4, Lochabstand 23 mm, Wand am Ausschnitt 2,5 mm - **ANNAHME**, nach Lieferung messen (`CONN["xt60"]`, README "Kaufteile vermessen"). Litzen vor dem Einbau anloeten |
| X3 | GX16-8 | Einbaubuchse in der Rueckwand (Rev. 10 gemessen, bis Rev. 9 als GX12 gefuehrt), Belegung Abschnitt 4.1 (Stufe 1: Pin 1 Puls, Pin 2 GND); D-Loch Ø16,7 mit Abflachung 14,7 (Verdrehsicherung), Wand 2,5 mm (max. 4,0 mm) |
| - | Kleinteile | vollisolierte Flachsteckhuelsen 4,8 (3), isolierte Gabelkabelschuhe M3,5 fuer 0,5-1,5 mm² (5) und 4-6 mm² (2), Kabelbinder, Schrumpfschlauch, Aufkleber "230 V" und "Netzteil auf 230 V stellen" |

---

## 6. Pruefung vor dem ersten Einschalten (Elektrofachkraft)

1. Sichtpruefung: Wahlschalter am Netzteil auf **230 V**. Haube 28
   montiert, keine blanken Leiter ausserhalb der Haube, Klemmen 1-3
   angezogen (0,8-1,0 N·m).
2. Schutzleiter: Durchgang PE-Kontakt des Kaltgeraetekabels ->
   Netzteilgehaeuse < 0,3 Ohm (DIN VDE 0701-0702). Rev. 6: zusaetzlich
   vom Schuko-Stecker der Verlaengerung durch Not-Aus und Kaltgeraetekabel
   messen (ganze Zuleitung). Not-Aus-Gehaeuse unbeschaedigt, Schrauben
   von unten beruehren keine Leiter (nur in die vorgesehenen
   Befestigungsloecher).
3. Isolationswiderstand L+N gegen PE bei 500 V DC: >= 1 MOhm (Netzteil
   laut Datenblatt >= 100 MOhm).
4. Ableitstrom (Ersatzableitstrom oder Differenzstrom) <= 3,5 mA
   (Datenblatt < 2 mA).
5. Ohne Motor einschalten: 24,0 V an der XT60, 5,0 V am ESP32;
   Netzschalter und Not-Aus-Zwischenstecker trennen beide.
6. Not-Aus-Zwischenstecker druecken und entriegeln: das Geraet bleibt
   aus, bis am Zwischenstecker eingeschaltet wird; danach startet die
   Firmware gesperrt, der Motor laeuft nicht von selbst an.
7. Mit Motor (Laufrad, Gitter, Containment montiert): bei 20 % Drehzahl
   Not-Aus druecken - Motor trudelt aus.
8. Dauerlauf 30 min bei Auslegungsdrehzahl, dann Temperatur am
   Netzteilgehaeuse und am ESP32 messen (Netzteil <= 60 °C Gehaeuse,
   Luft am ESP32 <= 45 °C).

---

## 7. Anpassungen in der Firmware (`firmware/`)

Die Firmware wird getrennt entwickelt (`firmware/`) und ist in
diesem Stand **nicht** geaendert. Der Rev.-4-Stand (Relais, Not-Aus-
Meldung) ist mit diesem Nachtrag hinfaellig. Noetig sind:

| Datei | Aenderung |
|---|---|
| `firmware/platformio.ini` | Board **klassischer ESP32** statt ESP32-S3: `board = esp32dev` (DevKitC V4). Flash des Moduls pruefen: bei 4 MB (WROOM-32E N4) eine eigene Partitionstabelle mit 2 OTA-Slots je ca. 1,5 MB + LittleFS ca. 0,9 MB statt `partitions_16mb.csv`; bei WROVER-E N8R8/N16R8 die Tabelle passend waehlen |
| `firmware/src/hal/Pins.h` | Belegung fuer den klassischen ESP32 (Vorschlag, frei von Strapping- und Flash-Pins, GPIO16/17 frei fuer WROVER-PSRAM): `ESC_PWM = 25`, `HALL = 34` (nur Eingang, Pull-up extern), `I2C_SDA = 21`, `I2C_SCL = 22`, `INA_ALERT = 36`, `SPI_MOSI = 23`, `SPI_SCLK = 18`, `SPI_MISO = 19`, `ADXL_CS = 5`, `ADXL_INT1 = 35`, `ONEWIRE = 4`, `ESTOP_SENSE = -1`, `ESTOP_SENSE_ENABLED = false`, `BUZZER = 26`, `LED_RGB = -1` (DevKitC hat keine RGB-LED) |
| `firmware/src/hal/*` | Keine Relais- oder Not-Aus-Logik (die Rev.-4-Vorschlaege `RELAY_EN`, `RELAY_STUCK` entfallen). USB ist eine UART-Bruecke (CP2102/CH340), kein natives USB-CDC |
| `firmware/lib/core/SafetySupervisor.*` | Nach jedem Einschalten im Zustand GESPERRT starten, ESC-Signal 1000 µs (Leerlauf); Motorstart nur nach Freigabe in der Oberflaeche (Wiederanlaufschutz in der Firmware zusaetzlich zum Zwischenstecker) |
| `firmware/src/hal/Ina226.*`, Sensoren | Stufe 1 ohne INA226 und ohne Sensoren: fehlende Bausteine duerfen keinen Fehler ausloesen, der eine Freigabe verhindert (Schalter "Stufe 1" in der Konfiguration) |
| `docs/Steuerung-API.md` | Felder fuer Strom/Spannung, Vibration und Temperatur in Stufe 1 als "nicht verfuegbar" kennzeichnen |

`docs/Steuerung-Hardware.md` Abschnitt 1 ist auf diesen Stand gebracht;
die Pinbelegung dort (Abschnitt 2) beschreibt noch den ESP32-S3 und wird
mit der Firmware-Umstellung ersetzt.

---

## 8. Variante Plug and Play (Rev. 9): externes 24-V-Tischnetzteil

Ziel: Nachbau ohne Arbeiten an 230 V. Die gesamte Netzspannung bleibt in einem
fertigen, CE-gekennzeichneten Tischnetzteil (Schutzklasse I). Im Gerät gibt es nur
noch 24 V. Rechnung: `scripts/_plugplay.py`, Berechnungen Kap. 11, Prüfskript 13c.

### 8.1 Übersicht

```
 Wandsteckdose 230 V
    |
 Schuko-Verlaengerung 3G1,5 mm2 (<= 5 m)
    |
 [S0] Not-Aus-Zwischenstecker (Schuko, rastend, Wiederanlaufschutz), auf Not-Aus-Platte 33 (unveraendert)
    |
 Kaltgeraetekabel 3G1,0 mm2 (Schuko -> C13)
    |
 [G2] Tischnetzteil Mean Well GST280A24-C6P (230 V -> 24 V / 11,67 A, Schutzklasse I, -V am Schutzleiter)
    |  Ausgangskabel 1 m, 4 x 16 AWG, Stecker Molex Mini-Fit Jr. 39-01-2060 (Pin 1-3 +V, Pin 4-6 -V)
    |
 [X1] Einbau-Stecker Molex Mini-Fit Jr. 39-01-2066 in der Rueckwand von Steuerkasten 40 (an der Stelle des C14)
    |  +V: 3 x 16 AWG ---- [K1] Hebelklemme 5-fach --- AWG 14 --- [F3] Flachsicherung 15 A (Inline-Halter)
    |                                                                 |
    |                                                         [K2] Hebelklemme 3-fach
    |                                                           |                 |
    |                                                  AWG 14 -> [X2] XT60 (+)    0,5 mm2 -> [F2] 2 A -> [U1] DC/DC (+)
    |  -V: 3 x 16 AWG ---- [K3] Hebelklemme 5-fach --- AWG 14 -> [X2] XT60 (-)
    |                                              --- 0,5 mm2 -> [U1] DC/DC (-)
    |
 Ab hier wie Budget-Variante: DC/DC 24 -> 5 V, ESP32-Platine 40 x 60, Display im Deckel 23,
 GX16-8 (Signale), XT60 -> Motor BULLET 4108-320 (Regler integriert)
```

**Not-Aus.** Der Not-Aus-Zwischenstecker trennt das Tischnetzteil vom Netz. Die
Ausgangsspannung fällt nach der Haltezeit (typ. 16 ms) ab, der Motor trudelt aus.
Wiederanlauf: Zwischenstecker mit Wiederanlaufschutz, und die Firmware startet
gesperrt (wie Abschnitt 1). Das Tischnetzteil braucht nach dem Einschalten bis zu
2 s, bis die Spannung steht. Die Not-Aus-Platte 33 rastet unverändert an Kasten 40,
der den gleichen Nutblock hat.

### 8.2 Netzteilauswahl

Geprüft wurden Mean Well GST220A24 und GST280A24 (Datenblätter GST220A-SPEC
2024-10-30, GST280A-SPEC 2026-04-03).

| | GST220A24-R7B | **GST280A24-C6P** |
|---|---|---|
| Ausgang | 24 V, 9,2 A, 221 W | 24 V, 11,67 A, 280 W |
| Last Nennpunkt (150,6 W Motor + 3 W Elektronik) | 69 % | **55 %** |
| Last bei pessimistischem Wirkungsgrad (196 + 3 W) | 90 % | **71 %** |
| Last Probelauf 1,2 n (260 + 3 W) | **119 %: geht nicht** | **94 %** |
| Schutz | Überlast 105–135 % Hiccup, Überspannung, Übertemperatur, Kurzschluss | dasselbe |
| Eingang | C14, 85–264 VAC, 2 A / 230 V | C14, 85–264 VAC, 1,5 A / 230 V; Einschaltstrom max. 95 A (Kaltstart) |
| Ableitstrom | 0,75 mA | 1,5 mA |
| Normen | EN 62368-1, EN 55032 Klasse B, CE | dasselbe |
| Kühlung | lüfterlos, Volllast bis ca. 40 °C | lüfterlos, Volllast bis ca. 40 °C (Kurve, ANNAHME abgelesen) |
| Ausgangsstecker | 4-pol. Mini-DIN KYCON KPPX-4P (7,5 A je Kontakt, 2 Kontakte je Pol) | Mini-Fit Jr. 6-pol. (3 Kontakte je Pol) |
| Maße, Gewicht | 210 x 85 x 46 mm, 1,1 kg | 220 x 95 x 46 mm, 1,25 kg |
| Preis (Distributoren DE, 12/2026) | ca. 79–89 € netto | ca. 97 € netto / 116 € brutto |

**Gewählt: Mean Well GST280A24-C6P.**

- Reserve im Dauerbetrieb: 55 % Last im Nennpunkt, 71 % bei pessimistischem
  Wirkungsgrad. Ein lüfterloses Netzteil bleibt so kühl.
- Nur das GST280 schafft den Probelauf mit 1,2-facher Drehzahl (Containment-
  Nachweis, 263 W). Das GST220 ginge dabei in die Überlastabschaltung (Hiccup).
- Anlaufstrom: Der Motor läuft mit der Rampe der Firmware an. Ein Stromstoß beim
  Anlauf liegt deshalb unter dem Dauerstrom bei Nenndrehzahl. Den Ladestrom der
  Reglerkondensatoren begrenzt die Anstiegszeit des Netzteils. Der netzseitige
  Einschaltstrom (max. 95 A, Kaltstart) ist für Not-Aus-Zwischenstecker und einen
  Leitungsschutzschalter B16 unkritisch.
- Schutzschaltungen eingebaut (Überlast, Überspannung, Übertemperatur), CE nach
  EN 62368-1, Schutzklasse I mit C14-Eingang, erhältlich bei den großen
  Elektronik-Distributoren in Deutschland.

### 8.3 Ausgangsstecker, Einbau-Stecker und Sicherung F3

- **Stecker am Netzteilkabel:** Molex Mini-Fit Jr. 39-01-2060 (Buchsengehäuse,
  6-polig). Pin 1–3 +V, Pin 4–6 −V; je Pol 3 Kontakte und 2 Adern 16 AWG.
- **Einbau-Stecker:** Molex Mini-Fit Jr. **39-01-2066**: Steckergehäuse 6-polig
  mit Rastohren für die Wandmontage, UL94 V-0. Dazu 6 Stiftkontakte für 16 AWG
  (Crimp; Typ zum Gehäuse passend bestellen). Belastbarkeit: Molex gibt für
  Mini-Fit Jr. bis 9 A je Kontakt an (2–3 Kontakte); hier ist mit 8 A je Kontakt
  bei 6 Kontakten gerechnet (ANNAHME). Je Pol sind das 24 A, bei 11,3 A Höchststrom.
  Ausschnitt 13,9 x 10,0 mm, Wand am Ausschnitt 1,6 mm (beides ANNAHME, nach
  Lieferung messen: README „Kaufteile vermessen“).
- **Warum der Mini-Fit-Stecker statt eines Hohlsteckers?** Hohlstecker 5,5/2,1
  sind meist nur bis 5–8 A belastbar. Der 4-polige Mini-DIN des GST220 hat 7,5 A je
  Kontakt; das reicht dort, aber das GST220 reicht für den Probelauf nicht.
- **Sicherung F3:** Kfz-Flachsicherung **ATO 15 A** (32 V) im wasserdichten
  Inline-Halter mit 2,5-mm²-Litze, im 24-V-Zweig direkt hinter dem Einbau-Stecker.
  Begründung:
  1. Das Netzteil ist mit 280 W keine leistungsbegrenzte Quelle. Seine
     Überlastabschaltung (105–135 %, Hiccup) schützt das Netzteil, nicht die
     Leitungen im Gerät. Im Hiccup speist es einen Kurzschluss außerdem
     periodisch weiter.
  2. F3 legt den höchsten Strom im Kasten fest, **unabhängig von der Quelle**:
     anderes Netzteil, Labornetzgerät, Akku oder das LRS-350 (bis 20 A).
  3. Bemessung: 1,25 x 11,3 A = 14,1 A ≤ **15 A** ≤ min(24 A Kontakte,
     20 A Netzteilkabel, 25 A Litze). Die Flachsicherung ist träge genug für den
     Rampenanlauf.
- **F2** (2 A, DC/DC-Zweig) bleibt wie in der Budget-Variante.

### 8.4 Leitungen, Spannungsfall, Erwärmung

| Strecke | Strom (Nennpunkt / 1,2 n) | Leitung |
|---|---|---|
| Netzteil -> Einbau-Stecker | 6,6 / 11,3 A | Netzteilkabel 1 m, 2 x 16 AWG je Pol (1,31 mm²) |
| Einbau-Stecker -> Hebelklemmen | dto. | 3 x 16 AWG je Pol, 0,1 m (Crimp) |
| Hebelklemme -> F3 -> Hebelklemme -> XT60 | dto. | Silikonlitze AWG 14 (2,08 mm²), 2 x 0,3 m |
| -> DC/DC | < 0,3 A | 0,5 mm² über F2 2 A |

- **Spannungsfall** Netzteil bis XT60: 0,035 Ω x 11,3 A = 0,40 V (1,7 %) bei
  1,2 n, 0,23 V im Nennpunkt. Mit der Toleranz des Netzteils (−3 %) bleiben am
  XT60 22,9 V. Das reicht für 6844 1/min ≥ 6600 1/min (1,2 n).
- **Erwärmung im Kasten 40:** kein Netzteil und kein Lüfter im Kasten. Wärme
  entsteht nur in Steuerung, Display und Leitungen: 4,0 W im Nennpunkt, 4,6 W bei
  pessimistischem Wirkungsgrad. Die Schlitze im Boden (Zuluft), in der Rückwand
  und im Deckel (Abluft) führen das allein durch Auftrieb ab: Kasten +18 K,
  Display 53 °C ≤ 60 °C. Probelauf 1,2 n (kurz): +21 K, Display 56 °C.
- **Zum Vergleich Budget-Variante:** Netzteilverluste ca. 21 W im Kasten,
  gekühlt vom Netzteillüfter (Abschnitt 2), Kasten +10 bis +17 K.
- Das Tischnetzteil frei auf den Tisch legen, nicht abdecken, nicht in den Luftstrom
  des Austritts legen.

### 8.5 Teileliste Plug and Play (statt LRS, C14, Haube 28, F1)

| Pos | Teil | Typ |
|---|---|---|
| G2 | Tischnetzteil | Mean Well **GST280A24-C6P** |
| – | Netzkabel | Kaltgerätekabel Schuko -> C13, 3G1,0 mm², ca. 2 m |
| X1 | Einbau-Stecker | Molex Mini-Fit Jr. 39-01-2066 + 6 Stiftkontakte 16 AWG |
| F3 | 24-V-Sicherung | Kfz-Flachsicherung ATO 15 A + 1 Ersatz, Inline-Halter 2,5 mm² wasserdicht |
| K1–K3 | Hebelklemmen | WAGO 221-415 (2 x), 221-413 (1 x), 4 mm², 32 A |
| – | Litze | Silikonlitze AWG 14 rot/schwarz je 0,5 m |
| S0 | Not-Aus-Zwischenstecker | wie Budget-Variante (Platte 33) |
| 40 | Steuerkasten 24 V | Druckteil statt 22; Teil 28 entfällt |

### 8.6 Prüfung vor dem ersten Einschalten

Es wird nichts an 230 V verdrahtet. Daher ist keine Elektrofachkraft nötig; das
Tischnetzteil ist ein fertiges Gerät.

1. Sichtprüfung: Polarität am Einbau-Stecker (Pin 1–3 +V, rot; Pin 4–6 −V,
   schwarz), Crimps fest, F3 eingesetzt, keine blanke Litze.
2. Ohne Motor einschalten: 24 V (23,3–24,7 V) am XT60, 5,0 V am ESP32.
3. Not-Aus drücken: Display und ESP32 gehen aus. Entriegeln: Das Gerät bleibt
   aus, bis am Zwischenstecker eingeschaltet wird; danach startet die Firmware
   gesperrt.
4. Mit Motor (Laufrad, Gitter, Containment): Rampe auf Nenndrehzahl. Spannung am
   XT60 unter Last ≥ 23 V.
5. Dauerlauf 30 min, danach Temperatur messen: Kasten innen ≤ 50 °C,
   Netzteilgehäuse ≤ 60 °C.

Hinweis: Beim GST280 ist −V mit dem Schutzleiter verbunden (Datenblatt). Masse
der Steuerung, USB-Masse des Laptops und Schutzleiter liegen damit auf gleichem
Potential. Das ist gewollt (PELV) und kein Fehler.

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
    |  Klemme 8 +V -- 0,5 mm2 -- [F2] 3 A --+                                         v
    |  Klemme 5 -V -- 0,5 mm2 --------------|--+                              BULLET 4108-320
    |                                       |  |                              (Motor + Regler)
    |                                  [U1] DC/DC 24 -> 5 V                           ^
    |                                       |  |                                      | Puls + GND
    |                                  5 V -+  +- GND                                 |
    |                                       |  |                                      |
    |                                 [A1] Lochraster: ESP32-DevKit 5V/GND            |
    |                                       GPIO25 --[R1 330 Ohm]-- [X3] GX16-8 Pin 1 --+
    |                                       GND -------------------- [X3] GX16-8 Pin 2
    |                                       3V3 + SPI/Touch/BL ------- [X4] Anzeige im Deckel
    |                                                                     (14-adrig, 3,3 V, Abschn. 9)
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
| F2 | Inline-Halter in der DC/DC-Zuleitung | **Mini-Flachsicherung 3 A** | Die DC/DC-Zuleitung (0,5 mm²) ist duenner als die Hauptleitung; das Netzteil liefert im Kurzschluss bis 140 % = 20 A. 3 A > Eingangsstrom des Wandlers (5 V x 2 A / 0,85 / 24 V = 0,49 A) und < Belastbarkeit 0,5 mm² (ca. 7 A frei verlegt). War 2 A bei einem 1-A-Wandler; mit der Anzeige ist U1 auf >= 2 A gewachsen, s. Abschnitt 9.7. |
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

### 4.2 Anzeige im Kastendeckel (X4)

Die Anzeige sitzt im Deckel, der Rest der Elektronik im Kasten.
Dazwischen ein **14-adriges Flachbandkabel (2 x 7)** mit Wannensteckern
an beiden Enden.

Die Anzeige wird mit **3,3 V** versorgt (Loetbruecke `J1` auf dem Modul
geschlossen) - **nicht mit 5 V**; 5 V an Ader 1 zerstoeren das Modul.

**Der vollstaendige Anschluss steht in Abschnitt 9** - Stiftleiste des
Moduls, Adapterplatine im Deckel, Aderbelegung und Wannenstecker auf
der ESP32-Platine. Er steht dort und nur dort; eine zweite Tabelle
hier waere die naechste, die niemand pflegt (vgl. Abschnitt 7).

---

### 4.3 Der INA226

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
| F2 | DC/DC-Sicherung | Mini-Flachsicherung **3 A** + Inline-Halter 0,5-1 mm² (war 2 A; mit Anzeige zu knapp) |
| U1 | DC/DC | Step-down 24 -> 5 V, **>= 2 A** gefordert - **verbaut ist noch der 1-A-Typ.** Solange das so ist, faehrt die Beleuchtung gedimmt (60 %, Grenze 70 %): 178 mA Mittel, bis 488 mA Spitze, s. Abschnitt 9.7. (ANNAHME Modul 43 x 21 x 14 mm, `CTRL["dcdc"]`) |
| A1 | Steuerung | ESP32 auf Lochrasterplatine 40 x 60 mm geloetet (Rev. 10 gemessen; Loecher 34 x 54, USB an einer 40-mm-Seite); darauf R1 330 Ohm, Schraubklemmen 5 mm (5 V, GND, Signal) und Wannenstecker 2 x 7 (gewinkelt) fuer das Display |
| X2 | XT60 Einbaubuchse | **Amass XT60BE-F bzw. XT60E-F** (female, Netzteilseite), Flansch mit **2 M3-Senkschrauben + Muttern** (Lieferumfang): von aussen durch Senkungen Ø3,1 / 90° auf Ø6,7, Muttern innen; Koerperausschnitt 16,2 x 8,4, Lochabstand 23 mm, Wand am Ausschnitt 2,5 mm - **ANNAHME**, nach Lieferung messen (`CONN["xt60"]`, README "Kaufteile vermessen"). Litzen vor dem Einbau anloeten |
| X3 | GX16-8 | Einbaubuchse in der Rueckwand (Rev. 10 gemessen, bis Rev. 9 als GX12 gefuehrt), Belegung Abschnitt 4.1 (Stufe 1: Pin 1 Puls, Pin 2 GND); D-Loch Ø16,7 mit Abflachung 14,7 (Verdrehsicherung), Wand 2,5 mm (max. 4,0 mm) |
| X4 | Anzeige-Steckverbinder | Wannenstecker **2x7**, 2,54 mm, **mit Nase**, im Kasten; Gegenstueck Pfostenbuchse auf Flachbandkabel **14-adrig** 1,27 mm, ca. 150 mm (Belegung Abschnitt 9.5) |
| H1 | Anzeige | **"4.0 TFT SPI 480X320 V1.1"**, 480 x 320, SPI; Anzeigeflaeche 94,0 x 60,5 mm, 4 Bohrungen Ø3 auf 102,0 x 55,0 mm. Controller **ST7796S** (ANNAHME, ILI9486 wird ebenso erkannt), Touch **XPT2046**. Abschnitt 9.1 |
| A2 | Adapterplatine Deckel | Lochraster, Wannenstecker 2x7 + Buchsenleiste 14-polig, drei Draht-Bruecken (`T_CLK`/`T_DIN`/`T_DO`), Abschnitt 9.3 |
| C1 | Stuetzung Anzeige | 220 µF / 10 V, **im Deckel auf der Adapterplatine, dicht an der Stiftleiste** |
| R2 | Pull-up Touch-IRQ | 10 kOhm gegen 3,3 V, **im Kasten** (GPIO39 hat keinen internen; warum nicht im Deckel: Abschnitt 9.4) |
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

## 7. Stand der Firmware zu diesem Dokument

> ### ⚠ Hier stand ein Arbeitszettel, der gefaehrlich falsch geworden war
>
> Dieser Abschnitt war eine Liste dessen, was beim Wechsel von
> ESP32-S3 auf den klassischen ESP32 in der Firmware zu tun sei -
> geschrieben, als die Firmware in einer anderen Arbeitssitzung lag.
> Alles davon ist laengst umgesetzt.
>
> Die Liste blieb trotzdem stehen und schlug dabei Pins vor, die
> heute anderes tun:
>
> | stand da | heute |
> |---|---|
> | `ADXL_CS = 5` | GPIO5 ist Strapping-Pin und bleibt frei; der ADXL345 haengt am **I2C** |
> | `ADXL_INT1 = 35` | GPIO35 ist der Eingang der **Schutzeinrichtungen** |
> | `ONEWIRE = 4` | 1-Wire liegt auf GPIO27. (GPIO4 trug danach die rote Leitung einer Zustands-LED - auch die ist inzwischen entfallen, s. 9.1; der Pin ist heute Reserve) |
> | `BUZZER = 26` | GPIO26 ist das **Chip-Select der Anzeige** |
>
> Zwei davon standen in einem Absatz weiter unten berichtigt, zwei
> nicht. Wer die Tabelle gelesen und den Absatz uebersehen haette,
> haette die Schutzkontakte auf den Beschleunigungsaufnehmer gelegt
> und den Summer auf die Anzeige.
>
> Entfernt bei der Veroeffentlichung. **Massgeblich fuer die
> Pinbelegung sind:**
>
> * `firmware/src/hal/Pins.h` - die Quelle, mit `static_assert`s gegen
>   Kollisionen
> * [Steuerung-Hardware.md](Steuerung-Hardware.md), Abschnitt 2 - die
>   lesbare Fassung davon
> * Abschnitt 4 dieses Dokuments - die Steckerbelegung
>
> Drei Stellen sind schon zwei zu viel. Eine vierte, die niemand
> pflegt, ist eine Falle.

Der Stand, auf den sich dieses Dokument bezieht:

| Thema | Stand |
|---|---|
| Board | `board = esp32dev` (DevKitC V4, WROOM-32, 4 MB) - **kein WROVER**, s. Steuerung-Hardware.md Abschnitt 2 |
| Umgebungen | `esp32_stufe1` (Vorgabe), `esp32_stufe2`, `esp32_display`, dazu `-ota` fuer das Update ueber WLAN |
| Partitionstabelle | `partitions_4mb.csv`: 2 x 1792 kB OTA + 384 kB LittleFS + 64 kB Absturzabbild |
| Not-Aus und Relais | **entfallen** - der Not-Aus ist der netzseitige Zwischenstecker, Abschnitt 4.6 |
| Temperaturfuehler | DS18B20 auf **GPIO27** |
| Beschleunigungsaufnehmer | ADXL345 am **I2C**, nicht am SPI |
| Wiederanlaufschutz | nach jedem Neustart gesperrt, ESC-Signal 1000 µs ab dem Start |
| Freigabe | in der Oberflaeche angefordert, **an der Anzeige bestaetigt** (Abschnitt 4.2) |
| Schutzeinrichtungen | optionaler Eingang **GPIO35**, Vorgabe abgeschaltet |
| Summer | nicht bestueckt (`BUZZER = -1`) |
| Zustands-LED | **entfaellt** - es gibt keine separate LED ("RGB" war das Farbdisplay). Die Statuszeile der Anzeige traegt die Farbe; GPIO4/13/14 sind Reserve |
| Anzeige | Modul "4.0 TFT SPI 480X320 V1.1", Touch XPT2046, Anschluss **Abschnitt 9** |
| Helligkeit | Vorgabe 60 %, harte Grenze 70 % (`Limits::kBacklightMaxPct`), Abschnitt 9.7 |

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

---

## 9. Anzeige im Kastendeckel: vollstaendiger Anschluss (Rev. 10)

Stand 14.12.2026, **nach dem ersten Hardwaretest**. Das Modul liegt
vor, ist fotografiert (`docs/img/display_rueckseite.jpg`) und
angeschlossen. Damit ist dieser Abschnitt keine Planung mehr, sondern
eine Verdrahtungsanweisung - und sie beschreibt den Aufbau, wie er
jetzt dasteht, nicht wie er geplant war. Zwei Dinge sind anders als in
der ersten Fassung:

* **Die Anzeige haengt an 3,3 V, nicht an 5 V** - `J1` auf dem Modul
  ist **geschlossen**, der Regler U1 des Moduls also ueberbrueckt. Was
  daraus folgt, steht in 9.1 (Warnung), 9.5 (Ader 1) und 9.7
  (Strombilanz: die 5-V-Seite bleibt gleich, die Waerme wandert in den
  Regler des DevKit).
* **Verbaut ist ein 30-poliges DevKit** (2 x 15), kein DevKitC V4
  (2 x 19). Alle belegten Pins gibt es dort, sie heissen auf dem
  Aufdruck nur anders: `RX2` = GPIO16, `TX2` = GPIO17, `VN` = GPIO39,
  `VP` = GPIO36. Und es gibt **keinen Pin "5V", sondern "VIN"**
  (9.6).

**Massgeblich fuer die Firmware bleibt `firmware/src/hal/Pins.h`.**
Weicht etwas voneinander ab, gilt diese Datei fuer das Loeten und
Pins.h fuer das Uebersetzen - und dann stimmt eines von beiden nicht
und gehoert berichtigt, statt umgangen.

### 9.1 Das Modul

| | |
|---|---|
| Aufdruck | `4.0 TFT SPI 480X320 V1.1`, rote Platine, CE/RoHS |
| Anzeige | 4,0", 480 x 320, SPI |
| Panelcontroller | **ST7796S** (ANNAHME, sehr wahrscheinlich; ILI9486 wird ebenso unterstuetzt - die Firmware liest die Kennung) |
| Touch | **XPT2046**, resistiv (U2), eigener Chip-Select |
| Spannungsregler | U1 auf der Platine: VCC duerfte 5 V sein, die Logik laeuft mit 3,3 V. **Hier ueberbrueckt** |
| Loetbruecke **J1** | **GESCHLOSSEN** (Stand 14.12.2026). Damit ist U1 ueberbrueckt und `VCC` **ist** das 3,3-V-Netz des Moduls |
| Hintergrundlicht | Transistor **Q1** auf der Platine. Der Pin `LED` ist ein **Steuereingang**, kein LED-Anschluss: GPIO-PWM direkt, kein MOSFET auf der Adapterplatine noetig |
| Versorgung | **3,3 V** ueber Ader 1, aus dem 3,3-V-Pin des DevKit |
| SD-Kartenhalter | **nicht benutzt.** Er haengt an vier eigenen Pads (`SD_SCK`, `SD_MISO`, `SD_MOSI`, `SD_CS`) am oberen Rand und **nicht** an der 14-poligen Stiftleiste. Er belastet unseren Bus also nicht; die Pads bleiben unbestueckt |

> **WARNUNG - solange `J1` geschlossen ist, sind 5 V an `VCC`
> toedlich fuer das Modul.** Der Regler U1 ist ueberbrueckt; 5 V an
> Ader 1 liegen dann unmittelbar auf dem 3,3-V-Netz des Moduls, also
> auf Panelcontroller und Touch-Controller. Wer die Versorgung im
> Kasten je wieder auf 5 V legt, muss **zuerst `J1` wieder oeffnen**.
> Deshalb traegt die Adapterplatine im Deckel einen Aufkleber
> **"3,3 V - J1 zu"** (9.3), und deshalb nennt 9.9 das Nachsehen von
> `J1` als eigenen Schritt.

### 9.2 Stiftleiste des Moduls (14-polig, einreihig)

Reihenfolge wie aufgedruckt. **Pin 1 ist das Ende, an dem `VCC`
steht** - auf dem Foto das der Platinenkante naehere. Von der anderen
Seite gezaehlt steht dieselbe Leiste als `T_IRQ, T_DO, T_DIN, T_CS,
T_CLK, SDO(MISO), LED, SCK, SDI(MOSI), DC/RS, RESET, CS, GND, VCC` -
so steht sie in Abschnitt 5 (X5) und in der Montageanleitung. Beides
meint dieselbe Leiste; gezaehlt wird hier ab `VCC`.

| Nr | Aufdruck | geht an |
|---|---|---|
| 1 | `VCC` | **+3,3 V** (J1 geschlossen) |
| 2 | `GND` | GND |
| 3 | `CS` | LCD Chip Select |
| 4 | `RESET` | LCD Reset |
| 5 | `DC/RS` | Daten/Befehl |
| 6 | `SDI(MOSI)` | SPI, Daten zum Modul |
| 7 | `SCK` | SPI-Takt |
| 8 | `LED` | **Steuereingang** Hintergrundlicht (an Q1) |
| 9 | `SDO(MISO)` | SPI, Daten vom Modul |
| 10 | `T_CLK` | Touch-Takt - **auf der Adapterplatine mit `SCK` gebrueckt** |
| 11 | `T_CS` | Touch Chip Select (eigene Ader) |
| 12 | `T_DIN` | Touch-Daten hin - **mit `SDI(MOSI)` gebrueckt** |
| 13 | `T_DO` | Touch-Daten zurueck - **mit `SDO(MISO)` gebrueckt** |
| 14 | `T_IRQ` | Touch-Interrupt (eigene Ader) |

Die drei Bruecken sind der Grund, warum 14 Stiftleistenpins mit
11 Signalen auskommen: Panel und Touch teilen sich SPI-Takt und beide
Datenrichtungen und werden ueber ihre getrennten Chip-Selects
auseinandergehalten. Dass der Touch dabei mit **1 MHz** statt den
27 MHz des Panels gefahren wird, erledigt die Firmware
(`DisplayPanel.cpp`, `kTouchSpiHz`) - der XPT2046 vertraegt nach
Datenblatt 2,5 MHz.

### 9.3 Adapterplatine im Deckel

Eine kleine Lochrasterplatine dicht an der Anzeige. Sie tut drei
Dinge:

1. **Wannenstecker 2 x 7 mit Nase** auf einreihige Buchsenleiste 14-polig
   fuer die Stiftleiste des Moduls.
2. **Die drei Bruecken:** `T_CLK` -> `SCK`, `T_DIN` -> `SDI(MOSI)`,
   `T_DO` -> `SDO(MISO)`. Kurze Draehte, nicht ueber die ganze Platine.
3. **Stuetzkondensator 220 µF / 10 V** zwischen `VCC` und `GND`, so
   dicht wie moeglich an der Stiftleiste. Die Beleuchtung schaltet mit
   5 kHz rund 100 mA; ohne den Kondensator liegt dieser Strom auf
   150 mm Flachbandkabel, und zwar als Rechteck. Seit die Versorgung
   aus den **3,3 V des DevKit** kommt, ist er nicht mehr nur eine
   Sauberkeitsmassnahme: Derselbe Regler versorgt den ESP32, und ein
   rechteckiger 100-mA-Lastwechsel auf dieser Schiene ist genau das,
   was einen Brownout ausloest (9.7).

Und viertens ein **Aufkleber "3,3 V - J1 zu"** auf der
Adapterplatine, sichtbar, wenn der Deckel offen liegt. Er ist der
einzige Hinweis am Bauteil darauf, dass Ader 1 keine 5 V fuehren darf
(Warnung in 9.1).

Nicht auf der Adapterplatine: der Pull-up an `T_IRQ`. Warum, steht in
9.4.

### 9.4 Der Pull-up an T_IRQ sitzt auf der ESP32-Seite

**Geloetet am 14.12.2026:** 10 kOhm von `T_IRQ` nach **3,3 V auf der
Lochrasterplatine im Steuerkasten**, neben dem ESP32. GPIO39 hat
keinen internen Pull-up - GPIO34 bis 39 haben gar keine -, und ohne
ihn schwimmt der Eingang. Ein schwimmender Eingang meldet dauernd
"gedrueckt" oder nie.

Vorgesehen war er auf der Adapterplatine im Deckel. Dagegen sprach,
dass dort nur die Versorgungsader und Masse liegen: Solange die
Anzeige mit 5 V lief, haette ein Pull-up nach `VCC` im Ruhezustand -
also fast immer - **5 V an einen 3,3-V-Eingang** gelegt und ihn
zerstoert, langsam, nicht sofort.

**Diese Begruendung ist mit dem 3,3-V-Betrieb entfallen.** Ader 1
fuehrt jetzt 3,3 V, ein Pull-up im Deckel waere also zulaessig. Er
bleibt trotzdem, wo er ist, aus zwei Gruenden:

1. Er ist gebaut und geprueft. Ihn in den Deckel zu verlegen, aendert
   elektrisch nichts - `T_IRQ` ist ein langsames Gleichsignal, keine
   27-MHz-Leitung.
2. Im Kasten ist der Eingang auch dann definiert, wenn das
   **Deckelkabel abgezogen** ist. Im Deckel waere er es nicht. Genau
   dieser Fall tritt bei jeder Fehlersuche ein.

Hat das Modul bereits einen eigenen Pull-up an `T_IRQ` (einige haben
ihn), schadet der zweite nicht: Die beiden parallel ergeben 5 kOhm,
und der PENIRQ-Ausgang des XPT2046 zieht das muehelos gegen Masse.

### 9.5 Flachbandkabel 2 x 7, Aderbelegung

**14-adriges Flachband, 1,27 mm Raster, ca. 150 mm**, an beiden Enden
Pfostenverbinder 2 x 7 auf **Wannenstecker mit Nase**.

Ader 1 fuehrt **3,3 V**. Das ist die eine Zeile dieser Tabelle, die
man nicht "sinngemaess" anders loeten darf: `J1` auf dem Modul ist
geschlossen, 5 V zerstoeren es (9.1).

Wichtig zum Lesen der Tabelle: Im Flachbandkabel liegen die Adern
**n und n+1 nebeneinander** - auch dann, wenn sie am Stecker in
verschiedenen Reihen landen (ungerade Nummern in der einen Reihe,
gerade in der anderen). Fuer das Uebersprechen zaehlt die Ader, nicht
die Reihe. Deshalb ist die Reihenfolge unten so gewaehlt und nicht
anders.

| Ader | Signal | ESP32 | Modul-Pin | Bemerkung |
|---|---|---|---|---|
| 1 | **+3,3 V** | 3V3 | `VCC` | **nicht 5 V** - `J1` ist geschlossen (Warnung in 9.1) |
| 2 | **GND** | GND | `GND` | Rueckleiter der Versorgung, direkt neben Ader 1 |
| 3 | LCD_BL | GPIO32 | `LED` | PWM 5 kHz an Q1, eigener LEDC-Zeitgeber |
| 4 | LCD_CS | GPIO26 | `CS` | **nicht GPIO5**, s. unten |
| 5 | LCD_RST | GPIO17 | `RESET` | Aufdruck **TX2** auf dem 30-pol. Board |
| 6 | LCD_DC | GPIO16 | `DC/RS` | Aufdruck **RX2** |
| 7 | **GND** | GND | (Adapterplatine) | **Begleitmasse** |
| 8 | LCD_MOSI | GPIO23 | `SDI(MOSI)` + Bruecke `T_DIN` | 27 MHz - **Masse auf beiden Seiten** |
| 9 | **GND** | GND | (Adapterplatine) | **Begleitmasse, trennt MOSI von SCK** |
| 10 | LCD_SCK | GPIO18 | `SCK` + Bruecke `T_CLK` | 27 MHz - **Masse auf beiden Seiten** |
| 11 | **GND** | GND | (Adapterplatine) | **Begleitmasse** |
| 12 | TOUCH_IRQ | GPIO39 | `T_IRQ` | Aufdruck **VN**; 10 kOhm Pull-up nach 3,3 V **im Kasten** (9.4) |
| 13 | TOUCH_CS | GPIO33 | `T_CS` | |
| 14 | LCD_MISO | GPIO19 | `SDO(MISO)` + Bruecke `T_DO` | Panel und Touch, nacheinander |

Zusammen: 10 Signale und **4 Masseadern**. Die Masseadern liegen so,
dass die beiden schnellen Leitungen - MOSI und SCK - auf **beiden**
Seiten eine Masse haben und zusaetzlich durch eine Masse voneinander
getrennt sind. Das ist der Fall, auf den es ankommt: MOSI und SCK
schalten gleichzeitig.

`T_IRQ` (Ader 12) ist die einzige hochohmige Leitung im Buendel
(10 kOhm) und bekommt deshalb die Masse auf Ader 11 als Nachbarn.
`LED` (Ader 3) ist die einzige, die dauernd mit 5 kHz schaltet, und
liegt an der Masse auf Ader 2.

### 9.6 Wannenstecker auf der ESP32-Platine

Auf der Lochrasterplatine im Steuerkasten: **Wannenstecker 2 x 7,
2,54 mm, gerade, mit Nase**. Daneben, auf derselben Platine:

| Bauteil | Wert | wohin |
|---|---|---|
| R(T_IRQ) | 10 kOhm | `T_IRQ` (Ader 12) nach **3,3 V** (geloetet 14.12.2026) |
| C(3V3) | 100 nF | zwischen Ader 1 und Ader 2, dicht am Stecker |

**Woher Ader 1 ihre 3,3 V bekommt.** Vom **Pin `3V3` des DevKit**,
also vom Ausgang des Spannungsreglers auf dem DevKit-Board
(AMS1117-3.3 o. ae.). Nicht vom DC/DC - der liefert 5 V, und die
duerfen seit dem Schliessen von `J1` nicht an die Anzeige (9.1). Was
dieser Regler dadurch zu tragen hat, steht in 9.7; es ist der Posten,
der an diesem Aufbau als naechstes klemmt.

**Der 30-polige DevKit hat keinen Pin "5V".** Die 5 V aus dem DC/DC
gehen an **`VIN`**. Auf manchen dieser Boards liegt zwischen `VIN` und
dem Reglereingang eine Diode; dann stehen am Regler nur noch rund
4,7 V. Das reicht (der Regler braucht bei 0,5 A gut 4,6 V), aber es ist
der Grund, warum der DC/DC-Ausgang auf **genau 5,0 V** steht und nicht
darunter.

Die vier Masseadern (2, 7, 9, 11) gehen **alle** auf die Massflaeche
der Platine - nicht nur eine davon. Zusammengefasst erst dort, nicht
schon im Deckel: Sonst sind die drei Begleitmassen keine Rueckleiter
mehr, sondern Antennen mit einem Ende.

**Warum GPIO26 und nicht GPIO5 fuer LCD_CS:** GPIO5 ist ein
Strapping-Pin. Ein CS ruht zwar HIGH und passt damit zufaellig - aber
diese Leitung geht ueber einen Stecker in den Deckel. Ein abgezogener
Stecker oder ein Pull-down auf der Anzeigeplatine zieht sie LOW, und
dann bootet der ESP32 anders oder gar nicht. Niemand sucht den Fehler
dann beim Display-CS.

**Warum ein Wannenstecker mit Nase:** Ein um 180 Grad gestecktes
Flachbandkabel legt die 5 V von Ader 1 auf Ader 14 - also auf MISO,
einen Eingang des ESP32.

### 9.7 Strombedarf und was daraus folgt

Zwei Stellen koennen eng werden, und seit dem Hardwaretest ist es
nicht mehr dieselbe wie vorher.

**(a) Der 5-V-Zweig** haengt am DC/DC-Wandler U1 (Abschnitt 5), der
**vorerst der verbaute 1-A-Typ bleibt**. Die Teileliste fordert
laengst >= 2 A, das Teil liegt nicht vor. Solange das so ist, faehrt
die Firmware das Hintergrundlicht **gedimmt**: Vorgabe 60 %, harte
Obergrenze 70 % (`Limits::kBacklightMaxPct`), auch ueber die
Konfigurationsdatei nicht anhebbar.

Dass die Anzeige jetzt aus 3,3 V statt aus 5 V gespeist wird, aendert
an dieser Bilanz **nichts**: Vorher setzte der Regler U1 **auf dem
Anzeigemodul** 5 V auf 3,3 V herunter, jetzt tut es der Regler auf dem
DevKit. Ein Linearregler nimmt am Eingang denselben Strom, den er am
Ausgang abgibt. Die Zahlen am 5-V-Zweig gelten also unveraendert:

| | Logik 3,3 V | Beleuchtung | Touch | **Anzeige** | + ESP32 | **gesamt** |
|---|---|---|---|---|---|---|
| typisch, 100 % | 25 mA | 120 mA | 1 mA | 146 mA | 80 mA | **226 mA** |
| typisch, 70 % | 25 mA | 84 mA | 1 mA | 110 mA | 80 mA | **190 mA** |
| typisch, **60 %** | 25 mA | 72 mA | 1 mA | 98 mA | 80 mA | **178 mA** |
| schlechtester Fall, 60 % | 40 mA | 96 mA | 2 mA | 138 mA | 350 mA (Senden) | **488 mA** |
| schlechtester Fall, 70 % | 40 mA | 112 mA | 2 mA | 154 mA | 350 mA (Senden) | **504 mA** |
| schlechtester Fall, 100 % | 40 mA | 160 mA | 2 mA | 202 mA | 350 mA (Senden) | **552 mA** |

**Was das Dimmen bringt und was nicht.** Es senkt den **Mittelwert**
von 226 auf 178 mA, also um gut 20 %. Den schlechtesten Fall senkt es
kaum - von 552 auf 488 mA -, weil dort die 350-mA-Spitze des WLAN
ueberwiegt, und die ist von der Helligkeit unabhaengig. Das Dimmen
kauft also **Waerme**, nicht Spitzenstrom. Genau darauf kommt es bei
einem billigen 1-A-Modul im geschlossenen Kasten neben einem
350-W-Netzteil an: Sein Nennstrom gilt bei Raumtemperatur und mit
Kuehlflaeche, und beides ist dort nicht gegeben.

Der Spitzenstrom bleibt bei rund **0,5 A, also der Haelfte** des
Nennstroms. Das ist vertretbar, aber es ist kein Zustand, in dem man
bleibt.

> **Festlegung bleibt:** U1 auf **>= 2 A**, F2 auf 3 A. Sobald der
> Wandler verbaut ist, darf `kBacklightMaxPct` steigen - anders als die
> Gasgrenze schuetzt diese Grenze kein Laufrad, sondern ein Bauteil.
> Wer sie anhebt, traegt den Tausch in `docs/Steuerung-Hardware.md`
> Abschnitt 3 (E12) nach.

**(b) Neu seit dem Hardwaretest: der 3,3-V-Regler auf dem DevKit.**
Mit geschlossenem `J1` haengen **Logik und Hintergrundlicht der
Anzeige** an demselben kleinen Linearregler, der auch den ESP32
versorgt. Er verheizt die Differenz zu den 5 V am Eingang, also
1,7 V mal Strom:

| Fall | Anzeige | ESP32 | Strom am 3V3 | Verlust im Regler | Erwaermung* |
|---|---|---|---|---|---|
| typisch, 60 % | 98 mA | 80 mA | 178 mA | 0,30 W | 18-24 K |
| typisch, 70 % | 110 mA | 80 mA | 190 mA | 0,32 W | 19-26 K |
| Senden, 60 % | 138 mA | 350 mA | 488 mA | 0,83 W | 50-66 K |
| Senden, 70 % | 154 mA | 350 mA | 504 mA | 0,86 W | 51-69 K |
| Senden, 100 % | 202 mA | 350 mA | 552 mA | 0,94 W | 56-75 K |

\* ueber Umgebungstemperatur, fuer 60 bis 80 K/W Waermewiderstand des
SOT-223-Gehaeuses auf einer kleinen Leiterplatte - eine Abschaetzung,
keine Messung. Im geschlossenen Kasten ist die Umgebung eher 40 °C als
20 °C; die Sperrschicht darf 125 °C.

Daraus zwei Punkte:

1. **Dauerhaft ist nur die typische Zeile.** Die Sendezeilen gelten
   waehrend eines Downloads, nicht im Leerlauf. Der Regler wird in der
   Spitze handwarm bis heiss, nicht dauerheiss - aber eben auch nicht
   gemessen. Deshalb Messauftrag **M9**.
2. **Das Hintergrundlicht schaltet mit 5 kHz rund 100 mA auf genau
   der Schiene, von der der ESP32 lebt.** Dafuer gibt es die 220 µF
   im Deckel (9.3) und die 100 nF am Stecker (9.6). Bleiben
   `brownout`-Eintraege im Protokoll aus, ist die Sache erledigt;
   haeufen sie sich beim Senden, ist es diese Schiene.

**Wenn M9 schlecht ausgeht**, gibt es drei Wege, in dieser
Reihenfolge:

| Weg | was zu tun ist | Preis |
|---|---|---|
| 1 | Helligkeitsgrenze von 70 auf 50 % senken (`kBacklightMaxPct`) | dunkleres Bild, sonst nichts |
| 2 | Eigener 3,3-V-Regler fuer die Anzeige auf der Lochrasterplatine, aus den 5 V gespeist; `J1` bleibt zu, Ader 1 bleibt 3,3 V | ein Bauteil, keine Aenderung im Deckel |
| 3 | Zurueck auf 5 V: **erst `J1` oeffnen**, dann Ader 1 auf 5 V legen | Loetarbeit am Modul, Risiko bei falscher Reihenfolge |

Weg 2 ist der saubere: Er nimmt dem DevKit-Regler die Anzeige ab,
ohne dass jemand `J1` wieder anfassen muss. Weg 3 ist der, bei dem
eine vergessene Loetbruecke das Modul kostet.

### 9.8 Messauftrag: Strom am 5-V-Zweig und am 3,3-V-Regler

Bisher ist jede Zahl in 9.7 gerechnet, keine gemessen. Vor dem ersten
Lauf mit Laufrad ist das nachzuholen - **ohne Motor**, der Ventilator
bleibt am XT60 abgezogen.

**Aufbau.** Strommesser (Multimeter, 10-A-Bereich, oder besser ein
Zangenamperemeter bzw. ein Shunt mit Oszilloskop) **in die 5-V-Leitung
zwischen DC/DC-Ausgang und Verteilung**. Ein Multimeter zeigt den
Mittelwert; die Spitzen sieht nur, wer ueber einen Shunt (z. B.
0,1 Ohm) mit dem Oszilloskop misst. Beides ist aufschlussreich, der
Mittelwert ist das Pflichtprogramm.

| Nr | Zustand | erwartet | notieren |
|---|---|---|---|
| M1 | ESP32 allein, Deckelkabel abgezogen, WLAN verbunden, im Leerlauf | ca. 80 mA | Mittel |
| M2 | wie M1, waehrend eines Downloads der CSV-Datei (WLAN sendet dauernd) | 150-350 mA | Mittel **und** Spitze |
| M3 | Anzeige angeschlossen, Beleuchtung 10 % | ca. 115 mA | Mittel |
| M4 | Anzeige, Beleuchtung **60 %** (Vorgabe) | ca. 178 mA | Mittel |
| M5 | Anzeige, Beleuchtung **70 %** (Obergrenze) | ca. 190 mA | Mittel |
| M6 | wie M5, dazu CSV-Download | ca. 250 mA Mittel, bis 500 mA Spitze | Mittel **und** Spitze |
| M7 | **Volle Helligkeit.** Nicht ueber die Firmware - die laesst nur 70 % zu. Stattdessen: Deckelkabel vom Kasten abziehen, Anzeige **allein** aus einem Labornetzteil mit **3,3 V** speisen (`J1` ist geschlossen - **keine 5 V**), `LED` fest auf 3,3 V legen | ca. 202 mA (nur Anzeige) | Mittel |
| M8 | Temperatur des DC/DC-Wandlers nach 30 min im **geschlossenen** Kasten bei M6 | < 70 °C Gehaeuse | °C |
| **M9** | **Neu: Last am 3,3-V-Regler.** Strommesser in Ader 1 (zwischen Pin `3V3` und Wannenstecker), bei 60 % und bei 70 % Helligkeit; danach Temperatur des Reglers auf dem DevKit nach 10 min im geschlossenen Kasten, bei 70 % und waehrend eines CSV-Downloads | 98 / 110 mA in Ader 1; Regler < 90 °C | mA, °C |

**Warum M7 getrennt gemessen wird:** Die Firmware laesst 100 % im
Betrieb nicht zu, und die Begrenzung soll nicht fuer eine Messung
aufgehoben werden - eine Grenze, die man zum Messen wegnimmt, nimmt man
beim naechsten Mal aus Gewohnheit weg. Die Anzeige allein am
Labornetzteil liefert dieselbe Zahl und gefaehrdet dabei nichts.

Der **Selbsttest** faehrt zwar 100 %, aber nur **zwei Sekunden** - zu
kurz, um ein Multimeter abzulesen, und genau dafuer gedacht, einen
halb durchtrennten LED-Pfad sichtbar zu machen. Als Messung taugt er
nicht.

**Wie M9 gemessen wird.** Den Strom in Ader 1: Der Wannenstecker wird
dafuer nicht aufgetrennt - es genuegt, die Zuleitung vom Pin `3V3` zum
Stecker einmal als Schleife zu legen und dort das Multimeter
einzuschleifen. Die Temperatur: beruehrungslos mit einem
Infrarotthermometer oder mit einem Thermoelement am Reglergehaeuse,
**nicht** mit dem Finger - 90 °C sind nicht mehr pruefbar, ohne sich zu
verbrennen. Gemessen wird am geschlossenen Kasten, weil die Luft darin
das Ergebnis macht; dafuer reicht ein Loch fuer die Messleitung.

**Was mit dem Ergebnis von M9 geschieht.** Ueber 90 °C am Regler oder
gehaeufte `brownout`-Eintraege: Weg 1 oder 2 aus 9.7, und zwar vor dem
ersten Lauf mit Laufrad. Unter 70 °C: so lassen und in
`docs/Steuerung-Hardware.md` Abschnitt 9 eintragen.

**Was mit dem Ergebnis geschieht.** Liegt M6 ueber 600 mA Mittelwert
oder M8 ueber 70 °C, wird nicht weiter gedimmt, sondern der Wandler
getauscht. Liegen alle Werte darunter, wird er trotzdem getauscht -
die Messung sagt nur, ob bis dahin mit Anzeige gearbeitet werden darf.
Die Zahlen gehoeren in `docs/Steuerung-Hardware.md` Abschnitt 9, neben
die Neustart-Diagnose: Wer dort spaeter einem `brownout` nachgeht,
findet die gemessene Stromaufnahme an derselben Stelle.

### 9.9 Erste Inbetriebnahme der Anzeige

In dieser Reihenfolge, **Motor abgezogen**:

1. Kabel pruefen: Durchgang Ader 1 gegen Ader 1, Ader 1 gegen Ader 2
   **kein** Durchgang. Der haeufigste Fehler beim Aufpressen von
   Flachbandsteckern ist ein Versatz um eine Ader.
2. **`J1` auf dem Modul ist geschlossen** - und Ader 1 fuehrt
   **3,3 V**. Beides nachsehen, nicht annehmen, und zwar mit dem
   Messgeraet am abgezogenen Stecker: 3,3 V gegen GND an Pin 1 des
   Wannensteckers, bevor der Deckel angesteckt wird. Stehen dort 5 V,
   ist das Modul nach dem Anstecken hin (9.1).
3. Einschalten. Es erscheint ein Bild. Bleibt die Anzeige weiss oder
   dunkel, zuerst Abschnitt 9.10 lesen.
4. Serielle Konsole, Taste `e`: Im Ereignisprotokoll steht
   `display.ready` mit dem erkannten Baustein und dem Zusatz
   "Kennung gelesen" oder "ANNAHME". Steht dort ANNAHME und das Bild
   ist verschoben oder verdreht, `release.controller` von Hand auf
   `st7796s` bzw. `ili9486` setzen.
5. **Selbsttest:** Taste `t` an der Konsole, oder in der Oberflaeche
   unter *System* der Knopf *Anzeige pruefen*. Er faehrt das
   Hintergrundlicht 0 / 50 / 100 % je zwei Sekunden, liest die
   Kennung des Panelcontrollers, zeigt Farbflaechen und gibt zehn
   Sekunden lang Touch-Rohwerte aus. Damit laesst sich jeder Fehler
   aus 9.10 einer Ader zuordnen, ohne zu raten. Das Ergebnis steht
   danach auch in der Diagnose (Taste `i`).
6. Touch pruefen: An den linken und rechten Rand tippen - die Seite
   wechselt. Danach Taste `k` an der Konsole und die vier Marken
   antippen. Die acht Rohwerte werden gespeichert
   (`release.touch_cal`).
7. Helligkeit: In der Oberflaeche unter *System* von 10 bis 70 %
   durchstellen. Ueber 70 % geht nicht - das ist kein Fehler.

### 9.10 Wenn das Bild ausbleibt

| Bild | wahrscheinliche Ursache |
|---|---|
| ganz dunkel, auch kein Hintergrundlicht | Ader 1 (+3,3 V) oder Ader 3 (`LED`). Ader 3 ist ein **Steuereingang**: 3,3 V daran muessen das Licht einschalten. Der Selbsttest (Taste `t`) faehrt genau diese Ader durch 0 / 50 / 100 % |
| gar nichts, und der ESP32 startet staendig neu | Ader 1 gegen Ader 2 kurzgeschlossen, oder der 3,3-V-Regler des DevKit ist ueberlastet (9.7). Deckelkabel abziehen: startet er dann sauber, ist es die Anzeige |
| Hintergrundlicht an, Bild weiss | SPI kommt nicht an: Ader 8 (MOSI), 10 (SCK), 4 (CS), 6 (DC). Oder der falsche Controller - Protokoll lesen, `release.controller` setzen |
| Bild da, aber Farben verdreht | `rgb_order` bzw. `invert` in `DisplayPanel.cpp` - erst pruefen, ob der richtige Controller erkannt wurde |
| Bild da, Touch reagiert nicht | Ader 13 (`T_CS`), Ader 12 (`T_IRQ`) oder der fehlende 10-kOhm-Pull-up (9.4). Bei fehlendem Pull-up meldet der Eingang dauernd "gedrueckt" oder nie |
| Touch trifft daneben | nicht kalibriert - Konsole, Taste `k`. Der Selbsttest zeigt, ob ueberhaupt Rohwerte ankommen |
| Anzeige flackert beim Senden | 220 µF im Deckel fehlt oder sitzt zu weit weg; sonst der 3,3-V-Regler des DevKit (9.7 b) |
| Bild steht, aber alles ist blass oder dunkelt ab | Spannung an Ader 1 unter Last messen. Bricht sie ein, traegt der DevKit-Regler die Anzeige nicht (9.7, Weg 2) |

**Ohne Anzeige ist keine Freigabe moeglich** - sie traegt die
Bestaetigung am Geraet. Ein Modul, das nicht antwortet, ist deshalb
eine Stoerung und steht als `display.missing` im Protokoll, nicht als
Randnotiz.

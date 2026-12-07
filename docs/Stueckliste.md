# Stueckliste (Rev. 4)

Begrenzungsquader und Massen aus `scripts/pruefskript.py` (tatsaechlich
berechnet). Toleranzklassen nach Auslegungsbericht Abschnitt 11.
Gegenueber Rev. 1 entfallen die Deckscheibe (in den Rotoradapter
integriert) und die Heckmodul-Aussenschale (mit dem Statormodul zum
Stator-Heckmodul zusammengelegt): 15 → 13 Teilnummern. Rev. 3: Motor
D-Power BULLET 4108-320 mit integriertem Regler (kein separater ESC),
Nabe und Rotoradapter erleichtert, Kuehlluftweg, groesserer Kabelkanal.
Nachtrag zu Rev. 3: Schwingungsentkopplung (Kupplung 14-16, Staender 17,
Daempferfuesse 18, Zentrierlehre 19) und Sensorhalter (ADXL345-Sockel am
Stator-Heckmodul, DS18B20-Bohrung im Motoradapter): 19 Teilnummern.
Rev. 4: neue Kupplung (Klemmringe 14/15 PETG, Aderkronen 16/17 aus TPU for
AMS 68D, Gummihaut als Kaufteil; 127 g statt 585 g), Daempferelemente 18
(68D), Ventilatortraeger 20 und Grundgestell mit Elektronik (21-27):
27 Teilnummern. Staender 17 und Daempferfuesse 18 aus Rev. 3 entfallen.

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 148,9 | 505,1 g | stehend, Diffusorflansch unten | Einsaetze (6x Rueckflansch); Vorderflansch: 8 Durchgangsbohrungen, 2 Stiftbohrungen Ø3 nachbohren; Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 60 x 60 x 54 | 17,5 g | stehend, Spitze oben | Stuetzen in der Kuppel entfernen; Senkungen pruefen |
| 03 | Nabe | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 39 | **50,3 g** (Rev. 2: 67,2 g) | beliebig | Entpulvern (9 Taschen, nach hinten offen); Nuten mit Pruefstueck 12 pruefen; Einsaetze (3x radial vorn, 3x hinten) |
| 04 | Schaufel_Rotor | 9 | SLS | PA12 | ISO 2768-f | 49,3 x 31,9 x 28,8 | 4,88 g | beliebig | Entpulvern; Fuss mit Pruefstueck 13 pruefen; alle 9 aus einem Baujob (gleiche Masse) |
| 05 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 52,4 | **29,2 g** (Rev. 2: 42,1 g) | beliebig | Entpulvern (3 Taschen nach hinten offen, 8 Lueftungsbohrungen frei); Bohrung Ø4,05 aufreiben; Magnet + Gegengewicht einkleben |
| 06 | Stator_Heckmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 189 x 180 | 828,1 g | stehend, Gitterflansch unten | Einsaetze (4x Motoradapter, 3x radial Heckkegel, 6x Gitterflansch, 4x Staenderaugen); Kabel-Langloch, Kuehlluftbohrungen, Kernloecher ADXL345 entgraten |
| 07 | Motoradapter | 1 | FDM (P2S) | PETG (bei > 60 °C im Probelauf: ASA oder SLS-PA12) | ISO 2768-m | 48 x 48 x 9 | 11,8 g | liegend, Augen oben | Bohrung Ø6,2 fuer DS18B20 frei |
| 08 | Heckkegel | 1 | FDM (P2S) | PETG | ISO 2768-m | 60 x 60 x 74,8 | 22,9 g | stehend, Spitze oben | Senkungen pruefen |
| 09 | Schutzgitter | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 4 | 64,5 g | liegend | Entgraten |
| 10 | Pruefring_Gehaeusebohrung | 1 | FDM (P2S) | PETG | ISO 2768-m | 158 x 158 x 15 | 36,8 g | stehend | nur Messung |
| 11 | Pruefstueck_Flansch | 1 | FDM (P2S) | PETG | ISO 2768-m | 94,4 x 63,3 x 6 | 15,6 g | liegend | Einsatz probeweise einschmelzen |
| 12 | Pruefstueck_Schaufelfuss | 1 | SLS | PA12 | ISO 2768-f | 28,8 x 12,7 x 5 | 1,4 g | beliebig | mit Nabe/Schaufeln bestellen |
| 13 | Pruefstueck_Nabensegment | 1 | SLS | PA12 | ISO 2768-f | 39 x 38,5 x 15,2 | 12,2 g | beliebig | mit Nabe/Schaufeln bestellen |
| 14 | Klemmring_Diffusor | 1 | FDM (P2S) | PETG | ISO 2768-m | 182 x 182 x 8 | 31,9 g | liegend | 8 Einsaetze |
| 15 | Klemmring_Ventilator | 1 | FDM (P2S) | PETG | ISO 2768-m | 182 x 182 x 8 | 32,7 g | liegend | 8 Einsaetze; 2 Stiftbohrungen Ø3 nachbohren, Stifte einpressen |
| 16 | Aderkrone_Diffusor | 1 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 183 x 183 x 27,1 | 28,6 g | stehend, Flansch unten | Dichtnut pruefen |
| 17 | Aderkrone_Ventilator | 1 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 183 x 183 x 27,1 | 30,3 g | stehend, Flansch unten | Stiftbohrungen Ø3 nachbohren |
| 18 | Daempferelement | 4 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 53,6 x 50 x 24 | 9,3 g | stehend, M5-Platte unten | Stuetze im Ringscheitel entfernen |
| 19 | Zentrierlehre (Montagehilfe) | 1 | FDM (P2S) | PETG | ISO 2768-m | 150,3 x 150,3 x 23 | 43,6 g | Griffsteg unten | keine |
| 20 | Ventilatortraeger | 1 | FDM (P2S) | PETG | ISO 2768-m | 197,9 x 130 x 8 | 179,9 g | liegend | 8 Einsaetze (4 Daempfer unten, 4 Zugentlastungen oben) |
| 21 | Netzteilhalter | 2 | FDM (P2S) | PETG | ISO 2768-m | 128 x 49,5 x 20 | 17,2 g | liegend | keine |
| 22 | Elektronikgehaeuse | 1 | FDM (P2S) | PETG | ISO 2768-m | 150 x 100 x 62 | 143,9 g | Boden unten | 4 Einsaetze (Deckel) |
| 23 | Elektronikdeckel | 1 | FDM (P2S) | PETG | ISO 2768-m | 150 x 100 x 5,4 | 45,4 g | Oberseite unten | keine |
| 24 | NotAus_Gehaeuse | 1 | FDM (P2S) | **PETG gelb** | ISO 2768-m | 91 x 62 x 50 | 47,4 g | Oberseite unten | keine |
| 25 | Kabelkanal | 5 | FDM (P2S) | PETG | ISO 2768-m | 104 x 31,6 x 16 | 14,7 g | Boden unten | keine |
| 26 | Kabelkanal_Deckel | 5 | FDM (P2S) | PETG | ISO 2768-m | 104 x 34,3 x 5,2 | 6,7 g | Oberseite unten | keine |
| 27 | Zugentlastung | 3 | FDM (P2S) | PETG | ISO 2768-m | 32 x 12 x 11,9 | 1,7 g | Grundplatte unten | keine |

¹ Alternative: SLA Tough-Resin. FDM/PETG als Standard, da auf dem P2S druckbar.

## Kaufteile

| Bezeichnung | Anzahl | Bemerkung |
|---|---|---|
| **D-Power BULLET 4108-320** Brushless Motor & Regler System (Art.-Nr. BT4108320), KV 320, 2-6S, 40 A, max. 630 W, Ø47 x 35,9 mm, Welle Ø4, 196 g, Kabel 600 mm | **2** (1 Ersatz) | gekauft. Regler im Motor integriert, **kein separater ESC**. Lochbilder vor dem Druck messen (README "Motor vermessen") |
| ESP32-Entwicklungsboard | 1 | Servo-PWM 50 Hz, Hall-Eingang, I²C fuer INA226 |
| **INA226**-Modul (oder INA228) | 1 | High-Side zwischen Netzteil und Motor; **Shunt 2 mΩ, ≥ 3 W, Kelvin** (Messbereich 40,96 A). Fertigmodule haben oft 100 mΩ - Shunt tauschen bzw. extern anschliessen |
| **Netzteil Mean Well GST360A24-C6P** (24 V, 15 A, 360 W, IEC C14, 220 x 95 x 46 mm, 1,4 kg; Ausgang 1 m 4 x 16 AWG mit Stecker C6P) | 1 | 24 V ≤ 25,2 V (6S voll), Bericht Abschnitt 8/13; im Netzteilhalter 21 |
| Kaltgeraetekabel Schuko -> C13, 1,5-2 m | 1 | keine 230-V-Verdrahtung im Geraet |
| **Molex Mini-Fit Jr. 39-01-2066** (Steckergehaeuse 6-pol., male, Serie 5559) + 6 Crimpkontakte male 16 AWG (Serie 5558) | 1 | Gegenstecker zum Netzteilstecker C6P; Kontaktnummer zum Gehaeuse beim Haendler waehlen |
| Silikonlitze **AWG 12 (3,3 mm²)** rot/schwarz | je ca. 1 m | nur falls Verlaengerung der Motorleitung noetig |
| Litze H07V-K **2,5 mm²** rot/schwarz | je 0,5 m | Hauptstrompfad im Gehaeuse (Elektroschema Abschnitt 3) |
| Litze LiYY 0,5 mm², 4-adrig | 1 m | Not-Aus-Leitung (Oeffner im Spulenkreis, Schliesser an GPIO17) |
| Leitung LiYCY 8 x 0,25 mm² geschirmt | 1 m | Sensoren + ESC-Signal Ventilator -> GX16 |
| **XT60** Einbaubuchse + Stecker | 1 | Motorversorgung, Ventilator werkzeuglos trennbar |
| Rundsteckverbinder **GX16-8** Einbaubuchse + Stecker | 1 | Sensorleitung Ventilator |
| KFZ-Flachsicherung **ATO 20 A** + Inline-Halter 2,5 mm² | 1 | F1, direkt nach dem Netzteilstecker |
| KFZ-Flachsicherung **ATO 2 A** + Halter | 1 | F2, Steuerkreis (Relaisspule, Wandler) |
| **Leistungsrelais 24 V DC**, Schliesser ≥ 40 A bei 24 V DC, Einschaltstrom ≥ 100 A (z. B. KFZ-Lastrelais 24 V 40 A) | 1 | K1, schaltet die Motorleistung (Not-Aus) |
| 1N4007, Z-Diode 33 V 1,3 W, Logik-MOSFET N-Kanal (IRLML6344 o. ae.), 1 kOhm, 100 kOhm | je 1 | Relaistreiber an GPIO6 |
| DC/DC-Wandler 24 -> 5 V, ≥ 1 A | 1 | Versorgung ESP32 (vor dem Relais) |
| Lochrasterplatine 70 x 100 mm + 4 Blechschrauben 2,5 x 6 | 1 | ESP32-S3-DevKitC-1 und INA226 |
| **Not-Aus-Pilztaster 22 mm**, rot, rastend, Drehentriegelung, Kontaktbloecke **1 Oeffner + 1 Schliesser** | 1 | im gelben Gehaeuse 24, kein Schutzkragen |
| Kabelverschraubung M16 x 1,5 (4-8 mm) | 2 | Elektronikgehaeuse, Bedienseite |
| **Alu-Profil 20 x 20 Nut 6** (B-Typ) | 2 x 380 mm + 4 x 400 mm | Grundgestell, ca. 1,06 kg |
| Eckwinkel 2020 mit Schrauben | 8 | Grundgestell |
| Geraetefuss (Gummi, M5) | 4 | unter den Laengsprofilen |
| Nutenstein M5 Nut 6 | 26 | Daempfer 4, Netzteilhalter 4, Elektronikgehaeuse 4, Not-Aus 2, Kabelkanaele 10, Reserve 2 |
| Nutenstein M3 Nut 6 | 2 | Zugentlastung Netzteilleitung |
| Zylinderschraube M5 x 10 | 14 | Daempfer unten 4, Netzteilhalter 4, Elektronikgehaeuse 4, Not-Aus 2 |
| Zylinderschraube M5 x 8 | 10 | Kabelkanaele |
| Kabelbinder 3,6 mm | 5 | Zugentlastungen |
| Servo-Verlaengerung 3-adrig | 1 | falls 600 mm Signalkabel nicht reichen |
| Hall-Sensor, digital, 3,3-V-tauglich, z. B. **TI DRV5023 (SOT-23)** | 1 | Tasche Ø3,4 in der Statornaben-Stirn (TO-92-Gehaeuse passt nicht) |
| Magnet NdFeB Ø2 x 2 mm + gleich schweres Gegengewicht | 1 + 1 | Rotoradapter, gegenueberliegende Taschen |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, Messing) | 57 | 6 Einlaufmodul + 17 Stator-Heckmodul + 6 Nabe + 8 Klemmring 14 + 8 Klemmring 15 + 8 Ventilatortraeger + 4 Elektronikgehaeuse |
| Senkschraube M3 x 6 (ISO 10642) | 6 | Spinner 3, Heckkegel 3 (radial) |
| Senkschraube M3 x 12 (ISO 10642) | 3 | Rotoradapter an Nabe (von hinten, Kopf buendig) |
| Zylinderschraube M3 x 8 (ISO 4762) | 24 | Motoradapter in Statornabe 4, Schutzgitter 6, Daempfer oben 4, Elektronikdeckel 4, Zugentlastungen 6 |
| Zylinderschraube M3 x 10 | 4 | Ventilatortraeger an die Anschraubaugen (von unten) |
| Zylinderschraube M3 x 12 | 10 | Einlauf/Stator-Heck 6, Motor an Motoradapter 4 (von hinten, Einschraubtiefe ca. 3 mm) |
| Zylinderschraube M3 x 14 | 8 | Einlauf-Vorderflansch + Krone 17 in Klemmring 15 (von hinten) |
| Zylinderschraube M3 x 14 | 4 | Laufrad an Glockenstirn (Einschraubtiefe ca. 3 mm) |
| Schrauben Diffusorflansch M3 | 8 | von der Diffusorseite durch Krone 16 in Klemmring 14; Laenge = Diffusorflanschdicke + 8 mm (bei 6 mm: M3 x 14) |
| Zylinderstift Ø3 x 12 (ISO 8734) | 2 | Klemmring 15 / Krone 17 / Einlaufmodul (Zentrierung) |
| Naturkautschuk-/Latexfolie **0,25 mm** (ca. 40 Shore A), Zuschnitt **31,2 x 438 mm** | 1 (+1 Ersatz) | **Gummihaut**: glatte Kanalwand und Dichtung der Kupplung, 3,4 g; 8 % Umfangsvordehnung |
| Flexibler Kleber mit Offenzeit (MS-Polymer) + Sekundenkleber | wenig | Haut in die Sitze und auf die Adern / Hautnaht |
| ADXL345-Modul (GY-291 o. ae.) + 2 Blechschrauben 2,5 x 8 | 1 | auf dem Sockel am Stator-Heckmodul, SPI (Lochbild ANNAHME, pruefen) |
| DS18B20 (wasserdichter Fuehler Ø6 oder TO-92) + Waermeleitpaste | 1 | im Motoradapter an der Motorunterseite; mit dem Hall-Sensor in einem 4-adrigen Kabel |
| Unterlegscheiben M5 / Platten 0,5-1 mm | nach Bedarf | Hoehenausgleich unter den Gestellfuessen (Ausrichten der Kupplung) |
| Verzinktes Stahlband, **0,75 mm**, Zuschnitt **519 x 109,5 mm** | 1 | Containment, Bericht Abschnitt 9/10 |
| Moosgummi-Dichtband 3 mm | ca. 1,1 m | Dichtnuten Krone 16 (zum Diffusor) und Einlaufmodul (zu Krone 17) |
| Dichtmasse (z. B. Silikon) | wenig | Kabel-Langloch aussen abdichten (Kuehlluftweg) |

Schraubenlaengen fuer Motor und Glocke gelten fuer die angenommene
Einschraubtiefe 3 mm; nach dem Vermessen anpassen. Entfallen gegenueber
Rev. 2: separater ESC 40 A. Entfallen gegenueber Rev. 3: 2 Schlauch-
schellen, 0,3-mm-Gummiband, 4 Gewindeeinsaetze des Staenders. Ventilator
und Kanal haben getrennte Unterbauten; die Kanalseite (Diffusor, Krone 16,
Klemmring 14) gehoert nicht zum Ventilator.

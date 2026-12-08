# Stueckliste (Rev. 5)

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
**Rev. 4 Nachtrag:** Haut aus Silikonplatte 1,0 mm (nicht auf den Adern
verklebt, Adern nur Schutz, freie Laenge 28 mm); Elektroniksockel unter
dem Ventilator statt Alu-Grundgestell (21-30): Netzteil Mean Well
LRS-350-24 im Sockel, C14-Einbaustecker mit Schalter und Sicherung,
Not-Aus als Zwischenstecker in der Zuleitung. Entfallen: Alu-Profile,
Netzteil GST360, Relais, Not-Aus-Taster und -Gehaeuse, Gummifuesse.
30 Teilnummern.
**Rev. 5:** Ventilator auf flacher **Fussplatte 21** (Achse 169 mm statt
238 mm ueber dem Tisch); daneben der **Steuerkasten 22** (ein Druckteil)
mit **Kastendeckel 23**, ueber Schwalbenschwanz-Schiene und Rastarm
werkzeuglos an die Fussplatte gesteckt. Teil 24 (Anschlussplatte)
entfaellt, Kabelkanaele 25/26 je 4, Fuesse 29 je 8, Signalstecker
GX12-8 statt GX12-3 und GX16-8. Neu: Einlaufduese 31 und Einlaufgitter 32.

> **230-V-Verdrahtung im Steuerkasten (Einbaustecker -> Netzteil) nur durch eine
> Elektrofachkraft oder unter ihrer Abnahme.** Vor dem ersten Einschalten
> den 115/230-V-Schalter des Netzteils auf 230 V stellen.

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 148,9 | 505,1 g | stehend, Diffusorflansch unten | Einsaetze (6x Rueckflansch); Vorderflansch: 8 Durchgangsbohrungen, 2 Stiftbohrungen Ø3 nachbohren; Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 60 x 60 x 54 | 17,5 g | stehend, Spitze oben | Stuetzen in der Kuppel entfernen; Senkungen pruefen |
| 03 | Nabe | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 39 | **50,3 g** (Rev. 2: 67,2 g) | beliebig | Entpulvern (9 Taschen, nach hinten offen); Nuten mit Pruefstueck 12 pruefen; Einsaetze (3x radial vorn, 3x hinten) |
| 04 | Schaufel_Rotor | 9 | SLS | PA12 | ISO 2768-f | 49,3 x 31,9 x 28,8 | 4,88 g | beliebig | Entpulvern; Fuss mit Pruefstueck 13 pruefen; alle 9 aus einem Baujob (gleiche Masse) |
| 05 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 52,4 | **29,2 g** (Rev. 2: 42,1 g) | beliebig | Entpulvern (3 Taschen und Ringnut nach hinten offen, 9 Kuehlluft-Austritte und 6 Bypassschlitze frei); Bohrung Ø4,05 aufreiben; Magnet + Gegengewicht einkleben |
| 06 | Stator_Heckmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 189 x 180 | 828,1 g | stehend, Gitterflansch unten | Einsaetze (4x Motoradapter, 3x radial Heckkegel, 6x Gitterflansch, 4x Staenderaugen); Kabel-Langloch, 6 Kuehlluft-Hutzen (Muendung und Durchtritt frei), Kernloecher ADXL345 entgraten |
| 07 | Motoradapter | 1 | FDM (P2S) | PETG (bei > 60 °C im Probelauf: ASA oder SLS-PA12) | ISO 2768-m | 48 x 48 x 9 | 11,8 g | liegend, Augen oben | Bohrung Ø6,2 fuer DS18B20 frei |
| 08 | Heckkegel | 1 | FDM (P2S) | PETG | ISO 2768-m | 60 x 60 x 74,8 | 22,9 g | stehend, Spitze oben | Senkungen pruefen |
| 09 | Schutzgitter | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 4 | 64,5 g | liegend | Entgraten |
| 10 | Pruefring_Gehaeusebohrung | 1 | FDM (P2S) | PETG | ISO 2768-m | 158 x 158 x 15 | 36,8 g | stehend | nur Messung |
| 11 | Pruefstueck_Flansch | 1 | FDM (P2S) | PETG | ISO 2768-m | 94,4 x 63,3 x 6 | 15,6 g | liegend | Einsatz probeweise einschmelzen |
| 12 | Pruefstueck_Schaufelfuss | 1 | SLS | PA12 | ISO 2768-f | 28,8 x 12,7 x 5 | 1,4 g | beliebig | mit Nabe/Schaufeln bestellen; wie die Schaufeln **ohne Vapor Smoothing** |
| 13 | Pruefstueck_Nabensegment | 1 | SLS | PA12 | ISO 2768-f | 59,1 x 39 x 26,6 | 22,3 g | beliebig | mit Nabe/Schaufeln bestellen; 3 Nuten, Spiel 0,08 / 0,125 / 0,18 mm je Seite (1/2/3 Punkte) |
| 14 | Klemmring_Diffusor | 1 | FDM (P2S) | PETG | ISO 2768-m | 182 x 182 x 8 | 31,9 g | liegend | 8 Einsaetze |
| 15 | Klemmring_Ventilator | 1 | FDM (P2S) | PETG | ISO 2768-m | 182 x 182 x 8 | 32,7 g | liegend | 8 Einsaetze; 2 Stiftbohrungen Ø3 nachbohren, Stifte einpressen |
| 16 | Aderkrone_Diffusor | 1 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 183 x 183 x 35,1 | 23,0 g | stehend, Flansch unten | Dichtnut pruefen |
| 17 | Aderkrone_Ventilator | 1 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 183 x 183 x 35,1 | 24,7 g | stehend, Flansch unten | Stiftbohrungen Ø3 nachbohren |
| 18 | Daempferelement | 4 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 53,6 x 50 x 24 | 9,4 g | stehend, M3-Platte unten | Stuetze im Ringscheitel entfernen |
| 19 | Zentrierlehre (Montagehilfe) | 1 | FDM (P2S) | PETG | ISO 2768-m | 150,3 x 150,3 x 23 | 43,6 g | Griffsteg unten | keine |
| 20 | Ventilatortraeger | 1 | FDM (P2S) | PETG | ISO 2768-m | 199,9 x 130 x 8 | 181,5 g | liegend | 8 Einsaetze (4 Daempfer unten, 4 Zugentlastungen oben) |
| 21 | Fussplatte | 1 | FDM (P2S) | PETG | ISO 2768-m | 215 x 167 x 17 | 293,0 g | Unterseite unten | 4 Einsaetze M3 (Daempfer unten); Schiene + Rastnocken fuer den Kasten |
| 22 | Steuerkasten | 1 | FDM (P2S) | PETG | ISO 2768-m | 238 x 236 x 77 | 471,6 g | Boden unten | 7 Einsaetze M3 (Deckel), 2 (Haube), 2 M4 (Shunt, erst Stufe 2); C14-Ausschnitt mit dem Pruefteil 30 abgestimmt; Rastarm-Schlitze frei halten |
| 23 | Kastendeckel | 1 | FDM (P2S) | PETG | ISO 2768-m | 238 x 236 x 20 | 258,8 g | Oberseite unten | keine (Aufkleber "230 V") |
| 24 | *entfaellt (Rev. 5)* | - | - | - | - | - | - | - | Anschlussplatte: XT60 und GX12-8 sitzen in der Rueckwand des Steuerkastens |
| 25 | Kabelkanal | 4 | FDM (P2S) | PETG | ISO 2768-m | 80 x 31,6 x 16 | 11,4 g | Boden unten | keine |
| 26 | Kabelkanal_Deckel | 4 | FDM (P2S) | PETG | ISO 2768-m | 80 x 34,3 x 5,2 | 5,2 g | Oberseite unten | keine |
| 27 | Zugentlastung | 2 | FDM (P2S) | PETG | ISO 2768-m | 32 x 12 x 11,9 | 1,7 g | Grundplatte unten | keine |
| 28 | Beruehrungsschutz_230V | 1 | FDM (P2S) | PETG (rot oder mit Aufkleber "230 V") | ISO 2768-m | 93,5 x 59,3 x 48,8 | 27,4 g | Oberseite unten | keine |
| 29 | Fuss | 8 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | Ø24 x 8 | 1,9 g | Kontaktflaeche unten, 100 % Infill | keine (4 Fussplatte, 4 Kasten; nur Stand, keine Daempfung) |
| 30 | Pruefteil_C14_Ausschnitt | 1 | FDM (P2S) | PETG | ISO 2768-m | 192 x 52,8 x 3 | 20,7 g | liegend | Einbaustecker probeweise einrasten (1,5 / 2,0 / 2,5 mm) |
| 31 | Einlaufduese (Einlaufschutz, Rev. 5) | 1 | FDM (P2S) | PETG | ISO 2768-m | 216 x 216 x 30 | s. Pruefskript | Flansch unten | 8 Einsaetze Flansch + 6 Einsaetze Stirn; nur fuer Betrieb ohne Kanal statt Kupplung |
| 32 | Einlaufgitter (Einlaufschutz, Rev. 5) | 1 | FDM (P2S) | PETG | ISO 2768-m | 216 x 216 x 8 | s. Pruefskript | Nasen unten | Schlitz 8 mm; 6x M3 x 12 auf die Duese |

¹ Alternative: SLA Tough-Resin. FDM/PETG als Standard, da auf dem P2S druckbar.

## Kaufteile

| Bezeichnung | Anzahl | Bemerkung |
|---|---|---|
| **D-Power BULLET 4108-320** Brushless Motor & Regler System (Art.-Nr. BT4108320), KV 320, 2-6S, 40 A, max. 630 W, Ø47 x 35,9 mm, Welle Ø4, 196 g, Kabel 600 mm | **2** (1 Ersatz) | gekauft. Regler im Motor integriert, **kein separater ESC**. Lochbilder vor dem Druck messen (README "Motor vermessen") |
| **ESP32-DevKit, klassisch** (ANNAHME ESP32-DevKitC V4, 38 Pins, 54,4 x 27,9 mm; Masse `CTRL["esp_board"]`) + 2 Buchsenleisten 1 x 19 | 1 | Steuerung (Stufe 1); Firmware-Umstellung vom ESP32-S3 siehe Elektroschema Abschnitt 7 |
| Lochrasterplatine 50 x 70 mm + 4 Blechschrauben 2,5 x 6 | 1 | ESP32, Widerstand 330 Ω, Schraubklemmen 5 mm (3-polig x 2) |
| Widerstand 330 Ω 0,25 W | 1 | Signal GPIO25 -> Regler |
| **Netzteil Mean Well LRS-350-24** (24 V, 14,6 A, 350 W, 215 x 115 x 30 mm, 0,76 kg) | 1 | im Steuerkasten auf 4 Augen, 4 x **M4 x 8** + Scheiben 0,8 von unten, Kopf versenkt (Einschraubtiefe 2,2 mm <= 3 mm); **Schalter 115/230 V auf 230 V** |
| **C14-Einbaustecker mit 2-pol. Netzschalter und Sicherungshalter 5 x 20**, Snap-in, Ausschnitt 47,2 x 27,5 mm, Flachstecker 4,8 x 0,8 | 1 | Rueckwand Steuerkasten, liegend |
| **Feinsicherung T 5 A H 250 V, 5 x 20 mm, Keramik** | 2 | F1 im Einbaustecker + Ersatz (Bemessung Elektroschema Abschnitt 3) |
| Kaltgeraetekabel Schuko -> C13, 3G1,0 mm², ca. 2 m | 1 | einzige Zuleitung |
| **Not-Aus-Zwischenstecker** Schuko 230 V / 16 A, Pilztaster rastend, mit Wiederanlaufschutz | 1 | in der Zuleitung, nicht Teil des Kastens |
| Aderleitung H07V-K **1,0 mm²** braun, blau, gruen-gelb | je 0,3 m | Einbaustecker -> Netzteil (L, N, PE) |
| Vollisolierte Flachsteckhuelsen 4,8 x 0,8 fuer 0,5-1,5 mm² | 3 (+2) | am Einbaustecker |
| Isolierte Gabelkabelschuhe M3,5 fuer 0,5-1,5 mm² / fuer 4-6 mm² | 5 / 2 | Netzteilklemmen (L, N, FG, DC/DC-Zuleitung; AWG 12) |
| Silikonlitze **AWG 12 (3,3 mm²)** rot/schwarz | je 0,3 m | Netzteil Klemme 9/4 -> XT60 |
| **XT60** Einbaubuchse (female, mit Flansch) | 1 | Rueckwand Steuerkasten; Gegenstueck am Motorkabel (Lieferumfang Motor bzw. anloeten) |
| Rundsteckverbinder **GX12-8** Einbaubuchse + Kabelstecker | 1 | Rueckwand Steuerkasten; alle Signale (Stufe 1: Puls, GND; Stufe 2: I2C, Hall, 1-Wire; Belegung Elektroschema 4.1) |
| DC/DC-Wandler 24 -> 5 V, ≥ 1 A (ANNAHME 43 x 21 x 14 mm, `CTRL["dcdc"]`) | 1 | in der Mulde im Steuerraum, Kabelbinder |
| Mini-Flachsicherung **2 A** + Inline-Halter 0,5-1 mm² | 1 | F2 in der DC/DC-Zuleitung |
| Litze LiYY 0,5 mm² rot/schwarz | je 0,6 m | DC/DC-Zuleitung und 5 V |
| Litze LiYY 2 x 0,25 mm² | 0,5 m | Signal im Kasten |
| Kabelbinder 2,5 mm | 10 | Zugentlastung an den Bruecken im Kastenboden und an den Kabelkanaelen (AWG 12), Wandler |
| Aufkleber "Achtung 230 V" und "Netzteil vor dem ersten Einschalten auf 230 V stellen" | 1 / 2 | Haube 28; neben dem Einbaustecker und auf dem Kastendeckel |
| Zylinderschraube M3 x 10 | 4 | Daempfer unten an die Fussplatte (Einsaetze) |
| Zylinderschraube M3 x 10 | 7 | Kastendeckel in die Deckelbloecke |
| Zylinderschraube M3 x 8 + Mutter M3 | 8 + 8 | Kabelkanaele (2 je Kanal, Mutter im Kanal) |
| Zylinderschraube M3 x 8 | 2 | Haube 28 in die Einsaetze der Augen |
| Blechschraube 2,2 x 6,5 | 2 | XT60-Flansch |
| Reserve Stufe 2: **INA226**-Modul, Shunt 20 A / 75 mV (ANNAHME Lochabstand 70 mm), Leitung LiYCY 8 x 0,25 geschirmt (an die GX12-8), Gewindeeinsaetze M4 (2) | - | nicht Teil von Stufe 1; Mulde, Shunt-Augen und freie GX12-Pins im Kasten vorhanden |
| Servo-Verlaengerung 3-adrig | 1 | falls 600 mm Signalkabel nicht reichen |
| Hall-Sensor, digital, 3,3-V-tauglich, z. B. **TI DRV5023 (SOT-23)** | 1 | Tasche Ø3,4 in der Statornaben-Stirn (TO-92-Gehaeuse passt nicht) |
| Magnet NdFeB Ø2 x 2 mm + gleich schweres Gegengewicht | 1 + 1 | Rotoradapter, gegenueberliegende Taschen |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, Messing) | 66 | 6 Einlaufmodul + 17 Stator-Heckmodul + 6 Nabe + 8 Klemmring 14 + 8 Klemmring 15 + 8 Ventilatortraeger + 7 Kastendeckel + 2 Haube + 4 Fussplatte (Daempfer) |
| Senkschraube M3 x 6 (ISO 10642) | 6 | Spinner 3, Heckkegel 3 (radial) |
| Senkschraube M3 x 12 (ISO 10642) | 3 | Rotoradapter an Nabe (von hinten, Kopf buendig) |
| Zylinderschraube M3 x 8 (ISO 4762) | 18 | Motoradapter in Statornabe 4, Schutzgitter 6, Daempfer oben 4, Zugentlastungen 4 |
| Zylinderschraube M3 x 10 | 4 | Ventilatortraeger an die Anschraubaugen (von unten) |
| Zylinderschraube M3 x 12 | 10 | Einlauf/Stator-Heck 6, Motor an Motoradapter 4 (von hinten, Einschraubtiefe ca. 3 mm) |
| Zylinderschraube M3 x 14 | 8 | Einlauf-Vorderflansch + Krone 17 in Klemmring 15 (von hinten) |
| Zylinderschraube M3 x 14 | 4 | Laufrad an Glockenstirn (Einschraubtiefe ca. 3 mm) |
| Schrauben Diffusorflansch M3 | 8 | von der Diffusorseite durch Krone 16 in Klemmring 14; Laenge = Diffusorflanschdicke + 8 mm (bei 6 mm: M3 x 14) |
| Zylinderstift Ø3 x 12 (ISO 8734) | 2 | Klemmring 15 / Krone 17 / Einlaufmodul (Zentrierung) |
| **Silikonplatte 1,0 mm, 40 ± 5 Shore A**, Zuschnitt **38,2 x 467 mm** (462 mm + 5 mm Schaeftung) | 1 (+1 Ersatz) | **Haut**: glatte Kanalwand und Dichtung der Kupplung, ca. 20 g; 3 % Umfangs-, 7 % Axialvordehnung; nicht auf den Adern verklebt (Bericht 16.1) |
| Primer fuer Silikon/Polyolefine (z. B. Loctite SF 770) + Sekundenkleber (z. B. Loctite 406) | wenig | Haut in die Sitze der Kronen und Schaeftstoss der Haut |
| ADXL345-Modul (GY-291 o. ae.) + 2 Blechschrauben 2,5 x 8 | 1 | auf dem Sockel am Stator-Heckmodul, Stufe 2 ueber I2C an der GX12-8 (Lochbild ANNAHME, pruefen) |
| DS18B20 (wasserdichter Fuehler Ø6 oder TO-92) + Waermeleitpaste | 1 | im Motoradapter an der Motorunterseite; mit dem Hall-Sensor in einem 4-adrigen Kabel |
| Unterlegplatten 0,5-1 mm | nach Bedarf | Hoehenausgleich unter den Fuessen 29 (Ausrichten der Kupplung) |
| Stahlblech **1,0 mm** (vorhanden, bestellt **530 x 110 mm**), nach dem Rollen auf **519,5 x 109,5 mm** (20 mm Ueberlappung) gekuerzt | 1 | Containment, Bericht Abschnitt 9/10 |
| Schaumstoff-/Moosgummiband **5 x 3 mm, selbstklebend** | ca. 1,6 m | Rev. 5: Dichtnuten 5,5 x 1,5 an Krone 16 (zum Diffusor), Einlaufmodul vorn (zu Krone 17 bzw. Einlaufduese) und Einlaufmodul hinten (zum Stator-Heckmodul) |
| Dichtmasse (z. B. Silikon) | wenig | Kabel-Langloch aussen abdichten (Kuehlluftweg) |

Schraubenlaengen fuer Motor und Glocke gelten fuer die angenommene
Einschraubtiefe 3 mm; nach dem Vermessen anpassen. Entfallen gegenueber
Rev. 2: separater ESC 40 A. Entfallen gegenueber Rev. 3: 2 Schlauch-
schellen, 0,3-mm-Gummiband, 4 Gewindeeinsaetze des Staenders. Entfallen
mit dem Rev.-4-Nachtrag: Alu-Profile, Eckwinkel, Nutensteine,
**Gummi-Geraetefuesse** (ersetzt durch Fuesse 29 aus TPU 68D),
Netzteil GST360 mit Mini-Fit-Gegenstecker, Leistungsrelais mit Treiber,
Not-Aus-Taster und -Gehaeuse, ATO-Sicherungen 20 A, Kabelverschraubungen. Ventilator
und Kanal haben getrennte Unterbauten; die Kanalseite (Diffusor, Krone 16,
Klemmring 14) gehoert nicht zum Ventilator. Entfallen mit Rev. 5:
Anschlussplatte 24, Gewindeeinsaetze M5 und Schrauben M5 x 12,
Teilungsflansch-Schrauben, GX12-3 und GX16-8.

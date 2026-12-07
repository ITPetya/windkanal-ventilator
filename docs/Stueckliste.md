# Stueckliste (Rev. 3)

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

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 148,9 | 505,1 g | stehend, Diffusorflansch unten | Einsaetze (6x Rueckflansch); Vorderflansch: 8 Durchgangsbohrungen, 2 Stiftbohrungen Ø3 nachbohren; Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 60 x 60 x 54 | 17,5 g | stehend, Spitze oben | Stuetzen in der Kuppel entfernen; Senkungen pruefen |
| 03 | Nabe | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 39 | **50,3 g** (Rev. 2: 67,2 g) | beliebig | Entpulvern (9 Taschen, nach hinten offen); Nuten mit Pruefstueck 12 pruefen; Einsaetze (3x radial vorn, 3x hinten) |
| 04 | Schaufel_Rotor | 9 | SLS | PA12 | ISO 2768-f | 49,3 x 31,9 x 28,8 | 4,88 g | beliebig | Entpulvern; Fuss mit Pruefstueck 13 pruefen; alle 9 aus einem Baujob (gleiche Masse) |
| 05 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 52,4 | **29,2 g** (Rev. 2: 42,1 g) | beliebig | Entpulvern (3 Taschen nach hinten offen, 8 Lueftungsbohrungen frei); Bohrung Ø4,05 aufreiben; Magnet + Gegengewicht einkleben |
| 06 | Stator_Heckmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 189 x 180 | ca. 828 g | stehend, Gitterflansch unten | Einsaetze (4x Motoradapter, 3x radial Heckkegel, 6x Gitterflansch, 4x Staenderaugen); Kabel-Langloch, Kuehlluftbohrungen, Kernloecher ADXL345 entgraten |
| 07 | Motoradapter | 1 | FDM (P2S) | PETG (bei > 60 °C im Probelauf: ASA oder SLS-PA12) | ISO 2768-m | 48 x 48 x 9 | ca. 11,9 g | liegend, Augen oben | Bohrung Ø6,2 fuer DS18B20 frei |
| 08 | Heckkegel | 1 | FDM (P2S) | PETG | ISO 2768-m | 60 x 60 x 74,8 | 22,9 g | stehend, Spitze oben | Senkungen pruefen |
| 09 | Schutzgitter | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 4 | 64,5 g | liegend | Entgraten |
| 10 | Pruefring_Gehaeusebohrung | 1 | FDM (P2S) | PETG | ISO 2768-m | 158 x 158 x 15 | 36,8 g | stehend | nur Messung |
| 11 | Pruefstueck_Flansch | 1 | FDM (P2S) | PETG | ISO 2768-m | 94,4 x 63,3 x 6 | 15,6 g | liegend | Einsatz probeweise einschmelzen |
| 12 | Pruefstueck_Schaufelfuss | 1 | SLS | PA12 | ISO 2768-f | 28,8 x 12,7 x 5 | 1,4 g | beliebig | mit Nabe/Schaufeln bestellen |
| 13 | Pruefstueck_Nabensegment | 1 | SLS | PA12 | ISO 2768-f | 39 x 38,5 x 15,2 | 12,2 g | beliebig | mit Nabe/Schaufeln bestellen |
| 14 | Kupplungsring_Diffusor | 1 | FDM (P2S) | PETG | ISO 2768-m | 184 x 184 x 60,4 | 241,0 g | stehend, Stirnflaeche unten | 8 Einsaetze; Belueftungskanaele Ø1,2 frei |
| 15 | Kupplungsring_Ventilator | 1 | FDM (P2S) | PETG | ISO 2768-m | 184 x 184 x 60,4 | 232,7 g | stehend, Stirnflaeche unten | 8 Einsaetze; 2 Stiftbohrungen Ø3 nachbohren, Stifte einpressen |
| 16 | Kupplung_Faltenbalg | 1 | FDM (P2S) | **TPU 95A** | ISO 2768-m | 199,1 x 199,1 x 113,6 | 108,6 g | stehend, ohne Stuetzen | Dichtheit pruefen (Druckempfehlungen) |
| 17 | Ventilatorstaender | 1 | FDM (P2S) | PETG | ISO 2768-m | 200,9 x 130 x 8 | 182,7 g | liegend | 4 Einsaetze (Fuesse) |
| 18 | Daempferfuss | 4 | FDM (P2S) | **TPU 95A** | ISO 2768-m | 28,8 x 24 x 14 | 4,2 g | Ringachse senkrecht | keine |
| 19 | Zentrierlehre (Montagehilfe) | 1 | FDM (P2S) | PETG | ISO 2768-m | 150,3 x 150,3 x 35 | 60,6 g | Griffsteg unten | keine |

¹ Alternative: SLA Tough-Resin. FDM/PETG als Standard, da auf dem P2S druckbar.

## Kaufteile

| Bezeichnung | Anzahl | Bemerkung |
|---|---|---|
| **D-Power BULLET 4108-320** Brushless Motor & Regler System (Art.-Nr. BT4108320), KV 320, 2-6S, 40 A, max. 630 W, Ø47 x 35,9 mm, Welle Ø4, 196 g, Kabel 600 mm | **2** (1 Ersatz) | gekauft. Regler im Motor integriert, **kein separater ESC**. Lochbilder vor dem Druck messen (README "Motor vermessen") |
| ESP32-Entwicklungsboard | 1 | Servo-PWM 50 Hz, Hall-Eingang, I²C fuer INA226 |
| **INA226**-Modul (oder INA228) | 1 | High-Side zwischen Netzteil und Motor; **Shunt 2 mΩ, ≥ 3 W, Kelvin** (Messbereich 40,96 A). Fertigmodule haben oft 100 mΩ - Shunt tauschen bzw. extern anschliessen |
| **Netzteil 24 V, ≥ 15 A** (z. B. Mean Well LRS-450-24, 18,8 A) | 1 | 24 V ≤ 25,2 V (6S voll), Bericht Abschnitt 8/13 |
| Silikonlitze **AWG 12 (3,3 mm²)** rot/schwarz | je ca. 1 m | nur falls Verlaengerung noetig; fuer 40 A Dauerstrom |
| Servo-Verlaengerung 3-adrig | 1 | falls 600 mm Signalkabel nicht reichen |
| Hall-Sensor, digital, 3,3-V-tauglich, z. B. **TI DRV5023 (SOT-23)** | 1 | Tasche Ø3,4 in der Statornaben-Stirn (TO-92-Gehaeuse passt nicht) |
| Magnet NdFeB Ø2 x 2 mm + gleich schweres Gegengewicht | 1 + 1 | Rotoradapter, gegenueberliegende Taschen |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, Messing) | 49 | 6 Einlaufmodul + 17 Stator-Heckmodul + 6 Nabe + 8 Ring A + 8 Ring B + 4 Staender |
| Senkschraube M3 x 6 (ISO 10642) | 6 | Spinner 3, Heckkegel 3 (radial) |
| Senkschraube M3 x 12 (ISO 10642) | 3 | Rotoradapter an Nabe (von hinten, Kopf buendig) |
| Zylinderschraube M3 x 8 (ISO 4762) | 14 | Motoradapter in Statornabe 4, Schutzgitter 6, Daempferfuesse 4 |
| Zylinderschraube M3 x 10 | 4 | Staender an die Anschraubaugen (von unten) |
| Zylinderschraube M3 x 12 | 18 | Einlauf/Stator-Heck 6, Motor an Motoradapter 4 (von hinten, Einschraubtiefe ca. 3 mm), Einlauf-Vorderflansch in Ring B 8 (von hinten) |
| Zylinderschraube M3 x 14 | 4 | Laufrad an Glockenstirn (Einschraubtiefe ca. 3 mm) |
| Schrauben Diffusorflansch M3 | 8 | von der Diffusorseite in Ring A; Laenge = Diffusorflanschdicke + 6 mm (bei 6 mm: M3 x 12) |
| Zylinderstift Ø3 x 10 (ISO 8734) | 2 | Ring B / Einlaufmodul (Zentrierung) |
| Schlauchschelle, Spannbereich ca. 150-170 mm, Band 9 mm | 2 | Faltenbalg-Manschetten (Ø162,8) auf den Ringzapfen |
| Naturkautschuk-/Latexfolie **0,3 mm**, Zuschnitt 22 x 474 mm | 1 | Gummiband innen (glatte Kanalwand), stumpf zum Ring geklebt |
| Flexibler Kleber mit Offenzeit (MS-Polymer) + Sekundenkleber | wenig | Band in die Sitze / Bandnaht |
| ADXL345-Modul (GY-291 o. ae.) + 2 Blechschrauben 2,5 x 8 | 1 | auf dem Sockel am Stator-Heckmodul, SPI (Lochbild ANNAHME, pruefen) |
| DS18B20 (wasserdichter Fuehler Ø6 oder TO-92) + Waermeleitpaste | 1 | im Motoradapter an der Motorunterseite; mit dem Hall-Sensor in einem 4-adrigen Kabel |
| Unterlegplatten 0,5/1 mm (z. B. gedruckt) | nach Bedarf | Hoehenausgleich unter den Fuessen (Ausrichten der Kupplung) |
| Verzinktes Stahlband, **0,75 mm**, Zuschnitt **519 x 109,5 mm** | 1 | Containment, Bericht Abschnitt 9/10 |
| Moosgummi-Dichtband 3 mm | ca. 1,1 m | Dichtnuten Ring A (zum Diffusor) und Einlaufmodul (zu Ring B) |
| Dichtmasse (z. B. Silikon) | wenig | Kabel-Langloch aussen abdichten (Kuehlluftweg) |

Schraubenlaengen fuer Motor und Glocke gelten fuer die angenommene
Einschraubtiefe 3 mm; nach dem Vermessen anpassen. Entfallen gegenueber
Rev. 2: separater ESC 40 A. Ventilator und Kanal stehen auf getrennten
Fuessen; die Kanalseite (Diffusor + Ring A) gehoert nicht zum Ventilator.

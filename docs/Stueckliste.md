# Stueckliste (Rev. 3)

Begrenzungsquader und Massen aus `scripts/pruefskript.py` (tatsaechlich
berechnet). Toleranzklassen nach Auslegungsbericht Abschnitt 11.
Gegenueber Rev. 1 entfallen die Deckscheibe (in den Rotoradapter
integriert) und die Heckmodul-Aussenschale (mit dem Statormodul zum
Stator-Heckmodul zusammengelegt): 15 → 13 Teilnummern. Rev. 3: Motor
D-Power BULLET 4108-320 mit integriertem Regler (kein separater ESC),
Nabe und Rotoradapter erleichtert, Kuehlluftweg, groesserer Kabelkanal.

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 148,9 | 509,3 g | stehend, Diffusorflansch unten | Einsaetze (8x Diffusorflansch, 6x Rueckflansch); Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 60 x 60 x 54 | 17,5 g | stehend, Spitze oben | Stuetzen in der Kuppel entfernen; Senkungen pruefen |
| 03 | Nabe | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 39 | **50,3 g** (Rev. 2: 67,2 g) | beliebig | Entpulvern (9 Taschen, nach hinten offen); Nuten mit Pruefstueck 12 pruefen; Einsaetze (3x radial vorn, 3x hinten) |
| 04 | Schaufel_Rotor | 9 | SLS | PA12 | ISO 2768-f | 49,3 x 31,9 x 28,8 | 4,88 g | beliebig | Entpulvern; Fuss mit Pruefstueck 13 pruefen; alle 9 aus einem Baujob (gleiche Masse) |
| 05 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 52,4 | **29,2 g** (Rev. 2: 42,1 g) | beliebig | Entpulvern (3 Taschen nach hinten offen, 8 Lueftungsbohrungen frei); Bohrung Ø4,05 aufreiben; Magnet + Gegengewicht einkleben |
| 06 | Stator_Heckmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 189 | 777,4 g | stehend, Gitterflansch unten | Einsaetze (4x Motoradapter, 3x radial Heckkegel, 6x Gitterflansch); Kabel-Langloch und 8 Kuehlluftbohrungen entgraten |
| 07 | Motoradapter | 1 | FDM (P2S) | PETG (bei > 60 °C im Probelauf: ASA oder SLS-PA12) | ISO 2768-m | 48 x 48 x 9 | 12,0 g | liegend, Augen oben | keine |
| 08 | Heckkegel | 1 | FDM (P2S) | PETG | ISO 2768-m | 60 x 60 x 74,8 | 22,9 g | stehend, Spitze oben | Senkungen pruefen |
| 09 | Schutzgitter | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 4 | 64,5 g | liegend | Entgraten |
| 10 | Pruefring_Gehaeusebohrung | 1 | FDM (P2S) | PETG | ISO 2768-m | 158 x 158 x 15 | 36,8 g | stehend | nur Messung |
| 11 | Pruefstueck_Flansch | 1 | FDM (P2S) | PETG | ISO 2768-m | 94,4 x 63,3 x 6 | 15,6 g | liegend | Einsatz probeweise einschmelzen |
| 12 | Pruefstueck_Schaufelfuss | 1 | SLS | PA12 | ISO 2768-f | 28,8 x 12,7 x 5 | 1,4 g | beliebig | mit Nabe/Schaufeln bestellen |
| 13 | Pruefstueck_Nabensegment | 1 | SLS | PA12 | ISO 2768-f | 39 x 38,5 x 15,2 | 12,2 g | beliebig | mit Nabe/Schaufeln bestellen |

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
| NTC 10 kΩ oder Thermoelement Typ K + MAX31855 | 1 | Temperaturmessung Motorunterseite beim Probelauf |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, Messing) | 33 | 14 Einlaufmodul + 13 Stator-Heckmodul + 6 Nabe |
| Senkschraube M3 x 6 (ISO 10642) | 6 | Spinner 3, Heckkegel 3 (radial) |
| Senkschraube M3 x 12 (ISO 10642) | 3 | Rotoradapter an Nabe (von hinten, Kopf buendig) |
| Zylinderschraube M3 x 8 (ISO 4762) | 10 | Motoradapter in Statornabe 4, Schutzgitter 6 |
| Zylinderschraube M3 x 12 | 10 | Einlauf/Stator-Heck 6, Motor an Motoradapter 4 (von hinten, Einschraubtiefe ca. 3 mm) |
| Zylinderschraube M3 x 14 | 4 | Laufrad an Glockenstirn (Einschraubtiefe ca. 3 mm) |
| Schrauben Diffusorflansch M3 | 8 | Laenge nach Diffusor |
| Verzinktes Stahlband, **0,75 mm**, Zuschnitt **519 x 109,5 mm** | 1 | Containment, Bericht Abschnitt 9/10 |
| Moosgummi-Dichtband 3 mm | ca. 0,6 m | Diffusorflansch |
| Dichtmasse (z. B. Silikon) | wenig | Kabel-Langloch aussen abdichten (Kuehlluftweg) |

Schraubenlaengen fuer Motor und Glocke gelten fuer die angenommene
Einschraubtiefe 3 mm; nach dem Vermessen anpassen. Entfallen gegenueber
Rev. 2: separater ESC 40 A.

# Stueckliste (Rev. 2)

Begrenzungsquader und Massen aus `scripts/pruefskript.py` (tatsaechlich
berechnet). Toleranzklassen nach Auslegungsbericht Abschnitt 11.
Gegenueber Rev. 1 entfallen die Deckscheibe (in den Rotoradapter
integriert) und die Heckmodul-Aussenschale (mit dem Statormodul zum
Stator-Heckmodul zusammengelegt): 15 → 13 Teilnummern.

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 149 | 509,6 g | stehend, Diffusorflansch unten | Einsaetze (8x Diffusorflansch, 6x Rueckflansch); Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 60 x 60 x 54 | 17,5 g | stehend, Spitze oben | Stuetzen in der Kuppel entfernen; Senkungen pruefen |
| 03 | Nabe | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 39 | 67,2 g | beliebig | Entpulvern; Nuten mit Pruefstueck 12 pruefen; Einsaetze (3x radial vorn, 3x hinten) |
| 04 | Schaufel_Rotor | 9 | SLS | PA12 | ISO 2768-f | 49,3 x 31,9 x 28,8 | 4,88 g | beliebig | Entpulvern; Fuss mit Pruefstueck 13 pruefen; alle 9 aus einem Baujob (gleiche Masse) |
| 05 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 43,5 | 42,1 g | beliebig | Entpulvern; Magnet + Gegengewicht einkleben |
| 06 | Stator_Heckmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 178 | 713,6 g | stehend, Gitterflansch unten | Einsaetze (4x Motoradapter, 3x radial Heckkegel, 6x Gitterflansch); Kabelkanal entgraten |
| 07 | Motoradapter | 1 | FDM (P2S) | PETG | ISO 2768-m | 48 x 48 x 6 | 12,0 g | liegend | keine |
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
| Brushless-Aussenlaeufer, Referenz T-Motor MN2806 KV300 | 1 | **ANNAHME**, Bericht Abschnitt 8; bei anderem Motor Skripte 05 und 07 anpassen |
| ESC, 6S BLHeli_32, 40 A | 1 | **ANNAHME**; Drehrichtung im Uhrzeigersinn (von der Einlaufseite) einstellen |
| LiPo/Netzteil 6S (22,2-25,2 V) | 1 | je nach Laboraufbau |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, Messing) | 33 | 14 Einlaufmodul + 13 Stator-Heckmodul + 6 Nabe |
| Senkschraube M3 x 6 (ISO 10642) | 6 | Spinner 3, Heckkegel 3 (radial) |
| Senkschraube M3 x 6 | 4 | Motor an Motoradapter (von hinten) |
| Senkschraube M3 x 8 | 4 | Motoradapter in Statornabe |
| Zylinderschraube M3 x 12 (ISO 4762) | 9 | Einlauf/Stator-Heck 6, Rotoradapter/Nabe 3 |
| Zylinderschraube M3 x 18 | 4 | Laufrad an Motorglocke |
| Zylinderschraube M3 x 8 | 6 | Schutzgitter |
| Schrauben Diffusorflansch M3 | 8 | Laenge nach Diffusor |
| Verzinktes Stahlband, **0,75 mm**, Zuschnitt **519 x 109,5 mm** | 1 | Containment, Bericht Abschnitt 9/10 (Rev. 1: 0,5 mm) |
| Moosgummi-Dichtband 3 mm | ca. 0,6 m | Diffusorflansch |
| Hall-Sensor (z. B. A3144 o. ae., digital) | 1 | Tasche Ø3,4 in der Statornaben-Stirn |
| Magnet Ø3 x 2 mm (NdFeB) + gleich schweres Gegengewicht | 1 + 1 | Rotoradapter, gegenueberliegende Taschen |

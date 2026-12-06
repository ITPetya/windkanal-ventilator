# Stueckliste

Begrenzungsquader und Masse aus `scripts/pruefskript.py` (Etappe 5,
tatsaechlich berechnet, nicht geschaetzt). Toleranzklassen nach
Auslegungsbericht Abschnitt 11.

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 129 | 557,8 g | stehend, Diffusorflansch unten | Gewindeeinsaetze einschmelzen (8x diffusorseitig, 6x statorseitig); Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 56 x 56 x 48,5 | 11,0 g | stehend, Spitze oben | ggf. Trennnaht leicht schleifen |
| 03 | Nabe | 1 | SLS | PA12 | ISO 2768-f | 56 x 56 x 40 | 65,9 g | beliebig (keine Stuetzstruktur) | Entpulvern; Schwalbenschwanznuten mit Pruefstueck 14 pruefen |
| 04 | Schaufel_Rotor | 7 | SLS | PA12 | ISO 2768-f | 49,3 x 24,3 x 17,2 | 1,9 g | beliebig | Entpulvern; Fusspassung mit Pruefstueck 14/15 pruefen |
| 05 | Deckscheibe | 1 | SLS | PA12 | ISO 2768-f | 56 x 56 x 4 | 6,8 g | beliebig | Entpulvern |
| 06 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 52,8 x 52,8 x 16 | 22,5 g | beliebig | Entpulvern; M3-Durchgangsbohrungen ggf. nachbohren |
| 07 | Statormodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 41 | 222,9 g | stehend | Gewindeeinsaetze (6x rueckseitig, 4x Motoradapter, 1x Sensorboss); Leitschaufeln auf Stuetzstruktur-Reste pruefen |
| 08 | Motoradapter | 1 | FDM (P2S) | PETG | ISO 2768-m | 51,9 x 51,9 x 11 | 19,5 g | stehend | Gewindeeinsaetze (8x motorseitig, 3x Heckkegel) |
| 09 | Heckmodul_Aussenschale | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 49 | 160,6 g | stehend | Gewindeeinsaetze (6x Gitterflansch) |
| 10 | Heckkegel | 1 | FDM (P2S) | PETG | ISO 2768-m | 56 x 56 x 42,9 | 10,0 g | stehend, Spitze oben | ggf. kleine Stuetzstruktur an der Spitze entfernen |
| 11 | Schutzgitter | 1 | FDM (P2S) | PETG | ISO 2768-m | 180 x 180 x 4 | 64,5 g | liegend (flach) | Entgraten der Ringe |
| 12 | Pruefring_Gehaeusebohrung | 1 | FDM (P2S) | PETG | ISO 2768-m | 158 x 158 x 15 | 36,8 g | stehend | keine (nur Messung) |
| 13 | Pruefstueck_Flansch | 1 | FDM (P2S) | PETG | ISO 2768-m | 94,4 x 63,3 x 6 | 15,6 g | liegend | Gewindeeinsatz-Probeeinschmelzung |
| 14 | Pruefstueck_Schaufelfuss | 1 | SLS | PA12 | ISO 2768-f | 25 x 9 x 7 | 1,1 g | beliebig | Entpulvern; mitbestellen mit Nabe/Schaufeln |
| 15 | Pruefstueck_Nabensegment | 1 | SLS | PA12 | ISO 2768-f | 39,6 x 20 x 15 | 6,8 g | beliebig | Entpulvern; mitbestellen mit Nabe/Schaufeln |

¹ Alternative: SLA Tough-Resin, siehe Lastenheft-Werkstofftabelle. FDM/PETG
als Standardwahl, da auf dem bereits vorhandenen P2S druckbar.

## Kaufteile

| Bezeichnung | Anzahl | Bemerkung |
|---|---|---|
| Brushless-Aussenlaeufer, Referenz T-Motor MN2806 KV300 | 1 | **ANNAHME**, s. Bericht Abschnitt 8 - jedes 6S-faehige Motormodell dieser Groessenklasse (300-400 W, Ø Glocke ~35 mm) passt nach Anpassung von Motoradapter/Rotoradapter |
| ESC, 6S BLHeli_32, 40 A | 1 | **ANNAHME** |
| LiPo/Netzteil 6S (22,2-25,2 V) | 1 | je nach Laboraufbau |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, z. B. Messing) | ca. 50 Stk. | 8 (Diffusorflansch) + 6 (Einlauf/Stator) + 6 (Stator/Heck) + 6 (Gitterflansch) + 13 (Nabe) + 11 (Motoradapter) = 50 |
| Zylinderkopfschraube M3, Laenge nach Flanschdicke (8-16 mm) | ca. 55 Stk. | siehe Montageanleitung fuer Laengen je Verbindung |
| Verzinktes Stahlband, 0,5 mm dick, 517 x 95 mm | 1 Zuschnitt | Containment, s. Bericht Abschnitt 10 |
| Moosgummi-Dichtband, 3 mm, Ø ca. 172 mm Umfang | 1 Stk. | Diffusorflansch-Dichtung |
| Hall- oder Reflex-Drehzahlsensor | 1 | Montagepunkt am Statormodul-Gehaeuse (radial, auf Hoehe der Nabe), s. Montageanleitung |
| Magnet (fuer Hall-Variante), Ø ca. 3-4 mm | 1 | in der Deckscheibe oder im Rotoradapter einzukleben |

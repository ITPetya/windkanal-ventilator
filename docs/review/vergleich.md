# Vergleich vorher → nachher (automatisch erzeugt)

Erzeugt mit `scripts/review_vergleich.py` aus den Messdateien `review_vorher.json` (Rev. 1, Commit 97842db) und `review_nachher.json` (Rev. 2). Alle Schaufelwerte sind an der erzeugten Geometrie gemessen (Zylinderschnitte), nicht aus den Parametern abgeschrieben.

## Kennwerte gesamt

| Groesse | vorher | nachher | Richtwert |
|---|---|---|---|
| Schaufelzahl Rotor / Stator | 7 / 11 | 9 / 13 | teilerfremd |
| Verwindung Rotor (Staffelung Nabe−Spitze) | -40,2° | -40,3° | — |
| Drehrichtung | nicht festgelegt - aus Rotorgeometrie abgeleitet (guenstigster Fall) | Parameterdatei | festgelegt |
| Eulerarbeit Soll / aus Geometrie [J/kg] | 245,1 / 141,0 | 255,3 / 260,7 | ist ≈ soll |
| Inzidenzverlust Stator [Pa] | 101,0 | 0,6 | ≈ 0 |
| Restdrallverlust [Pa] | 3,4 | 0,0 | ≈ 0 |
| **Nutzbare Totaldruckerhoehung bei 0,30 m³/s [Pa]** | **34** | **254** | ≥ 250 |
| Spitzenspiel min / max ueber alle Schaufeln [mm] | 0,318 / 0,318 | 0,750 / 0,750 | 0,750 |
| Spitzenspiel Vorderkante / Mitte / Hinterkante [mm] | 0,318 / 0,711 / 0,318 | 0,750 / 0,750 / 0,750 | 0,750 |
| Spalt Schaufelwurzel/Nabe VK / HK [mm] | 0,37 / 0,37 | 0,00 / 0,00 | 0 |
| Abstand Rotoradapter–Nabe [mm] | 0,15 | 0,00 | 0 (Anlage) |
| Freie Nabenkontur (kein Bauteil bei r_Nabe−0,5) [mm] | 23,0 | 1,5 | nur Laufspalt |

### Rotor je Schnitt (1 = Nabe, 5 = Spitze)

| Schnitt | Sehne c [mm] | Solidity σ | Staffelung ξ [°] | Woelbung θ [°] | Lieblein D | de Haller | C_L erforderlich | ΔC_u aus Geometrie [m/s] |
|---|---|---|---|---|---|---|---|---|
| 1 | 25,7 → **27,8** | 0,97 → **1,27** | 22,6 → **21,5** | 32,0 → **37,0** | 0,521 → **0,443** | 0,782 → **0,773** | 1,43 → **1,02** | 11,41 → **14,25** |
| 2 | 23,3 → **34,6** | 0,59 → **1,10** | 44,3 → **43,0** | 12,5 → **17,6** | 0,461 → **0,343** | 0,790 → **0,791** | 1,13 → **0,60** | 7,66 → **10,04** |
| 3 | 21,3 → **37,2** | 0,42 → **0,94** | 54,1 → **52,8** | 6,8 → **10,6** | 0,397 → **0,272** | 0,838 → **0,836** | 1,03 → **0,47** | 4,21 → **8,20** |
| 4 | 19,6 → **37,4** | 0,33 → **0,81** | 59,4 → **58,3** | 4,4 → **7,5** | 0,357 → **0,228** | 0,870 → **0,867** | 0,97 → **0,41** | 2,65 → **6,95** |
| 5 | 18,2 → **36,3** | 0,27 → **0,70** | 62,8 → **61,8** | 3,2 → **5,8** | 0,330 → **0,201** | 0,892 → **0,889** | 0,94 → **0,38** | 1,86 → **5,90** |

### Soll-Drall je Schnitt

| Schnitt | r [mm] | ΔC_u Soll [m/s] |
|---|---|---|
| 1 | 28,0 → **30,0** | 15,20 → **14,77** |
| 2 | 44,3 → **45,3** | 9,60 → **9,78** |
| 3 | 56,1 → **56,6** | 7,58 → **7,83** |
| 4 | 65,8 → **66,0** | 6,47 → **6,71** |
| 5 | 74,2 → **74,2** | 5,73 → **5,97** |

### Stator je Schnitt

| Schnitt | Sehne c [mm] | Solidity σ | Staffelung ξ [°] | Woelbung θ [°] | Eintrittsmetallwinkel κ1 [°] | Inzidenz i [°] | Lieblein D | de Haller | Abstroemwinkel α3 [°] | richtig orientiert |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 21,8 → **20,1** | 1,29 → **1,32** | -18,0 → **13,4** | -33,8 → **41,0** | -34,9 → **31,6** | 64,4 → **2,9** | 0,433 → **0,406** | 0,799 → **0,814** | -8,0 → **-0,5** | **nein** → ja |
| 2 | 19,9 → **25,5** | 0,78 → **1,17** | -12,7 → **9,6** | -24,1 → **30,6** | -24,8 → **23,0** | 45,6 → **2,9** | 0,370 → **0,279** | 0,903 → **0,904** | -7,0 → **-0,7** | **nein** → ja |
| 3 | 18,3 → **28,0** | 0,57 → **1,02** | -10,3 → **7,7** | -19,4 → **25,6** | -20,0 → **18,7** | 31,8 → **2,9** | 0,371 → **0,238** | 0,936 → **0,935** | -6,5 → **-0,7** | **nein** → ja |
| 4 | 17,1 → **28,9** | 0,45 → **0,91** | -8,9 → **6,5** | -16,8 → **22,7** | -17,3 → **16,3** | 24,7 → **2,3** | 0,383 → **0,219** | 0,952 → **0,951** | -6,2 → **-0,6** | **nein** → ja |
| 5 | 16,0 → **28,8** | 0,38 → **0,81** | -7,9 → **5,8** | -15,1 → **20,8** | -15,5 → **14,6** | 20,8 → **1,3** | 0,398 → **0,211** | 0,962 → **0,961** | -6,1 → **-0,6** | **nein** → ja |

## Rundheit / Facettierung

| Datei | vorher | nachher |
|---|---|---|
| STEP Rotorschaufel | BSPLINE 32, PLANE 10; Facettenknicke < 30°: 31 (max 23,9°) | BSPLINE 2, CYLINDER 4, PLANE 7; Facettenknicke < 30°: 0 |
| STEP Statormodul (alt) | BSPLINE 351, CONE 8, CYLINDER 28, PLANE 24; Facettenknicke < 30°: 328 (max 3,2°) | — |
| STEP Stator-Heckmodul (neu) | — | BSPLINE 28, CONE 9, CYLINDER 37, PLANE 28; Facettenknicke < 30°: 0 |
| STEP Einlaufmodul | CONE 13, CYLINDER 24, PLANE 18; Facettenknicke < 30°: 0 | CONE 14, CYLINDER 23, PLANE 13; Facettenknicke < 30°: 0 |
| STEP Spinner | BSPLINE 2, CONE 2, CYLINDER 2, PLANE 4; Facettenknicke < 30°: 2 (max 29,2°) | CONE 3, CYLINDER 7, PLANE 3, REVOLUTION 2; Facettenknicke < 30°: 2 (max 3,3°) |
| STEP Heckkegel | BSPLINE 2, CONE 2, CYLINDER 2, PLANE 4; Facettenknicke < 30°: 2 (max 27,4°) | CONE 3, CYLINDER 7, PLANE 3, REVOLUTION 2; Facettenknicke < 30°: 0 |
| STL Einlaufmodul | 3418 Dreiecke, max. Sehnenfehler 0,419 mm; Kreis R79,0: ≈31-Eck | 26950 Dreiecke, max. Sehnenfehler 0,004 mm; Kreis R79,0: ≈323-Eck |
| STL Rotorschaufel | 356 Dreiecke, max. Sehnenfehler 0,209 mm | 51492 Dreiecke, max. Sehnenfehler 0,005 mm |
| STL Statormodul / Stator-Heckmodul | 5144 Dreiecke, max. Sehnenfehler 0,610 mm; Kreis R78,2: ≈29-Eck | 659680 Dreiecke, max. Sehnenfehler 0,004 mm; Kreis R78,2: ≈271-Eck |
| STL Nabe | 1708 Dreiecke, max. Sehnenfehler 0,098 mm; Kreis R25,3: ≈17-Eck | 6150 Dreiecke, max. Sehnenfehler 0,003 mm; Kreis R25,3: ≈18-Eck |
| STL Spinner | 24058 Dreiecke, max. Sehnenfehler 0,159 mm; Kreis R13,7: ≈19-Eck | 63906 Dreiecke, max. Sehnenfehler 0,008 mm; Kreis R27,0: ≈162-Eck |
| **STL alle Teile: groesster Sehnenfehler** | **0,610 mm** | **0,009 mm** |
| GLB Einlaufmodul | 3196 Dreiecke, max. Sehnenfehler 0,615 mm; Kreis R79,0: ≈28-Eck | 14994 Dreiecke, max. Sehnenfehler 0,018 mm; Kreis R79,0: ≈187-Eck |
| GLB Rotorschaufel | 322 Dreiecke, max. Sehnenfehler 0,207 mm | 19268 Dreiecke, max. Sehnenfehler 0,017 mm |
| GLB Statormodul / Stator-Heckmodul | 4760 Dreiecke, max. Sehnenfehler 0,896 mm; Kreis R78,2: ≈24-Eck | 248668 Dreiecke, max. Sehnenfehler 0,024 mm; Kreis R78,2: ≈152-Eck |
| GLB Nabe | 1682 Dreiecke, max. Sehnenfehler 0,208 mm; Kreis R25,3: ≈17-Eck | 3866 Dreiecke, max. Sehnenfehler 0,019 mm; Kreis R25,3: ≈18-Eck |
| GLB Spinner | 21564 Dreiecke, max. Sehnenfehler 0,202 mm; Kreis R13,7: ≈15-Eck | 23994 Dreiecke, max. Sehnenfehler 0,025 mm; Kreis R27,0: ≈69-Eck |
| **GLB alle Teile: groesster Sehnenfehler** | **0,896 mm** | **0,026 mm** |


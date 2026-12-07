# Design-Review Axialventilator (Rev. 1 → Rev. 2)

Gegenstand: Stand Rev. 1 (Commit `97842db`). Alle Ist-Werte in Schritt 1
sind **an der erzeugten Geometrie gemessen** (`scripts/design_review.py`:
Zylinderschnitte der Schaufel-Solids, BRepExtrema-Abstaende in der
Baugruppe, Flaechentypen der STEP-Dateien, Sehnenfehler der STL/GLB gegen
das exakte BREP), nicht aus der Parameterdatei abgeschrieben. Rohdaten:
`docs/review/review_vorher.json`, `docs/review/review_nachher.json`.

Bewertungsmassstab (uebliche Auslegungswerte fuer einstufige
Axialventilatoren mit Nachleitrad, Eck "Ventilatoren", Dixon
"Fluid Mechanics and Thermodynamics of Turbomachinery", Lieblein 1953,
Carter 1950):

- Diffusionszahl nach Lieblein D < 0,45 (Abloesegrenze ca. 0,6)
- de-Haller-Verhaeltnis W2/W1 bzw. C3/C2 > 0,72
- Solidity Rotor ca. 1,0-1,3 an der Nabe, 0,6-0,8 an der Spitze
- erforderlicher Auftriebsbeiwert C_L ≲ 0,8-1,0 bei Re ≈ 5·10⁴
- Woelbung so, dass nach Abzug der Minderumlenkung (Carter:
  δ = m·θ/√σ, m = 0,23 + κ2/500) die geforderte Umlenkung erreicht wird
- Inzidenz am Stator |i| ≲ 5°; Leitrad muss den Drall des Rotors aufnehmen
- Rotor/Stator-Schaufelzahlen teilerfremd

---

## Schritt 1: Pruefung des Ist-Zustands (Rev. 1)

### 1.1 Rotor (Z = 7)

| Groesse | Schnitt 1 (Nabe, r = 28) | 2 (r = 44) | 3 (r = 56) | 4 (r = 66) | 5 (Spitze, r = 74) | Richtwert | Bewertung |
|---|---|---|---|---|---|---|---|
| Sehne c [mm] | 25,7 | 23,3 | 21,3 | 19,6 | 18,2 | aus σ | zur Spitze verjuengt - falsche Richtung fuer freien Wirbel |
| Solidity σ | 0,97 | 0,59 | 0,42 | 0,33 | **0,27** | 1,0-1,3 / 0,6-0,8 | **Spitze um 55-65 % zu klein** |
| Staffelung ξ [°] | 22,6 | 44,3 | 54,1 | 59,4 | 62,8 | — | plausibel |
| Verwindung Nabe→Spitze | 40,2° | | | | | ≈ β-Verlauf | in Ordnung |
| Woelbung θ vorhanden [°] | 32,0 | 12,5 | 6,8 | 4,4 | **3,2** | — | — |
| Woelbung θ erforderlich (Carter, bei dieser σ) [°] | 48,2 | 21,5 | 14,1 | 11,0 | 9,5 | — | **nur 34-66 % der noetigen Woelbung** (Minderumlenkung nicht beruecksichtigt) |
| Diffusionszahl D | **0,521** | **0,461** | 0,397 | 0,357 | 0,330 | < 0,45 | Nabe und Schnitt 2 ueberschritten |
| de Haller W2/W1 | 0,782 | 0,790 | 0,838 | 0,870 | 0,892 | > 0,72 | erfuellt |
| C_L erforderlich | **1,43** | **1,13** | **1,03** | 0,97 | 0,94 | ≲ 0,8-1,0 | ueberall zu hoch belastet |
| ΔC_u Soll / aus Geometrie [m/s] | 15,2 / 11,4 | 9,6 / 7,7 | 7,6 / 4,2 | 6,5 / 2,7 | 5,7 / **1,9** | Ist ≈ Soll | 75 % → 32 % |
| Profildicke an VK/HK | 0 (Schneide) | | | | | SLS ≥ 1,0 mm | **nicht druckbar / bruchgefaehrdet** |

### 1.2 Stator (Z = 11)

| Groesse | Schnitt 1 | 2 | 3 | 4 | 5 | Richtwert | Bewertung |
|---|---|---|---|---|---|---|---|
| Sehne c [mm] | 21,8 | 19,9 | 18,3 | 17,1 | 16,0 | — | — |
| Solidity σ | 1,29 | 0,78 | 0,57 | 0,45 | 0,38 | ≈ 1,0-1,4 | aussen klein |
| Woelbung θ [°] | 33,8 | 24,1 | 19,4 | 16,8 | 15,1 | — | gewoelbt, aber … |
| Eintrittsmetallwinkel κ1 [°] (in Drallrichtung positiv) | **−34,9** | **−24,8** | **−20,0** | **−17,3** | **−15,5** | +α2 = +37 … +16 | **spiegelverkehrt** |
| Inzidenz i [°] | **64** | **46** | **32** | **25** | **21** | \|i\| ≲ 5 | Stroemung loest ab |
| Diffusionszahl D (Soll-Dreieck) | 0,433 | 0,370 | 0,371 | 0,383 | 0,398 | < 0,45 | formal erfuellt |
| de Haller C3/C2 | 0,799 | 0,903 | 0,936 | 0,952 | 0,962 | > 0,72 | formal erfuellt |

**Sind die Leitschaufeln gewoelbte Profile, die den Drall herausnehmen?**
Gewoelbt ja (Kreisbogen 15-34°), aber **in die falsche Richtung**: Rotor
und Stator wurden mit derselben Profilfunktion und demselben Vorzeichen
des Staffelungswinkels erzeugt (`_geom_utils.loft_blade`), beide
Schaufelreihen neigen sich in dieselbe Umfangsrichtung. Fuer jede der
beiden moeglichen Drehrichtungen ist damit genau eine Reihe falsch; im
guenstigsten Fall (Rotor richtig) trifft der Drall die Leitschaufeln mit
21-64° Inzidenz. Die Leitschaufeln nehmen den Drall nicht heraus.
Eine Drehrichtung war im ganzen Projekt nicht festgelegt.

### 1.3 Spitzenspiel (gemessen in der Baugruppe, BRepExtrema)

| Position | Spiel [mm] |
|---|---|
| alle 7 Schaufeln (0°, 51°, 103°, 154°, 206°, 257°, 309°), jeweils Minimum | **0,318** (identisch) |
| entlang der Spitzensehne: Vorderkante / 25 % / Mitte / 75 % / Hinterkante | **0,318** / 0,568 / 0,711 / 0,563 / **0,318** |
| Soll / Untergrenze Toleranzbudget (Bericht Abschn. 11) | 0,75 / 0,50 |

Ursache: Der Spitzenschnitt war eine **Ebene** x = 74,25 mm statt eines
Zylinders. Punkte der Spitzensehne mit Umfangsversatz y liegen auf
r = √(74,25² + y²) > 74,25 mm. Das Pruefskript hatte das Spiel nur
analytisch aus den Parametern "nachgewiesen" (0,750 mm). Ebenso entsteht
an der Wurzel ein Spalt von 0,37 mm zwischen Profil und Nabenzylinder
an Vorder- und Hinterkante.

### 1.4 Rund oder polygonal?

| Format | Befund (gemessen) |
|---|---|
| **STEP** Gehaeuse, Nabe, Adapter | echte Zylinder-/Kegel-/Ebenenflaechen - rund |
| **STEP** Spinner, Heckkegel | B-Spline-Loft durch Kreise: Querschnitte rund, aber Knick 27-29° am Uebergang zur Spitze |
| **STEP** Rotorschaufel | **polygonal**: Loft durch Polylinien (33 Punkte je Profil) → 32 B-Spline-Streifen, 31 Facettenknicke bis **23,9°** |
| **STEP** Leitschaufeln | **polygonal**: 351 B-Spline-Streifen, 328 Facettenknicke bis 3,2° |
| **STL** (Fertigung) | **polygonal**: Toleranz wurde von CadQuery **relativ** zur Kantenlaenge interpretiert (Winkel 0,5 rad = 28,6°); Ø158 als 31-Eck, Nabe als 17-Eck, groesster Sehnenfehler **0,61 mm** (Lastenheft 0,01 mm) |
| **GLB** (Viewer) | **polygonal**: Ø158 als 28-Eck, Stator-Aussenschale 24-Eck, Sehnenfehler bis **0,90 mm**; die Normalenglaettung kaschiert das nur in der Schattierung, die Silhouette bleibt eckig |

### 1.5 Nachrechnung: erreicht der Rotor 250 Pa bei 0,30 m³/s?

Vorgehen je Schnitt (`design_review.aero_review`): Abstroemwinkel aus dem
gemessenen Hinterkanten-Metallwinkel plus Minderumlenkung nach Carter
(Gitter, gilt fuer σ ≳ 1) bzw. aus der Profiltheorie des Einzelprofils
(C_L = 0,9·2π·(α + θ/2), fuer σ ≲ 0,5), linear dazwischen gewichtet →
erreichtes ΔC_u → Eulerarbeit w = U·ΔC_u. Druck: Δp = ρ·η·w mit
η = η_h − Δη_Spalt = 0,85 − 2·δ/h = 0,816. Verluste am Stator:
Stossverlust ½ρ(C2·sin i)² und Restdrall ½ρC_u3². Mittelung
flaechengewichtet ueber den Ringquerschnitt.

| | Wert |
|---|---|
| geforderte Eulerarbeit (mit Spaltverlust) | 255 J/kg (Rev. 1 rechnete ohne Spaltverlust mit 245 J/kg) |
| **erreichte Eulerarbeit aus der Geometrie** | **141 J/kg (58 %)** |
| ρ·η·w (idealer Stator) | **138 Pa** |
| Stossverlust am spiegelverkehrten Stator | 101 Pa |
| Restdrall (optimistisch, falls die Stroemung anliegt) | 3 Pa |
| **nutzbare Totaldruckerhoehung** | **ca. 34 Pa** (Soll 250 Pa) |

**Ergebnis: nein.** Selbst mit einem korrekt orientierten Stator liefert
der Rotor nur ca. 138 Pa. Fuer 250 Pa muesste er nach den
Aehnlichkeitsgesetzen (Δp ~ n²) mit ca. 7400 1/min laufen, ausserhalb
der zulaessigen Spanne 4000-6000 1/min. Hinzu kommt: Mit Spaltverlust
gerechnet liegt die Potentialwirbel-Nabenmarge bei D_Nabe = 56 mm nur
noch bei 1,8 % (Abstroemwinkel an der Nabe β2 = 0,8°). Die Nabe war damit
an der Grenze des Machbaren.

### 1.6 Die 10 groessten Schwaechen, nach Wirkung sortiert

| # | Schwaeche | Wirkung |
|---|---|---|
| 1 | **Laufrad nicht mit der Antriebsseite verbunden:** Die Bohrungen Lochkreis 42 des Rotoradapters liegen im Zapfen (r = 15) und schneiden kein Material; der Zapfen sitzt in der Deckscheibenbohrung statt in der Nabe; zwischen Deckscheibe und Adapterflansch 4 mm Luft (gemessen 0,15 mm radial, 0 mm³ Ueberdeckung mit der Nabe). | Ventilator funktionsunfaehig; sicherheitskritisch |
| 2 | **Leitschaufeln spiegelverkehrt** (Inzidenz 21-64°), Drehrichtung nirgends festgelegt. | ca. 100 Pa Verlust, Drall bleibt im Kanal |
| 3 | **Rotor zu wenig Schaufelflaeche und Woelbung aussen** (σ_Spitze 0,27; θ_Spitze 3,2° statt 9,5°; Minderumlenkung nicht beruecksichtigt; D_Nabe 0,52). | nur 58 % der Arbeit, max. 138 Pa statt 250 Pa |
| 4 | **Motorglocke kollidiert mit der Statornabe:** Nach den eigenen Motorparametern ragt die rotierende Glocke Ø34,8 ca. 23 mm in die Statornabenbohrung Ø33,9 (0,45 mm Uebermass). Der Motor war nicht im Modell, deshalb hat das Pruefskript das nicht gefunden. | blockiert / schleift |
| 5 | **Spitzenspiel nur 0,32 mm** an Vorder- und Hinterkante (ebener statt zylindrischer Spitzenschnitt), unter der Budget-Untergrenze 0,50 mm. | Anstreifen bei normaler FDM-Bohrungstoleranz |
| 6 | **Polygonale Geometrie:** Schaufeln aus 32 ebenen Streifen mit Knicken bis 24°, Vorder-/Hinterkante als Schneide mit Dicke 0, STL/GLB mit relativer Toleranz (bis 0,61 / 0,90 mm). | Profilverluste, Schaufel nicht SLS-gerecht, ungenaue Druckdaten |
| 7 | **Achskette fehlerhaft:** Die Zentrierbunde greifen nicht (3 mm Luft zwischen den Modulflanschen, Bund endet vor der Tasche); Gewindeeinsaetze 5,7 mm stecken in 5 bzw. 4 mm dicken Flanschen. | Gehaeuse nicht zentriert, Spitzenspiel nicht gesichert |
| 8 | **Nabenkontur unterbrochen:** 23 mm freiliegende Glocke Ø34,8 zwischen Ø56-Nabe und Statornabe; stumpfer Heckkegel (Halbwinkel ca. 35°); Spinner und Heckkegel innen verschraubt, die Schrauben sind nicht erreichbar. | Abloesung an Nabe/Heck, nicht montierbar |
| 9 | **Funktionsdetails:** Drehzahlsensor ca. 50 mm vom Magneten entfernt, hinter den Leitschaufeln (funktioniert nicht); Kabelkanal 4 mm breit in einer ca. 2 mm dicken Leitschaufel (offener Schlitz); Motoradapter mit Gewindeeinsaetzen gegen das Motorgewinde (nicht verspannbar), Kabelbohrung schneidet die Motorbohrungen. | Messung und Montage nicht moeglich |
| 10 | **Vereinfachungspotential:** Statormodul und Heckmodul sind getrennt (eine Flanschtrennstelle mit 6 Schrauben, 6 Einsaetzen, Bund). Die Deckscheibe ist ein eigenes Teil mit 7 Schrauben und 7 Einsaetzen, obwohl der Rotoradapter ohnehin an derselben Flaeche sitzt. Das Einlaufmodul ist mit 558 g massiv (Loft-Konus mit bis 20 mm Wand). | Teile-, Schrauben- und Druckaufwand |

Weiterer Befund ausserhalb der Top 10: In der Explosionsansicht wurden alle Teile
nach Montagereihenfolge axial verschoben. Dadurch flog z.B. der Spinner
(Montageschritt 11) um +220 mm von vorn durch die ganze Baugruppe nach
hinten.

---

## Schritt 2: Ueberarbeitung (Rev. 2)

### 2.1 Rotor neu ausgelegt

- D_Nabe 56 → **60 mm** (obere Grenze der Vorgabe): Nabenmarge 1,8 % → 14,5 %,
  β2 an der Nabe 0,8° → 6,9°.
- Arbeitszahl mit Spaltverlust: η_aero = 0,85 − 2·0,75/44,25 = 0,816 →
  w = 255 J/kg (Leistungsbilanz unveraendert, η_Rest = 0,78).
- **Z = 9**, Solidity linear **1,30 (Nabe) → 0,70 (Spitze)**, daraus Sehne
  27 → 37 mm (zur Spitze zunehmend, wie es der freie Wirbel verlangt).
- Woelbung aus Zu-/Abstroemwinkel **mit Minderumlenkung nach Carter**
  (iterativ): θ = 41° (Nabe) … 6° (Spitze), Staffelung 19° → 61°
  (Verwindung 42°).
- Profil: Kreisbogen-Skelettlinie + NACA-4-Ziffern-Dicke (runde Nase),
  t/c 10 % → 7 %, Hinterkante 1,0 mm (SLS-Mindestwand).
- Schnitte liegen auf **Zylinderflaechen** (nicht in Ebenen), Stapelung im
  Flaechenschwerpunkt, B-Spline-Loft (2 glatte Flaechen statt 32 Streifen),
  Spitze mit dem exakten Zylinder r = 74,25 mm beschnitten.
- Wurzel: **Plattform** (Aussenflaeche = Nabenzylinder) + Schwalbenschwanz,
  Nut in der Nabe mit passender Plattformtasche.
- Ergebnis: D ≤ 0,437, de Haller ≥ 0,773 an allen Schnitten.

### 2.2 Stator neu ausgelegt

- **Z = 13** (teilerfremd zu 9), Solidity 1,35 → 0,80.
- Eintrittsmetallwinkel = α2 **in Drallrichtung** (Vorzeichen aus
  `ROTATION_SIGN`), Austritt mit Ueberumlenkung nach Carter
  (κ2 = −6 … −10°) → drallfreie Abstroemung; Woelbung 45° … 22°.
- D ≤ 0,401, de Haller ≥ 0,814.

### 2.3 Geometrie rund und fein vernetzt

- Gehaeuse, Nabe, Adapter: Rotationsprofile (`revolve`) → exakte Zylinder,
  Kegel und Ebenen. Spinner (Ellipse) und Heckkegel (Parabel) sind echte
  Rotationsflaechen.
- STL: **absoluter** Sehnenfehler 0,01 mm (`exportStl(..., relative=False)`),
  Winkel 5°. Die Lastenheft-Winkeltoleranz von 0,5° wurde bewusst gelockert:
  Bei 0,5° ergaebe die Schaufelnase (Radius < 1 mm) mehr als 100 MB je
  Schaufel, ohne Genauigkeitsgewinn. Massgebend bleibt der Sehnenfehler
  von 0,01 mm.
- GLB: absolut 0,03 mm / 8° (Kreise im Viewer ca. 110- bis 200-Ecke).

### 2.4 Gehaeuse und Baugruppe vereinfacht/korrigiert

- **Statormodul + Heckmodul → ein Stator-Heckmodul** (eine Trennstelle,
  6 Schrauben und 6 Einsaetze weniger, 178 mm hoch, passt in den P2S).
- **Deckscheibe → im Rotoradapter integriert** (Deckplatte Ø60 haelt die
  Schaufeln). Dazu ein **Nabenmantel** ueber der Motorglocke bis 1,5 mm vor
  die Statornabe: die Nabenkontur ist durchgehend Ø60.
- Laufrad-Verbindung korrigiert: Zapfen in der Nabenbohrung, 3x M3 Platte →
  Nabe, 4x M3 durch Zapfen und Platte in die Glockenstirn.
- Motor (vereinfacht, rotierende Glocke + stehende Grundplatte) im Modell;
  er sitzt jetzt **vor** der Statornabe (Motoradapter buendig in einer
  Tasche); Motorschrauben durch die hohle Statornabe zugaenglich.
- Einlaufmodul als duennwandiges Rotationsprofil (Wand 4 mm), 45°-Stuetz-
  kegel unter dem Rueckflansch (zugleich obere Blechschulter).
- **Achskette aus den Bauteilmassen** (`params.AXIAL`): Flansche liegen satt
  an, Zentrierbund 3 mm in 3,3 mm tiefer Tasche, Containment deckt Laufrad
  ± eine mittlere Sehne ab.
- Spinner/Heckkegel: Ring ueber einen Bund, 3 radiale Senkschrauben (von
  aussen montierbar).
- Kabel durch eine eigene **Kabelstrebe** (symmetrisches Profil, Kanal Ø4,5)
  in der drallfreien Zone hinter dem Stator.
- Hall-Sensor-Tasche in der Statornaben-Stirn, Magnet und gleich schweres
  Gegengewicht im Ring am Mantelende (1,5 mm Abstand).
- Containment-Blech 0,5 → **0,75 mm**: Die neue Schaufel ist mit 4,88 g
  schwerer (E = 2,45 J bei 1,2 n); bei 0,5 mm bliebe nur Faktor 1,15,
  bei 0,75 mm Faktor 2,6 (Bericht Abschnitt 9).
- Teile: 15 → 13 Teilnummern; 50 → 33 Gewindeeinsaetze; 55 → 41 Schrauben.

### 2.5 Explosionsansicht

Explosionsvektoren werden in `scripts/assembly.py` je Teil festgelegt und
ueber `parts.json` an den Viewer gegeben: Das Stator-Heckmodul bleibt
stehen. Motoradapter, Motor, Rotoradapter, Nabe, Spinner und Einlaufmodul
wandern in dieser Reihenfolge stromauf, Heckkegel und Schutzgitter
stromab - nur entlang der Achse. Alle 9 Schaufeln wandern mit der Nabe und
zusaetzlich gleichmaessig 70 mm radial nach aussen.

---

## Schritt 3: Vergleich vorher/nachher

Die Werte unten sind an der Rev.-2-Geometrie **gemessen**, mit demselben
Skript wie in Schritt 1. Kurzfassung:

| Kriterium | Rev. 1 | Rev. 2 | Ziel |
|---|---|---|---|
| Nutzbare Totaldruckerhoehung bei 0,30 m³/s, 5500 1/min | **34 Pa** | **254 Pa** | 250 Pa |
| Eulerarbeit aus Geometrie / Soll | 58 % | 102 % | 100 % |
| Lieblein D Rotor max (gemessen) | 0,521 | 0,443 | < 0,45 |
| de Haller Rotor min | 0,782 | 0,773 | > 0,72 |
| Solidity Rotor Nabe / Spitze | 0,97 / 0,27 | 1,27 / 0,70 | 1,0-1,3 / 0,6-0,8 |
| Stator-Inzidenz max | 64° (spiegelverkehrt) | 2,9° | ≲ 5° |
| Restdrall hinter Stator α3 | −8° (bei anliegender Stroemung) | −0,7° | 0 |
| Spitzenspiel min (9 Schaufeln, entlang Spitze) | 0,318 mm | 0,750 mm | 0,75 mm |
| Rotorschaufel STEP: Flaechen / Facettenknicke | 32 Streifen / 31 (max 24°) | 2 glatte B-Splines / 0 | glatt |
| STL groesster Sehnenfehler | 0,610 mm | 0,009 mm | 0,01 mm |
| GLB groesster Sehnenfehler | 0,896 mm | 0,026 mm | (Viewer 0,03 mm) |
| Pruefskript | 7 Pruefungen, Spiel nur analytisch | **25/25 bestanden**, gemessen | — |

Hinweise zur Lesart der Tabellen:

- Die gemessenen Profilwerte weichen etwas von den Auslegungswerten ab
  (Abschnitt 6/7 im Bericht), z. B. Woelbung Nabe 37,0° statt 41,4°: Der
  Zylinderschnitt misst die Metallwinkel an der gerundeten Nase bzw. der
  1-mm-Hinterkante, nicht an der idealen Skelettlinie. Die daraus
  berechnete Umlenkung (ΔC_u Nabe 14,25 statt 14,77 m/s, aussen leicht
  darueber) ergibt im Mittel 102 % der Sollarbeit.
- "Verwindung" ist in beiden Staenden ca. 40°: Die Verwindung war in
  Rev. 1 nicht das Problem, sondern Solidity und Woelbung.
- STL Nabe "≈18-Eck, R25,3": Die Schnittebene liegt im Bereich der 9 Nuten;
  die Kontur besteht dort aus 18 Kreisbogenstuecken zwischen den Nuten,
  die n-Eck-Schaetzung ist an dieser Stelle nicht aussagekraeftig. Der
  gemessene Sehnenfehler der Nabe betraegt 0,003 mm.
- Spinner R13,7 → R27,0: Die Messebene trifft in Rev. 2 einen anderen
  Radius (neue Spinnerform), deshalb keine direkt vergleichbare Zahl.
- Der kleinste Abstand rotierend/stehend (0,50 mm) liegt im Motor
  (Glocke/Grundplatte, Kaufteil-Ersatzmodell). Laufrad/Gehaeuse: 0,75 mm,
  Nabenmantel/Statornabe: 1,5 mm (= "freie Nabenkontur" 1,5 mm).


### Vollstaendige Vergleichstabellen (automatisch erzeugt)

Erzeugt mit `scripts/review_vergleich.py` aus den Messdateien `review_vorher.json` (Rev. 1, Commit 97842db) und `review_nachher.json` (Rev. 2). Alle Schaufelwerte sind an der erzeugten Geometrie gemessen (Zylinderschnitte), nicht aus den Parametern abgeschrieben.

#### Kennwerte gesamt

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

#### Rotor je Schnitt (1 = Nabe, 5 = Spitze)

| Schnitt | Sehne c [mm] | Solidity σ | Staffelung ξ [°] | Woelbung θ [°] | Lieblein D | de Haller | C_L erforderlich | ΔC_u aus Geometrie [m/s] |
|---|---|---|---|---|---|---|---|---|
| 1 | 25,7 → **27,8** | 0,97 → **1,27** | 22,6 → **21,5** | 32,0 → **37,0** | 0,521 → **0,443** | 0,782 → **0,773** | 1,43 → **1,02** | 11,41 → **14,25** |
| 2 | 23,3 → **34,6** | 0,59 → **1,10** | 44,3 → **43,0** | 12,5 → **17,6** | 0,461 → **0,343** | 0,790 → **0,791** | 1,13 → **0,60** | 7,66 → **10,04** |
| 3 | 21,3 → **37,2** | 0,42 → **0,94** | 54,1 → **52,8** | 6,8 → **10,6** | 0,397 → **0,272** | 0,838 → **0,836** | 1,03 → **0,47** | 4,21 → **8,20** |
| 4 | 19,6 → **37,4** | 0,33 → **0,81** | 59,4 → **58,3** | 4,4 → **7,5** | 0,357 → **0,228** | 0,870 → **0,867** | 0,97 → **0,41** | 2,65 → **6,95** |
| 5 | 18,2 → **36,3** | 0,27 → **0,70** | 62,8 → **61,8** | 3,2 → **5,8** | 0,330 → **0,201** | 0,892 → **0,889** | 0,94 → **0,38** | 1,86 → **5,90** |

#### Soll-Drall je Schnitt

| Schnitt | r [mm] | ΔC_u Soll [m/s] |
|---|---|---|
| 1 | 28,0 → **30,0** | 15,20 → **14,77** |
| 2 | 44,3 → **45,3** | 9,60 → **9,78** |
| 3 | 56,1 → **56,6** | 7,58 → **7,83** |
| 4 | 65,8 → **66,0** | 6,47 → **6,71** |
| 5 | 74,2 → **74,2** | 5,73 → **5,97** |

#### Stator je Schnitt

| Schnitt | Sehne c [mm] | Solidity σ | Staffelung ξ [°] | Woelbung θ [°] | Eintrittsmetallwinkel κ1 [°] | Inzidenz i [°] | Lieblein D | de Haller | Abstroemwinkel α3 [°] | richtig orientiert |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 21,8 → **20,1** | 1,29 → **1,32** | -18,0 → **13,4** | -33,8 → **41,0** | -34,9 → **31,6** | 64,4 → **2,9** | 0,433 → **0,406** | 0,799 → **0,814** | -8,0 → **-0,5** | **nein** → ja |
| 2 | 19,9 → **25,5** | 0,78 → **1,17** | -12,7 → **9,6** | -24,1 → **30,6** | -24,8 → **23,0** | 45,6 → **2,9** | 0,370 → **0,279** | 0,903 → **0,904** | -7,0 → **-0,7** | **nein** → ja |
| 3 | 18,3 → **28,0** | 0,57 → **1,02** | -10,3 → **7,7** | -19,4 → **25,6** | -20,0 → **18,7** | 31,8 → **2,9** | 0,371 → **0,238** | 0,936 → **0,935** | -6,5 → **-0,7** | **nein** → ja |
| 4 | 17,1 → **28,9** | 0,45 → **0,91** | -8,9 → **6,5** | -16,8 → **22,7** | -17,3 → **16,3** | 24,7 → **2,3** | 0,383 → **0,219** | 0,952 → **0,951** | -6,2 → **-0,6** | **nein** → ja |
| 5 | 16,0 → **28,8** | 0,38 → **0,81** | -7,9 → **5,8** | -15,1 → **20,8** | -15,5 → **14,6** | 20,8 → **1,3** | 0,398 → **0,211** | 0,962 → **0,961** | -6,1 → **-0,6** | **nein** → ja |

#### Rundheit / Facettierung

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


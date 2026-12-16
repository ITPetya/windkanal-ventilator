<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Anforderungen an die Messstrecke

Dieses Dokument sagt, was die Messstrecke können muss, und zwar so,
dass man danach fertigen oder zeichnen kann: Maß, Toleranz,
Bezugskante, Grund. Alles, was hier nicht steht, ist frei.

**Referenzausführung:** die Module 101 und 102 dieses Projekts, zwei
Druckteile aus PETG. Sie sind geprüft (`scripts/pruefskript.py`,
0 Fehler) und mit `scripts/generate_all.py` als STEP und STL zu
erzeugen:
`out/parts/101_Messstreckenmodul_A_FDM_PETG_x1.step` und
`102_Messstreckenmodul_B_FDM_PETG_x1.step` (in jedes CAD importierbar),
Maßskizze `docs/Masszeichnung_Messstrecke.pdf`. **Geprüft heißt
gerechnet und geometrisch geprüft, nicht gebaut** (`docs/Reifegrad.md`).

Wer die Messstrecke anders herstellt, aus Acrylglas, gefräst, geklebt
oder nach eigener Zeichnung, hält sich an die Liste unten und prüft das
Ergebnis mit `scripts/pruefe_handteile.py`
(`docs/Pruefung_Handteile.md`).

**Bezugssystem dieses Dokuments** (wie `params/parameters.py`):

- **x** in Strömungsrichtung, **x = 0** ist die stromaufwärtige
  Flanschfläche von Modul A (die Fläche, die an der Düse anliegt).
- **y** quer, **z** senkrecht, **y = z = 0** ist die Kanalachse.
- Die Tischplatte liegt bei z = -169 (Achshöhe, siehe K2).
- Wer in einem anderen Bezugssystem zeichnet (z in Strömungsrichtung,
  y nach oben ist ebenfalls üblich), rechnet die Maße einmal um und
  vermerkt die Konvention in der eigenen Teileliste.

**Toleranzprinzip:** Was hier eine Toleranz hat, ist eine Passung oder
eine Messgröße. Alles andere ist Freimaß nach ISO 2768-m, am gedruckten
Teil praktisch ±0,3 mm. Wo eine Toleranz enger ist als 0,15 mm, ist sie
nach dem Druck durch Nacharbeit herzustellen (reiben, bohren, planen);
das ist in der Spalte Grund vermerkt.

---

## A. Strömungskanal

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| A1 | Innenquerschnitt | 100,0 x 100,0 mm | ±0,3 | Kanalachse | Vorgabe des Projekts; geht quadratisch in q und linear in die Wandkorrektur ein (`Konzept.md` 3.2) |
| A2 | Eckfasen | 1,0 x 45 Grad, alle vier Ecken durchgehend | ±0,3 | Innenwand | gegen die Eckgrenzschicht; ohne Fase wächst die Verdrängung in den Ecken |
| A3 | Gesamtlänge | 280,0 mm | ±1,0 | x = 0 bis Austrittsflansch | Platz für Modell (x = 70), Nachlaufebene (x = 150) und Traverse (x = 250) |
| A4 | Teilung | 2 Module zu 140,0 mm | ±0,5 | x = 0 | Bauraum 256 mm; die Teilungsebene liegt bei x = 140, also 70 mm hinter dem Modell und 10 mm vor der Nachlaufebene |
| A5 | Wandstärke | 4,0 mm | +beliebig, -0 | Innenwand | 620 Pa Unterdruck, Formsteifigkeit der Fensterausschnitte; dünner wird die Wand am Fenster weich |
| A6 | Innenfläche | ohne Stufen, Grate, Schraubenköpfe, Rippen | Stufe ≤ 0,2 mm | Innenwand | jede Störung sitzt in der Grenzschicht und verfälscht die Wanddruckmessung |
| A7 | Gerade | keine Querschnittsänderung über die ganze Länge | ±0,3 | Innenwand | eine Aufweitung erzeugt einen Druckgradienten, der als Widerstand mitgemessen wird |

## B. Flansche (drei gleiche Stöße: Düse an A, A an B, B an Auslass)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| B1 | Flanschaußenmaß | 132,0 x 132,0 mm | ±0,5 | Kanalachse | Platz für Dichtnut (108) plus Bohrung plus Rand; mehr kostet nur Bauraum |
| B2 | Flanschdicke | 7,0 mm | ±0,3 | Flanschfläche | Mindestdicke für M3-Gewindeeinsätze und für die Nut |
| B3 | Schrauben | 8 x Ø3,4 durchgehend auf dem Rechteck 120 x 120 mm, **zwei je Seite auf ±30 mm von der Mitte**, also bei (±30, ±60) und (±60, ±30). **In den Ecken sitzt keine Schraube.** | ±0,2 Lage | Kanalachse | M3 x 25 mit Mutter; durchgeschraubt, weil beide Seiten gleich sind. Die acht Punkte stehen als Rechnung in `params.flanschloecher()`, danach zeichnen Modell und Maßskizze |
| B4 | Zentrierstifte | 2 x Bohrung Ø3,1 x 6,5 tief, diagonal **in den Ecken bei (+60, +60) und (-60, -60)** | ±0,1 Lage, H8 im Durchmesser | Kanalachse | ersetzt den Zentrierbund; erzwingt die Lage auf 0,05 mm und macht den Zusammenbau wiederholbar. **Nach dem Druck reiben.** Bis Rev. 2 stand hier (±48, ±48), und das liegt **im Kanal** (100 x 100): die Bohrungen hätten kein Material getroffen. Gefunden beim Entwurf des Fanggitters, `scripts/pruefskript.py` prüft es jetzt (Block 6/7) |
| B5 | Dichtnut | 5,5 x 1,5 mm, umlaufend auf dem Rechteck 108 x 108 mm | ±0,2 | Kanalachse | Moosgummiband 5 x 3 mm, wie am Ventilator (`params.SEAL`) |
| B6 | Lage der Nut | **nur auf der stromaufwärtigen Flanschfläche** jedes Teils | - | Strömungsrichtung | sonst treffen an einem Stoß zwei Nuten aufeinander oder keine |
| B7 | Abstand Nut zu Bohrung | ≥ 1,5 mm | min | - | sonst reißt die Nutwand beim Anziehen |
| B8 | Wandstufe am Stoß | ≤ 0,2 mm, und wenn, dann nach außen | max | Innenwand | gleiche Regel wie an der Ventilatorkupplung; wird mit der Fluchtlehre (Teil 103) geprüft |
| B9 | Stützkegel | 45 Grad, 12 mm, unter jedem Flansch nach außen | Richtwert | Flanschfläche | damit der Flansch beim stehenden Druck ohne Stützen trägt |

## C. Endscheibentaschen (Modul A, bei x = 70)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| C1 | Durchmesser | Ø81,6 mm | +0,2 / -0 | Kanalachse | Endscheibe Ø80 plus 2 x 0,8 mm Radialspalt (Spaltbudget `Konzept.md` 4.4) |
| C2 | Lage | Mitte bei x = 70,0 | ±0,2 | x = 0 | die Modellachse ist der Bezug für Waage, Portal und Nachlaufebene |
| C3 | Tiefe | 6,3 mm | ±0,15 | Innenwand (Boden bzw. Decke) | Scheibe 6,0 mm dick, 0,3 mm axiales Spiel. Enger wird die Scheibe klemmen, weiter wird der Spalt zum Leck |
| C4 | obere Tasche | geht in die Deckenbohrung über (durchgehend) | - | - | die Welle muss hindurch |
| C5 | untere Tasche | Sackloch, Restwand ≥ 4,0 mm | min | Außenfläche Boden | der Boden trägt die Füße |
| C6 | Rand | scharfkantig, keine Fase am Taschenrand | ±0,2 | Innenwand | eine Fase vergrößert den Spalt an der Stelle, wo er klein sein soll |

## D. Wellendurchführung (Modul A, Decke, bei x = 70)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| D1 | Deckenverdickung | von z = 50 (Innenwand) bis z = 62 außen, mindestens 100 x 100 mm um die Achse | ±0,3 | Kanalachse | trägt Buchse und Waagengehäuse |
| D2 | Wellenbohrung | Ø9,0 mm | +0,1 / -0 | Modellachse | Drosselstelle der Labyrinthbuchse; **nicht aufbohren** |
| D3 | Sitz der Buchse | Ø44,0 x 6,0 mm erhaben, bei z = 62 bis 68 | ±0,2 | Modellachse | Teil 109 wird darauf geschraubt |
| D4 | Befestigung Buchse | 3 x M3-Gewindeeinsatz auf r = 15 mm, 120 Grad geteilt | ±0,2 | Modellachse | - |
| D5 | Planheit der Sitzfläche | 0,1 mm | max | - | die Buchse muss dicht aufliegen, sonst leckt das Waagengehäuse |

## E. Anschluss des Waagengehäuses (Modul A, Decke)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| E1 | ebene Auflage | 120 x 108 mm um die Modellachse, bei z = 62 | ±0,3 | Modellachse | Grundfläche der Gehäuseunterschale |
| E2 | Dichtnut | 5,5 x 1,5 mm auf dem Rechteck 90 x 78 mm | ±0,2 | Modellachse | dichtet das Waagengehäuse gegen die Decke (Unterdruck 14 Pa, `Konzept.md` 3.8) |
| E3 | Verschraubung | 8 x M3-Gewindeeinsatz auf dem Rechteck 108 x 96 mm | ±0,2 | Modellachse | - |
| E4 | Freiraum darüber | nichts über z = 62 außer Buchsensitz und Schrauben | - | - | das Gehäuse ist 108 mm breit und muss plan aufsitzen |

## F. Traversendurchführung (Modul B, Decke, bei x = 250)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| F1 | Bohrung | Ø10,4 mm | +0,1 / -0 | x = 250, y = 0 | Achsrohr Ø6 mit O-Ring 10 x 2 in der Bohrung |
| F2 | Lage | x = 250,0 ±0,3 | ±0,3 | x = 0 | Radius 100 mm bis zur Sondenspitze bei x = 150 (Nachlaufebene) |
| F3 | Auflage für das Lager | eben, 34 x 48 mm, bei z = 62 | ±0,3 | x = 250 | Teil 121 wird dort angeschraubt |
| F4 | Verschraubung | 4 x M3-Gewindeeinsatz bei (±14, 0) und (0, ±18) | ±0,3 | x = 250 | Lage so, weil der Flansch von Modul B bei x = 273 beginnt |
| F5 | Schlitz in der Decke | 60 x 4 mm in x, mittig über y = 0 | ±0,3 | x = 250 | der Arm schwenkt ±13 Grad; ohne Schlitz schleift er |

## G. Fenster (beide Module, beide Seitenwände)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| G1 | Sichtöffnung | Ø90,0 mm | ±0,3 | Modulmitte (x = 70 bzw. 210) | rund, weil stützfrei druckbar und weil die Endscheibe Ø80 beim Profilwechsel hindurchpassen muss |
| G2 | Scheibentasche | 120 x 110 mm, 3,1 mm tief, von außen | ±0,2 Tiefe | Außenwand | PMMA 102 x 102 x 3 liegt innen bündig |
| G3 | O-Ring-Nut | 2,2 x 1,2 mm auf Ø96 | ±0,1 | Fenstermitte | O-Ring-Schnur Ø2, dichtet bei 620 Pa |
| G4 | Verschraubung | 6 x M3-Gewindeeinsatz, x = ±56, z = -38 / 0 / +38 | ±0,3 | Fenstermitte | Rahmen 104 |
| G5 | Restwand | ≥ 4,8 mm zwischen Tasche und Innenwand | min | - | die Scheibe soll innen bündig liegen, die Wand darf nicht durchbrechen |
| G6 | mindestens ein Fenster | an Modul A, Mitte x = 70 | - | - | ohne es ist kein Profilwechsel möglich. Das zweite Fenster (Modul B) ist für Rauchfaden und Kamera und darf entfallen |

## H. Druckbohrungen

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| H1 | Ring 1 | 4 x Ø0,6 mm, ringförmig verbunden, bei x = 16 | ±0,5 Lage | x = 0 | statischer Referenzdruck am Eintritt, Kanal 1 (Geschwindigkeit) |
| H2 | Ring 2 | 4 x Ø0,6 mm bei x = 150 | ±0,5 | x = 0 | statischer Druck in der Nachlaufebene, Kanal 2 |
| H3 | Reihe | 12 x Ø0,6 mm, x = 38 bis 126, Teilung 8,0 mm, **rechte Seitenwand**, z = 0 | ±0,3 Lage | x = 0, Kanalachse | Druckverteilung an der Wand; in Boden und Decke ist kein Platz (dort liegen die Endscheibentaschen) |
| H4 | Bohrungskante | scharf, gratfrei, senkrecht zur Wand, keine Fase, keine Senkung | - | Innenwand | eine Fase an der Bohrung verfälscht den statischen Druck um mehrere Prozent von q |
| H5 | Anschluss | Sackbohrung Ø1,6 x 6 mm von außen für ein Messingröhrchen | +0,1 | Außenwand | Röhrchen eingeklebt, Schlauch 2 x 4 darüber |
| H6 | Wandfeld | ebene Außenfläche 120 x 24 mm um die Reihe | ±0,5 | - | Platz für Röhrchen und Schläuche |

## I. Füße und Höhe

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| I1 | Fußanschluss | je Modul 4 x M3-Gewindeeinsatz bei x = Modulmitte ±25, y = ±35, in der Bodenverdickung | ±0,5 | Modulmitte | zwei Füße tragen die Messstrecke |
| I2 | Bodenverdickung | von z = -50 auf z = -62 im Bereich der Füße | ±0,3 | Kanalachse | Material für die Einsätze |
| I3 | Achshöhe | 169,0 mm über der Tischplatte | **±1,0 mit ±3 mm Stellweg** | Tischplatte | Nennmaß des Ventilators (`docs/Antwort_Ventilator_Messeinrichtung.md` 1). Die Dämpfer federn 0,7 bis 0,9 mm ein, im ungünstigsten Fall 2,5 mm; deshalb Unterlegplatten oder Stellschrauben vorsehen |
| I4 | Breite der Füße | ≤ 110 mm in y | max | Kanalachse | die Portalstützen stehen bei y = ±100 |
| I5 | gemeinsames Verstellen | Wird die Messstrecke in der Höhe verstellt, müssen die **Portalfüße um denselben Betrag** mitgehen | - | - | sonst wandert die Endscheibe aus ihrer Tasche; axial sind nur 0,3 mm Spiel da (C3). Nach jedem Verstellen den Spalt neu prüfen (`Montage.md` S4) |

## J. Freiraum für Portal und Waage

| Nr | Merkmal | Maß | Grund |
|---|---|---|---|
| J1 | über der Decke | nichts außerhalb von 120 x 108 mm um x = 70 höher als z = 62, außer Buchse und Traversenlager | das Waagengehäuse steht dort |
| J2 | Beine des Portals (Rev. 3) | vier Aluprofile 30 x 60 bei **x = -10 und 150, y = ±100**: im Bereich x -30..10 und 130..170, \|y\| 65..135 muss von der Tischplatte bis z = 290 nichts im Weg sein; die Messstrecke ist dort höchstens \|y\| ≤ 66 breit (Flansch) | bis Rev. 2 standen zwei Profile bei x = 80, das linke vor dem Fenster (`Bauplan.md` 0) |
| J3 | Streben des Portals | queren bei x -25..5 und 135..165, \|y\| ≤ 70, **z 87 bis 118** | nichts in diesen Bereichen anbauen (bis Rev. 2 stand hier fälschlich z = 155 und 194) |
| J4 | Portalfüße | auf dem Tisch bei x_Bein ± 35, \|y\| 60..140, bis z = -127 | Füße der Messstrecke dort innerhalb \|y\| ≤ 55 |
| J5 | Sichtlinie vor dem Fenster | Zylinder Ø84 von y = -64 bis -204 um x = 70, z = 0 frei | Kamera der Sichtbarmachung (`Schnittstelle_Handmessstrecke.md` F5) |

## K. Dichtheit, Material, Druck

| Nr | Merkmal | Anforderung | Grund |
|---|---|---|---|
| K1 | Dichtheit | alle Fugen dicht bei 620 Pa Unterdruck; Prüfung über Druckkanal 3 | Leckluft verfälscht Geschwindigkeit und Nachlaufmessung |
| K2 | Material | PETG (oder PLA für die Lehren); ASA nur, wenn der Drucker eingehaust ist | Maßhaltigkeit und Kriechen unter Dauerlast |
| K3 | Bauraum | jedes Druckteil ≤ 256 mm in jeder Richtung | Bambu Lab P2S |
| K4 | Drucklage | stehend, Flansch unten, Strömungsrichtung = Druckrichtung | dann sind Fenster und Bohrungen senkrechte Löcher und brauchen keine Stützen (`Montage.md` 1) |
| K5 | Wandlinien | ≥ 4 (1,6 mm) bei 0,2 mm Schichthöhe | Dichtheit der Wand gegen Unterdruck |

## L. Was ausdrücklich frei ist

- Die **äußere Form** (Rippen, Taschen, Materialersparnis, Kanten),
  solange A5, J1 bis J3 und die Flanschmaße stimmen.
- Die **Fenstergröße des zweiten Moduls**, auch ganz weglassen (G6).
- Die **Zahl der Wandbohrungen** in der Reihe (12 ist die Rechnung,
  8 reichen für die Auswertung; die Teilung von 8 mm nicht ändern).
- **Zusätzliche** Anbauten, solange sie nicht in den Kanal ragen und
  die Freiräume respektieren.
- Die **Befestigung der Füße** (angedruckt statt angeschraubt ist in
  Ordnung, wenn I3 und I5 erfüllt bleiben).
- Der **Anschluss der Rauchsonde** (Rev. 3, Modul A, rechte Wand bei
  x = 30, z = -30): optional, Maße in
  `Schnittstelle_Handmessstrecke.md` Q1 bis Q4. Dort steht auch die
  Forderung nach einer dunklen Wand gegenüber dem Fenster (Q4).

Eine Zusammenfassung dessen, was die Messeinrichtung von einer
handgezeichneten Messstrecke braucht (Waagendurchführung, Fenster,
Portal, Sichtbarmachung), steht in `Schnittstelle_Handmessstrecke.md`.

## M. Prüfung vor dem Druck

```bash
python messeinrichtung/scripts/pruefe_handteile.py --bild /tmp messstrecke.stl
```

Das Skript prüft automatisch: geschlossenes Netz, Bauraum, Innenmaß,
Wandstärke, Flanschaußenmaß, Zahl der Bohrungen im Flansch und
Kontraktion. Die Punkte, die ein Netz nicht hergibt (Nutmaße,
Toleranzen, Lage der Einsätze), bleiben Sache der Zeichnung; dafür ist
die Liste oben da.

Nach dem Druck gelten die Abnahmekriterien aus `Montage.md` 4,
besonders: Wandstufe ≤ 0,2 mm (Fluchtlehre), Endscheibenspalt
0,8 ±0,15 mm rundum, Dichtheit -14 Pa im Waagengehäuse.

---

# Teil 2: Tauschbarkeit (Rev. 2, Versuchskammer)

Vorgabe: Die Messstrecke soll gegen eine **einfache Versuchskammer**
tauschbar sein, in die man Gegenstände stellt (zum Beispiel ein
Modellauto). Hinter der Kammer sitzt ein **Fanggitter**, damit nichts in
den Ventilator fliegt. Der Tausch soll mit wenigen Schrauben gehen.

Für Nachbauer ist die Versuchskammer der **einfachste Einstieg**: Sie
misst nichts, braucht keine Waage, kein Portal und keine Elektronik,
und sie zeigt trotzdem Strömung an einem Gegenstand. Wer den Aufbau
kennenlernen will, baut Kanal, Fanggitter und Versuchskammer und lässt
die Messstrecke erst einmal weg.

Daraus werden drei Abschnitte: **N** das Fanggitter (Druckteile dieses
Projekts, fertig konstruiert), **O** die Versuchskammer (frei zu
zeichnen, Anforderungen hier), **P** der Tausch als Einheit (Vorschlag,
nicht gebaut).

## N. Fanggitter als Zwischenteil (Teile 123 und 126)

Das Gitter war bisher ein Klemmring **am Diffusoraustritt** (Ø150). Es
ist jetzt ein eigenständiges Zwischenteil zwischen dem Austrittsflansch
(Messstrecke **oder** Kammer) und dem Auslass und bleibt beim Tausch
eingebaut.

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| N1 | Aufbau | zwei Druckteile: **123 Rahmen** (12 mm) und **126 Klemmplatte** (8 mm), Gewebe dazwischen | - | - | das Gewebe muss formschlüssig gehalten werden, Klemmen allein reicht nicht (Nachweis unten) |
| N2 | Baulänge | 20,0 mm gesamt | ±0,3 | Flanschflächen | der Auslass und damit der Ventilator rücken um 20 mm nach stromab; das ist beim Tischmaß zu berücksichtigen |
| N3 | Flanschbild | identisch B1 bis B9 (132 x 132, 8 x Ø3,4 auf 120, Nut 5,5 x 1,5 auf 108 stromaufwärts, Stifte in den Ecken) | wie B | Kanalachse | ein Stoß wie jeder andere; die Kammer braucht nichts Eigenes |
| N4 | Gewebe | Edelstahl 1.4301, Draht Ø1,2 mm, Masche 22 mm, **weichgeglüht (A ≥ 30 %)**, Zuschnitt 124 x 124 mm, Rand 8 mm um 90 Grad nach stromauf abgekantet | Zuschnitt ±1 | - | der Falz greift in die Nut von Teil 123; hartgezogener Draht (A = 2 bis 3 %) reißt im 100-g-Fall, siehe Nachweis |
| N5 | Falznut | 3,6 x 8 mm umlaufend auf dem Rechteck 108, in der stromabwärtigen Fläche von 123 | ±0,2 | Kanalachse | nimmt Gewebe bis Ø1,6; die 2,2 mm starke Innenwand nimmt den Zug auf (8 MPa Schub gegen 30 bis 40 MPa) |
| N6 | Flachdichtung | 1 mm Moosgummi- oder Gummiplatte 132 x 132 mit Ausschnitt 112 und 8 Löchern, zwischen 123 und 126 | - | - | eine Schnurnut ist hier nicht möglich: Lochkreis 120 und Gewebetasche 112 lassen keinen Platz |
| N7 | Freiraum stromab | **≥ 40 mm hinter der Gitterebene frei**, davon 8 mm in Teil 126 und 32 mm im Auslass; keine Streben, Rippen oder Sonden dort | min | Gitterebene (x = 292) | das Gewebe wölbt sich im 100-g-Fall 35 mm nach stromab; stößt es vorher an, reißt es |
| N8 | Schutzwirkung | hält Teile **größer als die Masche (22 mm)**; kleinere Bruchstücke gehen durch | - | - | muss die Kammer über O8 ausschließen |
| N9 | Anziehen | 8 x M3 mit 1,0 Nm; Dichtkraft 130 N auf 432 mm Nutumfang, also 16 N je Schraube | - | - | die Haltekraft ist klein (620 Pa auf 0,01 m² sind 6,2 N); die Schrauben pressen die Dichtung, sie halten nicht den Druck |

**Druckverlust, der Preis dieser Verlegung.** Am Diffusoraustritt sah
das Gitter nur 32 % des Messstreckenstaudrucks, am Austritt der
Messstrecke sieht es 100 %:

| | Ort alt (Ø150) | Ort neu (100 x 100) |
|---|---|---|
| offener Anteil f | 0,92 (**war eine Annahme**) | **0,894** (gerechnet: ((22-1,2)/22)²) |
| ζ (Idelchik) | 0,112 | 0,152 |
| Δp | 19 Pa | **75 Pa** |
| v bei 5500 1/min (Variante B) | 30,1 m/s | **28,6 m/s** |
| Re bei c = 40 mm | 79 400 | **75 500** |

Das ist eine echte Einbuße: **30 m/s sind mit dem Gitter an dieser
Stelle bei Nenndrehzahl nicht mehr erreichbar**, der Zielbereich endet
bei 28,6 m/s. Die Arbeits-Reynoldszahl 7,5·10⁴ (c = 40 mm) wird noch
erreicht, aber nur mit 0,7 % Luft, und das ist weniger als die
Unsicherheit der Druckbilanz. Drei Wege, einer ist zu wählen:

1. **28,6 m/s annehmen** und die Polare bei Re = 7,0·10⁴ fahren
   (v = 26,5 m/s, 8 % Luft). Kostet nichts, ist die Empfehlung.
2. **Ventilator auf 6000 1/min** fahren dürfen (dann 31 m/s). Das ist
   eine Frage an das Ventilatorprojekt, als Änderungswunsch A4 in
   `docs/Schnittstellen.md` gestellt.
3. **Gröberes Gewebe** (Masche 25 statt 22) bringt 0,1 m/s und lässt
   größere Bruchstücke durch. Nicht empfohlen.

**Prallnachweis** (`scripts/konzept_rechnung.py`, Abschnitt 7;
Membranmodell W = 2nTδ²/L, R_e = 400 MPa, **ANNAHME 10**):

| Fall | Energie | tragende Drähte | Durchbiegung | Dehnung | Bewertung |
|---|---|---|---|---|---|
| Profil 30 g bei 28,6 m/s | 13,6 J (bei 30,1 m/s) | 4 | 19 mm | 7,5 % | hält, auch hartgezogen grenzwertig, geglüht sicher |
| Gegenstand 100 g bei 30 m/s | **45 J** | 4 | **35 mm** | **24,9 %** | hält **nur weichgeglüht** (A ≥ 30 %); hartgezogen reißt das Gewebe |
| Gegenstand 100 g, 20 % Versperrung | 58 J | 4 | > 40 mm | > 29 % | **nicht nachgewiesen** -> deshalb Grenze 10 % in O7 |

Der Draht ist also ein Maß, nicht nur ein Kaufteil: **Bruchdehnung A
beim Kauf prüfen** (Messliste). Nach einem Aufprall ist das Gewebe
plastisch gedehnt und wird **ersetzt**, nicht nachgespannt.

**Hinweis zum Flanschbild:** Einen **Zentrierbund gibt es in diesem
Flanschbild nicht**, obwohl er in der ursprünglichen Vorgabe stand.
Zentriert wird mit zwei Stiften Ø3 (B4, Begründung in
`docs/Schnittstellen.md` 2: ein gedruckter Bund wird beim Schrumpfen
oval und zentriert dann schlechter als zwei geriebene Bohrungen). Das
Fanggitter hat das Stiftbild, keinen Bund. Wer einen Bund will, muss
alle vier Stöße ändern.

## O. Versuchskammer (frei zu zeichnen oder zu drucken)

| Nr | Merkmal | Maß | Toleranz | Bezug | Grund |
|---|---|---|---|---|---|
| O1 | Flansche | eintritts- und austrittsseitig identisch B1 bis B9 | wie B | Kanalachse | nur so passt die Kammer an Düse und Fanggitter, ohne etwas anderes zu ändern |
| O2 | Baulänge | **280,0 mm**, wie die Messstrecke | ±1,0 | Flanschflächen | sonst wandern Auslass, Kupplung und Ventilator; die Silikonhaut der Kupplung verträgt nur wenige Millimeter |
| O3 | Innenquerschnitt | 100 x 100 mm **durchgehend**, Eckfasen 1 mm wie A2 | ±0,5 | Kanalachse | eine Aufweitung kostet viel: 120 x 120 kosten 102 Pa und 2,6 m/s, 150 x 150 kosten 192 Pa und **5,4 m/s** (Borda-Carnot plus Einschnürung, Rechnung unten). Wer mehr Platz braucht, nimmt lange Übergänge (≤ 7 Grad), keine Stufe |
| O4 | Zugang | Deckel oder Seitentür, lichte Öffnung ≥ 90 x 90 mm, mit umlaufender Dichtung (Moosgummi 5 x 3) und **zwei Kniehebelspannern** (Pos. 27 der Kostenliste, vorhanden) | - | - | ein Modellauto muss hineinpassen und die Hand dazu; der Unterdruck zieht den Deckel **an**, die Spanner sichern ihn nur gegen Herunterfallen beim Öffnen |
| O5 | Dichtheit | dicht bei **620 Pa Unterdruck**; Summe aller Spalte ≤ 20 mm² | - | - | 20 mm² sind 0,14 % des Volumenstroms und damit unter der Messunsicherheit; 50 mm² wären 0,35 % und pfeifen hörbar. Prüfung wie K1 über Druckkanal 3, zusätzlich Rauchprobe an den Fugen bei halbem Gas |
| O6 | Fenster | mindestens eine Seite durchsichtig, PMMA 3 mm, Dichtung wie G | - | - | man will sehen, was man tut; gleiche Scheibe wie die Messstrecke (Pos. 18) |
| O7 | Stirnfläche eines Objekts | **≤ 1000 mm²** (10 % Versperrung), z. B. 40 x 25 mm | max | Kanalquerschnitt 10 000 mm² | siehe Tabelle unten: bei 10 % sieht das Objekt schon 8,6 % mehr Wind, bei 20 % reicht der Prallnachweis des Gitters nicht mehr |
| O8 | Objekt | **≤ 100 g**, **ein Stück** (keine abnehmbaren Räder oder Teile < 22 mm), kein Metall über 30 g | max | - | 100 g bei 30 m/s sind 45 J, das ist der Nachweis des Gitters (N4). Teile kleiner als die Masche gehen durch. Ein harter Metallkörper trifft punktuell und kann einen Draht durchschneiden, statt sich aufzufangen |
| O9 | Befestigung | mindestens **1 x M4-Gewindeeinsatz** in der Bodenmitte, besser 4 auf einem Raster 50 x 50 mm; Einsatz hält ≥ 50 N in jeder Richtung; alternativ Stift Ø6 x 15 mm im Boden | ±1,0 Lage | Kammermitte | der Luftwiderstand ist klein (0,22 N bei 1000 mm²), aber ein kippendes Objekt reißt mit einem Vielfachen; 50 N sind Faktor 200 auf die Strömungskraft |
| O10 | Boden | ebene Fläche ≥ 120 x 90 mm, Bodenverdickung für die Einsätze (wie I2) | ±0,3 | Kanalachse | Material für M4 und eine Auflage, die nicht federt |
| O11 | lose aufgestellte Objekte | nur **≤ 20 g** und mit Standfläche ≥ 3 x Schwerpunkthöhe | - | - | darunter kippt es nicht; schwerere Objekte werden geschraubt oder gesteckt (O9) |
| O12 | keine Einbauten der Messeinrichtung | Kammer braucht **keine** Endscheibentaschen, Wellendurchführung, Waagenanschluss, Traversendurchführung, Druckbohrungen | - | - | sie misst nichts; das macht sie einfach. Ein Druckkanal für die Dichtheitsprüfung (O5) ist aber nützlich |
| O13 | Material, Druck, Füße | wie K1 bis K5 und I1 bis I4 (Achshöhe 169 mm) | wie K, I | Tischplatte | die Kammer sitzt auf demselben Tisch in derselben Höhe |

**Versperrung, gerechnet** (`konzept_rechnung.py` Abschnitt 7b,
Variante B bei 5500 1/min, ohne Traverse, mit Fanggitter):

| Versperrung | Stirnfläche | v im Kanal | v am Objekt | q | E_kin bei 100 g |
|---|---|---|---|---|---|
| 0 % | 0 | 28,80 m/s | 28,80 m/s | 498 Pa | 41 J |
| 5 % | 500 mm² | 28,51 m/s | 30,01 m/s | 488 Pa | 45 J |
| **10 %** | **1000 mm²** | 28,17 m/s | 31,29 m/s | 476 Pa | 49 J |
| 20 % | 2000 mm² | 27,26 m/s | 34,07 m/s | 446 Pa | 58 J |

Lesart: Der Ventilator liefert etwas weniger Volumenstrom (die Kammer
wird zum Widerstand), aber am Objekt vorbei muss dieselbe Luft durch
einen engeren Spalt, also steigt dort die Geschwindigkeit mit 1/(1-B).
Beides zusammen macht die Zahlen in Spalte 3 und 4. Bei 20 % liegt die
Aufprallenergie über dem Nachweis des Gitters, deshalb O7.

**Was passiert, wenn sich ein Objekt löst** (der Fall, der eintreten
wird):

1. Das Objekt wird in 10 bis 20 ms auf Strömungsgeschwindigkeit
   beschleunigt und trifft das Fanggitter 300 mm weiter mit bis zu
   45 J.
2. Das Gewebe wölbt sich bis 35 mm nach stromab und hält (N4), wenn der
   Draht weichgeglüht ist. Das Objekt bleibt zwischen Gitter und
   Kammeraustritt liegen, der Ventilator bleibt unberührt.
3. Der Druckverlust springt (das Objekt versperrt jetzt das Gitter),
   der Messrechner sieht q einbrechen und bricht über die Grenze
   `q_min_pa = 50` ab. **Eine eigene Erkennung gibt es nicht**: in der
   Kammer sind keine Sensoren, und das ist eine Lücke, die man wissen
   muss. Wer die Kammer fährt, bleibt daneben und fährt das Gas
   herunter.
4. Danach: Ventilator aus, Gitter ausbauen, **Gewebe ersetzen** (es ist
   plastisch gedehnt), Auslass und Rotor auf Kratzer ansehen, erst dann
   weiterfahren.
5. Nicht gedeckt: ein Objekt, das in Teile unter 22 mm zerbricht. Dann
   gehen die Teile durch das Gitter in den Ventilator. Deshalb O8
   (ein Stück, kein Metall, keine angeschraubten Kleinteile).

## P. Tausch als Einheit (Prüfung und Vorschlag, **nicht gebaut**)

Gefragt war: Lässt sich die ganze Messeinrichtung (Messstrecke mit
Portal, Waage, Gehäuse, Traverse) mit wenigen Schrauben als Einheit
herausnehmen, ohne die Waage neu zu justieren oder zu kalibrieren?

**Antwort: so wie sie jetzt gezeichnet ist, nein.** Zu lösen wären
heute:

| Was | Anzahl | Problem beim Wiedereinbau |
|---|---|---|
| Holzschrauben der Kanalfüße (Teil 125) | 8 | Lage auf dem Tisch nur durch Anreißen wiederherstellbar |
| Holzschrauben der Portalfüße (Teil 115) | 8 | **das Portal steht auf dem Tisch, nicht auf dem Kanal**; nach dem Wiedereinbau stimmt die Flucht Schneckenrad zu Modellwelle nicht mehr von selbst |
| Flanschschrauben Düse und Fanggitter | 2 x 8 | unkritisch |
| Druckschläuche (12 Wandbohrungen, Referenz, Sonde, Entlastung) | etwa 15 | jeder Schlauch einzeln, Verwechslungsgefahr |
| Leitungen (3 Zellen, Winkelgeber, 2 Motoren, Berührung) | 7 | Stecker sind da, aber einzeln |

Das sind 24 Schrauben und 22 Leitungen und Schläuche, und danach muss
die Achshöhe (I3) und der Endscheibenspalt (0,8 ±0,15 mm) neu
eingestellt werden. **Die Kalibrierung der Waage** (Newton je
Zählschritt) bleibt dagegen gültig: sie ist eine Eigenschaft von Zelle
und Messrahmen, und der Rahmen wird nicht geöffnet. Der **Nullpunkt**
wird ohnehin vor jedem Lauf neu genommen (`Ablauf.nullpunkt_s`).

**Vorschlag (vier Änderungen, Freigabe nötig):**

| Nr | Vorschlag | Wirkung | Kosten |
|---|---|---|---|
| P1 | **Eine Grundplatte** (Multiplex 12 mm, etwa 480 x 260 mm) trägt Kanalfüße **und** Portalfüße. Beides wird auf die Platte geschraubt, die Platte auf den Tisch | Portal und Kanal verlieren ihre Lage zueinander nie; aus 16 Holzschrauben werden 4 | 8 Euro, Teile 115 und 125 bekommen ein anderes Lochbild |
| P2 | **Zwei Zentrierstifte Ø8 im Tisch** plus ein Anschlag an der Vorderkante, die Platte fällt darauf | Achshöhe und axiale Lage kommen auf ±0,3 mm zurück, das ist das Spiel, das der Flansch hat | 2 Euro |
| P3 | **Druckumschalter und Messknoten auf die Grundplatte**, nicht auf den Tisch. Dann verlassen die Einheit nur: ein Schlauch (Referenz), ein USB-Kabel, ein Entlastungsschlauch | aus 22 Leitungen werden 3 | 0 Euro, aber eine Änderung am Elektroaufbau (`Elektroschema_Messknoten.md`) |
| P4 | **Vier statt acht Schrauben** je Flansch für den schnellen Tausch (die anderen vier Löcher bleiben) | Dichtkraft 130 N verteilt auf 4 Schrauben sind 33 N je Schraube, für M3 harmlos. Nach dem Tausch Dichtheitsprüfung | 0 Euro |

Damit wäre der Tausch: 4 Schrauben Grundplatte, 8 Schrauben an zwei
Flanschen, 3 Leitungen. Das ist "ein paar Schrauben", und die
Prüfliste danach ist kurz:

1. Achshöhe 169 ±1 mm nachmessen (Messschieber auf die Tischplatte).
2. Endscheibenspalt rundum 0,8 ±0,15 mm (Fühlerlehre).
3. Wandstufe am Stoß mit der Fluchtlehre (Teil 103) ≤ 0,2 mm.
4. Dichtheitsprüfung über Druckkanal 3.
5. Nullwinkel mit der Nullwinkellehre (Teil 105) prüfen.
6. Wiederholprüfung: ein Punkt bei α = 0 und 20 m/s gegen den letzten
   Lauf. Mehr als 2 % Abweichung in c_l heißt: nachkalibrieren.

**Nicht umkonstruiert.** P1 bis P4 sind Vorschläge und nicht gebaut;
Teile 115 und 125 bleiben, wie sie sind. Wer die Messeinrichtung oft
tauschen will, fängt mit P1 an.

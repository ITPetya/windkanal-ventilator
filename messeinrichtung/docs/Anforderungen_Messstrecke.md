# Anforderungen an die Messstrecke (Vorlage für die Handzeichnung)

Die Messstrecke wird von Hand gezeichnet. Dieses Dokument sagt, was
sie können muss, und zwar so, dass man danach zeichnen kann: Maß,
Toleranz, Bezugskante, Grund. Alles, was hier nicht steht, ist frei.

**Vorlage:** `out/parts/101_Messstreckenmodul_A_FDM_PETG_x1.step` und
`102_Messstreckenmodul_B_FDM_PETG_x1.step` (in jedes CAD importierbar),
Maßskizze: `docs/Masszeichnung_Messstrecke.pdf`.
Die Referenzmodule sind geprüft (`scripts/pruefskript.py`, 0 Fehler);
sie sind aber **Vorlage, kein Druckteil** mehr.

**Bezugssystem dieses Dokuments** (wie `params/parameters.py`):

- **x** in Strömungsrichtung, **x = 0** ist die stromaufwärtige
  Flanschfläche von Modul A (die Fläche, die an der Düse anliegt).
- **y** quer, **z** senkrecht, **y = z = 0** ist die Kanalachse.
- Die Tischplatte liegt bei z = -169 (Achshöhe, siehe K2).
- Der Ordner `konstruktion-hand/` rechnet mit z in Strömungsrichtung
  und y nach oben. Beim Übernehmen also drehen, oder die eigene
  Konvention beibehalten und in der Teileliste vermerken.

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
| B3 | Schrauben | 8 x Ø3,4 durchgehend, auf dem Rechteck 120 x 120 mm, je Seite 3 (Ecken geteilt) | ±0,2 Lage | Kanalachse | M3 x 25 mit Mutter; durchgeschraubt, weil beide Seiten gleich sind |
| B4 | Zentrierstifte | 2 x Bohrung Ø3,1 x 6,5 tief, diagonal bei (+48, +48) und (-48, -48) | ±0,1 Lage, H8 im Durchmesser | Kanalachse | ersetzt den Zentrierbund; erzwingt die Lage auf 0,05 mm und macht den Zusammenbau wiederholbar. **Nach dem Druck reiben** |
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
| J2 | seitlich | bei y = ±100 muss von der Tischplatte bis z = 290 nichts im Weg sein | dort stehen die beiden Aluprofile des Portals |
| J3 | bei x = -10 und x = 150 | die Portalstreben queren dort bei z = 155 und 194 | nichts in diesen Ebenen anbauen |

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

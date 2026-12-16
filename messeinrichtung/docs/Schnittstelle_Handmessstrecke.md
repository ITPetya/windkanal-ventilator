<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Schnittstelle zur handgezeichneten Messstrecke

Für wen: für alle, die die Messstrecke selbst zeichnen (Ordner
`konstruktion-hand/` auf dem Zweig main) und damit die Referenzmodule
**101 und 102** ersetzen wollen.

Hier steht nur, **was die Messeinrichtung von der Messstrecke braucht**:
die Waagendurchführung, das Fenster und das Portal, dazu zwei Punkte
für die Sichtbarmachung. Alle anderen Maße (Kanal, Flansche,
Druckbohrungen, Dichtheit) stehen vollständig in
`docs/Anforderungen_Messstrecke.md`; die Kürzel A1, C2 usw. verweisen
dorthin. Geprüft wird das Ergebnis mit `scripts/pruefe_handteile.py`
(`docs/Pruefung_Handteile.md`).

**Bezugssystem:** x in Strömungsrichtung, x = 0 an der
stromaufwärtigen Flanschfläche von Modul A, y quer (positiv nach
rechts, in Strömungsrichtung gesehen), z nach oben, y = z = 0 auf der
Kanalachse, Tisch bei z = -169. **Modellachse bei x = 70.** Die
**Fensterseite** ist -y (links).

Maße ohne Toleranz sind Freimaße (ISO 2768-m). **Fett** gedruckte
Maße sind Muss-Maße: Weicht eines davon ab, passt die Messeinrichtung
nicht mehr, ohne dass Teile geändert werden.

---

## 1. Waagendurchführung (Decke von Modul A)

Die Waage hängt am Portal und greift von oben durch die Decke. Die
Messstrecke berührt die Waage nirgends. Sie stellt nur die Bohrung und
die Auflage für Buchse und Gehäuse.

| Nr | Merkmal | Maß | Toleranz | Warum |
|---|---|---|---|---|
| W1 | Modellachse | **x = 70,0, y = 0** | **±0,2** | Bezug für Waage, Portal, Fenster und Nachlaufebene (C2) |
| W2 | Achse senkrecht | Decken- und Bodentasche fluchten | **≤ 0,2 mm** Versatz über 100 mm | die Welle läuft durch beide Endscheiben; Schiefstand drückt eine Scheibe an die Wand |
| W3 | Endscheibentaschen oben und unten | **Ø81,6, Tiefe 6,3**, scharfkantig | +0,2/-0; ±0,15 | Spaltbudget 0,8 mm radial, 0,3 mm axial (C1, C3, C6) |
| W4 | Wellenbohrung in der Decke | **Ø9,0** | +0,1/-0 | Drosselstelle der Labyrinthbuchse 109, nicht aufbohren (D2) |
| W5 | Deckenverdickung, Außenfläche | **z = 62**, eben, mindestens 120 x 108 um die Achse | ±0,3; Planheit 0,1 | Auflage von Buchse 109 und Gehäuse 110 (D1, D5, E1) |
| W6 | Buchsensitz | Ø44 x 6 erhaben, 3 x M3-Einsatz auf r = 15 | ±0,2 | D3, D4 |
| W7 | Gehäuseanschluss | Nut 5,5 x 1,5 auf Rechteck 90 x 78; 8 x M3-Einsatz auf 108 x 96 | ±0,2 | dicht bei -14 Pa (E2, E3) |
| W8 | Freiraum über der Decke | nichts höher als z = 62 innerhalb 120 x 108 um die Achse, außer Buchse | - | E4, J1 |
| W9 | Bodentasche | Sackloch, Restwand ≥ 4,0 | min | C5 |

**Folge für die Waage:** keine. Die Waage braucht von der Messstrecke
nur W1 bis W3; W4 bis W7 betreffen Buchse und Gehäuse.

---

## 2. Fenster (linke Wand von Modul A, bei x = 70)

Durch das Fenster gehen der Profilwechsel (Endscheibe Ø80), die Hand
beim Einbau der Rauchsonde, die Kamera und das Licht der
Sichtbarmachung.

| Nr | Merkmal | Maß | Toleranz | Warum |
|---|---|---|---|---|
| F1 | Sichtöffnung | **Ø90**, Mitte x = 70, z = 0 | ±0,3 | Endscheibe Ø80 muss hindurch (G1) |
| F2 | Scheibentasche | 120 x 110, Tiefe 3,1 von außen, O-Ring-Nut Ø96 | ±0,2 Tiefe | PMMA 102 x 102 x 3 innen bündig (G2, G3) |
| F3 | Rahmenanschluss | **6 x M3-Einsatz bei x = 70 ± 56, z = -38 / 0 / +38**, Einsatz ≥ 6 mm tief | ±0,3 | Fensterrahmen 104; die Leuchtenhalter 135 sitzen unter den Schrauben bei z = ±38 (dort 5 mm längere Schrauben) |
| F4 | Außenfläche des Rahmens | eben bei **y = -64** (Feld bei y = -58, Rahmen 6 mm) | ±0,5 | Anlage der Leuchtenhalter 135 |
| F5 | Sichtlinie | vor dem Rahmen ein Zylinder **Ø84, Achse y, Mitte x = 70, z = 0, von y = -64 bis y = -204 frei** | - | Kamera 150 mm vor der Scheibe (Prüfskript 8.1) |
| F6 | Feld um den Rahmen | in x von 10 bis 130 und in z von -55 bis +55 keine Anbauten außer Rahmen und Leuchtenhaltern | - | Leuchtenhalter reichen bis z = ±(52 + 13) und y = -85 |

---

## 3. Portal (steht auf dem Tisch, über und neben der Messstrecke)

Rev. 3: vier Beine statt zwei. Bis Rev. 2 stand das linke Bein vor dem
Fenster (Bauplan 0).

| Nr | Merkmal | Maß | Warum |
|---|---|---|---|
| P1 | Lage der Beine (Profilmitte) | **x = -10 und x = 150, y = ±100** | Querhaupt 117 legt sie fest |
| P2 | Querschnitt eines Beins | 30 (in x) x 60 (in y), also **x -25..5 und 135..165, \|y\| 70..130** | Aluprofil 30 x 60 |
| P3 | Freiraum für die Beine | **x -30..10 und 130..170, \|y\| 65..135, vom Tisch (z = -169) bis z = 290**: nichts von der Messstrecke | 5 mm Abstand zum Profil |
| P4 | Breite der Messstrecke an den Beinen | in x -30..10 und 130..170 höchstens **\|y\| ≤ 66** (Flansch 132 mm) | 4 mm Luft zur Innenfläche der Beine (\|y\| = 70) |
| P5 | Streben 116 | queren bei **x -25..5 und 135..165, \|y\| ≤ 70, z 87..118** | nichts der Messstrecke über z = 85 in diesen x-Bereichen (Gehäuse liegt bei x 10..130) |
| P6 | Portalfüße 115 | auf dem Tisch bei **x_Bein ± 35 und \|y\| 60..140**, Höhe bis z = -127 | Füße der Messstrecke müssen in diesen x-Bereichen innerhalb \|y\| ≤ 55 bleiben (I4) |
| P7 | Querhaupt 117 | x -25..165, \|y\| ≤ 122, ab z = 290 | J1 |
| P8 | Kamerabrücke 134 (Stufe 6) | an den Beinen der Fensterseite, y -142..-130, z -104..-84, Arm bei x 55..85 bis y = -217 | nichts der Messstrecke unter dem Fenster bei y < -66 |
| P9 | Höhe | Achse 169 ± 1 über dem Tisch; wird die Messstrecke in der Höhe verstellt, gehen die Portalfüße mit (I3, I5) | sonst wandert die Endscheibe aus der Tasche |

**Wichtig:** Die Messstrecke und das Portal berühren sich nicht. Das
Portal steht auf eigenen Füßen auf dem Tisch. Jede Verbindung zwischen
beiden würde Schwingungen des Ventilators in die Waage leiten (K3-8).

---

## 4. Sichtbarmachung (Stufe 6, optional)

| Nr | Merkmal | Maß | Toleranz | Warum |
|---|---|---|---|---|
| Q1 | Anschluss Rauchsonde | rechte Wand (+y) von Modul A, **x = 30, z = -30**: ebenes Feld 22 (x) x 32 (z), Außenfläche bei **y = 62**, Bohrung **Ø2,1** durch die Wand, 2 x M3-Einsatz bei z = -41 und -19 (x = 30) | ±0,3; Bohrung +0,1/-0 | Führung 132 (O-Ring, Madenschraube); 30 mm vor der Profilnase, frei von Fenster, Flanschkegel (bis x = 19) und Druckring x = 16 |
| Q2 | Abstand zu Wanddruckbohrungen | Feld Q1 endet bei z = -14, das Wandfeld der Druckreihe beginnt bei z = -12 | - | die Reihe H3/H6 bleibt unberührt |
| Q3 | Innenwand an der Bohrung | glatt, Bohrungskante entgratet, ohne Fase | - | ohne Sonde steckt ein Blindstift Ø2 bündig (Stufe ≤ 0,05 mm) |
| Q4 | Wand gegenüber dem Fenster | innen **matt dunkel**: schwarz durchgefärbtes Material oder bei transparenter Wand außen schwarz lackiert. Keine Folie innen | - | Kontrast für Rauch und Fäden; Folie wäre eine Wandstufe und deckt Druckbohrungen ab |
| Q5 | ohne Sichtbarmachung | Q1 darf entfallen; dann fehlt nur die Rauchsonde | - | - |

---

## 5. Was die Messeinrichtung **nicht** von der Messstrecke braucht

- Für **Stufe 1** (Kalibrierung) wird die Messstrecke nicht gebraucht.
  Die Waage hängt am Portal auf dem Tisch.
- Für die **Kamera** keine Befestigung am Kanal; sie hängt am Portal.
- Die äußere Form, Rippen und Materialstärken sind frei (L), solange
  W, F, P und die Flanschmaße eingehalten sind.

## 6. Austausch 101/102 gegen die Handmessstrecke

1. Handteile als STEP in denselben Koordinaten ausgeben (oder einmal
   umrechnen und die Konvention vermerken).
2. `python scripts/pruefe_handteile.py` mit den Handteilen; dazu die
   Prüfungen dieses Dokuments von Hand: W1, W2, F3, F5, P3, P4, Q1.
3. Teile, die an den Maßen hier hängen, und was sie brauchen:

| Teil | hängt an |
|---|---|
| 104 Fensterrahmen | F2, F3 |
| 106/107 Endscheiben | W1 bis W3, W9 |
| 109 Buchse, 110 Gehäuse | W4 bis W7 |
| 115 bis 117 Portal | P1 bis P7 |
| 132 Rauchsondenführung | Q1 |
| 134 Kamerabrücke | P8, F5 |
| 135 Leuchtenhalter | F3, F4, F6 |

4. Erst wenn alle Punkte erfüllt sind, ersetzt die Handmessstrecke 101
   und 102 in Stufe 3 des Bauplans; die Abnahme K3-1 bis K3-8 gilt
   unverändert.

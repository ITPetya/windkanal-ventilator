<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Prüfung fremder Kanalteile: Verfahren und ein Beispiel

Wer Einlauf, Düse, Messstrecke oder Auslass nicht aus diesem Ordner
nimmt, sondern selbst zeichnet, muss prüfen, ob die Teile die
Schnittstellen einhalten. Dieses Dokument zeigt das Verfahren an einem
wirklichen Beispiel: fünf Dateien eines parallel entstandenen
Kanalentwurfs, geprüft gegen `docs/Schnittstellen.md` 2,
`params/parameters.py` und das Druckbudget aus `docs/Montage.md`. Die
Dateien wurden nur gelesen, nichts verändert.

**Lesehinweis für Nachbauer:** Interessant ist nicht das Urteil über
diese fünf Dateien, sondern **was geprüft wird und warum** (Abschnitt 2
bis 4) und die Grenzen des Verfahrens (Abschnitt 5).

Prüfskript: `scripts/pruefe_handteile.py`
Rohdaten: `out/pruefung_handteile.json`
Draufsichten: `out/handteile/*.png`

---

## 1. Kurzurteil

| Datei | Teil | Urteil |
|---|---|---|
| `01_einlauf/Eingang.stl` | Einlaufglocke | **passt nicht.** Kein Volumenkörper, sondern eine 25 mm dicke Platte mit dem Umriss eines Bildes |
| `02_beruhigungskammer/Beruigungskammer.stl` | Beruhigungskammer | **passt nicht.** Dasselbe |
| `03_duese/Düse.stl` | Kontraktionsdüse | **passt nicht.** Dasselbe |
| `04_messstrecke/` | Messstrecke | leer, kommt Freitag |
| `05_auslass/` | Auslass | leer, kommt Freitag |

Keine der drei Dateien lässt sich drucken, einbauen oder gegen die
Schnittstelle prüfen. Das ist kein knappes Urteil und keine
Geschmacksfrage: in den Dateien ist keine Düse, kein Kegel und keine
Rundung enthalten, weil **keine einzige Fläche gegen die Bauebene
geneigt ist**.

Das ist unangenehm zu schreiben, weil die Handkonstruktion ausdrücklich
der eigene Anteil am Projekt ist. Deshalb unten die vollständige
Beweisführung und eine Liste dessen, was den Befund widerlegen würde.

---

## 2. Was gemessen wurde

Jede Datei wurde als Dreiecksnetz geladen (trimesh) und vermessen:
Hüllmaße, Geschlossenheit, Volumen, Flächenanteile nach Neigung,
Höhenstufen, Querschnitte entlang der längsten Achse, daraus
Kontraktionsverhältnis, Austrittsmaß, Wandstärke und Flanschmerkmale.
Zusätzlich wurde die Draufsicht gerastert und als Bild angesehen.

| Datei | Hüllmaße mm | Dreiecke | geschlossen | Volumen | gegen die Bauebene geneigte Fläche | Höhenstufen |
|---|---|---|---|---|---|---|
| Eingang | 386,0 x 77,6 x 25,0 | 5564 | nein | nicht bestimmbar | **0,0 %** | 29, alle Vielfache von 25/128 mm |
| Beruhigungskammer | 499,1 x 241,4 x 25,0 | 29796 | nein | nicht bestimmbar | **0,0 %** | 2 (0 und 25 mm) |
| Düse | 420,1 x 338,8 x 25,0 | 2192 | nein | nicht bestimmbar | **0,0 %** | 23, alle Vielfache von 25/64 mm |

---

## 3. Beweisführung

Fünf Befunde, die unabhängig voneinander in dieselbe Richtung zeigen:

1. **Keine geneigte Fläche, in keiner der drei Dateien.** Jede Fläche
   steht entweder waagerecht (Deckel und Boden) oder senkrecht
   (Mantel). Eine Kontraktionsdüse besteht fast ausschließlich aus
   geneigten Flächen. Eine Einlaufglocke ebenso.
2. **Die Bauhöhe ist exakt 25,000 mm, bei allen drei Teilen**, und alle
   vorkommenden Höhen sind ganzzahlige Vielfache von 25/64 bzw. 25/128
   mm. Das ist das Raster einer Graustufenumsetzung: ein Bild wird in
   64 oder 128 Helligkeitsstufen auf eine feste Dicke abgebildet.
   Konstruierte Maße sehen nie so aus.
3. **Kein Netz ist geschlossen.** Jedes Dreieck steht für sich
   (Komponenten = Dreiecke). Das ist typisch für einen Konverter, nicht
   für einen CAD-Export.
4. **In der Draufsicht steht Text.** In `Eingang.stl` sind als
   Aussparung die Zeichen "03 333" lesbar, in
   `Beruigungskammer.stl` liegt unter dem Körper eine Zeile aus
   Schriftzeichen. Siehe `out/handteile/Eingang_draufsicht.png` und
   `out/handteile/Beruigungskammer_draufsicht.png`. Ein Bauteil enthält
   keine Bildunterschrift.
5. **Die Umrisse sind Ansichten, keine Schnitte.** Die
   Beruhigungskammer erscheint in der Draufsicht als Parallelogramm,
   also als perspektivisch gesehener Kasten. Ein echtes Bauteil zeigt
   in der Draufsicht seinen Grundriss.

**Was den Befund widerlegen würde:** eine STEP-Datei derselben Teile, oder ein
STL mit geschlossenem Netz, geneigten Flächen und einem Innenkanal, der
sich schneiden lässt. Beides würde das Prüfskript sofort anders
bewerten. Wenn die drei Dateien nur Platzhalter oder Skizzen zum
Hochladen waren, ist der Befund gegenstandslos; dann fehlt lediglich
der Hinweis darauf in der Teileliste.

---

## 4. Was zusätzlich auffällt, unabhängig vom Befund oben

- **Alle drei Teile sind größer als der Bauraum** (386, 499 und 420 mm
  gegen 256 mm am P2S). Auch als echte Bauteile müssten Einlauf,
  Kammer und Düse geteilt und verschraubt werden. Das ist normal, muss
  aber von Anfang an mitgezeichnet werden (Teilungsebene, Flansch,
  Dichtband), weil es die Form bestimmt.
- **Die Schnittstellenangaben im `konstruktion-hand/README.md` sind
  veraltet.** Dort steht noch Flansch 160 x 160 mm, Lochkreis
  130 x 130 mm und Zentrierbund 100 x 100 mm. Seit Etappe M1 gilt
  Flansch **132 x 132 mm**, Lochkreis **120 x 120 mm**, **zwei Stifte
  Ø3** statt Bund (Begründung in `docs/Konzept.md` 16 und
  `docs/Schnittstellen.md` 2). Wer nach dem alten README zeichnet,
  zeichnet an der Messstrecke vorbei. Das steht als Wunsch Nr. 1 in
  `AENDERUNGSWUENSCHE.md`.
- **Die Koordinatenkonvention ist eine andere.** Der Ordner nennt
  z als Strömungsrichtung und y nach oben, die Messeinrichtung rechnet
  mit x in Strömungsrichtung und z nach oben. Das ist kein Fehler,
  solange es bekannt ist. Beim Import einer STEP in die Baugruppe wird
  gedreht.

---

## 5. Empfehlung

1. **Die drei Dateien ersetzen, nicht reparieren.** Aus einem
   Graustufenbild lässt sich kein Bauteil zurückgewinnen.
2. **In echtem CAD zeichnen**, nicht in einem Bildwerkzeug. Für die
   Aufgabe reicht ein kostenloses Programm mit Skizze und Extrusion
   (FreeCAD, Onshape, Fusion für Schüler, Tinkercad für einfache
   Körper). Entscheidend ist, dass am Ende ein **geschlossener
   Volumenkörper** steht.
3. **STEP mitliefern**, nicht nur STL. Eine STEP lässt sich bemaßen,
   messen und in die Baugruppe importieren; ein STL ist nur ein Netz.
4. **Zuerst die Messstrecke**, weil daran die Waage, das Portal und die
   Druckmessung hängen. Die vollständige Anforderungsliste dafür steht
   in `docs/Anforderungen_Messstrecke.md`, die Maßskizze in
   `docs/Masszeichnung_Messstrecke.pdf`, und die fertige Referenz zum
   Importieren liegt als STEP in
   `out/parts/101_Messstreckenmodul_A_FDM_PETG_x1.step` und `102_...`.
5. **Vor dem Hochladen selbst prüfen:**
   `python messeinrichtung/scripts/pruefe_handteile.py --bild /tmp bauteil.stl`
   Das Skript sagt in zehn Sekunden, ob die Datei ein Bauteil ist und
   ob die Maße passen.

---

## 6. Prüfliste für Freitag (Messstrecke und Auslass)

Das Skript prüft diese Punkte automatisch, sobald die Dateien da sind.
Die Grenzwerte stehen hier, damit sie vorher bekannt sind.

**Messstrecke**

| Nr | Merkmal | Sollwert | Grenze |
|---|---|---|---|
| 1 | Innenquerschnitt | 100,0 x 100,0 mm, Ecken 1 mm Fase | ±0,3 mm |
| 2 | Länge | 280 mm (2 x 140) | ±1 mm, siehe Anforderungen 2 |
| 3 | Flansch beidseitig | 132 x 132 x 7 mm | ±0,5 mm |
| 4 | Schraubenbild | 8 x Ø3,4 auf Rechteck 120 x 120 | ±0,2 mm |
| 5 | Stiftbohrungen | 2 x Ø3,1 diagonal auf ±48 mm | ±0,1 mm |
| 6 | Dichtnut | 5,5 x 1,5 mm, Rechteck 108, stromaufwärtige Fläche | ±0,2 mm |
| 7 | Wandstärke | 4 mm | ≥ 2,4 mm |
| 8 | Endscheibentaschen | Ø81,6, 6,3 mm tief, Mitte bei x = 70 | ±0,15 mm |
| 9 | Wellendurchführung Decke | Ø9,0 mit Buchsensitz Ø44 | ±0,1 mm |
| 10 | Traversendurchführung | Ø6,3 bei x = 250 | ±0,1 mm |
| 11 | Fenster | Ø90 mit Tasche 120 x 110 x 3,1 | ±0,2 mm |
| 12 | Bauraum je Druckteil | ≤ 256 mm | hart |

**Auslass** (zusätzlich zu den Auflagen des Ventilatorprojekts aus
`docs/Antwort_Ventilator_Messeinrichtung.md` 2 und 3)

| Nr | Merkmal | Sollwert |
|---|---|---|
| 1 | Eintritt | 100 x 100 mm, Flansch 132 wie oben |
| 2 | Austritt | Ø150,0 (nicht größer als r 75,2), Flansch Ø190, 8 x Ø3,4 auf Lochkreis 172, 6 mm dick, **plan, ohne Nut** |
| 3 | Öffnungswinkel | äquivalent 2θ ≤ 10 Grad, also Länge ≥ 212 mm |
| 4 | Schlauchtülle | 2 mm außen, 20 mm hinter dem Eintrittsflansch, innen bündig |
| 5 | Manschette zum Ventilator | lose Schlaufe, axial ≤ 10 N/mm, quer ≤ 1 N/mm, ≤ 50 g am Ventilator, werkzeuglos abnehmbar |
| 6 | Freiraum | Füße und Gestell außerhalb x 84 bis 404, z 290 bis 400 (Baugruppenkoordinaten des Ventilators) |
| 7 | Kanalbohrung | FDM-Vorhalt +0,15 mm im Durchmesser, keine zusätzliche Slicer-Kompensation |

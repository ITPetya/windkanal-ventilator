<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Montage und Druck der Messeinrichtung (Etappe M1)

Alle Maße in mm. Die Geometrie steckt in `params/parameters.py` und in
den Skripten `scripts/1xx_*.py`; dieses Dokument sagt, wie die Teile
gedruckt und in welcher Reihenfolge sie zusammengebaut werden, und
welche Prüfung nach welchem Schritt bestanden sein muss.

Koordinaten wie im Parameterfile: **X** in Strömungsrichtung ab dem
Eintrittsflansch der Messstrecke, **Y** quer (Auftriebsrichtung, hier
liegen die Seitenwände), **Z** senkrecht (Spannweite des Modells,
Z = 0 ist die Kanalachse, der Tisch liegt bei Z = -169).

Dateien erzeugen: `python scripts/generate_all.py`
Prüfen: `python scripts/pruefskript.py`
(beides mit der CadQuery-Umgebung des Ventilatorprojekts, siehe
Haupt-README; ohne `libgl1` bricht CadQuery beim Import ab).

---

## 1. Was gedruckt wird

3992 cm3 Material, obere Grenze **5,07 kg PETG** (mit 100 % Füllung
gerechnet; Rev. 2: 27 Teile, das Fanggitter 123 und 126 kommt mit
122 cm3 hinzu, der alte Klemmring mit 55 cm3 fällt weg). Davon entfallen 924 cm3 auf die Module 101 und 102, die
Referenz-Messstrecke; wer sie aus Acrylglas oder nach eigener
Zeichnung baut, spart dieses Material. Mit den Füllungen aus der Tabelle unten sind etwa **3,5 kg**
realistisch, ohne die vier Einlegeschalen (nur für den Wandversuch,
0,8 kg) etwa **2,7 kg**. Die Kostenliste in `Konzept.md` 12 nannte
1,5 kg; das war zu wenig, siehe Abschnitt 6.

Die vier größten Posten sind die beiden Messstreckenmodule (1,17 kg),
das Waagengehäuse (0,76 kg), die zwei Füße (0,63 kg) und das
Portalquerhaupt (0,32 kg).

### Druckempfehlungen je Teil

Düse 0,4 mm, PETG, Bettfase 0,4 mm ist **nicht** im CAD modelliert
(anders als beim Ventilator, dort `FDM_BORE_COMP`); vor dem ersten
großen Druck die Elefantenfußkompensation im Slicer prüfen.

| Nr | Bauteil | Anzahl | Lage auf dem Bett | Schichthöhe | Wandlinien | Infill | Stützen / Naht |
|---|---|---|---|---|---|---|---|
| 101 | Messstreckenmodul A **(Referenz, siehe Hinweis unter der Tabelle)** | 1 | **stehend, Druckrichtung X**, Eintrittsflansch unten | 0,20 | 4 (1,6) | 15 % | Nein. Die Flansche stehen auf 45-Grad-Kegeln (12 mm), das Fenster ist rund, die Taschen liegen von außen. Naht in die Kanalecke malen (dort ist die 1-mm-Fase), Scarf-Naht |
| 102 | Messstreckenmodul B **(Referenz)** | 1 | wie 101 | 0,20 | 4 (1,6) | 15 % | wie 101 |
| 103 | Fluchtlehre | 1 | liegend, Fühlerstufen unten | 0,12 | 3 | 30 % | Nein. Die Stufen 0,1 / 0,2 / 0,3 mm nach dem Druck mit der Messuhr prüfen und beschriften |
| 104 | Fensterrahmen | 2 | liegend, Sichtöffnung senkrecht | 0,20 | 4 (1,6) | 25 % | Nein |
| 105 | Nullwinkellehre | 1 | liegend, Hebel flach auf dem Bett | 0,16 | 3 | 40 % | Nein. **PLA**, weil formstabiler als PETG; die Lehre ist ein Messmittel |
| 106 | Endscheibe oben | 1 | liegend, **Zungentasche nach oben** | 0,16 | 4 (1,6) | 40 % | Nein. Klemmschlitz und Querloch nach dem Druck mit 3,2 mm nachbohren |
| 107 | Endscheibe unten | 1 | liegend, Zungentasche nach oben | 0,16 | 4 (1,6) | 40 % | Nein. Die lange Bohrung der Rändelschraube (38 mm) mit 3,4 mm durchbohren, das Gewinde nur in den ersten 12 mm schneiden |
| 108 | Beispielprofil (und jedes Optimiererprofil) | 1 | **stehend, Spannweite = Druckrichtung Z** | **0,12** | 3 (1,2) | 25 %, Zungen massiv | Nein. Diese Lage ist Pflicht: die beiden Stabkanäle Ø3,15 sind dann senkrechte Löcher, die Hinterkante 0,6 mm ist eine durchgehende Wand, und die Schichtstufen liegen quer zur Strömung (ANNAHME 19/20). **PLA** ist zulässig und schneller |
| 109 | Labyrinthbuchse | 1 | stehend, Flansch oben | 0,12 | 4 (1,6) | massiv | Nein. Die vier Kammern sind waagerechte Rillen. Bohrung Ø9 **nicht** nachbohren, sie ist die Drosselstelle (Konzept 3.8) |
| 110 | Gehäuse Unterschale | 1 | stehend, Fußflansch unten | 0,20 | 3 (1,2) | 10 % | **Ja, nur unter dem äußeren Stoßflansch** (Ring 10 mm breit, Außenseite, unkritisch). Sonst nichts |
| 111 | Gehäuse Oberschale | 1 | stehend, unterer Stoßflansch unten | 0,20 | 3 (1,2) | 10 % | **Ja, unter dem oberen Stoßflansch** |
| 112 | Gehäuse Deckel | 1 | liegend, Fenstertasche nach oben | 0,20 | 4 (1,6) | 20 % | Nein |
| 113 | Messrahmen | 1 | **liegend auf der Rückplatte, Druckrichtung Y** | 0,16 | 4 (1,6) | 30 %, Lagerböcke massiv | Nein. In dieser Lage sind alle Wände senkrecht und die Lagersitze Ø22 runde Löcher. Lagersitze nach dem Druck mit einer Reibahle oder dem Lager selbst (warm) auf Maß bringen. **Rev. 3:** erst seit Anschlag und Widerstandsauge auf 136 sitzen, liegt die Rückplatte wirklich auf dem Bett (vorher ragten die Augen 16 mm darunter) |
| 136 | Anschlagjoch (Rev. 3) | 1 | liegend, Anlagefläche unten | 0,16 | massiv | 100 % | Nein. Anschlagbohrung Ø6,4 steht senkrecht, maßhaltig |
| 114 | Festrahmen | 1 | liegend, Stabkrägen nach oben | 0,16 | 4 (1,6) | 40 % | Nein |
| 115 | Portalfuss | **4** | stehend, Fußplatte unten | 0,20 | 4 (1,6) | 25 % | Nein, die Profiltasche ist ein senkrechter Schacht |
| 116 | Portalstrebe | 2 | **auf der Seite** (X-Fläche unten) | 0,20 | 4 (1,6) | 25 % | Nein |
| 117 | Portalquerhaupt | 1 | liegend, **Rippen nach oben**, 190 x 244 gerade auf dem Bett | 0,20 | 4 (1,6) | 20 % | Nein. Mit 244 mm Länge bleiben nur 6 mm Rand, Bett vorher kalibrieren |
| 118 | Schneckenrad | 1 | liegend, Zähne senkrecht | **0,08** | 3 | massiv | Nein. Kleine Schichthöhe, weil die Zahnflanken sonst treppig werden. Nach dem Druck mit der Schnecke von Hand einlaufen lassen |
| 119 | Schnecke | 1 | **stehend, Achse senkrecht** | **0,08** | 3 | massiv | Nein. Stehend ist jede Schicht ein Kreisring mit kleinem Vorsprung, also stützfrei; liegend wäre das Gewinde unbrauchbar |
| 120 | Traversenarm | 1 | liegend, Druckleitung senkrecht zur Bettebene | 0,12 | 3 (1,2) | massiv | Nein. Die Leitung Ø1,3 nach dem Druck mit einem 1,2-mm-Bohrer von Hand durchstoßen und mit Druckluft prüfen |
| 121 | Traversenlager | 1 | stehend, Deckenseite unten | 0,20 | 4 (1,6) | 25 % | Decke des Motorträgers ist eine Brücke von 28 mm: entweder Stützen oder im Slicer als Brücke zulassen |
| 122 | Kalibrierkreuz | 1 | stehend, Kreuz unten, Zunge oben | 0,16 | 4 (1,6) | 40 % | Nein |
| 123 | Fanggitter Rahmen | 1 | **stehend, Dichtnutseite unten** | 0,20 | 4 (1,6) | 40 % | Nein. Stehend sind Falznut und Kanal senkrechte Schlitze; die Innenwand der Falznut ist nur 2,2 mm stark und soll die Last **quer zu den Schichten** tragen, also Füllung 40 % und mindestens 4 Wandlinien |
| 126 | Fanggitter Klemmplatte | 1 | stehend, Taschenseite oben | 0,20 | 4 (1,6) | 30 % | Nein |
| 124 | Einlegeschale a (mit Nase) | 2 | liegend, Nase flach | 0,20 | 3 (1,2) | 10 % | Nein. Nur für den Wandversuch nach A4, Druck kann warten |
| 124 | Einlegeschale b | 2 | liegend | 0,20 | 3 (1,2) | 10 % | Nein |
| 125 | Fuss Messstrecke | 2 | stehend, Fußplatte unten | 0,20 | 4 (1,6) | 15 % | **Ja, innen im Hohlkasten** (Decke 62 x 82 mm, von außen nicht sichtbar) |
| 127 bis 131 | Kalibrieraufbau (Bauplan Stufe 1) | siehe Platte 104 | siehe Druckanweisung | 0,20 | | | Nein |
| 132 bis 135 | Sichtbarmachung (Bauplan Stufe 6) | 1/1/1/2 | 132, 134, 135: Anlagefläche unten; 133 stehend | 0,12 (133), 0,20 | | | Nein |

**Rev. 3, Druckplatten:** Für Stufe 1 des Bauplans (`Bauplan.md`)
erzeugt `scripts/druckfreigabe.py` die Platten 101 bis 104 mit
Schichtprüfung; sie liegen als ENTWURF in `druckvorbereitung/` und sind
**nicht freigegeben**. Die Einstellungen dort gehen dieser Tabelle vor.

Die Lage von **108** und **119** ist nicht verhandelbar, bei allen
anderen Teilen ist sie eine Empfehlung.

**Hinweis zu 101 und 102:** Die beiden Module sind die
**Referenz-Messstrecke** dieser Veroeffentlichung und werden gedruckt
wie jedes andere Teil, stehend in Stroemungsrichtung, sonst brauchen
sie Stuetzen im Kanal. Wer die Messstrecke anders herstellt (eigene
Zeichnung, Acrylglas, gefraest), haelt sich an
`Anforderungen_Messstrecke.md`; die Montageschritte S1 bis S3 gelten
dann unveraendert, und die dort genannten Masse sind Abnahmemasse.

---

## 2. Kaufteile für M1

| Stück | Teil | Maß | Bemerkung |
|---|---|---|---|
| 1 | Silberstahl Ø8 h6 | 250 mm | Modellwelle, aus einem Stab 500 mm |
| 2 | Silberstahl Ø3 | je 100 mm | Biegestäbe im Profil, je Profil wiederverwendet |
| 2 | Silberstahl Ø6 | je 200 mm | Zugstäbe des Festrahmens; der vordere ist der Anschlag |
| 2 | Kugellager 608 | 8 x 22 x 7 | Modellwelle im Messrahmen |
| 2 | Kugellager 686 | 6 x 13 x 5 | Traversenachse, Außenlager der Schnecke |
| 2 | Aluminiumprofil 30 x 60 | je 447 mm | Portal, mit Nutsteinen M5 und M8-Schrauben |
| 1 | Messingrohr 6 x 1 | 120 mm | Traversenachse, führt die Druckleitung |
| 2 | PMMA 3 mm | 102 x 102 | Seitenfenster |
| 1 | PMMA 3 mm | 70 x 70 | Gehäusedeckel |
| 1 | O-Ring-Schnur Ø2 | 1 m | Fensterdichtung, auf Länge geklebt |
| 1 | Dichtband 5 x 3 selbstklebend | 3 m | Flansche und Gehäusestöße (wie Ventilator) |
| 1 | Silikonfolie 0,3 mm | A5 | Membranen der sechs Deckeldurchführungen |
| 14 | Messingröhrchen Ø1,5 | je 10 mm | Wanddruckbohrungen |
| 1 | Stahldrahtgitter Ø1,2, Masche 22 | 150 x 150 | Fangsicherung |
| - | M3 x 25 mit Mutter und Scheibe | 32 | Flanschstöße der Messstrecke |
| - | M3-Gewindeeinsätze M3 x 5,7 | 40 | Gehäuse, Decke, Traversenlager, Fenster |
| - | M5-Nutsteine und Schrauben | 12 | Portal |
| - | Holzschrauben 4 x 30 | 16 | Füße und Portalfüße auf der Tischplatte |

Nicht in M1 enthalten (kommt in M2): Zellen, Motoren, Geber, Sensoren,
Messrechner.

---

## 3. Montagereihenfolge

Jeder Schritt endet mit einer Prüfung. Keinen Schritt überspringen,
weil mehrere Prüfungen später nicht mehr zugänglich sind.

**S1 Messstrecke vorbereiten.**
Module 101 und 102 entgraten, die 14 Messingröhrchen in die
aufgebohrten Wanddrucklöcher einkleben (Sekundenkleber sparsam, Röhrchen
**bündig** mit der Innenwand, keine Klebefahne im Kanal). Die
Messbohrung Ø0,6 danach von innen mit einer Nadel auf Durchgang prüfen.
Die 12 Löcher der Reihe (Frage 12) bleiben vorbereitet, aber mit einem
Tropfen Silikon **luftdicht verschlossen**, bis sie gebraucht werden;
sie müssen 620 Pa halten.
*Prüfung:* alle 14 Röhrchen frei, Reihe dicht, Wand innen stufenlos.

**S2 Flanschstoß A gegen B.**
Zwei Stifte Ø3 x 12 in die Diagonalbohrungen setzen, Dichtband 5 x 3 in
die Nut der stromaufwärtigen Fläche von Modul B legen, Module mit
8 x M3 x 25 verschrauben.
*Prüfung:* Fluchtlehre (103) innen über den Stoß legen. Die 0,2er Stufe
darf **nicht** mehr unter die Lehre passen, sonst Stifte und Flansch
nacharbeiten. Grenze aus Schnittstellen.md: Wandstufe ≤ 0,2 mm.

**S3 Füße und Höhe.**
Füße 125 unter die Bodenverdickungen schrauben (je 4 x M3 in
Gewindeeinsätze), Messstrecke auf den Tisch stellen, Fußplatten
anschrauben.
*Prüfung:* Kanalachse 169 ± 1 mm über der Tischplatte, Kanal in Längs-
und Querrichtung mit der Wasserwaage auf 0,5 Grad.

**S4 Endscheiben und Modell.**
Obere Endscheibe 106 auf das untere Ende der Welle Ø8 klemmen (eine
M3-Schraube im Klemmschlitz), Welle von oben durch die Labyrinthbuchse
109 und die Deckenbohrung stecken, Buchse mit drei M3 auf der
Deckenverdickung festschrauben. Zwei Stäbe Ø3 in das Profil 108
schieben, Profil von unten in die Tasche der oberen Scheibe drücken
(Presssitz 0,05 mm), untere Scheibe 107 auf die untere Zunge stecken und
mit der Rändelschraube klemmen.
*Prüfung:* Spalt zwischen Scheibenrand und Tasche rundum 0,8 ± 0,15 mm
(Fühlerlehre durch das offene Fenster), Profil von Hand drehbar ohne
Anlaufen, Scheiben bündig mit Boden und Decke (Lineal, Stufe ≤ 0,2 mm).

**S5 Fenster.**
O-Ring-Schnur in die Ringnut der Fenstertasche legen, PMMA-Scheibe
einlegen, Rahmen 104 mit sechs M3 anziehen (handfest, die Scheibe wird
im Betrieb vom Unterdruck selbst angesaugt).
*Prüfung:* Scheibe innen bündig mit der Wand, keine Lücke am O-Ring.

**S6 Waage vormontieren, außerhalb des Kanals.**
Messrahmen 113: zwei Lager 608 einsetzen, Anschlagjoch 136 mit drei
M3 an die Rückplatte schrauben. **Rev. 3, Reihenfolge:** zuerst den
NEMA14 (um 45 Grad gedreht, vier Schrauben M3 mit niedrigem Kopf
DIN 7984) anschrauben, solange Welle und Rad noch nicht eingebaut
sind. Erst dann Schnecke 119 auf die Motorwelle (zwei
Klemmschrauben), Außenlager 686 aufstecken, Welle mit Schneckenrad 118.
In Bauplan-Stufe 1 entfallen Motor, Schnecke und Rad; an die Stelle
des Rades tritt die Wellensperre 127. Festrahmen 114 mit den beiden
Zugstäben Ø6 bestücken.
*Prüfung:* Welle dreht sich mit dem Motor 1:20, Spiel am Rad von Hand
unter 0,2 Grad (am Hebel der Nullwinkellehre gemessen: 0,15 mm auf
80 mm). Selbsthemmung prüfen: am Rad drehen, die Schnecke darf sich
nicht mitdrehen.

**S7 Portal (Rev. 3: vier Beine).**
Vier Portalfüße 115 lose auf die Tischplatte stellen (X = -10 und
X = 150, Y = ±100 von der Kanalmitte), Aluprofile einsetzen und mit je
zwei M5 in die Nuten der breiten Seite klemmen. Querhaupt 117 auflegen
und mit acht M8 in die Kernbohrungen schrauben; es legt die Lage der
Beine zueinander fest. Dann die Streben 116 bei X = -10 und X = 150 an
die Innennuten, zuletzt die Füße auf den Tisch schrauben.
*Prüfung:* Querhaupt waagerecht, Unterkante 290 ± 1 mm über der
Kanalachse. Mit der Hand am Querhaupt ziehen: der Weg an der Oberkante
darf bei etwa 50 N Zug nicht über 0,2 mm liegen (entspricht k ≥
250 N/mm; gerechnet sind 782 N/mm mit vier Beinen, Rev. 3, params.portal_steifigkeit).

**S8 Waage einhängen.**
Vier Pendeldrähte Ø0,5 vom Querhaupt zur Kopfplatte des Messrahmens,
Länge 73 mm, Klemmhülsen in den Senkungen. Festrahmen an die zwei
Zugstäbe hängen und am Querhaupt klemmen; die Kopfplatte des
Messrahmens läuft dabei mit der Bohrung Ø6,4 im Anschlagjoch 136
über den vorderen Stab.
Wellenende von unten in die Lager schieben und die obere Endscheibe
noch einmal ausrichten.
*Prüfung:* Messrahmen hängt frei, Anschlagspiel rundum 0,20 mm
(Fühlerlehre zwischen Stab und Bohrung), Weg bis zum Anschlag in jeder
Richtung gleich. Der Rahmen darf nirgends am Festrahmen oder am
Gehäuse anliegen, Mindestabstand 5 mm (gerechnet 13 mm).

**S9 Zellen.**
Die drei Zellen auf den Festrahmen schrauben, die Stabgelenke Ø0,6 x 30
einhängen (zwei in Y für den Auftrieb, einer in X für den Widerstand).
Die Stäbe müssen **spannungsfrei** sein: erst die Zelle festschrauben,
dann den Stab einhängen, nie umgekehrt.
*Prüfung:* Nullpunkt bei stehendem Ventilator über 10 min: Drift
unter 5 mN. Auflage von Hand prüfen: 100 g auf die Nullwinkellehre
geben, die Auftriebsachse muss etwa 1 N anzeigen.

**S10 Gehäuse.**
Dichtband in die Nut der Deckenverdickung, Unterschale 110 mit acht M3
auf die Decke schrauben, Entlastungsschlauch Ø8 an die Tülle und zum
Diffusoreintritt führen, Kabel durch die Durchführung, Oberschale 111
und Deckel 112 aufsetzen; die sechs Durchführungen im Deckel mit
Silikonfolie abdecken und die Drähte und Stäbe durchstechen.
*Prüfung:* Dichtheitsprobe nach Konzept 3.8: Ventilator auf
Arbeitspunkt, Druckkanal 4 (Gehäuse gegen Umgebung) muss **-14 Pa**
anzeigen. Zeigt er mehr als -5 Pa, leckt das Gehäuse; zeigt er weniger
als -40 Pa, ist der Entlastungsschlauch geknickt. Zusatzprobe: Schlauch
abklemmen, der dann gemessene Druck verrät die Leckfläche.

**S11 Traverse.**
Traversenarm 120 auf das Messingrohr klemmen, Rohr von unten durch die
Decke von Modul B stecken, Lager 121 aufsetzen, O-Ring einlegen, Motor
anschrauben, Druckleitung oben anschließen.
*Prüfung:* Arm überstreicht ±13 Grad ohne die Wand zu berühren
(Sondenspitze bei X = 150 auf ±22,5 mm in Y), Druckleitung dicht
(Schlauch zuhalten, Sensor muss stehen bleiben).

**S12 Fanggitter als Zwischenteil (Teile 123 und 126, Rev. 2).**
1. Gewebe **124 x 124 mm** zuschneiden (Blechschere, Kanten entgraten;
   das Gewebe ist weichgeglüht, ANNAHME 45).
2. Rand **8 mm umlaufend um 90 Grad abkanten**: Gewebe mit einer
   geraden Leiste auf 108 mm Breite in den Schraubstock, Rand mit einem
   Holzklotz umlegen. Die Falze zeigen alle **in dieselbe Richtung**
   (nach stromauf), die Ecken werden ausgeklinkt, nicht gefaltet.
3. Falz in die Nut von Teil **123** stecken (von der stromabwärtigen
   Seite), bis das Gewebe plan aufliegt.
4. Flachdichtung 1 mm auflegen, Teil **126** aufsetzen, zwei
   Zentrierstifte Ø3 einsetzen.
5. Das Paket zwischen Austrittsflansch (Messstrecke oder
   Versuchskammer) und Auslass setzen, Dichtband in die Nut von 123,
   acht M3 x 35 mit **1,0 Nm** anziehen, kreuzweise.

*Prüfung:* Gewebe straff und plan (kein Durchhang über 2 mm), Falz
rundum in der Nut (mit einer Taschenlampe gegen die Nut leuchten),
hinter der Gitterebene **40 mm frei** im Auslass, Dichtheit über
Druckkanal 3.

*Achtung:* Nach einem Aufprall ist das Gewebe plastisch gedehnt
(Durchbiegung bleibt sichtbar). Dann **ersetzen**, nicht nachspannen
(`Konzept.md` 3.7a).

---

## 4. Abnahme der Mechanik (Ende M1)

1. **Dichtheit:** bei Arbeitspunkt Druckkanal 4 bei -14 ± 10 Pa.
2. **Spalt:** Endscheibenspalt rundum 0,8 ± 0,15 mm, Scheiben bündig.
3. **Wandstufe:** an allen drei Stößen ≤ 0,2 mm (Fluchtlehre).
4. **Anschlag:** 0,20 mm rundum, Kraft am Anschlag 4,0 N (Auftrieb) und
   0,62 N (Widerstand), beide unter der Nennlast der Zellen.
5. **Freigängigkeit:** Modell über den ganzen Winkelbereich -10 bis
   +20 Grad drehbar, kein Anlaufen, Berührungserkennung meldet nichts.
6. **Nullpunkt:** Drift unter 5 mN in 10 min, Hysterese nach einem
   Anschlagkontakt unter 10 mN.
7. **Steifigkeit Portal:** Weg am Querhaupt unter 0,2 mm bei 50 N.
8. **Höhe und Lage:** Achse 169 ± 1 mm, Kanal auf 0,5 Grad waagerecht.

---

## 4a. Winkelplan der Polare (auch für die Viewer-Simulation)

Diese Zahlen bestimmen, was die Mechanik können muss, und sie sind
gleichzeitig die Vorgabe für die Darstellung der Simulation. Sie stehen
maschinenlesbar in **`out/polare.json`** (erzeugt von
`scripts/viewer_polare.py`, von jedem Zweig aus lesbar mit
`git show messeinrichtung:messeinrichtung/out/polare.json`).

| Angabe | Wert |
|---|---|
| Winkelbereich α | **-10 bis +20 Grad** |
| Schritt | **1,0 Grad**, 31 Winkel |
| Zweige | **hin und zurück** (Hysterese), zusammen 61 Punkte |
| Stellzeit je Schritt | **0,3 s** (177,78 Schritte je Grad, Rampe 2000 Schritte/s, 8000 Schritte/s²) |
| Haltezeit je Winkel | **13,0 s** = 8 s einschwingen + 5 s mitteln |
| Dauer einer Polare | **etwa 14 min** (ohne die Nachlauftraversen) |
| Hardwaregrenzen | -12 bis +22 Grad (Firmware), dort steht der Endanschlag |
| Drehachse | senkrecht (z), bei x = 70 mm, y = 0 |
| dreht mit | Profil 108, **Endscheibe oben 106 und unten 107**, Modellwelle 201, Schneckenrad 118 |
| steht fest | Kanal 101/102, Portal 115 bis 117, Gehäuse 110 bis 112, Waagenrahmen 113/114 |
| Traverse | 41 Punkte über 45 mm (Schwenk ±13 Grad um x = 250 mm); auf dem Hinweg bei jedem Winkel, auf dem Rückweg nur bei α = -8, -4, 0, 4, 8, 12, 16 Grad |

Vorzeichen: α positiv heißt, die Nase dreht **gegen den Uhrzeigersinn,
von oben gesehen** (Drehung um +z). Die Endscheiben drehen mit dem
Profil; der 0,6-mm-Spalt zur Kanalwand bleibt dabei überall gleich.

---

## 5. Was nach dem ersten Zusammenbau gemessen werden muss

Diese Punkte gehören auf die Messliste in `Konzept.md` 14 und sind
Voraussetzung dafür, dass die gerechneten Unsicherheiten stimmen:

| Nr | Messung | Mittel | hängt daran |
|---|---|---|---|
| M1-1 | Wandstufe an den drei Stößen | Fluchtlehre 103, Fühlerlehre | ANNAHME zur Wandrauheit, Druckverlust |
| M1-2 | Endscheibenspalt rundum, bei 0 und bei 20 Grad | Fühlerlehre | Spaltbudget 0,620 von 0,80 mm |
| M1-3 | Winkelwiederholbarkeit des Zungensitzes an fünf gedruckten Profilen | Nullwinkellehre 105 und Messschieber | ANNAHME 17, ersetzt die Stiftlöcher; erwartet 0,14 Grad |
| M1-4 | Auslenkung der unteren Endscheibe unter 2,8 N Querlast am Profil | Messuhr | gerechnete Profilbiegung 0,145 mm |
| M1-5 | Steifigkeit des Portals in Y und X | Federwaage und Messuhr | gerechnet 782 und 261 N/mm (Rev. 3, vier Beine; vorher 462 und 154) |
| M1-6 | Reibmoment der Labyrinthbuchse (Welle ohne Profil durchdrehen) | Federwaage am Hebel | darf die Momentmessung nicht verfälschen |
| M1-7 | Selbsthemmung der gedruckten Schnecke | Hand am Rad | ANNAHME 38 (mu = 0,2) |
| M1-8 | Leckvolumen des Gehäuses (Schlauch abgeklemmt) | Druckkanal 4 | Modell in Konzept 3.8 |

---

## 6. Folgen für die Kostenliste

Gegenüber `Konzept.md` 12 ändern sich drei Posten. Sie sind in der
Liste dort noch nicht nachgezogen:

| Posten | Konzept | M1 | Grund |
|---|---|---|---|
| Filament | 1,5 kg, 30 Euro | **3,5 kg, 70 Euro** (mit Einlegeschalen 4,3 kg) | gerechnetes Volumen aller 27 Teile, 3992 cm3 |
| Portal | gedruckt, 0 Euro | **2 Aluprofile 30 x 60 x 447 mit Zubehör, 25 Euro** | gedruckt 7,7-fach weicher, 1,1 kg Filament und 20 h Druckzeit |
| Winkelantrieb | NEMA17 | **NEMA14**, gleicher Preis | Gehäuse nur 108 mm breit, Moment 2 mNm |

Neu und klein: zwei Silberstahlstäbe Ø3 (3 Euro), O-Ring-Schnur Ø2
(4 Euro), Messingrohr 6 x 1 (3 Euro).

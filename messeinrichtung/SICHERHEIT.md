<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Sicherheitshinweise der Messeinrichtung

Diese Datei gehört zur Messeinrichtung (Version 0.9.0-beta) und ist so
geschrieben, dass sie ohne Änderung in eine Sicherheitsunterlage des
Gesamtprojekts übernommen werden kann. Sie behandelt **nur** die
Gefährdungen, die von der Messeinrichtung ausgehen oder die sie
mitverursacht. Für den Ventilator gelten zusätzlich dessen eigene
Hinweise (Abschnitt 1).

**Kein Teil dieser Messeinrichtung ist bisher gebaut oder erprobt
worden** (`docs/Reifegrad.md`). Alle Zahlen hier sind gerechnet. Wer
baut, prüft sie am eigenen Aufbau nach.

**Safety summary (English).** This rig is operated in front of a fan
whose impeller turns at up to 5500 rpm: never stand in the rotor plane,
never run the fan without its containment ring and guards. The test
section runs at about 590 Pa below ambient, so windows and lids are
pulled in, not out, but fittings can be sucked off. A catch grid between
the test section and the fan is **mandatory**: without it, a part that
comes loose is thrown into the impeller. Secure the model before every
run, wear eye protection while the fan runs, and keep hearing protection
at hand. Nothing here has been built or tested yet.

---

## 1. Berstgefahr des Ventilators (die größte Gefahr)

Die Messeinrichtung steht **vor** einem saugenden Axialventilator. Sein
Laufrad dreht mit bis zu 5500 1/min. Wenn dort etwas bricht oder
hineingerät, fliegen Bruchstücke mit der Umfangsgeschwindigkeit des
Laufrads weg.

- **Nie in der Rotorebene stehen oder arbeiten**, auch nicht beim
  Hochfahren und nicht "nur kurz".
- Der Ventilator wird **nur mit seinen Schutzeinrichtungen** betrieben
  (Containmentblech, Einlass- und Auslassgitter). Fehlt eine davon,
  wird nicht gemessen.
- Das Warnschild des Ventilatorprojekts gehört in die Rotorebene und
  bleibt lesbar.
- Die Messeinrichtung hebt diese Forderungen nicht auf und ersetzt sie
  nicht. Sie fügt eine eigene hinzu: **das Fanggitter** (Abschnitt 3).
- Der Not-Aus des Ventilators bleibt unverändert und ist der schnellste
  Weg, alles anzuhalten. Er muss im Stehen erreichbar sein, ohne vor
  oder hinter den Ventilator zu greifen.

Die Messeinrichtung kann den Ventilator über die Steuerungs-API
beschleunigen. Sie fährt ihn aber nur in dem Bereich, den die Steuerung
freigibt, und gibt bei jedem Abbruch Gas auf null; bleibt das
Lebenszeichen der Steuerung länger als 500 ms aus, bricht sie ab
(`docs/Schnittstellen.md`, `docs/Messrechner.md`).

## 2. Unterdruck in der Messstrecke

Im Betrieb herrscht in der Messstrecke rund **590 Pa Unterdruck**
gegenüber dem Raum (Variante B, `docs/Konzept.md` 3.1). Das sind 59 N
auf jedes Zehntel Quadratmeter Wandfläche.

- Der Unterdruck **zieht Deckel, Fenster und Dichtungen nach innen**.
  Das ist die gutmütige Richtung: Was aufliegt, wird festgehalten.
- Gefährlich ist das Gegenteil: **lose Teile im Inneren werden
  angesaugt** und wandern stromab zum Ventilator. Dazu gehören
  Klebeband, Wollfäden, Schrauben, Stopfen der Wanddruckbohrungen und
  Werkzeug, das jemand "nur abgelegt" hat.
- **Vor jedem Lauf in die Messstrecke sehen** und sie leer räumen.
- Die Stopfen der Wanddruckbohrungen müssen 590 Pa halten und sind
  zusätzlich mechanisch gesichert (`docs/Konzept.md` 9).
- Der Unterdruck wirkt auch auf das **Waagengehäuse** (etwa 590 Pa auf
  die Schalen). Das Gehäuse wird nicht geöffnet, solange der Ventilator
  läuft: Der Druckausgleich erfolgt über einen Schlauch, und ein
  geöffnetes Gehäuse zieht Luft und Kleinteile durch die
  Wellendurchführung.
- Ein Leck ist kein Sicherheitsproblem, aber ein Messfehler. Es wird
  über den dritten Druckkanal erkannt.

## 3. Fanggitter: Pflicht, nicht Zubehör

Zwischen Messstrecke (oder Versuchskammer) und Auslass sitzt ein
**Fanggitter** aus Edelstahlgewebe, Draht Ø1,2 mm, Masche 22 mm, in
einem Rahmen formschlüssig eingespannt (Teile 123 und 126).

- **Ohne eingebautes Fanggitter wird nicht gemessen.** Es ist das
  einzige Bauteil zwischen einem losgerissenen Modell und dem Laufrad.
- Ausgelegt ist es auf **45 J**: 100 g bei 30 m/s. Das Gewebe dehnt
  sich dabei rechnerisch um 24,9 % und beult etwa **35 mm** nach
  stromab aus. Dieser Raum hinter dem Gitter muss frei bleiben, sonst
  schlägt das Gewebe auf das nächste Bauteil durch.
- Der Draht muss **weichgeglüht** sein (Bruchdehnung mindestens 30 %).
  Harter oder kaltverfestigter Draht reißt, statt sich zu dehnen; er
  hält den Fall nicht. Die Werkstoffangabe gehört zur Abnahme
  (`docs/Konzept.md` 14, Messung 23).
- **Nach jedem Aufprall wird das Gewebe ersetzt**, nicht nachgespannt:
  Es ist dann plastisch gedehnt und beim zweiten Mal weicher.
- Das Fanggitter ist kein Fingerschutz. Es ersetzt die Schutzgitter des
  Ventilators nicht.

## 4. Modell und Endscheiben sichern

Ein Profil in der Strömung trägt bei 28 m/s einige Newton und schwingt
dabei. Löst es sich, wird es zum Geschoss (Abschnitt 3).

- Das Modell sitzt **formschlüssig**: eine Zunge 20 x 4,4 mm in der
  Endscheibe und zwei Stahlstäbe Ø3 mm in der Spannweite. Geklebte oder
  nur geklemmte Modelle sind nicht zulässig.
- **Vor jedem Lauf von Hand prüfen:** Modell fest, beide Endscheiben
  fest, Schrauben der Endscheiben angezogen, Welle im Sitz, Zunge ganz
  eingeschoben.
- Zwischen Endscheibe und Wand bleibt ein Spalt von 0,80 mm. Berührt
  das drehende Modell die Wand, erkennt das die elektrische
  Berührungserkennung und die Messung bricht ab. Diese Erkennung ist
  eine Messhilfe, **keine Schutzeinrichtung**: Sie verhindert keinen
  Bruch, sie meldet ihn.
- Gedruckte Modelle altern. Ein Profil mit sichtbarem Riss, mit
  gelösten Schichten oder nach einem Anschlag wird ausgetauscht, nicht
  weiterverwendet.
- Der Winkelantrieb ist selbsthemmend, die Motoren sind im Messtakt
  stromlos. Trotzdem wird in die laufende Messstrecke nicht gegriffen;
  der Antrieb kann jederzeit anfahren, solange der Messrechner läuft.

## 5. Versuchskammer statt Messstrecke

Die Versuchskammer ist der einfachste Aufbau, aber nicht der
harmloseste: Gegenstände darin sind weder formschlüssig gehalten noch
auf Festigkeit geprüft.

- Nur **Gegenstände hineinstellen, die nicht zerlegt werden können**:
  keine losen Anbauteile, keine Räder, die sich lösen, nichts
  Zerbrechliches, nichts aus Glas, nichts Flüssiges.
- Die Versperrung bleibt unter **10 %** der Querschnittsfläche
  (10 cm² bei 100 x 100 mm). Mehr staut die Strömung, erhöht die Kräfte
  und kann den Gegenstand losreißen.
- Leichte Gegenstände werden **beschwert oder befestigt**. Ein
  Modellauto von 100 g ist genau der Fall, auf den das Fanggitter
  gerechnet ist, also die Auslegungsgrenze und nicht der Normalfall.
- Deckel schließen, bevor der Ventilator anläuft. Der Unterdruck hält
  ihn, aber nur, wenn er aufliegt.

## 6. Elektrik des Messknotens

Der Messknoten arbeitet ausschließlich mit **Kleinspannung**: 5 V über
USB und 12 V für die Schrittmotortreiber, zwei getrennte Versorgungen
mit einem Sternpunkt (`docs/Elektroschema_Messknoten.md`).

- An der Messeinrichtung gibt es **keine Netzspannung**. Wer eines der
  Netzteile öffnet oder ersetzt, verlässt diesen Ordner: Das ist Sache
  einer Elektrofachkraft.
- Vor dem ersten Einschalten die Prüfliste abarbeiten
  (`docs/Elektroschema_Messknoten.md` 8). Ein vertauschter Stecker an
  den Wägezellen zerstört die Zelle oder den Verstärker.
- Die Schrittmotortreiber werden warm. Sie werden nach jeder Fahrt ganz
  abgeschaltet; wenn sie dauerhaft bestromt bleiben, gehört ein
  Kühlkörper darauf.
- Das 12-V-Netzteil wird **vor** dem Messrechner getrennt, wenn am
  Aufbau gearbeitet wird, und die Motoren sind vor jedem Eingriff
  stromlos.

## 7. Lärm und Dauerbetrieb

Der Geräuschpegel des Kanals ist **nicht gemessen** (Annahme 11). Bei
28 m/s in einem Raum ohne Dämpfung ist mit einem Pegel zu rechnen, der
Gehörschutz nötig macht.

- Gehörschutz bereitlegen und beim ersten Hochfahren tragen, bis
  gemessen ist.
- Der autonome Optimierbetrieb fährt viele Polaren hintereinander.
  Dabei bleibt jemand in Hörweite und in Sichtweite des Not-Aus;
  unbeaufsichtigter Dauerbetrieb ist nicht vorgesehen.
- Rauch oder Nebel zur Sichtbarmachung nur, wenn der Raum es zulässt
  (Rauchmelder, Lüftung, Hausordnung).

## 8. Kurze Prüfung vor jedem Lauf

1. Schutzeinrichtungen des Ventilators vollständig, Warnschild lesbar.
2. Fanggitter eingebaut, Gewebe unbeschädigt, 35 mm dahinter frei.
3. Messstrecke oder Kammer leer geräumt, Fenster und Deckel zu.
4. Modell und beide Endscheiben von Hand auf festen Sitz geprüft.
5. Stopfen der Wanddruckbohrungen gesteckt und gesichert.
6. Niemand in der Rotorebene, Not-Aus im Stehen erreichbar.
7. Augenschutz auf, Gehörschutz griffbereit.
8. Erst dann Gas geben, und zwar langsam.

## 9. Sichtbarmachung mit Nebel (Bauplan Stufe 6)

Rauch nur aus einer **handelsüblichen Nebelmaschine mit CE-Zeichen**
und dem dafür zugelassenen Fluid auf Wasser-Glykol-Basis. **Kein
offenes Feuer**: keine Räucherstäbchen, keine Rauchpatronen, kein
brennendes oder verdampftes Öl. Ausführlich in `docs/Bauplan.md` 6.4.

1. **Brandmelder:** Nebel löst optische Melder aus. Nur in Räumen ohne
   Aufschaltung auf eine Brandmeldeanlage oder nach Absprache mit dem
   Betreiber. Melder nie abkleben oder abschalten.
2. **Lüftung:** höchstens 2 min Nebel je Lauf, danach lüften. Personen
   mit Asthma oder Allergien nicht im Raum.
3. **Heiß:** die Düse der Nebelmaschine wird über 200 °C heiß; Abstand
   zu Druckteilen mindestens 0,5 m, Nebel über die Pufferbox führen.
4. **Strom:** Nebelmaschine nur an einer Steckdose mit FI-Schutzschalter,
   Kabel fern vom Fanggitter. Pumpe und LED mit 12 V aus einem
   CE-Steckernetzteil.
5. **Rauchbetrieb nur bis 10 m/s.** Die Sonde ist gegen Ansaugen
   gesichert (Führung 132, Kragen, Knick); vor jedem Lauf von Hand
   ziehen (hält ≥ 5 N).
6. **UV** nur UV-A ≥ 385 nm, ≤ 3 W, nicht in die Lampe sehen.
7. **Reinigung:** PMMA nur mit Wasser und Spülmittel, kein Alkohol.
   Sensoren vor dem Ausblasen der Druckbohrungen abziehen.

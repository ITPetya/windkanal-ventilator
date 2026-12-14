<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Schnittstellen und Änderungswünsche

Dieses Dokument hält fest, wo die Messeinrichtung an Teile stößt, die
nicht zu ihr gehören: an den **Ventilator** (Mechanik) und an dessen
**Firmware**. Es ist der einzige Ort, an dem die Messeinrichtung
Änderungen an diesen Teilen verlangt; geändert wird außerhalb von
`messeinrichtung/` nichts.

Für Nachbauer ist der Abschnitt doppelt nützlich: Er sagt, welche
Eigenschaften ein **beliebiger** Ventilator haben muss, damit diese
Messeinrichtung an ihm arbeiten kann (Flansch, Drehzahl, Schnittstelle,
Lebenszeichen), und welche Annahmen über ihn in die Rechnungen
eingehen.

Stand: Etappe M0 mit Nachtrag vom 9.12.2026. Zustände: **offen**
(Antwort erbeten), **zugesagt**, **erledigt**, **abgelehnt**.

**Nachtrag vom 9.12.2026:** Einlauf und Diffusor sind jetzt uns
zugeordnet (Etappe M5, Antwort auf Frage 4). Abschnitt 2 bleibt
deshalb bestehen, ist aber keine Forderung nach außen mehr, sondern
die eigene Bauvorschrift, an die sich M1 und M5 halten müssen. Der Änderungswunsch A1 ist **zugesagt** und in den Maßen
geändert (2θ = 12 Grad statt 16, 333 statt 250 mm, dazu ein gerades
Zwischenstück).

---

## 1. Festlegungen, die übernommen werden (keine Änderung gewünscht)

| Nr | Gegenstand | Quelle | Wert |
|---|---|---|---|
| F1 | Flansch am Diffusoraustritt zum Ventilator | `params.FLANGE_DIFFUSOR` | Innen Ø150,0, außen Ø190, 8 x M3 auf Lochkreis 172, Dicke 6 mm |
| F2 | Dichtstelle Diffusor gegen Aderkrone A | `params.SEAL`, Auslegungsbericht 10a | Nut 5,5 x 1,5 mm für Band 5 x 3 mm, Radien 77,8 bis 83,3 mm |
| F3 | Zentrierung Diffusor gegen Ventilator | Zentrierlehre (Teil 19), Auslegungsbericht 16.6 | zulässiger radialer Versatz 0,5 mm |
| F4 | Kanalwand am Übergang | `params.COUPLING` | Diffusoraustritt r = 75,00 mm; Stufen nur nach außen, je ≤ 0,3 mm |
| F5 | Höhe der Kanalachse über dem Tisch | Fussplatte, Auslegungsbericht 17.1 | **169 mm**. Davon hängen Fuß und Portalhöhe der Messstrecke ab |
| F6 | Schwingungsentkopplung | Kupplung mit Silikonhaut, Auslegungsbericht 16 | Die Messstrecke steht auf eigenen Füßen und ist mit dem Ventilator nur über die Kupplung verbunden |
| F7 | Not-Aus | Zwischenstecker, netzseitig | bleibt unverändert, keine Softwarefunktion ersetzt ihn |
| F8 | Steuerschnittstelle | `docs/Steuerung-API.md` | REST und WebSocket, Lebenszeichen alle 500 ms, Ausbaustufe über `features` |
| F9 | Ausbaustufe 1 | keine Drehzahl-, Strom-, Vibrations- und Temperaturmessung | Die Messeinrichtung braucht davon **nichts**: die Geschwindigkeit wird am Kanal gemessen, nicht aus der Drehzahl gerechnet |

Zu F9 ausdrücklich: Der Messrechner fragt `features` ab, fährt in
Stufe 1 ausschließlich mit `mode=throttle`, und speichert die Nullen
der nicht bestückten Sensoren nicht als Messwerte
(`Steuerung-API.md` Abschnitt 4a).

---

## 2. Schnittstelle Messstrecke gegen Einlauf und gegen Diffusor

**Nachtrag M1 (9.12.2026): drei Maße dieser Schnittstelle haben sich
geändert** (Flanschaußenmaß 160 auf 132 mm, Lochkreis 130 auf 120 mm,
Zentrierbund durch zwei Stifte ersetzt). Die Begründung steht in der
Tabelle. Wer schon ein Gegenstück nach der alten Fassung gebaut hat:
es passt nicht mehr, der Lochkreis ist ein anderer. Gebaut ist bisher
nichts, deshalb ist die Änderung jetzt billig.

Seit dem Nachtrag bauen wir Einlauf und Diffusor selbst (M5). Diese
Schnittstelle bleibt trotzdem festgeschrieben, aus zwei Gründen: die
Messstrecke (M1) entsteht **vor** dem Einlauf, und ein zugekaufter oder
später geänderter Einlauf muss ohne Nacharbeit passen. Sie ist an beiden Enden der Messstrecke **gleich**,
damit die Messstrecke notfalls gedreht eingebaut werden kann und damit
Einlauf und Diffusor dasselbe Gegenstück haben.

| Merkmal | Festlegung | Begründung |
|---|---|---|
| Strömungsquerschnitt | 100,0 x 100,0 mm, Ecken mit 1 mm Fase | Vorgabe; Fase gegen die Eckgrenzschicht |
| Flanschaußenmaß | **132 x 132 mm** (M1, vorher 160), Dicke 7 mm | 160 mm war über dem Bauraum-Optimum und unnötig: bei Kanal 100 x 100 und Wand 4 mm braucht der Flansch 108 mm für die Dichtnut plus 2 x 12 mm für Bohrung und Rand. Dicke 7 mm, weil hier M3 x 5,7 sitzen können (Auslegungsbericht 11) |
| Verschraubung | 8 x M3, 2 je Seite, Lochkreis als Rechteck **120 x 120 mm**, Bohrung Ø3,4 **durchgehend** | M1: durchgeschraubt mit Mutter statt Gewindeeinsatz. Grund: beide Module sind gleich, keine Seite braucht Einsätze, und die Mutter hält im Unterdruck sicherer als ein Einsatz in 7 mm PETG |
| Zentrierung | **zwei Stifte Ø3 x 12 diagonal auf ±48 mm**, Bohrung Ø3,1 | M1: der Zentrierbund 100 x 100 **entfällt**. Er wäre an der Messstrecke ein Bund mit der Breite des Kanals selbst, also kein Material zwischen Bund und Kanalwand. Stifte sind dazu genauer: 0,05 mm Spiel statt 0,15 mm am gedruckten Bund |
| Dichtung | Nut 5,5 x 1,5 mm, Band 5 x 3 mm selbstklebend, umlaufend auf Rechteck 108 mm, ≥ 1,55 mm Abstand zu allen Bohrungen, **immer auf der stromaufwärtigen Flanschfläche** | identisch zum Ventilator (`params.SEAL`); bei 590 Pa Unterdruck ist Dichtheit Pflicht. Die Festlegung "stromaufwärts" ist neu (M1) und nötig, damit an einem Stoß nicht zwei Nuten aufeinandertreffen oder keine |
| Wandstufe am Übergang | ≤ 0,2 mm, nur in Strömungsrichtung nach außen | gleiche Regel wie an der Kupplung; geprüft wird sie mit der Fluchtlehre (Teil 103, `Montage.md` S2) |
| Druckentnahme am Einlauf | **Totaldrucksonde** in der Beruhigungskammer (Messingröhrchen Ø3 x 0,5, stumpf, 60 mm nach dem letzten Sieb, Kammermitte, gegen die Strömung), Anschluss Schlauchtülle 2 mm außen; dazu 4 Wanddruckbohrungen Ø0,6 mm ringförmig verbunden als Rückfallebene | sie ist der Bezug **für beide** guten Druckkanäle (Staudruck und Nachlauf), `Konzept.md` 5 und 6. Sie ersetzt die Annahme über den Düsenverlust durch einen Messwert |
| Anschluss am Diffusor | eine Schlauchtülle 2 mm außen am **Diffusoreintritt**, 20 mm hinter dem Flansch, bündig innen | Entlastungsschlauch des Waagengehäuses (`Konzept.md` 3.8); der Anschluss darf keine Wanddruckbohrung sein, weil dort ein kleiner Strom fließt |

**Druckverlustbudget** (bezogen auf den Staudruck in der Messstrecke,
etwa 480 bis 550 Pa; Herleitung in `Konzept.md` 3.1):

| Bauteil | zulässiger Verlustbeiwert | entspricht | Auflagen |
|---|---|---|---|
| Einlauf gesamt (Glocke, Wabe, Siebe, Düse) | ζ ≤ 0,10 | 48 bis 55 Pa | Kontraktionsverhältnis ≥ 6,25, also Beruhigungskammer ≥ 250 x 250 mm; Wabe plus 2 Siebe; Düsenlänge ≈ Eintrittsseite, Kontur 5. Ordnung (Bell/Mehta) |
| Diffusor 100 x 100 auf Ø150 | ζ ≤ 0,09 | 43 bis 50 Pa | äquivalenter Öffnungswinkel 2θ ≤ 10 Grad, also Länge ≥ 212 mm; weicher Übergang eckig auf rund; keine Stufe am Eintritt |
| Fangsicherung | ζ ≤ 0,12 auf Ø150 | 17 bis 20 Pa | Stahldrahtgitter, Masche 20 bis 25 mm |

Wird das Budget überschritten, sinkt die Messstreckengeschwindigkeit.
Die Empfindlichkeit ist klein (50 % mehr Verlust kosten 0,5 m/s,
`Konzept.md` 3.1), das Budget ist also eine Richtschnur und keine harte
Grenze.

Weitere Auflagen an den **Diffusor**, die aus der Messung folgen:

- Innenwand glatt, keine Rippen oder Schraubenköpfe im Strom. Der
  Diffusor sitzt unmittelbar hinter der Nachlaufmessung; eine Störung
  dort verändert den statischen Druck an der Traversenstation.
- Seit Rev. 2 sitzt das **Fanggitter vor** dem Diffusor, als eigenes
  Zwischenteil am Austrittsflansch der Messstrecke (`Konzept.md` 3.7a).
  Der Diffusor ist damit **nicht** mehr opferbar gefordert: ein
  abgerissenes Profil erreicht ihn gar nicht mehr.
- Dafür braucht der Diffusor zwei Dinge: den Eintrittsflansch nach B
  (132 x 132, 8 x Ø3,4 auf 120, Stifte in den Ecken) und **40 mm
  freien Weg hinter der Gitterebene** ohne Streben, Rippen oder
  Tüllen; dort wölbt sich das Gewebe im Lastfall 35 mm hinein
  (Anforderung N7).
- Der Diffusor trägt die Schlauchtülle für den Entlastungsschlauch des
  Waagengehäuses (siehe Tabelle oben). Sie muss innen bündig und
  gratfrei sein, sonst erzeugt sie einen Nachlauf in der Messebene
  stromauf davon.

---

## 3. Änderungswünsche an den Ventilator

### A1: Austrittsdiffusor Ø150 auf Ø220 (hoher Nutzen, kein Eingriff)

**Zustand: zugesagt** (Antwort auf Frage 2 vom 9.12.2026: eigene Füße,
weiche Manschette, kein Eingriff in den Ventilator). Maße im Nachtrag
geändert.

**Was:** Ein gerades Zwischenstück Ø150, 60 mm lang, und dahinter ein
gedrucktes Kegelstück, Eintritt Ø150, Austritt Ø220, Länge **333 mm**
(2θ = 12 Grad), beides **hinter** dem bestehenden Schutzgitter
(Teil 09). Auf eigenen Füßen stehend, mit einer weichen Manschette
(Streifen der vorhandenen Silikonplatte 1,0 mm oder Moosgummi) an den
Gitterflansch angeschlossen.

**Warum 12 und nicht 16 Grad:** Hinter dem Ventilator liegt der
Nabennachlauf, die Strömung kann im Diffusor einseitig ablösen. Dann
gewinnt er nichts. Der Rechenunterschied zwischen 12 und 16 Grad ist
mit 0,2 m/s belanglos, der Unterschied zwischen anliegender und
abgelöster Strömung aber 3,1 m/s (`Konzept.md` 3.1 Punkt 6). 12 Grad
liegt deutlich unter der Ablösegrenze von etwa 14 Grad, das gerade
Zwischenstück lässt den Nabennachlauf etwas ausmischen. Gerechnet wird
mit einem Rückgewinnungsgrad von 0,70 (**ANNAHME 30**), gemessen wird
er bei der Inbetriebnahme mit und ohne Diffusor.

**Warum:** Am Auslass Ø150 geht bei 0,30 m³/s die kinetische Energie
von **173 Pa** verloren, also 69 % der Ventilatorarbeit
(Auslegungsbericht 8.1 rechnet sie der Anlage zu, das ist richtig, aber
sie ist vermeidbar). Mit dem Austrittsdiffusor sinkt der Austrittsterm
am Betriebspunkt von 154 auf 78 Pa (bei Rückgewinnungsgrad 0,70),
dazu kommen 19 Pa Diffusorverlust.

**Wirkung** (gerechnet mit dem Kennfeld aus `web/assets/simulation.json`,
`messeinrichtung/scripts/konzept_rechnung.py`):

| | ohne | mit (η = 0,70) | mit (η = 1,0) |
|---|---|---|---|
| Betriebspunkt | φ = 0,945 | φ = 1,002 | φ = 1,036 |
| Geschwindigkeit in der Messstrecke | 28,3 m/s | **30,1 m/s** | 31,1 m/s |
| Druckbedarf der Anlage | 289 Pa | 249 Pa | 222 Pa |
| P_DC am Motor | 160 W | **150 W** | 145 W |
| Baulänge | | +393 mm (60 + 333) | |
| Masse | | etwa 450 g Filament | |

**Warum das den Ventilator nicht berührt:**

- Keine Änderung an Teil 06 (Stator-Heckmodul) oder Teil 09
  (Schutzgitter). Der Austrittsdiffusor wird nur davorgestellt.
- Eigene Füße, weiche Manschette: **keine zusätzliche Masse auf den
  Dämpferelementen**, kein neuer Kipp-, Rutsch- oder
  Eigenfrequenznachweis (Auslegungsbericht 17.2, 17.5 bleiben gültig).
- Der Fingerschutz bleibt das Schutzgitter mit Schlitz 12 mm und
  237 mm Abstand zur Rotorhinterkante (ISO 13857). Der Diffusor
  vergrößert den Abstand, er verkleinert ihn nicht.
- Der Ventilator läuft mit kleinerer Arbeitszahl, also mit **weniger**
  Leistung, Strom und Lagerlast. Die Fehlanströmung bleibt innerhalb
  des Gültigkeitsbereichs des Kennfelds (-10 bis +8 Grad,
  Auslegungsbericht 19); der Betriebspunkt φ = 1,00 ist genau der
  Auslegungspunkt.
- Der Austrittsdiffusor steht **hinter** dem Schutzgitter und ist
  deshalb kein Teil des Fingerschutzes. Er darf trotzdem keine
  erreichbare Gefahrstelle schaffen: der Austritt Ø220 ist offen, der
  Abstand zur Rotorhinterkante wächst auf über 600 mm.

**Was das Ventilatorprojekt dazu tun muss:** nur zur Kenntnis nehmen,
dass der Austrittsdiffusor zur Messeinrichtung gehört und in
`messeinrichtung/` eine Teilnummer bekommt. Technisch geändert werden
muss am Ventilator nichts. Wer ihn lieber als Ventilatorteil führt,
kann ihn übernehmen, dann wandert die Datei.

**Falls er doch entfällt:** Variante A mit 28,3 m/s ist voll brauchbar,
der Zielbereich 20 bis 30 m/s wird bis 28,3 m/s abgedeckt. Die
Arbeits-Reynoldszahl sinkt dann von 7,5·10⁴ auf 7,0·10⁴. Es ist kein
Ausschlusskriterium.

### A2: Bestätigung der Höhe der Kanalachse (169 mm)

**Zustand: offen.** Fuß, Portal und Waagenhöhe der Messstrecke sind von
F5 abhängig. Bitte bestätigen, dass die Achshöhe 169 mm in Rev. 5
endgültig ist, oder mitteilen, wenn sie sich noch ändern kann. Eine
spätere Änderung um mehr als ±5 mm macht den Fuß der Messstrecke und das
Portal neu (etwa 400 g Filament).

### A3: Bestätigung von Flansch und Dichtstelle am Diffusoraustritt

**Zustand: offen.** Bitte bestätigen, dass `FLANGE_DIFFUSOR` (Ø190,
8 x M3, Lochkreis 172, Dicke 6 mm, innen Ø150) und die Dichtnut nach
Auslegungsbericht 10a so bleiben. Davon hängt der Diffusorflansch ab.
(Der Klemmring der Fangsicherung hing früher auch daran; seit Rev. 2
sitzt das Fanggitter als Zwischenteil am Austritt der Messstrecke und
braucht diesen Flansch nicht mehr, `Konzept.md` 3.7a.)

### A4: Resonanzlauf-Daten, sobald sie vorliegen

**Zustand: offen, nicht dringend.** Falls der Ventilator einen
Resonanzlauf durchläuft (Stufe 2) oder bei der Inbetriebnahme
Sperrbereiche gefunden werden, wird die Liste der Sperrdrehzahlen
gebraucht. Der Messrechner muss die Geschwindigkeitsregelung
anders führen, wenn ein Gaswert in einen Sperrbereich fällt
(`Steuerung-API.md`, `warn`-Bits 8 und 16, Feld `adj`).

### A5: Darf der Ventilator dauerhaft 6000 1/min drehen?

**Zustand: offen, neu am 10.12.** Seit das Fanggitter in der
Messstrecke sitzt (Vorgabe "beim Tausch gegen die Versuchskammer
eingebaut bleiben", `Konzept.md` 3.7a), kostet es 75 statt 19 Pa. Bei
Nenndrehzahl 5500 1/min bleiben damit **28,6 m/s** statt 30,1 m/s, im
Abriss (c_d = 0,30) 27,4 m/s. Die Arbeits-Reynoldszahl 7,5·10⁴ braucht
28,4 m/s über die ganze Polare und ist damit nicht mehr haltbar.

Gerechnet (`scripts/konzept_rechnung.py`, Affinität Q ~ n, Δp ~ n²):

| Drehzahl | v Messstrecke | Re bei c = 40 mm | φ |
|---|---|---|---|
| 5500 1/min (Nenn) | 28,6 m/s | 75 500 | 0,954 |
| 6000 1/min | etwa 31,2 m/s | etwa 82 000 | etwa 1,04 |
| 6600 1/min (Prüfmodus) | 34,3 m/s | 90 500 | 1,145 |

**Frage:** Ist ein **Dauerbetrieb bei 6000 1/min** zulässig (Lager,
Motorstrom, Resonanz, Festigkeit des Rotors)? Wenn ja, wäre die
Einbuße des Fanggitters vollständig ausgeglichen und 7,5·10⁴ bliebe
mit Reserve. Wenn nein, wird die Arbeits-Reynoldszahl gesenkt auf
7,0·10⁴; das ist kein Beinbruch, muss aber im Bericht stehen.
Gebraucht wird dafür nur eine Aussage, keine Änderung an Hardware oder
Firmware. Der Gasgrenzwert, den die Steuerung heute setzt (71,6 %),
bleibt davon unberührt: gefragt ist nach der Drehzahlgrenze, nicht nach
einer neuen Gasfreigabe.

---

## 4. Änderungswünsche an die Firmware

### B1: Nimmt `throttle` gebrochene Prozentwerte an?

**Zustand: offen.** Die Geschwindigkeitsregelung im Messrechner
(`Konzept.md` 10.2) stellt den Gaswert mit **0,1 %** Auflösung, das
entspricht 1 µs Pulsbreite und ist von der LEDC-Auflösung (0,3 µs,
Auslegungsbericht 13) gedeckt. Frage: Verarbeitet
`{"cmd":"throttle","value":42.3}` bzw. `{"t":"th","v":42.3}` den
Nachkommawert, oder wird auf ganze Prozent gerundet? Bei Rundung auf
1 % springt die Geschwindigkeit in Schritten von etwa 0,4 m/s, das ist
für eine Polare bei konstanter Reynoldszahl zu grob.

**Falls gerundet wird, Wunsch:** `value` als Gleitkommazahl mit 0,1 %
Auflösung annehmen, oder alternativ einen Befehl `esc_us` mit direkter
Pulsbreitenvorgabe innerhalb der bestehenden Gasgrenze.

### B2: Mehrere Gasvorgaben pro Sekunde

**Zustand: offen.** Der Regler im Messrechner schickt 2 Gasvorgaben je
Sekunde. Frage: Ist das unkritisch, oder setzt jede neue Vorgabe die
Rampe zurück bzw. erzeugt sie einen Protokolleintrag (das
Ereignisprotokoll würde volllaufen)? Wunsch, falls nötig: Gasvorgaben
nicht protokollieren, solange sie sich um weniger als 1 % unterscheiden.

### B3: Zeitbezug für die Messdaten

**Zustand: offen, Vorschlag zur Klarstellung.** `zeit_unix_ms` ist 0,
solange keine Uhrzeit per SNTP geholt wurde
(`Steuerung-API.md` Abschnitt 8). Der Messrechner führt deshalb seine
eigene Uhr und schreibt zusätzlich das Feld `ms` (Laufzeit) mit, um
beide Datenströme zusammenzuführen. Das braucht keine Änderung, soll
aber in `docs/Steuerung-API.md` als empfohlenes Vorgehen für
Messrechner stehen.

### B4: Keine weitere Funktion gewünscht

Ausdrücklich **nicht** gewünscht: eine Geschwindigkeits- oder
Staudruckregelung in der Ventilatorfirmware, ein Eingang für den
Fensterschalter der Messstrecke, eine Not-Aus-Rückmeldung. Die
Messeinrichtung hält sich an die bestehende Schnittstelle; der
Fensterschalter hängt am Messknoten und wirkt über den Messrechner
(`Konzept.md` 10.3). Der Prüfmodus (6600 1/min) wird vom Messrechner
nicht angeboten.

---

## 5. Rückmeldungen an das Ventilatorprojekt (keine Änderung, nur Hinweis)

| Nr | Hinweis |
|---|---|
| H1 | Die Zählweise "Anlagenkennlinie = Verluste vor dem Ventilator + Austrittsenergie am Auslass" aus Auslegungsbericht 8.1/19 ist in `messeinrichtung/scripts/konzept_rechnung.py` nachgerechnet und reproduziert den Wert 212 Pa für "ohne Kanal" auf 1 Pa. Die Zählweise ist eindeutig und wird übernommen. |
| H2 | Die Vorgabe "Anlage = 250 Pa bei 0,30 m³/s" ist für einen echten Windkanal zu optimistisch: davon sind 173 Pa Austrittsenergie, für den ganzen Kanal blieben 77 Pa, gebraucht werden etwa 135 Pa. Der Ventilator ist dadurch nicht zu klein, der Betriebspunkt wandert nur auf φ = 0,94 (28,3 m/s statt 30 m/s). Für künftige Revisionen wäre eine Anlagenkennlinie von 290 Pa bei 0,30 m³/s die realistischere Vorgabe. |
| H3 | Der Einlaufschutz (Teile 31, 32) wird im Kanalbetrieb nicht verwendet; dort sitzt die Kupplung. Er bleibt für den Betrieb ohne Kanal sinnvoll. |
| H4 | Das Auslassgitter (Teil 09) kostet mit der neuen, druckbaren Lamellenform 31 Pa, also 12 % der Ventilatorarbeit. Mit dem Austrittsdiffusor A1 ließe es sich auf den größeren Austrittsquerschnitt Ø220 verlegen, wo es bei 7,9 m/s nur noch etwa 7 Pa kostet. Das wäre ein weiterer Gewinn von etwa 24 Pa, verlangt aber ein neues Gitter und einen neuen Fingerschutznachweis. **Nicht beantragt**, nur notiert. |
| H5 | Der Nabennachlauf hinter dem Statorheck füllt die Mitte des Austritts und ist der Grund, warum der Austrittsdiffusor A1 nur mit einem Rückgewinnungsgrad von 0,70 gerechnet wird. Ein angesetzter **Nabenkegel** (Heckkegel am Statorheck, Länge etwa 1,5 x Nabendurchmesser, gedruckt, hohl) würde den Nachlauf verkleinern und damit sowohl den Austrittsverlust des Ventilators allein als auch die Wirksamkeit des Diffusors verbessern. Wie viel, ist ohne CFD nicht zu sagen. **Nicht beantragt**, nur notiert; der Rückgewinnungsgrad wird gemessen und das Ergebnis zurückgemeldet. |

---

## 6. Angaben für eine Darstellung der Polare (3D-Viewer, Animation)

Wer die Messung darstellen will (3D-Viewer des Projekts, Animation,
Vorführung), braucht den Winkelplan. Er liegt maschinenlesbar in
`out/polare.json` und wird aus den Quellen erzeugt, die ihn wirklich
bestimmen, damit er nicht veralten kann:

```bash
python messeinrichtung/scripts/viewer_polare.py   # erzeugt out/polare.json
```

Erzeugt wird die Datei von `scripts/viewer_polare.py` aus den Quellen,
die den Ablauf wirklich bestimmen (`messrechner/konfig.py`,
`firmware/lib/kern/Festwerte.h`, `params/parameters.py`), damit sie
nicht veralten kann. Inhalt in Worten:

| Angabe | Wert | Quelle |
|---|---|---|
| Winkelbereich | **-10 bis +20 Grad** | `konfig.Ablauf.alpha_von/alpha_bis` |
| Schritt | **1,0 Grad** | `konfig.Ablauf.alpha_schritt` |
| Zweige | **hin und zurück**, 61 Punkte | `konfig.Ablauf.beide_zweige` |
| Haltezeit je Winkel | **13,0 s** (8 s einschwingen + 5 s mitteln) | `konfig.Regler.einschwingen_s`, `Ablauf.mittelungszeit_s` |
| Stellzeit für 1 Grad | **0,3 s** (Rampe 2000 Schritte/s, 8000 Schritte/s²) | Firmware, 177,78 Schritte je Grad |
| Dauer einer Polare | **etwa 14 min** ohne Traversen | gerechnet |
| Drehachse | senkrecht, x = 70 mm, y = 0 (Mitte Modul A) | `params.X_MODEL` |
| dreht mit | Profil (108), **beide Endscheiben** (106, 107), Modellwelle (201), Schneckenrad (118) | 4.1 |
| steht fest | Kanal, Portal, Gehäuse, Waagenrahmen | - |
| Traverse | 41 Punkte über 45 mm, Schwenk ±13 Grad um x = 250 mm; auf dem Rückweg nur bei α = -8, -4, 0, 4, 8, 12, 16 Grad | `konfig.Ablauf.traverse_*` |
| Betriebspunkt | v = 28,6 m/s, q = 492 Pa (Rev. 2) | `Konzept.md` 3.1 |

Vorzeichen: α positiv heißt Nase gegen den Uhrzeigersinn, von oben
gesehen (Drehung um +z im Rechtssystem). Die Endscheiben drehen **mit**
dem Profil, sie sind keine feststehenden Wände; genau dafür haben sie
den 0,6-mm-Spalt zur Kanalwand.

**Zwei Hinweise, die die Darstellung betreffen:**

1. Zwischen Austrittsflansch und Auslass sitzt seit Rev. 2 das
   **Fanggitter als Zwischenteil** (Teile 123 und 126, zusammen
   20 mm). Der Auslass und damit der Ventilator rücken um 20 mm nach
   stromab.
2. Die Flanschschrauben sitzen **zwei je Seite auf ±30 mm**, die
   Zentrierstifte in den **Ecken (±60, ±60)**. Falls im Viewer oder in
   der Handzeichnung noch drei Schrauben je Seite oder Stifte auf
   (±48, ±48) stehen: das war falsch, Stifte auf ±48 liegen im Kanal
   (`Anforderungen_Messstrecke.md` B3 und B4).

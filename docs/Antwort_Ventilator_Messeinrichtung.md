# Antwort des Ventilatorprojekts an die Messeinrichtung

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Bezug: `messeinrichtung/docs/Schnittstellen.md` (Branch `messeinrichtung`,
Stand Etappe M0 mit Nachtrag vom 9.12.2026), Abschnitt 3 und 5.
Ventilatorstand: **Rev. 6** (Commit 9e81bbe, Pruefskript 133/133).
Datum: 9.12.2026.

> **Nachtrag 10.12.2026 (Rev. 7):** A1 ist jetzt ein **Ventilatorteil**.
> Der Austrittsdiffusor gehoert zum Ventilator und hat eigene
> Teilnummern: **34** Anschlussring (mit den 6 Gitterschrauben, jetzt
> M3 x 12 ISO 4762), **35/36** Austrittsdiffusor vorn/hinten (Ø161 ->
> Ø220, 2θ = 12°), **37/38** Diffusorsattel vorn/hinten auf 4 Fuessen 29 (Laschen fuer Zwinge, Klebepad oder Holzschrauben),
> **39** Unterlegplatten (±3 mm) und eine Silikonmanschette als Kaufteil.
> Abschnitt 3 bleibt als Pruefung der Auflagen stehen; die Auflagen sind in
> Rev. 7 umgesetzt (Stueckliste, Montageanleitung 8.3b, Berechnungen
> Kap. 13). In `messeinrichtung/` wird nichts geaendert; der Platzhalter im
> Systemviewer entfaellt.

Diese Antwort aendert kein Bauteil. Wo eine Aenderung sinnvoll waere, ist
sie nur beschrieben; sie braucht die Freigabe des Projektverantwortlichen.

Zusammenfassung:

| Nr | Antwort |
|---|---|
| A2 Achshoehe 169 mm | **Bestaetigt** als Nennmass. Unter Last 0,7-0,9 mm tiefer, im unguenstigsten Fall bis etwa 2,5 mm. Eine Aenderung um mehr als ±5 mm ist nicht geplant und wird vorher angekuendigt |
| A3 FLANGE_DIFFUSOR und Dichtnut | **Bestaetigt**, bleibt so. Die Nut sitzt in der Aderkrone A (16), der Diffusorflansch ist plan |
| A1 Austrittsdiffusor | **Freigabe mit Auflagen** (Abschnitt 3): Manschette weich (Schlaufe), Klopftest wiederholen, Gitter 09 bleibt verschraubt, Eintritt Ø ≥ 151, Freiraum hinter dem Steuerkasten |
| H5 Nabenkegel | **Teilweise erfuellt:** Heckkegel 08 ist 70 mm lang = 1,17 x Nabendurchmesser, parabolisch und tangential. 1,5 x D (90 mm) passt nur mit einem laengeren Stator-Heckmodul. Vorschlag: erst messen |
| H4 Gitter auf Ø220 | Zur Kenntnis genommen |

---

## 1. A2: Hoehe der Kanalachse

**169,0 mm ist der Nennwert und bleibt.** Er ist die Summe aus festen
Teilmassen (`params.AXIS_HEIGHT`, Auslegungsbericht 16.6 und 17.1):

| Glied | mm | aenderbar durch |
|---|---|---|
| Fuss 29 (TPU 68D) | 3 | nichts geplant |
| Fussplatte 21 | 8 | nichts geplant |
| Daempferelement 18 (Hoehe ungeladen) | 50 | nur bei einem neuen Daempferkonzept |
| Ventilatortraeger 20 | 8 | nichts geplant |
| Achse ueber der Traegeroberseite (Anschraubaugen am Stator-Heckmodul) | 100 | nichts geplant |
| **Summe** | **169** | |

Rev. 6 (Not-Aus-Platte) aendert daran nichts.

**Was die tatsaechliche Hoehe im Betrieb verschiebt (alles nach unten,
nichts davon aendert das Nennmass):**

| Ursache | Betrag | Bemerkung |
|---|---|---|
| Einfederung der Daempfer unter dem Gewicht | 0,7-0,9 mm | Bericht 16.5 / 16.6 |
| Setzen und Kriechen der TPU-Daempfer | einige 0,1 mm | Spannung 4,0 MPa ≤ 5 MPa. Nach einer Woche nachmessen (Montageanleitung 34) |
| Daempferwand 1,6 auf 1,2 mm, falls der Klopftest es verlangt (Bericht 16.5/16.8) | Einfederung etwa 2,1 mm statt 0,9 | Die Steifigkeit geht etwa mit t³. Die Hoehe ungeladen bleibt 50 mm |
| Motor vermessen (`MOTOR`-Annahmen: Grundplattenlaenge, Lochkreis) | 0 | verschiebt nur die axiale Kette, die Achse bleibt die Gehaeuseachse |
| Masse am Ventilator (z. B. Manschette A1) | ≤ 0,02 mm je 50 g | vernachlaessigbar |

**Zusage:** Das Nennmass 169 mm bleibt. Eine Aenderung um mehr als ±2 mm
wird vorher in dieser Datei angekuendigt. Ihr Grenzwert von ±5 mm wird
nicht erreicht.

**Empfehlung an die Messeinrichtung:** Den Fuss der Messstrecke auf
**168 mm Nennhoehe mit ±3 mm Stellweg** auslegen (Unterlegplatten oder
Stellschrauben). Das deckt die Einfederung, den Fall mit duennerer
Daempferwand und Tischunebenheiten ab. Das Ausrichten auf die Kupplung
(Versatz ≤ 0,5 mm, Bericht 16.6, F3) braucht ohnehin einen Stellweg.

---

## 2. A3: Flansch und Dichtstelle am Diffusoraustritt

**Bestaetigt, bleibt unveraendert:** `FLANGE_DIFFUSOR` = innen Ø150,0,
aussen Ø190, 8 x M3 auf Lochkreis 172, Dicke 6 mm. Dichtung nach
`params.SEAL` (Nut 5,5 x 1,5 mm fuer Band 5 x 3 mm, r 77,8-83,3 mm).

Was der Diffusorflansch dafuer erfuellen muss (aus den Ventilatorteilen,
`scripts/_kupplung.py`, Teile 14/16):

- **Die Nut liegt in der Aderkrone A (16), nicht im Diffusor.** Die
  Flanschflaeche des Diffusors ist **plan** und ohne Nut. Sie muss im
  Bereich r 77-84 mm glatt und eben sein, damit das Band dichtet.
- **8 Durchgangsbohrungen Ø3,4** auf Lochkreis 172, ohne Gewinde und ohne
  Einsaetze. Verschraubt wird mit **M3 x 14 von der Diffusorseite** durch
  Diffusorflansch (6 mm) und Kronenflansch (3 mm) in die Gewindeeinsaetze
  des Klemmrings A (14). Wird der Diffusorflansch dicker oder duenner,
  aendert sich die Schraubenlaenge um denselben Betrag; dafuer ist keine
  Aenderung am Ventilator noetig.
- Lochteilung: 8 Bohrungen gleichmaessig, wie `bolt_circle_positions(8, 172)`
  (erste Bohrung bei 0 Grad). Am besten die Parameter importieren statt
  sie abzuschreiben.
- **Kanalradius am Austritt 75,00 mm** (F4). Die Krone A hat innen
  r 75,2 mm, die Stufe zeigt also +0,2 mm nach aussen. Der Diffusor darf
  daher **nicht groesser als r 75,2** gedruckt werden, sonst entsteht
  eine Stufe nach innen. Bei FDM die Kanalbohrung wie bei allen
  Ventilatorteilen um `FDM_BORE_COMP` = +0,15 mm im Durchmesser
  vorhalten (Pruefring 10: gedruckt −0,17 mm).
- Die Zentrierung erfolgt ueber die Zentrierlehre 19 im Kanal Ø150 (F3).
  Sie braucht am Diffusor nur die Bohrung Ø150, keinen Bund.

Eine Aenderung an diesen Massen waere eine Ventilator-Revision mit
Ankuendigung in dieser Datei. Es ist keine geplant.

---

## 3. A1: Austrittsdiffusor hinter dem Schutzgitter 09

**Ergebnis: Freigabe mit den Auflagen in 3.8.** (Stand 9.12.: Teil der
Messeinrichtung. **Seit Rev. 7 ist der Austrittsdiffusor Ventilatorteil
34-39**, siehe Nachtrag oben.) Die Pruefung im Einzelnen:

### 3.1 Kennfeld und Fehlanstroemung

- Der Diffusor senkt den Anlagenwiderstand. Der Betriebspunkt wandert von
  φ = 0,945 auf **φ ≈ 1,00**, also genau auf den Auslegungspunkt. Das
  Kennfeld (Bericht 19, `web/assets/simulation.json`) ist von φ 0,82 bis
  1,36 gueltig. Beide Punkte liegen darin, ebenso der Betrieb ohne Kanal
  mit Diffusor (φ etwa 1,05-1,10).
- Die Zustroemung von Rotor und Leitrad ist bei φ = 1,00 die
  Auslegungszustroemung (Inzidenz etwa 0). Bei φ = 0,945 ohne Diffusor
  ist sie leicht positiv, also naeher am Abriss. Der Diffusor **vergroessert
  den Abstand zum Abriss**; das ist ein Vorteil.
- Bei einer quadratischen Anlagenkennlinie ist φ unabhaengig von der
  Drehzahl. Der Ventilator laeuft deshalb im ganzen Geschwindigkeitsbereich
  der Messstrecke (20-30 m/s) am Auslegungspunkt.

### 3.2 Motorleistung und Drehzahlgrenze

- P_DC sinkt von 160 auf etwa 150 W (Rechnung der Messeinrichtung). Das
  liegt plausibel bei unserer Wellenleistung von 115 W und η 0,65.
- **Die Drehzahlgrenze bleibt gueltig.** Die Gasgrenze (71,6 % fuer
  5500 1/min) ist aus KV 320 und 24 V **ohne Last** gerechnet. Mit weniger
  Last liegt die tatsaechliche Drehzahl bei gleichem Gas etwas naeher an
  diesem Leerlaufwert, aber nie darueber. Der Pruefmodus (6600 1/min) wird
  ohnehin nicht angeboten (B4).
- Lagerlast und Schub sinken (kleinere Druckerhoehung der Stufe).

### 3.3 Fingerschutz

- Der Fingerschutz bleibt das Schutzgitter 09: Schlitz 12 mm, Abstand zur
  Rotorhinterkante 237 mm ≥ 100 mm (ISO 13857 Tab. 4). Der Diffusor
  aendert daran nichts. Er ist **kein** Teil des Schutzes und darf nicht
  als Ersatz fuer das Gitter dienen.
- **Auflage:** Das Gitter bleibt mit seinen 6 Schrauben fest verschraubt
  (nur mit Werkzeug loesbar). Die Manschette sitzt **nicht unter den
  Gitterschrauben** und wird nicht an die Gitterlamellen geklebt oder
  geklemmt.
- Der Austritt Ø220 ist offen und liegt ueber 600 mm hinter dem Rotor.
  Das ist unkritisch.

### 3.4 Interner Kuehlstrom des Motors

Der Kuehlstrom (Bericht 8a, 2,57 l/s, 9,2 K) laeuft ganz **innerhalb der
Stufe**: Er wird hinter dem Leitrad durch die Hutzen entnommen und hinter
der Schaufelwurzel durch den Rotoradapter zurueckgegeben. Antrieb sind
der Druckanstieg im Leitrad (91 Pa), der Staudruck an der Hutze (77 Pa)
und die Fliehkraftpumpe (80 Pa). Alle drei haengen nur von den
Geschwindigkeiten in der Stufe und von der Drehzahl ab.

- Der Diffusor senkt den statischen Druck am Gitteraustritt auf etwa
  60 Pa unter Umgebung. Er senkt damit den Druck **im ganzen Kreis
  gleichmaessig**; Eintritt und Austritt des Kuehlstroms verschieben sich
  gleich. **Der Kuehlstrom aendert sich dadurch nicht.**
- Bei φ 1,00 statt 0,945 steigt C_a3 um etwa 6 %. Der Hutzenanteil steigt
  um etwa 12 %, der Kuehlstrom leicht. Gleichzeitig sinkt die
  Verlustleistung, weil P_DC sinkt. Die Erwaermung wird also eher
  **kleiner**.
- **Eine Stelle wird empfindlicher:** das Kabel-Langloch in der Strebe.
  Es verbindet die hohle Statornabe (Kuehlluftraum) mit der Umgebung.
  Bisher lag der Druck in der Nabe ueber dem Umgebungsdruck (eine Leckage
  ginge nach aussen); mit Diffusor liegt er etwa 60 Pa tiefer, also eher
  darunter. Ein undichtes Langloch saugt dann
  Umgebungsluft in die Nabe. Fuer die Kuehlung ist das unkritisch (kalte
  Luft), es stoert aber die Nabenstroemung. **Auflage:** Das Langloch muss
  wie in Montageanleitung Schritt 7 mit Dichtmasse verschlossen sein; vor
  dem Anbau des Diffusors pruefen. Dasselbe gilt fuer die Dichtbaender
  an den Modulflanschen: Sie dichten in beide Richtungen, eine
  Aenderung ist nicht noetig.
- Pruefung in Stufe 1 (ohne DS18B20): Nach 10 min Volllast mit und ohne
  Diffusor die Motorunterseite durch die Statornabe von hinten mit einem
  IR-Thermometer messen (Heckkegel ab). Die Werte duerfen mit Diffusor
  nicht hoeher sein.

### 3.5 Schwingung ueber die Manschette (wichtigster Punkt)

Der Ventilator ist auf < 30 Hz abgestimmt (Bericht 16.5). Die Daempfer
sind weich, die Kupplungshaut traegt einen grossen Teil der Steifigkeit
bei:

| | axial | quer / Schub |
|---|---|---|
| 4 Daempfer, nominal / obere Schaetzung | 13,6 / 32,4 N/mm | 3,4 / 8,0 N/mm |
| Kupplungshaut (1 mm Silikon, straff gespannt), nominal / obere Schaetzung | 38,1 / 49,5 N/mm | 4,9 / 6,3 N/mm |

Die axiale Eigenfrequenz liegt bei 21,3 Hz (obere Schaetzung 27,5 Hz),
Nicken bei 26,2 Hz (obere Schaetzung bereits 36,4 Hz).

**Eine zweite Manschette in derselben Bauart wie die Kupplungshaut
(straff, kurz) waere zu steif.** Die axiale Steifigkeit wuerde sich fast
verdoppeln. Die axiale Frequenz stiege in der oberen Schaetzung auf etwa
35 Hz, also ueber 30 Hz. Die Manschette sitzt ausserdem etwa 190 mm hinter
dem Schwerpunkt und hebt deshalb auch das Nicken an.

**Auflage, Steifigkeit der Manschette:**

- axial **≤ 10 N/mm** (ein Viertel der Kupplungshaut). Dann steigt die
  axiale Frequenz in der oberen Schaetzung um hoechstens 6 % (27,5 auf
  29,2 Hz) und bleibt < 30 Hz.
- quer und senkrecht **≤ 1 N/mm**. Bei 190 mm Hebel hebt das das Nicken um
  weniger als 4 %.
- **So erreichbar:** Die Manschette nicht straff spannen, sondern als
  **lose Schlaufe** mit mindestens 5 mm Ueberlaenge und mindestens 15 mm
  freier Laenge zwischen den Klemmstellen. Ein 1-mm-Silikonstreifen oder
  Moosgummi in dieser Form liegt weit unter beiden Werten.
- Die Schlaufe liegt **ausserhalb des Stroemungsquerschnitts**, also
  zwischen dem Aussenumfang am Ventilator und einem Kragen am
  Zwischenstueck, nicht im Kanal Ø150. Bei etwa 60 Pa Unterdruck wird
  sie nach innen gezogen und muss dann auf Kanten liegen, nicht im Strom.
- Masse, die die Manschette am Ventilator hinzufuegt (Spannband, Kragen):
  **≤ 50 g**. Das verschiebt den Schwerpunkt um etwa 4 mm nach hinten und
  die Lastverteilung der Daempfer von 49/51 auf etwa 46/54 %. Mehr Masse
  braucht einen neuen Nachweis (`scripts/schwingung.py`).
- **Pruefung:** Den Klopftest nach Bericht 16.8 (ADXL345, oder in Stufe 1
  ein Handy-Beschleunigungssensor auf dem Stator-Heckmodul) **mit
  montierter Manschette wiederholen**. Alle Spitzen muessen unter 30 Hz
  liegen. Liegt eine darueber, die Schlaufe verlaengern.

Die Aussage in A1 "kein neuer Eigenfrequenznachweis" gilt also nur mit
dieser Auflage. Kippen und Rutschen bleiben gueltig: Der Unterdruck an
der Manschette zieht mit weniger als 1 N.

### 3.6 Geometrie am Uebergang

- Eintritt des Zwischenstuecks **Ø ≥ 151 mm** (Gitteraustritt Ø150). Ein
  Versatz von 0,5 mm ergibt dann nur eine Stufe nach aussen (wie F4) und
  nie eine Kante gegen den Strom.
- Axialer Abstand Gitter-Rueckseite zum Zwischenstueck **3-5 mm**, nie
  Beruehrung. Der Ventilator bewegt sich unter Schub und Anlaufmoment um
  0,2-0,7 mm.
- Radialer Versatz Ventilator gegen Diffusor ≤ 1 mm. Die weiche
  Manschette verlangt keine genauere Ausrichtung.
- Das Gitter 09 endet in der Baugruppe bei **z = 344 mm** (Baugruppen-
  koordinaten: z = 0 Diffusorflansch-Vorderseite, Stroemung in +z). Die
  Gitterflansch-Aussenkante liegt auf Ø180. Die Manschette greift auf
  den Aussenumfang des Gitterflanschs bzw. des Stator-Heckmoduls, mit
  einem Spannband, ohne Kleber am Ventilator.
- **Wartung:** Zum Abnehmen von Heckkegel und Gitter (Zugang zu den
  Motorschrauben, Montageanleitung 9) muss die Manschette werkzeuglos
  abnehmbar sein.

### 3.7 Freiraum hinter dem Steuerkasten (Rev. 6)

Der Diffusorkoerper selbst kollidiert nicht: Er beginnt hinter z = 344,
der Steuerkasten endet bei z = 290 und die Not-Aus-Platte (Rev. 6) bei
z = 300. In der Rueckwand des Kastens sitzen aber C14 (x 217-267), XT60
und GX12. Dazu kommen die Leitungen zum Ventilator und das
Kaltgeraetekabel vom Not-Aus um die hintere Kastenecke.

**Auflage:** Fuesse und Gestell des Austrittsdiffusors bleiben ausserhalb
von **x 84-404 mm, z 290-400 mm** (Bedienseite +x, Baugruppenkoordinaten),
damit Stecker, Biegeradien und die Not-Aus-Leitungen frei bleiben.

### 3.8 Auflagen in Kurzform

1. Schutzgitter 09 bleibt verschraubt; die Manschette sitzt nicht unter
   den Gitterschrauben und nicht an den Lamellen.
2. Manschette als lose Schlaufe: axial ≤ 10 N/mm, quer ≤ 1 N/mm,
   ausserhalb des Kanalquerschnitts, Masse am Ventilator ≤ 50 g,
   werkzeuglos abnehmbar.
3. Klopftest mit Manschette wiederholen: alle Spitzen < 30 Hz.
4. Eintritt Ø ≥ 151, Abstand 3-5 mm, Versatz ≤ 1 mm.
5. Kabel-Langloch der Strebe dicht (Montageanleitung 7) vor dem Anbau
   pruefen.
6. Freiraum x 84-404, z 290-400 fuer Stecker und Leitungen.
7. Motortemperatur einmal mit und ohne Diffusor vergleichen.

---

## 4. H5: Nabenkegel

**Der Heckkegel 08 erfuellt den Vorschlag zum Teil.**

| | Vorschlag Messeinrichtung | Heckkegel 08 (Rev. 2-6) |
|---|---|---|
| Laenge | etwa 1,5 x D_Nabe = 90 mm | **70 mm = 1,17 x D_Nabe** |
| Form | nicht angegeben | Parabel r = R(1 − (z/L)²), tangential an die Statornabe |
| Ausfuehrung | gedruckt, hohl | PETG, Wand 1,6 mm, hohl, 22,9 g |
| Lage | Statorheck | z = 260-330 mm, Spitze 4 mm vor dem Gitter 09 |

**Warum nur 70 mm:** Der Kegel fuellt die Schale hinter der Statornabe
(`STATOR_HECK["tail_zone"]` = 74 mm) ganz aus. Ein Kegel mit 90 mm wuerde
16 mm durch das Gitter hindurchragen. Das geht nur, wenn das
Stator-Heckmodul 06 um 20 mm laenger wird.

**Wie gut ist der jetzige Kegel?** Die Parabel beginnt tangential und
wird zur Spitze steil (Steigung an der Spitze 2R/L = 0,86, also 41°). Ab
etwa z = 30 mm (r ≈ 25 mm) ist die Wand steiler als 20°. Dort ist mit
Abloesung zu rechnen; der Nachlauf entspricht dann eher einem Stumpf von
etwa Ø45-50 mm als einer Spitze. Ein 90-mm-Kegel derselben Form wuerde
erst bei r ≈ 21 mm steiler als 20° (Nachlauf etwa Ø42). Der Gewinn ist
also kleiner, als das Verhaeltnis 1,5 zu 1,17 vermuten laesst.

Im Ventilatormodell (Bericht 8.2) kostet der Uebergang Ringraum zu vollem
Querschnitt am Kegel **4,2 Pa** (0,5 x Borda-Carnot, ANNAHME). Fuer den
Ventilator allein spart auch ein idealer Kegel hoechstens diese 4 Pa. Wie
stark der kleinere Nachlauf den Rueckgewinnungsgrad des Austrittsdiffusors
hebt, laesst sich ohne CFD nicht sagen; da stimme ich der
Messeinrichtung zu.

**Moegliche Aenderung (nur beschrieben, nicht freigegeben):**

- `HECKKEGEL["laenge"]` 70 → 90 mm, `STATOR_HECK["tail_zone"]` 74 → 94 mm.
  Das Stator-Heckmodul 06 wird 186 → 206 mm lang (P2S ≤ 240, druckbar),
  das Gitter 09 sitzt 20 mm weiter hinten.
- Folgen:
  - Die Masse waechst um etwa 40 g. Der Schwerpunkt verschiebt sich nach
    hinten, Lage und Lastteilung der Daempfer (`STAND["damper_z_center"]`)
    muessen neu gerechnet werden, und Fussplatte und Traeger koennen sich
    aendern.
  - Pruefskript, Explosion und Viewer muessen nachgezogen werden.
  - Die Achshoehe aendert sich nicht.
- Alternativ ohne Verlaengerung: eine voellere Form bei gleicher Laenge
  (z. B. Ogive mit kleinerer Endsteigung und stumpfem Ende). Der Gewinn
  ist noch unsicherer.

**Empfehlung:** Jetzt nichts aendern. Die Messeinrichtung misst den
Rueckgewinnungsgrad mit und ohne Diffusor (ANNAHME 30). Liegt er deutlich
unter 0,7 (etwa < 0,6), schlage ich die Verlaengerung als eigene
Ventilator-Revision vor. Die Kanalwand bleibt dabei unveraendert, und
Flansch und Achshoehe (A2, A3) sind nicht betroffen.

---

## 5. H4: Auslassgitter auf Ø220

Zur Kenntnis genommen, nicht beantragt, keine Aenderung.

Anmerkung: Mit einem verlegten Gitter wuerde der Austrittsdiffusor zum Teil
des Fingerschutzes. Er muesste dann mit Werkzeug fest am Ventilator
sitzen, und das widerspricht der weichen Entkopplung aus 3.5. Das Gitter
09 ist ausserdem der Fang fuer Bruchstuecke direkt hinter dem
Containment. Ich wuerde das Gitter deshalb am Ventilator lassen.

---

## 6. Hinweise zu Abschnitt 1 der Schnittstellen

- **F7 Not-Aus:** Seit Rev. 6 sitzt der Not-Aus-Zwischenstecker fest am
  Geraet auf der Not-Aus-Platte 33 an der Bedienseite, neben dem
  Steuerkasten. Elektrisch ist er unveraendert: ein Zwischenstecker in
  der Netzzuleitung, der das ganze Geraet trennt. Die Zuleitung lautet
  jetzt Steckdose → Verlaengerung → Not-Aus → Kaltgeraetekabel → C14
  (`docs/Elektroschema.md`).
- **F5:** siehe A2.
- **F1-F4:** siehe A3; unveraendert.

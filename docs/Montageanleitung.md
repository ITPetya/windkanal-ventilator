# Montageanleitung (Rev. 4 mit Nachtrag Elektroniksockel)

Sicherheitshinweis vorab: Sicherheit hat in diesem Projekt Vorrang vor
Wirkungsgrad. Den Probelauf (Schritt 35) nicht ohne Abdeckung und
Sicherheitsabstand durchfuehren - siehe Bericht Abschnitt 9 (Containment
ist eine Abschaetzung, kein normativer Nachweis).

**Drehrichtung:** Der Rotor dreht - von der Einlaufseite (Diffusor) in
Stroemungsrichtung gesehen - **im Uhrzeigersinn**. Rotor- und
Statorschaufeln sind fuer diese Richtung ausgelegt; in Gegenrichtung
foerdert der Ventilator praktisch nichts. Die Richtung wird mit dem
Reverse-Schalter am Motor eingestellt - **vor dem Einbau** (Schritt 5).

Die Teilenummern beziehen sich auf die Stueckliste (30 Teilnummern). Rev. 4
brachte die neue Kupplung (Klemmringe 14/15, Aderkronen 16/17 aus TPU for
AMS 68D), die Daempferelemente 18 und den Ventilatortraeger 20. Der
Nachtrag zu Rev. 4 ersetzt das Alu-Grundgestell durch den gedruckten
**Elektroniksockel** (21-30) mit Netzteil LRS-350-24 und die Gummihaut
durch eine **Silikonhaut 1 mm**.

> **230-V-Verdrahtung nur durch oder unter Abnahme einer
> Elektrofachkraft.** Vor dem ersten Einschalten den 115/230-V-Schalter
> des Netzteils auf **230 V** stellen.
Im 3D-Viewer faehrt die Explosionsansicht die Teile in umgekehrter
Reihenfolge nacheinander heraus (Stufenname unter dem Regler).

## 1. Pruefkoerper vor dem Hauptdruck

1. FDM-Pruefring (10) und Pruefstueck Flansch (11) drucken, Bohrungs-
   durchmesser 150,0 mm messen, Gewindeeinsaetze probeweise einschmelzen.
2. SLS-Schaufelwurzel (12) und Nabensegment (13) mitbestellen. Die
   Wurzel (Plattform + Schwalbenschwanz) von hinten in die Nut schieben:
   sie muss sich mit leichtem Widerstand von Hand schieben lassen, ohne
   zu klemmen oder zu klappern (0,10-0,15 mm/Seite), und die Plattform
   muss buendig mit dem Nabenzylinder abschliessen. Bei Klemmen
   `BLADE_ROOT.clearance_per_side` in `params/parameters.py` um 0,05 mm
   erhoehen und neu erzeugen.
3. **C14-Pruefteil (30)** zuerst drucken: den Einbaustecker in die drei
   Felder (1,5 / 2,0 / 2,5 mm, 1/2/3 Punkte) einrasten. Die Dicke, in der
   er fest sitzt, ohne zu klemmen, und deren Sicherungslade sich noch
   ziehen laesst, in `INLET["panel_t"]` eintragen (Standard 2,0 mm) und
   Sockel rechts (22) neu erzeugen.

## 2. Stator-Heckmodul vorbereiten (06)

3. Gewindeeinsaetze M3 einschmelzen: 4x axial in den Boden der
   Motoradapter-Tasche (Statornaben-Stirn), 3x radial in den Bund am
   Ende der Statornabe (Heckkegel), 6x in den Gitterflansch, 4x von
   unten in die Anschraubaugen fuer den Staender.
4. Hall-Sensor (optional) in die Tasche Ø3,4 in der Statornaben-Stirn
   einkleben, Leitung durch die Ø1,6-Bohrung (erst axial, dann radial
   unter dem Taschenboden) in die Nabenbohrung fuehren.
4a. **ADXL345-Modul** auf den Sockel aussen ueber dem Leitrad schrauben
   (2x Blechschraube 2,5 x 8 in die Kernloecher Ø2,1, Loecher stromauf,
   Stiftleiste zur Kabelrinne). Lochbild vorher an der Platine pruefen
   (ANNAHME 15 mm). Steif befestigen: Platine plan aufliegend, zusaetzlich
   mit einem Tropfen Sekundenkleber - **kein** Schaumklebeband, sonst misst
   der Sensor die Eigenschwingung der Befestigung. Leitung (SPI, 7 Adern
   0,14 mm²: 3,3 V, GND, CS, SDO, SDI, SCL, INT1 - Belegung
   `docs/Steuerung-Hardware.md`) in der Rinne zum Kabel-Langloch und
   dort aussen mit den Motorleitungen zum ESP32.

## 3. Motor einbauen (07 + Motor D-Power BULLET 4108-320)

5. **Motor auf dem Tisch vorbereiten** (vor dem Einbau, solange alles
   zugaenglich ist): Motor mit Kabelbinder auf einer Unterlage sichern, ohne
   Laufrad an Netzteil (ueber INA226) und ESP32 anschliessen, bei
   niedrigem Gas (ca. 1150 µs) die Drehrichtung kontrollieren:
   **im Uhrzeigersinn, von vorn (Glockenseite) gesehen**. Falls falsch:
   Reverse-Schalter umschalten. Ein Firmware-Update/Einstellen ueber den
   Flash-Anschluss ebenfalls jetzt durchfuehren. Masse nach `README.md`
   ("Motor vermessen") nehmen, falls noch nicht geschehen.
6. Motoradapter (07) mit der Scheibe in die Tasche der Statornabe, die
   vier Augen nach vorn; 4x M3 x 8 von vorn (Kopfsenkungen) in die
   Einsaetze.
7. Versorgungs- und Signalleitungen des Motors durch das Mittelfenster
   des Motoradapters in die hohle Statornabe und weiter durch das
   Langloch in der Kabelstrebe nach aussen ziehen (das Hall-Sensor-Kabel
   ebenso). Das Langloch aussen nach dem Einziehen mit etwas Dichtmasse
   verschliessen, damit dort keine Nebenluft in die Nabe gelangt.
8. Motor auf die vier Augen setzen; 4x M3 x 12 (ISO 4762) von hinten durch
   die hohle Statornabe (Innensechskant mit langem Schaft ≥ 120 mm oder
   Kugelkopf) in die Motorunterseite. Einschraubtiefe ca. 3 mm - nicht
   laenger, sonst kann der Regler im Gehaeuse beschaedigt werden.
8a. **DS18B20** (wasserdichter Fuehler Ø6 oder TO-92 mit duennen Litzen)
   mit etwas Waermeleitpaste an der Spitze von hinten durch die hohle
   Statornabe in die Bohrung Ø6,2 des Motoradapters schieben, bis die
   Spitze an der Motorunterseite anliegt; hinten mit einem Tropfen Silikon
   sichern. Leitung zusammen mit dem Hall-Sensor in **einem** 4-adrigen
   Kabel (3,3 V und GND gemeinsam) durch das Kabel-Langloch - sonst wird
   der Kanal zu voll.
9. Heckkegel (08) ueber den Bund am Nabenende schieben, 3x M3-Senk-
   schrauben radial.

**Spaeterer Zugang zu Reverse-Schalter/Flash-Anschluss:** Schutzgitter
(6 Schrauben) und Heckkegel (3 Schrauben) abnehmen. Die Motorunterseite
ist dann durch die hohle Statornabe Ø32 und das Mittelfenster Ø16 des
Motoradapters erreichbar (Pinzette/abgewinkelter Stecker). Laufrad und
Einlaufmodul bleiben montiert. Liegen Schalter oder Anschluss nach dem
Vermessen ausserhalb des Fensters, meldet das Pruefskript das; dann
gilt nur der Weg ueber Schritt 5.

## 4. Laufrad (03 Nabe, 04 Schaufeln, 05 Rotoradapter)

10. Nabe und Rotoradapter vollstaendig entpulvern - die Erleichterungs-
    taschen sind zur Rueckseite offen (Druckluft hineinblasen).
    Zentrierbohrung Ø4,05 im Rotoradapter mit einer 4-mm-Reibahle
    aufreiben, bis die Motorwelle saugend hineingeht. Die 9 Kuehlluft-
    Austritte am Rand, die 6 Schlitze im Bypassring und die Ringnut
    muessen frei sein (Rev. 5, gegen das Licht pruefen). Am Stator-
    Heckmodul die 6 Hutzen hinter dem Leitrad durchblasen, am
    Motoradapter die 3 Nieren entgraten.
11. Gewindeeinsaetze in die Nabe: 3x radial in den Spinnerbund vorn,
    3x axial in die Augen auf der Rueckseite.
12. Die 9 Rotorschaufeln von der Nabenrueckseite aus axial in die Nuten
    schieben, bis die Plattform vorn an der Nutstirn anliegt.
13. Drehzahlmagnet (Ø2 x 2) in eine der beiden Taschen am Ring des
    Rotoradapters kleben, in die gegenueberliegende Tasche ein gleich
    schweres Gegenstueck.
14. Rotoradapter mit dem Zapfen in die Nabenbohrung stecken, 3x M3 x 12
    Senkschrauben (ISO 10642) von hinten in die Nabe - die Koepfe
    muessen buendig oder leicht versenkt sein, weil dort spaeter die
    Glockenstirn anliegt.

## 5. Statisches Auswuchten (vor jedem Erstlauf)

15. Laufrad auf einen Dorn Ø4 durch die Wellenbohrung legen
    ("Knife-Edge"-Methode, zwei parallele Schienen) und auspendeln lassen.
16. Die jeweils unten verbleibende (schwere) Seite markieren, an der
    leichten Seite kleine Ausgleichsmassen anbringen (Klebeband/Harz am
    Mantelinneren), wiederholen, bis das Laufrad in jeder Stellung
    stehen bleibt.

## 6. Laufrad auf den Motor

17. Ggf. Spannzange/Propelleradapter des Motors abnehmen. Laufrad mit der
    Zentrierbohrung auf die Motorwelle schieben, bis die Deckplatte an der
    Glockenstirn anliegt; 4x M3 x 14 von vorn durch die Nabenbohrung
    (Koepfe in den Senkungen des Zapfens) in die Glockenstirn
    (Einschraubtiefe ca. 3 mm, Lochbild nach Messung).
18. Von Hand drehen: der Nabenmantel laeuft mit 1,5 mm axialem Abstand vor
    der Statornabe, nichts darf schleifen.
19. Spinner (02) auf den Bund vorn an der Nabe schieben, 3x M3-Senk-
    schrauben radial.

## 7. Gehaeuse schliessen

20. Containment-Blech (Rev. 5: 1,0 mm, bestellt 530 x 110 mm) um das
    Einlaufmodul (01) rollen, anzeichnen und auf 519,5 mm Laenge
    (20 mm Ueberlappung) kuerzen, Kanten entgraten - zwischen der unteren Schulter und
    dem Stuetzkegel unter dem Rueckflansch -, 20 mm Ueberlappung
    verschrauben oder vernieten. Gewindeeinsaetze einschmelzen: 6x
    Rueckflansch (der Vorderflansch hat seit dem Nachtrag zu Rev. 3
    Durchgangsbohrungen fuer Kupplungsring B und 2 Stiftbohrungen Ø3 -
    diese mit einem 3-mm-Bohrer nachbohren).
    Schaumstoffband 5 x 3 mm in die Dichtnut am Rueckflansch kleben
    (neben dem Zentrierbund, Stoss stumpf, nicht ueberlappen).
21. Einlaufmodul vorsichtig ueber Spinner und Laufrad schieben, bis der
    Zentrierbund in der Tasche des Stator-Heckmoduls sitzt und die
    Flansche satt aufeinander liegen. 6x M3 x 12 von hinten durch den
    Stator-Vorderflansch (Kopfsenkungen im Stuetzkegel) in die Einsaetze.
    Laufrad von Hand drehen: kein Schleifen an der Blattspitze (Spalt
    0,75 mm).
22. Schutzgitter (09) auf den Gitterflansch, 6x M3 x 8.

## 8. Elektroniksockel, Kupplung, Inbetriebnahme

Ventilator und Kanal haben **getrennte** Unterbauten. Der Ventilator
steht auf vier Daempferelementen auf dem Sockeldeckel; die einzige
Verbindung zum Kanal ist die Kupplung (Aderkronen 16/17, Silikonhaut).
Nichts darf Ventilator oder Sockel mit dem Kanal verbinden, und auch die
Ventilatorleitungen haengen zwischen Kabelkanal und Traeger in einer
losen Schlaufe, damit sie die Daempfer nicht ueberbruecken.

Ins Geraet geht nur ein Kaltgeraetekabel. Der Not-Aus ist ein fertiger
**Not-Aus-Zwischenstecker** (mit Wiederanlaufschutz) zwischen Steckdose
und Kaltgeraetekabel.

### 8.1 Elektroniksockel

23. **Einsaetze:** M3-Einsaetze in die Bloecke der Wannen (21: 7 fuer
    den Deckel; 22: 2 fuer den Deckel, 2 fuer die Anschlussplatte), 2 in
    die Leiste der Anschlussplatte (24), 4 **M5**-Einsaetze in den
    Sockeldeckel (23, Daempfer). Die zwei M4-Einsaetze fuer den Shunt
    erst in Stufe 2.
    **Fuesse:** die vier Sockelfuesse (29, TPU 68D) mit dem Zapfen in
    die Bohrungen unter den Wannen druecken, bis der Widerhaken einrastet.
24. **Wannen verbinden:** Sockel links (21) und rechts (22) an den
    Teilungsflanschen zusammenstecken, 5x M3 x 10 mit Mutter (vorn 2,
    hinten 2, Trennwand 1). Sockel auf eine ebene Platte stellen: alle
    vier Fuesse muessen tragen (sonst Unterlegplatte unter den Fuss).
25. **Netzteil (G1) einsetzen** - Verdrahtung 230 V nur durch oder unter
    Abnahme einer Elektrofachkraft (`docs/Elektroschema.md`):
    a) **Wahlschalter 115/230 V auf 230 V** stellen und den Aufkleber
       "Netzteil auf 230 V gestellt" neben den Einbaustecker kleben.
    b) LRS-350-24 mit den Klemmen nach hinten (zum Einbaustecker), das
       Luftergitter oben, auf den Boden legen; 4x M4 x 6 mit Scheibe
       0,8 mm von unten durch den Boden (Einschraubtiefe max. 3 mm laut
       Datenblatt - laengere Schrauben beschaedigen die Platine).
    c) C14-Einbaustecker hochkant von aussen in den Ausschnitt der
       Rueckwand von 22 druecken, bis er einrastet. Die Sicherungslade
       (T 5 A H) muss sich von aussen ziehen lassen.
    d) L (braun), N (blau), PE (gruen-gelb) 1,0 mm2: am Einbaustecker
       vollisolierte Flachsteckhuelsen 4,8, am Netzteil isolierte
       Gabelkabelschuhe M3,5 auf Klemme 1 (L), 2 (N), 3 (FG). Leitungen
       im Bogen ohne Knick fuehren, mit Kabelbinder an der Bruecke hinter
       dem Einbaustecker sichern. Klemmen 0,8-1,0 N·m.
    e) **Beruehrungsschutz (28)** ueber Einbaustecker und Klemmen 1-3
       setzen, 2x M3 x 8 mit Mutter unter dem Boden. Danach ist kein
       230-V-Teil mehr beruehrbar (Schlitze 3 mm).
26. **Niederspannung:**
    a) AWG 12 rot/schwarz mit Gabelkabelschuh M3,5 (4-6 mm2) an Klemme 9
       (+V) und 4 (-V), in der Leistungskammer des Kabelkanals im Gang zur
       Anschlussplatte, am Kanalende mit Kabelbinder sichern; an die
       XT60-Einbaubuchse loeten (Schrumpf-
       schlauch).
    b) 0,5 mm2 von Klemme 8 (+V) ueber die 2-A-Sicherung und von Klemme 5
       (-V) zum DC/DC-Wandler in der Mulde (Kabelbinder). Ausgang auf
       5,0 V einstellen, **bevor** der ESP32 aufgesteckt wird.
    c) Lochraster (ESP32-DevKit in Buchsenleisten, 330 Ohm, Schraub-
       klemmen) mit 4 Blechschrauben 2,5 x 6 auf die Stuetzen; die
       USB-Buchse liegt hinter dem Fenster in der Vorderwand, die Antenne
       ragt zur Seitenwand, weg vom Netzteil.
    d) Signal (2 x 0,25 mm2, verdrillt) vom Lochraster durch die
       Trennwand zur GX12-Buchse.
    e) **Kabelkanaele (25)** auf den Sockelboden (Gang und Steuerraum),
       je 2x M3 x 8 mit Mutter; Leitungen einlegen, Deckel (26)
       aufclipsen. Keine Leitung haengt lose.
27. **Anschlussplatte (24):** XT60 (2 Blechschrauben 2,2 x 6,5) und GX12
    einbauen, Platte auf die rechte Wanne legen, 2x M3 x 10 in die Bloecke an der Seitenwand.
    Kabelkanal 25 auf der Platte (zum Ventilator), 2x M3 x 8.
28. **Pruefung vor dem Deckel** nach `docs/Elektroschema.md` Abschnitt 6
    (Elektrofachkraft: Schutzleiter, Isolation, Ableitstrom; 24 V an der
    XT60, 5 V am ESP32). Dann **Sockeldeckel (23)** auflegen, 11x M3 x 10
    (9 in die Wannen, 2 in die Leiste der Anschlussplatte).

### 8.2 Ventilator auf den Sockel

29. **Traeger und Daempfer:** 4 Einsaetze von unten in den Traeger (20),
    4 von oben (Zugentlastungen). Die vier Daempferelemente (18) **mit
    den Ringen quer zur Ventilatorachse** (Ringachse = Ventilatorachse)
    oben je mit 1x M3 x 8 an den Traeger schrauben (Schraube von innen
    durch die offenen Ringe). Ventilator auf den Traeger setzen, 4x
    M3 x 10 von unten in die Anschraubaugen des Stator-Heckmoduls.
    Ventilator samt Traeger auf den Sockel stellen: die Daempfer unten je
    mit 1x M5 x 12 in die M5-Einsaetze des Deckels.
    **Ventilatorleitungen:** Motorleitung (XT60) und Signalleitung (GX12)
    je mit einer Zugentlastung (27) am Traeger sichern, dann in einer
    **losen Schlaufe** (ca. 80 mm Durchhang) vom Ende des Kabelkanals auf
    der Anschlussplatte zu den Buchsen. Zum Abnehmen des Ventilators nur
    diese beiden Stecker ziehen.

### 8.3 Kupplung (Aderkronen + Silikonhaut)

30. **Kupplung vormontieren (am Tisch):**
    a) Je 8 Einsaetze in die Klemmringe 14 und 15, in Ring 15 zusaetzlich
       2 Zylinderstifte Ø3 x 12 einpressen. Schaumstoffband 5 x 3 mm in die
       Dichtnuten von Krone A (16) und am Einlauf-Vorderflansch kleben.
    b) Klemmring 14 von der Aderseite ueber Bund und Adern auf den
       Flansch von Krone 16 schieben, Ring 15 ebenso auf Krone 17 (die
       Stifte durch die Stiftbohrungen der Krone).
    c) **Haut zuschneiden:** Silikonplatte 1,0 mm, 40 Shore A, Streifen
       **38,2 x 467 mm**: Laenge 462 mm = mittlerer Hautumfang 476,3 mm
       x 0,97 (3 % Umfangsvordehnung) plus 5 mm Schaeftung; Breite = 2 x
       6 mm Sitz + 28 mm / 1,07 (7 % axiale Vordehnung der freien Laenge).
       Quer zwei Linien 6 mm von den Laengskanten anzeichnen (Sitzende).
       Beide Enden auf 5 mm Laenge **schaeften** (keilfoermig auf 0
       auslaufend, Cutter mit Lineal), Klebeflaechen mit Primer fuer
       Silikon (z. B. Loctite SF 770) vorbehandeln, mit Sekundenkleber
       (Loctite 406) zum Ring fuegen. Die Naht ist dann nicht dicker als
       die Haut: Stufe innen ≤ 0,3 mm.
    d) Sitz von Krone 17 und Haut am Rand (6 mm) mit Primer vorbehandeln,
       Sekundenkleber duenn in den Sitz, Haut von innen einlegen, bis die
       Linie an der Sitzkante liegt. **Die Haut wird nicht auf die Adern
       geklebt** - die Adern sind nur Schutz (Bericht 16.1).
    e) Krone 16 ebenso vorbereiten und von der anderen Seite aufschieben,
       dabei die Adern **auf Luecke** zwischen die Adern von 17 drehen
       (sie greifen ineinander, ohne sich zu beruehren). Haut auf die
       zweite Linie ziehen (7 % axiale Vordehnung), Abstand der
       Bundenden **28 mm** (Messschieber). Haut innen faltenfrei, an den
       Bundenden buendig (Stufe ≤ 0,3 mm, mit Fuehlerlehre pruefen).
31. **Krone A an den Diffusor:** Zentrierlehre (19) durch Krone B und die
    Haut in Krone A schieben, bis ihr duenner Teil im Diffusoraustritt
    sitzt. 8x M3 von der Diffusorseite durch Diffusorflansch und Kronen-
    flansch in die Einsaetze von Klemmring 14 (Laenge = Diffusor-
    flanschdicke + 8 mm, bei 6 mm Flansch M3 x 14), ueber Kreuz
    anziehen, Lehre zurueck herausziehen.
32. **Ventilator an Krone B:** Den Sockel so vor den Kanal stellen,
    dass die Stifte von Ring 15 ohne Anheben in die Stiftbohrungen des
    Einlaufmoduls gleiten (Achse 238 mm ueber dem Tisch; Hoehe mit
    Unterlegplatten unter den Sockelfuessen). 8x M3 x 14 von hinten durch den Einlauf-Vorderflansch und
    den Flansch von Krone 17 in Ring 15. Kontrolle: die Haut ist innen
    glatt, die Adern beruehren sich nirgends, der Ventilator laesst sich
    mit dem Finger leicht seitlich bewegen und federt zurueck.
    **Ausrichttoleranz (Rev. 5):** radialer Versatz Diffusor/Ventilator
    hoechstens **0,5 mm**, Abstand der Bundenden 28 ± 1 mm. Pruefen:
    eine **Fuehlerlehre 0,3 mm** geht zwischen jeder Ader und der Haut
    durch (Soll-Luft 0,8 mm); oben und unten mit einem Lineal ueber beide
    Flanschkanten kein sichtbarer Versatz. Sonst Unterlegplatten unter
    den Fuessen anpassen.
    **Nach einer Woche Betrieb erneut pruefen** (Daempfer und Haut setzen
    sich): Fuehlerlehre 0,3 mm an allen Adern, Lineal, Bundabstand.

### 8.3a Betrieb ohne Kanal: Einlaufschutz (Rev. 5)

Ohne angeschlossenen Kanal darf der Ventilator **nur mit Einlaufschutz**
laufen. Er ersetzt die Kupplung am Einlauf-Vorderflansch:

- 6 Einsaetze in die Stirn der Einlaufduese (31), 8 Einsaetze in den
  Flansch. Einlaufgitter (32) mit 6x M3 x 12 auf die Stirn.
- Duese mit den 2 Stiften in die Stiftbohrungen des Einlaufmoduls,
  8x M3 x 12 von hinten durch den Einlauf-Vorderflansch in die Duese.
  Das Dichtband am Einlaufflansch bleibt drin.
- Schlitz 8 mm, Abstand zur Spinnerspitze 38 mm (ISO 13857: >= 20 mm).
  Verlust Gitter + Duese ca. 12 Pa (scharfkantiger Eintritt ohne Duese
  ca. 84 Pa).
- Zum Anschluss an den Kanal: Duese abschrauben, Kupplung montieren
  (Schritt 32).

### 8.4 Pruefung und Inbetriebnahme

33. **Elektrik pruefen** nach `docs/Elektroschema.md` Abschnitt 6
    (Netzteil auf 230 V, Not-Aus-Zwischenstecker trennt, nach dem
    Wiedereinschalten bleibt der Motor gesperrt). Stufe 1: nur das
    ESC-Signal am GX12; Sensoren (Stufe 2) ueber GX16. Bei niedriger Drehzahl
    kontrollieren, dass die Luft zum Gitter hin austritt.
    Drehzahlregler nach Bericht Abschnitt 13 einstellen.
34. **Klopftest (ohne Motorlauf):** ADXL345 (Stufe 2; in Stufe 1 ein Handy mit Beschleunigungs-App auf dem Stator-Heckmodul) auslesen,
    gegen das Stator-Heckmodul klopfen (quer, senkrecht, axial) und das
    Spektrum ansehen. Die Starrkoerper-Eigenfrequenzen des Ventilators auf
    den Daempfern muessen unter 30 Hz liegen (Bericht Abschnitt 16).
    Liegen sie hoeher, ist das 68D-Material steifer als angenommen:
    Daempfer mit duennerer Wand (`params.DAMPER["t"]`) nachdrucken.
35. **Temperatur messen:** DS18B20 im Motoradapter (Schritt 8a; in Stufe 1 Kontaktthermometer am Motoradapter, Netzteilgehaeuse und an der Luft beim ESP32). Erster
    Dauerlauf 10 min bei 5500 1/min, alle 10 s ablesen; **bei mehr als
    60 °C am Motoradapter abschalten** (der Regler sitzt im
    eingeschlossenen Nabenraum, s. Bericht Abschnitt 8).
    **Probelauf bei 1,2-facher Nenndrehzahl (6600 1/min) ausschliesslich
    hinter einer zusaetzlichen, provisorischen Schutzabdeckung und mit
    Sicherheitsabstand.** Niemand haelt sich waehrend des Laufs axial vor
    oder hinter der Oeffnung auf.
    Waehrend des Hochlaufs die Schwingbeschleunigung (ADXL345) ueber der
    Drehzahl aufzeichnen; ein Maximum beim Durchfahren einer Eigenfrequenz
    darf es nur unterhalb von ca. 1800 1/min (30 Hz) geben.
36. Erst nach erfolgreichem, vibrationsarmem Probelauf fuer den
    Schulbetrieb freigeben; Kennlinienmessung nach Bericht Abschnitt 13.

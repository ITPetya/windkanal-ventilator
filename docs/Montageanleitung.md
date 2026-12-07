# Montageanleitung (Rev. 4)

Sicherheitshinweis vorab: Sicherheit hat in diesem Projekt Vorrang vor
Wirkungsgrad. Den Probelauf (Schritt 35) nicht ohne Abdeckung und
Sicherheitsabstand durchfuehren - siehe Bericht Abschnitt 9 (Containment
ist eine Abschaetzung, kein normativer Nachweis).

**Drehrichtung:** Der Rotor dreht - von der Einlaufseite (Diffusor) in
Stroemungsrichtung gesehen - **im Uhrzeigersinn**. Rotor- und
Statorschaufeln sind fuer diese Richtung ausgelegt; in Gegenrichtung
foerdert der Ventilator praktisch nichts. Die Richtung wird mit dem
Reverse-Schalter am Motor eingestellt - **vor dem Einbau** (Schritt 5).

Die Teilenummern beziehen sich auf die Stueckliste (27 Teilnummern). Rev. 4
brachte die neue Kupplung (Klemmringe 14/15, Aderkronen 16/17 aus TPU for
AMS 68D, Gummihaut), die Daempferelemente 18, den Ventilatortraeger 20
und das Grundgestell mit Elektronik (21-27).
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
    aufreiben, bis die Motorwelle saugend hineingeht. Die 8 Bohrungen Ø4
    im Nabenmantel (Kuehlluft-Austritt) muessen frei sein.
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

20. Containment-Blech (Zuschnitt aus der Stueckliste, 0,75 mm verzinkt)
    um das Einlaufmodul (01) rollen - zwischen der unteren Schulter und
    dem Stuetzkegel unter dem Rueckflansch -, 20 mm Ueberlappung
    verschrauben oder vernieten. Gewindeeinsaetze einschmelzen: 6x
    Rueckflansch (der Vorderflansch hat seit dem Nachtrag zu Rev. 3
    Durchgangsbohrungen fuer Kupplungsring B und 2 Stiftbohrungen Ø3 -
    diese mit einem 3-mm-Bohrer nachbohren).
21. Einlaufmodul vorsichtig ueber Spinner und Laufrad schieben, bis der
    Zentrierbund in der Tasche des Stator-Heckmoduls sitzt und die
    Flansche satt aufeinander liegen. 6x M3 x 12 von hinten durch den
    Stator-Vorderflansch (Kopfsenkungen im Stuetzkegel) in die Einsaetze.
    Laufrad von Hand drehen: kein Schleifen an der Blattspitze (Spalt
    0,75 mm).
22. Schutzgitter (09) auf den Gitterflansch, 6x M3 x 8.

## 8. Grundgestell, Elektronik, Kupplung, Inbetriebnahme

Ventilator und Kanal haben **getrennte** Unterbauten. Der Ventilator
steht auf vier Daempferelementen auf dem Grundgestell; die einzige
Verbindung zum Kanal ist die Kupplung (Aderkronen 16/17, Gummihaut).
Nichts darf Ventilator oder Grundgestell mit dem Kanal verbinden, und
auch die Ventilatorleitungen haengen in einer losen Schlaufe (kein
Kabelkanal zwischen Traeger und Gestell), damit sie die Daempfer nicht
ueberbruecken.

### 8.1 Grundgestell

23. **Profile:** Alu-Profil 20 x 20 Nut 6: 2 Laengsprofile 380 mm, 4
    Querprofile 400 mm, mit 8 Eckwinkeln 2020 verbinden. Lage der
    Querprofile (Mitte, ab Gestell-Vorderkante): 10 / 104 / 234 / 370 mm
    (Daempferreihen auf 104 und 234 mm, siehe `params.FRAME`). **Vor dem
    Verschrauben** Nutensteine in die obere Nut schieben: vorderes
    Querprofil 6x M5 + 2x M3, die beiden Daempfer-Querprofile je 8x M5,
    Laengsprofil Bedienseite (+x) 6x M5. 4 Geraetefuesse unter die
    Laengsprofile (25 mm von den Enden). Gestell auf einer ebenen
    Platte ausrichten, alle Fuesse muessen tragen.
24. **Netzteil:** Mean Well GST360A24-C6P flach auf die beiden Daempfer-
    Querprofile der linken Seite (-x) legen, **Ausgangsleitung nach vorn,
    Kaltgeraetebuchse nach hinten** (frei zugaenglich). Die beiden
    Netzteilhalter (21) ueber das Netzteil, je 2x M5 x 10 in die
    Nutensteine. Ober- und Unterseite bleiben bis auf die 20-mm-Buegel
    frei (Konvektion).
25. **Not-Aus-Gehaeuse (24, gelb):** Pilztaster 22 mm mit der
    Verdrehsicherung nach vorn einsetzen, Kontaktbloecke (1 Oeffner, 1
    Schliesser) aufrasten. Leitung (4 x 0,5 mm2) durch die Bohrung an der
    Stirnseite. Gehaeuse mit 2x M5 x 10 auf das Laengsprofil der
    Bedienseite, hinten.
26. **Elektronikgehaeuse (22):** Verdrahtung nach `docs/Elektroschema.md`
    (Relais, Sicherungen, Wandler, Steuerplatine, Shunt, XT60 und GX16 an
    der Rueckwand, zwei Kabelverschraubungen M16 an der Bedienseite).
    Gehaeuse mit 4x M5 x 10 durch den Boden auf die Daempfer-Querprofile
    der rechten Seite. USB-C des ESP32 zeigt in die Oeffnung der Stirnwand.
    Deckel (23) mit 4x M3 x 8 erst nach der Pruefung in Schritt 33.
27. **Kabelkanaele (25):** drei Abschnitte auf dem vorderen Querprofil,
    zwei auf dem Laengsprofil der Bedienseite, je 2x M5 x 8. Die breite
    Kammer (ueber dem Profilschlitz) fuer die 24-V-Netzteilleitung, die
    schmale fuer die Not-Aus-Leitung. Netzteilleitung vorn mit der
    Zugentlastung (27) auf dem vorderen Querprofil sichern (2x M3 x 8 in
    M3-Nutensteine, Kabelbinder durch den Schlitz). Deckel (26)
    aufclipsen.

### 8.2 Ventilator auf den Traeger

28. **Traeger und Daempfer:** 4 Einsaetze von unten in den Traeger (20),
    4 von oben (Zugentlastungen). Die vier Daempferelemente (18) **mit
    den Ringen quer zur Ventilatorachse** (Ringachse = Ventilatorachse)
    oben je mit 1x M3 x 8 an den Traeger schrauben (Schraube von innen
    durch die offenen Ringe). Ventilator auf den Traeger setzen, 4x
    M3 x 10 von unten in die Anschraubaugen des Stator-Heckmoduls.
    Ventilator samt Traeger auf das Gestell stellen: die Daempfer unten je
    mit 1x M5 x 10 in die Nutensteine der Daempfer-Querprofile.
29. **Ventilatorleitungen:** Motorleitung (XT60) und Sensorleitung (GX16)
    je mit einer Zugentlastung (27) am Traeger sichern, dann in einer
    **losen Schlaufe** (ca. 80 mm Durchhang) zur Rueckwand des
    Elektronikgehaeuses. Stecken - fertig; zum Abnehmen des Ventilators
    nur diese beiden Stecker ziehen.

### 8.3 Kupplung (Aderkronen + Gummihaut)

30. **Kupplung vormontieren (am Tisch):**
    a) Je 8 Einsaetze in die Klemmringe 14 und 15, in Ring 15 zusaetzlich
       2 Zylinderstifte Ø3 x 12 einpressen. Moosgummi-Dichtband in die
       Dichtnut von Krone A (16).
    b) Klemmring 14 von der Aderseite ueber Bund und Adern auf den
       Flansch von Krone 16 schieben, Ring 15 ebenso auf Krone 17 (die
       Stifte durch die Stiftbohrungen der Krone).
    c) **Haut zuschneiden:** Naturkautschuk-/Latexfolie 0,25 mm, Streifen
       **31,2 x 438 mm** (438 mm = Sitzumfang 474,7 mm / 1,08: 8 %
       Umfangsvordehnung). Quer zwei Linien 6 mm von den Laengskanten
       anzeichnen (Sitzende). Enden stumpf mit Sekundenkleber zu einem
       Ring stossen, Naht ohne Ueberlappung.
    d) Flexiblen Kleber mit Offenzeit (MS-Polymer) duenn in den Sitz von
       Krone 17 und auf die Innenkanten ihrer Adern. Haut von innen in
       den Sitz druecken, bis die Linie an der Sitzkante liegt; die
       Vordehnung zieht sie glatt.
    e) Krone 16 ebenso vorbereiten und von der anderen Seite aufschieben,
       dabei die Adern **auf Luecke** zwischen die Adern von 17 drehen
       (sie greifen ineinander, ohne sich zu beruehren). Haut auf die
       zweite Linie ziehen (4 % axiale Vordehnung), Abstand der
       Bundenden 20 mm (Messschieber). Aushaerten lassen, Haut innen
       faltenfrei und buendig.
31. **Krone A an den Diffusor:** Zentrierlehre (19) durch Krone B und die
    Haut in Krone A schieben, bis ihr duenner Teil im Diffusoraustritt
    sitzt. 8x M3 von der Diffusorseite durch Diffusorflansch und Kronen-
    flansch in die Einsaetze von Klemmring 14 (Laenge = Diffusor-
    flanschdicke + 8 mm, bei 6 mm Flansch M3 x 14), ueber Kreuz
    anziehen, Lehre zurueck herausziehen.
32. **Ventilator an Krone B:** Das Grundgestell so vor den Kanal stellen,
    dass die Stifte von Ring 15 ohne Anheben in die Stiftbohrungen des
    Einlaufmoduls gleiten (Hoehe mit Unterlegscheiben unter den Gestell-
    fuessen). 8x M3 x 14 von hinten durch den Einlauf-Vorderflansch und
    den Flansch von Krone 17 in Ring 15. Kontrolle: die Haut ist innen
    glatt, die Adern beruehren sich nirgends, der Ventilator laesst sich
    mit dem Finger leicht seitlich bewegen und federt zurueck.

### 8.4 Pruefung und Inbetriebnahme

33. **Elektrik pruefen** nach `docs/Elektroschema.md` Abschnitt 6
    (Relais nur nach Freigabe, Not-Aus laesst es abfallen, ESP32-Reset
    ebenso), dann Deckel (23) aufschrauben. Signalseite: ADXL345 (SPI),
    DS18B20, Hall und ESC-Signal am GX16. Bei niedriger Drehzahl
    kontrollieren, dass die Luft zum Gitter hin austritt.
    Drehzahlregler nach Bericht Abschnitt 13 einstellen.
34. **Klopftest (ohne Motorlauf):** ADXL345 mit 800-3200 Hz auslesen,
    gegen das Stator-Heckmodul klopfen (quer, senkrecht, axial) und das
    Spektrum ansehen. Die Starrkoerper-Eigenfrequenzen des Ventilators auf
    den Daempfern muessen unter 30 Hz liegen (Bericht Abschnitt 16).
    Liegen sie hoeher, ist das 68D-Material steifer als angenommen:
    Daempfer mit duennerer Wand (`params.DAMPER["t"]`) nachdrucken.
35. **Temperatur messen:** DS18B20 im Motoradapter (Schritt 8a). Erster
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

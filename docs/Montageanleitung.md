# Montageanleitung (Rev. 11)

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Sicherheitshinweis vorab: Sicherheit hat in diesem Projekt Vorrang vor
Wirkungsgrad. Den Probelauf (Schritt 36, Stufe 6) nicht ohne Abdeckung und
Sicherheitsabstand durchfuehren - siehe Bericht Abschnitt 9 (Containment
ist eine Abschaetzung, kein normativer Nachweis).

**Drehrichtung:** Der Rotor dreht - von der Einlaufseite (Diffusor) in
Stroemungsrichtung gesehen - **im Uhrzeigersinn**. Rotor- und
Statorschaufeln sind fuer diese Richtung ausgelegt; in Gegenrichtung
foerdert der Ventilator praktisch nichts. Die Richtung wird mit dem
Reverse-Schalter am Motor eingestellt - **vor dem Einbau** (Schritt 5).

Die Teilenummern beziehen sich auf die Stueckliste (Nr. 24 entfaellt).
Rev. 4 brachte die neue Kupplung (Klemmringe 14/15, Aderkronen 16/17 aus
TPU for AMS 68D), die Daempferelemente 18, den Ventilatortraeger 20 und die
**Silikonhaut 1 mm**. Rev. 5 stellt den Ventilator auf eine flache
**Fussplatte (21)**, Achse 169 mm ueber dem Tisch. Daneben steht ein
**Steuerkasten (22)** mit Netzteil LRS-350-24 und Steuerung, der
werkzeuglos angesteckt wird. Neu sind ausserdem Einlaufduese und
Einlaufgitter (31/32) fuer den Betrieb ohne Kanal. Rev. 7 bringt den
**Austrittsdiffusor** (34-39) hinter dem Schutzgitter: er steht auf eigenen
Saetteln und ist mit dem Ventilator nur ueber eine lose Silikonmanschette
verbunden (Abschnitt 8.3b).

> **230-V-Verdrahtung nur durch oder unter Abnahme einer
> Elektrofachkraft.** Vor dem ersten Einschalten den 115/230-V-Schalter
> des Netzteils auf **230 V** stellen.
Im 3D-Viewer faehrt die Explosionsansicht die Teile in umgekehrter
Reihenfolge nacheinander heraus (Stufenname unter dem Regler).

## 1. Pruefkoerper vor dem Hauptdruck

1. FDM-Pruefring (10) und Pruefstueck Flansch (11) drucken, Gewinde-
   einsaetze probeweise einschmelzen. Pruefring mit **4 Wandlinien** wie
   die Gehaeusemodule, Naht an die Kerbe malen, Scarf-Naht
   (Druckempfehlungen). Nahtwulst innen flach abschaben, dann den
   Innendurchmesser nach README "Gehaeusebohrung messen" bestimmen
   (6 Messungen im 30-Grad-Raster ab der Kerbe, ohne Druck). Die
   Bohrung ist um +0,15 mm vorgehalten; Soll-Mittelwert **150,00 ±
   0,05 mm**. Weicht er ab, `FDM_BORE_COMP` korrigieren (README) und alle
   Gehaeuseteile neu erzeugen.
2. Rev. 11: Das Laufrad 03 ist einteilig (Nabe + 9 Schaufeln). Die
   Pruefstuecke 12/13 haben gezeigt, dass der Schwalbenschwanz in SLS PA12
   nicht haelt (Klaerungsliste D2); sie bleiben als Lehre. Beim
   Wareneingang den Spitzendurchmesser an 3 Schaufelpaaren messen
   (Soll **148,45 mm**, festgelegt aus der gemessenen Bohrung 01, Bericht
   24.5), dazu Nabenbohrung 03 (Soll 30,1-30,2) und Zapfen 05 (29,9).
   Im Einlaufmodul 01 den Nahtwulst auf Rotorhoehe flach abschaben -
   mit stehen gebliebenem Wulst ist das Spitzenspiel im ungünstigsten
   Fall aufgebraucht.
3. **C14-Pruefteil (30)** zuerst drucken: den Einbaustecker in die drei
   Felder (1,5 / 2,0 / 2,5 mm, 1/2/3 Punkte) einrasten. Die Dicke, in der
   er fest sitzt, ohne zu klemmen, und deren Sicherungslade sich noch
   ziehen laesst, in `INLET["panel_t"]` eintragen (Standard 2,0 mm) und
   Steuerkasten (22) neu erzeugen.

## 2. Stator-Heckmodul vorbereiten (06A, 06B, 06D)

Ab Rev. 11 besteht das Stator-Heckmodul aus zwei Druckteilen: **06A
Statorstueck** (Vorderflansch, Leitrad, vorderer Nabenteil mit der Tasche
fuer den Motoradapter, vordere Staenderaugen, ADXL-Sockel) und **06B
Heckstueck** (Mantel bis zum Gitterflansch, Kabelstrebe, Hutzen, hinterer
Nabenteil mit dem Bund fuer den Heckkegel, hintere Staenderaugen). Zentriert
werden sie ueber die **Zentrierhuelse 06D** in beiden Naben; am Mantel liegen
ein schmaler Dichtring und 6 Schraubenaugen aufeinander.

3. Gewindeeinsaetze M3 einschmelzen. **06A:** 6x axial in die Schraubenaugen am Mantelstoss
   (von der Trennflaeche), 3x axial in die Nabe (Trennflaeche, fuer die
   Gewindestangen), 4x axial in den Boden der Motoradapter-Tasche
   (Statornaben-Stirn), 2x von unten in die vorderen Anschraubaugen.
   **06B:** 3x radial in den Bund am Ende der Nabe (Heckkegel), 6x in den
   Gitterflansch, 2x von unten in die hinteren Anschraubaugen.
3a. **06A und 06B fuegen** (vor dem Motor, Rev. 11):
   - 3 Gewindestangen **M3 x 78** (DIN 976-1, A2) mit einem Tropfen Loctite
     243 bis zum Grund in die Nabeneinsaetze von 06A drehen.
   - Schaumstoffband 5 x 3 mm in die Dichtnut von 06A kleben (innerer Ring
     am Mantel, Stoss stumpf, nicht ueberlappen).
   - Zentrierhuelse 06D in die Senkung der Nabe von 06A stecken.
   - 06B mit den Bohrungen der Nabe ueber die Gewindestangen fuehren und
     aufsetzen: die Huelse muss ohne Kraft in die Gegensenkung gleiten, die
     Kabelstrebe liegt dann ueber dem ADXL-Sockel, die Schraubenaugen
     liegen aufeinander.
   - 6x **M3 x 12** (ISO 4762) von hinten durch die Augen von 06B in die
     Einsaetze, ueber Kreuz, 0,4 N·m.
   - Hinten an der Nabe von 06B je Scheibe M3 + Mutter M3 in die Senkungen
     auf die Gewindestangen, 0,4 N·m; Ueberstand buendig abschneiden.
   - Pruefen: Innen am Mantelstoss mit dem Finger keine fuehlbare Stufe
     (rechnerisch hoechstens 0,5 mm), Dichtringe liegen rundum satt an.
4. Hall-Sensor (optional) in die Tasche Ø3,4 in der Statornaben-Stirn
   einkleben, Leitung durch die Ø1,6-Bohrung (erst axial, dann radial
   unter dem Taschenboden) in die Nabenbohrung fuehren.
4a. **ADXL345-Modul** auf den Sockel aussen ueber dem Leitrad (06A) schrauben
   (2x Blechschraube 2,5 x 8 in die Kernloecher Ø2,1, Loecher stromauf,
   Stiftleiste zur Kabelrinne). Lochbild vorher an der Platine pruefen
   (15 mm, gemessen 21.12.2026). Steif befestigen: Platine plan aufliegend, zusaetzlich
   mit einem Tropfen Sekundenkleber - **kein** Schaumklebeband, sonst misst
   der Sensor die Eigenschwingung der Befestigung. Betrieb ueber **I2C**
   (Firmware): am Modul CS auf 3,3 V und SDO auf GND bruecken (Adresse 0x53).
   Leitung 4 Adern 0,14 mm² (3,3 V, GND, SDA, SCL - Belegung
   `docs/Steuerung-Hardware.md`, Zweig software-1212) durch den ADXL-Durchgang in beiden
   Dichtringen und weiter in der Rinne auf 06B zum Kabel-Langloch und dort
   aussen mit den Motorleitungen zum ESP32.

## 3. Motor einbauen (07 + Motor D-Power BULLET 4108-320)

5. **Motor auf dem Tisch vorbereiten** (vor dem Einbau, solange alles
   zugaenglich ist): Motor mit Kabelbinder auf einer Unterlage sichern, ohne
   Laufrad an Netzteil (ueber INA226) und ESP32 anschliessen, bei
   niedrigem Gas (ca. 1150 µs) die Drehrichtung kontrollieren:
   **im Uhrzeigersinn, von vorn (Glockenseite) gesehen**. Falls falsch:
   Reverse-Schalter umschalten. Ein Firmware-Update/Einstellen ueber den
   Flash-Anschluss ebenfalls jetzt durchfuehren. **Beide sitzen am Mantel
   des stehenden Reglerteils** (Flash-Anschluss 90 Grad, Reverse-Schalter
   190 Grad im Uhrzeigersinn von den Kabeln, Blick auf die Unterseite) und
   sind nach dem Einbau vom drehenden Nabenmantel verdeckt (Rev. 10).
6. Motoradapter (07) mit der Scheibe in die Tasche der Statornabe, die
   vier Augen nach vorn; 4x M3 x 8 von vorn (Kopfsenkungen) in die
   Einsaetze.
7. Versorgungs- und Signalleitungen des Motors durch das Mittelfenster
   des Motoradapters in die hohle Statornabe, durch die Zentrierhuelse
   (Ø30) und weiter durch das Langloch in der Kabelstrebe (06B) nach aussen
   ziehen (das Hall-Sensor-Kabel
   ebenso). Das Langloch aussen nach dem Einziehen mit etwas Dichtmasse
   verschliessen, damit dort keine Nebenluft in die Nabe gelangt.
8. Motor auf die vier Augen setzen; 4x M3 x 12 (ISO 4762) von hinten durch
   die hohle Statornabe (Innensechskant mit langem Schaft ≥ 120 mm oder
   Kugelkopf) in die Motorunterseite. Einschraubtiefe 3 mm, die Gewinde
   sind 4 mm tief (gemessen) - keine laengere Schraube, sonst kann der
   Regler im Gehaeuse beschaedigt werden. Kabel so legen, dass sie zur
   Kabelstrebe zeigen (Kabelaustritt mittig zwischen zwei Schrauben).
8a. **DS18B20** (wasserdichter Fuehler Ø6 oder TO-92 mit duennen Litzen)
   mit etwas Waermeleitpaste an der Spitze von hinten durch die hohle
   Statornabe in die Bohrung Ø6,2 des Motoradapters schieben, bis die
   Spitze an der Motorunterseite anliegt; hinten mit einem Tropfen Silikon
   sichern. Leitung zusammen mit dem Hall-Sensor in **einem** 4-adrigen
   Kabel (3,3 V und GND gemeinsam) durch das Kabel-Langloch - sonst wird
   der Kanal zu voll.
9. Heckkegel (08) ueber den Bund am Nabenende (06B) schieben, 3x M3-Senk-
   schrauben radial. Vorher die Muttern der Gewindestangen pruefen: danach
   sind sie verdeckt.

**Spaeterer Zugang zu Reverse-Schalter/Flash-Anschluss (Rev. 10):** Beide
sitzen am Mantel des Reglerteils, der ganz im drehenden Nabenmantel des
Rotoradapters 05 liegt. Durch die Statornabe sind sie nicht erreichbar.
Deshalb in Schritt 5 einstellen. Spaeter nur mit abgenommenem Laufrad:
Spinner (3 Schrauben) ab, die 4 Glockenschrauben loesen, Laufrad nach
vorn abziehen (Abschnitt 6 rueckwaerts); dann liegt der Mantel des
Reglerteils frei.

## 4. Laufrad (03 Laufrad, 05 Rotoradapter)

10. Laufrad und Rotoradapter vollstaendig entpulvern - die Erleichterungs-
    taschen sind zur Rueckseite offen (Druckluft hineinblasen).
    Zentrierbohrung Ø4,05 im Rotoradapter mit einer 4-mm-Reibahle
    aufreiben, bis die Motorwelle saugend hineingeht. Die 9 Kuehlluft-
    Austritte am Rand, die 6 Schlitze im Bypassring und die Ringnut
    muessen frei sein (Rev. 5, gegen das Licht pruefen). Am Stator-
    Heckmodul die 6 Hutzen hinter dem Leitrad durchblasen, am
    Motoradapter die 3 Nieren entgraten.
11. Gewindeeinsaetze in die Nabe des Laufrads: 3x radial in den
    Spinnerbund vorn, 3x axial in die Augen auf der Rueckseite. Das
    Laufrad dabei an der Nabe halten, nicht an den Schaufeln.
12. Sichtpruefung: Schaufelwurzeln (Kehle) ohne Risse, Hinterkanten
    ganz; Spitzendurchmesser messen (siehe Schritt 2).
13. **Zwei gleiche Drehzahlmagnete** (NdFeB Ø2 x 2) in die beiden
    gegenueberliegenden Taschen am Ring des Rotoradapters kleben
    (Taschen vorher mit Bohrer 2,05 aufreiben, Tropfen Sekundenkleber
    oder Epoxid, Magnet 0,2 mm hinter der Stirn). **Polung: beide mit
    demselben Pol nach aussen** (zur Stirn, zum Sensor), beim
    DRV5023 der **Suedpol**. Vor dem Kleben pruefen: Den Sensor
    (oder einen Kompass/Polfinder) vor jede Tasche halten - beide
    Magnete muessen gleich reagieren; ein verkehrt herum eingeklebter
    Magnet schaltet den unipolaren Sensor nicht. Ergebnis: **2 Impulse
    pro Umdrehung**. Hinweis fuer die Firmware: Impulse pro Umdrehung =
    2 (als Einstellwert fuehren, nicht fest einbauen). Magnete vor dem
    Auswuchten (Abschnitt 5) einkleben.
14. Rotoradapter mit dem Zapfen in die Nabenbohrung stecken, 3x M3 x 12
    Senkschrauben (ISO 10642) von hinten in die Nabe - die Koepfe
    muessen buendig oder leicht versenkt sein, weil dort spaeter die
    Glockenstirn anliegt.

## 5. Statisches Auswuchten (vor jedem Erstlauf)

15. Auswuchtdorn: Rev. 8 hat der Rotoradapter keine durchgehende
    Wellenbohrung mehr (die Welle steht nur 6 mm vor). Messingrohr
    4 x 0,5 mm, 7 mm lang, als Huelse von hinten in die Wellenbohrung
    Ø4 stecken, Silberstahl Ø3 x 100 mm von vorn durch die Mittelbohrung
    Ø3 und die Huelse schieben. Laufrad auf dem Dorn auf zwei parallele
    Schienen legen ("Knife-Edge"-Methode) und auspendeln lassen. Huelse
    danach wieder herausziehen.
16. Die jeweils unten verbleibende (schwere) Seite markieren, an der
    leichten Seite kleine Ausgleichsmassen anbringen (Klebeband/Harz am
    Mantelinneren), wiederholen, bis das Laufrad in jeder Stellung
    stehen bleibt.

## 6. Laufrad auf den Motor

17. Ggf. Spannzange/Propelleradapter des Motors abnehmen. **Vorher die
    Gewindetiefe der 4 Loecher in der Glockenstirn messen** (Tiefenmass
    oder Draht): gemessen 8 mm (Rev. 10); die Schrauben greifen 7,0 mm ein,
    die Loecher muessen mindestens 7,6 mm tief sein - **dahinter liegt die
    Wicklung, nie durchschrauben**. Sind sie flacher, je eine Scheibe M3
    (0,5 mm) unter den Kopf. Schraubenlaenge vor dem Einbau nachmessen
    (16,0 mm, nicht laenger). Laufrad mit der Sackbohrung auf die Motorwelle (Ø4, steht
    6 mm vor) schieben, bis die Deckplatte an der Glockenstirn anliegt;
    4x M3 x 16 (ISO 4762) mit Loctite 243 von vorn durch die Nabenbohrung
    (Koepfe in den Senkungen Ø6 des Zapfens, Lochkreis 12) in die
    Glockenstirn, ueber Kreuz mit **0,4 N·m** anziehen (Gewinde im Alu,
    Berechnungen Kap. 6).
18. Von Hand drehen: der Nabenmantel laeuft mit 1,5 mm axialem Abstand vor
    der Statornabe, nichts darf schleifen.
19. Spinner (02) auf den Bund vorn an der Nabe schieben, 3x M3-Senk-
    schrauben radial.

## 7. Gehaeuse schliessen

20. **Containmentblech (Rev. 8: Handkonstruktion, 2 Halbschalen)**,
    `konstruktion-hand/Containmentblech.stp`: Kanten und Bohrungen der
    Halbschalen entgraten. Beide Halbschalen so um das Einlaufmodul (01)
    legen, dass die **Laschen seitlich** liegen (links und rechts, nicht
    oben/unten) - im STEP liegen sie oben/unten. Die Halbschalen **nach
    hinten gegen den Stuetzkegel** unter dem Rueckflansch schieben (vorn
    bleibt ca. 1,4 mm Luft zur Schulter; nur so deckt das 109 mm breite
    Blech Laufrad + je eine mittlere Sehne ab). 6x Zylinderschraube
    ISO 4762 M3 x 8 von oben durch die Laschen, Mutter M3 unten, ueber
    Kreuz anziehen, bis die Halbschalen satt am Gehaeuse anliegen - der
    Spalt von 3 mm bleibt offen, **nicht mit Gewalt zuziehen** (die
    Laschen sind die Sicherheitsreserve, Berechnungen Kap. 7). Danach
    sitzt das Blech fest und dreht sich nicht. Gewindeeinsaetze einschmelzen: 6x
    Rueckflansch (der Vorderflansch hat seit dem Nachtrag zu Rev. 3
    Durchgangsbohrungen fuer Kupplungsring B und 2 Stiftbohrungen Ø3 -
    diese mit einem 3-mm-Bohrer nachbohren).
    Schaumstoffband 5 x 3 mm in die Dichtnut am Rueckflansch kleben
    (neben dem Zentrierbund, Stoss stumpf, nicht ueberlappen).
21. Einlaufmodul vorsichtig ueber Spinner und Laufrad schieben, bis der
    Zentrierbund in der Tasche des Statorstuecks 06A sitzt und die
    Flansche satt aufeinander liegen. 6x M3 x 12 von hinten durch den
    Stator-Vorderflansch (Kopfsenkungen im Stuetzkegel) in die Einsaetze.
    Rev. 11: Ueber den Koepfen liegen Dichtring und Augen von 06A; frei sind
    23,5 mm (Schraube 15 mm lang). Kurzen Schenkel eines Winkelschluessels
    2,5 oder Kugelkopf verwenden.
    Laufrad von Hand drehen: kein Schleifen an der Blattspitze (Spalt
    0,75 mm).
22. Schutzgitter (09) auf den Gitterflansch, 6x M3 x 8.
22a. **Warnschild Berstgefahr (41, Rev. 9).** Containmentblech an der
    Klebestelle mit Isopropanol entfetten. Doppelklebeband 3M VHB (1,1 mm) auf
    die ganze Rückseite des Schilds kleben. Das Schild so aufsetzen, dass
    die **Pfeile genau in der Rotorebene** stehen (Mitte der Schaufeln, axial
    79 mm hinter der Stirn des Einlaufmoduls). Am Umfang sitzt die Mitte 60°
    von der Bedienseite nach oben gedreht. Von der Mitte aus nach beiden
    Seiten andrücken, dabei biegt sich das Schild auf den Radius des Blechs.
    30 s fest andrücken. Zusätzlich die Streifen „Rotorebene“ aus
    `docs/pdf/Warnschild_Berstgefahr.pdf` auf beide Seiten kleben.

## 8. Aufstellung (Fussplatte + Steuerkasten), Kupplung, Inbetriebnahme

Ventilator und Kanal haben **getrennte** Unterbauten. Der Ventilator
steht auf vier Daempferelementen auf der **Fussplatte (21)**. Der
**Steuerkasten (22)** steht daneben an der Bedienseite und ist ueber eine
Schwalbenschwanz-Schiene mit Rastarm an die Fussplatte gesteckt. Die
Verbindung liegt unterhalb der Daempfer, der Kasten beruehrt den Ventilator
also nicht. Die einzige Verbindung zum Kanal ist die Kupplung
(Aderkronen 16/17, Silikonhaut). Die Ventilatorleitungen haengen vom
Kanal auf dem Kastendeckel zu den Buchsen in einer **losen Schlaufe**,
damit sie die Daempfer nicht ueberbruecken.

Ins Geraet geht nur ein Kaltgeraetekabel. Der Not-Aus ist ein fertiger
**Not-Aus-Zwischenstecker** (mit Wiederanlaufschutz) zwischen Steckdose
und Kaltgeraetekabel. Ein Relais gibt es nicht. **Rev. 6:** Der Not-Aus
sitzt fest am Geraet auf der **Not-Aus-Platte (33)** neben dem Kasten an
der Bedienseite, direkt am Bedienplatz. Leitungsweg: Wandsteckdose ->
Verlaengerung -> Not-Aus -> Kaltgeraetekabel -> C14 an der Rueckwand.

### 8.1 Steuerkasten

23. **Einsaetze M3:** 7 in die Deckelbloecke oben an den Kastenwaenden,
    2 in die Augen der Haube, 4 von oben in die Fussplatte (Daempfer).
    Die 2 Einsaetze M4 der Shunt-Augen setzt man erst in Stufe 2.
    **Fuesse:** die zwoelf Fuesse (29, TPU 68D) mit dem Zapfen in die
    Bohrungen druecken, bis der Widerhaken einrastet: 4 unter der
    Fussplatte, 4 unter dem Kasten, 4 unter der Not-Aus-Platte (33).
24. **Netzteil (G1) einsetzen.** Die Verdrahtung mit 230 V darf **nur eine
    Elektrofachkraft** ausfuehren oder abnehmen (`docs/Elektroschema.md`).
    a) **Wahlschalter 115/230 V auf 230 V** stellen. Den Aufkleber
       "Netzteil auf 230 V gestellt" neben den Einbaustecker kleben.
       Den zweiten Aufkleber auf den Kastendeckel ueber das Netzteil.
    b) LRS-350-24 auf die 4 Augen an der Ventilatorseite des Kastens
       legen: Klemmen nach hinten, Pin 1 zur Bedienseite, Luefter oben.
       Darunter bleiben 5 mm Luft ueber den Bodenschlitzen.
       4x M4 x 8 mit Scheibe 0,8 mm von unten, Kopf versenkt. Die
       Einschraubtiefe ist hoechstens 3 mm laut Datenblatt; laengere
       Schrauben beschaedigen die Platine.
    c) **C14-Einbaustecker** liegend von aussen in den Ausschnitt der
       Rueckwand druecken, bis er einrastet. Vorher am Pruefteil (30)
       die passende Wanddicke bestaetigen. Die Sicherungslade
       (T 5 A H) muss sich von aussen ziehen lassen.
    d) L (braun), N (blau), PE (gruen-gelb), 1,0 mm²: am Einbaustecker
       vollisolierte Flachsteckhuelsen 4,8, am Netzteil isolierte
       Gabelkabelschuhe M3,5 auf Klemme 1 (L), 2 (N), 3 (FG, PE). Die
       Leitungen im Bogen ohne Knick fuehren und an der Kabelbinder-
       Bruecke hinter dem Einbaustecker sichern (Zugentlastung).
       Klemmen mit 0,8-1,0 N·m anziehen.
    e) **Beruehrungsschutz (28)** ueber den Einbaustecker und die Klemmen
       1-3 setzen, 2x M3 x 8 in die Einsaetze der Augen. Die Haubenwand
       liegt zwischen Klemme 3 und 4: 230 V ist damit raeumlich von der
       Kleinspannung getrennt, und kein 230-V-Teil ist mehr beruehrbar
       (IP2X, Schlitze 3 mm).
25. **Kleinspannung (SELV):**
    a) AWG 12 rot/schwarz mit Gabelkabelschuh M3,5 (4-6 mm²) an Klemme 9
       (+V) und Klemme 4 (-V). Die Leitungen laufen im Kabelkanal oben auf
       der Haube (25/26 Nr. 2) zur **XT60-Einbaubuchse** (Amass XT60BE-F
       bzw. XT60E-F, Buchse = Netzteilseite) in der Rueckwand und werden
       dort angeloetet (Schrumpfschlauch), **bevor** die Buchse
       eingebaut wird. Einbau: Buchse von innen in den Ausschnitt, die
       beiden **mitgelieferten M3-Senkschrauben** von aussen durch die
       Senkungen (Ø3,1 / Ø6,2, Lochabstand 25 mm), **Muttern innen** am Flansch, handfest
       anziehen (PETG nicht zerdruecken). Keine Blechschrauben. Vorher
       Ausschnitt, Lochabstand und Flanschdicke an der gelieferten
       Buchse messen (README "Kaufteile vermessen", `CONN["xt60"]`).
    b) 0,5 mm² von Klemme 8 (+V) ueber die 2-A-Sicherung und von Klemme 5
       (-V) zum **DC/DC-Wandler**. Rev. 10: Der Wandler (24 x 43 mm) wird
       mit 2x M3 x 6 durch die Loecher seiner Ausleger (Abstand 47 mm) in
       die Einsaetze der beiden Augen geschraubt. Den Ausgang auf 5,0 V
       einstellen, **bevor** die ESP32-Platine angeschlossen wird.
    c) **ESP32-Platine** (Rev. 10: das ESP32 ist auf die Lochrasterplatine
       40 x 60 mm geloetet, darauf 330 Ohm, Schraubklemmen und der
       **gewinkelte Wannenstecker 2 x 7** fuer das Display an der inneren
       Laengskante) mit 4x M3 x 6 in die Einsaetze der Abstandshalter
       (Lochbild 34 x 54) schrauben, USB-Seite nach vorn. Die
       **USB-Buchse** liegt 2 mm hinter dem Fenster in der Vorderwand und
       ist ohne Oeffnen erreichbar. Die **Antenne** zeigt nach hinten;
       darueber und daneben ist kein Metall.
    d) Signale vom Lochraster im Bodenkanal (25/26 Nr. 1) zur
       **GX16-8-Buchse** in der Rueckwand. Belegung: `docs/Elektroschema.md`,
       Abschnitt GX16. In Stufe 1 sind nur Puls, GND und Reserve belegt;
       Stufe 2 nutzt die uebrigen Pins (ADXL345 ueber I2C, Hall,
       DS18B20).
    e) Kanaldeckel (26) aufclipsen. Keine Leitung haengt lose; jede
       Leitung ist an einer Bruecke oder einem Kanalende mit Kabelbinder
       gesichert.
    f) Reserve Stufe 2: Mulde fuer den INA226 und Shunt-Augen (M4) liegen
       im Steuerraum frei, ohne Umbau des Kastens.
25a. **Touchdisplay in den Kastendeckel (Rev. 10, 18 Grad geneigt)**, Deckel
    mit der Oberseite nach unten auf ein weiches Tuch legen:
    a) Flachbandkabel 14-pol. (250 mm) an einem Ende mit Crimpkontakten in
       ein Buchsengehaeuse 1 x 14 (Raster 2,54), am anderen Ende eine
       Pfostenbuchse 2 x 7 aufpressen. Buchse 1 x 14 auf die Stiftleiste des
       Displays (T_IRQ ... VCC) stecken; Ader 1 = VCC markieren.
    b) Display mit dem Glas zur Oeffnung in das Rahmenfeld legen, die
       Platine liegt auf den 4 schraegen Pfosten (Stiftleiste zur vorderen
       Rahmenwand); 4x ISO 4762 M3 x 8 mit Scheibe durch die Loecher Ø3,2
       in die Pfosten (die Schraube furcht ihr Gewinde), handfest. **Kein
       Druck auf das Glas:** an der hinteren Glaskante muessen 0,3-1,0 mm
       Luft zur Deckelplatte bleiben (Fuehlerlehre). Liegt das Glas an, je
       eine Scheibe M3 zwischen Platine und Pfosten legen.
    c) Flachkabel von der Stiftleiste nach unten fuehren, als Schlaufe um
       den Steg der Zugentlastung legen und mit einem Kabelbinder am Steg
       sichern. Ein Zug am Kabel darf die Stiftleiste nicht erreichen.
26. **Pruefung vor dem Deckel** nach `docs/Elektroschema.md` Abschnitt 6
    (Elektrofachkraft: Schutzleiter, Isolation, Ableitstrom; 24 V an der
    XT60, 5 V am ESP32). Danach den Deckel ueber den Kasten halten, das
    **Flachkabel des Displays in den Wannenstecker** stecken, den
    **Kastendeckel (23)** auflegen (das Kabel liegt im Steuerraum, nicht
    unter der Haube 28) und mit 7x M3 x 10 in die Einsaetze schrauben.
    Die Schlitze im Deckel liegen ueber dem Netzteilluefter und duerfen
    nicht abgedeckt werden. Zum Abnehmen: Schrauben loesen, Deckel ca.
    10 cm anheben, Flachkabel am Wannenstecker abziehen.
27. **Kanaele auf dem Deckel** (25/26 Nr. 3 und 4): je 2x M3 x 8, Mutter
    im Kanal. Sie fuehren die Ventilatorleitungen zur Rueckwand.

### 8.2 Ventilator auf die Fussplatte, Kasten anstecken

28. **Traeger und Daempfer:** 4 Einsaetze von unten in den Traeger (20),
    4 von oben (Zugentlastungen). Die vier Daempferelemente (18) **mit
    den Ringen quer zur Ventilatorachse** (Ringachse = Ventilatorachse)
    oben mit je 1x M3 x 8 an den Traeger schrauben (Schraube von innen
    durch die offenen Ringe). Den Ventilator auf den Traeger setzen und
    4x M3 x 10 von unten in die Anschraubaugen (vorn 06A, hinten 06B)
    drehen. Ventilator samt Traeger auf die Fussplatte stellen; die
    Daempfer unten mit je 1x **M3 x 10** in die Einsaetze der Fussplatte
    schrauben.
29. **Steuerkasten anstecken:** Den Kasten von hinten mit der Nut ueber
    die Schiene am Randbalken der Fussplatte schieben, bis der Rastarm
    hinter dem Nocken einrastet und die Vorderwand am Anschlag steht.
    Danach stehen alle 8 Fuesse auf dem Tisch. Das Geraet ist **nur mit
    angestecktem Kasten** standsicher (Bericht 17.2).
29a. **Not-Aus auf die Platte (33) schrauben (Rev. 6):** Den
    Not-Aus-Zwischenstecker mit dem Pilz nach oben in den Rand der Platte
    legen, die Zuleitung (Kabel mit Schuko-Stecker) zur vorderen, die
    Steckdose zur hinteren Aussparung im Rand. 2x **M3 x 12 Senkkopf
    (ISO 10642)** von unten durch die Senkungen in die Befestigungsloecher
    des Not-Aus drehen, nur handfest (Gewinde im Kunststoff). Der Kopf
    liegt ganz in der Senkung. Vorher pruefen: Lochabstand 122 mm,
    Einschraubtiefe im Not-Aus (ANNAHME ca. 5,5 mm, sonst Schraubenlaenge
    anpassen). Der Rand fasst den Not-Aus mit 0,5 mm Spiel: Schlaege auf
    den Pilz gehen in Rand und Platte, nicht in die Schrauben.
    **An der Platte gibt es keine offenen Leiter**: 230 V bleibt im
    Gehaeuse des Not-Aus, die Platte wird nicht geoeffnet oder verdrahtet.
29b. **Platte an den Kasten:** Die Platte hinter dem Kasten an die
    Bedienseite stellen und mit der Schiene an der Plattenkante von
    hinten in den Nutblock unten an der Kastenseite schieben, bis der
    Rastarm (hinten im Kasten) hinter dem Nocken einrastet. Die Platte
    steht auf ihren vier Fuessen: die Verbindung traegt nichts, sie haelt
    die Platte nur am Geraet (Kipp- und Rutschnachweis Pruefskript /
    Berechnungen Kap. 10). **Abnehmen:** Rastarm an der Griffmulde
    unten in der Rueckwand (an der Bedienseite) mit dem Fingernagel
    anheben und die Platte nach hinten abziehen.
29c. **Leitungen am Not-Aus:** Das **Kaltgeraetekabel** in die Steckdose
    des Not-Aus stecken, hinten an den beiden Kabelbinder-Bruecken der
    Platte mit einem Kabelbinder (2,5 mm) sichern und nach hinten um die
    Kastenecke zum **C14** fuehren. Die **Zuleitung** des Not-Aus vorn an
    den Bruecken sichern und zur **Verlaengerung** (zur Wandsteckdose)
    fuehren. So zieht niemand am Not-Aus, und kein Kabel haengt ueber die
    Bedienseite. Der Netzschalter im C14 bleibt der Betriebsschalter,
    der Not-Aus schaltet die ganze Zuleitung ab.
30. **Ventilatorleitungen:** Motorleitung (XT60) und Signalleitung (GX16)
    je mit einer Zugentlastung (27) am Traeger sichern, durch die
    Kanaele auf dem Kastendeckel fuehren und hinten einstecken. Zwischen
    Traeger und Kanal ca. 80 mm Durchhang lassen.
31. **Abnehmen (werkzeuglos):** zuerst die Not-Aus-Platte abziehen
    (29b), dann GX16 und XT60 ziehen, den Rastarm an der
    Griffmulde vorn mit dem Fingernagel anheben und den Kasten nach
    hinten von der Schiene ziehen. Fussplatte und Ventilator bleiben
    stehen.

### 8.3 Kupplung (Aderkronen + Silikonhaut)

31a. **Klebetest mit Reststreifen (vor dem Einbau, einen Tag vorher):**
    Aus der Silikonplatte (500 x 500 x 1 mm, reicht fuer ca. 10 Streifen)
    zwei Probestreifen 20 x 80 mm schneiden.
    a) **Schaeftung:** Enden auf 5 mm schaeften, mit **Smooth-On
       Sil-Poxy** (elastischer Silikonkleber) duenn bestreichen,
       zusammenlegen, mit Folie abdecken und leicht beschweren.
       Verarbeitungszeit ca. 5 min, handfest nach ca. 12 min (Angabe des
       Haendler-Datenblatts, ANNAHME bis zum Datenblatt des gelieferten
       Gebindes); **belasten erst nach 24 h** (ANNAHME, Raumtemperatur).
    b) **Sitz in der Krone:** ein TPU-Reststueck (z. B. Fehldruck oder
       Pruefkoerper aus TPU 68D) mit **Loctite SF 770** (Primer)
       bestreichen und **ablueften lassen** (Datenblatt: ca. 10-30 s;
       innerhalb von 8 h kleben), ebenso den Silikonstreifen; dann
       **Loctite 406** duenn auftragen und 10 s andruecken. Handfest nach
       Sekunden, volle Festigkeit nach 24 h (Datenblatt 406, nachpruefen).
    c) **Pruefung nach 24 h:** Schaeftung von Hand auf die doppelte Laenge
       dehnen, zehnmal; Streifen vom TPU abziehen. Gut: die Schaeftung
       haelt, das Silikon reisst eher neben der Klebung als in ihr
       (Kohaesionsbruch), am TPU bleibt Silikon haften. Schlecht: Klebung
       loest sich glatt ab - Flaechen entfetten (Isopropanol), Primer
       erneuern, Test wiederholen.
32. **Kupplung vormontieren (am Tisch):**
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
       auslaufend, Cutter mit Lineal) und mit **Sil-Poxy** (elastischer
       Silikonkleber, Rev. 5 Nachtrag; vorher Sekundenkleber - der wird
       hart und bricht in der gedehnten Haut) zum Ring fuegen, mit Folie
       abdecken, **24 h aushaerten lassen**, bevor die Haut gedehnt wird.
       Die Naht ist dann nicht dicker als die Haut: Stufe innen ≤ 0,3 mm.
    d) Sitz von Krone 17 und Haut am Rand (6 mm) mit Primer **Loctite SF
       770** vorbehandeln (ablueften), **Loctite 406** duenn in den Sitz,
       Haut von innen einlegen, bis die Linie an der Sitzkante liegt.
       Im Sitz ist die Haut nicht gedehnt, dort bleibt der Sekundenkleber
       (Klebetest 31a). **Die Haut wird nicht auf die Adern
       geklebt** - die Adern sind nur Schutz (Bericht 16.1).
    e) Krone 16 ebenso vorbereiten und von der anderen Seite aufschieben,
       dabei die Adern **auf Luecke** zwischen die Adern von 17 drehen
       (sie greifen ineinander, ohne sich zu beruehren). Haut auf die
       zweite Linie ziehen (7 % axiale Vordehnung), Abstand der
       Bundenden **28 mm** (Messschieber). Haut innen faltenfrei, an den
       Bundenden buendig (Stufe ≤ 0,3 mm, mit Fuehlerlehre pruefen).
33. **Krone A an den Diffusor:** Zentrierlehre (19) durch Krone B und die
    Haut in Krone A schieben, bis ihr duenner Teil im Diffusoraustritt
    sitzt. 8x M3 von der Diffusorseite durch Diffusorflansch und Kronen-
    flansch in die Einsaetze von Klemmring 14 (Laenge = Diffusor-
    flanschdicke + 8 mm, bei 6 mm Flansch M3 x 14), ueber Kreuz
    anziehen, Lehre zurueck herausziehen.
34. **Ventilator an Krone B:** Fussplatte mit Ventilator und Kasten so vor den Kanal stellen,
    dass die Stifte von Ring 15 ohne Anheben in die Stiftbohrungen des
    Einlaufmoduls gleiten (Achse 169 mm ueber dem Tisch, `AXIS_HEIGHT`; Hoehe mit
    Unterlegplatten unter den Fuessen 29). 8x M3 x 14 von hinten durch den Einlauf-Vorderflansch und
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
  Verlust Gitter + Duese ca. 19 Pa (Rev. 5 Nachtrag: stumpfe, druckbare
  Lamellen; scharfkantiger Eintritt ohne Duese ca. 84 Pa).
- Zum Anschluss an den Kanal: Duese abschrauben, Kupplung montieren
  (Schritt 34).

### 8.3b Austrittsdiffusor (Rev. 7, Teile 34-39)

Der Diffusor (Ø161 -> Ø220, 2θ = 12°) gewinnt einen Teil des Staudrucks am
Auslass zurueck. **Er beruehrt den Ventilator nicht**: Die Muffe sitzt mit
3 mm Spalt rundum ueber dem Stutzen des Anschlussrings, den Spalt schliesst
eine lose Silikonmanschette. Kein starres Teil darf Diffusor und Ventilator
verbinden (sonst sind die Daempfer ueberbrueckt).

1. **Anschlussring (34) an das Gitter:** Die 6 Schrauben M3 x 8 des
   Schutzgitters (09) heraus, Ring mit dem Flansch auf das Gitter legen
   (Augen ueber den Bohrungen), **6x Zylinderschraube ISO 4762 M3 x 12**
   durch Ring und Gitter in die Einsaetze des Heckstuecks 06B, ueber
   Kreuz handfest (0,5 N·m). Einschraubtiefe 5,0 mm (vorher 4,0 mm), die
   Spitze bleibt 1,2 mm vor dem Sacklochgrund. Gitter und Heckstueck
   bleiben unveraendert.
2. **Diffusor zusammenbauen:** Dichtband 5 x 3 in die Nut am
   Teilungsflansch von 35, Teil 36 mit der Tasche ueber den Zentrierbund
   schieben, **6x Zylinderschraube ISO 4762 M3 x 10** in die Einsaetze von
   35, ueber Kreuz. Innen tastet man an der Teilung nur eine Stufe nach
   aussen (Bohrung 36 +0,2 mm), keine Kante gegen den Strom.
3. **Saettel aufstellen:** je 2 Fuesse (29) in die Sockel von Sattel 37
   (vorn) und 38 (hinten), unter jeden Fuss **3 Unterlegplatten (39)**:
   das ist die Nennhoehe (Achse 169 mm). 0-6 Platten je Fuss = ±3 mm.
   Sattel 37 unter das gerade Stueck (ca. 30 mm hinter der Muffe), Sattel
   38 unter den Kegel ca. 215 mm dahinter (Steg zu Steg 188 mm). Beide
   Laschen zeigen nach hinten. Der Austritt darf bis ca. 60 mm ueber die
   Tischkante ragen; die Laschenenden von Sattel 38 bleiben auf dem Tisch.
4. **Diffusor einlegen**, die Saettel mit Diffusor so an den Ventilator
   schieben, dass zwischen Stutzenende und Muffenschulter **4 mm** axial
   frei sind (Lehre: 4-mm-Inbusschluessel). Der Kegel im kegeligen Bogen
   von Sattel 38 ist der Anschlag nach vorn: Der Diffusor kann hoechstens
   2,9 mm nach vorn rutschen, dann klemmt er im Bogen (weniger als die
   4 mm). Halteband (Kabelbinder 4,8 mm) durch die beiden Schlitze von
   Sattel 38 ueber den Diffusor legen und leicht anziehen.
5. **Ausrichten (nach dem Setzen des Ventilators, mindestens 1 h nach dem
   Aufstellen):** Spalt Stutzen/Muffe rundum mit einem Ø3-Stab oder
   Bohrerschaft (3,0 mm) pruefen - oben, unten, links, rechts muss er
   leicht durchgehen und nirgends klemmen. Hoehe mit Unterlegplatten,
   seitlich durch Verschieben der Saettel. Ziel: Spalt ueberall 2,5-3,5 mm.
6. **Saettel festlegen:** Jeder Sattel hat hinten an beiden Aussenecken
   eine **Lasche mit Langloch Ø4,5** (4 Laschen). Unter jede Lasche so
   viele Unterlegplatten wie unter den Fuss daneben **plus 3** (Fusshoehe
   3 mm), dann wahlweise:
   - **kleine Schraubzwinge** von der Tischkante (die Laschen liegen
     am Rand des Diffusorumrisses, ueber der Backe sind > 100 mm frei; auch wenn der
     Austritt ueber die Kante ragt, reicht die Zwinge an Sattel 38),
   - **Klebepad** (doppelseitig, z. B. Montageklebepad 19 x 19 mm) unter
     dem Unterlegplattenstapel jeder Lasche, oder
   - **Holzschraube Ø4** (z. B. 4 x 20 Halbrundkopf + Scheibe) durch
     Langloch und Unterlegplatten in eine Grundplatte (Holz/Spanplatte),
     2 je Sattel. Das Langloch (10 mm in Laengsrichtung) laesst die axiale
     Lage stellen.
   Ohne Befestigung kippt der leichte Diffusor schon bei ca. 4 N am
   Austritt; befestigt haelt er einen Stoss von 50 N (Berechnungen Kap. 13).
   Nie den Diffusor am Ventilator oder an der Fussplatte festmachen.
7. **Manschette (Rev. 10: Kegelmantel-Abwicklung):** zwei gleiche
   Bogenteile nach der Schablone `docs/pdf/Manschette_Schablone.pdf`
   (1:1, A3 oder zwei A4-Kacheln; 100-mm-Pruefmass nachmessen) aus dem
   Rest der Silikonplatte (1,0 mm, 40 Shore A) schneiden: R innen
   484,5 mm, R aussen 528,3 mm, Breite 43,8 mm, je 31,0 Grad. Ohne
   Drucker mit Schnur und Nagel anzeichnen (Schablone Seite 4). Beide
   Teile so neben die Hautstreifen legen, wie Seite 4 zeigt (dann
   bleiben 9 Hautstreifen). Die gestrichelten Linien (Mitte der
   Kabelbinder) mit Silberstift uebertragen. Die beiden Teile zu einem Ring
   legen, Innenrand (kleiner Radius) = Stutzenseite, die Stoesse 15 mm
   ueberlappen (strichpunktierte Linie) und mit Sil-Poxy verkleben (24 h).
   Der Ring ist ein flacher Kegel: er liegt am Stutzen und an der Muffe
   ohne Falten an. Ring ueber
   Stutzen und Muffe ziehen, **lose als Schlaufe** (ca. 5 mm laenger als der
   Abstand, nicht spannen). Stutzenseite: **loesbarer Kabelbinder 7,6 mm**
   zwischen den Wuelsten des Stutzens; Muffenseite: Kabelbinder 4,8 mm
   (zwei zusammengesteckt, Ø >= 175 mm) zwischen den Wuelsten der Muffe.
   Die Manschette darf den Spalt nicht zuziehen: Schritt 5 danach
   wiederholen.
8. **Abnehmen (werkzeuglos):** loesbaren Kabelbinder am Stutzen oeffnen,
   Manschette vom Stutzen streifen, Diffusor nach hinten abziehen. Der
   Ring bleibt am Gitter; der Ventilator laeuft dann wie Rev. 6.

Der Fingerschutz bleibt das Schutzgitter 09: Es bleibt immer
angeschraubt, auch mit Diffusor.

### 8.1a Variante Plug and Play (Rev. 9, Steuerkasten 40 statt 22 + 28)

Gilt statt der Schritte 24 (Netzteil, 230 V) und 28-Haube. Alle anderen
Schritte (Einsätze, Lochraster, DC/DC, Display, Kanäle, Anstecken,
Not-Aus-Platte) sind gleich; Kasten 40 hat dieselben Maße und Befestigungen.
Schaltplan: `docs/Elektroschema.md` Abschnitt 8.

P1. **Einbau-Stecker (X1):** 6 Stiftkontakte 16 AWG auf je 10 cm Litze
    crimpen: 3 rot (Pin 1–3, +V), 3 schwarz (Pin 4–6, −V). Pinbelegung mit
    dem Netzteilstecker vergleichen. Die Kontakte von hinten in das Gehäuse
    39-01-2066 rasten, dann das Gehäuse von außen in den Ausschnitt der
    Rückwand drücken, bis die Rastohren greifen.
P2. **Verteilung:** Die drei roten Litzen in Hebelklemme K1 (5-fach), von
    dort AWG 14 zum Sicherungshalter F3. Vom Halter weiter in Hebelklemme K2
    (3-fach), daraus AWG 14 zur XT60 (+) und 0,5 mm² über F2 (2 A) zum DC/DC.
    Die drei schwarzen Litzen in K3 (5-fach), daraus AWG 14 zur XT60 (−) und
    0,5 mm² zum DC/DC. Klemmen und Sicherungshalter mit Kabelbindern an den
    Brücken im Boden festlegen. F3 (15 A) erst nach der Sichtprüfung einsetzen.
P3. **Tischnetzteil:** Netzteil frei auf den Tisch hinter oder neben den
    Kasten legen, nicht in den Luftstrahl des Austritts und nicht abdecken.
    Kaltgerätekabel vom Not-Aus-Zwischenstecker (Platte 33) zum Netzteil, den
    Netzteilstecker in X1 stecken, bis er einrastet.
P4. **Prüfung** nach Elektroschema 8.6. Es ist keine Elektrofachkraft nötig,
    weil im Gerät nur 24 V liegen.

### 8.4 Pruefung und Inbetriebnahme

35. **Elektrik pruefen** nach `docs/Elektroschema.md` Abschnitt 6
    (Netzteil auf 230 V, Not-Aus-Zwischenstecker trennt, nach dem
    Wiedereinschalten bleibt der Motor gesperrt). Stufe 1: nur Puls und
    GND am GX16-8; Stufe 2 (Hall, DS18B20, ADXL345 ueber I2C) nutzt die
    uebrigen Pins derselben Buchse (Elektroschema 4.1). Bedienung der
    Weboberflaeche: `firmware/README.md`, "Inbetriebnahme Stufe 1".

> **Den Ventilator nie ohne Einlaufschutz (31/32) oder angeschlossenen
> Kanal betreiben.** Auslassgitter (09) immer montiert.

36. **Inbetriebnahme Stufe 1** (ohne Sensoren; Drehzahl nur aus der
    Gasvorgabe, Bericht 8.5):
    1. **Ohne Laufrad** (Rotoradapter 05 ohne Nabe, oder Motor allein im
       Motoradapter): Not-Aus-Zwischenstecker einschalten, Kasten
       einschalten. Der Motor bleibt still (Wiederanlaufschutz), der
       Regler piept die Armierung. In der Oberflaeche freigeben, Start,
       **wenig Gas (5-10 %)** kurz drehen lassen: Drehrichtung von der
       Einlaufseite im Uhrzeigersinn? Stopp, dann **Not-Aus testen**:
       Pilztaster druecken - alles stromlos; entriegeln - der Motor
       bleibt gesperrt, bis er in der Oberflaeche wieder freigegeben ist.
       Totmann: Handy-Browser schliessen - der Motor faehrt nach 2 s
       herunter.
    2. **Spitzenspiel** mit schmaler Fuehlerlehre an allen 9 Schaufeln,
       Laufrad montiert, Gehaeuse geschlossen, Einlaufschutz ab: **0,50 mm
       geht in der Regel ueberall durch, 1,00 mm nicht** (Rev. 11: nominal
       0,73 mm mit der gemessenen Bohrung 01, kleinstes Spiel statistisch
       0,44 mm). Laufrad von Hand mehrmals drehen: nichts schleift, kein
       Kratzen. Geht 0,50 an einer Stelle nicht durch: Nahtwulst in der
       Bohrung nachschaben, Rundlauf pruefen (Laufrad 03 auf dem Zapfen
       von 05 vor dem Anziehen der 3 Schrauben mittig halten). Die
       **0,20-mm-Lehre muss ueberall durchgehen** (Untergrenze aus dem
       Toleranzbudget, Bericht 24.5: arithmetisch 0,22 mm im Stand),
       sonst nicht in Betrieb nehmen.
    3. **Mit Laufrad, Einlaufschutz (31/32) und Auslassgitter (09):**
       Geraet hinter eine Abdeckung (Plexiglas/Holzplatte seitlich der
       Rotorebene), **niemand in der Rotorebene**, alle Anwesenden mit
       **Schutzbrille**.
    4. **Drehzahl in Stufen steigern** (Gas 20 / 35 / 50 / 60 / 70 %, je
       1 min). Drehzahl ueber die Tonfrequenz der Schaufeln bestimmen:
       Handy-App (Spektrum), Spitze f ablesen, **n = f / 9 * 60** (9
       Rotorschaufeln), z. B. 825 Hz -> 5500 1/min; oder optischer
       Drehzahlmesser mit Reflexmarke auf dem Spinner. Bei 5500 1/min
       ist das Gas auf `gas_max_normal` begrenzt; Wert aus der Messung
       mit der Rechnung vergleichen (Viewer, Tab "Simulation").
       Ungewoehnliche Geraeusche oder Vibrationen: sofort Stopp.
    5. **Temperatur:** nach 10 min bei Nenndrehzahl abschalten und
       **sofort** mit IR-Thermometer am Motoradapter (07) messen (bei
       PETG schwarz/matt messen oder Klebeband als Messfleck). **Ueber
       60 °C: Motoradapter aus ASA oder SLS-PA12 nachfertigen**
       (Druckempfehlungen, Teil 07). Auch Netzteilgehaeuse und Luft am
       ESP32 pruefen.
    6. **Einmal kurz 1,2-fache Nenndrehzahl** (6600 1/min, Pruefmodus mit
       zweiter Bestaetigung in der Oberflaeche), nur hinter der Abdeckung
       und mit Sicherheitsabstand, ca. 30 s. Danach alles kontrollieren:
       Schaufeln und Nabe (Risse, Sitz), Spitzenspiel (Schritt 2),
       Schrauben, Kupplung/Einlaufschutz, Daempfer.
37. **Klopftest (ohne Motorlauf):** ADXL345 (Stufe 2; in Stufe 1 ein Handy mit Beschleunigungs-App auf dem Statorstueck 06A) auslesen,
    gegen das Statorstueck 06A klopfen (quer, senkrecht, axial) und das
    Spektrum ansehen. Die Starrkoerper-Eigenfrequenzen des Ventilators auf
    den Daempfern muessen unter 30 Hz liegen (Bericht Abschnitt 16).
    Liegen sie hoeher, ist das 68D-Material steifer als angenommen:
    Daempfer mit duennerer Wand (`params.DAMPER["t"]`) nachdrucken.
37a. **Austrittsdiffusor messen (Rev. 7):** am Windkanal bei gleicher
    Drehzahl (Gasvorgabe fest, z. B. Nenndrehzahl) die **Geschwindigkeit
    in der Messstrecke** (Prandtlrohr/Anemometer) oder den Volumenstrom
    messen, **einmal ohne und einmal mit Diffusor** (Abnehmen Schritt 8 in
    8.3b, Anschlussring bleibt dran). Erwartung (Windkanal-Modell):
    v_Mess ca. 28,8 m/s ohne, 31,4 m/s mit Diffusor (η_D 0,70); bei
    η_D = 0 nur 29,7 m/s. Den Rueckgewinnungsgrad aus dem Anstieg
    zurueckrechnen (Berechnungen Kap. 13, Tabelle Betriebspunkte) und in
    `P.AUSTRITTSDIFFUSOR["eta"]` eintragen. Vor und nach dem Lauf den Spalt
    Stutzen/Muffe pruefen (8.3b Schritt 5) und den Klopftest (37) mit
    angelegter Manschette wiederholen: die Eigenfrequenzen duerfen sich
    nicht merklich aendern.
38. **Stufe 2 (Messtechnik, spaeter):** DS18B20 im Motoradapter
    (Schritt 8a) dauernd mitschreiben, Abschaltung bei 60 °C; beim
    Hochlauf die Schwingbeschleunigung (ADXL345) ueber der Drehzahl
    aufzeichnen - ein Maximum beim Durchfahren einer Eigenfrequenz darf es
    nur unterhalb von ca. 1800 1/min (30 Hz) geben
    (`docs/Steuerung-Inbetriebnahme.md`).
39. Erst nach erfolgreichem, vibrationsarmem Probelauf fuer den
    Betrieb freigeben; Kennlinienmessung nach Bericht Abschnitt 13,
    Vergleich mit der Rechnung im Viewer (Tab "Simulation", CSV-Import).

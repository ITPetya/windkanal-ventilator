# Klärungsliste

Stand 14.12.2026, Rev. 10 (mit Nachtrag: Dichtnut-Variante, Hall-Magnet, SLS-Übersicht). Was noch gemessen, entschieden oder geliefert werden muss, und welche Teile daran hängen.

Rev. 10 hat die Messwerte vom 14.12.2026 eingearbeitet (Auslegungsbericht Abschnitt 21). Erledigte Punkte stehen
unten in Abschnitt G. Freigegebene Teile waren davon nicht betroffen.

## A. Messen am Motor (BULLET 4108-320)

| Nr | Was | Wie | Annahme jetzt | Betrifft |
|---|---|---|---|---|
| A3 | Axiale Lage von Flash-Anschluss und Reverse-Schalter am Mantel des Reglerteils (Winkel sind gemessen: 90 / 190 Grad im Uhrzeigersinn von den Kabeln) und ihr Überstand über Ø47 | Messschieber: Abstand von der Grundplatte bis Mitte Anschluss/Schalter; Überstand über den Mantel | ganze Höhe des Reglerteils (0–17 mm), Überstand 1 mm | nur Zugang und Freigang zum Magnetring von 05 (1,5 mm radial), keine Formänderung. Bitte bestätigen: Die Kabel treten an der Unterseite axial aus, mittig zwischen zwei Befestigungslöchern (so gedeutet) |

## B. Kaufteile im Steuerkasten

| Nr | Was | Wie | Betrifft |
|---|---|---|---|
| B1 | C14 im Prüfteil 30 (jetzt Platte 15): welches Feld (1,5 / 2,0 / 2,5 mm) rastet sauber, passt der Ausschnitt 47,2 x 27,5 | Prüfteil drucken, einsetzen, Spiel und Rastung beurteilen. **17.12.2026:** in 30 rastete kein Feld, Prüfteil 30B (Platte 23) mit 0,8 / 1,0 / 1,2 mm drucken | 22 Steuerkasten  **GEKLÄRT 20.12.2026: Prüfteil 30B, Feld 3 (1,2 mm) rastet; `INLET["panel_t"]` = 1,2 mm** |
| B5a | Lage und Größe des ESP32-Moduls auf der Platine 40 x 60 (Modell: ESP32-DevKitC 54,4 x 27,9 mittig zwischen den Löchern) und Höhe der USB-Buchse | Messschieber: Abstand Modulrand zur langen Platinenkante, Modul über der Platine | USB-Öffnung in 22 und 40 (jetzt 16 x 10 mm mit Reserve) **ENTFÄLLT 20.12.2026: Öffnung auf 24 x 16 mm vergrößert** |
| B6a | DC/DC: Bauteilhöhe über der Platinenunterseite | Messschieber | Freiraum (ANNAHME 15 mm, darüber viel Platz) |
| B8 | Rev. 11 Inselprüfung: 22 und 40 haben je 2 kleine Inseln (9 mm², 3 x 3 mm) in 11,5 mm Druckhöhe an zwei Kastenecken (Teilkoordinaten x 315 / z 287 und x 89 / z 55) | im Slicer an der Stelle ansehen; ggf. Stütze malen oder Form anpassen (vor der Freigabe von 22/40) | 22, 40 |

## C. Display

| Nr | Was | Betrifft |
|---|---|---|
| C2a | Querabstand der Befestigungslöcher (Mitte–Mitte) | 23 Kastendeckel (Pfosten), ANNAHME 55 mm |
| C2b | Platinenlänge nachmessen: gemessen 118 mm, auf dem Foto sitzen die Löcher aber nahe am Rand (eher 108 mm bei 102 mm Lochabstand) | 23 (nur Hülle, 118 bleibt als Reserve) |
| C2c | Glas außen L x B und Höhe über der Platine (Pfosten Ø5,8 auf 102 brauchen Glas ≤ 95,6 mm lang) | 23, ANNAHME 95,5 x 62 / 4,5 mm |
| C4 | IPS oder TN | nur Information: mit 18 Grad Neigung reicht beides |
| C7 | Rev. 11 Inselprüfung: Rampe am Displayfeld des Kastendeckels 23 ist 40° (`DISPLAY["ramp_deg"]`) und damit beim Druck ein Überhang flacher als 45° (Spannweite 26 mm) | entscheiden: Rampe 45° (Displayfeld etwas größer) oder Stützen am Displayfeld malen | 23 |

## D. Entscheidungen und Lieferungen

| Nr | Was | Betrifft |
|---|---|---|
| D1 | Hand-Auslass (Diffusor) mit Flansch nach FLANGE_DIFFUSOR | 14 Klemmring Diffusor, 16 Aderkrone Diffusor |
| D2 | **Erledigt (Rev. 11): Laufrad einteilig.** Prüfstück 13 (SLS PA12, Xometry): seitliches Spiel gesamt Nut 1/2/3 am geschlossenen Ende 0,10/0,15/0,18, am offenen Ende 0,33/0,40/0,38 mm (Streuung ±0,1 mm, Nut trichterförmig, Fuß kippelt); die Plattform lässt sich am offenen Ende mit viel Kraft 1,2–1,3 mm herausziehen (Nutlippen verformen sich), die Fliehkraft (ca. 80 N je Schaufel) übersteigt das, das Spitzenspiel 0,75 mm wäre aufgebraucht. Entscheidung: Nabe und Schaufeln als ein SLS-Teil, **03 Laufrad** (neu), 04 entfällt, 12/13 bleiben als Lehre (Bericht 24, Berechnungen Kap. 18). | 03 Laufrad (SLS) |
| D3 | **Erledigt (Rev. 11): 2 gleiche Magnete Ø2 x 2 gegenüber im Rotoradapter 05**, Taschen Ø2,0 x 2,2 mm im CAD (nach dem Druck mit 2,05 aufreiben, Wand zum Ring 1,0 mm). Polung: beide mit demselben Pol nach außen (Südpol zum Sensor), unipolarer Hall-Sensor (DRV5023), **2 Impulse pro Umdrehung**. Hinweis für die Firmware: Impulse pro Umdrehung = 2, einstellbar halten (`HALL_MAGNET["impulse_je_u"]`). Montageanleitung Schritt 13, Bericht 22.2. Das Laufrad 03 hat keine Magnettaschen. | 05 Rotoradapter, Firmware (Einstellwert) |
| D4 | Klopftest am montierten Ventilator | 18 Dämpfer |
| D5 | Containmentblech: Material (S235JR geölt/lackiert oder verzinkt) | H1 |
| D6 | Handteile Einlauf, Kammer, Düse neu als Volumenkörper (STEP und STL aus dem Bauteil, nicht aus der Zeichnung) exportieren; Messstrecke, Auslass, Versuchskammer zeichnen | Windkanal |
| D7 | Fußplatte 21 und Prüfteil 30 als gedruckt bestätigen | Bauteilstatus |
| D8 | **Erledigt (Rev. 11): Einschraubtiefe 7,0 mm bestätigt** (ISO 4762 M3 x 16, 2,3 d, 1 mm Reserve zum 8-mm-Gewindegrund; Senkung 6,0 mm). | 05 Rotoradapter |
| D9 | **Erledigt (Rev. 11): akzeptiert.** Flash-Anschluss und Reverse-Schalter sind nur bei zerlegtem Ventilator zugänglich (Laufrad ab); nichts wird verklebt, damit das Zerlegen möglich bleibt. | 05, 07 |
| D10 | Dichtnut mit 45-Grad-Dach (Variante, `varianten/dichtnut_dach/`): für die eigene Aderkrone 16 (noch nicht gedruckt) übernehmen? Gestutztes Dach, Brücke 3,5 statt 5,5 mm, dichtet (Bericht 22.1). Teil 01 bleibt freigegeben mit flacher Nut. | 16 Aderkrone Diffusor |
| D12 | **Erledigt (Rev. 11): Spitzendurchmesser 148,45 mm** aus der gemessenen Bohrung 01 auf Rotorhöhe (149,8 / 150,0 / 149,9 mm je 60 Grad, Mittel 149,90, Ovalität 0,23 mm aus dem Fit; Soll im CAD 150,15). Budget mit Ovalität, Achslage 0,15, Messunsicherheit, SLS ±0,1 am Spitzenradius, Rundlauf (Kranz 0,05, Zapfen 05 in Bohrung 03 0,10, Welle 0,025) und Kriechen 0,06: nominal **0,725 mm**, kleinstes Spiel statistisch **0,44 mm**, arithmetisch 0,16 mm (Durchgehen 0,14). 148,50 verfehlt das Ziel (RSS 0,42). Nahtwulst in 01 abschaben ist Pflicht (sonst arithmetisch −0,04 mm). Schrumpfvorhalt für künftige Drucke der Kanalbohrung 0,25 statt 0,15 mm (Bericht 24.5, D13). | 03 Laufrad, 01 |
| D13 | **Erledigt (Rev. 11): 06B mit Schrumpfvorhalt 0,25 mm** (`STATOR_TEILUNG["bore_comp_b"]` = `FDM_BORE_COMP_KUENFTIG`). 06A (Platte 16) und Schutzgitter 09 bleiben bei 0,15: Stufe 06A→06B 0,05 mm nach außen (Rückwärtsstufe), 06B→09 0,05 mm nach innen; beide klein gegen die Grenzschicht (Berechnungen Kap. 17). `FDM_BORE_COMP` bleibt 0,15 für die freigegebenen Teile. | 06B |
| D14 | Neue Schichtprüfung (Prüfskript 1c) meldet bei Teilen in Bearbeitung Brücken über 8 mm, die die Inselprüfung durchließ: **18 Dämpferelement** (Polsterplatte oben, waagerechte Unterseite, freie Weite 4,6 mm ≈ 9 mm Brücke in TPU), **22/40 Steuerkasten** (17 Stellen, größte freie Weite 23,7 mm in 40 mm Höhe), **23 Kastendeckel** (10,5 mm), **28 Berührungsschutz** (10,0 mm). Teile nicht geändert; vor der jeweiligen Freigabe ansehen (Schnittbilder `out/schnitte/`). Gedruckt/freigegeben und nur gemeldet: 21 und 33 (Taschen Ø10,2 von unten, Brücke 10,2 mm, so gedruckt). | 18, 22, 23, 28, 40 |
| D11 | Rev. 11: 06 geteilt in 06A/06B (stützfrei). Zentrierung über die eingelegte Hülse 06D in beiden Naben (beide Fügeflächen liegen auf dem Bett, ein angeformter Bund geht nicht); am Mantel Dichtring + 6 Schraubenaugen statt Vollflansch, Masse 06A + 06B wie bisher 06. Der Motorsitz liegt vorn in der Nabe und damit in 06A, nicht im Heckstück. So freigeben (Platte neu) oder Änderung? | 06A, 06B, 06D |

## E. Was fehlt bis zur SLS-Bestellung 03 / 05

| Teil | Stand | Fehlt noch | Wer / wie |
|---|---|---|---|
| 12 / 13 Prüfstücke | geliefert und geprüft (D2) | nichts; bleiben als Lehre (Ergebnis: Schwalbenschwanz in SLS PA12 ungeeignet) | – |
| 03 Laufrad (Rev. 11, einteilig) | bestellbereit: Spitzendurchmesser 148,45 (D12), STEP und Bestellnotiz in `bestellung_sls/` | Freigabe; Sofortangebot mit der STEP-Datei (Bauraum > 150 mm, Xometry SLS ca. 330 x 330 mm) | Nutzer |
| 05 Rotoradapter | bestellbereit: D3 (Taschen Ø2,0 x 2,2), D8 (7,0 mm), D9 (akzeptiert) umgesetzt; STEP und Bestellnotiz in `bestellung_sls/` | Freigabe; Angebot zusammen mit 03 | Nutzer |
| alle | `generate_all.py`, Prüfskript ohne Fehler | Freigabe (`scripts/druckfreigabe.py`), Angebot PA12 nach ISO 2768-f, kein Vapor Smoothing; Bauraum 05 <= 100 mm, 03 <= 330 mm (geprüft) | |

Reihenfolge: D3, D8, D9, D12 entschieden (Rev. 11) -> 03, 05 erzeugt und geprüft -> freigeben -> bestellen.

## F. Wer was danach macht

- A3, B5a, B6a, C2a–C2c: Werte eintragen (`params/parameters.py`), `python scripts/generate_all.py`; danach Freigabe von 07, 22 (bzw. 40), 23, 28 und Bestellung SLS 03, 05.
- B1: nach dem Druck von Platte 15 `INLET["panel_t"]` setzen.
- SLS 03, 05: freigeben und bestellen (`bestellung_sls/BESTELLNOTIZ.md`); beim Wareneingang Spitzendurchmesser 03, Bohrung 03 und Zapfen 05 messen.
- Firmware: Drehzahl aus dem Hall-Sensor mit Impulse pro Umdrehung = 2 (einstellbar, D3).

## G. Erledigt (Rev. 10, gemessen 14.12.2026)

| Nr | Ergebnis | Folge |
|---|---|---|
| A1 | Gewindetiefe Glockenstirn 8 mm | 05: ISO 4762 M3 x 16, Einschraubtiefe 7,0 mm, Senkung 6,0 mm tief |
| A2 | Gewindetiefe Grundplatte 4 mm | 07: M3 x 12 bleibt, 3,0 mm Einschraubtiefe; keine Formänderung |
| A3 | Flash 90 Grad, Reverse 190 Grad im Uhrzeigersinn von den Kabeln, am Mantel | Modell 315 / 215 Grad; Zugang vor dem Einbau (Montageanleitung Schritt 5) |
| A4 | Reglerteil ca. 17 mm | nur Freigang (Glocke endet 17,5 mm vor der Grundplatte), keine Formänderung |
| B2 | C14: Körper 18,5 mm, mit Flachsteckern und Leitungen 30 mm | 18 mm Platz bis zur Haube 28, Haube unverändert |
| B3 | XT60: Lochabstand 25 mm, Ausschnitt mind. 19 x 12 mm | 22, 40 |
| B4 | Rundstecker ist **GX16-8**: Ø16,5, Abflachung 14,5, Wand max. 4,0 mm | D-Loch in 22, 40; alle Bezeichnungen GX12 -> GX16 |
| B5 | ESP32 auf Lochrasterplatine 40 x 60, Löcher 34 x 54, USB an der 40-mm-Seite | 4 Abstandshalter M3, Wannenstecker 2 x 7 gewinkelt an der inneren Kante |
| B6 | DC/DC 24 x 43, Ausleger 56, Löcher 47 | 2 Augen mit Einsatz M3 |
| B7 | keine separate Lochrasterplatine | Lochraster entfällt als eigenes Teil |
| C1 | Foto der Rückseite: Stiftleiste 1 x 14, Touch-Controller XPT2046, SD-Halter | Elektroschema X5 |
| C2 | Platine 118 x 62, Löcher Ø3,2 (M3), Längsabstand 102 bestätigt | Pfosten M3, Display um 18 Grad geneigt |
| C3 | Löcher Ø3,2 | Pfosten für M3 statt M2,5 |
| C5 | 14 Pins, keine eigene RGB-LED | Flachbandkabel 14-pol. |
| C6 | Transistor Q1 für die Hintergrundbeleuchtung auf dem Modul (Foto) | kein MOSFET auf der ESP32-Platine nötig (Software prüft) |
| – | Manschette Austrittsdiffusor (Nachtrag): Kegelmantel-Abwicklung statt geradem Streifen | Schablone `docs/pdf/Manschette_Schablone.pdf` |

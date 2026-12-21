# Bauteilstatus

> Projekt Windkanal (Turbine, Windkanal, Messeinrichtung, Adapter). Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Jedes Bauteil hat genau einen Status:

| Status | Bedeutung |
|---|---|
| **konzept** | Idee oder Platzhalter, noch nicht als fertiges CAD vorhanden |
| **konstruiert** | CAD fertig, hängt aber noch an einer Messung, einem Kaufteil oder einer Entscheidung |
| **freigegeben** | fertig, wird nicht mehr angepasst; liegt in `druckfreigabe/` (Druckteile) |
| **gedruckt** | gefertigt (Datum, wer, Material) |
| **zurückgezogen** | Freigabe aufgehoben, nicht drucken; Dateien unter `druckfreigabe/_zurueckgezogen/` (Rev. 11) |

Regel: Ein Teil wird **freigegeben**, indem es in `druckfreigabe/Platte_N/` aufgenommen wird
(`scripts/druckfreigabe.py`). Danach wird an diesem Teil nichts mehr ohne ausdrückliche
Rückfrage geändert; nötige Änderungen werden eine neue Teilnummer oder Revision.
Gedruckte Platten heißen `Platte_NN_gedruckt/` (zweistellig, damit sie richtig sortiert sind) (Inhalt bleibt zum Nachdrucken).
Nach dem Druck hier auf **gedruckt** setzen.

Stand: 15.12.2026, Rev. 11 (Stator-Heckmodul 06 geteilt in 06A/06B, stützfrei; Inselprüfung aller FDM-Teile)
Offene Punkte mit Messanleitung: `docs/Klaerungsliste.md`

## Turbine (Ventilator, Steuerung)

| Nr | Bauteil | Status | Platte / Bemerkung |
|---|---|---|---|
| 01 | Einlaufmodul | gedruckt | Platte 10, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 02 | Spinner | gedruckt | Platte 12, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 03 | Laufrad (SLS, Rev. 11 einteilig: Nabe + 9 Schaufeln) | bestellt | SLS PA12 **bestellt bei PCBWay (Auftrag C-5C2W1134123A)**, Material und Stückzahl noch eintragen; JLC3DP (3301PA, je 2 Stück) war nur angefragt, nie bestellt (Korrektur 21.12.2026); Xometry-Bestellung vom 16.12. storniert; eingefroren: keine Änderungen mehr; freigegeben 16.12.2026 zur Bestellung: Spitzendurchmesser 148,45 mm (Nutzerentscheidung, D12), STEP in `bestellung_sls/`; Prüfung: ein Volumenkörper, eine Hülle (kein eingeschlossenes Pulver), Achsschnitt ohne Wand < 1,5 mm. Nahtwulst in 01 abschaben ist Pflicht | ersetzt Nabe 03 und Schaufeln 04 (Befund Prüfstück 13, Klärungsliste D2); Spitzendurchmesser 148,45 aus der gemessenen Bohrung 01 (D12); STEP und Bestellnotiz in `bestellung_sls/`; nicht freigegeben, nicht bestellt |
| 04 | Schaufel Rotor x 9 (SLS) | entfällt | Rev. 11: im Laufrad 03 aufgegangen |
| 05 | Rotoradapter (SLS) | bestellt | Rev. 13b 21.12.2026: Kühlkanäle 0,75 mm nach vorn (Restwand 1,0 statt 0,25 mm, Rückfrage des Fertigers PCBWay, Auftrag C-5C2W1134123A); SLS PA12 **bestellt bei PCBWay (Auftrag C-5C2W1134123A)**, Material und Stückzahl noch eintragen; JLC3DP (3301PA, je 2 Stück) war nur angefragt, nie bestellt (Korrektur 21.12.2026); Xometry-Bestellung vom 16.12. storniert; eingefroren: keine Änderungen mehr; freigegeben 16.12.2026 zur Bestellung: 2 Magnettaschen Ø2,0 x 2,2 (D3), Einschraubtiefe 7,0 mm (D8), STEP in `bestellung_sls/`; Prüfung wie 03 | ISO 4762 M3 x 16 mit 7,0 mm Einschraubtiefe (D8 bestätigt, Senkung 6,0 mm); Rev. 11: 2 Magnettaschen Ø2,0 x 2,2 gegenüber (D3), Zugang Flash/Reverse nur zerlegt (D9); STEP und Bestellnotiz in `bestellung_sls/`; nicht freigegeben, nicht bestellt |
| 06 | Stator-Heckmodul (bis Rev. 10) | zurückgezogen | Platte 11 (zurückgezogen), freigegeben 14.12.2026, **Freigabe am 15.12.2026 zurückgezogen, nicht gedruckt** (Nabe und Leitschaufel-Unterkanten brauchten Stützen); Dateien unter `druckfreigabe/_zurueckgezogen/Platte_11/`. Ersetzt durch 06A-06D |
| 06A | Statorstück (Rev. 11) | gedruckt | Platte 16, freigegeben 15.12.2026 (kein offener Messwert; Insel- und Überhangprüfung ohne Fundstelle); Vorderflansch, Mantel, Leitrad, vorderer Nabenteil mit Motorsitz, vordere Ständeraugen, ADXL-Sockel; Druck Trennfläche unten, ohne Stützen (Inselprüfung 0 Fundstellen) |
| 06B | Heckstück (Rev. 11) | gedruckt | gedruckt 20.12.2026 (gemeldet); Platte 18, freigegeben 16.12.2026 nach Überarbeitung (Platte 17 zurückgezogen): Stützkegel ohne Hohlraum, Kabelstrebe mit Rippe ab Bett; eigene Prüfung mit Längs- und Querschnitten, eine Hülle |
| 06D | Zentrierhülse Nabe (Rev. 11) | gedruckt | Platte 16, freigegeben 15.12.2026 (kein offener Messwert; Insel- und Überhangprüfung ohne Fundstelle); in den Senkungen beider Naben |
| 07 | Motoradapter (Rev. 12) | gedruckt | gedruckt 20.12.2026 (Platte 22); **Platte 22, freigegeben 20.12.2026: Augen 8 statt 3 mm** (Platz für die umgelöteten Motorkabel, Nutzerversuch 5 mm), Motorschrauben M3 x 16 mit 1-mm-Senkung (greift 3 mm); Motor, Rotoradapter und Laufrad sitzen real 5 mm weiter vorn als im Achsplan (Spitzen bleiben im Zylinder von 01 und im Containment); Hall-Sensor braucht einen neuen Halter (Spalt Mantel/Statornabe jetzt 6,5 mm). Rev. 10 wurde auf Platte 19 gedruckt und ist ersetzt |
| 08 | Heckkegel | gedruckt | Platte 12, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 09 | Schutzgitter | gedruckt | PLA |
| 10 | Prüfring Gehäusebohrung | gedruckt | vermessen, Schrumpfvorhalt +0,15 mm umgesetzt |
| 11 | Prüfstück Flansch | gedruckt | Platte 8 |
| 12 | Prüfstück Schaufelfuß (SLS) | freigegeben | geliefert, geprüft; Lehre (Klärungsliste D2) |
| 13 | Prüfstück Nabensegment (SLS) | freigegeben | geliefert, geprüft; Lehre: Schwalbenschwanz in SLS PA12 ungeeignet (D2) |
| 14 | Klemmring Diffusor | gedruckt | gedruckt 20.12.2026 (gemeldet); Platte 19, freigegeben 16.12.2026: der handgezeichnete Auslass passt sich an (Nutzerentscheidung); Gegenflansch Innen Ø150, außen Ø190, 8 x Ø3,4 auf LK 172, 6 mm, plan |
| 15 | Klemmring Ventilator | gedruckt | Platte 13, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 16 | Aderkrone Diffusor (TPU) | gedruckt | gedruckt 20.12.2026 (gemeldet); Platte 21 (ab 19.12.2026 allein auf der Platte), freigegeben 16.12.2026 mit flacher Dichtnut (D10: Dachvariante nicht übernommen, ihr Ringdach bliebe eine Brücke); Nut mit PLA-Stütze drucken; Auslass passt sich an; **Rev. 11c 19.12.2026: Adern entfallen** (Nutzerentscheidung: tragen laut Auslegung nichts, zwei Fehldrucke), Krone = Flansch + Bund, 11 mm hoch |
| 17 | Aderkrone Ventilator (TPU) | gedruckt | gedruckt 20.12.2026 (gemeldet); Platte 20 (vorher 14; ab 19.12.2026 allein auf der Platte, nach zwei Fehldrucken oben an den Adern: Mindestschichtzeit, Z-Hop), freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung); **Rev. 11c 19.12.2026: Adern entfallen** (Nutzerentscheidung: tragen laut Auslegung nichts, zwei Fehldrucke), Krone = Flansch + Bund, 11 mm hoch |
| 18 | Dämpferelement x 4 (TPU) | ersetzt | **20.12.2026 ersetzt durch 18P/18K:** unter Dauerlast nach 1 bis 2 h stark eingefedert und gekrochen (Auslegungsfehler: 4 MPa Biegespannung dauernd, Steifigkeit zu hoch angesetzt); vorher: gedruckt 20.12.2026 (gemeldet); Platte 25 (bis 18.12.2026 Platte 21), freigegeben 16.12.2026 als Erstausführung (Wand 1,6 mm); **Rev. 11a 18.12.2026: Druck auf der Seite (Ringebenen waagerecht), PLA-Stütze nur in den Spalten zwischen den Ringen, Geometrie unverändert**; Klopftest am Aufbau (Spitzen unter 30 Hz) entscheidet über einen Nachdruck mit 1,2 mm |
| 18P | Dämpferpuck x 4 (TPU) | freigegeben | Platte 27, freigegeben 20.12.2026 (Rev. 13): Zylinder Ø30 x 40 auf Druck, Gyroid-Infill (Start 15 %), Steifigkeit per Belastungstest mit 1 kg einstellen; Muster TPU-Druckerfüße |
| 18K | Dämpferkappe x 8 (PETG) | freigegeben | Platte 26, freigegeben 20.12.2026 (Rev. 13): Becher für 18P, je 1 M3 x 6 in die vorhandenen Einsätze von 20 und 21; Gesamthöhe 50 wie 18 |
| 19 | Zentrierlehre | gedruckt | Platte 8 |
| 20 | Ventilatorträger | gedruckt | Platte 1, gedruckt bis 14.12.2026 |
| 21 | Fußplatte | gedruckt | Platte 15 |
| 22 | Steuerkasten | freigegeben | Rev. 13a (20.12.2026): Überhänge entfernt (Deckelblöcke 45°, Rastarm-Schlitz und Griffmulde 45°, Taschen C14/XT60 45°, USB-Spitzdach); **Platte 28, freigegeben 20.12.2026 (Rev. 13):** USB-Öffnung auf 24 x 16 mm vergrößert statt B5a zu messen; C14-Feld 1,2 mm; Rev. 10: GX16-8 (D-Loch), XT60 25 mm, ESP32-Platine 40 x 60 auf 4 Abstandshaltern M3, DC/DC auf 2 Augen M3 (47); B1 geklärt 20.12.2026 (C14-Wand 1,2 mm, Modell neu erzeugt); wartet nur noch auf B5a (Lage ESP32-Modul, USB-Öffnung) |
| 23 | Kastendeckel | konstruiert | Rev. 10: Display 4.0 TFT SPI 18 Grad zum Bediener geneigt, versenkt mit Rampe, 4 Pfosten M3, Flachkabel 14-pol.; wartet auf Querabstand der Löcher (C2a, ANNAHME 55) und Glasmaß (C2c); noch nicht gedruckt |
| 23A | Kastendeckel ohne Display | freigegeben | Platte 29, freigegeben 20.12.2026 (Rev. 13): geschlossene Platte mit vollen Rippen, für den Betrieb über die Weboberfläche; 23 (mit Display) folgt nach C2a/C2c |
| 25 | Kabelkanal x 4 | gedruckt | PLA |
| 26 | Kabelkanal-Deckel x 4 | gedruckt | PLA |
| 27 | Zugentlastung x 2 | gedruckt | Platte 13, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 28 | Berührungsschutz 230 V | freigegeben | Rev. 13a: Laschen mit 45-Grad-Rippen; **Platte 26 (mit 18K), freigegeben 20.12.2026 (Rev. 13);** Rev. 10: C14-Bautiefe gemessen (30 mm mit Leitungen), passt unverändert (18 mm frei bis zur Haubenwand); Freigabe mit 22 |
| 29 | Fuß x 16 (TPU) | gedruckt | gedruckt 20.12.2026 (gemeldet); Platte 24 (vorher 9, dann 20), ab 19.12.2026 eigene Platte mit Brim 5 mm, weil die Füße auf Platte 20 verrutscht sind |
| 30 | Prüfteil C14-Ausschnitt | gedruckt | Platte 15, zuerst drucken (Steuerkasten hängt daran) |
| 30B | Prüfteil C14 dünn | gedruckt | gedruckt 20.12.2026 (Platte 22); Platte 22 (vorher 23), freigegeben 17.12.2026: Felder 0,8 / 1,0 / 1,2 mm (1/2/3 Punkte), weil in 30 kein Feld gerastet hat; das passende Feld wird `INLET["panel_t"]` für 22 **Ergebnis: Feld 3 (1,2 mm) rastet** |
| 31 | Einlaufdüse (Einlaufschutz) | gedruckt | Platte 7, gedruckt bis 14.12.2026 |
| 32 | Einlaufgitter | gedruckt | PLA |
| 33 | Not-Aus-Platte | gedruckt | Platte 1, gedruckt bis 14.12.2026 |
| 34 | Anschlussring | gedruckt | Platte 6 |
| 35 | Austrittsdiffusor vorn | gedruckt | Platte 3, gedruckt bis 14.12.2026 |
| 36 | Austrittsdiffusor hinten | gedruckt | Platte 4, gedruckt bis 14.12.2026 |
| 37 | Diffusorsattel vorn | gedruckt | Platte 5, gedruckt bis 14.12.2026 |
| 38 | Diffusorsattel hinten | gedruckt | Platte 5, gedruckt bis 14.12.2026 |
| 39 | Unterlegplatte x 48 | gedruckt | 48 von 48 gedruckt (Platten 5, 6, 8) |
| 40 | Steuerkasten 24 V (Variante Plug and Play, Rev. 9) | zurückgestellt | 20.12.2026: nicht benötigt, 230-V-Variante 22 + 28 gewählt (C14 gekauft); statt 22 + 28 bei externem Tischnetzteil GST280A24; Rev. 10 wie 22 (GX16-8, XT60, ESP32-Platine, DC/DC); wartet auf Kaufteilmaße Einbau-Stecker Mini-Fit Jr. 39-01-2066 (Ausschnitt, Wanddicke) und B5a |
| 41 | Warnschild Berstgefahr (Rev. 9) | gedruckt | gedruckt 20.12.2026 (Platte 22); Platte 22 (mit 30B und 07), freigegeben 17.12.2026: zweifarbig mit AMS (gelb bis 1,0 mm, darüber schwarz per Höhenbereich), flach, Rückseite unten; mit VHB auf H1 in der Rotorebene. Aufkleber-Vorlage `docs/pdf/Warnschild_Berstgefahr.pdf` bleibt als Alternative |
| 42-44 | Halter Schutzkontakte | konzept | `docs/Konzept_Schutzkontakte.md`, noch nicht konstruiert |
| H1 | Containmentblech, 2 Halbschalen (Handkonstruktion) | freigegeben | `konstruktion-hand/Containmentblech.stp`, Blech 1,0 mm S235JR oder verzinkt, Zuschnitt je 281,9 x 109 mm, Laschen beim Einbau seitlich (STEP um -90° um die Achse gedreht), nach hinten gegen den Stützkegel; Teilfuge nachgewiesen (Berechnungen Kap. 7). Vorhandenes Blech 530 x 110 reicht nur für eine Halbschale. Wünsche Nr. 12-14 in `AENDERUNGSWUENSCHE.md` |

## Varianten für die Veröffentlichung (`varianten/`, Rev. 10 Nachtrag)

| Variante | Status | Bemerkung |
|---|---|---|
| Dichtnut mit 45-Grad-Dach für 01 (vorn) und 16 | konstruiert | stützfrei druckbar; 01 Spitzdach, 16 gestutzt (Flansch 3 mm); Dichtwirkung Bericht 22.1; nicht in `druckfreigabe/` |

## Adapter für gekaufte Antriebe (`adapter/`, Rev. 9)

| Preset | Status | Bemerkung |
|---|---|---|
| DN100, DN125, DN150 (Lüftungsrohr, Rohrventilator) | konstruiert | Stutzen nach DIN EN 1506 (Einsteckende d1); vor dem Druck am eigenen Rohr/Ventilator prüfen |
| EDF 70, 80, 90, 120 mm | konstruiert | Gehäuse-Ø je Hersteller verschieden: **messen**, `antrieb_d` anpassen |
| PC-Lüfter 120, 140 mm | konstruiert | Lochbild 105 / 124,5 mm |

## Windkanal (Handkonstruktion, `konstruktion-hand/`)

| Abschnitt | Status | Bemerkung |
|---|---|---|
| Einlauf | konzept | STL ist noch kein Volumenkörper, neu exportieren |
| Beruhigungskammer | konzept | wie Einlauf |
| Düse | konzept | wie Einlauf |
| Messstrecke | konzept | nach `messeinrichtung/docs/Anforderungen_Messstrecke.md` |
| Versuchskammer | konzept | Alternative zur Messstrecke |
| Auslass / Diffusor | konzept | Flansch zum Ventilator nach `FLANGE_DIFFUSOR` |

## Messeinrichtung (Branch `messeinrichtung`)

| Nr | Bauteil | Status | Bemerkung |
|---|---|---|---|
| 101 bis 125 | alle Druckteile (Etappe M1) | konstruiert | Referenz für die Hand-Messstrecke, wartet auf deren Zeichnung und auf Kaufteile |
| 123 | Fangsicherung | konzept | wird eigenes Zwischenteil (Fanggitter) für Messstrecke und Versuchskammer |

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
Gedruckte Platten heißen `Platte_N_gedruckt/` (Inhalt bleibt zum Nachdrucken).
Nach dem Druck hier auf **gedruckt** setzen.

Stand: 15.12.2026, Rev. 11 (Stator-Heckmodul 06 geteilt in 06A/06B, stützfrei; Inselprüfung aller FDM-Teile)
Offene Punkte mit Messanleitung: `docs/Klaerungsliste.md`

## Turbine (Ventilator, Steuerung)

| Nr | Bauteil | Status | Platte / Bemerkung |
|---|---|---|---|
| 01 | Einlaufmodul | gedruckt | Platte 10, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 02 | Spinner | gedruckt | Platte 12, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 03 | Laufrad (SLS, Rev. 11 einteilig: Nabe + 9 Schaufeln) | bestellt | SLS PA12 bei Xometry bestellt am 16.12.2026, eingefroren: keine Änderungen mehr; freigegeben 16.12.2026 zur Bestellung: Spitzendurchmesser 148,45 mm (Nutzerentscheidung, D12), STEP in `bestellung_sls/`; Prüfung: ein Volumenkörper, eine Hülle (kein eingeschlossenes Pulver), Achsschnitt ohne Wand < 1,5 mm. Nahtwulst in 01 abschaben ist Pflicht | ersetzt Nabe 03 und Schaufeln 04 (Befund Prüfstück 13, Klärungsliste D2); Spitzendurchmesser 148,45 aus der gemessenen Bohrung 01 (D12); STEP und Bestellnotiz in `bestellung_sls/`; nicht freigegeben, nicht bestellt |
| 04 | Schaufel Rotor x 9 (SLS) | entfällt | Rev. 11: im Laufrad 03 aufgegangen |
| 05 | Rotoradapter (SLS) | bestellt | SLS PA12 bei Xometry bestellt am 16.12.2026, eingefroren: keine Änderungen mehr; freigegeben 16.12.2026 zur Bestellung: 2 Magnettaschen Ø2,0 x 2,2 (D3), Einschraubtiefe 7,0 mm (D8), STEP in `bestellung_sls/`; Prüfung wie 03 | ISO 4762 M3 x 16 mit 7,0 mm Einschraubtiefe (D8 bestätigt, Senkung 6,0 mm); Rev. 11: 2 Magnettaschen Ø2,0 x 2,2 gegenüber (D3), Zugang Flash/Reverse nur zerlegt (D9); STEP und Bestellnotiz in `bestellung_sls/`; nicht freigegeben, nicht bestellt |
| 06 | Stator-Heckmodul (bis Rev. 10) | zurückgezogen | Platte 11 (zurückgezogen), freigegeben 14.12.2026, **Freigabe am 15.12.2026 zurückgezogen, nicht gedruckt** (Nabe und Leitschaufel-Unterkanten brauchten Stützen); Dateien unter `druckfreigabe/_zurueckgezogen/Platte_11/`. Ersetzt durch 06A-06D |
| 06A | Statorstück (Rev. 11) | freigegeben | Platte 16, freigegeben 15.12.2026 (kein offener Messwert; Insel- und Überhangprüfung ohne Fundstelle); Vorderflansch, Mantel, Leitrad, vorderer Nabenteil mit Motorsitz, vordere Ständeraugen, ADXL-Sockel; Druck Trennfläche unten, ohne Stützen (Inselprüfung 0 Fundstellen) |
| 06B | Heckstück (Rev. 11) | konstruiert | Platte 17 am 15.12.2026 freigegeben und am selben Abend zurückgezogen (nicht gedruckt): Kabelstrebe mit fast waagerechter Unterseite frei zwischen Nabe und Mantel, Gitterflansch-Kegel mit geschlossenem Hohlraum; Dateien unter `druckfreigabe/_zurueckgezogen/Platte_17/`. **Überarbeitet (Rev. 11):** Stützkegel ohne Hohlraum (Tasche nach hinten offen, vom Gitter 09 abgedeckt), Kabelstrebe mit axialer Rippe ab dem Bett (1,6 mm, Kabelkanal bleibt), Kanalbohrung mit Vorhalt 0,25 (D13); Schicht- und Hohlraumprüfung ohne Fundstelle; nicht freigegeben; Mantel, Gitterflansch auf 45-Grad-Kegel, Kabelstrebe, Hutzen, hinterer Nabenteil (Heckkegel-Bund), hintere Ständeraugen; Druck Trennfläche unten, ohne Stützen |
| 06D | Zentrierhülse Nabe (Rev. 11) | freigegeben | Platte 16, freigegeben 15.12.2026 (kein offener Messwert; Insel- und Überhangprüfung ohne Fundstelle); in den Senkungen beider Naben |
| 07 | Motoradapter | konstruiert | Rev. 10: Gewindetiefe Grundplatte 4 mm (M3 x 12 greift 3 mm), Teil unverändert; Flash/Reverse sitzen am Mantel im drehenden Nabenmantel, Fenster in 07 nicht möglich (D9); D9 bestätigt (Rev. 11: Zugang nur zerlegt), kann freigegeben werden |
| 08 | Heckkegel | gedruckt | Platte 12, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 09 | Schutzgitter | gedruckt | PLA |
| 10 | Prüfring Gehäusebohrung | gedruckt | vermessen, Schrumpfvorhalt +0,15 mm umgesetzt |
| 11 | Prüfstück Flansch | gedruckt | Platte 8 |
| 12 | Prüfstück Schaufelfuß (SLS) | freigegeben | geliefert, geprüft; Lehre (Klärungsliste D2) |
| 13 | Prüfstück Nabensegment (SLS) | freigegeben | geliefert, geprüft; Lehre: Schwalbenschwanz in SLS PA12 ungeeignet (D2) |
| 14 | Klemmring Diffusor | konstruiert | wartet auf den Handauslass (Flansch) |
| 15 | Klemmring Ventilator | gedruckt | Platte 13, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 16 | Aderkrone Diffusor (TPU) | konstruiert | wartet auf den Handauslass; Rev. 10 Nachtrag: Variante mit Dachnut (stützfrei) in `varianten/dichtnut_dach/`, Entscheidung D10 |
| 17 | Aderkrone Ventilator (TPU) | freigegeben | Platte 14, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 18 | Dämpferelement x 4 (TPU) | konstruiert | nach dem Klopftest freigeben |
| 19 | Zentrierlehre | gedruckt | Platte 8 |
| 20 | Ventilatorträger | gedruckt | Platte 1, gedruckt bis 14.12.2026 |
| 21 | Fußplatte | freigegeben | Platte 15 (noch nicht gedruckt) |
| 22 | Steuerkasten | konstruiert | Rev. 10: GX16-8 (D-Loch), XT60 25 mm, ESP32-Platine 40 x 60 auf 4 Abstandshaltern M3, DC/DC auf 2 Augen M3 (47); wartet auf B1 (C14-Wand, Prüfteil 30) und B5a (Lage ESP32-Modul, USB-Öffnung) |
| 23 | Kastendeckel | konstruiert | Rev. 10: Display 4.0 TFT SPI 18 Grad zum Bediener geneigt, versenkt mit Rampe, 4 Pfosten M3, Flachkabel 14-pol.; wartet auf Querabstand der Löcher (C2a, ANNAHME 55) und Glasmaß (C2c); noch nicht gedruckt |
| 25 | Kabelkanal x 4 | gedruckt | PLA |
| 26 | Kabelkanal-Deckel x 4 | gedruckt | PLA |
| 27 | Zugentlastung x 2 | gedruckt | Platte 13, freigegeben 14.12.2026 (Form hängt an keinem offenen Messwert, Sensitivitätsprüfung) |
| 28 | Berührungsschutz 230 V | konstruiert | Rev. 10: C14-Bautiefe gemessen (30 mm mit Leitungen), passt unverändert (18 mm frei bis zur Haubenwand); Freigabe mit 22 |
| 29 | Fuß x 16 (TPU) | freigegeben | Platte 9 |
| 30 | Prüfteil C14-Ausschnitt | freigegeben | Platte 15, zuerst drucken (Steuerkasten hängt daran) |
| 31 | Einlaufdüse (Einlaufschutz) | gedruckt | Platte 7, gedruckt bis 14.12.2026 |
| 32 | Einlaufgitter | gedruckt | PLA |
| 33 | Not-Aus-Platte | gedruckt | Platte 1, gedruckt bis 14.12.2026 |
| 34 | Anschlussring | freigegeben | Platte 6 |
| 35 | Austrittsdiffusor vorn | gedruckt | Platte 3, gedruckt bis 14.12.2026 |
| 36 | Austrittsdiffusor hinten | gedruckt | Platte 4, gedruckt bis 14.12.2026 |
| 37 | Diffusorsattel vorn | gedruckt | Platte 5, gedruckt bis 14.12.2026 |
| 38 | Diffusorsattel hinten | gedruckt | Platte 5, gedruckt bis 14.12.2026 |
| 39 | Unterlegplatte x 48 | gedruckt | 48 von 48 gedruckt (Platten 5, 6, 8) |
| 40 | Steuerkasten 24 V (Variante Plug and Play, Rev. 9) | konstruiert | statt 22 + 28 bei externem Tischnetzteil GST280A24; Rev. 10 wie 22 (GX16-8, XT60, ESP32-Platine, DC/DC); wartet auf Kaufteilmaße Einbau-Stecker Mini-Fit Jr. 39-01-2066 (Ausschnitt, Wanddicke) und B5a |
| 41 | Warnschild Berstgefahr (Rev. 9) | konstruiert | flach gedruckt (gelb, Schrift schwarz per Filamentwechsel), auf H1 in der Rotorebene geklebt; Aufkleber-Vorlage `docs/pdf/Warnschild_Berstgefahr.pdf`; kann freigegeben werden |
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

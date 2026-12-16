# Druckempfehlungen (Bambu Lab P2S mit AMS, PETG und TPU for AMS 68D) - Rev. 7

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Allgemein: Duese 0,4 mm, Wandlinien/Infill als Vielfache von 0,4 mm bzw.
gaengige Slicer-Prozentwerte. Die Bauteile haben an der Druckbett-Seite
eine 0,4-mm-Fase (Elefantenfuss, im CAD modelliert). Ueberhaenge sind aus
der Geometrie abgeschaetzt, **nicht** mit einem Slicer simuliert - vor dem
Druck grosser Teile die Slicer-Vorschau pruefen.

Rev. 4: TPU 95A entfaellt; alle TPU-Teile sind aus **Bambu Lab TPU for
AMS (68D)** und laufen ueber das AMS. Die Kupplung besteht aus den
Aderkronen 16/17, den PETG-Klemmringen 14/15 und einer gekauften
Gummihaut; neu sind die Teile des Grundgestells 20-27.
Rev. 4 Nachtrag: Haut aus Silikonplatte 1 mm (Kaufteil); statt Alu-
Gestell der gedruckte Elektroniksockel 21-30 mit TPU-Fuessen 29.
Rev. 5: Fussplatte 21 und Steuerkasten 22 (ein Druckteil 236 x 238 x
77 mm) mit Kastendeckel 23 ersetzen den Sockel; Teil 24 entfaellt; acht
Fuesse 29.
**Rev. 6:** Not-Aus-Platte 33 (PETG) und vier weitere Fuesse 29 (zwoelf
insgesamt). Der Steuerkasten 22 hat hinten an der Bedienseite einen
zweiten, kurzen Nutblock (gleiches Profil, 45°-Decke, Rastarm mit
Schlitzen) - Druckeinstellungen unveraendert.

**Rev. 5 Nachtrag:**

- **Schrumpfvorhalt Kanalbohrung:** Pruefring 10 (PETG, stehend, 4
  Wandlinien) mass im Mittel Ø149,83 statt 150,00 (6 Messungen 149,65 bis
  150,15). Alle Bohrungen, die den Stroemungskanal bilden (01, 06, 09, 10,
  16, 17, 31, 32), sind deshalb im CAD um **+0,15 mm im Durchmesser**
  vorgehalten (`FDM_BORE_COMP`), Ø150 also als Ø150,15 gezeichnet.
  **Im Slicer keine zusaetzliche Loch-/XY-Kompensation einstellen**
  (Bambu Studio: "X-Y-Lochkompensation" = 0), sonst wird doppelt
  korrigiert. Bohrungen fuer Einsaetze, Schrauben und Stifte sind nicht
  vorgehalten.
- **Naht (Z-Naht) definiert legen:** In Bambu Studio "Naht malen" an der
  vorgesehenen Stelle (Tabelle unten), Nahtposition "ausgerichtet";
  **Scarf-Naht** (Schraegnaht) fuer "Konturen und Loecher" einschalten -
  sie verteilt den Nahtwulst auf eine Rampe statt auf eine Kante. Nach
  dem Druck den verbliebenen Wulst in der Bohrung mit einer Ziehklinge
  oder einem scharfen Entgrater **flach abschaben** (bis die Wand dort
  so dick ist wie daneben, Messschieber). Am Pruefring war die Wand an
  der Naht 4,15 statt 3,97 mm: unbearbeitet kostet der Wulst 0,18 mm
  Spitzenspiel (Bericht Abschnitt 11).
- **Erste Schicht:** Jeder Bereich, der auf dem Bett beginnt, liegt
  mindestens 0,8 mm breit auf (Pruefskript Abschnitt 1a). Die Lamellen
  und Speichen der Gitter 09 und 32 standen bis Rev. 5 mit der spitzen
  45-Grad-Nase auf dem Bett (Breite 0) und hafteten nicht; sie stehen
  jetzt mit voller Dicke (1,2 / 1,6 mm) auf dem Bett, die Vorderkante ist
  stumpf. Die 0,4-mm-Elefantenfuss-Fase sitzt bei den Gittern nur an
  Rahmen und Flansch.
- **PLA als Alternative:** Teile 09, 19, 25, 26, 31 und 32 duerfen auch
  aus PLA gedruckt werden (keine Waerme, keine Dauerlast). Die
  Rasthaken der Kabelkanal-Deckel (26) sind in PLA **bruchempfindlich**:
  Deckel nicht oefter als noetig abnehmen, Haken beim Aufsetzen nicht
  ueberbiegen, Ersatzdeckel drucken. Alle anderen PETG-Teile bleiben
  PETG (Motor- und Netzteilwaerme, Dauerlast an Flanschen und
  Einsaetzen). Der Schrumpfvorhalt gilt fuer PETG; PLA schrumpft
  weniger - fuer 09/31/32 aus PLA ist die Bohrung dann bis ca. 0,1 mm
  zu gross (unkritisch: Gitter und Duese liegen nicht am Rotor).

Die STL-Dateien sind mit absolutem Sehnenfehler 0,01 mm vernetzt
(Rev. 1: relativ zur Kantenlaenge, bis 0,6 mm Fehler, Bohrungen als
30-Ecke). Die Bohrung Ø150 ist damit im STL ein Kreis mit ca. 200
Segmenten.

| Nr | Bauteil | Lage auf dem Bett | Schichthoehe | Wandlinien | Infill | Stuetzen / Naht |
|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | stehend, Diffusorflansch unten | 0,20 mm | 4 (1,6 mm) | 15 % | Nein - Rueckflansch auf 45°-Stuetzkegel, untere Blechschulter mit 45°-Unterseite. **Naht** in der Bohrung auf die Linie der oberen Flanschbohrung (Einbaulage oben) malen, Scarf-Naht, Wulst abschaben |
| 02 | Spinner | stehend, Spitze oben | 0,12 mm | 3 (1,2 mm) | massiv (Wand 1,6 mm) | Innen: Baumstuetzen nur in der Kuppel (oberste ca. 30 %, Innenseite nicht sichtbar); alternativ SLA Tough-Resin |
| 06A | Statorstueck (Rev. 11) | stehend, **Trennflaeche unten** (13 Schaufel-Hinterkanten auf dem Bett) | 0,20 mm | 4 (1,6 mm) | 20 %, Leitschaufeln massiv | Nein - Hinterkanten bis an die Trennebene verlaengert (0,8 mm breit auf dem Bett, erste Schicht langsam), Schaufelflaechen max. ca. 34° gegen die Senkrechte; Dicht- und Zentriernut unten offen mit 45°-Dach; Vorderflansch oben auf 45°-Stuetzkegel; Kopfauflagen der 6 Vorderflansch-Schrauben sind kurze Bruecken (Ø7,2). **Naht** an die Strebenseite (13,8°) malen |
| 06B | Heckstueck (Rev. 11) | stehend, **Trennflaeche unten**, Gitterflansch oben | 0,20 mm | 4 (1,6 mm) | 20 %, Kabelstrebe massiv | Nein - Gitterflansch auf 45°-Stuetzkegel (Rev. 11: Tasche oben offen, kein Hohlraum), Kabelstrebe auf einer axialen Rippe ab dem Bett (1,6 mm breit, Flanken 78°), hintere Staenderaugen mit 45°-Unterseite, Hutzen beginnen auf dem Bett, Zentriernut und Senkung unten mit 45°-Dach; Kabel-Langloch oben rund (Bruecke 5,5 mm). **Naht** an die Kabelstrebe malen |
| 06D | Zentrierhuelse Nabe (Rev. 11) | stehend | 0,20 mm | massiv | 100 % | Nein |
| 07 | Motoradapter | liegend, Scheibe unten (Augen oben) | 0,20 mm | 5 (2,0 mm) | 60 % | Nein. **Waermebelastung:** sitzt direkt unter dem Regler im Motor; bei > 60 °C im Probelauf aus ASA oder als SLS-PA12 nachfertigen |
| 08 | Heckkegel | stehend, Spitze oben | 0,16 mm | 3 (1,2 mm) | massiv (Wand 1,6 mm) | Nein - Parabelkontur, Innenseite erst auf den letzten mm steiler als 45° |
| 09 | Schutzgitter (PETG **oder PLA**) | liegend, Flansch unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - Lamellen 1,2 / Speichen 1,6 mm stehen mit voller Dicke auf dem Bett (Rev. 5 Nachtrag); erste Schicht langsam (30 mm/s), Bett sauber |
| 31 | Einlaufduese (PETG **oder PLA**) | stehend, Flansch unten | 0,20 mm | 4 (1,6 mm) | 15 % | Nein - die Ellipse oeffnet sich nach oben, aussen 45°-Kegel |
| 32 | Einlaufgitter (PETG **oder PLA**) | liegend, Stirn (stromauf) unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - wie Teil 09, Lamellen mit voller Dicke auf dem Bett |
| 10 | Pruefring Gehaeusebohrung | stehend | 0,20 mm | **4 (1,6 mm), wie die Gehaeusemodule** | 15 % | Nein. **Naht** innen und aussen an die Kerbe (0 Grad) malen, Scarf-Naht; Messanleitung README "Gehaeusebohrung messen" |
| 11 | Pruefstueck Flansch | liegend | 0,20 mm | 3 (1,2 mm) | 20 % | Nein |
| 14 | Klemmring Diffusor | liegend, Fase unten | 0,20 mm | 4 (1,6 mm) | 40 % | Nein - 8 mm hoch, 8 Augen fuer Einsaetze |
| 15 | Klemmring Ventilator | wie 14 | 0,20 mm | 4 (1,6 mm) | 40 % | Nein - Stiftbohrungen Ø3 nach dem Druck mit 3-mm-Bohrer nachbohren |
| 16 | Aderkrone Diffusor (**TPU for AMS 68D**) | stehend, **Flansch unten**, Adern oben | 0,16 mm | 2 (Adern 0,8 mm = 2 Bahnen), Bund/Flansch 4 | 100 % | **Nein** - Adern stehen senkrecht, Aeste unter 45° (Datenblatt: Ueberhang bis ca. 70°); Hautsitz oben offen |
| 17 | Aderkrone Ventilator (**TPU for AMS 68D**) | wie 16 | 0,16 mm | wie 16 | 100 % | Nein - Stiftbohrungen Ø3 nachbohren |
| 18 | Daempferelement x 4 (**TPU for AMS 68D**) | **stehend**: Standplatte (M3) unten, Ringebenen senkrecht | 0,16 mm | Ring 4 Bahnen (1,6 mm), massiv | 100 % | **Ja, nur innen oben**: Baumstuetze "nur auf der Bauplatte" unter dem flachen Scheitel der Ringe (ca. 22 mm, mehr als die 20-mm-Bruecke des Datenblatts) |
| 19 | Zentrierlehre (PETG **oder PLA**) | stehend, Griffsteg unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein |
| 20 | Ventilatortraeger | liegend | 0,20 mm | 4 (1,6 mm) | 40 % | Nein - 4 Einsaetze Daempfer (unten), 4 Einsaetze Zugentlastungen (oben) |
| 21 | Fussplatte | **Unterseite unten** | 0,20 mm | 4 (1,6 mm) | 30 % gyroid | Nein - Schiene am Randbalken ist ein 45°-Parallelogramm mit flachem Ruecken; Fusssockel liegen auf dem Bett; 4 Einsaetze M3 (Daempfer) von oben |
| 22 | Steuerkasten (236 x 238 x 77, Bett 256) | **Boden unten** | 0,20 mm | 4 (1,6 mm) | 20 % gyroid | **Nur im C14-Ausschnitt pruefen**: Oberkante 47 mm als Bruecke (Slicer-Vorschau; sonst Stuetze "nur auf der Bauplatte"). Die Schwalbenschwanz-Nut hat eine 45°-Decke, der Rastarm ist durch Schlitze freigeschnitten (0,7/1,6 mm - Schlitze nicht schliessen, "Loecher fuellen" aus). USB-Fenster 12 mm wird ueberbrueckt. Wanddicke am C14-Ausschnitt vorher mit Pruefteil 30 bestaetigen. Brim 5 mm empfohlen (grosse Grundflaeche, PETG verzieht an den Ecken) |
| 23 | Kastendeckel | **Oberseite unten** (Rippen oben) | 0,20 mm | 4 (1,6 mm) | 30 % gyroid | Nein - Rippen 17 x 2 stehen senkrecht |
| 25 | Kabelkanal x 4 (PETG **oder PLA**) | Boden unten | 0,20 mm | 2 (0,8 mm) | 100 % | Nein - Wulst 0,8 mm aussen ist ein kleiner Ueberhang |
| 26 | Kabelkanal-Deckel x 4 (PETG **oder PLA**) | Oberseite unten | 0,20 mm | 2 (0,8 mm) | 100 % | Nein - Rasthaken zeigen nach oben. In PLA sind die Rasthaken bruchempfindlich (Ersatz drucken) |
| 27 | Zugentlastung x 2 | Grundplatte unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - Buegel Ø9 wird ueberbrueckt |
| 28 | Beruehrungsschutz 230 V (PETG rot oder Aufkleber) | Oberseite unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - Schlitze 3 mm (IP2X: Pruefsonde Ø12 kommt nicht durch) |
| 29 | Fuss x 16 (**TPU for AMS 68D**, Ø24 x 3 + Zapfen) | **Kontaktflaeche unten** (Riffelung auf dem Bett), Zapfen oben | 0,16 mm | massiv | **100 %** | Nein - Widerhaken am Zapfen 45° angefast; Einstellungen wie Daempfer 18 |
| 33 | Not-Aus-Platte (Rev. 6) | **Unterseite unten** | 0,20 mm | 4 (1,6 mm); Rand 6 Linien (2,4 mm) | 40 % gyroid | Nein - Schiene am Randbalken 45°-Parallelogramm wie Fussplatte; Senkungen 90° an der Unterseite (Kegel 45°, stuetzfrei); Tunnel der Kabelbinder-Bruecken 6 mm ueberbrueckt; Fusssockel auf dem Bett. Rasterkennung: Schiene muss leicht in den Nutblock des Kastens gleiten (Grat am Nocken entfernen) |
| 34 | Anschlussring (Rev. 7) | **Flansch unten** (Stutzen nach oben) | 0,20 mm | 4 (1,6 mm) | 100 % | Nein - Wuelste mit 45°-Flanken; Flansch aussen nur 6 Augen um die Schrauben (Masse auf den Daempfern). Grat an der Flanschkante innen entfernen (liegt am Gitter an) |
| 35 | Austrittsdiffusor vorn (Rev. 7, Ø214 x 182) | **Muffe unten** (Kegel waechst nach oben, 6° zur Senkrechten) | 0,20 mm | 3 (1,2 mm), Wand 2 mm | 15 % | Nein - Schulter Muffe/gerades Stueck 45°, Stuetzkegel 45° unter dem Teilungsflansch; 6 Einsaetze M3 von der Teilungsflaeche; Dichtnut im Flansch. Brim 5 mm (hohes, duennes Teil) |
| 36 | Austrittsdiffusor hinten (Rev. 7, Ø229 x 180) | **Teilungsflansch unten** | 0,20 mm | 3 (1,2 mm), Wand 2 mm | 15 % | Nein - Zentriertasche mit 45°-Decke; Austrittskragen 45°. Bohrung +0,2 mm: Stufe zum vorderen Teil nur nach aussen |
| 37/38 | Diffusorsattel vorn/hinten (Rev. 7, 237 x 64 mm) | **Grundplatte unten** (Steg steht) | 0,20 mm | 4 (1,6 mm) | 30 % gyroid | Nein - Auflagebogen oben offen, Schlitze fuer das Halteband senkrecht; Fusssockel von unten wie Fussplatte; 2 Laschen mit Langloch Ø4,5 x 10 flach auf dem Bett (Zwinge, Klebepad oder Holzschraube Ø4) |
| 39 | Unterlegplatte x 48 (Rev. 7, Ø28 x 1, Loch Ø4,6) | liegend | 0,20 mm | massiv | 100 % | Nein - unter jedem Fuss 3 = Nennhoehe (0-6 = ±3 mm), unter jeder Lasche 3 mehr (Fusshoehe 3 mm) |
| 40 | Steuerkasten 24 V (Rev. 9, Plug and Play, 236 x 238 x 77) | **Boden unten** | 0,20 mm | 4 (1,6 mm) | 20 % gyroid | Nein - wie 22; Ausschnitt des Einbau-Steckers (13,9 x 10) mit 1,6-mm-Wand ist eine kurze Brücke. Erst ein Stück Rückwand mit dem Ausschnitt als Probe drucken (Rastohren), dann den Kasten |
| 41 | Warnschild Berstgefahr (Rev. 9, 96 x 62 x 1,6) | **flach**, Rückseite unten | 0,20 mm | 2 | 100 % | Nein - PETG gelb bis 1,0 mm, **Filamentwechsel bei 1,0 mm** auf Schwarz (AMS oder Pause), Schrift und Rahmen 0,6 mm erhaben. Glattes Bett für eine glatte Klebefläche |
| 30 | Pruefteil C14-Ausschnitt | liegend | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - drei Felder 1,5 / 2,0 / 2,5 mm (1/2/3 Punkte); **zuerst drucken**, Einbaustecker einrasten, Wanddicke in `INLET["panel_t"]` eintragen |

**Rev. 11:** Das ungeteilte Stator-Heckmodul 06 (bis Rev. 10, Gitterflansch
unten) war entgegen der frueheren Angabe nicht stuetzfrei: die Nabe begann
in 74 mm Hoehe frei in der Luft, die Leitschaufel-Unterkanten lagen in
146 mm Hoehe fast waagerecht. Platte 11 ist zurueckgezogen. 06 ist jetzt
an der Schaufel-Hinterkante (z 39,5 ab Stator-Stirn) in 06A und 06B
geteilt; beide liegen mit der Trennflaeche auf dem Bett. Die Gehaeuseteile
(01, 06A, 06B) stehend mit der Rotationsachse senkrecht drucken, damit die
Bohrung rund wird (06B 146,5 mm hoch, 06A 46,5 mm).

**Schichtprüfung und Hohlräume (Rev. 11, Prüfskript 1c).** Seit Platte 17
(06B, zurückgezogen) wird jedes Druckteil zusätzlich alle 0,2 mm geschnitten:
Neues Material darf höchstens 0,4 mm (eine Bahn) über die Schicht darunter
hinausragen, sonst wird die freie Weite (größter Abstand zur tragenden
Schicht) gemeldet; über 4 mm (Brücke 8 mm) ist sie kritisch. **Geschlossene
Hohlräume** (Volumenkörper mit mehr als einer Hülle) sind in Druckteilen
nicht zulässig, außer ausdrücklich begründet (`params.HOHLRAUM_BEGRUENDET`,
heute leer). Schnittbilder je Teil: `out/schnitte/`. Gemeldete Fundstellen:
Klärungsliste D14.

### Inselpruefung (Rev. 11, Pruefskript Abschnitt 1b)

`scripts/_insel.py` schneidet jedes FDM-Teil in Druckausrichtung in
Schichten von 0,2 mm. Jede Flaeche einer Schicht muss auf der Schicht
darunter oder dem Bett stehen (sonst **Insel**), und jede Unterseite
flacher als 45 Grad wird gemeldet (**Ueberhang**, mit Spannweite = groesster
Inkreis der Draufsicht). Bis 8 mm Spannweite (Scheitel waagerechter
Bohrungen, Bruecken ueber Senkungen und Nuten) gilt ein Ueberhang als ohne
Stuetzen druckbar. Fundstellen darueber (Stand Rev. 11, Teile unveraendert):

| Nr | Fundstelle | Bewertung |
|---|---|---|
| 02 | Kuppel innen, Spannweite 28,5 mm | Stuetzen nur innen (wie bisher vorgesehen) |
| 21, 33 | je 4 Taschen von unten Ø10,2, Decke 5,5 mm | Bruecke ohne Stuetzen; 33 ist so gedruckt |
| 22, 40 | je 2 Inseln 9 mm² in 11,5 mm Hoehe (Kastenecken) | vor der Freigabe klaeren (Klaerungsliste B8) |
| 23 | Rampe am Displayfeld 40° | Stuetzen am Displayfeld oder Rampe 45° (Klaerungsliste C7) |
| 28 | 2 Taschen Ø10, Decke 40,5 mm | Bruecke ohne Stuetzen |
| 29 | Unterseite Mulde Ø18 x 0,6 und Ø10,7 (TPU) | Bruecke; freigegeben, nicht geaendert |

Alle anderen FDM-Teile, auch 06A-06D: keine Insel, kein Ueberhang ueber
8 mm.

SLS-Teile (03 Laufrad, 05 Rotoradapter; 12, 13 geliefert) werden beim
Dienstleister ohne Stuetzstruktur gedruckt, Ausrichtung beliebig.
Rev. 11: Das Laufrad 03 ist einteilig (Nabe + 9 Schaufeln, Huelle
148,45 x 148,45 x 39 mm, Bauraum des Fertigers > 150 mm noetig) und wird
**ohne Vapor Smoothing** bestellt (Spitzendurchmesser und Hinterkanten).
Bestellunterlagen (STEP 03, 05, Bestellnotiz mit kritischen Massen):
`bestellung_sls/`. Kanalbohrungen kuenftiger FDM-Teile: Schrumpfvorhalt
0,25 mm (gemessen an 01, Auslegungsbericht 24.5).
Schaufel-Hinterkante 1,0 mm (SLS-Mindestwand), runde Profilnase.
Laufrad und Rotoradapter haben Erleichterungstaschen, die zur Rueckseite
offen sind: beim Dienstleister "Entpulvern mit Druckluft" angeben.
Tragende Waende ≥ 1,5 mm, Nabenring unter den Nuten 2,0 mm.

## TPU for AMS (Shore 68D) auf dem P2S mit AMS (Kronen 16/17, Daempfer 18, Fuesse 29)

Werte aus dem Datenblatt **Bambu Lab TPU for AMS, V1.0** (Quelle: Bambu
Lab, Technical Data Sheet); was dort fehlt, ist als ANNAHME markiert.

| Eigenschaft | Datenblatt | Verwendung hier |
|---|---|---|
| Haerte | 68D | - |
| Zug-E-Modul X-Y / Z | 1190 / 600 MPa | Adern, Daempfer (Spannung quer zu den Schichten: Z) |
| Zugfestigkeit X-Y / Z | 22,4 / 11,2 MPa | zulaessig 5 MPa Dauerlast (0,45 Rm_Z, Kriechen) |
| Bruchdehnung X-Y / Z | > 650 % / 31 % | - |
| Kerbschlag X-Y / Z | 124,3 / 9,6 kJ/m2 | - |
| Dichte | 1,26 g/cm3 | Massen |
| Schmelztemperatur | 183 °C | - |
| Wasseraufnahme | 1,20 % | Trocknen! |
| Querkontraktion | - (fehlt) | **ANNAHME** 0,45 |
| Dynamische Versteifung 20-30 Hz | - (fehlt) | **ANNAHME** x 1,2 als obere Abschaetzung |

**Trocknen (Datenblatt):** Umluftofen 70 °C, 8 h; alternativ auf dem
Heizbett 80-90 °C, 12 h (Datenblatt nennt den X1; auf dem P2S genauso,
Spule mit Karton abdecken - ANNAHME). Lagern unter 20 % rel. Feuchte;
im AMS mit frischem Trockenmittel. Feucht gedrucktes TPU schaeumt, die
Adern werden porös und weich - bei Knistern/Faeden sofort nachtrocknen.

**Druckeinstellungen (Datenblatt, Bambu-Profil "Bambu TPU for AMS"):**

- **Zufuehrung durch das AMS** ist bei diesem Material vorgesehen (68D
  ist steif genug); keine weichen TPU-Sorten ins AMS einlegen.
- **Duese:** 0,4 mm (Datenblatt: 0,4/0,6/0,8), **230 °C** (Bereich
  220-240 °C).
- **Platte:** strukturierte oder glatte PEI-Platte **mit Klebestift**
  (Datenblatt: Kleber noetig), **Bett 30-35 °C**.
- **Kammer:** 25-45 °C, Tuer zu; **Teilkuehlung an**.
- **Geschwindigkeit:** unter 250 mm/s (Datenblatt). Fuer die 0,8-mm-
  Adern: Aussenwand 60 mm/s, Innenwand 100 mm/s, erste Schicht 30 mm/s
  (ANNAHME, ruhigere Bahnen an den duennen Waenden).
- **Rueckzug:** 0,8-1,4 mm bei 20-40 mm/s (Datenblatt) - Profilwert
  lassen; Naht "ausgerichtet hinten".
- **Ueberhang/Bruecke:** bis ca. 70° Ueberhang, Bruecken bis 20 mm
  (Datenblatt). Die Adern haben 45-Grad-Aeste, die Kronen brauchen keine
  Stuetzen; nur im Daempfer ist der Ringscheitel breiter als 20 mm.
- **Nicht tempern** (Datenblatt: Tempern nicht empfohlen).
- **Ader = 2 Bahnen:** Linienbreite 0,4 mm fest einstellen; in der
  Vorschau muessen die Adern als geschlossene Doppelbahn bis oben laufen.

**Pruefkoerper zuerst:** einen Daempfer (18) drucken, mit 0,5 kg
belasten - er soll ca. 0,8 mm einfedern (Rechnung: 0,6 kg je Daempfer, 0,88 mm mit E_Z). Wenn
er deutlich weniger einfedert (Material steifer als E_Z), steigt die
obere Eigenfrequenz; dann mit dem ADXL345-Klopftest messen (Bericht
Abschnitt 16.8).

## Haut (Kaufteil, nicht gedruckt)

Silikonplatte 1,0 mm, 40 ± 5 Shore A (Rev. 4 Nachtrag). Bewertung der
Varianten (Lueftungsstutzen DN 150, EPDM/Silikon, TPU 85A/90A ueber die
externe Spule): Bericht Abschnitt 16.2. TPU 85A/90A wird nicht gedruckt:
6-10fach steifer als die Silikonhaut, die Eigenfrequenzen der Kupplung
steigen ueber die Grenze. Zuschnitt und Einkleben: Montageanleitung
Abschnitt 8.3.

## Adapter für gekaufte Antriebe (Rev. 9, `adapter/`)

Druckhinweise je Preset stehen in `adapter/README.md`: PETG, 0,2 mm,
Kanalflansch auf dem Bett, ohne Stützen (Überhänge ≤ 45°, Kegel ≤ 30°),
6 Wandlinien, 15–20 % Gyroid, Gewindeeinsätze M3 im Flansch.

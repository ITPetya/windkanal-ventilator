# Druckempfehlungen (Bambu Lab P2S mit AMS, PETG und TPU for AMS 68D) - Rev. 4 mit Nachtrag Elektroniksockel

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

Die STL-Dateien sind mit absolutem Sehnenfehler 0,01 mm vernetzt
(Rev. 1: relativ zur Kantenlaenge, bis 0,6 mm Fehler, Bohrungen als
30-Ecke). Die Bohrung Ø150 ist damit im STL ein Kreis mit ca. 200
Segmenten.

| Nr | Bauteil | Lage auf dem Bett | Schichthoehe | Wandlinien | Infill | Stuetzen |
|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | stehend, Diffusorflansch unten | 0,20 mm | 4 (1,6 mm) | 15 % | Nein - Rueckflansch auf 45°-Stuetzkegel, untere Blechschulter mit 45°-Unterseite |
| 02 | Spinner | stehend, Spitze oben | 0,12 mm | 3 (1,2 mm) | massiv (Wand 1,6 mm) | Innen: Baumstuetzen nur in der Kuppel (oberste ca. 30 %, Innenseite nicht sichtbar); alternativ SLA Tough-Resin |
| 06 | Stator-Heckmodul | stehend, **Gitterflansch unten** | 0,20 mm | 4 (1,6 mm) | 20 %, Leit­schaufeln/Strebe massiv | Nein - Vorderflansch auf 45°-Stuetzkegel; Leitschaufelflaechen max. ca. 40° gegen die Senkrechte (Nabe, Vorderkante); Kabel-Langloch 5,5 x 22 mm steht senkrecht (nur 5,5 mm Bruecke oben); Rev. 5: 6 Kuehlluft-Hutzen - Rampe aussen 45°-Ueberhang, Kanaldecke parallel, Durchtritt 45° geneigt (stuetzfrei) |
| 07 | Motoradapter | liegend, Scheibe unten (Augen oben) | 0,20 mm | 5 (2,0 mm) | 60 % | Nein. **Waermebelastung:** sitzt direkt unter dem Regler im Motor; bei > 60 °C im Probelauf aus ASA oder als SLS-PA12 nachfertigen |
| 08 | Heckkegel | stehend, Spitze oben | 0,16 mm | 3 (1,2 mm) | massiv (Wand 1,6 mm) | Nein - Parabelkontur, Innenseite erst auf den letzten mm steiler als 45° |
| 09 | Schutzgitter | liegend | 0,20 mm | 3 (1,2 mm) | 100 % | Nein |
| 31 | Einlaufduese | stehend, Flansch unten | 0,20 mm | 4 (1,6 mm) | 15 % | Nein - die Ellipse oeffnet sich nach oben, aussen 45°-Kegel |
| 32 | Einlaufgitter | liegend, Lamellennasen unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - wie Teil 09 |
| 10 | Pruefring Gehaeusebohrung | stehend | 0,20 mm | 3 (1,2 mm) | 15 % | Nein |
| 11 | Pruefstueck Flansch | liegend | 0,20 mm | 3 (1,2 mm) | 20 % | Nein |
| 14 | Klemmring Diffusor | liegend, Fase unten | 0,20 mm | 4 (1,6 mm) | 40 % | Nein - 8 mm hoch, 8 Augen fuer Einsaetze |
| 15 | Klemmring Ventilator | wie 14 | 0,20 mm | 4 (1,6 mm) | 40 % | Nein - Stiftbohrungen Ø3 nach dem Druck mit 3-mm-Bohrer nachbohren |
| 16 | Aderkrone Diffusor (**TPU for AMS 68D**) | stehend, **Flansch unten**, Adern oben | 0,16 mm | 2 (Adern 0,8 mm = 2 Bahnen), Bund/Flansch 4 | 100 % | **Nein** - Adern stehen senkrecht, Aeste unter 45° (Datenblatt: Ueberhang bis ca. 70°); Hautsitz oben offen |
| 17 | Aderkrone Ventilator (**TPU for AMS 68D**) | wie 16 | 0,16 mm | wie 16 | 100 % | Nein - Stiftbohrungen Ø3 nachbohren |
| 18 | Daempferelement x 4 (**TPU for AMS 68D**) | **stehend**: Standplatte (M5) unten, Ringebenen senkrecht | 0,16 mm | Ring 4 Bahnen (1,6 mm), massiv | 100 % | **Ja, nur innen oben**: Baumstuetze "nur auf der Bauplatte" unter dem flachen Scheitel der Ringe (ca. 22 mm, mehr als die 20-mm-Bruecke des Datenblatts) |
| 19 | Zentrierlehre | stehend, Griffsteg unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein |
| 20 | Ventilatortraeger | liegend | 0,20 mm | 4 (1,6 mm) | 40 % | Nein - 4 Einsaetze Daempfer (unten), 4 Einsaetze Zugentlastungen (oben) |
| 21 | Sockel links | **Boden unten** | 0,20 mm | 4 (1,6 mm) | 25 % gyroid | Nein - Lueftungsschlitze 3 mm im Boden sind Durchbrueche; Einsatzbloecke und Teilungsflansch stehen senkrecht; Teile ≤ 236 mm (Bett 256) |
| 22 | Sockel rechts | Boden unten | 0,20 mm | 4 (1,6 mm) | 25 % gyroid | **Ja, nur im C14-Ausschnitt**: Oberkante der Wandverduennung (47 mm breit), Stuetze "nur auf der Bauplatte"; USB-Fenster (12 mm) wird ueberbrueckt. Wanddicke am Ausschnitt vorher mit Pruefteil 30 bestaetigen |
| 23 | Sockeldeckel | **Oberseite unten** (Rippen oben) | 0,20 mm | 4 (1,6 mm) | 30 % gyroid | Nein - 4 Einsaetze M5 fuer die Daempfer |
| 24 | Anschlussplatte | Oberseite unten (Steg oben) | 0,20 mm | 4 (1,6 mm) | 30 % | Nein - Ausbrechscheibe GX16 (0,6 mm) liegt auf dem Bett, nicht durchbohren |
| 25 | Kabelkanal x 3 | Boden unten | 0,20 mm | 2 (0,8 mm) | 100 % | Nein - Wulst 0,8 mm aussen ist ein kleiner Ueberhang |
| 26 | Kabelkanal-Deckel x 3 | Oberseite unten | 0,20 mm | 2 (0,8 mm) | 100 % | Nein - Rasthaken zeigen nach oben |
| 27 | Zugentlastung x 2 | Grundplatte unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - Buegel Ø9 wird ueberbrueckt |
| 28 | Beruehrungsschutz 230 V (PETG rot oder Aufkleber) | Oberseite unten | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - Schlitze 3 mm (IP2X: Pruefsonde Ø12 kommt nicht durch) |
| 29 | Sockelfuss x 4 (**TPU for AMS 68D**) | **Kontaktflaeche unten** (Riffelung auf dem Bett), Zapfen oben | 0,16 mm | massiv | **100 %** | Nein - Widerhaken am Zapfen 45° angefast; Einstellungen wie Daempfer 18 |
| 30 | Pruefteil C14-Ausschnitt | liegend | 0,20 mm | 3 (1,2 mm) | 100 % | Nein - drei Felder 1,5 / 2,0 / 2,5 mm (1/2/3 Punkte); **zuerst drucken**, Einbaustecker einrasten, Wanddicke in `INLET["panel_t"]` eintragen |

Das Stator-Heckmodul hat seit dem Nachtrag zu Rev. 3 unten vier
Anschraubaugen und aussen den ADXL345-Sockel mit Kabelrinne. Alle drei
haben eine 45-Grad-Unterseite zum Gitterflansch hin und drucken stuetzfrei.

Gehaeusemodule (01, 06) stehend mit der Rotationsachse senkrecht drucken,
damit die Bohrung rund wird. Das Stator-Heckmodul ist 189 mm hoch
(Bauraum 256 mm) und vereint Rev.-1-Statormodul und Heckmodul.

SLS-Teile (03 Nabe, 04 Schaufeln x 9, 05 Rotoradapter, 12, 13) werden beim
Dienstleister ohne Stuetzstruktur gedruckt, Ausrichtung beliebig.
Schaufel-Hinterkante 1,0 mm (SLS-Mindestwand), runde Profilnase.
Nabe und Rotoradapter haben Erleichterungstaschen, die zur Rueckseite
offen sind: beim Dienstleister "Entpulvern mit Druckluft" angeben.
Tragende Waende ≥ 1,5 mm, Nabenring unter den Nuten 2,0 mm.

## TPU for AMS (Shore 68D) auf dem P2S mit AMS (Kronen 16/17, Daempfer 18, Sockelfuesse 29)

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

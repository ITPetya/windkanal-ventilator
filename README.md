# Windkanal-Axialventilator

Parametrischer CAD-Entwurf eines Axialventilators (Triebwerks-Bauweise) fuer
einen kleinen saugenden Schul-Windkanal. Alle Bauteile werden aus einer
zentralen Parameterdatei per CadQuery erzeugt und als STEP/STL exportiert.

Auslegungspunkt: Q = 0,30 m^3/s, Delta p_t = 250 Pa, Kanal-ID 150 mm,
n = 5500 1/min, D_Nabe = 60 mm (beide begruendet aus der Vorgabespanne
gewaehlt, s. Bericht). Rotor 9 Schaufeln, Stator 13 Leitschaufeln,
Drehrichtung von der Einlaufseite gesehen im Uhrzeigersinn.
Motor: D-Power BULLET 4108-320 mit integriertem Regler (Rev. 3),
angesteuert per Servo-PWM vom ESP32, Drehzahlregelung (PID) ueber einen
Hall-Sensor, Leistungsmessung mit INA226, Netzteil 24 V / 15 A.
Rev. 4 mit Nachtrag: Der Ventilator steht auf vier Daempferelementen aus
TPU for AMS (68D) auf einem gedruckten **Elektroniksockel** mit Netzteil
Mean Well LRS-350-24, C14-Einbaustecker (Schalter, Sicherung), ESP32 und
Kabelkanaelen; ins Geraet geht nur ein Kaltgeraetekabel, der Not-Aus ist
ein Zwischenstecker in der Zuleitung. Mit dem Diffusor ist er nur ueber
eine kurze Kupplung verbunden: eine 1-mm-Silikonhaut als glatte
Kanalwand, geschuetzt (nicht gestuetzt) von verzweigten 68D-Adern
(Bericht Abschnitt 16/17, Schaltplan `docs/Elektroschema.md`).
**230-V-Verdrahtung im Sockel nur durch oder unter Abnahme einer
Elektrofachkraft.**
Details siehe `docs/Auslegungsbericht.md`; das Design-Review mit
Vorher/Nachher-Vergleich (Rev. 1 -> Rev. 2) steht in `docs/Design-Review.md`.

Die **Steuerung** liegt unter `firmware/` (ESP32-S3, PlatformIO): PID-
Drehzahlregelung, Rampen, Sperrbereiche aus einem Resonanzlauf,
Abschaltungen mit Totmann-Funktion, Weboberflaeche fuer das Handy und
eine dokumentierte Schnittstelle fuer den Messrechner. Einstieg:
[Steuerung-Inbetriebnahme.md](docs/Steuerung-Inbetriebnahme.md).

## Projektstruktur

```
docs/              Design-Review.md          - Review Rev. 1, Schwaechen, Vergleich Rev. 2
                   review/                   - Messdaten vorher/nachher (JSON) + Vergleich
                   Auslegungsbericht.md      - Rechnung, Annahmen, Pruefergebnisse
                   Stueckliste.md            - Bauteile + Kaufteile
                   Druckempfehlungen.md      - P2S-Druckparameter je FDM-Teil
                   Montageanleitung.md       - Schritt-fuer-Schritt-Montage
                   Elektroschema.md          - Elektroniksockel Stufe 1: C14, Netzteil,
                                               Sicherungen, Querschnitte, Firmware-
                                               Aenderungen (Rev. 4 Nachtrag)
                   Steuerung-Hardware.md     - Schaltplan, Pinbelegung, Not-Aus, BOM
                   Steuerung-Inbetriebnahme.md - Inbetriebnahme, Reglerabstimmung,
                                               Resonanzlauf, Fehlersuche
                   Steuerung-API.md          - REST/WebSocket fuer den Messrechner
params/            zentrale Parameterdatei (parameters.py)
scripts/           ein Python-Skript pro Bauteil + Baugruppe + Pruefskript
                   + design_review.py (misst Schaufelwerte, Spitzenspiel,
                   Rundheit STEP/STL/GLB an der Geometrie), festigkeit.py
                   (Fliehkraft), schwingung.py (Eigenfrequenzen auf den
                   Daempfern, Kupplung, Kippen), _haut_fe.py (FE der Haut
                   mit Adern), _explosion.py / _explosion_check.py
                   (gestaffelte Explosion, Netzkollision), _sockel.py
                   (Elektroniksockel), abstaende.py (rotierend/stehend)
out/               generierte STEP/STL-Dateien (Ergebnis von generate_all.py)
web/               mobiler 3D-Viewer (statische Seite, three.js, Port 8080)
deploy/            systemd-Unit + Installationsskript fuer den 3D-Viewer
firmware/          Steuerung fuer den ESP32-S3 (PlatformIO)
                   lib/core/                 - Regelung, Rampen, Sperrbereiche,
                                               Abschaltungen, Signalanalyse,
                                               Resonanzauswertung, Simulation
                                               (ohne Arduino, auf dem Rechner testbar)
                   src/hal/                  - ESC, Hall, INA226, ADXL345, DS18B20
                   src/net/                  - LittleFS, WLAN, Webserver, API, OTA
                   data/www/                 - Weboberflaeche (kein CDN)
                   test/                     - Rechnertests (9 Suiten, 1306 Pruefungen)
```

## Einrichtung der Umgebung

Getestet auf Raspberry Pi OS (Debian 13, aarch64), Python 3.13.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Fehlt `libGL.so.1` (Fehler beim `import cadquery`), das Paket `libgl1`
installieren (`sudo apt install libgl1`).

CadQuery installiert sich auf Raspberry Pi OS ueber vorgefertigte
aarch64-Wheels von [piwheels](https://www.piwheels.org) - ein Miniforge/conda-
Umweg ist auf diesem System nicht erforderlich. Funktionstest:

```bash
python scripts/_env_test_cylinder.py
```
erzeugt `out/test/test_cylinder.step` und `.stl`.

## Alle Bauteile neu erzeugen

```bash
source .venv/bin/activate
python scripts/generate_all.py
```

Erzeugt alle Einzelteile, die Baugruppe (`out/assembly/Baugruppe.step`),
die Viewer-Daten (`web/assets/`) und fuehrt das Pruefskript aus. Ergebnis der Pruefungen steht am Ende der
Konsolenausgabe und in `docs/Auslegungsbericht.md`, Abschnitt "Pruefergebnisse".

## Motor vermessen (vor dem ersten Druck von Rotor- und Motoradapter)

Fuer den D-Power BULLET 4108-320 sind nur Durchmesser (47 mm), Laenge
(35,9 mm) und Welle (Ø4) bekannt. Alle anderen Masse stehen als
**ANNAHME** in `params/parameters.py` im Block `MOTOR = dict(...)`.
Am Motor messen (Messschieber, am besten am Ersatzmotor) und dort
eintragen:

| Parameter | Was messen | Annahme |
|---|---|---|
| `base_mount_pcd`, `base_mount_count`, `base_mount_thread` | Gewindeloecher auf der Unterseite (Montageflaeche hinten): Anzahl, Gewinde (M2,5/M3), Lochkreis = Abstand zweier gegenueberliegender Loecher (Mitte-Mitte; bei ungleichem Kreuzmuster beide Abstaende notieren) | 4x M3, 25 mm |
| `base_screw_max_depth` | Gewindetiefe dieser Loecher (Tiefenmass oder Schraube mit Markierung) | 3 mm |
| `bell_mount_pcd`, `bell_mount_count`, `bell_mount_thread` | Gewindeloecher in der Stirnflaeche der rotierenden Glocke (vorn); falls keine vorhanden: Propelleradapter/Spannzange vermessen und melden | 4x M3, 19 mm |
| `bell_screw_max_depth` | Gewindetiefe in der Glockenstirn | 3 mm |
| `shaft_front` | Wellenueberstand vor der Glockenstirn (ohne Spannzange) | 15 mm |
| `shaft_rear` | Wellenstummel hinten (0, wenn buendig) | 0 mm |
| `base_length`, `base_od` | Laenge und Ø des **stehenden** hinteren Gehaeuseteils (Reglerteil): Glocke von Hand drehen, Trennfuge suchen, von dort bis zur Unterseite messen | 12 mm, Ø47 |
| `flash_port_r`, `flash_port_deg` | Lage des Flash-Anschlusses auf der Unterseite: Abstand von der Wellenmitte, Winkel zum ersten Befestigungsloch | r 5 mm |
| `reverse_switch_r`, `reverse_switch_deg` | Lage des Reverse-Schalters (ggf. am Kabel statt am Gehaeuse - dann `r = 0` lassen und notieren) | r 5 mm |
| `CABLES.power_od`, `signal_od` | Aussen-Ø der beiden Versorgungsleitungen und des Signalkabels | 4,4 / 3,2 mm |

Danach:

```bash
python scripts/generate_all.py      # alle Teile, Baugruppe, Viewer, Pruefskript
```

Das Pruefskript meldet, wenn sich etwas nicht mehr verträgt, z. B. weniger
als 1,0 mm Abstand zwischen drehenden und stehenden Teilen, Flash-Anschluss
ausserhalb des Mittelfensters im Motoradapter oder ein zu voller
Kabelkanal. Geaendert werden dann automatisch nur Rotoradapter (05),
Motoradapter (07) und gegebenenfalls die Achslage (01, 06).

## Schaufelnut-Spiel bestimmen (vor der Bestellung von Nabe und Schaufeln)

Die Spielpassung zwischen Schaufelfuss und Nabennut haengt vom
SLS-Dienstleister ab. Deshalb zuerst nur die beiden Pruefstuecke
bestellen:

- **12 Pruefstueck Schaufelfuss**: Plattform + Schwalbenschwanz in
  Originalgeometrie, **ohne Vapor Smoothing** (wie die Schaufeln).
- **13 Pruefstueck Nabensegment**: Nabenausschnitt in voller Laenge mit
  drei Nuten aus demselben Schneidkoerper wie die Nabe, nur mit
  anderem Spiel je Seite (`TESTPIECES.nabensegment_clearances`):

  | Punkte auf der Vorderseite | Spiel je Seite |
  |---|---|
  | 1 | 0,08 mm |
  | 2 | 0,125 mm (aktueller Standard) |
  | 3 | 0,18 mm |

  Die Nuten liegen im echten Teilungsabstand der Nabe (40°), die Stege
  dazwischen sind so breit wie an der Nabe.

Pruefen (Teile entgratet, pulverfrei, Raumtemperatur):

1. Fuss von der offenen Rueckseite in jede Nut schieben, bis er an der
   geschlossenen Stirn anliegt. Nicht drücken oder klopfen.
2. Bewerten:
   - **zu eng**: nur mit Kraft oder gar nicht hinein, oder er bleibt
     stecken.
   - **passt**: laesst sich ueber die ganze Laenge von Hand mit
     leichtem, gleichmaessigem Widerstand schieben, faellt nicht von
     selbst heraus, wenn man das Segment mit der offenen Seite nach
     unten haelt, und kippelt quer zur Nut hoechstens fuehlbar, aber
     nicht sichtbar. Die Plattform schliesst buendig mit dem
     Nabenzylinder ab (Fingernagel oder Lineal ueber die Fuge).
   - **zu weit**: faellt heraus oder klappert sichtbar quer zur Nut.
3. Die **engste Nut, die "passt"**, nehmen. Liegt die Grenze zwischen
   zwei Nuten (die eine knapp zu eng, die naechste schon locker), den
   Mittelwert nehmen, z. B. 0,10 oder 0,15 mm.
4. Den Wert in `params/parameters.py` eintragen:

   ```python
   BLADE_ROOT = dict(
       ...
       clearance_per_side=0.125,    # <- gemessener Wert, z. B. 0.08 oder 0.18
   ```

   und `python scripts/generate_all.py` laufen lassen. Neu erzeugt
   werden die Nabe (03) und Pruefstueck 13; die Schaufeln (04) bleiben
   gleich, denn das Spiel sitzt nur in der Nut. Das Pruefskript prueft,
   dass der Wert im Bereich 0,08-0,18 mm liegt, und rechnet den
   Festigkeitsnachweis der Nabenstege mit dem neuen Wert.
5. Passt **keine** Nut (alle zu eng oder alle zu weit), die drei Werte in
   `TESTPIECES["nabensegment_clearances"]` um 0,05-0,1 mm verschieben und
   Pruefstueck 13 neu bestellen.

## Mobiler 3D-Viewer

`web/` ist eine statische Seite (three.js, keine Build-Tools, three.js
selbst liegt unter `web/vendor/` und wird nicht per CDN geladen) zum
Betrachten der Baugruppe auf dem Handy: drehen/zoomen/verschieben per
Touch, Schnittansicht (Laengs-/Querschnitt mit farbig gefuellter
Schnittflaeche), Explosionsansicht, Bauteilliste zum Ein-/Ausblenden und
Antippen fuer Name/Werkstoff/Verfahren/Masse.

Die GLB-Dateien und `web/assets/parts.json` (Name, Datei, Werkstoff,
Verfahren, Montagereihenfolge, Begrenzungsquader je Bauteil) neu
erzeugen:

```bash
source .venv/bin/activate
python scripts/export_viewer_assets.py
```

Lokal testen (ohne systemd):

```bash
python3 web/serve.py
```
dann `http://<diese-Adresse>:8080/` im Browser oeffnen.

### Als Dienst einrichten (Autostart nach Neustart)

```bash
sudo bash deploy/install.sh
```

Installiert `deploy/windkanal-viewer.service` nach
`/etc/systemd/system/`, aktiviert und startet ihn. Danach ist der
Viewer unter Port 8080 erreichbar, auch nach einem Reboot. Logs:
`journalctl -u windkanal-viewer -f`.

## Steuerung (Firmware)

Eigener Abschnitt mit Begruendung der Plattformwahl und
Verzeichnisuebersicht: [firmware/README.md](firmware/README.md).

```bash
cd firmware
pio test -e native                  # Rechnertests, keine Hardware noetig
pio run  -e esp32s3                 # uebersetzen
pio run  -e esp32s3 -t upload       # Firmware aufspielen
pio run  -e esp32s3 -t uploadfs     # Weboberflaeche aufspielen (nicht vergessen)
pio run  -e esp32s3-ota -t upload   # spaeter: Update ueber WLAN
```

Ist kein Systemcompiler fuer `pio test -e native` vorhanden, uebersetzt
`bash firmware/test/run_host_tests.sh` die Tests mit g++, clang++ oder
`python -m ziglang c++`.

Danach `http://windkanal.local/` im Handy oeffnen. Beim ersten Start
oeffnet der ESP32 einen eigenen Zugangspunkt `Windkanal-Ventilator`.

**Was die Steuerung ohne Hardware kann:** Im Simulationsbetrieb
(*System* -> *Simulationsbetrieb*) rechnet sie Drehzahl, Strom,
Temperatur und Vibration aus einem Modell - mit zwei kuenstlichen
Resonanzen bei etwa 2900 und 4700 1/min, an denen sich der
Resonanzlauf gefahrlos ueben laesst.

**Sicherheitsregeln, die in der Firmware fest verdrahtet sind:**

- Der Not-Aus ist ein Not-Aus-Zwischenstecker mit Wiederanlaufschutz in
  der Zuleitung und trennt das ganze Geraet vom Netz, unabhaengig vom ESP32
  (Rev. 4 Nachtrag, `docs/Elektroschema.md`).
- Nach jedem Neustart ist der Motor gesperrt; Start nur nach
  ausdruecklicher Freigabe.
- Kommt laenger als 2 s kein Lebenszeichen von der Oberflaeche oder
  einem API-Client, faehrt der Motor herunter (gilt auch fuer den
  Messrechner, s. `docs/Steuerung-API.md`).
- Jede Drehzahlaenderung laeuft ueber die Rampe; Sperrbereiche werden
  mit der hoechsten Rampe durchfahren und nie darin verweilt.
- Ein Sollwert in einem Sperrbereich wird auf die naechste zulaessige
  Drehzahl verschoben und das angezeigt.
- Bei einem schweren Fehler geht im selben Regeltakt das
  Leerlaufsignal heraus; eine Stoerung quittiert sich nie von selbst.
- 6600 1/min nur im Pruefmodus nach Eingabe des Bestaetigungsworts.

## Status

- [x] Etappe 1: Umgebung
- [x] Etappe 2: Auslegungsrechnung und Bericht
- [x] Etappe 3: Parameterdatei
- [x] Etappe 4: Bauteile
- [x] Etappe 5: Baugruppe und Pruefskript
- [x] Etappe 6: Stueckliste, Druckempfehlungen, Montageanleitung
- [x] Mobiler 3D-Viewer (web/, als systemd-Dienst auf Port 8080)
- [x] Etappe F1: PlatformIO-Projekt, Plattformwahl begruendet, Pinbelegung,
      Schaltplan und Elektronik-Stueckliste (`docs/Steuerung-Hardware.md`)
- [x] Etappe F2: Regelung, Rampen, Sperrbereiche, Abschaltungen,
      Konfiguration, Ereignisprotokoll - alles ohne Arduino und auf dem
      Rechner testbar
- [x] Etappe F3: Sensortreiber (ESC, Hall, INA226, ADXL345 mit 3200 Hz,
      DS18B20), Ordnungsanalyse, Simulationsmodell, Resonanzlauf
- [x] Etappe F4: Anwendung, WLAN, Webserver, REST/WebSocket-API, OTA
- [x] Etappe F5: Weboberflaeche fuer das Handy (LittleFS, 72 kB)
- [x] Etappe F6: Schnittstellenbeschreibung und Inbetriebnahmeanleitung
      (`docs/Steuerung-API.md`, `docs/Steuerung-Inbetriebnahme.md`)
- [x] Rev. 4, Nachtrag: Silikonhaut 1 mm ohne Stuetze (Varianten-
      vergleich, Adern nur Schutz, Kupplung 134 g / 49 mm), Elektroniksockel
      mit LRS-350-24, C14, Beruehrungsschutz, ESP32-DevKit, TPU-Fuessen und
      C14-Pruefteil (Teile 21-30); Firmware-Umstellung auf den klassischen
      ESP32 in `docs/Elektroschema.md` Abschnitt 7 beschrieben, nicht umgesetzt
- [x] Rev. 4: gestaffelte Explosionsansicht (Wege aus der Geometrie,
      Netzkollision geprueft), Kupplung aus Gummihaut + TPU-for-AMS-68D-
      Adern (127 g statt 585 g, 41 mm statt 131 mm), Grundgestell mit
      Daempferelementen, Netzteil, Elektronikgehaeuse, Not-Aus-Relais und
      Kabelkanaelen (`docs/Elektroschema.md`); Firmware-Aenderungen dafuer
      sind in `docs/Elektroschema.md` Abschnitt 7 beschrieben, nicht umgesetzt
- [x] Rev. 3, Nachtrag: Schwingungsentkopplung (Kupplung, Staender,
      Daempferfuesse, alle Eigenfrequenzen < 30 Hz nominal), Sensorhalter
      ADXL345 und DS18B20, TPU-Druckempfehlungen
- [x] Rev. 3: realer Motor (D-Power BULLET 4108-320, integrierter Regler),
      Kuehlluftweg, groesserer Kabelkanal, erleichterte SLS-Teile,
      ESP32-Ansteuerung/PID/INA226 dokumentiert - Motormasse noch
      ANNAHME, siehe "Motor vermessen"
- [x] Rev. 2: Design-Review und Ueberarbeitung (Rotor/Stator neu ausgelegt,
      Gehaeuse vereinfacht, echte Kreisgeometrie, feine Vernetzung,
      Explosionsansicht korrigiert) - siehe `docs/Design-Review.md`

Design-Review erneut ausfuehren und mit dem Stand von Rev. 1 vergleichen:

```bash
python scripts/design_review.py docs/review/review_nachher.json
python scripts/review_vergleich.py docs/review/review_vorher.json \
       docs/review/review_nachher.json > docs/review/vergleich.md
```

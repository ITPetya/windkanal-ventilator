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
Der Ventilator steht auf eigenen TPU-Daempferfuessen und ist mit dem
Diffusor nur ueber eine Kupplung verbunden: aussen ein TPU-Faltenbalg,
innen ein Gummiband als glatte Kanalwand (Bericht Abschnitt 16).
Details siehe `docs/Auslegungsbericht.md`; das Design-Review mit
Vorher/Nachher-Vergleich (Rev. 1 -> Rev. 2) steht in `docs/Design-Review.md`.

## Projektstruktur

```
docs/              Design-Review.md          - Review Rev. 1, Schwaechen, Vergleich Rev. 2
                   review/                   - Messdaten vorher/nachher (JSON) + Vergleich
                   Auslegungsbericht.md      - Rechnung, Annahmen, Pruefergebnisse
                   Stueckliste.md            - Bauteile + Kaufteile
                   Druckempfehlungen.md      - P2S-Druckparameter je FDM-Teil
                   Montageanleitung.md       - Schritt-fuer-Schritt-Montage
params/            zentrale Parameterdatei (parameters.py)
scripts/           ein Python-Skript pro Bauteil + Baugruppe + Pruefskript
                   + design_review.py (misst Schaufelwerte, Spitzenspiel,
                   Rundheit STEP/STL/GLB an der Geometrie), festigkeit.py
                   (Fliehkraft), schwingung.py (Eigenfrequenzen auf den
                   Fuessen, Kupplung), abstaende.py (rotierend/stehend)
out/               generierte STEP/STL-Dateien (Ergebnis von generate_all.py)
web/               mobiler 3D-Viewer (statische Seite, three.js, Port 8080)
deploy/            systemd-Unit + Installationsskript fuer den 3D-Viewer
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

## Status

- [x] Etappe 1: Umgebung
- [x] Etappe 2: Auslegungsrechnung und Bericht
- [x] Etappe 3: Parameterdatei
- [x] Etappe 4: Bauteile
- [x] Etappe 5: Baugruppe und Pruefskript
- [x] Etappe 6: Stueckliste, Druckempfehlungen, Montageanleitung
- [x] Mobiler 3D-Viewer (web/, als systemd-Dienst auf Port 8080)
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

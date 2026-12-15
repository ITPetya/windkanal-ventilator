# Projekt Windkanal – Turbine (Axialventilator)

> **Status: BETA.** Konstruktion und Rechnung sind vollständig dokumentiert und
> geprüft (Prüfskript, Berechnungs-PDF). Ein vollständiger Nachbau ist noch nicht
> erprobt. Teile mit dem Status „freigegeben“ stehen in `druckfreigabe/`.
>
> **Lizenz:** Konstruktion und Dokumentation **CC BY-SA 4.0**
> (`LICENSE-CC-BY-SA-4.0.txt`), Software **MIT** (`LICENSE`).

Das Projekt Windkanal besteht aus drei Projekten und einem Adapter:

| Projekt | Inhalt | Ort |
|---|---|---|
| **Turbine** | Axialventilator mit Steuerung, saugt den Kanal leer | dieses Repository (`scripts/`, `params/`, `firmware/`, `docs/`) |
| **Windkanal** | Einlauf, Beruhigungskammer, Düse, Messstrecke 100 x 100, Auslass | `konstruktion-hand/` (Handkonstruktion) |
| **Messeinrichtung** | Waage, Halter, Fanggitter, Versuchskammer | Zweig `messeinrichtung` (Viewer: Reiter „Mess“) |
| **Adapter** | parametrischer Adapter für gekaufte Antriebe (Rohrventilator, EDF, PC-Lüfter) | `adapter/` (OpenSCAD) |

Die Turbine gibt es in zwei Varianten der Stromversorgung:

- **Budget**: Netzteil Mean Well LRS-350-24 im Steuerkasten 22, 230 V im Gerät.
  Verdrahtung nur durch oder mit Abnahme einer Elektrofachkraft.
- **Plug and Play** (Rev. 9): fertiges Tischnetzteil Mean Well GST280A24 (CE)
  und Steuerkasten 40. Im Gerät gibt es nur 24 V. Gleiche Elektronik, gleicher
  Deckel mit Display (`docs/Elektroschema.md` Abschnitt 8).

**Sicherheit:** Das Laufrad dreht mit 5500 1/min. Betrieb nur mit Containmentblech,
Einlass- und Auslassgitter, nie in der Rotorebene stehen. Warnschild 41 bzw. der
Aufkleber `docs/pdf/Warnschild_Berstgefahr.pdf` gehört in die Rotorebene.
Konzept für Kontakte „Schutzeinrichtungen montiert“: `docs/Konzept_Schutzkontakte.md`.

Parametrischer CAD-Entwurf eines Axialventilators (Triebwerks-Bauweise) fuer
einen kleinen saugenden Windkanal. Alle Bauteile werden aus einer
zentralen Parameterdatei per CadQuery erzeugt und als STEP/STL exportiert.

Auslegungspunkt: Q = 0,30 m^3/s, Delta p_t = 250 Pa, Kanal-ID 150 mm,
n = 5500 1/min, D_Nabe = 60 mm (beide begruendet aus der Vorgabespanne
gewaehlt, s. Bericht). Rotor 9 Schaufeln, Stator 13 Leitschaufeln,
Drehrichtung von der Einlaufseite gesehen im Uhrzeigersinn.
Motor: D-Power BULLET 4108-320 mit integriertem Regler (Rev. 3),
angesteuert per Servo-PWM vom ESP32, Drehzahlregelung (PID) ueber einen
Hall-Sensor, Leistungsmessung mit INA226, Netzteil 24 V / 15 A.
Rev. 5: Der Ventilator steht auf vier Daempferelementen aus TPU for AMS
(68D) auf einer flachen **Fussplatte** (Achse 169 mm ueber dem Tisch).
Daneben steckt werkzeuglos der **Steuerkasten** (ein Druckteil) mit
Netzteil Mean Well LRS-350-24, C14-Einbaustecker (Schalter, Sicherung),
klassischem ESP32-DevKit, DC/DC-Wandler und Kabelkanaelen; zum Ventilator
gehen nur GX16-8 (Signale) und XT60 (Motor). Ins Geraet geht nur ein
Kaltgeraetekabel, der Not-Aus ist ein Zwischenstecker in der Zuleitung
(Rev. 6: fest am Geraet auf der Not-Aus-Platte 33 an der Bedienseite).
Mit dem Diffusor ist der Ventilator nur ueber eine kurze Kupplung
verbunden: eine 1-mm-Silikonhaut als glatte Kanalwand, geschuetzt (nicht
gestuetzt) von verzweigten 68D-Adern; ohne Kanal laeuft er nur mit
Einlaufschutz (Duese 31 + Gitter 32). Rev. 7: hinter dem Schutzgitter ein
**Austrittsdiffusor** (Ø161 -> Ø220, 2θ = 12°, Teile 34-39) auf eigenen
Saetteln, nur ueber eine lose Silikonmanschette mit dem Ventilator
verbunden (Bericht 17.8). Bericht Abschnitt 16/17, Schaltplan
`docs/Elektroschema.md`.
**230-V-Verdrahtung im Steuerkasten nur durch oder unter Abnahme einer
Elektrofachkraft.**
Details siehe `docs/Auslegungsbericht.md`; das Design-Review mit
Vorher/Nachher-Vergleich (Rev. 1 -> Rev. 2) steht in `docs/Design-Review.md`.

Die **Steuerung** liegt unter `firmware/` (ESP32-DevKitC V4, PlatformIO): PID-
Drehzahlregelung, Rampen, Sperrbereiche aus einem Resonanzlauf,
Abschaltungen mit Totmann-Funktion, Weboberflaeche fuer das Handy und
eine dokumentierte Schnittstelle fuer den Messrechner. Einstieg:
[Steuerung-Inbetriebnahme.md](docs/Steuerung-Inbetriebnahme.md).

## Lizenz, Sicherheit und Stand

**Vorabversion (BETA), Firmware 0.9.0-beta.** Erprobt, aber nicht
abgenommen. Niemals unbeaufsichtigt betreiben.

| Was | Lizenz |
|---|---|
| Firmware und Weboberflaeche (`firmware/`) | MIT, siehe [`firmware/LICENSE`](firmware/LICENSE) |
| Konstruktion, CAD, Zeichnungen, Dokumentation | CC BY-SA 4.0, siehe [`LICENSE`](LICENSE) |
| Drittbibliotheken | eigene Lizenzen, siehe [`firmware/THIRD_PARTY.md`](firmware/THIRD_PARTY.md) |

Namensnennung: "Die Projektautoren des Windkanal-Ventilators".

> ### ⚠ Berstgefahr
>
> Der Rotor besteht aus 3D-gedruckten Teilen und dreht mit ueber
> 5000 1/min. Er kann zerbersten.
>
> **Nur mit montiertem Containmentblech, vollstaendig verschlossenem
> Gehaeuse und Schutzgittern an Einlass und Auslass einschalten. Nicht
> in der Rotorebene aufhalten.**
>
> Der Not-Aus ist ein **netzseitiger Zwischenstecker** und von der
> Steuerung unabhaengig. Er ist nicht optional.
>
> Die Gasgrenze von 71,6 % (rechnerisch 5500 1/min) ist freigegeben
> und laesst sich **durch keine Einstellung anheben** - nicht in der
> Oberflaeche, nicht per JSON. Bei 100 % waeren es hochgerechnet rund
> 7800 1/min. Der Abstand dazwischen ist kein Reglerspielraum, sondern
> der Grund, warum das Laufrad ganz bleibt.
>
> Nachbau auf eigene Verantwortung. Es gibt keine Gewaehrleistung.

> ### ⚠ Burst hazard (English)
>
> The rotor is made of 3D-printed parts and turns at over 5000 rpm. It
> can burst. **Only switch on with the containment ring fitted, the
> housing fully closed, and guards on the inlet and outlet. Do not
> stand in the plane of the rotor.** The emergency stop is a
> mains-side inline plug, independent of the controller, and it is not
> optional. Build at your own risk; there is no warranty.

Die Weboberflaeche ist zweisprachig (Deutsch, Englisch, umschaltbar).
Dokumentation und Quelltextkommentare sind deutsch - siehe
[`firmware/README.md`](firmware/README.md), Abschnitt "Sprache".

---

## Projektstruktur

```
druckfreigabe/     Freigegebene Druckteile je Druckplatte (PDF, stl, stp), Status in docs/Bauteilstatus.md
konstruktion-hand/ Handkonstruktion des Windkanals (Einlauf, Kammer, Duese,
                   Messstrecke, Auslass) als STL/STEP; nur lesen, Aenderungswuensche
                   in AENDERUNGSWUENSCHE.md
adapter/           Adapter fuer gekaufte Antriebe: windkanal_adapter.scad (Customizer,
                   MakerWorld), Presets (JSON), STL/STEP je Preset, README
docs/              Design-Review.md          - Review Rev. 1, Schwaechen, Vergleich Rev. 2
                   review/                   - Messdaten vorher/nachher (JSON) + Vergleich
                   Auslegungsbericht.md      - Rechnung, Annahmen, Pruefergebnisse
                   pdf/Berechnungen_*.pdf    - Berechnungsdokumentation (Typst, automatisch;
                                               aeltere Revisionen bleiben liegen)
                   pdf/src/                  - Typst-Vorlage + Datendatei daten.json
                   Stueckliste.md            - Bauteile + Kaufteile
                   Druckempfehlungen.md      - P2S-Druckparameter je FDM-Teil
                   Montageanleitung.md       - Schritt-fuer-Schritt-Montage
                   Elektroschema.md          - Steuerkasten Stufe 1 (Budget: C14, LRS-350;
                                               Plug and Play: Tischnetzteil, Abschnitt 8),
                                               Sicherungen, Querschnitte, GX16-8-
                                               Belegung Stufe 1/2 (Rev. 5)
                   Konzept_Schutzkontakte.md - Kontakte "Schutzeinrichtungen montiert" (Konzept)
                   pdf/Warnschild_Berstgefahr.pdf - Aufkleber-Vorlage (Typst, src/warnschild.typ)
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
                   (Fussplatte + Steuerkasten), abstaende.py (rotierend/stehend),
                   _erste_schicht.py (Auflage in der ersten Schicht),
                   export_simulation.py (Daten fuer den Viewer-Tab Simulation),
                   berechnungen.py + pruefe_berechnungen.py (Berechnungs-PDF)
out/               generierte STEP/STL-Dateien (Ergebnis von generate_all.py)
web/               mobiler 3D-Viewer (statische Seite, three.js, Port 8080)
deploy/            systemd-Unit + Installationsskript fuer den 3D-Viewer
firmware/          Steuerung fuer das ESP32-DevKit (PlatformIO)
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
Zum Schluss entsteht die Berechnungsdokumentation als PDF (naechster Abschnitt).
Ausserdem: Adapter (`adapter/`: STEP und Abschaetzung immer, STL nur wenn OpenSCAD
gefunden wird, z. B. `OPENSCAD=/usr/bin/openscad python scripts/generate_all.py`) und die
Aufkleber-Vorlage `docs/pdf/Warnschild_Berstgefahr.pdf`. Die Systemansicht des Viewers
(Turbine, Kanal, Messeinrichtung) erzeugt `python scripts/export_viewer_systeme.py`.

## Berechnungsdokumentation (PDF)

`docs/pdf/Berechnungen_aktuell.pdf` enthaelt alle Nachweise (Anforderungen,
Druckbudget, Aerodynamik, Wirkungsgrade, Kennlinie, Festigkeit, Containment,
Waerme, Toleranzen, Schwingungen, Elektrik, Werkstoffe, Pruefergebnisse,
offene Punkte) jeweils nach dem Schema Aufgabe - gegeben - gesucht - Formel
mit Quelle - Einsetzen - Ergebnis - Bewertung. Daneben bleibt je Revision
`docs/pdf/Berechnungen_Rev<N>.pdf` liegen (N = `REVISION` in
`params/parameters.py`; fuer eine neue Revision dort hochzaehlen und den
Commit der alten Revision in `REV_COMMITS` eintragen - der Revisionsvergleich
liest deren Parameterdatei aus git).

Gesetzt wird mit [Typst](https://typst.app). Der Compiler kommt als
Python-Paket mit fertigen Wheels fuer x86_64 und aarch64 (Raspberry Pi) und
ist in `requirements.txt` enthalten:

```bash
pip install typst==0.15.2 pypdf==7.3.0      # schon in requirements.txt
python scripts/pruefskript.py               # schreibt out/pruefergebnis.json
python scripts/berechnungen.py              # docs/pdf/src/daten.json -> PDF
python scripts/pruefe_berechnungen.py       # PDF passt zur Parameterdatei?
```

Alternativ das eigenstaendige Typst-Programm (Release-Archiv
`typst-aarch64-unknown-linux-musl.tar.xz` von GitHub, oder `cargo install
typst-cli`) - dann nach `python scripts/berechnungen.py` auch von Hand:
`typst compile docs/pdf/src/berechnungen.typ docs/pdf/Berechnungen_aktuell.pdf`.

Alle Zahlen kommen aus `params/`, den Auslegungsfunktionen und
`out/pruefergebnis.json`; `berechnungen.py` schreibt sie nach
`docs/pdf/src/daten.json`, die Vorlage `berechnungen.typ` enthaelt nur Text und
Form. Jede Seite zeigt Revision, Commit, Datum und die Kennung der
Parameterdatei (SHA-256 ueber `params/*.py`, auch in den PDF-Metadaten).
`pruefe_berechnungen.py` vergleicht diese Kennung mit der aktuellen
Parameterdatei und bricht `generate_all.py` bei Abweichung ab. Der Commit im
PDF ist der Stand, auf dem erzeugt wurde ("+ Aenderungen": params/ oder
scripts/ waren nicht eingecheckt) - das PDF kann den Commit, mit dem es selbst
eingecheckt wird, nicht kennen.

## Motor vermessen (vor dem ersten Druck von Rotor- und Motoradapter)

Fuer den D-Power BULLET 4108-320 waren nur Durchmesser (47 mm), Laenge
(35,9 mm) und Welle (Ø4) bekannt. **Am 12.12.2026 gemessen** (Rev. 8):
Glockenstirn 4 x M3 auf Lochkreis 12,0 (8,5 mm zwischen benachbarten
Loechern), Welle Ø4 steht 6,0 mm vor, Grundplatte 4 x M3 auf Lochkreis
25 bestaetigt. **Am 14.12.2026 gemessen** (Rev. 10): Gewindetiefen
(Glocke 8 mm, Grundplatte 4 mm), Reglerteil ca. 17 mm, Lage von
Flash-Anschluss und Reverse-Schalter (am Mantel). Offen ist nur noch deren
axiale Lage (Klaerungsliste A3). Alle Werte im Block `MOTOR = dict(...)`
in `params/parameters.py`:

| Parameter | Was messen | Stand |
|---|---|---|
| `base_mount_pcd`, `base_mount_count`, `base_mount_thread` | Gewindeloecher auf der Unterseite (Montageflaeche hinten) | **gemessen 12.12.2026: 4x M3, 25 mm** |
| `base_screw_max_depth` | Gewindetiefe dieser Loecher (Tiefenmass oder Schraube mit Markierung) | **gemessen 14.12.2026: 4 mm**; Motorschrauben M3 x 12 greifen 3,0 mm |
| `bell_mount_pcd`, `bell_mount_count`, `bell_mount_thread` | Gewindeloecher in der Stirnflaeche der rotierenden Glocke (vorn) | **gemessen 12.12.2026: 4x M3, 12 mm** |
| `bell_screw_max_depth` | Gewindetiefe in der Glockenstirn (dahinter die Wicklung!) | **gemessen 14.12.2026: 8 mm**; Rotoradapter 05 mit M3 x 16, Einschraubtiefe 7,0 mm |
| `shaft_front` | Wellenueberstand vor der Glockenstirn (ohne Spannzange) | **gemessen 12.12.2026: 6 mm** |
| `shaft_rear` | Wellenstummel hinten (0, wenn buendig) | 0 mm |
| `base_length`, `base_od` | Laenge und Ø des **stehenden** hinteren Gehaeuseteils (Reglerteil): Glocke von Hand drehen, Trennfuge suchen, von dort bis zur Unterseite messen | **gemessen 14.12.2026: ca. 17 mm**, Ø47 |
| `flash_port_cw_deg`, `reverse_switch_cw_deg` | Lage von Flash-Anschluss und Reverse-Schalter | **gemessen 14.12.2026:** beide am **Mantel** des Reglerteils, 90 bzw. 190 Grad im Uhrzeigersinn von den Kabeln (Blick auf die Unterseite). Im Modell 315 / 215 Grad (Bericht Abschnitt 21) |
| `side_axial`, `side_protrusion` | Abstand von Flash-Anschluss und Reverse-Schalter zur Grundplatte (axial), Ueberstand ueber Ø47 | **offen** (ANNAHME ganze Hoehe 0-17 mm, 1 mm) |
| `CABLES.power_od`, `signal_od` | Aussen-Ø der beiden Versorgungsleitungen und des Signalkabels | 4,4 / 3,2 mm |

Danach:

```bash
python scripts/generate_all.py      # alle Teile, Baugruppe, Viewer, Pruefskript
```

Das Pruefskript meldet, wenn sich etwas nicht mehr verträgt, z. B. weniger
als 1,0 mm Abstand zwischen drehenden und stehenden Teilen, eine zu lange
Schraube in Glocke oder Grundplatte oder ein zu voller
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

## Gehaeusebohrung messen (Pruefring 10, Schrumpfvorhalt)

Die Bohrung Ø150 bestimmt das Spitzenspiel (0,75 mm). Gedrucktes PETG
kommt in der Bohrung etwas kleiner heraus; deshalb sind alle Kanal-
bohrungen (01, 06, 09, 10, 16, 17, 31, 32) im CAD um `FDM_BORE_COMP`
(`params/parameters.py`, derzeit **+0,15 mm** im Durchmesser) groesser
gezeichnet. Gemessen am ersten Pruefring (ohne Vorhalt): 149,70 /
149,70 / 150,15 / 149,85 / 149,95 / 149,65, Mittel 149,83.

1. Pruefring 10 drucken wie die Gehaeusemodule: stehend, **4 Wandlinien**,
   Naht innen und aussen an die **Kerbe** malen, Scarf-Naht
   (Druckempfehlungen). Mindestens 2 h abkuehlen lassen.
2. Nahtwulst in der Bohrung flach abschaben (Wand an der Naht so dick
   wie daneben).
3. Ring **flach auf den Tisch legen**, nicht in der Hand halten. Er ist
   sehr biegeweich: 2 N Messkraft verformen ihn um ca. 1 mm (Bericht 11).
   Innenmessschenkel des Messschiebers **ohne Druck** anlegen, nur bis
   sie anliegen.
4. 6 Durchmesser messen, beginnend **an der Kerbe (0 Grad)**, dann alle
   30 Grad weiter (0/30/60/90/120/150 Grad), jeweils in halber Hoehe.
   Zusaetzlich den Aussendurchmesser an zwei Stellen (Soll 158,0) und die
   Wanddicke an der Naht und daneben.
5. Mittelwert bilden:
   - **150,00 ± 0,05 mm:** passt, nichts aendern.
   - Sonst `FDM_BORE_COMP` um die Abweichung korrigieren:
     neu = alt + (150,00 - Mittelwert). Beispiel Mittel 149,92 ->
     0,15 + 0,08 = 0,23.
   - Ist der Aussendurchmesser um x zu klein, `FDM_SHAFT_COMP = x`
     eintragen (betrifft nur die Zentrierlehre 19).
   - Die Spanne (groesster - kleinster Wert) am losen Ring ist kein Mass
     fuer das Einlaufmodul (das ist ca. 10-mal steifer); Spanne > 0,5 mm
     trotz vorsichtigen Messens: am gedruckten Einlaufmodul (01) noch
     einmal messen, bevor Laufrad und Gehaeuse verheiratet werden.
6. `python scripts/generate_all.py` - das Pruefskript prueft Vorhalt und
   Toleranzbudget (Abschnitt 2).

## Kaufteile vermessen (vor dem Druck des Steuerkastens)

Alle Masse stehen als Parameter in `params/parameters.py`; ANNAHMEN dort
und hier markiert. Nach dem Messen nur den Parameter aendern und
`python scripts/generate_all.py` laufen lassen.

| Kaufteil | Parameter | Was messen | Annahme |
|---|---|---|---|
| C14-Einbaustecker | `INLET["panel_t"]` | Pruefteil 30 drucken, Stecker in die Felder 1,5 / 2,0 / 2,5 mm einrasten: dickste Wand, in der er fest sitzt und die Sicherungslade sich ziehen laesst | 2,0 mm |
| C14-Einbaustecker | `INLET["cutout"]`, `["frame"]`, `["depth_body"]`, `["depth"]` | Ausschnitt, Frontrahmen, Bautiefe hinter der Wand | 47,2 x 27,5 / 50 x 30,8 mm; **gemessen 14.12.2026: Koerper 18,5 mm, mit Flachsteckern und Leitungen 30 mm** |
| XT60-Einbaubuchse | `CONN["xt60"]`: `cut`, `holes`, `hole_d`, `csk_d`, `wall_t` | Koerperausschnitt, Lochabstand, Senkkopf der M3-Senkschrauben, Wanddicke | **gemessen 14.12.2026: Ausschnitt mind. 19 x 12 (Loch 19,2 x 12,2), Lochabstand 25 mm**; Senkung Ø6,2, Wand 2,5 mm |
| GX16-8-Einbaubuchse (Rev. 10, vorher als GX12 gefuehrt) | `CONN["gx16"]`: `d`, `flat`, `thread_len`, `nut_t`, `unusable` | Gewinde-Ø, Abflachung, Gewindelaenge, Mutterdicke | **gemessen 14.12.2026: Ø16,5 mit Abflachung auf 14,5 (D-Loch), Gewinde 8,5, Mutter 2,5, 2 mm nicht nutzbar -> Wand <= 4,0 mm** |
| ESP32 auf Lochrasterplatine (Rev. 10: zugleich die Lochrasterplatine) | `CTRL["perf"]`, `["perf_holes"]`, `["esp_board"]` | Platine, Lochbild, Lage des Moduls und der USB-Buchse | **gemessen 14.12.2026: 40 x 60 mm, Loecher 34 x 54, USB an einer 40-mm-Seite**; Modul 54,4 x 27,9 mittig ANNAHME (bestimmt die USB-Oeffnung) |
| DC/DC-Wandler 24 -> 5 V (der vorhandene) | `CTRL["dcdc_board"]`, `["dcdc_len_tabs"]`, `["dcdc_holes"]`, `["dcdc_h"]` | Platine, Ausleger, Lochabstand, Bauteilhoehe | **gemessen 14.12.2026: 24 x 43, mit Auslegern 56, Loecher 47 (M3)**; Hoehe 15 mm ANNAHME |
| Shunt (Stufe 2) | `CTRL["shunt_holes"]` | Lochabstand der Befestigungsloecher | 70 mm |
| INA226-Modul (Stufe 2) | `CTRL["ina"]` | Laenge x Breite | 23 x 20 mm |
| Netzteil LRS-350-24 | `PSU[...]` | nur pruefen: Bohrbild Boden 150 x 50 mm, M4, Einschraubtiefe max. 3 mm | Datenblatt |
| Not-Aus-Zwischenstecker (Rev. 6, Platte 33) | `NOTAUS["height"]`, `["pilz_d"]`, `["pilz_h"]`, `["pilz_off"]` | Gehaeusehoehe ohne Pilz, Pilz-Ø und Hoehe ueber dem Gehaeuse, Lage der Pilzmitte gegen die Gehaeusemitte | 65 / 40 / 30 mm, mittig |
| Not-Aus-Zwischenstecker | `NOTAUS["kabel_ein"]`, `["steckdose"]`, `["abgang_v"]` | An welcher Seite treten Zuleitung und Steckdose aus, in welcher Hoehe; passen sie durch die 40-mm-Aussparungen im Rand (`NOTAUS_PLATTE["rim_gap"]`)? | Zuleitung vorn, Steckdose hinten, 20 mm hoch |
| Not-Aus-Zwischenstecker | `NOTAUS["screw_len"]`, `["kg"]` | Gewinde in den Befestigungsloechern (M3? Tiefe), Masse | M3, ca. 5,5 mm Einschraubtiefe (M3 x 12); 0,35 kg |
| Einbau-Stecker Mini-Fit Jr. 39-01-2066 (Plug and Play, Kasten 40) | `PLUGPLAY["socket_cut"]`, `["socket_wall_t"]`, `["socket_body"]` | Ausschnitt fuer das Gehaeuse, Wanddicke fuer die Rastohren (Molex-Zeichnung, dann Pruefstueck), Bautiefe mit Crimpkontakten | 13,9 x 10,0 / 1,6 / 15 x 11 x 19 mm |
| Tischnetzteil GST280A24-C6P | `PLUGPLAY[...]` | nur pruefen: Stecker 39-01-2060, Pin 1-3 +V; Spannung im Leerlauf 24 V +-3 % | Datenblatt |
| Geraetefuesse auf dem Tisch | `MU_FLOOR` (scripts/schwingung.py) | Haftreibung: Geraet mit Not-Aus-Platte auf die Tischplatte stellen, Platte langsam schraeg stellen bis es rutscht, mu = tan(Winkel). Der Not-Aus-Nachweis braucht mu >= ca. 0,33 | 0,3 |

## Touchdisplay messen (Rev. 10, Messliste, vor der Freigabe des Kastendeckels 23)

Modul "4.0 TFT SPI 480X320 V1.1" (Foto `docs/img/display_rueckseite.jpg`): rote Platine 118 x 62 mm,
Glas mittig, 4 Loecher Ø3,2 (M3), Stiftleiste 1 x 14 an einer kurzen Seite (mittig, 1 mm vom Rand),
SD-Kartenhalter und flache SMD-Bauteile auf der Rueckseite, Transistor fuer die Hintergrundbeleuchtung
(Q1) und Touch-Controller XPT2046 auf dem Modul. Der Deckel haelt das Display um 18 Grad zum Bediener
geneigt (Bericht 10b). Offen sind nur noch:

| Parameter | Was messen | Annahme |
|---|---|---|
| `holes[1]` | Querabstand der Befestigungsloecher (Mitte-Mitte) | 55 mm |
| `pcb[0]` | Platinenlaenge nachmessen: das Foto zeigt die Loecher nahe am Rand (eher 108 mm); 118 mm bleibt als Huelle | 118 mm |
| `glass`, `glass_h` | Glas aussen (muss zwischen die Pfosten Ø5,8 auf 102 passen: <= 95,6 mm lang), Hoehe ueber der Platine | 95,5 x 62 / 4,5 mm |
| `panel` | IPS oder TN (mit der Neigung reicht beides) | unbekannt |
| `power_w`, `t_max_c` | Stromaufnahme bei voller Helligkeit (5 V), Betriebstemperatur | 1 W, 60 °C |

## Austrittsdiffusor messen (Rev. 7, Messliste)

Werte aus der Inbetriebnahme am Windkanal (Montageanleitung 37a); nach dem
Messen den Parameter aendern und `python scripts/generate_all.py` laufen
lassen.

| Messung | Parameter | Wie | Annahme / Erwartung |
|---|---|---|---|
| Rueckgewinnungsgrad des Diffusors | `AUSTRITTSDIFFUSOR["eta"]` | gleiche Drehzahl (Gas fest), Geschwindigkeit in der Messstrecke oder Volumenstrom **ohne und mit** Diffusor; η_D aus der Tabelle "Betriebspunkte" (Berechnungen Kap. 13) interpolieren | 0,70; v_Mess 28,8 -> 31,4 m/s |
| Spalt Stutzen / Muffe | `AUSTRITTSDIFFUSOR["gap_r"]` | Ø3-Stab rundum, nach dem Setzen und nach dem Lauf | 2,5-3,5 mm, nirgends Beruehrung |
| Klopftest mit Manschette | - | wie Schritt 37, Manschette angelegt | Eigenfrequenzen wie ohne Manschette |
| Haltekraft der Zwingen | `MANSCHETTE["clamp_n"]` | nur pruefen: Sattel mit der Hand seitlich anstossen, nichts bewegt sich | 100 N je Zwinge |

## Mobiler 3D-Viewer

`web/` ist eine statische Seite (three.js, keine Build-Tools, three.js
selbst liegt unter `web/vendor/` und wird nicht per CDN geladen) zum
Betrachten der Baugruppe auf dem Handy: drehen/zoomen/verschieben per
Touch, Schnittansicht (Laengs-/Querschnitt mit farbig gefuellter
Schnittflaeche), Explosionsansicht, Bauteilliste zum Ein-/Ausblenden und
Antippen fuer Name/Werkstoff/Verfahren/Masse.

**Tab "Simulation"** (Rev. 5 Nachtrag, **Auslegungsrechnung, keine
CFD**): Drehzahlregler 0-6600 1/min mit Marken fuer Nenndrehzahl,
1,2-fache Drehzahl und Spannungsgrenze. Die gerechnete Anlage folgt der
Ansicht und steht als Text im Panel: "Alles" = mit Kanal, "Turbine" =
ohne Kanal (Einlaufschutz), jeweils "+ Austrittsdiffusor", wenn die Teile
34, 35, 36 und die Manschette eingeblendet sind (die Saettel 37 sind fuer
die Stroemung ohne Belang). In "Windkanal" und "Messeinrichtung" gibt es
keine Turbine: Hinweis mit Knopf "Turbine einblenden" (schaltet auf
"Alles"). Ist die Messeinrichtung sichtbar, faehrt die Polare wie im
Messbetrieb: Anstellwinkel -10 bis +20 Grad in 2-Grad-Schritten mit
kurzem Halt (Profil, Endscheiben, Welle, Stab und Schneckenrad drehen um
die Modellachse, die Schnecke 20-mal so schnell um ihre eigene Achse),
dazwischen faehrt die Traverse einmal durch den Nachlauf; der Winkel
steht als Text darunter. Mit eingebauter Versuchskammer keine Polare.
Diagramm Druck ueber Volumenstrom mit Ventilator- und
Anlagenkennlinie und Betriebspunkt; Kennwerte (Volumenstrom, Druck,
Geschwindigkeit in der Messstrecke 100 x 100 mm, Wellen- und elektrische
Leistung, Strom, Klemmenspannung, Blattspitzengeschwindigkeit,
Reynoldszahl am Mittelschnitt, Wirkungsgrade nach Bericht 8.1);
Geschwindigkeitsdreiecke an Nabe/Mitte/Spitze; im 3D-Modell dreht das
Laufrad (1:100 verlangsamt), schematische Partikelstroemung mit
Farbskala (abschaltbar); CSV-Import einer gemessenen Kennlinie (Spalten
Drehzahl; Volumenstrom m³/s; Druck Pa; Leistung W) mit Abweichung in
Prozent. Daten: `web/assets/simulation.json` aus
`scripts/export_simulation.py` (laeuft mit `generate_all.py` mit;
einzeln: `python scripts/export_simulation.py`). Kennlinie aus dem
Schnittmodell bei Lieferzahlen 0,40-1,50, gueltig dort, wo de Haller ≥
0,65, Diffusionszahl ≤ 0,6 und Fehlanstroemung -10..+8 Grad (derzeit
phi 0,82-1,36); andere Drehzahlen ueber die Affinitaetsgesetze.

`web/` ist rein statisch und laeuft ohne Server-Logik, z. B. auf
Netlify (Verzeichnis `web/` als Publish-Verzeichnis, kein Build-Befehl).

Die GLB-Dateien und `web/assets/parts.json` (Name, Datei, Werkstoff,
Verfahren, Montagereihenfolge, Begrenzungsquader je Bauteil) neu
erzeugen:

```bash
source .venv/bin/activate
python scripts/export_viewer_assets.py
```

Ansichtswahl **Alles / Windkanal / Messeinrichtung / Turbine** (oben im
Viewer), in "Alles" und "Windkanal" darunter der Umschalter
**Messstrecke: Messeinrichtung / Versuchskammer**. Die Versuchskammer ist
bis zur Handzeichnung ein durchsichtiger Platzhalter (innen 100 x 100,
Laenge und Flansche wie die Messstrecke, Klappe oben angedeutet). Das
Fanggitter (Ring 123 mit Draht 1,2 mm, Masche 22, vereinfacht eben
gezeichnet) steht in beiden Varianten zwischen Messstrecke und
Austrittsdiffusor des Kanals.

**Explosion in jeder Ansicht** (gleiches Segmentformat wie in
`parts.json`, eine Logik in `app.js`; Regler und Stufenanzeige gelten
fuer die gewaehlte Ansicht):

- Turbine: wie bisher (`parts.json`, `scripts/_explosion.py`).
- Messeinrichtung: 14 Stufen, im Wesentlichen umgekehrte Montage
  (Montage.md S12 ... S2): Fangsicherung, Traverse nach hinten oben,
  Portal-Querhaupt, Gehaeusedeckel und -oberschale nach oben, Waage mit
  Zellen/Festrahmen/Antrieb nach oben, Unterschale, Portal, Fenster
  seitlich, Welle/Labyrinthbuchse, Profil mit Endscheiben seitlich durch
  das Fenster, Fuesse nach unten, Modul B abziehen. Abweichung von der
  strengen Umkehr: das Querhaupt kommt vor dem Gehaeuse, weil das
  Gehaeuse darunter sitzt und die Zugstaebe durch den Deckel gehen.
- Windkanal: Abschnitte entlang der Achse auseinander (Einlauf, Kammer,
  Duese, Messstrecke/Versuchskammer, Fanggitter, Diffusor).
- Alles: zuerst Kanalabschnitte und Turbine entlang der Achse, danach
  die Explosion der Messeinrichtung und die der Turbine je in sich.

Die Wege rechnet `scripts/export_viewer_systeme.py` mit demselben Planer
(`_explosion.plan`, Kollisionspruefung der Begrenzungsquader) und
schreibt sie zusammen mit der Kinematik der Polare nach
`systeme.json`.

**Schnitt in allen Ansichten**: Schnittebene und Fuellflaeche fuer alle
Teile einschliesslich Messeinrichtung und Kanal; durchsichtige Teile
(Platzhalter, PMMA) ohne Fuellflaeche. Fuellfarbe standardmaessig die
Bauteilfarbe etwas dunkler, im Schnitt-Panel umschaltbar auf eine
Einheitsfarbe mit Farbwahl (bleibt im Browser gespeichert).

Die Teile der Messeinrichtung und des Windkanals kommen aus
`web/assets/systeme/` (eigener Ordner, damit `export_viewer_assets.py`
sie nicht loescht). Neu erzeugen, wenn sich die Messeinrichtung oder die
Handkonstruktion geaendert hat:

```bash
python scripts/export_viewer_systeme.py --mess ../wk-mess/messeinrichtung
```

Die Messeinrichtung wird aus ihren eigenen Koordinaten in die des
Ventilators umgerechnet: Modul A beginnt bei X = 0, hinter Modul B
(X 280) sitzt der Klemmring der Fangsicherung (X 280-288), danach der
Kanal-Diffusor (Platzhalter, 236,1 mm), dessen Austritt auf dem
Ventilatorflansch bei z = -50 liegt; also z = X - 574,1. Handteile aus `konstruktion-hand/` werden nur uebernommen,
wenn sie geschlossene Volumenkoerper in Ventilatorkoordinaten sind;
sonst steht dort ein durchsichtiger Platzhalter mit den Konzeptmassen.

Lokal testen (ohne systemd):

```bash
python3 web/serve.py
```
dann `http://<diese-Adresse>:8080/` im Browser oeffnen.

Browsertest (Chromium mit Software-WebGL ueber Playwright): alle vier
Ansichten mit Explosion 50/100 %, Schnitt und Simulation, Varianten,
Diffusor ausblenden, Schnittfarbe nach Neuladen, dazu Handybreite 390 px
(Ansichtswahl und Panels ueberdecken sich nicht). Screenshots und
`testbericht.json` in `docs/viewer_test/`; Skript `scripts/viewer_browsertest.py <URL> <Ausgabeordner>`.

### Als Dienst einrichten (Autostart nach Neustart)

```bash
sudo bash deploy/install.sh
```

Installiert `deploy/windkanal-viewer.service` nach
`/etc/systemd/system/`, aktiviert und startet ihn. Danach ist der
Viewer unter Port 8080 erreichbar, auch nach einem Reboot. Logs:
`journalctl -u windkanal-viewer -f`.

## Steuerung (Firmware)

Klassisches **ESP32-DevKitC V4** (WROOM-32, 4 MB). Plattformwahl und
Verzeichnisuebersicht: [firmware/README.md](firmware/README.md).
Verdrahtung: [docs/Elektroschema.md](docs/Elektroschema.md),
Pinbelegung: [docs/Steuerung-Hardware.md](docs/Steuerung-Hardware.md).

### Ausbaustufen

| | Stufe 1 (jetzt) | Stufe 2 (vorbereitet) |
|---|---|---|
| Hardware | Motor mit Regler, Netzteil, DC/DC, ESP32 | zusaetzlich Hall, INA226, ADXL345 (I2C), DS18B20 |
| Bedienung | **Gas in Prozent**, begrenzt auf die rechnerische Nenndrehzahl | PID-Drehzahlregelung, Sollwert in 1/min |
| Messwerte | keine (nur Gasstellung und ESC-Puls) | Drehzahl, Strom, Spannung, Leistung, Vibration, Temperatur |
| Resonanzlauf | nein | ja |
| Schutz | Totmann, Wiederanlaufschutz, Gasgrenze, Rampen | zusaetzlich Ueberdrehzahl, Ueberstrom, Vibration, Uebertemperatur |

Der Code ist fuer beide Stufen derselbe. Build-Optionen bestimmen, was
erwartet wird (`firmware/platformio.ini`); **was nicht bestueckt ist,
loest keine Meldung aus** - sonst waere Stufe 1 nicht bedienbar. Die
Oberflaeche blendet aus, was es nicht gibt, statt Felder auf null
stehen zu lassen.

```bash
cd firmware
pio test -e native                        # Rechnertests, keine Hardware noetig
pio run -e esp32_stufe1                   # uebersetzen (Standard)
pio run -e esp32_stufe1 -t upload         # Firmware aufspielen
pio run -e esp32_stufe1 -t uploadfs       # Weboberflaeche aufspielen (nicht vergessen)
pio run -e esp32_stufe1-ota -t upload     # spaeter: Update ueber WLAN
pio run -e esp32_stufe2 -t upload         # wenn die Sensoren bestueckt sind
```

Ist kein Systemcompiler fuer `pio test -e native` vorhanden, uebersetzt
`bash firmware/test/run_host_tests.sh` die Tests mit g++, clang++ oder
`python -m ziglang c++`.

Die **Standardpasswoerter** sind `windkanal` fuer die Oberflaeche und
`windkanal24` fuer den eigenen WLAN-Zugangspunkt. Mit dem Zugangspunkt
`Windkanal-Ventilator` verbinden, `http://windkanal.local/` oder
`http://192.168.4.1` oeffnen, anmelden - und das Passwort unter
*System* aendern. Solange der Standardwert gilt, steht oben in der
Oberflaeche ein Hinweis darauf; er laesst sich wegklicken.

Das OTA-Passwort wird weiterhin beim ersten Start gewuerfelt und steht
in der Konfiguration - es wird nicht eingetippt.

Passwort verloren: an der seriellen Konsole zweimal `p` druecken, dann
gilt wieder `windkanal`.

**Ohne PlatformIO:** `bash firmware/tools/make_release.sh` baut eine
Seite, die die Firmware direkt aus Chrome oder Edge aufspielt -
fuer Nachbauer, die keine Entwicklungsumgebung einrichten wollen
(`firmware/tools/README.md`).

**Was die Steuerung ohne Hardware kann:** Im Simulationsbetrieb
(*System* -> *Simulationsbetrieb*, oder `y` auf der seriellen Konsole)
rechnet sie Drehzahl, Strom, Temperatur und Vibration aus einem Modell -
auch in Stufe 1, und dann mit allen Funktionen einschliesslich
Drehzahlregelung und Resonanzlauf. Das Modell enthaelt zwei kuenstliche
Resonanzen bei etwa 2900 und 4700 1/min, an denen sich der
Resonanzlauf gefahrlos ueben laesst.

**Sicherheitsregeln, die in der Firmware fest verdrahtet sind:**

- Nach jedem Neustart ist der Motor gesperrt; Start nur nach
  ausdruecklicher Freigabe. Das ist der Wiederanlaufschutz und deckt
  auch das Entriegeln des Not-Aus ab.
- Kommt laenger als 2 s kein Lebenszeichen von der Oberflaeche oder
  einem API-Client, faehrt der Motor herunter (gilt auch fuer den
  Messrechner, s. `docs/Steuerung-API.md`).
- Der Stellwert ueberschreitet nie die gerechnete Gasgrenze
  (71,6 % = 1716 µs fuer 5500 1/min bei KV 320 und 24 V). In Stufe 1
  ist sie die einzige Drehzahlbegrenzung, die es gibt.
- Jede Aenderung laeuft ueber die Rampe; Sperrbereiche werden mit der
  hoechsten Rampe durchfahren und nie darin verweilt.
- Ein Sollwert in einem Sperrbereich wird auf die naechste zulaessige
  Drehzahl verschoben und das angezeigt.
- Bei einem schweren Fehler geht im selben Regeltakt das
  Leerlaufsignal heraus; eine Stoerung quittiert sich nie von selbst.
- Die 1,2-fache Nenndrehzahl (6600 1/min, in Stufe 1 85,9 % Gas) nur
  im Pruefmodus nach Eingabe des Bestaetigungsworts `UEBERDREHZAHL`.

Der **Not-Aus** ist ein Zwischenstecker in der Netzzuleitung mit
Wiederanlaufschutz und trennt die ganze Anlage vom Netz, den ESP32
eingeschlossen. Es gibt deshalb keinen Not-Aus-Eingang und kein
Relais - und auch keine Softwarefunktion, die den Not-Aus ersetzen
koennte.

### Inbetriebnahme Stufe 1

Ausfuehrlich mit Reglerabstimmung und Fehlersuche:
[docs/Steuerung-Inbetriebnahme.md](docs/Steuerung-Inbetriebnahme.md).
Hier die Kurzform fuer Stufe 1, in dieser Reihenfolge - **jeder Schritt
abgeschlossen, bevor der naechste mehr Energie in den Aufbau steckt.**

Vorher: Die 230-V-Verdrahtung ist von einer Elektrofachkraft
abgenommen (`docs/Elektroschema.md`, Abschnitt 6), der Wahlschalter am
Netzteil steht auf **230 V**, und das **Laufrad ist abgenommen**.

1. **Aufspielen, noch ohne 24 V.** ESP32 nur ueber USB versorgen.
   ```bash
   pio run -e esp32_stufe1 -t upload
   pio run -e esp32_stufe1 -t uploadfs
   pio device monitor -b 115200
   ```
   Die Konsole muss `Ausbaustufe 1` und `Motor gesperrt` melden.
   `i` zeigt die Diagnose: Gasgrenze 71,6 %, alle Sensoren
   "nicht bestueckt". **Kein Sensor darf als Stoerung erscheinen.**

2. **Trockenlauf in der Simulation.** `y` auf der Konsole oder
   *System* -> *Simulationsbetrieb*. Freigabe, Start, Gas verstellen.
   Dann das Handy sperren: Nach 2 s muss `watchdog` abschalten.
   **Passiert das nicht, nicht weitermachen** - dann ist die
   Totmann-Funktion nicht wirksam. Danach Simulation aus.

3. **Leerlauf pruefen.** Motor angesteckt, Laufrad noch ab.
   Not-Aus in Reichweite. 24 V einschalten.
   * Der Regler muss mit seinem Tonsignal armieren. **Kein Ton heisst:
     abbrechen**, nicht "nochmal probieren" - dann stimmt die
     Signalleitung oder der Pull-down an GPIO25 nicht.
   * `esc_us` in der Oberflaeche muss **1000** sein, das Gas 0 %.
   * Der Motor darf sich **nicht** drehen. Dreht er, sofort Not-Aus.
   * Gegenprobe: ESP32 per Reset neu starten, waehrend 24 V anliegen.
     Der Motor darf dabei nicht anlaufen und nicht zucken.

4. **Kurz drehen.** Freigabe, Start, dann Gas in **1-%-Schritten**
   (`+` auf der Konsole, oder die +1-Taste in der Oberflaeche), bis der
   Motor anlaeuft - erwartet bei 4 bis 6 %. Hoechstens **10 %** und
   hoechstens wenige Sekunden; ohne Laufrad fehlt die Last, der Motor
   dreht mit wenig Gas sehr hoch.
   * Drehrichtung pruefen (am Motor mit dem Reverse-Schalter
     einstellen, nicht in Software).
   * Keine ungewoehnlichen Geraeusche, kein Taumeln des Adapters.
   * **STOPP**, dann Freigabe zuruecknehmen.

5. **Not-Aus testen.** Bei etwa 10 % Gas den Pilzkopf druecken.
   * Die ganze Anlage wird stromlos, der Motor trudelt aus.
   * Entriegeln: Das Geraet bleibt **aus**, bis am Zwischenstecker
     wieder eingeschaltet wird.
   * Danach startet die Firmware **gesperrt**: Der Motor laeuft nicht
     von selbst an, auch nicht mit der vorherigen Gasvorgabe. Das in
     der Oberflaeche nachsehen - es ist der Wiederanlaufschutz.

6. Erst danach Laufrad anbauen und nach
   `docs/Steuerung-Inbetriebnahme.md` weiterarbeiten. Drehzahl messen
   (Zeitlupenvideo oder Drehzahl-App) und die gemessene Gasstellung
   fuer die Nenndrehzahl in `limits.throttle_at_nominal_pct`
   eintragen - danach rechnet die Firmware von einem gemessenen Wert
   aus statt vom Typenschild.

## Status

- [x] Rev. 10c (Steuerung): **Passwortzwang entfernt.**
      Das Fenster "Passwort festlegen" kam nach jedem Versuch wieder,
      und aus der Oberflaeche kam man nicht heraus. Entscheidung:
      zurueck zu Standardpasswoertern.
      * **Standardpasswoerter** `windkanal` (Oberflaeche) und
        `windkanal24` (WLAN-Zugangspunkt), wie vor der
        Veroeffentlichung. Das OTA-Passwort bleibt gewuerfelt.
      * **Der Zwangsdialog ist fort**, ebenso die Sperre in der
        Firmware, die bei Erstpasswort jeden Befehl ausser Stopp mit
        403 ablehnte. An ihre Stelle tritt ein wegklickbarer Streifen
        in der Kopfzeile: *"Standardpasswort aktiv, unter System
        aenderbar"*. Geaendert wird im Reiter *System*, mit Feld
        *bisher*.
      * **Sperrliste weg.** Ein neues Passwort braucht nur noch
        mindestens 8 Zeichen und darf nicht nur aus Leerraum bestehen.
        `windkanal` ist wieder erlaubt - die alte Liste verbot genau
        den Wert, den die Anleitung nannte.
      * **Altbestaende**: Steht in der Konfiguration noch das
        gewuerfelte Erstpasswort (`ui_pass_initial`), setzt der Start
        es auf `windkanal` zurueck und schreibt
        `web.password_default` ins Protokoll. Ein selbst gesetztes
        Passwort bleibt unangetastet.
      * Die uebrigen Sicherheitsregeln sind unveraendert: Nach jedem
        Neustart gesperrt, Freigabe nur mit Bestaetigung an der
        Anzeige, Stopp hat Vorrang, Gasgrenze fest, Not-Aus ist der
        netzseitige Zwischenstecker.
- [x] Rev. 10b (Steuerung): **nach dem ersten Hardwaretest.**
      * **Die Anzeige haengt an 3,3 V, nicht an 5 V** - Loetbruecke
        `J1` auf dem Modul ist geschlossen, sein Spannungsregler also
        ueberbrueckt. Ader 1 des Flachbandkabels fuehrt 3,3 V; 5 V
        wuerden das Modul zerstoeren. Die Bilanz am 5-V-Zweig bleibt
        gleich, die **Waerme wandert in den 3,3-V-Regler des DevKit**,
        der nun Logik und Beleuchtung mittraegt - neuer Messauftrag M9
        (`docs/Elektroschema.md` 9.7 b / 9.8).
      * Verbaut ist ein **30-poliges DevKit** (2 x 15), kein
        DevKitC V4. Fuer die Firmware folgenlos, aber die Aufdrucke
        heissen anders: `RX2` = GPIO16, `TX2` = GPIO17, `VN` = GPIO39,
        `VP` = GPIO36, und es gibt keinen Pin "5V", sondern "VIN".
      * **Selbsttest der Anzeige** - Konsole `t` oder in der
        Oberflaeche *System* -> *Anzeige pruefen*: Hintergrundlicht
        0 / 50 / 100 %, Kennung des Anzeigebausteins, Farbflaechen,
        zehn Sekunden Touch-Rohwerte. Ergebnis in der Diagnose (`i`)
        und im Protokoll. Die Touch-Kalibrierung liegt jetzt auf `k`.
      * **Die serielle Konsole ignoriert Schwaelle.** Mehr als drei
        Zeichen auf einmal sind kein Tippen, sondern ein fremder
        Schreiber - auf Linux meist der ModemManager, der
        AT-Befehlsfolgen in jedes neue serielle Geraet schickt. Darin
        stecken Zeichen, die hier Kommandos sind. Unbekannte Zeichen
        loesen keine Statusausgabe mehr aus, und die Statuszeile nach
        einem Kommando kommt hoechstens einmal je Sekunde.
      * **Erzwungene Passwortaenderung entschaerft** - und in
        Rev. 10c dann ganz entfernt, siehe dort.
      * Pull-up an `T_IRQ` ist geloetet (10 kOhm nach 3,3 V, im
        Kasten).
- [x] Rev. 10 (Steuerung): **Anzeige-Hardware bekannt.** Modul
      "4.0 TFT SPI 480X320 V1.1" fotografiert
      (`docs/img/display_rueckseite.jpg`), Touch **XPT2046**,
      Hintergrundlicht ueber Q1. Daraus:
      * Der Touch war in der Firmware **nie konfiguriert** - LovyanGFX
        bekam kein Touch-Objekt, `getTouch()` haette immer false
        geliefert und die Freigabe am Geraet waere nicht zu
        bestaetigen gewesen. Jetzt angebunden, mit eigenem Chip-Select
        und 1 MHz statt der 27 MHz des Panels.
      * **Vierpunkt-Kalibrierung** ueber die serielle Konsole
        (Taste `k`, bis Rev. 10b `t`), nur bei gesperrtem Motor;
        acht Rohwerte in
        `release.touch_cal`.
      * **Es gibt keine RGB-LED** - "RGB" meinte das Farbdisplay.
        GPIO4/13/14 sind wieder frei und die einzige Reserve.
      * Hintergrundlicht **gedimmt**: Vorgabe 60 %, harte Grenze 70 %,
        solange der DC/DC-Wandler der 1-A-Typ ist. Rechnung und
        **Messauftrag** in `docs/Elektroschema.md` 9.7/9.8.
      * Anschluss **vollstaendig** in `docs/Elektroschema.md`
        Abschnitt 9: Stiftleiste, Adapterplatine im Deckel,
        14-adrige Flachbandbelegung (2 x 7), Wannenstecker,
        Inbetriebnahme, Fehlersuche.
      * Der Signalstecker heisst jetzt **GX16-8** (gleiche
        Pinbelegung). **Die Bohrung in der Rueckwand ist noch auf
        12,2 mm gezeichnet** - Klaerungsliste B4.
      * Neue Pruefung `firmware/test/check_docs.py`: Die Pintabellen
        der Dokumentation werden bei jedem Testlauf gegen `Pins.h`
        geprueft.

- [x] Rev. 10: Messwerte eingearbeitet (Klaerungsliste): Motor (Gewindetiefen,
      Reglerteil 17 mm, Flash/Reverse am Mantel; Rotoradapter 05 mit M3 x 16 und
      7 mm Einschraubtiefe), Steuerkasten 22/40 (GX16-8, XT60 25 mm, C14-Bautiefe,
      ESP32-Platine 40 x 60 mit Wannenstecker 2 x 7, DC/DC mit Auslegern 47 mm),
      Kastendeckel 23 mit Display 4.0 TFT SPI um 18 Grad geneigt (Pfosten M3,
      Flachkabel 14-pol.); Manschette Austrittsdiffusor als Kegelmantel-Abwicklung
      mit Zuschneideschablone (`docs/pdf/Manschette_Schablone.pdf`)
- [x] Rev. 9: Variante **Plug and Play** (Tischnetzteil GST280A24, Steuerkasten 40,
      Sicherung F3 15 A, Nachweise Spannungsfall/Querschnitt/Erwaermung fuer beide
      Varianten), **Adapter** fuer gekaufte Antriebe (`adapter/`, 9 Presets, STL +
      STEP, Geschwindigkeitsabschaetzung), **Warnschild** 41 + Aufkleber-Vorlage,
      Konzept Schutzkontakte, Lizenzen (CC BY-SA 4.0 / MIT), Veroeffentlichung als BETA

- [x] Rev. 8: Motor gemessen (Glocke 4 x M3 auf Lochkreis 12, Welle 6 mm),
      Rotoradapter 05 neu (Sackbohrung, Mittelbohrung Ø3 zum Auswuchten,
      M3 x 14 mit 2,5 mm Einschraubtiefe); Containmentblech als
      Handkonstruktion H1 (2 Halbschalen, Laschen seitlich, Teilfuge
      nachgewiesen); Kastendeckel 23 mit 4,0-Zoll-Touchdisplay (flach,
      Blende, Zugentlastung, Lueftung nachgewiesen) - Freigabe nach
      Bestaetigung der Displaymasse
- [x] Rev. 5 (Etappen 1-4, 6): Drallverteilung F = 0,4 und
      Wirkungsgradkette, interner Kuehlstrom, Containment 1,0 mm,
      Dichtnuten, Einlaufschutz, Fussplatte + Steuerkasten (Achse 169 mm),
      Stueckliste Stufe 1/2, Inbetriebnahme Stufe 1, Vergleich Rev. 4 ->
      Rev. 5 (Bericht Abschnitt 18). Etappe 5 (Firmware Stufe 1, esp32dev)
      im Teilprojekt Steuerung.
- [x] Rev. 5 Nachtrag: Schrumpfvorhalt Kanalbohrung +0,15 mm,
      Toleranzbudget aus der Pruefring-Messung, druckbare Gitter 09/32
      (flache Auflage), Pruefregel erste Schicht, XT60 mit M3-Senk-
      schrauben, Sil-Poxy fuer die Hautschaeftung, PLA-Alternative,
      Pruefstueck 13 mit drei Spielen, Viewer-Tab "Simulation"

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
- [x] Schnittstelle zum Messrechner (Antwort auf
      `messeinrichtung/docs/Schnittstellen.md` B1-B4,
      s. `docs/Antwort_Messeinrichtung_Firmware.md`): Gasvorgabe mit
      0,1 % Auflösung bestaetigt und durch Tests festgehalten,
      `value` muss eine Zahl sein (vorher wurde `"42.3"` still als 0
      gelesen), Sollwert im Sperrbereich wird nur noch einmal statt
      zweimal je Sekunde protokolliert, Abschnitt "Empfohlenes
      Vorgehen fuer Messrechner" in der API-Beschreibung. Im
      Simulationsbetrieb bleibt der Reglerausgang jetzt im Leerlauf -
      vorher lief ein angeschlossener Motor mit gerechneten
      Abschaltgrenzen
- [x] **Vorbereitet fuer die Veroeffentlichung (BETA 0.9.0)**:
      MIT fuer die Software, CC BY-SA 4.0 fuer Konstruktion und
      Dokumentation, SPDX-Kopf in allen Quelldateien,
      Drittbibliotheken in `firmware/THIRD_PARTY.md` (darunter der
      Befund, dass Webserver und AsyncTCP LGPL-3.0 sind und
      DallasTemperature sich selbst widerspricht). Projektname,
      Geraetename und Version an einer Stelle
      (`firmware/lib/core/ProjectInfo.h`). Oberflaeche zweisprachig
      (Deutsch, Englisch), mit einem Test, der fehlende
      Uebersetzungen findet. Keine persoenlichen oder schulbezogenen
      Angaben mehr im Quelltext, in der Oberflaeche oder in der
      Dokumentation
- [x] **Passwoerter.** Der Weg hin und zurueck: erst gewuerfelte
      Erstpasswoerter mit erzwungener Aenderung, seit Rev. 10c wieder
      `windkanal` / `windkanal24` mit einem Hinweis in der
      Oberflaeche. Begruendung in `firmware/lib/core/Credentials.h`.
      Geblieben ist der Fund von damals: `validate()` ersetzte ein zu
      kurzes WLAN-Passwort stillschweigend - jetzt leert es den Wert,
      und eine einzige Stelle beim Start setzt den Standardwert ein
      und schreibt es ins Protokoll
- [x] **Berstgefahr wird vor jeder Freigabe bestaetigt**, in der
      Oberflaeche mit Haekchen und auf der Anzeige in Rot. Die Firmware
      verlangt das Feld `hazard_ack` - ein Dialogfeld im Browser
      erreicht kein Messrechnerprogramm
- [x] **Die Gasgrenze laesst sich nicht mehr anheben.** Sie war aus
      fuenf Werten gerechnet, die alle in der Oberflaeche stehen; wer
      `throttle_max_pct` auf 95 stellte, bekam 95 % Gas. Jetzt eine
      feste Zahl im Quelltext (71,6 %), geprueft nach allen anderen
      Begrenzungen, mit acht Tests fuer die einzelnen Wege
- [x] Eingang **Schutzeinrichtungen montiert** vorbereitet (GPIO35,
      Reedkontakte in Reihe, Vorgabe abgeschaltet): offen heisst keine
      Freigabe, laufender Betrieb faehrt mit der normalen Rampe
      herunter
- [x] **Web-Flasher** fuer Nachbauer ohne PlatformIO
      (`bash firmware/tools/make_release.sh`). Dabei gefunden: Der
      erste Entwurf las die Groesse statt des Offsets aus der
      Partitionstabelle und haette das Dateisystem ueber die laufende
      Firmware geschrieben
- [x] Anzeige am Steuerkasten (4,0", 480 x 320, SPI, Touch) und
      **Freigabe mit Bestaetigung am Geraet**: Angefordert wird in der
      Weboberflaeche, bestaetigt nur am Kasten - die Bestaetigung
      bezeugt, dass jemand hinsieht, ob der Kanal frei ist. Fristen
      60 s / 60 s / 5 min / 30 s, in Grenzen einstellbar; ohne
      Nachbestaetigung faehrt der Ventilator mit der normalen Rampe
      herunter. Stopp hat immer Vorrang, der Not-Aus-Zwischenstecker
      bleibt der einzige Not-Aus. Eigene Zustandsmaschine mit
      42 Rechnertests, Anzeigeinhalt mit weiteren 37, Vorschau als PNG
      ohne Hardware (`firmware/test/display_preview.sh`). Konzept:
      `docs/Display-Konzept.md`. Bauoption `WK_WITH_DISPLAY`
      (Umgebung `esp32_display`) - ohne sie bleibt alles wie bisher,
      damit der fertige Aufbau ohne Anzeige weiterlaeuft. Dabei
      gefunden: Der DC/DC-Wandler war mit 1 A zu knapp bemessen
      (jetzt >= 2 A, Sicherung 3 A)
- [x] Neustartdiagnose (nach dem ersten Motorlauf): Grund des letzten
      Starts (`esp_reset_reason`) im Ereignisprotokoll, in der seriellen
      Konsole und in der Oberflaeche, Zaehler der Neustarts seit dem
      Einschalten im NVS, Laufzeit und Boot-Kennung in der Telemetrie.
      Die Oberflaeche unterscheidet jetzt **Neustart**, **abgelaufene
      Sitzung**, **abgerissene Verbindung** und **Handy im Hintergrund**
      statt pauschal "Sitzung abgelaufen" zu melden; neuer Endpunkt
      `GET /api/alive` (ohne Anmeldung, weil der Token nach einem
      Neustart ungueltig ist). Vorgehen in `docs/Steuerung-Hardware.md`
      Abschnitt 9 "Fehlersuche Neustart"
- [x] Totband und Gas-Drehzahl-Kennlinie aus der Messung vom 14.12.2026
      (BULLET 4108-320 ohne Laufrad): Mindestgas 10 % und Anlaufschwelle
      12 % in der Konfiguration, Gaswunsch im Totband bedeutet Stopp,
      Start springt kurz auf die Anlaufschwelle, Schieber kennt 0 und
      dann ab Mindestgas, Kennlinie als Stuetzpunkttabelle (vorbelegt
      mit 35 % -> 2400 1/min und 71,5 % -> 5421 1/min) fuer die
      Drehzahlanzeige. **Die Gasgrenze bleibt bei 71,6 %** - die
      Messung ohne Last wuerde 72,5 % vorschlagen und darf eine
      Sicherheitsgrenze nicht anheben (Vollgas waeren rund 7800 1/min)
- [x] Ausbaustufe 1 (Rev. 5): klassisches ESP32-DevKit (4 MB, eigene
      Partitionstabelle mit zwei OTA-Slots), Not-Aus-Eingang entfernt
      (Zwischenstecker netzseitig), Gasbegrenzung aus KV und
      Versorgungsspannung, Sensorfunktionen per Build-Option
      abschaltbar, ADXL345 fuer Stufe 2 auf I2C umgestellt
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

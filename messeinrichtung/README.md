<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Messeinrichtung für einen kleinen Windkanal

**Version 0.9.0-beta.** Gerechnet, geprüft, dokumentiert, **noch nicht
gebaut**. Was fertig ist und was offen, steht in
[RELEASE_CHECK.md](RELEASE_CHECK.md) und [docs/Reifegrad.md](docs/Reifegrad.md).
Vor dem Nachbau bitte [SICHERHEIT.md](SICHERHEIT.md) lesen.

Messstrecke 100 x 100 mm mit Dreikomponenten-Kraftwaage, Winkelantrieb,
Nachlauftraverse, Geschwindigkeits- und Umgebungsmessung, Fanggitter,
Messknoten (ESP32) und Messrechner mit zweisprachiger Weboberfläche.
Sie liefert Polaren (c_l, c_d, c_m über dem Anstellwinkel) eines
Modellprofils, mit Wandkorrektur, Nachlaufauswertung nach Jones und
Unsicherheitsangabe je Punkt.

Dazu gehört eine **Versuchskammer**: dieselben Flansche, aber ohne
Waage und ohne Elektronik, zum Hineinstellen von Gegenständen (zum
Beispiel ein Modellauto). Das ist der einfachste Einstieg in den Aufbau
(`docs/Anforderungen_Messstrecke.md`, Abschnitt O).

**English in short.** Measurement rig for a small open-circuit wind
tunnel with a 100 x 100 mm test section: three-component balance,
angle drive, wake traverse, ESP32 measurement node and a measurement
computer with a bilingual web interface (German and English). It
produces lift, drag and moment polars with wall corrections, Jones wake
integration and a per-point uncertainty. Everything is computed and
checked, **nothing has been built yet** (version 0.9.0-beta). The
construction and documentation are CC BY-SA 4.0, the software and
firmware are MIT; see [LICENSE.md](LICENSE.md). Read
[SICHERHEIT.md](SICHERHEIT.md) before building: the rig sits in front
of a fan that can throw parts.

## Was dazugehört und was nicht

| Teil des Projekts | Status |
|---|---|
| Messstrecke (Module 101 und 102), Waage, Portal, Traverse, Fanggitter | in diesem Ordner, als Druckteile mit Skript, Zeichnung und Prüfbericht |
| Messknoten (ESP32) und Messrechner | in diesem Ordner, Firmware und Software |
| **Ventilator** mit Steuerung und Firmware | im übergeordneten Projekt; von hier aus **nicht geändert**. Anforderungen an ihn: `docs/Schnittstellen.md` |
| **Kanal** (Einlauf, Beruhigungskammer, Düse, Auslass) | gerechnet (`docs/Konzept.md` 3.1, 6), aber nicht konstruiert: Etappe M5 |
| **Versuchskammer** | Anforderungen vollständig (Abschnitt O), Geometrie nicht gezeichnet |

Die Messstrecke ist in diesem Stand die **Referenz**: Maße, Toleranzen
und Nachweise stehen in `docs/Anforderungen_Messstrecke.md`, die
Geometrie erzeugen `scripts/101_messstreckenmodul_a.py` und
`102_messstreckenmodul_b.py`. Wer sie anders bauen will (von Hand,
gefräst, geklebt), hält sich an die Anforderungsliste und prüft das
Ergebnis mit `scripts/pruefe_handteile.py`.

## Schnellstart ohne Hardware

Die Oberfläche läuft ohne Messeinrichtung, ohne Ventilator und ohne
Installation: Der Messrechner benutzt nur die Standardbibliothek von
Python. Der Simulationsbetrieb rechnet einen Modellkanal mit Rauschen,
Drift und Übersprechen; eine ganze Polare dauert im Zeitraffer etwa
eine Minute.

```bash
cd messeinrichtung
python -m messrechner.server --sim      # dann http://localhost:8088
python -m unittest discover -s messrechner/tests -t .   # 102 Tests
```

Im Tab **Ablauf** den Zeitraffer auf 0,05 stellen und auf
"Messreihe starten" drücken. Oben rechts schaltet **DE / EN** die
Sprache um.

Rechnungen und CAD nachvollziehen (CadQuery und `libgl1` nötig, außer
beim ersten und letzten Aufruf):

```bash
python messeinrichtung/scripts/konzept_rechnung.py   # alle Zahlen des Konzepts
python messeinrichtung/scripts/pruefskript.py        # Geometrie prüfen
python messeinrichtung/scripts/generate_all.py       # STEP und STL nach out/parts/
python messeinrichtung/scripts/stueckliste.py        # Stücklisten als CSV
python messeinrichtung/scripts/viewer_polare.py      # Winkelplan als JSON
```

Firmware des Messknotens (braucht PlatformIO):

```bash
cd messeinrichtung/firmware
pio run -e esp32_messknoten      # uebersetzt, 25 % Flash, 8 % RAM
test/run_host_tests.sh           # 191 Pruefungen der Logik, ohne Hardware
```

## Aufbau des Ordners

```
messeinrichtung/
  README.md                - dieses Dokument
  LICENSE.md, LICENSES/    - Lizenzen (CC BY-SA 4.0 und MIT)
  THIRD_PARTY.md           - fremde Werkzeuge und Quellen
  SICHERHEIT.md            - Gefaehrdungen und Schutzmassnahmen
  RELEASE_CHECK.md         - was fertig ist, was offen ist
  docs/Konzept.md          - Groessenabschaetzungen, Varianten, Nachweise,
                             Annahmen, Messliste, Kosten
  docs/Anforderungen_Messstrecke.md - Mass, Toleranz, Bezugskante, Grund
                             fuer Messstrecke, Fanggitter, Versuchskammer
  docs/Masszeichnung_Messstrecke.pdf - drei bemasste Ansichten, erzeugt
  docs/Montage.md          - Druckempfehlungen je Teil, Kaufteile,
                             Montagereihenfolge mit Pruefung, Abnahme
  docs/Messrechner.md      - Messrechner und Oberflaeche, Tabs, Regelung,
                             Datenformat, Tests
  docs/Elektroschema_Messknoten.md - Verdrahtung, Pinbelegung,
                             Sicherungen, Pruefung (nur Kleinspannung)
  docs/Schnittstellen.md   - was der Ventilator koennen muss, und die
                             Aenderungswuensche an ihn
  docs/Entscheidungen.md   - jede Festlegung mit Begruendung (E3 bis E37)
  docs/Bauplan.md          - Bau in 6 Stufen mit Einkauf, Platten, Pruefung
                             und Abnahme (Rev. 3)
  docs/Schnittstelle_Handmessstrecke.md - was eine selbst gezeichnete
                             Messstrecke fuer Waage, Fenster, Portal einhaelt
  docs/Bauteilstatus.md    - Status je Teil (konstruiert, druckbereit, ...)
  docs/Reifegrad.md        - was nachbaubar und was ungeprueft ist
  docs/Pruefung_Handteile.md - Verfahren, um fremde Kanalteile zu pruefen
  params/parameters.py     - alle Masse der Mechanik an einer Stelle,
                             dazu die Nachweise
  scripts/1xx_*.py         - je ein Bauteil (101 bis 136) mit Begruendung
  scripts/druckfreigabe.py - Druckplatten ab 101 (Entwurf oder Freigabe)
  scripts/_schichtpruefung.py - Inseln, Ueberhaenge, Hohlraeume, eine Huelle
  messrechner/kalibrierung.py - Gewichtskalibrierung der Waage (Stufe 1)
  scripts/_bau.py, _messstrecke.py, _gehaeuse.py - gemeinsame Bausteine
  scripts/baugruppe.py     - alle Teile und Kaufteile in Einbaulage
  scripts/pruefskript.py   - Gueltigkeit, Bauraum, Durchdringungen,
                             Spiele, Mindestwaende, Lage der Bohrungen
  scripts/konzept_rechnung.py - alle Zahlen des Konzepts
  scripts/stueckliste.py   - Stueckliste und Fremdfertigung als CSV
  scripts/viewer_polare.py - Winkelplan der Polare als out/polare.json
  messrechner/             - Software, nur Standardbibliothek
    konfig.py, ablauf.py, auswertung.py, korrektur.py, aero.py,
    simulation.py, messknoten.py, ventilator.py, datenformat.py,
    server.py, texte.py    - Meldungen deutsch und englisch
    web/                   - Oberflaeche (HTML, CSS, zwei JS)
    tests/                 - 102 Tests
  firmware/                - Firmware des Messknotens (ESP32)
    lib/kern/              - Rechnung, hardwareunabhaengig, 191 Pruefungen
    src/, src/hal/         - Schleife und Treiber
  stueckliste/             - stueckliste.csv, fremdfertigung.csv
  out/                     - erzeugte Dateien (STEP, STL, JSON, Messreihen)
```

## Kurzfassung des Aufbaus

| | |
|---|---|
| Geschwindigkeit | 12 bis 27,1 m/s ohne Eingriff am Ventilator, 12 bis 28,6 m/s mit Austrittsdiffusor; geregelt auf konstante Reynoldszahl |
| Profiltiefe | 40 mm, Arbeitspunkt Re 7,5 x 10^4 (siehe offener Punkt in RELEASE_CHECK.md) |
| Modellachse | senkrecht, Pendelwaage haengend ueber der Messstrecke, dadurch keine Gewichtstara ueber dem Anstellwinkel |
| Kraftmessung | 3 Komponenten, 2 x 500 g + 1 x 100 g Waegezellen, HX711 |
| Widerstand | Nachlauftraverse mit einer Totaldrucksonde (2,2 % Unsicherheit); Waage als Zweitwert und fuer den Abriss |
| Anstellwinkel | NEMA14 mit selbsthemmender gedruckter Schnecke 1:20, Absolutgeber auf der Modellwelle, Motor im Messtakt stromlos |
| Endscheibenspalt | 0,80 mm radial (Budget 0,620 mm), Anschlag 0,20 mm, elektrische Beruehrungserkennung |
| Fanggitter | eigenes Zwischenteil vor dem Auslass, Edelstahlgewebe Ø1,2 / Masche 22, weichgegluellt; haelt 45 J (100 g bei 30 m/s) |
| Profilwechsel | 60 bis 90 s, Formschluss ueber eine Zunge in der Endscheibe und zwei Stahlstaebe Ø3 in der Spannweite |
| Kosten | 522 Euro zwingend, 21 Euro spart Zeit, 40 Euro Kamera (spaeter); kein SLS, keine Fremdfertigung noetig |
| Druckteile | 36 Teilenummern (Rev. 3: 127 bis 136 fuer Bauplan-Stufen 1 und 6), 4691 cm3 massiv gerechnet, groesstes Teil 244 mm |

## Etappen

- [x] **M0 Konzept**: Größenabschätzungen, Varianten je Messverfahren
      mit Kosten, Empfehlung, Annahmen und Messliste (`docs/Konzept.md`).
- [x] **M1 Mechanik**: Parameterdatei mit Nachweisen, 27 Bauteile als
      CadQuery-Skripte, Baugruppe, Prüfskript ohne Fehler und ohne
      Warnung, Export nach `out/parts/`, Druckempfehlungen und
      Montagereihenfolge (`docs/Montage.md`).
- [~] **M2 Elektronik und Firmware**, soweit ohne Hardware möglich:
      Elektroschema (nur Kleinspannung), Pinbelegung mit Begründung,
      Prüfliste vor dem ersten Einschalten, Firmware übersetzt mit 191
      Prüfungen der hardwareunabhängigen Logik. **Offen: alles, was
      Hardware braucht** (`firmware/README.md` Abschnitt 6).
- [~] **M3 Messrechner**, soweit ohne Hardware möglich: Regelung auf
      konstante Reynoldszahl, Ablaufsteuerung, Wandkorrekturen,
      Nachlaufauswertung, Datenformat, Simulationsquelle, zweisprachige
      Oberfläche, 102 Tests (`docs/Messrechner.md`). **Offen: Betrieb an
      echter Hardware und die Eingabe der Kalibrierung.**
- [ ] **M4** Bericht, Inbetriebnahme- und Kalibrieranleitung.
- [ ] **M5** Einlauf, Düse, Auslass (gerechnet, nicht konstruiert).

<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Messeinrichtung fuer den Schul-Windkanal

Messstrecke 100 x 100 mm mit Kraftwaage, Winkelantrieb,
Nachlauftraverse, Geschwindigkeits- und Umgebungsmessung,
Fangsicherung, Messknoten (ESP32) und Messrechner mit Weboberflaeche.
Sie liefert die Polaren (c_l, c_d, c_m ueber dem Anstellwinkel), aus
denen der autonome Profil-Optimierer seine Entscheidungen trifft.

Der **Ventilator** liegt im uebergeordneten Repo (`params/`, `scripts/`,
`firmware/`, `docs/`) und wird von hier aus **nicht geaendert**.
Aenderungswuensche an Ventilator oder Firmware stehen ausschliesslich in
[docs/Schnittstellen.md](docs/Schnittstellen.md).

```
messeinrichtung/
  docs/Konzept.md          - Etappe M0: Groessenabschaetzungen, Varianten,
                             Kosten, Entscheidungen; Nachtrag A1 bis A4;
                             Abschnitt 16: was sich in M1 geaendert hat
  docs/Schnittstellen.md   - Schnittstellen zu Einlauf, Diffusor, Ventilator,
                             Firmware; Aenderungswuensche mit Zustand
  docs/Anforderungen_Messstrecke.md - was die handgezeichnete
                             Messstrecke koennen muss (Mass, Toleranz,
                             Bezugskante, Grund)
  docs/Masszeichnung_Messstrecke.pdf - drei bemasste Ansichten der
                             Referenz-Messstrecke, aus den Parametern
                             erzeugt (scripts/masszeichnung.py)
  docs/Pruefung_Handteile.md - Vermessung der Teile aus
                             konstruktion-hand/ mit Urteil
  docs/Messrechner.md      - Etappe M3: Messrechner und Weboberflaeche
                             starten, Tabs, Regelung, Datenformat, Tests
  docs/Elektroschema_Messknoten.md - Etappe M2: Verdrahtung, Pinbelegung,
                             Sicherungen, Pruefung vor dem Einschalten
                             (nur Kleinspannung)
  docs/Nachtprotokoll.md   - Entscheidungen der Nachtsitzung
  docs/Montage.md          - Etappe M1: Druckempfehlungen je Teil,
                             Kaufteile, Montagereihenfolge mit Pruefung
                             nach jedem Schritt, Abnahme, Messliste
  params/parameters.py     - alle Masse der Mechanik an einer Stelle,
                             dazu die Nachweise (Lasten, Spaltbudget,
                             Anschlagkraefte, Portalsteifigkeit,
                             Profilbiegung, Selbsthemmung)
  scripts/konzept_rechnung.py - alle Zahlen des Konzepts (Druckbilanz,
                             Betriebspunkt, Kraefte, Wandkorrekturen,
                             Unsicherheiten, Eigenfrequenzen, Fangsicherung)
  scripts/viewer_polare.py - Winkelplan der Polare als out/polare.json
                             (Bereich, Schritt, Haltezeit, mitdrehende
                             Teile) fuer die Viewer-Sitzung
  scripts/1xx_*.py         - je ein Bauteil (101 bis 126) mit Begruendung
                             der Form im Kopf der Datei
  scripts/_bau.py, _messstrecke.py, _gehaeuse.py - gemeinsame Bausteine
  scripts/baugruppe.py     - alle Teile und Kaufteile in Einbaulage
  scripts/pruefskript.py   - Gueltigkeit, Bauraum, Durchdringungen,
                             Spiele, Mindestwaende, Lage der Bohrungen
  scripts/generate_all.py  - STEP und STL aller Teile nach out/parts/
  scripts/pruefe_handteile.py - vermisst die STL aus konstruktion-hand/
  scripts/masszeichnung.py - erzeugt die bemasste Zeichnung als PDF
  messrechner/             - Etappe M3, nur Standardbibliothek
    konfig.py              - alle Einstellungen an einer Stelle
    aero.py                - XFOIL-Aufruf, Parser, Panelverfahren, Ersatzmodell
    korrektur.py           - Wandkorrekturen, Nachlaufauswertung (Jones)
    auswertung.py          - Luftdaten, Kraefte, Beiwerte, Unsicherheiten
    simulation.py          - Kanal, Modell, Waage mit Rauschen und Drift
    messknoten.py          - Schnittstelle zum Messknoten, Simulation
    ventilator.py          - Client der Ventilator-API, Attrappe
    ventilator_attrappe.py - die Ventilator-API nachgebaut, zum Pruefen
    ablauf.py              - Regelung auf Re, Ablaufsteuerung der Messreihe
    datenformat.py         - Schreiben, Lesen und Pruefen der Messreihen
    server.py              - HTTP-Server und Schnittstelle der Oberflaeche
    web/                   - Oberflaeche (ein HTML, ein CSS, ein JS)
    tests/                 - 93 Tests, Aufruf siehe docs/Messrechner.md
  firmware/                - Etappe M2, Firmware des Messknotens (ESP32)
    lib/kern/              - Rechnung, hardwareunabhaengig, 191 Pruefungen
    src/, src/hal/         - Schleife und Treiber (HX711, AS5048A,
                             TMC2209, BME280, SDP810, TCA9548A)
    test/                  - Tests auf dem Rechner, ohne Hardware
    README.md              - Protokoll, Aufbau, was geprueft ist
  out/konzept.json         - Ergebnis des Rechenskripts
  out/teile.json           - Masse, Volumen und Dateinamen aller Teile
  out/messreihen/          - gemessene oder simulierte Messreihen
```

Rechnung nachvollziehen:

```bash
source .venv/bin/activate          # Umgebung des Hauptprojekts
python messeinrichtung/scripts/konzept_rechnung.py   # nur Standardbibliothek
python messeinrichtung/scripts/pruefskript.py        # braucht CadQuery
python messeinrichtung/scripts/generate_all.py       # braucht CadQuery
python messeinrichtung/scripts/viewer_polare.py      # nur Standardbibliothek
```

Messrechner starten (ohne Hardware, nur Standardbibliothek):

```bash
cd messeinrichtung
python -m messrechner.server --sim        # dann http://localhost:8088
python -m unittest discover -s messrechner/tests -t .
```

Firmware des Messknotens uebersetzen und pruefen (braucht PlatformIO):

```bash
cd messeinrichtung/firmware
pio run -e esp32_messknoten      # uebersetzt, 25 % Flash, 8 % RAM
test/run_host_tests.sh           # 191 Pruefungen der Logik, ohne Hardware
```

`konzept_rechnung.py` braucht nur die Standardbibliothek und liest die
Ventilatorkennlinie aus `web/assets/simulation.json`. Die CAD-Skripte
brauchen CadQuery und eine OpenGL-Bibliothek (`libgl1`), sonst bricht
schon der Import ab.

## Etappen

- [x] **M0 Konzept**: Groessenabschaetzungen, 2 bis 4 Varianten je
      Messverfahren mit Kosten, Empfehlung, 14 Fragen. Antworten und
      Nachtrag (Waagengehaeuse, Spaltbudget, Nachlaufsensor,
      Massstabsversuch) eingearbeitet, `docs/Konzept.md` Abschnitt 15.
**Arbeitsteilung seit 10.12.2026:** Der Windkanal selbst (Einlauf,
Beruhigungskammer, Duese, **Messstrecke**, Auslass) wird von Hand
gezeichnet und liegt auf `main` in `konstruktion-hand/`. Die
**Messstreckenmodule 101 und 102 sind deshalb Referenz und Vorlage,
keine Druckteile mehr.** Sie bleiben im Modell, weil Baugruppe,
Pruefskript, Spaltbudget und alle Schnittstellenmasse an ihnen haengen
und weil die Handzeichnung sie als Vorlage braucht
(`docs/Anforderungen_Messstrecke.md`,
`docs/Masszeichnung_Messstrecke.pdf`). Geprueft werden die Handteile
mit `scripts/pruefe_handteile.py` (`docs/Pruefung_Handteile.md`).

- [x] **M1 Mechanik**: Parameterdatei mit Nachweisen, 25 Bauteile als
      CadQuery-Skripte, Baugruppe, Pruefskript (ohne Fehler und ohne
      Warnung), Export nach `out/parts/`, Druckempfehlungen und
      Montagereihenfolge in `docs/Montage.md`. Sieben Festlegungen des
      Konzepts haben sich dabei geaendert, zwei davon waren falsch:
      `docs/Konzept.md` Abschnitt 16.
- [~] **M2 Elektronik und Firmware** (soweit ohne Hardware moeglich):
      Elektroschema des Messknotens (nur Kleinspannung, zwei getrennte
      Versorgungen, ein Sternpunkt), Pinbelegung mit Begruendung,
      Stueckliste, Pruefliste vor dem ersten Einschalten; Firmware
      uebersetzt (ESP32-DevKitC V4, Arduino, 332 kByte Flash) mit 191
      Pruefungen der hardwareunabhaengigen Logik; Gegenstelle im
      Messrechner (`messrechner.HardwareMessknoten`) gegen eine
      nachgebaute Firmware ueber ein Pseudoterminal geprueft. Offen:
      alles, was Hardware braucht (Register, Zeiten, Drehrichtungen),
      siehe `firmware/README.md` Abschnitt 6.
- [x] **M3 Messrechner** (soweit ohne Hardware moeglich): Regelung auf
      konstante Reynoldszahl, Ablaufsteuerung mit Hin- und Rueckweg,
      Wandkorrekturen und deren Umkehrung, Nachlaufauswertung,
      Datenformat mit Pruefung, Simulationsquelle mit Rauschen, Drift
      und Uebersprechen, Weboberflaeche mit sieben Tabs, Ventilator-API
      gegen eine Attrappe geprueft, 75 Tests. Offen bleibt der Teil, der
      Hardware braucht: `HardwareMessknoten` und die Eingabe der
      Kalibrierung. `docs/Messrechner.md`
- [ ] M4 Bericht, Berechnungsdokumentation, Inbetriebnahme- und
      Kalibrieranleitung, Viewer
- [ ] M5 Einlauf und Diffusor (jetzt uns zugeordnet; Duesenkontur und
      Lage der Druckbohrungen werden in M1 vorgezogen)

## Kurzfassung des Konzepts

| | |
|---|---|
| Geschwindigkeit | 12 bis 28,3 m/s ohne Eingriff am Ventilator, 12 bis 30,1 m/s mit Austrittsdiffusor; geregelt auf konstante Reynoldszahl |
| Profiltiefe | 40 mm (entschieden), Arbeitspunkt Re 7,5 x 10^4 |
| Wellendurchfuehrung | dichtes Waagengehaeuse mit Entlastungsschlauch in den Diffusoreintritt, Labyrinthbuchse, Portal getrennt aufgestellt (Konzept 3.8) |
| Endscheibenspalt | 0,80 mm radial (M1, Budget 0,620 mm), Anschlag 0,20 mm rundum ueber Zugstab Ø6 und Bohrung Ø6,4, elektrische Beruehrungserkennung (Konzept 4.4, 16) |
| Modellachse | senkrecht, Pendelwaage haengend ueber der Messstrecke, dadurch keine Gewichtstara ueber dem Anstellwinkel |
| Kraftmessung | 3 Komponenten, 2 x 500 g + 1 x 100 g Waegezellen, HX711 |
| Widerstand | Nachlauftraverse mit einer Totaldrucksonde auf einem Dreharm (2,2 % Unsicherheit); Waage als Zweitwert und fuer den Abriss |
| Anstellwinkel | NEMA14 (M1) mit selbsthemmender gedruckter Schnecke 1:20, Absolutgeber auf der Modellwelle, Motor im Messtakt stromlos |
| Profilwechsel | 60 bis 90 s, Formschluss ueber eine Zunge 20 x 4,4 mm in der Endscheibe und zwei Stahlstaebe Ø3 in der Spannweite (M1: Stifte und durchgehende Welle sind bei c = 40 mm nicht baubar) |
| Nachlaufmessung | Defizit gegen den Kammertotaldruck, ein Sensor +-500 Pa (Konzept 5) |
| Kosten | 522 Euro zwingend (M1: 49 mehr, Filament und Aluprofile), 21 Euro spart Zeit, 40 Euro nur schoen (Kamera, spaeter); Schneckensatz und Pruefgewichte gestrichen; kein SLS |
| Druckteile | 27 Teile, 3992 cm3, etwa 3,5 kg PETG (ohne die vier Einlegeschalen 2,7 kg), groesstes Teil 244 mm |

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
  scripts/1xx_*.py         - je ein Bauteil (101 bis 125) mit Begruendung
                             der Form im Kopf der Datei
  scripts/_bau.py, _messstrecke.py, _gehaeuse.py - gemeinsame Bausteine
  scripts/baugruppe.py     - alle Teile und Kaufteile in Einbaulage
  scripts/pruefskript.py   - Gueltigkeit, Bauraum, Durchdringungen,
                             Spiele, Mindestwaende, Lage der Bohrungen
  scripts/generate_all.py  - STEP und STL aller Teile nach out/parts/
  out/konzept.json         - Ergebnis des Rechenskripts
  out/teile.json           - Masse, Volumen und Dateinamen aller Teile
```

Rechnung nachvollziehen:

```bash
source .venv/bin/activate          # Umgebung des Hauptprojekts
python messeinrichtung/scripts/konzept_rechnung.py   # nur Standardbibliothek
python messeinrichtung/scripts/pruefskript.py        # braucht CadQuery
python messeinrichtung/scripts/generate_all.py       # braucht CadQuery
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
- [ ] M2 Elektronik und Firmware des Messknotens
- [ ] M3 Messrechner, Datenformat, Auswertung, Weboberflaeche,
      Simulationsbetrieb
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
| Druckteile | 25 Teile, 3925 cm3, etwa 3,5 kg PETG (ohne die vier Einlegeschalen 2,7 kg), groesstes Teil 244 mm |

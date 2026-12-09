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
                             Kosten, Empfehlung, offene Entscheidungen
  docs/Schnittstellen.md   - Schnittstellen zu Einlauf, Diffusor, Ventilator,
                             Firmware; Aenderungswuensche mit Zustand
  scripts/konzept_rechnung.py - alle Zahlen des Konzepts (Druckbilanz,
                             Betriebspunkt, Kraefte, Wandkorrekturen,
                             Unsicherheiten, Eigenfrequenzen, Fangsicherung)
  out/konzept.json         - Ergebnis des Rechenskripts
  params/                  - (ab Etappe M1) zentrale Parameterdatei
```

Rechnung nachvollziehen:

```bash
source .venv/bin/activate          # Umgebung des Hauptprojekts
python messeinrichtung/scripts/konzept_rechnung.py
```

Das Skript braucht nur die Standardbibliothek und liest die
Ventilatorkennlinie aus `web/assets/simulation.json`.

## Etappen

- [x] **M0 Konzept**: Groessenabschaetzungen, 2 bis 4 Varianten je
      Messverfahren mit Kosten, Empfehlung, 14 offene Fragen
      (`docs/Konzept.md` Abschnitt 15). **Wartet auf Antworten.**
- [ ] M1 Mechanik: Parameterdatei, CadQuery-Skripte, Druckempfehlungen,
      Montagereihenfolge, Pruefskript
- [ ] M2 Elektronik und Firmware des Messknotens
- [ ] M3 Messrechner, Datenformat, Auswertung, Weboberflaeche,
      Simulationsbetrieb
- [ ] M4 Bericht, Berechnungsdokumentation, Inbetriebnahme- und
      Kalibrieranleitung, Viewer
- [ ] M5 (Vorschlag, siehe Frage 4) Einlauf und Diffusor

## Kurzfassung des Konzepts

| | |
|---|---|
| Geschwindigkeit | 12 bis 28,3 m/s ohne Eingriff am Ventilator, 12 bis 30,9 m/s mit Austrittsdiffusor; geregelt auf konstante Reynoldszahl |
| Profiltiefe | 40 mm empfohlen (Abwaegung gegen 50 und 30 mm im Konzept 3.3), Re 8,4 x 10^4 |
| Modellachse | senkrecht, Pendelwaage haengend ueber der Messstrecke, dadurch keine Gewichtstara ueber dem Anstellwinkel |
| Kraftmessung | 3 Komponenten, 2 x 500 g + 1 x 100 g Waegezellen, HX711 |
| Widerstand | Nachlauftraverse mit einer Totaldrucksonde auf einem Dreharm (2,2 % Unsicherheit); Waage als Zweitwert und fuer den Abriss |
| Anstellwinkel | NEMA17 mit selbsthemmender Schnecke 1:20, Absolutgeber auf der Modellwelle, Motor im Messtakt stromlos |
| Profilwechsel | 60 bis 90 s, Formschluss ueber zwei Stifte, Welle durch das ganze Profil (zugleich die Sicherung) |
| Kosten | etwa 500 Euro, kein SLS, keine Teile ausserhalb des Schulbudgets |

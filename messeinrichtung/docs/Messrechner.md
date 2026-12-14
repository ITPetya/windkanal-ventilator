<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Messrechner und Weboberfläche

Version 0.9.0-beta. Der Messrechner fährt die Messreihe, regelt die
Geschwindigkeit, wertet aus, schreibt die Daten und zeigt alles in
einer Weboberfläche. Er läuft **ohne Hardware** im Simulationsbetrieb,
und das ist bisher der einzige erprobte Betrieb
(`docs/Reifegrad.md`).

Reine Standardbibliothek: kein pip install, keine Bibliothek aus dem
Netz, läuft auf einem Einplatinenrechner mit Python 3.11 oder neuer.

**Zweisprachig.** Oberfläche und Meldungen gibt es auf Deutsch und
Englisch, Umschalter oben rechts (DE / EN). Die Wahl wird im Browser
gemerkt; ohne Wahl entscheidet die Browsersprache. Die Meldungen des
Ablaufs kommen als Paar aus beiden Sprachen über die Schnittstelle, die
festen Texte der Oberfläche stehen in `messrechner/web/texte.js`, die
der Software in `messrechner/texte.py`.

---

## 1. Starten

```bash
cd messeinrichtung
python -m messrechner.server --sim
```

Dann im Browser `http://localhost:8088` öffnen. Von einem anderen
Rechner aus: `http://<ip-des-messrechners>:8088`.

Nützliche Schalter:

| Schalter | Wirkung |
|---|---|
| `--port 9000` | anderer Port |
| `--sim` | Simulationsbetrieb (Vorgabe) |
| `--hardware` | echter Messknoten und echte Ventilatorsteuerung |
| `--ventilator http://windkanal.local` | Adresse der Steuerung |
| `--knoten /dev/ttyUSB0` | serielle Schnittstelle des Messknotens |
| `--konfig konfig.json` | Konfiguration aus einer Datei |
| `--ventilator-passwort …` | Passwort der Steuerung; besser über die Umgebungsvariable |

Eine Messreihe startet man im Tab **Ablauf**: Profil, Reynoldszahl,
Winkelbereich und Mittelungszeit eintragen, dann oben rechts
"Messreihe starten". Der **Zeitraffer** ist nur für die Simulation:
1 bedeutet Echtzeit, 0,05 heißt zwanzigfach schneller, 0 so schnell
wie der Rechner kann. Eine Polare von -10 bis +20 Grad in 2-Grad-
Schritten mit Hin- und Rückweg dauert in Echtzeit etwa 25 Minuten
und im Zeitraffer 0,05 etwa eine Minute.

## 2. Die Tabs

| Tab | was man sieht |
|---|---|
| **Live** | Geschwindigkeit, Staudruck, Reynoldszahl, Gasvorgabe; die drei Kräfte als Balken mit dem Anteil am Messbereich und einer roten Marke bei 80 Prozent; Ampeln für Gehäusedruck, Berührung, Anschlag und Fensterschalter |
| **Polare** | c_l über α, c_d über c_l, c_m über α, Hin- und Rückweg getrennt, dazu die Punkttabelle mit Unsicherheiten |
| **Ablauf** | die Kette der Phasen, der aktive Kasten leuchtet; Einstellungen der Messreihe; Warnungen |
| **Nachlauf** | das Totaldruckprofil der letzten Traversenfahrt; die farbige Fläche ist der Impulsverlust, ihr Integral der Widerstand |
| **Vergleich** | gemessene Polare gegen die Rechnung, mit Schalter für die Wandkorrektur und der mittleren Abweichung in Prozent |
| **Kalibrierung** | die neun Schritte der Kalibrierung in der richtigen Reihenfolge; Eingabe kommt mit der Hardware |
| **Optimierer** | Liste der gespeicherten Messreihen; der Stammbaum entsteht, sobald der Optimierer Profile erzeugt |

## 3. Ventilator: echt oder nachgebaut

Die Steuerung wird über ihre REST-Schnittstelle angesprochen, mit
Anmeldung, **Lebenszeichen alle 500 ms in einem eigenen Thread** und
`throttle` statt `setpoint` (Ausbaustufe 1 hat keine Drehzahlmessung).

**Das Passwort steht nirgends im Quelltext und nirgends in der
Konfigurationsdatei.** Der Messrechner nimmt es aus der Umgebung:

```bash
export MESSRECHNER_VENTILATOR_PASSWORT='…'
python -m messrechner.server --hardware
```

Ohne Passwort verweigert er die Anmeldung und sagt, welche beiden Wege
es gibt. `Konfig.speichern()` entfernt das Passwort aus der Datei und
schreibt stattdessen einen Hinweis; wer es doch einträgt, wird von der
Umgebungsvariable überstimmt.

Zum Prüfen ohne Ventilator gibt es eine Attrappe, die dieselbe
Schnittstelle über HTTP anbietet:

```bash
python -m messrechner.ventilator_attrappe --port 8080
python -m messrechner.server --hardware --ventilator http://127.0.0.1:8080
```

Die Attrappe würfelt bei jedem Start ein **neues Passwort** und gibt
es aus; ein festes Standardpasswort gibt es nicht. Sie hält sich an die
Regeln der echten Firmware: Token,
Gasgrenze 71,6 Prozent, Rampe, Ablehnung von `setpoint` in Stufe 1
und **Watchdog**: bleibt das Lebenszeichen länger als 2 s aus, geht
sie auf `fault = watchdog`. Genau das prüft `test_ventilator.py`.

## 4. Geschwindigkeitsregelung

Geregelt wird auf **konstante Reynoldszahl**, nicht auf konstanten
Staudruck: ν ändert sich zwischen 15 und 30 Grad C um etwa 9 Prozent,
und nur bei konstanter Reynoldszahl sind Polaren von verschiedenen
Tagen vergleichbar.

Istwert ist die aus Staudruck, Dichte und Zähigkeit gerechnete
Reynoldszahl, Stellgröße die Gasvorgabe. Der Regler ist ein
PI-Regler in Geschwindigkeitsform mit 2 Hz Takt, begrenzter
Stellgrößenänderung (3 Prozent je Takt) und Anti-Windup. Erreicht er
den Sollwert nicht innerhalb von 60 s, bricht die Messreihe ab,
statt stillschweigend bei kleinerer Reynoldszahl weiterzumessen.

## 5. Vergleichsrechnung

Reihenfolge: **XFOIL**, wenn es im Pfad liegt; sonst das eingebaute
Panelverfahren.

XFOIL ist hier **nicht** übersetzt. Es ist Fortran und braucht
`gfortran` und ein paar X11-Bibliotheken; auf dieser Maschine ist
weder das eine noch das andere vorhanden. Vorbereitet ist alles:
Aufruf, Eingabeskript, Parser der Polarendatei und die Prüfung, ob
der Befehl existiert. Sobald `xfoil` installiert ist (unter Debian
`apt install xfoil`, auf dem Pi notfalls selbst übersetzen), nimmt
der Messrechner es von allein.

Die Rückfallebene ist ein eigenes Panelverfahren nach Hess und Smith
(Quellbelegung je Panel plus umlaufende Wirbelstärke,
Kutta-Bedingung). Es liefert c_l und c_m **ohne Reibung**:

- NACA 0012 bei 5 Grad: c_l = 0,603 (dünne Profiltheorie 0,548, mit
  Dickeneinfluss etwa 0,59)
- NACA 2412 bei 0 Grad: c_l = 0,256, c_m,c/4 = -0,054 (Lehrbuch -0,05)

Für den Simulationsbetrieb kommt ein grobes Ersatzmodell für Abriss
und Widerstand dazu (`aero.ersatzpolare`). Es ist **keine
Vorhersage**, sondern erzeugt plausible Zahlen, damit Ablauf,
Auswertung und Oberfläche ohne Hardware prüfbar sind. Jede damit
erzeugte Messreihe trägt `software.simulation = true`, und die
Oberfläche zeigt oben rechts ein gelbes SIM.

## 6. Was die Simulation nachbildet

| Größe | Wert | Quelle |
|---|---|---|
| Rauschen der 500-g-Zellen | 2,5 mN | Konzept 4.2, ANNAHME 25 |
| Rauschen der 100-g-Zelle | 0,5 mN | dito |
| Nullpunktdrift | 5 mN in 10 min | Abnahme S9 in `Montage.md` |
| Übersprechen | 1,0 Prozent | Konzept 4.2, ANNAHME 26 |
| Turbulenz der Anströmung | 0,5 Prozent auf v | ANNAHME 3 |
| Verzögerung des Ventilators | Zeitkonstante 1,5 s | geschätzt |
| Winkelgeber | 0,01 Grad Streuung | Konzept 7 |

Die Kette läuft rückwärts: aus der wahren Polare werden über die
**Umkehrung** der Wandkorrektur die unkorrigierten Beiwerte, daraus
die Kräfte, daraus die Zellenwerte. Die Auswertung rechnet vorwärts.
Ohne Rauschen muss am Ende genau die eingesetzte Polare
herauskommen; das prüft `test_simulation.py` auf sechs Stellen.

## 7. Daten

Je Messreihe ein Verzeichnis unter `out/messreihen/`:

```
2026-12-10T01-14-22_NACA0012/
    messreihe.json        vollständig, das liest der Optimierer
    punkte.csv            Semikolon, Punkt als Dezimaltrenner, erste Zeile sep=;
    nachlauf/alpha_+04.0_auf.csv
```

Das Format ist in `Konzept.md` 10.4 festgelegt und wird beim
Schreiben geprüft: jeder Punkt braucht Unsicherheiten, den
unkorrigierten Wert, die Quelle des Widerstands, den Zweig und die
Kennzeichnung von Berührung und Anschlag. Fehlt etwas, wirft
`datenformat.Messreihe.punkt_hinzu` einen Fehler, statt eine
unvollständige Datei zu schreiben.

## 8. Tests

```bash
cd messeinrichtung
python -m unittest discover -s messrechner/tests -t .
```

102 Tests, Laufzeit etwa 80 s. Sie prüfen unter anderem:

- die Wandkorrektur gegen die Tabelle in `Konzept.md` 3.3 und gegen
  ihre eigene Umkehrung,
- die Nachlaufauswertung gegen eine Handrechnung mit rechteckigem
  Defizit,
- das Panelverfahren gegen die dünne Profiltheorie und gegen den
  Lehrbuchwert von c_m am NACA 2412,
- die Luftdaten gegen die Normatmosphäre,
- den Ventilator-Client gegen die nachgebaute API über HTTP,
  einschließlich Gasgrenze, Ablehnung von `setpoint` in Stufe 1 und
  Watchdog,
- den ganzen Ablauf: Hin- und Rückweg, Abbruch bei Berührung, bei
  offenem Fenster, bei falschem Gehäusedruck, bei nicht erreichbarer
  Reynoldszahl und auf Wunsch des Bedieners,
- dass die gemessene Polare die eingesetzte Wahrheit auf 3 Prozent
  trifft,
- den Hardware-Messknoten gegen eine nachgebaute Firmware über ein
  Pseudoterminal: Anmelden, Kennlinien setzen, Rohwerte in Newton,
  Warten auf den Stillstand, durchgerutschtes Schneckenrad,
  Bootmeldungen des ESP32, schweigender Knoten,
- dass die Flaggenbits in `messknoten.FLAGGE` mit
  `firmware/lib/kern/Sicherheit.h` übereinstimmen (der Test liest die
  Header-Datei).
- die Zweisprachigkeit: jeder Textschlüssel in beiden Sprachen
  vorhanden und nicht leer, jeder in HTML und `app.js` benutzte
  Schlüssel definiert, gleiche Platzhalter in beiden Sprachen, keine
  deutschen Literale mehr in `app.js`,
- dass die Anmeldung am Ventilator ohne Passwort abgelehnt wird und
  die Meldung den Weg über die Umgebungsvariable nennt.

## 9. Was noch fehlt

- **Messknoten-Hardware**: Die Gegenstelle ist geschrieben
  (`messknoten.HardwareMessknoten`, Protokoll in `firmware/README.md`)
  und gegen eine nachgebaute Firmware geprüft. Was fehlt, ist der
  Knoten selbst; alles Hardwarenahe steht in
  `firmware/README.md`, Abschnitt 6.
- **Kalibrierung**: Die Oberfläche führt durch die Schritte, die
  Eingabe der Messwerte und das Bestimmen der Matrix kommen mit der
  Hardware.
- **XFOIL**: nicht übersetzt, siehe 5.
- **Optimierer**: Der Stammbaum zeigt bisher nur die Messreihen. Der
  Optimierer selbst ist nicht Teil von M3.
- **Kamerabild** im Tab Live: Stufe 3 der Kostenliste.

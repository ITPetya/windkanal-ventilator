# Windkanal-Axialventilator

Parametrischer CAD-Entwurf eines Axialventilators (Triebwerks-Bauweise) fuer
einen kleinen saugenden Schul-Windkanal. Alle Bauteile werden aus einer
zentralen Parameterdatei per CadQuery erzeugt und als STEP/STL exportiert.

Auslegungspunkt: Q = 0,30 m^3/s, Delta p_t = 250 Pa, Kanal-ID 150 mm,
n = 5500 1/min, D_Nabe = 56 mm (beide begruendet aus der Vorgabespanne
gewaehlt, s. Bericht). Details siehe `docs/Auslegungsbericht.md`.

## Projektstruktur

```
docs/              Auslegungsbericht.md      - Rechnung, Annahmen, Pruefergebnisse
                   Stueckliste.md            - Bauteile + Kaufteile
                   Druckempfehlungen.md      - P2S-Druckparameter je FDM-Teil
                   Montageanleitung.md       - Schritt-fuer-Schritt-Montage
params/            zentrale Parameterdatei (parameters.py)
scripts/           ein Python-Skript pro Bauteil + Baugruppe + Pruefskript
out/               generierte STEP/STL-Dateien (Ergebnis von generate_all.py)
```

## Einrichtung der Umgebung

Getestet auf Raspberry Pi OS (Debian 13, aarch64), Python 3.13.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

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

Erzeugt alle Einzelteile, die Baugruppe (`out/assembly/Baugruppe.step`) und
fuehrt das Pruefskript aus. Ergebnis der Pruefungen steht am Ende der
Konsolenausgabe und in `docs/Auslegungsbericht.md`, Abschnitt "Pruefergebnisse".

## Status

- [x] Etappe 1: Umgebung
- [x] Etappe 2: Auslegungsrechnung und Bericht
- [x] Etappe 3: Parameterdatei
- [x] Etappe 4: Bauteile
- [x] Etappe 5: Baugruppe und Pruefskript
- [x] Etappe 6: Stueckliste, Druckempfehlungen, Montageanleitung

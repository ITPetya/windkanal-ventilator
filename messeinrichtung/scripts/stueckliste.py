# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Stückliste und Fremdfertigung als CSV erzeugen.

Zwei Dateien, beide mit Semikolon getrennt und in UTF-8 mit BOM, damit
Tabellenprogramme sie in Deutschland ohne Nachfrage richtig öffnen:

  stueckliste/stueckliste.csv    - alles, was gekauft wird
  stueckliste/fremdfertigung.csv - alles, was man fertigen lassen kann,
                                   wenn man keinen Drucker hat

Die Kaufteile stehen als Tabelle in diesem Skript, weil sie nirgends
sonst maschinenlesbar vorliegen (Quelle: docs/Konzept.md 12,
docs/Elektroschema_Messknoten.md 7, docs/Montage.md 2). Die Druckteile
der Fremdfertigung kommen dagegen aus out/teile.json, also aus der
Geometrie selbst, und ändern sich mit ihr.

**Preise sind Schätzungen** (Stand Dezember 2026, ANNAHME 23 des
Konzepts: ±30 %). Sie sind keine Angebote. Die Bezugsquellen sind
Beispiele in Deutschland, keine Empfehlung und keine Werbung; jede
Position ist auch anderswo zu bekommen, die Spalte Alternative nennt
den Weg.

Aufruf: python scripts/stueckliste.py [zielordner]
"""

import csv
import json
import pathlib
import sys

HIER = pathlib.Path(__file__).resolve().parent.parent

SPALTEN = ["Pos", "Stufe", "Bezeichnung", "Spezifikation", "Menge",
           "Bezugsquelle Beispiel (DE)", "Preis EUR", "Alternative"]

# Pos, Stufe, Bezeichnung, Spezifikation, Menge, Bezugsquelle, Preis, Alternative
KAUFTEILE = [
    (1, 1, "Wägezelle Biegebalken",
     "500 g, TAL220B oder CZL635, 4-Leiter", "2 Stück",
     "Elektronikversand (Berrybase, Amazon)", 24,
     "jede Biegebalkenzelle 500 g mit 10 kg/mm Steifigkeit; Nenndurchbiegung prüfen (Konzept 4.3)"),
    (2, 1, "Wägezelle Biegebalken",
     "100 g, TAL221", "1 Stück",
     "Elektronikversand (Berrybase, Amazon)", 13,
     "200-g-Zelle, dann 2 % mehr Unsicherheit im Widerstand"),
    (3, 1, "Wandlermodul HX711",
     "24 bit, 80 Hz umschaltbar", "3 Stück",
     "Elektronikversand (AZ-Delivery, Eckstein)", 9,
     "ADS1232 oder NAU7802, beide brauchen eigenen Treiber in der Firmware"),
    (4, 1, "Differenzdrucksensor Nachlauf",
     "±500 Pa, I2C, SDP810-500Pa, 0,2 % Messbereich", "1 Stück",
     "Distributor (Mouser, Digikey)", 38,
     "SDP31 oder SDP800-Reihe; ohne Sensirion-Sensor wird die Nachlaufmessung ungenau (Konzept 5)"),
    (5, 1, "Differenzdrucksensor Staudruck",
     "±1000 Pa, I2C, AMS5915-0010-D oder Honeywell ABP2", "1 Stück",
     "Distributor (Mouser, Digikey)", 45,
     "zweiter XGZP6847A für 11 EUR, dann 0,9 % statt 0,37 % Unsicherheit in v (Konzept 12)"),
    (6, 1, "Drucksensor Dichtheit",
     "±1000 Pa, I2C, XGZP6847A", "1 Stück",
     "Elektronikversand (Eckstein)", 11,
     "jeder I2C-Sensor ±1000 Pa; dieser Kanal misst nur Plausibilität"),
    (7, 1, "Umgebungssensor",
     "BME280-Modul, I2C, Druck/Temperatur/Feuchte", "1 Stück",
     "Elektronikversand (AZ-Delivery)", 6,
     "BMP280 plus getrennter Feuchtesensor; Feuchte geht nur mit 0,1 % in die Dichte ein"),
    (8, 1, "I2C-Multiplexer",
     "TCA9548A, 8 Kanäle", "1 Stück",
     "Elektronikversand (Berrybase)", 4,
     "PCA9546A; nötig, weil mehrere Sensoren dieselbe I2C-Adresse haben"),
    (9, 1, "Schrittmotoren",
     "NEMA14 0,1 Nm (Anstellwinkel) und NEMA17 0,4 Nm (Traverse)", "2 Stück",
     "Elektronikversand (Eckstein, Amazon)", 28,
     "ausgebaute Drucker-Motoren; Haltemoment und Flanschmaß müssen passen"),
    (10, 1, "Schrittmotortreiber",
     "TMC2209, Standalone, MS1/MS2 auf 16 Mikroschritte", "2 Stück",
     "Elektronikversand (Eckstein)", 13,
     "A4988 oder DRV8825, lauter und gröber; Firmware braucht keine Änderung"),
    (11, 1, "Magnetischer Absolutgeber",
     "AS5048A-Modul, SPI, 14 bit, mit diametralem Magnet", "1 Stück",
     "Elektronikversand (Eckstein, Mouser)", 12,
     "AS5600 (I2C, 12 bit), dann 0,09 Grad Auflösung statt 0,02"),
    (12, 1, "Reedkontakt und Referenzschalter",
     "Reed für das Fenster, 2 Mikroschalter als Referenz", "3 Stück",
     "Elektronikversand (Reichelt)", 9,
     "optische Endschalter; der Fensterschalter muss ein Öffner sein (Ruhestrom)"),
    (13, 1, "Versorgung",
     "Steckernetzteil 12 V / 2 A, DC/DC-Wandler 5 V, Linearregler 3,3 V", "1 Satz",
     "Elektronikversand (Reichelt)", 20,
     "jedes CE-geprüfte 12-V-Netzteil ab 1,5 A; keine Netzspannung im Aufbau (SICHERHEIT.md 6)"),
    (14, 1, "Aufbaumaterial Elektronik",
     "Lochraster, Schraubklemmen, Stiftleisten, Silikonlitze, Schrumpfschlauch", "1 Satz",
     "Elektronikversand (Reichelt)", 30,
     "Platine statt Lochraster; die Pinbelegung steht in docs/Elektroschema_Messknoten.md"),
    (15, 1, "Rundmaterial Stahl und Messing",
     "Silberstahl Ø8 h6 500 mm, Ø3 500 mm, Ø6 500 mm, Messingrohr 6 x 1", "1 Satz",
     "Technischer Handel (Maedler, Amazon)", 14,
     "Ø8 h6 ist Pflicht (Lagersitz 608), der Rest geht auch als Baumarktware"),
    (16, 1, "Kugellager",
     "2 x 608-2RS (Modellwelle), 2 x 686-2RS (Traverse und Schnecke)", "4 Stück",
     "Technischer Handel, Amazon", 8,
     "jede Qualität ab ABEC-1; Reibmoment geht in die Waage ein (Messliste 14a)"),
    (17, 1, "Pendeldraht und Dichtschnur",
     "Stahldraht Ø0,5, Dyneema 0,2 mm, O-Ring-Schnur Ø2 für die Fenster", "1 Satz",
     "Angelbedarf, Dichtungshandel", 12,
     "Gitarrensaite statt Stahldraht; die O-Ring-Schnur muss weich sein (Shore A 40 bis 50)"),
    (18, 1, "PMMA-Scheiben",
     "3 mm, 2 x 102 x 102 mm (Fenster) und 1 x 70 x 70 mm (Gehäusedeckel)", "1 Satz",
     "Kunststoffhandel (Modulor, örtlich)", 16,
     "Polycarbonat 3 mm, bruchfester, aber kratzempfindlich; Zuschnitt beim Händler"),
    (19, 1, "Siebgewebe Beruhigungskammer",
     "Edelstahl, Draht 0,2 mm, offener Anteil f = 0,6, 300 x 300 mm", "2 Stück",
     "Drahtgewebehandel (Haberkorn, Spoerl)", 25,
     "f = 0,55 bis 0,65 ist zulässig; engeres Sieb kostet Geschwindigkeit (Konzept 6)"),
    (20, 1, "Drahtgewebe Fanggitter",
     "Edelstahl, Masche 22 mm, Draht Ø1,2 mm, WEICHGEGLÜHT (A ≥ 30 %), 200 x 200 mm", "1 Stück",
     "Drahtgewebehandel, Metallhandel", 15,
     "Masche 16 oder Draht Ø1,6 bei geringerer Bruchdehnung, kostet 0,7 m/s (SICHERHEIT.md 3)"),
    (21, 1, "Sondenrohr und Schläuche",
     "Edelstahlrohr 1,2 x 0,3 mm (Sonde), Silikonschlauch 2 x 4 mm, 3 m", "1 Satz",
     "Modellbau, Laborbedarf", 14,
     "Kanüle 1,2 mm aus dem Laborbedarf; der Entlastungsschlauch darf nicht knicken"),
    (22, 1, "Messingröhrchen",
     "Ø1,5 mm (Wanddruckbohrungen, 12 Stück) und Ø3 mm (Kammersonde)", "1 Satz",
     "Modellbau", 7,
     "Kanülen; die Röhrchen werden eingeklebt und müssen 590 Pa halten"),
    (23, 1, "Wirbelstromdämpfer",
     "Neodymmagnet Ø20 x 5 mm und Aluminiumblech 2 mm", "1 Satz",
     "Amazon, Baumarkt", 6,
     "Kupferblech statt Aluminium, etwas stärkere Dämpfung"),
    (24, 1, "Dichtband",
     "Moosgummi 5 x 3 mm selbstklebend, 3 m", "1 Rolle",
     "Baumarkt", 6,
     "EPDM-Dichtband gleicher Dicke; die Nut ist 5,5 x 1,5 mm (Schnittstellen F2)"),
    (25, 1, "Silikonfolie",
     "0,3 mm, für die Manschetten der Portalfüße", "1 Stück",
     "Modellbau, Amazon", 6,
     "Fahrradschlauch; die Manschette muss weich sein, sonst überträgt sie Kraft in die Waage"),
    (26, 1, "Berührungserkennung",
     "Aluminiumklebeband und dünne Litze", "1 Satz",
     "Baumarkt", 4,
     "Kupferband; beide Ringe liegen auf einem Eingang (Entscheidungen E23)"),
    (27, 1, "Verbindungselemente",
     "Gewindeeinsätze M3 (etwa 60), Schrauben M3 und M4, 2 Kniehebelspanner", "1 Satz",
     "Amazon, Elektronikversand", 30,
     "Einpressmuttern statt Gewindeeinsätzen; ohne Kniehebelspanner dauert der Tausch länger"),
    (28, 1, "Filament",
     "PETG und PLA, 3,5 kg gesamt (ohne Einlegeschalen 2,7 kg)", "4 Rollen",
     "Filamenthandel", 70,
     "ASA für die Teile im Luftstrom; PLA nur für Lehren, nicht für tragende Teile"),
    (29, 1, "Aluminiumprofil Portal",
     "30 x 60 Nut 8, 2 x 447 mm, mit Nutsteinen und Schrauben", "1 Satz",
     "Profilhandel (Motedis, Dold)", 25,
     "Profil 30 x 30 doppelt, dann 40 % weniger steif (Konzept 4.2)"),
    (30, 2, "Drucksensor Waagengehäuse",
     "±1000 Pa, I2C, XGZP6847A, vierter Kanal", "1 Stück",
     "Elektronikversand (Eckstein)", 11,
     "Kanal 3 zur Abnahme umstecken; dann fehlt die dauerhafte Überwachung (Konzept 3.8)"),
    (31, 2, "Filament für Reserveteile",
     "PETG, Bruchteile und zweite Profilserie", "0,5 kg",
     "Filamenthandel", 10,
     "entfällt, wenn Pos. 28 großzügig bestellt wird"),
    (32, 3, "Kamera",
     "Raspberry-Pi-Kamera oder USB-Webcam", "1 Stück",
     "Elektronikversand", 40,
     "Handy am zweiten Fenster; Halterung und Fenster sind ohnehin vorgesehen"),
]

# Bezeichnung, Verfahren, Werkstoff, Menge, Anbieter, Preis, Alternative
FREMD_SONST = [
    ("PMMA-Zuschnitte", "Lasern oder Sägen und Entgraten", "PMMA 3 mm",
     "3 Teile (2 x 102 x 102, 1 x 70 x 70)",
     "Zuschnittdienst des Kunststoffhandels", 20,
     "selbst sägen und mit 400er Papier planschleifen; Kanten müssen dicht anliegen"),
    ("Zuschnitt Fanggittergewebe", "Scheren oder Wasserstrahl", "Edelstahlgewebe 1,2 / 22",
     "1 Stück 124 x 124 mm",
     "Drahtgewebehandel (Zuschnitt auf Maß)", 10,
     "mit der Blechschere schneiden und die Ränder in der Nut abkanten (Montage 4a)"),
    ("Reiben der Stiftbohrungen", "Reiben Ø3 H7", "PETG-Druckteile",
     "8 Bohrungen",
     "nicht nötig: Handreibahle Ø3 H7 aus dem Werkzeughandel", 12,
     "Bohrung Ø2,9 drucken und mit der Reibahle von Hand nacharbeiten (Montage 3)"),
]


def kaufteile_schreiben(ziel):
    with open(ziel, "w", newline="", encoding="utf-8-sig") as f:
        s = csv.writer(f, delimiter=";")
        s.writerow(SPALTEN)
        for z in KAUFTEILE:
            s.writerow(list(z[:6]) + [f"{z[6]}", z[7]])
        for stufe, text in ((1, "Summe Stufe 1 (zwingend)"),
                            (2, "Summe Stufe 2 (spart Zeit)"),
                            (3, "Summe Stufe 3 (nur schön)")):
            summe = sum(z[6] for z in KAUFTEILE if z[1] == stufe)
            s.writerow(["", stufe, text, "", "", "", f"{summe}", ""])
    return len(KAUFTEILE)


def fremdfertigung_schreiben(ziel, teile):
    with open(ziel, "w", newline="", encoding="utf-8-sig") as f:
        s = csv.writer(f, delimiter=";")
        s.writerow(["Pos", "Bezeichnung", "Verfahren", "Werkstoff", "Menge",
                    "Bezugsquelle Beispiel (DE)", "Preis EUR (geschätzt)",
                    "Alternative"])
        pos = 0
        gesamt = 0.0
        for t in teile:
            pos += 1
            # 3D-Druckdienste rechnen nach Volumen; 0,22 EUR je cm3 ist ein
            # Mittelwert deutscher Anbieter fuer FDM in PETG (ANNAHME).
            preis = round(t["volumen_cm3"] * t["qty"] * 0.22)
            gesamt += preis
            s.writerow([f"D{pos}", f'{t["nr"]} {t["name"].replace("_", " ")}',
                        f'{t["process"]}-Druck, Schichthöhe 0,20 mm, Wand 3 bis 4,'
                        f' Füllung nach docs/Montage.md 1',
                        t["material"], f'{t["qty"]} Stück',
                        "3D-Druckdienst (örtlich oder online)", f"{preis}",
                        "selbst drucken: jeder FDM-Drucker ab 250 x 250 x 250 mm Bauraum"])
        s.writerow(["", "Summe Druckteile", "", "", "", "", f"{round(gesamt)}",
                    "selbst drucken: etwa 70 EUR Filament (Stückliste Pos. 28)"])
        for i, z in enumerate(FREMD_SONST, 1):
            s.writerow([f"F{i}"] + list(z[:5]) + [f"{z[5]}", z[6]])
    return pos + len(FREMD_SONST)


def main(ordner):
    ordner = pathlib.Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    teile = json.loads((HIER / "out" / "teile.json").read_text())["teile"]
    n1 = kaufteile_schreiben(ordner / "stueckliste.csv")
    n2 = fremdfertigung_schreiben(ordner / "fremdfertigung.csv", teile)
    print(f"stueckliste.csv: {n1} Kaufteile")
    print(f"fremdfertigung.csv: {n2} Positionen ({len(teile)} Druckteile)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HIER / "stueckliste")

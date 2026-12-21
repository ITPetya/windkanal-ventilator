# Bestellnotiz SLS (Rev. 11)

Stand: **bestellt bei PCBWay (Auftrag C-5C2W1134123A), eingefroren bis auf Rev. 13b (Rückfrage des Fertigers)**. Material und Stückzahl noch eintragen. JLC3DP (3301PA, je 2 Stück) war nur angefragt, nie bestellt (Korrektur 21.12.2026). Die Xometry-Bestellung vom 16.12.2026 wurde storniert. Freigegeben am 16.12.2026 zur Bestellung (Spitzendurchmesser 148,45 mm, Nutzerentscheidung D12). Prüfskript 221/221, Freigabeprüfung: je ein Volumenkörper mit einer Hülle, Achsschnitte ohne Wand unter 1,5 mm. Spitzendurchmesser nach Eingang messen.

| Teil | Datei | Stückzahl |
|---|---|---|
| 03 Laufrad | `03_Laufrad_SLS_PA12_x1.step` | 1 |
| 05 Rotoradapter | `05_Rotoradapter_SLS_PA12_x1.step` | 1 |

## Für alle Teile

- Verfahren und Werkstoff: **SLS, PA12** (PA 2200 oder gleichwertig), Farbe natur/grau
- Nachbearbeitung: Pulver entfernen (Strahlen), **kein Vapor Smoothing**, nicht färben, nicht beschichten
- Allgemeintoleranz: **ISO 2768-f**
- Einheit mm, Lage wie in der STEP-Datei; Ausrichtung im Bauraum frei
- Laufrad 03 Hüllmaß ca. 148,5 x 148,5 x 39 mm: Fertiger mit Bauraum > 150 mm (geprüft <= 330 mm)

## 03 Laufrad: kritische Maße

- Spitzendurchmesser (Hüllkreis der 9 Schaufelspitzen) Ø148.45 mm: Prüfmaß beim Wareneingang (Spitzenspiel, Berechnungen Kap. 18)
- Nabenbohrung Ø30.2 mm (Zapfen 05 Ø29.9), Nabe Ø60 x 39 mm
- Bohrungen Ø4.0 mm für Gewindeeinsätze M3 (hinten 3x auf Lochkreis 42, vorn radial für den Spinner): nicht nacharbeiten
- Schaufeln mit Wurzelkehle R 2: keine Stützstrukturreste, Kanten nicht verrunden
- Erleichterungstaschen sind nach hinten offen: Pulver vollständig entfernen (Strahlen)

## 05 Rotoradapter: kritische Maße

- Zapfen Ø29.9 x 8 mm (in Nabenbohrung 03 Ø30.2)
- Wellenbohrung Ø4.05 mm (Sackbohrung, Motorwelle Ø4; wird nach dem Druck aufgerieben)
- Kopfsenkungen der Glockenschrauben Ø6.0, Tiefe 6.0 mm (ISO 4762 M3 x 16, Einschraubtiefe 7.0 mm)
- 2 Magnettaschen Ø2.0 x 2.2 mm gegenüber in der Ringstirn (werden nach dem Druck mit 2,05 aufgerieben)
- Senkungen der Nabenschrauben auf Lochkreis 42 (Köpfe bündig, dort liegt die Glockenstirn an)

## Nach dem Wareneingang

- Spitzendurchmesser 03 an 3 Stellen messen, Nabenbohrung 03 und Zapfen 05 messen (Werte in die Klärungsliste)
- Bohrungen aufreiben (Welle 05 Ø4,05, Magnettaschen Ø2,05), Montageanleitung Abschnitt 4


## 21.12.2026: Rückfrage PCBWay (Auftrag C-5C2W1134123A, 05 Rotoradapter)

PCBWay meldete 0,25 mm Restwand hinter den 9 Kühlluft-Austrittskanälen (Kanal z 1,75 bis 6,75 in der 7-mm-Deckplatte). Rev. 13b: Kanäle 0,75 mm nach vorn verschoben (z 1,0 bis 6,0), Restwand vorn und hinten je 1,0 mm, Querschnitt unverändert. Sonst keine Änderung (Volumenvergleich: nur diese zwei Bänder). Neue Datei: `05_Rotoradapter_SLS_PA12_x1.step` (Option A).

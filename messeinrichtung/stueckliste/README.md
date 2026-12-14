<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Stückliste

Zwei Dateien, erzeugt von `scripts/stueckliste.py`, Trennzeichen
Semikolon, UTF-8 mit BOM (öffnet in Excel und LibreOffice ohne
Nachfrage):

| Datei | Inhalt |
|---|---|
| `stueckliste.csv` | alles, was **gekauft** wird: 32 Positionen in drei Stufen, mit Spezifikation, Menge, einer Beispiel-Bezugsquelle in Deutschland, geschätztem Preis und einer Alternative je Position |
| `fremdfertigung.csv` | alles, was man **fertigen lassen** kann: die 27 Druckteile einzeln, dazu PMMA-Zuschnitt, Gewebezuschnitt und das Reiben der Stiftbohrungen |

**Stufen in `stueckliste.csv`:** 1 = zwingend (522 Euro), 2 = spart Zeit
(21 Euro), 3 = nur schön (40 Euro, Kamera). Begründung jeder Stufe in
`docs/Konzept.md` 12.

**Zuerst bestellen**, weil die Lieferzeit lang sein kann: Pos. 4, 5, 6
(Drucksensoren), 11 (Winkelgeber), 19 (Siebgewebe), zusammen 131 Euro.

## Was diese Preise sind und was nicht

Schätzungen mit Stand Dezember 2026, Toleranz ±30 % (ANNAHME 23 des
Konzepts). **Keine Angebote.** Vor der Bestellung prüfen; bei Sensoren
und Gewebe lohnt der Vergleich am meisten.

Die Bezugsquellen sind **Beispiele**, damit man weiß, in welcher Art
Geschäft eine Position zu finden ist. Sie sind keine Empfehlung, keine
Werbung und keine Zusage über Verfügbarkeit. Jede Position gibt es auch
anderswo; die Spalte Alternative nennt entweder ein anderes Bauteil oder
den Weg ohne Zukauf.

## Selbst drucken oder drucken lassen

`fremdfertigung.csv` rechnet den Druckdienst mit **0,22 Euro je cm3**
für FDM in PETG (ANNAHME, Mittelwert deutscher Anbieter). Daraus werden
für 3992 cm3 etwa **880 Euro**, während dasselbe Material als Filament
etwa **70 Euro** kostet (Pos. 28).

Das ist die wichtigste Zahl dieser Datei: Der Aufbau lohnt sich mit
eigenem oder geliehenem Drucker. Wer keinen hat, druckt besser nur die
Teile, die Maß halten müssen (101, 102, 106, 107, 113, 114, 119, 123,
126) und ersetzt den Rest durch Holz, Aluprofil oder Zukauf. Kein Teil
braucht SLS oder einen anderen Fremdprozess
(`docs/Konzept.md` 12).

## Neu erzeugen

```bash
python scripts/stueckliste.py            # schreibt beide Dateien
python scripts/stueckliste.py /tmp/x     # anderer Zielordner
```

Die Druckteile kommen aus `out/teile.json`, also aus der Geometrie
selbst: Ändert sich ein Bauteil, ändert sich die Fremdfertigungsliste
mit. Die Kaufteile stehen als Tabelle im Skript (Quelle:
`docs/Konzept.md` 12, `docs/Elektroschema_Messknoten.md` 7,
`docs/Montage.md` 2).

# Handkonstruktion Windkanal

Dieser Ordner enthaelt die **von Hand gezeichneten** Bauteile des
Windkanals (Team, CAD manuell). Alles andere im Repo, also Ventilator,
Steuerung und Messeinrichtung, wird von KI-Sitzungen erzeugt. Der
Unterschied ist gewollt: Das Projekt zeigt den Zeitgewinn der
KI-Generierung, die Handkonstruktion den eigenen Anteil und die Kontrolle
ueber ausgewaehlte Teile.

## Regel fuer KI-Sitzungen

**Nur lesen.** KI-Sitzungen aendern, verschieben, loeschen oder
ueberschreiben hier nichts, auch nicht zur "Korrektur". Wer etwas
anders braucht (Masse, Bohrungen, Schnittstellen), schreibt es als
Aenderungswunsch in `AENDERUNGSWUENSCHE.md` in diesem Ordner. Das ist
die einzige Datei hier, in die KI-Sitzungen schreiben duerfen.
Pruefen und vermessen (zum Beispiel mit trimesh) ist ausdruecklich
erwuenscht, Ergebnisse gehoeren in den eigenen Bereich der Sitzung.

## Aufbau

| Ordner | Inhalt | Stand |
|---|---|---|
| `01_einlauf/` | Einlaufglocke | vorhanden |
| `02_beruhigungskammer/` | Beruhigungskammer, Wabengleichrichter, Siebhalter | vorhanden |
| `03_duese/` | Kontraktionsduese | vorhanden |
| `04_messstrecke/` | Messstrecke | folgt (Freitag) |
| `05_auslass/` | Auslass / Diffusor bis zum Ventilatorflansch | folgt (Freitag) |
| `_archiv/` | ersetzte Staende, nicht mehr gueltig | |

## Dateien

- **STL** fuer den Druck, **zusaetzlich STEP** wenn moeglich (gleicher
  Name). STL ist nur ein Netz; Masse, Bohrungen und Flaechen lassen sich
  aus STEP sauber pruefen.
- Name: `<Nr>_<Bauteil>_r<Revision>.stl`, zum Beispiel
  `03_duese_r1.stl`. Neue Revision = neue Datei, die alte wandert nach
  `_archiv/`.
- **Einheit mm.** Koordinaten moeglichst wie im Ventilatorprojekt:
  Kanalachse = z in Stroemungsrichtung, y nach oben, Kanalachse bei
  x = y = 0. Wenn ein Teil anders liegt, in der Teileliste vermerken.
- Teile, die laenger sind als der Bauraum des Druckers (P2S, 256 mm),
  als einzelne Druckteile ablegen und im Namen nummerieren
  (`03_duese_teil1_r1.stl`).

## Teileliste

Bei jedem neuen oder geaenderten Teil hier eine Zeile pflegen.

| Datei | Bauteil | Material, Verfahren | Revision, Datum | Schnittstellen, Bemerkung |
|---|---|---|---|---|
| | | | | |

## Schnittstellen, an die sich die Handteile halten sollten

Festgelegt von der Messeinrichtung, Stand Etappe M0
(`messeinrichtung/docs/Schnittstellen.md`, Abschnitt 2):

- Messstrecke innen 100 x 100 mm, Ecken 1 mm Fase
- Flansch 160 x 160 mm, 8 x M3, Rechteck 130 x 130 mm,
  Zentrierbund 100 x 100 mm 3,0 mm tief mit 0,15 mm Spiel,
  2 Zentrierstifte Ø3 diagonal
- Dichtnut 5,5 x 1,5 mm fuer Moosgummiband 5 x 3 mm (Unterdruck bis
  etwa 620 Pa, jede Fuge muss dicht sein)
- Kanalachse 169 mm ueber dem Tisch (Hoehe des Ventilators)
- Auslass zum Ventilator: Flansch nach `params.FLANGE_DIFFUSOR`
  (Innen Ø150, aussen Ø190, 8 x M3 auf Lochkreis 172, 6 mm dick)

Wo die Handkonstruktion bewusst davon abweicht, gilt die
Handkonstruktion; die Messeinrichtung passt sich dann an. Abweichungen
bitte in der Teileliste eintragen.

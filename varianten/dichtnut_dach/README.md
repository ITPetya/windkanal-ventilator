# Variante: Dichtnut mit 45-Grad-Dach (stuetzfrei druckbar)

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**. Lizenz CC BY-SA 4.0.

Erzeugt von `scripts/varianten_export.py` (Parameter `SEAL_DACH`). Die Teile in `druckfreigabe/` behalten die flache Nut; Einlaufmodul 01 ist freigegeben und wird nicht geändert. Diese Dateien sind eine Alternative für den Nachbau.

Liegt eine Dichtnut beim Drucken nach unten offen, ist ihre flache Decke eine Brücke über 5,5 mm. Die Variante hat eine senkrechte Wand und darüber ein 45-Grad-Dach. Reicht die Flanschdicke nicht, wird das Dach gestutzt (kurze Brücke).

| Teil | Flansch | Nut | Tiefe Spitze/Stumpf | Restwand | Brücke | Verpressung Rand (mittig / verrutscht) | Dichtring je Seite ≥ 20 % (verrutscht) | Datei |
|---|---|---|---|---|---|---|---|---|
| 01 | 6,0 mm | Spitzdach | 3,75 mm | 2,25 mm | 0,0 mm | 58 / 67 % | 0,91 mm | `stl/01_Einlaufmodul_FDM_PETG_x1_Dichtnut_Dach.stl`, `step/01_Einlaufmodul_FDM_PETG_x1_Dichtnut_Dach.step` |
| 16 | 3,0 mm | gestutztes Dach | 2,00 mm | 1,00 mm | 3,5 mm | 58 / 67 % | 2,50 mm | `stl/16_Aderkrone_Diffusor_FDM_TPU68D_x1_Dichtnut_Dach.stl`, `step/16_Aderkrone_Diffusor_FDM_TPU68D_x1_Dichtnut_Dach.step` |

Flache Nut zum Vergleich: 5,5 x 1,5 mm, Band 5 x 3 überall 50 % verpresst. Mit Dach wird das Band an den beiden Rändern verpresst und dichtet als zwei geschlossene Ringe; bei 300 Pa genügt einer. Annahmen: Dichten ab 20 % Verpressung, höchstens 70 % (geschlossenzelliges Moosgummi), Band bis 0,25 mm aus der Mitte. Rechnung: `scripts/_dichtnut.py`, Prüfskript Abschnitt 13d.

Druck: wie das Originalteil (Druckempfehlungen). Die Nut braucht keine Stützen.

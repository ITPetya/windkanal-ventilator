# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 126: Klemmplatte des Fanggitters.

Zweite Hälfte des Zwischenteils. Sie presst das Drahtgewebe gegen den
Rahmen (123) und trägt die stromabwärtige Flanschfläche, gegen die der
Auslass mit seiner eigenen Dichtnut dichtet.

Drei Maße, die begründet sind:

- **Tasche 112 x 112 x 3,4 mm** auf der stromaufwärtigen Fläche: Ein
  gewebtes Gitter ist an den Kreuzungen doppelt so dick wie der Draht,
  bei Ø1,6 mm also 3,2 mm. Ohne Tasche würde die Platte nur auf dem
  Gewebe aufliegen und die Flachdichtung nie erreichen.
- **Flachdichtung 1 mm** zwischen 123 und 126, außerhalb der Tasche:
  eine Schnurnut ist hier nicht möglich, weil der Lochkreis (120) und
  die Tasche (112) keinen Platz dafür lassen. Zuschnitt 132 x 132 mit
  Ausschnitt 112 und acht Löchern.
- **keine Dichtnut auf der Rückseite**: die trägt der Auslass (Regel B6
  in `docs/Anforderungen_Messstrecke.md`).

Die beiden Hälften brauchen keine eigenen Schrauben: sie sind immer
zwischen zwei Flanschen eingebaut und werden von denselben acht M3
geklemmt. Zwei Zentrierstifte halten sie beim Hantieren zusammen.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Fanggitter_Klemmplatte"
F = P.MS_FLANGE
FA = P.FANG


def build():
    x0 = P.MS["length"] + FA["rahmen_t"]        # 292
    t = FA["platte_t"]
    s = B.quader(x0, x0 + t, -F["outer"] / 2, F["outer"] / 2,
                 -F["outer"] / 2, F["outer"] / 2)
    s = s.cut(B.kanal_innen(x0 - 1.0, x0 + t + 1.0))
    for (a, b) in B.flanschlochkreis(F["bolt_rect"]):
        s = s.cut(B.zylinder_x(x0 - 1.0, t + 2.0, F["bolt_d"], a, b))
    # Tasche für die Gewebedicke, stromaufwärtige Fläche
    tr = FA["tasche_rect"]
    s = s.cut(B.quader(x0, x0 + FA["tasche_t"], -tr / 2, tr / 2, -tr / 2, tr / 2))
    # Zentrierstifte: stromauf zum Rahmen, stromab zum Auslass
    for (a, b) in F["dowel_at"]:
        s = s.cut(B.zylinder_x(x0, F["dowel_depth"], F["dowel_d"], a, b))
        s = s.cut(B.zylinder_x(x0 + t - F["dowel_depth"], F["dowel_depth"],
                               F["dowel_d"], a, b))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

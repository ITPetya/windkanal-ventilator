# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 124: Einlegeschale für den Wandversuch (4 Stück).

Zwei Schalen je Seitenwand verengen die Messstrecke von h = 100 auf
75 mm. Damit lässt sich c/h von 0,40 auf 0,53 ändern, **ohne** das
Modell zu wechseln: gleiches Profil, gleiche Re-Zahl, gleiche
Rauheit, gleiche Hinterkante. Nur die Wandkorrektur ändert sich
(4,9 Prozentpunkte in c_d gegen 1,0 % Wiederholbarkeit), also prüft
der Versuch genau die Allen/Vincenti-Korrektur und nichts sonst
(Konzept A4, Versuch 1).

Einbau nur bei getrennten Modulen: die Schale passt nicht durch das
Fenster. Während des Versuchs ist das Fenster verdeckt.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import cadquery as cq

from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Einlegeschale"
S = P.SCHALE


def build(idx=0, sy=-1.0):
    """idx 0 = stromaufwärtige Hälfte (mit Nase), idx 1 = zweite Hälfte."""
    t = S["thickness"]
    L = P.MS["module_length"]
    x_nase = 10.0
    x0 = idx * L + (x_nase if idx == 0 else 0.0)
    x1 = (idx + 1) * L
    h = P.MS["h"] - 1.0
    y_wand = sy * P.MS["w"] / 2.0
    y_innen = y_wand - sy * t
    s = B.quader(x0 + (20.0 if idx == 0 else 0.0), x1,
                 y_wand, y_innen, -h / 2, h / 2)
    if idx == 0:
        # Nase: von 1 mm auf 12,5 mm über 20 mm, also Anstieg 1:1,7
        nase = (cq.Workplane("YZ").workplane(offset=x0)
                .center((y_wand + (y_wand - sy * 1.0)) / 2.0, 0.0)
                .rect(1.0, h)
                .workplane(offset=20.0)
                .center((y_innen - y_wand) / 2.0 + sy * 0.5, 0.0)
                .rect(t, h).loft())
        s = s.union(nase)
    # Eckfasen wie im Kanal, damit die Schale nicht auf den Kanalfasen sitzt
    s = s.edges("|X").chamfer(P.MS["corner_chamfer"] + 0.2)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

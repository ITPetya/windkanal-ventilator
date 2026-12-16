# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 131: Gewichtsträger (4 Stück).

Schale Ø30 mit einem Stift Ø4,5 in der Mitte und einer Öse am oberen
Ende für die Kalibrierschnur. Auf den Stift kommen Unterlegscheiben
(M5, Innen-Ø 5,3), in die Schale Münzen oder Muttern. Die Masse des
Trägers selbst (etwa 6 g) wird auf der Feinwaage bestimmt, steht auf
dem Träger und gehört zu jeder Laststufe dazu.

Warum vier: zwei Schnüre je Last (Auftrieb und Widerstand durch die
Achse brauchen zwei gleiche Gewichte), dazu zwei für das reine Moment
(eine Schnur je Seite).

Drucklage: Schalenboden auf dem Bett, Stift senkrecht. Die Öse ist eine
waagerechte Bohrung Ø1,8 und wird als kurze Brücke gedruckt.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Gewichtstraeger"
G = P.GEWICHTSTRAEGER


def build(nr=0):
    d, h, w, bo = G["schale_d"], G["schale_h"], G["wand"], G["boden"]
    s = B.zylinder_z(0.0, h, d)
    s = s.cut(B.zylinder_z(bo, h, d - 2.0 * w))
    s = s.union(B.zylinder_z(0.0, G["stift_h"], G["stift_d"]))
    s = s.cut(B.zylinder_y(-5.0, 10.0, G["oese_d"], 0.0, G["stift_h"] - 3.0))
    s = s.faces("<Z").chamfer(0.4)
    # in der Baugruppe: unter den Rollen der +Y-Leiste und der Hänger
    if nr < 2:
        x = P.ROLLENLEISTE["rollen_x"][0 if nr == 0 else 3]
        y = P.ROLLENLEISTE["achse_y"] + P.ROLLE["rille_d"] / 2.0
        return s.translate((x, y, -120.0))
    xa = P.PORTAL["x_legs"][1] - P.ROLLENHAENGER["achse_x_abstand"]
    y = (-20.0, 20.0)[nr - 2]
    return s.translate((xa + P.ROLLE["rille_d"] / 2.0, y, -120.0))


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

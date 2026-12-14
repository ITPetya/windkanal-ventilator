# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 109: Labyrinthbuchse der Wellendurchführung.

Sitzt in der Bohrung Ø24,2 der Decke und ist die einzige Drosselstelle
zwischen Kanal (-590 Pa) und Waagengehäuse. Bohrung Ø9 um die Welle Ø8,
also 0,5 mm radial: so viel ist nötig, weil die Welle mit der Waage um
bis zu 0,42 mm auswandert (Konzept 3.8).

Vier Kammern Ø13 x 5 erhöhen den Verlustbeiwert von 1,5 auf 5,5 und
drücken den Reststrom auf etwa ein Drittel. Die Kammern sind in der
Drucklage (Buchse stehend) waagerechte Rillen, also stützfrei.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Labyrinthbuchse"
LB = P.LABYRINTH
G = P.GEHAEUSE


def build():
    z0 = P.Z_POCKET
    z1 = z0 + LB["length"]
    boss_d, boss_h = G["bush_boss"]
    z_fl = P.Z_BOSS_TOP + boss_h
    s = B.zylinder_z(z0, z1 - z0, LB["outer_d"], P.X_MODEL, 0.0)
    s = s.union(B.zylinder_z(z_fl, 3.0, boss_d - 8.0, P.X_MODEL, 0.0))
    s = s.cut(B.zylinder_z(z0 - 1.0, LB["length"] + 6.0, LB["bore_d"], P.X_MODEL, 0.0))
    # Kammern gleichmäßig über die Länge
    nutz = z1 - z0 - 2 * LB["chamber_w"]
    for i in range(LB["n_chambers"]):
        z = z0 + LB["chamber_w"] + i * nutz / (LB["n_chambers"] - 1)
        s = s.cut(B.zylinder_z(z - LB["chamber_w"] / 2, LB["chamber_w"],
                               LB["bore_d"] + 2 * LB["chamber_d"], P.X_MODEL, 0.0))
    for k in range(3):
        import math
        a = math.radians(90 + k * 120)
        s = s.cut(B.zylinder_z(z_fl - 1.0, 5.0, P.FASTENER_M3["clearance_hole_d"],
                               P.X_MODEL + G["bush_bolt_r"] * math.cos(a),
                               G["bush_bolt_r"] * math.sin(a)))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 112: Waagengehäuse, Deckel (Z = 275 bis 283).

Trägt die vier Durchführungen der Pendeldrähte und die zwei des
Zugstabs, jeweils als Loch mit Silikonmembran: so hängt der Festrahmen
am Portal, ohne dass eine steife Verbindung zwischen Gehäuse und Waage
entsteht. Die Membranen sind der einzige Nebenpfad (etwa 0,8 N/mm
zwischen zwei Festpunkten); er verschiebt nur den Nullpunkt, und zwar
reproduzierbar mit der Geschwindigkeit, also erfasst von der
Geschwindigkeitstara (ANNAHME 36).

Dazu ein Sichtfenster 70 x 70, damit man die Waage im Betrieb sieht.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402
from scripts import _gehaeuse as GH     # noqa: E402

NAME = "Gehaeuse_Deckel"
G = P.GEHAEUSE
W = P.WAAGE


def build():
    ox, oy = G["outer"]
    jf = G["joint_flange"]
    t = G["lid_t"]
    x, z0 = P.X_MODEL, P.Z_LID
    s = B.quader(x - ox / 2 - jf, x + ox / 2 + jf, -oy / 2 - jf, oy / 2 + jf,
                 z0, z0 + t)
    s = GH.stossschrauben(s, z0 - 1.0, False)
    # Sichtfenster mit Tasche für die PMMA-Scheibe von oben
    wx, wy, wt = G["window"]
    s = s.cut(B.quader(x - wx / 2 + 8.0, x + wx / 2 - 8.0, -wy / 2 + 8.0,
                       wy / 2 - 8.0, z0 - 1.0, z0 + t + 1.0))
    s = s.cut(B.quader(x - wx / 2, x + wx / 2, -wy / 2, wy / 2,
                       z0 + t - wt - 0.1, z0 + t + 1.0))
    # Pendeldrähte
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            s = s.cut(B.zylinder_z(z0 - 1.0, t + 2.0, G["sleeve_wire_d"],
                                   x + sx * W["pendel_x"], sy * W["pendel_y"]))
    # Zugstäbe des Festrahmens
    for sx in (-1.0, 1.0):
        s = s.cut(B.zylinder_z(z0 - 1.0, t + 2.0, G["sleeve_rod_d"],
                               x + sx * W["zugstab_x"], W["zugstab_y"]))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

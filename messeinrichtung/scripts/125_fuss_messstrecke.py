# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 125: Fuß der Messstrecke (2 Stück).

Trägt je ein Modul und stellt die Kanalachse auf 169 mm über der
Tischplatte, also auf die Höhe der Ventilatorachse (Schnittstellen.md).
Hohlkasten 70 x 90 mit 4 mm Wand, oben vier M3 in die Bodenverdickung,
unten eine Platte mit vier Holzschrauben in den Tisch.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Fuss_Messstrecke"


def build(x=None):
    x = P.X_MODEL if x is None else x
    z_top = -P.Z_BOSS_TOP
    z_bot = -P.AXIS_HEIGHT
    s = B.quader(x - 35.0, x + 35.0, -45.0, 45.0, z_bot + 8.0, z_top)
    s = s.cut(B.quader(x - 31.0, x + 31.0, -41.0, 41.0, z_bot + 8.0, z_top - 6.0))
    s = s.union(B.quader(x - 55.0, x + 55.0, -55.0, 55.0, z_bot, z_bot + 8.0))
    for ax in (-25.0, 25.0):
        for ay in (-35.0, 35.0):
            s = s.cut(B.zylinder_z(z_top - 7.0, 8.0,
                                   P.FASTENER_M3["clearance_hole_d"], x + ax, ay))
    for ax in (-1.0, 1.0):
        for ay in (-1.0, 1.0):
            s = s.cut(B.zylinder_z(z_bot - 1.0, 10.0, 4.5,
                                   x + ax * 45.0, ay * 45.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

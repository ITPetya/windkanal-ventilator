# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 107: untere Endscheibe Ø80 x 6.

Hängt am Profil (keine Welle, keine Lagerung im Boden: jede Berührung
unten würde Auftrieb in den Kanalboden ableiten statt in die Waage).
Oben die Tasche für die untere Profilzunge, dazu eine M3-Rändelschraube
vom Rand, die die Zunge gegen eine Taschenwand drückt und die Scheibe
sichert.

Die Bodentasche darunter ist ein Sackloch (Konzept A1).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Endscheibe_unten"
E = P.ENDSCHEIBE


def build(x=None):
    x = P.X_MODEL if x is None else x
    z1 = -P.Z_CEIL
    z0 = z1 - E["t"]
    s = B.zylinder_z(z0, E["t"], E["d"], x, 0.0)
    s = s.cut(B.zungentasche(x, z1, False))
    # Rändelschraube vom Rand auf die Zunge
    xs = x + P.PROFIL["zunge_x"]
    zm = z1 - P.PROFIL["zunge"][2] / 2.0
    s = s.cut(B.zylinder_y(2.2, 38.0, P.FASTENER_M3["clearance_hole_d"], xs, zm))
    s = s.cut(B.zylinder_y(28.0, 13.0, 2.6, xs, zm))
    s = s.edges("<Z").chamfer(0.5)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

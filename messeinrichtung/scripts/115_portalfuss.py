# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 115: Portalfuß (2 Stück).

Nimmt das untere Ende eines Aluminiumprofils 30 x 60 auf und wird mit
vier Holzschrauben auf die Tischplatte geschraubt. Die Einspannung am
Fuß ist die Voraussetzung für die gerechnete Steifigkeit des Portals
(k = 462 N/mm in Auftriebsrichtung, params.portal_steifigkeit).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Portalfuss"
PO = P.PORTAL


def build(sy=1.0):
    px, py = PO["profil"]
    fx, fy, ft = PO["fuss"]
    x, y = PO["x_leg"], sy * PO["y_leg"]
    z0 = -P.AXIS_HEIGHT
    hoehe = 30.0
    s = B.quader(x - fx / 2, x + fx / 2, y - fy / 2, y + fy / 2, z0, z0 + ft)
    s = s.union(B.quader(x - px / 2 - 5.0, x + px / 2 + 5.0,
                         y - py / 2 - 5.0, y + py / 2 + 5.0,
                         z0 + ft, z0 + ft + hoehe))
    s = s.cut(B.quader(x - px / 2 - 0.2, x + px / 2 + 0.2,
                       y - py / 2 - 0.2, y + py / 2 + 0.2,
                       z0 + ft, z0 + ft + hoehe + 1.0))
    # Holzschrauben in den Tisch
    for ax in (-1.0, 1.0):
        for ay in (-1.0, 1.0):
            s = s.cut(B.zylinder_z(z0 - 1.0, ft + 2.0, 4.5,
                                   x + ax * (fx / 2 - 10.0), y + ay * (fy / 2 - 10.0)))
    # vier Klemmschrauben M5 in die Profilnuten
    for ax in (-1.0, 1.0):
        s = s.cut(B.zylinder_y(y - py / 2 - 6.0, 8.0, 5.3,
                               x + ax * 10.0, z0 + ft + 15.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

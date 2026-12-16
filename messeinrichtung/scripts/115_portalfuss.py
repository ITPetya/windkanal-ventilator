# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 115: Portalfuß (4 Stück, Rev. 3).

Nimmt das untere Ende eines Aluminiumprofils 30 x 60 auf und wird mit
vier Holzschrauben auf die Tischplatte geschraubt. Die Einspannung am
Fuß ist die Voraussetzung für die gerechnete Steifigkeit des Portals
(params.portal_steifigkeit).

Rev. 3: vier Füße bei X = -10 und X = 150 (vorher zwei bei X = 80, das
linke Profil stand vor dem Fenster 104). Die Fußplatte ist 70 x 80 und
reicht in Y von 60 bis 140, also 5 mm neben der Fußplatte von Teil 125
(|Y| <= 55). Geklemmt wird mit zwei M5 in die beiden Nuten der 60 mm
breiten Profilseite (Nutsteine); vorher lagen beide Klemmschrauben neben
der einzigen Nut der 30 mm breiten Seite.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Portalfuss"
PO = P.PORTAL


def build(ix=0, sy=1.0):
    px, py = PO["profil"]
    fx, fy, ft = PO["fuss"]
    ya, yb = PO["fuss_y"]
    x, y = PO["x_legs"][ix], sy * PO["y_leg"]
    z0 = -P.AXIS_HEIGHT
    hoehe = PO["fuss_hoehe"]
    s = B.quader(x - fx / 2, x + fx / 2, sy * ya, sy * yb, z0, z0 + ft)
    s = s.union(B.quader(x - px / 2 - 5.0, x + px / 2 + 5.0,
                         y - py / 2 - 5.0, y + py / 2 + 5.0,
                         z0 + ft, z0 + ft + hoehe))
    s = s.cut(B.quader(x - px / 2 - 0.2, x + px / 2 + 0.2,
                       y - py / 2 - 0.2, y + py / 2 + 0.2,
                       z0 + ft, z0 + ft + hoehe + 1.0))
    # Holzschrauben 4 x 30 in den Tisch, neben dem Köcher
    for ax in (-1.0, 1.0):
        for yy in (ya + 10.0, yb - 10.0):
            s = s.cut(B.zylinder_z(z0 - 1.0, ft + 2.0, 4.5,
                                   x + ax * (fx / 2 - 7.5), sy * yy))
    # zwei Klemmschrauben M5 in die Nuten der breiten Profilseite (+X)
    for ay in (-PO["kern_y"], PO["kern_y"]):
        s = s.cut(B.zylinder_x(x + px / 2 - 1.0, 8.0, 5.3, y + ay,
                               z0 + ft + hoehe / 2.0))
    s = s.faces("<Z").chamfer(0.4)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

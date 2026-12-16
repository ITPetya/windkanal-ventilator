# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 116: Portalstrebe (2 Stück).

Verbindet je zwei gegenüberliegende Portalprofile (bei X = -10 und
X = 150) vor und hinter dem Waagengehäuse zu einem Rahmen. Bis Rev. 2
standen die Profile bei X = 80 und die Streben berührten sie nicht. Sie berührt die Messstrecke nicht: der Kraftpfad der
Waage bleibt Tisch - Portal - Festrahmen - Zelle - Messrahmen, ohne
Umweg über den Kanal (Konzept 3.8, A1).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Portalstrebe"
PO = P.PORTAL
X_STREBE = PO["x_legs"]            # an den Beinpaaren vor und hinter dem Gehäuse


def build(x=None):
    x = X_STREBE[1] if x is None else x
    py = PO["profil"][1]
    yi = PO["y_leg"] - py / 2.0          # Innenfläche der Profile
    z0 = 95.0
    s = B.quader(x - 15.0, x + 15.0, -yi, yi, z0, z0 + 15.0)
    # Endplatten gegen die Profile, je zwei M5 in die Innennut
    for sy in (-1.0, 1.0):
        s = s.union(B.quader(x - 15.0, x + 15.0, sy * yi, sy * (yi - 8.0),
                             z0 - 8.0, z0 + 23.0))
        for az in (-4.0, 19.0):
            s = s.cut(B.zylinder_y(sy * yi - (9.0 if sy > 0 else 0.0), 9.0, 5.3,
                                   x, z0 + az))
    # Rev. 3: keine Materialtasche mehr. Bis Rev. 2 lag hier ein
    # geschlossener Hohlraum im Balken (z0 + 4 bis z0 + 11), den nur eine
    # Hohlraumprüfung findet; offen wäre er in Drucklage eine Brücke von
    # 11 mm. 20 g mehr Material, dafür steifer.
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

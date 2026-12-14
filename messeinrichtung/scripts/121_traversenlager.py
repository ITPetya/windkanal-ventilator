# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 121: Traversenlager mit Motorträger.

Sitzt auf der Decke von Modul B über der Traversenachse. Enthält das
obere Lager 686, die Dichtung der Drehdurchführung (O-Ring Ø10 x 2)
und den Träger für den NEMA17 der Traverse.

Eine Drehdichtung ist hier erlaubt: die Traverse hängt nicht an der
Waage, ihre Reibung verfälscht keine Kraftmessung (anders als bei der
Modellwelle, Konzept 3.8).

Auflösung: 1,8 Grad Vollschritt bei 1/16 Mikroschritt sind 0,1125 Grad,
auf r = 100 mm also 0,20 mm Schritt in Y. Die Traverse braucht 0,5 mm,
also drei Mikroschritte je Messpunkt.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Traversenlager"
TR = P.TRAVERSE
MT = P.MOTOR_TRAVERSE


def build():
    x = P.X_TRAVERSE_PIVOT
    z0 = P.Z_BOSS_TOP
    z1 = z0 + 25.0
    s = B.quader(x - 17.0, x + 17.0, -24.0, 24.0, z0, z1)
    # Lagersitz 686 oben, O-Ring unten
    s = s.cut(B.zylinder_z(z1 - TR["bearing_h"], TR["bearing_h"] + 1.0,
                           TR["bearing_d"] + 0.2, x, 0.0))
    s = s.cut(B.zylinder_z(z0 - 1.0, 4.0, TR["bore_d"], x, 0.0))
    s = s.cut(B.zylinder_z(z0 - 1.0, z1 - z0 + 2.0, TR["shaft_d"] + 1.0, x, 0.0))
    # Schrauben in die Decke
    for a, b in ((14.0, 0.0), (-14.0, 0.0), (0.0, 18.0), (0.0, -18.0)):
        s = s.cut(B.zylinder_z(z0 - 1.0, 8.0, P.FASTENER_M3["clearance_hole_d"],
                               x + a, b))
    s = s.edges("|Z").fillet(3.0)
    # Motorträger: Platte auf Stützen, damit die Kupplung zugänglich bleibt
    zm = z1 + 30.0
    s = s.union(B.quader(x - 17.0, x + 17.0, -24.0, 24.0, zm, zm + 6.0))
    for sx in (-1.0, 1.0):
        s = s.union(B.quader(x + sx * 14.0 - 6.0, x + sx * 14.0 + 6.0,
                             -24.0, 24.0, z1, zm))
    s = s.cut(B.zylinder_z(zm - 1.0, 8.0, MT["bolt_d"] + 20.0, x, 0.0))
    for a in (-1.0, 1.0):
        for b in (-1.0, 1.0):
            s = s.cut(B.zylinder_z(zm - 1.0, 8.0, MT["bolt_d"],
                                   x + a * MT["bolt_pcd"] / 2,
                                   b * MT["bolt_pcd"] / 2))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

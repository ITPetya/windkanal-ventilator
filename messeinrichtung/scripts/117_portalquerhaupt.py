# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 117: Portalquerhaupt (Rev. 3).

Liegt auf den vier Aluminiumprofilen und trägt die vier Pendeldrähte
(Messrahmen) und die zwei Zugstäbe Ø6 (Festrahmen). Der vordere
Zugstab ist zugleich der Anschlag der Waage: er läuft mit 0,20 mm
Spiel in der Kopfplatte des Messrahmens.

Rev. 3: 190 x 244 mm statt 110 x 244, weil die Beine jetzt bei
X = -10 und X = 150 stehen (vor und hinter dem Fenster 104). Je Bein
zwei Schrauben M8 in die beiden Kernbohrungen des Profils (Y = +-15 um
die Profilmitte); bis Rev. 2 lagen die Bohrungen 10 mm neben den
Kernbohrungen. Das Querhaupt legt damit die Lage der vier Beine
zueinander fest, und an den Beinen hängen die Rollenleisten (Teil 128):
die Kalibrierschnüre sind ohne Anreißen ausgerichtet.

Platte 8 mm mit Rippen: zwei in Y bei X = 70 +- 35 (wie bisher) und
zwei in X über den Beinpaaren.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Portalquerhaupt"
PO = P.PORTAL
W = P.WAAGE


def build():
    qx, qy, qt = PO["querhaupt"]
    rb, rh = PO["querhaupt_rippe"]
    x, z0 = P.X_MODEL, P.Z_CROSSHEAD
    s = B.quader(x - qx / 2, x + qx / 2, -qy / 2, qy / 2, z0, z0 + qt)
    # Rippen: zwei in Y, zwei in X über den Beinen
    for sx in (-1.0, 1.0):
        s = s.union(B.quader(x + sx * 35.0 - rb / 2, x + sx * 35.0 + rb / 2,
                             -qy / 2, qy / 2, z0 + qt, z0 + qt + rh))
    for sy in (-1.0, 1.0):
        s = s.union(B.quader(x - qx / 2, x + qx / 2, sy * PO["y_leg"] - rb / 2,
                             sy * PO["y_leg"] + rb / 2, z0 + qt, z0 + qt + rh))
    # Materialtaschen, durchgehend, wo keine Bohrung und kein Steg liegt
    for a, b in ((45.0, qy / 2 - 25.0), (-(qy / 2 - 25.0), -45.0)):
        s = s.cut(B.quader(x - 20.0, x + 20.0, a, b, z0 - 1.0, z0 + qt + 1.0))
    for xa, xb in ((x - qx / 2 + 8.0, x - 55.0), (x + 55.0, x + qx / 2 - 8.0)):
        s = s.cut(B.quader(xa, xb, -80.0, 80.0, z0 - 1.0, z0 + qt + 1.0))
    # Auflage auf den Profilen: je Bein zwei Schrauben M8 in die Kernbohrungen
    for xl in PO["x_legs"]:
        for sy in (-1.0, 1.0):
            for ay in (-PO["kern_y"], PO["kern_y"]):
                s = s.cut(B.zylinder_z(z0 - 1.0, qt + rh + 2.0, 8.5,
                                       xl, sy * PO["y_leg"] + ay))
    # vier Pendeldrähte: Bohrung Ø1,4 mit Senkung für die Klemmhülse
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = x + sx * W["pendel_x"], sy * W["pendel_y"]
            s = s.union(B.quader(px - 7.0, px + 7.0, py - 7.0, py + 7.0,
                                 z0, z0 + qt + 6.0))
            s = s.cut(B.zylinder_z(z0 - 1.0, qt + 8.0, 1.4, px, py))
            s = s.cut(B.zylinder_z(z0 + qt + 1.0, 6.0, 6.0, px, py))
    # zwei Zugstäbe mit Klemmschraube
    for sx in (-1.0, 1.0):
        xs = x + sx * W["zugstab_x"]
        ys = W["zugstab_y"]
        s = s.union(B.quader(xs - 9.0, xs + 9.0, ys - 9.0, ys + 9.0,
                             z0, z0 + qt + rh))
        s = s.cut(B.zylinder_z(z0 - 1.0, qt + rh + 2.0, W["zugstab_d"] + 0.1,
                               xs, ys))
        s = s.cut(B.zylinder_y(ys - 14.0, 14.0, P.FASTENER_M3["clearance_hole_d"],
                               xs, z0 + qt + rh - 4.0))
        s = s.cut(B.quader(xs - 0.6, xs + 0.6, ys - 14.0, ys, z0, z0 + qt + rh))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

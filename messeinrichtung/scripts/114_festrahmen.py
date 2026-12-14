# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 114: Festrahmen (ruhender Teil der Waage).

Eine Ringplatte, die an zwei Stahlstäben Ø6 am Portalquerhaupt hängt
und die festen Enden der drei Wägezellen trägt. Der vordere Stab ist
zugleich der Anschlag: die Kopfplatte des Messrahmens läuft mit
0,20 mm Spiel auf ihm.

Der Ring hat zwei Durchlässe: einen für die Rückplatte des
Messrahmens (Y = -32 bis -20) und einen für die Lagerböcke. Dadurch
kommt die Platte an die Außenseite der Rückplatte, wo die
Widerstandszelle senkrecht steht.

Wichtig für A1: der Festrahmen berührt das Gehäuse nicht. Die
einzigen Verbindungen zwischen Gehäuse und Waage sind die
Silikonmembranen der vier Draht- und zwei Stabdurchführungen im
Deckel.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Festrahmen"
W = P.WAAGE
X = P.X_MODEL


def build():
    z0, z1 = W["fest_z"]
    ox, oy = W["fest_outer"]
    sx_, sy_ = W["fest_slot"]
    ex, ey = W["fest_oeffnung"]
    s = B.quader(X - ox / 2, X + ox / 2, -oy / 2, oy / 2, z0, z1)
    # Durchlass für die Rückplatte des Messrahmens
    s = s.cut(B.quader(X - sx_ / 2, X + sx_ / 2,
                       W["rueckplatte_y"][0] - 2.0, W["rueckplatte_y"][1] + 2.0,
                       z0 - 1.0, z1 + 1.0))
    # Öffnung für die Lagerböcke
    s = s.cut(B.quader(X - ex / 2, X + ex / 2,
                       W["rueckplatte_y"][1] + 2.0, ey / 2 + 1.0,
                       z0 - 1.0, z1 + 1.0))
    # Durchführung und Klemmung der zwei Zugstäbe
    for sx in (-1.0, 1.0):
        xs, ys = X + sx * W["zugstab_x"], W["zugstab_y"]
        s = s.union(B.zylinder_z(z1, 14.0, 14.0, xs, ys))
        s = s.cut(B.zylinder_z(z0 - 1.0, 30.0, W["zugstab_d"] + 0.1, xs, ys))
        s = s.cut(B.zylinder_y(ys - 10.0, 10.0, P.FASTENER_M3["clearance_hole_d"],
                               xs, z1 + 8.0))
        s = s.cut(B.quader(xs - 0.6, xs + 0.6, ys - 10.0, ys, z1, z1 + 14.0))
    # feste Enden der beiden Auftriebszellen; die zweite auf einem Sockel
    z5 = P.ZELLE_500
    for zz, x_lug, zy in zip(W["zelle_lift_z"], W["lug_x"], W["zelle_y"]):
        sg = 1.0 if x_lug < X else -1.0
        x_fest = x_lug - sg * 7.0 + sg * (z5["l"] - 7.0)
        if zz > z1:
            s = s.union(B.quader(x_fest - 9.0, x_fest + 9.0,
                                 zy - 2.0, zy + 15.0, z1, zz))
        for d in (0.0, z5["hole_a"]):
            s = s.cut(B.einsatzloch_z(zz, True, x_fest - sg * d / 2,
                                      zy + z5["w"] / 2))
    # Einspannung der Widerstandszelle: steht senkrecht auf der Platte
    zx, zy, zz0 = W["zelle_drag"]
    z1_ = P.ZELLE_100
    for d in (-z1_["hole_a"] / 2, z1_["hole_a"] / 2):
        s = s.cut(B.einsatzloch_z(z1, True, zx + d, zy + z1_["h"] / 2))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

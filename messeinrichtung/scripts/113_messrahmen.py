# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 113: Messrahmen (bewegter Teil der Waage).

Trägt die Modellwelle in zwei Kugellagern 608 (Abstand 60 mm), das
Schneckenrad, den NEMA14 des Winkelantriebs, den Winkelgeber und die
vier Pendeldrähte. Verbunden mit dem Festrahmen ist er nur über die
drei Wägezellen; alles andere ist Luft.

Senkrechte Ordnung (alles global, Z = 0 ist die Kanalachse):
  100 bis 112   unterer Lagerbock, Lager 608 bei 105 bis 112
  112 bis 125   Auftriebszelle 1 (am Rahmen bei X = 35)
  130 bis 143   Auftriebszelle 2 (am Rahmen bei X = 105)
  160 bis 172   oberer Lagerbock
  165           Anlenkung der Widerstandszelle bei X = 90, Y = -38
  164 bis 200   NEMA14, Achse in X bei Y = +17, Z = 182
  177 bis 187   Schneckenrad
  194 bis 198   Geberplatine über dem Wellenende
  207 bis 217   Kopfplatte mit vier Drahtaugen und dem Anschlag

Drucklage: auf der Rückplatte liegend (Druckrichtung Y). Dann sind
alle Wände senkrecht und die einzigen Überhänge sind die runden
Lagersitze, die als Kreise stützfrei drucken.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Messrahmen"
W = P.WAAGE
X = P.X_MODEL
Y0, Y1 = W["rueckplatte_y"]              # -30, -22


def _lagerbock(z0):
    """Block mit Sitz für ein Lager 608 (8 x 22 x 7)."""
    bx, h = W["bock"]
    s = B.quader(X - bx / 2, X + bx / 2, Y0, 17.0, z0, z0 + h)
    s = s.cut(B.zylinder_z(z0 + h - W["bearing_w"], W["bearing_w"] + 1.0,
                           W["bearing_od"], X, 0.0))
    s = s.cut(B.zylinder_z(z0 - 1.0, h + 2.0, 17.0, X, 0.0))
    return s


def build():
    x0, x1 = W["frame_x"]
    ft = W["frame"][2]
    s = B.quader(x0, x1, Y0, Y1, P.Z_FRAME_BOT, P.Z_FRAME_TOP)
    s = s.union(_lagerbock(P.Z_BEARING_1))
    s = s.union(_lagerbock(P.Z_BEARING_2))

    # Kopfplatte mit vier Drahtaugen, Anschlag und Wellendurchgang
    s = s.union(B.quader(x0, x1, Y0, 30.0, P.Z_FRAME_TOP - ft, P.Z_FRAME_TOP))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            s = s.cut(B.zylinder_z(P.Z_FRAME_TOP - ft - 1.0, ft + 2.0, 1.4,
                                   X + sx * W["pendel_x"], sy * W["pendel_y"]))
    # Anschlag und Verdrehsicherung auf den beiden Zugstäben
    for sx, d in ((-1.0, W["stop_bohrung"]), (1.0, W["stop_lose"])):
        xs = X + sx * W["zugstab_x"]
        s = s.union(B.quader(xs - 8.0, xs + 8.0, W["zugstab_y"] - 6.0, Y0,
                             P.Z_FRAME_TOP - ft, P.Z_FRAME_TOP))
        s = s.cut(B.zylinder_z(P.Z_FRAME_TOP - ft - 1.0, ft + 2.0, d,
                               xs, W["zugstab_y"]))
    s = s.cut(B.zylinder_z(P.Z_FRAME_TOP - ft - 1.0, ft + 2.0, 10.0, X, 0.0))

    # Motorflansch bei X = 88 bis 93 und Außenlager der Schnecke
    sc = P.SCHNECKE
    ym = sc["achsabstand"]
    s = s.union(B.quader(X + 18.0, X + 23.0, ym - 20.0, ym + 20.0,
                         P.Z_WHEEL - 20.0, P.Z_WHEEL + 20.0))
    s = s.cut(B.zylinder_x(X + 17.0, 7.0, P.MOTOR["flange_boss_d"] + 0.4, ym, P.Z_WHEEL))
    r = P.MOTOR["bolt_pcd"] / 2.0
    for a in (-r, r):
        for b in (-r, r):
            s = s.cut(B.zylinder_x(X + 17.0, 7.0, P.MOTOR["bolt_d"],
                                   ym + a, P.Z_WHEEL + b))
    s = s.union(B.quader(X - 26.0, X - 19.0, ym - 12.0, ym + 12.0,
                         P.Z_WHEEL - 12.0, P.Z_WHEEL + 12.0))
    s = s.cut(B.zylinder_x(X - 27.0, 9.0, P.TRAVERSE["bearing_d"], ym, P.Z_WHEEL))
    # zwei Rippen, in X unterbrochen, damit sie Lager und Zellen freilassen
    for zz in (P.Z_WHEEL - 27.0, P.Z_WHEEL + 12.0):
        for xa, xb in ((X - 26.0, X - 12.0), (X + 8.0, X + 23.0)):
            s = s.union(B.quader(xa, xb, Y1 - 4.0, ym + 20.0, zz, zz + 5.0))

    # Anlenkaugen der zwei Auftriebszellen (Stabgelenk in Y, je 30 mm)
    for xl, zl, yl in zip(W["lug_x"], W["zelle_lift_z"], W["lug_y"]):
        s = s.union(B.quader(xl - 7.0, xl + 7.0, Y1 - 6.0, yl + 2.0,
                             zl + 4.0, zl + 14.0))
        s = s.cut(B.zylinder_y(Y1 - 7.0, yl - Y1 + 8.0, W["stab_d"] + 0.3,
                               xl, zl + 9.0))
    # Anlenkauge der Widerstandszelle (Stab in X, außen neben der Rückplatte)
    xd, yd, zd = W["lug_drag"]
    s = s.union(B.quader(xd - 6.0, xd + 6.0, yd - 2.0, Y0, zd - 5.0, zd + 5.0))
    s = s.cut(B.zylinder_x(xd - 7.0, 14.0, W["stab_d"] + 0.3, yd, zd))

    # Geberhalter über dem Wellenende
    s = s.union(B.quader(X - 15.0, X + 15.0, Y0, 2.0,
                         P.Z_ENCODER, P.Z_ENCODER + 4.0))
    s = s.cut(B.zylinder_z(P.Z_ENCODER - 1.0, 6.0, 10.0, X, 0.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

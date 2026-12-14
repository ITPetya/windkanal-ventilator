# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 104: Fensterrahmen (2 Stück, Modul A und Modul B).

Drückt die PMMA-Scheibe 102 x 102 x 3 in die Tasche der Seitenwand.
Tragen muss er wenig: bei laufendem Ventilator zieht der Unterdruck die
Scheibe mit 3,8 N selbst gegen die O-Ring-Dichtung (590 Pa auf Ø90).
Der Rahmen hält sie bei stehendem Ventilator und beim Wechsel.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Fensterrahmen"
W = P.FENSTER


def build(xm=None):
    xm = P.X_MODEL if xm is None else xm
    px, pz = W["pad"]
    y0 = -(P.MS["w"] / 2.0 + W["wall"]) - W["frame_t"]
    y1 = y0 + W["frame_t"]
    s = B.quader(xm - px / 2, xm + px / 2, y0, y1, -pz / 2, pz / 2)
    s = s.cut(B.zylinder_y(y0 - 1.0, W["frame_t"] + 2.0, W["frame_hole_d"], xm, 0.0))
    for zz in W["screw_z"]:
        for sx in (-1.0, 1.0):
            s = s.cut(B.zylinder_y(y0 - 1.0, W["frame_t"] + 2.0,
                                   P.FASTENER_M3["clearance_hole_d"],
                                   xm + sx * W["screw_x"], zz))
    s = s.edges("|Y").fillet(4.0)
    s = s.faces("<Y").chamfer(1.0)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

"""Netzteilhalter (PETG, 2 Stueck): Buegel ueber dem Netzteil Mean Well
GST360A24-C6P, je auf einem Daempfer-Querprofil mit 2x M5 x 10 in
Nutensteine. Das Netzteil liegt flach auf den beiden Querprofilen; die
Buegel decken nur 20 mm breite Streifen ab, Ober- und Unterseite bleiben
fuer die Konvektion frei. Die Kaltgeraetebuchse (Stirnseite hinten) ist
frei zugaenglich.

Koordinaten: Buegelmitte x = 0, Unterkante y = 0 (Profiloberkante),
Breite in z um 0. Gedruckt stehend (Buegelflaeche auf dem Bett).
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

F = P.FRAME
WALL, WIDTH, FOOT_L, CLEAR = 3.0, 20.0, 13.0, 0.5


def build():
    _, w, h = F["psu"]
    wi, hi = w + 2 * CLEAR, h + CLEAR
    outer = cq.Workplane("XY").box(wi + 2 * WALL + 2 * FOOT_L, hi + WALL, WIDTH, centered=(True, False, True))
    model = outer.cut(cq.Workplane("XY").box(wi, hi, WIDTH + 2, centered=(True, False, True)))
    for sx in (-1, 1):       # Fuesse: nur unten 4 mm dick
        x0 = sx * (wi / 2.0 + WALL + FOOT_L / 2.0)
        model = model.cut(cq.Workplane("XY").box(FOOT_L + 0.01, hi + WALL, WIDTH + 2,
                                                 centered=(True, False, True))
                          .translate((x0, 4.0, 0)))
        model = model.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
            2.75, 10, cq.Vector(x0, -1, 0), cq.Vector(0, 1, 0))))
    return model.edges("|Z").fillet(0.8)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Netzteilhalter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Netzteilhalter")))

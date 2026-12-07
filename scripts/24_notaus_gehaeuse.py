"""Not-Aus-Gehaeuse (PETG gelb - "rot auf gelbem Grund"): nimmt einen
Standard-Pilztaster 22 mm (rastend, rot) mit Kontaktbloecken 1 Oeffner +
1 Schliesser auf. Steht auf dem Laengsprofil der Bedienseite, 2x M5 durch
die Laschen in Nutensteine; unten offen (Verdrahtung beim Abnehmen), Leitung
durch die Bohrung zur Stirnseite in den Kabelkanal. Kein Schutzkragen
(Vorgabe).

Koordinaten = Baugruppe. Gedruckt mit der Oberseite auf dem Bett.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._gestell import estop_box
from scripts._geom_utils import export_part, find_part, part_filename_stem

WALL = 2.4
TAB = 14.0


def tab_points():
    x0, x1, y0, y1, z0, z1 = estop_box()
    xc = (x0 + x1) / 2.0
    return [(xc, z0 - TAB / 2.0), (xc, z1 + TAB / 2.0)]


def build():
    x0, x1, y0, y1, z0, z1 = estop_box()
    xc, zc = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    body = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    body = body.cut(cq.Workplane("XY").box(x1 - x0 - 2 * WALL, y1 - y0 - WALL, z1 - z0 - 2 * WALL, centered=False)
                    .translate((x0 + WALL, y0 - 0.01, z0 + WALL)))
    body = body.edges("|Y").fillet(4.0)
    # Bohrung 22,3 mm + Verdrehsicherung 3,2 mm (Normausschnitt 22-mm-Befehlsgeraete)
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(11.15, 10, cq.Vector(xc, y1 - 5, zc),
                                                                  cq.Vector(0, 1, 0))))
    body = body.cut(cq.Workplane("XY").box(3.2, 10, 3.0).translate((xc, y1, zc - 12.4)))
    for (x, z) in tab_points():
        tab = cq.Workplane("XY").box(20.0, 4.0, TAB + 1.0, centered=(True, False, True)).translate((x, y0, z))
        tab = tab.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(2.75, 6, cq.Vector(x, y0 - 1, z),
                                                                    cq.Vector(0, 1, 0))))
        body = body.union(tab)
    # Leitung zum Kabelkanal (Stirnseite vorn, unten)
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(6.0, 10, cq.Vector(xc, y0 + 10, z0 - 5),
                                                                  cq.Vector(0, 0, 1))))
    return body


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"NotAus_Gehaeuse BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "NotAus_Gehaeuse")))

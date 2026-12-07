"""Elektronikdeckel (PETG): Deckel des Elektronikgehaeuses mit Zentrier-
rand und Lueftungsschlitzen, 4x M3 x 8 in die Einsaetze der Eckaugen.
Koordinaten = Baugruppe. Gedruckt mit der Oberseite auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._gestell import elec_box
from scripts._geom_utils import export_part, find_part, part_filename_stem

F = P.FRAME
WALL = F["box_wall"]
T = 2.4
BOSS = 8.0


def build():
    x0, x1, y0, y1, z0, z1 = elec_box()
    lid = cq.Workplane("XY").box(x1 - x0, T, z1 - z0, centered=False).translate((x0, y1, z0))
    rim = (cq.Workplane("XY").box(x1 - x0 - 2 * WALL - 0.4, 3.0, z1 - z0 - 2 * WALL - 0.4, centered=False)
           .translate((x0 + WALL + 0.2, y1 - 3.0, z0 + WALL + 0.2)))
    rim = rim.cut(cq.Workplane("XY").box(x1 - x0 - 2 * WALL - 3.6, 4.0, z1 - z0 - 2 * WALL - 3.6, centered=False)
                  .translate((x0 + WALL + 1.8, y1 - 3.5, z0 + WALL + 1.8)))
    corners = [(x0 + WALL + BOSS / 2 - 1, z0 + WALL + BOSS / 2 - 1), (x1 - WALL - BOSS / 2 + 1, z0 + WALL + BOSS / 2 - 1),
               (x0 + WALL + BOSS / 2 - 1, z1 - WALL - BOSS / 2 + 1), (x1 - WALL - BOSS / 2 + 1, z1 - WALL - BOSS / 2 + 1)]
    for (x, z) in corners:          # Rand an den Eckaugen freischneiden
        rim = rim.cut(cq.Workplane("XY").box(BOSS + 3, 6, BOSS + 3).translate((x, y1 - 1.5, z)))
    lid = lid.union(rim)
    for (x, z) in corners:
        lid = lid.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y1 - 5, z),
                                                                    cq.Vector(0, 1, 0))))
    for i in range(6):
        z = z0 + 30 + i * 18.0
        lid = lid.cut(cq.Workplane("XY").box(50, 10, 3.0).translate(((x0 + x1) / 2, y1, z)))
    return lid


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Elektronikdeckel BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Elektronikdeckel")))

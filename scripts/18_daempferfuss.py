"""Daempferfuss (TPU 95A, 4 Stueck): Ringfeder Ø24 x 14 mm mit oberer
Anschraubplatte (1x M3 x 8 von innen durch die Platte in einen Einsatz des
Staenders) und unterer Standplatte (liegt lose auf dem Boden/Tisch, ohne
Verbindung zum Kanalstaender). Die Ringwand wird radial auf Biegung
belastet: weich in allen drei Richtungen (Steifigkeiten aus einem
3D-Stabwerk, scripts/schwingung.py).

Koordinaten: Ringmitte im Ursprung, Ringachse x, y nach oben. Eingebaut
wird der Fuss mit der Ringachse laengs zur Ventilatorachse
(params.FOOT["axis"] = "z"): quer zur Achse weich, axial steifer. Gedruckt mit der Ringachse senkrecht
(beide Platten stehen dann senkrecht, keine Ueberhaenge).
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

FT = P.FOOT
FAST = P.FASTENER_M3


def build():
    R, t, b = FT["r_mid"], FT["t"], FT["b"]
    ring = (cq.Workplane("YZ").workplane(offset=-b / 2.0).circle(R + t / 2.0).circle(R - t / 2.0)
            .extrude(b))
    yp = R + t / 2.0 - FT["pad_sink"]
    top = cq.Workplane("XY").box(b, FT["pad_t"], FT["pad_l"]).translate((0, yp + FT["pad_t"] / 2.0, 0))
    bot = cq.Workplane("XY").box(b, FT["pad_t"], FT["pad_l"]).translate((0, -yp - FT["pad_t"] / 2.0, 0))
    model = ring.union(top).union(bot)
    hole = cq.Workplane("XY").add(cq.Solid.makeCylinder(FAST["clearance_hole_d"] / 2.0, FT["pad_t"] + 4,
                                                         cq.Vector(0, R - t, 0), cq.Vector(0, 1, 0)))
    return model.cut(hole)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Daempferfuss BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Daempferfuss")))

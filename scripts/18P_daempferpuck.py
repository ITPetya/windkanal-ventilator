"""Daempferpuck (TPU for AMS 68D, 4 Stueck, Rev. 13, 20.12.2026): Zylinder
Ø30 x 40 auf Druck, Ersatz fuer die gekrochenen Ringdaempfer 18. Bewaehrtes
Muster der TPU-Druckerfuesse: 2 Waende, Gyroid-Infill; die Steifigkeit wird
ueber die Infilldichte im Slicer eingestellt (Start 15 %, Belastungstest in
der Druckanweisung). Steckt oben und unten in einer PETG-Kappe 18K."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

D = P.DAMPER2


def build():
    m = cq.Workplane("XY").circle(D["puck_d"] / 2.0).extrude(D["puck_h"])
    return m.faces(">Z or <Z").edges().chamfer(0.8)     # Einfuehrfase und gegen Elefantenfuss


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Daempferpuck BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Daempferpuck")))

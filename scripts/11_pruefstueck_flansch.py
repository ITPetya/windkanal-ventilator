"""Pruefkoerper FDM: Flanschsegment mit zwei Einsatzbohrungen - zur
Kontrolle von Gewindeeinsatz-Passung (Bohrung Ø4,0 mm) vor dem Druck
des Einlaufmoduls. FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import flange_disk, add_base_chamfer, export_part, find_part, part_filename_stem

FL = P.FLANGE_DIFFUSOR
FAST = P.FASTENER_M3
T = P.TESTPIECES


def build():
    disk = flange_disk(FL["outer_d"], FL["inner_d"], FL["thickness"],
                        FL["n_bolts"], FL["pcd"], FAST["insert_hole_d"], origin_z=0.0)
    arc = T["flansch_test_arc_deg"]
    r_out = FL["outer_d"] / 2.0 + 5.0
    wedge = (cq.Workplane("XY")
             .moveTo(0, 0)
             .lineTo(r_out, 0)
             .threePointArc((r_out * math.cos(math.radians(arc / 2)),
                              r_out * math.sin(math.radians(arc / 2))),
                             (r_out * math.cos(math.radians(arc)),
                              r_out * math.sin(math.radians(arc))))
             .lineTo(0, 0).close()
             .extrude(FL["thickness"] + 1.0))
    wedge = wedge.rotate((0, 0, 0), (0, 0, 1), -5.0)  # so dass Bohrungen bei 0 und 45 Grad innerhalb liegen
    model = disk.intersect(wedge)
    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefstueck_Flansch BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Pruefstueck_Flansch")
    export_part(solid, "out/parts", part_filename_stem(part))

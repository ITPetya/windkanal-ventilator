"""Spinner (Nasenkappe): vor der Nabe, schraubt auf deren Vorderseite.
Duennwandige Stroemungsverkleidung. FDM/PETG (Alternative: SLA
Tough-Resin, siehe Stueckliste)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import bolt_circle_positions, add_base_chamfer, export_part, find_part, part_filename_stem

SP = P.SPINNER
FAST = P.FASTENER_M3
BASE_D = P.D_HUB


def build():
    outer = (cq.Workplane("XY")
             .circle(BASE_D / 2.0)
             .workplane(offset=SP["length"] - SP["tip_radius"])
             .circle(SP["tip_radius"])
             .workplane(offset=SP["tip_radius"])
             .circle(0.1)
             .loft(combine=True))

    inner = (cq.Workplane("XY").workplane(offset=-0.1)
             .circle(BASE_D / 2.0 - SP["wall"])
             .workplane(offset=SP["length"] - SP["tip_radius"] - SP["wall"] + 0.1)
             .circle(max(SP["tip_radius"] - SP["wall"], 0.3))
             .loft(combine=True))

    model = outer.cut(inner)

    base_flange = (cq.Workplane("XY").circle(BASE_D / 2.0)
                   .circle(BASE_D / 2.0 - SP["wall"]).extrude(4.0))
    model = model.union(base_flange)
    cutter = (cq.Workplane("XY")
              .pushPoints(bolt_circle_positions(SP["bolt_count"], SP["bolt_pcd"]))
              .circle(FAST["clearance_hole_d"] / 2.0).extrude(4.0))
    model = model.cut(cutter)

    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Spinner BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Spinner")
    export_part(solid, "out/parts", part_filename_stem(part))

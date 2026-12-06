"""Heckkegel: Abstroemkegel hinter dem Motor, schraubt auf die Rueckseite
des Motoradapters. Duennwandiger Kegelmantel (Stroemungsverkleidung,
nicht tragend). FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    bolt_circle_positions, add_base_chamfer, export_part, find_part,
    part_filename_stem,
)

HK = P.HECKKEGEL
FAST = P.FASTENER_M3
WALL = 1.6   # mm, Vielfaches 0.4, duennwandige Stroemungsverkleidung
BASE_D = P.STATORMODUL["hub_od"]


def build():
    outer = (cq.Workplane("XY")
             .circle(BASE_D / 2.0)
             .workplane(offset=HK["laenge"] - HK["spitzenradius"])
             .circle(HK["spitzenradius"])
             .workplane(offset=HK["spitzenradius"])
             .circle(0.1)
             .loft(combine=True))

    inner = (cq.Workplane("XY").workplane(offset=-0.1)
             .circle(BASE_D / 2.0 - WALL)
             .workplane(offset=HK["laenge"] - HK["spitzenradius"] - WALL + 0.1)
             .circle(max(HK["spitzenradius"] - WALL, 0.3))
             .loft(combine=True))

    model = outer.cut(inner)

    # Anschraubflansch an der Basis (Vollmaterial), Lochkreis zum Motoradapter
    base_flange = (cq.Workplane("XY").circle(BASE_D / 2.0)
                   .circle(BASE_D / 2.0 - WALL).extrude(4.0))
    model = model.union(base_flange)
    cutter = (cq.Workplane("XY")
              .pushPoints(bolt_circle_positions(HK["bolt_count"], HK["bolt_pcd"]))
              .circle(FAST["clearance_hole_d"] / 2.0).extrude(4.0))
    model = model.cut(cutter)

    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Heckkegel BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Heckkegel")
    export_part(solid, "out/parts", part_filename_stem(part))

"""Deckscheibe: verschraubt auf der Nabenrueckseite, sichert alle
Rotorschaufeln axial gegen Herausrutschen aus den Nuten. SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

NB = P.NABE
DS = P.DECKSCHEIBE
FAST = P.FASTENER_M3


def build():
    model = (cq.Workplane("XY").circle(P.D_HUB / 2.0).circle(DS["bore_d"] / 2.0)
              .extrude(DS["thickness"]))

    pts = []
    for i in range(P.Z_ROTOR):
        angle = math.radians(360.0 * (i + 0.5) / P.Z_ROTOR)
        r = NB["deckscheibe_bolt_pcd"] / 2.0
        pts.append((r * math.cos(angle), r * math.sin(angle)))
    cutter = (cq.Workplane("XY").pushPoints(pts)
              .circle(FAST["clearance_hole_d"] / 2.0).extrude(DS["thickness"]))
    model = model.cut(cutter)
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Deckscheibe BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Deckscheibe")
    export_part(solid, "out/parts", part_filename_stem(part))

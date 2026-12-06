"""Pruefkoerper SLS: Nabensegment mit einer Nut - zur Kontrolle der
Spielpassung in Kombination mit Pruefstueck_Schaufelfuss (Skript 14).
SLS/PA12, mitbestellen beim Dienstleister."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import dovetail_slot_cutter, export_part, find_part, part_filename_stem

BR = P.BLADE_ROOT
T = P.TESTPIECES
R_HUB = P.D_HUB / 2.0


def build():
    length = BR["engagement_length"]
    arc = T["nabensegment_test_arc_deg"]

    block = cq.Workplane("XY").circle(P.D_HUB / 2.0).circle(P.D_HUB / 2.0 - 10.0).extrude(length)
    slot = dovetail_slot_cutter(R_HUB, BR["neck_width"], BR["base_width"],
                                 BR["neck_height"], length, BR["clearance_per_side"])
    slot = slot.translate((0, 0, length / 2.0))
    block = block.cut(slot)

    r_out = P.D_HUB / 2.0 + 2.0
    wedge = (cq.Workplane("XY")
             .moveTo(0, 0).lineTo(r_out, 0)
             .threePointArc((r_out * math.cos(math.radians(arc / 2)), r_out * math.sin(math.radians(arc / 2))),
                             (r_out * math.cos(math.radians(arc)), r_out * math.sin(math.radians(arc))))
             .lineTo(0, 0).close().extrude(length))
    wedge = wedge.rotate((0, 0, 0), (0, 0, 1), -arc / 2.0)
    model = block.intersect(wedge)
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefstueck_Nabensegment BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Pruefstueck_Nabensegment")
    export_part(solid, "out/parts", part_filename_stem(part))

"""Pruefkoerper SLS: Schaufelfuss-Probe - zur Kontrolle der Spielpassung
in der Nabennut vor der Bestellung aller Schaufeln. SLS/PA12,
mitbestellen beim Dienstleister."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import dovetail_foot_solid, export_part, find_part, part_filename_stem

BR = P.BLADE_ROOT
T = P.TESTPIECES


def build():
    length = T["schaufelfuss_test_length"]
    foot = dovetail_foot_solid(10.0, BR["neck_width"], BR["base_width"], BR["neck_height"], length)
    # kleiner Griffsteg oberhalb des Halses, damit das Stueck handhabbar ist
    import cadquery as cq
    grip = (cq.Workplane("XY").workplane(offset=-length / 2.0)
            .circle(BR["neck_width"] / 2.0).extrude(length)).translate((11.0, 0, 0))
    return foot.union(grip)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefstueck_Schaufelfuss BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Pruefstueck_Schaufelfuss")
    export_part(solid, "out/parts", part_filename_stem(part))

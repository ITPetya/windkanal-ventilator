"""Pruefkoerper SLS (Rev. 2): Nabensegment in voller Nabenlaenge mit einer
Schaufelnut (Plattformtasche + Schwalbenschwanz, identischer Schneidkoerper
wie die Nabe, Skript 03) - zur Kontrolle der Spielpassung zusammen mit
Pruefstueck 12. SLS/PA12, mitbestellen beim Dienstleister."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    load_part_module, sector_prism, export_part, find_part, part_filename_stem,
)

SCRIPTS = pathlib.Path(__file__).resolve().parent
T = P.TESTPIECES
PF = P.PLATFORM
R_HUB = P.D_HUB / 2.0


def build():
    m03 = load_part_module(SCRIPTS / "03_nabe.py")
    length = P.NABE["length"]
    block = (cq.Workplane("XY").circle(R_HUB).circle(R_HUB - 10.0).extrude(length))
    block = block.cut(m03.slot_cutter())
    mid = math.degrees(0.5 * (PF["s_min"] + PF["s_max"]) / R_HUB)
    half = T["nabensegment_test_arc_deg"] / 2.0
    wedge = sector_prism(mid - half, mid + half, 2.5 * R_HUB, -1.0, length + 2.0)
    return block.intersect(wedge)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefstueck_Nabensegment BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Pruefstueck_Nabensegment")
    export_part(solid, "out/parts", part_filename_stem(part))

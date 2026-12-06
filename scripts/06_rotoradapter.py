"""Rotoradapter: einziges Bauteil, das die Nabe mit der Motorglocke
verbindet - bei Motorwechsel wird nur dieses Teil (und der Motoradapter,
Skript 08) neu erzeugt. SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import bolt_circle_positions, export_part, find_part, part_filename_stem

RA = P.ROTOR_ADAPTER
NB = P.NABE
MOTOR = P.MOTOR
FAST = P.FASTENER_M3

FLANGE_D = NB["adapter_bolt_pcd"] + 2 * FAST["clearance_hole_d"] + 4.0
FLANGE_T = 8.0
PLUG_D = RA["hub_interface_d"] - RA["bore_clearance"]
PLUG_LEN = 8.0
SHAFT_CLEARANCE_D = MOTOR["shaft_d"] + 0.5


def build():
    model = cq.Workplane("XY").circle(FLANGE_D / 2.0).extrude(FLANGE_T)

    plug = cq.Workplane("XY").workplane(offset=FLANGE_T).circle(PLUG_D / 2.0).extrude(PLUG_LEN)
    model = model.union(plug)

    through = cq.Workplane("XY").circle(SHAFT_CLEARANCE_D / 2.0).extrude(FLANGE_T + PLUG_LEN)
    model = model.cut(through)

    # Nabenseitige Verschraubung (Lochkreis identisch zur Nabe, Skript 03)
    cutter = (cq.Workplane("XY").workplane(offset=FLANGE_T)
              .pushPoints(bolt_circle_positions(NB["adapter_bolt_count"], NB["adapter_bolt_pcd"]))
              .circle(FAST["clearance_hole_d"] / 2.0).extrude(PLUG_LEN))
    model = model.cut(cutter)

    # Motorseitige Verschraubung: beide Lochkreise des Referenzmotors (ANNAHME)
    pts = (bolt_circle_positions(MOTOR["mount_hole_count"], MOTOR["mount_pcd_inner"])
           + bolt_circle_positions(MOTOR["mount_hole_count"], MOTOR["mount_pcd_outer"], start_deg=45.0))
    cutter = (cq.Workplane("XY").pushPoints(pts)
              .circle(FAST["clearance_hole_d"] / 2.0).extrude(FLANGE_T))
    model = model.cut(cutter)

    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Rotoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Rotoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

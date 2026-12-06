"""Motoradapter: einziges Bauteil, das den (feststehenden) Motorstator in
der zentralen Statormodul-Nabe haelt - bei Motorwechsel wird nur dieses
Teil (und der Rotoradapter, Skript 06) neu erzeugt. FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import bolt_circle_positions, export_part, find_part, part_filename_stem

MA = P.MOTOR_ADAPTER
MOTOR = P.MOTOR
HK = P.HECKKEGEL
FAST = P.FASTENER_M3

HUB_ID = MOTOR["can_od"] + 2 * MA["wall"]
BOSS_D = HUB_ID - 0.3
BOSS_LEN = 5.0
FLANGE_D = HUB_ID + 2 * 9.0
FLANGE_T = 6.0
PCD_STATOR = (HUB_ID + P.STATORMODUL["hub_od"]) / 2.0
WIRE_BORE_D = 10.0


def build():
    model = cq.Workplane("XY").circle(BOSS_D / 2.0).extrude(BOSS_LEN)

    flange = (cq.Workplane("XY").workplane(offset=BOSS_LEN)
              .circle(FLANGE_D / 2.0).extrude(FLANGE_T))
    model = model.union(flange)

    through = cq.Workplane("XY").circle(WIRE_BORE_D / 2.0).extrude(BOSS_LEN + FLANGE_T)
    model = model.cut(through)

    # Motorseitige Verschraubung (Stator-/Basisseite des Referenzmotors, ANNAHME)
    pts = (bolt_circle_positions(MOTOR["mount_hole_count"], MOTOR["mount_pcd_inner"])
           + bolt_circle_positions(MOTOR["mount_hole_count"], MOTOR["mount_pcd_outer"], start_deg=45.0))
    cutter = cq.Workplane("XY").pushPoints(pts).circle(FAST["insert_hole_d"] / 2.0).extrude(BOSS_LEN)
    model = model.cut(cutter)

    # Befestigung an der Statormodul-Nabe
    cutter = (cq.Workplane("XY").workplane(offset=BOSS_LEN)
              .pushPoints(bolt_circle_positions(4, PCD_STATOR))
              .circle(FAST["clearance_hole_d"] / 2.0).extrude(FLANGE_T))
    model = model.cut(cutter)

    # Befestigung des Heckkegels auf der Rueckseite
    cutter = (cq.Workplane("XY").workplane(offset=BOSS_LEN + FLANGE_T - FAST["insert_blind_depth"])
              .pushPoints(bolt_circle_positions(HK["bolt_count"], HK["bolt_pcd"]))
              .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    model = model.cut(cutter)

    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Motoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Motoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

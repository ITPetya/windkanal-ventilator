"""Nabe (Rotor): traegt die Schaufeln (Schwalbenschwanznuten, axial
offen zur Rueckseite), Bohrung fuer den Rotoradapter, Bohrungen fuer
Spinner (vorn) und Deckscheibe (hinten). SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    dovetail_slot_cutter, bolt_circle_positions, export_part, find_part,
    part_filename_stem,
)

NB = P.NABE
BR = P.BLADE_ROOT
FAST = P.FASTENER_M3
R_HUB = P.D_HUB / 2.0


def build():
    length = NB["length"]
    model = (cq.Workplane("XY").circle(P.D_HUB / 2.0).circle(NB["bore_d"] / 2.0)
              .extrude(length))

    # Schwalbenschwanznuten: geschlossen vorn (z=0), offen hinten (z=length)
    slot_len = BR["engagement_length"]
    z_slot_center = length - slot_len / 2.0
    for i in range(P.Z_ROTOR):
        angle = 360.0 * i / P.Z_ROTOR
        slot = dovetail_slot_cutter(R_HUB, BR["neck_width"], BR["base_width"],
                                     BR["neck_height"], slot_len,
                                     BR["clearance_per_side"])
        slot = slot.translate((0, 0, z_slot_center)).rotate((0, 0, 0), (0, 0, 1), angle)
        model = model.cut(slot)

    # Vordere Bohrungen fuer den Spinner (Sacklochgewindeeinsaetze)
    cutter = (cq.Workplane("XY")
              .pushPoints(bolt_circle_positions(NB["spinner_boss_count"], NB["spinner_boss_pcd"]))
              .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    model = model.cut(cutter)

    # Hintere Bohrungen fuer den Rotoradapter
    cutter = (cq.Workplane("XY").workplane(offset=length - FAST["insert_blind_depth"])
              .pushPoints(bolt_circle_positions(NB["adapter_bolt_count"], NB["adapter_bolt_pcd"]))
              .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    model = model.cut(cutter)

    # Hintere Bohrungen fuer die Deckscheibe, mittig zwischen den Schaufelnuten
    deck_pts = []
    for i in range(P.Z_ROTOR):
        angle = math.radians(360.0 * (i + 0.5) / P.Z_ROTOR)
        r = NB["deckscheibe_bolt_pcd"] / 2.0
        deck_pts.append((r * math.cos(angle), r * math.sin(angle)))
    cutter = (cq.Workplane("XY").workplane(offset=length - FAST["insert_blind_depth"])
              .pushPoints(deck_pts).circle(FAST["insert_hole_d"] / 2.0)
              .extrude(FAST["insert_blind_depth"]))
    model = model.cut(cutter)

    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Nabe BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Nabe")
    export_part(solid, "out/parts", part_filename_stem(part))

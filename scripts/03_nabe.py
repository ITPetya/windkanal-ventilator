"""Nabe (Rotor, Rev. 2): traegt Z_ROTOR Schaufeln. Je Schaufel eine axial
nach hinten offene Nut = Schwalbenschwanz + Plattformtasche (die
Plattform-Aussenflaeche ist buendig mit dem Nabenzylinder). Vorn ist die
Nut geschlossen (Stirnwand); hinten haelt die Deckplatte des Rotoradapters
(Skript 05) die Schaufeln. Bohrung fuer den Zentrierzapfen des
Rotoradapters, vorn ein Zentrierbund mit 3 radialen Gewindeeinsaetzen
fuer den Spinner, hinten 3 axiale Einsaetze fuer den Rotoradapter, jeweils
mittig zwischen zwei Nuten. SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    annular_sector, dovetail_slot_cutter, bolt_circle_positions, radial_holes,
    export_part, find_part, part_filename_stem,
)

NB = P.NABE
BR = P.BLADE_ROOT
PF = P.PLATFORM
FAST = P.FASTENER_M3
SC = P.SPIGOT_COVER
R_HUB = P.D_HUB / 2.0
R_SPIGOT = R_HUB - P.SPINNER["wall"] - SC["clearance_dia"] / 2.0


def slot_cutter():
    """Negativform einer Schaufelnut (Schaufel auf +X), Nabenkoordinaten
    z = 0 (Vorderseite) .. NB.length (Rueckseite)."""
    c = BR["clearance_per_side"]
    z0 = NB["z_stack"] + PF["z_min"] - c
    z1 = NB["length"] + 1.0
    r_pl = R_HUB - BR["platform_t"]
    a0 = math.degrees((PF["s_min"] - c) / R_HUB)
    a1 = math.degrees((PF["s_max"] + c) / R_HUB)
    pocket = annular_sector(r_pl - c, R_HUB + 1.0, a0, a1, z0, z1 - z0)
    dove = dovetail_slot_cutter(r_pl, BR["neck_width"], BR["base_width"], BR["neck_height"],
                                z1 - z0, c)
    dove = dove.translate((0, 0, 0.5 * (z0 + z1)))
    return pocket.union(dove)


def build():
    length = NB["length"]
    model = (cq.Workplane("XY").circle(R_HUB).circle(NB["bore_d"] / 2.0).extrude(length))

    cutter = slot_cutter()
    for i in range(P.Z_ROTOR):
        model = model.cut(cutter.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / P.Z_ROTOR))

    start = NB["bolt_start_deg"]
    # Vorn: Zentrierbund fuer den Spinnerring + 3 radiale Gewindeeinsaetze
    bund = (cq.Workplane("XY").circle(R_HUB + 1.0).circle(R_SPIGOT).extrude(SC["length"]))
    model = model.cut(bund)
    c1 = radial_holes(SC["screw_count"], R_SPIGOT, FAST["insert_blind_depth"],
                      FAST["insert_hole_d"], SC["length"] / 2.0, start_deg=start)
    # Hinten: Rotoradapter
    c2 = (cq.Workplane("XY").workplane(offset=length - FAST["insert_blind_depth"])
          .pushPoints(bolt_circle_positions(NB["adapter_bolt_count"], NB["adapter_bolt_pcd"], start))
          .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    return model.cut(c1).cut(c2)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Nabe BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Nabe")
    export_part(solid, "out/parts", part_filename_stem(part))

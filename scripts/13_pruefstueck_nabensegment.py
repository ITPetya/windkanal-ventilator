"""Pruefkoerper SLS (Rev. 5): Nabensegment in voller Nabenlaenge mit drei
Schaufelnuten nebeneinander (Plattformtasche + Schwalbenschwanz, identischer
Schneidkoerper wie die Nabe, Skript 03), Spiel je Seite
TESTPIECES.nabensegment_clearances = 0,08 / 0,125 / 0,18 mm. Die Nuten
liegen in der echten Nabenteilung (360/Z_ROTOR), die Stege dazwischen und
der Rand neben den aeusseren Nuten (eine volle Teilung) sind also so breit
wie an der Nabe und verfaelschen die Nutform nicht. Kennzeichnung:
1 / 2 / 3 eingepraegte Punkte auf der Vorderseite (geschlossene Nutstirn)
unter der jeweiligen Nut. Zusammen mit Pruefstueck 12 bestimmt es
BLADE_ROOT.clearance_per_side (README "Schaufelnut-Spiel bestimmen").
SLS/PA12, mitbestellen beim Dienstleister."""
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
BR = P.BLADE_ROOT
R_HUB = P.D_HUB / 2.0
RING_T = 10.0
PITCH = 360.0 / P.Z_ROTOR


def slot_angles():
    """Drehwinkel der Nuten (Grad, Schaufel 0 = +X) in der Reihenfolge der
    Spielwerte: mittlere Nut auf 0, die anderen eine Teilung daneben."""
    n = len(T["nabensegment_clearances"])
    return [PITCH * (k - (n - 1) / 2.0) for k in range(n)]


def mark_dots(angle_deg, count):
    """count Kennpunkte auf der Vorderseite z = 0 in der Mitte des Rings
    unter der Nut, tangential nebeneinander."""
    c_max = max(T["nabensegment_clearances"])
    r_slot_bottom = R_HUB - BR["platform_t"] - BR["neck_height"] - c_max
    r = 0.5 * (r_slot_bottom + (R_HUB - RING_T))
    mid = math.degrees(0.5 * (PF["s_min"] + PF["s_max"]) / R_HUB)
    out = None
    for i in range(count):
        s = (i - (count - 1) / 2.0) * T["mark_dot_pitch"]
        a = math.radians(angle_deg + mid) + s / r
        d = (cq.Workplane("XY").center(r * math.cos(a), r * math.sin(a))
             .circle(T["mark_dot_d"] / 2.0).extrude(T["mark_dot_depth"] + 1.0)
             .translate((0, 0, -1.0)))
        out = d if out is None else out.union(d)
    return out


def build():
    m03 = load_part_module(SCRIPTS / "_nabe_rev10.py")
    length = P.NABE["length"]
    block = cq.Workplane("XY").circle(R_HUB).circle(R_HUB - RING_T).extrude(length)
    for k, (ang, c) in enumerate(zip(slot_angles(), T["nabensegment_clearances"])):
        block = block.cut(m03.slot_cutter(c).rotate((0, 0, 0), (0, 0, 1), ang))
        block = block.cut(mark_dots(ang, k + 1))
    mid = math.degrees(0.5 * (PF["s_min"] + PF["s_max"]) / R_HUB)
    angs = slot_angles()
    half = T["nabensegment_test_arc_deg"] / 2.0
    wedge = sector_prism(mid + angs[0] - half, mid + angs[-1] + half,
                         2.5 * R_HUB, -1.0, length + 2.0)
    return block.intersect(wedge)


def web_widths():
    """Kleinste Stegbreite zwischen benachbarten Plattformtaschen (am
    Nabenzylinder, Bogenmass) bei groesstem Spiel - gleich der Nabe."""
    c = max(T["nabensegment_clearances"])
    pocket = (PF["s_max"] - PF["s_min"]) + 2 * c
    return 2 * math.pi * R_HUB / P.Z_ROTOR - pocket


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefstueck_Nabensegment BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"Steg zwischen Plattformtaschen {web_widths():.2f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    assert web_widths() >= P.PRINT_SLS["min_wall"], "Steg zwischen den Nuten zu duenn"
    part = find_part(P.PARTS, "Pruefstueck_Nabensegment")
    export_part(solid, "out/parts", part_filename_stem(part))

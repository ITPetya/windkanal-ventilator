"""Nabe (Rotor, Rev. 2): traegt Z_ROTOR Schaufeln. Je Schaufel eine axial
nach hinten offene Nut = Schwalbenschwanz + Plattformtasche (die
Plattform-Aussenflaeche ist buendig mit dem Nabenzylinder). Vorn ist die
Nut geschlossen (Stirnwand); hinten haelt die Deckplatte des Rotoradapters
(Skript 05) die Schaufeln. Bohrung fuer den Zentrierzapfen des
Rotoradapters, vorn ein Zentrierbund mit 3 radialen Gewindeeinsaetzen
fuer den Spinner, hinten 3 axiale Einsaetze fuer den Rotoradapter, jeweils
mittig zwischen zwei Nuten. SLS/PA12.

Rev. 3: erleichtert durch je eine Tasche unter jeder Nut, offen zur
Rueckseite (Pulver kann vollstaendig heraus). Restwand 1,5 mm zur Bohrung
und 2,0 mm zum Nutgrund, Rippen 2 mm mittig zwischen den Nuten (dort
greifen die Schaufelkraefte ueber die Stege an), Augen Ø7 um die drei
hinteren Gewindeeinsaetze; vorn 8 mm massiv (Spinnerbund).
Festigkeitsnachweis: Bericht Abschnitt 12 / Pruefskript Abschnitt 9."""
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


def slot_cutter(clearance=None):
    """Negativform einer Schaufelnut (Schaufel auf +X), Nabenkoordinaten
    z = 0 (Vorderseite) .. NB.length (Rueckseite). clearance: Spiel je
    Seite in mm, Standard BLADE_ROOT.clearance_per_side (Pruefstueck 13
    schneidet damit drei Nuten mit verschiedenem Spiel)."""
    c = BR["clearance_per_side"] if clearance is None else clearance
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


def pocket_geometry():
    """Radien/Winkel der Erleichterungstaschen (auch fuer den Nachweis)."""
    c = BR["clearance_per_side"]
    r_slot_bottom = R_HUB - BR["platform_t"] - BR["neck_height"] - c
    r_in = NB["bore_d"] / 2.0 + NB["pocket_wall_bore"]
    r_out = r_slot_bottom - NB["pocket_floor"]
    return dict(r_in=r_in, r_out=r_out, r_slot_bottom=r_slot_bottom,
                z0=NB["pocket_front"], z1=NB["length"])


def pockets():
    g = pocket_geometry()
    pitch = 360.0 / P.Z_ROTOR
    r_in, r_out = g["r_in"], g["r_out"]
    bolt_angles = [(NB["bolt_start_deg"] + 360.0 * k / NB["adapter_bolt_count"]) % 360.0
                   for k in range(NB["adapter_bolt_count"])]
    r_bolt = NB["adapter_bolt_pcd"] / 2.0
    out = None
    for i in range(P.Z_ROTOR):
        a_c = pitch * i                               # Nutmitte
        lo, hi = a_c - pitch / 2.0, a_c + pitch / 2.0  # Rippen bei a_c +- pitch/2
        def half_gap(ang_rib):
            near_bolt = any(abs(((ang_rib - b) + 180.0) % 360.0 - 180.0) < 1e-6 for b in bolt_angles)
            w = NB["pocket_boss_d"] if near_bolt else NB["pocket_rib"]
            # Winkel so, dass die Rippe/das Auge auch am Innenradius volle Breite hat
            rr = r_in if not near_bolt else max(r_in, r_bolt - NB["pocket_boss_d"] / 2.0)
            return math.degrees((w / 2.0) / rr)
        a0 = lo + half_gap(lo)
        a1 = hi - half_gap(hi)
        sec = annular_sector(r_in, r_out, a0, a1, g["z0"], g["z1"] - g["z0"] + 1.0)
        out = sec if out is None else out.union(sec)
    return out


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
    return model.cut(c1).cut(c2).cut(pockets())


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Nabe BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Nabe")
    export_part(solid, "out/parts", part_filename_stem(part))

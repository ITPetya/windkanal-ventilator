"""Rotoradapter (Rev. 3, Motor D-Power BULLET 4108-320): einziges Bauteil zwischen Nabe und Motorglocke -
bei Motorwechsel werden nur dieses Teil und der Motoradapter (Skript 07)
neu erzeugt. Aufgaben:

  1. Zentrierzapfen in der Nabenbohrung + Deckplatte, an der die Nabe mit
     3x M3-Senkschrauben von hinten verschraubt ist (Koepfe buendig, da die
     Glockenstirn des Motors an der Plattenrueckseite anliegt). Die
     Deckplatte (Ø = D_Nabe) haelt zugleich alle Schaufeln axial.
  2. Zentrierung auf der Motorwelle Ø4 (Bohrung 4,05, nach dem SLS-Druck
     aufreiben) und Verschraubung mit der Glockenstirn (Lochbild aus
     params.MOTOR, ANNAHME bis zur Messung; von vorn durch die Nabenbohrung,
     Koepfe im Zapfen versenkt).
  3. Nabenmantel Ø D_Nabe ueber der Motorglocke Ø47 bis kurz vor die
     Statornabe (durchgehende Nabenkontur). Wand 1,5 mm (nur Eigenfliehkraft,
     ca. 0,4 MPa). Am Mantelende ein
     Ring mit zwei gegenueberliegenden Taschen fuer den Drehzahlmagneten
     Ø2 x 2 bzw. ein gleich schweres Gegengewicht. 8 Bohrungen Ø4 im Mantel
     direkt hinter der Deckplatte: Austritt der Kuehlluft (Rev. 3, der
     Regler sitzt im Motor im eingeschlossenen Nabenraum).
  4. Erleichterung: 3 Taschen von hinten in der Deckplatte zwischen den
     Schraubenaugen (offen zur Motorseite, kein eingeschlossenes Pulver),
     Restwand vorn 1,5 mm.

Koordinaten: z = 0 = Plattenvorderseite = Nabenrueckseite; Zapfen bei
z < 0, Mantel bei z > 0. SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
import math
from scripts._geom_utils import (
    revolve_profile, bolt_circle_positions, annular_sector, radial_holes, export_part, find_part,
    part_filename_stem,
)

RA = P.ROTOR_ADAPTER
NB = P.NABE
MOTOR = P.MOTOR
FAST = P.FASTENER_M3
A = P.AXIAL
R = P.D_HUB / 2.0

PLUG_R = (RA["hub_interface_d"] - RA["bore_clearance"]) / 2.0
SKIRT_END = (A["stator_hub_front"] - RA["gap_to_stator"]) - A["nabe_rear"]


def build():
    t = RA["plate_t"]
    ri, rl = RA["skirt_id"] / 2.0, RA["lip_id"] / 2.0
    pts = [
        (0.0, -RA["plug_len"]), (PLUG_R, -RA["plug_len"]), (PLUG_R, 0.0), (R, 0.0),
        (R, SKIRT_END), (rl, SKIRT_END), (rl, SKIRT_END - RA["lip_len"]),
        (ri, SKIRT_END - RA["lip_len"]), (ri, t), (0.0, t),
    ]
    model = revolve_profile(pts)

    # Zentrierbohrung auf der Motorwelle (durch Zapfen + Platte)
    shaft = cq.Workplane("XY").workplane(offset=-RA["plug_len"] - 1).circle(
        RA["shaft_fit_d"] / 2.0).extrude(RA["plug_len"] + t + 2)
    # Glockenverschraubung 3x M3, Koepfe von vorn im Zapfen versenkt
    bell_pts = bolt_circle_positions(MOTOR["bell_mount_count"], MOTOR["bell_mount_pcd"], 45.0)
    bell = (cq.Workplane("XY").workplane(offset=-RA["plug_len"] - 1).pushPoints(bell_pts)
            .circle(FAST["clearance_hole_d"] / 2.0).extrude(RA["plug_len"] + t + 2))
    bell_cb = (cq.Workplane("XY").workplane(offset=-RA["plug_len"] - 1).pushPoints(bell_pts)
               .circle(RA["bell_counterbore_d"] / 2.0).extrude(RA["bell_counterbore_depth"] + 1))
    # Nabenverschraubung: Senkschrauben von hinten (Kopf buendig mit der Rueckseite)
    hub_pts = bolt_circle_positions(RA["hub_bolt_count"], RA["hub_bolt_pcd"], NB["bolt_start_deg"])
    hub = (cq.Workplane("XY").workplane(offset=-0.5).pushPoints(hub_pts)
           .circle(FAST["clearance_hole_d"] / 2.0).extrude(t + 1))
    cs_h = (RA["hub_countersink_d"] - FAST["clearance_hole_d"]) / 2.0     # 90-Grad-Senkung
    cs = None
    for x, y in hub_pts:
        cone = cq.Solid.makeCone(FAST["clearance_hole_d"] / 2.0, RA["hub_countersink_d"] / 2.0 + 0.5,
                                 cs_h + 0.5, cq.Vector(x, y, t - cs_h), cq.Vector(0, 0, 1))
        cs = cone if cs is None else cs.fuse(cone)
    # Magnet- und Gegengewichtstasche in der Ring-Stirnflaeche
    r_mag = 0.5 * (rl + R)
    mag = (cq.Workplane("XY").workplane(offset=SKIRT_END - RA["magnet_depth"])
           .pushPoints([(r_mag, 0), (-r_mag, 0)])
           .circle(RA["magnet_d"] / 2.0).extrude(RA["magnet_depth"] + 1))
    vents = radial_holes(RA["vent_count"], R + 0.5, R - RA["skirt_id"] / 2.0 + 1.5, RA["vent_d"],
                         RA["vent_z"], start_deg=180.0 / RA["vent_count"])
    model = (model.cut(shaft).cut(bell).cut(bell_cb).cut(hub).cut(cq.Workplane().add(cs))
             .cut(mag).cut(vents))
    return model.cut(pockets())


def pocket_geometry():
    r_out = RA["skirt_id"] / 2.0 - RA["pocket_wall"]
    boss_r = RA["hub_countersink_d"] / 2.0 + RA["pocket_wall"]
    r_bolt = RA["hub_bolt_pcd"] / 2.0
    half = math.degrees(math.asin(min(1.0, boss_r / (r_bolt - boss_r))))
    return dict(r_in=RA["pocket_r_in"], r_out=r_out, z0=RA["pocket_skin"],
                z1=RA["plate_t"], half_gap_deg=half)


def pockets():
    g = pocket_geometry()
    n = RA["hub_bolt_count"]
    out = None
    for k in range(n):
        a_b = NB["bolt_start_deg"] + 360.0 * k / n
        a0, a1 = a_b + g["half_gap_deg"], a_b + 360.0 / n - g["half_gap_deg"]
        sec = annular_sector(g["r_in"], g["r_out"], a0, a1, g["z0"], g["z1"] - g["z0"] + 0.5)
        out = sec if out is None else out.union(sec)
    return out


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Rotoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Rotoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

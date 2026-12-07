"""Rotoradapter (Rev. 2): einziges Bauteil zwischen Nabe und Motorglocke -
bei Motorwechsel werden nur dieses Teil und der Motoradapter (Skript 07)
neu erzeugt. Vereint drei Aufgaben (Rev. 1: Rotoradapter + Deckscheibe,
Motorglocke frei im Kanal):

  1. Zentrierzapfen in der Nabenbohrung + Deckplatte, an der die Nabe mit
     3x M3 verschraubt ist (Schrauben von hinten, Koepfe im Mantelinneren).
     Die Deckplatte (Ø = D_Nabe) haelt zugleich alle Schaufeln axial.
  2. Verschraubung mit der Glockenstirn des Motors (4x M3, von vorn durch
     die Nabenbohrung).
  3. Nabenmantel Ø D_Nabe ueber der Motorglocke bis kurz vor die
     Statornabe -> durchgehende Nabenkontur ohne Stufe (Rev. 1: 23 mm
     freiliegende Glocke Ø34,8 in einer Ø56-Nabenkontur). Am Mantelende
     ein verstaerkter Ring mit zwei gegenueberliegenden Taschen fuer den
     Drehzahlmagneten (Hall-Sensor in der Statornabe) bzw. ein gleich
     schweres Gegengewicht.

Koordinaten: z = 0 = Plattenvorderseite = Nabenrueckseite; Zapfen bei
z < 0, Mantel bei z > 0. SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    revolve_profile, bolt_circle_positions, export_part, find_part, part_filename_stem,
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

    # Wellendurchgang und Glockenverschraubung (durch Zapfen + Platte)
    shaft = cq.Workplane("XY").workplane(offset=-RA["plug_len"] - 1).circle(
        (MOTOR["shaft_d"] + 0.5) / 2.0).extrude(RA["plug_len"] + t + 2)
    bell = (cq.Workplane("XY").workplane(offset=-RA["plug_len"] - 1)
            .pushPoints(bolt_circle_positions(MOTOR["mount_hole_count"], MOTOR["bell_mount_pcd"]))
            .circle(FAST["clearance_hole_d"] / 2.0).extrude(RA["plug_len"] + t + 2))
    # Nabenverschraubung: Durchgangsbohrungen in der Platte
    hub = (cq.Workplane("XY").workplane(offset=-0.5)
           .pushPoints(bolt_circle_positions(RA["hub_bolt_count"], RA["hub_bolt_pcd"],
                                             NB["bolt_start_deg"]))
           .circle(FAST["clearance_hole_d"] / 2.0).extrude(t + 1))
    # Magnet- und Gegengewichtstasche in der Ring-Stirnflaeche
    r_mag = 0.5 * (rl + R)
    mag = (cq.Workplane("XY").workplane(offset=SKIRT_END - RA["magnet_depth"])
           .pushPoints([(r_mag, 0), (-r_mag, 0)])
           .circle(RA["magnet_d"] / 2.0).extrude(RA["magnet_depth"] + 1))
    return model.cut(shaft).cut(bell).cut(hub).cut(mag)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Rotoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Rotoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

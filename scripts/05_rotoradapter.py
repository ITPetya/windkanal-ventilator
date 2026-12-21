"""Rotoradapter (Rev. 3, Motor D-Power BULLET 4108-320): einziges Bauteil zwischen Nabe und Motorglocke -
bei Motorwechsel werden nur dieses Teil und der Motoradapter (Skript 07)
neu erzeugt. Aufgaben:

  1. Zentrierzapfen in der Nabenbohrung + Deckplatte, an der die Nabe mit
     3x M3-Senkschrauben von hinten verschraubt ist (Koepfe buendig, da die
     Glockenstirn des Motors an der Plattenrueckseite anliegt). Die
     Deckplatte (Ø = D_Nabe) haelt zugleich alle Schaufeln axial.
  2. Zentrierung auf der Motorwelle Ø4 (Bohrung 4,05, nach dem SLS-Druck
     aufreiben) und Verschraubung mit der Glockenstirn (Lochbild aus
     params.MOTOR; von vorn durch die Nabenbohrung, Koepfe im Zapfen
     versenkt).
     Rev. 8 (Motor gemessen 12.12.2026): 4x M3 auf Lochkreis 12 (vorher
     ANNAHME 19), Welle steht nur 6 mm vor der Glockenstirn (vorher 15).
     Die Wellenbohrung ist deshalb eine Sackbohrung von hinten (Welle +
     1 mm Luft); vor ihr bleibt der Zapfen voll, so dass die Kopfsenkungen
     Ø6 auf Lochkreis 12 nirgends an die Bohrung grenzen (nur eine
     Mittelbohrung Ø3 von vorn fuer den Auswuchtdorn, Wand 1,5 mm).
     Rev. 10: Gewindetiefe der Glocke gemessen 8 mm. Schrauben ISO 4762
     M3 x 16, Kopfsitz so tief, dass sie 7,0 mm in die Glocke greifen
     (min(2,5 d; 8 - 1,0 mm Reserve), dahinter die Wicklung).
  3. Nabenmantel Ø D_Nabe ueber der Motorglocke Ø47 bis kurz vor die
     Statornabe (durchgehende Nabenkontur). Wand 1,5 mm (nur Eigenfliehkraft,
     ca. 0,4 MPa). Am Mantelende ein
     Ring mit zwei gegenueberliegenden Taschen fuer den Drehzahlmagneten
     Ø2 x 2 bzw. ein gleich schweres Gegengewicht.
     Rev. 5 Kuehlstrom (KUEHLUNG, Bericht 8a): Ringnut unter den vorderen
     Glockenoeffnungen -> 3 Taschen der Deckplatte -> 9 Austrittskanaele
     durch den Aussenrand, 30 Grad gegen die Drehrichtung geneigt
     (Fliehkraftpumpe, Austrittsdrall passend zum Hauptstrom an der
     Schaufelwurzel). Bypassring mit 6 Schlitzen hinter der Platte um die
     Glocke: teilt den Strom zwischen Glocke (Wicklungen) und Spalt
     Glocke/Mantel. Alle Kanaele beidseitig offen (SLS pulverfrei).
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

    # Zentrierbohrung auf der Motorwelle: Sackbohrung von hinten (Rev. 8, Welle 6 mm + Luft)
    z_shaft = t - MOTOR["shaft_front"] - RA["shaft_tip_clear"]
    shaft = cq.Workplane("XY").workplane(offset=z_shaft).circle(
        RA["shaft_fit_d"] / 2.0).extrude(t - z_shaft + 1)
    # Mittelbohrung Ø3 von vorn (Auswuchtdorn), Wand zu den Kopfsenkungen 1,5 mm
    shaft = shaft.union(cq.Workplane("XY").workplane(offset=-RA["plug_len"] - 1).circle(
        RA["balance_hole_d"] / 2.0).extrude(RA["plug_len"] + 1 + z_shaft + 0.5))
    # Glockenverschraubung 4x M3, Koepfe von vorn im Zapfen versenkt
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
    model = model.union(bypass_ring())
    model = (model.cut(shaft).cut(bell).cut(bell_cb).cut(hub).cut(cq.Workplane().add(cs))
             .cut(mag))
    return model.cut(pockets()).cut(inner_groove()).cut(exits())


def pocket_centers():
    n = RA["hub_bolt_count"]
    return [NB["bolt_start_deg"] + 360.0 * (k + 0.5) / n for k in range(n)]


def exit_angles():
    K = P.KUEHLUNG
    per = K["exit_count"] // RA["hub_bolt_count"]
    g = pocket_geometry()
    span = 360.0 / RA["hub_bolt_count"] - 2 * g["half_gap_deg"]
    step = span / per
    return [c - span / 2.0 + step * (i + 0.5) for c in pocket_centers() for i in range(per)]


def exits():
    """Austrittskanaele w x h aus den Taschen durch den Aussenrand, in der
    Ebene um exit_sweep_deg gegen die Drehrichtung geneigt."""
    K = P.KUEHLUNG
    g = pocket_geometry()
    s = math.radians(K["exit_sweep_deg"])
    zc = 0.5 * (g["z0"] + g["z1"])
    if "exit_skin" in K:        # Rev. 13b: Kanal so weit nach vorn, dass hinten exit_skin Wand bleibt
        zc = min(zc, RA["plate_t"] - K["exit_skin"] - K["exit_h"] / 2.0)
    r0 = g["r_out"] - 3.0
    out = None
    for a in exit_angles():
        ar = math.radians(a)
        er = (math.cos(ar), math.sin(ar))
        et = (-math.sin(ar) * P.ROTATION_SIGN, math.cos(ar) * P.ROTATION_SIGN)
        d = (er[0] * math.cos(s) - et[0] * math.sin(s), er[1] * math.cos(s) - et[1] * math.sin(s))
        pl = cq.Plane(origin=(r0 * er[0], r0 * er[1], zc), xDir=(0, 0, 1), normal=(d[0], d[1], 0))
        c = cq.Workplane(pl).rect(K["exit_h"], K["exit_w"]).extrude((R - r0) / math.cos(s) + 6.0)
        out = c if out is None else out.union(c)
    return out


def inner_groove():
    """Ringnut von hinten unter den vorderen Glockenoeffnungen, verbindet sie
    mit den Taschen; Augen um die Glockenschrauben bleiben stehen."""
    K = P.KUEHLUNG
    r0, r1 = K["inner_groove_r"]
    t = RA["plate_t"]
    g = (cq.Workplane("XY").workplane(offset=t - K["inner_groove_depth"])
         .circle(r1).circle(r0).extrude(K["inner_groove_depth"] + 0.5))
    bell_pts = bolt_circle_positions(MOTOR["bell_mount_count"], MOTOR["bell_mount_pcd"], 45.0)
    boss = (cq.Workplane("XY").workplane(offset=t - K["inner_groove_depth"] - 0.5).pushPoints(bell_pts)
            .circle(FAST["clearance_hole_d"] / 2.0 + 1.5).extrude(K["inner_groove_depth"] + 1.5))
    return g.cut(boss)


def bypass_ring():
    """Ring hinter der Deckplatte zwischen Glocke und Mantel, 6 Schlitze
    (Flaeche bypass_area), Schlitze vor den Taschen."""
    K = P.KUEHLUNG
    t = RA["plate_t"]
    ri = P.MOTOR["bell_od"] / 2.0 + K["bypass_clear"]
    ro = RA["skirt_id"] / 2.0 + 0.2
    ring = cq.Workplane("XY").workplane(offset=t - 0.2).circle(ro).circle(ri).extrude(K["bypass_ring_len"] + 0.2)
    n = 6
    arc = K["bypass_area"] / n / (RA["skirt_id"] / 2.0 - ri)          # mm Bogen bei r_m
    r_m = 0.5 * (ri + RA["skirt_id"] / 2.0)
    half = math.degrees(arc / r_m) / 2.0
    slots = None
    for c in pocket_centers():
        for o in (-1, 1):
            a = c + o * 20.0
            sl = annular_sector(ri - 1.0, ro + 0.1, a - half, a + half, t - 0.5, K["bypass_ring_len"] + 1.0)
            slots = sl if slots is None else slots.union(sl)
    return ring.cut(slots)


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

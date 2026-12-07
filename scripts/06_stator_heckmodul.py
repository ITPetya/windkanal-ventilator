"""Stator-Heckmodul (Rev. 3: Kuehlluft-Eintritt, Langloch-Kabelkanal; Rev. 2, ersetzt Statormodul + Heckmodul-Aussenschale
aus Rev. 1 -> eine Flanschverbindung, 6 Schrauben und 6 Einsaetze weniger).

Enthaelt:
  - Vorderflansch (weiblich) zum Einlaufmodul mit 45-Grad-Stuetzkegel
  - Z_STATOR gewoelbte Leitschaufeln (Kreisbogen-Skelettlinie, NACA-Dicke,
    Minderumlenkung nach Carter), Eintrittswinkel = Drallrichtung des Rotors
    (Rev. 1: Leitschaufeln spiegelverkehrt, Inzidenz 21-64 Grad)
  - Kabelstrebe (symmetrisches Profil in der drallfreien Zone hinter dem
    Stator) mit Kabelkanal von der hohlen Statornabe nach aussen
  - Kuehlluft-Eintritt: radiale Bohrungen in die hohle Statornabe zwischen
    Leitrad und Strebe (hoher statischer Druck hinter dem Leitrad)
  - hohle Statornabe: vorn Tasche fuer den Motoradapter + Hall-Sensor-Tasche,
    hinten Zentrierbund mit radialen Einsaetzen fuer den Heckkegel
  - Auslassschale und Gitterflansch
FDM/PETG, stehend gedruckt (Gitterflansch unten).

Koordinaten: z = 0 = Stirnflaeche zum Einlaufmodul, Stroemung +Z.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    revolve_profile, blade_loft, annulus_solid, bolt_circle_positions, radial_holes,
    export_part, find_part, part_filename_stem,
)

MF = P.MODULE_FLANGE
GM = P.GRILLE_MOUNT
ST = P.STATOR
SH = P.STATOR_HECK
MA = P.MOTOR_ADAPTER
SC = P.SPIGOT_COVER
A = P.AXIAL
FAST = P.FASTENER_M3

Z0 = A["stator_offset"]
L = A["stator_heck_len"]
R_HUB = ST["hub_od"] / 2.0
R_BORE = ST["hub_bore"] / 2.0
R_SHELL = P.DUCT_ID / 2.0
Z_HUB_FRONT = A["stator_hub_front"] - Z0
Z_HUB_REAR = A["stator_hub_rear"] - Z0
Z_VANE = A["vane_center"] - Z0
Z_STRUT = A["strut_center"] - Z0
Z_VENT = A["vent_center"] - Z0
STRUT_ANGLE = 180.0 / P.Z_STATOR        # zwischen zwei Leitschaufeln


def vane_solid():
    """Eine Leitschaufel auf der +X-Achse, Stapelpunkt bei z = 0."""
    v = blade_loft(P.stator_sections(), r_in=R_HUB - 3.0, r_out=R_SHELL + 3.0)
    return v.intersect(annulus_solid(R_HUB - 1.0, R_SHELL + 1.0))


def strut_solid():
    """Kabelstrebe: symmetrisches Profil (Woelbung 0, Staffelung 0)."""
    sec = (ST["strut_chord"], 0.0, 0.0, ST["strut_t_over_c"], P.STATOR_T_TE)
    secs = [(R_HUB,) + sec, (R_SHELL,) + sec]
    v = blade_loft(secs, r_in=R_HUB - 3.0, r_out=R_SHELL + 3.0)
    return v.intersect(annulus_solid(R_HUB - 1.0, R_SHELL + 1.0))


def housing():
    rfo = MF["outer_d"] / 2.0
    ro = P.SHELL_OD / 2.0
    t_rear = SH["rear_flange_t"]
    pts = [
        (R_SHELL, 0.0), (rfo, 0.0), (rfo, MF["thickness"]),
        (ro, MF["thickness"] + (rfo - ro)),          # 45-Grad-Stuetzkegel
        (ro, L - t_rear), (GM["outer_d"] / 2.0, L - t_rear), (GM["outer_d"] / 2.0, L),
        (R_SHELL, L),
    ]
    model = revolve_profile(pts)
    # Zentrierbund-Tasche (weiblich), etwas tiefer als der Bund
    pocket = (cq.Workplane("XY").circle((MF["spigot_d"] + MF["spigot_clearance_dia"]) / 2.0)
              .circle(R_SHELL - 1.0).extrude(MF["spigot_depth"] + MF["spigot_pocket_extra"]))
    model = model.cut(pocket)
    # Vorderflansch: Durchgangsbohrungen + Kopfsenkungen durch den Stuetzkegel
    pts_f = bolt_circle_positions(MF["n_bolts"], MF["pcd"])
    model = model.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts_f)
                      .circle(FAST["clearance_hole_d"] / 2.0).extrude(MF["thickness"] + 2))
    model = model.cut(cq.Workplane("XY").workplane(offset=MF["thickness"]).pushPoints(pts_f)
                      .circle(3.6).extrude(rfo - ro + 2))
    # Gitterflansch: Gewindeeinsaetze von hinten
    model = model.cut(cq.Workplane("XY").workplane(offset=L - FAST["insert_blind_depth"])
                      .pushPoints(bolt_circle_positions(GM["n_bolts"], GM["pcd"]))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"] + 1))
    return model


def hub():
    r_sp = R_HUB - P.HECKKEGEL["wall"] - SC["clearance_dia"] / 2.0
    z_sp = Z_HUB_REAR - SC["length"]
    pts = [(R_BORE, Z_HUB_FRONT), (R_HUB, Z_HUB_FRONT), (R_HUB, z_sp), (r_sp, z_sp),
           (r_sp, Z_HUB_REAR), (R_BORE, Z_HUB_REAR)]
    model = revolve_profile(pts)
    # Tasche fuer den Motoradapter
    r_rec = (MA["od"] + MA["recess_clearance_dia"]) / 2.0
    model = model.cut(cq.Workplane("XY").workplane(offset=Z_HUB_FRONT - 1)
                      .circle(r_rec).extrude(MA["thickness"] + 1))
    z_floor = Z_HUB_FRONT + MA["thickness"]
    model = model.cut(cq.Workplane("XY").workplane(offset=z_floor)
                      .pushPoints(bolt_circle_positions(MA["stator_bolt_count"],
                                                        MA["stator_bolt_pcd"], 45.0))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    # Hall-Sensor-Tasche in der Stirnflaeche + Kabelbohrung nach innen
    model = model.cut(cq.Workplane("XY").workplane(offset=Z_HUB_FRONT - 1)
                      .moveTo(ST["sensor_r"], 0).circle(ST["sensor_pocket_d"] / 2.0)
                      .extrude(ST["sensor_pocket_depth"] + 1))
    # Leitung: axial bis unter den Taschenboden, dann radial in die Nabenbohrung
    model = model.cut(cq.Workplane("XY").workplane(offset=Z_HUB_FRONT)
                      .moveTo(ST["sensor_r"], 0).circle(ST["sensor_wire_d"] / 2.0)
                      .extrude(ST["sensor_wire_z"] + ST["sensor_wire_d"] / 2.0))
    wire = cq.Workplane(cq.Plane(origin=(ST["sensor_r"], 0, Z_HUB_FRONT + ST["sensor_wire_z"]),
                                 xDir=(0, 0, 1), normal=(-1, 0, 0)))
    model = model.cut(wire.circle(ST["sensor_wire_d"] / 2.0).extrude(ST["sensor_r"] - R_BORE + 1))
    # Zentrierbund hinten: 3 radiale Gewindeeinsaetze fuer den Heckkegel
    model = model.cut(radial_holes(SC["screw_count"], r_sp, FAST["insert_blind_depth"],
                                   FAST["insert_hole_d"], Z_HUB_REAR - SC["length"] / 2.0,
                                   start_deg=30.0))
    return model


def build():
    model = housing().union(hub())
    vane = vane_solid()
    for i in range(P.Z_STATOR):
        model = model.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / P.Z_STATOR)
                            .translate((0, 0, Z_VANE)))
    strut = strut_solid().rotate((0, 0, 0), (0, 0, 1), STRUT_ANGLE).translate((0, 0, Z_STRUT))
    model = model.union(strut)
    # Kabelkanal radial durch Nabe, Strebe und Aussenschale: Langloch
    # (axial lang, in Umfangsrichtung schmal), 2 x AWG 12 + Signal + Hall
    ux, uy = math.cos(math.radians(STRUT_ANGLE)), math.sin(math.radians(STRUT_ANGLE))
    ch = cq.Workplane(cq.Plane(origin=(R_BORE * ux - ux, R_BORE * uy - uy, Z_STRUT),
                               xDir=(0, 0, 1), normal=(ux, uy, 0)))
    model = model.cut(ch.slot2D(ST["strut_channel_l"], ST["strut_channel_w"])
                      .extrude(P.SHELL_OD / 2.0 - R_BORE + 3.0))
    # Kuehlluft-Eintritt: radiale Bohrungen in die Nabenbohrung
    model = model.cut(radial_holes(ST["vent_count"], R_HUB + 0.5, R_HUB - R_BORE + 1.5,
                                   ST["vent_d"], Z_VENT, start_deg=STRUT_ANGLE + 180.0 / ST["vent_count"]))
    # Elefantenfuss-Fase an der Druckbett-Seite (Gitterflansch, z = L)
    try:
        model = model.faces(">Z").edges().chamfer(P.PRINT_FDM["base_chamfer"])
    except Exception:
        pass
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Stator_Heckmodul BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    part = find_part(P.PARTS, "Stator_Heckmodul")
    export_part(solid, "out/parts", part_filename_stem(part))

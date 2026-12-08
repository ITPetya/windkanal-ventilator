"""Stator-Heckmodul (Rev. 3: Kuehlluft-Eintritt, Langloch-Kabelkanal; Rev. 2, ersetzt Statormodul + Heckmodul-Aussenschale
aus Rev. 1 -> eine Flanschverbindung, 6 Schrauben und 6 Einsaetze weniger).

Enthaelt:
  - Vorderflansch (weiblich) zum Einlaufmodul mit 45-Grad-Stuetzkegel
  - Z_STATOR gewoelbte Leitschaufeln (Kreisbogen-Skelettlinie, NACA-Dicke,
    Minderumlenkung nach Carter), Eintrittswinkel = Drallrichtung des Rotors
    (Rev. 1: Leitschaufeln spiegelverkehrt, Inzidenz 21-64 Grad)
  - Kabelstrebe (symmetrisches Profil in der drallfreien Zone hinter dem
    Stator) mit Kabelkanal von der hohlen Statornabe nach aussen
  - Kuehlluft-Eintritt (Rev. 5): 6 Hutzen auf der Statornabe direkt hinter
    dem Leitrad, Oeffnung stromauf (Staudruck + Druckanstieg im Leitrad),
    je ein Durchtritt in die hohle Statornabe (Dach 45 Grad, stuetzfrei)
  - hohle Statornabe: vorn Tasche fuer den Motoradapter + Hall-Sensor-Tasche,
    hinten Zentrierbund mit radialen Einsaetzen fuer den Heckkegel
  - Auslassschale und Gitterflansch
  - Rev. 3 (Nachtrag): 4 Anschraubaugen unten fuer den Ventilatorstaender
    (Einsaetze M3 von unten, 45-Grad-Rueckseite stuetzfrei), Sockel fuer
    das ADXL345-Modul aussen ueber dem Leitrad (traegt ueber die
    Leitschaufeln die Statornabe mit dem Motor: kurzer, steifer Weg zum
    Motorlager) mit Kabelrinne zum Kabel-Langloch der Strebe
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
R_SHELL = P.bore_r_cad(P.DUCT_ID / 2.0)    # Rev. 5 Nachtrag: Schrumpfkompensation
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


def lugs():
    """Anschraubaugen fuer den Staender (Koordinaten: y nach oben)."""
    SD = P.STAND
    w, y0 = SD["lug_w"], SD["lug_y"]
    y_top = -(R_SHELL + 1.0) * 0.8
    out = None
    for zl in (SD["lug_front_zl"], SD["lug_rear_zl"]):
        h = y_top - y0
        prof = (cq.Workplane("YZ").polyline([(y0, zl), (y_top, zl), (y_top, zl + w + h), (y0, zl + w)])
                .close().extrude(w / 2.0, both=True))
        for sx in (-1, 1):
            lug = prof.translate((sx * SD["lug_x"], 0, 0))
            ins = cq.Workplane("XY").add(cq.Solid.makeCylinder(
                FAST["insert_hole_d"] / 2.0, FAST["insert_blind_depth"] + 1,
                cq.Vector(sx * SD["lug_x"], y0 - 1, zl + w / 2.0), cq.Vector(0, 1, 0)))
            lug = lug.cut(ins)
            out = lug if out is None else out.union(lug)
    return out.cut(annulus_solid(0.0, R_SHELL + 0.8))


def adxl_pad():
    """Sockel fuer das ADXL345-Modul (ebene Auflage, 2 Kernloecher) und
    Kabelrinne entlang der Aussenschale bis zum Kabel-Langloch."""
    SE = P.SENSORS
    bl, bw = SE["adxl_board"]
    ro = P.SHELL_OD / 2.0
    u_top = ro + SE["adxl_pad_h"]
    u_in = R_SHELL + 1.5
    zl = SE["adxl_pad_zl"]
    L = bl + 6.0
    W = bw + 5.0
    pad = (cq.Workplane("XZ").polyline([(u_in, zl), (u_top, zl), (u_top, zl + L),
                                        (u_in, zl + L + (u_top - u_in))]).close()
           .extrude(W / 2.0, both=True))
    # Kernloecher (Lochbild ANNAHME): an der Schmalseite stromauf
    z_h = zl + 3.0 + SE["adxl_hole_edge"]
    for v in (-SE["adxl_hole_spacing"] / 2.0, SE["adxl_hole_spacing"] / 2.0):
        pad = pad.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
            SE["adxl_pilot_d"] / 2.0, 6.0, cq.Vector(u_top - 6.0 + 0.01, v, z_h), cq.Vector(1, 0, 0))))
    # Kabelrinne: Rippe von der Sockelkante bis ins Langloch, Nut oben
    gw, gd = SE["adxl_groove"]
    z1 = zl + L
    z2 = Z_STRUT - ST["strut_channel_l"] / 2.0 + 4.0
    u_r = ro + gd + 1.2
    rib = (cq.Workplane("XZ").polyline([(u_in, z1 - 2.0), (u_r, z1 - 2.0), (u_r, z2), (u_in, z2 + (u_r - u_in))])
           .close().extrude((gw + 4.0) / 2.0, both=True))
    groove = (cq.Workplane("XY").box(gd + 5.0, gw, z2 - (z1 - 5.0) + 3.0, centered=False)
              .translate((u_r - gd, -gw / 2.0, z1 - 5.0)))
    model = pad.union(rib).cut(groove)
    return model.cut(annulus_solid(0.0, R_SHELL + 0.8)).rotate((0, 0, 0), (0, 0, 1), STRUT_ANGLE)


def scoop_angles():
    """Hutzen gleichmaessig, um eine halbe Teilung gegen die Kabelstrebe versetzt."""
    n = P.KUEHLUNG["scoop_count"]
    return [STRUT_ANGLE + 180.0 / n + 360.0 * k / n for k in range(n)]


def _scoop_profile_shell(K):
    """Laengsschnitt (u = radial, z) der Hutzenschale. z_m = Muendung
    (stromauf), Rampe 45 Grad bis zur Nabe stromab. Gedruckt mit dem
    Gitterflansch unten (oben = -z): die Rampenaussenseite ist ein
    45-Grad-Ueberhang, alle Decken der Kanaele liegen unter 45 Grad."""
    z_m = Z_VENT - P.STATOR["vent_zone"] / 2.0 + 0.5
    z_e = z_m + K["scoop_len"]
    z_r = z_e - (K["scoop_h"] + K["scoop_wall"]) - 1.0      # Rampenbeginn aussen
    return z_m, z_e, z_r


def scoops():
    K = P.KUEHLUNG
    z_m, z_e, z_r = _scoop_profile_shell(K)
    h, w, b = K["scoop_h"], K["scoop_wall"], K["scoop_w"]
    ro = R_HUB + h + w
    prof = [(R_HUB - 1.0, z_m), (ro, z_m), (ro, z_r), (R_HUB, z_r + (ro - R_HUB)),
            (R_HUB - 1.0, z_r + (ro - R_HUB))]
    out = None
    for ang in scoop_angles():
        shell = (cq.Workplane("XZ").polyline(prof).close().extrude((b + 2 * w) / 2.0, both=True)
                 .rotate((0, 0, 0), (0, 0, 1), ang))
        out = shell if out is None else out.union(shell)
    return out


def scoop_channels():
    """Kanal unter jeder Hutze (Muendung b x h, Wand ueberall scoop_wall)
    und Durchtritt port_w x port_ax in die Nabenbohrung, unter 45 Grad nach
    innen-stromauf geneigt (stuetzfrei, fuehrt die Luft zum Motor)."""
    K = P.KUEHLUNG
    z_m, z_e, z_r = _scoop_profile_shell(K)
    h, w, b = K["scoop_h"], K["scoop_wall"], K["scoop_w"]
    z_t = z_r - 0.5 * w           # Kanaldecke parallel zur Rampe, Wand senkrecht = w
    ch = [(R_HUB - 0.01, z_m - 1.0), (R_HUB + h, z_m - 1.0), (R_HUB + h, z_t),
          (R_HUB - 0.01, z_t + h + 0.01)]
    pa = K["port_ax"]
    z_p0 = z_m + 0.5
    ro, ri = R_HUB + 0.5, R_BORE - 1.0
    d = ro - ri
    port = [(ro, z_p0), (ro, z_p0 + pa), (ri, z_p0 + pa - d), (ri, z_p0 - d)]
    out = None
    for ang in scoop_angles():
        c1 = cq.Workplane("XZ").polyline(ch).close().extrude(b / 2.0, both=True)
        c2 = cq.Workplane("XZ").polyline(port).close().extrude(K["port_w"] / 2.0, both=True)
        c = c1.union(c2).rotate((0, 0, 0), (0, 0, 1), ang)
        out = c if out is None else out.union(c)
    return out


def build():
    model = housing().union(hub())
    model = model.union(lugs()).union(adxl_pad())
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
    # Kuehlluft-Eintritt (Rev. 5): Hutzen + Durchtritte in die Nabenbohrung
    model = model.union(scoops()).cut(scoop_channels())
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

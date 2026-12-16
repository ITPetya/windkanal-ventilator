"""Stator-Heckmodul, Rev. 11 geteilt: 06A Statorstueck + 06B Heckstueck (+ 06D Zentrierhuelse).

Bis Rev. 10 war 06 ein Teil (Gitterflansch unten gedruckt). Dabei begann die Nabe (r 12 bis 33) bei Druckhoehe 74 frei
in der Luft, und die Leitschaufel-Unterkanten bei Druckhoehe 146 lagen fast waagerecht: beides brauchte Stuetzen.

Rev. 11: Trennebene z_split (STATOR_TEILUNG) direkt hinter der hintersten Schaufel-Hinterkante.
  06A Statorstueck: Vorderflansch, Mantel, 13 Leitschaufeln, vorderer Nabenteil mit Motorsitz (Tasche Motoradapter),
      Hall-Sensor-Tasche, vordere Staenderaugen, ADXL-Sockel. Druck: Trennebene auf dem Bett, -z nach oben (wie bisher
      ganz 06). Die Hinterkanten sind bis an die Trennebene verlaengert (gerader Streifen in Abstroemrichtung kappa2,
      Dicke = Hinterkantendicke), dadurch steht jede Schaufel mit ihrer Hinterkante plan auf dem Bett.
  06B Heckstueck: Mantel, Gitterflansch (45-Grad-Stuetzkegel), hintere Staenderaugen (45-Grad-Unterseite), Kabelstrebe
      (Nase mit 45-Grad-Keil), Kuehlluft-Hutzen, hinterer Nabenteil mit Zentrierbund fuer den Heckkegel.
      Druck: Trennebene auf dem Bett, +z nach oben.
  Fuegung Mantel: schmaler Dichtring an beiden Teilen + 6 Schraubenaugen, 6 x M3x12 (Kopf 06B) in Einsaetze (06A),
      Dichtband 5 x 3 in einer Dachnut in 06A. Kein durchgehender Flansch (Masse auf den Daempfern).
  Fuegung Nabe: Zentrierhuelse 06D in je einer Senkung beider Teile (zentriert 06B auch am Mantel), 3 Gewindestangen
      M3 von den Einsaetzen in 06A durch die Nabenwand von 06B, Mutter in einer Senkung der Nabenrueckseite.
  06B: Taschen in der Nabe von hinten (Masse/Schwerpunkt, oben offen). Rev. 11 nach Platte 17: Stuetzkegel massiv
      (der geschlossene Hohlraum entfaellt), Kabelstrebe mit axialer Rippe bis aufs Bett, Kanalbohrung mit dem
      Schrumpfvorhalt 0,25 (06A bleibt 0,15: Stufe 0,05 mm nach aussen in Stroemungsrichtung).

Koordinaten wie bisher: z = 0 = Stirnflaeche zum Einlaufmodul, Stroemung +Z.
"""
import math

import cadquery as cq
import numpy as np

from params import parameters as P
from scripts._geom_utils import (
    revolve_profile, blade_loft, annulus_solid, bolt_circle_positions, radial_holes,
)
from scripts import _dichtnut as DN

MF = P.MODULE_FLANGE
GM = P.GRILLE_MOUNT
ST = P.STATOR
SH = P.STATOR_HECK
MA = P.MOTOR_ADAPTER
SC = P.SPIGOT_COVER
A = P.AXIAL
FAST = P.FASTENER_M3
TT = P.STATOR_TEILUNG

Z0 = A["stator_offset"]
L = A["stator_heck_len"]
R_HUB = ST["hub_od"] / 2.0
R_BORE = ST["hub_bore"] / 2.0
R_SHELL = P.bore_r_cad(P.DUCT_ID / 2.0)    # Rev. 5 Nachtrag: Schrumpfkompensation (06A, freigegeben)
R_SHELL_B = P.DUCT_ID / 2.0 + P.STATOR_TEILUNG["bore_comp_b"] / 2.0   # Rev. 11 D13: 06B mit Vorhalt 0,25
RO = P.SHELL_OD / 2.0
Z_HUB_FRONT = A["stator_hub_front"] - Z0
Z_HUB_REAR = A["stator_hub_rear"] - Z0
Z_VANE = A["vane_center"] - Z0
Z_STRUT = A["strut_center"] - Z0
Z_VENT = A["vent_center"] - Z0
STRUT_ANGLE = 180.0 / P.Z_STATOR        # zwischen zwei Leitschaufeln
ZS = TT["z_split"]
R_F = TT["land_r"]                      # Aussenradius Dichtring
BIG = 400.0


# --------------------------------------------------------------------------- Kennwerte der Teilung
def bolt_angles():
    """Mantelstoss: 6 Schrauben, die Kabelstrebe (und der ADXL-Durchgang) liegt mittig zwischen zwei Schrauben."""
    n = TT["n_bolts"]
    return [STRUT_ANGLE + TT["bolt_offset_deg"] + 360.0 * k / n for k in range(n)]


def rod_angles():
    """Nabenstoss: zwischen den Kuehlluft-Durchtritten (Hutzen um 180/n gegen die Strebe versetzt), nicht an der Strebe."""
    n = P.KUEHLUNG["scoop_count"]
    mids = [STRUT_ANGLE + 360.0 * k / n for k in range(n)]
    return mids[1::2][:TT["rod_n"]]


def seal_radii():
    r0 = R_SHELL + TT["seal_gap"]
    return r0, r0 + P.SEAL["groove_w"]


def sleeve_dims():
    """06D: (r_innen, r_aussen, Laenge) der Zentrierhuelse."""
    ro = TT["sleeve_cb_r"] - TT["sleeve_clear"]
    return ro - TT["sleeve_wall"], ro, 2.0 * TT["sleeve_cb_d"] - 0.4


def adxl_geom():
    SE = P.SENSORS
    bl, bw = SE["adxl_board"]
    return dict(u_top=RO + SE["adxl_pad_h"], u_in=R_SHELL + 1.5, zl=SE["adxl_pad_zl"], L=bl + 6.0, W=bw + 5.0,
                board=(SE["adxl_pad_zl"] + 3.0, SE["adxl_pad_zl"] + 3.0 + bl))


def rod_len():
    """Gewindestange: Einsatzgrund in 06A bis Oberkante Mutter (Scheibe 0,5 + Mutter 2,4) in der Senkung."""
    z0 = ZS - FAST["insert_length"]
    z1 = Z_HUB_REAR - TT["nut_cb"][1] + 0.5 + 2.4
    return z1 - z0


# --------------------------------------------------------------------------- Grundkoerper (wie bis Rev. 10)
def vane_solid():
    """Eine Leitschaufel auf der +X-Achse, Stapelpunkt bei z = 0."""
    v = blade_loft(P.stator_sections(), r_in=R_HUB - 3.0, r_out=R_SHELL + 3.0)
    return v.intersect(annulus_solid(R_HUB - 1.0, R_SHELL + 1.0))


def te_extension():
    """Rev. 11: Hinterkante bis hinter die Trennebene verlaengert. Je Schnitt ein Streifen in Hinterkantendicke,
    Richtung = Skelettlinie an der Hinterkante (aus den Profilpunkten), Beginn te_overlap in der Schaufel."""
    from params import profil
    secs = list(P.stator_sections())
    ext = [(R_HUB - 3.0,) + tuple(secs[0][1:])] + secs + [(R_SHELL + 3.0,) + tuple(secs[-1][1:])]
    z_end = ZS - Z_VANE + 1.0
    wires = []
    for i, (r, c, k1, k2, tc, tte) in enumerate(ext):
        pts = np.array(profil.stacked_section(c, k1, k2, tc, tte, 60))
        p0, pn = pts[0], pts[-1]
        te = 0.5 * (p0 + pn)
        m = 0.5 * (pts[4] + pts[-5])
        d = te - m
        d /= np.linalg.norm(d)
        lx = (z_end - te[1]) / d[1]
        nn = (pn - p0) / np.linalg.norm(pn - p0)
        dw = max(0.0, (TT["te_bed_w"] - np.linalg.norm(pn - p0)) / 2.0)     # auf dem Bett >= te_bed_w breit
        quad = [p0 - d * TT["te_overlap"], p0 + d * lx - nn * dw, pn + d * lx + nn * dw, pn - d * TT["te_overlap"]]
        planar = i in (0, len(ext) - 1)
        if planar:
            v3 = [cq.Vector(r, s, z) for s, z in quad]
        else:
            v3 = [cq.Vector(r * math.cos(s / r), r * math.sin(s / r), z) for s, z in quad]
        wires.append(cq.Wire.makePolygon(v3, close=True))
    solid = cq.Solid.makeLoft(wires, ruled=True)
    return cq.Workplane("XY").add(solid).intersect(annulus_solid(R_HUB - 1.0, R_SHELL + 1.0))


def te_direction_deg():
    """Kontrolle: Winkel des Verlaengerungsstreifens gegen die Achse je Schnitt (soll = kappa2)."""
    from params import profil
    out = []
    for (r, c, k1, k2, tc, tte) in P.stator_sections():
        pts = np.array(profil.stacked_section(c, k1, k2, tc, tte, 60))
        te = 0.5 * (pts[0] + pts[-1])
        d = te - 0.5 * (pts[4] + pts[-5])
        out.append((r, k2, math.degrees(math.atan2(d[0], d[1]))))
    return out


def te_ext_len():
    """Verlaengerung der Hinterkante bis zur Trennebene je Auslegungsschnitt (Nabe ... Spitze), mm."""
    from params import profil
    out = []
    for (r, c, k1, k2, tc, tte) in P.stator_sections():
        pts = np.array(profil.stacked_section(c, k1, k2, tc, tte, 60))
        out.append(ZS - (Z_VANE + float(pts[:, 1].max())))
    return out


def strut_profile_pts(wedge=True, rib=False):
    """Kabelstrebe: symmetrisches Profil; Rev. 11 (06B, Nase unten) mit 45-Grad-Keil vor der runden Nase:
    konvexe Huelle aus Profil und Spitze (0, z_a), z_a so, dass beide Keilflanken genau 45 Grad haben.
    rib=True (nach Platte 17): dazu die Rippe bis aufs Bett - konvexe Huelle mit (+-t_bett/2, Trennebene - 0,5)."""
    from params import profil
    from scipy.spatial import ConvexHull
    pts = np.array(profil.stacked_section(ST["strut_chord"], 0.0, 0.0, ST["strut_t_over_c"], P.STATOR_T_TE, 120))
    if not wedge:
        return pts
    z_a = float(np.min(pts[:, 1] - np.abs(pts[:, 0])))
    allp = np.vstack([pts, [[0.0, z_a]]])
    if rib:
        tb, zb = TT["strut_rib"]["t_bett"] / 2.0, ZS - Z_STRUT - 0.5
        allp = np.vstack([allp, [[-tb, zb], [tb, zb]]])
    h = ConvexHull(allp)
    return allp[h.vertices]


def strut_solid(wedge=True, rib=False, r_shell=None):
    pts = strut_profile_pts(wedge, rib)
    a = math.radians(STRUT_ANGLE)
    u = (math.cos(a), math.sin(a), 0.0)
    t = (-math.sin(a), math.cos(a), 0.0)
    r0, r1 = R_HUB - 1.0, (R_SHELL if r_shell is None else r_shell) + 1.0
    pl = cq.Plane(origin=(r0 * u[0], r0 * u[1], Z_STRUT), xDir=t, normal=u)
    return cq.Workplane(pl).polyline([tuple(p) for p in pts]).close().extrude(r1 - r0)


def strut_le_wedge_len():
    p = strut_profile_pts(False)
    q = strut_profile_pts(True)
    return float(np.min(p[:, 1]) - np.min(q[:, 1]))


def front_flange_cuts(model):
    rfo = MF["outer_d"] / 2.0
    pocket = (cq.Workplane("XY").circle((MF["spigot_d"] + MF["spigot_clearance_dia"]) / 2.0)
              .circle(R_SHELL - 1.0).extrude(MF["spigot_depth"] + MF["spigot_pocket_extra"]))
    model = model.cut(pocket)
    pts_f = bolt_circle_positions(MF["n_bolts"], MF["pcd"])
    model = model.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts_f)
                      .circle(FAST["clearance_hole_d"] / 2.0).extrude(MF["thickness"] + 2))
    model = model.cut(cq.Workplane("XY").workplane(offset=MF["thickness"]).pushPoints(pts_f)
                      .circle(3.6).extrude(rfo - RO + 2))
    return model


def lugs(which=("front", "rear"), flip_rear=False):
    """Anschraubaugen fuer den Staender (Koordinaten: y nach oben). Vorn wie bisher (45-Grad-Seite stromab,
    fuer Druck mit -z nach oben). flip_rear: hinten gespiegelt (45-Grad-Seite stromauf, fuer Druck mit +z nach oben),
    Auflageflaeche y0 und Einsatz unveraendert."""
    SD = P.STAND
    w, y0 = SD["lug_w"], SD["lug_y"]
    y_top = -(R_SHELL + 1.0) * 0.8
    h = y_top - y0
    out = None
    for key, zl in (("front", SD["lug_front_zl"]), ("rear", SD["lug_rear_zl"])):
        if key not in which:
            continue
        if key == "rear" and flip_rear:
            poly = [(y0, zl + w), (y_top, zl + w), (y_top, zl - h), (y0, zl)]
        else:
            poly = [(y0, zl), (y_top, zl), (y_top, zl + w + h), (y0, zl + w)]
        prof = cq.Workplane("YZ").polyline(poly).close().extrude(w / 2.0, both=True)
        for sx in (-1, 1):
            lug = prof.translate((sx * SD["lug_x"], 0, 0))
            ins = cq.Workplane("XY").add(cq.Solid.makeCylinder(
                FAST["insert_hole_d"] / 2.0, FAST["insert_blind_depth"] + 1,
                cq.Vector(sx * SD["lug_x"], y0 - 1, zl + w / 2.0), cq.Vector(0, 1, 0)))
            lug = lug.cut(ins)
            out = lug if out is None else out.union(lug)
    return out.cut(annulus_solid(0.0, R_SHELL + 0.8))


def _rot(wp):
    return wp.rotate((0, 0, 0), (0, 0, 1), STRUT_ANGLE)


def adxl_pad():
    """Sockel fuer das ADXL345-Modul (ebene Auflage, 2 Kernloecher), wie bis Rev. 10."""
    SE = P.SENSORS
    g = adxl_geom()
    u_top, u_in, zl, Lp, W = g["u_top"], g["u_in"], g["zl"], g["L"], g["W"]
    pad = (cq.Workplane("XZ").polyline([(u_in, zl), (u_top, zl), (u_top, zl + Lp),
                                        (u_in, zl + Lp + (u_top - u_in))]).close()
           .extrude(W / 2.0, both=True))
    z_h = zl + 3.0 + SE["adxl_hole_edge"]
    for v in (-SE["adxl_hole_spacing"] / 2.0, SE["adxl_hole_spacing"] / 2.0):
        pad = pad.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
            SE["adxl_pilot_d"] / 2.0, 6.0, cq.Vector(u_top - 6.0 + 0.01, v, z_h), cq.Vector(1, 0, 0))))
    return _rot(pad.cut(annulus_solid(0.0, R_SHELL + 0.8)))


def _rib_dims():
    SE = P.SENSORS
    gw, gd = SE["adxl_groove"]
    z2 = Z_STRUT - ST["strut_channel_l"] / 2.0 + 4.0
    u_r = RO + gd + 1.2
    return gw, gd, z2, u_r


def adxl_rib_b():
    """Kabelrinne auf 06B: Rippe ab der Trennebene (auf dem Bett) bis ins Kabel-Langloch."""
    g = adxl_geom()
    gw, gd, z2, u_r = _rib_dims()
    u_in = g["u_in"]
    rib = (cq.Workplane("XZ").polyline([(u_in, ZS), (u_r, ZS), (u_r, z2), (u_in, z2 + (u_r - u_in))])
           .close().extrude((gw + 4.0) / 2.0, both=True))
    return _rot(rib.cut(annulus_solid(0.0, R_SHELL + 0.8)))


def adxl_groove_b():
    """Nut der Kabelrinne, beginnt ueber dem Flansch 06B (der Mantelstoss bleibt innerhalb der Dichtung geschlossen)."""
    gw, gd, z2, u_r = _rib_dims()
    z0 = ZS + TT["t_land_b"]
    return _rot(cq.Workplane("XY").box(gd + 5.0, gw, z2 + 3.0 - z0, centered=False)
                .translate((u_r - gd, -gw / 2.0, z0)))


def adxl_cut(into=+1):
    """Durchgang fuer Platine und Kabel durch beide Flansche: alles ueber der Sockeloberkante, Sockelbreite + Rand.
    06A (into = -1): beginnt unter der Aussenkante der Dichtnut, sonst bliebe zwischen Nut und Durchgang ein
    Steg unter 0,8 mm auf dem Bett; die Platine liegt vorn (Schraubloecher) weiter auf dem Sockel."""
    g = adxl_geom()
    hw = g["W"] / 2.0 + TT["adxl_margin"]
    if into < 0:
        s1 = seal_radii()[1]
        u0 = math.sqrt(s1 ** 2 - hw ** 2) - 0.05
        z0, z1 = ZS - TT["t_a"] - 1.0, ZS + 0.01
    else:
        u0 = g["u_top"]
        z0, z1 = ZS - 0.01, ZS + TT["t_b"] + 1.0
    return _rot(cq.Workplane("XY").box(BIG / 2.0, 2 * hw, z1 - z0, centered=False)
                .translate((u0, -hw, z0)))


def scoop_angles():
    """Hutzen gleichmaessig, um eine halbe Teilung gegen die Kabelstrebe versetzt."""
    n = P.KUEHLUNG["scoop_count"]
    return [STRUT_ANGLE + 180.0 / n + 360.0 * k / n for k in range(n)]


def _scoop_profile_shell(K):
    z_m = Z_VENT - P.STATOR["vent_zone"] / 2.0 + 0.5
    z_e = z_m + K["scoop_len"]
    z_r = z_e - (K["scoop_h"] + K["scoop_wall"]) - 1.0      # Rampenbeginn aussen
    return z_m, z_e, z_r


def scoops():
    """Hutzen. Rev. 11: Schale beginnt an der Trennebene (0,9 bis 1 mm laenger stromauf), steht damit auf dem Bett."""
    K = P.KUEHLUNG
    z_m, z_e, z_r = _scoop_profile_shell(K)
    z0 = min(z_m, ZS)
    h, w, b = K["scoop_h"], K["scoop_wall"], K["scoop_w"]
    ro = R_HUB + h + w
    prof = [(R_HUB - 1.0, z0), (ro, z0), (ro, z_r), (R_HUB, z_r + (ro - R_HUB)),
            (R_HUB - 1.0, z_r + (ro - R_HUB))]
    out = None
    for ang in scoop_angles():
        shell = (cq.Workplane("XZ").polyline(prof).close().extrude((b + 2 * w) / 2.0, both=True)
                 .rotate((0, 0, 0), (0, 0, 1), ang))
        out = shell if out is None else out.union(shell)
    return out


def scoop_channels(ports_only=False):
    """Kanal unter jeder Hutze und Durchtritt in die Nabenbohrung, 45 Grad nach innen-stromauf (wie bisher).
    ports_only: nur die Durchtritte (06A: deren vorderer Teil liegt vor der Trennebene)."""
    K = P.KUEHLUNG
    z_m, z_e, z_r = _scoop_profile_shell(K)
    z0 = min(z_m, ZS)
    h, w, b = K["scoop_h"], K["scoop_wall"], K["scoop_w"]
    z_t = z_r - 0.5 * w
    ch = [(R_HUB - 0.01, z0 - 1.0), (R_HUB + h, z0 - 1.0), (R_HUB + h, z_t),
          (R_HUB - 0.01, z_t + h + 0.01)]
    pa = K["port_ax"]
    z_p0 = z_m + 0.5
    ro, ri = R_HUB + 0.5, R_BORE - 1.0
    d = ro - ri
    port = [(ro, z_p0), (ro, z_p0 + pa), (ri, z_p0 + pa - d), (ri, z_p0 - d)]
    if not ports_only:
        # 06B: Durchtritt bis unter die Trennebene offen - sonst laeuft seine schraege Unterkante auf dem Bett
        # in einen Keil unter 0,8 mm aus (erste Schicht); die Oberkante bleibt 45 Grad
        port = [(ro, ZS - 1.0), (ro, z_p0 + pa), (ri, z_p0 + pa - d), (ri, ZS - 1.0)]
    out = None
    for ang in scoop_angles():
        c1 = cq.Workplane("XZ").polyline(ch).close().extrude(b / 2.0, both=True)
        c2 = cq.Workplane("XZ").polyline(port).close().extrude(K["port_w"] / 2.0, both=True)
        c = (c2 if ports_only else c1.union(c2)).rotate((0, 0, 0), (0, 0, 1), ang)
        out = c if out is None else out.union(c)
    return out


def strut_channel():
    ux, uy = math.cos(math.radians(STRUT_ANGLE)), math.sin(math.radians(STRUT_ANGLE))
    ch = cq.Workplane(cq.Plane(origin=(R_BORE * ux - ux, R_BORE * uy - uy, Z_STRUT),
                               xDir=(0, 0, 1), normal=(ux, uy, 0)))
    return ch.slot2D(ST["strut_channel_l"], ST["strut_channel_w"]).extrude(P.SHELL_OD / 2.0 - R_BORE + 3.0)


# --------------------------------------------------------------------------- Fuegestellen
def _roof_groove(r0, r1, d_wall, into):
    """Ringnut ab der Trennebene: senkrechte Wand d_wall, darueber 45-Grad-Spitzdach (stuetzfrei nach unten offen)."""
    rc, half, e = 0.5 * (r0 + r1), 0.5 * (r1 - r0), 0.5
    pts = [(r0, -e), (r1, -e), (r1, d_wall), (rc, d_wall + half), (r0, d_wall)]
    return revolve_profile([(r, ZS + into * h) for r, h in pts])


def _drilled(xy, d, z_face, depth, into):
    """Sackloch mit 90-Grad-Bohrspitze (keine flache Decke beim Druck mit der Flaeche unten)."""
    rr = d / 2.0
    z_end = z_face + into * depth
    cyl = cq.Solid.makeCylinder(rr, depth + 0.5, cq.Vector(xy[0], xy[1], z_face - into * 0.5),
                                cq.Vector(0, 0, into))
    cone = cq.Solid.makeCone(rr, 0.0, rr, cq.Vector(xy[0], xy[1], z_end), cq.Vector(0, 0, into))
    return cq.Workplane("XY").add(cyl).union(cq.Workplane("XY").add(cone))


def _polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def joint_cuts(into):
    """Gemeinsame Schnitte an der Trennebene; into = -1 fuer 06A (Material bei z < ZS), +1 fuer 06B."""
    cb_r, cb_d = TT["sleeve_cb_r"], TT["sleeve_cb_d"]
    dz = cb_r - R_BORE
    sleeve = revolve_profile([(0.0, ZS - into * 0.5), (cb_r, ZS - into * 0.5), (cb_r, ZS + into * cb_d),
                              (R_BORE, ZS + into * (cb_d + dz)), (0.0, ZS + into * (cb_d + dz))])
    cut = sleeve
    if into < 0:
        cut = cut.union(DN.groove(*seal_radii(), ZS, -1, TT["t_land_a"], True))
        for ang in bolt_angles():
            cut = cut.union(_drilled(_polar(TT["pcd"] / 2.0, ang), FAST["insert_hole_d"], ZS,
                                     FAST["insert_blind_depth"], -1))
        for ang in rod_angles():
            cut = cut.union(_drilled(_polar(TT["rod_r"], ang), FAST["insert_hole_d"], ZS,
                                     FAST["insert_blind_depth"], -1))
    else:
        pts = [_polar(TT["pcd"] / 2.0, a) for a in bolt_angles()]
        cut = cut.union(cq.Workplane("XY").workplane(offset=ZS - 1).pushPoints(pts)
                        .circle(FAST["clearance_hole_d"] / 2.0).extrude(TT["t_b"] + 2))
        rp = [_polar(TT["rod_r"], a) for a in rod_angles()]
        cut = cut.union(cq.Workplane("XY").workplane(offset=ZS - 1).pushPoints(rp)
                        .circle(FAST["clearance_hole_d"] / 2.0).extrude(Z_HUB_REAR - ZS + 2))
        dcb, hcb = TT["nut_cb"]
        cut = cut.union(cq.Workplane("XY").workplane(offset=Z_HUB_REAR - hcb).pushPoints(rp)
                        .circle(dcb / 2.0).extrude(hcb + 1))
    return cut.union(adxl_cut(into))


def _foot_chamfer(into):
    """Elefantenfuss-Fase an der Aussenkante des Dichtrings auf dem Bett (nicht in den Augen)."""
    c = P.PRINT_FDM["base_chamfer"]
    ch = revolve_profile([(R_F - c, ZS - into * 0.01), (R_F + 1.0, ZS - into * 0.01),
                          (R_F + 1.0, ZS + into * (c + 1.0))])
    return ch.cut(joint_bosses(into, extra=2.0))


def joint_bosses(into, extra=0.0):
    """6 Schraubenaugen am Mantelstoss (06A: Hoehe t_a, 06B: t_b), radial vom Mantel bis pcd/2 + boss_w/2."""
    t = TT["t_a"] if into < 0 else TT["t_b"]
    w = TT["boss_w"]
    rp = TT["pcd"] / 2.0
    z0 = ZS - t - extra if into < 0 else ZS - extra
    out = None
    for ang in bolt_angles():
        b = (cq.Workplane("XY").workplane(offset=z0).center(0.5 * (RO - 1.0 + rp), 0)
             .rect(rp - (RO - 1.0), w).extrude(t + 2 * extra)
             .union(cq.Workplane("XY").workplane(offset=z0).center(rp, 0).circle(w / 2.0).extrude(t + 2 * extra)))
        b = b.rotate((0, 0, 0), (0, 0, 1), ang)
        out = b if out is None else out.union(b)
    return out.cut(annulus_solid(0.0, R_SHELL + 0.5))


def _half(into):
    """Halbraum der Teilhaelfte (into = -1: z <= ZS, +1: z >= ZS)."""
    if into < 0:
        return cq.Workplane("XY").box(BIG, BIG, BIG, centered=(True, True, False)).translate((0, 0, ZS - BIG))
    return cq.Workplane("XY").box(BIG, BIG, BIG, centered=(True, True, False)).translate((0, 0, ZS))


# --------------------------------------------------------------------------- 06A
def housing_a():
    rfo = MF["outer_d"] / 2.0
    pts = [
        (R_SHELL, 0.0), (rfo, 0.0), (rfo, MF["thickness"]),
        (RO, MF["thickness"] + (rfo - RO)),          # 45-Grad-Stuetzkegel Vorderflansch
        (RO, ZS - TT["t_land_a"]), (R_F, ZS - TT["t_land_a"]), (R_F, ZS), (R_SHELL, ZS),
    ]
    return front_flange_cuts(revolve_profile(pts).union(joint_bosses(-1)))


def hub_a():
    pts = [(R_BORE, Z_HUB_FRONT), (R_HUB, Z_HUB_FRONT), (R_HUB, ZS), (R_BORE, ZS)]
    model = revolve_profile(pts)
    r_rec = (MA["od"] + MA["recess_clearance_dia"]) / 2.0
    model = model.cut(cq.Workplane("XY").workplane(offset=Z_HUB_FRONT - 1)
                      .circle(r_rec).extrude(MA["thickness"] + 1))
    z_floor = Z_HUB_FRONT + MA["thickness"]
    model = model.cut(cq.Workplane("XY").workplane(offset=z_floor)
                      .pushPoints(bolt_circle_positions(MA["stator_bolt_count"],
                                                        MA["stator_bolt_pcd"], 45.0))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    model = model.cut(cq.Workplane("XY").workplane(offset=Z_HUB_FRONT - 1)
                      .moveTo(ST["sensor_r"], 0).circle(ST["sensor_pocket_d"] / 2.0)
                      .extrude(ST["sensor_pocket_depth"] + 1))
    model = model.cut(cq.Workplane("XY").workplane(offset=Z_HUB_FRONT)
                      .moveTo(ST["sensor_r"], 0).circle(ST["sensor_wire_d"] / 2.0)
                      .extrude(ST["sensor_wire_z"] + ST["sensor_wire_d"] / 2.0))
    wire = cq.Workplane(cq.Plane(origin=(ST["sensor_r"], 0, Z_HUB_FRONT + ST["sensor_wire_z"]),
                                 xDir=(0, 0, 1), normal=(-1, 0, 0)))
    model = model.cut(wire.circle(ST["sensor_wire_d"] / 2.0).extrude(ST["sensor_r"] - R_BORE + 1))
    return model


def build_a():
    model = housing_a().union(hub_a()).union(lugs(("front",))).union(adxl_pad())
    vane = vane_solid().union(te_extension())
    for i in range(P.Z_STATOR):
        model = model.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / P.Z_STATOR)
                            .translate((0, 0, Z_VANE)))
    model = model.intersect(_half(-1))
    model = model.cut(scoop_channels(ports_only=True)).cut(joint_cuts(-1)).cut(_foot_chamfer(-1))
    return model


# --------------------------------------------------------------------------- 06B
def housing_b():
    rg = GM["outer_d"] / 2.0
    t_rear = SH["rear_flange_t"]
    pts = [
        (R_SHELL_B, ZS), (R_F, ZS), (R_F, ZS + TT["t_land_b"]), (RO, ZS + TT["t_land_b"]),
        (RO, L - t_rear - (rg - RO)), (rg, L - t_rear),   # 45-Grad-Stuetzkegel unter dem Gitterflansch (massiv)
        (rg, L), (R_SHELL_B, L),
    ]
    model = revolve_profile(pts).union(joint_bosses(+1))
    model = model.cut(grille_pocket())
    model = model.cut(cq.Workplane("XY").workplane(offset=L - FAST["insert_blind_depth"])
                      .pushPoints(bolt_circle_positions(GM["n_bolts"], GM["pcd"]))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"] + 1))
    return model


def grille_pocket_profile():
    """Rev. 11 (nach Platte 17): Tasche im 45-Grad-Stuetzkegel unter dem Gitterflansch, nach hinten offen (im Druck
    oben, keine Decke, kein geschlossener Hohlraum). Innen der Mantel (senkrecht), aussen die Kegelwand (Wand normal
    GP.wall, Innenseite steigt unter 45 Grad nach aussen), oben offen bis zur Gitterauflage."""
    GP = TT["grille_pocket"]
    rg = GM["outer_d"] / 2.0
    t_rear = SH["rear_flange_t"]
    o = GP["wall"] * math.sqrt(2.0)
    rb = rg - o
    z0 = L - t_rear - (rg - RO) + o
    return [(RO, z0), (rb, L - t_rear), (rb, L + 1.0), (RO, L + 1.0)], rg - rb


def grille_pocket():
    GP = TT["grille_pocket"]
    pts, _ = grille_pocket_profile()
    cav = revolve_profile(pts)
    bosses = (cq.Workplane("XY").workplane(offset=L - 30.0)
              .pushPoints(bolt_circle_positions(GM["n_bolts"], GM["pcd"]))
              .circle(GP["boss_d"] / 2.0).extrude(31.0))
    return cav.cut(bosses).cut(lugs(("rear",), flip_rear=True))


def hub_b():
    r_sp = R_HUB - P.HECKKEGEL["wall"] - SC["clearance_dia"] / 2.0
    z_sp = Z_HUB_REAR - SC["length"]
    pts = [(R_BORE, ZS), (R_HUB, ZS), (R_HUB, z_sp), (r_sp, z_sp), (r_sp, Z_HUB_REAR), (R_BORE, Z_HUB_REAR)]
    model = revolve_profile(pts)
    model = model.cut(radial_holes(SC["screw_count"], r_sp, FAST["insert_blind_depth"],
                                   FAST["insert_hole_d"], Z_HUB_REAR - SC["length"] / 2.0,
                                   start_deg=30.0))
    return model


def hub_b_pockets():
    """Taschen in der Nabe 06B von hinten (im Druck oben offen): zwischen den Gewindestangen (mit Mutternsenkung)
    und den radialen Heckkegel-Einsaetzen, ueber dem Kabel-Langloch der Strebe."""
    HP = TT["hub_pocket"]
    r_sp = R_HUB - P.HECKKEGEL["wall"] - SC["clearance_dia"] / 2.0
    r_in, r_out = R_BORE + HP["wall"], r_sp - HP["wall"]
    z_bot = Z_STRUT + ST["strut_channel_l"] / 2.0 + HP["z_clear"]
    stops = sorted([(a % 360.0, HP["gap_rod_deg"]) for a in rod_angles()]
                   + [((30.0 + 120.0 * k) % 360.0, HP["gap_insert_deg"]) for k in range(SC["screw_count"])])
    out = None
    for i, (a0, g0) in enumerate(stops):
        a1, g1 = stops[(i + 1) % len(stops)]
        if a1 <= a0:
            a1 += 360.0
        lo, hi = a0 + g0, a1 - g1
        if hi - lo < 5.0:
            continue
        from scripts._geom_utils import annular_sector
        sec = annular_sector(r_in, r_out, lo, hi, z_bot, Z_HUB_REAR - z_bot + 1.0)
        out = sec if out is None else out.union(sec)
    return out


def build_b():
    model = housing_b().union(hub_b().cut(hub_b_pockets())).union(lugs(("front", "rear"), flip_rear=True))
    model = model.union(adxl_pad()).union(adxl_rib_b())
    model = model.union(strut_solid(True, rib=True, r_shell=R_SHELL_B))
    model = model.intersect(_half(+1))
    model = model.cut(strut_channel())
    model = model.union(scoops()).cut(scoop_channels())
    model = model.cut(adxl_groove_b()).cut(joint_cuts(+1)).cut(_foot_chamfer(+1))
    return model


# --------------------------------------------------------------------------- 06D
def build_sleeve():
    ri, ro, h = sleeve_dims()
    return cq.Workplane("XY").workplane(offset=ZS - h / 2.0).circle(ro).circle(ri).extrude(h)


# --------------------------------------------------------------------------- ungeteilt (nur Vergleich)
def build_full_rev10():
    """Rev.-10-Stand (ungeteilt) als Vergleichsgeometrie, z. B. fuer die Inselpruefung."""
    import importlib.util
    import pathlib
    p = pathlib.Path(__file__).resolve().parent / "_stator_heck_rev10.py"
    spec = importlib.util.spec_from_file_location("sh10", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.build()


# --------------------------------------------------------------------------- Rechnung (Bericht Kap. 17, Pruefskript 13e)
def rechnung():
    """Rundlauf, Ueberbestimmung, Lastpfad und Schrauben der Teilung 06A/06B (nur Zahlen, kein CAD)."""
    PB = P.power_balance()
    M = P.MOTOR
    om_d = 2 * math.pi * P.N_RPM_DESIGN / 60.0
    kt = 60.0 / (2 * math.pi * M["kv"])
    m_d = PB["torque_nm"]
    m_max = kt * (M["dauerstrom_a"] - M["leerlaufstrom_a"])        # Anfahren mit Dauerstrom, noch kein Drall im Leitrad
    a_ring = math.pi / 4.0 * ((P.D_TIP_BLADE / 1000) ** 2 - (P.D_HUB / 1000) ** 2)
    f_ax = PB["dp_stufe"] * a_ring
    f_ax_max = f_ax * (M["kv"] * 24.0 * M["aussteuerung_max"] / P.N_RPM_DESIGN) ** 2   # Leerlaufdrehzahl als Obergrenze
    tol = TT["pos_tol"]
    # Rundlauf / Versatz
    # Zentrierung nur ueber die Huelse 06D an der Nabe: Stufe am Mantel = Huelsenspiel beider Senkungen + Lage
    # Senkung/Mantel in jedem Druck (keine Ueberbestimmung)
    e_shell = 2 * TT["sleeve_clear"] + 2 * tol
    e_shell_rss = math.sqrt(2 * TT["sleeve_clear"] ** 2 + 2 * tol ** 2)
    e_hub = 2 * TT["sleeve_clear"]
    play = 2 * TT["sleeve_clear"]
    mismatch = 0.0
    # Grenzschichtdicke an der Trennstelle (turbulente Platte ab Kanaleintritt)
    x = (Z0 + ZS) / 1000.0
    u = P.Q_DESIGN / (math.pi / 4 * (P.DUCT_ID / 1000) ** 2 - math.pi / 4 * (P.D_HUB / 1000) ** 2)
    nu = 1.5e-5
    re_x = u * x / nu
    delta = 0.37 * x * re_x ** -0.2 * 1000.0
    # Schrauben
    d = 3.0
    f_v0 = TT["m_a_nm"] * 1000.0 / (TT["k_reib"] * d)
    f_v = f_v0 * TT["rest_vorspann"]
    f_vs = f_v0 * TT["rest_vorspann_stange"]
    r_b = TT["pcd"] / 2000.0
    r_r = TT["rod_r"] / 1000.0
    t_shell = TT["n_bolts"] * TT["mu"] * f_v * r_b
    t_hub = TT["rod_n"] * TT["mu"] * f_vs * r_r
    s0, s1 = seal_radii()
    a_seal = math.pi * (s0 + s1) * P.SEAL["tape"][0]
    f_seal = a_seal * TT["seal_p_mpa"]
    f_shear_rod = m_max / (TT["rod_n"] * r_r)
    tau_rod = f_shear_rod / 5.03            # M3 Kernquerschnitt
    p_lochl = f_shear_rod / (d * 10.0)
    a_hub = math.pi * (R_HUB ** 2 - TT["sleeve_cb_r"] ** 2) - P.KUEHLUNG["scoop_count"] * P.KUEHLUNG["port_w"] * 6.0
    sig_hub = TT["rod_n"] * f_v0 / a_hub
    eng = TT["screw_len"] - TT["t_b"]
    rib = strut_rib_verlust()
    return dict(rib=rib, stufe_comp=R_SHELL_B - R_SHELL, m_d=m_d, m_max=m_max, kt=kt, f_ax=f_ax, f_ax_max=f_ax_max, a_ring=a_ring,
                e_shell=e_shell, e_shell_rss=e_shell_rss, e_hub=e_hub, play=play, mismatch=mismatch,
                x=x, u=u, re_x=re_x, delta=delta, f_v0=f_v0, f_v=f_v, f_vs=f_vs, t_shell=t_shell, t_hub=t_hub,
                s_shell=t_shell / m_max, s_hub=t_hub / m_max, f_seal=f_seal, f_seal_per=f_seal / TT["n_bolts"],
                s_aus=TT["f_aus_n"] / f_v0, f_shear_rod=f_shear_rod, tau_rod=tau_rod, p_loch=p_lochl,
                sig_hub=sig_hub, a_hub=a_hub, eng=eng, rod_len=rod_len(), omega=om_d,
                seal=DN.dichtwirkung(TT["t_land_a"], roof=True, offset=P.SEAL_DACH["band_offset"]))


def strut_rib_lage():
    """Rippe in Drucklage: Hoehe (Trennebene bis Strebennase), Breite auf dem Bett, steilste Flanke (Grad gegen die
    Waagerechte), Strebennase mit Keil ab Trennebene."""
    q = strut_profile_pts(True, False)
    r = strut_profile_pts(True, True)
    z_nase = float(np.min(q[:, 1])) + Z_STRUT - ZS
    h = r[np.argsort(r[:, 1])]
    # Flanken der Huelle: Kanten zwischen aufeinanderfolgenden Huellpunkten mit Steigung
    from scipy.spatial import ConvexHull
    hull = ConvexHull(r)
    angs = []
    for a, b in hull.simplices:
        dx, dz = abs(r[a, 0] - r[b, 0]), abs(r[a, 1] - r[b, 1])
        if dx < 1e-9 or dz < 1e-6 or min(r[a, 1], r[b, 1]) > np.min(q[:, 1]) + 1.0:
            continue                       # senkrecht, Bettkante oder nicht im Rippenbereich
        angs.append(math.degrees(math.atan2(dz, dx)))
    del h
    return dict(z_nase=z_nase, t_bett=TT["strut_rib"]["t_bett"], flanke_min=min(angs) if angs else 90.0)


def strut_rib_verlust():
    """Verblockung/Verlust der Rippe hinter dem Leitrad (Abschaetzung): stumpfe Vorderkante t_bett x Kanalhoehe
    (c_w 1,0) + Reibung der zusaetzlichen Flanken (c_f 0,005), bezogen auf den Ringquerschnitt; Staudruck mit der
    mittleren Axialgeschwindigkeit hinter dem Leitrad (drallfrei)."""
    lg = strut_rib_lage()
    h = (R_SHELL_B - R_HUB) / 1000.0
    a_ring = math.pi * ((R_SHELL_B / 1000.0) ** 2 - (R_HUB / 1000.0) ** 2)
    ca = P.Q_DESIGN / a_ring
    q = 0.5 * P.RHO_LUFT * ca ** 2
    a_front = lg["t_bett"] / 1000.0 * h
    a_wet = 2.0 * lg["z_nase"] / 1000.0 * h
    f = (1.0 * a_front + 0.005 * a_wet) * q
    dp = f / a_ring
    t_max = ST["strut_chord"] * ST["strut_t_over_c"]
    return dict(z_nase=lg["z_nase"], t_bett=lg["t_bett"], flanke_min=lg["flanke_min"], ca=ca, q=q,
                blockage_rib=lg["t_bett"] / (2 * math.pi * (R_HUB + R_SHELL_B) / 2.0),
                blockage_strut=t_max / (2 * math.pi * (R_HUB + R_SHELL_B) / 2.0),
                dp=dp, dp_rel=dp / P.DP_T_DESIGN)

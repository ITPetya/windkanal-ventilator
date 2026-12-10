"""Rev. 7: Austrittsdiffusor hinter dem Schutzgitter 09 (A1 der Messeinrichtung).

Alle Teile direkt in Baugruppenkoordinaten (z Stroemung, y oben, Achse y = 0,
Lage aus params.AUSTRITT):

- 34 Anschlussring: Flansch 3 mm zwischen Gitterflansch und Schraubenkopf
  (die 6 Gitterschrauben M3 werden 4 mm laenger), Stutzen mit zwei Wuelsten
  und Klemmzone fuer die Manschette. Leicht, sitzt auf den Daempfern.
- 35 Austrittsdiffusor vorn: Muffe (beruehrungsfrei ueber dem Stutzen, mit
  Klemmzone), 45-Grad-Schulter, gerades Stueck Ø161, Kegelanfang, Flansch
  mit Gewindeeinsaetzen, Dichtnut und Zentrierbund.
- 36 Austrittsdiffusor hinten: Flansch mit Zentriertasche, Kegel bis Ø220,
  Austrittskragen (Versteifung).
- 37/38 Saettel: Grundplatte mit 2 Fusssockeln (Fuss 29), Steg mit Auflage
  +-60 Grad (bei 38 kegelig: Anschlag nach vorn), Schlitze fuer ein
  Halteband, 2 Laschen mit Langloch Ø4,5 an den Aussenecken nach hinten
  (Zwinge, Klebepad oder Holzschrauben).
- 39 Unterlegplatte unter Fuessen und Laschen (Hoehe +-3 mm), Loch Ø4,6.
- Manschette (Kaufteil-Rest, Silikon 1 mm): nur fuer Baugruppe und Viewer.
"""
import math

import cadquery as cq

from params import parameters as P
from scripts._geom_utils import revolve_profile, bolt_circle_positions

AR = P.ANSCHLUSSRING
AD = P.AUSTRITTSDIFFUSOR
SA = P.DIFFUSORSATTEL
L = P.AUSTRITT
GM = P.GRILLE_MOUNT
FAST = P.FASTENER_M3
FO = P.FOOT
TAN = math.tan(math.radians(AD["two_theta"] / 2.0))
COS = math.cos(math.radians(AD["two_theta"] / 2.0))
T_R = AD["wall"] / COS                     # radiale Wanddicke im Kegel


def r_innen(z):
    """Innenradius des Diffusors an der Stelle z (gerades Stueck, Kegel)."""
    if z <= L["z_kegel"]:
        return L["r_in"]
    return L["r_in"] + (min(z, L["z_aus"]) - L["z_kegel"]) * TAN


def r_aussen(z):
    if z <= L["z_kegel"]:
        return L["r_in"] + AD["wall"]
    return r_innen(z) + T_R


def _bead(r, h, z0):
    """Wulst mit 45-Grad-Flanken (stuetzfrei, Druck in +z)."""
    return [(r, z0), (r + h, z0 + h), (r + h, z0 + h + 0.8), (r, z0 + 2 * h + 0.8)]


def bead_end(z0, h):
    return z0 + 2 * h + 0.8


def _ring_z(ri, ro, z0, z1):
    return revolve_profile([(ri, z0), (ro, z0), (ro, z1), (ri, z1)])


# ---------------------------------------------------------------------------
# 34 Anschlussring
# ---------------------------------------------------------------------------
def anschlussring():
    ri, ro = L["r_st_i"], L["r_st_o"]
    z0, z1 = L["z_ring"], L["z_flange_end"]
    bh = AR["bead_h"]
    pts = [(ri, z0), (AR["flange_ro"], z0), (AR["flange_ro"], z1), (ro, z1),
           *_bead(ro, bh, L["bead1"][0]), *_bead(ro, bh, L["bead2"][0]),
           (ro, L["z_st_end"]), (ri, L["z_st_end"])]
    m = revolve_profile(pts)
    pts_b = bolt_circle_positions(GM["n_bolts"], GM["pcd"])
    # Flansch aussen nur als Augen um die Schrauben (Masse auf den Daempfern)
    outer = _ring_z(AR["flange_ring_ro"], AR["flange_ro"] + 1, z0 - 1, z1)
    bosses = cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts_b).circle(AR["boss_d"] / 2.0) \
        .extrude(AR["flange_t"] + 1)
    m = m.cut(outer.cut(bosses))
    holes = (cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts_b)
             .circle(FAST["clearance_hole_d"] / 2.0).extrude(AR["flange_t"] + 2))
    return m.cut(holes)


# ---------------------------------------------------------------------------
# 35 / 36 Austrittsdiffusor
# ---------------------------------------------------------------------------
def _seal_radii():
    return P.seal_groove_radii(AD["pcd"], FAST["clearance_hole_d"])


def diffusor_vorn():
    zs = L["z_split"]
    rs = r_innen(zs)
    ro_s = rs + T_R
    tf = AD["flange_t_a"]
    rfo = AD["flange_ro"]
    bh, bw = AD["muffe_bead"]
    rmi, rmo = L["r_mu_i"], L["r_mu_o"]
    zm = L["z_muffe"]
    ro_g = L["r_in"] + AD["wall"]
    # Aussenkontur (stromab), dann Innenkontur zurueck
    d45 = (rfo - r_aussen(zs - tf)) / (1.0 - TAN)
    z_cone_under = zs - tf - d45                   # 45-Grad-Stuetzkegel unter dem Flansch
    outer = [(rmi, zm), (rmo + bh, zm), (rmo + bh, L["bead_m1"][1]), (rmo, L["bead_m1"][1]),
             *_bead(rmo, bh, L["bead_m2"][0]),
             (rmo, L["z_schulter"] + 1.0), (ro_g, L["z_schulter"] + 1.0 + (rmo - ro_g)),
             (ro_g, L["z_kegel"]),
             (r_aussen(z_cone_under), z_cone_under), (rfo, zs - tf), (rfo, zs),
             (rs + T_R, zs), (rs + T_R, zs + AD["spigot_h"]), (rs, zs + AD["spigot_h"])]
    inner = [(rs, zs), (L["r_in"], L["z_kegel"]), (L["r_in"], L["z_gerade"]), (rmi, L["z_schulter"])]
    m = revolve_profile(outer + inner)
    # Gewindeeinsaetze von der Teilungsflaeche
    m = m.cut(cq.Workplane("XY").workplane(offset=zs - FAST["insert_blind_depth"])
              .pushPoints(bolt_circle_positions(AD["n_bolts"], AD["pcd"], 30.0))
              .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"] + 1))
    g0, g1 = _seal_radii()
    m = m.cut(_ring_z(g0, g1, zs - P.SEAL["groove_d"], zs + 1))
    return m


def diffusor_hinten():
    zs = L["z_split"]
    tf = AD["flange_t_b"]
    rfo = AD["flange_ro"]
    za = L["z_aus"]
    lr, la = AD["lip"]
    db = 0.2                                       # Bohrung +0,2: Stufe nur nach aussen
    sp_o = r_innen(zs) + T_R + AD["spigot_clear"]
    hd = AD["spigot_h"] + 0.2
    z_c = zs + hd + 2.0                            # 45-Grad-Decke der Zentriertasche
    z_fl = zs + tf
    z_l = za - la - lr
    pts = [(sp_o, zs), (rfo, zs), (rfo, z_fl), (r_aussen(z_fl) + db, z_fl),
           (r_aussen(z_l) + db, z_l), (r_aussen(z_l) + db + lr, za - la), (r_aussen(z_l) + db + lr, za),
           (r_innen(za) + db, za), (r_innen(z_c) + db, z_c), (sp_o, zs + hd)]
    m = revolve_profile(pts)
    holes = (cq.Workplane("XY").workplane(offset=zs - 1)
             .pushPoints(bolt_circle_positions(AD["n_bolts"], AD["pcd"], 30.0))
             .circle(FAST["clearance_hole_d"] / 2.0).extrude(tf + 2))
    return m.cut(holes)


# ---------------------------------------------------------------------------
# Manschette (nur Baugruppe/Viewer): Silikon 1 mm, lose Schlaufe
# ---------------------------------------------------------------------------
def manschette():
    t = P.COUPLING["skin_t"]
    g = 0.05
    ro, bh = L["r_st_o"], AR["bead_h"]
    rmo, mbh = L["r_mu_o"], AD["muffe_bead"][0]
    z0, z1 = L["tie_st"][0] + 0.5, L["tie_mu"][1] - 0.5
    zb2 = L["bead2"][1]
    zm = L["z_muffe"]
    r_top = rmo + mbh + 3.0                          # Scheitel der Schlaufe
    b0 = L["bead2"][0]
    inner = [(ro + g, z0), (ro + g, b0), (ro + bh + g, b0 + bh), (ro + bh + g, b0 + bh + 0.8),
             (r_top, 0.5 * (zb2 + zm)), (rmo + mbh + g, zm), (rmo + mbh + g, L["bead_m1"][1]),
             (rmo + g, L["bead_m1"][1] + 0.3), (rmo + g, z1)]
    outer = [(r + t, z) for r, z in reversed(inner)]
    outer[0] = (rmo + g + t, z1)
    return revolve_profile(inner + outer)


# ---------------------------------------------------------------------------
# Saettel 37/38, Unterlegplatte 39
# ---------------------------------------------------------------------------
def _y_base():
    return P.TABLE_Y + FO["h"] + SA["shim_n"] * SA["shim_t"]


def sattel_lage():
    """z-Bereich des Stegs und Auflageradius fuer vorn (37) und hinten (38)."""
    return {k: (SA[f"z_{k}"], SA[f"z_{k}"] + SA["web_t"]) for k in ("vorn", "hinten")}


def foot_points():
    return [(sx * SA["feet_x"], sattel_fuss_z(k)) for k in ("vorn", "hinten") for sx in (-1, 1)]


def _xw():
    return SA["feet_x"] + FO["d"] / 2.0 + 0.5


def lug_points():
    """Mitte der Langloecher (x, z) aller Laschen (37 links/rechts, 38 links/rechts)."""
    xc = _xw() - SA["lug_w"] / 2.0
    return [(sx * xc, sattel_lage()[k][0] + SA["base_d"] + SA["lug_l"] / 2.0)
            for k in ("vorn", "hinten") for sx in (-1, 1)]


def _foot_socket_y(m, x, z, y_bottom):
    m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
        (FO["peg_d"] + 0.2) / 2.0, FO["peg_l"] + 1.5, cq.Vector(x, y_bottom - 1, z), cq.Vector(0, 1, 0))))
    for k in range(2):
        m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCone(
            FO["peg_d"] / 2 + 0.4, FO["peg_d"] / 2 - 0.15, 1.7,
            cq.Vector(x, y_bottom + 1.2 + 2.2 * k, z), cq.Vector(0, 1, 0))))
    return m


def sattel(which):
    z0, z1 = sattel_lage()[which]
    zc = 0.5 * (z0 + z1)
    yb = _y_base()
    bt, bd = SA["base_t"], SA["base_d"]
    xw = _xw()
    # Grundplatte, z-Tiefe bd, vom Steg nach hinten (Freiraum vor z 400 bei Sattel 37)
    zb0 = z0
    base = cq.Workplane("XY").box(2 * xw, bt, bd, centered=False).translate((-xw, yb, zb0))
    # Laschen an den Aussenecken, nach hinten ueber die Grundplatte hinaus, mit Langloch
    lw, ll = SA["lug_w"], SA["lug_l"]
    for sx in (-1, 1):
        x0 = xw - lw if sx > 0 else -xw
        lug = (cq.Workplane("XY").box(lw, bt, ll + 1.0, centered=False)
               .translate((x0, yb, zb0 + bd - 1.0)).edges("|Y and >Z").fillet(4.0))
        base = base.union(lug)
    for x, z in lug_points():
        if abs(z - (zb0 + bd + ll / 2.0)) > 1e-6:
            continue
        r_s, h_s = SA["lug_slot_d"] / 2.0, SA["lug_slot_l"] - SA["lug_slot_d"]
        sl = cq.Workplane("XY").box(2 * r_s, bt + 2, h_s).translate((x, yb + bt / 2.0, z))
        for dz in (-h_s / 2.0, h_s / 2.0):
            sl = sl.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(
                r_s, bt + 2, cq.Vector(x, yb - 1, z + dz), cq.Vector(0, 1, 0))))
        base = base.cut(sl)
    # Steg: Trapez von der Grundplatte bis ueber die Auflage
    r_c = r_aussen(zc) + (0.2 if which == "hinten" else 0.0) + SA["clear"]
    a = math.radians(SA["wrap_deg"])
    y_top = -r_c * math.cos(a) + 2.0
    x_top = r_c * math.sin(a) + SA["rim"]
    web = (cq.Workplane("XY").polyline([(-xw, yb), (xw, yb), (x_top, y_top), (-x_top, y_top)]).close()
           .extrude(z1 - z0).translate((0, 0, z0)))
    m = base.union(web)
    # Auflage: Diffusoraussenflaeche + Luft (Kegel bzw. Zylinder)
    db = 0.2 if which == "hinten" else 0.0
    rc0, rc1 = r_aussen(z0 - 1) + db + SA["clear"], r_aussen(z1 + 1) + db + SA["clear"]
    if abs(rc1 - rc0) < 1e-6:
        cut = cq.Workplane("XY").add(cq.Solid.makeCylinder(rc0, z1 - z0 + 2, cq.Vector(0, 0, z0 - 1), cq.Vector(0, 0, 1)))
    else:
        cut = cq.Workplane("XY").add(cq.Solid.makeCone(rc0, rc1, z1 - z0 + 2, cq.Vector(0, 0, z0 - 1), cq.Vector(0, 0, 1)))
    m = m.cut(cut)
    # Schlitze fuer das Halteband an den Enden der Auflage
    sw, sh = SA["slot"]
    for sx in (-1, 1):
        xs = sx * (r_c * math.sin(a) + 3.5)
        ys = -r_c * math.cos(a) - 3.0
        m = m.cut(cq.Workplane("XY").box(sh, sw, z1 - z0 + 2).translate((xs, ys, zc)))
    for sx in (-1, 1):
        m = _foot_socket_y(m, sx * SA["feet_x"], sattel_fuss_z(which), yb)
    return m


def sattel_fuss_z(which):
    """Fuesse mittig unter der Grundplatte (Steg an deren Kante)."""
    z0, z1 = sattel_lage()[which]
    return z0 + SA["base_d"] / 2.0


def unterlegplatte():
    """Scheibe Ø28 x 1 mm unter einem Fuss oder einer Lasche (y = 0 .. shim_t), Loch Ø4,6."""
    d = cq.Workplane("XY").add(cq.Solid.makeCylinder(SA["shim_d"] / 2.0, SA["shim_t"],
                                                     cq.Vector(0, 0, 0), cq.Vector(0, 1, 0)))
    return d.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(SA["shim_hole_d"] / 2.0, SA["shim_t"] + 2,
                                                              cq.Vector(0, -1, 0), cq.Vector(0, 1, 0))))

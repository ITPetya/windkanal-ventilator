"""Kupplung Rev. 4: gemeinsamer Aufbau der Aderkronen (16/17, TPU for AMS
68D) und der Klemmringe (14/15, PETG).

Aderkrone (lokal: z = 0 Flanschflaeche am Gegenflansch, alles in +z):
- Flansch (crown_flange_t): durchgehender Ring bis r = crown_web_r (traegt
  die Dichtung) und 8 Lappen um die Schrauben (Lochkreis 172). Der Flansch
  liegt zwischen Gegenflansch (Diffusor bzw. Einlaufmodul) und Klemmring.
- Bund: Kanalwand mit Bohrung r_bore bis z = tf + ring_h, am Ende der Sitz
  fuer die Gummihaut (r_skin .. r_skin + skin_t, skin_seat_len lang).
- Adern: n_veins Stuecke, je Stamm (axial) + zwei Aeste unter 45 Grad +
  zwei axiale Seitenzweige; Innenflaeche genau auf dem Hautaussenradius,
  aussen buendig mit dem Bund. Geometrie wie im FE-Modell
  (scripts/_haut_fe.vein_polylines), abgewickelt auf r = r_skin + skin_t.
Gedruckt mit dem Flansch auf dem Bett, Adern wachsen nach oben (<= 45 Grad,
stuetzfrei).

Klemmring (lokal: z = 0 Flaeche am Kronenflansch, Ring in +z): Steg r
ring_ri .. ring_web_ro, 8 Augen mit Gewindeeinsaetzen von z = 0.
"""
import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import revolve_profile, bolt_circle_positions, add_base_chamfer
from scripts._haut_fe import vein_polylines

K = P.COUPLING
KA = P.COUPLING_AX
FL = P.FLANGE_DIFFUSOR
FAST = P.FASTENER_M3


def vein_params():
    return dict(trunk_len=K["vein_trunk"], tip_clear=K["vein_tip_clear"],
                branch_deg=K["vein_branch_deg"], twig_frac=K["vein_twig_frac"],
                w=K["vein_w"], h=K["vein_h"])


def _segment(p0, p1, z0, r_mid, w, H):
    """Gerader Steg zwischen zwei Punkten (u, z) der Abwicklung (u auf
    r_skin_o), radial um r_mid zentriert, Breite w, radiale Hoehe H."""
    rs = KA["r_skin_o"]
    pts = []
    for (u, z) in (p0, p1):
        ph = u / rs
        pts.append(cq.Vector(r_mid * math.cos(ph), r_mid * math.sin(ph), z0 + z))
    d = pts[1] - pts[0]
    L = d.Length
    d = d.normalized()
    phm = (p0[0] + p1[0]) / 2.0 / rs
    nr = cq.Vector(math.cos(phm), math.sin(phm), 0.0)
    n = (nr - d * nr.dot(d)).normalized()
    plane = cq.Plane(origin=pts[0], xDir=d, normal=n)
    ext = w / 2.0
    return (cq.Workplane(plane).center(L / 2.0, 0).rect(L + 2 * ext, w)
            .extrude(H / 2.0, both=True))


def veins(z0, phase_deg=0.0):
    rs, ro = KA["r_skin_o"] + K["vein_gap"], K["crown_collar_ro"]
    P_ = 2 * math.pi * KA["r_skin_o"] / K["n_veins"]
    la, _ = vein_polylines(P_, K["free_len"], vein_params())
    r_mid = (rs + ro) / 2.0
    H = (ro - rs) + 2.0
    one = None
    for ln in la:
        for a, b in zip(ln[:-1], ln[1:]):
            s = _segment(a, b, z0, r_mid, K["vein_w"], H)
            one = s if one is None else one.union(s)
    shell = (cq.Workplane("XY").workplane(offset=z0 - 0.01).circle(ro).circle(rs)
             .extrude(K["free_len"] + 2))
    one = one.intersect(shell)
    out = None
    for i in range(K["n_veins"]):
        v = one.rotate((0, 0, 0), (0, 0, 1), phase_deg + 360.0 * i / K["n_veins"])
        out = v if out is None else out.union(v)
    return out


def crown(r_bore, phase_deg=0.0, seal=False, pins=False):
    tf, h, seat = K["crown_flange_t"], K["ring_h"], K["skin_seat_len"]
    z_end = tf + h
    rs_o = KA["r_skin_o"]
    pts = [(r_bore, 0.0), (K["crown_web_r"], 0.0), (K["crown_web_r"], tf),
           (K["crown_collar_ro"], tf), (K["crown_collar_ro"], z_end),
           (rs_o, z_end), (rs_o, z_end - seat), (r_bore, z_end - seat)]
    model = revolve_profile(pts)
    # Lappen um die Schrauben (und die Stifte)
    angs = [360.0 * i / FL["n_bolts"] for i in range(FL["n_bolts"])]
    if pins:
        angs += list(K["pin_deg"])
    lw = K["crown_lobe_w"]
    r_pcd = FL["pcd"] / 2.0
    for a in angs:
        lobe = (cq.Workplane("XY").center(r_pcd, 0).circle(K["crown_flange_r"] - r_pcd)
                .extrude(tf)
                .union(cq.Workplane("XY").center((K["crown_web_r"] - 1 + r_pcd) / 2.0, 0)
                       .rect(r_pcd - K["crown_web_r"] + 2, lw).extrude(tf)))
        model = model.union(lobe.rotate((0, 0, 0), (0, 0, 1), a))
    holes = (cq.Workplane("XY").workplane(offset=-1)
             .pushPoints(bolt_circle_positions(FL["n_bolts"], FL["pcd"]))
             .circle(FAST["clearance_hole_d"] / 2.0).extrude(tf + 2))
    model = model.cut(holes)
    if pins:
        pp = [bolt_circle_positions(1, FL["pcd"], a)[0] for a in K["pin_deg"]]
        model = model.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pp)
                          .circle(K["pin_d"] / 2.0).extrude(tf + 2))
    if seal:      # Rev. 5: Nut 5,5 x 1,5 fuer Schaumstoffband 5 x 3 zum Diffusorflansch
        g0, g1 = P.seal_groove_radii(FL["pcd"], FAST["clearance_hole_d"])
        from scripts import _dichtnut as DN      # Rev. 10 Nachtrag: Dachvariante (Nut liegt beim Druck unten)
        model = model.cut(DN.groove(g0, g1, 0.0, +1, tf, P.SEAL_DACH["aktiv"]))
    if K.get("veins", True):
        model = model.union(veins(z_end, phase_deg), clean=False)   # clean() zerstoert die Adern-Kanten
    return model


def clamp_ring(pins=False):
    h = K["ring_h"]
    model = (cq.Workplane("XY").circle(K["ring_web_ro"]).circle(K["ring_ri"]).extrude(h))
    pts = bolt_circle_positions(FL["n_bolts"], FL["pcd"])
    bosses = cq.Workplane("XY").pushPoints(pts).circle(K["ring_boss_d"] / 2.0).extrude(h)
    model = model.union(bosses)
    model = model.cut(cq.Workplane("XY").pushPoints(pts).circle(FAST["insert_hole_d"] / 2.0)
                      .extrude(FAST["insert_blind_depth"]))
    if pins:      # Stifte Ø3 von der Einlaufseite durch Krone B in den Ring
        pp = [bolt_circle_positions(1, FL["pcd"], a)[0] for a in K["pin_deg"]]
        model = model.union(cq.Workplane("XY").pushPoints(pp).circle(K["ring_boss_d"] / 2.0)
                            .extrude(h))
        model = model.cut(cq.Workplane("XY").pushPoints(pp).circle(K["pin_d"] / 2.0)
                          .extrude(h - 2.0))
    return add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])

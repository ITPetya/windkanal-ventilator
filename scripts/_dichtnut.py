"""Dichtnut fuer Schaumstoff-/Moosgummiband 5 x 3 (params.SEAL), Rev. 10 Nachtrag: stuetzfrei druckbare Variante.

Liegt eine Dichtnut beim Drucken nach unten offen (Nut in der Flaeche auf dem Bett), ist ihre flache Decke eine
Bruecke ueber die ganze Nutbreite (5,5 mm). Variante "Dach" (params.SEAL_DACH, nur fuer die Veroeffentlichung):
senkrechte Wand wall_d, darueber ein 45-Grad-Dach. Reicht die Flanschdicke nicht fuer die Spitze, wird das Dach bei
(Flanschdicke - rest_min) gestutzt; die Bruecke ist dann nur noch so breit wie der Stumpf.

groove(r0, r1, z_face, into, t_flange, roof): Schnittkoerper (Rotationskoerper um z), into = +1/-1 = Richtung ins
Material ab der Flaeche z_face. roof=False liefert genau die bisherige flache Nut.
"""
import math

import cadquery as cq

from params import parameters as P
from scripts._geom_utils import revolve_profile

# Nuten, die beim Drucken nach unten offen liegen (Teil, Lage, Flanschdicke) - alle anderen Dichtnuten oeffnen nach oben
NUTEN = [
    dict(nr=1, teil="Einlaufmodul (vorn, zur Aderkrone B)", unten=True,
         lage="Vorderflansch, Druck mit dem Diffusorflansch auf dem Bett (-Z)"),
    dict(nr=1, teil="Einlaufmodul (hinten, zum Stator-Heckmodul)", unten=False,
         lage="Rueckflansch oben, Nut offen nach oben"),
    dict(nr=16, teil="Aderkrone Diffusor (zum Diffusorflansch)", unten=True,
         lage="Kronenflansch auf dem Bett (-Z)"),
    dict(nr=35, teil="Austrittsdiffusor vorn (Teilungsflansch)", unten=False,
         lage="Teilungsflansch oben (Muffe auf dem Bett), Nut offen nach oben"),
]


def flange_t(nr):
    return {1: P.FLANGE_DIFFUSOR["thickness"], 16: P.COUPLING["crown_flange_t"]}.get(nr)


def profile(t_flange):
    """Querschnitt der Dachnut ab der Flaeche: Liste (x, h) ueber die Nutbreite (x = 0 Nutmitte) und Kennwerte."""
    S, D = P.SEAL, P.SEAL_DACH
    half = S["groove_w"] / 2.0
    wd = D["wall_d"]
    tan = math.tan(math.radians(D["angle_deg"]))
    apex = wd + half * tan
    h_max = t_flange - D["rest_min"]
    top = min(apex, h_max)
    bridge = 0.0 if top >= apex - 1e-9 else 2.0 * (half - (top - wd) / tan)
    return dict(wall_d=wd, apex=apex, top=top, bridge=bridge, half=half, tan=tan, spitz=bridge == 0.0,
                rest=t_flange - top)


def depth_at(x, prof):
    """Nuttiefe (Abstand Flaeche - Decke) bei Abstand x von der Nutmitte."""
    return min(prof["top"], prof["wall_d"] + (prof["half"] - abs(x)) * prof["tan"])


def groove(r0, r1, z_face, into=+1, t_flange=None, roof=False):
    S = P.SEAL
    if not roof:
        z0 = z_face if into > 0 else z_face - S["groove_d"]
        return cq.Workplane("XY").workplane(offset=z0).circle(r1).circle(r0).extrude(S["groove_d"])
    pr = profile(t_flange)
    rc = 0.5 * (r0 + r1)
    e = 0.5                                   # ueber die Flaeche hinaus (sauberer Schnitt)
    pts_h = [(r0, -e), (r1, -e), (r1, pr["wall_d"])]
    if pr["spitz"]:
        pts_h.append((rc, pr["apex"]))
    else:
        hb = pr["bridge"] / 2.0
        pts_h += [(rc + hb, pr["top"]), (rc - hb, pr["top"])]
    pts_h.append((r0, pr["wall_d"]))
    return revolve_profile([(r, z_face + into * h) for r, h in pts_h])


def dichtwirkung(t_flange, roof=True, offset=0.25, n=401):
    """Verpressung des Bands 5 x 3 ueber seine Breite (Gegenflansch eben, Flansche liegen satt an).
    offset: Band seitlich aus der Nutmitte verschoben (unguenstig). Liefert Kennwerte je Bandseite."""
    S, D = P.SEAL, P.SEAL_DACH
    bw, bh = S["tape"]
    pr = profile(t_flange) if roof else None
    xs = [-bw / 2 + bw * i / (n - 1) + offset for i in range(n)]
    dx = bw / (n - 1)
    c = []
    for x in xs:
        h = depth_at(x, pr) if roof else S["groove_d"]
        c.append(max(0.0, (bh - h) / bh))
    left = [ci for x, ci in zip(xs, c) if x < offset]
    right = [ci for x, ci in zip(xs, c) if x >= offset]
    w_l = sum(dx for ci in left if ci >= D["c_min"])
    w_r = sum(dx for ci in right if ci >= D["c_min"])
    area = (S["groove_w"] * pr["wall_d"] + (S["groove_w"] / 2) ** 2 * pr["tan"]
            - (0 if pr["spitz"] else (pr["bridge"] / 2) ** 2 * pr["tan"])) if roof else S["groove_w"] * S["groove_d"]
    if roof and not pr["spitz"]:
        area = S["groove_w"] * pr["wall_d"] + (pr["top"] - pr["wall_d"]) * (S["groove_w"] + pr["bridge"]) / 2.0
    ok = max(c) <= D["c_max"] + 1e-9 and min(w_l, w_r) >= D["w_ring_min"] - 1e-9
    return dict(c_max=max(c), c_mitte=c[n // 2], w_ring=(w_l, w_r), area=area, ok=ok, prof=pr)

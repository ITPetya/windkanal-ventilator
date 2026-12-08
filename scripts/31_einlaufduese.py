"""Einlaufduese (Rev. 5, Teil des abnehmbaren Einlaufschutzes): fuer den
Betrieb ohne Kanal statt der Kupplung (Aderkrone B + Klemmring B) an den
Vorderflansch des Einlaufmoduls geschraubt - 8 x M3 von hinten durch den
Einlaufflansch in Gewindeeinsaetze der Duese, 2 Zylinderstifte Ø3 wie bei
der Kupplung. Die Dichtnut des Einlaufmoduls dichtet auch hier.

Innenkontur Viertelellipse (radial lip_a, axial nozzle_len) von
r = r_einlauf_entry tangential bis zur Stirn; vorn ein Stirnring mit
6 Einsaetzen fuer das Einlaufgitter (Teil 32). Aussen ein 45-Grad-Kegel.
Druck: Flansch unten, die Duese oeffnet sich nach oben - stuetzfrei.

Koordinaten: z = 0 = Flanschflaeche am Einlaufmodul, Duese in +z
(in der Baugruppe gespiegelt: stromauf). FDM/PETG."""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    revolve_profile, bolt_circle_positions, add_base_chamfer, export_part, find_part, part_filename_stem,
)

E = P.EINLAUFSCHUTZ
FL = P.FLANGE_DIFFUSOR
K = P.COUPLING
FAST = P.FASTENER_M3


def inner_r(u, cad=True):
    """Innenradius der Duese in der Hoehe u ueber der Flanschflaeche; cad=True
    mit Schrumpfkompensation (Rev. 5 Nachtrag), sonst Nennmass."""
    L, a = E["nozzle_len"], E["lip_a"]
    x = min(1.0, u / L)
    r = K["r_einlauf_entry"] + a * (1.0 - math.sqrt(max(0.0, 1.0 - x * x)))
    return P.bore_r_cad(r) if cad else r


def build():
    L, tf = E["nozzle_len"], E["flange_t"]
    r_top_o = E["frame_ro"]
    rfo = FL["outer_d"] / 2.0
    # Aussenkegel 45 Grad: r = r_top_o - (L - u)
    u_c = max(tf, L - (r_top_o - rfo))          # Kegel trifft den Flansch-Aussenradius
    r_c = r_top_o - (L - tf)
    n = 24
    inner = [(inner_r(L * i / n), L * i / n) for i in range(n + 1)]
    pts = [(r_top_o, L)] + [(P.bore_r_cad(E["r"]), L)] + [p for p in inner[::-1][1:]] + [(rfo, 0.0), (rfo, tf), (r_c, tf)]
    model = revolve_profile(pts)
    # Gewindeeinsaetze von der Flanschseite (Schrauben durch den Einlaufflansch)
    model = model.cut(cq.Workplane("XY").workplane(offset=-0.01)
                      .pushPoints(bolt_circle_positions(FL["n_bolts"], FL["pcd"]))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    pp = [bolt_circle_positions(1, FL["pcd"], a)[0] for a in K["pin_deg"]]
    model = model.cut(cq.Workplane("XY").workplane(offset=-0.01).pushPoints(pp)
                      .circle(K["pin_d"] / 2.0).extrude(5.0))
    # Gewindeeinsaetze in der Stirn fuer das Gitter
    model = model.cut(cq.Workplane("XY").workplane(offset=L - FAST["insert_blind_depth"])
                      .pushPoints(bolt_circle_positions(E["grid_bolts"], E["grid_pcd"], 30.0))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"] + 0.1))
    return add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Einlaufduese BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    part = find_part(P.PARTS, "Einlaufduese")
    export_part(solid, "out/parts", part_filename_stem(part))

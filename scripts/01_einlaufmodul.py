"""Einlaufmodul (Rev. 2): Diffusorflansch, Containment-Zylinder, Rueckflansch
mit Zentrierbund zum Stator-Heckmodul. FDM/PETG, stehend gedruckt
(Diffusorflansch unten, Achse = Z).

Rev. 2: der gesamte Koerper ist EIN Rotationsprofil (exakte Zylinder-/
Kegelflaechen) mit gleichmaessiger Wand 4 mm statt des massiven
Loft-Uebergangs (Rev. 1: 558 g). Unter dem Rueckflansch ein 45-Grad-
Stuetzkegel (stuetzfrei druckbar, Material fuer die Gewindeeinsaetze und
zugleich obere Anschlagschulter des Containment-Blechs); die untere
Schulter hat eine 45-Grad-Unterseite. Die Aussenflaeche im Containment-
Bereich bleibt ein glatter Zylinder ohne Formelemente.

Rev. 3 (Schwingungsentkopplung): der Vorderflansch traegt Kupplungsring B
(Teil 15) statt des Diffusors. 8 Durchgangsbohrungen M3 (Schrauben von
hinten in die Einsaetze des Rings) und 2 Stiftbohrungen Ø3 (Zentrierung).
Der Eintritt ist r = 75,65 (4 mm zylindrisch), dann verengt er sich mit
einem flachen Kegel auf Ø150 (Stufe Ring B -> Einlauf 0,2 mm nach aussen).
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    revolve_profile, bolt_circle_positions, add_base_chamfer, export_part,
    find_part, part_filename_stem,
)

FL = P.FLANGE_DIFFUSOR
MF = P.MODULE_FLANGE
C = P.CONTAINMENT
A = P.AXIAL
FAST = P.FASTENER_M3


def build():
    ri = P.bore_r_cad(P.DUCT_ID / 2.0)          # Rev. 5 Nachtrag: Schrumpfkompensation
    rc = P.CONTAINMENT_BLANK["od_casing"] / 2.0         # 79 mm
    rs = rc + C["shoulder_height"]
    rfo = MF["outer_d"] / 2.0
    cs, ce = A["containment_start"], A["containment_end"]
    rf = A["einlauf_rear_face"] - MF["thickness"]        # Rueckflansch-Beginn
    cone0 = rf - (rfo - rc)                              # 45-Grad-Stuetzkegel
    assert cone0 >= ce - 1e-6, "Stuetzkegel ragt in den Containment-Bereich"
    zs = A["einlauf_rear_face"] + MF["spigot_depth"]
    K = P.COUPLING
    r_entry = P.bore_r_cad(K["r_einlauf_entry"])
    pts = [
        (r_entry, 0.0), (FL["outer_d"] / 2.0, 0.0), (FL["outer_d"] / 2.0, FL["thickness"]),
        (rc, FL["thickness"]),
        (rc, cs - C["shoulder_height"] - C["shoulder_width"]),
        (rs, cs - C["shoulder_width"]), (rs, cs), (rc, cs),
        (rc, cone0), (rfo, rf), (rfo, A["einlauf_rear_face"]),
        (MF["spigot_d"] / 2.0, A["einlauf_rear_face"]), (MF["spigot_d"] / 2.0, zs), (ri, zs),
        (ri, K["einlauf_taper_end"]), (r_entry, K["einlauf_land"]),
    ]
    assert K["einlauf_taper_end"] < A["containment_start"]
    model = revolve_profile(pts)

    # Rev. 5: Dichtnuten 5,5 x 1,5 fuer Schaumstoffband 5 x 3 (params.SEAL):
    # vorn zur Aderkrone B, hinten zum Stator-Heckmodul (neben dem Zentrierbund)
    SE = P.SEAL
    g0, g1 = P.seal_groove_radii(FL["pcd"], FAST["clearance_hole_d"])
    # Rev. 10 Nachtrag: vorn liegt die Nut beim Druck unten -> Dachvariante nur mit P.SEAL_DACH["aktiv"]
    from scripts import _dichtnut as DN
    model = model.cut(DN.groove(g0, g1, 0.0, +1, FL["thickness"], P.SEAL_DACH["aktiv"]))
    h0, h1 = P.seal_groove_radii(MF["pcd"], FAST["insert_hole_d"])
    model = model.cut(cq.Workplane("XY").workplane(offset=A["einlauf_rear_face"] - SE["groove_d"])
                      .circle(h1).circle(max(h0, MF["spigot_d"] / 2.0)).extrude(SE["groove_d"]))

    # Vorderflansch: Durchgangsbohrungen (Schrauben von hinten in Ring B) + 2 Stifte Ø3;
    # Rueckflansch: Gewindeeinsaetze von hinten
    c1 = (cq.Workplane("XY").workplane(offset=-1)
          .pushPoints(bolt_circle_positions(FL["n_bolts"], FL["pcd"]))
          .circle(FAST["clearance_hole_d"] / 2.0).extrude(FL["thickness"] + 2))
    pp = [bolt_circle_positions(1, FL["pcd"], a)[0] for a in K["pin_deg"]]
    c1 = c1.union(cq.Workplane("XY").workplane(offset=-1).pushPoints(pp)
                  .circle(K["pin_d"] / 2.0).extrude(FL["thickness"] + 2))
    c2 = (cq.Workplane("XY").workplane(offset=A["einlauf_rear_face"] - FAST["insert_blind_depth"])
          .pushPoints(bolt_circle_positions(MF["n_bolts"], MF["pcd"]))
          .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    model = model.cut(c1).cut(c2)
    return add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Einlaufmodul BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Einlaufmodul")
    export_part(solid, "out/parts", part_filename_stem(part))

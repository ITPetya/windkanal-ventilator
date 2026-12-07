"""Schutzgitter fuer den Auslass: konzentrische Ringe mit Maschenweite
<= GRILLE_MOUNT.max_opening (Fingerschutz, ANNAHME nach ISO 13857),
wenige radiale Speichen fuer Steifigkeit (die Speichen-Zwischenraeume
muessen die Fingerschutzgrenze nicht einhalten, da der begrenzende
Spalt in jeder Richtung der radiale Ringabstand ist). FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    flange_disk, bolt_circle_positions, add_base_chamfer, export_part,
    find_part, part_filename_stem,
)

GM = P.GRILLE_MOUNT
FAST = P.FASTENER_M3
RING_W = 1.6          # mm, radiale Ringbreite (Vielfaches 0.4)
N_SPOKES = 6
SPOKE_W = 1.6


def ring_radii(bore_r, opening, ring_w):
    """Ringmittenradien, so dass der (kreisrunde) Mittenhohlraum einen
    Durchmesser <= `opening` hat und jeder radiale Zwischenraum zwischen
    benachbarten Ringen (lichte Weite, kein Durchmesser) <= `opening`
    bleibt - beides nach dem Fingerschutz-Kriterium (ANNAHME, ISO 13857)."""
    rs = [opening / 2.0 + ring_w / 2.0]
    while rs[-1] + opening + ring_w < bore_r - ring_w / 2.0:
        rs.append(rs[-1] + opening + ring_w)
    rs.append(bore_r - ring_w / 2.0)
    return rs


def build():
    bore_r = P.DUCT_ID / 2.0
    thickness = GM["thickness"]

    model = flange_disk(GM["outer_d"], P.DUCT_ID, thickness,
                         GM["n_bolts"], GM["pcd"], FAST["clearance_hole_d"], origin_z=0.0)

    rings = ring_radii(bore_r, GM["max_opening"], RING_W)
    for r in rings:
        ann = (cq.Workplane("XY")
               .circle(r + RING_W / 2.0).circle(max(r - RING_W / 2.0, 0.1))
               .extrude(thickness))
        model = model.union(ann)

    for i in range(N_SPOKES):
        angle = 360.0 * i / N_SPOKES
        spoke = (cq.Workplane("XY")
                 .transformed(rotate=(0, 0, angle))
                 .center(bore_r / 2.0, 0)
                 .box(bore_r, SPOKE_W, thickness, centered=(True, True, False)))
        model = model.union(spoke)

    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Schutzgitter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    print("Ringradien:", [round(r, 1) for r in ring_radii(P.DUCT_ID / 2.0, GM['max_opening'], RING_W)])
    part = find_part(P.PARTS, "Schutzgitter")
    export_part(solid, "out/parts", part_filename_stem(part))

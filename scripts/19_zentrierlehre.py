"""Zentrierlehre (PETG, Montagehilfsmittel, nicht eingebaut): gestufter
Ring, der beim Anschrauben von Aderkrone A (Rev. 4) gleichzeitig im
Diffusoraustritt (Ø149,9) und in der Bohrung der Krone (Ø150,3) sitzt.
Damit liegt die Krone auf 0,05 mm konzentrisch zum Diffusor und die Stufe
Diffusor -> Krone A bleibt 0,1-0,3 mm nach aussen. Nach dem Anziehen
stromab herausziehen (Griffsteg). Gedruckt mit dem Griffsteg unten.

Koordinaten: z = 0 Griffseite (in Krone A), z = 35 Diffusorende."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import tube, export_part, find_part, part_filename_stem

K = P.COUPLING
WALL = 2.4


def build():
    # Aussendurchmesser (Welle): passt in die gedruckte Krone A (Nennmass, die
    # CAD-Bohrung ist um FDM_BORE_COMP vorgehalten) und in den Diffusor (Kaufteil).
    d_ring = 2 * K["r_crown_a"] - 0.1 + P.FDM_SHAFT_COMP
    d_dif = 2 * K["r_diffusor"] - 0.1 + P.FDM_SHAFT_COMP
    model = tube(d_ring, d_ring - 2 * WALL, 8.0).union(tube(d_dif, d_dif - 2 * WALL, 15.0, origin_z=8.0))
    bar = cq.Workplane("XY").box(d_ring - 2 * WALL + 1.0, 12.0, 5.0, centered=(True, True, False))
    return model.union(bar)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Zentrierlehre BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Zentrierlehre")))

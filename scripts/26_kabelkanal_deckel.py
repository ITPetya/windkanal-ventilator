"""Kabelkanal-Deckel (PETG, 3 Stueck): Clip-Deckel; die Schenkel rasten
unter dem Wulst des Kanals ein (werkzeuglos abnehmbar). Koordinaten wie
Teil 25 (Deckel liegt auf y = H). Gedruckt mit der Oberseite auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

W, H = P.DUCT["w"], P.DUCT["h"]
L = P.DUCT["len"]
T = 1.2
BEAD = 0.8
CL = 0.15


def build():
    wo = W + 2 * (BEAD + CL + T)
    m = cq.Workplane("XY").box(L, T, wo, centered=False).translate((0, H, -wo / 2.0))
    for sz in (-1, 1):
        z_in = sz * (W / 2.0 + BEAD + CL)
        leg = cq.Workplane("XY").box(L, 4.6, T, centered=False).translate(
            (0, H - 4.6 + T, z_in if sz > 0 else z_in - T))
        hook = cq.Workplane("XY").box(L, 0.8, BEAD + CL, centered=False).translate(
            (0, H - 4.0, (W / 2.0) if sz > 0 else -(W / 2.0) - BEAD - CL))
        m = m.union(leg).union(hook)
    return m


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Kabelkanal_Deckel BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kabelkanal_Deckel")))

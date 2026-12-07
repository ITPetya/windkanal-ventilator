"""Kupplungsring B (Ventilatorseite, PETG): sitzt an der Stirn des
Einlaufmoduls; 8x M3 x 14 von hinten durch den Einlauf-Vorderflansch in die
Gewindeeinsaetze dieses Rings, Zentrierung mit 2 Zylinderstiften Ø3.
Bohrung r = 75,45 (+0,15 mm gegen das Gummiband, -0,20 mm gegen den
Einlauf-Eintritt). Lokale Koordinaten siehe scripts/_kupplung.py (STL
liegt so, wie gedruckt wird: Stirnflaeche unten)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._kupplung import ring
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return ring(P.COUPLING["r_ring_b"], P.COUPLING["flange_t_b"], pins=True)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Kupplungsring_Ventilator BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kupplungsring_Ventilator")))

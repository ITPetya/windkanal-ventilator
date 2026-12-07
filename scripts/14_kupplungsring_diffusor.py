"""Kupplungsring A (Diffusorseite, PETG): wird mit 8x M3 von der
Diffusorseite in seine Gewindeeinsaetze geschraubt (Bohrbild wie der
Diffusorflansch, Lochkreis 172). Bohrung r = 75,2 (+0,2 mm gegen den
Diffusor, Stufe nur nach aussen). Zwei Belueftungskanaele Ø1,2 verbinden
den Raum zwischen Gummiband und Faltenbalg mit dem Kanal (Band drucklos).
Zentrierung beim Anschrauben mit der Zentrierlehre (Teil 19).
Lokale Koordinaten siehe scripts/_kupplung.py."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._kupplung import ring
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return ring(P.COUPLING["r_ring_a"], P.COUPLING["flange_t_a"], vents=True)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Kupplungsring_Diffusor BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kupplungsring_Diffusor")))

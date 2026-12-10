"""Austrittsdiffusor hinten (PETG, Rev. 7): Teilungsflansch mit Zentriertasche
(45-Grad-Decke), Kegel 2 theta = 12 Grad bis Ø220, Bohrung +0,2 mm gegen 35
(Stufe nur nach aussen), Austrittskragen als Versteifung.
Koordinaten = Baugruppe. Gedruckt mit dem Flansch auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _austritt as AU
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return AU.diffusor_hinten()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Austrittsdiffusor hinten BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Austrittsdiffusor_hinten")))

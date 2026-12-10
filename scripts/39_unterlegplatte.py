"""Unterlegplatte (PETG, Rev. 7): Scheibe Ø28 x 1,0 mm unter den Fuessen der
Diffusorsaettel. Normal 3 je Fuss (Achse 169 mm), 0 bis 6 fuer +-3 mm
(Ausgleich der Einfederung des Ventilators). 24 Stueck. Liegend gedruckt."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _austritt as AU
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return AU.unterlegplatte()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Unterlegplatte BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Unterlegplatte")))

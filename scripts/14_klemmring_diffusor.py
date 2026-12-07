"""Klemmring A (Diffusorseite, PETG, 8 mm hoch): klemmt den Flansch der
Aderkrone A (16) gegen den Diffusorflansch. 8x M3 x 14 von der Diffusorseite
durch Diffusor- und Kronenflansch in die Gewindeeinsaetze. Gedruckt flach.
Lokale Koordinaten siehe scripts/_kupplung.py."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._kupplung import clamp_ring
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return clamp_ring()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Klemmring_Diffusor BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Koerper {len(solid.solids().vals())}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Klemmring_Diffusor")))

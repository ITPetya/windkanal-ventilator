"""Klemmring B (Ventilatorseite, PETG, 8 mm hoch): klemmt den Flansch der
Aderkrone B (17) gegen den Vorderflansch des Einlaufmoduls. 8x M3 x 14 von
hinten durch Einlauf- und Kronenflansch in die Einsaetze; 2 Zylinderstifte
Ø3 zentrieren Einlauf, Krone B und Ring B. Gedruckt flach."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._kupplung import clamp_ring
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return clamp_ring(pins=True)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Klemmring_Ventilator BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Koerper {len(solid.solids().vals())}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Klemmring_Ventilator")))

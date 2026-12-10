"""Diffusorsattel hinten (PETG, Rev. 7): wie 37, kegelige Auflage auf Teil 36
bei z = 600 (hinter dem Schwerpunkt des Diffusors, der Austritt darf ueber
die Tischkante ragen). Der Kegel im Bogen ist der Anschlag nach vorn.
Laschen mit Langloch Ø4,5 nach hinten. Koordinaten = Baugruppe. Grundplatte
auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _austritt as AU
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return AU.sattel("hinten")


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Diffusorsattel hinten BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Diffusorsattel_hinten")))

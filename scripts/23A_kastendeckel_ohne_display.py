"""Kastendeckel ohne Display (PETG, Rev. 13, 20.12.2026): wie 23, aber ohne
Displayfeld (geschlossene Platte, volle Rippen). Fuer den Betrieb ueber die
Weboberflaeche, solange das Display nicht verbaut ist. Gleiche 7 Schrauben M3,
Kabelkanaele und Luefterschlitze wie 23. Gedruckt mit der Oberseite auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.lid(display=False)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Kastendeckel ohne Display BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kastendeckel_ohne_Display")))

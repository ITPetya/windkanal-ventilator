"""Pruefteil C14 duenn (PETG, 17.12.2026): wie Pruefteil 30, aber mit den
Wanddicken 0,8 / 1,0 / 1,2 mm (1/2/3 Punkte). In Pruefteil 30 (1,5 / 2,0 / 2,5)
rastete der Einbaustecker in keinem Feld. Das passende Feld wird INLET["panel_t"]
fuer den Steuerkasten 22. Gedruckt flach."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.c14_test(P.INLET["test_t_b"])


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefteil_C14_duenn BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Pruefteil_C14_duenn")))

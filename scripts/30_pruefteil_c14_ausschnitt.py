"""Pruefteil C14-Ausschnitt (PETG): Platte mit dem Ausschnitt des
Kaltgeraete-Einbausteckers (47,2 x 27,5 + 0,2 mm) in den Wanddicken
1,5 / 2,0 / 2,5 mm (1/2/3 Punkte). Vor dem Druck der rechten Wanne
pruefen, in welcher Dicke die Rastnasen sicher greifen, und
INLET["panel_t"] setzen. Gedruckt flach."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.c14_test()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefteil_C14_Ausschnitt BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Pruefteil_C14_Ausschnitt")))

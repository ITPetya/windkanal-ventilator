"""06A Statorstueck (Rev. 11): Vorderflansch, Mantel, 13 Leitschaufeln, vorderer Nabenteil mit Motorsitz. Druck: Trennebene auf dem Bett (-z nach oben).

Geometrie: scripts/_stator_heck.py. Koordinaten wie das bisherige Stator-Heckmodul (z = 0 Stirn zum Einlaufmodul).
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _stator_heck as SH
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SH.build_a()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Statorstueck BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    part = find_part(P.PARTS, "Statorstueck")
    export_part(solid, "out/parts", part_filename_stem(part))

"""Aderkrone B (TPU for AMS 68D, Ventilatorseite): wie Krone A, Bohrung
r = 75,45 (+0,15 gegen die Haut), Stiftbohrungen, Adern um eine halbe
Teilung versetzt (greifen zwischen die Adern von A, ohne Beruehrung). In
der Baugruppe an der Einlaufstirn gespiegelt (Adern zeigen stromauf)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._kupplung import crown
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return crown(P.bore_r_cad(P.COUPLING['r_crown_b']), 180.0 / P.COUPLING['n_veins'], pins=True)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Aderkrone_Ventilator BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Koerper {len(solid.solids().vals())}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Aderkrone_Ventilator")))

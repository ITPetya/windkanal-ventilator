"""Beruehrungsschutz 230 V (PETG, IP2X): Haube ueber Rueckseite des
Einbausteckers und Netzteilklemmen 1-3 (L, N, FG). Die Vorderwand sitzt
in der Barriere zwischen Klemme 3 und 4: 230 V und SELV liegen getrennt.
Schlitze 3 mm (fingersicher). Zwei Laschen, M3 + Mutter unter dem Boden.
Koordinaten = Baugruppe. Gedruckt mit der Oberseite auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.hood()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Beruehrungsschutz_230V BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Beruehrungsschutz_230V")))

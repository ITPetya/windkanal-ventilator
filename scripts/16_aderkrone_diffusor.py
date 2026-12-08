"""Aderkrone A (TPU for AMS 68D, Diffusorseite): Flansch mit Dichtnut zum
Diffusor, Bund (Kanalwand r = 75,2, +0,2 mm gegen den Diffusor) mit dem
Klebesitz der Gummihaut, 10 verzweigte Adern, die die Haut gegen den
Unterdruck halten. Zentrierung beim Anschrauben mit der Zentrierlehre (19).
Gedruckt mit dem Flansch auf dem Bett, ohne Stuetzen."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._kupplung import crown
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return crown(P.bore_r_cad(P.COUPLING['r_crown_a']), 0.0, seal=True)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Aderkrone_Diffusor BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Koerper {len(solid.solids().vals())}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Aderkrone_Diffusor")))

"""Sockeldeckel (PETG): abnehmbar, 4 mm mit Rippengitter 10 mm darunter,
traegt die vier Daempferelemente (M5-Einsaetze ueber den Rippen bei
x = +-45). 11 Schrauben M3 in Einsaetze der Wannen und der
Anschlussplatte. Schlitze ueber dem Netzteilluefter (Ansaugung) und an der
Hinterkante (Abluft). Am Deckel haengt keine Leitung.
Koordinaten = Baugruppe. Gedruckt mit der Oberseite auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.lid()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Sockeldeckel BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Sockeldeckel")))

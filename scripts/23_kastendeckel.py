"""Kastendeckel (PETG, Rev. 5): abnehmbar, 7 Schrauben M3 in Einsaetze der
Wandbloecke. Rippen 17 x 2 mm im Raster 60 mm darunter, Schlitze 3 mm ueber dem
Netzteilluefter, Hinweis "230 V" als Aufkleber. Oben zwei Kabelkanaele
(Ventilatorleitungen zur Rueckwand).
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
    print(f"Kastendeckel BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kastendeckel")))

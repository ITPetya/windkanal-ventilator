"""Fuss (TPU for AMS 68D, 16 Stueck: 4 Fussplatte, 4 Steuerkasten, 4 Not-Aus-Platte, 4 Diffusorsaettel): Ø24 x 3 mm,
Kontaktflaeche mit Kreuzrillen (1 x 0,6 mm), Zapfen Ø10 mit Widerhaken.
Aufgabe: Standsicherheit und Rutschfestigkeit - KEINE Schwingungsdaempfung
(das leisten die Daempferelemente 18).
Koordinaten: Kontaktflaeche y = 0. Gedruckt mit der Kontaktflaeche auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem



def build():
    return SK.foot()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Fuss BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Fuss")))

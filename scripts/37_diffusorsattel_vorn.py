"""Diffusorsattel vorn (PETG, Rev. 7): traegt den Austrittsdiffusor am geraden
Stueck. Grundplatte mit 2 Fusssockeln (Fuss 29) bei x = +-112 und Flaeche fuer
eine Schraubzwinge am Tisch, Steg mit Auflage +-60 Grad (0,3 mm Luft) und
Schlitzen fuer ein Halteband. Hoehe mit 3 Unterlegplatten (39) unter jedem
Fuss = Achse 169 mm, 0 bis 6 Platten = +-3 mm. Koordinaten = Baugruppe.
Gedruckt mit der Grundplatte auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _austritt as AU
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return AU.sattel("vorn")


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Diffusorsattel vorn BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Diffusorsattel_vorn")))

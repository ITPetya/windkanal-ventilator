"""Sockel rechts (PETG): rechte Haelfte der Elektronikwanne (x > split_x)
mit dem 230-V-Bereich: C14-Ausschnitt hochkant in der Rueckwand (Wand
lokal auf INLET["panel_t"] abgedueunnt), Laschenbohrungen der Haube 28;
Gang fuer Netzteil-Ausgang und DC/DC-Zuleitung, Steuerraum mit Abstands-
haltern der Lochrasterplatine, USB-Oeffnung in der Vorderwand, Kabelbinder-
Bruecken. Koordinaten = Baugruppe. Gedruckt mit dem Boden auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.tub_half(1)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Sockel_Rechts BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Sockel_Rechts")))

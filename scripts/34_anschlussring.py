"""Anschlussring (PETG, Rev. 7): sitzt hinter dem unveraenderten Schutzgitter
09 und wird mit dessen 6 Schrauben mitverschraubt (M3 x 12 statt M3 x 8,
Einschraubtiefe 5,0 statt 4,0 mm im Gewindeeinsatz 5,7 mm). Stutzen innen
Ø155,2 (0,5 mm Luft zum Gitterrahmen), aussen Ø158,4, mit zwei Wuelsten und
einer Klemmzone fuer die Silikonmanschette. Die Muffe des Austrittsdiffusors
(35) greift beruehrungsfrei darueber (3 mm radial). Leicht (ca. 65 g), sitzt
auf den Daempfern. Koordinaten = Baugruppe. Gedruckt mit dem Flansch auf dem
Bett, Wuelste mit 45-Grad-Flanken."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _austritt as AU
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return AU.anschlussring()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Anschlussring BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Anschlussring")))

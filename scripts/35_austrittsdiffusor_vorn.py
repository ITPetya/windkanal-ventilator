"""Austrittsdiffusor vorn (PETG, Rev. 7, A1 der Messeinrichtung): Muffe Ø164,4
innen (3 mm Luft um den Stutzen des Anschlussrings 34, nie Beruehrung), mit
Klemmzone fuer die Manschette; 45-Grad-Schulter auf Ø161, gerades Stueck
60 mm, Kegel 2 theta = 12 Grad bis zur Teilung. Teilungsflansch mit 6
Gewindeeinsaetzen M3, Dichtnut 5,5 x 1,5 und Zentrierbund (Wand laeuft 3 mm
in die Tasche von 36). Koordinaten = Baugruppe. Gedruckt mit der Muffe auf
dem Bett, Flansch oben auf einem 45-Grad-Stuetzkegel."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _austritt as AU
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return AU.diffusor_vorn()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Austrittsdiffusor vorn BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Austrittsdiffusor_vorn")))

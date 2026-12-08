"""Fussplatte (PETG, Rev. 5): flache Platte unter dem Ventilator, traegt die
vier Daempferelemente (je 1 Einsatz M3 von oben). An der Bedienseite ein
Randbalken mit der Schiene (Parallelogramm 45 Grad) und dem Rastnocken fuer
den Steuerkasten - die Verbindung liegt unterhalb der Daempfer. Mittelfenster
zur Erleichterung, 4 TPU-Fuesse (29) eingesteckt.
Koordinaten = Baugruppe (Geometrie: scripts/_sockel.py). Gedruckt mit der
Unterseite auf dem Bett, stuetzfrei."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem



def build():
    return SK.fussplatte()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Fussplatte BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Fussplatte")))

"""Not-Aus-Platte (PETG, Rev. 6): traegt den Not-Aus-Zwischenstecker fest am
Geraet, neben dem Steuerkasten an der Bedienseite (+x). Der Not-Aus liegt
oben flach auf (Pilz nach oben), ist mit 2 x M3 Senkkopf von unten
verschraubt und wird vom umlaufenden Rand seitlich gefasst (Spiel 0,5 mm):
Druecken auf den Pilz geht ueber den Rand in die Platte, nicht ueber die
Schrauben. Die Platte steht auf 4 Fuessen (29) und ist ueber eine Schiene
(Profil wie Fussplatte, Rastnocken) in den Nutblock hinten an der
Bedienseite des Kastens geschoben: von hinten nach vorn aufschieben, bis der
Rastarm schnappt; loesen ueber die Griffmulde in der Kastenrueckwand.
Kabelbinder-Bruecken an beiden Stirnseiten halten Zuleitung und
Kaltgeraetekabel (Zugentlastung, kein Kabel ueber die Bedienseite).
Koordinaten = Baugruppe. Gedruckt mit der Unterseite auf dem Bett
(Senkungen 90 Grad und Schienenunterseite 45 Grad stuetzfrei)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.notaus_platte()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Not-Aus-Platte BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume() / 1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Notaus_Platte")))

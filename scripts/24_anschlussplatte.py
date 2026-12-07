"""Anschlussplatte (PETG): fester Teil der Sockeloberseite rechts (x 70 .. 132)
mit XT60-Einbaubuchse (Motor), GX12-Buchse (Signal) und Ausbrechscheibe
GX16 (Reserve Stufe 2, Sensoren), Steg mit Auflage und Einsaetzen fuer
den Deckel, Bohrungen fuer den Kabelkanal Sockel -> Ventilator. Bleibt
beim Abnehmen des Deckels montiert (keine losen Leitungen).
Koordinaten = Baugruppe. Gedruckt mit der Oberseite auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.plate()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Anschlussplatte BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Anschlussplatte")))

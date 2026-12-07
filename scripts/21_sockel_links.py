"""Sockel links (PETG): linke Haelfte der Elektronikwanne (x < split_x),
Teilung wegen des Druckraums (Sockel 264 x 230 mm > 236 mm). Netzteilraum
mit Bodenschlitzen (Zuluft) vor und hinter dem Netzteil, Rueckwand oben
Schlitze (Abluft), Steuerraum vorn mit Reserve Stufe 2 (INA226-Mulde,
Shunt-Augen fuer M4-Einsaetze), DC/DC-Mulde, Fussaufnahmen, Einsatzbloecke
fuer die Deckelschrauben, Teilungsflansche (M3 + Mutter).
Koordinaten = Baugruppe (geometrie: scripts/_sockel.py). Gedruckt mit dem
Boden auf dem Bett, ohne Stuetzen (Trennwand-Durchfuehrung als Bogen)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.tub_half(-1)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Sockel_Links BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Sockel_Links")))

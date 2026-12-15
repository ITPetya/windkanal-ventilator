"""03 Laufrad (Rev. 11): Nabe und 9 Rotorschaufeln als EIN SLS-Teil (PA12). Ersetzt Nabe 03 (Rev. 2-10) und
Schaufel 04 (entfaellt).

Grund: Pruefstueck 13 (SLS PA12) zeigte im Schwalbenschwanz trichterfoermiges Spiel (0,10-0,18 mm am geschlossenen,
0,33-0,40 mm am offenen Ende) und Nutlippen, die schon unter Handkraft 1,2-1,3 mm nachgeben - weniger als die
Fliehkraft je Schaufel; das Spitzenspiel 0,75 mm waere aufgebraucht (Bericht 24, Klaerungsliste D2).

Geometrie: scripts/_laufrad.py (Schaufelblatt wie bisher 04, Wurzelkehle r 2 mm, Nabe mit 9 Erleichterungstaschen
nach hinten offen, Anschluss Rotoradapter 05 und Spinner 02 unveraendert). Nachweise: scripts/_laufrad_rechnung.py.
Koordinaten: z = 0 Nabenvorderseite, Stroemung +Z, Schaufel 1 auf +X.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _laufrad as L
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return L.build()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Laufrad BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}, "
          f"Koerper {len(solid.val().Solids())}")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.LAUFRAD["bbox_sls_max"], "SLS-Bauraum (Fertiger) ueberschritten"
    part = find_part(P.PARTS, "Laufrad")
    export_part(solid, "out/parts", part_filename_stem(part))

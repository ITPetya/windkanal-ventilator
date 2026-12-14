"""Steuerkasten 24 V (Variante Plug and Play, Rev. 9, PETG, ein Druckteil 236 x 238 x 80 mm).

Wie Teil 22, aber fuer ein externes 24-V-Tischnetzteil (Mean Well GST280A24-C6P):
kein Netzteil LRS im Kasten, kein C14, kein Beruehrungsschutz 28, keine 230 V im Geraet.
In der Rueckwand an der Stelle des C14 der Einbau-Stecker Molex Mini-Fit Jr. 39-01-2066
fuer den Ausgangsstecker des Tischnetzteils; dahinter Flachsicherung F3 (15 A) im
Inline-Halter und Hebelklemmen. Steuerraum, XT60, GX12-8, Lueftung, Schiene, Rastarm,
Not-Aus-Nutblock und Deckelbloecke wie Teil 22: Deckel 23 (mit Display) und
Not-Aus-Platte 33 passen unveraendert. Schaltplan: docs/Elektroschema.md Abschnitt 8.
Koordinaten = Baugruppe (Lage wie Teil 22). Gedruckt mit dem Boden auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem


def build():
    return SK.kasten("24v")


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Steuerkasten_24V BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Steuerkasten_24V")))

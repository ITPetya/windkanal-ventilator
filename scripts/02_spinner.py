"""Spinner (Nasenkappe, Rev. 2): elliptische Rotationskontur (exakte
Kreisquerschnitte), tangential an den Nabenzylinder. Der hintere Ring wird
ueber den Zentrierbund der Nabe (Skript 03) geschoben und mit 3 radialen
Senkschrauben M3 gehalten - von aussen zugaenglich (Rev. 1: Schrauben im
Inneren der geschlossenen Kappe).

Koordinaten: z = 0 = Nabenvorderseite, Spitze bei z = -SPINNER.length,
Ring z = 0 .. +SPIGOT_COVER.length. FDM/PETG, Spitze oben gedruckt
(Alternative SLA Tough-Resin, siehe Stueckliste)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import (
    revolve_spline_shell, radial_holes, export_part, find_part, part_filename_stem,
)

SP = P.SPINNER
SC = P.SPIGOT_COVER
FAST = P.FASTENER_M3
R = P.D_HUB / 2.0


def build():
    model = revolve_spline_shell(R, SP["length"], SP["wall"], direction=-1,
                                 ring_len=SC["length"], shape=SP["shape"])
    holes = radial_holes(SC["screw_count"], R, SP["wall"] + 0.5, FAST["clearance_hole_d"],
                         SC["length"] / 2.0, start_deg=P.NABE["bolt_start_deg"],
                         countersink_d=SC["countersink_d"])
    return model.cut(holes)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Spinner BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    part = find_part(P.PARTS, "Spinner")
    export_part(solid, "out/parts", part_filename_stem(part))

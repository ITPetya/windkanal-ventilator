"""Heckkegel (Rev. 2): parabolischer Abstroemkegel r = R(1-(z/L)^2),
tangential an die Statornabe (Rev. 1: Kegel mit ca. 35 Grad Halbwinkel ->
Abloesung). Rotationsflaeche, exakte Kreisquerschnitte. Der Ring wird
ueber den Zentrierbund am Ende der Statornabe geschoben und mit 3 radialen
Senkschrauben gehalten; danach ist der Zugang zu den Motorschrauben durch
die hohle Statornabe frei.

Koordinaten: z = 0 = Ende der Statornabe, Spitze bei z = +laenge.
FDM/PETG, Spitze oben gedruckt."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import (
    revolve_spline_shell, radial_holes, export_part, find_part, part_filename_stem,
)

HK = P.HECKKEGEL
SC = P.SPIGOT_COVER
FAST = P.FASTENER_M3
R = P.STATOR["hub_od"] / 2.0


def build():
    model = revolve_spline_shell(R, HK["laenge"], HK["wall"], direction=+1,
                                 ring_len=SC["length"], shape=HK["shape"])
    holes = radial_holes(SC["screw_count"], R, HK["wall"] + 0.5, FAST["clearance_hole_d"],
                         -SC["length"] / 2.0, start_deg=30.0, countersink_d=SC["countersink_d"])
    return model.cut(holes)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Heckkegel BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    part = find_part(P.PARTS, "Heckkegel")
    export_part(solid, "out/parts", part_filename_stem(part))

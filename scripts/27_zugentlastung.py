"""Zugentlastung (PETG, 2 Stueck): Schellenbuegel fuer Leitungen bis Ø9 mm,
2x M3 (Abstand 20 mm) in Einsaetze des Ventilatortraegers (Motor- und
Signal-/Sensorleitung des Ventilators, getrennt). Im Sockel uebernehmen
Kabelbinder-Bruecken im Boden die Zugentlastung. Die Leitung wird mit einem
Kabelbinder durch die Schlitze gegen den Buegel gezogen.

Koordinaten: Grundplatte auf y = 0, Schrauben bei z = +-10, Leitung laeuft
in x. Gedruckt mit der Grundplatte auf dem Bett."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

D_CABLE = 9.0
T = 2.4


def build():
    base = cq.Workplane("XY").box(12.0, 3.0, 32.0, centered=(True, False, True))
    arch = (cq.Workplane("YZ").workplane(offset=-6.0).center(D_CABLE / 2.0 + 0.5, 0)
            .circle(D_CABLE / 2.0 + T).extrude(12.0))
    arch = arch.cut(cq.Workplane("YZ").workplane(offset=-7.0).center(D_CABLE / 2.0 + 0.5, 0)
                    .circle(D_CABLE / 2.0).extrude(14.0))
    arch = arch.cut(cq.Workplane("XY").box(20, 20, 40).translate((0, -10.0, 0)))
    m = base.union(arch)
    m = m.cut(cq.Workplane("XY").box(14, 10, D_CABLE).translate((0, -5.0 + 3.0 + 0.01, 0)))
    for z in (-10.0, 10.0):
        m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(1.7, 6, cq.Vector(0, -1, z), cq.Vector(0, 1, 0))))
    m = m.cut(cq.Workplane("XY").box(3.0, 30, 5.0).translate((0, 6.0, 0)))      # Kabelbinder-Schlitz
    return m


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Zugentlastung BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Zugentlastung")))

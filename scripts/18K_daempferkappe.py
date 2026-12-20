"""Daempferkappe (PETG, 8 Stueck, Rev. 13, 20.12.2026): Becher fuer den
Daempferpuck 18P, oben (umgedreht) am Ventilatortraeger 20 und unten an der
Fussplatte 21, je 1 Zylinderschraube ISO 4762 M3 x 6 mittig in den vorhandenen
Einsatz. Kopf versenkt, damit der Puck plan aufliegt."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

D = P.DAMPER2
FAST = P.FASTENER_M3


def build():
    ri = (D["puck_d"] + D["cap_fit"]) / 2.0
    ro = D["cap_od"] / 2.0
    m = cq.Workplane("XY").circle(ro).extrude(D["cap_floor"] + D["cap_cup"])
    m = m.cut(cq.Workplane("XY").workplane(offset=D["cap_floor"]).circle(ri).extrude(D["cap_cup"] + 1))
    m = m.faces(">Z").edges("not %LINE").chamfer(0.6)    # Einfuehrfase innen und aussen
    m = m.cut(cq.Workplane("XY").workplane(offset=-1).circle(FAST["clearance_hole_d"] / 2.0).extrude(D["cap_floor"] + 2))
    m = m.cut(cq.Workplane("XY").workplane(offset=D["cap_floor"] - D["cap_cbore"]).circle(D["cap_cbore_d"] / 2.0)
              .extrude(D["cap_cbore"] + 0.5))
    return m.faces("<Z").edges("not %LINE").chamfer(0.4)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Daempferkappe BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Daempferkappe")))

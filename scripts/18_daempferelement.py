"""Daempferelement (TPU for AMS 68D, 4 Stueck): Federpaket aus drei
elliptischen Ringen (52 x 44 mm, Wand 1,6 mm, je 6 mm breit, 3 mm Luft)
auf gemeinsamer Anschraub- und Standplatte. Die Ringwand wird auf Biegung
belastet; schmale Ringe sind quer zur Ringebene viel weicher als ein
breiter (Biegesteifigkeit ~ b^3), so dass der Ventilator in beiden
waagerechten Richtungen weich gelagert ist. Steifigkeiten und Biege-
spannung aus einem 3D-Stabwerk (scripts/schwingung.py).

Oben: 1x M3 x 8 von innen durch die Platte in einen Einsatz des
Ventilatortraegers (20). Unten (Rev. 5): 1x M3 x 10 von innen in einen
Einsatz der Fussplatte (21). Beide Schrauben sind durch die offenen Ringe erreichbar.

Koordinaten: Ringmitte im Ursprung, Ringebene x-y (y oben), Ringachse z.
Gedruckt stehend (M5-Platte auf dem Bett, Ringebenen senkrecht, Stuetze
nur unter dem flachen Ringscheitel innen): die Biegespannung an den
Ringflanken laeuft quer zu den Schichten - Nachweis mit E_Z = 600 MPa,
Rm_Z = 11,2 MPa.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

D = P.DAMPER
FAST = P.FASTENER_M3


def build():
    a, c, t, b = D["a"], D["c"], D["t"], D["b"]
    W = D["width"]
    rings = None
    for i in range(D["n_rings"]):
        z0 = -W / 2.0 + i * (b + D["ring_gap"])
        r = (cq.Workplane("XY").workplane(offset=z0).ellipse(a + t / 2.0, c + t / 2.0)
             .ellipse(a - t / 2.0, c - t / 2.0).extrude(b))
        rings = r if rings is None else rings.union(r)
    yp = c + t / 2.0 - D["pad_sink"]
    top = cq.Workplane("XY").box(D["pad_l"], D["pad_t"], W).translate((0, yp + D["pad_t"] / 2.0, 0))
    bot = cq.Workplane("XY").box(D["pad_l"], D["pad_t"], W).translate((0, -yp - D["pad_t"] / 2.0, 0))
    model = rings.union(top).union(bot)
    for (y0, d) in ((yp - 2.0, FAST["clearance_hole_d"]), (-yp - D["pad_t"] - 1.0, FAST["clearance_hole_d"])):
        model = model.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
            d / 2.0, D["pad_t"] + 3.0, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0))))
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Daempferelement BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Daempferelement")))

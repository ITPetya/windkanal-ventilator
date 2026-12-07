"""Ventilatorstaender (PETG): Platte unter dem Ventilator, mit 4x M3 von
unten an die vier Anschraubaugen des Stator-Heckmoduls geschraubt (starr).
Darunter vier TPU-Daempferfuesse (Teil 18), axial symmetrisch um den
Schwerpunkt des abgestuetzten Ventilators (params.STAND["foot_z_center"],
aus scripts/schwingung.py). Der Staender hat KEINE Verbindung zum
Kanalstaender; Ventilator und Kanal sind nur ueber die Kupplung verbunden.

Koordinaten = Baugruppe (Achse z, y nach oben). Gedruckt liegend.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

ST = P.STAND
FAST = P.FASTENER_M3


def lug_points():
    z0 = P.AXIAL["stator_offset"]
    return [(sx * ST["lug_x"], z0 + zl + ST["lug_w"] / 2.0)
            for zl in (ST["lug_front_zl"], ST["lug_rear_zl"]) for sx in (-1, 1)]


def foot_points():
    zc, d = ST["foot_z_center"], ST["foot_span_half"]
    return [(sx * ST["foot_x"], zc + sz * d) for sz in (-1, 1) for sx in (-1, 1)]


def z_range():
    zs = [p[1] for p in lug_points() + foot_points()]
    return min(zs) - 14.0, max(zs) + 14.0


def _vcyl(x, z, d, y0, h):
    """Senkrechter Zylinder (y-Richtung) von y0 bis y0+h."""
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x, y0, z),
                                                         cq.Vector(0, 1, 0)))


def build():
    y1 = ST["lug_y"]
    y0 = y1 - ST["plate_t"]
    za, zb = z_range()
    w = ST["plate_w"]
    model = cq.Workplane("XY").box(w, ST["plate_t"], zb - za, centered=False).translate(
        (-w / 2.0, y0, za))
    # Erleichterung: Mittelfenster und zwei Seitenfenster
    inner = 2 * ST["lug_x"] - 2 * 10.0
    model = model.cut(cq.Workplane("XY").box(inner, 20, zb - za - 40, centered=False)
                      .translate((-inner / 2.0, y0 - 5, za + 20)).edges("|Y").fillet(6))
    for (x, z) in lug_points():
        model = model.cut(_vcyl(x, z, FAST["clearance_hole_d"], y0 - 1, ST["plate_t"] + 2))
        model = model.cut(_vcyl(x, z, 6.5, y0 - 1, 3.5 + 1))            # Kopfsenkung unten
    for (x, z) in foot_points():
        model = model.cut(_vcyl(x, z, FAST["insert_hole_d"], y0 - 1, FAST["insert_blind_depth"] + 1))
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Ventilatorstaender BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Ventilatorstaender")))

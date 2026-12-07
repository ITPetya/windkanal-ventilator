"""Ventilatortraeger (PETG): Platte unter dem Ventilator, mit 4x M3 von
unten an die Anschraubaugen des Stator-Heckmoduls geschraubt (starr).
Darunter die vier Daempferelemente (18), axial symmetrisch um den
Schwerpunkt des abgestuetzten Ventilators (params.STAND["damper_z_center"],
Pruefung in scripts/schwingung.py). Auf der Bedienseite (+x) zwei Einsaetze
fuer die Zugentlastungen der Ventilatorleitungen (Motor und Sensoren
getrennt). Keine Verbindung zum Kanal.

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
RELIEF_X = 56.0                 # Zugentlastungen auf der Platte (Mitte x)


def lug_points():
    z0 = P.AXIAL["stator_offset"]
    return [(sx * ST["lug_x"], z0 + zl + ST["lug_w"] / 2.0)
            for zl in (ST["lug_front_zl"], ST["lug_rear_zl"]) for sx in (-1, 1)]


def damper_points():
    zc, d = ST["damper_z_center"], ST["damper_span_half"]
    return [(sx * ST["damper_x"], zc + sz * d) for sz in (-1, 1) for sx in (-1, 1)]


def relief_points():
    """Mittelpunkte der beiden Zugentlastungen (x, z) auf der Plattenoberseite."""
    z1 = lug_points()[-1][1]
    return [(RELIEF_X, z1 - 22.0), (RELIEF_X, z1 - 62.0)]


def z_range():
    zs = [p[1] for p in lug_points() + damper_points()]
    return min(zs) - 16.0, max(zs) + 14.0


def _vcyl(x, z, d, y0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x, y0, z),
                                                         cq.Vector(0, 1, 0)))


def build():
    y1 = ST["lug_y"]
    y0 = y1 - ST["plate_t"]
    za, zb = z_range()
    w = ST["plate_w"]
    model = cq.Workplane("XY").box(w, ST["plate_t"], zb - za, centered=False).translate(
        (-w / 2.0, y0, za))
    inner = 2 * ST["lug_x"] - 2 * 10.0
    model = model.cut(cq.Workplane("XY").box(inner, 20, zb - za - 40, centered=False)
                      .translate((-inner / 2.0, y0 - 5, za + 20)).edges("|Y").fillet(6))
    for (x, z) in lug_points():
        model = model.cut(_vcyl(x, z, FAST["clearance_hole_d"], y0 - 1, ST["plate_t"] + 2))
        model = model.cut(_vcyl(x, z, 6.5, y0 - 1, 3.5 + 1))
    for (x, z) in damper_points():
        model = model.cut(_vcyl(x, z, FAST["insert_hole_d"], y0 - 1, FAST["insert_blind_depth"] + 1))
    for (x, z) in relief_points():          # je 2 Einsaetze von oben, Abstand 20 mm in z
        for dz in (-10.0, 10.0):
            model = model.cut(_vcyl(x, z + dz, FAST["insert_hole_d"],
                                    y1 - FAST["insert_blind_depth"], FAST["insert_blind_depth"] + 1))
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Ventilatortraeger BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Ventilatortraeger")))

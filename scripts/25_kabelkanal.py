"""Kabelkanal (PETG, 5 Stueck je 130 mm): Zwei-Kammer-U-Profil 30 x 16 mm
auf der Oberkante der Alu-Profile, je 2x M5 in Nutensteine. Kammer 1
(16 mm, ueber dem Profilschlitz): 24-V-Leistung (Netzteil -> Gehaeuse);
Kammer 2 (10 mm): Signal (Not-Aus-Kontakte). Leistung und Signal sind durch
die Trennwand getrennt. Wulst aussen fuer den Clip-Deckel (26).

Koordinaten: Kanal laeuft in x von 0 bis L, Breite in z um 0, Unterkante
y = 0. Gedruckt mit dem Boden auf dem Bett.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

F = P.FRAME
W, H = F["duct"]
T = F["duct_wall"]
L = F["duct_len"]
DIV_Z = 3.0            # Trennwand (Mitte z): Leistungskammer -z, Signalkammer +z
BEAD = 0.8


def build():
    m = cq.Workplane("XY").box(L, H, W, centered=False).translate((0, 0, -W / 2.0))
    m = m.cut(cq.Workplane("XY").box(L + 2, H, W - 2 * T, centered=False).translate((-1, T, -W / 2.0 + T)))
    m = m.union(cq.Workplane("XY").box(L, H - T - 1.0, 1.2, centered=False).translate((0, T, DIV_Z - 0.6)))
    for sz in (-1, 1):       # Wulst fuer den Clip
        m = m.union(cq.Workplane("XY").box(L, 1.2, BEAD, centered=False)
                    .translate((0, H - 3.0, sz * (W / 2.0) + (0 if sz > 0 else -BEAD))))
    for x in (25.0, L - 25.0):
        m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(2.75, 5, cq.Vector(x, -1, -5.0),
                                                                cq.Vector(0, 1, 0))))
    return m


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Kabelkanal BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kabelkanal")))

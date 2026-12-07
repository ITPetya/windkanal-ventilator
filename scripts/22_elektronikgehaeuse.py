"""Elektronikgehaeuse (PETG): ESP32-S3-DevKitC-1 und INA226 auf einer
Lochrasterplatine, 2-mOhm-Shunt, Spannungswandler 24 -> 5 V, Leistungs-
relais und Steuersicherung (Schaltplan docs/Elektroschema.md).

- steht auf den beiden Daempfer-Querprofilen der Bedienseite, 4x M5 durch
  den Boden in Nutensteine
- vorne (Kupplungsseite): Oeffnung fuer den USB-C-Stecker des ESP32
- hinten: XT60 (Motorversorgung) und Rundstecker GX16-8 (Sensoren) - zur
  Ventilator-Seite, mit Abstand zueinander (Leistung und Signal getrennt)
- Bedienseite (+x): zwei Kabelverschraubungen M16 (Netzteil-Leitung,
  Not-Aus-Leitung) zum Kabelkanal
- Lueftungsschlitze in den Laengswaenden oben und im Deckel; die
  ESP32-Antenne liegt im Kunststoff, 30 mm ueber dem Aluprofil

Koordinaten = Baugruppe. Gedruckt mit dem Boden auf dem Bett.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._gestell import elec_box
from scripts._geom_utils import export_part, find_part, part_filename_stem

F = P.FRAME
FAST = P.FASTENER_M3
WALL = F["box_wall"]
BOSS = 8.0


def layout():
    """Lage der Einbauten (Kaufteile) im Gehaeuse: name -> (x0,x1,y0,y1,z0,z1)."""
    x0, x1, y0, y1, z0, z1 = elec_box()
    f = y0 + WALL
    return {
        "platine": (x0 + 10, x0 + 80, f + 6, f + 24, z0 + 6, z0 + 106),   # 70 x 100 + ESP32
        "relais": (x0 + 52, x0 + 82, f, f + 30, z1 - 38, z1 - 8),
        "wandler": (x0 + 10, x0 + 43, f, f + 14, z1 - 34, z1 - 12),
    }


def openings():
    x0, x1, y0, y1, z0, z1 = elec_box()
    f = y0 + WALL
    return dict(usb=((x0 + 45, f + 22), (13.0, 7.0)),               # Frontwand (x, y), (b, h)
                xt60=((x1 - 25, f + 26), (16.5, 8.5)),               # Rueckwand
                gx16=((x0 + 30, f + 26), 16.2),
                glands=[((z0 + 32, f + 24), 16.2), ((z0 + 70, f + 24), 16.2)])   # Bedienseite (z, y)


def _vcyl(x, z, d, y0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x, y0, z),
                                                         cq.Vector(0, 1, 0)))


def build():
    x0, x1, y0, y1, z0, z1 = elec_box()
    box = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    box = box.cut(cq.Workplane("XY").box(x1 - x0 - 2 * WALL, y1 - y0, z1 - z0 - 2 * WALL, centered=False)
                  .translate((x0 + WALL, y0 + WALL, z0 + WALL)))
    corners = [(x0 + WALL + BOSS / 2 - 1, z0 + WALL + BOSS / 2 - 1), (x1 - WALL - BOSS / 2 + 1, z0 + WALL + BOSS / 2 - 1),
               (x0 + WALL + BOSS / 2 - 1, z1 - WALL - BOSS / 2 + 1), (x1 - WALL - BOSS / 2 + 1, z1 - WALL - BOSS / 2 + 1)]
    for (x, z) in corners:
        box = box.union(_vcyl(x, z, BOSS, y0 + 1, y1 - y0 - 1))
        box = box.cut(_vcyl(x, z, FAST["insert_hole_d"], y1 - FAST["insert_blind_depth"], 7))
    # Boden: 4x M5 auf die Querprofile
    for z in F["crossbars_z"][1:3]:
        for x in (x0 + 20, x1 - 20):
            box = box.cut(_vcyl(x, z, 5.5, y0 - 1, WALL + 2))
    # Abstandshalter fuer die Lochrasterplatine (M2,5-Blechschrauben)
    pl = layout()["platine"]
    for x in (pl[0] + 4, pl[1] - 4):
        for z in (pl[4] + 4, pl[5] - 4):
            box = box.union(_vcyl(x, z, 6.0, y0 + 1, WALL + 5).cut(_vcyl(x, z, 2.2, y0 + WALL, 8)))
    o = openings()
    (ux, uy), (ub, uh) = o["usb"]
    box = box.cut(cq.Workplane("XY").box(ub, uh, 10).translate((ux, uy, z0)))
    (tx, ty), (tb, th) = o["xt60"]
    box = box.cut(cq.Workplane("XY").box(tb, th, 10).translate((tx, ty, z1)))
    for dx in (-10.0, 10.0):          # Befestigungsloecher der XT60-Einbaubuchse
        box = box.cut(cq.Workplane("XZ").workplane(offset=-z1 - 5).center(tx + dx, ty)
                      .circle(1.3).extrude(10))
    (gx, gy), gd = o["gx16"]
    box = box.cut(cq.Workplane("XZ").workplane(offset=-z1 - 5).center(gx, gy).circle(gd / 2).extrude(10))
    for (gz, gy2), gd2 in o["glands"]:
        box = box.cut(cq.Workplane("YZ").workplane(offset=x1 - 5).center(gy2, gz).circle(gd2 / 2).extrude(10))
    # Lueftungsschlitze oben in beiden Laengswaenden
    for xw in (x0, x1):
        for i in range(5):
            z = z0 + 95 + i * 9.0
            box = box.cut(cq.Workplane("XY").box(10, 22, 3.0).translate((xw, y1 - 18, z)))
    return box


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Elektronikgehaeuse BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Elektronikgehaeuse")))

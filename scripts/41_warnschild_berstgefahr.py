"""Warnschild "Berstgefahr" (Rev. 9, PETG, flach gedruckt, 96 x 62 x 1,6 mm).

Grundplatte 1,0 mm gelb, Rahmen, Warndreieck (ISO 7010 W001, allgemeines
Warnzeichen) und Schrift 0,6 mm erhaben in Schwarz: Filamentwechsel bei
1,0 mm Hoehe (AMS oder Pause). Beim Aufkleben (3M VHB 1,1 mm) wird das Schild
auf das Containmentblech (R 80) gebogen; Dehnung der Aussenfaser 0,6 % (PETG
elastisch bis ca. 2 %). Lage: axial mittig in der Rotorebene (Pfeile zeigen
auf die Ebene), am Umfang 60 Grad von der Bedienseite nach oben gedreht.
Kein freigegebenes Teil wird geaendert. Aufkleber-Vorlage (PDF):
docs/pdf/Warnschild_Berstgefahr.pdf.
Lokale Koordinaten: x axial (Lesrichtung), y am Umfang, z Dicke (Bett z = 0)."""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import export_part, find_part, part_filename_stem

WS = P.WARNSCHILD


def _text(txt, size, x, y, z0, h):
    return (cq.Workplane("XY").workplane(offset=z0)
            .text(txt, size, h, fontPath=WS["font"], halign="center", valign="center",
                  combine=False).translate((x, y, 0)))


def triangle(side, x, y):
    """Allgemeines Warnzeichen: schwarzer Rand, gelbes Feld (Grundplatte), Ausrufezeichen."""
    t, r = WS["t"], WS["relief"]
    hgt = side * math.sqrt(3) / 2

    def tri(s_):
        h_ = s_ * math.sqrt(3) / 2
        return [(-s_ / 2, -h_ / 3), (s_ / 2, -h_ / 3), (0, 2 * h_ / 3)]
    outer = cq.Workplane("XY").workplane(offset=t).polyline(tri(side)).close().extrude(r)
    inner = cq.Workplane("XY").workplane(offset=t - 0.1).polyline(tri(side - 2 * 3.0 * math.sqrt(3))).close().extrude(r + 0.2)
    m = outer.cut(inner)
    bar = cq.Workplane("XY").workplane(offset=t).center(0, hgt * 0.143).rect(2.4, hgt * 0.30).extrude(r)
    dot = cq.Workplane("XY").workplane(offset=t).center(0, -hgt * 0.098).circle(1.4).extrude(r)
    return m.union(bar).union(dot).translate((x, y - 0.0, 0))


def arrow(x, y, direction, size=7.0):
    t, r = WS["t"], WS["relief"]
    d = 1 if direction > 0 else -1
    pts = [(x - d * size / 2, y - size / 2), (x - d * size / 2, y + size / 2), (x + d * size / 2, y)]
    return cq.Workplane("XY").workplane(offset=t).polyline(pts).close().extrude(r)


def build():
    L, B = WS["size"]
    t, r = WS["t"], WS["relief"]
    m = cq.Workplane("XY").rect(L, B).extrude(t).edges("|Z").fillet(WS["corner_r"])
    frame = (cq.Workplane("XY").workplane(offset=t).rect(L - 2.0, B - 2.0).extrude(r)
             .edges("|Z").fillet(WS["corner_r"] - 1.0))
    frame = frame.cut(cq.Workplane("XY").workplane(offset=t - 0.1).rect(L - 5.0, B - 5.0).extrude(r + 0.2)
                      .edges("|Z").fillet(WS["corner_r"] - 2.5))
    m = m.union(frame)
    m = m.union(_text("BERSTGEFAHR", 10.0, 0, 20.0, t, r))
    m = m.union(triangle(26.0, 0, 0.0))
    m = m.union(arrow(-23.0, 0.0, +1)).union(arrow(23.0, 0.0, -1))
    m = m.union(_text("ROTOREBENE", 6.0, 0, -14.5, t, r))
    m = m.union(_text("NICHT DAVOR STEHEN", 5.6, 0, -22.5, t, r))
    return m


def build_montiert():
    """Vereinfachte Einbaulage fuer Baugruppe/Viewer: gebogene Platte (ohne Relief) auf dem
    Klebeband ueber dem Containmentblech, Mitte in der Rotorebene (Baugruppenkoordinaten)."""
    CH = P.CONTAINMENT_HAND
    L, B = WS["size"]
    r0 = CH["id"] / 2.0 + CH["t"] + WS["tape_t"]
    span = math.degrees(B / (r0 + WS["t"] / 2.0))
    a0 = WS["center_deg"] - span / 2.0
    z0 = P.AXIAL["blade_stack_z"] - L / 2.0
    ring = cq.Solid.makeCylinder(r0 + WS["t"] + WS["relief"], L, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1), span)
    ring = ring.cut(cq.Solid.makeCylinder(r0, L, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1), span))
    return cq.Workplane("XY").add(ring.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a0))


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Warnschild BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Warnschild_Berstgefahr")))

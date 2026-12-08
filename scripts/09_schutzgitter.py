"""Auslassgitter (Rev. 5): konzentrische, stroemungsparallele Ringlamellen
mit profiliertem Querschnitt (45-Grad-Nase stromauf, schlank auslaufende
Hinterkante) und 6 ebenso profilierten Speichen. Lichte Weite zwischen den
Ringen <= AUSLASSGITTER.opening (Schlitz 12 mm, Fingerschutz nach ISO 13857
Tab. 4 mit >= 100 mm Abstand zum Rotor). Rev. 1-4: Ringe 1,6 mm rechteckig,
6 mm Maschenweite -> ca. 97 Pa Verlust; Rev. 5 ca. 14 Pa (Bericht 8).

Druck: Flansch auf dem Bett (stromauf), Lamellen stehen senkrecht.
Rev. 5 Nachtrag: Lamellen und Speichen stehen mit voller Dicke (1,2 /
1,6 mm) auf dem Bett, stumpfe Vorderkante statt 45-Grad-Nase; die
Elefantenfuss-Fase nur an Flansch und Rahmen, nicht an den Lamellen
(sonst 0,4 mm Auflage). FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    flange_disk, add_base_chamfer, export_part, find_part, part_filename_stem,
)

GM = P.GRILLE_MOUNT
AG = P.AUSLASSGITTER
FAST = P.FASTENER_M3
TE_LEN = 4.0          # mm, auslaufende Hinterkante
TE_T = 0.4            # mm, Hinterkantendicke (1 Bahn)


def ring_radii(frame_r, opening, ring_w):
    """Ringmittenradien, gleichmaessig verteilt: Mittenoeffnung Ø <= opening,
    alle lichten Weiten (auch zum Rahmen) gleich und <= opening."""
    import math
    a = opening / 2.0                       # Innenradius des innersten Rings
    k = math.ceil((frame_r - a) / (ring_w + opening))
    g = (frame_r - a) / k - ring_w
    return [a + ring_w / 2.0 + i * (ring_w + g) for i in range(k)]


def _lamella_profile(t, depth, le_flat=True):
    """Querschnitt (Dicke-Richtung u, Tiefe z) einer Lamelle, z = 0 stromauf
    = Bettseite. Rev. 5 Nachtrag: flache Auflage in voller Dicke t ab z = 0
    (vorher 45-Grad-Nase mit Breite 0 auf dem Bett - erste Schichten hafteten
    nicht); nur die Hinterkante laeuft spitz aus."""
    h = t / 2.0
    if le_flat:
        return [(-h, 0.0), (h, 0.0), (h, depth - TE_LEN), (TE_T / 2.0, depth),
                (-TE_T / 2.0, depth), (-h, depth - TE_LEN)]
    return [(0.0, 0.0), (h, h), (h, depth - TE_LEN), (TE_T / 2.0, depth),
            (-TE_T / 2.0, depth), (-h, depth - TE_LEN), (-h, h)]


def ring(r, t, depth):
    pts = [(r + u, z) for u, z in _lamella_profile(t, depth)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))


def spoke(angle, r0, r1, t, depth):
    pts = _lamella_profile(t, depth)
    sp = (cq.Workplane("YZ").polyline(pts).close().extrude(r1 - r0)
          .translate((r0, 0, 0)))
    return sp.rotate((0, 0, 0), (0, 0, 1), angle)


def build():
    bore_r = P.bore_r_cad(P.DUCT_ID / 2.0)     # Rev. 5 Nachtrag: Schrumpfkompensation
    depth = AG["depth"]
    model = flange_disk(GM["outer_d"], 2.0 * bore_r, GM["thickness"],
                        GM["n_bolts"], GM["pcd"], FAST["clearance_hole_d"], origin_z=0.0)
    # Rahmen ausserhalb der Bohrung (keine Wandstufe) ueber die ganze Lamellentiefe
    frame = cq.Workplane("XY").circle(bore_r + 2.0).circle(bore_r).extrude(depth)
    model = add_base_chamfer(model.union(frame), P.PRINT_FDM["base_chamfer"])
    for r in ring_radii(bore_r, AG["opening"], AG["slat_t"]):
        model = model.union(ring(r, AG["slat_t"], depth))
    r0 = AG["opening"] / 2.0
    for i in range(AG["spokes"]):
        model = model.union(spoke(360.0 * i / AG["spokes"] + 30.0, r0, bore_r + 1.0,
                                  AG["spoke_t"], depth))
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Auslassgitter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    rr = ring_radii(P.DUCT_ID / 2.0, AG["opening"], AG["slat_t"])
    gaps = [rr[0] - AG["slat_t"] / 2.0] + [b - a - AG["slat_t"] for a, b in zip(rr, rr[1:])] \
        + [P.DUCT_ID / 2.0 - rr[-1] - AG["slat_t"] / 2.0]
    print("Ringradien:", [round(r, 1) for r in rr], "lichte Weiten:", [round(g, 1) for g in gaps])
    assert max(gaps) <= AG["opening"] + 1e-6 and min(gaps) > 3.0, gaps
    part = find_part(P.PARTS, "Schutzgitter")
    export_part(solid, "out/parts", part_filename_stem(part))

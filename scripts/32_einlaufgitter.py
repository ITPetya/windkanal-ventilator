"""Einlaufgitter (Rev. 5, Teil des abnehmbaren Einlaufschutzes): vorn auf
die Einlaufduese (Teil 31) geschraubt, 6 x M3 in Einsaetze. Profilierte
Ringlamellen und Speichen wie das Auslassgitter (Teil 09), Schlitz
<= 8 mm (ISO 13857 Tab. 4: Abstand >= 20 mm zu bewegten Teilen; Spinner-
spitze 38 mm, Rotorschaufeln > 60 mm). Das Gitter sitzt im weiten
Duesenquerschnitt (Ø191), dort ist die Geschwindigkeit 62 % der
Kanalgeschwindigkeit -> geringer Verlust (Bericht 10a).

Druck: stromauf auf dem Bett, Rahmen ueber die ganze Tiefe - stuetzfrei.
Rev. 5 Nachtrag: Lamellen/Speichen mit voller Dicke auf dem Bett (stumpfe
Vorderkante, vorher 45-Grad-Nase mit Breite 0). Koordinaten: z = 0 = Stirn stromauf, z = depth = Auflage auf
der Duese. FDM/PETG."""
import sys
import pathlib
import importlib.util
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import bolt_circle_positions, add_base_chamfer, export_part, find_part, part_filename_stem

E = P.EINLAUFSCHUTZ
FAST = P.FASTENER_M3
_spec = importlib.util.spec_from_file_location("g09", pathlib.Path(__file__).parent / "09_schutzgitter.py")
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def build():
    r, d = E["r"], E["depth"]
    model = cq.Workplane("XY").circle(E["frame_ro"]).circle(P.bore_r_cad(r)).extrude(d)
    model = model.cut(cq.Workplane("XY").workplane(offset=-1)
                      .pushPoints(bolt_circle_positions(E["grid_bolts"], E["grid_pcd"], 30.0))
                      .circle(FAST["clearance_hole_d"] / 2.0).extrude(d + 2))
    # Fase nur am Rahmen, Lamellen/Speichen stehen mit voller Dicke auf dem Bett
    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    for rr in G.ring_radii(r, E["opening"], E["slat_t"]):
        model = model.union(G.ring(rr, E["slat_t"], d))
    for i in range(E["spokes"]):
        model = model.union(G.spoke(360.0 * i / E["spokes"], E["opening"] / 2.0, r + 1.0, E["spoke_t"], d))
    return model


def gaps():
    rr = G.ring_radii(E["r"], E["opening"], E["slat_t"])
    return [rr[0] - E["slat_t"] / 2.0] + [b - a - E["slat_t"] for a, b in zip(rr, rr[1:])] \
        + [E["r"] - rr[-1] - E["slat_t"] / 2.0]


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    g = gaps()
    print(f"Einlaufgitter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, gueltig {solid.val().isValid()}, "
          f"{len(g) - 1} Ringe, lichte Weite {min(g[1:]):.2f}-{max(g[1:]):.2f} mm, Mitte Ø{2 * g[0]:.1f}")
    part = find_part(P.PARTS, "Einlaufgitter")
    export_part(solid, "out/parts", part_filename_stem(part))

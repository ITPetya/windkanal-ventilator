"""Pruefkoerper FDM: Ring mit Gehaeusebohrung, 15 mm hoch - zur Kontrolle
von Bohrungsdurchmesser und Rundheit (Spitzenspiel-kritisch) vor dem
Druck der grossen Gehaeuseteile. FDM/PETG.

Rev. 5 Nachtrag: Bohrung mit Schrumpfkompensation (P.FDM_BORE_COMP) wie
die Gehaeusemodule - gedruckt soll sie Ø150,0 messen. Aussen eine
senkrechte Kerbe bei 0 Grad (+X): dort die Z-Naht malen (innen und aussen)
und von dort aus messen (README "Gehaeusebohrung messen")."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import tube, add_base_chamfer, export_part, find_part, part_filename_stem

T = P.TESTPIECES


def build():
    od = P.CONTAINMENT_BLANK["od_casing"]
    model = tube(od, 2.0 * P.bore_r_cad(P.DUCT_ID / 2.0), T["ring_bore_test_height"])
    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    w, d = T["ring_mark_w"], T["ring_mark_d"]
    notch = (cq.Workplane("XY").center(od / 2.0, 0).rect(2.0 * d, w)
             .extrude(T["ring_bore_test_height"] + 2.0).translate((0, 0, -1.0)))
    return model.cut(notch)


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefring BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Pruefring_Gehaeusebohrung")
    export_part(solid, "out/parts", part_filename_stem(part))

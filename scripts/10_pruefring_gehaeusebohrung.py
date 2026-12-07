"""Pruefkoerper FDM: Ring mit Gehaeusebohrung, 15 mm hoch - zur Kontrolle
von Bohrungsdurchmesser und Rundheit (Spitzenspiel-kritisch) vor dem
Druck der grossen Gehaeuseteile. FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import tube, add_base_chamfer, export_part, find_part, part_filename_stem

T = P.TESTPIECES


def build():
    model = tube(P.CONTAINMENT_BLANK["od_casing"], P.DUCT_ID, T["ring_bore_test_height"])
    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefring BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Pruefring_Gehaeusebohrung")
    export_part(solid, "out/parts", part_filename_stem(part))

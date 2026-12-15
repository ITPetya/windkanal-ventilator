"""Pruefkoerper SLS (Rev. 2): Schaufelwurzel = Plattform + Schwalbenschwanz
in Originalgeometrie und -laenge, ohne Profil - zur Kontrolle der
Spielpassung in der Nabennut (zusammen mit Pruefstueck 13) vor der
Bestellung aller Schaufeln. SLS/PA12, mitbestellen beim Dienstleister."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import load_part_module, export_part, find_part, part_filename_stem

SCRIPTS = pathlib.Path(__file__).resolve().parent


def build():
    return load_part_module(SCRIPTS / "_schaufel_rotor_rev10.py").root_solid()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Pruefstueck_Schaufelfuss BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Pruefstueck_Schaufelfuss")
    export_part(solid, "out/parts", part_filename_stem(part))

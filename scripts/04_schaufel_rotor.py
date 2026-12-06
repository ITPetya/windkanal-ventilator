"""Rotorschaufel: gelofteter Kreisbogen-/Bikonvex-Profilstapel (5 radiale
Schnitte, siehe Auslegungsbericht Abschnitt 5-6) mit Schwalbenschwanzfuss.
Eine Datei = eine Schaufel, Z_ROTOR Stueck drucken. SLS/PA12."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import loft_blade, dovetail_foot_solid, export_part, find_part, part_filename_stem

BR = P.BLADE_ROOT


def build():
    stations = [(s.chord_rotor, s.stagger_rotor_deg, s.camber_rotor_deg)
                for s in P.MEANLINE.stations]
    radii = [s.r_mm for s in P.MEANLINE.stations]
    blade = loft_blade(stations, radii)

    foot = dovetail_foot_solid(radii[0], BR["neck_width"], BR["base_width"],
                                BR["neck_height"], BR["engagement_length"])
    model = blade.union(foot)
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Schaufel_Rotor BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Schaufel_Rotor")
    export_part(solid, "out/parts", part_filename_stem(part))

"""Rotorschaufel (Rev. 2): B-Spline-Loft durch 5 Auslegungsschnitte auf
Zylinderflaechen (Kreisbogen-Skelettlinie + NACA-Dicke, Bericht Abschnitt 6),
im Flaechenschwerpunkt radial gestapelt. Die Spitze wird mit dem exakten
Zylinder r = D_TIP_BLADE/2 beschnitten (Spitzenspiel ueberall 0,75 mm), die
Wurzel sitzt auf einer Plattform, deren Aussenflaeche der Nabenzylinder ist
(kein Spalt Profil/Nabe). Darunter der Schwalbenschwanzfuss.

Koordinaten: Schaufel auf der +X-Achse, Stapelpunkt bei z = 0,
Stroemung +Z. Eine Datei = eine Schaufel, Z_ROTOR Stueck drucken. SLS/PA12.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
from params import parameters as P
from scripts._geom_utils import (
    blade_loft, annulus_solid, annular_sector, dovetail_foot_solid, export_part,
    find_part, part_filename_stem,
)

BR = P.BLADE_ROOT
PF = P.PLATFORM
R_HUB = P.D_HUB / 2.0
R_TIP = P.D_TIP_BLADE / 2.0


def platform_angles(r=R_HUB):
    return math.degrees(PF["s_min"] / r), math.degrees(PF["s_max"] / r)


def root_solid():
    """Plattform (Kreisringsektor r_hub - t .. r_hub) + Schwalbenschwanzfuss."""
    a0, a1 = platform_angles()
    plat = annular_sector(R_HUB - BR["platform_t"], R_HUB, a0, a1, PF["z_min"], PF["length"])
    foot = dovetail_foot_solid(R_HUB - BR["platform_t"], BR["neck_width"], BR["base_width"],
                               BR["neck_height"], PF["length"], overlap=0.5)
    foot = foot.translate((0, 0, 0.5 * (PF["z_min"] + PF["z_max"])))
    return plat.union(foot)


def airfoil_solid():
    blade = blade_loft(P.rotor_sections(), r_in=R_HUB - 3.0, r_out=R_TIP + 2.5)
    return blade.intersect(annulus_solid(R_HUB - BR["airfoil_embed"], R_TIP))


def build():
    return airfoil_solid().union(root_solid())


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Schaufel_Rotor BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"Volumen {solid.val().Volume():.0f} mm3, gueltig: {solid.val().isValid()}")
    assert max(bb.xlen, bb.ylen, bb.zlen) <= P.PRINT_SLS["bbox_max"][0], "SLS-Bauraum ueberschritten"
    part = find_part(P.PARTS, "Schaufel_Rotor")
    export_part(solid, "out/parts", part_filename_stem(part))

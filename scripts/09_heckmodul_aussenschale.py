"""Heckmodul Aussenschale: Flansch zum Statormodul, Auslasskanal, Flansch
mit Aufnahme fuer das Schutzgitter. FDM/PETG, stehend gedruckt."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    flange_disk, spigot_female_cut, add_base_chamfer, export_part,
    find_part, part_filename_stem,
)

MF = P.MODULE_FLANGE
GM = P.GRILLE_MOUNT
HM = P.HECKMODUL
FAST = P.FASTENER_M3


def build():
    z = 0.0
    # Vorderflansch: Gewindeeinsaetze sitzen im Statormodul-Rueckflansch
    # (Skript 07), hier daher Durchgangsbohrungen.
    model = flange_disk(MF["outer_d"], MF["bore_id"], MF["thickness"],
                         MF["n_bolts"], MF["pcd"], FAST["clearance_hole_d"], origin_z=z)
    model = spigot_female_cut(model, MF["spigot_d"] + MF["spigot_clearance_dia"],
                               MF["spigot_depth"], origin_z=z)
    z += MF["thickness"]

    shell = (cq.Workplane("XY").workplane(offset=z)
             .circle(P.SHELL_OD / 2.0).circle(P.DUCT_ID / 2.0)
             .extrude(HM["auslass_laenge"]))
    model = model.union(shell)
    z += HM["auslass_laenge"]

    # Gitterflansch: traegt die Gewindeeinsaetze, das Schutzgitter (Skript 11)
    # hat dazu passende Durchgangsbohrungen.
    grille_flange = flange_disk(GM["outer_d"], P.DUCT_ID, GM["thickness"],
                                 GM["n_bolts"], GM["pcd"], FAST["insert_hole_d"],
                                 origin_z=z)
    model = model.union(grille_flange)
    z += GM["thickness"]

    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Heckmodul_Aussenschale BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Heckmodul_Aussenschale")
    export_part(solid, "out/parts", part_filename_stem(part))

"""Einlaufmodul: Diffusorflansch, Containment-Zylinderbereich, Rueckflansch
zum Statormodul. FDM/PETG, stehend gedruckt (Achse = Z).

Aussenflaeche im Containment-Bereich ist ein glatter, durchgehender
Zylinder ohne Formelemente (siehe Auslegungsbericht Abschnitt 9/10):
keine Bohrungen/Rippen/Stoesse dort, nur zwei schmale Anschlagschultern
an den Enden des Bereichs.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    flange_disk, spigot_male, bolt_circle_positions, add_base_chamfer,
    export_part, find_part, part_filename_stem,
)

FL = P.FLANGE_DIFFUSOR
MF = P.MODULE_FLANGE
C = P.CONTAINMENT
E = P.EINLAUFMODUL
SHELL_OD = P.SHELL_OD
OD_CONTAINMENT = P.CONTAINMENT_BLANK["od_casing"]


def build():
    z = 0.0

    # 1) Diffusorflansch
    model = flange_disk(FL["outer_d"], FL["inner_d"], FL["thickness"],
                         FL["n_bolts"], FL["pcd"], P.FASTENER_M3["insert_hole_d"],
                         origin_z=z)
    # Dichtnut fuer 3 mm Moosgummiband auf der Stirnflaeche
    r_groove = (FL["inner_d"] / 2 + FL["pcd"] / 2) / 2.0
    groove_cutter = (cq.Workplane("XY").workplane(offset=0)
                     .circle(r_groove + FL["seal_width"] / 2)
                     .circle(r_groove - FL["seal_width"] / 2)
                     .extrude(FL["seal_groove_depth"]))
    model = model.cut(groove_cutter)
    z += FL["thickness"]

    # Konischer Uebergang Flansch-OD -> Containment-OD
    transition_len = E["vorlaenge"]
    trans = (cq.Workplane("XY").workplane(offset=z)
             .circle(FL["outer_d"] / 2.0).workplane(offset=transition_len)
             .circle(OD_CONTAINMENT / 2.0).loft(combine=True))
    bore_cut = (cq.Workplane("XY").workplane(offset=z)
                .circle(FL["inner_d"] / 2.0).extrude(transition_len))
    trans = trans.cut(bore_cut)
    model = model.union(trans)
    z += transition_len

    # 2) Containment-Zylinder: glatter durchgehender Zylinder, Wand >= wall_min
    shoulder_h = C["shoulder_height"]
    shoulder_w = 3.0

    # Schulter 1 (Anfang)
    shoulder1 = (cq.Workplane("XY").workplane(offset=z)
                 .circle(OD_CONTAINMENT / 2.0 + shoulder_h)
                 .circle(FL["inner_d"] / 2.0)
                 .extrude(shoulder_w))
    model = model.union(shoulder1)

    cyl = (cq.Workplane("XY").workplane(offset=z)
           .circle(OD_CONTAINMENT / 2.0).circle(FL["inner_d"] / 2.0)
           .extrude(C["length"]))
    model = model.union(cyl)

    # Schulter 2 (Ende)
    shoulder2 = (cq.Workplane("XY").workplane(offset=z + C["length"] - shoulder_w)
                 .circle(OD_CONTAINMENT / 2.0 + shoulder_h)
                 .circle(FL["inner_d"] / 2.0)
                 .extrude(shoulder_w))
    model = model.union(shoulder2)
    z += C["length"]

    # 3) Nachlaenge zum Rueckflansch
    nachlaenge = E["nachlaenge"]
    tail = (cq.Workplane("XY").workplane(offset=z)
            .circle(OD_CONTAINMENT / 2.0).circle(FL["inner_d"] / 2.0)
            .extrude(nachlaenge))
    model = model.union(tail)
    z += nachlaenge

    # 4) Rueckflansch (Zentrierbund maennlich) zum Statormodul
    rear = flange_disk(MF["outer_d"], MF["bore_id"], MF["thickness"],
                        MF["n_bolts"], MF["pcd"], P.FASTENER_M3["insert_hole_d"],
                        origin_z=z)
    model = model.union(rear)
    z += MF["thickness"]
    spigot = spigot_male(MF["spigot_d"], MF["spigot_depth"], origin_z=z,
                          bore_d=MF["bore_id"])
    model = model.union(spigot)
    z += MF["spigot_depth"]

    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Einlaufmodul BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Einlaufmodul")
    export_part(solid, "out/parts", part_filename_stem(part))

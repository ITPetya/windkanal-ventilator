"""Statormodul: Leitschaufeln (drallfrei machend), zentrale Nabe fuer den
Motoradapter, Flansche zu Einlauf- und Heckmodul. Eine Leitschaufel
erhaelt einen Kabelkanal fuer die drei Motorphasenleitungen.
FDM/PETG, stehend gedruckt.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (
    flange_disk, spigot_male, spigot_female_cut, bolt_circle_positions,
    loft_blade, add_base_chamfer, export_part, find_part, part_filename_stem,
)

MF = P.MODULE_FLANGE
SM = P.STATORMODUL
FAST = P.FASTENER_M3

HUB_OD = SM["hub_od"]
HUB_ID = P.MOTOR["can_od"] + 2 * P.MOTOR_ADAPTER["wall"]
SHELL_ID = P.DUCT_ID
SHELL_OD = P.SHELL_OD


def vane_solid():
    stations = [(s.chord_stator, s.stagger_stator_deg, s.camber_stator_deg)
                for s in P.MEANLINE.stations]
    radii = [s.r_mm for s in P.MEANLINE.stations]
    # Ueberlapp-Stationen an Nabe und Gehaeuse fuer saubere Vereinigung
    stations = [stations[0]] + stations + [stations[-1]]
    radii = [HUB_OD / 2.0 - 1.5] + radii + [SHELL_ID / 2.0 + 1.5]
    return loft_blade(stations, radii)


def build():
    z = 0.0

    # Vorderflansch (weiblich: Nut fuer Einlaufmodul-Zentrierbund). Die
    # Gewindeeinsaetze sitzen im Einlaufmodul-Rueckflansch (Skript 01);
    # hier daher Durchgangsbohrungen.
    model = flange_disk(MF["outer_d"], MF["bore_id"], MF["thickness"],
                         MF["n_bolts"], MF["pcd"], FAST["clearance_hole_d"], origin_z=z)
    model = spigot_female_cut(model, MF["spigot_d"] + MF["spigot_clearance_dia"],
                               MF["spigot_depth"], origin_z=z)
    z += MF["thickness"]

    z_shell_start = z
    shell = (cq.Workplane("XY").workplane(offset=z)
             .circle(SHELL_OD / 2.0).circle(SHELL_ID / 2.0).extrude(SM["axial_laenge"]))
    model = model.union(shell)

    hub = (cq.Workplane("XY").workplane(offset=z)
           .circle(HUB_OD / 2.0).circle(HUB_ID / 2.0).extrude(SM["axial_laenge"]))
    model = model.union(hub)

    z_vane_center = z + SM["axial_laenge"] / 2.0
    vane = vane_solid()
    for i in range(P.Z_STATOR):
        angle = 360.0 * i / P.Z_STATOR
        v = vane.translate((0, 0, z_vane_center)).rotate((0, 0, 0), (0, 0, 1), angle)
        model = model.union(v)

    # Kabelkanal in einer Leitschaufel (einfacher radialer Schlitz, s. Parameterdatei)
    idx = SM["cable_channel_vane_index"]
    angle = math.radians(360.0 * idx / P.Z_STATOR)
    r_len = SHELL_OD / 2.0 - HUB_ID / 2.0 + 4.0
    channel = (cq.Workplane("XY").workplane(offset=z_vane_center - SM["cable_channel_h"] / 2.0)
               .transformed(rotate=(0, 0, math.degrees(angle)))
               .center(HUB_ID / 2.0 - 1.0 + r_len / 2.0, 0)
               .box(r_len, SM["cable_channel_w"], SM["cable_channel_h"],
                    centered=(True, True, False)))
    model = model.cut(channel)

    # Montagepunkt fuer einen Hall- oder Reflexsensor zur Drehzahlmessung:
    # kleiner Gewindeeinsatz-Boss radial auf dem Gehaeuse, mittig ueber
    # der Nabe, 90 Grad versetzt zum Kabelkanal, damit beides unabhaengig
    # zugaenglich bleibt.
    sensor_angle = angle + math.pi / 2.0
    sensor_r = SHELL_OD / 2.0
    ux, uy = math.cos(sensor_angle), math.sin(sensor_angle)
    boss_h = 6.0
    boss = (cq.Workplane("XY").workplane(offset=z_vane_center - 6.0)
            .moveTo(sensor_r * ux, sensor_r * uy)
            .circle(7.0).extrude(12.0))
    model = model.union(boss)
    sensor_plane = cq.Plane(
        origin=((sensor_r + boss_h) * ux, (sensor_r + boss_h) * uy, z_vane_center),
        normal=(-ux, -uy, 0), xDir=(0, 0, 1))
    sensor_hole = cq.Workplane(sensor_plane).circle(FAST["insert_hole_d"] / 2.0) \
        .extrude(FAST["insert_blind_depth"])
    model = model.cut(sensor_hole)

    z += SM["axial_laenge"]

    # Montagebohrungen fuer den Motoradapter an der Nabenrueckseite
    pcd_motor = (HUB_ID + HUB_OD) / 2.0
    cutter = (cq.Workplane("XY").workplane(offset=z - FAST["insert_blind_depth"])
              .pushPoints(bolt_circle_positions(4, pcd_motor))
              .circle(FAST["insert_hole_d"] / 2.0)
              .extrude(FAST["insert_blind_depth"]))
    model = model.cut(cutter)

    # Rueckflansch (maennlich) zum Heckmodul
    rear = flange_disk(MF["outer_d"], MF["bore_id"], MF["thickness"],
                        MF["n_bolts"], MF["pcd"], FAST["insert_hole_d"], origin_z=z)
    model = model.union(rear)
    z += MF["thickness"]
    spigot = spigot_male(MF["spigot_d"], MF["spigot_depth"], origin_z=z, bore_d=MF["bore_id"])
    model = model.union(spigot)
    z += MF["spigot_depth"]

    model = add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Statormodul BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Statormodul")
    export_part(solid, "out/parts", part_filename_stem(part))

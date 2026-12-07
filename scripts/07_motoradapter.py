"""Motoradapter (Rev. 2): einziges Bauteil zwischen dem (stehenden)
Motor-Grundteil und der Statornabe - bei Motorwechsel werden nur dieses
Teil und der Rotoradapter (Skript 05) neu erzeugt.

Scheibe, sitzt buendig in einer Tasche der Statornaben-Stirn. Motor-
schrauben (4x M3, Lochkreis der Grundplatte) von hinten durch den Adapter
in das Motorgewinde, Zugang durch die hohle Statornabe nach Abnehmen des
Heckkegels (Rev. 1: Gewindeeinsaetze im Adapter UND Gewinde im Motor -
nicht verspannbar). Befestigung an der Statornabe mit 4x M3 von vorn
(versenkt). Kabelbohrung ausserhalb der Grundplatte.

Koordinaten: z = 0 = Vorderseite (Motorseite), z = thickness = Rueckseite.
FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import bolt_circle_positions, export_part, find_part, part_filename_stem

MA = P.MOTOR_ADAPTER
MOTOR = P.MOTOR
FAST = P.FASTENER_M3
T = MA["thickness"]


def _holes(pts, d, z0, depth):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2.0).extrude(depth)


def build():
    model = cq.Workplane("XY").circle(MA["od"] / 2.0).extrude(T)
    # Freistich fuer Lagerbuchse / Wellenende des Motors
    model = model.cut(_holes([(0, 0)], 8.0, -1, T + 2))

    motor_pts = bolt_circle_positions(MOTOR["mount_hole_count"], MOTOR["base_mount_pcd"])
    model = model.cut(_holes(motor_pts, FAST["clearance_hole_d"], -1, T + 2))
    model = model.cut(_holes(motor_pts, MA["counterbore_d"], T - MA["counterbore_depth"],
                             MA["counterbore_depth"] + 1))

    stator_pts = bolt_circle_positions(MA["stator_bolt_count"], MA["stator_bolt_pcd"], 45.0)
    model = model.cut(_holes(stator_pts, FAST["clearance_hole_d"], -1, T + 2))
    model = model.cut(_holes(stator_pts, MA["counterbore_d"], -1, MA["counterbore_depth"] + 1))

    a = math.radians(22.5)
    cable = [(MA["cable_hole_r"] * math.cos(a), MA["cable_hole_r"] * math.sin(a))]
    model = model.cut(_holes(cable, MA["cable_hole_d"], -1, T + 2))
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Motoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Motoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

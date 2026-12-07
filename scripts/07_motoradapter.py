"""Motoradapter (Rev. 3): einziges Bauteil zwischen der Motorunterseite
(D-Power BULLET 4108-320 mit integriertem Regler) und der Statornabe - bei
geaenderten Motormassen werden nur dieses Teil und der Rotoradapter
(Skript 05) neu erzeugt (Parameter in params.MOTOR / MOTOR_ADAPTER).

Scheibe Ø48 x 6 in einer Tasche der Statornaben-Stirn. Der Motor steht auf
vier 3 mm hohen Augen um seine Befestigungsschrauben (4x M3 von hinten,
Koepfe in der hohlen Statornabe Ø32). Zwischen den Augen bleibt ein 3 mm
hoher Spalt: dort stroemt die Kuehlluft aus der Statornabe durch das
Mittelfenster Ø16 radial an der Motorunterseite (integrierter Regler)
entlang nach aussen. Durch das Mittelfenster laufen auch die Leitungen,
und Flash-Anschluss / Reverse-Schalter auf der Gehaeuseunterseite sind
nach Abnehmen von Schutzgitter und Heckkegel durch die Statornabe
erreichbar. NTC-Sockel (Rev. 3, Nachtrag): zwischen zwei Augen ein Sockel
mit Tasche fuer eine NTC-Glasperle, 0,4 mm unter der Motorauflage (traegt
nicht); Waermeleitpaste zur Motorunterseite, Leitungen in einer Rinne zum
Mittelfenster. Befestigung an der Statornabe mit 4x M3 von vorn
(Kopfsenkungen, vor dem Motor montiert).

Koordinaten: z = 0 = Oberseite der Augen (Motorauflage),
z = standoff_h + thickness = Rueckseite (Taschenboden). FDM/PETG."""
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
H = MA["standoff_h"]
T = MA["thickness"] + H


def _holes(pts, d, z0, depth):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2.0).extrude(depth)


def build():
    motor_pts = bolt_circle_positions(MOTOR["base_mount_count"], MOTOR["base_mount_pcd"])
    model = cq.Workplane("XY").workplane(offset=H).circle(MA["od"] / 2.0).extrude(MA["thickness"])
    model = model.union(_holes(motor_pts, MA["standoff_d"], 0.0, H + 0.01))
    model = model.cut(_holes([(0, 0)], MA["window_d"], -1, T + 2))
    model = model.cut(_holes(motor_pts, FAST["clearance_hole_d"], -1, T + 2))

    stator_pts = bolt_circle_positions(MA["stator_bolt_count"], MA["stator_bolt_pcd"], 45.0)
    model = model.cut(_holes(stator_pts, FAST["clearance_hole_d"], -1, T + 2))
    model = model.cut(_holes(stator_pts, MA["counterbore_d"], H - 1, MA["counterbore_depth"] + 1))
    # NTC-Sockel
    SE = P.SENSORS
    a = math.radians(SE["ntc_deg"])
    x, y = SE["ntc_r"] * math.cos(a), SE["ntc_r"] * math.sin(a)
    z0 = SE["ntc_top_gap"]
    model = model.union(_holes([(x, y)], SE["ntc_pedestal_d"], z0, H - z0 + 0.01))
    model = model.cut(_holes([(x, y)], SE["ntc_pocket_d"], z0 - 1, SE["ntc_pocket_depth"] + 1))
    g = SE["ntc_wire_groove"]
    groove = (cq.Workplane("XY").workplane(offset=z0 - 1).center(0, 0)
              .rect(SE["ntc_r"], g, centered=(False, True)).extrude(1.0 + 1.0)
              .rotate((0, 0, 0), (0, 0, 1), SE["ntc_deg"]))
    model = model.cut(groove)
    return model


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Motoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Motoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

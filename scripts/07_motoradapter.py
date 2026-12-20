"""Motoradapter (Rev. 3): einziges Bauteil zwischen der Motorunterseite
(D-Power BULLET 4108-320 mit integriertem Regler) und der Statornabe - bei
geaenderten Motormassen werden nur dieses Teil und der Rotoradapter
(Skript 05) neu erzeugt (Parameter in params.MOTOR / MOTOR_ADAPTER).

Scheibe Ø48 x 6 in einer Tasche der Statornaben-Stirn. Der Motor steht auf
vier 3 mm hohen Augen um seine Befestigungsschrauben (4x M3 von hinten,
Koepfe in der hohlen Statornabe Ø32). Zwischen den Augen bleibt ein 3 mm
hoher Spalt: dort stroemt die Kuehlluft aus der Statornabe durch das
Mittelfenster Ø16 radial an der Motorunterseite (integrierter Regler)
entlang nach aussen. Durch das Mittelfenster laufen auch die Leitungen.
Rev. 10 (gemessen): Flash-Anschluss und Reverse-Schalter sitzen am Mantel
des stehenden Reglerteils (17 mm), nicht an der Unterseite. Dieser liegt
ganz im mitdrehenden Nabenmantel des Rotoradapters 05; 07 ist nur die
Scheibe in der Statornabe und hat dort keine Wand fuer Fenster. Zugang
vor dem Einbau oder bei abgenommenem Laufrad (Montageanleitung).
Motorschrauben ISO 4762 M3 x 12: 3,0 mm Einschraubtiefe, Gewindetiefe
gemessen 4 mm. Temperatursensor (Rev. 3, Nachtrag): Durchgangsbohrung Ø6,2
zwischen zwei Augen fuer einen DS18B20 (wasserdichter Fuehler Ø6 oder
TO-92), von hinten durch die hohle Statornabe eingeschoben, Spitze mit
Waermeleitpaste an der Motorunterseite. Rev. 5: drei Nieren r 8-16 mm
zwischen den Augen (nicht beim DS18B20) vergroessern den Eintritt der
Kuehlluft unter den Regler (KUEHLUNG, Bericht 8a). Befestigung an der Statornabe mit 4x M3 von vorn
(Kopfsenkungen, vor dem Motor montiert).

Koordinaten: z = 0 = Oberseite der Augen (Motorauflage),
z = standoff_h + thickness = Rueckseite (Taschenboden). FDM/PETG."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import (bolt_circle_positions, annular_sector, export_part, find_part,
                                 part_filename_stem)

MA = P.MOTOR_ADAPTER
MOTOR = P.MOTOR
FAST = P.FASTENER_M3
H = MA["standoff_h"] + MA.get("standoff_extra", 0.0)   # Rev. 12: 8 mm
T = MA["thickness"] + H


def _holes(pts, d, z0, depth):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2.0).extrude(depth)


def build():
    motor_pts = bolt_circle_positions(MOTOR["base_mount_count"], MOTOR["base_mount_pcd"])
    model = cq.Workplane("XY").workplane(offset=H).circle(MA["od"] / 2.0).extrude(MA["thickness"])
    model = model.union(_holes(motor_pts, MA["standoff_d"], 0.0, H + 0.01))
    model = model.cut(_holes([(0, 0)], MA["window_d"], -1, T + 2))
    model = model.cut(_holes(motor_pts, FAST["clearance_hole_d"], -1, T + 2))
    # Rev. 12: flache Senkung fuer die Motorschrauben auf der Rueckseite (Klemmlaenge -> M3 x 16)
    cb = MA.get("base_screw_cbore", 0.0)
    if cb > 0:
        model = model.cut(_holes(motor_pts, MA["base_screw_cbore_d"], T - cb, cb + 1))

    stator_pts = bolt_circle_positions(MA["stator_bolt_count"], MA["stator_bolt_pcd"], 45.0)
    model = model.cut(_holes(stator_pts, FAST["clearance_hole_d"], -1, T + 2))
    model = model.cut(_holes(stator_pts, MA["counterbore_d"], H - 1, MA["counterbore_depth"] + 1))
    # Durchgangsbohrung fuer den DS18B20
    SE = P.SENSORS
    a = math.radians(SE["temp_deg"])
    model = model.cut(_holes([(SE["temp_r"] * math.cos(a), SE["temp_r"] * math.sin(a))],
                             SE["temp_hole_d"], -1, T + 2))
    # Rev. 5: Nieren zwischen den Augen (nicht beim DS18B20): Kuehlluft aus
    # der Statornabe direkt unter den Regler
    return model.cut(kidneys())


def kidney_angles():
    K = P.KUEHLUNG
    n_all = MOTOR["base_mount_count"]
    angs = [180.0 / n_all + 360.0 * k / n_all for k in range(n_all)]
    angs = [x for x in angs if abs(((x - P.SENSORS["temp_deg"]) + 180.0) % 360.0 - 180.0) > 1.0]
    return angs[:K["kidney_count"]]


def kidneys():
    K = P.KUEHLUNG
    r0, r1 = K["kidney_r"]
    out = None
    for a in kidney_angles():
        k = annular_sector(r0, r1, a - K["kidney_deg"] / 2.0, a + K["kidney_deg"] / 2.0, -1.0, T + 2.0)
        out = k if out is None else out.union(k)
    return out


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Motoradapter BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    part = find_part(P.PARTS, "Motoradapter")
    export_part(solid, "out/parts", part_filename_stem(part))

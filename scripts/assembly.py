"""Baugruppe (Rev. 3): alle Bauteile in Einbaulage, als cq.Assembly nach
STEP exportiert. Die axiale Lage jedes Teils kommt aus params.AXIAL (dort
aus den Bauteilmassen hergeleitet), nicht aus hart kodierten Zahlen.

Zusaetzlich (nicht gedruckt, nur fuer Kollisionspruefung und Viewer) ein
vereinfachtes Motormodell des D-Power BULLET 4108-320 (Haendlermasse
Ø47 x 35,9 mm, Welle Ø4): rotierende Glocke mit Welle vorn, stehender
hinterer Gehaeuseteil mit dem integrierten Regler (Laenge ANNAHME,
params.MOTOR["base_length"]).

Jedes Teil traegt ausserdem einen Explosionsvektor (mm bei 100 %):
Gehaeuse- und Nabenteile wandern entlang der Achse in der Reihenfolge ihrer
axialen Lage (stromauf liegende Teile nach vorn, stromab liegende nach
hinten, Stator-Heckmodul bleibt stehen), die Rotorschaufeln zusaetzlich
gleichmaessig radial nach aussen.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import load_part_module

SCRIPTS = pathlib.Path(__file__).resolve().parent
A = P.AXIAL
MO = P.MOTOR

EXPLODE_STEP = 60.0     # mm je axialer Stufe
EXPLODE_RADIAL = 70.0   # mm radialer Versatz der Rotorschaufeln


def place(shape, z, do_flip=False, rot_z=0.0):
    s = shape.rotate((0, 0, 0), (1, 0, 0), 180) if do_flip else shape
    if rot_z:
        s = s.rotate((0, 0, 0), (0, 0, 1), rot_z)
    return s.translate((0, 0, z))


def motor_parts():
    base_len = MO["base_length"]
    base = (cq.Workplane("XY").workplane(offset=A["motor_base"] - base_len)
            .circle(MO["base_od"] / 2.0).extrude(base_len))
    # 0,5 mm Luftspalt Glocke / stehender Teil (wie im realen Aussenlaeufer)
    bell = (cq.Workplane("XY").workplane(offset=A["bell_front"])
            .circle(MO["bell_od"] / 2.0).extrude(MO["body_length"] - base_len - 0.5))
    shaft_front = (cq.Workplane("XY").workplane(offset=A["bell_front"] - MO["shaft_front"])
                   .circle(MO["shaft_d"] / 2.0).extrude(MO["shaft_front"] + 1.0))
    shaft_rear = (cq.Workplane("XY").workplane(offset=A["motor_base"])
                  .circle(MO["shaft_d"] / 2.0).extrude(max(MO["shaft_rear"], 0.01)))
    # Welle laeuft im stehenden Teil (Lager): im Modell als Bohrung
    base = base.cut(cq.Workplane("XY").workplane(offset=A["motor_base"] - base_len - 1)
                    .circle(MO["shaft_d"] / 2.0 + 0.5).extrude(base_len + 2))
    inner = (cq.Workplane("XY").workplane(offset=A["motor_base"] - base_len - 0.5)
             .circle(MO["shaft_d"] / 2.0).extrude(base_len + 0.5 - 0.5))
    rot = bell.union(shaft_front).union(inner)
    if MO["shaft_rear"] > 0:
        rot = rot.union(shaft_rear)
    return base, rot


def main():
    m = {k: load_part_module(SCRIPTS / f"{k}.py") for k in (
        "01_einlaufmodul", "02_spinner", "03_nabe", "04_schaufel_rotor", "05_rotoradapter",
        "06_stator_heckmodul", "07_motoradapter", "08_heckkegel", "09_schutzgitter")}

    for k in ("einlauf_start", "containment_start", "containment_end", "spinner_tip",
              "nabe_front", "nabe_rear", "bell_front", "stator_offset", "stator_hub_front",
              "vane_center", "strut_center", "stator_hub_rear", "grille_offset"):
        print(f"  {k:20s} z = {A[k]:7.1f}")

    blade = m["04_schaufel_rotor"].build()
    base, bell = motor_parts()
    S = EXPLODE_STEP

    def part(key, name, process, material, order, shape, z, rot=0.0, ex=0.0, rotating=False,
             color=(0.6, 0.6, 0.65, 1.0), **kw):
        d = dict(key=key, name=name, process=process, material=material, montage_order=order,
                 raw_shape=shape, z=z, flip=False, rot_z=rot, color=color, rotating=rotating,
                 explode=[0.0, 0.0, ex * S])
        d.update(kw)
        return d

    parts = [
        part("06_stator_heckmodul", "Stator_Heckmodul", "FDM", "PETG", 1,
             m["06_stator_heckmodul"].build(), A["stator_offset"]),
        part("07_motoradapter", "Motoradapter", "FDM", "PETG", 2,
             m["07_motoradapter"].build(), A["motor_base"], ex=-1,
             color=(0.5, 0.5, 0.55, 1.0)),
        part("00_motor_grundplatte", "Motor_Grundplatte", "Kaufteil", "KAUFTEIL", 3,
             base, 0.0, ex=-2, color=(0.2, 0.2, 0.22, 1.0), purchased=True),
        part("00_motor_glocke", "Motor_Glocke", "Kaufteil", "KAUFTEIL", 3,
             bell, 0.0, ex=-2, rotating=True, color=(0.2, 0.2, 0.22, 1.0), purchased=True),
        part("08_heckkegel", "Heckkegel", "FDM", "PETG", 4,
             m["08_heckkegel"].build(), A["stator_hub_rear"], ex=+2),
        part("03_nabe", "Nabe", "SLS", "PA12", 5,
             m["03_nabe"].build(), A["nabe_front"], ex=-4, rotating=True,
             color=(0.9, 0.5, 0.2, 1.0)),
    ]
    for i in range(P.Z_ROTOR):
        ang = 360.0 * i / P.Z_ROTOR
        p = part(f"04_schaufel_rotor_{i+1}", f"Schaufel_Rotor_{i+1}", "SLS", "PA12", 6,
                 blade, A["blade_stack_z"], rot=ang, ex=-4, rotating=True,
                 color=(0.9, 0.7, 0.3, 1.0), is_blade=True, angle_deg=ang)
        p["explode"][0] = EXPLODE_RADIAL * math.cos(math.radians(ang))
        p["explode"][1] = EXPLODE_RADIAL * math.sin(math.radians(ang))
        parts.append(p)
    parts += [
        part("05_rotoradapter", "Rotoradapter", "SLS", "PA12", 7,
             m["05_rotoradapter"].build(), A["nabe_rear"], ex=-3, rotating=True,
             color=(0.9, 0.5, 0.2, 1.0)),
        part("02_spinner", "Spinner", "FDM", "PETG", 8,
             m["02_spinner"].build(), A["spinner_base"], ex=-5.5, rotating=True,
             color=(0.8, 0.8, 0.85, 1.0)),
        part("01_einlaufmodul", "Einlaufmodul", "FDM", "PETG", 10,
             m["01_einlaufmodul"].build(), A["einlauf_start"], ex=-9),
        part("09_schutzgitter", "Schutzgitter", "FDM", "PETG", 11,
             m["09_schutzgitter"].build(), A["grille_offset"], ex=+3.5,
             color=(0.3, 0.3, 0.3, 1.0)),
    ]

    asm = cq.Assembly()
    for p in parts:
        asm.add(place(p["raw_shape"], p["z"], rot_z=p["rot_z"]), name=p["key"],
                color=cq.Color(*p["color"]))

    info = dict(A)
    info["parts"] = parts
    return asm, info


if __name__ == "__main__":
    asm, info = main()
    out_dir = pathlib.Path("out/assembly")
    out_dir.mkdir(parents=True, exist_ok=True)
    asm.save(str(out_dir / "Baugruppe.step"))
    print(f"\nBaugruppe exportiert nach {out_dir / 'Baugruppe.step'}")

"""Baugruppe: alle Bauteile in Einbaulage, als cq.Assembly nach STEP
exportiert. Die axiale Positionierung wird aus den Bauteilparametern
hergeleitet (Flansch-zu-Flansch-Ketten, Motor-/Adapter-Baulaengen),
nicht hart kodiert - siehe Kommentare.

'Flip' bedeutet: 180-Grad-Drehung um die lokale X-Achse vor der
Translation, damit ein Teil, dessen Geometrie in +Z waechst, in der
Baugruppe entgegen der globalen Z-Richtung (stromauf) zeigt.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import load_part_module, export_part

SCRIPTS = pathlib.Path(__file__).resolve().parent

FL = P.FLANGE_DIFFUSOR
MF = P.MODULE_FLANGE
C = P.CONTAINMENT
E = P.EINLAUFMODUL
SM = P.STATORMODUL
HM = P.HECKMODUL
GM = P.GRILLE_MOUNT
NB = P.NABE


def flip(shape):
    return shape.rotate((0, 0, 0), (1, 0, 0), 180)


def place(shape, z, do_flip=False, rot_z=0.0):
    s = flip(shape) if do_flip else shape
    if rot_z:
        s = s.rotate((0, 0, 0), (0, 0, 1), rot_z)
    return s.translate((0, 0, z))


def main():
    m01 = load_part_module(SCRIPTS / "01_einlaufmodul.py")
    m02 = load_part_module(SCRIPTS / "02_spinner.py")
    m03 = load_part_module(SCRIPTS / "03_nabe.py")
    m04 = load_part_module(SCRIPTS / "04_schaufel_rotor.py")
    m05 = load_part_module(SCRIPTS / "05_deckscheibe.py")
    m06 = load_part_module(SCRIPTS / "06_rotoradapter.py")
    m07 = load_part_module(SCRIPTS / "07_statormodul.py")
    m08 = load_part_module(SCRIPTS / "08_motoradapter.py")
    m09 = load_part_module(SCRIPTS / "09_heckmodul_aussenschale.py")
    m10 = load_part_module(SCRIPTS / "10_heckkegel.py")
    m11 = load_part_module(SCRIPTS / "11_schutzgitter.py")

    # --- axiale Kette (global Z=0 an der Diffusorflansch-Vorderseite) ---
    einlauf_offset = 0.0
    einlauf_len = FL["thickness"] + E["vorlaenge"] + C["length"] + E["nachlaenge"] \
        + MF["thickness"] + MF["spigot_depth"]

    stator_offset = einlauf_offset + einlauf_len
    hub_rear = stator_offset + MF["thickness"] + SM["axial_laenge"]

    heck_offset = stator_offset + MF["thickness"] + SM["axial_laenge"] + MF["thickness"]
    grille_offset = heck_offset + MF["thickness"] + HM["auslass_laenge"]

    motoradapter_offset = hub_rear - m08.BOSS_LEN
    bell_forward_face = motoradapter_offset - P.MOTOR["bell_length"]
    roto_total_len = m06.FLANGE_T + m06.PLUG_LEN
    nabe_rear = bell_forward_face - roto_total_len
    nabe_offset = nabe_rear - NB["length"]
    heckkegel_offset = motoradapter_offset + m08.BOSS_LEN + m08.FLANGE_T

    print(f"Einlaufmodul:   z = {einlauf_offset:7.1f} .. {einlauf_offset+einlauf_len:7.1f}")
    print(f"Containment:    z = {einlauf_offset+FL['thickness']+E['vorlaenge']:7.1f} .. "
          f"{einlauf_offset+FL['thickness']+E['vorlaenge']+C['length']:7.1f}")
    print(f"Nabe (Laufrad): z = {nabe_offset:7.1f} .. {nabe_rear:7.1f}")
    print(f"Statormodul:    z = {stator_offset:7.1f} .. {hub_rear + m08.BOSS_LEN:7.1f}")
    print(f"Heckmodul:      z = {heck_offset:7.1f} .. {grille_offset:7.1f}")

    asm = cq.Assembly()
    asm.add(m01.build(), loc=cq.Location(cq.Vector(0, 0, einlauf_offset)), name="01_Einlaufmodul",
            color=cq.Color(0.6, 0.6, 0.65, 1.0))
    asm.add(place(m02.build(), nabe_offset, do_flip=True), name="02_Spinner",
            color=cq.Color(0.8, 0.8, 0.85, 1.0))
    asm.add(place(m03.build(), nabe_offset), name="03_Nabe", color=cq.Color(0.9, 0.5, 0.2, 1.0))

    blade = m04.build()
    z_slot_center = nabe_offset + NB["length"] - P.BLADE_ROOT["engagement_length"] / 2.0
    for i in range(P.Z_ROTOR):
        angle = 360.0 * i / P.Z_ROTOR
        asm.add(place(blade, z_slot_center, rot_z=angle), name=f"04_Schaufel_Rotor_{i+1}",
                color=cq.Color(0.9, 0.7, 0.3, 1.0))

    asm.add(place(m05.build(), nabe_rear), name="05_Deckscheibe", color=cq.Color(0.9, 0.5, 0.2, 1.0))
    asm.add(place(m06.build(), bell_forward_face, do_flip=True), name="06_Rotoradapter",
            color=cq.Color(0.9, 0.5, 0.2, 1.0))

    asm.add(place(m07.build(), stator_offset), name="07_Statormodul", color=cq.Color(0.6, 0.6, 0.65, 1.0))
    asm.add(place(m08.build(), motoradapter_offset), name="08_Motoradapter", color=cq.Color(0.5, 0.5, 0.55, 1.0))
    asm.add(place(m09.build(), heck_offset), name="09_Heckmodul_Aussenschale",
            color=cq.Color(0.6, 0.6, 0.65, 1.0))
    asm.add(place(m10.build(), heckkegel_offset), name="10_Heckkegel", color=cq.Color(0.6, 0.6, 0.65, 1.0))
    asm.add(place(m11.build(), grille_offset), name="11_Schutzgitter", color=cq.Color(0.3, 0.3, 0.3, 1.0))

    return asm, dict(
        einlauf_offset=einlauf_offset, einlauf_len=einlauf_len,
        containment_start=einlauf_offset + FL["thickness"] + E["vorlaenge"],
        containment_end=einlauf_offset + FL["thickness"] + E["vorlaenge"] + C["length"],
        nabe_offset=nabe_offset, nabe_rear=nabe_rear, z_slot_center=z_slot_center,
        stator_offset=stator_offset, hub_rear=hub_rear, heck_offset=heck_offset,
        grille_offset=grille_offset, motoradapter_offset=motoradapter_offset,
        bell_forward_face=bell_forward_face, heckkegel_offset=heckkegel_offset,
    )


if __name__ == "__main__":
    asm, info = main()
    out_dir = pathlib.Path("out/assembly")
    out_dir.mkdir(parents=True, exist_ok=True)
    asm.save(str(out_dir / "Baugruppe.step"))
    print(f"\nBaugruppe exportiert nach {out_dir / 'Baugruppe.step'}")

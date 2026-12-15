"""Baugruppe (Rev. 4): alle Bauteile in Einbaulage, als cq.Assembly nach
STEP exportiert. Die axiale Lage jedes Teils kommt aus params.AXIAL bzw.
params.COUPLING_AX und scripts/_sockel.py, nicht aus hart kodierten Zahlen.

Zusaetzlich (nicht gedruckt, fuer Kollisionspruefung, Massen und Viewer)
vereinfachte Kaufteile: Motor D-Power BULLET 4108-320 (Haendlermasse
Ø47 x 35,9 mm, Welle Ø4; Glocke rotierend, hinterer Teil mit Regler
stehend), Containment-Blech (Rev. 8: Handkonstruktion
konstruktion-hand/Containmentblech.stp, 2 Halbschalen + 6 Schrauben +
6 Muttern, Laschen seitlich, scripts/_containment_hand.py), Silikonhaut der Kupplung, im Sockel Netzteil
Mean Well LRS-350-24, C14-Einbaustecker, Lochraster mit ESP32-DevKit,
DC/DC-Wandler.

Rev. 4: Kupplung aus Aderkronen (TPU for AMS 68D), PETG-Klemmringen und
Silikonhaut; Ventilatortraeger auf vier 68D-Daempferelementen auf dem
Elektroniksockel (Rev. 4 Nachtrag). Teile mit duct_side=True gehoeren
zum Kanal, frame=True zum Sockel (beide nicht abgestuetzte Masse),
mass_fraction=0,5 = Haut/Daempfer je zur Haelfte.

Explosionsansicht: gestaffelt, Wege aus der Geometrie (scripts/_explosion.py).
"""
import os
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import math
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import load_part_module, tube

SCRIPTS = pathlib.Path(__file__).resolve().parent
A = P.AXIAL
MO = P.MOTOR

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


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def sockel_purchased():
    """Kaufteile im Steuerkasten als vereinfachte Koerper: Netzteil LRS-350-24
    mit Klemmleiste (hinten), C14-Einbaustecker (Koerper + Frontrahmen),
    Lochraster mit ESP32-DevKit, DC/DC-Wandler."""
    from scripts import _sockel as SK
    b = SK.masses_purchased()
    x0, x1, y0, y1, z0, z1 = b["netzteil"]
    td = P.PSU["terminal_depth"]
    psu = _box(x0, x1, y0, y1, z0, z1 - td).union(_box(x0 + 2.0, x1 - 2.0, y0, y1 - 4.0, z1 - td, z1))
    fu, fw = SK.psu_fan_uw()
    psu = psu.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(P.PSU["fan_d"] / 2 - 3, 1.0,
                                                                 cq.Vector(SK.X(fu), y1 - 0.8, SK.Z(fw)),
                                                                 cq.Vector(0, 1, 0))))
    c14 = _box(*b["c14"]).union(_box(*b["c14_front"]))
    perf = _box(*b["lochraster"]).union(_box(*b["esp32"]))
    for (u, w) in SK.perf_holes_uw():
        perf = perf.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
            1.1, 3, cq.Vector(SK.X(u), b["lochraster"][2] - 1, SK.Z(w)), cq.Vector(0, 1, 0))))
    dcdc = _box(*b["dcdc"])
    return psu, c14, perf, dcdc


def main():
    from scripts import _explosion as EX
    m = {k: load_part_module(SCRIPTS / f"{k}.py") for k in (
        "01_einlaufmodul", "02_spinner", "03_nabe", "04_schaufel_rotor", "05_rotoradapter",
        "06A_statorstueck", "06B_heckstueck", "06D_zentrierhuelse_nabe", "07_motoradapter", "08_heckkegel", "09_schutzgitter",
        "14_klemmring_diffusor", "15_klemmring_ventilator", "16_aderkrone_diffusor",
        "17_aderkrone_ventilator", "18_daempferelement", "20_ventilatortraeger",
        "21_fussplatte", "22_steuerkasten", "23_kastendeckel",
        "25_kabelkanal", "26_kabelkanal_deckel", "27_zugentlastung", "28_beruehrungsschutz_230v",
        "29_fuss", "33_notaus_platte", "34_anschlussring", "35_austrittsdiffusor_vorn",
        "36_austrittsdiffusor_hinten", "37_diffusorsattel_vorn", "38_diffusorsattel_hinten", "39_unterlegplatte")}
    KA, K = P.COUPLING_AX, P.COUPLING

    for k in ("einlauf_start", "containment_start", "containment_end", "spinner_tip",
              "nabe_front", "nabe_rear", "bell_front", "stator_offset", "stator_hub_front",
              "vane_center", "strut_center", "stator_hub_rear", "grille_offset"):
        print(f"  {k:20s} z = {A[k]:7.1f}")

    blade = m["04_schaufel_rotor"].build()
    base, bell = motor_parts()

    def part(key, name, process, material, order, shape, z, rot=0.0, rotating=False,
             color=(0.6, 0.6, 0.65, 1.0), **kw):
        d = dict(key=key, name=name, process=process, material=material, montage_order=order,
                 raw_shape=shape, z=z, flip=False, rot_z=rot, color=color, rotating=rotating)
        d.update(kw)
        return d

    parts = [
        # Rev. 11: 06 geteilt; 06D liegt in den Senkungen beider Naben
        part("06A_statorstueck", "Statorstueck", "FDM", "PETG", 1,
             m["06A_statorstueck"].build(), A["stator_offset"]),
        part("06D_zentrierhuelse_nabe", "Zentrierhuelse_Nabe", "FDM", "PETG", 1,
             m["06D_zentrierhuelse_nabe"].build(), A["stator_offset"], color=(0.3, 0.55, 0.8, 1.0)),
        part("06B_heckstueck", "Heckstueck", "FDM", "PETG", 1,
             m["06B_heckstueck"].build(), A["stator_offset"]),
        part("07_motoradapter", "Motoradapter", "FDM", "PETG", 2,
             m["07_motoradapter"].build(), A["motor_base"], color=(0.5, 0.5, 0.55, 1.0)),
        part("00_motor_grundplatte", "Motor_Grundplatte", "Kaufteil", "KAUFTEIL", 3,
             base, 0.0, color=(0.2, 0.2, 0.22, 1.0), purchased=True, group="motor"),
        part("00_motor_glocke", "Motor_Glocke", "Kaufteil", "KAUFTEIL", 3,
             bell, 0.0, rotating=True, color=(0.2, 0.2, 0.22, 1.0), purchased=True, group="motor"),
        part("08_heckkegel", "Heckkegel", "FDM", "PETG", 4,
             m["08_heckkegel"].build(), A["stator_hub_rear"]),
        part("03_nabe", "Nabe", "SLS", "PA12", 5,
             m["03_nabe"].build(), A["nabe_front"], rotating=True, color=(0.9, 0.5, 0.2, 1.0)),
    ]
    for i in range(P.Z_ROTOR):
        ang = 360.0 * i / P.Z_ROTOR
        parts.append(part(f"04_schaufel_rotor_{i+1}", f"Schaufel_Rotor_{i+1}", "SLS", "PA12", 6,
                          blade, A["blade_stack_z"], rot=ang, rotating=True,
                          color=(0.9, 0.7, 0.3, 1.0), is_blade=True, angle_deg=ang))
    from scripts import _containment_hand as CHM
    ch = CHM.parts()
    steel = (0.62, 0.64, 0.68, 1.0)
    parts += [
        part("05_rotoradapter", "Rotoradapter", "SLS", "PA12", 7,
             m["05_rotoradapter"].build(), A["nabe_rear"], rotating=True, color=(0.9, 0.5, 0.2, 1.0)),
        part("02_spinner", "Spinner", "FDM", "PETG", 8,
             m["02_spinner"].build(), A["spinner_base"], rotating=True, color=(0.8, 0.8, 0.85, 1.0)),
        part("00_containment_oben", "Containment_Halbschale_oben", "Blech (Handkonstruktion)",
             "STAHLBLECH_VERZINKT", 9, ch["00_containment_oben"], 0.0, purchased=True, hand=True,
             color=steel, group="containment"),
        part("00_containment_unten", "Containment_Halbschale_unten", "Blech (Handkonstruktion)",
             "STAHLBLECH_VERZINKT", 9, ch["00_containment_unten"], 0.0, purchased=True, hand=True,
             color=steel, group="containment"),
        part("00_containment_schrauben", "Containment_Schrauben_M3x8", "Kaufteil", "STAHL", 9,
             ch["00_containment_schrauben"], 0.0, purchased=True, color=(0.25, 0.25, 0.27, 1.0),
             group="containment"),
        part("00_containment_muttern", "Containment_Muttern_M3", "Kaufteil", "STAHL", 9,
             ch["00_containment_muttern"], 0.0, purchased=True, color=(0.25, 0.25, 0.27, 1.0),
             group="containment"),
        # Rev. 9: Warnschild "Berstgefahr" auf dem Containmentblech in der Rotorebene (geklebt, gebogen)
        part("41_warnschild_berstgefahr", "Warnschild_Berstgefahr", "FDM", "PETG", 9,
             load_part_module(SCRIPTS / "41_warnschild_berstgefahr.py").build_montiert(), 0.0,
             color=(0.98, 0.78, 0.0, 1.0), group="containment"),
        part("01_einlaufmodul", "Einlaufmodul", "FDM", "PETG", 10,
             m["01_einlaufmodul"].build(), A["einlauf_start"]),
        part("09_schutzgitter", "Schutzgitter", "FDM", "PETG", 11,
             m["09_schutzgitter"].build(), A["grille_offset"], color=(0.3, 0.3, 0.3, 1.0)),
    ]

    # --- Kupplung (Rev. 4) ---
    skin = (cq.Workplane("XY").workplane(offset=KA["skin"][0])
            .circle(KA["r_skin_o"]).circle(K["r_skin"]).extrude(KA["skin"][1] - KA["skin"][0]))
    parts += [
        part("16_aderkrone_diffusor", "Aderkrone_Diffusor", "FDM", "TPU68D", 12,
             m["16_aderkrone_diffusor"].build(), KA["diffusor_face"], duct_side=True),
        part("14_klemmring_diffusor", "Klemmring_Diffusor", "FDM", "PETG", 12,
             m["14_klemmring_diffusor"].build(), KA["ring_a"][0], duct_side=True,
             color=(0.45, 0.47, 0.5, 1.0)),
        part("00_gummihaut", "Silikonhaut", "Kaufteil", "GUMMI", 13, skin, 0.0,
             purchased=True, mass_fraction=0.5),
        part("17_aderkrone_ventilator", "Aderkrone_Ventilator", "FDM", "TPU68D", 12,
             m["17_aderkrone_ventilator"].build().mirror("XY"), 0.0),
        part("15_klemmring_ventilator", "Klemmring_Ventilator", "FDM", "PETG", 12,
             m["15_klemmring_ventilator"].build().mirror("XY"), KA["ring_b"][1],
             color=(0.45, 0.47, 0.5, 1.0)),
    ]

    # --- Traeger, Daempfer (Rev. 4) ---
    D, ST = P.DAMPER, P.STAND
    parts.append(part("20_ventilatortraeger", "Ventilatortraeger", "FDM", "PETG", 14,
                      m["20_ventilatortraeger"].build(), 0.0, color=(0.5, 0.5, 0.55, 1.0)))
    dmp = m["18_daempferelement"].build()
    y_c = ST["lug_y"] - ST["plate_t"] - D["height"] / 2.0
    for i, (x, z) in enumerate(m["20_ventilatortraeger"].damper_points()):
        parts.append(part(f"18_daempferelement_{i+1}", f"Daempferelement_{i+1}", "FDM", "TPU68D", 15,
                          dmp.translate((x, y_c, 0)), z, mass_fraction=0.5))
    relief = m["27_zugentlastung"].build()
    for i, (x, z) in enumerate(m["20_ventilatortraeger"].relief_points()):
        parts.append(part(f"27_zugentlastung_{i+1}", f"Zugentlastung_Ventilator_{i+1}", "FDM", "PETG", 16,
                          relief.translate((x, ST["lug_y"], z)), 0.0))

    # --- Aufstellung (Rev. 5): Fussplatte + Steuerkasten ---
    from scripts import _sockel as SK
    sock = dict(frame=True)
    grey = (0.32, 0.33, 0.36, 1.0)
    foot = m["29_fuss"].build()
    parts.append(part("21_fussplatte", "Fussplatte", "FDM", "PETG", 13, m["21_fussplatte"].build(), 0.0,
                      color=(0.45, 0.47, 0.5, 1.0), **sock))
    for i, (x, z) in enumerate(P.FUSSPLATTE["feet"]):
        parts.append(part(f"29_fuss_p{i+1}", f"Fuss_Platte_{i+1}", "FDM", "TPU68D", 12,
                          foot.translate((x, P.TABLE_Y, z)), 0.0, **sock))
    parts.append(part("22_steuerkasten", "Steuerkasten", "FDM", "PETG", 20, m["22_steuerkasten"].build(), 0.0,
                      color=grey, **sock))
    for i, (u, w) in enumerate(P.KASTEN["feet_uw"]):
        parts.append(part(f"29_fuss_k{i+1}", f"Fuss_Kasten_{i+1}", "FDM", "TPU68D", 21,
                          foot.translate((P.KASTEN["x0"] + u, P.TABLE_Y, P.KASTEN["z0"] + w)), 0.0, **sock))
    psu, c14, perf, dcdc = sockel_purchased()
    parts += [
        part("00_netzteil", "Netzteil_LRS-350-24", "Kaufteil", "KAUFTEIL", 22, psu, 0.0,
             purchased=True, color=(0.72, 0.74, 0.76, 1.0), **sock),
        part("00_c14_einbaustecker", "C14_Einbaustecker_Schalter_Sicherung", "Kaufteil", "ELEKTRONIK", 22,
             c14, 0.0, purchased=True, color=(0.1, 0.1, 0.1, 1.0), **sock),
        part("00_lochraster_esp32", "ESP32_Platine_40x60", "Kaufteil", "ELEKTRONIK", 23, perf, 0.0,
             purchased=True, color=(0.1, 0.45, 0.25, 1.0), group="lochraster", **sock),
        part("00_dcdc", "DC_DC_24V_5V", "Kaufteil", "ELEKTRONIK", 23, dcdc, 0.0,
             purchased=True, color=(0.1, 0.25, 0.6, 1.0), **sock),
        part("28_beruehrungsschutz_230v", "Beruehrungsschutz_230V", "FDM", "PETG", 24,
             m["28_beruehrungsschutz_230v"].build(), 0.0, color=(0.85, 0.2, 0.15, 1.0), **sock),
        part("23_kastendeckel", "Kastendeckel", "FDM", "PETG", 26, m["23_kastendeckel"].build(), 0.0,
             color=(0.45, 0.47, 0.5, 1.0), group="kastendeckel", **sock),
        # Rev. 8: 4,0-Zoll-Touchdisplay von innen an die Blende des Deckels geschraubt,
        # Flachkabel zum Wannenstecker auf der Lochrasterplatine (Masse/Lage ANNAHME)
        part("00_display", "Touchdisplay_4_Zoll", "Kaufteil", "ELEKTRONIK", 26, SK.display_body(), 0.0,
             purchased=True, color=(0.05, 0.06, 0.08, 1.0), group="kastendeckel", **sock),
        part("00_display_stecker", "Wannenstecker_2x7_Display", "Kaufteil", "ELEKTRONIK", 23,
             SK.display_plug_box(), 0.0, purchased=True, color=(0.15, 0.15, 0.15, 1.0), group="lochraster",
             **sock),
    ]
    # --- Rev. 6: Not-Aus-Platte an der Bedienseite ---
    parts.append(part("33_notaus_platte", "Notaus_Platte", "FDM", "PETG", 27, m["33_notaus_platte"].build(), 0.0,
                      color=(0.85, 0.72, 0.1, 1.0), **sock))
    nl = SK.notaus_lage()
    for i, (x, z) in enumerate(nl["feet"]):
        parts.append(part(f"29_fuss_n{i+1}", f"Fuss_Notaus_{i+1}", "FDM", "TPU68D", 27,
                          foot.translate((x, P.TABLE_Y, z)), 0.0, **sock))
    parts.append(part("00_notaus", "Notaus_Zwischenstecker", "Kaufteil", "KAUFTEIL", 27, SK.notaus_koerper(), 0.0,
                      purchased=True, color=(0.8, 0.1, 0.1, 1.0), **sock))
    # --- Rev. 7: Austrittsdiffusor (A1 der Messeinrichtung) ---
    from scripts import _austritt as AU
    SA = P.DIFFUSORSATTEL
    parts.append(part("34_anschlussring", "Anschlussring", "FDM", "PETG", 11, m["34_anschlussring"].build(), 0.0,
                      color=(0.3, 0.3, 0.3, 1.0)))
    parts.append(part("00_manschette_austritt", "Manschette_Austrittsdiffusor", "Kaufteil", "GUMMI", 30,
                      AU.manschette(), 0.0, purchased=True, mass_fraction=0.5, color=(0.85, 0.3, 0.2, 1.0)))
    dif = dict(diffusor=True)
    lightblue = (0.55, 0.7, 0.85, 1.0)
    parts += [
        part("35_austrittsdiffusor_vorn", "Austrittsdiffusor_vorn", "FDM", "PETG", 29,
             m["35_austrittsdiffusor_vorn"].build(), 0.0, color=lightblue, **dif),
        part("36_austrittsdiffusor_hinten", "Austrittsdiffusor_hinten", "FDM", "PETG", 29,
             m["36_austrittsdiffusor_hinten"].build(), 0.0, color=lightblue, **dif),
        part("37_diffusorsattel_vorn", "Diffusorsattel_vorn", "FDM", "PETG", 28,
             m["37_diffusorsattel_vorn"].build(), 0.0, color=(0.45, 0.47, 0.5, 1.0), **dif),
        part("38_diffusorsattel_hinten", "Diffusorsattel_hinten", "FDM", "PETG", 28,
             m["38_diffusorsattel_hinten"].build(), 0.0, color=(0.45, 0.47, 0.5, 1.0), **dif),
    ]
    shim = m["39_unterlegplatte"].build()
    y_f = P.TABLE_Y + SA["shim_n"] * SA["shim_t"]
    for i, (x, z) in enumerate(AU.foot_points()):
        parts.append(part(f"29_fuss_d{i+1}", f"Fuss_Diffusorsattel_{i+1}", "FDM", "TPU68D", 28,
                          foot.translate((x, y_f, z)), 0.0, **dif))
        for j in range(SA["shim_n"]):
            parts.append(part(f"39_unterlegplatte_{i+1}_{j+1}", f"Unterlegplatte_{i+1}_{j+1}", "FDM", "PETG", 28,
                              shim.translate((x, P.TABLE_Y + j * SA["shim_t"], z)), 0.0,
                              color=(0.6, 0.6, 0.6, 1.0), group=f"unterleg_f{i+1}", **dif))
    # Unterlegplatten unter den Laschen: so viele wie unter den Fuessen + Fusshoehe
    for i, (x, z) in enumerate(AU.lug_points()):
        for j in range(SA["shim_n"] + SA["lug_shims"]):
            parts.append(part(f"39_unterlegplatte_l{i+1}_{j+1}", f"Unterlegplatte_Lasche_{i+1}_{j+1}", "FDM", "PETG", 28,
                              shim.translate((x, P.TABLE_Y + j * SA["shim_t"], z)), 0.0,
                              color=(0.6, 0.6, 0.6, 1.0), group=f"unterleg_l{i+1}", **dif))
    duct, lid = m["25_kabelkanal"].build(), m["26_kabelkanal_deckel"].build()
    for i, (ax, fix, a0, v0) in enumerate(P.DUCT["segments"]):
        for key, shp, nm in (("25_kabelkanal", duct, "Kabelkanal"), ("26_kabelkanal_deckel", lid, "Kabelkanal_Deckel")):
            if ax == "u":
                pl = shp.translate((SK.X(a0), SK.Y(v0), SK.Z(fix)))
            else:
                pl = shp.rotate((0, 0, 0), (0, 1, 0), -90).translate((SK.X(fix), SK.Y(v0), SK.Z(a0)))
            parts.append(part(f"{key}_{i+1}", f"{nm}_{i+1}", "FDM", "PETG", 23 if key.startswith("25") else 24,
                              pl, 0.0, **sock))

    asm = cq.Assembly()
    for p in parts:
        asm.add(place(p["raw_shape"], p["z"], rot_z=p["rot_z"]), name=p["key"],
                color=cq.Color(*p["color"]))

    # Explosion: Wege aus den Begrenzungsquadern in Einbaulage
    aabbs = {}
    for p in parts:
        bb = place(p["raw_shape"], p["z"], rot_z=p["rot_z"]).val().BoundingBox()
        aabbs[p["key"]] = ((bb.xmin, bb.ymin, bb.zmin), (bb.xmax, bb.ymax, bb.zmax))
    if os.environ.get("EXPLODE_DUMP"):
        import pickle
        pickle.dump(aabbs, open(os.environ["EXPLODE_DUMP"], "wb"))
    stg, dist, seg = EX.plan(aabbs, sheet_t=P.CONTAINMENT["sheet_thickness"])
    for p in parts:
        p["explode_segments"] = seg[p["key"]]
    info = dict(A)
    info["parts"] = parts
    info["explosion"] = dict(stages=[dict(name=s_["name"], keys=s_["keys"], s=round(d_, 1))
                                     for s_, d_ in zip(stg, dist)])
    return asm, info


if __name__ == "__main__":
    asm, info = main()
    out_dir = pathlib.Path("out/assembly")
    out_dir.mkdir(parents=True, exist_ok=True)
    asm.save(str(out_dir / "Baugruppe.step"))
    print(f"\nBaugruppe exportiert nach {out_dir / 'Baugruppe.step'}")
    print("Explosion (Stufe: Weg mm):")
    for s_ in info["explosion"]["stages"]:
        print(f"  {s_['name']:28s} {s_['s']:7.1f}")

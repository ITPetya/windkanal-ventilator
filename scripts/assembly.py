"""Baugruppe (Rev. 4): alle Bauteile in Einbaulage, als cq.Assembly nach
STEP exportiert. Die axiale Lage jedes Teils kommt aus params.AXIAL bzw.
params.COUPLING_AX und scripts/_gestell.py, nicht aus hart kodierten Zahlen.

Zusaetzlich (nicht gedruckt, fuer Kollisionspruefung, Massen und Viewer)
vereinfachte Kaufteile: Motor D-Power BULLET 4108-320 (Haendlermasse
Ø47 x 35,9 mm, Welle Ø4; Glocke rotierend, hinterer Teil mit Regler
stehend), Containment-Blech, Gummihaut der Kupplung, Grundgestell aus
Alu-Profil 20x20 mit Geraetefuessen, Netzteil Mean Well GST360A24-C6P,
Elektronik im Gehaeuse, Not-Aus-Pilztaster.

Rev. 4: Kupplung aus Aderkronen (TPU for AMS 68D), PETG-Klemmringen und
Gummihaut; Ventilatortraeger auf vier 68D-Daempferelementen auf dem
gemeinsamen Grundgestell mit Elektronik. Teile mit duct_side=True gehoeren
zum Kanal, frame=True zum Grundgestell (beide nicht abgestuetzte Masse),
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


def profile_2020(length, axis):
    """Alu-Profil 20 x 20 Nut 6 (vereinfacht: Quadrat mit vier Nuten und
    Mittelbohrung), Laenge entlang 'axis' ab 0, Querschnitt um 0."""
    pr = P.FRAME["profile"]
    sec = (cq.Workplane("XY").rect(pr, pr).extrude(length)
           .cut(cq.Workplane("XY").circle(2.1).extrude(length)))
    for (dx, dy, w, h) in ((pr / 2 - 3, 0, 6.2, 6.2), (-pr / 2 + 3, 0, 6.2, 6.2),
                           (0, pr / 2 - 3, 6.2, 6.2), (0, -pr / 2 + 3, 6.2, 6.2)):
        sec = sec.cut(cq.Workplane("XY").center(dx, dy).rect(w, h).extrude(length))
    if axis == "x":
        return sec.rotate((0, 0, 0), (0, 1, 0), 90)
    return sec


def frame_parts():
    """Grundgestell (ein Teil), Netzteil, Elektronik-Einbauten, Not-Aus-Taster."""
    from scripts import _gestell as G
    pr = P.FRAME["profile"]
    yc = G.TOP - pr / 2.0
    frame = None
    for (x, z0, z1) in G.rails():
        r = profile_2020(z1 - z0, "z").translate((x, yc, z0))
        frame = r if frame is None else frame.union(r)
    for (z, x0, x1) in G.crossbars():
        frame = frame.union(profile_2020(x1 - x0, "x").translate((x0, yc, z)))
    for (x, z) in G.feet():
        frame = frame.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(
            P.FRAME["foot_d"] / 2.0, P.FRAME["foot_h"], cq.Vector(x, G.TOP - pr - P.FRAME["foot_h"], z),
            cq.Vector(0, 1, 0))))
    x0, x1, y0, y1, z0, z1 = G.psu_box()
    psu = _box(x0, x1, y0, y1, z0, z1).edges("|Z").fillet(6)
    psu = psu.cut(_box((x0 + x1) / 2 - 12, (x0 + x1) / 2 + 12, y0 + 12, y0 + 30, z1 - 8, z1 + 1))  # C14
    psu = psu.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(
        4.5, 8, cq.Vector(P.FRAME["relief_psu_x"] + 1.0, y0 + 9.0, z0 - 8), cq.Vector(0, 0, 1))))  # Ausgangsleitung
    m22 = load_part_module(SCRIPTS / "22_elektronikgehaeuse.py")
    inner = {k: _box(*v) for k, v in m22.layout().items()}
    ex0, ex1, ey0, ey1, ez0, ez1 = G.estop_box()
    xc, zc = (ex0 + ex1) / 2, (ez0 + ez1) / 2
    btn = (cq.Workplane("XY").add(cq.Solid.makeCylinder(13.0, 14, cq.Vector(xc, ey1, zc), cq.Vector(0, 1, 0)))
           .union(cq.Workplane("XY").add(cq.Solid.makeCylinder(20.0, 12, cq.Vector(xc, ey1 + 14, zc),
                                                                cq.Vector(0, 1, 0))))
           .union(cq.Workplane("XY").add(cq.Solid.makeCylinder(10.9, 32, cq.Vector(xc, ey1 - 32, zc),
                                                                cq.Vector(0, 1, 0)))))
    return frame, psu, inner, btn


def main():
    from scripts import _gestell as G
    from scripts import _explosion as EX
    m = {k: load_part_module(SCRIPTS / f"{k}.py") for k in (
        "01_einlaufmodul", "02_spinner", "03_nabe", "04_schaufel_rotor", "05_rotoradapter",
        "06_stator_heckmodul", "07_motoradapter", "08_heckkegel", "09_schutzgitter",
        "14_klemmring_diffusor", "15_klemmring_ventilator", "16_aderkrone_diffusor",
        "17_aderkrone_ventilator", "18_daempferelement", "20_ventilatortraeger",
        "21_netzteilhalter", "22_elektronikgehaeuse", "23_elektronikdeckel", "24_notaus_gehaeuse",
        "25_kabelkanal", "26_kabelkanal_deckel", "27_zugentlastung")}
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
        part("06_stator_heckmodul", "Stator_Heckmodul", "FDM", "PETG", 1,
             m["06_stator_heckmodul"].build(), A["stator_offset"]),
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
    t_sheet = P.CONTAINMENT["sheet_thickness"]
    od_c = P.CONTAINMENT_BLANK["od_casing"]
    blech = tube(od_c + 2 * t_sheet, od_c, P.CONTAINMENT_BLANK["blank_height"],
                 origin_z=A["containment_start"])
    parts += [
        part("05_rotoradapter", "Rotoradapter", "SLS", "PA12", 7,
             m["05_rotoradapter"].build(), A["nabe_rear"], rotating=True, color=(0.9, 0.5, 0.2, 1.0)),
        part("02_spinner", "Spinner", "FDM", "PETG", 8,
             m["02_spinner"].build(), A["spinner_base"], rotating=True, color=(0.8, 0.8, 0.85, 1.0)),
        part("00_containment_blech", "Containment_Blech", "Blech, gerollt", "STAHLBLECH_VERZINKT", 9,
             blech, 0.0, purchased=True),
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
        part("00_gummihaut", "Gummihaut", "Kaufteil", "GUMMI", 13, skin, 0.0,
             purchased=True, mass_fraction=0.5),
        part("17_aderkrone_ventilator", "Aderkrone_Ventilator", "FDM", "TPU68D", 12,
             m["17_aderkrone_ventilator"].build().mirror("XY"), 0.0),
        part("15_klemmring_ventilator", "Klemmring_Ventilator", "FDM", "PETG", 12,
             m["15_klemmring_ventilator"].build().mirror("XY"), KA["ring_b"][1],
             color=(0.45, 0.47, 0.5, 1.0)),
    ]

    # --- Traeger, Daempfer, Grundgestell, Elektronik ---
    D, ST = P.DAMPER, P.STAND
    parts.append(part("20_ventilatortraeger", "Ventilatortraeger", "FDM", "PETG", 14,
                      m["20_ventilatortraeger"].build(), 0.0, color=(0.5, 0.5, 0.55, 1.0)))
    dmp = m["18_daempferelement"].build()
    y_c = ST["lug_y"] - ST["plate_t"] - D["height"] / 2.0
    for i, (x, z) in enumerate(m["20_ventilatortraeger"].damper_points()):
        parts.append(part(f"18_daempferelement_{i+1}", f"Daempferelement_{i+1}", "FDM", "TPU68D", 15,
                          dmp.translate((x, y_c, 0)), z, mass_fraction=0.5))
    relief = m["27_zugentlastung"].build()
    rz0 = G.crossbars()[0][0]
    parts.append(part("27_zugentlastung_1", "Zugentlastung_Netzteil", "FDM", "PETG", 17,
                      relief.rotate((0, 0, 0), (0, 1, 0), 90).translate((P.FRAME["relief_psu_x"], G.TOP, rz0)), 0.0,
                      frame=True))
    for i, (x, z) in enumerate(m["20_ventilatortraeger"].relief_points()):
        parts.append(part(f"27_zugentlastung_{i+2}", f"Zugentlastung_Ventilator_{i+1}", "FDM", "PETG", 16,
                          relief.translate((x, ST["lug_y"], z)), 0.0))
    frame, psu, inner, btn = frame_parts()
    parts += [
        part("00_grundgestell", "Grundgestell", "Kaufteil", "ALU", 16, frame, 0.0,
             purchased=True, frame=True),
        part("00_netzteil", "Netzteil_GST360A24", "Kaufteil", "KAUFTEIL", 17, psu, 0.0,
             purchased=True, frame=True),
        part("22_elektronikgehaeuse", "Elektronikgehaeuse", "FDM", "PETG", 17,
             m["22_elektronikgehaeuse"].build(), 0.0, frame=True),
        part("00_platine", "Steuerplatine_ESP32_INA226", "Kaufteil", "ELEKTRONIK", 18, inner["platine"], 0.0,
             purchased=True, frame=True),
        part("00_relais", "Leistungsrelais", "Kaufteil", "ELEKTRONIK", 18, inner["relais"], 0.0,
             purchased=True, frame=True),
        part("00_wandler", "Wandler_24V_5V", "Kaufteil", "ELEKTRONIK", 18, inner["wandler"], 0.0,
             purchased=True, frame=True),
        part("23_elektronikdeckel", "Elektronikdeckel", "FDM", "PETG", 19,
             m["23_elektronikdeckel"].build(), 0.0, frame=True),
        part("24_notaus_gehaeuse", "NotAus_Gehaeuse", "FDM", "PETG_GELB", 17,
             m["24_notaus_gehaeuse"].build(), 0.0, frame=True),
        part("00_notaus_taster", "NotAus_Pilztaster", "Kaufteil", "NOTAUS", 18, btn, 0.0,
             purchased=True, frame=True),
    ]
    holder = m["21_netzteilhalter"].build()
    x0, x1 = P.FRAME["psu_x"]
    for i, z in enumerate(G.psu_holder_z()):
        parts.append(part(f"21_netzteilhalter_{i+1}", f"Netzteilhalter_{i+1}", "FDM", "PETG", 18,
                          holder.translate(((x0 + x1) / 2.0, G.TOP, 0)), z, frame=True))
    duct, lid = m["25_kabelkanal"].build(), m["26_kabelkanal_deckel"].build()
    for i, (ax, fix, a0, a1) in enumerate(G.duct_segments()):
        for key, shp, nm in (("25_kabelkanal", duct, "Kabelkanal"), ("26_kabelkanal_deckel", lid, "Kabelkanal_Deckel")):
            if ax == "x":
                pl = shp.translate((a0, G.TOP, fix))
            else:
                pl = shp.rotate((0, 0, 0), (0, 1, 0), -90).translate((fix, G.TOP, a0))
            parts.append(part(f"{key}_{i+1}", f"{nm}_{i+1}", "FDM", "PETG", 17 if key.startswith("25") else 19,
                              pl, 0.0, frame=True))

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

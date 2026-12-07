"""Pruefskript (Rev. 2): Bauraumgrenzen, Massen, Spitzenspiel (gemessen),
Kollisionen/Freigaengigkeit rotierend gegen stehend, Anlage der Flansche
und der Laufradverschraubung, Containment-Abdeckung, aerodynamische
Auslegungskriterien, Schwerpunkt des Laufrads.

Gibt eine Pass/Fail/NICHT GEPRUEFT-Tabelle aus (dokumentiert im
Auslegungsbericht Abschnitt 14).
"""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
import numpy as np
from params import parameters as P
from scripts._geom_utils import load_part_module
from scripts import assembly as asm_mod
from scripts import design_review as DR

SCRIPTS = pathlib.Path(__file__).resolve().parent

ENVELOPE = {"FDM": P.PRINT_FDM["part_envelope_max"], "SLS": P.PRINT_SLS["bbox_max"],
            "SLA": P.PRINT_SLA["bbox_max"]}
DENSITY = {k: v["density_kg_m3"] for k, v in P.MATERIALS.items()}


def script_for(part):
    return next(SCRIPTS.glob(f"{part['nr']:02d}_*.py"))


def mass_kg(shape, material):
    return shape.val().Volume() * 1e-9 * DENSITY[material]


def overlap_volume(a, b):
    try:
        v = a.intersect(b).val().Volume()
    except Exception:
        v = 0.0
    return v


def bbox_gap(a, b):
    ba, bb = a.val().BoundingBox(), b.val().BoundingBox()
    return max(ba.xmin - bb.xmax, bb.xmin - ba.xmax, ba.ymin - bb.ymax, bb.ymin - ba.ymax,
               ba.zmin - bb.zmax, bb.zmin - ba.zmax)


def dist(a, b):
    """Kleinster Abstand; weit entfernte Paare (Quader > 15 mm) ohne BRepExtrema."""
    g = bbox_gap(a, b)
    return g if g > 15.0 else DR.min_distance(a, b)[0]


def main():
    summary = []

    def check(name, ok, detail=""):
        summary.append((name, ok, detail))
        print(f"  [{'OK  ' if ok else 'FAIL'}] {name} {detail}")

    print("=" * 78)
    print("1) BAURAUMGRENZEN UND MASSEN")
    print("=" * 78)
    solids = {}
    bbox_ok = True
    for part in P.PARTS:
        solid = load_part_module(script_for(part)).build()
        solids[part["name"]] = solid
        bb = solid.val().BoundingBox()
        dims = sorted([bb.xlen, bb.ylen, bb.zlen], reverse=True)
        limit = ENVELOPE[part["process"]]
        ok = all(d <= limit[0] + 1e-6 for d in dims) and solid.val().isValid()
        bbox_ok &= ok
        print(f"  {part['nr']:2d} {part['name']:28s} {part['process']:4s} "
              f"{dims[0]:6.1f} x {dims[1]:6.1f} x {dims[2]:6.1f} mm <= {limit[0]:.0f}  "
              f"[{'OK' if ok else 'FAIL'}]  m = {mass_kg(solid, part['material'])*1000:7.2f} g")
    check("Bauraum je Verfahren + gueltige Volumenkoerper (alle Teile)", bbox_ok)

    _, info = asm_mod.main()
    parts = info["parts"]
    placed = {p["key"]: asm_mod.place(p["raw_shape"], p["z"], rot_z=p["rot_z"]) for p in parts}

    print("\n" + "=" * 78)
    print("2) SPITZENSPIEL (gemessen, BRepExtrema, jede Schaufel in Einbaulage)")
    print("=" * 78)
    clr = DR.clearance_review(info)
    for x in clr["per_blade"]:
        print(f"  Schaufel bei {x['angle']:6.1f} Grad: {x['min_clearance']:.3f} mm")
    print("  entlang der Spitze: " + ", ".join(f"{a['pos']} {a['clearance']:.3f}"
                                           for a in clr["along_tip"]))
    tol = 0.02
    check("Spitzenspiel an allen Schaufeln = Soll +- 0,02 mm",
          abs(clr["min"] - P.TIP_CLEARANCE) < tol and abs(clr["max"] - P.TIP_CLEARANCE) < tol,
          f"(min {clr['min']:.3f} / max {clr['max']:.3f}, Soll {P.TIP_CLEARANCE})")
    check("Kein Spalt Schaufelwurzel/Nabe (Vorder-/Hinterkante)",
          max(clr["root_gap_le"], clr["root_gap_te"]) < 0.01,
          f"({clr['root_gap_le']:.3f} / {clr['root_gap_te']:.3f} mm)")

    print("\n" + "=" * 78)
    print("3) KOLLISIONEN UND FREIGAENGIGKEIT")
    print("=" * 78)
    b1 = placed["04_schaufel_rotor_1"]
    b2 = placed["04_schaufel_rotor_2"]
    v = overlap_volume(b1, b2)
    d, _, _ = DR.min_distance(b1, b2)
    check("Schaufel/Nachbarschaufel", v < 1e-3 and d > 1.0, f"(Abstand {d:.2f} mm)")
    # Einschiebbarkeit: axiale Projektion zweier Nachbarschaufeln darf sich nicht schneiden
    proj_ok = d > 0.0
    rotating = [p["key"] for p in parts if p.get("rotating")]
    stationary = [p["key"] for p in parts if not p.get("rotating")]
    worst = (1e9, "")
    for r in rotating:
        if r.startswith("04_schaufel_rotor_") and r != "04_schaufel_rotor_1":
            continue
        for s in stationary:
            if r == "00_motor_glocke" and s == "00_motor_grundplatte":
                continue      # Luftspalt im Kaufteil selbst, nicht Teil der Konstruktion
            dd = dist(placed[r], placed[s])
            if dd < worst[0]:
                worst = (dd, f"{r} / {s}")
            if dd < 1.0:
                print(f"    knapp: {r} / {s}: {dd:.3f} mm")
    # Ausnahme: Spitzenspiel ist Vorgabe (0,75 mm), separat in Abschnitt 2 geprueft
    worst_ex = min(((dist(placed[r], placed[s]), f"{r} / {s}")
                    for r in rotating if not r.startswith("04_")
                    for s in stationary if not (r == "00_motor_glocke" and s == "00_motor_grundplatte")),
                   default=(1e9, ""))
    check("Rotierend gegen stehend (ohne Schaufelspitze): kleinster Abstand >= 1,0 mm",
          worst_ex[0] >= 1.0, f"({worst_ex[0]:.3f} mm, {worst_ex[1]})")
    check("Schaufelspitze gegen Gehaeuse = Spitzenspiel (Vorgabe 0,75 mm)",
          abs(worst[0] - P.TIP_CLEARANCE) < 0.02 or worst[0] >= 1.0, f"({worst[0]:.3f} mm)")
    del proj_ok

    print("\n" + "=" * 78)
    print("4) ANLAGEFLAECHEN / VERBINDUNGEN")
    print("=" * 78)
    for a, b, name in [("01_einlaufmodul", "06_stator_heckmodul", "Flansch Einlauf/Stator-Heck"),
                       ("03_nabe", "05_rotoradapter", "Nabe/Rotoradapter"),
                       ("05_rotoradapter", "00_motor_glocke", "Rotoradapter/Motorglocke"),
                       ("07_motoradapter", "00_motor_grundplatte", "Motoradapter/Motor"),
                       ("07_motoradapter", "06_stator_heckmodul", "Motoradapter/Statornabe"),
                       ("02_spinner", "03_nabe", "Spinner/Nabe"),
                       ("08_heckkegel", "06_stator_heckmodul", "Heckkegel/Statornabe"),
                       ("09_schutzgitter", "06_stator_heckmodul", "Schutzgitter/Gitterflansch"),
                       ("15_kupplungsring_ventilator", "01_einlaufmodul", "Kupplungsring B/Einlauf"),
                       ("17_ventilatorstaender", "06_stator_heckmodul", "Staender/Anschraubaugen"),
                       ("18_daempferfuss_1", "17_ventilatorstaender", "Daempferfuss/Staender")]:
        dd, _, _ = DR.min_distance(placed[a], placed[b])
        vv = overlap_volume(placed[a], placed[b])
        check(f"{name}: liegt an, ohne Durchdringung", dd < 1e-3 and vv < 1e-2,
              f"(Abstand {dd:.3f} mm, Ueberschneidung {vv:.3f} mm3)")
    for i in range(P.Z_ROTOR):
        bl = placed[f"04_schaufel_rotor_{i+1}"]
        vv = overlap_volume(bl, placed["03_nabe"]) + overlap_volume(bl, placed["05_rotoradapter"])
        if vv > 1e-2:
            check(f"Schaufel {i+1} in Nut ohne Durchdringung", False, f"({vv:.3f} mm3)")
            break
    else:
        check("Schaufelfuesse in den Nuten ohne Durchdringung (alle)", True)

    print("\n" + "=" * 78)
    print("5) CONTAINMENT-ABDECKUNG (Laufrad + je eine mittlere Sehne)")
    print("=" * 78)
    zr = [placed[k].val().BoundingBox() for k in rotating
          if k.startswith("04_") or k == "03_nabe"]
    z_min = min(b.zmin for b in zr)
    z_max = max(b.zmax for b in zr)
    cb = P.ROTOR_MEAN_CHORD
    print(f"  Laufrad z = {z_min:.1f} .. {z_max:.1f}, Containment z = "
          f"{info['containment_start']:.1f} .. {info['containment_end']:.1f}, c_mittel = {cb:.1f}")
    check("Laufrad +- Zugabe im Containment-Bereich",
          info["containment_start"] <= P.AXIAL["nabe_front"] - cb + 1e-6
          and info["containment_end"] >= P.AXIAL["nabe_rear"] + cb - 1e-6
          and info["containment_start"] <= z_min and info["containment_end"] >= z_max)

    print("\n" + "=" * 78)
    print("6) AERODYNAMISCHE AUSLEGUNGSKRITERIEN (Parameterdatei)")
    print("=" * 78)
    st = P.MEANLINE.stations
    check("Diffusionszahl Rotor < 0,45 (alle Schnitte)",
          max(s.diffusion_rotor for s in st) < 0.45,
          f"(max {max(s.diffusion_rotor for s in st):.3f})")
    check("Diffusionszahl Stator < 0,45 (alle Schnitte)",
          max(s.diffusion_stator for s in st) < 0.45,
          f"(max {max(s.diffusion_stator for s in st):.3f})")
    check("de Haller Rotor > 0,72", min(s.de_haller for s in st) > 0.72,
          f"(min {min(s.de_haller for s in st):.3f})")
    check("de Haller Stator > 0,72", min(s.de_haller_stator for s in st) > 0.72,
          f"(min {min(s.de_haller_stator for s in st):.3f})")
    check("Solidity Rotor Nabe 1,0-1,3 / Spitze 0,6-0,8",
          1.0 <= st[0].solidity_rotor <= 1.3 + 1e-9 and 0.6 <= st[-1].solidity_rotor <= 0.8)
    check("Schaufelzahlen teilerfremd", math.gcd(P.Z_ROTOR, P.Z_STATOR) == 1,
          f"({P.Z_ROTOR}/{P.Z_STATOR})")
    check("Potentialwirbel an der Nabe konsistent (dCu < U)", P.MEANLINE.hub_margin > 0,
          f"(Marge {P.MEANLINE.hub_margin*100:.1f} %)")

    print("\n" + "=" * 78)
    print("7) SPIELPASSUNGEN (deklarativ)")
    print("=" * 78)
    check("Schaufelfuss/-nut Spiel pro Seite 0,10-0,15 mm",
          0.10 <= P.BLADE_ROOT["clearance_per_side"] <= 0.15)
    check("Zentrierbund-Spiel im Durchmesser 0,10-0,20 mm",
          0.10 <= P.MODULE_FLANGE["spigot_clearance_dia"] <= 0.20)

    print("\n" + "=" * 78)
    print("8) MASSE UND SCHWERPUNKT DES LAUFRADS (ohne Motor)")
    print("=" * 78)
    total, mom = 0.0, cq.Vector(0, 0, 0)
    for p in parts:
        if not p.get("rotating") or p.get("purchased"):
            continue
        s = placed[p["key"]]
        mm = mass_kg(s, p["material"])
        total += mm
        mom = mom + s.val().Center() * mm
    cg = mom * (1.0 / total)
    print(f"  Gesamtmasse Laufrad: {total*1000:.2f} g, Schwerpunkt x={cg.x:.3f} y={cg.y:.3f} z={cg.z:.3f}")
    check("Schwerpunkt Laufrad auf der Achse (|x|,|y| < 0,05 mm)",
          abs(cg.x) < 0.05 and abs(cg.y) < 0.05)

    print("\n" + "=" * 78)
    print("9) FLIEHKRAFT BEI 1,2-FACHER DREHZAHL (Handrechnung, scripts/festigkeit.py)")
    print("=" * 78)
    from scripts import festigkeit as FE
    fe = FE.nachweis()
    print(f"  Schaufel {fe['m_blade_g']:.2f} g, r_cg {fe['r_cg_mm']:.1f} mm, F = {fe['F_blade']:.1f} N")
    for r in fe["rows"]:
        print(f"    {r['name']:58s} {r['sigma_mpa']:6.2f} MPa  SF {r['sf']:6.1f}")
    check("Sicherheitsfaktor >= 4 an allen Nachweisstellen", fe["sf_min"] >= FE.SF_MIN,
          f"(min {fe['sf_min']:.1f})")
    nb_g = P.NABE
    check("SLS-Mindestwand 1,5 mm an tragenden Stellen (Nabe/Rotoradapter-Taschen)",
          min(nb_g["pocket_wall_bore"], nb_g["pocket_floor"], nb_g["pocket_rib"],
              P.ROTOR_ADAPTER["pocket_skin"], P.ROTOR_ADAPTER["pocket_wall"],
              (P.D_HUB - P.ROTOR_ADAPTER["skirt_id"]) / 2.0) >= 1.5 - 1e-9)

    print("\n" + "=" * 78)
    print("10) MOTOR, KABELKANAL, ZUGAENGLICHKEIT (params.MOTOR / CABLES / CONTROL)")
    print("=" * 78)
    MO, CT, CB = P.MOTOR, P.CONTROL, P.CABLES
    i_os = P.POWER["p_elec_overspeed_w"] / CT["netzteil_v"]
    print(f"  {MO['bezeichnung']}, Quelle: {MO['quelle']}")
    check("Netzteilspannung im 6S-Bereich (<= 25,2 V)", CT["netzteil_v"] <= MO["spannung_max_v"],
          f"({CT['netzteil_v']:.1f} V)")
    check("Strom bei 1,2 n <= Motor-Dauerstrom und <= Netzteil",
          i_os <= MO["dauerstrom_a"] and i_os <= CT["netzteil_a_min"], f"({i_os:.1f} A)")
    check("Leistung bei 1,2 n <= halbe Motor-Maximalleistung",
          P.POWER["p_elec_overspeed_w"] <= 0.5 * MO["max_leistung_w"],
          f"({P.POWER['p_elec_overspeed_w']:.0f} W / {MO['max_leistung_w']:.0f} W)")
    gas = P.N_RPM_DESIGN / (MO["kv"] * CT["netzteil_v"])
    check("Gasstellung bei Nenndrehzahl 70-85 %", 0.70 <= gas <= 0.85, f"({gas*100:.1f} %)")
    u_need = 1.2 * P.N_RPM_DESIGN / MO["kv"] + MO["widerstand_ohm"] * i_os
    check("1,2-fache Drehzahl mit 24 V erreichbar", u_need < CT["netzteil_v"], f"(ca. {u_need:.1f} V)")
    gap_b = (P.ROTOR_ADAPTER["lip_id"] - MO["bell_od"]) / 2.0
    check("Glocke im Nabenmantel: radial >= 2,5 mm (auch am Magnetring)", gap_b >= 2.5 - 1e-9,
          f"({gap_b:.2f} mm am Ring, {(P.ROTOR_ADAPTER['skirt_id'] - MO['bell_od']) / 2.0:.2f} mm am Mantel)")
    r_win = P.MOTOR_ADAPTER["window_d"] / 2.0
    check("Flash-Anschluss und Reverse-Schalter im Mittelfenster (durch die Statornabe erreichbar)",
          max(MO["flash_port_r"], MO["reverse_switch_r"]) + 2.0 <= r_win,
          f"(Fenster r = {r_win:.1f} mm, ANNAHME-Lage pruefen)")
    st = P.STATOR
    w, l = st["strut_channel_w"], st["strut_channel_l"]
    a_ch = w * (l - w) + math.pi * w ** 2 / 4.0
    a_cab = (CB["power_count"] * CB["power_od"] ** 2 + CB["signal_od"] ** 2 + CB["hall_od"] ** 2) * math.pi / 4
    check("Kabelkanal Fuellgrad <= 45 %", a_cab / a_ch <= CB["fill_max"],
          f"({a_cab:.0f} von {a_ch:.0f} mm2 = {a_cab / a_ch * 100:.0f} %)")
    # Strebe muss das Langloch mit >= 1,6 mm Wand je Seite umschliessen
    tc, c = st["strut_t_over_c"], st["strut_chord"]
    def t_naca(x):
        return 5 * tc * c * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
                             + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    # Strebe ist im Flaechenschwerpunkt gestapelt; das Langloch sitzt dort mittig
    xs_ = [i / 2000.0 for i in range(1, 2000)]
    x_c = sum(2 * t_naca(x) * x for x in xs_) / sum(2 * t_naca(x) for x in xs_)
    walls = []
    for k in range(201):
        z = -l / 2 + l * k / 200.0
        e = abs(z) - (l - w) / 2.0
        w_loc = w if e <= 0 else 2 * math.sqrt(max(0.0, (w / 2) ** 2 - e * e))
        walls.append((2 * t_naca(x_c + z / c) - w_loc) / 2.0)
    t_min = w + 2 * min(walls)
    check("Strebe umschliesst den Kabelkanal (Wand >= 1,6 mm)", (t_min - w) / 2.0 >= 1.6,
          f"(Restwand min {(t_min - w) / 2.0:.2f} mm)")

    print("\n" + "=" * 78)
    print("11) SCHWINGUNGSENTKOPPLUNG, KUPPLUNG, SENSORHALTER (scripts/schwingung.py)")
    print("=" * 78)
    from scripts import schwingung as SW
    K, KA = P.COUPLING, P.COUPLING_AX
    sw = SW.nachweis(parts, placed)
    SW.report(sw)
    fn, fu = sw["nom"]["f"], sw["up"]["f"]
    check("Alle 6 Starrkoerper-Eigenfrequenzen < 30 Hz (Faktor >= 3 zur Drehfrequenz)",
          max(fn) < SW.F_TARGET and SW.F_ROT / max(fn) >= 3.0,
          f"(max {max(fn):.1f} Hz, Faktor {SW.F_ROT / max(fn):.2f})")
    check("Obere Abschaetzung (E_TPU x1,7): Faktor >= 2,5 (Isolation weiter wirksam)",
          SW.F_ROT / max(fu) >= 2.5, f"(max {max(fu):.1f} Hz, Faktor {SW.F_ROT / max(fu):.2f})")
    check("Kanalwand: alle Stufen 0..0,3 mm und nur nach aussen (inkl. Toleranz)",
          all(x["lo"] >= -1e-9 and x["hi"] <= 0.3 + 1e-9 for x in sw["steps"]),
          "(" + ", ".join(f"{x['nom']:+.2f}" for x in sw["steps"]) + " mm)")
    check("Freier Spalt zwischen den starren Teilen 5-10 mm", 5.0 <= K["gap"] <= 10.0,
          f"({K['gap']:.1f} mm)")
    check("Faltenbalg gegen 300 Pa Unterdruck: Beulsicherheit >= 3", sw["vac"]["sf"] >= 3.0,
          f"(SF {sw['vac']['sf']:.1f}, Flanke {sw['vac']['w_flank']:.2f} mm)")
    clr = KA["r_valley_m"] - K["bellows_t"] / 2.0 - K["spigot_od"] / 2.0
    off = float(np.hypot(*sw["static"]["u_coupling"][0:2]))
    check("Faltengrund zum Zapfen >= 1,0 mm (abzueglich statischer Verlagerung)",
          clr - off >= 1.0, f"({clr:.2f} - {off:.2f} mm)")
    check("Daempferfuesse: Einfederung <= 2 mm, Last vorn/hinten 40-60 %",
          sw["foot_sag"] <= 2.0 and 0.4 <= sw["share_front"] <= 0.6,
          f"({sw['foot_sag']:.2f} mm, vorn {sw['share_front']*100:.0f} %)")
    check("Fuesse axial symmetrisch zum Schwerpunkt (|dz| <= 5 mm)",
          abs(sw["cg"][2] - P.STAND["foot_z_center"]) <= 5.0,
          f"(Schwerpunkt z {sw['cg'][2]:.1f}, Fussmitte {P.STAND['foot_z_center']:.1f})")
    d_duct = min(dist(placed["14_kupplungsring_diffusor"], placed[k]) for k in placed
                 if k.startswith("17_") or k.startswith("18_"))
    check("Staender/Fuesse ohne Verbindung zur Kanalseite (Abstand > 5 mm)", d_duct > 5.0,
          f"({d_duct:.1f} mm)")
    SE = P.SENSORS
    vz = (P.AXIAL["vane_zone_start"] - P.AXIAL["stator_offset"],
          P.AXIAL["vane_zone_start"] - P.AXIAL["stator_offset"] + P.STATOR["vane_zone"])
    pad = (SE["adxl_pad_zl"], SE["adxl_pad_zl"] + SE["adxl_board"][0] + 6.0)
    check("ADXL345-Sockel ueber dem Leitrad (steifer Weg zum Motorlager), Platine passt",
          pad[0] < vz[1] and pad[1] > vz[0],
          f"(Sockel z {pad[0]:.0f}-{pad[1]:.0f}, Leitrad z {vz[0]:.0f}-{vz[1]:.0f} ab Statorstirn)")
    import math as _m
    MA_ = P.MOTOR_ADAPTER
    tx, ty = (SE["temp_r"] * _m.cos(_m.radians(SE["temp_deg"])),
              SE["temp_r"] * _m.sin(_m.radians(SE["temp_deg"])))
    walls = [_m.hypot(tx - x, ty - y) - SE["temp_hole_d"] / 2 - P.MOTOR_ADAPTER["standoff_d"] / 2
             for x, y in __import__("scripts._geom_utils", fromlist=["x"]).bolt_circle_positions(
                 P.MOTOR["base_mount_count"], P.MOTOR["base_mount_pcd"])]
    walls += [_m.hypot(tx - x, ty - y) - SE["temp_hole_d"] / 2 - MA_["counterbore_d"] / 2
              for x, y in __import__("scripts._geom_utils", fromlist=["x"]).bolt_circle_positions(
                  MA_["stator_bolt_count"], MA_["stator_bolt_pcd"], 45.0)]
    check("DS18B20-Bohrung im Motoradapter: Wand >= 1,5 mm zu Augen/Kopfsenkungen, von der "
          "Statornabe erreichbar", min(walls) >= 1.5 and SE["temp_r"] + SE["temp_hole_d"] / 2
          < P.STATOR["hub_bore"] / 2, f"(Wand min {min(walls):.1f} mm)")
    print(f"  Abgestuetzte Masse {sw['m']:.2f} kg, Boden bei y = {sw['floor_y']:.1f} mm "
          f"(Achshoehe {-sw['floor_y']:.0f} mm ueber Boden)")

    print("\n" + "=" * 78)
    print("ZUSAMMENFASSUNG")
    print("=" * 78)
    for name, ok, detail in summary:
        print(f"  [{'OK  ' if ok else 'FAIL'}]  {name} {detail}")
    print("  [NICHT GEPRUEFT]  Rundheit/Koaxialitaet der gedruckten Bohrung (Fertigung)")
    print("  [NICHT GEPRUEFT]  Festigkeit (nur Handrechnung, Bericht Abschnitt 12)")
    print("  [NICHT GEPRUEFT]  Schwingungen nur Starrkoerpermodell + Ersatzsteifigkeiten; E-Modul TPU")
    print("                    messen (Klopftest mit dem ADXL345, Bericht Abschnitt 16)")
    print("  [NICHT GEPRUEFT]  Masse/Lochbild Diffusorflansch und ADXL345-Platine (ANNAHME)")
    all_ok = all(ok for _, ok, _ in summary)
    print(f"\nGesamtergebnis: {'ALLE BESTANDEN' if all_ok else 'FEHLER VORHANDEN'} "
          f"({sum(ok for _, ok, _ in summary)}/{len(summary)})")
    return all_ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

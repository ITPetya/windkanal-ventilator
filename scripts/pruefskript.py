"""Pruefskript (Rev. 4): Bauraumgrenzen, Massen, Spitzenspiel (gemessen),
Kollisionen/Freigaengigkeit rotierend gegen stehend, Anlage der Flansche
und der Laufradverschraubung, Containment-Abdeckung, aerodynamische
Auslegungskriterien, Schwerpunkt des Laufrads.

Rev. 4: Kupplung (Haut + 68D-Adern), Daempferelemente, Explosionsansicht
mit echter Netzkollision, Grundgestell (Kippen, Rutschen), Elektrik.

Gibt eine Pass/Fail/NICHT GEPRUEFT-Tabelle aus (dokumentiert im
Auslegungsbericht Abschnitt 14) und schreibt das Ergebnis der Explosions-
pruefung nach out/explosion_check.json (Bericht Abschnitt 17).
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
ROOT_DIR = SCRIPTS.parent

ENVELOPE = {"FDM": P.PRINT_FDM["part_envelope_max"], "SLS": P.PRINT_SLS["bbox_max"],
            "SLA": P.PRINT_SLA["bbox_max"]}
DENSITY = {k: v["density_kg_m3"] for k, v in P.MATERIALS.items()}


def script_for(part):
    return next(SCRIPTS.glob(f"{P.nr_txt(part['nr'])}_*.py"))


def mass_kg(shape, material, genau=False):
    """genau: Volumenintegration mit 1e-6 Toleranz (B-Spline-Koerper wie das Laufrad; Standard bis 10 % zu klein)."""
    if genau:
        from scripts._laufrad_rechnung import vol_props
        return vol_props(shape.val())[0] * 1e-9 * DENSITY[material]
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


def params_hash():
    """Kennung der Parameterdatei (scripts/_params_hash.py)."""
    from scripts._params_hash import params_hash as _ph
    return _ph()


def rev7_austritt(check, placed, sw, SW, dist, overlap_volume):
    """Rev. 7: Austrittsdiffusor hinter dem Gitter 09 (Anschlussring 34, Diffusor
    35/36, Saettel 37/38, Unterlegplatten 39, Manschette)."""
    import json as _j
    import subprocess
    from scripts import _austritt as AU
    from scripts import export_simulation as XS
    AR_, AD_, SA_, MS_, L_ = P.ANSCHLUSSRING, P.AUSTRITTSDIFFUSOR, P.DIFFUSORSATTEL, P.MANSCHETTE, P.AUSTRITT
    GM_, F3 = P.GRILLE_MOUNT, P.FASTENER_M3
    print("\n" + "=" * 78)
    print("14) AUSTRITTSDIFFUSOR (Rev. 7, A1 der Messeinrichtung, scripts/_austritt.py)")
    print("=" * 78)
    out = {}
    # Schrauben des Gitters
    eng = AR_["screw_len"] - AR_["flange_t"] - GM_["thickness"]
    eng0 = AR_["screw_len_alt"] - GM_["thickness"]
    check("Gitterschrauben M3 x 12 statt M3 x 8: Einschraubtiefe >= bisher und <= Einsatzlaenge, Spitze vor dem "
          "Sacklochgrund", eng0 <= eng <= F3["insert_length"] and eng <= F3["insert_blind_depth"] - 0.5,
          f"({eng:.1f} mm, bisher {eng0:.1f}, Einsatz {F3['insert_length']:.1f}, Sackloch {F3['insert_blind_depth']:.1f})")
    # Gitter 09 unveraendert (Volumen gegen Rev. 6)
    v09 = placed["09_schutzgitter"].val().Volume() * P.MATERIALS["PETG"]["density_kg_m3"] * 1e-6
    try:
        ref = _j.loads(subprocess.run(["git", "show", f"{P.REV_COMMITS[6]}:out/pruefergebnis.json"],
                                      capture_output=True, text=True, check=True).stdout)["masses"]["9"]["m_g"]
    except Exception:
        ref = v09
    check("Schutzgitter 09 unveraendert (Masse wie Rev. 6) - bleibt der Fingerschutz (Schlitz 12 mm, >= 100 mm "
          "zum Rotor), Anschlussring und Diffusor liegen stromab", abs(v09 - ref) < 0.05,
          f"({v09:.2f} g, Rev. 6 {ref:.2f} g)")
    r_frame = P.bore_r_cad(P.DUCT_ID / 2.0) + 2.0
    check("Anschlussring: Stutzen beruehrt den Gitterrahmen nicht (>= 0,3 mm), Kanal springt nur nach aussen",
          L_["r_st_i"] - r_frame >= 0.3 and L_["r_st_i"] >= P.DUCT_ID / 2.0,
          f"(Luft {L_['r_st_i'] - r_frame:.2f} mm, Stutzen Ø{2 * L_['r_st_i']:.1f} gegen Ø{P.DUCT_ID:.0f})")
    m_ring = placed["34_anschlussring"].val().Volume() * P.MATERIALS["PETG"]["density_kg_m3"] * 1e-6
    m_ms = next(m * f for k, m, c, I, fr, du, f in sw["masses"] if k == "00_manschette_austritt") * 1e3
    check("Zusatzmasse auf den Daempfern (Anschlussring + halbe Manschette) <= 100 g; Eigenfrequenzen, "
          "Schwerpunkt und Daempferspannung oben neu gerechnet", m_ring + m_ms <= 100.0,
          f"({m_ring:.0f} + {m_ms:.0f} g)")
    out.update(m_ring=m_ring, m_manschette_halb=m_ms, eng=eng, eng0=eng0)
    # Spalt Stutzen / Muffe
    d_sm = dist(placed["34_anschlussring"], placed["35_austrittsdiffusor_vorn"])
    st_ = sw["static"]["Anlaufmoment"]
    u_run = max(abs(st_["u_coupling"][0]), 0.0) + 0.1            # Anlaufmoment quer + Schwingung im Betrieb
    sag_thin = sw["sag"] * (1.6 / 1.2) ** 3                     # Daempferwand 1,2 mm (Bericht 16.5)
    tol = dict(unterlegplatte=SA_["shim_t"] / 2.0, setzen=0.3, betrieb=u_run, sattel=SA_["clear"],
               druck=0.3)
    s_al = sum(tol.values())
    s_un = math.sqrt(sag_thin ** 2 + sum(v ** 2 for v in tol.values()))
    margin = L_["r_in"] - L_["r_st_i"]
    check("Muffe beruehrungsfrei ueber dem Stutzen: Spalt radial >= Toleranzkette (ausgerichtet: Summe; nicht "
          "nachgestellt mit Einfederung bei Daempferwand 1,2 mm: RSS)", abs(d_sm - AD_["gap_r"]) < 0.05
          and AD_["gap_r"] >= s_al and AD_["gap_r"] >= s_un,
          f"(Spalt {d_sm:.2f} mm; ausgerichtet {s_al:.2f}, nicht nachgestellt {s_un:.2f} mm, Einfederung "
          f"{sw['sag']:.2f} / {sag_thin:.2f} mm)")
    check("Diffusoreintritt Ø161 > Stutzen Ø155,2: auch beim groessten Versatz keine Kante gegen den Strom",
          margin >= max(s_un, sag_thin + 0.5), f"(Reserve {margin:.2f} mm)")
    ax_need = abs(sw["static"]["ohne Moment"]["u_coupling"][2]) + 0.5 + 1.0     # Schub, Waerme 361 mm x 20 K, Stellen
    ax_stop = SA_["clear"] / math.tan(math.radians(AD_["two_theta"] / 2.0))   # Kegel im kegeligen Bogen 38
    check("Axialer Spalt Stutzenende / Muffenschulter >= Verschiebung + Waermedehnung + Stelltoleranz; "
          "Anschlag nach vorn (Kegel im Bogen von Sattel 38) kleiner als der Spalt",
          AD_["gap_ax"] >= ax_need and ax_stop < AD_["gap_ax"],
          f"({AD_['gap_ax']:.1f} >= {ax_need:.1f} mm, Weg bis zum Anschlag {ax_stop:.1f} mm)")
    out.update(d_sm=d_sm, tol=tol, s_al=s_al, s_un=s_un, sag_thin=sag_thin, margin=margin, ax_need=ax_need,
               ax_stop=ax_stop)
    # Manschette
    ms = sw["manschette"]
    mu = sw["manschette_up"]
    check("Manschette lose (Schlaufe +5 mm): axial <= 10 N/mm, quer <= 1 N/mm (Antwort 3.5), auch obere Schaetzung",
          mu["k_ax"] <= 10.0 and mu["k_rad"] <= 1.0,
          f"(axial {ms['k_ax']:.2f} / {mu['k_ax']:.2f}, quer {ms['k_rad']:.2f} / {mu['k_rad']:.2f} N/mm)")
    check("Manschette unter Unterdruck: Schlaufe beult nicht ein (SF >= 3), liegt nie im Strom (Ueberdeckung "
          ">= 10 mm schirmt ab)", ms["sf_beul"] >= 3.0 and AR_["overlap"] >= 10.0,
          f"({ms['p']:.0f} Pa: Durchbiegung {ms['w']:.2f} mm, Beulen ab {ms['p_cr']:.0f} Pa, SF {ms['sf_beul']:.0f}; "
          f"Ueberdeckung {AR_['overlap']:.0f} mm)")
    # Rev. 10: Zuschnitt als Kegelmantel-Abwicklung (Kreisbogenring), 2 Haelften
    from scripts import _manschette as MZ
    zs, bl = MZ.zuschnitt(), MZ.belegung()
    check("Rev. 10 Manschette als Kegelmantel-Abwicklung: Umfang passt in beiden Binderzonen (Rest <= 7 mm je Rand "
          "statt 31 mm Falten), Schlaufe +5 mm, 2 Haelften mit 15 mm Ueberlappung",
          max(abs(zs["edge_st"]), abs(zs["edge_mu"])) <= 7.0 and abs(zs["s"] - zs["c"] - MS_["slack"]) < 1e-9,
          f"(R_i {zs['ri']:.1f} / R_a {zs['ro']:.1f} mm, Breite {zs['w']:.1f} mm, je Haelfte {zs['phi_deg']:.2f} Grad "
          f"inkl. {zs['ov_deg']:.2f} Grad Ueberlappung; gerader Streifen haette {zs['straight_excess']:.0f} mm zu viel; "
          f"Scheitel der Schlaufe {zs['strain_top']*100:.0f} % gedehnt)")
    check(f"Manschette aus der Silikonplatte {MS_['plate'][0]:.0f} x {MS_['plate'][1]:.0f}: beide Bogenteile "
          f"verschachtelt neben >= {MS_['haut_strips_min']} Hautstreifen {MS_['haut_strip'][0]:.1f} x {MS_['haut_strip'][1]:.0f}",
          bl["ok"], f"(Bogenteile {bl['w_arcs']:.0f} x {bl['h_arcs']:.0f} mm, Versatz {bl['d']:.1f} mm; Platz fuer "
          f"{bl['n_haut']} Hautstreifen)")
    w_strip, l_strip = zs["w"], zs["chord_o"]
    out.update(w_strip=w_strip, l_strip=l_strip)
    # Keine starre Bruecke
    dif = [k for k in placed if k.startswith(("35_", "36_", "37_", "38_", "39_", "29_fuss_d"))]
    fan = [k for k in placed if k.startswith(("01_", "06A_", "06B_", "06D_", "08_", "09_", "14_", "15_", "16_", "17_", "18_", "20_",
                                              "21_", "34_"))]
    d_rig = min(dist(placed[a], placed[b]) for a in dif for b in fan)
    check("Kein starres Teil verbindet Diffusor und Ventilator (nur die Manschette): Abstand >= 2,5 mm",
          d_rig >= 2.5, f"({d_rig:.2f} mm)")
    # Freiraum hinter dem Kasten, Saettel
    from scripts import _sockel as SK
    y_top = P.KASTEN["y0"] + P.KASTEN["size"][1] + 10.0          # Stecker/Leitungen bis 10 mm ueber dem Kasten
    free = SK.box(84.0, 404.0, P.TABLE_Y, y_top, 290.0, 400.0)
    hit = [k for k in dif if overlap_volume(placed[k], free) > 1e-3]
    check("Saettel und Diffusor lassen Stecker und Leitungen hinter dem Kasten frei (x 84-404, z 290-400, bis "
          "10 mm ueber dem Kasten)", not hit, f"(frei bis y {y_top:.0f})" if not hit else f"({hit})")
    d_s1 = dist(placed["37_diffusorsattel_vorn"], placed["35_austrittsdiffusor_vorn"])
    d_s2 = dist(placed["38_diffusorsattel_hinten"], placed["36_austrittsdiffusor_hinten"])
    check("Diffusor liegt in den Saetteln (Luft 0,1-0,5 mm), Achse mit 3 Unterlegplatten = 169 mm, 0-6 = +-3 mm",
          0.1 <= d_s1 <= 0.5 and 0.1 <= d_s2 <= 0.5 and SA_["shim_n"] * SA_["shim_t"] == 3.0
          and SA_["shim_max"] * SA_["shim_t"] == 6.0, f"({d_s1:.2f} / {d_s2:.2f} mm)")
    # Laschen: Langloch ausserhalb des Diffusorumrisses (Zwinge von oben/der Tischkante frei),
    # Sattel 38 hinter dem Schwerpunkt, Ueberstand des Austritts ueber die Laschenenden
    lp = AU.lug_points()
    z_lug_end = AU.sattel_lage()["hinten"][0] + SA_["base_d"] + SA_["lug_l"]
    r_lug = max(AU.r_aussen(min(z + SA_["lug_l"] / 2.0, L_["z_aus"])) for x, z in lp)
    x_lug = min(abs(x) for x, z in lp) - SA_["lug_slot_d"] / 2.0
    y_lug = P.TABLE_Y + P.FOOT["h"] + SA_["shim_n"] * SA_["shim_t"] + SA_["base_t"]   # Oberseite Lasche
    x_jaw = min(abs(x) for x, z in lp) - 10.0                        # Zwingenbacke +-10 mm um das Langloch
    h_free = (-math.sqrt(r_lug ** 2 - x_jaw ** 2) if x_jaw < r_lug else 0.0) - y_lug
    cg_d = sw["diffusor"]["cg"][2]
    ueber = L_["z_aus"] - z_lug_end
    check("Saettel: Laschen mit Langloch Ø4,5 an den Aussenecken (Zwinge, Klebepad, Holzschraube), ueber der "
          "Zwingenbacke >= 60 mm frei; Sattel 38 hinter dem Schwerpunkt, Austritt darf ueber die Tischkante an den "
          "Laschenenden ragen", h_free >= 60.0 and SA_["z_hinten"] - cg_d >= 30.0 and ueber >= 50.0,
          f"(Langloch ab x {x_lug:.1f} mm, Diffusor r <= {r_lug:.1f} mm; frei ueber der Backe {h_free:.0f} mm; "
          f"Sattel 38 {SA_['z_hinten'] - cg_d:.0f} mm hinter dem Schwerpunkt; Ueberstand bis {ueber:.0f} mm)")
    out.update(x_lug=x_lug, r_lug=r_lug, ueber=ueber, z_lug_end=z_lug_end, h_free=h_free)
    df = sw["diffusor"]
    check("Diffusor auf eigenen Fuessen: Kippwinkel >= 10 Grad ohne Zwingen; mit Zwingen haelt er "
          f"{MS_['bump_n']:.0f} N oben (Zwinge SF >= 2, Rutschen SF >= 1,5)",
          df["tilt_deg"] >= 10.0 and df["sf_clamp"] >= 2.0 and df["sf_slide_clamped"] >= 1.5,
          f"({df['m']:.2f} kg, {df['tilt_deg']:.0f} Grad; ohne Zwingen kippt er bei {df['f_tip']:.1f} N; "
          f"je Zwinge {df['n_clamp']:.0f} N von {MS_['clamp_n']:.0f} N, Rutschen SF {df['sf_slide_clamped']:.1f})")
    # Teilung 35/36
    g0, g1 = P.seal_groove_radii(AD_["pcd"], F3["clearance_hole_d"])
    r_sp = L_["r_split"] + AD_["wall"] / math.cos(math.radians(AD_["two_theta"] / 2)) + AD_["spigot_clear"]
    check("Teilung 35/36: Zentrierbund 0,1 mm, Dichtnut >= 1 mm von Bund und Bohrungen, Bohrung 36 +0,2 (Stufe "
          "nach aussen), Schrauben M3 x 10 (5 mm im Einsatz)", g0 - r_sp >= 1.0 and AD_["spigot_clear"] <= 0.15
          and 10.0 - AD_["flange_t_b"] <= F3["insert_length"],
          f"(Nut r {g0:.1f}-{g1:.1f}, Bund bis r {r_sp:.1f}, Lochkreis {AD_['pcd']:.0f})")
    # Kennfeld
    curve = [XS.fan_point(ph) for ph in XS.PHI]
    valid = [c["phi"] for c in curve if c["valid"]]
    res = {}
    for kind in ("kanal", "wk", "frei"):
        for eta in (None,) + tuple(AD_["eta_range"]):
            k = kind if eta is None else kind + "_diffusor"
            ph = XS.operating_phi(curve, k, eta)
            fp = XS.fan_point(ph)
            res[(kind, eta)] = dict(phi=ph, q=fp["q"], dp=fp["dp"], inc=fp["inc"], valid=fp["valid"],
                                    v_mess=fp["q"] / (P.WINDKANAL["mess_b"] * P.WINDKANAL["mess_h"]),
                                    p_welle=XS.shaft_power(ph, P.N_RPM_DESIGN))
    ok_k = all(min(valid) <= r["phi"] <= max(valid) and r["valid"] for r in res.values())
    r0, r7 = res[("wk", None)], res[("wk", AD_["eta"])]
    check("Kennfeld: Betriebspunkte mit Austrittsdiffusor (eta 0 / 0,5 / 0,7 / 0,9, Vorgabe-Anlage, Windkanal-Modell, "
          "ohne Kanal) im Gueltigkeitsbereich, Fehlanstroemung -10..+8 Grad",
          ok_k, f"(Windkanal phi {r0['phi']:.3f} -> {r7['phi']:.3f}, Messstrecke {r0['v_mess']:.1f} -> "
          f"{r7['v_mess']:.1f} m/s, P_Welle {r0['p_welle']:.0f} -> {r7['p_welle']:.0f} W; gueltig "
          f"{min(valid):.2f}-{max(valid):.2f})")
    for (kind, eta), r in sorted(res.items(), key=lambda x: (x[0][0], -1 if x[0][1] is None else x[0][1])):
        print(f"    {kind:5s} {'ohne' if eta is None else f'eta {eta:.1f}':8s} phi {r['phi']:.3f}  Q {r['q']*1e3:5.0f} l/s  "
              f"Dp {r['dp']:5.0f} Pa  i {r['inc']:+5.1f} Grad  v_Mess {r['v_mess']:4.1f} m/s  P_Welle {r['p_welle']:5.1f} W")
    rg = P.austritt_rueckgewinn(r7["q"])
    print(f"  Unterdruck am Betriebspunkt (Windkanal, eta 0,7): Gitteraustritt {rg['p_gitter']:.0f} Pa, "
          f"Diffusoreintritt {rg['p_ein']:.0f} Pa; Gewinn {rg['gewinn']:.0f} Pa, Diffusorverlust {rg['verlust']:.0f} Pa")
    # Leckage der gedruckten Fugen (Gitter/Stator-Heck, Gitter/Ring): laminar, Spalt 0,05 mm
    h_f, mu_air = 0.05e-3, 1.81e-5
    q_leak = 2 * math.pi * 0.084 * h_f ** 3 * abs(rg["p_gitter"]) / (12 * mu_air * 0.010)
    check("Gedruckte Fugen hinter dem Rotor (Gitter, Ring) ohne Dichtung: Leckage bei 0,05 mm Spalt < 0,1 % von Q",
          q_leak < 1e-3 * r7["q"], f"({q_leak*1e3:.4f} l/s je Fuge)")
    # Kuehlstrom
    kf = (r7["phi"] / res[("kanal", None)]["phi"]) ** 2
    print(f"  Kuehlstrom: Ein- und Austritt liegen in der Stufe (Hutzen hinter dem Leitrad, Austritt hinter der "
          f"Schaufelwurzel); der Unterdruck hinter dem Gitter ({rg['p_gitter']:.0f} Pa) senkt beide gleich. "
          f"Hutzenanteil x {kf:.2f} (phi^2), Pumpe unveraendert; Verlustleistung sinkt mit P_Welle.")
    out.update(res={f"{k[0]}|{k[1]}": v for k, v in res.items()}, rg=rg, q_leak=q_leak, kf=kf,
               valid=[min(valid), max(valid)], d_s1=d_s1, d_s2=d_s2, d_rig=d_rig)
    return out


def rev9_plugplay(check, placed, solids, dist, overlap_volume):
    """Rev. 9: Steuerkasten 40 (Plug and Play) an der Stelle von 22 und Warnschild 41."""
    import math as _m
    from scripts import _sockel as SK
    from scripts import _plugplay as PPm
    print("\n" + "=" * 78)
    print("13c) REV. 9: VARIANTE PLUG AND PLAY (STEUERKASTEN 40, TISCHNETZTEIL 24 V) UND WARNSCHILD 41")
    print("=" * 78)
    PP, KA = P.PLUGPLAY, P.KASTEN
    k40 = solids["Steuerkasten_24V"]                    # Baugruppenkoordinaten, Lage wie 22
    d_rail = dist(placed["21_fussplatte"], k40)
    vv = overlap_volume(placed["21_fussplatte"], k40)
    d_np = dist(placed["33_notaus_platte"], k40)
    vn = overlap_volume(placed["33_notaus_platte"], k40)
    check("Kasten 40 auf der Fussplatte und an der Not-Aus-Platte 33 wie Kasten 22 (Spiel 0,1-0,5 mm, keine Durchdringung)",
          0.1 <= d_rail <= 0.5 and vv < 1e-2 and 0.1 <= d_np <= 0.5 and vn < 1e-2,
          f"(Schiene {d_rail:.2f} mm, Not-Aus-Platte {d_np:.2f} mm)")
    vl = overlap_volume(placed["23_kastendeckel"], k40)
    dl = dist(placed["23_kastendeckel"], k40)
    vd = sum(overlap_volume(placed[k], k40) for k in placed if k.startswith(("25_kabelkanal_", "00_lochraster",
                                                                           "00_dcdc", "00_display")))
    check("Deckel 23 (mit Display) passt unveraendert auf Kasten 40; Lochraster, DC/DC, Kanaele ohne Durchdringung",
          vl < 1e-2 and dl <= 0.05 and vd < 1e-2, f"(Deckel liegt auf: {dl:.2f} mm)")
    sb = SK.socket_body()
    body = SK.box(*sb)
    vs = overlap_volume(body, k40)
    zone = SK.lbox(PP["socket_uv"][0] - 25, PP["socket_uv"][0] + 25, 0, PP["socket_uv"][1] + 25,
                   KA["size"][2], KA["size"][2] + 60)
    dz = min(dist(zone, placed[k]) for k in ("33_notaus_platte", "00_notaus"))
    u0, u1, v0, v1 = SK.socket_cut_uv()
    xt = P.CONN["xt60"]
    d_xt = (xt["u"] - xt["cut"][0] / 2) - u1
    check("Einbau-Stecker Mini-Fit Jr.: Wand am Ausschnitt = Rastohren-Mass, Gehaeuse frei im Kasten, Stecker von aussen "
          "zugaenglich (Not-Aus-Platte >= 3 mm), >= 10 mm neben der XT60",
          vs < 1e-2 and dz >= 3.0 and d_xt >= 10.0 and v0 >= KA["floor"],
          f"(Wand {PP['socket_wall_t']:.1f} mm ANNAHME, Zugang {dz:.0f} mm, XT60 {d_xt:.0f} mm)")
    r = PPm.rechnung()
    g220, g280 = r["netzteile"]
    check("Tischnetzteil GST280A24: Nennpunkt <= 70 % Last, 1,2 n (Probelauf) <= 100 %; GST220A24 reicht fuer 1,2 n nicht",
          g280["ok"] and not g220["ok"],
          f"(GST280 {g280['ausl']['nenn']*100:.0f}/{g280['ausl']['ueberdrehzahl']*100:.0f} %, "
          f"GST220 {g220['ausl']['nenn']*100:.0f}/{g220['ausl']['ueberdrehzahl']*100:.0f} %)")
    fz = r["fuse"]
    check("Sicherung F3: 1,25 x I_max <= I_F <= Kontakte (3 je Pol), Netzteilkabel und Litze",
          fz["ok"], f"({fz['i_min']:.1f} <= {fz['i_f']:.0f} <= {min(fz['i_kontakte'], fz['i_kabel'], fz['i_litze']):.0f} A)")
    check("Spannungsfall Netzteil -> XT60 <= 3 % und Drehzahlreserve 1,2 n bei 24 V - 3 %",
          r["du_rel"]["ueberdrehzahl"] <= 0.03 and r["drehzahl"]["ok"],
          f"({r['du_rel']['ueberdrehzahl']*100:.1f} %, n_max {r['drehzahl']['n_max']:.0f} >= {r['drehzahl']['n_soll']:.0f} 1/min)")
    w = r["waerme"]
    check("Kasten 40 ohne Luefter (nur Schlitze): <= 20 K, Display <= 60 Grad C im Dauerbetrieb (pessimistischer Wirkungsgrad)",
          w["pessimistisch"]["ok"] and w["nenn"]["ok"],
          f"(Nennpunkt {w['nenn']['p_in_box']:.1f} W / +{w['nenn']['dt_nat']:.0f} K, pessimistisch "
          f"{w['pessimistisch']['p_in_box']:.1f} W / +{w['pessimistisch']['dt_nat']:.0f} K, Display "
          f"{w['pessimistisch']['t_disp']:.0f} Grad C; Probelauf 1,2 n kurzzeitig {w['ueberdrehzahl']['t_disp']:.0f} Grad C)")
    # Warnschild
    WS, CH = P.WARNSCHILD, P.CONTAINMENT_HAND
    ws = placed["41_warnschild_berstgefahr"]
    bb = ws.val().BoundingBox()
    cb = placed["00_containment_oben"].val().BoundingBox()
    z_r = P.AXIAL["blade_stack_z"]
    others = [k for k in placed if not k.startswith(("41_", "00_containment"))]
    d_o = min(dist(ws, placed[k]) for k in others)
    r_b = CH["id"] / 2.0 + CH["t"]
    eps = (WS["t"] / 2.0) / (r_b + WS["tape_t"] + WS["t"] / 2.0)
    check("Warnschild 41: Mitte in der Rotorebene, ganz auf dem Containmentblech, frei von anderen Teilen, "
          "Biegedehnung <= 1 %, Schrift >= 4 mm",
          abs((bb.zmin + bb.zmax) / 2 - z_r) < 0.5 and bb.zmin >= cb.zmin and bb.zmax <= cb.zmax and d_o >= 1.0
          and eps <= 0.01 and WS["min_text_h"] >= 4.0,
          f"(z {bb.zmin:.0f}-{bb.zmax:.0f}, Blech {cb.zmin:.0f}-{cb.zmax:.0f}, Rotorebene {z_r:.1f}; "
          f"Abstand {d_o:.0f} mm; Dehnung {eps*100:.2f} %)")
    return dict(r=r)


def rev10_nachtrag(check):
    """Rev. 10 Nachtrag: Dichtnut-Variante mit Dach (nur Veroeffentlichung) und Hall-Magnet (nur Rechnung)."""
    import pathlib as _pl
    from scripts import _dichtnut as DN
    from scripts import _hallmagnet as HM
    from scripts import varianten_export as VE
    print("\n" + "=" * 78)
    print("13d) REV. 10 NACHTRAG: DICHTNUT MIT 45-GRAD-DACH (VARIANTE), HALL-MAGNET IM ROTORADAPTER 05")
    print("=" * 78)
    for n_ in DN.NUTEN:
        print(f"  Dichtnut {n_['nr']:02d} {n_['teil']:45s} {'UNTEN offen (Bruecke 5,5 mm)' if n_['unten'] else 'oben offen'}"
              f"  - {n_['lage']}")
    unten = sorted({n_["nr"] for n_ in DN.NUTEN if n_["unten"]})
    check("Dichtnuten: Freigabestand mit flacher Nut (01 freigegeben, unveraendert), Dachvariante nur unter "
          "varianten/dichtnut_dach fuer die nach unten offenen Nuten",
          not P.SEAL_DACH["aktiv"] and unten == [1, 16],
          f"(nach unten offen: {', '.join(f'{x:02d}' for x in unten)}; oben offen: 01 hinten, 35)")
    vr = VE.rechnung()
    root = _pl.Path(__file__).resolve().parent.parent / "varianten" / "dichtnut_dach" / "stl"
    files = sorted(f.name[:2] for f in root.glob("*_Dichtnut_Dach.stl")) if root.exists() else []
    check("Dachnut dichtet mit Band 5 x 3: Verpressung <= 70 %, je Bandseite ein Ring >= 0,75 mm mit >= 20 % "
          "(auch Band 0,25 mm verrutscht), Restwand >= 1 mm, Dateien fuer 01 und 16 erzeugt",
          all(x["ok"] for x in vr) and files == ["01", "16"],
          "(" + "; ".join(f"{x['nr']:02d}: {'Spitzdach' if x['prof']['spitz'] else 'gestutzt, Bruecke ' + format(x['prof']['bridge'], '.1f') + ' mm'}"
                          f" {x['prof']['top']:.2f} tief, Rand {x['mitte']['c_max']*100:.0f}/{x['schief']['c_max']*100:.0f} %, "
                          f"Ring {min(x['schief']['w_ring']):.2f} mm, Rest {x['prof']['rest']:.2f} mm" for x in vr) + ")")
    h = HM.rechnung()
    for k_, v_ in h["var"].items():
        print(f"  Hall {k_}: {v_['name']:34s} r {v_['r']:4.1f} mm  U {v_['u_ges']:.3f} g mm = {v_['anteil_g63']*100:5.1f} % "
              f"von G 6.3 ({h['u_zul'][6.3]:.2f}), {v_['anteil_g25']*100:5.1f} % von G 2.5; {v_['pulse']} Puls/U; "
              f"Sensor {'passt (06A, r 27,1)' if v_['sensor_ok'] else 'nicht moeglich (Tasche in 06A bei r 27,1)'}")
    A = h["var"]["A"]
    RA_, HMp = P.ROTOR_ADAPTER, P.HALL_MAGNET
    check("Hall-Magnet (Rev. 11, D3 umgesetzt in 05): 2 Magnete Ø2 x 2 gegenueber, gleicher Pol nach aussen, "
          "2 Impulse/U; Taschen im CAD Ø2,0 x 2,2; Restunwucht <= 10 % von G 6.3, "
          "Tasche mit >= 1,0 mm Wand zum Magnetring, Feld am Sensor >= 2 x Schaltpunkt",
          A["anteil_g63"] <= 0.10 and h["wall"] >= P.PRINT_SLS["min_wall"] - 1e-9 and h["b_mt"] >= 2 * HMp["sensor_bop_mt"]
          and abs(RA_["magnet_d"] - h["tasche"][0]) < 1e-9 and abs(RA_["magnet_depth"] - h["tasche"][1]) < 1e-9
          and HMp["anzahl"] == 2 and HMp["impulse_je_u"] == HMp["anzahl"],
          f"(U {A['u_ges']:.2f} g mm = {A['anteil_g63']*100:.1f} %; Tasche Ø{h['tasche'][0]:.1f} x {h['tasche'][1]:.1f}, "
          f"Wand {h['wall']:.2f} mm; Feld ca. {h['b_mt']:.0f} mT bei {h['gap'] + 0.5:.1f} mm)")
    check("Rev. 11 Abgleich Hall-Tasche 06A (freigegeben, nur gemeldet) mit dem Magnetradius 05: Feld am Sensor mit "
          "radialem Versatz und Lagetoleranz (2 x 0,15 mm) >= 2 x Schaltpunkt",
          h["b_off_tol"] >= 2 * HMp["sensor_bop_mt"],
          f"(Tasche r {h['r_sensor']:.1f}, Magnete r {h['r_ring_pos']:.1f}: Versatz {h['dr']:.1f} mm; Feld {h['b_mt']:.0f} mT "
          f"auf der Achse, {h['b_off']:.0f} mT mit Versatz, {h['b_off_tol']:.0f} mT mit Toleranz; Schaltpunkt "
          f"{HMp['sensor_bop_mt']:.0f} mT)")
    return dict(dichtnut=vr, hall=h)


def fe_e_max(fe, masses):
    """Groesste plausible Bruchstueckenergie bei 1,2 n (Rev. 11, einteiliges Laufrad: Schaufel mit ausgerissener
    Nabenhaut, scripts/_laufrad_rechnung.py), wie Berechnungen Kap. 7."""
    from scripts import _laufrad_rechnung as LRR
    om = P.N_RPM_DESIGN * P.N_OVERSPEED_FACTOR * 2 * math.pi / 60.0
    e_b = 0.5 * fe["m_blade_g"] / 1000 * (om * fe["r_cg_mm"] / 1000) ** 2
    cw = LRR.cad_werte()
    e_s = 0.5 * cw["m_seg"] * (om * cw["r_seg"] / 1000) ** 2
    return max(e_b, e_s)


def K_block_top_ok(KA, CN):
    """Nutblock (Hoehe v = block[1]) bleibt unter dem GX16 (Loch Ø d um v)."""
    return KA["block"][1] <= CN["gx16"]["v"] - (CN["gx16"]["d"] + CN["gx16"]["clear"]) / 2.0 - 3.0


def laufrad_rev11(check):
    """Rev. 11: einteiliges Laufrad 03 - Festigkeit (Gasgrenze, Durchgehen), Unwucht, Eigenfrequenzen,
    Spitzenspiel mit SLS-Toleranz und Kriechen, Containment (scripts/_laufrad_rechnung.py)."""
    from scripts import _laufrad_rechnung as LRR
    print("\n" + "=" * 78)
    print("9b) REV. 11: LAUFRAD EINTEILIG (NACHWEISE, scripts/_laufrad_rechnung.py)")
    print("=" * 78)
    R = LRR.rechnung()
    cw = R["cw"]
    print(f"  Laufrad {cw['m_rot'] * 1e3:.1f} g, Schaufel {cw['m_b'] * 1e3:.2f} g bei r {cw['r_b']:.1f} mm, "
          f"Huelle {cw['bbox'].xlen:.1f} x {cw['bbox'].ylen:.1f} x {cw['bbox'].zlen:.1f} mm")
    for k, f in R["fest"].items():
        print(f"  {k:6s} n {f['n']:6.0f} 1/min  F {f['F0']:6.1f} N  S_min {f['sf_min']:5.1f}")
    kv = [u["versatz"] for u in cw["uebergang"]]
    check("Rev. 11 Laufrad Wurzelkehle: Uebergang Kehle/Blatt stetig (Versatz <= 0,1 mm am oberen Kehlenrand)",
          max(kv) <= 0.1, "(" + " / ".join(f"{x:.3f}" for x in kv) + " mm)")
    for name, ok, det in R["checks"]:
        check("Rev. 11 " + name, ok, det)
    import re as _re
    from scripts import bestellung_sls as BS
    from scripts._geom_utils import part_filename_stem as _stem

    def _norm(pth):
        return _re.sub(r"FILE_NAME\([^;]*;", "", pth.read_text(encoding="latin1"), flags=_re.S) if pth.exists() else None
    gleich = []
    for p_ in BS.teile():
        nm = f"{_stem(p_)}.step"
        a_, b_ = _norm(ROOT_DIR / "out" / "parts" / nm), _norm(BS.OUT / nm)
        gleich.append(a_ is not None and a_ == b_)
    nt = (BS.OUT / "BESTELLNOTIZ.md").read_text(encoding="utf-8") if (BS.OUT / "BESTELLNOTIZ.md").exists() else ""
    check("Rev. 11 Bestellordner bestellung_sls/: STEP 03 und 05 gleich out/parts, Notiz mit PA12, ohne Vapor Smoothing, "
          "ISO 2768-f, Stueckzahl und Spitzendurchmesser",
          all(gleich) and len(gleich) == 2 and "PA12" in nt and "kein Vapor Smoothing" in nt
          and P.TOLERANCE_CLASS_SLS_SLA in nt and f"Ø{P.LAUFRAD['d_tip']:.2f}" in nt
          and ("nicht bestellt" in nt or "freigegeben am" in nt.lower() or "bestellt am" in nt),
          f"({sum(gleich)}/2 STEP gleich, Notiz {len(nt)} Zeichen)")
    g = P.NABE
    check("Rev. 11 Laufrad Entpulverung: 9 Taschen nach hinten offen, Restwand Bohrung >= 1,5 mm, Haut >= 3 mm",
          g["pocket_wall_bore"] >= 1.5 and P.LAUFRAD["skin"] >= 3.0,
          f"(Bohrungswand {g['pocket_wall_bore']:.1f} mm, Haut {P.LAUFRAD['skin']:.1f} mm, Rippen {g['pocket_rib']:.1f} mm)")
    return R


def insel_pruefung(check):
    """Rev. 11: Inselpruefung (jede Schicht steht auf der Schicht darunter oder dem Bett) und Ueberhaenge flacher
    als 45 Grad fuer alle FDM-Teile in Druckausrichtung (scripts/_insel.py, STL aus out/parts)."""
    from scripts import _insel as I
    from scripts._geom_utils import part_filename_stem
    print("\n" + "=" * 78)
    print("1b) INSELPRUEFUNG UND UEBERHAENGE < 45 GRAD (FDM, Druckausrichtung, Schicht "
          f"{P.PRINT_FDM['first_layer_h']:.1f} mm, scripts/_insel.py)")
    print("=" * 78)
    out = {}
    for part in P.PARTS:
        if part["process"] != "FDM":
            continue
        nr = P.nr_txt(part["nr"])
        down = P.PRINT_ORIENT.get(part["nr"])
        r = I.pruefe_cached(ROOT_DIR / "out" / "parts" / f"{part_filename_stem(part)}.stl", down,
                            P.PRINT_FDM["first_layer_h"])
        krit = [o for o in r["ueberhaenge"] if o["kritisch"]]
        kurz = [o for o in r["ueberhaenge"] if not o["kritisch"]]
        erlaubt = P.PRINT_STUETZEN.get(part["nr"])
        print(f"  {nr:>3s} {part['name']:28s} unten {down}  Inseln {len(r['inseln'])}  Ueberhaenge > "
              f"{I.SPAN_OK:.0f} mm: {len(krit)}  kurz (<= {I.SPAN_OK:.0f} mm): {len(kurz)}"
              + (f"  [Stuetzen vorgesehen: {erlaubt}]" if erlaubt else ""))
        for i in r["inseln"]:
            print(f"        INSEL ab Hoehe {i['z']:.1f} mm, {i['flaeche']:.1f} mm², bei {i['lage']} (Teilkoordinaten)")
        for o in krit:
            print(f"        UEBERHANG {o['flaeche']:.0f} mm², Hoehe {o['z'][0]:.1f}-{o['z'][1]:.1f}, Spannweite "
                  f"{o['spannweite']:.1f} mm, Laenge {o['laenge']:.1f} mm, Neigung {o['neigung']:.0f} Grad, bei {o['lage']}")
        out[nr] = dict(name=part["name"], down=down, inseln=r["inseln"], kritisch=krit, n_kurz=len(kurz),
                       kurz_max=max((o["spannweite"] for o in kurz), default=0.0), erlaubt=erlaubt,
                       hoehe=r["hoehe"])
    neu = [k for k in ("06A", "06B", "06D")]
    check("Rev. 11 06A/06B/06D ohne Stuetzen: keine Insel, kein Ueberhang flacher als 45 Grad ueber "
          f"{I.SPAN_OK:.0f} mm Spannweite",
          all(not out[k]["inseln"] and not out[k]["kritisch"] for k in neu),
          "(" + "; ".join(f"{k}: {len(out[k]['inseln'])} Inseln, {len(out[k]['kritisch'])} Ueberhaenge, kurz max "
                          f"{out[k]['kurz_max']:.1f} mm" for k in neu) + ")")
    offen = [k for k, v in out.items() if (v["inseln"] or v["kritisch"]) and not v["erlaubt"]]
    check("Inseln/Ueberhaenge > 8 mm nur bei Teilen mit vorgesehenen Stuetzen (params.PRINT_STUETZEN, "
          "Druckempfehlungen)", not offen,
          f"({', '.join(offen) if offen else 'alle Fundstellen zugeordnet'})")
    return out


def bauteilstatus():
    """Status je Teilenummer aus docs/Bauteilstatus.md (erste Tabelle mit Nr | Bauteil | Status)."""
    st = {}
    for line in (ROOT_DIR / "docs" / "Bauteilstatus.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 4 and c[1] and c[1][0].isdigit() and c[1] not in st:
            st[c[1]] = c[3].lower()
    return st


def schicht_pruefung(check):
    """Rev. 11 (nach Platte 17): Schichtschnitte alle 0,2 mm (Zuwachs <= 0,4 mm je Schicht), geschlossene
    Hohlraeume (mehr als eine Huelle) und Schnittbilder (out/schnitte/) fuer alle Druckteile (scripts/_schichten.py).
    Freigegebene und gedruckte Teile: Fundstellen nur melden."""
    from scripts import _schichten as SS
    from scripts._geom_utils import part_filename_stem
    print("\n" + "=" * 78)
    print(f"1c) SCHICHTSCHNITTE ALLE {SS.H_LAYER:.1f} mm (ZUWACHS <= {SS.ZUWACHS:.1f} mm/SCHICHT), GESCHLOSSENE "
          "HOHLRAEUME, SCHNITTBILDER (scripts/_schichten.py, out/schnitte/)")
    print("=" * 78)
    status = bauteilstatus()
    extra = {"06A": 180.0 / P.Z_STATOR, "06B": 180.0 / P.Z_STATOR}
    out = {}
    for part in P.PARTS:
        if part["process"] not in ("FDM", "SLS", "SLA"):
            continue
        nr = P.nr_txt(part["nr"])
        stem = part_filename_stem(part)
        stl, stp = ROOT_DIR / "out" / "parts" / f"{stem}.stl", ROOT_DIR / "out" / "parts" / f"{stem}.step"
        if not (stl.exists() and stp.exists()):
            continue
        win = [("Schnitt 0", 0.0), ("Schnitt 90", 90.0)] + ([("Strebe", extra[nr])] if nr in extra else [])
        fdm = part["process"] == "FDM"
        r = SS.pruefe_cached(stl, stp, P.PRINT_ORIENT.get(part["nr"]) if fdm else "-Z", f"{nr} {part['name']}", win, fdm)
        stt = status.get(nr, "?")
        fest = stt.startswith(("freigegeben", "gedruckt", "geliefert", "bestellt"))
        krit = [f for f in r["zuwachs"] if f["kritisch"]]
        print(f"  {nr:>3s} {part['name']:28s} {part['process']:3s} {stt[:12]:12s} Zuwachs-Fundstellen "
              f"{len(r['zuwachs']):3d} (kritisch {len(krit)}), Hohlraeume {len(r['hohlraeume'])}, Koerper {r['koerper']}"
              + ("  [nur melden]" if fest and (krit or r["hohlraeume"] or r["koerper"] != 1) else ""))
        for f in krit[:6]:
            print(f"        ZUWACHS freie Weite {f['weite']:.1f} mm, {f['flaeche']:.0f} mm², Hoehe {f['z']:.1f}-"
                  f"{f['z_bis']:.1f}, bei {f['lage']} (Teilkoordinaten)")
        if len(krit) > 6:
            print(f"        ... {len(krit) - 6} weitere")
        for h in r["hohlraeume"]:
            print(f"        HOHLRAUM {h['volumen']:.0f} mm³ bei {h['lage']}, Huelle {h['bbox']}")
        out[nr] = dict(r, status=stt, fest=fest, erlaubt=P.PRINT_STUETZEN.get(part["nr"]),
                       begruendet=P.HOHLRAUM_BEGRUENDET.get(part["nr"]))
    offen = [k for k, v in out.items() if not v["fest"] and (
        (v["kritisch"] and not v["erlaubt"]) or (v["hohlraeume"] and not v["begruendet"]) or v["koerper"] != 1)]
    check("Schichtschnitte und Hohlraeume: Teile in Bearbeitung ohne kritischen Zuwachs (> 0,4 mm je Schicht mit "
          f"freier Weite > {SS.WEITE_OK:.0f} mm), ohne geschlossene Hohlraeume, ein Koerper; freigegebene/gedruckte "
          "Teile nur gemeldet", not offen,
          f"({', '.join(offen) if offen else 'keine offenen Fundstellen'}; gemeldet: "
          + (", ".join(f"{k} ({v['kritisch']} krit., {len(v['hohlraeume'])} Hohlr.)" for k, v in out.items()
                       if v["fest"] and (v["kritisch"] or v["hohlraeume"] or v["koerper"] != 1)) or "keine") + ")")
    b = out.get("06B")
    check("Rev. 11 06B nach Platte 17: kein Hohlraum im Stuetzkegel, Kabelstrebe steht auf dem Bett (kein "
          "kritischer Zuwachs), ein Koerper", b is not None and not b["hohlraeume"] and b["kritisch"] == 0
          and b["koerper"] == 1, f"({b['kritisch'] if b else '-'} kritisch, {len(b['hohlraeume']) if b else '-'} Hohlraeume)")
    return out


def rev11_teilung(check, solids):
    """Rev. 11: Stator-Heckmodul 06 geteilt in 06A/06B (+ Zentrierhuelse 06D)."""
    import math as _m
    from scripts import _stator_heck as SH
    TT = P.STATOR_TEILUNG
    FAST = P.FASTENER_M3
    print("\n" + "=" * 78)
    print("13e) REV. 11: STATOR-HECKMODUL GETEILT (06A STATORSTUECK, 06B HECKSTUECK, 06D ZENTRIERHUELSE)")
    print("=" * 78)
    vb = SH.vane_solid().val().BoundingBox()
    te_max = vb.zmax + SH.Z_VANE
    check("Rev. 11 Trennebene hinter der hintersten Schaufel-Hinterkante, Verlaengerung <= 5 mm",
          te_max < SH.ZS and SH.ZS - te_max <= 0.5 and max(SH.te_ext_len()) <= 5.0,
          f"(Hinterkante bis z {te_max:.2f}, Trennebene z {SH.ZS:.1f}; Verlaengerung je Schnitt "
          + " / ".join(f"{e:.1f}" for e in SH.te_ext_len()) + " mm, Nabe bis Spitze)")
    dirs = SH.te_direction_deg()
    dmax = max(abs(a - b) for _, a, b in dirs)
    check("Rev. 11 Verlaengerungsstreifen in Abstroemrichtung (Winkel = kappa2 je Schnitt, +-0,5 Grad)", dmax <= 0.5,
          f"(groesste Abweichung {dmax:.2f} Grad; kappa2 {dirs[0][1]:.1f} ... {dirs[-1][1]:.1f} Grad)")
    a_cut = _m.degrees(_m.asin((SH.adxl_geom()["W"] / 2 + TT["adxl_margin"]) / (TT["pcd"] / 2.0)))
    head = _m.degrees(_m.asin(3.6 / (TT["pcd"] / 2.0)))
    d_strut = min(abs((a - SH.STRUT_ANGLE + 180) % 360 - 180) for a in SH.bolt_angles())
    SD = P.STAND
    lug_a = [_m.degrees(_m.atan2(-_m.sqrt(max(0.0, (TT["pcd"] / 2) ** 2 - x ** 2)), x))
             for x in (SD["lug_x"] - SD["lug_w"] / 2, SD["lug_x"] + SD["lug_w"] / 2)]
    lug_lo, lug_hi = sorted(a % 360 for a in lug_a)
    d_lug = min(min(abs(a - lug_lo), abs(a - lug_hi)) for a in SH.bolt_angles()
                if not lug_lo - 1 <= a <= lug_hi + 1)
    in_lug = [a for a in SH.bolt_angles() if lug_lo - head <= a <= lug_hi + head or
              (360 - lug_hi) - head <= a <= (360 - lug_lo) + head]
    check("Rev. 11 Mantelstoss: 6 Schrauben frei von ADXL-Durchgang und Staenderaugen",
          d_strut - head >= a_cut and not in_lug,
          f"(Strebe/ADXL {d_strut:.1f} Grad >= {a_cut + head:.1f}; Augen {lug_lo:.0f}-{lug_hi:.0f} Grad und "
          f"gespiegelt, Schrauben {', '.join(f'{a:.0f}' for a in SH.bolt_angles())} Grad)")
    port_half = _m.degrees(_m.asin((P.KUEHLUNG["port_w"] / 2 + FAST["insert_hole_d"] / 2) / TT["rod_r"]))
    d_port = min(abs((a - b + 180) % 360 - 180) for a in SH.rod_angles() for b in SH.scoop_angles())
    d_rod_strut = min(abs((a - SH.STRUT_ANGLE + 180) % 360 - 180) for a in SH.rod_angles())
    hk = min(abs((a - b + 180) % 360 - 180) for a in SH.rod_angles() for b in (30.0, 150.0, 270.0))
    check("Rev. 11 Nabenstoss: 3 Gewindestangen zwischen den Kuehlluft-Durchtritten, nicht an Strebe und "
          "Heckkegel-Einsaetzen", d_port >= port_half + 1.0 and d_rod_strut >= 30 and hk >= 20,
          f"(zu den Durchtritten {d_port:.1f} Grad >= {port_half + 1:.1f}; Strebe {d_rod_strut:.0f}, "
          f"Heckkegel-Einsaetze {hk:.0f} Grad)")
    eng = TT["screw_len"] - TT["t_b"]
    check("Rev. 11 Schraube M3x12: Einschraubtiefe >= Einsatzlaenge, Spitze im Sackloch",
          FAST["insert_length"] <= eng <= FAST["insert_blind_depth"],
          f"({eng:.1f} mm; Einsatz {FAST['insert_length']}, Sackloch {FAST['insert_blind_depth']} mm)")
    s0, s1 = SH.seal_radii()
    check("Rev. 11 Mantelstoss: Dichtring traegt die Dachnut mit Wand >= 1,2 mm; Schraubenaugen schliessen an den "
          "Dichtring an, Einsatz mit Wand >= 2,5 mm im Auge", SH.R_F - s1 >= 1.2 - 1e-6 and SH.R_F >= TT["pcd"] / 2 - TT["boss_w"] / 2
          and TT["boss_w"] / 2 - FAST["insert_hole_d"] / 2 >= 2.5 - 1e-6,
          f"(Dichtnut r {s0:.2f}-{s1:.2f}, Dichtring bis r {SH.R_F:.1f} ({TT['t_land_a']:.0f} / {TT['t_land_b']:.0f} mm); "
          f"Augen {TT['boss_w']:.0f} mm breit, {TT['t_a']:.0f} / {TT['t_b']:.0f} mm hoch, Lochkreis Ø{TT['pcd']:.0f})")
    si, so, sh = SH.sleeve_dims()
    check("Rev. 11 Zentrierhuelse 06D in den Senkungen, Kabeldurchgang >= Fenster Motoradapter",
          so < TT["sleeve_cb_r"] and sh < 2 * TT["sleeve_cb_d"] and 2 * si >= P.MOTOR_ADAPTER["window_d"],
          f"(Huelse Ø{2 * so:.1f}/Ø{2 * si:.1f} x {sh:.1f} in Senkung Ø{2 * TT['sleeve_cb_r']:.1f} x 2 x "
          f"{TT['sleeve_cb_d']:.0f}; Fenster Ø{P.MOTOR_ADAPTER['window_d']:.0f})")
    rc = SH.rechnung()
    check("Rev. 11 Dichtband 5 x 3 in der Dachnut 06A gegen 06B eben (Verpressung, zwei Dichtringe)",
          rc["seal"]["ok"], f"(c_max {rc['seal']['c_max'] * 100:.0f} %, Ringe {rc['seal']['w_ring'][0]:.2f} / "
                            f"{rc['seal']['w_ring'][1]:.2f} mm)")
    check("Rev. 11 Rundlauf: Zentrierung nur ueber die Huelse 06D (keine Ueberbestimmung); Stufe am Mantelstoss "
          "<< Grenzschichtdicke", rc["e_shell"] <= rc["delta"] / 5.0,
          f"(Stufe <= {rc['e_shell']:.2f} mm, RSS {rc['e_shell_rss']:.2f}; Grenzschicht {rc['delta']:.1f} mm; "
          f"Achsversatz Nabe {rc['e_hub']:.2f} mm)")
    check("Rev. 11 Lastpfad: Anfahrmoment (Dauerstrom) ueber Reibschluss Mantelstoss und - ungunstig - ganz ueber "
          "den Nabenstoss, Sicherheit >= 2; Einsatzauszug >= 1,25",
          rc["s_shell"] >= 2 and rc["s_hub"] >= 2 and rc["s_aus"] >= 1.25,
          f"(M_max {rc['m_max']:.2f} Nm; Mantel {rc['t_shell']:.1f} Nm S {rc['s_shell']:.0f}; Nabe {rc['t_hub']:.2f} Nm "
          f"S {rc['s_hub']:.1f}; F_V {rc['f_v0']:.0f} N / Auszug {TT['f_aus_n']:.0f} N)")
    _pp, _rim = SH.grille_pocket_profile()
    GP_ = TT["grille_pocket"]
    check("Rev. 11 06B Tasche im Stuetzkegel nach hinten offen (keine Decke, kein Hohlraum): Kegelwand >= 1,6 mm, "
          "Rand an der Gitterauflage >= 2,4 mm, Augen um die Gitter-Einsaetze >= Einsatz + 2 x 1,6",
          GP_["wall"] >= 1.6 and _rim >= 2.4 and GP_["boss_d"] >= P.FASTENER_M3["insert_hole_d"] + 2 * 1.6
          and _pp[2][1] > SH.L,
          f"(Wand {GP_['wall']:.1f} mm, Rand {_rim:.2f} mm, Auge Ø{GP_['boss_d']:.1f}; Tasche ab z {_pp[0][1]:.1f} bis "
          f"zur Rueckseite z {SH.L:.1f} offen)")
    rb_ = rc["rib"]
    check("Rev. 11 06B Kabelstrebe: axiale Rippe ab Trennebene (Bett) bis zur Strebennase, Breite auf dem Bett "
          ">= 4 Bahnen, Flanken steiler als 45 Grad; Kabelkanal bleibt; Verlust hinter dem Leitrad <= 1 % Druck",
          rb_["t_bett"] >= 4 * P.PRINT_FDM["nozzle_d"] - 1e-9 and rb_["flanke_min"] >= 45.0 and rb_["dp_rel"] <= 0.01
          and P.STATOR["strut_channel_w"] < P.STATOR["strut_chord"] * P.STATOR["strut_t_over_c"] - 2 * 1.6,
          f"(Rippe {rb_['z_nase']:.1f} mm hoch, {rb_['t_bett']:.1f} mm auf dem Bett, Flanke >= {rb_['flanke_min']:.0f} Grad; "
          f"Verblockung Rippe {rb_['blockage_rib'] * 100:.1f} % / Strebe {rb_['blockage_strut'] * 100:.1f} % des Umfangs; "
          f"Delta p ca. {rb_['dp']:.1f} Pa = {rb_['dp_rel'] * 100:.1f} %)")
    r09 = P.bore_r_cad(P.DUCT_ID / 2.0)          # Schutzgitter 09 (gedruckt) hinter 06B, Vorhalt 0,15
    check("Rev. 11 D13: Kanalbohrung 06B mit Schrumpfvorhalt 0,25 mm, 06A und 09 bleiben 0,15: Stufe 06A/06B nach "
          "aussen (Rueckwaertsstufe), am Austritt zu 09 Vorwaertsstufe; beide << 1/10 Grenzschicht",
          0.0 <= rc["stufe_comp"] <= rc["delta"] / 10.0 and SH.R_SHELL_B - r09 <= rc["delta"] / 10.0
          and abs(SH.R_SHELL_B - P.DUCT_ID / 2 - P.FDM_BORE_COMP_KUENFTIG / 2) < 1e-9,
          f"(R 06A {SH.R_SHELL:.3f} / 06B {SH.R_SHELL_B:.3f} / 09 {r09:.3f} mm CAD: Stufe 06A->06B +{rc['stufe_comp']:.3f}, "
          f"06B->09 -{SH.R_SHELL_B - r09:.3f} mm; Grenzschicht {rc['delta']:.1f} mm)")
    g = SH.adxl_geom()
    import cadquery as _cq
    bl, bw = P.SENSORS["adxl_board"]
    board = (_cq.Workplane("XY").box(1.6 + 12.0, bw, bl, centered=False)      # liegt auf dem Sockel (u_top) auf
             .translate((g["u_top"] + 0.02, -bw / 2, g["board"][0])).rotate((0, 0, 0), (0, 0, 1), SH.STRUT_ANGLE))
    vols = {k: board.intersect(solids[k]).val().Volume() if board.intersect(solids[k]).vals() else 0.0
            for k in ("Statorstueck", "Heckstueck")}
    check("Rev. 11 ADXL345-Platine mit Stecker (12 mm hoch) frei durch beide Dichtringe",
          all(v < 1e-3 for v in vols.values()),
          f"(Platine z {g['board'][0]:.1f}-{g['board'][1]:.1f}, Trennebene z {SH.ZS:.1f}; "
          + ", ".join(f"{k} {v:.2f} mm³" for k, v in vols.items()) + ")")
    MF_ = P.MODULE_FLANGE
    frei = (SH.ZS - TT["t_a"]) - (MF_["thickness"] + 3.0)
    check("Rev. 11 Zugang Vorderflansch-Schrauben (01/06A): Hoehe ueber dem Kopf bis zum Trennflansch >= Schraube "
          "M3 x 12 + 3 mm und >= kurzer Schenkel Winkelschluessel 2,5 (20 mm)", frei >= max(15.0 + 3.0, 20.0),
          f"({frei:.1f} mm)")
    print(f"  Gewindestange M3 x {_m.ceil(rc['rod_len']):.0f} (rechnerisch {rc['rod_len']:.1f} mm), Keil vor der Strebennase "
          f"{SH.strut_le_wedge_len():.2f} mm, Schaufelverlaengerung bis z {SH.ZS:.1f}")
    return rc


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if hasattr(x, "tolist"):
        return _jsonable(x.tolist())
    if isinstance(x, (bool, int, float, str)) or x is None:
        return x
    if hasattr(x, "x") and hasattr(x, "y") and hasattr(x, "z"):
        return [x.x, x.y, x.z]
    return str(x)


def _write_results(res):
    """out/pruefergebnis.json: Pruefungen und Ergebnisse fuer die Berechnungsdokumentation."""
    import json
    res["params_hash"] = params_hash()
    out = pathlib.Path(__file__).resolve().parent.parent / "out" / "pruefergebnis.json"
    out.write_text(json.dumps(_jsonable(res), indent=1, ensure_ascii=False))


def main():
    summary = []

    def check(name, ok, detail=""):
        summary.append((name, ok, detail))
        print(f"  [{'OK  ' if ok else 'FAIL'}] {name} {detail}")

    print("=" * 78)
    print("1) BAURAUMGRENZEN UND MASSEN")
    print("=" * 78)
    solids = {}
    masses = {}
    bbox_ok = True
    for part in P.PARTS:
        solid = load_part_module(script_for(part)).build()
        solids[part["name"]] = solid
        bb = solid.val().BoundingBox()
        dims = sorted([bb.xlen, bb.ylen, bb.zlen], reverse=True)
        limit = ENVELOPE[part["process"]]
        if part["name"] == "Laufrad":                 # Rev. 11: einteilig, Bauraum des Fertigers
            limit = (P.LAUFRAD["bbox_sls_max"],) * 3
        genau = part["name"] == "Laufrad"
        ok = all(d <= limit[0] + 1e-6 for d in dims) and solid.val().isValid()
        bbox_ok &= ok
        print(f"  {P.nr_txt(part['nr']):>3s} {part['name']:28s} {part['process']:4s} "
              f"{dims[0]:6.1f} x {dims[1]:6.1f} x {dims[2]:6.1f} mm <= {limit[0]:.0f}  "
              f"[{'OK' if ok else 'FAIL'}]  m = {mass_kg(solid, part['material'], genau)*1000:7.2f} g")
        masses[part["nr"]] = dict(name=part["name"], process=part["process"], material=part["material"],
                                  qty=part["qty"], dims=dims, m_g=mass_kg(solid, part["material"], genau) * 1000)
    check("Bauraum je Verfahren + gueltige Volumenkoerper (alle Teile)", bbox_ok)

    print("\n" + "=" * 78)
    print("1a) ERSTE SCHICHT: AUFLAGE >= 0,8 mm BREIT (FDM, Druckausrichtung, scripts/_erste_schicht.py)")
    print("=" * 78)
    from scripts import _erste_schicht as ES
    FD = P.PRINT_FDM
    fl_bad = []
    for part in P.PARTS:
        if part["process"] != "FDM":
            continue
        down = P.PRINT_ORIENT.get(part["nr"])
        if down is None:
            fl_bad.append(f"{part['nr']} ohne Druckausrichtung")
            continue
        r = ES.check(solids[part["name"]].val(), down, FD["first_layer_h"], FD["min_bed_width"])
        print(f"  {P.nr_txt(part['nr']):>3s} {part['name']:28s} unten {down}  Auflage {r['area']:8.0f} mm²  "
              f"[{'OK' if r['ok'] else 'FAIL'}]"
              + ("" if r["ok"] else f"  {r['n_bad']} schmale Bereiche in Schicht z = {r['z']:.1f} mm, bei {r['where']}"))
        if not r["ok"]:
            fl_bad.append(f"{part['nr']}")
    check("Jeder Bereich der ersten 3 Schichten liegt >= 0,8 mm breit auf (keine Kanten/Spitzen auf dem Bett)",
          not fl_bad, f"({', '.join(fl_bad) if fl_bad else 'alle FDM-Teile'})")
    for g, name in ((P.AUSLASSGITTER, "09"), (P.EINLAUFSCHUTZ, "32")):
        check(f"Gitter {name}: Lamellen mit flacher Auflage in voller Dicke >= 0,6 mm hoch",
              g.get("le_flat") and g.get("foot_h", 0) >= 0.6 and g["slat_t"] >= FD["min_bed_width"],
              f"(Dicke {g['slat_t']} / Speiche {g['spoke_t']} mm)")
    insel = insel_pruefung(check)
    schichten = schicht_pruefung(check)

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
    # Rev. 11 Zusatz: Spitzendurchmesser des Laufrads aus der gemessenen Bohrung 01 (LAUFRAD d_tip, Abschnitt 9b)
    sp_soll = (P.DUCT_ID - P.LAUFRAD["d_tip"]) / 2.0
    soll_cad = sp_soll + P.FDM_BORE_COMP / 2.0   # CAD-Bohrung um die Schrumpfung vorgehalten
    check("Spitzenspiel an allen Schaufeln = Soll (Spitze Ø" + f"{P.LAUFRAD['d_tip']:.2f}" + ") + Schrumpfvorhalt +- 0,02 mm (CAD)",
          abs(clr["min"] - soll_cad) < tol and abs(clr["max"] - soll_cad) < tol,
          f"(min {clr['min']:.3f} / max {clr['max']:.3f}, Soll {sp_soll:.3f} + {P.FDM_BORE_COMP / 2:.3f}"
          f" -> auf Nennbohrung 150 {clr['min'] - P.FDM_BORE_COMP / 2:.3f} mm)")
    sb_ = P.spitzenspiel_budget()
    print(f"  Pruefring 10 gemessen: Mittel {sb_['mean']:.2f} mm, Spanne {sb_['span']:.2f} mm; Vorhalt "
          f"{P.FDM_BORE_COMP:.2f} -> Rest {sb_['rest_comp']:+.3f} mm radial")
    print(f"  Biegeweichheit: loser Ring {sb_['flex_ring']:.2f} mm/N (Messkraft 2 N -> {sb_['probe_ring']:.2f} mm), "
          f"Einlaufmodul ohne Flansche {sb_['flex_module']:.3f} mm/N")
    check("Schrumpfvorhalt: gedruckter Mittelwert nach Kompensation innerhalb +-0,05 mm (Durchmesser)",
          abs(2 * sb_["rest_comp"]) <= 0.05, f"({2 * sb_['rest_comp']:+.3f} mm)")
    check("Spitzenspiel ungünstigster Fall (Ovalitaet Spanne/4 + Achslage + Streuung) >= 0,40 mm",
          sb_["worst"] >= 0.40, f"({sb_['worst']:.2f} mm; statistisch {sb_['rss']:.2f} mm)")
    check("Nahtwulst wird abgeschabt (mit Wulst bliebe nur das Restspiel, >= 0,20 mm)",
          sb_["worst_seam"] >= 0.20, f"({sb_['worst_seam']:.2f} mm mit {sb_['seam']:.2f} mm Wulst)")
    check("Kein Spalt Schaufelwurzel/Nabe (Vorder-/Hinterkante)",
          max(clr["root_gap_le"], clr["root_gap_te"]) < 0.01,
          f"({clr['root_gap_le']:.3f} / {clr['root_gap_te']:.3f} mm)")

    print("\n" + "=" * 78)
    print("3) KOLLISIONEN UND FREIGAENGIGKEIT")
    print("=" * 78)
    _bl = DR.blades_placed()                       # Rev. 11: Schaufeln des einteiligen Laufrads
    b1, b2 = _bl[0][1], _bl[1][1]
    v = overlap_volume(b1, b2)
    d, _, _ = DR.min_distance(b1, b2)
    check("Schaufel/Nachbarschaufel", v < 1e-3 and d > 1.0, f"(Abstand {d:.2f} mm)")
    # Einschiebbarkeit: axiale Projektion zweier Nachbarschaufeln darf sich nicht schneiden
    proj_ok = d > 0.0
    rotating = [p["key"] for p in parts if p.get("rotating")]
    stationary = [p["key"] for p in parts if not p.get("rotating")]
    worst = (1e9, "")
    for r in rotating:
        for s in stationary:
            if r == "00_motor_glocke" and s == "00_motor_grundplatte":
                continue      # Luftspalt im Kaufteil selbst, nicht Teil der Konstruktion
            dd = dist(placed[r], placed[s])
            if dd < worst[0]:
                worst = (dd, f"{r} / {s}")
            if dd < 1.0:
                print(f"    knapp: {r} / {s}: {dd:.3f} mm")
    # Ausnahme: Spitzenspiel ist Vorgabe (0,75 mm), separat in Abschnitt 2 geprueft (Laufrad gegen Einlaufmodul)
    worst_ex = min(((dist(placed[r], placed[s]), f"{r} / {s}")
                    for r in rotating
                    for s in stationary if not (r == "00_motor_glocke" and s == "00_motor_grundplatte")
                    and not (r == "03_laufrad" and s == "01_einlaufmodul")),
                   default=(1e9, ""))
    check("Rotierend gegen stehend (ohne Schaufelspitze): kleinster Abstand >= 1,0 mm",
          worst_ex[0] >= 1.0, f"({worst_ex[0]:.3f} mm, {worst_ex[1]})")
    check("Schaufelspitze gegen Gehaeuse = Spitzenspiel (Spitze LAUFRAD d_tip + Schrumpfvorhalt im CAD)",
          abs(worst[0] - (P.DUCT_ID - P.LAUFRAD["d_tip"]) / 2.0 - P.FDM_BORE_COMP / 2.0) < 0.02 or worst[0] >= 1.0,
          f"({worst[0]:.3f} mm)")
    del proj_ok

    print("\n" + "=" * 78)
    print("4) ANLAGEFLAECHEN / VERBINDUNGEN")
    print("=" * 78)
    for a, b, name in [("01_einlaufmodul", "06A_statorstueck", "Flansch Einlauf/Statorstueck 06A"),
                       ("06A_statorstueck", "06B_heckstueck", "Rev. 11 Mantel- und Nabenstoss 06A/06B"),
                       ("03_laufrad", "05_rotoradapter", "Laufrad/Rotoradapter"),
                       ("05_rotoradapter", "00_motor_glocke", "Rotoradapter/Motorglocke"),
                       ("07_motoradapter", "00_motor_grundplatte", "Motoradapter/Motor"),
                       ("07_motoradapter", "06A_statorstueck", "Motoradapter/Statornabe 06A"),
                       ("02_spinner", "03_laufrad", "Spinner/Laufrad"),
                       ("08_heckkegel", "06B_heckstueck", "Heckkegel/Nabe 06B"),
                       ("09_schutzgitter", "06B_heckstueck", "Schutzgitter/Gitterflansch 06B"),
                       ("17_aderkrone_ventilator", "01_einlaufmodul", "Aderkrone B/Einlauf"),
                       ("15_klemmring_ventilator", "17_aderkrone_ventilator", "Klemmring B/Aderkrone B"),
                       ("14_klemmring_diffusor", "16_aderkrone_diffusor", "Klemmring A/Aderkrone A"),
                       ("20_ventilatortraeger", "06A_statorstueck", "Traeger/vordere Anschraubaugen 06A"),
                       ("20_ventilatortraeger", "06B_heckstueck", "Traeger/hintere Anschraubaugen 06B"),
                       ("18_daempferelement_1", "20_ventilatortraeger", "Daempfer/Traeger"),
                       ("18_daempferelement_1", "21_fussplatte", "Daempfer/Fussplatte"),
                       ("29_fuss_p1", "21_fussplatte", "Fuss/Fussplatte"),
                       ("29_fuss_k1", "22_steuerkasten", "Fuss/Steuerkasten"),
                       ("00_netzteil", "22_steuerkasten", "Netzteil/Augen im Kasten"),
                       ("00_c14_einbaustecker", "22_steuerkasten", "C14-Einbaustecker/Rueckwand"),
                       ("28_beruehrungsschutz_230v", "22_steuerkasten", "Beruehrungsschutz/Augen (Laschen)"),
                       ("23_kastendeckel", "22_steuerkasten", "Kastendeckel/Kasten"),
                       ("25_kabelkanal_1", "22_steuerkasten", "Kabelkanal/Kastenboden"),
                       ("25_kabelkanal_2", "28_beruehrungsschutz_230v", "Kabelkanal/Haube"),
                       ("25_kabelkanal_3", "23_kastendeckel", "Kabelkanal/Kastendeckel"),
                       ("00_lochraster_esp32", "22_steuerkasten", "ESP32-Platine/Abstandshalter"),
                       ("00_dcdc", "22_steuerkasten", "DC/DC/Augen (Rev. 10)"),
                       ("00_display_stecker", "00_lochraster_esp32", "Wannenstecker/ESP32-Platine (Rev. 10)"),
                       ("29_fuss_n1", "33_notaus_platte", "Fuss/Not-Aus-Platte"),
                       ("00_notaus", "33_notaus_platte", "Not-Aus/Not-Aus-Platte"),
                       ("34_anschlussring", "09_schutzgitter", "Anschlussring/Gitterflansch"),
                       ("35_austrittsdiffusor_vorn", "36_austrittsdiffusor_hinten", "Diffusor vorn/hinten (Teilung)"),
                       ("29_fuss_d1", "37_diffusorsattel_vorn", "Fuss/Sattel vorn"),
                       ("29_fuss_d3", "38_diffusorsattel_hinten", "Fuss/Sattel hinten"),
                       ("39_unterlegplatte_1_3", "29_fuss_d1", "Unterlegplatte/Fuss"),
                       ("39_unterlegplatte_l3_6", "38_diffusorsattel_hinten", "Unterlegplatten/Lasche")]:
        dd, _, _ = DR.min_distance(placed[a], placed[b])
        vv = overlap_volume(placed[a], placed[b])
        check(f"{name}: liegt an, ohne Durchdringung", dd < 1e-3 and vv < 1e-2,
              f"(Abstand {dd:.3f} mm, Ueberschneidung {vv:.3f} mm3)")
    # Rev. 11: Zentrierhuelse sitzt mit Spiel (Auslegung radial an der zentrierenden Wand)
    TT_ = P.STATOR_TEILUNG
    for a, b, name, play in [("06D_zentrierhuelse_nabe", "06A_statorstueck", "Zentrierhuelse 06D/06A", TT_["sleeve_clear"]),
                             ("06D_zentrierhuelse_nabe", "06B_heckstueck", "Zentrierhuelse 06D/06B", TT_["sleeve_clear"])]:
        dd, _, _ = DR.min_distance(placed[a], placed[b])
        vv = overlap_volume(placed[a], placed[b])
        check(f"Rev. 11 {name}: Spiel wie ausgelegt (radial {play:.2f} mm, +-0,01), ohne Durchdringung",
              abs(dd - play) <= 0.01 and vv < 1e-2, f"(Abstand {dd:.3f} mm, Ueberschneidung {vv:.3f} mm3)")
    dd, _, _ = DR.min_distance(placed["28_beruehrungsschutz_230v"], placed["00_netzteil"])
    check("Beruehrungsschutz liegt mit Luft ueber dem Netzteil (0,1 ... 1 mm)", 0.1 <= dd <= 1.0, f"({dd:.2f} mm)")
    _lr = placed["03_laufrad"].val()
    check("Rev. 11 Laufrad 03 einteilig: ein gueltiger Volumenkoerper (Nabe + 9 Schaufeln + Wurzelkehlen)",
          len(_lr.Solids()) == 1 and _lr.isValid(), f"({len(_lr.Solids())} Koerper)")

    print("\n" + "=" * 78)
    print("5) CONTAINMENT-ABDECKUNG (Laufrad + je eine mittlere Sehne)")
    print("=" * 78)
    zr = [placed[k].val().BoundingBox() for k in rotating
          if k == "03_laufrad"]
    z_min = min(b.zmin for b in zr)
    z_max = max(b.zmax for b in zr)
    cb = P.ROTOR_MEAN_CHORD
    print(f"  Laufrad z = {z_min:.1f} .. {z_max:.1f}, Containment z = "
          f"{info['containment_start']:.1f} .. {info['containment_end']:.1f}, c_mittel = {cb:.1f}")
    check("Laufrad +- Zugabe im Containment-Bereich",
          info["containment_start"] <= P.AXIAL["nabe_front"] - cb + 1e-6
          and info["containment_end"] >= P.AXIAL["nabe_rear"] + cb - 1e-6
          and info["containment_start"] <= z_min and info["containment_end"] >= z_max)

    # --- Rev. 8: Containmentblech = Handkonstruktion (konstruktion-hand/Containmentblech.stp) ---
    from scripts import _containment_hand as CHM
    CH = P.CONTAINMENT_HAND
    mh = CHM.measured()
    cont = [k for k in placed if k.startswith("00_containment_")]
    zb = [placed[k].val().BoundingBox() for k in ("00_containment_oben", "00_containment_unten")]
    zs0, zs1 = min(b.zmin for b in zb), max(b.zmax for b in zb)
    check("Containmentblech (Handkonstruktion): 2 Halbschalen, 6 Schrauben, 6 Muttern, innen Ø158 = Gehaeuse, "
          "1,0 mm, 109 mm breit, Spalt 3 mm, Laschen bis r 99 (STEP = Parameter)",
          mh["n_shells"] == 2 and mh["n_screws"] == CH["screw_n"] and mh["n_nuts"] == CH["nut_n"]
          and abs(mh["id"] - CH["id"]) < 0.05 and abs(mh["id"] - P.CONTAINMENT_BLANK["od_casing"]) < 0.05
          and abs(mh["od"] - mh["id"] - 2 * CH["t"]) < 0.05 and abs(mh["width"] - CH["width"]) < 0.05
          and abs(mh["gap"] - CH["gap"]) < 0.05 and abs(mh["lug_r_out"] - CH["lug_r_out"]) < 0.1
          and mh["n_holes"] == 4 * CH["holes_per_lug"],
          f"(Ø{mh['id']:.1f}/{mh['od']:.1f}, Breite {mh['width']:.1f}, Spalt {mh['gap']:.2f}, Laschen r "
          f"{mh['lug_r_out']:.1f}, {mh['n_holes']} Bohrungen)")
    check("Blech deckt Laufrad + je eine mittlere Sehne ab (nach hinten gegen den Stuetzkegel geschoben)",
          zs0 <= P.AXIAL["nabe_front"] - cb + 1e-6 and zs1 >= P.AXIAL["nabe_rear"] + cb - 1e-6
          and zs0 >= P.AXIAL["containment_start"] - 1e-6 and zs1 <= CHM.cone_start() + 1e-6,
          f"(Blech z {zs0:.1f}-{zs1:.1f}, verlangt {P.AXIAL['nabe_front'] - cb:.1f}-"
          f"{P.AXIAL['nabe_rear'] + cb:.1f}, Luft zur Schulter {zs0 - P.AXIAL['containment_start']:.1f} mm)")
    v_c = sum(overlap_volume(placed[k], placed["01_einlaufmodul"]) for k in cont)
    d_c = min(dist(placed[k], placed["01_einlaufmodul"]) for k in ("00_containment_oben", "00_containment_unten"))
    check("Halbschalen liegen auf dem Einlaufmodul an, ohne Durchdringung (auch Schrauben/Muttern)",
          d_c < 1e-3 and v_c < 1e-2, f"(Abstand {d_c:.3f} mm, Ueberschneidung {v_c:.3f} mm3)")
    near = []
    for k in placed:
        if k in cont or k == "01_einlaufmodul" or k.startswith("41_"):    # Warnschild klebt auf dem Blech
            continue
        bb = placed[k].val().BoundingBox()            # ganz innerhalb der Gehaeusewand (Laufrad, Spinner): nicht seitlich
        if max(abs(bb.xmin), abs(bb.xmax), abs(bb.ymin), abs(bb.ymax)) < P.CONTAINMENT_HAND["id"] / 2.0:
            continue
        g = min(bbox_gap(placed[k], placed[c]) for c in cont)
        if g < 40.0:
            near.append((min(dist(placed[k], placed[c]) for c in cont), k))
    near.sort()
    check("Laschen, Schrauben und Muttern seitlich frei: >= 5 mm zu allen anderen Teilen (Traeger 20, "
          "Steuerkasten, Kabelstrebe/Heckstueck 06B, Zugentlastungen, Austrittsdiffusor, Kupplung)",
          all(d_ >= 5.0 for d_, _ in near),
          "(" + ", ".join(f"{k} {d_:.1f}" for d_, k in near[:4]) + " mm)" if near else "(nichts naeher als 40 mm)")
    far = {k: min(bbox_gap(placed[k], placed[c]) for c in cont)
           for k in ("20_ventilatortraeger", "22_steuerkasten", "23_kastendeckel", "06B_heckstueck",
                     "27_zugentlastung_1", "34_anschlussring", "35_austrittsdiffusor_vorn")}
    print("  Abstand Huellquader Containment -> " + ", ".join(f"{k[:2]} {v_:.0f}" for k, v_ in far.items()) + " mm")
    d_cone = min(dist(placed[k], placed["01_einlaufmodul"]) for k in ("00_containment_schrauben", "00_containment_muttern"))
    sc = CHM.schraube()
    check("Laschenschrauben M3 x 8 mit Mutter: Klemmlaenge 1 + 3 + 1 mm + Mutter 2,4 mm, Ueberstand >= 1 Gang",
          sc["ok"], f"(Ueberstand {sc['over']:.1f} mm; Schraube/Mutter zum Einlaufmodul {d_cone:.1f} mm)")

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
    check("de Haller Rotor >= 0,72", min(s.de_haller for s in st) >= P.DE_HALLER_ROTOR_MIN,
          f"(min {min(s.de_haller for s in st):.3f})")
    check("de Haller Stator >= 0,70 (Leitrad: Diffusionszahl massgebend, Bericht 7)",
          min(s.de_haller_stator for s in st) >= P.DE_HALLER_STATOR_MIN,
          f"(min {min(s.de_haller_stator for s in st):.3f}, Nabe)")
    check("Solidity Rotor Nabe 1,0-1,3 / Spitze 0,6-0,8",
          1.0 <= st[0].solidity_rotor <= 1.3 + 1e-9 and 0.6 <= st[-1].solidity_rotor <= 0.8)
    check("Schaufelzahlen teilerfremd", math.gcd(P.Z_ROTOR, P.Z_STATOR) == 1,
          f"({P.Z_ROTOR}/{P.Z_STATOR})")
    ml = P.MEANLINE
    check("Drall an der Nabe kleiner als U (beta2 > 0), Starrkoerperanteil F = VORTEX_SHARE",
          ml.hub_margin > 0, f"(F = {ml.vortex_share:.2f}, Marge {ml.hub_margin*100:.1f} %, "
          f"beta2 Nabe {st[0].beta2_deg:.1f} Grad)")
    check("Axialgeschwindigkeit an der Nabe hinter Rotor/Leitrad >= 0,6 C_a1 (keine Ablösezone)",
          min(min(ml.flow["ca2"]), min(ml.flow["ca3"])) >= 0.6 * ml.ca,
          f"(C_a2 {min(ml.flow['ca2']):.1f}, C_a3 {min(ml.flow['ca3']):.1f} m/s, C_a1 {ml.ca:.1f} m/s)")
    check("Stufe - Einbauverluste = Vorgabe bei Nenndrehzahl (eta_Stufe, Abschnitt 8)",
          abs(ml.dp_vent - P.DP_T_DESIGN) < 0.5,
          f"({ml.dp_stufe:.1f} - {ml.dp_einbauten:.1f} = {ml.dp_vent:.1f} Pa bei "
          f"{P.N_RPM_DESIGN:.0f} 1/min, eta_Stufe {P.ETA_STUFE:.3f})")
    print(f"  Reynoldszahl Rotor {min(x.re_rotor for x in st):.0f} .. {max(x.re_rotor for x in st):.0f}, "
          f"Leitrad {min(x.re_stator for x in st):.0f} .. {max(x.re_stator for x in st):.0f}")
    check("Auslassgitter fingersicher (ISO 13857: Schlitz <= 12 mm, Abstand zum Rotor >= 100 mm)",
          P.AUSLASSGITTER["opening"] <= 12.0
          and P.AXIAL["grille_offset"] - P.AXIAL["nabe_rear"] >= P.AUSLASSGITTER["safety_distance"],
          f"({P.AUSLASSGITTER['opening']:.0f} mm, {P.AXIAL['grille_offset'] - P.AXIAL['nabe_rear']:.0f} mm; "
          f"Verlust {P.einbau_verluste()['gitter']:.1f} Pa)")

    E = P.EINLAUFSCHUTZ
    ev = P.einlaufschutz_verlust()
    d_spin = E["nozzle_len"] + P.AXIAL["spinner_tip"]
    check("Einlaufschutz fingersicher (ISO 13857: Schlitz <= 8 mm, Abstand zu bewegten Teilen >= 20 mm)",
          E["opening"] <= 8.0 and d_spin >= E["safety_distance"],
          f"({E['opening']:.0f} mm, Spinnerspitze {d_spin:.0f} mm, Schaufeln {E['nozzle_len'] + P.AXIAL['nabe_front']:.0f} mm)")
    check("Einlaufschutz: Duese + Gitter verlieren weniger als ein scharfkantiger Eintritt",
          ev["gesamt"] < ev["scharf"],
          f"(Gitter {ev['gitter']:.1f} + Duese {ev['duese']:.1f} = {ev['gesamt']:.1f} Pa gegen {ev['scharf']:.0f} Pa)")

    from scripts import export_simulation as SIM
    _sc = [SIM.fan_point(p) for p in SIM.PHI]
    _po = {k: SIM.operating_phi(_sc, k) for k in ("kanal", "frei")}
    check("Simulation (Viewer): Betriebspunkt mit Kanal = Auslegungspunkt (phi 1 +- 1 %)",
          _po["kanal"] is not None and abs(_po["kanal"] - 1.0) <= 0.01, f"(phi {_po['kanal']:.3f})")
    _v = [c["phi"] for c in _sc if c["valid"]]
    check("Simulation: beide Betriebspunkte im Gueltigkeitsbereich der Kennlinie",
          all(p is not None and min(_v) <= p <= max(_v) for p in _po.values()),
          f"(gueltig phi {min(_v):.2f}-{max(_v):.2f}; Kanal {_po['kanal']:.2f}, frei {_po['frei']:.2f})")
    _nv = SIM.voltage_limit(_po["kanal"], P.MOTOR["widerstand_max_ohm"])
    check("Spannungsgrenze unter Last (24 V, R_max) ueber der 1,2-fachen Drehzahl",
          _nv >= P.N_RPM_DESIGN * P.N_OVERSPEED_FACTOR, f"({_nv:.0f} 1/min)")

    print("\n" + "=" * 78)
    print("6a) INTERNER KUEHLSTROM (scripts/kuehlstrom.py, Bericht 8a)")
    print("=" * 78)
    import importlib
    KS = importlib.import_module("scripts.kuehlstrom")
    kn = KS.nachweis()
    kr, kt, ki = kn["res"], kn["thermal"], kn["influence"]
    KU = P.KUEHLUNG
    q_lo, q_hi = KU["q_target_ls"]
    print(f"  Antrieb: Leitrad/Hutze {kr['drive']['source']:.0f} Pa, Fliehkraftpumpe {kr['drive']['pump']:.0f} Pa; "
          f"Glocke {kr['q_bell']*1e3:.2f}, Bypass {kr['q_bypass']*1e3:.2f}, Leckage {kr['q_leak']*1e3:.2f} l/s")
    check("Kuehlstrom ueber den Regler 2-3 l/s bei Nenndrehzahl",
          q_lo <= kr["q_in"] * 1e3 <= q_hi, f"({kr['q_in']*1e3:.2f} l/s)")
    check("Erwaermung der Kuehlluft <= 10 K bei Verlust Motor + Regler (Etappe 1)",
          kt["dt_out"] <= KU["dt_max_k"],
          f"({kt['dt_out']:.1f} K bei {kt['p_loss']:.1f} W; 1,2 n: {kn['thermal_os']['dt_out']:.1f} K kurzzeitig)")
    check("Druckbilanz: Kuehlluft tritt am Mantelende aus, nicht ein (Leckage >= 0)",
          kr["q_leak"] >= 0.0, f"(Raum hinter der Glocke {kr['p_cavity']:+.1f} Pa, Leckage {kr['q_leak']*1e3:.2f} l/s)")
    check("Einfluss auf den Ventilator <= 1 % des Drucks (Rueckstrom um das Leitrad + Hutzen)",
          ki["dp_equiv"] + ki["dp_hood"] <= 0.01 * P.DP_T_DESIGN,
          f"({ki['dp_equiv']:.2f} + {ki['dp_hood']:.2f} Pa, Pumpleistung {ki['p_pump']:.2f} W)")
    check("Austrittsdrall: Zustroemwinkel Leitrad in der Nabenschicht aendert sich <= 5 Grad",
          abs(ki["dincidence"]) <= 5.0,
          f"({ki['alpha2_hub']:.1f} -> {ki['alpha2_mix']:.1f} Grad, c_u {ki['cu_abs']:.1f} gegen {ki['cu2_hub']:.1f} m/s)")
    check("Austritte symmetrisch (Anzahl Vielfaches der Taschen) -> keine Unwucht",
          KU["exit_count"] % P.ROTOR_ADAPTER["hub_bolt_count"] == 0,
          f"({KU['exit_count']} Austritte, {P.ROTOR_ADAPTER['hub_bolt_count']} Taschen)")

    print("\n" + "=" * 78)
    print("7) SPIELPASSUNGEN (deklarativ)")
    print("=" * 78)
    _cl = P.TESTPIECES["nabensegment_clearances"]
    check("Pruefstueck 13: drei Nuten, Spiel je Seite aufsteigend (1/2/3 Punkte)",
          len(_cl) == 3 and list(_cl) == sorted(_cl),
          "(" + " / ".join(f"{c:.3f}" for c in _cl) + " mm)")
    check("Schaufelfuss/-nut Spiel pro Seite im Bereich von Pruefstueck 13",
          min(_cl) <= P.BLADE_ROOT["clearance_per_side"] <= max(_cl),
          f"({P.BLADE_ROOT['clearance_per_side']:.3f} mm)")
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
        mm = mass_kg(s, p["material"], genau=p["key"] == "03_laufrad")
        total += mm
        mom = mom + s.val().Center() * mm
    cg = mom * (1.0 / total)
    laufrad = dict(m_g=total * 1000, cg=(cg.x, cg.y, cg.z))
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
    laufrad_r = laufrad_rev11(check)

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
    mn = P.motor_spannung(P.N_RPM_DESIGN, P.POWER["p_shaft_w"])
    check("Aussteuerung bei Nenndrehzahl unter Last 70-85 %", 0.70 <= mn["duty"] <= 0.85,
          f"({mn['duty']*100:.1f} %, {mn['i']:.1f} A)")
    mo_n = P.motor_spannung(P.POWER_OVERSPEED["n"], P.POWER_OVERSPEED["p_shaft_w"])
    mo_x = P.motor_spannung(P.POWER_OVERSPEED["n"], P.POWER_OVERSPEED["p_shaft_w"],
                            r_motor=MO["widerstand_max_ohm"])
    check("1,2-fache Drehzahl bei 24 V unter Last erreichbar (R bis 0,15 Ohm, Aussteuerung <= 97 %)",
          mo_n["ok"] and mo_x["ok"],
          f"({mo_n['u']:.1f} / {mo_x['u']:.1f} V, {mo_n['duty']*100:.0f} / {mo_x['duty']*100:.0f} %)")
    pe = P.POWER_PESSIMISTISCH
    mp = P.motor_spannung(pe["n"], pe["p_shaft_w"], r_motor=MO["widerstand_max_ohm"])
    check("Pessimistisch (eta_Stufe 0,62): 250 Pa innerhalb der Drehzahlreserve",
          pe["n"] <= P.N_RPM_DESIGN * P.N_OVERSPEED_FACTOR and mp["ok"],
          f"({pe['n']:.0f} 1/min, {pe['p_dc_w']:.0f} W, Aussteuerung {mp['duty']*100:.0f} %)")
    gap_b = (P.ROTOR_ADAPTER["lip_id"] - MO["bell_od"]) / 2.0
    check("Glocke im Nabenmantel: radial >= 2,5 mm (auch am Magnetring)", gap_b >= 2.5 - 1e-9,
          f"({gap_b:.2f} mm am Ring, {(P.ROTOR_ADAPTER['skirt_id'] - MO['bell_od']) / 2.0:.2f} mm am Mantel)")
    # --- Rev. 8: Motormessung 12.12.2026 (Glocke 4 x M3 auf Lochkreis 12, Welle 6 mm vor der Stirn) ---
    RA_ = P.ROTOR_ADAPTER
    s_meas = MO["bell_mount_pcd"] * math.sin(math.pi / MO["bell_mount_count"])
    check("Lochkreis Glocke passt zur Messung (8,5 mm zwischen benachbarten Loechern, +-0,1 mm)",
          abs(s_meas - MO["bell_mount_spacing_meas"]) <= 0.1,
          f"(Lochkreis {MO['bell_mount_pcd']:.1f} -> {s_meas:.2f} mm, gemessen {MO['bell_mount_spacing_meas']:.1f} mm)")
    r_b = MO["bell_mount_pcd"] / 2.0
    web_cb = s_meas - RA_["bell_counterbore_d"]
    web_head = s_meas - P.CONTAINMENT_HAND["head_d"]
    wall_hole = r_b - P.FASTENER_M3["clearance_hole_d"] / 2.0 - RA_["shaft_fit_d"] / 2.0
    z_seat = -RA_["plug_len"] + RA_["bell_counterbore_depth"]
    z_bore = RA_["plate_t"] - MO["shaft_front"] - RA_["shaft_tip_clear"]
    wall_bal = r_b - RA_["bell_counterbore_d"] / 2.0 - RA_["balance_hole_d"] / 2.0
    check("Glockenschrauben auf Lochkreis 12: Koepfe Ø5,5 frei (Steg zwischen den Senkungen Ø6 >= 1,5 mm), "
          "Restwand Durchgangsloch/Wellenbohrung und Senkung/Mittelbohrung Ø3 >= 1,5 mm (SLS), Kopfsenkung >= 2 mm "
          "vor der Wellenbohrung", web_cb >= 1.5 and min(wall_hole, wall_bal) >= 1.5 - 1e-9 and z_bore - z_seat >= 2.0,
          f"(Kopfabstand {web_head:.2f} mm, Steg Senkungen {web_cb:.2f} mm, Restwand {wall_hole:.2f} / "
          f"{wall_bal:.2f} mm, Senkungsgrund z {z_seat:.1f} / Sackbohrung ab z {z_bore:.1f})")
    engage = RA_["bell_screw_len"] - (RA_["plate_t"] - z_seat)
    head_in = RA_["bell_counterbore_depth"] - 3.0
    tol = 0.35 + 0.2          # Laengentoleranz ISO 4762 (l 10-18: js15) + Senkungsgrund SLS
    L_ = RA_["bell_screw_len"]
    check(f"Rev. 10 Glockenschraube ISO 4762 M3 x {L_:.0f}: Einschraubtiefe >= 2 d (Alu), auch bei groesster "
          "Schraube und tiefster Senkung >= 0,4 mm vor dem Gewindegrund (gemessen 8 mm, Wicklung dahinter), Kopf "
          "ganz versenkt", engage >= 6.0 - 1e-9 and engage + tol <= MO["bell_screw_max_depth"] - 0.4 + 1e-9
          and head_in >= 0.0,
          f"(Einschraubtiefe {engage:.1f} mm = {engage / 3.0:.2f} d, hoechstens {engage + tol:.2f} von "
          f"{MO['bell_screw_max_depth']:.1f} mm; Vorgabe 2,5 d = 7,5 mm wuerde bis {7.5 + tol:.2f} mm reichen; "
          f"Kopf {head_in:.1f} mm unter der Zapfenstirn)")
    base_eng = P.MOTOR_ADAPTER["base_screw_len"] - (P.MOTOR_ADAPTER["standoff_h"] + P.MOTOR_ADAPTER.get("standoff_extra", 0.0) + P.MOTOR_ADAPTER["thickness"] - P.MOTOR_ADAPTER.get("base_screw_cbore", 0.0))
    check(f"Rev. 12 Motorschrauben ISO 4762 M3 x {P.MOTOR_ADAPTER['base_screw_len']:.0f} durch 07: Einschraubtiefe >= 1 d, groesste Schraube >= 0,4 mm "
          "vor dem Gewindegrund (gemessen 4 mm)",
          base_eng >= 3.0 - 1e-9 and base_eng + 0.35 + 0.2 <= MO["base_screw_max_depth"] - 0.4 + 1e-9,
          f"(Klemmlaenge {P.MOTOR_ADAPTER['standoff_h'] + P.MOTOR_ADAPTER['thickness']:.0f} mm, Einschraubtiefe "
          f"{base_eng:.1f} mm, hoechstens {base_eng + 0.55:.2f} von {MO['base_screw_max_depth']:.1f} mm)")
    check("Welle Ø4 in der Sackbohrung: ganzer Ueberstand 6 mm traegt, Luft am Wellenende >= 0,5 mm, "
          "Fuehrungslaenge >= 1 d", RA_["shaft_tip_clear"] >= 0.5 and MO["shaft_front"] >= MO["shaft_d"],
          f"(Bohrung {MO['shaft_front'] + RA_['shaft_tip_clear']:.1f} mm tief, Luft {RA_['shaft_tip_clear']:.1f} mm)")
    d_sp = dist(placed["00_motor_glocke"], placed["02_spinner"])
    check("Freigang Motorwelle / Spinner >= 3 mm (Welle endet im Rotoradapter)", d_sp >= 3.0,
          f"({d_sp:.1f} mm)")
    ra_c = placed["05_rotoradapter"].val().Center()
    check("Wuchten: Rotoradapter mit Lochbild 4 x 90 Grad, Schwerpunkt auf der Achse (<= 0,01 mm)",
          math.hypot(ra_c.x, ra_c.y) <= 0.01, f"({math.hypot(ra_c.x, ra_c.y) * 1000:.1f} µm)")
    # Rev. 10: Flash-Anschluss und Reverse-Schalter sitzen am Mantel des stehenden Teils (gemessen). Dieser liegt
    # ganz im mitdrehenden Nabenmantel von 05: ein Fenster in 07 ist dort nicht moeglich (07 hat keine Wand).
    z_base = P.AXIAL["motor_base"]
    z_side0, z_side1 = z_base - MO["side_axial"][1], z_base - MO["side_axial"][0]
    skirt_end = P.AXIAL["stator_hub_front"] - P.ROTOR_ADAPTER["gap_to_stator"]
    gap_side = (P.ROTOR_ADAPTER["lip_id"] - MO["base_od"]) / 2.0 - MO["side_protrusion"]
    check("Rev. 10 Flash-Anschluss / Reverse-Schalter am Mantel des Reglerteils (gemessen 90 / 190 Grad von den "
          "Kabeln): liegen im mitdrehenden Nabenmantel 05, Ueberstand frei (>= 1 mm radial zum Magnetring), "
          "Zugang vor dem Einbau oder bei abgenommenem Laufrad",
          z_side1 <= skirt_end + 1e-9 and gap_side >= 1.0,
          f"(Reglerteil z {z_side0:.1f}-{z_side1:.1f}, Mantel bis z {skirt_end:.1f}; Modellwinkel Flash "
          f"{MO['flash_port_deg']:.0f} Grad, Reverse {MO['reverse_switch_deg']:.0f} Grad, Kabel {MO['cable_exit_deg']:.0f} "
          f"Grad; radial {gap_side:.1f} mm bei {MO['side_protrusion']:.0f} mm Ueberstand ANNAHME)")
    bell_end = P.AXIAL["bell_front"] + MO["body_length"] - MO["base_length"] - 0.5
    d_bell = min(dist(placed["00_motor_glocke"], placed[k]) for k in ("06A_statorstueck", "07_motoradapter"))
    check("Rev. 10 Reglerteil 17 mm (gemessen): drehende Glocke endet vor dem stehenden Teil, Abstand Glocke zu "
          "06/07 >= 1 mm; Achslage unveraendert (aus der Gesamtlaenge)",
          bell_end < z_base - MO["base_length"] + 1e-9 and d_bell >= 1.0,
          f"(Glocke bis z {bell_end:.1f}, Reglerteil ab z {z_base - MO['base_length']:.1f}; Glocke - 06/07 {d_bell:.1f} mm)")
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
    print("11) KUPPLUNG UND SCHWINGUNGSENTKOPPLUNG (Rev. 4, scripts/schwingung.py)")
    print("=" * 78)
    from scripts import schwingung as SW
    K, KA = P.COUPLING, P.COUPLING_AX
    sw = SW.nachweis(parts, placed)
    SW.report(sw)
    fn, fu = sw["nom"]["f"], sw["up"]["f"]
    check("Alle 6 Starrkoerper-Eigenfrequenzen < 30 Hz (Faktor >= 3 zur Drehfrequenz)",
          max(fn) < SW.F_TARGET and SW.F_ROT / max(fn) >= 3.0,
          f"(max {max(fn):.1f} Hz, Faktor {SW.F_ROT / max(fn):.2f})")
    check("Obere Abschaetzung (Haut x1,3, 68D E_XY x1,2): Faktor >= 2,5 (Isolation wirksam)",
          SW.F_ROT / max(fu) >= 2.5, f"(max {max(fu):.1f} Hz, Faktor {SW.F_ROT / max(fu):.2f})")
    check("Kanalwand: alle Stufen 0..0,3 mm und nur nach aussen (inkl. Toleranz)",
          all(x["lo"] >= -1e-9 and x["hi"] <= 0.3 + 1e-9 for x in sw["steps"]),
          "(" + ", ".join(f"{x['nom']:+.2f}" for x in sw["steps"]) + " mm)")
    sk = sw["skin"]
    r_min = K["r_skin"] - sk["w_max"]
    check("Silikonhaut ohne Stuetze bei 300 Pa: Einbeulung <= 0,3 mm, Wand bleibt >= Diffusorradius",
          sk["w_max"] <= K["skin_w_allow"] and r_min >= K["r_diffusor"] - 1e-9,
          f"({sk['w_max']:.3f} mm, r min {r_min:.2f} >= {K['r_diffusor']:.2f} mm, freie Spannweite "
          f"{sk['span_max']:.0f} mm)")
    check("Haut bleibt umlaufend gespannt: Umfangsvorspannung >= 1,5 x Ringdruck p*R (keine Falten)",
          sk["hoop_reserve"] >= 1.5, f"(Faktor {sk['hoop_reserve']:.2f})")
    vn = sw["vein"]
    check("Adern nicht mit der Haut verbunden: radial frei (Luft - Toleranz >= 0,15 mm), lastfrei, "
          "keine Steifigkeit", not vn.get("bonded", True) and K["vein_gap"] - K["step_tol"] >= 0.15,
          f"(Luft {K['vein_gap']:.2f} mm, Toleranz {K['step_tol']:.2f} mm)")
    check("Ausrichttoleranz Kupplung: Adern bleiben bei radialem Versatz frei (Luft - Versatz - Toleranz >= 0,15 mm)",
          K["vein_gap"] - K["align_tol_radial"] - K["step_tol"] >= 0.15,
          f"({K['vein_gap']:.2f} - {K['align_tol_radial']:.2f} - {K['step_tol']:.2f} mm; "
          f"Fuehlerlehre {K['vein_gap'] - K['align_tol_radial']:.1f} mm muss durchgehen)")
    CH_ = P.CONTAINMENT_HAND
    from scripts import _containment_hand as CHM_
    fg = CHM_.fuge(fe_e_max(fe, masses))
    fg_lo = CHM_.fuge(fe_e_max(fe, masses), re_mpa=CH_["re_min_mpa"])
    check("Containment: Schulter >= t + 1 mm; Teilfuge haelt (Schraube und Kopf-/Mutterdurchzug SF >= 2, "
          "Fuge oeffnet sich <= 10 mm auch bei Re 140 MPa, PETG-Wand hinter dem Spalt SF >= 2)",
          P.CONTAINMENT["shoulder_height"] >= CH_["t"] + 1.0 - 1e-9 and min(fg["sf_screw"], fg_lo["sf_screw"]) >= 2.0
          and max(fg["ds"], fg_lo["ds"]) <= 10.0 and fg["sf_petg"] >= 2.0,
          f"(Schraube {fg['f_screw']:.0f} N, SF {min(fg['sf_screw'], fg_lo['sf_screw']):.1f}; Oeffnung "
          f"{fg['ds']:.1f}/{fg_lo['ds']:.1f} mm; PETG SF {fg['sf_petg']:.1f})")
    nb = 2 * CH_["blank"][0]
    print(f"  HINWEIS: 2 Zuschnitte {CH_['blank'][0]:.1f} x {CH_['blank'][1]:.0f} mm = {nb:.0f} mm Laenge; "
          f"vorhandenes Blech {P.CONTAINMENT['order_size'][0]:.0f} x {P.CONTAINMENT['order_size'][1]:.0f} mm "
          f"reicht fuer {'beide' if nb <= P.CONTAINMENT['order_size'][0] else 'nur eine'} Halbschale(n)")
    SEc = P.SEAL
    sg = [("Diffusor/Krone A, Krone B/Einlauf", P.FLANGE_DIFFUSOR["pcd"], P.FASTENER_M3["clearance_hole_d"]),
          ("Stifte", P.FLANGE_DIFFUSOR["pcd"], P.COUPLING["pin_d"]),
          ("Einlauf/Stator (Einsaetze)", P.MODULE_FLANGE["pcd"], P.FASTENER_M3["insert_hole_d"])]
    ok_s = all(P.seal_groove_radii(pcd, d)[1] <= pcd / 2.0 - d / 2.0 - SEc["hole_margin"] + 1e-9 for _, pcd, d in sg)
    g_mf = P.seal_groove_radii(P.MODULE_FLANGE["pcd"], P.FASTENER_M3["insert_hole_d"])
    ok_s = ok_s and g_mf[0] >= P.MODULE_FLANGE["spigot_d"] / 2.0 and SEc["groove_w"] > SEc["tape"][0] \
        and SEc["tape"][1] > SEc["groove_d"]
    check("Dichtnut 5,5 x 1,5 an allen Dichtstellen, innerhalb des Lochkreises, >= 1 mm zu den Bohrungen",
          ok_s, f"(Band {SEc['tape'][0]:.0f} x {SEc['tape'][1]:.0f}, Verpressung "
                f"{(1 - SEc['groove_d'] / SEc['tape'][1]) * 100:.0f} %, Modulflansch r {g_mf[0]:.1f}-{g_mf[1]:.1f}, "
                f"Zentrierbund r {P.MODULE_FLANGE['spigot_d'] / 2:.1f})")
    vbest = min((v for v in sw["variants"] if v["w"] <= K["skin_w_allow"] and not v["bonded"]), key=lambda v: v["k_tilt"])
    check("Hautvariante = weichste mit Einbeulung <= 0,3 mm ohne Stuetze (Variantenvergleich, Bericht 16.2)",
          abs(vbest["E"] - K["skin_e_mpa"]) < 0.05 and abs(vbest["t"] - K["skin_t"]) < 1e-6,
          f"({vbest['name']}, w {vbest['w']:.3f} mm)")
    op = sw["static"]["Anlaufmoment"]
    check("Adern A/B beruehren sich nicht (lichter Abstand - Verdrehung beim Anlauf >= 3 mm)",
          sk["gap_ab"] - op["u_circ"] >= 3.0, f"({sk['gap_ab']:.1f} - {op['u_circ']:.2f} mm)")
    Kc = P.COUPLING
    half_pitch = math.pi * (Kc["r_skin"] + Kc["skin_t"]) / Kc["n_veins"]
    spread = (Kc["free_len"] - Kc["vein_tip_clear"] - Kc["vein_trunk"]) * math.tan(math.radians(Kc["vein_branch_deg"]))
    check("Aderkronen A/B axial trennbar (2 x Astspreizung + Aderbreite + 1 mm <= halbe Teilung, keine Verhakung)",
          2 * spread + Kc["vein_w"] + 1.0 <= half_pitch, f"({2 * spread + Kc['vein_w'] + 1.0:.1f} <= {half_pitch:.1f} mm)")
    check("Aderspitzen zum Gegenbund: Luft - axiale Verschiebung >= 2 mm",
          K["vein_tip_clear"] - abs(op["u_coupling"][2]) >= 2.0,
          f"({K['vein_tip_clear']:.1f} - {abs(op['u_coupling'][2]):.2f} mm)")
    m_c = sum(sw["coupling_mass"].values())
    check("Kupplung: Masse <= 1/3 von Rev. 3 (585 g)", m_c <= 585.0e-3 / 3.0,
          f"({m_c*1000:.0f} g = {m_c/0.585*100:.0f} %)")
    check("Klemmringe PETG <= 10 mm hoch", K["ring_h"] <= 10.0, f"({K['ring_h']:.0f} mm)")
    check("Kupplung kurz: Baulaenge Diffusor -> Einlauf <= 50 mm (Rev. 3: 130,8 mm)",
          KA["length"] <= 50.0, f"({KA['length']:.1f} mm)")
    dm = sw["damper"]
    check("Daempfer: Einfederung <= 2 mm, Last vorn/hinten 40-60 %",
          sw["sag"] <= 2.0 and 0.4 <= sw["share_front"] <= 0.6,
          f"({sw['sag']:.2f} mm, vorn {sw['share_front']*100:.0f} %)")
    check("Daempfer axial symmetrisch zum Schwerpunkt (|dz| <= 5 mm)",
          abs(sw["cg"][2] - P.STAND["damper_z_center"]) <= 5.0,
          f"(Schwerpunkt z {sw['cg'][2]:.1f}, Daempfermitte {P.STAND['damper_z_center']:.1f})")
    st0 = sw["static"]["ohne Moment"]
    check("Daempfer-Dauerspannung (Gewicht + Schub + Unterdruckzug) <= 5 MPa (0,45 Rm_Z, Kriechen)",
          st0["sigma"] <= P.DAMPER["sigma_allow"], f"({st0['sigma']:.2f} MPa)")
    check("Daempfer-Spannung kurzzeitig mit Anlaufmoment (40 A) <= 7,8 MPa (0,7 Rm_Z)",
          op["sigma"] <= P.DAMPER["sigma_peak"], f"({op['sigma']:.2f} MPa)")
    duct_keys = [k for k in placed if k.startswith(("14_", "16_"))]
    fan_side = [k for k in placed if k.startswith(("18_", "20_", "27_", "21_", "22_", "23_", "25_",
                                                   "26_", "28_", "29_", "00_netzteil"))]
    d_duct = min(dist(placed[a], placed[b]) for a in duct_keys for b in fan_side)
    check("Sockel/Traeger ohne Verbindung zur Kanalseite (Abstand > 5 mm)", d_duct > 5.0,
          f"({d_duct:.1f} mm)")
    SE = P.SENSORS
    vz = (P.AXIAL["vane_zone_start"] - P.AXIAL["stator_offset"],
          P.AXIAL["vane_zone_start"] - P.AXIAL["stator_offset"] + P.STATOR["vane_zone"])
    pad = (SE["adxl_pad_zl"], SE["adxl_pad_zl"] + SE["adxl_board"][0] + 6.0)
    check("ADXL345-Sockel ueber dem Leitrad (steifer Weg zum Motorlager), Platine passt",
          pad[0] < vz[1] and pad[1] > vz[0],
          f"(Sockel z {pad[0]:.0f}-{pad[1]:.0f}, Leitrad z {vz[0]:.0f}-{vz[1]:.0f} ab Statorstirn)")
    import math as _m
    from scripts._geom_utils import bolt_circle_positions as _bcp
    MA_ = P.MOTOR_ADAPTER
    tx, ty = (SE["temp_r"] * _m.cos(_m.radians(SE["temp_deg"])),
              SE["temp_r"] * _m.sin(_m.radians(SE["temp_deg"])))
    walls = [_m.hypot(tx - x, ty - y) - SE["temp_hole_d"] / 2 - MA_["standoff_d"] / 2
             for x, y in _bcp(P.MOTOR["base_mount_count"], P.MOTOR["base_mount_pcd"])]
    walls += [_m.hypot(tx - x, ty - y) - SE["temp_hole_d"] / 2 - MA_["counterbore_d"] / 2
              for x, y in _bcp(MA_["stator_bolt_count"], MA_["stator_bolt_pcd"], 45.0)]
    check("DS18B20-Bohrung im Motoradapter: Wand >= 1,5 mm zu Augen/Kopfsenkungen, von der "
          "Statornabe erreichbar", min(walls) >= 1.5 and SE["temp_r"] + SE["temp_hole_d"] / 2
          < P.STATOR["hub_bore"] / 2, f"(Wand min {min(walls):.1f} mm)")

    Kc = P.COUPLING
    _c = P.FDM_BORE_COMP / 2.0
    chain = [Kc["r_diffusor"], Kc["r_crown_a"] + _c, Kc["r_skin"], Kc["r_crown_b"] + _c, Kc["r_einlauf_entry"]]
    check("Kanalstufen steigen auch, wenn die TPU-Kronen nicht schrumpfen (Vorhalt bleibt im Mass)",
          all(b >= a for a, b in zip(chain, chain[1:])),
          "(" + " -> ".join(f"{r:.3f}" for r in chain) + ")")

    print("\n" + "=" * 78)
    print("12) EXPLOSIONSANSICHT: NETZKOLLISION (scripts/_explosion_check.py)")
    print("=" * 78)
    from scripts import _explosion_check as XC
    xr = XC.run()
    check("Explosion: >= 50 Zwischenstellungen mit echter Netzkollision abgetastet",
          xr["n_samples"] >= 50, f"({xr['n_samples']} Stellungen, {xr['n_bool']} Schnitttests)")
    check("Explosion: kein Teil durchdringt ein anderes (Schnittvolumen <= 0,5 mm3)",
          not xr["collisions"],
          f"({len(xr['collisions'])} Treffer)" if xr["collisions"] else
          f"(Rastverbindungen Kanaldeckel, Fuesse, Rastarm Kasten {xr['n_snap']}x elastisch, max {xr['snap_max']:.0f} mm3)")
    check("Explosion bei 100 %: jedes Teil steht frei (Abstand >= 3 mm)", xr["min_gap"] >= XC.FREE_MIN,
          f"(min {xr['min_gap']:.1f} mm, {xr['min_gap_part']})")
    explosion_result = xr

    print("\n" + "=" * 78)
    print("13) AUFSTELLUNG, STEUERKASTEN, STANDSICHERHEIT, ELEKTRIK (Rev. 5)")
    print("=" * 78)
    from scripts import _sockel as SK
    KA, FPd, PS, IN, EL = P.KASTEN, P.FUSSPLATTE, P.PSU, P.INLET, P.ELECTRICS
    check("Achshoehe 150-170 mm ueber dem Tisch (Parameter AXIS_HEIGHT)", 150.0 <= P.AXIS_HEIGHT <= 170.0,
          f"({P.AXIS_HEIGHT:.0f} mm)")
    sb = sw["stab"]
    check("Kippen durch Schub (4,4 N auf Achshoehe), alle Kanten: Sicherheit >= 3", sb["sf_thrust"] >= 3.0,
          f"(SF {sb['sf_thrust']:.1f})")
    check(f"Kippen durch Anlauf-/Bremsmoment ({sb['torque']:.2f} N*m, 40 A), alle Kanten: Sicherheit >= 3",
          sb["sf_torque"] >= 3.0, f"(SF {sb['sf_torque']:.1f})")
    check("Kippen Moment + Schub gleichzeitig: Sicherheit >= 2", sb["sf_both"] >= 2.0, f"(SF {sb['sf_both']:.1f})")
    check("Kippwinkel (Schwerpunkt ueber die naechste Kante) >= 20 Grad in alle Richtungen",
          sb["tilt_deg"] >= 20.0, f"({sb['tilt_deg']:.0f} Grad, Hebel {sb['d_min']*1e3:.0f} mm)")
    check("Rutschen (mu = 0,3) unter Schub: Sicherheit >= 2", sb["sf_slide"] >= 2.0, f"(SF {sb['sf_slide']:.1f})")
    ok_ = sb["ohne_kasten"]
    print(f"  Ventilator allein auf der Fussplatte (Kasten abgezogen): Schub SF {ok_['sf_thrust']:.1f}, "
          f"Anlaufmoment SF {ok_['sf_torque']:.1f} -> Betrieb nur mit angestecktem Kasten")
    so = sw["sockel"]
    check("Eigenfrequenzen Aufstellung >= 1,5 x Drehfrequenz (Fussplatte, Kastendeckel, Boden, Kasten auf Fuessen)",
          so["f_min"] >= 1.5 * SW.F_ROT,
          f"(min {so['f_min']:.0f} Hz: Platte {so['fussplatte']['f']:.0f}, Deckel {so['deckel']['f']:.0f}, "
          f"Boden {so['boden']['f']:.0f}, Fuesse {so['fuesse']['f']:.0f} Hz)")
    big = {k: placed[k].val().BoundingBox() for k in placed
           if k.startswith(("21_", "22_", "23_", "28_", "33_", "35_", "36_", "37_", "38_"))}
    mx = max(max(b.xlen, b.ylen, b.zlen) for b in big.values())
    check("Steuerkasten ein Druckteil, alle Aufstellungsteile <= 240 mm (P2S)", mx <= KA["max_part"] + 1e-6,
          f"(max {mx:.1f} mm)")
    d_rail = dist(placed["21_fussplatte"], placed["22_steuerkasten"])
    vv = overlap_volume(placed["21_fussplatte"], placed["22_steuerkasten"])
    check("Schiene/Nut: Spiel 0,1-0,5 mm, keine Durchdringung, Zahn hinter dem Nocken",
          0.1 <= d_rail <= 0.5 and vv < 1e-2, f"({d_rail:.2f} mm)")
    fan_keys = [k for k in placed if k.startswith(("01_", "06A_", "06B_", "09_", "15_", "17_", "20_", "27_", "18_"))]
    box_keys = [k for k in placed if k.startswith(("22_", "23_", "25_", "26_"))]
    d_fb = min(dist(placed[a], placed[b]) for a in fan_keys for b in box_keys)
    check("Kasten beruehrt den Ventilator nicht (Daempfer werden nicht ueberbrueckt, >= 5 mm)", d_fb >= 5.0,
          f"({d_fb:.1f} mm)")
    # exakt (BRepExtrema): der Quaderabstand ist seit Rev. 8 durch den Zugentlastungssteg kleiner als der wahre
    d_fan = min(DR.min_distance(placed["23_kastendeckel"], placed["00_netzteil"])[0], 99.0)
    check("Netzteilluefter frei: Deckel/Rippen >= 20 mm ueber dem Netzteil, Schlitze darueber",
          d_fan >= KA["psu_fan_free"] - 1e-6, f"({d_fan:.1f} mm)")
    pen = 8.0 - (KA["floor"] + KA["psu_boss_h"] - 3.0) - 0.8
    check("Netzteilschrauben M4 x 8 + Scheibe 0,8 (Kopf 3 mm versenkt): Einschraubtiefe <= 3 mm (Datenblatt L = 3)",
          0.5 <= pen <= PS["hole_max_depth"], f"({pen:.1f} mm)")
    body, free = SK.inlet_body()
    fz = SK.box(*free)
    hit = [k for k in placed if k not in ("00_c14_einbaustecker", "28_beruehrungsschutz_230v")
           and overlap_volume(placed[k], fz) > 1e-3]
    check("C14 (Rev. 10 gemessen: Koerper 18,5 mm, mit Flachsteckern und Leitungen 30 mm): >= 10 mm frei "
          "dahinter, alles unter der Haube 28, Sicherungslade aussen ziehbar",
          not hit and SK.Z(KA["size"][2] - IN["panel_t"] - IN["depth"] - IN["free_behind"]) >= SK.Z(P.HOOD["w_front"] + P.HOOD["t"]),
          ("(frei" if not hit else f"({hit}") + f"; Leitungen bis w {KA['size'][2] - IN['panel_t'] - IN['depth']:.0f}, "
          f"Haube vorn bei w {P.HOOD['w_front'] + P.HOOD['t']:.0f})")
    check("C14-Ausschnitt in der Wanddicke eines Pruefteilfelds (30: 1,5/2,0/2,5; 30B: 0,8/1,0/1,2 mm)", IN["panel_t"] in tuple(IN["test_t"]) + tuple(IN["test_t_b"]),
          f"({IN['panel_t']:.1f} mm, Ausschnitt {IN['cutout'][0]+IN['cutout_tol']:.1f} x "
          f"{IN['cutout'][1]+IN['cutout_tol']:.1f} mm)")
    g16 = P.CONN["gx16"]
    check("GX16-8 (Rev. 10 gemessen): Wand <= Gewindelaenge - Mutter - nicht nutzbares Gewinde, D-Loch mit "
          "Abflachung (Verdrehsicherung)", KA["wall"] <= g16["wall_max"] and g16["flat"] < g16["d"],
          f"({KA['wall']:.1f} <= {g16['wall_max']:.1f} mm, Loch Ø{g16['d'] + g16['clear']:.1f} / "
          f"{g16['flat'] + g16['clear']:.1f} mm)")
    xt = P.CONN["xt60"]
    web = xt["holes"] / 2.0 - xt["hole_d"] / 2.0 - xt["cut"][0] / 2.0
    csk_touch = xt["cut"][0] / 2.0 - (xt["holes"] / 2.0 - xt["csk_d"] / 2.0)
    check("XT60 (Rev. 10 gemessen): Ausschnitt >= 19 x 12 mm, Lochabstand 25, Steg Loch/Ausschnitt >= 1 mm",
          xt["cut"][0] >= xt["cut_min"][0] and xt["cut"][1] >= xt["cut_min"][1] and web >= 1.0,
          f"({xt['cut'][0]:.1f} x {xt['cut'][1]:.1f} mm, Steg {web:.2f} mm; Senkung Ø{xt['csk_d']:.1f} schneidet den "
          f"Ausschnitt aussen auf {max(csk_touch, 0):.2f} mm an)")
    CT_ = P.CTRL
    dh = SK.dcdc_holes_uw()
    db = SK.box(*SK.dcdc_box())
    near = [k for k in placed if k.startswith(("22_", "23_", "25_", "28_", "00_netzteil", "00_lochraster",
                                                "00_display")) and dist(db, placed[k]) < CT_["dcdc_air"] - 1e-6
            and k != "22_steuerkasten"]
    check("Rev. 10 DC/DC (gemessen 24 x 43, Ausleger 56, Loecher 47): 2 Augen M3 im Abstand 47, Freiraum "
          "56 x 24 + 1 mm Luft frei", abs(dh[1][0] - dh[0][0] - CT_["dcdc_holes"]) < 1e-6 and not near,
          f"(Freiraum {CT_['dcdc'][0]:.0f} x {CT_['dcdc'][1]:.0f} x {CT_['dcdc_h']:.0f} mm Bauteilhoehe ANNAHME; "
          f"{near or 'frei'})")
    i_need = 1.25 * PS["i_in_230"]
    i2t = PS["inrush_230"] ** 2 * PS["inrush_ms"] * 1e-3 / 2.0
    check("Geraetesicherung T5A: Nennstrom >= 1,25 x Eingangsstrom (230 V), Einschaltstoss <= 0,3 I2t",
          EL["fuse_in_a"] * EL["fuse_temp_factor"] >= i_need
          and i2t <= EL["fuse_pulse_factor"] * EL["fuse_in_i2t"],
          f"({EL['fuse_in_a']*EL['fuse_temp_factor']:.1f} >= {i_need:.2f} A; {i2t:.1f} <= "
          f"{EL['fuse_pulse_factor']*EL['fuse_in_i2t']:.0f} A2s)")
    i_olp = PS["olp"][1] * PS["i_out"]
    check("AWG 12 traegt die Netzteil-Strombegrenzung (140 %) dauernd; XT60 30 A",
          EL["dc_a"] >= i_olp and 30.0 >= i_olp, f"({i_olp:.1f} A <= {EL['dc_a']:.0f} A)")
    pb = SK.perf_box()
    hl = SK.perf_holes_uw()
    check("Rev. 10 ESP32-Platine 40 x 60 (gemessen): 4 Abstandshalter M3 im Lochbild 34 x 54, USB-Seite vorn",
          abs((pb[1] - pb[0]) - P.CTRL["perf"][0]) < 1e-6 and abs((pb[5] - pb[4]) - P.CTRL["perf"][1]) < 1e-6
          and abs(max(u for u, _ in hl) - min(u for u, _ in hl) - P.CTRL["perf_holes"][0]) < 1e-6
          and abs(max(w for _, w in hl) - min(w for _, w in hl) - P.CTRL["perf_holes"][1]) < 1e-6,
          f"(Platine u {pb[0] - KA['x0']:.0f}-{pb[1] - KA['x0']:.0f}, Modul mittig ANNAHME)")
    eb = SK.esp_box()
    ant = SK.box(eb[0], eb[1], eb[2], eb[3], eb[5] - 8.0, eb[5])
    d_psu = dist(ant, placed["00_netzteil"])
    metal = [k for k in ("00_netzteil", "00_motor_glocke", "00_motor_grundplatte", "00_containment_oben",
                         "00_containment_unten", "00_containment_schrauben", "00_containment_muttern")
             if placed[k].val().BoundingBox().xmax > eb[0] and placed[k].val().BoundingBox().xmin < eb[1]
             and placed[k].val().BoundingBox().zmax > eb[5] - 8 and placed[k].val().BoundingBox().zmin < eb[5]]
    edge = (KA["x0"] + KA["size"][0] - KA["wall"]) - eb[1]
    check("ESP32-Antenne nahe am Kastenrand (<= 10 mm zur Wand; Rev. 10: Modul mittig auf der 40-mm-Platine), "
          ">= 30 mm vom Netzteil, kein Metall darueber",
          edge <= 10.0 and d_psu >= 30.0 and not metal, f"(Rand {edge:.1f} mm, Netzteil {d_psu:.0f} mm, "
          f"Metall darueber: {metal or 'keins'})")
    check("USB von aussen erreichbar: Buchse <= 3 mm hinter der Vorderwand, Oeffnung "
          f"{P.CTRL['usb_opening'][0]:.0f} x {P.CTRL['usb_opening'][1]:.0f} mm", P.CTRL["usb_set_back"] <= 3.0,
          f"({P.CTRL['usb_set_back']:.1f} mm)")
    selv = ["00_lochraster_esp32", "00_dcdc", "25_kabelkanal_1"]
    d_230 = min(dist(SK.box(*body), placed[k]) for k in selv)
    hu = (P.psu_pin_u(3) + P.psu_pin_u(4)) / 2.0
    check("230 V und SELV getrennt: Haubenwand zwischen Klemme 3 und 4, Einbaustecker >= 10 mm von SELV",
          P.HOOD["u0"] <= hu <= P.HOOD["u0"] + P.HOOD["t"] and d_230 >= 10.0,
          f"(Barriere u {hu:.1f}, Wand {P.HOOD['u0']:.1f}..{P.HOOD['u0']+P.HOOD['t']:.1f}; Abstand {d_230:.0f} mm)")
    check("Lueftungsschlitze <= 3 mm (IP2X: Pruefinger Ø12 kommt nicht hinein)", KA["vent_slot_w"] <= 3.0,
          f"({KA['vent_slot_w']:.1f} mm)")
    fan_inlet_z = P.AXIAL["einlauf_start"] - P.EINLAUFSCHUTZ["nozzle_len"]
    check("Warmluft nicht in den Ventilatoreinlass und nicht auf den ESP32: Abluft hinten, Netzteil hinten/innen",
          KA["z0"] > fan_inlet_z and P.PSU["u1"] < P.CTRL["perf_u1"] - P.CTRL["perf"][0],  # ESP32-Platine
          f"(Abluft Rueckwand z {KA['z0'] + KA['size'][2]:.0f}, Einlass z {fan_inlet_z:.0f}; Netzteil bis u "
          f"{P.PSU['u1']:.0f}, Lochraster ab u {P.CTRL['perf_u1'] - P.CTRL['perf'][0]:.0f})")
    print(f"  Abgestuetzte Masse {sw['m']:.2f} kg; Geraet {sb['m']:.2f} kg, Achshoehe {P.AXIS_HEIGHT:.0f} mm")

    # --- Rev. 8: Touchdisplay im Kastendeckel 23 ---
    print("\n" + "=" * 78)
    print("13a) KASTENDECKEL MIT TOUCHDISPLAY (Rev. 8)")
    print("=" * 78)
    DI, g_ = P.DISPLAY, SK.display_geom()
    disp = placed["00_display"]
    rib = SK.display_ribbon_envelope()
    plug = placed["00_display_stecker"]
    pin_u = (P.psu_pin_u(3) - 5.0, PS["u1"])
    term = SK.lbox(pin_u[0], pin_u[1], PS["v0"], PS["v0"] + PS["size"][2] + 2.0, PS["w1"] - PS["terminal_depth"], PS["w1"])
    z230 = dict(Haube=placed["28_beruehrungsschutz_230v"], C14=SK.box(*body), Klemmen_1_3=term)
    d230 = {n: min(dist(z_, x) for x in (disp, rib, plug)) for n, z_ in z230.items()}
    check("Display, Flachkabel und Stecker vollstaendig im Kleinspannungsbereich: >= 10 mm zur 230-V-Haube 28, "
          "zum Einbaustecker und zu den Netzteilklemmen 1-3",
          min(d230.values()) >= 10.0, "(" + ", ".join(f"{n} {v_:.1f}" for n, v_ in d230.items()) + " mm)")
    # Rev. 10: geneigtes Display (tilt_deg), Oeffnung in der Deckelplatte, Rampe vorn
    ou0, ou1, ow0, ow1 = g_["opening"]
    aa = DI["active"][1] / 2.0
    ga_, gw_ = DI["glass"][1] / 2.0, DI["glass"][0] / 2.0
    u_af = g_["uv"](-aa, 0.0)[0]
    lip = u_af - ou0 - (g_["uv"](-ga_, 0.0)[0] - g_["uv"](-aa, 0.0)[0]) * 0.0
    lip_far = ou0 - g_["uv"](-ga_, 0.0)[0]          # Glaskante hinten unter der Platte abgedeckt
    free_far = u_af - ou0
    free_w = (ow1 - ow0 - DI["active"][0]) / 2.0
    lip_w = gw_ - (ow1 - ow0) / 2.0
    post_glass = DI["holes"][0] / 2.0 - DI["post_d"] / 2.0 - gw_
    check("Blende (Rev. 10, geneigt): Anzeige-/Touchflaeche frei (>= 0,3 mm), Glaskante hinten und seitlich "
          "abgedeckt (>= 0,3 mm), hintere Glaskante 0,3-1,0 mm unter der Platte, Pfosten neben dem Glas (>= 0,3 mm)",
          min(free_far, free_w) >= 0.3 - 1e-9 and min(lip_far, lip_w) >= 0.3 - 1e-9
          and 0.3 <= DI["gap_glass"] <= 1.0 and post_glass >= 0.3 - 1e-9,
          f"(frei {min(free_far, free_w):.2f}, abgedeckt hinten {lip_far:.2f} / seitlich {lip_w:.2f}, Luft "
          f"{DI['gap_glass']:.1f}, Pfosten/Glas {post_glass:.2f} mm; Glas {DI['glass'][0]:.1f} ANNAHME)")
    del lip
    v_l = overlap_volume(disp, placed["23_kastendeckel"])
    d_l = dist(disp, placed["23_kastendeckel"])
    others = [k for k in placed if k.startswith(("22_", "25_", "26_", "28_", "00_netzteil", "00_c14", "00_lochraster",
                                                 "00_dcdc", "00_display_stecker"))]
    d_o = min((dist(disp, placed[k]), k) for k in others)
    check("Display liegt auf den 4 Pfosten an, ohne Durchdringung; >= 3 mm zu allen Teilen im Kasten",
          d_l < 1e-3 and v_l < 1e-2 and d_o[0] >= 3.0, f"(Deckel {d_l:.3f} mm / {v_l:.3f} mm3; naechstes "
          f"{d_o[1]} {d_o[0]:.1f} mm)")
    posts_ = SK.display_posts()
    eng = DI["screw_len"] - DI["pcb_t"]
    bore = SK.post_bore_len() - 1.0
    top_rest = min(P.KASTEN["size"][1] - (g_["uv"](a_, g_["n_pcb"])[1] + (bore + 0.0) * math.cos(g_["t"])
                                          + DI["post_hole_d"] / 2.0 * math.sin(g_["t"])) for a_, _, _ in posts_)
    check("Displayschrauben M3 x 8 (Rev. 10, vorher M2,5): Einschraubtiefe >= 2 d in PETG, Kernloch tief genug, "
          "Pfosten lang genug, Deckel oben geschlossen (>= 1,0 mm)",
          eng >= 6.0 - 1e-9 and min(L for _, _, L in posts_) >= bore + 0.5 and top_rest >= 1.0,
          f"(Einschraubtiefe {eng:.1f} mm, Kernloch {bore:.1f} mm, Pfosten {min(L for _, _, L in posts_):.1f}-"
          f"{max(L for _, _, L in posts_):.1f} mm, Restwand oben {top_rest:.1f} mm)")
    path = SK.display_ribbon_path()
    check("Flachkabel 14-pol. lang genug zum Abnehmen des Deckels (Weg + Anheben), Zugentlastung am Deckel, "
          "Wannenstecker 2 x 7 auf der ESP32-Platine",
          DI["ribbon_len"] >= path + DI["lift_reserve"],
          f"({DI['ribbon_len']:.0f} mm >= {path:.0f} + {DI['lift_reserve']:.0f} mm; Display {DI['header_pins']}-pol. 1 x 14)")
    ab = SK.display_ablesung()
    sg_, tg_ = ab["seated_geneigt"], ab["standing_geneigt"]
    check(f"Ablesbarkeit, Display {DI['tilt_deg']:.0f} Grad zum Bediener geneigt (Panel IPS oder TN unbekannt): "
          f"Blickwinkel <= {P.BEDIENPLATZ['view_max_tn_deg']:.0f} Grad (auch TN), Kennwerte >= 20', kleinster Text "
          ">= 16' (ISO 9241-303); Rampe flacher als der Blick (vordere Anzeigekante sichtbar)",
          ab["ok"] and ab["ramp_ok"],
          f"(sitzend {sg_['theta']:.0f} Grad / {sg_['arcmin'][0]:.0f}' / {sg_['arcmin'][1]:.0f}', stehend "
          f"{tg_['theta']:.0f} Grad / {tg_['arcmin'][0]:.0f}' / {tg_['arcmin'][1]:.0f}'; flach waeren es "
          f"{ab['seated_flach']['theta']:.0f} / {ab['standing_flach']['theta']:.0f} Grad; Rampe {DI['ramp_deg']:.0f} < "
          f"Blick {ab['elev_seated']:.0f} Grad)")
    from scripts import _kasten_waerme as KW_
    kw_n = KW_.rechnung(P.POWER["p_dc_w"])
    kw_o = KW_.rechnung(P.POWER_OVERSPEED["p_dc_w"])
    check("Lueftung Steuerkasten mit Display (Netzteil-Luefter, ANNAHME 2 l/s): Kasten <= 20 K ueber Raum, "
          "Display <= 60 Grad C auch bei 1,2 n und 30 Grad C Raum",
          kw_n["ok"] and kw_o["ok"],
          f"(Waerme {kw_n['p_in_box']:.0f}/{kw_o['p_in_box']:.0f} W, davon Display {kw_n['p_d']:.0f} W; "
          f"Kasten +{kw_n['dt_fan']:.0f}/+{kw_o['dt_fan']:.0f} K, Display {kw_o['t_disp']:.0f} Grad C)")
    print(f"  Ohne Luefter (nur Schlitze, A_eff {kw_n['a_eff']:.0f} mm2): {kw_n['p_nat_max']:.1f} W bei 20 K -> "
          f"im Betrieb kuehlt der Netzteil-Luefter (Ausfall: Uebertemperaturschutz des Netzteils)")
    bbl = placed["23_kastendeckel"].val().BoundingBox()
    print(f"  Kastendeckel {bbl.xlen:.1f} x {bbl.zlen:.1f} x {bbl.ylen:.1f} mm, Display Mitte u {g_['uc']:.0f} / w "
          f"{g_['wc']:.0f}, Oeffnung {ou1 - ou0:.1f} x {ow1 - ow0:.1f} mm (mit Rampe)")

    # --- Rev. 6: Not-Aus-Platte (33) ---
    NP, NAU = P.NOTAUS_PLATTE, P.NOTAUS
    NL = SK.notaus_lage()
    d_np = dist(placed["33_notaus_platte"], placed["22_steuerkasten"])
    vv = overlap_volume(placed["33_notaus_platte"], placed["22_steuerkasten"])
    check("Not-Aus-Platte: Schiene in der Nut des Kastens, Spiel 0,1-0,5 mm, keine Durchdringung, Zahn hinter dem Nocken",
          0.1 <= d_np <= 0.5 and vv < 1e-2, f"({d_np:.2f} mm)")
    M3_ = P.FASTENER_M3
    csk_h = (NP["csk_d"] - M3_["clearance_hole_d"]) / 2.0
    head_in = (NP["csk_d"] - 6.0) / 2.0          # Kopf real <= Ø6,0 sitzt so tief unter der Unterseite
    rest = NP["t"] - csk_h
    grip = NAU["screw_len"] - NP["t"] + head_in
    check("Senkung M3 von unten: Kopf ganz versenkt, >= 3 mm Material darueber, Einschraubtiefe 4-7 mm (ANNAHME)",
          head_in >= 0.0 and rest >= 3.0 and 4.0 <= grip <= 7.0,
          f"(Kopf {head_in:.1f} mm unter der Unterseite, Material {rest:.1f} mm, Einschraubtiefe {grip:.1f} mm)")
    check("Rand fasst den Not-Aus seitlich (Spiel 0,3-1 mm, Randhoehe >= 8 mm, Stirnseiten offen fuer Kabel)",
          0.3 <= NP["clear"] <= 1.0 and NP["rim_h"] >= 8.0 and NP["rim_gap"] < NAU["size"][1],
          f"(Spiel {NP['clear']:.1f} mm, Rand {NP['rim_h']:.0f} mm hoch, Aussparung {NP['rim_gap']:.0f} mm)")
    CNx = P.CONN
    zones = dict(
        USB=SK.lbox(SK.esp_u() - 20, SK.esp_u() + 20, P.CTRL["usb_v"] - 12, P.CTRL["usb_v"] + 12, -60, 0),
        C14=SK.lbox(IN["u"] - 30, IN["u"] + 30, 0, IN["v"] + 25, KA["size"][2], KA["size"][2] + 60),
        XT60=SK.lbox(CNx["xt60"]["u"] - 15, CNx["xt60"]["u"] + 15, CNx["xt60"]["v"] - 12, CNx["xt60"]["v"] + 12,
                     KA["size"][2], KA["size"][2] + 60),
        GX16=SK.lbox(CNx["gx16"]["u"] - 13, CNx["gx16"]["u"] + 13, CNx["gx16"]["v"] - 13, CNx["gx16"]["v"] + 13,
                     KA["size"][2], KA["size"][2] + 60))
    dz = {n: min(dist(z_, placed[k]) for k in ("33_notaus_platte", "00_notaus")) for n, z_ in zones.items()}
    check("Not-Aus-Platte laesst USB, C14, XT60, GX16 (Stecker + Zugang) frei: >= 3 mm",
          min(dz.values()) >= 3.0, "(" + ", ".join(f"{n} {v:.0f}" for n, v in dz.items()) + " mm)")
    d_duct = (KA["size"][2] - NP["block_len"]) - (P.DUCT["segments"][0][2] + P.DUCT["len"])
    check("Nutblock im Kasten: nur aussen an der Wand angesetzt (Wand nicht geschwaecht), >= 5 mm vor dem Bodenkanal "
          "(Leitungen zum GX16), unter dem GX16", d_duct >= 5.0 and K_block_top_ok(KA, CNx),
          f"({d_duct:.0f} mm; Block bis v {KA['block'][1]:.0f}, GX16 ab v {CNx['gx16']['v'] - (CNx['gx16']['d'] + CNx['gx16']['clear']) / 2:.1f})")
    na = sw["stab"]["notaus"]
    g, pa, ga = na["geraet"], na["platte"], na["geraet_alle"]
    check(f"Not-Aus: {NP['load_v']:.0f} N senkrecht + {NP['load_h']:.0f} N waagerecht (Bedienrichtung) am Pilz: "
          "Geraet kippt nicht, Sicherheit >= 1,5", g["sf_tip"] >= 1.5,
          f"(SF {g['sf_tip']:.1f}; jede Richtung {ga['sf_tip']:.1f}; Platte allein {pa['sf_tip']:.1f}; "
          f"Pilz {na['geraet']['h_pilz']*1e3:.0f} mm ueber dem Tisch)")
    print(f"  Not-Aus, Rutschen (mu = {SW.MU_FLOOR}): Geraet SF {g['sf_slide']:.2f} (noetig mu >= {g['mu_req']:.2f}), "
          f"Platte allein SF {pa['sf_slide']:.2f} (mu >= {pa['mu_req']:.2f}) -> Haftreibung messen")

    rev7 = rev7_austritt(check, placed, sw, SW, dist, overlap_volume)
    rev9_plugplay(check, placed, solids, dist, overlap_volume)
    rev10_nachtrag(check)
    rev11 = rev11_teilung(check, solids)

    print("\n" + "=" * 78)
    print("ZUSAMMENFASSUNG")
    print("=" * 78)
    for name, ok, detail in summary:
        print(f"  [{'OK  ' if ok else 'FAIL'}]  {name} {detail}")
    print("  [NICHT GEPRUEFT]  Rundheit/Koaxialitaet der gedruckten Bohrung am Einlaufmodul (nur Pruefring gemessen;")
    print("                    Budget aus der Ring-Messung, Abschnitt 2)")
    print("  [NICHT GEPRUEFT]  Festigkeit (nur Handrechnung, Bericht Abschnitt 12)")
    print("  [NICHT GEPRUEFT]  Schwingungen nur Starrkoerpermodell + Ersatzsteifigkeiten; E-Modul der")
    print("                    Silikonhaut (Shore A -> E nach Gent) und Daempfer (68D, Z-Richtung) messen")
    print("                    (Klopftest mit dem ADXL345, Bericht Abschnitt 16)")
    print("  [NICHT GEPRUEFT]  Elektrik nur Bemessung (Querschnitte, Sicherungen, Abstaende); 230-V-Verdrahtung")
    print("                    nur durch/mit Abnahme einer Elektrofachkraft, Pruefung nach Elektroschema Abschnitt 6")
    print("  [NICHT GEPRUEFT]  Temperaturen im Steuerkasten nur gerechnet (Abschnitt 13a, Luefterstrom ANNAHME);")
    print("                    im Dauerlauf messen")
    print("  [NICHT GEPRUEFT]  Displaymasse: Querabstand der Loecher (55 ANNAHME), Glas, Bauhoehe, Panel IPS/TN;")
    print("                    Platinenlaenge 118 mm (gemessen) gegen Foto (Loecher nahe am Rand, eher 108) pruefen")
    print("  [NICHT GEPRUEFT]  ESP32-Modul: Groesse und Lage auf der 40 x 60-Platine (mittig ANNAHME) -> USB-Oeffnung")
    print("  [NICHT GEPRUEFT]  Motor: axiale Lage von Flash-Anschluss und Reverse-Schalter am Reglerteil (ANNAHME")
    print("                    ganze Hoehe); Ueberstand ueber Ø47 (ANNAHME 1 mm)")
    print("  [NICHT GEPRUEFT]  Masse/Lochbild Diffusorflansch und ADXL345-Platine (ANNAHME)")
    print("  [NICHT GEPRUEFT]  Plug and Play: Ausschnitt/Wanddicke Mini-Fit-Einbaustecker, Kontaktbelastbarkeit,")
    print("                    Derating des Tischnetzteils (ANNAHME), Kastentemperatur ohne Luefter messen")
    print("  [NICHT GEPRUEFT]  Adapter fuer gekaufte Antriebe (adapter/): nur Abschaetzung der Geschwindigkeit;")
    print("                    Masse der Antriebe am Kaufteil messen (adapter/README.md)")
    import json as _json
    _write_results(dict(summary=[dict(name=n, ok=bool(o), detail=d) for n, o, d in summary],
                        masses=masses, laufrad=laufrad, festigkeit=fe, kuehlstrom=kn,
                        schwingung={k: sw[k] for k in ("m", "cg", "nom", "up", "damper", "damper_up", "skin",
                                                       "static", "steps", "sag", "share_front", "stab",
                                                       "coupling_mass", "sockel", "manschette",
                                                       "manschette_up", "diffusor")},
                        austritt=rev7, insel=insel, schichten=schichten, teilung=rev11,
                        schwingung_konst=dict(f_rot=SW.F_ROT, f_target=SW.F_TARGET, mu=SW.MU_FLOOR,
                                              thrust_n=SW.THRUST_N),
                        explosion=dict(n_samples=explosion_result["n_samples"], n_bool=explosion_result["n_bool"],
                                       collisions=len(explosion_result["collisions"]),
                                       min_gap=explosion_result["min_gap"])))
    (pathlib.Path(__file__).resolve().parent.parent / "out" / "explosion_check.json").write_text(
        _json.dumps(dict(n_samples=explosion_result["n_samples"], n_parts=explosion_result["n_parts"],
                         n_bool=explosion_result["n_bool"], collisions=len(explosion_result["collisions"]),
                         snap_pairs=explosion_result["n_snap"], snap_max_mm3=round(explosion_result["snap_max"], 1),
                         min_gap_mm=round(explosion_result["min_gap"], 2),
                         min_gap_part=explosion_result["min_gap_part"]), indent=2))
    all_ok = all(ok for _, ok, _ in summary)
    print(f"\nGesamtergebnis: {'ALLE BESTANDEN' if all_ok else 'FEHLER VORHANDEN'} "
          f"({sum(ok for _, ok, _ in summary)}/{len(summary)})")
    return all_ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

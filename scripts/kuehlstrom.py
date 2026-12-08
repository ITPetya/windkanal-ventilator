"""Rev. 5: interner Kuehlstrom fuer Motor und Regler (Bericht Abschnitt 8a).

Weg (wie ein Nebenstrom im Triebwerk):
  Hutzen an der Statornabe hinter dem Leitrad (Staudruck)
  -> Durchtritte in die hohle Statornabe -> Fenster im Motoradapter
  -> radial ueber die Motorunterseite (Regler), Spalt zwischen den Augen
  -> Raum hinter der Glocke, dort zwei Wege parallel:
       a) durch die Glocke (hintere Oeffnung, Wicklungen, vordere Oeffnungen)
       b) Ringspalt Glocke/Nabenmantel, Bypassring mit Schlitzen
  -> Taschen der Deckplatte (rotieren: Fliehkraft-Pumpwirkung)
  -> schraeg nach hinten gerichtete Austritte am Aussenrand des Rotor-
     adapters direkt hinter der Schaufelwurzel.
  Parallel: Leckage am Spalt Mantelende/Statornabe (1,5 mm axial).

Druecke relativ zum statischen Druck p2 an der Nabe zwischen Rotor und
Leitrad. Jeder Abschnitt dp = zeta * rho/2 * (Q/A)^2.

Aufruf: python scripts/kuehlstrom.py
"""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P

RHO = P.RHO_LUFT
CP = 1005.0


def _r(zeta, area_mm2):
    return zeta * RHO / 2.0 / (area_mm2 * 1e-6) ** 2


def areas():
    K, MA, CB = P.KUEHLUNG, P.MOTOR_ADAPTER, P.CABLES
    cables = (CB["power_count"] * math.pi * CB["power_od"] ** 2 / 4.0
              + math.pi * CB["signal_od"] ** 2 / 4.0 + math.pi * CB["hall_od"] ** 2 / 4.0)
    a_scoop = K["scoop_count"] * K["scoop_w"] * K["scoop_h"]
    a_port = K["scoop_count"] * K["port_w"] * K["port_ax"]
    a_hub = math.pi * (P.STATOR["hub_bore"] / 2.0) ** 2 - cables
    r0, r1 = K["kidney_r"]
    n_k = K["kidney_count"]
    a_kid = n_k * (K["kidney_deg"] / 360.0) * math.pi * (r1 ** 2 - r0 ** 2)
    a_win = math.pi * (MA["window_d"] / 2.0) ** 2 - cables + a_kid
    # Spalt unter dem Motor bei r1 (Aussenrand der Nieren), ohne die 4 Augen
    a_gap = (2 * math.pi * r1 - 4 * MA["standoff_d"]) * MA["standoff_h"]
    a_exit = K["exit_count"] * K["exit_w"] * K["exit_h"]
    rl = P.ROTOR_ADAPTER["lip_id"] / 2.0
    a_leak = 2 * math.pi * rl * P.ROTOR_ADAPTER["gap_to_stator"]
    return dict(cables=cables, scoop=a_scoop, port=a_port, hub=a_hub, window=a_win, gap=a_gap,
                bell=K["bell_area"], bypass=K["bypass_area"], exit=a_exit, leak=a_leak)


def drive(n_rpm=None):
    """Treibende Druecke (Pa) bei Drehzahl n (am Anlagenpunkt, ~ n^2)."""
    K = P.KUEHLUNG
    n = P.N_RPM_DESIGN if n_rpm is None else n_rpm
    k = n / P.N_RPM_DESIGN
    s = P.MEANLINE.stations[0]                       # Nabenschnitt
    c2 = math.hypot(s.ca2, s.dCu)
    dp_stator = K["stator_diff_eta"] * RHO / 2.0 * (c2 ** 2 - s.ca3 ** 2)
    q3 = RHO / 2.0 * s.ca3 ** 2
    scoop = K["scoop_recovery"] * q3
    om = 2 * math.pi * n / 60.0
    r2 = P.D_HUB / 2000.0
    ra = K["pump_r_entry"] / 1000.0
    pump = K["pump_slip"] * RHO / 2.0 * om ** 2 * (r2 ** 2 - ra ** 2)
    return dict(stator=dp_stator * k ** 2, scoop=scoop * k ** 2, source=(dp_stator + scoop) * k ** 2,
                pump=pump, q3=q3 * k ** 2)


def solve(n_rpm=None):
    K = P.KUEHLUNG
    A = areas()
    d = drive(n_rpm)
    z = K["zeta"]
    r_in = (_r(z["scoop"], A["scoop"]) + _r(z["port"], A["port"]) + _r(z["hub"], A["hub"])
            + _r(z["window"], A["window"]) + _r(z["gap"], A["gap"]))
    rb, ry = _r(K["bell_zeta"], A["bell"]), _r(z["bypass"], A["bypass"])
    r_par = 1.0 / (1.0 / math.sqrt(rb) + 1.0 / math.sqrt(ry)) ** 2
    r_out = r_par + _r(z["exit"], A["exit"])
    r_leak = _r(z["leak"], A["leak"])
    src, pump = d["source"], d["pump"]
    lo, hi = -pump, src
    for _ in range(200):
        pc = 0.5 * (lo + hi)
        qin = math.sqrt(max(src - pc, 0.0) / r_in)
        qm = math.sqrt(max(pc + pump, 0.0) / r_out)
        ql = math.copysign(math.sqrt(abs(pc) / r_leak), pc)
        if qin > qm + ql:
            lo = pc
        else:
            hi = pc
    qb = qm / math.sqrt(rb) / (1.0 / math.sqrt(rb) + 1.0 / math.sqrt(ry))
    return dict(areas=A, drive=d, p_cavity=pc, q_in=qin, q_main=qm, q_leak=ql, q_bell=qb,
                q_bypass=qm - qb)


def thermal(res, n_rpm=None):
    """Erwaermung der Kuehlluft: Regler-Verlust im ganzen Strom ueber der
    Motorunterseite, Motorverlust im Strom durch/um die Glocke."""
    n = P.N_RPM_DESIGN if n_rpm is None else n_rpm
    pb = P.power_balance(n)
    p_dc, p_shaft = pb["p_dc_w"], pb["p_shaft_w"]
    p_regler = p_dc * (1.0 - P.ETA_REGLER)
    p_motor = p_dc * P.ETA_REGLER - p_shaft
    dt_regler = p_regler / (RHO * CP * res["q_in"])
    dt_out = (p_regler * res["q_main"] / res["q_in"] + p_motor) / (RHO * CP * res["q_main"])
    return dict(p_regler=p_regler, p_motor=p_motor, p_loss=p_regler + p_motor,
                dt_regler=dt_regler, dt_out=dt_out)


def influence(res, n_rpm=None):
    """Einfluss auf Hauptstrom: Leistung, Druck, Drall an der Schaufelwurzel."""
    K = P.KUEHLUNG
    n = P.N_RPM_DESIGN if n_rpm is None else n_rpm
    om = 2 * math.pi * n / 60.0
    r2 = P.D_HUB / 2000.0
    w_rel = res["q_main"] / (res["areas"]["exit"] * 1e-6)
    cu_abs = om * r2 - w_rel * math.sin(math.radians(K["exit_sweep_deg"]))
    # Wellenleistung: Euler fuer den Kuehlstrom (Drall beim Austritt)
    p_pump = RHO * res["q_main"] * om * r2 * cu_abs
    # Leckage um das Leitrad: der Kuehlstrom wird hinter dem Leitrad entnommen
    # und vor dem Leitrad zurueckgegeben -> Arbeit am Kuehlstrom verloren
    s = P.MEANLINE.stations[0]
    dp_equiv = res["q_in"] * (res["drive"]["stator"] + res["drive"]["scoop"]) / P.Q_DESIGN
    hood_front = K["scoop_count"] * (K["scoop_w"] + 2 * K["scoop_wall"]) * (K["scoop_h"] + K["scoop_wall"])
    a_ann = math.pi * ((P.D_TIP_BLADE / 2.0) ** 2 - (P.D_HUB / 2.0) ** 2)
    dp_hood = K["hood_cd"] * res["drive"]["q3"] * (hood_front - K["scoop_count"] * K["scoop_w"]
                                                   * K["scoop_h"]) / a_ann
    # Drall der Austrittsstrahlen gemischt in die naben-nahe Schicht (5 % der Kanalhoehe)
    h = 0.05 * (P.D_TIP_BLADE - P.D_HUB) / 2000.0
    q_layer = 2 * math.pi * r2 * h * s.ca2
    cu_mix = (q_layer * s.dCu + res["q_main"] * cu_abs) / (q_layer + res["q_main"])
    a2_mix = math.degrees(math.atan2(cu_mix, s.ca2))
    return dict(w_rel=w_rel, cu_abs=cu_abs, cu2_hub=s.dCu, p_pump=p_pump, dp_equiv=dp_equiv,
                dp_hood=dp_hood, alpha2_hub=s.alpha2_deg, alpha2_mix=a2_mix,
                dincidence=a2_mix - s.alpha2_deg)


def nachweis():
    res = solve()
    th = thermal(res)
    inf = influence(res)
    n_os = P.N_RPM_DESIGN * P.N_OVERSPEED_FACTOR
    res_os = solve(n_os)
    th_os = thermal(res_os, n_os)
    return dict(res=res, thermal=th, influence=inf, res_os=res_os, thermal_os=th_os)


def report(r):
    res, th, inf = r["res"], r["thermal"], r["influence"]
    A, d = res["areas"], res["drive"]
    print("Querschnitte [mm^2]: " + ", ".join(f"{k} {v:.0f}" for k, v in A.items()))
    print(f"Antrieb: Leitrad-Druckanstieg Nabe {d['stator']:.0f} Pa + Hutze {d['scoop']:.0f} Pa "
          f"= {d['source']:.0f} Pa; Fliehkraftpumpe {d['pump']:.0f} Pa")
    print(f"Raum hinter der Glocke: {res['p_cavity']:+.0f} Pa gegen p2")
    print(f"Kuehlstrom ueber den Regler {res['q_in']*1e3:.2f} l/s, an der Glocke "
          f"{res['q_main']*1e3:.2f} l/s (durch die Glocke {res['q_bell']*1e3:.2f}, "
          f"Bypass {res['q_bypass']*1e3:.2f}), Leckage Mantelende {res['q_leak']*1e3:.2f} l/s")
    print(f"Verlust Regler {th['p_regler']:.1f} W, Motor {th['p_motor']:.1f} W; Erwaermung ueber "
          f"dem Regler {th['dt_regler']:.1f} K, am Austritt {th['dt_out']:.1f} K")
    ro, to = r["res_os"], r["thermal_os"]
    print(f"1,2 n: {ro['q_in']*1e3:.2f} / {ro['q_main']*1e3:.2f} l/s, Verlust {to['p_loss']:.1f} W, "
          f"Erwaermung {to['dt_out']:.1f} K")
    print(f"Austritt: w_rel {inf['w_rel']:.1f} m/s, c_u abs {inf['cu_abs']:.1f} m/s (Hauptstrom "
          f"{inf['cu2_hub']:.1f}); Zustroemwinkel Leitrad an der Nabe {inf['alpha2_hub']:.1f} -> "
          f"{inf['alpha2_mix']:.1f} Grad in der Grenzschicht")
    print(f"Leistung Kuehlstrom {inf['p_pump']:.2f} W; Druckverlust aequivalent "
          f"{inf['dp_equiv']:.2f} Pa + Hutzen {inf['dp_hood']:.2f} Pa")


if __name__ == "__main__":
    report(nachweis())

"""Waerme und Lueftung im Steuerkasten (Rev. 8, mit Touchdisplay im Deckel).

Waermequellen: Verluste des Netzteils P_DC (1/eta - 1) bei der Last aus
Motor + Steuerung + Display, Steuerung (ESP32, DC/DC) und Display.
Zwei Faelle:
  1. Netzteil-Luefter laeuft (thermisch gesteuert, ein ab ca. 50 Grad C
     innen): Luftstrom Q_fan durch den Kasten, dT = P / (rho c_p Q).
  2. Nur natuerliche Konvektion (Luefter aus): Kamineffekt zwischen
     Bodenschlitzen (Zuluft) und Deckel-/Rueckwandschlitzen (Abluft),
     Q = c_d A_eff sqrt(2 g H dT / T), Waermestrom rho c_p Q dT. Daraus
     die Last, die der Kasten ohne Luefter mit dT_max abfuehrt.
Display: T = T_Raum + dT_Kasten + Eigenerwaermung <= T_max (ANNAHME 60 C).
"""
import math
from params import parameters as P

RHO, CP, G = 1.16, 1007.0, 9.81      # Luft bei ca. 30 Grad C


def rechnung(p_motor_dc_w):
    from scripts import _sockel as SK
    KW, D, EL, PS = P.KASTEN_WAERME, P.DISPLAY, P.ELECTRICS, P.PSU
    p_st, p_d = EL["p_steuerung_w"], D["power_w"]
    p_out = p_motor_dc_w + p_st + p_d
    p_v_nt = p_out * (1.0 / PS["eff"] - 1.0)
    p_in_box = p_v_nt + p_st + p_d          # Steuerung und Display geben ihre Leistung als Waerme ab
    q = KW["q_fan_ls"] / 1000.0
    dt_fan = p_in_box / (RHO * CP * q)
    va = SK.vent_areas()
    a_in = va["floor"] * 1e-6
    a_out = (va["rear"] + va["lid"]) * 1e-6
    a_eff = 1.0 / math.sqrt(1.0 / a_in ** 2 + 1.0 / a_out ** 2)
    h = (P.KASTEN["size"][1] - P.KASTEN["floor"] / 2.0) / 1000.0
    t_k = 273.15 + KW["t_amb_max"]

    def p_nat(dt):
        qn = KW["cd"] * a_eff * math.sqrt(2 * G * h * dt / t_k)
        return RHO * CP * qn * dt
    # dT bei natuerlicher Konvektion fuer p_in_box (Bisektion)
    lo, hi = 0.0, 300.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if p_nat(mid) < p_in_box else (lo, mid)
    dt_nat = 0.5 * (lo + hi)
    p_nat_max = p_nat(KW["dt_box_max"])
    t_disp = KW["t_amb_max"] + dt_fan + KW["dt_self"]
    return dict(p_motor=p_motor_dc_w, p_out=p_out, p_v_nt=p_v_nt, p_st=p_st, p_d=p_d, p_in_box=p_in_box,
                q_fan=KW["q_fan_ls"], dt_fan=dt_fan, dt_nat=dt_nat, p_nat_max=p_nat_max,
                a_in=va["floor"], a_out=va["rear"] + va["lid"], a_eff=a_eff * 1e6, h=h * 1000,
                t_disp=t_disp, t_amb=KW["t_amb_max"], dt_self=KW["dt_self"], t_max=D["t_max_c"],
                dt_box_max=KW["dt_box_max"], disp_share=p_d / p_in_box,
                ok=dt_fan <= KW["dt_box_max"] and t_disp <= D["t_max_c"])


def rechnung_nat(p_in_box_w):
    """Rev. 9, Steuerkasten 40 (Plug and Play): kein Netzteil und kein Luefter im Kasten.
    Gleiche Schlitze wie Kasten 22 (Boden = Zuluft, Rueckwand + Deckel = Abluft), nur
    Kamineffekt. Rueckgabe: Uebertemperatur dT, Displaytemperatur, Grenzleistung bei dT_max."""
    from scripts import _sockel as SK
    KW, D = P.KASTEN_WAERME, P.DISPLAY
    va = SK.vent_areas()
    a_in = va["floor"] * 1e-6
    a_out = (va["rear"] + va["lid"]) * 1e-6
    a_eff = 1.0 / math.sqrt(1.0 / a_in ** 2 + 1.0 / a_out ** 2)
    h = (P.KASTEN["size"][1] - P.KASTEN["floor"] / 2.0) / 1000.0
    t_k = 273.15 + KW["t_amb_max"]

    def p_nat(dt):
        return RHO * CP * KW["cd"] * a_eff * math.sqrt(2 * G * h * dt / t_k) * dt
    lo, hi = 0.0, 300.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if p_nat(mid) < p_in_box_w else (lo, mid)
    dt = 0.5 * (lo + hi)
    t_disp = KW["t_amb_max"] + dt + KW["dt_self"]
    return dict(p_in_box=p_in_box_w, dt_nat=dt, t_disp=t_disp, p_nat_max=p_nat(KW["dt_box_max"]),
                a_eff=a_eff * 1e6, h=h * 1000, t_amb=KW["t_amb_max"], t_max=D["t_max_c"],
                dt_box_max=KW["dt_box_max"], ok=dt <= KW["dt_box_max"] and t_disp <= D["t_max_c"])

"""Variante "Plug and Play" (Rev. 9): Tischnetzteil 24 V, Steuerkasten 40.

Rechnungen fuer Pruefskript (Abschnitt 13c) und Berechnungen (Kap. 11):
  - Netzteilauswahl: Last bei Nennpunkt, pessimistischem Wirkungsgrad und 1,2 n
    gegen die Nennleistung (GST220A24 / GST280A24),
  - Sicherung F3 im 24-V-Zweig: 1,25 x groesster Betriebsstrom <= I_F <= Belastbarkeit
    der Kontakte (Mini-Fit Jr., 3 je Pol) und Leitungen,
  - Spannungsfall Netzteilkabel -> Stecker -> F3 -> XT60 -> Motor und Drehzahlreserve
    bei Unterspannung (Toleranz -3 %),
  - Waerme im Kasten ohne Netzteil und ohne Luefter (nur Schlitze, Kamineffekt).
Alle Kennwerte aus params.PLUGPLAY / PSU_VERGLEICH; Kupfer rho = 0,0175 Ohm mm2/m.
"""
import math
from params import parameters as P

RHO_CU = 0.0175


def _r(len_m, mm2, n=1):
    return RHO_CU * len_m / (mm2 * n)


def widerstaende():
    PP = P.PLUGPLAY
    kabel = 2 * _r(PP["cable_len_m"], PP["cable_mm2"], PP["cable_wires_per_pole"])   # Hin + Rueck
    kontakte = 2 * PP["contact_r_ohm"] / PP["contacts_per_pole"]
    pins = 2 * _r(PP["wire_pin_len_m"], PP["wire_pin_mm2"], PP["contacts_per_pole"])
    haupt = 2 * _r(PP["wire_main_len_m"], PP["wire_main_mm2"])
    klemmen = 4 * 0.001                       # 4 Klemmstellen Hebelklemme, je ca. 1 mOhm (ANNAHME)
    sich = PP["fuse_r_ohm"]
    motor = P.MOTOR["r_leitung_ohm"]          # XT60 -> Motor (wie Budget-Variante)
    im_kasten = kontakte + pins + haupt + klemmen + sich
    return dict(kabel=kabel, kontakte=kontakte, pins=pins, haupt=haupt, klemmen=klemmen, sicherung=sich,
                motor=motor, im_kasten=im_kasten, extern=kabel + im_kasten, gesamt=kabel + im_kasten + motor)


def lastfaelle():
    EL, D = P.ELECTRICS, P.DISPLAY
    extra = EL["p_steuerung_w"] + D["power_w"]
    return dict(nenn=P.POWER["p_dc_w"] + extra,
                pessimistisch=P.POWER_PESSIMISTISCH["p_dc_w"] + extra,
                ueberdrehzahl=P.POWER_OVERSPEED["p_dc_w"] + extra)


def rechnung():
    PP = P.PLUGPLAY
    lf = lastfaelle()
    R = widerstaende()
    u_min = PP["v_out"] * (1 - PP["v_tol"])
    out = dict(last=lf, r=R, u_min=u_min)
    # Netzteilauswahl
    out["netzteile"] = []
    for nt in P.PSU_VERGLEICH:
        ausl = {k: v / nt["p"] for k, v in lf.items()}
        out["netzteile"].append(dict(name=nt["name"], p=nt["p"], i=nt["i"], ausl=ausl,
                                     ok=ausl["nenn"] <= 0.7 and ausl["ueberdrehzahl"] <= 1.0))
    # Stroeme (bei Unterspannung am Netzteil, konservativ)
    i = {k: v / u_min for k, v in lf.items()}
    out["i"] = i
    i_max = i["ueberdrehzahl"]
    i_pol = PP["contacts_per_pole"] * PP["contact_a"]
    i_wire = 25.0                             # Silikonlitze 14 AWG im Kasten: >= 25 A (Herstellerangaben, ANNAHME)
    out["fuse"] = dict(i_f=PP["fuse_a"], i_min=PP["fuse_min_factor"] * i_max, i_kontakte=i_pol,
                       i_kabel=PP["cable_wires_per_pole"] * 10.0,   # 16 AWG je Ader ca. 10 A (UL2464, ANNAHME)
                       i_litze=i_wire, i_olp=PP["olp"][1] * PP["i_out"])
    f = out["fuse"]
    f["ok"] = f["i_min"] <= f["i_f"] <= min(f["i_kontakte"], f["i_kabel"], f["i_litze"])
    # Spannungsfall und Drehzahlreserve
    du = {k: v * R["extern"] for k, v in i.items()}
    out["du"] = du
    out["du_rel"] = {k: v / P.PLUGPLAY["v_out"] for k, v in du.items()}
    po = P.POWER_OVERSPEED
    u_reg = u_min - i_max * R["extern"]                 # am XT60 (Motorleitung steckt in motor_spannung)
    ms = P.motor_spannung(po["n"], po["p_shaft_w"], u_supply=u_reg)
    out["drehzahl"] = dict(u_xt60=u_reg, n_max=ms["n_max"], n_soll=po["n"], ok=ms["ok"] and ms["n_max"] >= po["n"],
                           duty=ms["duty"])
    # Waerme im Kasten: Steuerung + Display + I^2 R im Kasten, nur natuerliche Konvektion
    from scripts import _kasten_waerme as KWm
    out["waerme"] = {k: KWm.rechnung_nat(P.ELECTRICS["p_steuerung_w"] + P.DISPLAY["power_w"]
                                         + i[k] ** 2 * R["im_kasten"]) for k in i}
    out["ok"] = (out["netzteile"][1]["ok"] and f["ok"] and out["du_rel"]["ueberdrehzahl"] <= 0.03
                 and out["drehzahl"]["ok"] and out["waerme"]["pessimistisch"]["ok"])
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(rechnung(), indent=1, default=float))

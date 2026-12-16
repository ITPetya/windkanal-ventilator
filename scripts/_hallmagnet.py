"""Hall-Magnet im Rotoradapter 05 (Rev. 10 Nachtrag): Unwucht der Varianten, Empfehlung vor der SLS-Bestellung.
Nur Rechnung, das Teil wird nicht geaendert (params.HALL_MAGNET).

Varianten:
  A  2 Magnete gegenueber auf dem Magnetring (r wie heute, vor der Hall-Tasche der Statornabe 06 bei r 27,1)
  B  1 Magnet nahe der Achse (r_b)
  C  1 Magnet auf dem Ring + Gegengewicht (Stand Rev. 8, zum Vergleich)
  0  1 Magnet auf dem Ring ohne Ausgleich (zum Vergleich)

Restunwucht je Variante aus Massenstreuung des Magneten (+ Kleber), Lagefehler radial und im Winkel; Vergleich mit
der zulaessigen Restunwucht nach ISO 21940-11 (U_zul = 9549 G m / n) fuer den drehenden Teil (Laufrad + Glocke).
"""
import json
import math
import pathlib

from params import parameters as P

ROOT = pathlib.Path(__file__).resolve().parent.parent


def rotor_mass_kg():
    """Laufrad (02, 03, 05; bis Rev. 10 dazu 9 x 04) aus out/pruefergebnis.json, sonst Richtwert; dazu die mitdrehende Motormasse."""
    try:
        m = json.loads((ROOT / "out" / "pruefergebnis.json").read_text())["masses"]
        lauf = sum(m[k]["m_g"] * m[k]["qty"] for k in ("2", "3", "4", "5") if k in m) / 1000.0   # Rev. 11: 04 entfaellt
    except (OSError, KeyError, ValueError):
        lauf = 0.140
    return lauf + P.BALANCING["motor_rotor_kg"], lauf


def rechnung():
    H, RA = P.HALL_MAGNET, P.ROTOR_ADAPTER
    m_mag = math.pi / 4 * H["d"] ** 2 * H["h"] * H["rho"] * 1e-3          # g
    r_ring = 0.5 * (RA["lip_id"] / 2.0 + P.D_HUB / 2.0)                      # Lage der heutigen Taschen
    m_rot, m_lauf = rotor_mass_kg()
    n = P.N_RPM_DESIGN
    u_zul = {g: 9549 * g * m_rot / n for g in (6.3, 2.5)}                    # g mm
    dm = m_mag * H["mass_tol"] + H["glue_tol_g"]                             # g, Streuung je Magnet

    def rest(m_list):
        """Restunwucht (g mm) aus unabhaengigen Fehlern: sum über Magnete, quadratisch."""
        s = 0.0
        for (m, r, dm_) in m_list:
            s += (dm_ * r) ** 2 + (m * H["pos_tol_r"]) ** 2 + (m * r * math.radians(H["pos_tol_deg"])) ** 2
        return math.sqrt(s)

    var = {}
    var["A"] = dict(name="2 Magnete gegenueber (r Ring)", r=r_ring, u_nenn=0.0,
                    u_rest=rest([(m_mag, r_ring, dm)] * 2), pulse=2, sensor_ok=True)
    var["B"] = dict(name="1 Magnet nahe der Achse", r=H["r_achse"], u_nenn=m_mag * H["r_achse"],
                    u_rest=rest([(m_mag, H["r_achse"], dm)]), pulse=1, sensor_ok=False)
    m_gg = m_mag                                                              # Gegengewicht gleich schwer (Stahl/Messing)
    var["C"] = dict(name="1 Magnet + Gegengewicht (r Ring)", r=r_ring, u_nenn=0.0,
                    u_rest=rest([(m_mag, r_ring, dm), (m_gg, r_ring, m_gg * H["cw_tol"] + H["glue_tol_g"])]),
                    pulse=1, sensor_ok=True)
    var["0"] = dict(name="1 Magnet ohne Ausgleich (r Ring)", r=r_ring, u_nenn=m_mag * r_ring,
                    u_rest=rest([(m_mag, r_ring, dm)]), pulse=1, sensor_ok=True)
    for v in var.values():
        v["u_ges"] = v["u_nenn"] + v["u_rest"]
        v["anteil_g63"] = v["u_ges"] / u_zul[6.3]
        v["anteil_g25"] = v["u_ges"] / u_zul[2.5]
        v["f_n"] = v["u_ges"] * 1e-6 * (2 * math.pi * n / 60.0) ** 2              # N bei Nenndrehzahl
    # Taschenmass (Empfehlung Variante A): Magnet + SLS-Untermass, Tiefe = Magnet + Kleberspalt
    tasche = (H["d"] + H["pocket_clear_d"], H["h"] + H["pocket_extra_h"])
    gap = RA["gap_to_stator"] + H["pocket_extra_h"]                         # Magnetstirn -> Statornabe
    # Feld auf der Magnetachse im Abstand gap + 0,5 mm (Sensor in der Tasche), Br 1,2 T (N35, ANNAHME)
    R_, h_, z_ = H["d"] / 2.0, H["h"], gap + 0.5
    b_mt = 1200.0 / 2.0 * ((h_ + z_) / math.hypot(R_, h_ + z_) - z_ / math.hypot(R_, z_))
    wall = min(r_ring - tasche[0] / 2.0 - RA["lip_id"] / 2.0,
               P.D_HUB / 2.0 - r_ring - tasche[0] / 2.0)
    # Rev. 11: Abgleich Sensortasche 06A (r_sensor, freigegeben) mit dem Magnetradius in 05 (nur Meldung)
    dr = abs(P.STATOR["sensor_r"] - r_ring)
    b_off = feld(R_, h_, z_, dr)
    b_off_tol = feld(R_, h_, z_, dr + 2 * H["pos_tol_r"])                    # + Lage Tasche 06A und Magnet 05
    return dict(b_off=b_off, b_off_tol=b_off_tol, dr=dr, r_ring_pos=r_ring, b_mt=b_mt, wall=wall, m_mag=m_mag, r_ring=r_ring, m_rot=m_rot, m_lauf=m_lauf, u_zul=u_zul, var=var, tasche=tasche,
                gap=gap, r_sensor=P.STATOR["sensor_r"], empf="A")


def feld(R_, h_, z_, rho, br=1200.0, n=60):
    """Axiales Feld (mT) eines axial magnetisierten Zylinders (Radius R_, Hoehe h_) im Abstand z_ vor der Stirn und
    rho seitlich der Achse: Ladungsmodell (zwei Flaechenladungen +-Br), numerisch integriert. rho = 0 ergibt die
    geschlossene Formel auf der Achse."""
    import numpy as np
    r = (np.arange(n) + 0.5) / n * R_
    t = (np.arange(4 * n) + 0.5) / (4 * n) * 2 * math.pi
    rr, tt = np.meshgrid(r, t)
    dA = (R_ / n) * (2 * math.pi / (4 * n)) * rr
    dx2 = (rr * np.cos(tt) - rho) ** 2 + (rr * np.sin(tt)) ** 2
    b = 0.0
    for zz, sg in ((z_, 1.0), (z_ + h_, -1.0)):
        b += sg * np.sum(zz / (dx2 + zz ** 2) ** 1.5 * dA)
    return br / (4 * math.pi) * b

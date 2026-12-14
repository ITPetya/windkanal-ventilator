# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Rohwerte zu Beiwerten, mit Unsicherheiten.

Kette: Zellenkräfte -> Kalibriermatrix -> Auftrieb, Widerstand,
Nickmoment -> Beiwerte mit dem gemessenen Staudruck -> Wandkorrektur
(`korrektur.py`). Unkorrigierte und korrigierte Werte werden beide
weitergegeben, nie nur die korrigierten (Konzept 10.4).

Anordnung der Zellen (Konzept 4.2, Mechanik M1): zwei 500-g-Zellen in
Auftriebsrichtung im Abstand `arm` = 70 mm, eine 100-g-Zelle in
Widerstandsrichtung. Daraus

    L = F1 + F2
    M = (F1 - F2) * arm / 2        um die Mitte zwischen den Zellen
    D = F3

Die Kalibriermatrix K wird bei der Kalibrierung bestimmt und hier nur
angewandt: [L, D, M] = K * [F1, F2, F3]. Die Einheitsmatrix in der
Form oben ist der Startwert, solange keine Kalibrierung vorliegt.

Unsicherheiten nach GUM, quadratisch addiert. Beiträge je Punkt:
Kraftmessung (Rauschen und Nullpunktdrift der Zellen), Staudruck,
Profiltiefe und Spannweite, Winkel. Die Wandkorrektur selbst ist
**keine** Unsicherheit im Sinne der Rechnung, sondern ein Modell; ihr
Beitrag wird getrennt ausgewiesen (`u_korrektur_rel`).
"""

import math
from dataclasses import dataclass, field

from . import korrektur


@dataclass
class Geometrie:
    tiefe_mm: float = 40.0
    spannweite_mm: float = 100.0
    kanalhoehe_mm: float = 100.0
    arm_mm: float = 70.0
    lam_form: float = 0.40


@dataclass
class Unsicherheiten:
    """Standardunsicherheiten der Eingangsgrößen (Konzept 4.2, 6)."""
    zelle_500_n: float = 0.0025       # 0,05 % von 4,9 N
    zelle_100_n: float = 0.0005
    q_rel: float = 0.0037             # 0,37 % (AMS5915, Konzept 6)
    tiefe_mm: float = 0.05
    spannweite_mm: float = 0.2
    alpha_grad: float = 0.05
    uebersprechen_rel: float = 0.01   # nach Kalibrierung verbleibend


@dataclass
class Kalibrierung:
    """Matrix und Kennung der zuletzt gültigen Kalibrierung."""
    matrix: tuple = ((1.0, 1.0, 0.0),      # L aus F1, F2, F3
                     (0.0, 0.0, 1.0),      # D
                     (0.5, -0.5, 0.0))     # M, noch ohne Armlänge
    kennung: str = "werkseinstellung"
    datei: str = ""
    alter_h: float = 0.0
    nullpunkt: tuple = (0.0, 0.0, 0.0)


def kraefte(roh, kal: Kalibrierung, geo: Geometrie):
    """Zellenwerte [N] in Auftrieb [N], Widerstand [N], Moment [N*mm]."""
    f = [roh[i] - kal.nullpunkt[i] for i in range(3)]
    l = sum(kal.matrix[0][j] * f[j] for j in range(3))
    d = sum(kal.matrix[1][j] * f[j] for j in range(3))
    m = sum(kal.matrix[2][j] * f[j] for j in range(3)) * geo.arm_mm
    return l, d, m


def beiwerte(l_n, d_n, m_nmm, q_pa, geo: Geometrie):
    """Kräfte in unkorrigierte Beiwerte."""
    flaeche_m2 = geo.tiefe_mm * geo.spannweite_mm * 1e-6
    if q_pa <= 0.0 or flaeche_m2 <= 0.0:
        raise ValueError("Staudruck und Flaeche muessen positiv sein")
    cl = l_n / (q_pa * flaeche_m2)
    cd = d_n / (q_pa * flaeche_m2)
    cm = (m_nmm * 1e-3) / (q_pa * flaeche_m2 * geo.tiefe_mm * 1e-3)
    return cl, cd, cm


def unsicherheit(cl, cd, cm, l_n, d_n, q_pa, geo: Geometrie, u: Unsicherheiten):
    """Relative und absolute Unsicherheiten der drei Beiwerte."""
    def rel(wert, u_abs):
        return abs(u_abs / wert) if abs(wert) > 1e-9 else float("inf")

    u_l = math.hypot(u.zelle_500_n * math.sqrt(2.0),
                     abs(d_n) * u.uebersprechen_rel)
    u_d = math.hypot(u.zelle_100_n, abs(l_n) * u.uebersprechen_rel)
    u_m = u.zelle_500_n * math.sqrt(2.0) * geo.arm_mm / 2.0

    geo_rel = math.hypot(u.tiefe_mm / geo.tiefe_mm,
                         u.spannweite_mm / geo.spannweite_mm)
    basis = math.hypot(u.q_rel, geo_rel)

    ucl = abs(cl) * math.hypot(basis, rel(l_n, u_l)) if abs(cl) > 1e-9 else \
        u_l / (q_pa * geo.tiefe_mm * geo.spannweite_mm * 1e-6)
    ucd = abs(cd) * math.hypot(basis, rel(d_n, u_d)) if abs(cd) > 1e-9 else \
        u_d / (q_pa * geo.tiefe_mm * geo.spannweite_mm * 1e-6)
    ucm = abs(cm) * math.hypot(basis, 0.02) if abs(cm) > 1e-9 else 0.001
    return ucl, ucd, ucm


def punkt(roh, q_pa, alpha_soll, kal: Kalibrierung, geo: Geometrie,
          u: Unsicherheiten, cd_nachlauf=None, alpha_ist=None):
    """Ein vollständiger Messpunkt: roh -> korrigiert, mit Unsicherheit."""
    l, d, m = kraefte(roh, kal, geo)
    cl_u, cd_u, cm_u = beiwerte(l, d, m, q_pa, geo)
    cd_waage = cd_u
    # Verbindlich ist im anliegenden Bereich der Nachlaufwert (Konzept 5)
    quelle = "waage"
    if cd_nachlauf is not None and cd_nachlauf > 0.0 and cd_u < 0.15:
        cd_u, quelle = cd_nachlauf, "nachlauf"
    a_u = alpha_soll if alpha_ist is None else alpha_ist
    a_k, cl, cd, cm, w = korrektur.korrigiere(
        a_u, cl_u, cd_u, cm_u, geo.tiefe_mm, geo.kanalhoehe_mm, geo.lam_form)
    ucl, ucd, ucm = unsicherheit(cl, cd, cm, l, d, q_pa, geo, u)
    return dict(
        alpha_soll_grad=alpha_soll, alpha_ist_grad=a_u, alpha_korr_grad=a_k,
        cl=cl, cd=cd, cm_c4=cm,
        cl_unkorrigiert=cl_u, cd_unkorrigiert=cd_u, cm_unkorrigiert=cm_u,
        cd_waage=cd_waage, cd_nachlauf=cd_nachlauf, cd_quelle=quelle,
        u_cl=ucl, u_cd=ucd, u_cm=ucm,
        korrektur=dict(sigma=w.sigma, eps_sb=w.eps_sb, eps_wb=w.eps_wb,
                       eps=w.eps, d_alpha_grad=w.d_alpha_grad,
                       q_faktor=w.q_faktor),
        kraefte_n=dict(auftrieb=l, widerstand=d, moment_nmm=m),
        roh=dict(zelle_y1_n=roh[0], zelle_y2_n=roh[1], zelle_x_n=roh[2]))


def reynolds(v_m_s, tiefe_mm, nu_m2_s):
    return v_m_s * tiefe_mm * 1e-3 / nu_m2_s


def luft(t_c, p_hpa, rh_pct):
    """Dichte und kinematische Zähigkeit feuchter Luft.

    Dichte nach der Zustandsgleichung mit Partialdruck des Wassers
    (Magnus-Formel), Zähigkeit nach Sutherland. Beides reicht für
    0,1 % in rho, und rho geht linear in die Geschwindigkeit ein.
    """
    t_k = t_c + 273.15
    p = p_hpa * 100.0
    # Magnus
    e_s = 611.2 * math.exp(17.62 * t_c / (243.12 + t_c))
    e = rh_pct / 100.0 * e_s
    rho = (p - e) / (287.058 * t_k) + e / (461.495 * t_k)
    # Sutherland
    mu = 1.458e-6 * t_k ** 1.5 / (t_k + 110.4)
    return rho, mu / rho


def geschwindigkeit(q_pa, rho):
    return math.sqrt(max(0.0, 2.0 * q_pa / rho))

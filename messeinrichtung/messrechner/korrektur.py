# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Wandkorrekturen und Nachlaufauswertung.

Wandkorrektur nach Allen und Vincenti in der Form von Barlow, Rae,
Pope, *Low-Speed Wind Tunnel Testing*, 3. Auflage, Abschnitt 10.4
(geschlossene Messstrecke, zweidimensional, Modell über die volle
Breite). Dieselben Formeln stehen in `docs/Konzept.md` 3.3:

    sigma   = (pi^2/48) (c/h)^2
    eps_sb  = Lambda * sigma                  Festkörperversperrung
    eps_wb  = (c/2h) * cd_u                   Nachlaufversperrung
    eps     = eps_sb + eps_wb
    q       = q_u (1 + 2 eps)
    d_alpha = (57.3 sigma / 2pi) (cl_u + 4 cm_u)      in Grad
    cl      = cl_u (1 - sigma - 2 eps)
    cd      = cd_u (1 - 3 eps_sb - 2 eps_wb)
    cm      = cm_u (1 - 2 eps) + sigma cl_u / 4

Lambda ist der Formfaktor der Dickenverteilung, ANNAHME 7 im Konzept:
0,40 für t/c etwa 0,12. Die Korrektur ist bei c/h = 0,4 mit knapp 7 %
in c_l der größte Einzelbeitrag der ganzen Messung; deshalb wird
jeder Punkt **auch unkorrigiert** gespeichert (Konzept 10.4), und
deshalb ist die Umkehrfunktion hier mit eingebaut und wird im Test
gegen die Hinrechnung geprüft.

Nachlaufauswertung nach Jones (Impulsverlust im Nachlauf):

    cd = 2/c * Integral sqrt(q_w/q_inf) (1 - sqrt(q_w/q_inf)) dy

mit q_w(y) = p_tot,wake(y) - p_stat,wake. Die Form setzt voraus, dass
der statische Druck in der Messebene gleich dem der ungestörten
Strömung ist; bei 100 mm hinter der Hinterkante ist das eine
brauchbare Näherung (Konzept 5) und die Hauptquelle der
Unsicherheit von 2,2 %.
"""

import math
from dataclasses import dataclass


@dataclass
class Korrekturwerte:
    sigma: float
    eps_sb: float
    eps_wb: float
    eps: float
    d_alpha_grad: float
    q_faktor: float


def sigma_von(c_mm, h_mm):
    return (math.pi ** 2 / 48.0) * (c_mm / h_mm) ** 2


def werte(cl_u, cd_u, cm_u, c_mm=40.0, h_mm=100.0, lam=0.40):
    sig = sigma_von(c_mm, h_mm)
    eps_sb = lam * sig
    eps_wb = (c_mm / (2.0 * h_mm)) * cd_u
    eps = eps_sb + eps_wb
    d_alpha = (57.3 * sig / (2.0 * math.pi)) * (cl_u + 4.0 * cm_u)
    return Korrekturwerte(sig, eps_sb, eps_wb, eps, d_alpha, 1.0 + 2.0 * eps)


def korrigiere(alpha_u, cl_u, cd_u, cm_u, c_mm=40.0, h_mm=100.0, lam=0.40):
    """Unkorrigierte Beiwerte in korrigierte. Gibt (alpha, cl, cd, cm, w)."""
    w = werte(cl_u, cd_u, cm_u, c_mm, h_mm, lam)
    alpha = alpha_u + w.d_alpha_grad
    cl = cl_u * (1.0 - w.sigma - 2.0 * w.eps)
    cd = cd_u * (1.0 - 3.0 * w.eps_sb - 2.0 * w.eps_wb)
    cm = cm_u * (1.0 - 2.0 * w.eps) + w.sigma * cl_u / 4.0
    return alpha, cl, cd, cm, w


def entkorrigiere(alpha, cl, cd, cm, c_mm=40.0, h_mm=100.0, lam=0.40,
                  schritte=40):
    """Umkehrung von `korrigiere` durch Fixpunktiteration.

    Gebraucht wird sie zweimal: in der Simulation (aus bekannten
    wahren Beiwerten die Rohwerte erzeugen, die der Kanal zeigen
    würde) und im Test, der beweist, dass Hin- und Rückrechnung
    zusammenpassen.
    """
    cl_u, cd_u, cm_u = cl, cd, cm
    for _ in range(schritte):
        w = werte(cl_u, cd_u, cm_u, c_mm, h_mm, lam)
        cl_u = cl / (1.0 - w.sigma - 2.0 * w.eps)
        cd_u = cd / (1.0 - 3.0 * w.eps_sb - 2.0 * w.eps_wb)
        cm_u = (cm - w.sigma * cl_u / 4.0) / (1.0 - 2.0 * w.eps)
    w = werte(cl_u, cd_u, cm_u, c_mm, h_mm, lam)
    return alpha - w.d_alpha_grad, cl_u, cd_u, cm_u, w


def cd_aus_nachlauf(y_mm, q_w_pa, q_inf_pa, c_mm=40.0):
    """Widerstandsbeiwert aus einem Totaldruckprofil (Jones).

    y_mm aufsteigend, q_w_pa der Staudruck im Nachlauf an derselben
    Stelle. Werte über q_inf werden auf q_inf begrenzt (Messrauschen
    am Rand des Nachlaufs erzeugt sonst negative Beiträge).
    """
    if len(y_mm) != len(q_w_pa) or len(y_mm) < 3:
        raise ValueError("Profil braucht mindestens drei Punkte")
    if q_inf_pa <= 0.0:
        raise ValueError("q_inf muss positiv sein")
    f = []
    for q in q_w_pa:
        r = max(0.0, min(1.0, q / q_inf_pa))
        s = math.sqrt(r)
        f.append(s * (1.0 - s))
    flaeche = 0.0
    for i in range(len(y_mm) - 1):
        flaeche += 0.5 * (f[i] + f[i + 1]) * (y_mm[i + 1] - y_mm[i])
    return 2.0 * flaeche / c_mm


def nachlaufbreite(y_mm, q_w_pa, q_inf_pa, schwelle=0.98):
    """Breite des Nachlaufs in mm (dort, wo q_w unter die Schwelle fällt)."""
    drin = [y for y, q in zip(y_mm, q_w_pa) if q < schwelle * q_inf_pa]
    return (max(drin) - min(drin)) if len(drin) >= 2 else 0.0

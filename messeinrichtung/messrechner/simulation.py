# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Modellkanal für den Simulationsbetrieb.

Erzeugt alles, was die Hardware später liefert: Zellenkräfte,
Drücke, Umgebungswerte und Nachlaufprofile. Grundlage ist die
Vergleichsrechnung (`aero.py`) als **wahre** Polare; daraus wird
rückwärts gerechnet, was der Kanal zeigen würde:

    wahre Beiwerte -> entkorrigieren (Wand) -> Kräfte -> Übersprechen
    -> Rauschen -> Nullpunktdrift -> Zellenwerte

Damit ist die Auswertung gegen bekannte Wahrheit prüfbar: Wer die
Kette vorwärts durchrechnet, muss die eingesetzte Polare wieder
herausbekommen (Test `test_simulation_rueckwaerts`).

Alle Fehlerquellen sind benannt und einzeln abschaltbar:

| Größe | Wert | Quelle |
|---|---|---|
| Rauschen der 500-g-Zellen | 2,5 mN effektiv | Konzept 4.2, ANNAHME 25 |
| Rauschen der 100-g-Zelle | 0,5 mN | dito |
| Nullpunktdrift | 5 mN in 10 min, linear | Abnahme S9 in Montage.md |
| Übersprechen Auftrieb auf Widerstand | 1,0 % | Konzept 4.2, ANNAHME 26 |
| Rauschen des Staudrucks | 0,3 % vom Messwert | Sensor AMS5915 |
| Turbulenz der Anströmung | 0,5 % auf v | ANNAHME 3 |
"""

import math
import random

from . import aero, auswertung, korrektur


class Kanal:
    """Ventilator und Messstrecke als einfaches dynamisches Modell.

    Gasvorgabe in Prozent -> Geschwindigkeit mit Verzögerung erster
    Ordnung. Der Zusammenhang ist aus dem Betriebspunkt des
    Ventilatorprojekts gerechnet: Gasgrenze 71,6 % entspricht der
    Nenndrehzahl 5500 1/min und damit 30,1 m/s in der Messstrecke
    (Variante B mit Austrittsdiffusor).
    """

    def __init__(self, t_c=21.4, p_hpa=1008.2, rh_pct=41.0, zufall=None,
                 v_bei_gasgrenze=30.1, gasgrenze_pct=71.6, tau_s=1.5):
        self.t_c, self.p_hpa, self.rh_pct = t_c, p_hpa, rh_pct
        self.rho, self.nu = auswertung.luft(t_c, p_hpa, rh_pct)
        self.v = 0.0
        self.thr = 0.0
        self.k_v = v_bei_gasgrenze / gasgrenze_pct
        self.tau = tau_s
        self.r = zufall or random.Random(20261210)
        self.turbulenz = 0.005

    def schritt(self, dt_s, thr_pct):
        self.thr = max(0.0, thr_pct)
        ziel = self.k_v * self.thr
        f = 1.0 - math.exp(-dt_s / self.tau) if dt_s > 0 else 1.0
        self.v += (ziel - self.v) * f
        return self.v

    @property
    def v_ist(self):
        return self.v * (1.0 + self.r.gauss(0.0, self.turbulenz))

    def q_pa(self):
        v = self.v_ist
        return 0.5 * self.rho * v * v

    def re(self, tiefe_mm=40.0):
        return auswertung.reynolds(self.v, tiefe_mm, self.nu)


class Modell:
    """Das Profil im Kanal: wahre Polare und daraus die Kräfte."""

    def __init__(self, punkte=None, re=75000.0, geo=None, xfoil="xfoil"):
        self.geo = geo or auswertung.Geometrie()
        self.punkte = punkte or aero.naca4("0012", 120)
        self.re = re
        self._polare = None
        self._xfoil = xfoil

    def wahre_beiwerte(self, alpha_grad):
        """Wahre (wandkorrigierte, also freie) Beiwerte bei alpha."""
        if self._polare is None:
            alphas = [a * 0.5 for a in range(-30, 51)]      # -15 bis +25
            self._polare = aero.polare(self.punkte, self.re, alphas,
                                       self._xfoil)
        p = self._polare["punkte"]
        a = max(p[0]["alpha"], min(p[-1]["alpha"], alpha_grad))
        # lineare Interpolation
        for i in range(len(p) - 1):
            if p[i]["alpha"] <= a <= p[i + 1]["alpha"]:
                t = ((a - p[i]["alpha"])
                     / max(1e-9, p[i + 1]["alpha"] - p[i]["alpha"]))
                hole = lambda k: ((1 - t) * (p[i][k] or 0.0)
                                  + t * (p[i + 1][k] or 0.0))
                return hole("cl"), hole("cd"), hole("cm")
        return p[-1]["cl"], p[-1]["cd"] or 0.0, p[-1]["cm"]


class Waage:
    """Die drei Zellen mit Rauschen, Drift und Übersprechen."""

    def __init__(self, zufall=None, rauschen_500=0.0025, rauschen_100=0.0005,
                 drift_n_pro_s=5e-3 / 600.0, uebersprechen=0.010,
                 nullpunkt=(0.0, 0.0, 0.0)):
        self.r = zufall or random.Random(4711)
        self.rauschen_500 = rauschen_500
        self.rauschen_100 = rauschen_100
        self.drift = drift_n_pro_s
        self.uebersprechen = uebersprechen
        self.null = list(nullpunkt)
        self.t = 0.0

    def zellen(self, l_n, d_n, m_nmm, arm_mm, dt_s=0.0):
        """Auftrieb, Widerstand, Moment in die drei Zellenwerte."""
        self.t += dt_s
        f1 = 0.5 * l_n + m_nmm / arm_mm
        f2 = 0.5 * l_n - m_nmm / arm_mm
        f3 = d_n + self.uebersprechen * l_n * 0.1
        f1 += self.r.gauss(0.0, self.rauschen_500) + self.null[0] + self.drift * self.t
        f2 += self.r.gauss(0.0, self.rauschen_500) + self.null[1] + self.drift * self.t
        f3 += self.r.gauss(0.0, self.rauschen_100) + self.null[2] + self.drift * self.t * 0.2
        return f1, f2, f3


def kraefte_aus_beiwerten(cl, cd, cm, q_pa, geo: auswertung.Geometrie):
    flaeche = geo.tiefe_mm * geo.spannweite_mm * 1e-6
    l = cl * q_pa * flaeche
    d = cd * q_pa * flaeche
    m = cm * q_pa * flaeche * geo.tiefe_mm      # N*mm, weil c in mm
    return l, d, m


def nachlaufprofil(cd_u, q_inf_pa, y_mm=None, breite_mm=None, tiefe_mm=40.0,
                   zufall=None, rauschen_pa=0.5):
    """Totaldruckprofil, dessen Jones-Integral genau cd_u ergibt.

    Angesetzt wird ein Gaußprofil des Staudruckdefizits. Die Breite
    wächst mit dem Widerstand (ein abgelöstes Profil hat einen breiten
    Nachlauf); die Tiefe wird so gewählt, dass das Integral stimmt.
    """
    r = zufall or random.Random(99)
    if breite_mm is None:
        breite_mm = tiefe_mm * (0.25 + 6.0 * cd_u)     # Standardabweichung
    if y_mm is None:
        y_mm = [(-45.0 + 90.0 * i / 40.0) for i in range(41)]
    # Jones: cd = 2/c * Int sqrt(r)(1-sqrt(r)) dy mit r = q_w/q_inf
    # Ansatz r(y) = 1 - a*exp(-y^2/(2 s^2)); a wird iterativ bestimmt.
    a = min(0.95, max(0.01, cd_u * tiefe_mm / (2.0 * breite_mm)))
    for _ in range(60):
        q = [q_inf_pa * (1.0 - a * math.exp(-(y * y) / (2 * breite_mm ** 2)))
             for y in y_mm]
        cd_ist = korrektur.cd_aus_nachlauf(y_mm, q, q_inf_pa, tiefe_mm)
        if cd_ist <= 0:
            a = min(0.98, a * 1.5)
            continue
        f = cd_u / cd_ist
        a = min(0.98, max(1e-4, a * (0.5 + 0.5 * f)))
        if abs(cd_ist - cd_u) < 1e-5:
            break
    q = [q_inf_pa * (1.0 - a * math.exp(-(y * y) / (2 * breite_mm ** 2)))
         + r.gauss(0.0, rauschen_pa) for y in y_mm]
    return y_mm, q


def rohwerte(modell: Modell, kanal: Kanal, waage: Waage, alpha_grad,
             dt_s=0.1, mit_nachlauf=False):
    """Ein Satz Rohwerte, wie ihn der Messknoten liefern würde."""
    q = kanal.q_pa()
    cl, cd, cm = modell.wahre_beiwerte(alpha_grad)
    # Was der Kanal zeigt, ist der unkorrigierte Wert
    _, cl_u, cd_u, cm_u, _ = korrektur.entkorrigiere(
        alpha_grad, cl, cd, cm, modell.geo.tiefe_mm,
        modell.geo.kanalhoehe_mm, modell.geo.lam_form)
    l, d, m = kraefte_aus_beiwerten(cl_u, cd_u, cm_u, q, modell.geo)
    zellen = waage.zellen(l, d, m, modell.geo.arm_mm, dt_s)
    satz = dict(zellen_n=zellen, q_pa=q, alpha_grad=alpha_grad,
                wahr=dict(cl=cl, cd=cd, cm=cm),
                unkorrigiert=dict(cl=cl_u, cd=cd_u, cm=cm_u))
    if mit_nachlauf:
        y, qw = nachlaufprofil(cd_u, q, tiefe_mm=modell.geo.tiefe_mm,
                               zufall=waage.r)
        satz["nachlauf"] = dict(y_mm=y, q_pa=qw)
    return satz

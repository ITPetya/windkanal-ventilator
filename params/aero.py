"""Rev. 5: Drallverteilung mit Starrkoerperanteil und einfachem radialem
Gleichgewicht (Auslegungsbericht Abschnitt 4).

Drall hinter dem Rotor (drallfreier Zulauf):

    C_u2(r) = C_uN * [ F * r / r_N  +  (1 - F) * r_N / r ]

F = Anteil des Starrkoerperdralls am Nabendrall (F = 0: Potentialwirbel wie
bis Rev. 4). Ist der Drall nicht mehr ein Potentialwirbel, ist die Arbeit
w(r) = omega * r * C_u2 radial nicht konstant, und die Axialgeschwindigkeit
hinter dem Rotor stellt sich nach dem einfachen radialen Gleichgewicht ein:

    d(p0)/dr / rho = C_a dC_a/dr + (C_u / r) d(r C_u)/dr ,
    p0(r) - p0_1 = rho * eta_Stufe * omega * r * C_u2(r)

(eta_Stufe radial konstant, ANNAHME). Hinter dem Leitrad (C_u3 = 0) gilt
C_a3 dC_a3/dr = eta_Stufe * omega * d(r C_u2)/dr. C_a2(Nabe) und
C_a3(Nabe) folgen aus der Kontinuitaet. Der Zulauf ist gleichfoermig
(C_a1 = Q / A) und drallfrei.

Alle Groessen in SI (m, m/s, Pa), Rueckgabe als Funktionen von r.
"""
import math

import numpy as np

NU_LUFT = 1.516e-5          # m^2/s, 20 C


def swirl(r, cu_hub, r_hub, share):
    return cu_hub * (share * r / r_hub + (1.0 - share) * r_hub / r)


def _ca_from_gradient(r, g, q):
    """C_a(r) aus d(C_a^2/2)/dr = g(r) und Kontinuitaet: int 2 pi r C_a dr = Q."""
    inc = np.concatenate([[0.0], np.cumsum(0.5 * (g[1:] + g[:-1]) * np.diff(r))])

    def flow(c0):
        c2 = c0 ** 2 + 2.0 * inc
        if np.any(c2 <= 0.0):
            return -1.0, None
        ca = np.sqrt(c2)
        return np.trapezoid(2 * math.pi * r * ca, r), ca

    lo, hi = 1e-3, 200.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        qq, _ = flow(mid)
        if qq < q:
            lo = mid
        else:
            hi = mid
    qq, ca = flow(hi)
    if ca is None:
        raise ValueError("radiales Gleichgewicht ohne Loesung (Rueckstroemung an der Nabe)")
    return ca


def flow_field(cu_hub, share, omega, q, r_hub, r_tip, eta, n=801):
    """Stroemungsfeld fuer einen Nabendrall cu_hub (m/s)."""
    r = np.linspace(r_hub, r_tip, n)
    cu = swirl(r, cu_hub, r_hub, share)
    rcu = r * cu
    drcu = np.gradient(rcu, r)
    area = math.pi * (r_tip ** 2 - r_hub ** 2)
    ca1 = np.full_like(r, q / area)
    ca2 = _ca_from_gradient(r, eta * omega * drcu - cu / r * drcu, q)
    ca3 = _ca_from_gradient(r, eta * omega * drcu, q)
    w = omega * rcu                                   # J/kg, Eulerarbeit je Stromlinie
    w_mean = np.trapezoid(2 * math.pi * r * ca2 * w, r) / q   # massengemittelt
    return dict(r=r, cu=cu, ca1=ca1, ca2=ca2, ca3=ca3, w=w, w_mean=w_mean)


def solve_hub_swirl(w_target, share, omega, q, r_hub, r_tip, eta):
    """Nabendrall, der die massengemittelte Eulerarbeit w_target liefert."""
    lo, hi = 0.0, omega * r_hub * 0.999
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        try:
            wm = flow_field(mid, share, omega, q, r_hub, r_tip, eta, n=301)["w_mean"]
        except ValueError:
            hi = mid
            continue
        if wm < w_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def sample(field, r_m):
    """Feldwerte an einem Radius (lineare Interpolation)."""
    return {k: float(np.interp(r_m, field["r"], field[k])) for k in ("cu", "ca1", "ca2", "ca3", "w")}


# ---------------------------------------------------------------------------
# Druckverluste der Einbauten (Pa) - Abschnitt 8 des Berichts
# ---------------------------------------------------------------------------

def q_dyn(rho, v):
    return 0.5 * rho * v * v


def grille_zeta(phi, profiled):
    """Widerstandsbeiwert eines Gitters aus stroemungsparallelen Lamellen,
    bezogen auf den Staudruck der Anstroemung.

    profiled=False: rechteckige Lamellen (scharfkantig, kurze Tiefe):
        Idelchik, Diagramm 8-6 fuer dicke Lochplatten mit l/d_h < 0,5:
        zeta = [0.5 (1-phi)^0.75 + tau (1-phi)^1.375 + (1-phi)^2] / phi^2,
        tau ~ 1,15 (l/d_h ~ 0,3).
    profiled=True: Lamellen mit runder Vorder- und spitz auslaufender
        Hinterkante (Idelchik 8-6, Faktor fuer gut gerundete Staebe):
        zeta = k * (1-phi) / phi^2 mit k = 0,30 (ANNAHME, gedruckte Rauheit).
    """
    b = 1.0 - phi
    if profiled:
        return 0.30 * b / phi ** 2
    return (0.5 * b ** 0.75 + 1.15 * b ** 1.375 + b ** 2) / phi ** 2

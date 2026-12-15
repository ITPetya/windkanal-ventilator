"""Rev. 11: Nachweise fuer das einteilige Laufrad 03 (Bericht Abschnitt 24, Berechnungen Kap. 18).

Handrechnung (keine FEM). Massen/Schwerpunkte aus dem CAD mit genauer Volumenintegration (die
Standard-Volumenfunktion unterschaetzt B-Spline-Koerper hier um bis zu 10 %). Schaufelquerschnitte fuer
Balken und Spannungen aus den Auslegungsprofilen (linear zwischen den 5 Schnitten interpoliert).

Drehzahlen: n (Auslegung), Gasgrenze (Leerlaufdrehzahl bei der groessten Gasstellung im Normalbetrieb -
hoechste Drehzahl ohne Pruefmodus, wenn die Last fehlt), 1,2 n (bisheriger Festigkeitsnachweis),
Durchgehen (Regler voll ausgesteuert, Motor ohne Last, Netzteil am oberen Ende des Trimmbereichs).
"""
import math

import numpy as np
import cadquery as cq
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

from params import parameters as P
from params import profil
from scripts import _laufrad as L
from scripts._geom_utils import annulus_solid, annular_sector

LR = P.LAUFRAD
MAT = P.MATERIALS["PA12"]
RHO, RM, E0, NU = MAT["density_kg_m3"], MAT["rm_mpa"], MAT["e_mpa"], 0.4
R_HUB, R_TIP = L.R_HUB, L.R_TIP


def vol_props(shape):
    """Genaues Volumen (mm³) und Schwerpunkt (mm)."""
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, g, 1e-6, False)
    c = g.CentreOfMass()
    return g.Mass(), (c.X(), c.Y(), c.Z())


def drehzahlen():
    M, C = P.MOTOR, P.CONTROL
    n = P.N_RPM_DESIGN
    return dict(n=n, gas=C["n_leerlauf_bei_gas_max"], n12=P.N_OVERSPEED_FACTOR * n,
                durch=M["kv"] * C["netzteil_v"] * LR["u_trim_max"],
                durch_24=M["kv"] * C["netzteil_v"])


def _om(n):
    return 2.0 * math.pi * n / 60.0


# --------------------------------------------------------------------------- Querschnitte
def section_props(r):
    """Auslegungsprofil bei r (linear zwischen den Schnitten): A, I_min, I_max, W_min (mm-Einheiten)."""
    secs = P.rotor_sections()
    rs = [s[0] for s in secs]
    r = min(max(r, rs[0]), rs[-1])
    i = max(0, min(len(rs) - 2, int(np.searchsorted(rs, r)) - 1))
    f = (r - rs[i]) / (rs[i + 1] - rs[i])
    c, k1, k2, tc, tte = (a + f * (b - a) for a, b in zip(secs[i][1:], secs[i + 1][1:]))
    p = np.asarray(profil.stacked_section(c, k1, k2, tc, tte, 80))
    x, y = p[:, 0], p[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    A = 0.5 * cr.sum()
    cx = ((x + x1) * cr).sum() / (6 * A)
    cy = ((y + y1) * cr).sum() / (6 * A)
    Ixx = ((y ** 2 + y * y1 + y1 ** 2) * cr).sum() / 12 - A * cy ** 2
    Iyy = ((x ** 2 + x * x1 + x1 ** 2) * cr).sum() / 12 - A * cx ** 2
    Ixy = ((x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y) * cr).sum() / 24 - A * cx * cy
    A, Ixx, Iyy, Ixy = abs(A), abs(Ixx), abs(Iyy), Ixy * np.sign(A)
    m = 0.5 * (Ixx + Iyy)
    d = math.sqrt((0.5 * (Ixx - Iyy)) ** 2 + Ixy ** 2)
    i_min, i_max = m - d, m + d
    th = 0.5 * math.atan2(-2 * Ixy, Ixx - Iyy)
    # Abstand der Randfaser senkrecht zur Achse mit I_min
    nrm = np.array([-math.sin(th), math.cos(th)]) if Ixx < Iyy else np.array([math.cos(th), math.sin(th)])
    dist = np.abs((p - [cx, cy]) @ nrm)
    w_min = i_min / dist.max()
    return dict(r=r, A=A, i_min=i_min, i_max=i_max, w_min=w_min, chord=c, t=tc * c)


# --------------------------------------------------------------------------- Geometrie aus dem CAD
_ROT = []


def _rotor():
    if not _ROT:
        _ROT.append(L.build().val())
    return _ROT[0]


CACHE = __import__("pathlib").Path(__file__).resolve().parent.parent / "out" / "laufrad_cad_cache.json"


def _cache_key():
    import hashlib
    h = hashlib.sha1()
    h.update((__import__("pathlib").Path(__file__).resolve().parent / "_laufrad.py").read_bytes())
    h.update(b"cad_werte v2")                      # bei Aenderung von _cad_werte/_drittel hochzaehlen
    geo = {k: LR[k] for k in ("fillet_r", "skin", "fillet_top_inside", "fuse_tol", "d_tip")}
    h.update(repr((sorted(geo.items()), sorted(P.NABE.items()), P.rotor_sections(), RHO)).encode())
    return h.hexdigest()[:16]


def cad_werte():
    """CAD-Kennwerte (gecacht, die Vereinigung dauert ca. 2 min)."""
    import json
    key = _cache_key()
    if CACHE.exists():
        d = json.loads(CACHE.read_text())
        if d.get("key") == key:
            v = d["werte"]
            v["bbox"] = type("BB", (), dict(zip(("xlen", "ylen", "zlen"), v["bbox"])))()
            return v
    v = _cad_werte()
    out = dict(v)
    out["bbox"] = (v["bbox"].xlen, v["bbox"].ylen, v["bbox"].zlen)
    out["c_rot"] = list(v["c_rot"])
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(dict(key=key, werte=out), indent=1))
    return v


def _drittel():
    """Laufrad-Drittel fuer das Containment: Masse (kg), Schwerpunktradius (mm), J um den eigenen Schwerpunkt."""
    # Drittel: Nabensektor 120 Grad (ohne Schaufeln, aus der Nabe mit Taschen) + 3 Schaufeln; Masse, Schwerpunkt
    # und Traegheitsmoment aus dem CAD (die Vereinigung selbst laesst sich nicht weiter schneiden)
    from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir
    hub = L.hub().cut(L.hub_cuts()).val()
    wedge = (cq.Workplane("XY").polyline([(0, 0)] + [(300 * math.cos(math.radians(a)), 300 * math.sin(math.radians(a)))
                                                     for a in np.linspace(-60, 60, 13)]).close().extrude(200)
             .translate((0, 0, -50)))
    parts = [hub.intersect(wedge.val())]
    b = L.blade()
    parts += [b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a) for a in (-360.0 / P.Z_ROTOR, 0.0, 360.0 / P.Z_ROTOR)]
    m3 = 0.0
    sx = sy = 0.0
    J_ax = 0.0
    for sh in parts:
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(sh.wrapped, g, 1e-6, False)
        m = g.Mass() * RHO * 1e-9
        c = g.CentreOfMass()
        m3 += m
        sx += m * c.X()
        sy += m * c.Y()
        J_ax += g.MomentOfInertia(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1))) * RHO * 1e-9 * 1e-6   # kg m²
    r3 = math.hypot(sx, sy) / m3
    J_s = J_ax - m3 * (r3 * 1e-3) ** 2
    # Schaufel mit ausgerissenem Stueck Nabenhaut (Teilung 360/Z, Haut ueber der Tasche)
    g = L.pocket_geometry()
    pitch = 360.0 / P.Z_ROTOR
    skin = hub.intersect(annular_sector(g["r_out"], R_HUB + 0.5, -pitch / 2, pitch / 2, g["z0"], g["z1"] - g["z0"]).val())
    ms, cs = 0.0, [0.0, 0.0]
    for sh in (skin, b):
        v, c = vol_props(sh)
        m = v * RHO * 1e-9
        ms += m
        cs[0] += m * c[0]
        cs[1] += m * c[1]
    return m3, r3, J_s, ms, math.hypot(*cs) / ms


def _cad_werte():
    b = L.blade()
    rf = LR["fillet_r"]
    v_out, c_out = vol_props(b.intersect(annulus_solid(R_HUB, R_TIP + 1.0).val()))
    v_r1, c_r1 = vol_props(b.intersect(annulus_solid(R_HUB + rf, R_TIP + 1.0).val()))
    a_root = b.intersect(annulus_solid(R_HUB, R_HUB + 0.1).val())
    a_r1 = b.intersect(annulus_solid(R_HUB + rf, R_HUB + rf + 0.1).val())
    rot = _rotor()
    v_rot, c_rot = vol_props(rot)
    faces = sum(f.Area() for f in b.intersect(annulus_solid(R_HUB, R_TIP + 1.0).val()).Faces()
                if f.geomType() not in ("CYLINDER",))
    m3, r3, J_s, m_seg, r_seg = _drittel()
    return dict(m3=m3, r3=r3, J_s=J_s, m_seg=m_seg, r_seg=r_seg, m_b=v_out * RHO * 1e-9, r_b=math.hypot(c_out[0], c_out[1]), v_b=v_out,
                m_b1=v_r1 * RHO * 1e-9, r_b1=math.hypot(c_r1[0], c_r1[1]),
                A_root=vol_props(a_root)[0] / 0.1, A_r1=vol_props(a_r1)[0] / 0.1,
                m_rot=v_rot * RHO * 1e-9, v_rot=v_rot, c_rot=c_rot, A_surf=faces,
                bbox=rot.BoundingBox(), uebergang=L.uebergang_kehle())


# --------------------------------------------------------------------------- Festigkeit
def aero_last():
    """Gaskraft je Schaufel (N) bei n: Umfangskraft aus dem Wellenmoment am Mittelschnitt, Axialkraft aus
    Stufendruck x Ringflaeche; Hebel bis zum Kraftangriff (Mitte der Schaufelhoehe)."""
    Pw = P.POWER
    r_m = 0.5 * (R_HUB + R_TIP)
    f_u = Pw["torque_nm"] / (P.Z_ROTOR * r_m * 1e-3)
    a_ring = math.pi * ((R_TIP * 1e-3) ** 2 - (R_HUB * 1e-3) ** 2)
    f_a = Pw["dp_stufe"] * a_ring / P.Z_ROTOR
    return dict(f_u=f_u, f_a=f_a, f=math.hypot(f_u, f_a), r_m=r_m)


def festigkeit(cw, n):
    """Spannungen bei Drehzahl n (1/min). Gaskraefte ~ n^2 (Affinitaet)."""
    om = _om(n)
    rf = LR["fillet_r"]
    k = (n / P.N_RPM_DESIGN) ** 2
    al = aero_last()
    rows = []

    def row(name, sigma, limit, detail):
        rows.append(dict(name=name, sigma=sigma, sf=limit / sigma if sigma > 0 else float("inf"), detail=detail))
    # 1) Schaufel ueber der Kehle (kleinster Querschnitt): Zug + Biegung aus Gaskraft und Stapelfehler, Kerbe Kehle
    s1 = section_props(R_HUB + rf)
    F1 = cw["m_b1"] * om ** 2 * cw["r_b1"] * 1e-3
    lever = al["r_m"] - (R_HUB + rf)
    M_g = al["f"] * k * lever + F1 * LR["e_lean"]
    sig1 = LR["kt_kehle"] * (F1 / cw["A_r1"] + M_g / s1["w_min"])
    row("Schaufel am oberen Kehlenrand (Zug + Biegung, Kerbfaktor Kehle)", sig1, RM,
        f"F = {F1:.1f} N, A = {cw['A_r1']:.1f} mm², W_min = {s1['w_min']:.1f} mm³, M = {M_g:.1f} N mm")
    # 2) Kehlenfuss (Nabenoberflaeche): ganze Schaufel, groesserer Querschnitt
    F0 = cw["m_b"] * om ** 2 * cw["r_b"] * 1e-3
    s0 = section_props(R_HUB)
    w0 = s0["w_min"] * (cw["A_root"] / s0["A"]) ** 1.5
    M0 = al["f"] * k * (al["r_m"] - R_HUB) + F0 * LR["e_lean"]
    row("Schaufelfuss in der Kehle (Nabenoberflaeche)", F0 / cw["A_root"] + M0 / w0, RM,
        f"F = {F0:.1f} N, A = {cw['A_root']:.0f} mm² (mit Kehle)")
    # 3) Nabenhaut unter den Schaufeln: Ring unter Z Einzellasten (Roark) + Eigenfliehkraft
    NB = P.NABE
    g = L.pocket_geometry()
    L_p = g["z1"] - g["z0"]
    t_f, t_i = LR["skin"], NB["pocket_wall_bore"]
    R = R_HUB - t_f / 2.0
    n_ = P.Z_ROTOR
    T = n_ * F0 / (2 * math.pi)
    a = math.pi / n_
    M_mid = F0 * R / 2.0 * (1.0 / math.sin(a) - 1.0 / a)
    s_ring = T * t_f / (t_f + t_i) / (t_f * L_p) + M_mid / (L_p * t_f ** 2 / 6.0) + RHO * om ** 2 * (R * 1e-3) ** 2 * 1e-6
    row("Nabenhaut unter den Schaufeln (Ringzug + Biegung + Eigenfliehkraft)", s_ring, RM,
        f"Haut {t_f:.1f} mm x {L_p:.0f} mm, T = {T:.0f} N, M = {M_mid:.0f} N mm")
    # 4) Rippe zwischen den Taschen (traegt die Haut zur Bohrungswand): Zug
    w_r = NB["pocket_rib"]
    row("Rippe zwischen den Taschen (Zug)", F0 / (w_r * L_p), RM, f"Breite {w_r:.1f} mm x {L_p:.0f} mm")
    # 5) Nabe als rotierender Ring mit Bohrung (Tangentialspannung an der Bohrung) + Randlast der Schaufeln
    ri, ro = NB["bore_d"] / 2.0 * 1e-3, R_HUB * 1e-3
    s_disk = RHO * om ** 2 / 4.0 * ((3 + NU) * ro ** 2 + (1 - NU) * ri ** 2) * 1e-6
    p_rim = n_ * F0 / (2 * math.pi * R_HUB * L_p)               # MPa, Schaufeln als Randzug
    s_rim = p_rim * 2 * ro ** 2 / (ro ** 2 - ri ** 2)
    row("Nabe an der Bohrung (rotierender Ring + Randzug der Schaufeln, ohne Taschen)", s_disk + s_rim, RM,
        f"Randzug {p_rim:.2f} MPa")
    return dict(n=n, om=om, F0=F0, F1=F1, rows=rows, sf_min=min(r["sf"] for r in rows))


# --------------------------------------------------------------------------- Unwucht
def unwucht(cw):
    BAL = P.BALANCING
    n = P.N_RPM_DESIGN
    m_rot = cw["m_rot"] + BAL["motor_rotor_kg"] + LR["m_adapter_kg"]
    U_zul = 9549 * BAL["grade_mm_s"] * m_rot / n                         # g mm
    s_t = LR["sls_tol"] / math.sqrt(3.0)                                 # Gleichverteilung +-tol
    dm = RHO * 1e-9 * cw["A_surf"] * s_t * 1e3                           # g je Schaufel (1 sigma)
    U_b = math.sqrt(P.Z_ROTOR) * math.hypot(dm * cw["r_b"], cw["m_b"] * 1e3 * s_t)
    U_e = cw["m_rot"] * 1e3 * (LR["ecc_bore"] + s_t)                     # Lage Schaufelkranz zur Bohrung
    U = math.hypot(U_b, U_e)
    r_korr = P.ROTOR_ADAPTER["skirt_id"] / 2.0
    return dict(m_rot=m_rot, U_zul=U_zul, dm=dm, U_b=U_b, U_e=U_e, U=U, ratio=U / U_zul, r_korr=r_korr,
                m_korr=U / r_korr,
                F=U * 1e-6 * _om(n) ** 2)


# --------------------------------------------------------------------------- Eigenfrequenzen
def _beam_modes(r0, r1, E, n_rpm, axis, ne=30):
    """Kragbalken (Euler-Bernoulli) mit Fliehkraftversteifung; axis = 'min' (Schlag) / 'max' (Schwenk,
    mit Fliehkraft-Entsteifung -m Omega^2). Rueckgabe: 3 kleinste Eigenfrequenzen (Hz)."""
    om = _om(n_rpm)
    xs = np.linspace(r0, r1, ne + 1)
    nd = 2 * (ne + 1)
    K = np.zeros((nd, nd))
    M = np.zeros((nd, nd))
    props = [section_props(0.5 * (a + b)) for a, b in zip(xs[:-1], xs[1:])]
    # Fliehkraft-Zugkraft am Elementanfang (N), mm -> m
    T = np.zeros(ne + 1)
    for i in range(ne - 1, -1, -1):
        le = (xs[i + 1] - xs[i]) * 1e-3
        T[i] = T[i + 1] + RHO * props[i]["A"] * 1e-6 * le * om ** 2 * 0.5 * (xs[i] + xs[i + 1]) * 1e-3
    for i in range(ne):
        le = (xs[i + 1] - xs[i]) * 1e-3
        I = (props[i]["i_min"] if axis == "min" else props[i]["i_max"]) * 1e-12
        EI = E * 1e6 * I
        mA = RHO * props[i]["A"] * 1e-6
        ke = EI / le ** 3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                                      [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])
        Te = 0.5 * (T[i] + T[i + 1])
        kg = Te / (30 * le) * np.array([[36, 3 * le, -36, 3 * le], [3 * le, 4 * le ** 2, -3 * le, -le ** 2],
                                        [-36, -3 * le, 36, -3 * le], [3 * le, -le ** 2, -3 * le, 4 * le ** 2]])
        me = mA * le / 420 * np.array([[156, 22 * le, 54, -13 * le], [22 * le, 4 * le ** 2, 13 * le, -3 * le ** 2],
                                       [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le ** 2, -22 * le, 4 * le ** 2]])
        idx = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
        K[np.ix_(idx, idx)] += ke + kg - (me * om ** 2 if axis == "max" else 0.0)
        M[np.ix_(idx, idx)] += me
    K, M = K[2:, 2:], M[2:, 2:]                                   # eingespannt bei r0
    w2 = np.sort(np.real(np.linalg.eigvals(np.linalg.solve(M, K))))
    return [math.sqrt(max(x, 0.0)) / (2 * math.pi) for x in w2[:3]]


def eigenfrequenzen():
    nn = drehzahlen()
    E = LR["e_betrieb_mpa"]
    out = {}
    for key in ("0", "n", "n12", "durch"):
        n = 0.0 if key == "0" else nn[key]
        out[key] = dict(n=n, schlag=_beam_modes(R_HUB, R_TIP, E, n, "min"),
                        schwenk=_beam_modes(R_HUB, R_TIP, E, n, "max"))
    # Campbell: Drehzahl variabel (0 ... Gasgrenze) -> jede Kreuzung Eigenform/Erregerordnung im Bereich wird
    # irgendwann stationaer gefahren. Kreuzungen numerisch (f(n) aus 4 Stuetzstellen quadratisch in n interpoliert).
    ords = list(range(1, 5)) + [P.Z_STATOR]
    ns = [out[k]["n"] for k in ("0", "n", "n12", "durch")]

    def f_of(mode, idx, n):
        ys = [out[k][mode][idx] ** 2 for k in ("0", "n", "n12", "durch")]   # f^2 ~ a + b n^2 (Southwell)
        A = np.vstack([np.ones(4), np.array(ns) ** 2]).T
        c = np.linalg.lstsq(A, ys, rcond=None)[0]
        return math.sqrt(c[0] + c[1] * n * n)
    kreuz = []
    for mode, idx, name in (("schlag", 0, "1. Schlag"), ("schwenk", 0, "1. Schwenk"), ("schlag", 1, "2. Schlag")):
        for k in ords:
            grid = np.linspace(1.0, nn["durch"], 4000)
            d = [f_of(mode, idx, n) - k * n / 60.0 for n in grid]
            for i in range(len(grid) - 1):
                if d[i] > 0 >= d[i + 1]:
                    kreuz.append(dict(mode=name, k=k, n=float(grid[i]), f=f_of(mode, idx, grid[i])))
    n_gas = nn["gas"]
    # Bewertung: (1) 1. Schlag liegt bei jeder Drehzahl bis zum Durchgehen ueber 2. Ordnung (Unwucht/Ausrichtung,
    # mechanisch stark erregt): Abstand >= resonanz_abstand. (2) Ordnung Z_Stator (Potentialfeld des Leitrads, 13
    # Schaufeln dicht hinter dem Laufrad): keine Kreuzung zwischen 0,5 n und Gasgrenze. (3) Ordnungen 3/4 (nur
    # Ungleichfoermigkeit der Zustroemung, glatter Einlauf) werden durchfahren -> Hinweis, Hochlauf beobachten.
    m2 = min(f_of("schlag", 0, n) / (2 * n / 60.0) for n in np.linspace(100.0, nn["durch"], 400)) - 1.0
    z_in = [c for c in kreuz if c["k"] == P.Z_STATOR and 0.5 * nn["n"] <= c["n"] <= n_gas]
    low = [c for c in kreuz if c["k"] in (3, 4) and c["n"] <= n_gas]
    ok = m2 >= LR["resonanz_abstand"] and not z_in
    return dict(tab=out, ordnungen=ords, kreuz=kreuz, abstand_2=m2, z_in=z_in, low=low, ok=ok,
                e_sens=0.5 * 0.2)       # +-20 % E -> +-10 % f


# --------------------------------------------------------------------------- Spitzenspiel
def bohrung_01():
    """Gemessene Bohrung 01 auf Rotorhoehe: 3 Durchmesser je 60 Grad. Fit d(t) = D0 + a cos 2t + b sin 2t
    (Ovalitaet, 2 Wellen; 3 Messungen bestimmen ihn genau). Kleinster Durchmesser D0 - sqrt(a^2 + b^2)."""
    M = P.EINLAUF_BOHRUNG_MESSUNG
    th = np.radians(M["winkel_deg"])
    A = np.column_stack([np.ones_like(th), np.cos(2 * th), np.sin(2 * th)])
    D0, a, b = np.linalg.lstsq(A, np.array(M["d"]), rcond=None)[0]
    amp = math.hypot(a, b)
    d_cad = P.DUCT_ID + P.FDM_BORE_COMP
    return dict(d=M["d"], D0=D0, amp=amp, d_min=D0 - amp, d_max=D0 + amp, oval=2 * amp, span_mess=max(M["d"]) - min(M["d"]),
                d_cad=d_cad, schrumpf=d_cad - D0, comp_neu=P.FDM_BORE_COMP + (P.DUCT_ID - D0))


def spitzenspiel(cw):
    """Rev. 11 Zusatz: Budget mit der GEMESSENEN Bohrung 01 (statt Pruefring 10 / Kap. 9).
    Gehaeuse: Mittel + Ovalitaet (Fit), Achslage Bohrung/Motor (Bericht 11), Messunsicherheit.
    Laufrad: SLS-Streuung Spitzenradius, Lage Schaufelkranz zur Bohrung, Rundlauf (Spiel Zapfen 05 in 03,
    Wellenbohrung 05 auf der Motorwelle), elastisches Wachstum (Drehzahl) + Kriechen PA12 40 Grad C.
    Festlegung des Spitzendurchmessers: groesster Wert im Raster, mit dem das kleinste Spiel (RSS) >= Ziel und
    der unguenstigste Fall (arithmetisch, Durchgehen, Nahtwulst abgeschabt) noch frei laeuft. Mit stehen gebliebenem
    Nahtwulst nur informativ (Abschaben ist Pflicht, Druckempfehlungen; Fuehlerlehre bei der Inbetriebnahme)."""
    Bd = P.spitzenspiel_budget()          # Nahtwulst aus Pruefring 10
    bo = bohrung_01()
    nn = drehzahlen()
    RA = P.ROTOR_ADAPTER

    def wachstum(n, E):
        om = _om(n)
        xs = np.linspace(R_HUB, R_TIP, 41)
        A = np.array([section_props(x)["A"] for x in xs])
        # Fliehkraft-Zugspannung sigma(r) = rho om^2 int_r^tip A r' dr' / A(r)
        F = np.zeros_like(xs)
        for i in range(len(xs) - 2, -1, -1):
            dr = (xs[i + 1] - xs[i]) * 1e-3
            F[i] = F[i + 1] + RHO * 0.5 * (A[i] + A[i + 1]) * 1e-6 * om ** 2 * 0.5 * (xs[i] + xs[i + 1]) * 1e-3 * dr
        sig = F / (A * 1e-6)                                           # Pa
        d_blatt = np.trapezoid(sig / (E * 1e6), xs)                    # mm
        ro, ri = R_HUB * 1e-3, P.NABE["bore_d"] / 2e3
        s_th = RHO * om ** 2 / 4.0 * ((3 + NU) * ri ** 2 + (1 - NU) * ro ** 2)   # Pa, Tangentialspannung aussen
        p_rim = P.Z_ROTOR * cw["m_b"] * om ** 2 * cw["r_b"] * 1e-3 / (2 * math.pi * R_HUB * (P.NABE["length"] - P.NABE["pocket_front"])) * 1e6
        s_th += p_rim * (ro ** 2 + ri ** 2) / (ro ** 2 - ri ** 2)
        d_nabe = s_th / (E * 1e6) * R_HUB
        return d_blatt + d_nabe, sig.max() / 1e6
    g_n, s_n = wachstum(nn["n"], E0)
    g_12, _ = wachstum(nn["n12"], E0)
    g_d, _ = wachstum(nn["durch"], E0)
    g_kr, _ = wachstum(nn["n"], LR["e_kriech_mpa"])                     # Dauer: Kriechmodul statt E
    terms = [  # (Name, radial mm, Seite)
        ("Ovalitaet Bohrung 01 (Fit aus 3 Durchmessern)", bo["amp"] / 2.0, "Gehaeuse"),
        ("Achslage Bohrung zur Motorachse (⌀ 0,30)", P.SPITZENSPIEL_TOL["axis_pos_dia"] / 2.0, "Gehaeuse"),
        ("Messunsicherheit Bohrung", LR["mess_bohrung"], "Gehaeuse"),
        ("SLS-Streuung Spitzenradius", LR["sls_tol"], "Laufrad"),
        ("Schaufelkranz zur Bohrung (ein Baujob)", LR["ecc_bore"], "Laufrad"),
        ("Rundlauf: Spiel Zapfen 05 in Bohrung 03 (CAD 30,2 / 29,9, Bohrung -0,1)",
         (P.NABE["bore_d"] - LR["sls_bohrung_schrumpf"] - (RA["hub_interface_d"] - RA["bore_clearance"])) / 2.0, "Laufrad"),
        ("Rundlauf: Wellenbohrung 05 auf der Motorwelle", (RA["shaft_fit_d"] - P.MOTOR["shaft_d"]) / 2.0, "Laufrad"),
    ]
    s_ar = sum(t[1] for t in terms)
    s_q = math.sqrt(sum(t[1] ** 2 for t in terms))
    s_geh = sum(t[1] for t in terms if t[2] == "Gehaeuse")

    def bewerte(d_tip):
        nom = (bo["D0"] - d_tip) / 2.0
        worst = nom - s_ar - g_kr
        worst_d = worst - (g_d - g_n)
        worst_d_seam = worst_d - Bd["seam"]
        return dict(d_tip=d_tip, nom=nom, worst=worst, worst_seam=worst - Bd["seam"], worst_d=worst_d, worst_d_seam=worst_d_seam,
                    rss_seam=nom - g_kr - s_q - Bd["seam"],
                    rss=nom - g_kr - s_q, geh=nom - s_geh, worst_mess=worst + LR["sls_tol"] - LR["mess_tip"],
                    ok=(nom - g_kr - s_q >= LR["spiel_min_ziel"] - 1e-9) and worst_d > 0.0)
    st = LR["d_tip_raster"]
    raster = [round(bo["D0"] - 2 * LR["spiel_nom_ziel"] + k * st, 2) for k in range(-6, 3)]
    tab = [bewerte(d) for d in raster]
    ok_d = [t["d_tip"] for t in tab if t["ok"]]
    d_wahl = max(ok_d) if ok_d else None
    cur = bewerte(LR["d_tip"])
    return dict(Bd=Bd, bo=bo, terms=terms, s_ar=s_ar, s_q=s_q, s_geh=s_geh, g_n=g_n, g_12=g_12, g_d=g_d, g_kr=g_kr,
                s_max_n=s_n, tab=tab, d_wahl=d_wahl, auslegung=bewerte(P.D_TIP_BLADE), **cur,
                frei=cur["worst_d"] > 0.0)


# --------------------------------------------------------------------------- Containment
def containment(cw):
    """Bruchstuecke des einteiligen Laufrads: (a) Schaufel bricht ueber der Kehle ab; (b) Drittel des
    Laufrads (Nabe reisst an 3 Stellen, 120-Grad-Sektor mit 3 Schaufeln, uebliche Annahme 'groesstes
    plausibles Bruchstueck' fuer Scheiben); Energie aus Translation des Schwerpunkts + Eigendrehung."""
    CT = P.CONTAINMENT
    nn = drehzahlen()
    t = CT["sheet_thickness"]

    def blech(d):
        F = CT["tau_mpa"] * math.pi * d * t
        return F * 2 * t / 1000.0
    m3, r3, J_s = cw["m3"], cw["r3"], cw["J_s"]
    out = {}
    for key in ("n12", "durch"):
        om = _om(nn[key])
        E_b = 0.5 * cw["m_b1"] * (om * cw["r_b1"] * 1e-3) ** 2
        E_seg = 0.5 * cw["m_seg"] * (om * cw["r_seg"] * 1e-3) ** 2
        E_3t = 0.5 * m3 * (om * r3 * 1e-3) ** 2
        E_3r = 0.5 * J_s * om ** 2
        out[key] = dict(E_b=E_b, E_seg=E_seg, E_3t=E_3t, E_3r=E_3r, E_3=E_3t + E_3r)
    return dict(m3=m3, r3=r3, J_s=J_s, m_seg=cw["m_seg"], r_seg=cw["r_seg"], E=out, d_b=CT["impact_d"], d_3=LR["impact_d_drittel"],
                cap_b=blech(CT["impact_d"]), cap_3=blech(LR["impact_d_drittel"]), sf_min=CT["sf_min"],
                sf_durch=LR["containment_sf_durch"])


# --------------------------------------------------------------------------- Kosten (grob)
def kosten(cw):
    lo, hi = LR["kosten_eur_cm3"]
    v = cw["v_rot"] / 1000.0
    bb = cw["bbox"]
    return dict(v_cm3=v, bbox=(bb.xlen, bb.ylen, bb.zlen), lo=max(LR["kosten_min_eur"], v * lo), hi=v * hi)


def rechnung():
    cw = cad_werte()
    nn = drehzahlen()
    fest = {k: festigkeit(cw, nn[k]) for k in ("n", "gas", "n12", "durch")}
    f12 = fest["n12"]["rows"]
    # Berstdrehzahl (Spannungen ~ n^2): Schaufel (Zeile 0) und Nabe (Zeilen 2-4)
    berst = dict(schaufel=nn["n12"] * math.sqrt(f12[0]["sf"]),
                 nabe=nn["n12"] * math.sqrt(min(r["sf"] for r in f12[2:])))
    R = dict(cw=cw, nn=nn, fest=fest, aero=aero_last(), unwucht=unwucht(cw), eigen=eigenfrequenzen(),
             spiel=spitzenspiel(cw), cont=containment(cw), kosten=kosten(cw), berst=berst)
    R["checks"] = bewertung(R)
    return R


def bewertung(R):
    """Pruefpunkte (Name, ok, Detail) fuer Pruefskript und Berechnungen."""
    nn, fe, c, s, e, u = R["nn"], R["fest"], R["cont"], R["spiel"], R["eigen"], R["unwucht"]
    out = []
    out.append(("Laufrad Festigkeit: S >= 4 bei 1,2 n und an der Gasgrenze, S >= 2 beim Durchgehen des Reglers "
                "(Kehle mit Kerbfaktor, Nabenhaut, Rippen, Bohrung)",
                fe["n12"]["sf_min"] >= 4 and fe["gas"]["sf_min"] >= 4 and fe["durch"]["sf_min"] >= 2,
                f"(S_min: n {fe['n']['sf_min']:.1f}, Gasgrenze {nn['gas']:.0f} 1/min {fe['gas']['sf_min']:.1f}, "
                f"1,2 n {fe['n12']['sf_min']:.1f}, Durchgehen {nn['durch']:.0f} 1/min {fe['durch']['sf_min']:.1f})"))
    out.append(("Laufrad Unwucht: SLS-Streuung allein ueberschreitet G 6.3 -> statisches Auswuchten bleibt Pflicht; "
                "Ausgleichsmasse innen im Mantel des Rotoradapters <= 3 g",
                u["m_korr"] <= LR["m_korr_max_g"],
                f"(U geschaetzt {u['U']:.1f} g mm = {u['ratio']:.0f} x U_zul {u['U_zul']:.2f} g mm; Ausgleich "
                f"{u['m_korr']:.2f} g bei r {u['r_korr']:.1f} mm)"))
    out.append(("Laufrad Eigenfrequenzen (Campbell): 1. Schlag >= 10 % ueber 2. Ordnung bis zum Durchgehen; keine "
                f"Kreuzung mit Ordnung {P.Z_STATOR} (Leitrad) zwischen 0,5 n und Gasgrenze", e["ok"],
                f"(1. Schlag {e['tab']['0']['schlag'][0]:.0f} Hz stehend / {e['tab']['n']['schlag'][0]:.0f} Hz bei n, "
                f"1. Schwenk {e['tab']['n']['schwenk'][0]:.0f} Hz; Abstand zur 2. Ordnung min {e['abstand_2'] * 100:.0f} %; "
                "Kreuzungen " + ", ".join(f"{k['mode']}/{k['k']}. bei {k['n']:.0f}" for k in e["kreuz"]) + ")"))
    out.append(("Laufrad Spitzenspiel mit gemessener Bohrung 01: Spitzendurchmesser = groesster Wert im 0,05-Raster mit "
                f"kleinstem Spiel (RSS) >= {LR['spiel_min_ziel']:.2f} mm und freiem Lauf im unguenstigsten Fall "
                "(arithmetisch, Durchgehen, Nahtwulst abgeschabt); nominal ca. 0,7 mm",
                s["d_wahl"] is not None and abs(s["d_tip"] - s["d_wahl"]) < 1e-6 and s["ok"]
                and abs(s["nom"] - LR["spiel_nom_ziel"]) <= 0.05,
                f"(Bohrung Mittel {s['bo']['D0']:.2f}, Ovalitaet {s['bo']['oval']:.2f} mm; d_Spitze {s['d_tip']:.2f} mm: "
                f"nominal {s['nom']:.3f}, RSS {s['rss']:.3f}, arithmetisch {s['worst']:.2f}, Durchgehen {s['worst_d']:.2f}; "
                f"Naht stehen geblieben: RSS {s['rss_seam']:.2f}, arithm. {s['worst_d_seam']:.2f}; nur Gehaeuse {s['geh']:.2f} mm; "
                f"Kriechen {s['g_kr']:.3f} mm)"))
    ok_c = (c["cap_b"] / c["E"]["n12"]["E_seg"] >= c["sf_min"]
            and c["cap_b"] / c["E"]["durch"]["E_seg"] >= c["sf_durch"])
    out.append(("Laufrad Containment, Blech 1,0 mm: Schaufel mit ausgerissener Nabenhaut (groesstes plausibles "
                "Bruchstueck, Nabe birst erst weit ueber der Durchgehdrehzahl) S >= 2 bei 1,2 n, >= 1 beim Durchgehen",
                ok_c and R["berst"]["nabe"] >= 2 * nn["durch"],
                f"({c['m_seg'] * 1e3:.1f} g: {c['E']['n12']['E_seg']:.2f} J / {c['E']['durch']['E_seg']:.2f} J gegen "
                f"{c['cap_b']:.1f} J; Nabe birst bei ca. {R['berst']['nabe']:.0f} 1/min; Drittel nur informativ "
                f"{c['E']['n12']['E_3']:.1f} / {c['E']['durch']['E_3']:.1f} J)"))
    return out


if __name__ == "__main__":
    R = rechnung()
    cw = R["cw"]
    print(f"Laufrad: m = {cw['m_rot']*1e3:.1f} g, Schaufel {cw['m_b']*1e3:.2f} g bei r {cw['r_b']:.1f} mm, "
          f"ueber Kehle {cw['m_b1']*1e3:.2f} g bei r {cw['r_b1']:.1f}, A_fuss {cw['A_root']:.0f}, A_r1 {cw['A_r1']:.1f} mm², "
          f"Oberflaeche {cw['A_surf']:.0f} mm²; Huelle {cw['bbox'].xlen:.1f} x {cw['bbox'].ylen:.1f} x {cw['bbox'].zlen:.1f}")
    print("Drehzahlen", {k: round(v) for k, v in R["nn"].items()})
    for k, f in R["fest"].items():
        print(f"-- {k}: n = {f['n']:.0f}, F0 = {f['F0']:.1f} N, S_min = {f['sf_min']:.1f}")
        for r in f["rows"]:
            print(f"     {r['name'][:60]:60s} {r['sigma']:6.2f} MPa  S {r['sf']:6.1f}  {r['detail']}")
    print("Unwucht", {k: round(v, 3) for k, v in R["unwucht"].items()})
    e = R["eigen"]
    for k, v in e["tab"].items():
        print("Eigen", k, round(v["n"]), [round(x) for x in v["schlag"]], [round(x) for x in v["schwenk"]])
    print("Kreuzungen", [(c["mode"], c["k"], round(c["n"])) for c in e["kreuz"]], "Abstand 2. Ordnung", round(e["abstand_2"], 2), "ok", e["ok"])
    s = R["spiel"]
    print("Bohrung 01", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s["bo"].items()})
    for t in s["terms"]:
        print(f"   {t[0]:50s} {t[1]:.3f} {t[2]}")
    print(f"   Summe {s['s_ar']:.3f}, RSS {s['s_q']:.3f}, Gehaeuse {s['s_geh']:.3f}; g_n {s['g_n']:.3f} g_kr {s['g_kr']:.3f} g_d {s['g_d']:.3f}")
    for t in s["tab"]:
        print("   ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()})
    print("Spiel gewaehlt", s["d_wahl"], "Parameter", s["d_tip"], "ok", s["ok"])
    c = R["cont"]
    print("Containment", round(c["m3"] * 1e3, 1), "g r", round(c["r3"], 1), {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in c["E"].items()},
          "Blech", round(c["cap_b"], 1), round(c["cap_3"], 1))
    print("Kosten", R["kosten"])
    print("Berst", R["berst"])
    for name, ok, det in R["checks"]:
        print("OK  " if ok else "FAIL", name[:70], det)
    print("Kehle", [{k: round(v, 3) for k, v in u.items()} for u in cw["uebergang"]])

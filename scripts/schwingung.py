"""Schwingungsentkopplung und Standsicherheit (Rev. 4): Steifigkeiten der
Kupplung (Gummihaut + 68D-Adern) und der Daempferelemente,
Starrkoerper-Eigenfrequenzen des Ventilators auf seinem Traeger, statische
Lasten, Unterdruck, Stufen der Kanalwand, Kippen/Rutschen des Grundgestells.
Ergebnisse im Bericht Abschnitt 16/17 und im Pruefskript.

Modell
------
- Der Ventilator samt Traeger, Aderkrone B, Klemmring B, halber Haut und
  halben Daempfern ist ein Starrkoerper (6 Freiheitsgrade). Masse,
  Schwerpunkt und Traegheitstensor aus CAD-Volumen x Dichte (Motor auf
  196 g skaliert).
- Kanal und Grundgestell sind starr.
- Federn:
  * 4 Daempferelemente (3 elliptische Ringe, TPU for AMS 68D): 3D-Stabwerk
    (Euler-Bernoulli, 80 Elemente je Ringhaelfte, Platten starr und nicht
    verdrehbar). Gedruckt stehend: die Biegespannung an den Ringflanken
    laeuft quer zu den Schichten -> nominal E_Z = 600 MPa, Rm_Z = 11,2 MPa;
    obere Abschaetzung E_XY x 1,2 (dynamisch).
  * Kupplung: ebenes FE-Modell der Haut mit den Adern (scripts/_haut_fe.py)
    -> k_axial, k_umfang; daraus quer = k_umfang/2, Kippen = k_ax R^2/2,
    Torsion = k_umfang R^2, als Punktfeder in der Mitte der freien Haut.
    Obere Abschaetzung: Haut x1,3, Adern x1,2.
"""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import numpy as np
from params import parameters as P
from scripts import _haut_fe as HF

K = P.COUPLING
KA = P.COUPLING_AX
ST = P.STAND
D = P.DAMPER
EL = P.ELECTRICS
G_ACC = 9.81
F_ROT = P.N_RPM_DESIGN / 60.0          # Hz, Drehfrequenz
F_TARGET = 30.0                         # Hz, Vorgabe (Faktor >= 3 zur Drehfrequenz)
MU_FLOOR = 0.3                          # Reibbeiwert Geraetefuss/Tisch (ANNAHME, Gummi auf Holz >= 0,5)
THRUST_N = 4.4                          # N, Schub bei Nenndrehzahl (Bericht Abschnitt 3)
R_SKIN = K["r_skin"] + K["skin_t"] / 2.0

# Kaufteile mit bekannter Masse [kg] (Huellkoerper werden darauf skaliert)
PURCHASED_KG = {
    "00_netzteil": P.PSU["kg"],                        # Datenblatt 0,76 kg
    "00_c14_einbaustecker": 0.060,                     # ANNAHME
    "00_lochraster_esp32": 0.040,                      # ANNAHME (Platine, DevKit, Buchsen, Klemmen)
    "00_dcdc": 0.015,                                  # ANNAHME
    "00_notaus": P.NOTAUS["kg"],                       # ANNAHME (wiegen)
}
NOTAUS_KEYS = ("33_", "00_notaus", "29_fuss_n")
DIFF_KEYS = ("35_", "36_", "37_", "38_", "39_", "29_fuss_d")       # Rev. 7: steht auf eigenen Fuessen
HALF_KEYS = ("00_gummihaut", "00_manschette_austritt")             # je zur Haelfte am Ventilator
WIRING_KG = 0.12                                       # ANNAHME Leitungen, Stecker, Schrauben im Sockel
E_PETG_PRINT = 1500.0                                  # MPa, gedruckt mit Infill (ANNAHME, konservativ)


# ---------------------------------------------------------------------------
# 3D-Balken
# ---------------------------------------------------------------------------

def _beam_k(xi, xj, E, G, A, Iy, Iz, J, ref):
    """12x12 Steifigkeitsmatrix eines 3D-Balkens: (global, Transformation,
    lokal). Lokale z-Achse ~ ref (senkrecht zur Balkenachse)."""
    d = np.asarray(xj, float) - np.asarray(xi, float)
    L = np.linalg.norm(d)
    ex = d / L
    ez = np.asarray(ref, float) - np.dot(ref, ex) * ex
    ez /= np.linalg.norm(ez)
    R = np.vstack([ex, np.cross(ez, ex), ez])
    k = np.zeros((12, 12))
    a = E * A / L
    t = G * J / L
    k[0, 0] = k[6, 6] = a; k[0, 6] = k[6, 0] = -a
    k[3, 3] = k[9, 9] = t; k[3, 9] = k[9, 3] = -t
    c1, c2, c3, c4 = 12 * E * Iz / L**3, 6 * E * Iz / L**2, 4 * E * Iz / L, 2 * E * Iz / L
    for (i, j, v) in [(1, 1, c1), (1, 5, c2), (1, 7, -c1), (1, 11, c2), (5, 5, c3), (5, 7, -c2),
                      (5, 11, c4), (7, 7, c1), (7, 11, -c2), (11, 11, c3)]:
        k[i, j] = k[j, i] = v
    c1, c2, c3, c4 = 12 * E * Iy / L**3, 6 * E * Iy / L**2, 4 * E * Iy / L, 2 * E * Iy / L
    for (i, j, v) in [(2, 2, c1), (2, 4, -c2), (2, 8, -c1), (2, 10, -c2), (4, 4, c3), (4, 8, c2),
                      (4, 10, c4), (8, 8, c1), (8, 10, c2), (10, 10, c3)]:
        k[i, j] = k[j, i] = v
    T = np.zeros((12, 12))
    for b in range(4):
        T[3 * b:3 * b + 3, 3 * b:3 * b + 3] = R
    return T.T @ k @ T, T, k


# ---------------------------------------------------------------------------
# Daempferelement: 3 elliptische Ringe (Ringebene x-y, Achse z)
# ---------------------------------------------------------------------------

def damper(E=None, n=80):
    """Steifigkeit eines Daempferelements [N/mm] in x (quer), y (vertikal),
    z (axial, aus der Ringebene) und Vergleichsspannung [MPa] je 1 N Last
    in x, y, z an der oberen Platte (die Ringe teilen die Last)."""
    E = K["tpu68_e_z"] if E is None else E
    G = E / (2 * (1 + K["tpu68_nu"]))
    a, c, t, b = D["a"], D["c"], D["t"], D["b"]
    loops = D["n_rings"]
    A = b * t
    I_in, I_out = b * t**3 / 12.0, t * b**3 / 12.0
    J = b * t**3 / 3.0 * (1 - 0.63 * t / b)
    pa = math.radians(D["pad_arc_deg"])
    nodes = [np.array([0, c, 0.0]), np.array([0, -c, 0.0])]
    sides = []
    for sgn in (1, -1):
        ids = []
        for i in range(n + 1):
            phi = pa + (math.pi - 2 * pa) * i / n
            nodes.append(np.array([sgn * a * math.sin(phi), c * math.cos(phi), 0.0]))
            ids.append(len(nodes) - 1)
        sides.append(ids)
    nd = 6 * len(nodes)
    Kg = np.zeros((nd, nd))
    elems = []

    def add(i, j, EE, GG, rig=False):
        ke, T, kl = _beam_k(nodes[i], nodes[j], EE, GG, A, I_out, I_in, J, ref=[0, 0, 1.0])
        idx = list(range(6 * i, 6 * i + 6)) + list(range(6 * j, 6 * j + 6))
        Kg[np.ix_(idx, idx)] += ke
        if not rig:
            elems.append((idx, T, kl))

    for ids in sides:
        for p_, q_ in zip(ids[:-1], ids[1:]):
            add(p_, q_, E, G)
        add(0, ids[0], E * 1e4, G * 1e4, True)
        add(ids[-1], 1, E * 1e4, G * 1e4, True)
    fixed = list(range(6, 12)) + [3, 4, 5]      # Platte unten fest, oben nicht verdrehbar
    free = [d for d in range(nd) if d not in fixed]
    Kf = Kg[np.ix_(free, free)]
    W_in, W_out = b * t**2 / 6.0, t * b**2 / 6.0
    W_t = b * t**2 / 3.0 * (1 - 0.63 * t / b)
    res = {}
    for name, d in (("x", 0), ("y", 1), ("z", 2)):
        f = np.zeros(nd)
        f[d] = 1.0 / loops                      # 1 N je Element, auf die Ringe verteilt
        u = np.zeros(nd)
        u[free] = np.linalg.solve(Kf, f[free])
        res["k_" + name] = 1.0 / u[d]
        smax = 0.0
        for idx, T, kl in elems:
            fl = kl @ (T @ u[idx])              # lokale Schnittgroessen
            for off in (0, 6):
                sig = abs(fl[off + 5]) / W_in + abs(fl[off + 4]) / W_out + abs(fl[off]) / A
                tau = abs(fl[off + 3]) / W_t
                smax = max(smax, math.sqrt(sig**2 + 3 * tau**2))
        res["s_" + name] = smax
    return res


def damper_points():
    y_c = ST["lug_y"] - ST["plate_t"] - D["height"] / 2.0
    zc, d = ST["damper_z_center"], ST["damper_span_half"]
    return [(sx * ST["damper_x"], y_c, zc + sz * d) for sz in (-1, 1) for sx in (-1, 1)]


# ---------------------------------------------------------------------------
# Kupplung: Haut + Adern
# ---------------------------------------------------------------------------

def vein_geometry():
    return dict(trunk_len=K["vein_trunk"], tip_clear=K["vein_tip_clear"], branch_deg=K["vein_branch_deg"],
                twig_frac=K["vein_twig_frac"], w=K["vein_w"], h=K["vein_h"])


def skin(upper=False):
    """Haut-FE. Vorspannung aus der Vordehnung (Membrankraft = E * eps * t)."""
    f_s = K["skin_dyn_factor"] if upper else 1.0
    f_v = K["tpu68_dyn_factor"] if upper else 1.0
    t, E = K["skin_t"], K["skin_e_mpa"]
    r = HF.solve(R_SKIN, K["n_veins"], K["free_len"], vein_geometry(), t, E * f_s, K["skin_nu"],
                 K["tpu68_e_z"] * f_v, p=K["p_design_pa"] * 1e-6,
                 T_hoop=E * K["skin_prestretch"] * t, T_ax=E * K["skin_prestretch_ax"] * t,
                 bonded=K["skin_bonded"])
    r["k_tors"] = r["k_umf"] * R_SKIN**2
    r["k_tilt"] = r["k_ax"] * R_SKIN**2 / 2.0
    return r


def shore_a_to_e(sh):
    """E-Modul [MPa] aus Shore A nach Gent (1958)."""
    return 0.0981 * (56.0 + 7.66 * sh) / (0.137505 * (254.0 - 2.54 * sh))


SKIN_VARIANTS = [
    # Name, Dicke, E [MPa], Vordehnung Umfang/axial, auf Adern verklebt, Anmerkung
    ("Latex 0,25 mm, auf Adern verklebt", 0.25, 1.5, 0.08, 0.04, True),
    ("Latex 0,25 mm, ohne Stuetze", 0.25, 1.5, 0.08, 0.04, False),
    ("Silikon 1,0 mm 40 A, ohne Stuetze", 1.0, shore_a_to_e(40), 0.03, 0.07, False),
    ("Silikon 1,0 mm 30 A, ohne Stuetze", 1.0, shore_a_to_e(30), 0.03, 0.07, False),
    ("EPDM 1,0 mm 60 A, ohne Stuetze", 1.0, shore_a_to_e(60), 0.03, 0.07, False),
    ("TPU 85A gedruckt 0,8 mm (E ca. 12)", 0.8, 12.0, 0.0, 0.0, False),
    ("TPU 90A gedruckt 0,8 mm (E ca. 22)", 0.8, 22.0, 0.0, 0.0, False),
]


def skin_variants():
    """Steifigkeit und Unterdruck-Einbeulung der Hautvarianten (gleiches FE)."""
    out = []
    for name, t, E, eh, ea, bonded in SKIN_VARIANTS:
        R = K["r_skin"] + t / 2.0
        r = HF.solve(R, K["n_veins"], K["free_len"], vein_geometry(), t, E, K["skin_nu"],
                     K["tpu68_e_z"], p=K["p_design_pa"] * 1e-6, T_hoop=max(E * eh * t, 1e-9),
                     T_ax=max(E * ea * t, 1e-9), bonded=bonded)
        out.append(dict(name=name, t=t, E=E, k_ax=r["k_ax"], k_umf=r["k_umf"],
                        k_tors=r["k_umf"] * R**2, k_tilt=r["k_ax"] * R**2 / 2.0,
                        w=r["w_max"], hoop=r["hoop_reserve"] if eh else 0.0, bonded=bonded))
    return out


def skin_point():
    return (0.0, 0.0, (KA["free"][0] + KA["free"][1]) / 2.0)


def skin_k6(r):
    return np.diag([r["k_umf"] / 2, r["k_umf"] / 2, r["k_ax"], r["k_tilt"], r["k_tilt"], r["k_tors"]])


def vein_vacuum():
    """Laengste Ader (Stamm + Ast) als Kragbalken radial unter dem
    Unterdruck der halben Hautflaeche bis zur Nachbarader. Ist die Haut
    nicht auf den Adern verklebt (Rev. 4 Nachtrag), hebt sie bei
    Unterdruck nach innen ab: die Ader ist lastfrei."""
    if not K["skin_bonded"]:
        reach = K["free_len"] - K["vein_tip_clear"]
        Lb = (reach - K["vein_trunk"]) / math.cos(math.radians(K["vein_branch_deg"])) + K["vein_trunk"]
        return dict(L=Lb, q=0.0, w=0.0, sigma=0.0, bonded=False, gap=K["vein_gap"])
    pitch = 2 * math.pi * R_SKIN / K["n_veins"]
    q = K["p_design_pa"] * 1e-6 * pitch / 2.0                 # N/mm
    reach = K["free_len"] - K["vein_tip_clear"]
    Lb = (reach - K["vein_trunk"]) / math.cos(math.radians(K["vein_branch_deg"])) + K["vein_trunk"]
    I = K["vein_w"] * K["vein_h"]**3 / 12.0
    w = q * Lb**4 / (8 * K["tpu68_e_z"] * I)
    s = q * Lb**2 / 2.0 / (K["vein_w"] * K["vein_h"]**2 / 6.0)
    return dict(L=Lb, q=q, w=w, sigma=s)


# ---------------------------------------------------------------------------
# Massen
# ---------------------------------------------------------------------------

def _skew(r):
    return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])


def to_body(Ke, point, cg):
    """Feder am Punkt auf die Starrkoerper-Freiheitsgrade im Schwerpunkt."""
    r = np.asarray(point, float) - np.asarray(cg, float)
    T = np.eye(6)
    T[0:3, 3:6] = -_skew(r)
    return T.T @ Ke @ T


DENS = {k: v["density_kg_m3"] for k, v in P.MATERIALS.items()}


def _vol_props(shape):
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.val().wrapped, props)
    c = props.CentreOfMass()
    m = props.MatrixOfInertia()
    I = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    return props.Mass(), np.array([c.X(), c.Y(), c.Z()]), I


def part_masses(parts, placed):
    """Je Teil (key, m [kg], Schwerpunkt [mm], I um den Schwerpunkt
    [kg mm^2], frame, duct_side, Anteil am Ventilator)."""
    raw = {p["key"]: _vol_props(placed[p["key"]]) for p in parts}
    motor_vol = sum(raw[p["key"]][0] for p in parts if p.get("group") == "motor")
    out = []
    for p in parts:
        vol, c, I = raw[p["key"]]
        if p.get("group") == "motor":
            m = P.MOTOR["gewicht_g"] * 1e-3 * vol / motor_vol
        elif p["key"] in PURCHASED_KG:
            m = PURCHASED_KG[p["key"]]
        else:
            m = vol * 1e-9 * DENS[p["material"]]
        out.append((p["key"], m, c, I * m / vol, bool(p.get("frame")), bool(p.get("duct_side")),
                    p.get("mass_fraction", 1.0)))
    return out


def combine(items):
    mt = sum(m for _, m, _, _ in items)
    cg = sum(m * c for _, m, c, _ in items) / mt
    It = np.zeros((3, 3))
    for _, m, c, I in items:
        d = c - cg
        It += I + m * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
    return mt, cg, It


def fan_body(pm):
    """Abgestuetzter Ventilator (ohne Kanal- und Gestellseite)."""
    return combine([(k, m * f, c, I * f) for k, m, c, I, fr, du, f in pm
                    if not fr and not du and not k.startswith(DIFF_KEYS)])


def system_body(pm):
    """Ganzes Geraet auf dem Tisch (ohne Kanalseite, Haut zur Haelfte)."""
    return combine([(k, m * (f if k in HALF_KEYS else 1.0), c, I)
                    for k, m, c, I, fr, du, f in pm if not du and not k.startswith(DIFF_KEYS)])


# ---------------------------------------------------------------------------
# Eigenfrequenzen, Statik, Standsicherheit
# ---------------------------------------------------------------------------

def stiffness(cg, dmp, sk, ms=None):
    Kb = np.zeros((6, 6))
    for pt in damper_points():
        Kb += to_body(np.diag([dmp["k_x"], dmp["k_y"], dmp["k_z"], 0, 0, 0]), pt, cg)
    Kb += to_body(skin_k6(sk), skin_point(), cg)
    if ms is not None:
        Kb += to_body(manschette_k6(ms), manschette_point(), cg)
    return Kb


def manschette(upper=False):
    """Rev. 7: lose Silikonschlaufe zwischen Anschlussring (Ventilator) und
    Muffe (Diffusor). Je mm Umfang ein Streifen der Bogenlaenge s zwischen zwei
    Einspannungen: Biegung als beidseitig eingespannter Balken (12 D / s^3,
    in jeder Richtung, konservativ) plus Membransteifigkeit aus dem
    Unterdruck (T = p * Kruemmungsradius, T / s). Beult der Unterdruck die
    Schlaufe ein? Durchbiegung als eingespannter Streifen, Knicken als Bogen."""
    A_, AR_, AD_, MS = P.AUSTRITT, P.ANSCHLUSSRING, P.AUSTRITTSDIFFUSOR, P.MANSCHETTE
    t = K["skin_t"]
    E = K["skin_e_mpa"] * (K["skin_dyn_factor"] if upper else 1.0)
    nu = K["skin_nu"]
    Dm = E * t**3 / (12 * (1 - nu**2))                      # N*mm
    r1 = A_["r_st_o"] + AR_["bead_h"]
    z1 = A_["bead2"][0] + AR_["bead_h"] + 0.8
    r2 = A_["r_mu_o"] + AD_["muffe_bead"][0]
    z2 = A_["z_muffe"]
    c = math.hypot(z2 - z1, r2 - r1)
    s = c + MS["slack"]
    h = math.sqrt(3 * c * MS["slack"] / 8.0)                  # Stich des Kreisbogens (s - c = 8 h^2 / 3c)
    rho = (c**2 / 4 + h**2) / (2 * h)
    R = 0.5 * (r1 + r2)
    pa = abs(P.austritt_rueckgewinn(P.Q_DESIGN * 1.1)["p_gitter"]) * 1e-6     # N/mm^2, 10 % Reserve auf Q
    kp = 12 * Dm / s**3 + pa * rho / s                       # N/mm je mm Umfang
    w = pa * s**4 / (384 * Dm)                               # Durchbiegung als gerader Streifen
    p_cr = 3 * Dm / rho**3                                   # Ring-/Bogenknicken (Kreisring 3 EI / R^3)
    k_ax = kp * 2 * math.pi * R
    k_rad = kp * math.pi * R
    return dict(D=Dm, c=c, s=s, h=h, rho=rho, R=R, p=pa * 1e6, k_ax=k_ax, k_rad=k_rad,
                k_tilt=k_ax * R**2 / 2.0, k_tors=k_ax * R**2, w=w, p_cr=p_cr * 1e6,
                sf_beul=p_cr / pa, z=0.5 * (z1 + z2))


def manschette_point():
    return (0.0, 0.0, manschette()["z"])


def manschette_k6(r):
    return np.diag([r["k_rad"], r["k_rad"], r["k_ax"], r["k_tilt"], r["k_tilt"], r["k_tors"]])


def modal(mt, cg, It, Kb):
    # SI: Translation N/mm -> N/m, Rotation N*mm/rad -> N*m/rad, kg*mm^2 -> kg*m^2
    Ks = Kb.copy()
    Ks[0:3, 0:3] *= 1e3
    Ks[3:6, 3:6] *= 1e-3
    Mm = np.zeros((6, 6))
    Mm[0:3, 0:3] = mt * np.eye(3)
    Mm[3:6, 3:6] = It * 1e-6
    w2, vec = np.linalg.eig(np.linalg.solve(Mm, Ks))
    order = np.argsort(w2.real)
    f = np.sqrt(np.abs(w2.real[order])) / (2 * math.pi)
    vec = vec[:, order].real
    lbl = ["x quer", "y vertikal", "z axial", "Nicken um x", "Gieren um y", "Rollen um z (Achse)"]
    names = [lbl[int(np.argmax(np.abs(vec[:, i] * np.array([1, 1, 1, 0.1, 0.1, 0.1]))))] for i in range(6)]
    return dict(f=f, names=names)


def static(mt, cg, Kb, dmp):
    """Betrieb: Gewicht, Unterdruckzug der Haut, Schub, mit/ohne Anlaufmoment
    (Reaktion am Stator). Verschiebung am Kupplungspunkt, Spannung in den
    Daempfern (Lastfaelle superponiert, Betraege addiert = konservativ)."""
    f_vac = K["p_design_pa"] * 1e-6 * math.pi * R_SKIN**2
    torque = EL["motor_kt"] * EL["i_peak_a"] * 1e3            # N*mm
    F = np.zeros(6)
    F[1] = -mt * G_ACC
    F[2] = -(f_vac + THRUST_N)
    r_sk = np.array(skin_point()) - cg
    F[3:6] += np.cross(r_sk, np.array([0, 0, -f_vac]))
    F[3:6] += np.cross(-cg, np.array([0, 0, -THRUST_N]))     # Schub greift auf der Achse an
    out = dict(f_vac=f_vac, torque_nmm=torque)
    for name, M in (("ohne Moment", 0.0), ("Anlaufmoment", torque)):
        Fm = F.copy()
        Fm[5] += M
        u = np.linalg.solve(Kb, Fm)
        up = u[0:3] + np.cross(u[3:6], r_sk)
        sig = 0.0
        for pt in damper_points():
            ud = u[0:3] + np.cross(u[3:6], np.array(pt) - cg)
            fd = np.array([dmp["k_x"], dmp["k_y"], dmp["k_z"]]) * ud
            sig = max(sig, abs(fd[0]) * dmp["s_x"] + abs(fd[1]) * dmp["s_y"] + abs(fd[2]) * dmp["s_z"])
        out[name] = dict(u=u, u_coupling=up, sigma=sig, roll_deg=math.degrees(u[5]),
                         u_circ=abs(u[5]) * R_SKIN)
    return out


def steps():
    seq = [("Diffusor -> Krone A", K["r_diffusor"], K["r_crown_a"]),
           ("Krone A -> Haut", K["r_crown_a"], K["r_skin"]),
           ("Haut -> Krone B", K["r_skin"], K["r_crown_b"]),
           ("Krone B -> Einlauf", K["r_crown_b"], K["r_einlauf_entry"])]
    return [dict(name=n, nom=b - a, lo=b - a - K["step_tol"], hi=b - a + K["step_tol"])
            for n, a, b in seq]


def _ortho_plate_f(a, b, Dx, Dy, H, mu):
    """Grundfrequenz einer gelenkig gelagerten orthotropen Rechteckplatte
    (a, b [mm], D [N mm], mu [t/mm^2]) -> Hz."""
    w = math.pi**2 * math.sqrt((Dx / a**4 + 2 * H / (a * b) ** 2 + Dy / b**4) / mu)
    return w / (2 * math.pi)


def _t_section_D(t, s, rh, rt, E):
    """Biegesteifigkeit je mm Breite einer Platte t mit Rippen (rh x rt) im
    Abstand s (Rippen unten). -> N mm."""
    A1, y1 = s * t, rh + t / 2.0
    A2, y2 = rt * rh, rh / 2.0
    yc = (A1 * y1 + A2 * y2) / (A1 + A2)
    I = s * t**3 / 12 + A1 * (y1 - yc) ** 2 + rt * rh**3 / 12 + A2 * (y2 - yc) ** 2
    return E * I / s


def feet_points():
    """Alle Aufstandspunkte (x, z): Fussplatte + Steuerkasten."""
    KA = P.KASTEN
    pts = [tuple(f) for f in P.FUSSPLATTE["feet"]]
    pts += [(KA["x0"] + u, KA["z0"] + w) for (u, w) in KA["feet_uw"]]
    pts += notaus_feet()
    return pts


def notaus_feet():
    from scripts import _sockel as SK
    return [tuple(f) for f in SK.notaus_lage()["feet"]]


def notaus_load(items, pts, d_h=(-1.0, 0.0)):
    """Druck auf den Pilz: F_v senkrecht + F_h waagerecht (Richtung d_h in x, z)
    in Pilzhoehe. Kippen um alle Kanten der Aufstandsflaeche, Rutschen."""
    from scripts import _sockel as SK
    NP = P.NOTAUS_PLATTE
    m, cg, _ = combine(items)
    W = m * G_ACC
    px, py, pz = SK.notaus_lage()["pilz"]
    h = (py - P.TABLE_Y) * 1e-3
    fv, fh = NP["load_v"], NP["load_h"]
    hull = _hull(pts)
    sf, worst = [], None
    for i in range(len(hull)):
        a, b = np.array(hull[i]), np.array(hull[(i + 1) % len(hull)])
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([t[1], -t[0]])
        d_cg = float(np.dot(a - np.array((cg[0], cg[2])), n)) * 1e-3
        d_p = float(np.dot(a - np.array((px, pz)), n)) * 1e-3
        over = fh * h * max(0.0, float(np.dot(d_h, n))) + max(0.0, -fv * d_p)
        rest = W * d_cg + max(0.0, fv * d_p)
        if over > 0:
            sf.append(rest / over)
            if worst is None or rest / over < worst[0]:
                worst = (rest / over, d_cg, d_p)
    return dict(m=m, W=W, h_pilz=h, sf_tip=min(sf) if sf else float("inf"),
                d_cg=worst[1] if worst else None, d_p=worst[2] if worst else None,
                sf_slide=MU_FLOOR * (W + fv) / fh, mu_req=fh / (W + fv))


def _hull(pts):
    pts = sorted(set(pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _tip_edges(pts, cg_xz):
    """Kippkanten der Aufstandsflaeche: (Abstand Schwerpunkt [m], Aussennormale n_x, n_z)."""
    h = _hull(pts)
    out = []
    for i in range(len(h)):
        a, b = np.array(h[i]), np.array(h[(i + 1) % len(h)])
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([t[1], -t[0]])                 # Aussennormale (Huelle gegen den Uhrzeigersinn)
        d = float(np.dot(a - np.array(cg_xz), n))
        out.append((d * 1e-3, n[0], n[1]))
    return out


def stability(pm):
    """Kippen (alle Richtungen) und Rutschen: Geraet = Ventilator + Fussplatte
    + Steuerkasten (Schiene verbunden); zum Vergleich der Ventilator allein
    auf der Fussplatte (Kasten abgezogen)."""
    def one(items, pts):
        m, cg, _ = combine(items)
        W = m * G_ACC
        h_axis = -P.TABLE_Y * 1e-3                          # Schub greift auf der Achse an
        torque = EL["motor_kt"] * EL["i_peak_a"]            # N*m, Reaktion am Stator um z
        edges = _tip_edges(pts, (cg[0], cg[2]))
        sf_t, sf_m, sf_b = [], [], []
        for d, nx, nz in edges:
            mt = THRUST_N * h_axis * max(0.0, -nz)          # Schub zeigt nach -z (Reaktion stromauf)
            mm = torque * abs(nx)
            if mt > 0:
                sf_t.append(W * d / mt)
            if mm > 0:
                sf_m.append(W * d / mm)
            if mt + mm > 0:
                sf_b.append(W * d / (mt + mm))
        dmin = min(d for d, _, _ in edges)
        return dict(m=m, cg=cg, h=cg[1] - P.TABLE_Y, torque=torque, d_min=dmin,
                    tilt_deg=math.degrees(math.atan2(dmin * 1e3, cg[1] - P.TABLE_Y)),
                    sf_thrust=min(sf_t), sf_torque=min(sf_m), sf_both=min(sf_b),
                    sf_slide=MU_FLOOR * W / THRUST_N)
    every = [(k, m * (f if k in HALF_KEYS else 1.0), c, I) for k, m, c, I, fr, du, f in pm
             if not du and not k.startswith(DIFF_KEYS)]
    every.append(("verdrahtung", WIRING_KG, np.array([P.KASTEN["x0"] + 120.0, P.KASTEN["y0"] + 30.0,
                                                       P.KASTEN["z0"] + 120.0]), np.zeros((3, 3))))
    allp = one(every, feet_points())
    box_keys = lambda k: k.startswith(("22_", "23_", "25_", "26_", "28_", "00_netzteil", "00_c14",
                                       "00_lochraster", "00_dcdc")) or k.startswith("29_fuss_k")
    alone = [it for it in every if not box_keys(it[0]) and it[0] != "verdrahtung"
             and not it[0].startswith(NOTAUS_KEYS)]
    fan = one(alone, [tuple(f) for f in P.FUSSPLATTE["feet"]])
    allp["ohne_kasten"] = fan
    # Rev. 6: Not-Aus-Platte, Druck auf den Pilz (Vorgabe 100 N senkrecht + 50 N waagerecht)
    plate = [it for it in every if it[0].startswith(NOTAUS_KEYS)]
    allp["notaus"] = dict(
        geraet=notaus_load(every, feet_points()),                       # Bedienrichtung -x (auf das Geraet zu)
        geraet_alle=min((notaus_load(every, feet_points(), d) for d in ((-1, 0), (1, 0), (0, 1), (0, -1))),
                        key=lambda r: r["sf_tip"]),
        platte=notaus_load(plate, notaus_feet()),                       # Platte allein (Schiene nicht verrastet)
        platte_alle=min((notaus_load(plate, notaus_feet(), d) for d in ((-1, 0), (1, 0), (0, 1), (0, -1))),
                        key=lambda r: r["sf_tip"]))
    return allp


def aufstellung_modes(pm):
    """Eigenfrequenzen von Fussplatte, Kastendeckel, Kastenboden und Kasten
    auf den Fuessen (Vorgabe >= 1,5 x Drehfrequenz). Der Ventilator ist oberhalb
    30 Hz von den Daempfern entkoppelt und zaehlt nicht mit; die Daempfer als
    Punktmassen (halb)."""
    E = E_PETG_PRINT
    rho = DENS["PETG"] * 1e-12                                   # t/mm^3
    masses = {k: m for k, m, *_ in pm}
    KA, FPd, FO = P.KASTEN, P.FUSSPLATTE, P.FOOT
    out = {}
    nu = 0.38
    # Fussplatte zwischen den Fuessen: Platte 8 mm, Punktlagerung an 4 Ecken
    # ~ 0,5 x gelenkig gelagerte Platte (ANNAHME), Mittelfenster: Masse ohne
    xs = sorted(set(f[0] for f in FPd["feet"]))
    zs = sorted(set(f[1] for f in FPd["feet"]))
    a, b = xs[-1] - xs[0], zs[-1] - zs[0]
    t = FPd["t"]
    Dp = E * t**3 / (12 * (1 - nu**2))
    m_d = 4 * 0.5 * masses["18_daempferelement_1"] * 1e-3
    mu = (masses["21_fussplatte"] * 1e-3 + m_d) / (a * b)
    out["fussplatte"] = dict(f=0.5 * _ortho_plate_f(a, b, Dp, Dp, Dp, mu), a=a, b=b)
    # Kastendeckel: Platte lid_t mit Rippen (Raster lid_rib_pos), auf den Waenden gelenkig
    W_ = KA["wall"]
    a, b = KA["size"][0] - W_, KA["size"][2] - W_
    tl, rh, rt = KA["lid_t"], KA["lid_ribs_h"], KA["lid_rib_t"]
    s = KA["lid_rib_pos"][1] - KA["lid_rib_pos"][0]
    Dl = E * tl**3 / (12 * (1 - nu**2))
    Dr = _t_section_D(tl, s, rh, rt, E)
    m_top = sum(m for k, m, *_ in pm if k in ("25_kabelkanal_3", "25_kabelkanal_4",
                                                "26_kabelkanal_deckel_3", "26_kabelkanal_deckel_4"))
    # + Leitungen im Kanal (ANNAHME) + Rev. 8 Touchdisplay (am Rahmen, zaehlt hier voll als verteilte Masse)
    mu = (masses["23_kastendeckel"] + m_top + 0.08 + P.DISPLAY["mass_g"] * 1e-3) * 1e-3 / (a * b)
    out["deckel"] = dict(f=_ortho_plate_f(a, b, Dr, Dr, Dl, mu), a=a, b=b)
    # Bodenfeld Steuerraum: Aussenwand .. Rippe neben dem Netzteil, Vorderwand .. Haube
    u0 = P.PSU["u1"] + 3.5
    bu = KA["size"][0] - W_ - u0
    bw = P.HOOD["w_front"] - W_
    tf = KA["floor"]
    Df = E * tf**3 / (12 * (1 - nu**2))
    area = bu * bw
    mu_f = (area * tf * rho + 0.5 * masses["00_lochraster_esp32"] * 1e-3 + 0.5 * masses["00_dcdc"] * 1e-3) / area
    out["boden"] = dict(f=math.pi / 2 * math.sqrt(Df / mu_f) * (1 / bu**2 + 1 / bw**2), a=bu, b=bw)
    # Kasten auf den Fuessen (TPU 68D, Kontaktflaeche gerillt, Druck in Z)
    Af = math.pi * FO["d"] ** 2 / 4
    gw, gd = FO["texture"]
    land = ((3.0 - gw) / 3.0) ** 2
    Ez = K["tpu68_e_z"]
    kf = 1.0 / (gd / (Ez * Af * land) + (FO["h"] - gd) / (Ez * Af))      # N/mm
    m_s = sum(m for k, m, c, I, fr, ds, f in pm
              if fr and not k.startswith(("21_", "29_fuss_p") + NOTAUS_KEYS + DIFF_KEYS)) + WIRING_KG
    out["fuesse"] = dict(k=kf, f=math.sqrt(4 * kf * 1e3 / m_s) / (2 * math.pi), m=m_s)
    out["f_min"] = min(v["f"] for v in out.values() if isinstance(v, dict))
    return out


def nachweis(parts=None, placed=None):
    if parts is None:
        from scripts import assembly as asm_mod
        _, info = asm_mod.main()
        parts = info["parts"]
        placed = {p["key"]: asm_mod.place(p["raw_shape"], p["z"], rot_z=p["rot_z"]) for p in parts}
    pm = part_masses(parts, placed)
    mt, cg, It = fan_body(pm)
    d_nom = damper()
    d_up = damper(K["tpu68_e_xy"] * K["tpu68_dyn_factor"])
    s_nom, s_up = skin(), skin(upper=True)
    m_nom, m_up = manschette(), manschette(upper=True)
    Kn, Ku = stiffness(cg, d_nom, s_nom, m_nom), stiffness(cg, d_up, s_up, m_up)
    zs = [p[2] for p in damper_points()]
    cpl = {k: m for k, m, *_ in pm if k.startswith(("14_", "15_", "16_", "17_", "00_gummihaut"))}
    return dict(m=mt, cg=cg, I=It, nom=modal(mt, cg, It, Kn), up=modal(mt, cg, It, Ku),
                damper=d_nom, damper_up=d_up, skin=s_nom, skin_up=s_up,
                static=static(mt, cg, Kn, d_nom), steps=steps(), vein=vein_vacuum(),
                sag=mt * G_ACC / 4.0 / d_nom["k_y"],
                share_front=(max(zs) - cg[2]) / (max(zs) - min(zs)),
                floor_y=P.TABLE_Y, stab=stability(pm), coupling_mass=cpl, masses=pm,
                sockel=aufstellung_modes(pm), variants=skin_variants(),
                manschette=m_nom, manschette_up=m_up, diffusor=diffusor_stand(pm))


def diffusor_stand(pm):
    """Rev. 7: Austrittsdiffusor auf seinen Saetteln (eigene Fuesse, halbe
    Manschette). Kippwinkel, Anstosskraft am hoechsten Punkt bis zum Kippen
    bzw. Rutschen ohne Zwingen, Haltekraft je Zwinge fuer MANSCHETTE.bump_n."""
    from scripts import _austritt as AU
    MS = P.MANSCHETTE
    items = [(k, m * (f if k in HALF_KEYS else 1.0), c, I) for k, m, c, I, fr, du, f in pm
             if k.startswith(DIFF_KEYS) or k == "00_manschette_austritt"]
    m, cg, _ = combine(items)
    W = m * G_ACC
    pts = AU.foot_points()
    h_cg = (cg[1] - P.TABLE_Y) * 1e-3
    h_top = (P.AUSTRITT["r_out"] + P.AUSTRITTSDIFFUSOR["wall"] + P.AUSTRITTSDIFFUSOR["lip"][0] - P.TABLE_Y) * 1e-3
    edges = _tip_edges(pts, (cg[0], cg[2]))
    d_min = min(d for d, _, _ in edges)
    xs = sorted(set(p[0] for p in pts))
    track = (xs[-1] - xs[0]) * 1e-3                       # Hebel Kippkante -> Zwingen der Gegenseite
    f_tip = W * d_min / h_top
    n_clamp = max(0.0, MS["bump_n"] * h_top - W * d_min) / track / 2.0   # 2 Zwingen je Seite
    return dict(m=m, cg=cg, W=W, h_cg=h_cg, h_top=h_top, d_min=d_min,
                tilt_deg=math.degrees(math.atan2(d_min, h_cg)), f_tip=f_tip, f_slide=MU_FLOOR * W,
                n_clamp=n_clamp, sf_clamp=MS["clamp_n"] / n_clamp if n_clamp > 0 else float("inf"),
                f_slide_clamped=MU_FLOOR * (W + 4 * MS["clamp_n"]),
                sf_slide_clamped=MU_FLOOR * (W + 4 * MS["clamp_n"]) / MS["bump_n"])


def report(r):
    print(f"  Abgestuetzte Masse {r['m']:.2f} kg, Schwerpunkt x={r['cg'][0]:.1f} "
          f"y={r['cg'][1]:.1f} z={r['cg'][2]:.1f} mm (Daempfermitte z={ST['damper_z_center']:.1f})")
    d = r["damper"]
    print(f"  Daempferelement (je, E_Z {K['tpu68_e_z']:.0f} MPa): k_x {d['k_x']:.2f}, k_y {d['k_y']:.2f}, "
          f"k_z {d['k_z']:.2f} N/mm; Einfederung {r['sag']:.2f} mm; Last vorn {r['share_front']*100:.0f} %")
    s = r["skin"]
    print(f"  Kupplung (Haut-FE): k_ax {s['k_ax']:.1f} N/mm, k_umf {s['k_umf']:.1f} N/mm, "
          f"k_tors {s['k_tors']/1e3:.0f} N*m/rad, k_kipp {s['k_tilt']/1e3:.0f} N*m/rad")
    print(f"    Unterdruck 300 Pa: w {s['w_max']:.3f} mm, groesster freier Fleck {s['span_max']:.1f} mm, "
          f"Abstand Adern A/B {s['gap_ab']:.1f} mm")
    v = r["vein"]
    if v.get("bonded", True):
        print(f"  Ader unter 300 Pa: L {v['L']:.1f} mm, w {v['w']:.3f} mm, sigma {v['sigma']:.2f} MPa")
    else:
        print(f"  Adern nicht mit der Haut verbunden (Schutz/Gestaltung): Luft {v['gap']:.1f} mm, lastfrei")
    print(f"  Eigenfrequenzen (nominal / obere Abschaetzung), Drehfrequenz {F_ROT:.1f} Hz:")
    for f1, f2, n in zip(r["nom"]["f"], r["up"]["f"], r["nom"]["names"]):
        print(f"    {n:22s} {f1:6.1f} Hz   {f2:6.1f} Hz   Faktor {F_ROT/f1:4.1f} / {F_ROT/f2:4.1f}")
    st = r["static"]
    print(f"  Unterdruckzug {st['f_vac']:.1f} N, Schub {THRUST_N:.1f} N, Anlaufmoment "
          f"{st['torque_nmm']/1e3:.2f} N*m")
    for name in ("ohne Moment", "Anlaufmoment"):
        x = st[name]
        print(f"    {name:12s}: Kupplung x {x['u_coupling'][0]:+.2f} y {x['u_coupling'][1]:+.2f} "
              f"z {x['u_coupling'][2]:+.2f} mm, Rollen {x['roll_deg']:+.2f} Grad "
              f"({x['u_circ']:.2f} mm am Umfang), Daempferspannung {x['sigma']:.2f} MPa")
    for x in r["steps"]:
        print(f"  Stufe {x['name']:20s} {x['nom']:+.2f} mm (Toleranzband {x['lo']:+.2f} .. {x['hi']:+.2f})")
    sb = r["stab"]
    for lbl, x in (("Geraet mit Kasten", sb), ("Ventilator allein", sb["ohne_kasten"])):
        print(f"  {lbl}: {x['m']:.2f} kg, Schwerpunkt {x['h']:.0f} mm ueber Boden, kleinster Hebel "
              f"{x['d_min']*1e3:.0f} mm (Kippwinkel {x['tilt_deg']:.0f} Grad); Kippen: Schub SF {x['sf_thrust']:.0f}, "
              f"Anlaufmoment {x['torque']:.2f} N*m SF {x['sf_torque']:.1f}, beides SF {x['sf_both']:.1f}; "
              f"Rutschen SF {x['sf_slide']:.1f}")
    print("  Kupplung: " + ", ".join(f"{k} {m*1000:.1f} g" for k, m in r["coupling_mass"].items())
          + f" = {sum(r['coupling_mass'].values())*1000:.0f} g")
    so = r["sockel"]
    print(f"  Eigenfrequenzen Aufstellung: Fussplatte {so['fussplatte']['f']:.0f} Hz, Kastendeckel "
          f"{so['deckel']['f']:.0f} Hz, Bodenfeld {so['boden']['f']:.0f} Hz, Kasten auf den Fuessen "
          f"{so['fuesse']['f']:.0f} Hz (k_Fuss {so['fuesse']['k']:.0f} N/mm, Kasten {so['fuesse']['m']:.2f} kg)")
    ms, mu = r["manschette"], r["manschette_up"]
    print(f"  Manschette Austrittsdiffusor (Rev. 7): Sehne {ms['c']:.1f} mm, Bogen {ms['s']:.1f} mm, Stich "
          f"{ms['h']:.1f} mm; k_ax {ms['k_ax']:.2f} ({mu['k_ax']:.2f}) N/mm, k_quer {ms['k_rad']:.2f} "
          f"({mu['k_rad']:.2f}) N/mm; Unterdruck {ms['p']:.0f} Pa: Durchbiegung {ms['w']:.3f} mm, "
          f"Beulen erst bei {ms['p_cr']:.0f} Pa (SF {ms['sf_beul']:.0f})")
    df = r["diffusor"]
    print(f"  Austrittsdiffusor auf den Saetteln: {df['m']:.2f} kg, Schwerpunkt {df['h_cg']*1e3:.0f} mm, "
          f"Kippwinkel {df['tilt_deg']:.0f} Grad, ohne Zwingen kippt er bei {df['f_tip']:.1f} N oben "
          f"({df['h_top']*1e3:.0f} mm), rutscht bei {df['f_slide']:.1f} N; {P.MANSCHETTE['bump_n']:.0f} N oben: "
          f"je Zwinge {df['n_clamp']:.0f} N (SF {df['sf_clamp']:.1f}), Rutschen SF {df['sf_slide_clamped']:.1f}")
    print("  Hautvarianten (gleiches FE):")
    for v in r["variants"]:
        print(f"    {v['name']:44s} E {v['E']:5.2f}  k_ax {v['k_ax']:6.1f}  k_umf {v['k_umf']:6.1f} N/mm  "
              f"tors {v['k_tors']/1e3:5.0f}  kipp {v['k_tilt']/1e3:5.0f} N*m/rad  w {v['w']:.3f} mm")


if __name__ == "__main__":
    print("Daempfer E_Z:", {k: round(v, 3) for k, v in damper().items()})
    print("Daempfer E_XY:", {k: round(v, 3) for k, v in damper(K["tpu68_e_xy"]).items()})
    print("Haut:", {k: round(v, 3) for k, v in skin().items()})
    print("Ader:", {k: round(v, 3) for k, v in vein_vacuum().items()})

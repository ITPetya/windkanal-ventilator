"""Schwingungsentkopplung (Rev. 3, Nachtrag): Steifigkeiten von Kupplung und
Daempferfuessen, Starrkoerper-Eigenfrequenzen des Ventilators auf seinen
Fuessen, statische Lasten, Unterdruckfestigkeit des Faltenbalgs, Stufen
der Kanalwand. Ergebnisse im Bericht Abschnitt 16 und im Pruefskript.

Modell
------
- Der Ventilator samt Staender, Kupplungsring B, halbem Balg und halbem Band
  ist ein Starrkoerper (6 Freiheitsgrade). Masse, Schwerpunkt und
  Traegheitstensor kommen aus den CAD-Volumen x Dichte (Motor auf 196 g
  skaliert, Containment-Blech als Stahlrohr).
- Kanal und Boden sind starr (Kanal auf eigenem Staender).
- Federn:
  * 4 TPU-Ringfuesse: Steifigkeit je Richtung aus einem 3D-Stabwerk
    (Euler-Bernoulli, 60 Elemente je Ring, Platten oben/unten starr und
    nicht verdrehbar angebunden).
  * Faltenbalg als Kragbalken zwischen Ring A (Kanal) und Ring B
    (Ventilator); Ersatzsteifigkeiten nach EJMA (U-Falte, C_f = 1) - die
    45-Grad-V-Falte ist weicher, die Werte sind also eine obere Schaetzung.
    Schubsteifigkeit der Faltenflanken (Scheibe) und Torsion (Schub der
    Schalen, integriert ueber 1/r^3) exakt fuer duenne Schalen.
  * Gummiband als duenne Zylinderschale ueber den freien Spalt.
- TPU 95A: E = 26 MPa (ANNAHME, quasistatisch) und x1,7 als obere
  Abschaetzung der dynamischen Steifigkeit. Gummi: E = 1,5 MPa.
"""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import numpy as np
from params import parameters as P

K = P.COUPLING
KA = P.COUPLING_AX
ST = P.STAND
FT = P.FOOT
G_ACC = 9.81
F_ROT = P.N_RPM_DESIGN / 60.0          # Hz, Drehfrequenz
F_TARGET = 30.0                         # Hz, Vorgabe (Faktor >= 3 zur Drehfrequenz)


# ---------------------------------------------------------------------------
# Daempferfuss: 3D-Stabwerk
# ---------------------------------------------------------------------------

def _beam_k(xi, xj, E, G, A, Iy, Iz, J, ref):
    """12x12 Steifigkeitsmatrix eines 3D-Balkens im globalen System.
    Lokale z-Achse ~ ref (senkrecht zur Balkenachse)."""
    d = np.asarray(xj, float) - np.asarray(xi, float)
    L = np.linalg.norm(d)
    ex = d / L
    ez = np.asarray(ref, float) - np.dot(ref, ex) * ex
    ez /= np.linalg.norm(ez)
    ey = np.cross(ez, ex)
    k = np.zeros((12, 12))
    a = E * A / L
    t = G * J / L
    k[0, 0] = k[6, 6] = a; k[0, 6] = k[6, 0] = -a
    k[3, 3] = k[9, 9] = t; k[3, 9] = k[9, 3] = -t
    # Biegung in der lokalen x-y-Ebene (um z): Iz
    c1, c2, c3, c4 = 12 * E * Iz / L**3, 6 * E * Iz / L**2, 4 * E * Iz / L, 2 * E * Iz / L
    for (i, j, v) in [(1, 1, c1), (1, 5, c2), (1, 7, -c1), (1, 11, c2), (5, 5, c3), (5, 7, -c2),
                      (5, 11, c4), (7, 7, c1), (7, 11, -c2), (11, 11, c3)]:
        k[i, j] = k[j, i] = v
    # Biegung in der lokalen x-z-Ebene (um y): Iy
    c1, c2, c3, c4 = 12 * E * Iy / L**3, 6 * E * Iy / L**2, 4 * E * Iy / L, 2 * E * Iy / L
    for (i, j, v) in [(2, 2, c1), (2, 4, -c2), (2, 8, -c1), (2, 10, -c2), (4, 4, c3), (4, 8, c2),
                      (4, 10, c4), (8, 8, c1), (8, 10, c2), (10, 10, c3)]:
        k[i, j] = k[j, i] = v
    R = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for b in range(4):
        T[3 * b:3 * b + 3, 3 * b:3 * b + 3] = R
    return T.T @ k @ T


def foot_stiffness(e_mpa=None, n=60):
    """Steifigkeit eines Ringfusses [N/mm] in x (Ringachse, quer),
    y (vertikal) und z (axial, in Ringebene). Ring in der y-z-Ebene."""
    E = e_mpa if e_mpa is not None else K["tpu_e_mpa"]
    G = E / (2 * (1 + K["tpu_nu"]))
    R, t, b = FT["r_mid"], FT["t"], FT["b"]
    A = b * t
    I_in = b * t**3 / 12.0            # Biegung in der Ringebene (um x)
    I_out = t * b**3 / 12.0           # Biegung aus der Ebene
    J = b * t**3 / 3.0 * (1 - 0.63 * t / b)
    pa = math.radians(FT["pad_arc_deg"])
    # Knoten: 0 = Platte oben (Master), 1 = Platte unten (fest), dann Ring
    nodes = [np.array([0, R, 0.0]), np.array([0, -R, 0.0])]
    sides = []
    for sgn in (+1, -1):
        ids = []
        for i in range(n + 1):
            phi = pa + (math.pi - 2 * pa) * i / n
            nodes.append(np.array([0.0, R * math.cos(phi), sgn * R * math.sin(phi)]))
            ids.append(len(nodes) - 1)
        sides.append(ids)
    ndof = 6 * len(nodes)
    Kg = np.zeros((ndof, ndof))

    def add(i, j, E_, G_, A_, Iy, Iz, J_):
        # lokale z = globale x (Ringachse): Iy -> Biegung aus der Ebene, Iz -> in der Ebene
        ke = _beam_k(nodes[i], nodes[j], E_, G_, A_, Iy, Iz, J_, ref=[1.0, 0, 0])
        idx = list(range(6 * i, 6 * i + 6)) + list(range(6 * j, 6 * j + 6))
        Kg[np.ix_(idx, idx)] += ke

    for ids in sides:
        for a_, b_ in zip(ids[:-1], ids[1:]):
            add(a_, b_, E, G, A, I_out, I_in, J)
        rig = 1e4
        add(0, ids[0], E * rig, G * rig, A, I_out, I_in, J)      # starre Anbindung Platte
        add(ids[-1], 1, E * rig, G * rig, A, I_out, I_in, J)
    fixed = list(range(6, 12)) + [3, 4, 5]        # Platte unten fest, Platte oben nicht verdrehbar
    free = [d for d in range(ndof) if d not in fixed]
    Kf = Kg[np.ix_(free, free)]
    res = {}
    for name, d in (("x", 0), ("y", 1), ("z", 2)):
        f = np.zeros(ndof); f[d] = 1.0
        u = np.linalg.solve(Kf, f[free])
        res[name] = 1.0 / u[free.index(d)]
    return res


# ---------------------------------------------------------------------------
# Kupplung
# ---------------------------------------------------------------------------

def bellows_props(e_mpa=None):
    E = e_mpa if e_mpa is not None else K["tpu_e_mpa"]
    G = E / (2 * (1 + K["tpu_nu"]))
    t, h, n = K["bellows_t"], K["bellows_h"], K["bellows_n"]
    a, b = KA["r_valley_m"], KA["r_peak_m"]
    Dm = a + b
    f_iu = 1.7 * Dm * E * t**3 / h**3              # N/mm je Falte (EJMA, U-Form)
    k_ax = f_iu / n
    k_th = f_iu * Dm**2 / (8.0 * n)                 # N*mm/rad
    k_s_leg = math.pi * (a + b) / 2.0 * t * (E + G) / h
    k_s = k_s_leg / (2 * n)
    leg = math.sqrt(2.0) * 0.5 * (1 / a**2 - 1 / b**2)
    tr = math.sqrt(2.0) * 0.5 * (1 / KA["r_cuff_m"]**2 - 1 / a**2)
    C = 2 * n * leg + 2 * tr
    k_t = 2 * math.pi * G * t / C                   # N*mm/rad
    L = KA["bellows_active"]
    return dict(L=L, EA=k_ax * L, EI=k_th * L, GAs=k_s * L, GJ=k_t * L,
                k_ax=k_ax, k_th=k_th, k_s=k_s, k_t=k_t, Dm=Dm,
                k_lat_guided=1.0 / (L**3 / (12 * k_th * L) + 1 / k_s))


def band_props():
    E = K["band_e_mpa"]
    G = E / 3.0
    R = K["r_band"] + K["band_t"] / 2.0
    t, L = K["band_t"], K["gap"]
    return dict(L=L, EA=E * 2 * math.pi * R * t, EI=E * math.pi * R**3 * t,
                GAs=G * math.pi * R * t, GJ=G * 2 * math.pi * R**3 * t,
                k_ax=E * 2 * math.pi * R * t / L, k_t=G * 2 * math.pi * R**3 * t / L)


def cantilever_end_k(p):
    """6x6-Steifigkeit am freien Ende (Achse z) eines am anderen Ende
    eingespannten Balkens: Reihenfolge ux, uy, uz, rx, ry, rz."""
    L, EI, GAs = p["L"], p["EI"], p["GAs"]
    fl = np.array([[L**3 / (3 * EI) + L / GAs, L**2 / (2 * EI)],
                   [L**2 / (2 * EI), L / EI]])
    kb = np.linalg.inv(fl)
    Ke = np.zeros((6, 6))
    Ke[np.ix_([0, 4], [0, 4])] = kb                         # ux mit ry (+)
    kb2 = kb.copy(); kb2[0, 1] = kb2[1, 0] = -kb[0, 1]
    Ke[np.ix_([1, 3], [1, 3])] = kb2                        # uy mit rx (-)
    Ke[2, 2] = p["EA"] / L
    Ke[5, 5] = p["GJ"] / L
    return Ke


def _skew(r):
    return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])


def to_body(Ke, point, cg):
    """Feder am Punkt 'point' auf die Starrkoerper-Freiheitsgrade im
    Schwerpunkt transformieren (u_p = u + theta x r)."""
    r = np.asarray(point, float) - np.asarray(cg, float)
    T = np.eye(6)
    T[0:3, 3:6] = -_skew(r)
    return T.T @ Ke @ T


# ---------------------------------------------------------------------------
# Lage der Federn
# ---------------------------------------------------------------------------

def foot_points():
    y_c = ST["lug_y"] - ST["plate_t"] - FT["height"] / 2.0
    zc = ST["foot_z_center"]
    d = ST["foot_span_half"]
    return [(sx * ST["foot_x"], y_c, zc + sz * d) for sx in (-1, 1) for sz in (-1, 1)]


def floor_y():
    return ST["lug_y"] - ST["plate_t"] - FT["height"]


# ---------------------------------------------------------------------------
# Masse des abgestuetzten Ventilators aus dem CAD
# ---------------------------------------------------------------------------

DENS = {k: v["density_kg_m3"] for k, v in P.MATERIALS.items()}


def mass_properties(parts, placed):
    """Masse [kg], Schwerpunkt [mm], Traegheitstensor um den Schwerpunkt
    [kg*mm^2] aller am Ventilator haengenden Teile."""
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    items = []
    motor_vol = 0.0
    for p in parts:
        if p.get("duct_side"):
            continue
        frac = p.get("mass_fraction", 1.0)
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(placed[p["key"]].val().wrapped, props)
        vol = props.Mass()
        c = props.CentreOfMass()
        m = props.MatrixOfInertia()
        I = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
        if p["material"] == "KAUFTEIL":
            motor_vol += vol
            rho = None
        else:
            rho = DENS[p["material"]] * 1e-9
        items.append([p["key"], vol, np.array([c.X(), c.Y(), c.Z()]), I, rho, frac])
    rho_motor = P.MOTOR["gewicht_g"] * 1e-3 / motor_vol
    mt, mom = 0.0, np.zeros(3)
    for it in items:
        if it[4] is None:
            it[4] = rho_motor
        mm = it[1] * it[4] * it[5]
        mt += mm
        mom += mm * it[2]
    cg = mom / mt
    It = np.zeros((3, 3))
    for key, vol, c, I, rho, frac in items:
        mm = vol * rho * frac
        d = c - cg
        It += I * rho * frac + mm * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
    return mt, cg, It, items


# ---------------------------------------------------------------------------
# Eigenfrequenzen
# ---------------------------------------------------------------------------

def modal(mt, cg, It, e_mpa):
    kf = foot_stiffness(e_mpa)
    Kb = np.zeros((6, 6))
    for pt in foot_points():
        Ke = np.zeros((6, 6))
        if FT.get("axis", "x") == "z":      # Ringachse laengs: quer weich, axial steifer
            Ke[0, 0], Ke[1, 1], Ke[2, 2] = kf["z"], kf["y"], kf["x"]
        else:
            Ke[0, 0], Ke[1, 1], Ke[2, 2] = kf["x"], kf["y"], kf["z"]
        Kb += to_body(Ke, pt, cg)
    bel = bellows_props(e_mpa)
    z_bel_end = KA["bellows_start"] + K["cuff_len"] + bel["L"]
    Kb += to_body(cantilever_end_k(bel), (0, 0, z_bel_end), cg)
    bd = band_props()
    Kb += to_body(cantilever_end_k(bd), (0, 0, KA["gap_end"]), cg)
    # SI: Translation N/mm -> N/m (x1e3), Kopplung N/rad bzw. N bleibt,
    # Rotation N*mm/rad -> N*m/rad (x1e-3); Traegheit kg*mm^2 -> kg*m^2.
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
    names = []
    lbl = ["x quer", "y vertikal", "z axial", "Nicken um x", "Gieren um y", "Rollen um z (Achse)"]
    for i in range(6):
        v = vec[:, i] * np.array([1, 1, 1, 0.1, 0.1, 0.1])  # 0,1 rad ~ 100 mm Hebel
        names.append(lbl[int(np.argmax(np.abs(v)))])
    return dict(f=f, names=names, Kb=Kb, feet=kf, bellows=bel, band=bd)


def static(mt, cg, Kb):
    """Statische Verschiebung unter Gewicht + Unterdruckzug (Balg) am
    Kupplungspunkt (Ring B). Rueckgabe in mm."""
    bel = bellows_props()
    f_vac = K["p_design_pa"] * 1e-6 * math.pi * bel["Dm"]**2 / 4.0     # N
    F = np.zeros(6)
    F[1] = -mt * G_ACC
    F[2] = -f_vac
    r = np.array([0, 0, KA["gap_end"]]) - cg
    F[3:6] += np.cross(r, np.array([0, 0, -f_vac]))
    u = np.linalg.solve(Kb, F)
    up = u[0:3] + np.cross(u[3:6], r)
    return dict(f_vac=f_vac, u_coupling=up, u_cg=u)


def steps():
    """Kanalwand-Stufen in Stroemungsrichtung: nominal und Grenzen mit
    Exzentrizitaet/Toleranz step_tol."""
    seq = [("Diffusor -> Ring A", K["r_diffusor"], K["r_ring_a"]),
           ("Ring A -> Band", K["r_ring_a"], K["r_band"]),
           ("Band -> Ring B", K["r_band"], K["r_ring_b"]),
           ("Ring B -> Einlauf", K["r_ring_b"], K["r_einlauf_entry"])]
    return [dict(name=n, nom=b - a, lo=b - a - K["step_tol"], hi=b - a + K["step_tol"])
            for n, a, b in seq]


def vacuum():
    """Faltenbalg unter Unterdruck: Ringbeulen der gewellten Schale (Falten
    als Ringsteifen) und Durchbiegung der Flanken."""
    E, t, h = K["tpu_e_mpa"], K["bellows_t"], K["bellows_h"]
    I_c = t * math.sqrt(2.0) * h**2 / 12.0                     # mm^4/mm
    R = (KA["r_valley_m"] + KA["r_peak_m"]) / 2.0
    p_cr = 3 * E * I_c / R**3 * 1e6                             # Pa
    D = E * t**3 / (12 * (1 - K["tpu_nu"]**2))
    l = h * math.sqrt(2.0)
    w = K["p_design_pa"] * 1e-6 * l**4 / (384 * D)              # beidseitig eingespannt
    return dict(p_cr=p_cr, sf=p_cr / K["p_design_pa"], w_flank=w)


def nachweis(parts=None, placed=None):
    if parts is None:
        from scripts import assembly as asm_mod
        _, info = asm_mod.main()
        parts = info["parts"]
        placed = {p["key"]: asm_mod.place(p["raw_shape"], p["z"], rot_z=p["rot_z"]) for p in parts}
    mt, cg, It, items = mass_properties(parts, placed)
    nom = modal(mt, cg, It, K["tpu_e_mpa"])
    up = modal(mt, cg, It, K["tpu_e_mpa"] * K["tpu_e_dyn_factor"])
    st = static(mt, cg, nom["Kb"])
    kf = nom["feet"]
    w_foot = mt * G_ACC / 4.0
    pts = foot_points()
    # Lastverteilung vorn/hinten (Hebel um den Schwerpunkt)
    zf = [p[2] for p in pts]
    share_front = (max(zf) - cg[2]) / (max(zf) - min(zf))
    return dict(m=mt, cg=cg, I=It, nom=nom, up=up, static=st, steps=steps(), vac=vacuum(),
                foot_sag=w_foot / kf["y"], share_front=share_front, floor_y=floor_y(),
                items=items)


def report(r):
    print(f"  Abgestuetzte Masse {r['m']:.2f} kg, Schwerpunkt x={r['cg'][0]:.1f} "
          f"y={r['cg'][1]:.1f} z={r['cg'][2]:.1f} mm")
    fk = r["nom"]["feet"]
    print(f"  Daempferfuss (je): k_x {fk['x']:.1f}, k_y {fk['y']:.1f}, k_z {fk['z']:.1f} N/mm; "
          f"Einfederung {r['foot_sag']:.2f} mm; Lastanteil vorn {r['share_front']*100:.0f} %")
    b = r["nom"]["bellows"]
    print(f"  Faltenbalg: k_ax {b['k_ax']:.2f} N/mm, k_lat {b['k_lat_guided']:.1f} N/mm, "
          f"k_kipp {b['k_th']/1e3:.1f} N*m/rad, k_tors {b['k_t']/1e3:.0f} N*m/rad")
    bd = r["nom"]["band"]
    print(f"  Gummiband: k_ax {bd['k_ax']:.1f} N/mm, k_tors {bd['k_t']/1e3:.0f} N*m/rad")
    print(f"  Eigenfrequenzen (E_TPU {K['tpu_e_mpa']:.0f} MPa / obere Abschaetzung "
          f"{K['tpu_e_mpa']*K['tpu_e_dyn_factor']:.0f} MPa), Drehfrequenz {F_ROT:.1f} Hz:")
    for f1, f2, n in zip(r["nom"]["f"], r["up"]["f"], r["nom"]["names"]):
        print(f"    {n:22s} {f1:6.1f} Hz   {f2:6.1f} Hz   Faktor {F_ROT/f1:4.1f} / {F_ROT/f2:4.1f}")
    s = r["static"]
    print(f"  Unterdruckzug {s['f_vac']:.1f} N; statische Verschiebung Kupplung "
          f"(Gewicht + Zug, ohne Ausrichten): x {s['u_coupling'][0]:.2f} y {s['u_coupling'][1]:.2f} "
          f"z {s['u_coupling'][2]:.2f} mm")
    v = r["vac"]
    print(f"  Balg 300 Pa: Beuldruck {v['p_cr']:.0f} Pa (SF {v['sf']:.1f}), Flankendurchbiegung "
          f"{v['w_flank']:.2f} mm")
    for x in r["steps"]:
        print(f"  Stufe {x['name']:20s} {x['nom']:+.2f} mm (Toleranzband {x['lo']:+.2f} .. {x['hi']:+.2f})")


if __name__ == "__main__":
    print("Daempferfuss:", {k: round(v, 2) for k, v in foot_stiffness().items()})
    print("Balg:", {k: round(v, 2) for k, v in bellows_props().items()})
    print("Band:", {k: round(v, 2) for k, v in band_props().items()})
    report(nachweis())

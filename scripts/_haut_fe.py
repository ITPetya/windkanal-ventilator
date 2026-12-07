"""Kupplung Rev. 4: ebenes FE-Modell der Gummihaut mit den 68D-Adern.

Die Haut (Naturkautschuk) ist zwischen den Sitzen der beiden Aderkronen
frei gespannt und auf den Adern verklebt. Abgewickelt ist sie ein
Rechteck u (Umfang, periodisch) x z (axial, 0 = Sitzende Krone A, L =
Sitzende Krone B). Modelliert wird ein Sektor mit je einer Ader von A und
von B (periodische Raender):

- Haut: Scheibe, ebener Spannungszustand, bilineare Elemente.
- Adern: ebene Balken (Biegung in der Hautebene um die radiale Achse,
  Laengsdehnung), knotengleich mit der Haut verbunden (verklebt). Die
  Ader ist schmal (Breite in Umfangsrichtung) und hoch (radial): in der
  Ebene biegeweich, radial steif - sie haelt den Unterdruck, laesst die
  Haut aber in der Ebene nachgeben.
- Wurzel jeder Ader starr an ihrer Krone (eingespannt).

Ergebnisse: Steifigkeit axial und in Umfangsrichtung (Torsion =
k_umfang * R^2, quer = k_umfang / 2, Kippen = k_axial * R^2 / 2),
Durchbiegung unter Unterdruck (vorgespannte Membran mit Ringsteifigkeit
als Bettung, Adern und Sitze als feste Linien), kleinster Abstand der
Adern von A zu denen von B.
"""
import math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl


def vein_polylines(P, L, k):
    """Adern eines Sektors (u, z). Ader A wurzelt bei z = 0 (u = 0), Ader B
    bei z = L (u = P/2). Stamm axial, dann Gabelung in zwei Aeste unter
    k['branch_deg'] (<= 45 Grad zur Achse: stuetzfrei druckbar), die nach
    k['twig_frac'] des Astes nochmals einen kurzen Seitenzweig abgeben."""
    zf, ct = k["trunk_len"], k["tip_clear"]
    reach = L - ct
    a = math.radians(k["branch_deg"])
    lines_a = [[(0.0, 0.0), (0.0, zf)]]
    for s in (-1, 1):
        dz = reach - zf
        tip = (s * dz * math.tan(a), reach)
        lines_a.append([(0.0, zf), tip])
        if not k.get("twig_frac"):
            continue
        # Seitenzweig: von 'twig_frac' des Astes axial weiter
        fz = zf + k["twig_frac"] * dz
        fu = s * (fz - zf) * math.tan(a)
        lines_a.append([(fu, fz), (fu, reach)])
    lines_b = [[(P / 2.0 - u, L - z) for (u, z) in ln] for ln in lines_a]
    return lines_a, lines_b


def _densify(line, h):
    out = [line[0]]
    for (u0, z0), (u1, z1) in zip(line[:-1], line[1:]):
        n = max(1, int(math.ceil(math.hypot(u1 - u0, z1 - z0) / h)))
        out += [(u0 + (u1 - u0) * i / n, z0 + (z1 - z0) * i / n) for i in range(1, n + 1)]
    return out


def _seg_dist(pu, pz, a, b):
    au, az = a
    bu, bz = b
    du, dz = bu - au, bz - az
    L2 = du * du + dz * dz
    t = np.clip(((pu - au) * du + (pz - az) * dz) / max(L2, 1e-12), 0, 1)
    return np.hypot(pu - (au + t * du), pz - (az + t * dz))


def _q4(E, nu, t, hu, hz):
    D = E / (1 - nu * nu) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    g = 1 / math.sqrt(3)
    ke = np.zeros((8, 8))
    xy = np.array([[0, 0], [hu, 0], [hu, hz], [0, hz]])
    for xi in (-g, g):
        for et in (-g, g):
            dN = 0.25 * np.array([[-(1 - et), (1 - et), (1 + et), -(1 + et)],
                                  [-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]])
            J = dN @ xy
            dNx = np.linalg.solve(J, dN)
            B = np.zeros((3, 8))
            B[0, 0::2] = dNx[0]
            B[1, 1::2] = dNx[1]
            B[2, 0::2] = dNx[1]
            B[2, 1::2] = dNx[0]
            ke += B.T @ D @ B * np.linalg.det(J) * t
    return ke


def _frame2d(p, q, EA, EI):
    du, dz = q[0] - p[0], q[1] - p[1]
    L = math.hypot(du, dz)
    c, s = du / L, dz / L
    k = np.zeros((6, 6))
    a = EA / L
    b1, b2, b3, b4 = 12 * EI / L**3, 6 * EI / L**2, 4 * EI / L, 2 * EI / L
    k[np.ix_([0, 3], [0, 3])] = [[a, -a], [-a, a]]
    k[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = [[b1, b2, -b1, b2], [b2, b3, -b2, b4],
                                             [-b1, -b2, b1, -b2], [b2, b4, -b2, b3]]
    T = np.zeros((6, 6))
    r = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    T[:3, :3] = r
    T[3:, 3:] = r
    return T.T @ k @ T


def solve(R, N, L, k, skin_t, skin_e, skin_nu, vein_e, h=0.33,
          p=None, T_hoop=None, T_ax=None, bonded=True):
    """Steifigkeiten [N/mm] der ganzen Haut (N Sektoren) und Unterdruck-
    Durchbiegung [mm]. k: Adergeometrie (trunk_len, tip_clear, branch_deg,
    twig_frac, w, h). bonded=False: Adern nicht mit der Haut verbunden -
    sie tragen weder zur Steifigkeit bei noch stuetzen sie die Haut (bei
    Unterdruck hebt die Haut nach innen von ihnen ab)."""
    P = 2 * math.pi * R / N
    nu_ = int(round(P / h))
    nz = int(round(L / h))
    hu, hz = P / nu_, L / nz
    nn = nu_ * (nz + 1)

    def nid(i, j):
        return (i % nu_) * (nz + 1) + j

    U, Z = np.meshgrid(np.arange(nu_) * hu, np.arange(nz + 1) * hz, indexing="ij")
    la, lb = vein_polylines(P, L, k)
    vw = k["w"]

    def mindist(lines):
        segs = []
        for ln in lines:
            for a, b in zip(ln[:-1], ln[1:]):
                for sh in (-P, 0.0, P):
                    segs.append(((a[0] + sh, a[1]), (b[0] + sh, b[1])))
        return np.min([_seg_dist(U, Z, a, b) for a, b in segs], axis=0), segs

    dA, segsA = mindist(la)
    dB, segsB = mindist(lb)
    # kleinster lichter Abstand zwischen Adern A und B (Kante zu Kante)
    gap_ab = float(np.min(np.where(dA <= vw / 2, dB, 1e9)) - vw / 2)

    # --- Scheibe + Balken ---
    ke = _q4(skin_e, skin_nu, skin_t, hu, hz)
    rows, cols, vals = [], [], []
    for i in range(nu_):
        for j in range(nz):
            ns = [nid(i, j), nid(i + 1, j), nid(i + 1, j + 1), nid(i, j + 1)]
            dofs = [d for n in ns for d in (2 * n, 2 * n + 1)]
            for a_ in range(8):
                for b_ in range(8):
                    rows.append(dofs[a_]); cols.append(dofs[b_]); vals.append(ke[a_, b_])
    # Adernknoten = naechster Hautknoten (verklebt); Drehfreiheitsgrad extra
    rot = {}
    EA = vein_e * k["w"] * k["h"]
    EI = vein_e * k["h"] * k["w"] ** 3 / 12.0
    roots = {"A": [], "B": []}
    for side, lines in ((("A", la), ("B", lb)) if bonded else ()):
        for ln in lines:
            pts = _densify(ln, h)
            ids = []
            for (u, z) in pts:
                i = int(round((u % P) / hu)) % nu_
                j = min(nz, max(0, int(round(z / hz))))
                if not ids or ids[-1] != nid(i, j):
                    ids.append(nid(i, j))
            if (side == "A" and ln[0][1] == 0.0) or (side == "B" and ln[0][1] == L):
                roots[side].append(ids[0])
            for n in ids:
                if n not in rot:
                    rot[n] = 2 * nn + len(rot)
            for n0, n1 in zip(ids[:-1], ids[1:]):
                p0 = (U.ravel()[n0], Z.ravel()[n0])
                p1 = (U.ravel()[n1], Z.ravel()[n1])
                if abs(p1[0] - p0[0]) > P / 2:          # ueber den periodischen Rand
                    p1 = (p1[0] - math.copysign(P, p1[0] - p0[0]), p1[1])
                kb = _frame2d(p0, p1, EA, EI)
                dofs = [2 * n0, 2 * n0 + 1, rot[n0], 2 * n1, 2 * n1 + 1, rot[n1]]
                for a_ in range(6):
                    for b_ in range(6):
                        rows.append(dofs[a_]); cols.append(dofs[b_]); vals.append(kb[a_, b_])
    ndof = 2 * nn + len(rot)
    K = sp.csr_matrix((vals, (rows, cols)), shape=(ndof, ndof))
    zr = Z.ravel()
    edgeA = np.where(zr < 1e-9)[0]
    edgeB = np.where(zr > L - 1e-9)[0]
    res = dict(P=P, gap_ab=gap_ab)
    for name, comp in (("k_ax", 1), ("k_umf", 0)):
        u = np.zeros(ndof)
        fixed = np.zeros(ndof, bool)
        Bset = list(edgeB) + roots["B"]
        for n in list(edgeA) + roots["A"]:
            fixed[2 * n] = fixed[2 * n + 1] = True
            if n in rot:
                fixed[rot[n]] = True
        for n in Bset:
            fixed[2 * n] = fixed[2 * n + 1] = True
            u[2 * n + comp] = 1.0
            if n in rot:
                fixed[rot[n]] = True
        free = ~fixed
        rhs = -K[free][:, fixed] @ u[fixed]
        u[free] = spl.spsolve(K[free][:, free].tocsc(), rhs)
        F = K @ u
        res[name] = float(sum(F[2 * n + comp] for n in set(Bset))) * N
    # --- Unterdruck: vorgespannte Membran + Ringbettung, Adern/Sitze fest ---
    if p is not None:
        kf = skin_e * skin_t / R**2
        rows, cols, vals = [], [], []
        f = np.zeros(nn)
        for i in range(nu_):
            for j in range(nz + 1):
                n = nid(i, j)
                diag = kf * hu * hz
                f[n] = p * hu * hz
                for (di, dj, T, hh) in ((1, 0, T_hoop, hu), (-1, 0, T_hoop, hu),
                                        (0, 1, T_ax, hz), (0, -1, T_ax, hz)):
                    jj = j + dj
                    if jj < 0 or jj > nz:
                        continue
                    c = T / hh**2 * hu * hz
                    diag += c
                    rows.append(n); cols.append(nid(i + di, jj)); vals.append(-c)
                rows.append(n); cols.append(n); vals.append(diag)
        Kw = sp.csr_matrix((vals, (rows, cols)), shape=(nn, nn))
        on_vein = ((dA <= vw / 2) | (dB <= vw / 2)) if bonded else np.zeros_like(Z, bool)
        fix = (on_vein | (Z < 1e-9) | (Z > L - 1e-9)).ravel()
        free = ~fix
        w = np.zeros(nn)
        w[free] = spl.spsolve(Kw[free][:, free].tocsc(), f[free])
        res["w_max"] = float(w.max())
        # groesster freier Hautfleck (Durchmesser des groessten Inkreises)
        res["span_max"] = float(2 * np.max(np.minimum(np.minimum(dA, dB) - vw / 2,
                                                      np.minimum(Z, L - Z)))) if bonded else L
        res["hoop_reserve"] = T_hoop / (p * R)      # Vorspannung / Ringdruck aus Unterdruck
    return res

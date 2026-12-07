"""Kupplung: Faltenbalg aus TPU 95A (FDM auf dem P2S, stehend, ohne Stuetzen).

Zwei Manschetten (Ø160 innen mit 0,2 mm Uebermass, 1,6 mm Wand, 10 mm lang)
werden mit Schlauchschellen auf die Zapfen der Kupplungsringe geklemmt
(TPU haelt keine Gewindeeinsaetze). Dazwischen V-Falten unter 45 Grad
(stuetzfrei druckbar), Wand 0,8 mm, Faltenhoehe 15 mm, 3 Falten; auf den
Kaemmen aussen dreieckige Stuetzringe gegen Einbeulen/Flattern unter
Unterdruck. Der Faltengrund hat 2 mm Abstand zum Zapfen. Steifigkeiten und
Unterdrucknachweis: scripts/schwingung.py, Bericht Abschnitt 16.

Lokale Koordinaten: z = 0 Manschettenende an Ring A (Diffusorseite),
Achse z. Der Balg ist symmetrisch, die Einbaurichtung beliebig.
"""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts._geom_utils import revolve_profile, add_base_chamfer, export_part, find_part, \
    part_filename_stem

K = P.COUPLING
KA = P.COUPLING_AX


def mid_line():
    """Mittellinie der Faltenwand (r, z) zwischen den Manschetten."""
    z = K["cuff_len"]
    r = KA["r_cuff_m"]
    pts = [(r, z - 1.0), (r, z)]
    z += KA["transition"]
    r = KA["r_valley_m"]
    pts.append((r, z))
    for _ in range(K["bellows_n"]):
        z += K["bellows_h"]; pts.append((KA["r_peak_m"], z))
        z += K["bellows_h"]; pts.append((KA["r_valley_m"], z))
    z += KA["transition"]
    pts.append((KA["r_cuff_m"], z))
    pts.append((KA["r_cuff_m"], z + 1.0))
    return pts


def offset_polyline(pts, d):
    """Parallele im Abstand d (links positiv) mit Gehrung an den Ecken."""
    def nrm(a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz)
        return (-dz / L, dx / L)
    out = []
    for i, p in enumerate(pts):
        if i == 0:
            n = nrm(pts[0], pts[1]); out.append((p[0] + d * n[0], p[1] + d * n[1])); continue
        if i == len(pts) - 1:
            n = nrm(pts[-2], pts[-1]); out.append((p[0] + d * n[0], p[1] + d * n[1])); continue
        n1, n2 = nrm(pts[i - 1], p), nrm(p, pts[i + 1])
        bx, bz = n1[0] + n2[0], n1[1] + n2[1]
        Lb = math.hypot(bx, bz)
        bx, bz = bx / Lb, bz / Lb
        cos_half = bx * n1[0] + bz * n1[1]
        out.append((p[0] + d / cos_half * bx, p[1] + d / cos_half * bz))
    return out


def build():
    """Eine einzige geschlossene (r, z)-Kontur: Manschette - Falten -
    Manschette, Stuetzringe als 45-Grad-Fortsetzung der unteren Flanke
    ueber jeden Kamm hinaus (stuetzfrei)."""
    t = K["bellows_t"]
    ml = mid_line()
    sgn = 1.0 if offset_polyline(ml, 1.0)[2][0] > ml[2][0] else -1.0
    outer = offset_polyline(ml, sgn * t / 2.0)[1:-1]
    inner = offset_polyline(ml, -sgn * t / 2.0)[1:-1]
    r_i = K["spigot_od"] / 2.0 - K["cuff_interference"]
    r_o = r_i + K["cuff_t"]
    L = KA["bellows_len"]
    c = K["cuff_len"]
    rh = K["rib_h"]
    out2 = []
    for (r, z) in outer:
        out2.append((r, z))
        if abs(r - max(p[0] for p in outer)) < 1e-6:          # Kamm
            out2 += [(r + rh, z + rh), (r - 3 * rh, z + 3 * rh)]
    pts = ([(r_i, 0.0), (r_i, c)] + [p for p in inner] + [(r_i, L - c), (r_i, L),
           (r_o, L), (r_o, L - c)] + list(reversed(out2)) + [(r_o, c), (r_o, 0.0)])
    return add_base_chamfer(revolve_profile(pts), P.PRINT_FDM["base_chamfer"])


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Kupplung_Faltenbalg BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}, Volumen {solid.val().Volume()/1000:.1f} cm3")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Kupplung_Faltenbalg")))

"""Reine Profilgeometrie (ohne CAD-Abhaengigkeit), genutzt von der
Parameterdatei (Fussabdruck der Schaufel auf der Nabe) und von den
Bauteilskripten (Loft der Schaufelschnitte).

Koordinaten eines Schaufelschnitts auf dem Zylinder Radius r, abgewickelt:
    s = r * phi   (Umfangsrichtung, positiv = mathematisch positiv um +Z)
    z             (Achsrichtung, Stroemung in +Z)
Winkel werden von der Achse (+z) zur Umfangsrichtung (+s) gemessen und
sind vorzeichenbehaftet. kappa1 = Metallwinkel Vorderkante, kappa2 =
Metallwinkel Hinterkante.

Profil: Kreisbogen-Skelettlinie (Tangentenwinkel linear ueber der
Bogenlaenge von kappa1 nach kappa2) mit NACA-4-Ziffern-Dickenverteilung
(runde Nase), auf eine endliche Hinterkantendicke t_te modifiziert
(druckbar: SLS-Mindestwand bzw. zwei FDM-Bahnen).
"""
import math


def _cosine_spacing(n):
    return [0.5 * (1.0 - math.cos(math.pi * i / n)) for i in range(n + 1)]


def naca_half_thickness(x, t_over_c, t_te_rel):
    """Halbe Dicke (bezogen auf die Sehne) an der Stelle x in [0, 1]."""
    yt = 5.0 * t_over_c * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
                           + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    te_naca = 5.0 * t_over_c * 0.0021
    return yt + x * (t_te_rel / 2.0 - te_naca)


def camber_line(chord, kappa1_deg, kappa2_deg, n=80):
    """Kreisbogen-Skelettlinie von der Vorderkante (0, 0) aus. Liefert
    Punkte (s, z) und Tangentenwinkel, skaliert auf Sehnenlaenge chord."""
    k1, k2 = math.radians(kappa1_deg), math.radians(kappa2_deg)
    ts = _cosine_spacing(n)
    # Bogen mit Laenge 1 integrieren (Simpson auf feinem Gitter)
    fine = 2000
    pts = [(0.0, 0.0)]
    s = z = 0.0
    for i in range(fine):
        t0, t1 = i / fine, (i + 1) / fine
        km = k1 + (k2 - k1) * 0.5 * (t0 + t1)
        s += math.sin(km) / fine
        z += math.cos(km) / fine
        pts.append((s, z))
    scale = chord / math.hypot(pts[-1][0], pts[-1][1])
    out = []
    for t in ts:
        idx = t * fine
        i0 = min(int(idx), fine - 1)
        f = idx - i0
        ps = pts[i0][0] + f * (pts[i0 + 1][0] - pts[i0][0])
        pz = pts[i0][1] + f * (pts[i0 + 1][1] - pts[i0][1])
        ang = k1 + (k2 - k1) * t
        out.append((ps * scale, pz * scale, ang, t))
    return out


def section_2d(chord, kappa1_deg, kappa2_deg, t_over_c, t_te, n=60):
    """Geschlossener Profilschnitt (s, z), nicht gestapelt.

    Rueckgabe (upper, lower): je eine Punktliste von der Hinterkante ueber
    die Vorderkante ... genauer: 'contour' = Saugseite TE->LE gefolgt von
    Druckseite LE->TE (ohne doppelte LE), sodass ein einziger Spline durch
    die runde Nase laufen kann; die Hinterkante wird mit einer Geraden
    geschlossen.
    """
    cl = camber_line(chord, kappa1_deg, kappa2_deg, n)
    side_a, side_b = [], []
    for s, z, ang, x in cl:
        # Abstand entlang der Sehne ~ Bogenparameter (Kreisbogen, kleiner Fehler)
        h = naca_half_thickness(x, t_over_c, t_te / chord) * chord
        ns, nz = math.cos(ang), -math.sin(ang)     # Normale zur Skelettlinie
        side_a.append((s + h * ns, z + h * nz))
        side_b.append((s - h * ns, z - h * nz))
    contour = list(reversed(side_a)) + side_b[1:]
    return contour


def polygon_centroid(pts):
    a = cx = cy = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    a *= 0.5
    return cx / (6 * a), cy / (6 * a), abs(a)


def stacked_section(chord, kappa1_deg, kappa2_deg, t_over_c, t_te, n=60):
    """Profilschnitt, im Flaechenschwerpunkt gestapelt (Schwerpunkt bei s=0,
    z=0) - minimiert Fliehkraft-Biegemomente in der Schaufel."""
    c = section_2d(chord, kappa1_deg, kappa2_deg, t_over_c, t_te, n)
    sx, sz, _ = polygon_centroid(c)
    return [(p[0] - sx, p[1] - sz) for p in c]

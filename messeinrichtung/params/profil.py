# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Profilgeometrie der Messeinrichtung: parametrisches Beispielprofil und
Einlesen gemessener Koordinatendateien.

Nur Standardbibliothek. Alle Längen in mm, wenn eine Profiltiefe übergeben
wird, sonst dimensionslos in Einheiten der Profiltiefe.

Das **parametrische Beispielprofil** ist ein NACA-Vierziffernprofil. Grund:
seine Gleichung ist vollständig veröffentlicht und nachrechenbar
(Jacobs, Ward, Pinkerton, NACA Report 460, 1933; Abbott/von Doenhoff,
*Theory of Wing Sections*, Anhang I), es braucht also keine
Koordinatentabelle, die wir nicht belegen können. Das Startprofil des
Optimierers (NASA SC(2)-0712) kommt dagegen als Koordinatendatei aus
NASA TP-2969 und wird mit lade_dat() eingelesen (ANNAHME 21).
"""

import math


def naca4_dicke(x, tc, geschlossen=True):
    """Halbe Dicke des NACA-Vierziffernprofils an der Stelle x (0 bis 1).
    Der letzte Koeffizient ist -0,1015 für die offene und -0,1036 für die
    geschlossene Hinterkante (Abbott/von Doenhoff, Anhang I)."""
    a4 = -0.1036 if geschlossen else -0.1015
    return 5.0 * tc * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
                       + 0.2843 * x ** 3 + a4 * x ** 4)


def naca4_woelbung(x, m, p):
    """Skelettlinie und ihre Steigung (m = max. Wölbung, p = ihre Lage)."""
    if m == 0.0:
        return 0.0, 0.0
    if x < p:
        y = m / p ** 2 * (2 * p * x - x ** 2)
        dy = 2 * m / p ** 2 * (p - x)
    else:
        y = m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x ** 2)
        dy = 2 * m / (1 - p) ** 2 * (p - x)
    return y, dy


def kontur(chord=40.0, tc=0.12, m=0.0, p=0.4, te=0.6, n=80):
    """Geschlossene Kontur in mm, von der Hinterkante über die Oberseite,
    um die Nase, über die Unterseite zurück zur Hinterkante.

    te ist die **Dicke der Hinterkante in mm** (ANNAHME 19: 0,6 mm ist die
    kleinste Kante, die mit 0,4-mm-Düse maßhaltig gedruckt wird). Sie wird
    als linear über die Tiefe anwachsende Zugabe aufgebracht, also ohne die
    Kontur vorn zu verändern.

    Die Punkte liegen in Kosinusteilung (dicht an der Nase), damit die
    Nasenkrümmung nicht abgeschnitten wird.
    """
    te_rel = te / chord
    pts_o, pts_u = [], []
    for i in range(n + 1):
        beta = math.pi * i / n
        x = 0.5 * (1.0 - math.cos(beta))          # 0 .. 1, Kosinusteilung
        yt = naca4_dicke(x, tc) + 0.5 * te_rel * x
        yc, dy = naca4_woelbung(x, m, p)
        th = math.atan(dy)
        xo = x - yt * math.sin(th)
        yo = yc + yt * math.cos(th)
        xu = x + yt * math.sin(th)
        yu = yc - yt * math.cos(th)
        pts_o.append((xo * chord, yo * chord))
        pts_u.append((xu * chord, yu * chord))
    # Hinterkante exakt auf x = chord legen (Kosinusteilung endet dort)
    kontur = list(reversed(pts_o)) + pts_u[1:]
    return kontur


def dickenmaxima(chord=40.0, tc=0.12, te=0.6, n=400):
    """(x, Dicke) der dicksten Stelle, für das Prüfskript."""
    bx, bd = 0.0, 0.0
    for i in range(1, n):
        x = i / n
        d = 2.0 * (naca4_dicke(x, tc) + 0.5 * te / chord * x)
        if d > bd:
            bx, bd = x, d
    return bx * chord, bd * chord


def lade_dat(pfad, chord=40.0):
    """Koordinatendatei einlesen (Selig-Format: eine Spalte x, eine y, von
    der Hinterkante über die Oberseite zur Nase und weiter zur Hinterkante;
    Kopfzeile wird übersprungen). Rückgabe wie kontur()."""
    pts = []
    for zeile in open(pfad, encoding="utf-8"):
        teile = zeile.split()
        if len(teile) != 2:
            continue
        try:
            x, y = float(teile[0]), float(teile[1])
        except ValueError:
            continue
        if x > 1.001 or x < -0.001:        # Lednicer-Kopfzeile mit Punktzahl
            continue
        pts.append((x * chord, y * chord))
    if len(pts) < 20:
        raise ValueError(f"{pfad}: zu wenige Punkte ({len(pts)})")
    return pts


def hinterkantendicke(pts):
    """Dicke der Hinterkante einer Kontur (Abstand erster zu letztem Punkt)."""
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    return math.hypot(x1 - x0, y1 - y0)


def flaeche(pts):
    """Querschnittsfläche (Gaußsche Trapezformel), für die Massenschätzung."""
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) / 2.0

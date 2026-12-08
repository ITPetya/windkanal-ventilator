"""Pruefregel erste Schicht (Rev. 5 Nachtrag): In Druckausrichtung muss
jeder Bereich, der in der ersten Schicht beginnt, mindestens
PRINT_FDM.min_bed_width breit aufliegen - keine Kanten oder Spitzen auf
dem Bett (Anlass: Gitter 09/32 standen mit der 45-Grad-Nase auf dem Bett,
Breite bei z = 0 war null).

Verfahren: Schnitt in halber Hoehe der ersten Schicht (z_min + h/2),
Rasterbild mit 0,04 mm Pixeln (Even-Odd-Regel), morphologisches Oeffnen
mit einer Kreisscheibe vom Durchmesser min_bed_width (Abstandstransformation).
Was beim Oeffnen verschwindet, ist schmaler als min_bed_width. Gemeldet
werden zusammenhaengende Restbereiche ueber AREA_MIN (einzelne spitze
Ecken in der Draufsicht und kurze Engstellen in einer grossen Flaeche
verlieren beim Oeffnen nur 1-2 mm²; eine Lamelle auf der Nase verliert
ihre ganze Laenge). Geprueft werden die ersten drei Schichten.
Die Breite wird in halber Schichthoehe gemessen, die 0,4-mm-Elefantenfuss-
Fase ist also schon abgezogen."""
import math

import numpy as np
from scipy import ndimage
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir

PX = 0.04          # mm, Rasterweite
AREA_MIN = 2.0     # mm², kleinere Reste: Eckenrundung oder kurze Engstelle
                   # innerhalb einer grossen Flaeche (z. B. Steg Dichtnut/Bohrung, < 2,5 mm lang)


def to_print_frame(shape, down):
    """Dreht das Bauteil so, dass die Richtung `down` (z. B. "-Y") nach -Z zeigt."""
    rot = {"-Z": ((1, 0, 0), 0.0), "+Z": ((1, 0, 0), 180.0),
           "-Y": ((1, 0, 0), 90.0), "+Y": ((1, 0, 0), -90.0),
           "-X": ((0, 1, 0), -90.0), "+X": ((0, 1, 0), 90.0)}[down]
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*rot[0]), rot[1])


def _segments(shape, z):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)))
    sec.Build()
    segs = []
    for e in cq.Shape.cast(sec.Shape()).Edges():
        n = max(2, int(math.ceil(e.Length() / 0.05)) + 1)
        pts = [e.positionAt(i / (n - 1)) for i in range(n)]
        segs += [(a.x, a.y, b.x, b.y) for a, b in zip(pts, pts[1:])]
    return np.array(segs)


def _raster(segs):
    x0, y0 = segs[:, [0, 2]].min() - 1.0, segs[:, [1, 3]].min() - 1.0
    x1, y1 = segs[:, [0, 2]].max() + 1.0, segs[:, [1, 3]].max() + 1.0
    nx, ny = int((x1 - x0) / PX) + 1, int((y1 - y0) / PX) + 1
    img = np.zeros((ny, nx), dtype=bool)
    ax, ay, bx, by = segs.T
    lo, hi = np.minimum(ay, by), np.maximum(ay, by)
    xs_grid = x0 + (np.arange(nx) + 0.5) * PX
    for j in range(ny):
        y = y0 + (j + 0.5) * PX
        m = (lo <= y) & (hi > y)
        if not m.any():
            continue
        t = (y - ay[m]) / (by[m] - ay[m])
        xc = np.sort(ax[m] + t * (bx[m] - ax[m]))
        cnt = np.searchsorted(xc, xs_grid)
        img[j] = (cnt % 2) == 1
    return img


def check(shape, down, h_layer, min_width, layers=3):
    """Prueft die ersten `layers` Schichten (Mitte jeder Schicht); ein Bereich,
    der dort beginnt oder schmaler wird, muss min_width breit sein. Rueckgabe
    der schlechtesten Schicht: dict(ok, worst_area, n_bad, width_min, area, z, where)."""
    s = to_print_frame(shape, down)
    z0 = s.BoundingBox().zmin
    res = [_check_z(s, z0 + (i + 0.5) * h_layer, min_width) for i in range(layers)]
    for i, r in enumerate(res):
        r["z"] = (i + 0.5) * h_layer
    bad = [r for r in res if not r["ok"]]
    return max(bad, key=lambda r: r["worst_area"]) if bad else res[0]


def _check_z(s, z, min_width):
    segs = _segments(s, z)
    if len(segs) == 0:
        return dict(ok=False, worst_area=float("inf"), n_bad=1, width_min=0.0, area=0.0)
    img = _raster(segs)
    r = min_width / 2.0 / PX
    inner = ndimage.distance_transform_edt(img)
    core = inner > r
    opened = ndimage.distance_transform_edt(~core) <= r
    thin = img & ~opened
    lab, n = ndimage.label(thin)
    areas = ndimage.sum(thin, lab, index=np.arange(1, n + 1)) * PX * PX if n else np.array([])
    bad = areas[areas > AREA_MIN]
    x0, y0 = segs[:, [0, 2]].min() - 1.0, segs[:, [1, 3]].min() - 1.0
    where = []
    for k in np.nonzero(areas > AREA_MIN)[0][:5]:
        jj, ii = np.nonzero(lab == k + 1)
        where.append((round(x0 + ii.mean() * PX, 1), round(y0 + jj.mean() * PX, 1), round(areas[k], 2)))
    # schmalste Stelle der Auflage (doppelter Innenabstand am Grat), nur zur Anzeige
    lab2, n2 = ndimage.label(img)
    wmin = min((2 * inner[lab2 == k].max() * PX for k in range(1, n2 + 1)), default=0.0)
    return dict(ok=len(bad) == 0, worst_area=float(bad.max()) if len(bad) else 0.0,
                n_bad=int(len(bad)), width_min=wmin, area=float(img.sum() * PX * PX),
                where=where)

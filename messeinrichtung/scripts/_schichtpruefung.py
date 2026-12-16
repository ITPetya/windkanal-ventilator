# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Schichtprüfung eines FDM-Teils in Drucklage (Bauplan Stufe 1).

Vier Prüfungen an der STL aus out/parts, nachdem das Teil in Drucklage
gedreht ist ("unten" = die Seite, die aufs Bett kommt):

1. **Eine Hülle.** Das Netz ist geschlossen (wasserdicht) und besteht
   aus genau einer zusammenhängenden Hülle. Zwei Hüllen heißen: zwei
   lose Körper oder ein eingeschlossener Hohlraum (dessen Innenfläche ist
   die zweite Hülle).
2. **Inseln.** Das Teil wird in Schichten geschnitten (Schnitt in
   Schichtmitte). Jede zusammenhängende Fläche einer Schicht muss die
   Schicht darunter überdecken oder in der ersten Schicht liegen; sonst
   beginnt sie frei in der Luft und braucht eine Stütze.
3. **Überhänge.** Unterseiten flacher als 45 Grad, die nicht auf dem
   Bett liegen, zu Fundstellen zusammengefasst. Bis SPAN_OK (8 mm)
   Spannweite gilt eine Fundstelle als Brücke ohne Stütze.
4. **Hohlräume.** Je Schicht die Luftflächen (Rahmen minus Material).
   Luftflächen benachbarter Schichten, die sich überdecken, gehören zum
   selben Luftraum. Ein Luftraum, der weder den Rahmen noch die erste
   oder letzte Schicht erreicht, ist ein geschlossener Hohlraum: der
   Slicer füllt ihn nicht, und er ist nach dem Druck nicht zu sehen.

Die Verfahren 2 und 3 folgen scripts/_insel.py auf dem Zweig main
(Turbine), damit beide Projektteile dieselben Maßstäbe anlegen.

Aufruf: python scripts/_schichtpruefung.py STL RICHTUNG [SCHICHT]
"""

import math
import pathlib
import sys

import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union

ANGLE = 45.0
TOL_DEG = 1.0
AREA_MIN = 0.5        # mm², kleinere Überhangflecken nicht melden
SPAN_OK = 8.0         # mm, bis hier Brücke ohne Stütze (PETG)
BED_Z = 0.45          # mm, Bett und 0,4-mm-Fase gegen Elefantenfuß
HOLE_FILL = 80.0      # mm², kleinere Löcher in einer Überhangfläche mit überbrückt
ISLAND_MIN = 0.3      # mm², kleinere Schnittflächen nicht als Insel melden
VOID_MIN = 0.5        # mm³, kleinere Hohlräume (Vernetzung) nicht melden

# Richtung, die aufs Bett kommt -> Drehung (Achse, Winkel)
ROT = {"-Z": ((1, 0, 0), 0.0), "+Z": ((1, 0, 0), 180.0), "-Y": ((1, 0, 0), 90.0),
       "+Y": ((1, 0, 0), -90.0), "-X": ((0, 1, 0), -90.0), "+X": ((0, 1, 0), 90.0)}


def drehung(unten):
    ax, ang = ROT[unten]
    return trimesh.transformations.rotation_matrix(math.radians(ang), ax)


def druckrahmen(mesh, unten):
    """Netz in Drucklage, Unterseite auf z = 0. Rückgabe: Netz, Matrix zurück."""
    m = drehung(unten)
    mm = mesh.copy()
    mm.apply_transform(m)
    t = trimesh.transformations.translation_matrix((0, 0, -mm.bounds[0][2]))
    mm.apply_transform(t)
    return mm, np.linalg.inv(t @ m)


def _zurueck(back, pts):
    pts = np.atleast_2d(pts)
    h = np.hstack([pts, np.ones((len(pts), 1))])
    return (back @ h.T).T[:, :3]


def huellen(mesh):
    teile = mesh.split(only_watertight=False)
    return dict(wasserdicht=bool(mesh.is_watertight), huellen=len(teile))


def _breite(tri_xy):
    from shapely.ops import polylabel
    tris = tri_xy.reshape(-1, 3, 2)
    a2 = ((tris[:, 1, 0] - tris[:, 0, 0]) * (tris[:, 2, 1] - tris[:, 0, 1])
          - (tris[:, 1, 1] - tris[:, 0, 1]) * (tris[:, 2, 0] - tris[:, 0, 0]))
    polys = [Polygon(t) for t, a in zip(tris, a2) if abs(a) > 1e-9]
    if not polys:
        return 0.0
    u = unary_union([q.buffer(2e-3) for q in polys])
    span = 0.0
    for g in getattr(u, "geoms", [u]):
        if g.area < 1e-6:
            continue
        g = Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area >= HOLE_FILL])
        c = polylabel(g, tolerance=0.02)
        d = [g.exterior.distance(c)] + [i.distance(c) for i in g.interiors]
        span = max(span, 2.0 * min(d))
    return span


def ueberhaenge(mm, back):
    n = mm.face_normals
    c = math.cos(math.radians(ANGLE - TOL_DEG))
    auf_bett = mm.triangles[:, :, 2].max(axis=1) < BED_Z
    flag = (n[:, 2] < -c) & ~auf_bett
    idx = np.nonzero(flag)[0]
    if len(idx) == 0:
        return []
    pos = -np.ones(len(n), dtype=int)
    pos[idx] = np.arange(len(idx))
    adj = mm.face_adjacency
    keep = flag[adj[:, 0]] & flag[adj[:, 1]]
    g = coo_matrix((np.ones(int(keep.sum())), (pos[adj[keep, 0]], pos[adj[keep, 1]])),
                   shape=(len(idx), len(idx)))
    ncomp, lab = connected_components(g, directed=False)
    areas = mm.area_faces
    out = []
    for k in range(ncomp):
        f = idx[lab == k]
        ar = float(areas[f].sum())
        if ar < AREA_MIN:
            continue
        span = _breite(mm.triangles[f][:, :, :2])
        ctr = (areas[f, None] * mm.triangles_center[f]).sum(axis=0) / ar
        z = mm.triangles[f][:, :, 2]
        out.append(dict(flaeche=round(ar, 1), z=round(float(z.min()), 1),
                        spannweite=round(span, 1),
                        lage=[round(float(v), 1) for v in _zurueck(back, ctr)[0]],
                        kritisch=bool(span > SPAN_OK + 0.05)))
    out.sort(key=lambda d: -d["flaeche"])
    return out


def _schicht(segs):
    """Materialflächen einer Schnittebene (Gerade-Ungerade-Regel)."""
    if len(segs) == 0:
        return Polygon()
    lines = [LineString(s_) for s_ in segs.round(6)]
    faces = list(polygonize(unary_union(lines)))
    ax, ay, bx, by = segs[:, 0, 0], segs[:, 0, 1], segs[:, 1, 0], segs[:, 1, 1]
    lo, hi = np.minimum(ay, by), np.maximum(ay, by)
    innen = []
    for f in faces:
        if f.area < 1e-6:
            continue
        q = f.representative_point()
        m = (lo <= q.y) & (hi > q.y)
        t = (q.y - ay[m]) / (by[m] - ay[m])
        xc = ax[m] + t * (bx[m] - ax[m])
        if int((xc > q.x).sum()) % 2 == 1:
            innen.append(f)
    return unary_union([f.buffer(1e-4) for f in innen]) if innen else Polygon()


def schichten(mm, h):
    hs = np.arange(0.5 * h, mm.bounds[1][2], h)
    lines, _, _ = trimesh.intersections.mesh_multiplane(
        mm, plane_origin=(0, 0, 0), plane_normal=(0, 0, 1), heights=hs)
    return hs, [_schicht(np.asarray(s)) for s in lines]


def _teile(g):
    return [x for x in getattr(g, "geoms", [g]) if not x.is_empty]


def inseln(hs, mat, back):
    out = []
    for i in range(1, len(hs)):
        unten = mat[i - 1]
        for p in _teile(mat[i]):
            if p.area < ISLAND_MIN:
                continue
            if unten.is_empty or p.intersection(unten).area < 1e-4:
                c = p.centroid
                lage = _zurueck(back, (c.x, c.y, hs[i]))[0]
                if out and abs(out[-1]["z_bis"] - hs[i]) < 1.5 * (hs[1] - hs[0]) \
                        and math.dist(out[-1]["lage"], lage) < 3.0:
                    out[-1]["z_bis"] = round(float(hs[i]), 2)
                    continue
                out.append(dict(z=round(float(hs[i]), 2), z_bis=round(float(hs[i]), 2),
                                flaeche=round(p.area, 1),
                                lage=[round(float(v), 1) for v in lage]))
    return out


def hohlraeume(hs, mat, mm, back):
    """Geschlossene Lufträume über alle Schichten (Union-Find)."""
    lo, hi = mm.bounds[0][:2] - 2.0, mm.bounds[1][:2] + 2.0
    rahmen = box(lo[0], lo[1], hi[0], hi[1])
    rand = rahmen.exterior
    luft = []                       # je Schicht: Liste von Polygonen
    for m in mat:
        luft.append([p for p in _teile(rahmen.difference(m)) if p.area > 1e-3])
    ids, start = [], 0
    for L in luft:
        ids.append(list(range(start, start + len(L))))
        start += len(L)
    eltern = list(range(start + 1))
    AUSSEN = start

    def finde(a):
        while eltern[a] != a:
            eltern[a] = eltern[eltern[a]]
            a = eltern[a]
        return a

    def verbinde(a, b):
        ra, rb = finde(a), finde(b)
        if ra != rb:
            eltern[ra] = rb

    n = len(luft)
    for i, L in enumerate(luft):
        for j, p in enumerate(L):
            if i == 0 or i == n - 1 or p.distance(rand) < 1e-6:
                verbinde(ids[i][j], AUSSEN)
        if i > 0:
            for j, p in enumerate(L):
                for k, q in enumerate(luft[i - 1]):
                    if p.intersects(q) and p.intersection(q).area > 1e-4:
                        verbinde(ids[i][j], ids[i - 1][k])
    h = hs[1] - hs[0] if len(hs) > 1 else 0.2
    gruppen = {}
    for i, L in enumerate(luft):
        for j, p in enumerate(L):
            r = finde(ids[i][j])
            if r == finde(AUSSEN):
                continue
            g = gruppen.setdefault(r, dict(volumen=0.0, z=[hs[i], hs[i]], pkt=None))
            g["volumen"] += p.area * h
            g["z"][1] = hs[i]
            if g["pkt"] is None:
                c = p.representative_point()
                g["pkt"] = _zurueck(back, (c.x, c.y, hs[i]))[0]
    out = []
    for g in gruppen.values():
        if g["volumen"] < VOID_MIN:
            continue
        out.append(dict(volumen=round(g["volumen"], 1),
                        z=[round(float(g["z"][0]), 2), round(float(g["z"][1]), 2)],
                        lage=[round(float(v), 1) for v in g["pkt"]]))
    return out


def pruefe_netz(mesh, unten, h=0.2):
    mm, back = druckrahmen(mesh, unten)
    hs, mat = schichten(mm, h)
    erg = dict(huellen(mesh))
    erg["inseln"] = inseln(hs, mat, back)
    erg["ueberhaenge"] = ueberhaenge(mm, back)
    erg["hohlraeume"] = hohlraeume(hs, mat, mm, back)
    erg["hoehe"] = round(float(mm.bounds[1][2]), 1)
    erg["schichten"] = len(hs)
    erg["kritisch"] = (len(erg["inseln"]) + len(erg["hohlraeume"])
                       + sum(1 for o in erg["ueberhaenge"] if o["kritisch"])
                       + (0 if erg["wasserdicht"] and erg["huellen"] == 1 else 1))
    return erg


def pruefe(stl, unten, h=0.2):
    return pruefe_netz(trimesh.load(str(stl), force="mesh"), unten, h)


def bericht(name, erg):
    z = [f"{name}: {erg['schichten']} Schichten, Höhe {erg['hoehe']} mm, "
         f"{'wasserdicht' if erg['wasserdicht'] else 'NICHT wasserdicht'}, "
         f"{erg['huellen']} Hülle(n), {len(erg['inseln'])} Inseln, "
         f"{len(erg['hohlraeume'])} Hohlräume, "
         f"{sum(1 for o in erg['ueberhaenge'] if o['kritisch'])} Überhänge über {SPAN_OK:.0f} mm"]
    for d in erg["inseln"]:
        z.append(f"    Insel ab z {d['z']} bis {d['z_bis']} mm, {d['flaeche']} mm2, bei {d['lage']}")
    for d in erg["hohlraeume"]:
        z.append(f"    Hohlraum {d['volumen']} mm3, z {d['z'][0]}..{d['z'][1]}, bei {d['lage']}")
    for d in erg["ueberhaenge"]:
        if d["kritisch"]:
            z.append(f"    Überhang {d['flaeche']} mm2, Spannweite {d['spannweite']} mm, "
                     f"ab z {d['z']}, bei {d['lage']}")
    return "\n".join(z)


if __name__ == "__main__":
    erg = pruefe(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.2)
    print(bericht(pathlib.Path(sys.argv[1]).name, erg))
    sys.exit(1 if erg["kritisch"] else 0)

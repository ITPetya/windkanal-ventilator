"""Rev. 11: Inselpruefung und Ueberhangpruefung in Druckausrichtung (FDM-Teile, STL aus out/parts).

1. Inseln: Das Teil wird in Druckausrichtung (P.PRINT_ORIENT, Richtung "unten" aufs Bett) in Schichten der Hoehe
   PRINT_FDM.first_layer_h geschnitten (Schnitt in Schichtmitte). Jede zusammenhaengende Flaeche einer Schicht muss
   die Schicht darunter beruehren (Ueberdeckung > 0) oder in der ersten Schicht liegen. Eine Flaeche ohne
   Ueberdeckung beginnt frei in der Luft (Insel): Stuetzen noetig.
2. Ueberhaenge: Dreiecke, deren Normale weniger als 45 Grad gegen die Senkrechte nach unten zeigt (Unterseite
   flacher als 45 Grad gegen die Waagerechte), und die nicht auf dem Bett liegen. Benachbarte Dreiecke werden zu
   Fundstellen zusammengefasst (Flaeche, Hoehe, Lage im Bauteil, Spannweite = kleinere Seite der Draufsicht).
   Toleranz 1 Grad (genau 45 Grad gilt als stuetzfrei).
   Einordnung: Spannweite <= SPAN_OK (Scheitel waagerechter Bohrungen und Nuten, kurze Bruecken) gilt als ohne
   Stuetzen druckbar; groessere Fundstellen werden als "Stuetze noetig" gemeldet.

Ergebnis je Teil: dict(inseln=[...], ueberhaenge=[...], kritisch=n). Die Lage wird in Bauteilkoordinaten
(Einbaulage des Einzelteils, wie im STEP) angegeben, die Hoehe in Druckausrichtung (ab Bett).
"""
import json
import hashlib
import math
import pathlib

import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "out" / "inselpruefung_cache.json"
ANGLE = 45.0
TOL_DEG = 1.0
AREA_MIN = 0.5        # mm², kleinere Ueberhangflecken (Vernetzung, Fasen-Ecken) nicht melden
SPAN_OK = 8.0         # mm, bis zu dieser Spannweite ohne Stuetzen (Scheitel waagerechter Bohrungen, Bruecke
                      # ueber Senkung/Schlitz; PETG ueberbrueckt 8 mm sicher)
BED_Z = 0.45          # mm, bis hier Bett und 0,4-mm-Elefantenfuss-Fase
HOLE_FILL = 80.0      # mm², kleinere Loecher in einer Ueberhangflaeche werden mit ueberbrueckt (Ø < 10 mm)
ISLAND_MIN = 0.3      # mm², kleinere Schnittflaechen (Spitzen, Vernetzung) nicht als Insel melden

ROT = {"-Z": ((1, 0, 0), 0.0), "+Z": ((1, 0, 0), 180.0), "-Y": ((1, 0, 0), 90.0), "+Y": ((1, 0, 0), -90.0),
       "-X": ((0, 1, 0), -90.0), "+X": ((0, 1, 0), 90.0)}


def print_frame(mesh, down):
    """Wie scripts/_erste_schicht.to_print_frame (Rotation), danach z ab 0. Rueckgabe: Netz, Matrix zurueck."""
    ax, ang = ROT[down]
    m = trimesh.transformations.rotation_matrix(math.radians(ang), ax)
    mm = mesh.copy()
    mm.apply_transform(m)
    dz = -mm.bounds[0][2]
    t = trimesh.transformations.translation_matrix((0, 0, dz))
    mm.apply_transform(t)
    back = np.linalg.inv(t @ m)
    return mm, back


def _to_part(back, pts):
    pts = np.atleast_2d(pts)
    h = np.hstack([pts, np.ones((len(pts), 1))])
    return (back @ h.T).T[:, :3]


def _breite(tri_xy):
    """Spannweite = Durchmesser des groessten Inkreises der Draufsicht (Ring der Breite w -> w, Kreisflaeche d -> d,
    Streifen -> Streifenbreite); Laenge = lange Seite des kleinsten gedrehten Rechtecks."""
    from shapely.ops import polylabel
    tris = tri_xy.reshape(-1, 3, 2)
    a2 = (tris[:, 1, 0] - tris[:, 0, 0]) * (tris[:, 2, 1] - tris[:, 0, 1]) - (tris[:, 1, 1] - tris[:, 0, 1]) * (tris[:, 2, 0] - tris[:, 0, 0])
    polys = [Polygon(t) for t, a in zip(tris, a2) if abs(a) > 1e-9]
    if not polys:
        return 0.0, 0.0
    u = unary_union([q.buffer(2e-3) for q in polys])
    span = 0.0
    for g in getattr(u, "geoms", [u]):
        if g.area < 1e-6:
            continue
        # kleine Loecher (Bohrung in einer Kopfauflage von unten) gehoeren zur Bruecke: fuellen
        g = Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area >= HOLE_FILL])
        c = polylabel(g, tolerance=0.02)
        span = max(span, 2.0 * g.exterior.distance(c) if not g.interiors else
                   2.0 * min([g.exterior.distance(c)] + [i.distance(c) for i in g.interiors]))
    r = u.minimum_rotated_rectangle
    if r.geom_type != "Polygon":
        return span, float(r.length)
    c = np.asarray(r.exterior.coords)
    return span, max(float(np.linalg.norm(c[1] - c[0])), float(np.linalg.norm(c[2] - c[1])))


def ueberhaenge(mm, back, h_layer):
    n = mm.face_normals
    c = math.cos(math.radians(ANGLE - TOL_DEG))   # Normale naeher als 44 Grad an -Z
    tri_z = mm.triangles[:, :, 2]
    on_bed = tri_z.max(axis=1) < BED_Z      # Bettflaeche und Elefantenfuss-Fase
    flag = (n[:, 2] < -c) & ~on_bed
    idx = np.nonzero(flag)[0]
    if len(idx) == 0:
        return []
    pos = -np.ones(len(n), dtype=int)
    pos[idx] = np.arange(len(idx))
    adj = mm.face_adjacency
    keep = flag[adj[:, 0]] & flag[adj[:, 1]]
    a = pos[adj[keep, 0]]
    b = pos[adj[keep, 1]]
    g = coo_matrix((np.ones(len(a)), (a, b)), shape=(len(idx), len(idx)))
    ncomp, lab = connected_components(g, directed=False)
    areas = mm.area_faces
    out = []
    for k in range(ncomp):
        f = idx[lab == k]
        ar = float(areas[f].sum())
        if ar < AREA_MIN:
            continue
        tri = mm.triangles[f].reshape(-1, 3)
        lo, hi = tri.min(axis=0), tri.max(axis=0)
        span, lang = _breite(mm.triangles[f][:, :, :2])
        ctr = (areas[f, None] * mm.triangles_center[f]).sum(axis=0) / ar
        ang = float(np.degrees(np.arccos(np.clip(-(areas[f] * n[f, 2]).sum() / ar, -1, 1))))
        out.append(dict(flaeche=round(ar, 1), z=[round(float(lo[2]), 1), round(float(hi[2]), 1)],
                        spannweite=round(span, 1), laenge=round(lang, 1),
                        neigung=round(90.0 - ang, 1),
                        lage=[round(float(v), 1) for v in _to_part(back, ctr)[0]],
                        kritisch=span > SPAN_OK + 0.05))
    out.sort(key=lambda d: -d["flaeche"])
    return out


def _layer_polys(segs):
    """Flaechen einer Schnittebene aus den Schnittsegmenten (N, 2, 2): shapely.polygonize liefert alle
    Teilflaechen; Material ist, was nach der Gerade-Ungerade-Regel innen liegt (Strahl in +x)."""
    if len(segs) == 0:
        return []
    lines = [LineString(s_) for s_ in segs.round(6)]
    faces = list(polygonize(unary_union(lines)))
    ax, ay, bx, by = segs[:, 0, 0], segs[:, 0, 1], segs[:, 1, 0], segs[:, 1, 1]
    lo, hi = np.minimum(ay, by), np.maximum(ay, by)
    out = []
    for f in faces:
        if f.area < 1e-6:
            continue
        q = f.representative_point()
        m = (lo <= q.y) & (hi > q.y)
        t = (q.y - ay[m]) / (by[m] - ay[m])
        xc = ax[m] + t * (bx[m] - ax[m])
        if int((xc > q.x).sum()) % 2 == 1:
            out.append(f)
    # angrenzende Teilflaechen (z. B. durch beruehrende Kanten getrennt) zu zusammenhaengenden Flaechen vereinen
    u = unary_union([f.buffer(1e-4) for f in out]) if out else Polygon()
    return [g for g in getattr(u, "geoms", [u]) if not g.is_empty]


def inseln(mm, back, h_layer):
    zmax = mm.bounds[1][2]
    hs = np.arange(0.5 * h_layer, zmax, h_layer)
    lines, _, _ = trimesh.intersections.mesh_multiplane(mm, plane_origin=(0, 0, 0), plane_normal=(0, 0, 1),
                                                         heights=hs)
    out = []
    prev = None
    for z, segs in zip(hs, lines):
        polys = _layer_polys(np.asarray(segs))
        if prev is not None:
            for p in polys:
                if p.area < ISLAND_MIN:
                    continue
                if prev.is_empty or p.intersection(prev).area < 1e-4:
                    c = p.centroid
                    out.append(dict(z=round(float(z), 2), flaeche=round(p.area, 1),
                                    lage=[round(float(v), 1) for v in _to_part(back, (c.x, c.y, z))[0]]))
        prev = unary_union(polys) if polys else Polygon()
    return out


def _merge_islands(isl, h_layer):
    """Aufeinanderfolgende Schichten derselben Insel nicht mehrfach melden (Abstand < 3 mm, naechste Schichten)."""
    out = []
    for d in isl:
        if any(abs(d["z"] - o["z_bis"]) <= 1.5 * h_layer + 1e-6 and
               math.dist(d["lage"], o["lage_letzte"]) < 3.0 for o in out):
            o = next(o for o in out if abs(d["z"] - o["z_bis"]) <= 1.5 * h_layer + 1e-6 and
                     math.dist(d["lage"], o["lage_letzte"]) < 3.0)
            o["z_bis"], o["lage_letzte"] = d["z"], d["lage"]
            continue
        out.append(dict(d, z_bis=d["z"], lage_letzte=d["lage"]))
    for o in out:
        o.pop("lage_letzte")
    return out


def pruefe(stl_path, down, h_layer=0.2):
    mesh = trimesh.load(str(stl_path), force="mesh")
    mm, back = print_frame(mesh, down)
    ov = ueberhaenge(mm, back, h_layer)
    isl = _merge_islands(inseln(mm, back, h_layer), h_layer)
    return dict(inseln=isl, ueberhaenge=ov, kritisch=len(isl) + sum(1 for o in ov if o["kritisch"]),
                hoehe=round(float(mm.bounds[1][2]), 1))


def pruefe_cached(stl_path, down, h_layer=0.2):
    stl_path = pathlib.Path(stl_path)
    key = hashlib.sha1(stl_path.read_bytes()).hexdigest()[:16] + f"|{down}|{h_layer}|{ANGLE}|{SPAN_OK}|v6"
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if cache.get(stl_path.name, {}).get("key") == key:
        return cache[stl_path.name]["res"]
    res = pruefe(stl_path, down, h_layer)
    cache[stl_path.name] = dict(key=key, res=res)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1))
    return res

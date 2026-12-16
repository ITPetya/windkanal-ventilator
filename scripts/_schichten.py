"""Rev. 11 (nach Platte 17): Schichtschnitt-Pruefung, Hohlraumsuche und Schnittbilder fuer alle Druckteile.

Die Inselpruefung (scripts/_insel.py) fand zwei Fehler von 06B nicht: eine fast waagerechte Strebenunterseite, die nur
an ihren Enden (Nabe und Mantel, 46 mm auseinander) getragen war - als Ueberhang 4 mm breit und damit als "kurze
Bruecke" eingeordnet -, und einen geschlossenen Hohlraum (keine Insel, keine Ueberhangflaeche gross genug).

1. Schichtschnitte (FDM, Druckausrichtung P.PRINT_ORIENT, alle 0,2 mm): Jede Kontur muss auf der Schicht darunter
   stehen. Neues Material ausserhalb der um 0,4 mm (eine Bahnbreite, mehr als 45 Grad bei 0,2 mm Schicht)
   erweiterten Schicht darunter ist eine Fundstelle. Massgebend ist der groesste Abstand eines Punkts der Fundstelle
   zur tragenden Schicht ("freie Weite"): Scheitel waagerechter Bohrungen oder kurze Bruecken bleiben klein, eine
   frei gespannte Strebe ergibt die halbe Spannweite. Kritisch: freie Weite > WEITE_OK.
2. Hohlraeume (alle Druckteile, STEP): ein Volumenkoerper mit mehr als einer Huelle hat einen geschlossenen
   Hohlraum (FDM: nicht druckbar ohne innere Stuetzen / Decke frei; SLS: eingeschlossenes Pulver). Mehr als ein
   Volumenkoerper wird ebenfalls gemeldet.
3. Schnittbilder: senkrechte Schnitte in Drucklage durch die Achse (bzw. Mitte) unter 0 und 90 Grad, fuer 06A/06B
   zusaetzlich durch die Kabelstrebe, als PNG nach out/schnitte/.

Fundstellen werden nur gemeldet; ob ein Teil geaendert wird, entscheidet der Pruefstatus (freigegebene und
gedruckte Teile nicht).
"""
import hashlib
import json
import math
import pathlib

import numpy as np
import shapely
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

from scripts import _insel as I

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "out" / "schichtpruefung_cache.json"
PNG_DIR = ROOT / "out" / "schnitte"
H_LAYER = 0.2
ZUWACHS = 0.4         # mm je Schicht (eine Bahnbreite)
AREA_MIN = 0.5        # mm², kleinere Zuwachsflecken (Vernetzung) nicht melden
WEITE_OK = 4.0        # mm freie Weite (= Bruecke 8 mm, wie SPAN_OK der Inselpruefung)
VERSION = "v1"


def _freie_weite(region, support):
    """Groesster Abstand eines Punkts der Region zur tragenden Schicht (Raster + Eckpunkte)."""
    minx, miny, maxx, maxy = region.bounds
    step = max(0.1, min(0.5, math.sqrt(region.area) / 30.0))
    xs = np.arange(minx + step / 2, maxx, step)
    ys = np.arange(miny + step / 2, maxy, step)
    gx, gy = np.meshgrid(xs, ys)
    pts = shapely.points(gx.ravel(), gy.ravel())
    inside = shapely.contains(region, pts)
    cand = list(pts[inside])
    for g in getattr(region, "geoms", [region]):
        cand += list(shapely.points(np.asarray(g.exterior.coords)))
        cand.append(g.representative_point())
    if support.is_empty:
        return float("inf")
    return float(np.max(shapely.distance(np.array(cand, dtype=object), support)))


def zuwachs(mm, back):
    zmax = mm.bounds[1][2]
    hs = np.arange(0.5 * H_LAYER, zmax, H_LAYER)
    lines, _, _ = trimesh.intersections.mesh_multiplane(mm, plane_origin=(0, 0, 0), plane_normal=(0, 0, 1),
                                                         heights=hs)
    out = []
    prev = None
    for z, segs in zip(hs, lines):
        polys = I._layer_polys(np.asarray(segs))
        cur = unary_union(polys) if polys else Polygon()
        if prev is not None and not cur.is_empty:
            new = cur.difference(prev.buffer(ZUWACHS, quad_segs=4))
            for g in getattr(new, "geoms", [new]):
                if g.is_empty or g.area < AREA_MIN or g.geom_type != "Polygon":
                    continue
                w = _freie_weite(g, prev)
                if w <= ZUWACHS + 0.05:
                    continue
                c = g.representative_point()
                out.append(dict(z=round(float(z), 2), flaeche=round(g.area, 1), weite=round(w, 1),
                                lage=[round(float(v), 1) for v in I._to_part(back, (c.x, c.y, z))[0]],
                                kritisch=w > WEITE_OK))
        prev = cur
    return _merge(out)


def _merge(fs):
    """Aufeinanderfolgende Schichten derselben Fundstelle zusammenfassen (Lage < 5 mm, naechste Schichten)."""
    out = []
    for d in fs:
        hit = next((o for o in out if abs(d["z"] - o["z_bis"]) <= 1.5 * H_LAYER + 1e-6
                    and math.dist(d["lage"], o["_l"]) < 5.0), None)
        if hit:
            hit["z_bis"], hit["_l"] = d["z"], d["lage"]
            hit["weite"] = max(hit["weite"], d["weite"])
            hit["flaeche"] = round(hit["flaeche"] + d["flaeche"], 1)
            hit["kritisch"] |= d["kritisch"]
            continue
        out.append(dict(d, z_bis=d["z"], _l=d["lage"]))
    for o in out:
        o.pop("_l")
    out.sort(key=lambda o: -o["weite"])
    return out


def huellen(step_path):
    """Volumenkoerper und Huellen aus der STEP-Datei; innere Huellen = geschlossene Hohlraeume (Volumen)."""
    import cadquery as cq
    wp = cq.importers.importStep(str(step_path))
    sol = wp.solids().vals()
    cav = []
    for s in sol:
        shells = s.Shells()
        if len(shells) <= 1:
            continue
        vols = []
        for sh in shells:
            try:
                vols.append(abs(cq.Solid.makeSolid(sh).Volume()))
            except Exception:                                  # noqa: BLE001 - nur Meldung
                vols.append(float("nan"))
        big = max(range(len(vols)), key=lambda k: vols[k] if vols[k] == vols[k] else -1)
        for k, (sh, v) in enumerate(zip(shells, vols)):
            if k == big:
                continue
            bb = sh.BoundingBox()
            cav.append(dict(volumen=round(v, 1), lage=[round(bb.center.x, 1), round(bb.center.y, 1), round(bb.center.z, 1)],
                            bbox=[round(bb.xmin, 1), round(bb.ymin, 1), round(bb.zmin, 1),
                                  round(bb.xmax, 1), round(bb.ymax, 1), round(bb.zmax, 1)]))
    return dict(koerper=len(sol), hohlraeume=cav)


def _schnitt2d(mm, c, ang_deg):
    """Senkrechter Schnitt in Drucklage durch c (x, y) unter ang (Grad): Polygone in (s, z)."""
    a = math.radians(ang_deg)
    d = np.array([math.cos(a), math.sin(a), 0.0])
    n = np.array([-math.sin(a), math.cos(a), 0.0])
    o = np.array([c[0], c[1], 0.0])
    segs = trimesh.intersections.mesh_plane(mm, plane_normal=n, plane_origin=o)
    if len(segs) == 0:
        return []
    rel = segs - o
    s2 = np.stack([rel @ d, rel[:, :, 2]], axis=-1)
    return I._layer_polys(s2)


def schnittbild(mm, back, name, png, winkel, fund, cav):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # Achse: Bauteil-Ursprung (Rotationsteile) wenn innerhalb der Huelle, sonst Mitte der Huelle
    fwd = np.linalg.inv(back)
    o = (fwd @ np.array([0, 0, 0, 1.0]))[:3]
    lo, hi = mm.bounds
    c = o[:2] if (lo[0] <= o[0] <= hi[0] and lo[1] <= o[1] <= hi[1]) else (lo[:2] + hi[:2]) / 2.0
    fig, axs = plt.subplots(1, len(winkel), figsize=(5.0 * len(winkel), 5.0))
    axs = np.atleast_1d(axs)
    for ax, (lab, ang) in zip(axs, winkel):
        # Winkel in Bauteilkoordinaten -> Drucklage
        v = fwd[:3, :3] @ np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0.0])
        a_p = math.degrees(math.atan2(v[1], v[0]))
        for p in _schnitt2d(mm, c, a_p):
            for g in getattr(p, "geoms", [p]):
                x, y = g.exterior.xy
                ax.fill(x, y, color="0.75", lw=0)
                ax.plot(x, y, color="0.2", lw=0.6)
                for r in g.interiors:
                    xi, yi = r.xy
                    ax.fill(xi, yi, color="white", lw=0)
                    ax.plot(xi, yi, color="0.2", lw=0.6)
        ax.set_aspect("equal")
        ax.set_title(f"{lab} ({ang:.1f} Grad)", fontsize=9)
        ax.set_xlabel("s [mm]")
        ax.set_ylabel("z Drucklage [mm]")
        ax.axhline(0.0, color="k", lw=1.0)
        ax.grid(True, lw=0.3)
    krit = sum(1 for f in fund if f["kritisch"])
    fig.suptitle(f"{name}: Schichtzuwachs > 0,4 mm/Schicht {len(fund)} (kritisch {krit}), Hohlraeume {len(cav)}",
                 fontsize=10)
    fig.tight_layout()
    png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png, dpi=90, metadata={"Software": None})
    plt.close(fig)


def pruefe(stl_path, step_path, down, name, winkel, fdm=True):
    """Ergebnis je Teil: zuwachs (FDM), hohlraeume/koerper (STEP), Schnittbild."""
    mesh = trimesh.load(str(stl_path), force="mesh")
    mm, back = I.print_frame(mesh, down or "-Z")
    fund = zuwachs(mm, back) if fdm else []
    h = huellen(step_path)
    png = PNG_DIR / f"{pathlib.Path(stl_path).stem}.png"
    schnittbild(mm, back, name, png, winkel, fund, h["hohlraeume"])
    return dict(zuwachs=fund, kritisch=sum(1 for f in fund if f["kritisch"]), hohlraeume=h["hohlraeume"],
                koerper=h["koerper"], png=png.name)


def pruefe_cached(stl_path, step_path, down, name, winkel, fdm=True):
    stl_path, step_path = pathlib.Path(stl_path), pathlib.Path(step_path)
    png = PNG_DIR / f"{stl_path.stem}.png"
    key = (hashlib.sha1(stl_path.read_bytes()).hexdigest()[:16] + f"|{down}|{winkel}|{fdm}|{ZUWACHS}|{WEITE_OK}|"
           + hashlib.sha1((pathlib.Path(__file__)).read_bytes()).hexdigest()[:8] + VERSION)
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if cache.get(stl_path.name, {}).get("key") == key and png.exists():
        return cache[stl_path.name]["res"]
    res = pruefe(stl_path, step_path, down, name, winkel, fdm)
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    cache[stl_path.name] = dict(key=key, res=res)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1))
    return res

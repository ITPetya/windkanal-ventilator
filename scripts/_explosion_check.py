"""Kollisionspruefung der gestaffelten Explosionsansicht mit echten Netzen.

- Netze: die Viewer-GLBs (web/assets/glb, Toleranz 0,03 mm), Ecken
  verschweisst, als geschlossene manifold3d-Koerper.
- Jedes Netz wird um SHRINK entlang der Eckennormalen nach innen versetzt:
  in Einbaulage anliegende Flaechen (verschieden tesselliert, Abweichung
  <= 0,03 mm) zaehlen so nicht als Durchdringung, echte Durchdringungen
  > 0,1 mm schon.
- Abtastung: je Stufe so fein, dass sich kein Teil zwischen zwei
  Stellungen um mehr als STEP_MM bewegt (Ease-Kurve beruecksichtigt), dazu
  Anfang und Ende jeder Stufe und N_UNIFORM gleichmaessige Stellungen.
- Je Stellung: Grobtest der Begrenzungsquader, dann exaktes Schnittvolumen
  (manifold3d) fuer jedes Paar, dessen Quader sich schneiden. Ein Paar mit
  unveraenderter Relativlage wird nicht erneut gerechnet.
- Rastverbindung Kabelkanal/Clip-Deckel: die Rasthaken federn beim
  Abziehen ueber den Wulst (gewollt). Fuer genau diese Paare ist ein
  Schnittvolumen bis zum Volumen der beiden Rasthaken zulaessig (V_SNAP);
  es wird getrennt ausgewiesen.
- Silikonmanschette (Rev. 7): wird beim Abziehen ueber die Wuelste von
  Stutzen und Muffe gestreift (Dehnung ca. 1,5 %). Zulaessig bis zum
  Volumen zweier Wulstringe (die Manschette ist breiter als der
  Wulstabstand).
- Bei 100 %: kleinster Abstand jedes Teils zu allen anderen (min_gap).
"""
import json
import pathlib
import numpy as np
import trimesh
import manifold3d as mf

from scripts import _explosion as EX

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHRINK = 0.05          # mm
V_TOL = 0.5            # mm^3, Schnittvolumen, ab dem ein Paar als Durchdringung gilt
N_UNIFORM = 120
STEP_MM = 1.0          # mm, groesster Weg eines Teils zwischen zwei Stellungen
FREE_MIN = 3.0         # mm, Mindestabstand jedes Teils bei 100 %


def _snap_volume():
    from params import parameters as P
    # 2 Haken je Deckel: Laenge x 0,8 mm x (Wulst 0,8 + Spiel 0,15)
    return 2 * P.DUCT["len"] * 0.8 * (0.8 + 0.15)


def _foot_snap_volume():
    """Widerhaken der Sockelfuesse: Ueberdeckung mit der Bohrung (Ringdreieck) x 3."""
    import math
    from params import parameters as P
    S = P.FOOT
    r_h, r0, r1, h = S["peg_d"] / 2 + 0.1, S["peg_d"] / 2 + 0.35, S["peg_d"] / 2 - 0.2, 1.6
    over = r0 - r_h
    hh = h * over / (r0 - r1)
    return 2 * 2 * math.pi * (r_h + over / 3) * over * hh / 2


def _latch_volume():
    """Rastzahn des Kastens gleitet beim Abziehen ueber den Nocken der Schiene."""
    from params import parameters as P
    bh, bl = P.FUSSPLATTE["bump"]
    return (P.FUSSPLATTE["rail_flat"] + 0.8) * (bh + 0.5) * (bl + 4.0)


def _cuff_volume():
    """Zwei Wulstringe (45-Grad-Flanken) auf dem groessten Radius (Muffe)."""
    import math
    from params import parameters as P
    h, w = P.AUSTRITTSDIFFUSOR["muffe_bead"]
    area = (w + max(w - 2 * h, 0.0)) / 2.0 * h
    return 2 * 2 * math.pi * (P.AUSTRITT["r_mu_o"] + h / 2.0) * area


def _is_cuff(a, b):
    return "00_manschette_austritt" in (a, b) and any(k.startswith(("34_", "35_")) for k in (a, b))


def _is_snap(a, b):
    na, nb = sorted((a, b))
    duct = (na.startswith("25_kabelkanal_") and nb.startswith("26_kabelkanal_deckel_")
            and na.rsplit("_", 1)[1] == nb.rsplit("_", 1)[1])
    foot = (nb.startswith("29_fuss_") and na.startswith(("21_fussplatte", "22_steuerkasten"))) or \
        (na.startswith("29_fuss_") and nb.startswith(("33_notaus_platte", "37_diffusorsattel", "38_diffusorsattel")))
    latch = (na, nb) in (("21_fussplatte", "22_steuerkasten"), ("22_steuerkasten", "33_notaus_platte"))
    return duct or foot or latch or _is_cuff(a, b)


def _snap_limit(a, b):
    if _is_cuff(a, b):
        return _cuff_volume()
    if "29_fuss_" in a + b:
        return _foot_snap_volume()
    if "22_steuerkasten" in a + b and ("21_fussplatte" in a + b or "33_notaus_platte" in a + b):
        return _latch_volume()
    return _snap_volume()


def load_meshes(manifest):
    out = {}
    for p in manifest["parts"]:
        m = trimesh.load(str(ROOT / "web" / p["file"]), force="mesh")
        m.merge_vertices()
        m.update_faces(m.unique_faces())
        m.remove_unreferenced_vertices()
        v = m.vertices - m.vertex_normals * SHRINK
        man = mf.Manifold(mf.Mesh(vert_properties=np.asarray(v, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))
        if man.status() != mf.Error.NoError:
            raise RuntimeError(f"{p['id']}: kein geschlossenes Netz ({man.status()})")
        out[p["id"]] = man
    return out


def samples(manifest):
    st = manifest["explosion"]["stages"]
    n = len(st)
    s = set(np.round(np.linspace(0.0, 1.0, N_UNIFORM + 1), 6))
    for k, stg in enumerate(st):
        travel = max(stg["s"], 6.0)                        # Rollen des Blechs: ca. 6 mm radial
        m = max(4, int(np.ceil(1.5 * travel / STEP_MM)))   # Ease: Hoechstgeschwindigkeit x1,5
        for i in range(m + 1):
            s.add(round((k + i / m) / n, 7))
    return sorted(s)


def _aabb(man, off, sc):
    lo, hi = np.array(man.bounding_box()[:3]), np.array(man.bounding_box()[3:])
    lo = lo * [sc, sc, 1] + off
    hi = hi * [sc, sc, 1] + off
    return np.minimum(lo, hi), np.maximum(lo, hi)


def run(manifest=None, verbose=True):
    if manifest is None:
        manifest = json.loads((ROOT / "web" / "assets" / "parts.json").read_text())
    meshes = load_meshes(manifest)
    segs = {p["id"]: p.get("explode_segments", []) for p in manifest["parts"]}
    keys = list(meshes)
    fs = samples(manifest)
    done = {}
    worst = []
    snap = {}
    v_snap = _snap_volume()
    n_bool = 0
    for f in fs:
        st = {k: EX.state(segs[k], f) for k in keys}
        boxes = {k: _aabb(meshes[k], *st[k]) for k in keys}
        for i, a in enumerate(keys):
            la, ha = boxes[a]
            for b in keys[i + 1:]:
                lb, hb = boxes[b]
                if np.any(la >= hb) or np.any(lb >= ha):
                    continue
                rel = (tuple(np.round(st[b][0] - st[a][0], 3)), round(st[a][1], 4), round(st[b][1], 4))
                if done.get((a, b)) == rel:
                    continue
                done[(a, b)] = rel
                ma = meshes[a].scale([st[a][1], st[a][1], 1.0]).translate(st[a][0].tolist())
                mb = meshes[b].scale([st[b][1], st[b][1], 1.0]).translate(st[b][0].tolist())
                v = (ma ^ mb).volume()
                n_bool += 1
                if _is_snap(a, b) and v <= _snap_limit(a, b):
                    snap[(a, b)] = max(snap.get((a, b), 0.0), v)
                elif v > V_TOL:
                    worst.append((v, f, a, b))
    # 100 %: jedes Teil frei
    st = {k: EX.state(segs[k], 1.0) for k in keys}
    placed = {k: meshes[k].scale([st[k][1], st[k][1], 1.0]).translate(st[k][0].tolist()) for k in keys}
    group = {p["id"]: p.get("group") or p["id"] for p in manifest["parts"]}
    gaps = {}
    for a in keys:
        # Gruppen (Motor: Glocke + Grundplatte) bleiben beisammen
        g = min(placed[a].min_gap(placed[b], FREE_MIN * 4) for b in keys if group[b] != group[a])
        gaps[a] = g + 2 * SHRINK
    worst.sort(reverse=True)
    res = dict(n_samples=len(fs), n_parts=len(keys), n_bool=n_bool, collisions=worst,
               snap_max=max(snap.values(), default=0.0), snap_allowed=v_snap, n_snap=len(snap),
               min_gap=min(gaps.values()), min_gap_part=min(gaps, key=gaps.get), gaps=gaps)
    if verbose:
        print(f"  Explosion: {len(fs)} Stellungen, {len(keys)} Teile, {n_bool} exakte Schnitttests")
        for v, f, a, b in worst[:15]:
            print(f"    DURCHDRINGUNG {v:8.1f} mm3 bei {f*100:5.1f} %: {a} / {b}")
        pairs = {}
        for v, f, a, b in worst:
            n, vm, f0, f1 = pairs.get((a, b), (0, 0.0, f, f))
            pairs[(a, b)] = (n + 1, max(vm, v), min(f0, f), max(f1, f))
        for (a, b), (n, vm, f0, f1) in sorted(pairs.items(), key=lambda kv: -kv[1][1]):
            print(f"    Paar {a} / {b}: {n} Stellungen, max {vm:.1f} mm3, {f0*100:.1f}-{f1*100:.1f} %")
        if snap:
            sl = {k: v for k, v in snap.items() if k in (("21_fussplatte", "22_steuerkasten"),
                                                           ("22_steuerkasten", "33_notaus_platte"))}
            sc = {k: v for k, v in snap.items() if _is_cuff(*k)}
            sd = {k: v for k, v in snap.items() if "29_" not in k[0] + k[1] and k not in sl and k not in sc}
            if sc:
                print(f"  Manschette (Silikon) ueber die Wuelste gestreift: {len(sc)} Paare "
                      f"(max {max(sc.values()):.0f} mm3 <= {_cuff_volume():.0f} mm3, zwei Wulstringe)")
            sf = {k: v for k, v in snap.items() if "29_" in k[0] + k[1]}
            if sd:
                print(f"  Rastverbindungen Kanal/Deckel: {len(sd)} Paare, Haken federn ueber den Wulst "
                      f"(max {max(sd.values()):.0f} mm3 <= {v_snap:.0f} mm3 Hakenvolumen)")
            if sl:
                print(f"  Rastarme Steuerkasten / Nocken Fussplatte und Not-Aus-Platte: Zahn federt beim Abziehen ueber den Nocken "
                      f"(max {max(sl.values()):.1f} mm3 <= {_latch_volume():.1f} mm3)")
            if sf:
                print(f"  Rastverbindungen Fuss/Boden: {len(sf)} Paare, Widerhaken federn aus den Hinterschnitten "
                      f"(max {max(sf.values()):.1f} mm3 <= {_foot_snap_volume():.1f} mm3 Hakenvolumen)")
        print(f"  Bei 100 %: kleinster Abstand {res['min_gap']:.1f} mm ({res['min_gap_part']})")
    return res


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    run()

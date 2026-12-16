"""Erzeugt die Zusatzdaten des Viewers fuer die Ansichten
"Alles / Windkanal / Messeinrichtung / Turbine".

Ergebnis (getrennt von export_viewer_assets.py, das nur web/assets/glb/
und parts.json schreibt und dort alte GLBs loescht):

  web/assets/systeme/glb/*.glb
  web/assets/systeme/systeme.json

Quellen:
  - Messeinrichtung: Baugruppe des Branches `messeinrichtung`
    (messeinrichtung/scripts/baugruppe.py, Teile und Kaufteile in
    Einbaulage). Pfad mit --mess angeben, Standard ../wk-mess/messeinrichtung
  - Windkanal: Handkonstruktion aus konstruktion-hand/<abschnitt>/*.stl,
    aber nur geschlossene Volumenkoerper (wasserdicht, Volumen > 0) in den
    Koordinaten des Ventilators (Kanalachse = z, y nach oben). Fehlt ein
    gueltiges Handteil, steht dort ein durchsichtiger PLATZHALTER mit den
    Konzeptmassen der Messeinrichtung (Konzept.md, Variante B).
  - Turbine: web/assets/parts.json und die GLBs des Ventilators (nur
    gelesen, fuer die Explosion der Gesamtansicht). Nach jedem
    generate_all.py dieses Skript erneut laufen lassen.

Varianten der Messstrecke (Feld "variant"): "messeinrichtung" (Module
101/102 mit Waage, Portal, Traverse) oder "versuchskammer" (durchsichtiger
Platzhalter, bis die Handzeichnung kommt). Fanggitter mit Klemmring 123
steht in beiden Varianten zwischen Messstrecke und Diffusor.

Explosion (Feld "explosion", gleiches Segmentformat wie parts.json:
{t0, t1, v} je Teil, Regler 0..1, Stufen gleich lang):
  - "mess": Messeinrichtung in umgekehrter Montagereihenfolge
    (messeinrichtung/docs/Montage.md, S12 -> S2); Wege mit dem
    Planer des Ventilators (scripts/_explosion.plan) aus den
    Begrenzungsquadern berechnet.
  - "kanal|<variante>": Kanalabschnitte entlang der Achse auseinander,
    die Messstrecke bleibt stehen.
  - "alle|<variante>": Kanalabschnitte und Turbine entlang der Achse
    auseinander (Abstand aus der Huelle der inneren Explosionen), dann die
    Messeinrichtung in sich, dann die Turbine in sich (Stufen aus
    parts.json).
Die Turbine allein nutzt weiter die Segmente aus parts.json.

Kinematik (Feld "kinematik") fuer die Polare im Tab Simulation: Drehachse
des Modells, Schnecke 1:20, Traverse.

Koordinaten: Die Messeinrichtung rechnet mit X Stroemung, Y quer, Z oben,
Ursprung Eintrittsflansch der Messstrecke. Umrechnung in den Viewer
(Ventilator: z Stroemung, y oben, x quer):  x = Y, y = Z, z = X + X0.
X0 so, dass der Diffusoraustritt auf dem Diffusorflansch des Ventilators
liegt (Aderkrone A, z = -50). Der Diffusor beginnt hinter dem Klemmring
der Fangsicherung (Montage.md S12: Ring zwischen Modul B und Diffusor).

Aufruf:  python scripts/export_viewer_systeme.py --mess ../wk-mess/messeinrichtung
"""
import argparse
import importlib
import importlib.util
import json
import math
import pathlib
import sys
import tempfile

import numpy as np
import trimesh

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load_explosion():
    """Planer des Ventilators per Dateipfad laden: die Pakete 'scripts' und
    'params' gehoeren in diesem Skript der Messeinrichtung."""
    spec = importlib.util.spec_from_file_location("vent_explosion", ROOT / "scripts" / "_explosion.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


EX = _load_explosion()

OUT = ROOT / "web" / "assets" / "systeme"
GLB = OUT / "glb"

SMOOTH_ANGLE_DEG = 30.0
TOL, ANG = 0.08, 0.25          # Vernetzung fuer das Handy (mm, rad)

L_DIFFUSOR = 236.1             # Konzept Variante B, 2theta = 9 Grad
Z_FLANSCH_VENTILATOR = -50.0   # Diffusorflansch an der Aderkrone A (16)
X_MS_ENDE = 280.0
GAP_AXIAL = 60.0               # mm, Luft zwischen den auseinandergezogenen Abschnitten

STYLE = {
    "PETG": ([0.55, 0.62, 0.68, 1.0], 0.05, 0.55),        # Messeinrichtung etwas blauer
    "PLA": ([0.90, 0.45, 0.15, 1.0], 0.0, 0.5),           # Profil und Lehren
    "KAUFTEIL": ([0.16, 0.17, 0.19, 1.0], 0.6, 0.4),
    "ALU": ([0.78, 0.80, 0.83, 1.0], 0.8, 0.3),
    "STAHL": ([0.70, 0.72, 0.75, 1.0], 0.9, 0.25),
    "PMMA": ([0.75, 0.90, 1.00, 0.25], 0.0, 0.05),
    "ELEKTRONIK": ([0.10, 0.45, 0.22, 1.0], 0.1, 0.6),
    "HAND": ([0.80, 0.74, 0.62, 1.0], 0.0, 0.6),          # Handkonstruktion
    "PLATZHALTER": ([0.45, 0.80, 0.95, 0.22], 0.0, 0.4),
}

KAUF_MAT = {201: "STAHL", 202: "STAHL", 203: "STAHL", 204: "ELEKTRONIK", 205: "ELEKTRONIK",
            206: "KAUFTEIL", 207: "ALU", 208: "PMMA", 209: "STAHL", 210: "STAHL", 211: "STAHL"}

# Reihenfolge der Kanalabschnitte in Stroemungsrichtung
SECTIONS = ["einlauf", "beruhigungskammer", "duese", "messstrecke", "fang", "diffusor", "turbine"]


def to_viewer(mesh, x0):
    """Messeinrichtung (X, Y, Z) -> Viewer (x, y, z) = (Y, Z, X + x0)."""
    m = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, x0], [0, 0, 0, 1]], float)
    mesh.apply_transform(m)
    return mesh


def write_glb(mesh, material, path):
    color, metal, rough = STYLE[material]
    mesh = trimesh.graph.smooth_shade(mesh, angle=np.radians(SMOOTH_ANGLE_DEG))
    mat = trimesh.visual.material.PBRMaterial(
        baseColorFactor=color, metallicFactor=metal, roughnessFactor=rough,
        alphaMode="BLEND" if color[3] < 1.0 else "OPAQUE", doubleSided=color[3] < 1.0)
    mesh.visual = trimesh.visual.TextureVisuals(material=mat)
    path.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(str(path), file_type="glb", include_normals=True)


def cq_to_mesh(shape):
    import cadquery as cq
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as tmp:
        p = pathlib.Path(tmp.name)
    try:
        cq.exporters.export(shape, str(p), tolerance=TOL, angularTolerance=ANG)
        return trimesh.load(str(p))
    finally:
        p.unlink(missing_ok=True)


def bbox(mesh):
    e = mesh.extents
    return dict(x=round(float(e[0]), 1), y=round(float(e[1]), 1), z=round(float(e[2]), 1))


# ---------------------------------------------------------------------------
# Platzhalter des Kanals (Konzeptmasse, Messeinrichtungs-Koordinaten)
# ---------------------------------------------------------------------------
def platzhalter(MP, x_diff0):
    import cadquery as cq
    t = 3.0

    def quadrat_rohr(x0, x1, a):
        aus = cq.Workplane("YZ").workplane(offset=x0).rect(a + 2 * t, a + 2 * t).extrude(x1 - x0)
        inn = cq.Workplane("YZ").workplane(offset=x0 - 1).rect(a, a).extrude(x1 - x0 + 2)
        return aus.cut(inn)

    def loft(stationen, innen):
        """stationen: [(x, art, groesse)], art 'q' Quadrat (Seite) oder 'k' Kreis (D)."""
        wp = cq.Workplane("YZ")
        x_alt = 0.0
        for i, (x, art, g) in enumerate(stationen):
            g = g + (0 if innen else 2 * t)
            wp = wp.workplane(offset=x - x_alt) if i else wp.workplane(offset=x)
            wp = wp.rect(g, g) if art == "q" else wp.circle(g / 2)
            x_alt = x
        return wp.loft(ruled=False)

    def schale(stationen):
        return loft(stationen, False).cut(loft([(s[0], s[1], s[2]) for s in stationen], True))

    out = {}
    kammer = MP.DUESE["inlet"]
    l_glocke, l_kammer, l_duese = 62.5, 200.0, MP.DUESE["length"]
    x_d0 = -l_duese
    x_k0 = x_d0 - l_kammer
    x_g0 = x_k0 - l_glocke
    out["einlauf"] = ("Einlaufglocke (Platzhalter)",
                      schale([(x_g0, "q", kammer + 2 * l_glocke), (x_g0 + l_glocke * 0.5, "q", kammer + 30), (x_k0, "q", kammer)]))
    out["beruhigungskammer"] = ("Beruhigungskammer (Platzhalter)", quadrat_rohr(x_k0, x_d0, kammer))
    kontur = MP.duese_kontur(9)
    out["duese"] = ("Duese (Platzhalter)", schale([(x_d0 + x, "q", 2 * h) for x, h in kontur]))
    out["diffusor"] = ("Diffusor (Platzhalter)",
                       schale([(x_diff0, "q", MP.MS["w"]), (x_diff0 + L_DIFFUSOR, "k", 150.0)]))
    return out


def versuchskammer(MP):
    """Durchsichtiger Platzhalter der Versuchskammer (Variante zur Messeinrichtung):
    Kasten 100 x 100 innen, Laenge und Flansche wie die Messstrecke, Klappe oben
    angedeutet. Messeinrichtungs-Koordinaten."""
    import cadquery as cq
    a, w, L = MP.MS["w"], MP.MS["wall"], MP.MS["length"]
    F = MP.MS_FLANGE
    aus = cq.Workplane("YZ").rect(a + 2 * w, a + 2 * w).extrude(L)
    inn = cq.Workplane("YZ").workplane(offset=-1).rect(a, a).extrude(L + 2)
    k = aus.cut(inn)
    for x in (0.0, L - F["thickness"]):
        fl = (cq.Workplane("YZ").workplane(offset=x).rect(F["outer"], F["outer"]).extrude(F["thickness"])
              .cut(cq.Workplane("YZ").workplane(offset=x - 1).rect(a, a).extrude(F["thickness"] + 2)))
        k = k.union(fl)
    # Klappe oben: Rahmen und Deckel mit Scharnierrolle angedeutet
    z_top = a / 2 + w
    lk, bk = L - 60.0, a - 10.0
    rahmen = (cq.Workplane("XY").workplane(offset=z_top).center(L / 2, 0).rect(lk + 12, bk + 12).extrude(3)
              .cut(cq.Workplane("XY").workplane(offset=z_top - 1).center(L / 2, 0).rect(lk, bk).extrude(5)))
    deckel = cq.Workplane("XY").workplane(offset=z_top + 3).center(L / 2, 0).rect(lk - 1, bk - 1).extrude(2)
    rolle = cq.Workplane("YZ").workplane(offset=30.0).center(-(bk / 2 + 6), z_top + 5).circle(3).extrude(L - 60)
    return k.union(rahmen).union(deckel).union(rolle)


def fang_dicke(FG):
    """Baulaenge der Fangsicherung hinter der Messstrecke und Lage des Gewebes ab ihrem Anfang.
    Bis Rev. 1 Klemmring 123 (ring_t, Gewebe mittig); ab Rev. 2 (10.12.) eigenes Zwischenteil:
    Rahmen 123 + Platte 126, Gewebe im Falz dazwischen."""
    if "ring_t" in FG:
        return FG["ring_t"], FG["ring_t"] / 2.0
    return FG["rahmen_t"] + FG["platte_t"], FG["rahmen_t"]


def fanggitter(MP, x_ring):
    """Stahldrahtgitter der Fangsicherung (Ø1,2, Masche 22) im Klemmring 123,
    als eigenes Teil. Messeinrichtungs-Koordinaten."""
    import cadquery as cq
    FG = MP.FANG
    d, m = FG["draht_d"], FG["masche"]
    half = MP.MS["w"] / 2 + 4.0
    xc = x_ring + fang_dicke(FG)[1]
    n = int(half // m)
    pos = [i * m for i in range(-n, n + 1)]
    g = None
    for p in pos:
        for wp in (cq.Workplane("XY").box(d, 2 * half, d).translate((xc, p, 0)),
                   cq.Workplane("XY").box(d, d, 2 * half).translate((xc, 0, p))):
            g = wp if g is None else g.union(wp)
    return g


# ---------------------------------------------------------------------------
def handteile():
    """Gueltige Handteile je Abschnitt: {abschnitt: [(name, mesh)]}"""
    out = {}
    base = ROOT / "konstruktion-hand"
    for d in sorted(base.glob("0*_*")):
        for f in sorted(d.glob("*.stl")):
            m = trimesh.load(str(f))
            if not isinstance(m, trimesh.Trimesh) or not m.is_watertight or m.volume <= 0:
                print(f"  Handteil uebersprungen (kein geschlossener Koerper): {f.relative_to(ROOT)}")
                continue
            out.setdefault(d.name.split("_", 1)[1], []).append((f.stem, m))
    return out


# ---------------------------------------------------------------------------
# Explosion
# ---------------------------------------------------------------------------
X, Y, Z = np.eye(3)


def mess_stages(ids, alles=False):
    """Umgekehrte Montagereihenfolge der Messeinrichtung (Montage.md S12 -> S2).
    Viewer: x quer (Fensterseite = -x), y oben, z Stroemung.
    Abweichung: das Portal-Querhaupt (S7) kommt vor dem Gehaeuse ab - das
    Gehaeuse steht unter dem Querhaupt und die Zugstaebe der Waage laufen
    durch den Deckel; anders kommt es nicht heraus. alles=True: ohne die
    Stufen, die in der Gesamtansicht schon die Kanalabschnitte erledigen
    (Fangsicherung, Modul B)."""
    def k(*pre):
        return [i for i in ids if i.startswith(pre)]
    back_up = np.array([0.0, 0.8, 0.6])
    st = [
        dict(name="Fangsicherung (S12)", keys=k("m123_", "m126_", "k_fanggitter"), dir=Z, s_force=160.0),
        dict(name="Traverse nach hinten oben (S11)", keys=k("m121_", "m209_", "m120_"), dir=back_up),
        dict(name="Portal-Querhaupt (S7, gibt das Gehaeuse frei)", keys=k("m117_"), dir=Y),
        dict(name="Gehaeusedeckel (S10)", keys=k("m112_"), dir=Y),
        dict(name="Gehaeuse-Oberschale (S10)", keys=k("m111_"), dir=Y),
        dict(name="Waage mit Zellen, Festrahmen und Antrieb (S9, S8, S6)",
             keys=k("m113_", "m114_", "m136_", "m118_", "m119_", "m206_", "m202_", "m210_", "m204_", "m205_", "m211_"),
             dir=Y),
        dict(name="Gehaeuse-Unterschale (S10)", keys=k("m110_"), dir=Y),
        dict(name="Portal: Streben und Profile (S7)", keys=k("m116_", "m207_"), dir=Y, s_force=270.0),
        dict(name="Portalfuesse (S7)", keys=k("m115_"), dir=-Y),
        dict(name="Fenster seitlich (S5)", keys=k("m104_", "m208_"), dir=-X),
        dict(name="Modellwelle und Labyrinthbuchse (S4)", keys=k("m201_", "m109_"), dir=Y),
        dict(name="Profil mit Endscheiben durch das Fenster (S4)",
             keys=k("m106_", "m107_", "m108_", "m203_"), dir=-X),
        dict(name="Fuesse Messstrecke (S3)", keys=k("m125_"), dir=-Y),
        dict(name="Modul B abziehen (S2)", keys=k("m102_"), dir=Z),
    ]
    if alles:
        st = [s for s in st if not s["name"].startswith(("Fangsicherung", "Modul B"))]
    return [s for s in st if s["keys"]]


def remap(segs, a, b):
    """Segmente eines Teilablaufs (Regler 0..1) in das Fenster [a, b] legen."""
    out = []
    for s in segs:
        q = dict(s)
        q["t0"] = round(a + s["t0"] * (b - a), 6)
        q["t1"] = round(a + s["t1"] * (b - a), 6)
        out.append(q)
    return out


def envelope_z(lohi, segs):
    """z-Huelle eines Teils ueber den ganzen Explosionsablauf (Extremwerte
    liegen an den Segmentgrenzen, dort ist die Ease-Kurve 0 oder 1)."""
    lo, hi = lohi
    ts = sorted({0.0, 1.0} | {s["t0"] for s in segs} | {s["t1"] for s in segs})
    zs = [EX.state(segs, t)[0][2] for t in ts]
    return lo[2] + min(zs), hi[2] + max(zs)


def axial_layout(blocks, anchor):
    """blocks: [(name, z_lo, z_hi)] in Stroemungsrichtung (Huelle inkl. innerer
    Explosion). Verschiebung je Block, Block 'anchor' bleibt stehen."""
    idx = [b[0] for b in blocks].index(anchor)
    shift = {anchor: 0.0}
    for i in range(idx + 1, len(blocks)):             # stromab
        prev = blocks[i - 1]
        need = prev[2] + shift[prev[0]] + GAP_AXIAL
        shift[blocks[i][0]] = max(0.0, need - blocks[i][1])
    for i in range(idx - 1, -1, -1):                  # stromauf
        nxt = blocks[i + 1]
        need = nxt[1] + shift[nxt[0]] - GAP_AXIAL
        shift[blocks[i][0]] = min(0.0, need - blocks[i][2])
    return shift


def turbine_data():
    """Turbinenteile aus parts.json mit Begrenzungsquadern aus den GLBs."""
    man = json.loads((ROOT / "web" / "assets" / "parts.json").read_text(encoding="utf-8"))
    aabb = {}
    for p in man["parts"]:
        sc = trimesh.load(str(ROOT / "web" / p["file"]))
        aabb[p["id"]] = (np.asarray(sc.bounds[0]), np.asarray(sc.bounds[1]))
    stages = [s["name"] for s in man["explosion"]["stages"]]
    segs = {p["id"]: p.get("explode_segments", []) for p in man["parts"]}
    return man, aabb, stages, segs


def build_explosion(parts, aabb):
    """Explosionsablaeufe aller Ansichten (ausser Turbine allein)."""
    ids = [p["id"] for p in parts]
    meta = {p["id"]: p for p in parts}
    man, t_aabb, t_stages, t_segs = turbine_data()
    tracks = {}

    # --- Messeinrichtung allein -------------------------------------------
    mess_ids = [i for i in ids if "mess" in meta[i]["systems"] and meta[i].get("variant") != "versuchskammer"]
    m_aabb = {i: aabb[i] for i in mess_ids}
    st, s, seg = EX.plan(m_aabb, stage_list=mess_stages(mess_ids))
    tracks["mess"] = dict(stages=[dict(name=x["name"]) for x in st],
                          segments={i: seg[i] for i in mess_ids if seg[i]})
    print(f"  Explosion Messeinrichtung: {len(st)} Stufen, Wege "
          + ", ".join(f"{x['name'].split(' (')[0]} {w:.0f}" for x, w in zip(st, s)))
    # Messeinrichtung in der Gesamtansicht (ohne Fangsicherung und Modul B)
    # (die Fangsicherung ist dort ein eigener Kanalabschnitt und schon axial weggerueckt)
    a_aabb = {i: v for i, v in m_aabb.items() if meta[i].get("section") != "fang"}
    st_a, s_a, seg_a = EX.plan(a_aabb, stage_list=mess_stages(list(a_aabb), alles=True))

    for variant in ("messeinrichtung", "versuchskammer"):
        def vis(i):
            v = meta[i].get("variant")
            return v is None or v == variant

        # --- Windkanal: Abschnitte entlang der Achse ------------------------
        def blocks_for(view):
            bl = []
            for sec in SECTIONS:
                if sec == "turbine":
                    if view != "alle":
                        continue
                    lo = min(envelope_z(t_aabb[i], t_segs[i])[0] for i in t_aabb)
                    hi = max(envelope_z(t_aabb[i], t_segs[i])[1] for i in t_aabb)
                    bl.append((sec, lo, hi, list(t_aabb)))
                    continue
                members = [i for i in ids if meta[i].get("section") == sec and vis(i)
                           and (view == "alle" or "kanal" in meta[i]["systems"])]
                if not members:
                    continue
                zl, zh = [], []
                for i in members:
                    sg = seg_a.get(i, []) if (view == "alle" and variant == "messeinrichtung") else []
                    lo, hi = envelope_z(aabb[i], sg)
                    zl.append(lo)
                    zh.append(hi)
                bl.append((sec, min(zl), max(zh), members))
            return bl

        for view in ("kanal", "alle"):
            bl = blocks_for(view)
            shift = axial_layout([(b[0], b[1], b[2]) for b in bl], "messstrecke")
            name_ax = ("Kanalabschnitte und Turbine entlang der Achse auseinander" if view == "alle"
                       else "Kanalabschnitte entlang der Achse auseinander")
            stages = [dict(name=name_ax)]
            n_m = len(st_a) if (view == "alle" and variant == "messeinrichtung") else 0
            n_t = len(t_stages) if view == "alle" else 0
            N = 1 + n_m + n_t
            segs = {}
            for sec, _, _, members in bl:
                dz = shift[sec]
                for i in members:
                    if abs(dz) > 1e-6:
                        segs.setdefault(i, []).append(dict(t0=0.0, t1=round(1.0 / N, 6), v=[0.0, 0.0, round(dz, 2)]))
            if n_m:
                stages += [dict(name=f"Messeinrichtung: {x['name']}") for x in st_a]
                for i, sg in seg_a.items():
                    if sg:
                        segs.setdefault(i, []).extend(remap(sg, 1.0 / N, (1 + n_m) / N))
            if n_t:
                stages += [dict(name=f"Turbine: {x}") for x in t_stages]
                for i, sg in t_segs.items():
                    if sg:
                        segs.setdefault(i, []).extend(remap(sg, (1 + n_m) / N, 1.0))
            key = f"{view}|{variant}"
            tracks[key] = dict(stages=stages, segments=segs)
            print(f"  Explosion {key}: {len(stages)} Stufen, Achse "
                  + ", ".join(f"{b[0]} {shift[b[0]]:+.0f}" for b in bl))
    return tracks


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mess", default=str(ROOT.parent / "wk-mess" / "messeinrichtung"))
    args = ap.parse_args()
    mess = pathlib.Path(args.mess).resolve()
    sys.path.insert(0, str(mess))
    MP = importlib.import_module("params.parameters")
    BG = importlib.import_module("scripts.baugruppe")

    x_ring = X_MS_ENDE                                  # Klemmring 123: X 280 .. 288
    x_diff0 = x_ring + fang_dicke(MP.FANG)[0]           # Diffusor hinter der Fangsicherung
    x0 = Z_FLANSCH_VENTILATOR - (x_diff0 + L_DIFFUSOR)
    for old in GLB.glob("*.glb"):
        old.unlink()
    parts = []
    aabb = {}

    def add(key, name, mesh, material, process, systems, note="", placeholder=False,
            variant=None, section=None):
        fn = f"{key}.glb"
        write_glb(mesh, material, GLB / fn)
        aabb[key] = (np.asarray(mesh.bounds[0]), np.asarray(mesh.bounds[1]))
        parts.append(dict(id=key, name=name, file=f"assets/systeme/glb/{fn}", process=process,
                          material=material, bbox_mm=bbox(mesh), systems=systems,
                          placeholder=placeholder, note=note, variant=variant, section=section))

    # Messeinrichtung
    pinfo = {p["nr"]: p for p in MP.PARTS}
    for (nr, name), shape in sorted(BG.alles(mit_optional=False).items()):
        mesh = to_viewer(cq_to_mesh(shape), x0)
        key = f"m{nr}_{name.lower()}"
        if nr in (123, 126):                            # Fangsicherung (Rahmen 123, ab Rev. 2 + Platte 126): beide Varianten
            add(key, f"{nr} {name}", mesh, pinfo[nr]["material"], pinfo[nr]["process"],
                ["mess", "kanal"], section="fang", note="Fangsicherung: Rahmen 123 und Klemmplatte 126 halten das Fanggitter (Montage.md S12)")
        elif nr < 200:
            pi = pinfo[nr]
            ref = nr in (101, 102)
            add(key, f"{nr} {name}", mesh, pi["material"], pi["process"],
                ["mess", "kanal"] if ref else ["mess"], variant="messeinrichtung", section="messstrecke",
                note="CAD-Referenz fuer die Handzeichnung der Messstrecke" if ref else "")
        else:
            add(key, name, mesh, KAUF_MAT.get(nr, "KAUFTEIL"), "Kaufteil", ["mess"],
                variant="messeinrichtung", section="messstrecke")
    add("k_fanggitter", "Fanggitter (Stahldraht Ø1,2, Masche 22)", to_viewer(cq_to_mesh(fanggitter(MP, x_ring)), x0),
        "STAHL", "Kaufteil", ["mess", "kanal"], section="fang",
        note="eigenes Teil zwischen Messstrecke bzw. Versuchskammer und Diffusor; flach gezeichnet")
    add("k_versuchskammer", "Versuchskammer (Platzhalter)", to_viewer(cq_to_mesh(versuchskammer(MP)), x0),
        "PLATZHALTER", "noch nicht konstruiert", ["kanal"], placeholder=True,
        variant="versuchskammer", section="messstrecke",
        note="Variante zur Messeinrichtung: 100 x 100 innen, Laenge und Flansche wie die Messstrecke, "
             "Klappe oben angedeutet; wird durch die Handzeichnung ersetzt")

    # Austrittsdiffusor A1: seit Rev. 7 Ventilatorteile 34-39 (parts.json); kein Platzhalter mehr.
    vent = json.loads((ROOT / "web" / "assets" / "parts.json").read_text(encoding="utf-8"))
    if not any("austrittsdiffusor" in q["id"].lower() for q in vent["parts"]):
        raise SystemExit("parts.json ohne Austrittsdiffusor - erst generate_all.py laufen lassen")

    # Windkanal: Handteile, sonst Platzhalter
    hand = handteile()
    for key, (name, shape) in platzhalter(MP, x_diff0).items():
        if key in hand:
            for stem, m in hand[key]:
                add(f"k_{key}_{stem}".lower(), stem, m, "HAND", "Handkonstruktion", ["kanal"], section=key)
        else:
            add(f"k_{key}", name, to_viewer(cq_to_mesh(shape), x0), "PLATZHALTER",
                "noch nicht als Volumenkoerper im Repo", ["kanal"],
                note="Konzeptmasse der Messeinrichtung, wird durch die Handkonstruktion ersetzt",
                placeholder=True, section=key)
    for stem, m in hand.get("messstrecke", []):
        add(f"k_messstrecke_{stem}".lower(), stem, m, "HAND", "Handkonstruktion", ["kanal", "mess"],
            variant="messeinrichtung", section="messstrecke")

    tracks = build_explosion(parts, aabb)

    # Kinematik fuer die Polare (Viewer-Koordinaten)
    S = MP.SCHNECKE
    kin = dict(
        alpha=dict(start=-10.0, end=20.0, step=2.0),
        modell=dict(pivot=[0.0, 0.0, MP.X_MODEL + x0], axis=[0.0, 1.0, 0.0],
                    parts=[p["id"] for p in parts if p["id"].startswith(("m106_", "m107_", "m108_", "m201_",
                                                                         "m203_", "m118_"))]),
        schnecke=dict(pivot=[S["achsabstand"], MP.Z_WHEEL, 0.0], axis=[0.0, 0.0, 1.0],
                      ratio=S["z_rad"] / S["gaenge"], parts=[p["id"] for p in parts if p["id"].startswith("m119_")]),
        traverse=dict(pivot=[0.0, 0.0, MP.X_TRAVERSE_PIVOT + x0], axis=[0.0, 1.0, 0.0], range_deg=13.0,
                      parts=[p["id"] for p in parts if p["id"].startswith(("m120_", "m209_"))]),
    )

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "systeme.json").write_text(json.dumps(dict(
        generated_by="scripts/export_viewer_systeme.py",
        quelle_messeinrichtung=str(mess.name),
        x0_messeinrichtung=x0,
        systeme=[dict(id="alle", name="Alles"), dict(id="kanal", name="Windkanal"),
                 dict(id="mess", name="Messeinrichtung"), dict(id="turbine", name="Turbine")],
        varianten=[dict(id="messeinrichtung", name="Messeinrichtung"),
                   dict(id="versuchskammer", name="Versuchskammer")],
        explosion=tracks,
        kinematik=kin,
        parts=parts), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(parts)} Teile, x0 = {x0:.1f} mm")


if __name__ == "__main__":
    main()

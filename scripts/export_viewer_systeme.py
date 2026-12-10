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

Koordinaten: Die Messeinrichtung rechnet mit X Stroemung, Y quer, Z oben,
Ursprung Eintrittsflansch der Messstrecke. Umrechnung in den Viewer
(Ventilator: z Stroemung, y oben, x quer):  x = Y, y = Z, z = X + X0.
X0 so, dass der Diffusoraustritt (X = 280 + 236) auf dem Diffusorflansch
des Ventilators liegt (Aderkrone A, z = -50).

Aufruf:  python scripts/export_viewer_systeme.py --mess ../wk-mess/messeinrichtung
"""
import argparse
import importlib
import json
import pathlib
import sys
import tempfile

import numpy as np
import trimesh

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "web" / "assets" / "systeme"
GLB = OUT / "glb"

SMOOTH_ANGLE_DEG = 30.0
TOL, ANG = 0.08, 0.25          # Vernetzung fuer das Handy (mm, rad)

L_DIFFUSOR = 236.1             # Konzept Variante B, 2theta = 9 Grad
Z_FLANSCH_VENTILATOR = -50.0   # Diffusorflansch an der Aderkrone A (16)
X_MS_ENDE = 280.0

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
def platzhalter(MP):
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
    x_f0 = X_MS_ENDE
    out["diffusor"] = ("Diffusor (Platzhalter)",
                       schale([(x_f0, "q", MP.MS["w"]), (x_f0 + L_DIFFUSOR, "k", 150.0)]))
    return out


def austrittsdiffusor_viewer():
    """A1: Zwischenstueck 60 mm und Kegel Ø150 -> Ø220 auf 333 mm, hinter dem Gitter 09.
    Direkt in Viewer-Koordinaten (z Stroemung)."""
    import cadquery as cq
    t, z0 = 3.0, 350.0
    rohr = (cq.Workplane("XY").workplane(offset=z0).circle(75 + t).circle(75).extrude(60))
    aus = (cq.Workplane("XY").workplane(offset=z0 + 60).circle(75 + t)
           .workplane(offset=333).circle(110 + t).loft())
    inn = (cq.Workplane("XY").workplane(offset=z0 + 59).circle(75)
           .workplane(offset=335).circle(110).loft())
    return rohr.union(aus.cut(inn))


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mess", default=str(ROOT.parent / "wk-mess" / "messeinrichtung"))
    args = ap.parse_args()
    mess = pathlib.Path(args.mess).resolve()
    sys.path.insert(0, str(mess))
    MP = importlib.import_module("params.parameters")
    BG = importlib.import_module("scripts.baugruppe")

    x0 = Z_FLANSCH_VENTILATOR - (X_MS_ENDE + L_DIFFUSOR)
    for old in GLB.glob("*.glb"):
        old.unlink()
    parts = []

    def add(key, name, mesh, material, process, systems, note="", placeholder=False):
        fn = f"{key}.glb"
        write_glb(mesh, material, GLB / fn)
        parts.append(dict(id=key, name=name, file=f"assets/systeme/glb/{fn}", process=process,
                          material=material, bbox_mm=bbox(mesh), systems=systems,
                          placeholder=placeholder, note=note))

    # Messeinrichtung
    pinfo = {p["nr"]: p for p in MP.PARTS}
    for (nr, name), shape in sorted(BG.alles(mit_optional=False).items()):
        mesh = to_viewer(cq_to_mesh(shape), x0)
        if nr < 200:
            pi = pinfo[nr]
            ref = nr in (101, 102)
            add(f"m{nr}_{name.lower()}", f"{nr} {name}", mesh, pi["material"], pi["process"],
                ["mess", "kanal"] if ref else ["mess"],
                note="KI-Referenz fuer die Handzeichnung der Messstrecke" if ref else "")
        else:
            add(f"m{nr}_{name.lower()}", name, mesh, KAUF_MAT.get(nr, "KAUFTEIL"), "Kaufteil", ["mess"])
    # Austrittsdiffusor A1: gehoert zur Turbine (Ventilatorsitzung). Platzhalter nur,
    # solange es dort noch kein eigenes Bauteil gibt (Name enthaelt "austrittsdiffusor").
    vent = json.loads((ROOT / "web" / "assets" / "parts.json").read_text(encoding="utf-8"))
    if not any("austrittsdiffusor" in q["id"].lower() for q in vent["parts"]):
        add("t_austrittsdiffusor", "Austrittsdiffusor (Platzhalter)",
            cq_to_mesh(austrittsdiffusor_viewer()), "PLATZHALTER", "noch nicht konstruiert",
            ["turbine"], note="Konzeptmasse (Schnittstellen.md A1), wird Ventilatorteil", placeholder=True)

    # Windkanal: Handteile, sonst Platzhalter
    hand = handteile()
    for key, (name, shape) in platzhalter(MP).items():
        if key in hand:
            for stem, m in hand[key]:
                add(f"k_{key}_{stem}".lower(), stem, m, "HAND", "Handkonstruktion", ["kanal"])
        else:
            add(f"k_{key}", name, to_viewer(cq_to_mesh(shape), x0), "PLATZHALTER",
                "noch nicht als Volumenkoerper im Repo", ["kanal"],
                note="Konzeptmasse der Messeinrichtung, wird durch die Handkonstruktion ersetzt",
                placeholder=True)
    for key in ("messstrecke",):
        for stem, m in hand.get(key, []):
            add(f"k_{key}_{stem}".lower(), stem, m, "HAND", "Handkonstruktion", ["kanal"])

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "systeme.json").write_text(json.dumps(dict(
        generated_by="scripts/export_viewer_systeme.py",
        quelle_messeinrichtung=str(mess.name),
        x0_messeinrichtung=x0,
        systeme=[dict(id="alle", name="Alles"), dict(id="kanal", name="Windkanal"),
                 dict(id="mess", name="Messeinrichtung"), dict(id="turbine", name="Turbine")],
        parts=parts), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(parts)} Teile, x0 = {x0:.1f} mm")


if __name__ == "__main__":
    main()

"""Erzeugt die Daten fuer den mobilen 3D-Viewer (web/):

- ein GLB pro Bauteil (in Einbaulage, Farbe je Werkstoff) nach
  web/assets/glb/<key>.glb
- web/assets/parts.json: Name, Datei, Werkstoff, Verfahren,
  Montagereihenfolge, Begrenzungsquader, Explosions-/Spitzenspiel-Hinweise

- je Bauteil ein Explosionsvektor (aus scripts/assembly.py): Gehaeuse- und
  Nabenteile entlang der Achse, Rotorschaufeln zusaetzlich radial

Vernetzung mit ABSOLUTER Sehnenabweichung P.MESH_VIEWER (Rev. 1 nutzte
unbeabsichtigt eine relative Toleranz -> 24- bis 30-Ecke statt Kreisen).
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import json
import tempfile
import numpy as np
import cadquery as cq
import trimesh
from params import parameters as P
from scripts import assembly as asm_mod
from scripts._geom_utils import tube, export_stl

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB_ASSETS = ROOT / "web" / "assets"
GLB_DIR = WEB_ASSETS / "glb"

# STL kennt nur Facettennormalen (flach schattiert) - runde Flaechen wuerden
# deshalb immer kantig/eckig aussehen, egal wie fein vernetzt wird. Deshalb
# werden Normalen zwischen Facetten mit kleinem Winkel zueinander geglaettet
# (rund wirkende Flaechen), echte Kanten (> Schwellwert, z.B. Fasen/Absaetze)
# bleiben scharf.
SMOOTH_ANGLE_DEG = 30.0

# Farbe je Werkstoff: [r,g,b,a] 0..1, metallic, roughness
MATERIAL_STYLE = {
    "PETG": dict(color=[0.58, 0.58, 0.61, 1.0], metallic=0.05, roughness=0.55),
    "PA12": dict(color=[0.93, 0.92, 0.89, 1.0], metallic=0.0, roughness=0.65),
    "TOUGH_RESIN": dict(color=[0.20, 0.33, 0.78, 1.0], metallic=0.1, roughness=0.35),
    "STAHLBLECH_VERZINKT": dict(color=[0.75, 0.78, 0.80, 0.35], metallic=0.7, roughness=0.35),
    "KAUFTEIL": dict(color=[0.16, 0.17, 0.19, 1.0], metallic=0.6, roughness=0.4),
    "TPU95A": dict(color=[0.18, 0.44, 0.56, 1.0], metallic=0.0, roughness=0.8),
    "GUMMI": dict(color=[0.71, 0.51, 0.29, 1.0], metallic=0.0, roughness=0.9),
}


def shape_to_glb(shape: cq.Workplane, material: str, out_path: pathlib.Path):
    style = MATERIAL_STYLE[material]
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as tmp:
        tmp_path = pathlib.Path(tmp.name)
    try:
        export_stl(shape, tmp_path, P.MESH_VIEWER["tolerance"], P.MESH_VIEWER["angular_deg"])
        mesh = trimesh.load(str(tmp_path))
        mesh = trimesh.graph.smooth_shade(mesh, angle=np.radians(SMOOTH_ANGLE_DEG))
        mat = trimesh.visual.material.PBRMaterial(
            baseColorFactor=style["color"], metallicFactor=style["metallic"],
            roughnessFactor=style["roughness"],
            alphaMode="BLEND" if style["color"][3] < 1.0 else "OPAQUE")
        mesh.visual = trimesh.visual.TextureVisuals(material=mat)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # include_normals=True: ohne explizite Normalen wuerde der Loader
        # beim Fehlen einer NORMAL-Accessor rein aus der (unverschweissten)
        # Facettenliste schattieren - das sieht trotz smooth_shade wieder
        # eckig aus. Mit expliziten, an den Flachkanten geglaetteten
        # Normalen wirken die Rundungen tatsaechlich rund.
        mesh.export(str(out_path), file_type="glb", include_normals=True)
    finally:
        tmp_path.unlink(missing_ok=True)


def bbox_of(shape: cq.Workplane):
    bb = shape.val().BoundingBox()
    return dict(x=round(bb.xlen, 1), y=round(bb.ylen, 1), z=round(bb.zlen, 1))


def main():
    asm, info = asm_mod.main()
    parts_meta = []
    for old in GLB_DIR.glob("*.glb"):        # entfallene Teile nicht liegen lassen
        old.unlink()

    for part in info["parts"]:
        placed = asm_mod.place(part["raw_shape"], part["z"], do_flip=part["flip"],
                                rot_z=part["rot_z"])
        glb_name = f"{part['key']}.glb"
        shape_to_glb(placed, part["material"], GLB_DIR / glb_name)
        entry = dict(
            id=part["key"], name=part["name"], file=f"assets/glb/{glb_name}",
            process=part["process"], material=part["material"],
            montage_order=part["montage_order"],
            bbox_mm=bbox_of(part["raw_shape"]),
            is_blade=part.get("is_blade", False),
            explode=[round(v, 2) for v in part["explode"]],
        )
        if part.get("is_blade"):
            entry["angle_deg"] = round(part["angle_deg"], 2)
        parts_meta.append(entry)

    # Containment-Blech: eigenes, nicht gedrucktes Bauteil (Kaufteil Blech),
    # als halbtransparenter Zylinder zwischen den Anschlagschultern.
    t_sheet = P.CONTAINMENT["sheet_thickness"]
    od_casing = P.CONTAINMENT_BLANK["od_casing"]
    blech = tube(od_casing + 2 * t_sheet, od_casing, P.CONTAINMENT_BLANK["blank_height"],
                 origin_z=info["containment_start"])
    glb_name = "00_containment_blech.glb"
    shape_to_glb(blech, "STAHLBLECH_VERZINKT", GLB_DIR / glb_name)
    parts_meta.append(dict(
        id="00_containment_blech", name="Containment_Blech",
        file=f"assets/glb/{glb_name}", process="Blech, gerollt",
        material="STAHLBLECH_VERZINKT", montage_order=9,
        bbox_mm=dict(x=round(od_casing + 2 * t_sheet, 1),
                     y=round(od_casing + 2 * t_sheet, 1),
                     z=round(P.CONTAINMENT["length"], 1)),
        is_blade=False,
        explode=next(p["explode"] for p in info["parts"] if p["key"] == "01_einlaufmodul"),
    ))

    parts_meta.sort(key=lambda p: (p["montage_order"], p["id"]))

    manifest = dict(
        generated_by="scripts/export_viewer_assets.py",
        units="mm",
        design_point=dict(q_m3s=P.Q_DESIGN, dp_pa=P.DP_T_DESIGN, n_rpm=P.N_RPM_DESIGN),
        rotation="im Uhrzeigersinn, von der Einlaufseite gesehen" if P.ROTATION_SIGN > 0
        else "gegen den Uhrzeigersinn, von der Einlaufseite gesehen",
        axis="z",
        parts=parts_meta,
    )
    WEB_ASSETS.mkdir(parents=True, exist_ok=True)
    with open(WEB_ASSETS / "parts.json", "w") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    total_size = sum((GLB_DIR / p["file"].split("/")[-1]).stat().st_size for p in parts_meta)
    print(f"{len(parts_meta)} GLB-Dateien erzeugt in {GLB_DIR}")
    print(f"Gesamtgroesse GLB: {total_size/1024:.0f} KiB")
    print(f"Manifest: {WEB_ASSETS / 'parts.json'}")


if __name__ == "__main__":
    main()

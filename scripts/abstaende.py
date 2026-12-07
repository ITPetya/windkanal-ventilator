"""Misst in der Baugruppe den kleinsten Abstand jedes rotierenden gegen
jedes stehende Bauteil (BRepExtrema) und schreibt das Ergebnis als JSON.
Die Rotorschaufeln werden durch Schaufel 1 vertreten (alle gleich, das
Gegenstueck Gehaeusebohrung ist rotationssymmetrisch).

Aufruf: python scripts/abstaende.py <ausgabe.json>
"""
import sys
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import assembly as asm_mod          # noqa: E402
from scripts import design_review as DR          # noqa: E402


def main(out_path):
    _, info = asm_mod.main()
    parts = info["parts"]
    placed = {p["key"]: DR.placed_of(p) for p in parts}
    rotating = [p["key"] for p in parts if p.get("rotating")
                and not (p.get("is_blade") and not p["key"].endswith("_1"))]
    stationary = [p["key"] for p in parts if not p.get("rotating")]
    res = {}
    for r in rotating:
        for s in stationary:
            ba, bb = placed[r].val().BoundingBox(), placed[s].val().BoundingBox()
            gap = max(ba.xmin - bb.xmax, bb.xmin - ba.xmax, ba.ymin - bb.ymax, bb.ymin - ba.ymax,
                      ba.zmin - bb.zmax, bb.zmin - ba.zmax)
            if gap >= 15.0:
                continue
            d, _, _ = DR.min_distance(placed[r], placed[s])
            if d < 15.0:                       # weit entfernte Paare nicht auflisten
                res[f"{r} / {s}"] = round(d, 3)
                print(f"  {r:28s} / {s:28s} {d:8.3f} mm", flush=True)
    with open(out_path, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    print(f"gespeichert: {out_path}")


if __name__ == "__main__":
    main(sys.argv[1])

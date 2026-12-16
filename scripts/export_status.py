"""Druckstand fuer den Viewer: web/assets/status.json aus den Bauteilstatus-Tabellen.

Aufruf:  python scripts/export_status.py [--mess <pfad zu messeinrichtung/docs/Bauteilstatus.md>]
Ohne --mess wird die Tabelle vom Branch origin/messeinrichtung gelesen (git show).
"""
import argparse
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATI = ("gedruckt", "bestellt", "freigegeben", "druckbereit", "konstruiert", "konzept", "zurückgezogen")


def lese(text):
    out = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.fullmatch(r"\d{2,3}[A-Z]?", cells[0]):
            continue
        for c in cells[1:5]:
            w = c.lower().split(" ")[0] if c else ""
            if w in STATI:
                out[cells[0]] = w
                break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mess")
    a = ap.parse_args()
    status = lese((ROOT / "docs" / "Bauteilstatus.md").read_text(encoding="utf-8"))
    try:
        mess = pathlib.Path(a.mess).read_text(encoding="utf-8") if a.mess else subprocess.run(
            ["git", "show", "origin/messeinrichtung:messeinrichtung/docs/Bauteilstatus.md"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout
        status.update(lese(mess))
    except Exception as e:  # Messeinrichtung fehlt: Turbine reicht
        print("Messeinrichtung nicht gelesen:", e)
    ziel = ROOT / "web" / "assets" / "status.json"
    ziel.write_text(json.dumps(status, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(ziel, len(status), "Teile,", sum(v == "gedruckt" for v in status.values()), "gedruckt")


if __name__ == "__main__":
    main()

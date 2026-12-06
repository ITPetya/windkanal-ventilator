"""Erzeugt alle Einzelteile, die Baugruppe und fuehrt das Pruefskript aus.

Aufruf: python scripts/generate_all.py (venv muss aktiviert sein)
"""
import subprocess
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

PART_SCRIPTS = [f"{i:02d}_" for i in range(1, 16)]


def run(path):
    print(f"\n=== {path.name} ===")
    result = subprocess.run([sys.executable, str(path)], cwd=ROOT)
    if result.returncode != 0:
        print(f"FEHLER in {path.name}, Abbruch.")
        sys.exit(result.returncode)


def main():
    for prefix in PART_SCRIPTS:
        matches = sorted(SCRIPTS.glob(f"{prefix}*.py"))
        for m in matches:
            run(m)

    run(SCRIPTS / "assembly.py")
    run(SCRIPTS / "pruefskript.py")
    print("\nAlle Bauteile, die Baugruppe und das Pruefskript wurden erzeugt.")


if __name__ == "__main__":
    main()

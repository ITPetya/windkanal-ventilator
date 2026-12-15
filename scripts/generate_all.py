"""Erzeugt alle Einzelteile, die Baugruppe, die Viewer-Daten (inkl.
Simulationsdaten) und fuehrt das Pruefskript aus.

Aufruf: python scripts/generate_all.py (venv muss aktiviert sein)
"""
import subprocess
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(ROOT))

from params import parameters as P  # noqa: E402


def run(path):
    print(f"\n=== {path.name} ===", flush=True)
    result = subprocess.run([sys.executable, str(path)], cwd=ROOT)
    if result.returncode != 0:
        print(f"FEHLER in {path.name}, Abbruch.")
        sys.exit(result.returncode)


def main():
    out = ROOT / "out" / "parts"
    out.mkdir(parents=True, exist_ok=True)
    expected = set()
    for part in P.PARTS:
        script = next(SCRIPTS.glob(f"{P.nr_txt(part['nr'])}_*.py"))
        run(script)
        stem = f"{P.nr_txt(part['nr'])}_{part['name']}_{part['process']}_{part['material']}_x{part['qty']}"
        expected |= {f"{stem}.step", f"{stem}.stl"}
    for f in out.iterdir():          # veraltete Dateien (umbenannte/entfallene Teile)
        if f.name not in expected:
            print(f"  entferne veraltete Datei {f.name}")
            f.unlink()

    run(SCRIPTS / "assembly.py")
    run(SCRIPTS / "bestellung_sls.py")          # bestellung_sls/: STEP 03, 05 + Bestellnotiz (Rev. 11)
    run(SCRIPTS / "adapter_export.py")          # adapter/: STL (OpenSCAD, falls vorhanden), STEP, Abschaetzung
    run(SCRIPTS / "warnschild_pdf.py")          # docs/pdf/Warnschild_Berstgefahr.pdf
    run(SCRIPTS / "manschette_schablone.py")    # docs/pdf/Manschette_Schablone.pdf (Rev. 10)
    run(SCRIPTS / "klaerungsliste_pdf.py")      # docs/pdf/Klaerungsliste.pdf
    run(SCRIPTS / "varianten_export.py")        # varianten/dichtnut_dach (Dichtnut mit 45-Grad-Dach)
    run(SCRIPTS / "export_viewer_assets.py")
    run(SCRIPTS / "export_simulation.py")       # Viewer-Tab "Simulation" (web/assets/simulation.json)
    run(SCRIPTS / "pruefskript.py")             # schreibt out/pruefergebnis.json
    run(SCRIPTS / "berechnungen.py")            # docs/pdf/Berechnungen_Rev<N>.pdf + _aktuell.pdf (Typst)
    run(SCRIPTS / "pruefe_berechnungen.py")     # PDF passt zur aktuellen Parameterdatei?
    print("\nAlle Bauteile, die Baugruppe, die Viewer-Daten, das Pruefskript und die "
          "Berechnungsdokumentation wurden erzeugt.")


if __name__ == "__main__":
    main()

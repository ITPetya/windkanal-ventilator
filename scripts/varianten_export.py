"""Varianten fuer die Veroeffentlichung (Rev. 10 Nachtrag): Dichtnut mit 45-Grad-Dach statt flacher Decke.

Nur Nuten, die beim Drucken nach unten offen liegen (scripts/_dichtnut.NUTEN): Einlaufmodul 01 (vorn) und
Aderkrone Diffusor 16. Die Teile in out/parts und druckfreigabe/ bleiben mit flacher Nut (01 ist freigegeben).
Ausgabe: varianten/dichtnut_dach/ (STL + STEP, README.md mit Dichtwirkung).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P  # noqa: E402
from scripts import _dichtnut as DN  # noqa: E402
from scripts import _erste_schicht as ES  # noqa: E402
from scripts._geom_utils import export_part, find_part, load_part_module, part_filename_stem  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "varianten" / "dichtnut_dach"
SCRIPTS = ROOT / "scripts"


def fmt(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def rechnung():
    """Kennwerte je Teil mit Dachnut (ohne CAD)."""
    D = P.SEAL_DACH
    out = []
    for nr in (1, 16):
        t = DN.flange_t(nr)
        mitte = DN.dichtwirkung(t, True, 0.0)
        schief = DN.dichtwirkung(t, True, D["band_offset"])
        flach = DN.dichtwirkung(t, False, 0.0)
        out.append(dict(nr=nr, t=t, prof=mitte["prof"], mitte=mitte, schief=schief, flach=flach,
                        ok=mitte["ok"] and schief["ok"] and mitte["prof"]["rest"] >= D["rest_min"] - 1e-9))
    return out


def main():
    P.SEAL_DACH["aktiv"] = True
    OUT.mkdir(parents=True, exist_ok=True)
    FD = P.PRINT_FDM
    rows = []
    for nr, script in ((1, "01_einlaufmodul.py"), (16, "16_aderkrone_diffusor.py")):
        mod = load_part_module(SCRIPTS / script)
        solid = mod.build()
        part = find_part(P.PARTS, {1: "Einlaufmodul", 16: "Aderkrone_Diffusor"}[nr])
        stem = part_filename_stem(part) + "_Dichtnut_Dach"
        export_part(solid, OUT, stem)
        es = ES.check(solid.val(), P.PRINT_ORIENT[nr], FD["first_layer_h"], FD["min_bed_width"])
        rows.append((nr, stem, es["ok"], solid.val().isValid()))
        print(f"Variante {stem}: gueltig {solid.val().isValid()}, erste Schicht {'OK' if es['ok'] else 'FAIL'}")
    P.SEAL_DACH["aktiv"] = False
    r = rechnung()
    lines = ["# Variante: Dichtnut mit 45-Grad-Dach (stuetzfrei druckbar)\n",
             "> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**. Lizenz CC BY-SA 4.0.\n",
             "Erzeugt von `scripts/varianten_export.py` (Parameter `SEAL_DACH`). Die Teile in `druckfreigabe/` "
             "behalten die flache Nut; Einlaufmodul 01 ist freigegeben und wird nicht geändert. Diese Dateien sind "
             "eine Alternative für den Nachbau.\n",
             "Liegt eine Dichtnut beim Drucken nach unten offen, ist ihre flache Decke eine Brücke über 5,5 mm. "
             "Die Variante hat eine senkrechte Wand und darüber ein 45-Grad-Dach. Reicht die Flanschdicke nicht, "
             "wird das Dach gestutzt (kurze Brücke).\n",
             "| Teil | Flansch | Nut | Tiefe Spitze/Stumpf | Restwand | Brücke | Verpressung Rand (mittig / verrutscht) | "
             "Dichtring je Seite ≥ 20 % (verrutscht) | Datei |",
             "|---|---|---|---|---|---|---|---|---|"]
    for x, (nr, stem, es_ok, valid) in zip(r, rows):
        pr = x["prof"]
        lines.append(f"| {nr:02d} | {fmt(x['t'])} mm | {'Spitzdach' if pr['spitz'] else 'gestutztes Dach'} | "
                     f"{fmt(pr['top'], 2)} mm | {fmt(pr['rest'], 2)} mm | {fmt(pr['bridge'])} mm | "
                     f"{fmt(x['mitte']['c_max'] * 100, 0)} / {fmt(x['schief']['c_max'] * 100, 0)} % | "
                     f"{fmt(min(x['schief']['w_ring']), 2)} mm | `stl/{stem}.stl`, `step/{stem}.step` |")
    lines += ["",
              "Flache Nut zum Vergleich: 5,5 x 1,5 mm, Band 5 x 3 überall 50 % verpresst. Mit Dach wird das Band an "
              "den beiden Rändern verpresst und dichtet als zwei geschlossene Ringe; bei 300 Pa genügt einer. "
              "Annahmen: Dichten ab 20 % Verpressung, höchstens 70 % (geschlossenzelliges Moosgummi), Band bis "
              "0,25 mm aus der Mitte. Rechnung: `scripts/_dichtnut.py`, Prüfskript Abschnitt 13d.",
              "",
              "Druck: wie das Originalteil (Druckempfehlungen). Die Nut braucht keine Stützen."]
    (OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for p_ in OUT.glob("*.st*"):
        sub = OUT / ("stl" if p_.suffix == ".stl" else "step")
        sub.mkdir(exist_ok=True)
        p_.replace(sub / p_.name)
    print(f"Varianten: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

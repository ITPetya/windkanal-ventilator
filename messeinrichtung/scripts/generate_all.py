# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Alle Bauteile der Messeinrichtung erzeugen und ausgeben.

Schreibt je Teil eine STEP- und eine STL-Datei nach out/parts/ und eine
Übersicht nach out/teile.json. Die Dateinamen folgen der Konvention des
Ventilatorprojekts: Nr_Name_Verfahren_Material_xAnzahl.
"""

import importlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402
from scripts import baugruppe           # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "out"


def main():
    quellen = dict(baugruppe.MODULE)
    quellen.update(baugruppe.OPTIONAL)
    liste = []
    ges_v = 0.0
    for nr, (modname, varianten) in sorted(quellen.items()):
        mod = importlib.import_module("scripts." + modname)
        part = B.find_part(mod.NAME)
        # Mehrere Lagen desselben Teils ergeben oft dieselbe Form (dann
        # eine Datei), bei der Einlegeschale aber zwei (mit und ohne Nase).
        formen = []
        for kw in varianten:
            s = mod.build(**kw)
            k = B.kennzahlen(s, mod.NAME)
            schluessel = round(k["volume"], 1)
            if schluessel not in [f[0] for f in formen]:
                formen.append((schluessel, s, k))
        for i, (_, s, k) in enumerate(formen):
            suffix = "" if len(formen) == 1 else "_" + "abcd"[i]
            step, stl = B.export_part(s, mod.NAME, suffix=suffix)
            anz = part["qty"] // len(formen)
            ges_v += k["volume"] / 1000.0 * anz
            liste.append(dict(nr=part["nr"], name=mod.NAME + suffix, qty=anz,
                              material=part["material"], process=part["process"],
                              bbox=[round(x, 1) for x in k["bbox"]],
                              volumen_cm3=round(k["volume"] / 1000.0, 1),
                              masse_g=round(k["volume"] * (1.27e-3 if part["material"] == "PETG"
                                                           else 1.24e-3), 0),
                              gueltig=k["valid"], datei=step.name))
            print(f"{part['nr']:3d} {mod.NAME + suffix:28s} x{anz} "
                  f"{k['bbox'][0]:6.1f} x {k['bbox'][1]:6.1f} x {k['bbox'][2]:6.1f}  "
                  f"{k['volume'] / 1000.0:7.1f} cm3")
    daten = dict(
        stand="M1",
        teile=liste,
        volumen_gesamt_cm3=round(ges_v, 0),
        masse_gesamt_g=round(ges_v * 1.27, 0),
        bauraum=P.BUILD_VOLUME,
        hinweis="Massen mit 100 % Füllung gerechnet, also obere Grenze.",
    )
    (OUT / "teile.json").write_text(json.dumps(daten, indent=2, ensure_ascii=False))
    print(f"\nSumme (mit Stückzahlen): {ges_v:.0f} cm3, "
          f"obere Grenze {ges_v * 1.27:.0f} g PETG")
    print(f"geschrieben: {OUT / 'teile.json'}")


if __name__ == "__main__":
    main()

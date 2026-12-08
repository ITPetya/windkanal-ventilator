"""Prueft, ob die Berechnungsdokumentation zur aktuellen Parameterdatei passt.

Vergleicht die Kennung der Parameterdatei (scripts/_params_hash.py) mit
  - den PDF-Metadaten (Schluesselwort "params:<kennung>") von
    docs/pdf/Berechnungen_Rev<N>.pdf und docs/pdf/Berechnungen_aktuell.pdf,
  - der Datendatei docs/pdf/src/daten.json,
  - dem Pruefskript-Ergebnis out/pruefergebnis.json (Grundlage der Massen,
    Schwingungen und Pruefergebnisse im PDF).
Ausserdem: Revision im PDF = params.REVISION, keine Nachweise "nicht erfuellt".
Exit-Code 1 bei Abweichung (generate_all.py bricht dann ab).
"""
import sys
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pypdf import PdfReader                          # noqa: E402
from params import parameters as P                   # noqa: E402
from scripts._params_hash import params_hash         # noqa: E402

PDF_DIR = ROOT / "docs" / "pdf"


def keywords(pdf):
    kw = (PdfReader(pdf).metadata or {}).get("/Keywords", "") or ""
    return dict(k.strip().split(":", 1) for k in kw.replace(";", ",").split(",") if ":" in k)


def main():
    ph = params_hash()
    fehler = []
    for pdf in (PDF_DIR / f"Berechnungen_Rev{P.REVISION}.pdf", PDF_DIR / "Berechnungen_aktuell.pdf"):
        if not pdf.exists():
            fehler.append(f"{pdf.name} fehlt")
            continue
        kw = keywords(pdf)
        if kw.get("params") != ph:
            fehler.append(f"{pdf.name}: Parameterkennung {kw.get('params')} != aktuell {ph}")
        if kw.get("rev") != str(P.REVISION):
            fehler.append(f"{pdf.name}: Revision {kw.get('rev')} != params.REVISION {P.REVISION}")
    daten = PDF_DIR / "src" / "daten.json"
    if daten.exists():
        d = json.loads(daten.read_text())
        if d.get("params_hash") != ph:
            fehler.append(f"daten.json: Parameterkennung {d.get('params_hash')} != {ph}")
        nok = [b["nr"] + " " + b["titel"] for k in d["kapitel"] for b in k["bloecke"]
               if b["typ"] == "nachweis" and b["ok"] is False]
        if nok:
            fehler.append("Nachweise nicht erfuellt: " + "; ".join(nok))
    else:
        fehler.append("docs/pdf/src/daten.json fehlt")
    res = ROOT / "out" / "pruefergebnis.json"
    if not res.exists() or json.loads(res.read_text()).get("params_hash") != ph:
        fehler.append("out/pruefergebnis.json fehlt oder gehoert zu einer anderen Parameterdatei")
    if fehler:
        print("Berechnungsdokumentation NICHT aktuell:")
        for f in fehler:
            print("  -", f)
        print("Abhilfe: python scripts/pruefskript.py && python scripts/berechnungen.py")
        return False
    print(f"Berechnungsdokumentation aktuell: Parameterkennung {ph}, Rev. {P.REVISION} "
          f"(Berechnungen_Rev{P.REVISION}.pdf, Berechnungen_aktuell.pdf)")
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

"""Kennung der Parameterdatei: SHA-256 ueber alle Dateien in params/ (Name +
Inhalt), gekuerzt auf 16 Zeichen. Steht in out/pruefergebnis.json, in den
Metadaten und der Fusszeile des Berechnungs-PDFs und wird von
scripts/pruefe_berechnungen.py verglichen."""
import hashlib
import pathlib

PARAMS = pathlib.Path(__file__).resolve().parent.parent / "params"


def params_hash():
    h = hashlib.sha256()
    for f in sorted(PARAMS.glob("*.py")):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()[:16]


if __name__ == "__main__":
    print(params_hash())

"""Aufkleber-Vorlage "Berstgefahr" (Rev. 9): docs/pdf/src/warnschild.typ -> docs/pdf/Warnschild_Berstgefahr.pdf.
Masse wie Druckteil 41 (params.WARNSCHILD) und ein grosses Schild fuer die Seiten. Typst (Python-Paket)."""
import pathlib
import typst

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "pdf" / "src"


def main():
    out = ROOT / "docs" / "pdf" / "Warnschild_Berstgefahr.pdf"
    typst.compile(str(SRC / "warnschild.typ"), output=str(out), root=str(SRC),
                  font_paths=["/usr/share/fonts/truetype/dejavu"])
    print(f"Aufkleber-Vorlage: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

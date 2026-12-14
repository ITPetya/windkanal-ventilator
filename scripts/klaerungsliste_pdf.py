"""docs/Klaerungsliste.md -> docs/pdf/Klaerungsliste.pdf (Typst, A4 quer). Einfacher Markdown-Umsetzer fuer
Ueberschriften, Absaetze, Aufzaehlungen, Tabellen, **fett** und `Code`."""
import pathlib
import re

import typst

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "pdf" / "src"


def inline(t):
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", t):
        if part.startswith("**") and part.endswith("**"):
            out.append("#strong[" + esc(part[2:-2]) + "]")
        elif part.startswith("`") and part.endswith("`"):
            out.append("#raw(\"" + part[1:-1].replace("\\", "\\\\").replace('"', '\\"') + "\")")
        else:
            out.append(esc(part))
    return "".join(out)


def esc(t):
    return re.sub(r'([\\#$*_\[\]@<>~"`=/+-])', r"\\\1", t)


def convert(md):
    lines = md.splitlines()
    out = ['#set page(paper: "a4", flipped: true, margin: 12mm)\n',
           '#set text(font: "DejaVu Sans", size: 8pt, lang: "de")\n',
           '#set table(stroke: 0.4pt, inset: 3pt)\n']
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-+", c) for c in cells):
                    rows.append(cells)
                i += 1
            n = len(rows[0])
            cols = "(auto, " + ", ".join(["1fr"] * (n - 1)) + ")"
            body = ", ".join(("[#strong[" + inline(c) + "]]") if r == 0 else ("[" + inline(c) + "]")
                             for r, row in enumerate(rows) for c in row)
            out.append(f"#table(columns: {cols}, {body})\n\n")
            continue
        m = re.match(r"^(#+) (.*)", ln)
        if m:
            out.append("=" * len(m.group(1)) + " " + inline(m.group(2)) + "\n")
        elif ln.startswith("- "):
            out.append("- " + inline(ln[2:]) + "\n")
        else:
            out.append(inline(ln) + "\n")
        i += 1
    return "".join(out)


def main():
    src = SRC / "klaerungsliste.typ"
    src.write_text(convert((ROOT / "docs" / "Klaerungsliste.md").read_text(encoding="utf-8")), encoding="utf-8")
    out = ROOT / "docs" / "pdf" / "Klaerungsliste.pdf"
    typst.compile(str(src), output=str(out), root=str(SRC), font_paths=["/usr/share/fonts/truetype/dejavu"])
    print(f"Klaerungsliste: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

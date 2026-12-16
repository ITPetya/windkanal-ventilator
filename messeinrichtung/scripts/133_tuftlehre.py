# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 133: Tuftlehre (Bauplan Stufe 6).

Dünne Schale, die sich auf die dem Fenster zugewandte Seite (-Y) des
Profils 108 legt und um die Nase greift; damit sitzt sie ohne Messen.
Löcher Ø1,2 markieren die Klebestellen der Wollfäden: vier Reihen bei
x/c = 0,10, 0,30, 0,50 und 0,70, in Z versetzt (Reihen 2 und 4 auf
Lücke, 7 mm), damit kein Faden im Nachlauf des vorderen liegt.

Gebrauch: Lehre aufschieben, durch jedes Loch einen Punkt mit feinem
Stift setzen, Lehre abziehen, an jedem Punkt einen Faden mit einem
Tropfen Sekundenkleber oder einem Stück Klebefilm 3 x 3 x 0,05 mm am
**vorderen** Ende befestigen (freie Länge 8 mm nach hinten).

Vorzeichen: bei alpha > 0 (Nase von oben gesehen gegen den Uhrzeiger,
docs/Bauplan.md 1.3) liegt die Saugseite auf -Y, also zum Fenster.

Drucklage: stehend, die Spannweite (Z) senkrecht, 0,12-mm-Schichten.
Die Schale ist ein Profilschnitt und druckt ohne Stützen.
"""

import pathlib
import sys

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from params import profil               # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Tuftlehre"
PR = P.PROFIL
T = P.TUFT


def punkte():
    """(x, z) der Klebestellen im Kanalsystem, Profil bei alpha = 0."""
    out = []
    for i, xc in enumerate(T["xc"]):
        for z in (T["z_versetzt"] if i % 2 else T["z"]):
            out.append((PR["x_le"] + xc * PR["chord"], z))
    return out


def build():
    c = PR["chord"]
    pts = profil.kontur(chord=c, tc=PR["tc_example"], te=PR["te"], n=90)
    pts = [(PR["x_le"] + x, y) for x, y in pts]
    h = T["lehre_h"]
    gap, t = T["lehre_spalt"], T["lehre_t"]

    def flaeche(d):
        return (cq.Workplane("XY").workplane(offset=-h / 2).polyline(pts).close()
                .offset2D(d, "intersection").extrude(h))
    s = flaeche(gap + t).cut(flaeche(gap))
    # nur die -Y-Seite und die Nase behalten (Nase gibt die Lage in X)
    keep = B.quader(PR["x_le"] - 10.0, PR["x_te"] + 10.0, -20.0, 0.0, -h, h)
    keep = keep.union(B.quader(PR["x_le"] - 10.0, PR["x_le"] + 2.5, -20.0, 20.0, -h, h))
    s = s.intersect(keep)
    # hinter 0,85 c endet die Lehre (dort ist das Profil zu dünn zum Greifen)
    s = s.cut(B.quader(PR["x_le"] + 0.85 * c, PR["x_te"] + 10.0, -20.0, 20.0, -h, h))
    for (x, z) in punkte():
        s = s.cut(B.zylinder_y(-20.0, 20.0, T["loch_d"], x, z))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

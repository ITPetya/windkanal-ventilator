# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 108: Beispielprofil NACA 0012, c = 40 mm, Spannweite 100 mm.

Das ist der Platzhalter für jedes Profil, das der Optimierer später
erzeugt: die Kontur kommt aus params/profil.py, alles andere
(Zungen, Stabkanäle, Hinterkantendicke) ist für jedes Profil gleich.

Aufbau:
  Z = -50 bis +50   aerodynamische Kontur, Hinterkante 0,6 mm
  Z = +50 bis +54   obere Zunge, greift in die obere Endscheibe
  Z = -54 bis -50   untere Zunge, greift in die untere Endscheibe
  zwei Kanäle Ø3,15 bei 25 % und 40 % Tiefe für die Stahlstäbe Ø3

Drucklage: stehend, Spannweite = Druckrichtung Z. Dann sind beide
Stabkanäle senkrechte Löcher (kein Stützmaterial), die Hinterkante ist
eine durchgehende Wand, und die Schichtstufen liegen quer zur
Strömung statt längs (ANNAHME 19/20).
"""

import pathlib
import sys

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from params import profil               # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Beispielprofil"
PR = P.PROFIL


def kontur_solid(pts, x_le, z0, z1):
    """Geschlossener Polygonzug, in Z extrudiert."""
    verschoben = [(x_le + x, y) for x, y in pts]
    return (cq.Workplane("XY").workplane(offset=z0)
            .polyline(verschoben).close().extrude(z1 - z0))


def build(tc=None, m=0.0, p_camber=0.4, x_le=None):
    tc = PR["tc_example"] if tc is None else tc
    x_le = PR["x_le"] if x_le is None else x_le
    c = PR["chord"]
    pts = profil.kontur(chord=c, tc=tc, m=m, p=p_camber, te=PR["te"], n=90)
    span = PR["span"]
    s = kontur_solid(pts, x_le, -span / 2.0, span / 2.0)
    # Zungen oben und unten
    lx, ty, hz = PR["zunge"]
    xz = x_le + PR["axis_rel"] * c + PR["zunge_x"]
    for z0 in (span / 2.0, -span / 2.0 - hz):
        s = s.union(B.quader(xz - lx / 2, xz + lx / 2, -ty / 2, ty / 2, z0, z0 + hz))
    # Stabkanäle durch die ganze Spannweite und die Zungen
    for xr in PR["stab_x_rel"]:
        s = s.cut(B.zylinder_z(-span / 2.0 - hz - 1.0, span + 2 * hz + 2.0,
                               PR["stab_bohrung"], x_le + xr * c, 0.0))
    return s


if __name__ == "__main__":
    s = build()
    k = B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])
    print(f"Masse PLA {k['masse_pla']:.1f} g, Zunge bei X = "
          f"{PR['x_le'] + PR['axis_rel'] * PR['chord'] + PR['zunge_x']:.1f}")

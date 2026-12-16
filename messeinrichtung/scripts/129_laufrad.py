# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 129: Laufrad der Umlenkrolle (12 Stück).

Ring mit V-Rille, auf ein Kugellager 683 (3 x 7 x 3) gepresst, das auf
einer Schraube M3 als Achse läuft. Die Kalibrierschnur (Dyneema 0,2)
liegt im Rillengrund Ø11; die Achse sitzt so, dass die Oberkante des
Rillengrunds genau auf der Schnurhöhe der Kerben im Kalibrierkreuz liegt
(P.ROLLE["achse_z"]). Dann läuft die Schnur waagerecht, und die
Gewichtskraft kommt ohne Kosinusfehler in der Waage an.

Warum ein Kugellager und kein gedrucktes Loch: Reibung in der Rolle
ist eine Hysterese in der Kalibrierung (Last auf und ab). Mit 683 bleibt
sie nach Herstellerangaben unter 0,1 % der Last; die Abnahme in Stufe 1
misst sie (Hysterese, Kriterium K1-4 in docs/Bauplan.md).

Drucklage: flach, eine Stirnseite auf dem Bett. Die Rille hat
45-Grad-Flanken und druckt ohne Stützen.

Lagen (für die Baugruppe): ort = ("leiste", sy, x) an einer Rollenleiste
oder ("haenger", sx, y) an einem Rollenhänger.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

import cadquery as cq                   # noqa: E402

NAME = "Laufrad"
R = P.ROLLE


def form():
    """Laufrad um die Z-Achse, Mitte im Ursprung."""
    b = R["breite"]
    ri, rg, ra = R["lager_d"] / 2.0, R["rille_d"] / 2.0, R["rand_d"] / 2.0
    tief = ra - rg
    # Querschnitt (r, z): Rand - 45-Grad-Flanke - Rillengrund - Flanke - Rand
    z_unten = -tief
    pts = [(ri, -b / 2), (ra, -b / 2), (ra, z_unten), (rg, 0.0), (ra, tief),
           (ra, b / 2), (ri, b / 2)]
    if z_unten < -b / 2 + 0.5:
        raise ValueError("Laufrad zu schmal für die Rille")
    return cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))


def build(ort=None):
    s = form()
    if ort is None:
        return s
    art, sg, pos = ort
    if art == "leiste":
        # Achse in X, bei Y = sg * achse_y, Z = achse_z
        s = s.rotate((0, 0, 0), (0, 1, 0), 90.0)
        return s.translate((pos, sg * P.ROLLENLEISTE["achse_y"], R["achse_z"]))
    # Rollenhänger: Achse in Y, bei X = Strebe - Abstand
    x_strebe = P.PORTAL["x_legs"][1] if sg > 0 else P.PORTAL["x_legs"][0]
    xa = x_strebe - sg * P.ROLLENHAENGER["achse_x_abstand"]
    s = s.rotate((0, 0, 0), (1, 0, 0), 90.0)
    return s.translate((xa, pos, R["achse_z"]))


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

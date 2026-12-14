# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 106: obere Endscheibe Ø80 x 6.

Sitzt bündig in der Deckentasche, geklemmt auf dem unteren Ende der
Modellwelle Ø8 (Klemmschlitz mit einer M3-Schraube). In der Unterseite
die Tasche für die Zunge des Profils, 15 mm hinter der Drehachse, damit
die Wellenbohrung frei bleibt.

Die Scheibe ist ein Dauerteil: beim Profilwechsel bleibt sie auf der
Welle, das Profil wird nur 4 mm nach unten aus der Tasche gezogen.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Endscheibe_oben"
E = P.ENDSCHEIBE


def build(x=None):
    x = P.X_MODEL if x is None else x
    z0, z1 = P.Z_CEIL, P.Z_CEIL + E["t"]
    s = B.zylinder_z(z0, E["t"], E["d"], x, 0.0)
    s = s.cut(B.zylinder_z(z0 - 1.0, E["t"] + 2.0, E["shaft_fit"], x, 0.0))
    s = s.cut(B.zungentasche(x, z0, True))
    s = s.cut(B.klemmschlitz_z(x, z0 - 1.0, z1 + 1.0))
    s = s.edges(">Z").chamfer(0.5)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

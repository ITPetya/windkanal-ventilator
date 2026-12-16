# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 127: Wellensperre (nur Stufe 1 des Bauplans).

In Stufe 1 hängt die Waage ohne Winkelantrieb am Portal. Damit das
Kalibrierkreuz ein Moment in die Waage leiten kann, muss die Welle
gegen den Messrahmen gesperrt sein, und zwar so, wie es später das
selbsthemmende Schneckengetriebe tut: als **innere** Verbindung
zwischen Welle und Messrahmen, ohne Weg zum Festrahmen oder zum Tisch.

Aufbau: Klemmnabe auf der Welle an der Stelle des Schneckenrades
(Z_WHEEL), ein Arm nach -X und ein Zapfen Ø12,9, der in den Sitz des
Außenlagers 686 im Messrahmen greift (Ø13). Kein Eingriff in Teil 113,
keine Schraube in den Messrahmen. In Stufe 2 wird die Sperre gegen
Schneckenrad und Schnecke getauscht.

Drucklage: Unterseite (Z_WHEEL - 6,5) auf dem Bett. Der Zapfen ist
unten abgeflacht und steht damit auf dem Bett.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Wellensperre"
S = P.WELLENSPERRE


def build():
    X = P.X_MODEL
    ym = P.SCHNECKE["achsabstand"]
    zm = P.Z_WHEEL
    h = S["hoehe"]
    z0, z1 = zm - h / 2.0, zm + h / 2.0
    x_block = X - 19.0                    # stromabwärtige Fläche des Außenlagerbocks
    s = B.zylinder_z(z0, h, S["nabe_d"], X, 0.0)
    # Arm von der Nabe zum Lagerbock, in Y um die Schneckenachse
    s = s.union(B.quader(x_block, X + 2.0, 4.0, ym + 6.5, z0, z1))
    # Zapfen in den Lagersitz Ø13, unten auf z0 abgeflacht
    zapfen = B.zylinder_x(x_block - S["zapfen_l"], S["zapfen_l"], S["zapfen_d"], ym, zm)
    zapfen = zapfen.intersect(B.quader(x_block - S["zapfen_l"] - 1.0, x_block,
                                       ym - 10.0, ym + 10.0, z0, z1))
    s = s.union(zapfen.edges("<X").chamfer(0.6))
    # Klemmohr nach +X mit Schlitz und Schraube M3 in Y
    ol, ob = S["ohr"]
    s = s.union(B.quader(X, X + ol, -ob / 2.0, ob / 2.0, z0, z1))
    s = s.cut(B.zylinder_z(z0 - 1.0, h + 2.0, P.ENDSCHEIBE["shaft_fit"], X, 0.0))
    s = s.cut(B.quader(X, X + ol + 1.0, -S["schlitz"] / 2.0, S["schlitz"] / 2.0,
                       z0 - 1.0, z1 + 1.0))
    xs = X + ol - 5.0
    s = s.cut(B.zylinder_y(-ob / 2.0 - 1.0, ob + 2.0, P.FASTENER_M3["clearance_hole_d"], xs, zm))
    # Sechskant M3 (SW 5,5) als Tasche auf der -Y-Seite
    s = s.cut(B.quader(xs - 3.2, xs + 3.2, -ob / 2.0 - 1.0, -ob / 2.0 + 2.6,
                       zm - 3.2, zm + 3.2))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

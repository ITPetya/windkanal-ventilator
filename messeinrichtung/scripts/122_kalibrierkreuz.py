# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 122: Kalibrierkreuz.

Steckt wie ein Profil in der oberen Endscheibe (gleiche Zunge) und
trägt auf Höhe der Kanalachse ein Kreuz mit Kerben bei r = 20 und
40 mm. Über die Kerben laufen Schnüre zu Prüfgewichten; die Rollen
(Kugellager 683) werden am offenen Fensterrahmen festgeklemmt, die
Scheibe ist beim Kalibrieren ausgebaut.

Damit lassen sich alle drei Kanäle einzeln belasten:
  Auftrieb      Schnur in Y, Gewicht 510 g  (5,0 N)
  Widerstand    Schnur in X, Gewicht 15 g   (0,15 N)
  Moment        zwei Schnüre gegenläufig bei r = 40 mm
Jedes Teil passt durch das Fenster Ø90, das Kreuz ist 80 mm lang.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Kalibrierkreuz"
K = P.KALIBRIER


def build(x=None):
    x = P.X_MODEL if x is None else x
    lx, ty, hz = P.PROFIL["zunge"]
    xz = x + P.PROFIL["zunge_x"]
    kx, ky, kt = K["kreuz"]
    s = B.quader(xz - lx / 2, xz + lx / 2, -ty / 2, ty / 2,
                 P.Z_CEIL, P.Z_CEIL + hz)
    s = s.union(B.quader(xz - 6.0, xz + 6.0, -ty / 2, ty / 2, kt / 2, P.Z_CEIL))
    s = s.union(B.quader(x - kx / 2, x + kx / 2, -6.0, 6.0, -kt / 2, kt / 2))
    s = s.union(B.quader(x - 6.0, x + 6.0, -ky / 2, ky / 2, -kt / 2, kt / 2))
    # Kerben für die Schnüre
    for r in (20.0, 40.0):
        for sg in (-1.0, 1.0):
            s = s.cut(B.quader(x + sg * r - 0.6, x + sg * r + 0.6,
                               -7.0, 7.0, kt / 2 - 1.5, kt / 2 + 1.0))
            s = s.cut(B.quader(x - 7.0, x + 7.0, sg * r - 0.6, sg * r + 0.6,
                               kt / 2 - 1.5, kt / 2 + 1.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

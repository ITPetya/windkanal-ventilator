# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 105: Nullwinkellehre.

Wird anstelle eines Profils in die obere Endscheibe gesteckt und
trägt einen Hebel von 80 mm Länge auf Höhe der Kanalachse. Die Höhe
seiner beiden Enden über dem Kanalboden wird mit dem Messschieber
durch das Fenster gemessen; gleiche Höhe heißt alpha = 0
(Konzept 7, Nullpunkt ohne Sichtlinie auf das Profil).

Auflösung: 0,05 mm Messunsicherheit auf 80 mm Hebel = 0,04 Grad,
also feiner als die Wiederholbarkeit des Zungensitzes (0,14 Grad).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Nullwinkellehre"
HEBEL = 80.0


def build(x=None):
    x = P.X_MODEL if x is None else x
    lx, ty, hz = P.PROFIL["zunge"]
    xz = x + P.PROFIL["zunge_x"]
    s = B.quader(xz - lx / 2, xz + lx / 2, -ty / 2, ty / 2,
                 P.Z_CEIL, P.Z_CEIL + hz)
    # Steg von der Zunge bis zur Kanalachse
    s = s.union(B.quader(xz - 6.0, xz + 6.0, -ty / 2, ty / 2, 5.0, P.Z_CEIL))
    # Hebel auf Höhe der Kanalachse
    s = s.union(B.quader(x - HEBEL / 2, x + HEBEL / 2, -6.0, 6.0, 0.0, 10.0))
    # Messmarken: zwei Kerben an den Hebelenden
    for sx in (-1.0, 1.0):
        s = s.cut(B.quader(x + sx * HEBEL / 2 - sx * 5.0 - 0.5,
                           x + sx * HEBEL / 2 - sx * 5.0 + 0.5,
                           -7.0, 7.0, 9.0, 10.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

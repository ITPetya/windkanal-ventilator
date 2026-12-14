# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 120: Traversenarm mit Sondenhalter.

Dreht um die senkrechte Achse bei X = 250 und führt die Nachlaufsonde
bei X = 150 auf einem Radius von 100 mm quer durch den Nachlauf
(+-13 Grad = +-22,5 mm in Y, Konzept 5). Der Arm liegt stromabwärts
der Sonde, der Querschnitt 8 x 12 mm ist in Strömungsrichtung
gestreckt.

Die Druckleitung läuft im Arm (Ø1,3) bis zur Nabe und von dort nach
oben durch die hohle Traversenachse (Rohr 6 x 1) aus dem Kanal heraus.
Damit gibt es keine Schlauchdurchführung in der Wand.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Traversenarm"
TR = P.TRAVERSE


def build():
    xp = P.X_TRAVERSE_PIVOT
    xt = P.X_TRAVERSE_TIP
    ay, az = TR["arm"][1], TR["arm"][0]
    s = B.quader(xt + 10.0, xp, -ay / 2, ay / 2, -az / 2, az / 2)
    s = s.union(B.zylinder_z(-az / 2, az, 14.0, xp, 0.0))
    # Sondenhalter
    s = s.union(B.zylinder_x(xt + 8.0, 14.0, 6.0, 0.0, 0.0))
    s = s.edges("|Z").fillet(1.5)
    # Nabe und Klemmung
    s = s.cut(B.zylinder_z(-az / 2 - 1.0, az + 2.0, TR["shaft_d"] + 0.1, xp, 0.0))
    s = s.cut(B.quader(xp, xp + 8.0, -0.6, 0.6, -az / 2 - 1.0, az / 2 + 1.0))
    s = s.cut(B.zylinder_y(-8.0, 16.0, P.FASTENER_M3["clearance_hole_d"],
                           xp + 5.0, 0.0))
    # Druckleitung: waagerecht im Arm, dann nach oben in die Achse
    s = s.cut(B.zylinder_x(xt + 6.0, xp - xt - 6.0, 1.3, 0.0, 0.0))
    s = s.cut(B.zylinder_z(-1.0, az, 1.3, xp - 3.0, 0.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

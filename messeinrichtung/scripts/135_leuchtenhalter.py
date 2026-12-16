# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 135: Leuchtenhalter (2 Stück, Bauplan Stufe 6).

Bügel unter den oberen (oder unteren) zwei Schrauben des Fensterrahmens
104, mit einem Flügel, der 35 Grad gegen die Fensterebene geneigt ist.
Auf seine Innenfläche wird ein LED-Streifen 12 V (8 ... 10 mm breit,
selbstklebend) geklebt. Das Licht fällt schräg durch das Fenster auf
Profil und Fäden; die Kamera sieht dadurch keine Spiegelung der Leuchte
in der Scheibe (Reflexionswinkel 35 Grad liegt neben der Sichtachse).

Der Bügel liegt außerhalb der Fensteröffnung Ø84 (Steg bei |Z| 42 bis
50); die Schrauben M3 des Rahmens werden durch 5 mm längere ersetzt.

Sicherheit: nur 12-V-Streifen an einem Steckernetzteil mit CE-Zeichen,
nicht über 10 W je Halter (Erwärmung des PETG unter 50 Grad).

Drucklage: Anlagefläche am Rahmen auf dem Bett.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Leuchtenhalter"
F = P.FENSTER
L = P.LEUCHTE


def build(oben=True):
    xm = P.X_MODEL
    y0 = -(P.MS["w"] / 2.0 + F["wall"] + F["frame_t"])      # -64, Außenfläche Rahmen
    y1 = y0 - L["t"]
    zs = F["screw_z"][2]                                    # 38
    sx = F["screw_x"]
    s = B.quader(xm - sx - 6.0, xm + sx + 6.0, y1, y0, 44.0, 52.0)
    for a in (-sx, sx):
        s = s.union(B.quader(xm + a - 6.0, xm + a + 6.0, y1, y0, zs - 6.0, 52.0))
        s = s.cut(B.zylinder_y(y1 - 1.0, L["t"] + 2.0, P.FASTENER_M3["clearance_hole_d"],
                               xm + a, zs))
    # Flügel: von der Oberkante des Stegs nach außen (-Y), Außenkante höher
    w = L["laenge"]
    fl = B.quader(xm - w / 2, xm + w / 2, y1 - 22.0, y1, 49.0, 52.0)
    fl = fl.rotate((0, y1, 52.0), (1, y1, 52.0), -L["neigung"])
    s = s.union(fl)
    # Keil zwischen Steg und Flügel (sonst berühren sie sich nur in einer Kante)
    s = s.union(B.quader(xm - w / 2, xm + w / 2, y1 - 4.0, y1, 46.0, 52.0)
                .intersect(B.quader(xm - w / 2, xm + w / 2, y1 - 4.0, y1, 40.0, 60.0)
                           .cut(fl.translate((0, 0, 3.0)))))
    if not oben:
        s = s.mirror("XY")
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

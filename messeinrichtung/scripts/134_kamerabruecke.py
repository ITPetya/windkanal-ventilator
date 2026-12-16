# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 134: Kamerabrücke (Bauplan Stufe 6).

Leiste an den Außenflächen der zwei Portalbeine auf der Fensterseite
(Y = -130), mit je einer Schraube M5 und Nutstein, und ein Arm nach -Y
bis Y = -205. Am Ende eine Bohrung Ø6,6 für eine Stativschraube 1/4"
von unten; darauf ein kleiner Kugelkopf und das Telefon oder die
Webcam. Die Kamera steht damit 150 mm vor der Fensterscheibe, mitten
vor dem Fenster (X = 70), auf Höhe der Kanalachse.

Warum am Portal und nicht am Kanal: das Portal steht auf dem Tisch, an
ihm hängt nur die Waage über die Pendeldrähte. Die Kamera wackelt so
nicht mit dem Kanal (Ventilatorschwingung), und der Kanal bekommt keine
Last. Die Leiste liegt unter der Rollenleiste (Z = -104 bis -84) und
bleibt in den Kraftmessungen angebaut; die Kamera wird abgenommen.

Drucklage: Anlagefläche (Y = -130) auf dem Bett.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Kamerabruecke"
K = P.KAMERA
PO = P.PORTAL


def build():
    x0 = PO["x_legs"][0] - PO["profil"][0] / 2.0
    x1 = PO["x_legs"][1] + PO["profil"][0] / 2.0
    y0 = -(PO["y_leg"] + PO["profil"][1] / 2.0)          # -130
    y1 = y0 - K["bruecke_t"]
    za, zb = K["bruecke_z"]
    s = B.quader(x0, x1, y1, y0, za, zb)
    ax0, ax1 = K["arm_x"]
    az0, az1 = K["arm_z"]
    s = s.union(B.quader(ax0, ax1, K["arm_y"] - 12.0, y1 + 1.0, az0, az1))
    # Rippe unter dem Arm gegen Biegung, 45 Grad auslaufend in die Leiste
    s = s.union(B.quader(P.X_MODEL - 3.0, P.X_MODEL + 3.0, K["arm_y"] - 12.0, y1 + 1.0,
                         az1 - 1.0, zb))
    for xl in PO["x_legs"]:
        s = s.cut(B.zylinder_y(y1 - 1.0, K["bruecke_t"] + 2.0, 5.3, xl, K["schraube_z"]))
        s = s.cut(B.zylinder_y(y1 - 1.0, 5.0, 9.6, xl, K["schraube_z"]))
    s = s.cut(B.zylinder_z(az0 - 1.0, 30.0, K["stativ_d"], P.X_MODEL, K["arm_y"] - 4.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

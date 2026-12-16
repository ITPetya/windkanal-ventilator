# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 130: Rollenhänger (2 Stück, nur Stufe 1 des Bauplans).

Hängt an einer Portalstrebe 116 (bei X = 150 oder X = -10) und trägt
vier Umlenkrollen mit Achse in Y bei Y = -40, -20, 20, 40, genau in der
Flucht der Kerben am Y-Arm des Kalibrierkreuzes. Damit lassen sich
Kräfte in X auflegen (Widerstand):

  Widerstand  zwei Schnüre bei Y = +20 und -20 (oder +-40) nach +X mit
              gleichen Gewichten: Kraft durch die Achse, Moment 0
  negativ     dasselbe am Hänger bei X = -10

Aufbau: je Seite (Y = +-52) ein Bügel aus zwei Stäben vor und hinter
dem Strebenbalken, oben mit einem Steg über den Balken gelegt; unten
ein Querträger bei Z = -20 bis -12 mit den Rollengabeln. Die Gabeln
sind zweiteilig, damit die Gewichtsschnur zwischen ihren Zinken nach
unten ablaufen kann.

Im Kanal (ab Stufe 3) gibt es für Kräfte in X keinen Weg durch das
Fenster; der Hänger ist nur für den Tischaufbau. Die Matrix aus Stufe 1
bleibt gültig, im Kanal werden Auftrieb und Moment nachgeprüft.

Drucklage: Querträger unten (Z = -20 auf dem Bett), Bügel stehend.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Rollenhaenger"
H = P.ROLLENHAENGER
R = P.ROLLE


def build(sx=1.0):
    """Hänger an der Strebe bei X = 150; sx = -1 spiegelt auf X = -10."""
    xs = P.PORTAL["x_legs"][1]
    xa = xs - H["achse_x_abstand"]
    za, zb = H["traeger_z"]
    z_balken = (95.0, 110.0)              # Balken der Strebe 116
    bx0, bx1 = xs - 15.0, xs + 15.0
    t = 5.0
    yb, bt = H["band_y"], 8.0
    # Querträger
    s = B.quader(bx0 - t, bx1 + t, -(yb + bt), yb + bt, za, zb)
    # Bügel je Seite: zwei Stäbe und der Steg über dem Balken
    for sg in (-1.0, 1.0):
        y0, y1 = sg * yb, sg * (yb + bt)
        for xa_, xb_ in ((bx0 - t, bx0), (bx1, bx1 + t)):
            s = s.union(B.quader(xa_, xb_, y0, y1, za, z_balken[1] + 6.0))
        s = s.union(B.quader(bx0 - t, bx1 + t, y0, y1, z_balken[1], z_balken[1] + 6.0))
    # Rollengabeln: zwei Zinken je Rolle, L-förmig
    halb = R["breite"] / 2.0 + R["spiel"]
    z_top = R["achse_z"] + 4.5
    for yr in H["rollen_y"]:
        for sg in (-1.0, 1.0):
            w0, w1 = yr + sg * halb, yr + sg * (halb + R["wange"])
            s = s.union(B.quader(xa - 7.0, bx0, w0, w1, za, zb))
            s = s.union(B.quader(xa - 7.0, xa + 7.0, w0, w1, za, z_top))
        s = s.cut(B.zylinder_y(yr - halb - R["wange"] - 1.0,
                               2.0 * (halb + R["wange"]) + 2.0, R["achse_d"] + 0.1,
                               xa, R["achse_z"]))
    if sx < 0:
        s = s.rotate((P.X_MODEL, 0, 0), (P.X_MODEL, 0, 1), 180.0)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

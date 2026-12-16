# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 128: Rollenleiste (2 Stück, eine je Seite).

Leiste an den Außenflächen der zwei Portalbeine einer Seite (Y = +-130),
mit je einer Schraube M5 und einem Nutstein in der Nut des Beins. Sie
trägt vier Umlenkrollen (Laufrad 129 auf Lager 683, Achse M3) bei
X = 70 -+ 20 und 70 -+ 40, genau gegenüber den Kerben des
Kalibrierkreuzes (Teil 122). Damit lassen sich Kräfte in Y auflegen:

  Auftrieb  zwei Schnüre auf derselben Seite, X = 30 und 110 (oder 50
            und 90), gleiche Gewichte: Kraft durch die Achse, Moment 0
  Moment    eine Schnur je Seite, X = 110 nach +Y und X = 30 nach -Y:
            reines Moment F * 80 mm
  gemischt  eine Schnur allein: Kraft und Moment F * r

Die Lage der Rollen folgt aus den Beinen und die aus den Bohrungen des
Querhaupts 117. Gemessen am Abstand Kreuz bis Rolle (100 mm) machen
0,3 mm Lagefehler 0,17 Grad Schnurrichtung, also 0,3 % Querlast. Das
liegt unter der Grenze für das Übersprechen und wird in der Abnahme
mit der Umschlagmessung geprüft (docs/Bauplan.md, K1-6).

Die Leiste auf der Fensterseite (-Y) verdeckt das Fenster unterhalb
Z = -20: für Stufe 6 wird sie abgenommen (zwei Schrauben).

Drucklage: Innenseite (Anlage am Bein, |Y| = 130) auf dem Bett, die
Rollengabeln stehen senkrecht. Die Gewichtsschnur läuft bei
|Y| = 145,5 ab, also 3,5 mm außerhalb der Leiste. Für die Leiste auf der -Y-Seite wird dieselbe Datei
verwendet (um 180 Grad gedreht).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Rollenleiste"
L = P.ROLLENLEISTE
R = P.ROLLE
PO = P.PORTAL


def build(sy=1.0):
    x0 = PO["x_legs"][0] - PO["profil"][0] / 2.0
    x1 = PO["x_legs"][1] + PO["profil"][0] / 2.0
    ya, yb = L["y0"], L["y0"] + L["dicke"]
    za, zb = L["z"]
    s = B.quader(x0, x1, ya, yb, za, zb)
    # Gabeln: zwei Wangen je Rolle, von der Leiste bis über die Achse
    halb = R["breite"] / 2.0 + R["spiel"]
    ya_g, yb_g = ya, L["achse_y"] + 6.0
    z_top = R["achse_z"] + 4.5
    for xr in L["rollen_x"]:
        for sg in (-1.0, 1.0):
            w0 = xr + sg * halb
            w1 = xr + sg * (halb + R["wange"])
            s = s.union(B.quader(w0, w1, ya_g, yb_g, zb - 1.0, z_top))
        s = s.cut(B.zylinder_x(xr - halb - R["wange"] - 1.0,
                               2.0 * (halb + R["wange"]) + 2.0, R["achse_d"] + 0.1,
                               L["achse_y"], R["achse_z"]))
    # Befestigung: M5 mit Nutstein in die Außennut jedes Beins
    for xl in PO["x_legs"]:
        s = s.cut(B.zylinder_y(ya - 1.0, L["dicke"] + 2.0, 5.3, xl, L["schraube_z"]))
        s = s.cut(B.zylinder_y(yb - 4.0, 5.0, 9.6, xl, L["schraube_z"]))
    if sy < 0:
        s = s.rotate((P.X_MODEL, 0, 0), (P.X_MODEL, 0, 1), 180.0)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

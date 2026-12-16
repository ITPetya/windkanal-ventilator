# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 136: Anschlagjoch (am Messrahmen 113, Rev. 3).

Flache Leiste an der Außenfläche der Rückplatte des Messrahmens
(Y = -30), oben über die ganze Breite, mit einem Bein nach unten zur
Widerstandsanlenkung. Trägt:

  vorn (X = 27)    Auge mit Bohrung Ø6,4 auf dem vorderen Zugstab Ø6:
                   der Anschlag der Waage, 0,20 mm Weg in jeder
                   waagerechten Richtung
  hinten (X = 113) Auge mit Bohrung Ø7,0 auf dem hinteren Zugstab:
                   nur Verdrehsicherung
  unten            Auge für das Stabgelenk der Widerstandszelle
                   (Bohrung Ø0,9 in X, bei Y = -38,65, Z = 165)

Bis Rev. 2 waren diese Augen an den Messrahmen angeformt. Sie ragten
16 mm unter seine Rückplatte, und die Drucklage "auf der Rückplatte"
war damit nicht druckbar. Als eigenes Teil liegt das Joch flach auf
dem Bett, und alle Augen wachsen senkrecht nach oben.

Befestigung: drei Schrauben M3 x 12 ISO 4762 in Einsätze der
Rückplatte. Die Kräfte am Joch sind klein (Anschlag höchstens 4 N,
Widerstand höchstens 1 N) gegen etwa 3 x 400 N Klemmkraft; die Fuge
rutscht nicht und bringt keine Hysterese in die Messung. Das prüft die
Abnahme in Stufe 1 (Hysterese nach Anschlagberührung, K1-9).

Drucklage: Anlagefläche (Y = -30) auf dem Bett.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Anschlagjoch"
W = P.WAAGE
J = P.ANSCHLAGJOCH
X = P.X_MODEL


def build():
    Y0 = W["rueckplatte_y"][0]              # -30
    yb = Y0 - J["dicke"]                    # -34
    za, zb = J["z_leiste"]
    ft = W["frame"][2]
    xa, xb = X - W["zugstab_x"] - 8.0, X + W["zugstab_x"] + 8.0
    s = B.quader(xa, xb, yb, Y0, za, zb)
    # zwei Augen auf den Zugstäben
    for sx, d in ((-1.0, W["stop_bohrung"]), (1.0, W["stop_lose"])):
        xs = X + sx * W["zugstab_x"]
        s = s.union(B.quader(xs - 8.0, xs + 8.0, W["zugstab_y"] - 6.0, yb,
                             P.Z_FRAME_TOP - ft, P.Z_FRAME_TOP))
        s = s.cut(B.zylinder_z(P.Z_FRAME_TOP - ft - 1.0, ft + 2.0, d, xs, W["zugstab_y"]))
    # Bein und Auge der Widerstandsanlenkung
    xd, yd, zd = W["lug_drag"]
    s = s.union(B.quader(xd - 6.0, xd + 6.0, yb, Y0, zd - 5.0, za + 1.0))
    s = s.union(B.quader(xd - 6.0, xd + 6.0, yd - 2.0, yb, zd - 5.0, zd + 5.0))
    s = s.cut(B.zylinder_x(xd - 7.0, 14.0, W["stab_d"] + 0.3, yd, zd))
    # Schrauben M3, Köpfe außen
    for (xe, ze) in J["schrauben"]:
        s = s.cut(B.zylinder_y(yb - 1.0, J["dicke"] + 2.0,
                               P.FASTENER_M3["clearance_hole_d"], xe, ze))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

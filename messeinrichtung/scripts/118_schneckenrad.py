# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 118: Schneckenrad z = 20, Modul 1, auf der Modellwelle.

Mit der Schnecke (Teil 119) ergibt das 1:20 und Selbsthemmung
(Steigungswinkel 4,09 Grad, tan = 0,071 gegen mu = 0,2, Konzept 7).
Ein Vollschritt des NEMA14 dreht das Modell um 1,8/20 = 0,09 Grad.
"""

import math
import pathlib
import sys

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Schneckenrad"
S = P.SCHNECKE


def build():
    m = S["modul"]
    z = int(S["z_rad"])
    r_t = m * z / 2.0                     # Teilkreis 10
    r_k = r_t + m                         # Kopf 11
    r_f = r_t - 1.2 * m                   # Fuß 8,8
    bw = S["breite_rad"]
    x, zc = P.X_MODEL, P.Z_WHEEL
    tan_a = math.tan(math.radians(S["druckwinkel"]))
    s = B.zylinder_z(zc - bw / 2, bw, 2 * r_k, x, 0.0)
    # Zahnlücken als Trapeze (Erzeugung wie mit einem Zahnstangenwerkzeug)
    luecke = math.pi * m / 2.0
    r0, r1 = r_f - 0.4, r_k + 0.6
    w0 = luecke - 2 * (r_t - r0) * tan_a
    w1 = luecke + 2 * (r1 - r_t) * tan_a
    for i in range(z):
        a = 2 * math.pi * i / z
        pts = [(r0, -w0 / 2), (r1, -w1 / 2), (r1, w1 / 2), (r0, w0 / 2)]
        gedreht = [(px * math.cos(a) - py * math.sin(a),
                    px * math.sin(a) + py * math.cos(a)) for px, py in pts]
        verschoben = [(x + px, py) for px, py in gedreht]
        s = s.cut(cq.Workplane("XY").workplane(offset=zc - bw / 2 - 1.0)
                  .polyline(verschoben).close().extrude(bw + 2.0))
    # Kehlung mit dem Außendurchmesser der Schnecke
    s = s.cut(B.zylinder_x(x - 30.0, 60.0, S["kehlung"], S["achsabstand"], zc))
    # Nabe mit Klemmschlitz
    s = s.cut(B.zylinder_z(zc - bw / 2 - 1.0, bw + 2.0, P.ENDSCHEIBE["shaft_fit"], x, 0.0))
    s = s.cut(B.klemmschlitz_z(x, zc - bw / 2 - 1.0, zc + bw / 2 + 1.0, richtung=-1.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

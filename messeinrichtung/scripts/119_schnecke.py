# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 119: Schnecke, eingängig, Modul 1, Teilkreis Ø14.

Steigung = pi * m = 3,1416 mm, Steigungswinkel 4,09 Grad. Achse in X,
Achsabstand 17 mm zum Rad. Links die Bohrung Ø5 für die Motorwelle mit
zwei Klemmschrauben, rechts ein Zapfen Ø6 im Lager 686 des Messrahmens,
damit die Schnecke nicht fliegend auf der Motorwelle sitzt.

Gedruckt liegend wäre das Gewinde treppig; gedruckt stehend (Achse =
Druckrichtung) ist jede Schicht ein Kreisring mit Vorsprung, also
stützfrei. Siehe docs/Montage.md.
"""

import pathlib
import sys

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Schnecke"
S = P.SCHNECKE


def build():
    m = S["modul"]
    r_t = S["d_schnecke"] / 2.0          # 7
    r_k, r_f = r_t + m, r_t - 1.2 * m
    lead = P.SCHNECKE["lead"]
    laenge = S["laenge_schnecke"]
    axial = lead / 2.0                   # Zahndicke axial am Teilkreis
    tan_a = 0.364                         # tan 20 Grad
    w_k = axial - 2 * m * tan_a
    w_f = axial + 2 * 1.2 * m * tan_a
    # Kern
    s = (cq.Workplane("XY").circle(r_f).extrude(laenge))
    helix = cq.Wire.makeHelix(lead, laenge, r_t)
    prof = (cq.Workplane("XZ").center(r_t, 0)
            .polyline([(-w_f / 2, -1.2 * m), (w_f / 2, -1.2 * m),
                       (w_k / 2, m), (-w_k / 2, m)]).close())
    gang = prof.sweep(cq.Workplane(obj=helix), isFrenet=True)
    s = s.union(gang)
    s = s.intersect(cq.Workplane("XY").circle(r_k).extrude(laenge))
    # Wellen: Motorseite Ø5 mit Klemmung, Lagerseite Zapfen Ø6
    s = s.union(cq.Workplane("XY").workplane(offset=laenge).circle(5.0).extrude(9.0))
    s = s.cut(cq.Workplane("XY").workplane(offset=laenge - 6.0)
              .circle(P.MOTOR["shaft_d"] / 2.0 + 0.05).extrude(16.0))
    s = s.union(cq.Workplane("XY").workplane(offset=-12.0)
                .circle(S["schaft_d"] / 2.0).extrude(12.0))
    # in die Einbaulage: Achse X, bei Y = Achsabstand, Z = Radebene
    s = s.rotate((0, 0, 0), (0, 1, 0), 90)
    s = s.translate((P.X_MODEL - laenge / 2.0, S["achsabstand"], P.Z_WHEEL))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

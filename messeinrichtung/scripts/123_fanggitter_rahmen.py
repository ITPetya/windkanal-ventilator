# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 123: Rahmen des Fanggitters (Rev. 2).

Eigenständiges Zwischenteil zwischen dem Austrittsflansch der
Messstrecke (oder der Versuchskammer) und dem Auslass. Es bleibt beim
Tausch der Messstrecke gegen die Versuchskammer eingebaut und schützt
den Ventilator in beiden Betriebsarten (Konzept 3.7).

Vorher war die Fangsicherung ein Klemmring am **Diffusoraustritt**
(Ø150). Dort war der Staudruck nur 32 % des Messstreckenstaudrucks, das
Gitter kostete 19 Pa. Jetzt steht es im vollen Staudruck und kostet
75 Pa, die Höchstgeschwindigkeit sinkt von 30,1 auf 28,6 m/s. Diese
Rechnung steht in `scripts/konzept_rechnung.py`, Abschnitt 7, und die
Begründung in `docs/Konzept.md` 3.7.

Aufbau: Der Rahmen (123) trägt den stromaufwärtigen Flansch mit
Dichtnut und hat auf seiner stromabwärtigen Fläche eine umlaufende
**Falznut**. Das Drahtgewebe wird 124 x 124 mm zugeschnitten und seine
Ränder um 8 mm nach stromauf abgekantet; der Falz greift in die Nut.
Die Klemmplatte (126) presst das Gewebe von hinten dagegen.

Warum ein Falz und keine reine Klemmung: Beim Aufprall zieht das
gespannte Gewebe seine Ränder **nach innen** (bis 1800 N bei 45 J). Eine
Reibklemmung mit acht M3 in gedrucktem PETG hält das nicht sicher, ein
Formschluss schon: die Innenwand der Nut (2,2 mm PETG, 8 mm hoch) nimmt
18 N/mm auf, also etwa 8 MPa Schub gegen 30 bis 40 MPa Festigkeit.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Fanggitter_Rahmen"
F = P.MS_FLANGE
FA = P.FANG


def build():
    x0 = P.MS["length"]                 # 280, Austrittsflansch der Messstrecke
    t = FA["rahmen_t"]
    s = B.quader(x0, x0 + t, -F["outer"] / 2, F["outer"] / 2,
                 -F["outer"] / 2, F["outer"] / 2)
    s = s.cut(B.kanal_innen(x0 - 1.0, x0 + t + 1.0))
    # acht Durchgangslöcher wie an jedem Flansch der Messstrecke
    for (a, b) in B.flanschlochkreis(F["bolt_rect"]):
        s = s.cut(B.zylinder_x(x0 - 1.0, t + 2.0, F["bolt_d"], a, b))
    # Dichtnut nur auf der stromaufwärtigen Fläche (Regel B6)
    s = s.cut(B.dichtnut_quadrat_x(x0, F["groove_rect"], nach_minus=False))
    # Zentrierstifte: stromauf Sackloch (nimmt den Stift der Messstrecke),
    # stromab Sackloch für den Stift zur Klemmplatte
    for (a, b) in F["dowel_at"]:
        s = s.cut(B.zylinder_x(x0, F["dowel_depth"], F["dowel_d"], a, b))
        s = s.cut(B.zylinder_x(x0 + t - F["dowel_depth"], F["dowel_depth"],
                               F["dowel_d"], a, b))
    # Falznut für den abgekanteten Gewebrand, von der Rückseite aus
    s = s.cut(B.dichtnut_quadrat_x(x0 + t, FA["falz_rect"], w=FA["falz_w"],
                                   d=FA["falz_tiefe"], nach_minus=True))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

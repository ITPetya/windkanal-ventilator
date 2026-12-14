# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 110: Waagengehäuse, Unterschale (Z = 62 bis 170).

Das Gehäuse ist die Antwort auf A1: es schließt die Waage, den
Winkelantrieb und das obere Wellenende dicht ein, damit durch den
Ringspalt der Welle keine Außenluft in den Kanal gezogen wird. Es steht
auf der Deckenverdickung von Modul A und ist **nicht** im Kraftpfad der
Waage: die Waage hängt am Portal, das daneben auf dem Tisch steht
(Konzept 3.8).

Besonderheiten:
  Fußflansch nach innen, 18 mm, 8 Schrauben in die Decke, Dichtnut
  liegt in der Decke;
  Stoßflansch nach außen, damit innen die volle Breite bleibt;
  Tülle Ø8 für den Entlastungsschlauch zum Diffusoreintritt;
  Kabeldurchführung Ø12 für Zellen, Motor, Geber und Berührungserkennung.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402
from scripts import _gehaeuse as GH     # noqa: E402

NAME = "Gehaeuse_Unterschale"
G = P.GEHAEUSE


def build():
    z0, z1 = P.Z_BOSS_TOP, P.Z_SHELL_JOINT
    ox, oy = G["outer"]
    bf = G["base_flange"]
    s = GH.schale(z0, z1, False, True)
    # Fußflansch nach innen
    s = s.union(B.quader(P.X_MODEL - ox / 2, P.X_MODEL + ox / 2,
                         -oy / 2, oy / 2, z0, z0 + 6.0)
                .cut(B.quader(P.X_MODEL - ox / 2 + bf, P.X_MODEL + ox / 2 - bf,
                              -oy / 2 + bf, oy / 2 - bf, z0 - 1.0, z0 + 7.0)))
    # Schrauben in die Decke
    bx, by = G["bolt_rect"]
    for (a, b) in [(bx / 2, by / 2), (-bx / 2, by / 2), (bx / 2, -by / 2),
                   (-bx / 2, -by / 2), (0.0, by / 2), (0.0, -by / 2),
                   (bx / 2, 0.0), (-bx / 2, 0.0)]:
        s = s.cut(B.zylinder_z(z0 - 1.0, 8.0, P.FASTENER_M3["clearance_hole_d"],
                               P.X_MODEL + a, b))
    s = GH.stossschrauben(s, z1, True)
    s = GH.stossnut(s, z1)
    # Tülle für den Entlastungsschlauch (stromabwärtige Wand)
    s = s.union(B.zylinder_x(P.X_MODEL + ox / 2 - 2.0, 14.0,
                             G["vent_hose_d"] + 4.0, 0.0, 145.0))
    s = s.cut(B.zylinder_x(P.X_MODEL + ox / 2 - 8.0, 22.0, G["vent_hose_d"],
                           0.0, 145.0))
    # Kabeldurchführung
    s = s.union(B.zylinder_x(P.X_MODEL - ox / 2 - 12.0, 14.0, 18.0, 0.0, 155.0))
    s = s.cut(B.zylinder_x(P.X_MODEL - ox / 2 - 13.0, 22.0, 12.0, 0.0, 155.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

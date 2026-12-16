# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 113: Messrahmen (bewegter Teil der Waage).

Trägt die Modellwelle in zwei Kugellagern 608 (Abstand 60 mm), das
Schneckenrad, den NEMA14 des Winkelantriebs, den Winkelgeber und die
vier Pendeldrähte. Verbunden mit dem Festrahmen ist er nur über die
drei Wägezellen; alles andere ist Luft.

Senkrechte Ordnung (alles global, Z = 0 ist die Kanalachse):
  100 bis 112   unterer Lagerbock, Lager 608 bei 105 bis 112
  112 bis 125   Auftriebszelle 1 (am Rahmen bei X = 35)
  130 bis 143   Auftriebszelle 2 (am Rahmen bei X = 105)
  160 bis 172   oberer Lagerbock
  165           Anlenkung der Widerstandszelle bei X = 90, Y = -38
  164 bis 200   NEMA14, Achse in X bei Y = +17, Z = 182
  177 bis 187   Schneckenrad
  194 bis 198   Geberplatine über dem Wellenende
  207 bis 217   Kopfplatte mit vier Drahtaugen und dem Anschlag

Drucklage: auf der Rückplatte liegend (Außenfläche Y = -30 auf dem
Bett, Druckrichtung +Y). Dann sind alle Wände senkrecht und die
einzigen Überhänge sind die runden Lagersitze und Bohrungen, die als
Kreise stützfrei drucken. Geprüft mit scripts/_schichtpruefung.py.
Rev. 3: Anschlag und Widerstandsauge auf Teil 136 (Anschlagjoch).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Messrahmen"
W = P.WAAGE
X = P.X_MODEL
Y0, Y1 = W["rueckplatte_y"]              # -30, -22


def _lagerbock(z0):
    """Block mit Sitz für ein Lager 608 (8 x 22 x 7)."""
    bx, h = W["bock"]
    s = B.quader(X - bx / 2, X + bx / 2, Y0, 17.0, z0, z0 + h)
    s = s.cut(B.zylinder_z(z0 + h - W["bearing_w"], W["bearing_w"] + 1.0,
                           W["bearing_od"], X, 0.0))
    s = s.cut(B.zylinder_z(z0 - 1.0, h + 2.0, 17.0, X, 0.0))
    return s


def build():
    x0, x1 = W["frame_x"]
    ft = W["frame"][2]
    s = B.quader(x0, x1, Y0, Y1, P.Z_FRAME_BOT, P.Z_FRAME_TOP)
    s = s.union(_lagerbock(P.Z_BEARING_1))
    s = s.union(_lagerbock(P.Z_BEARING_2))

    # Kopfplatte mit vier Drahtaugen, Anschlag und Wellendurchgang
    s = s.union(B.quader(x0, x1, Y0, 30.0, P.Z_FRAME_TOP - ft, P.Z_FRAME_TOP))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            s = s.cut(B.zylinder_z(P.Z_FRAME_TOP - ft - 1.0, ft + 2.0, 1.4,
                                   X + sx * W["pendel_x"], sy * W["pendel_y"]))
    # Anschlag, Verdrehsicherung und Widerstandsauge sitzen seit Rev. 3
    # auf dem Anschlagjoch 136, das von außen an die Rückplatte
    # geschraubt wird: sie ragten 16 mm unter die Rückplatte, und so
    # war die Drucklage "auf der Rückplatte" nicht druckbar (die
    # Rückplatte hätte 16 mm frei über dem Bett begonnen). Hier bleiben
    # nur drei Einsätze M3 in der Außenfläche der Rückplatte.
    for (xe, ze) in P.ANSCHLAGJOCH["schrauben"]:
        s = s.cut(B.zylinder_y(Y0 - 1.0, P.FASTENER_M3["insert_blind_depth"] + 1.0,
                               P.FASTENER_M3["insert_hole_d"], xe, ze))
    s = s.cut(B.zylinder_z(P.Z_FRAME_TOP - ft - 1.0, ft + 2.0, 10.0, X, 0.0))

    # Motorflansch bei X = 88 bis 93 und Außenlager der Schnecke.
    # Rev. 3: Motor um 45 Grad gedreht (P.motorschrauben), die Platte
    # reicht deshalb von Z_WHEEL - 25 bis an die Kopfplatte und in Y
    # 25 mm zu beiden Seiten der Motorachse. Die obere Rippe auf der
    # Motorseite entfällt (sie lag vor zwei Schraubenköpfen); die
    # verlängerte Platte verbindet stattdessen mit der Kopfplatte.
    sc = P.SCHNECKE
    ym = sc["achsabstand"]
    s = s.union(B.quader(X + 18.0, X + 23.0, ym - 25.0, ym + 25.0,
                         P.Z_WHEEL - 25.0, P.Z_FRAME_TOP - ft))
    s = s.cut(B.zylinder_x(X + 17.0, 7.0, P.MOTOR["flange_boss_d"] + 0.4, ym, P.Z_WHEEL))
    for (yb, zb) in P.motorschrauben():
        s = s.cut(B.zylinder_x(X + 17.0, 7.0, P.MOTOR["bolt_d"], yb, zb))
    s = s.union(B.quader(X - 26.0, X - 19.0, ym - 12.0, ym + 12.0,
                         P.Z_WHEEL - 12.0, P.Z_WHEEL + 12.0))
    s = s.cut(B.zylinder_x(X - 27.0, 9.0, P.TRAVERSE["bearing_d"], ym, P.Z_WHEEL))
    # zwei Rippen, in X unterbrochen, damit sie Lager und Zellen freilassen
    for zz, abschnitte in ((P.Z_WHEEL - 27.0, ((X - 26.0, X - 12.0), (X + 8.0, X + 23.0))),
                           (P.Z_WHEEL + 12.0, ((X - 26.0, X - 12.0),))):
        for xa, xb in abschnitte:
            s = s.union(B.quader(xa, xb, Y1 - 4.0, ym + 20.0, zz, zz + 5.0))
    # Weg für Schraube und Schlüssel der unteren Motorschraube (Y = 17,
    # Z = 163,6) am oberen Lagerbock vorbei; der Lagersitz Ø22 behält
    # 2,5 mm Wand in +Y.
    s = s.cut(B.quader(X - 17.5, X + 18.0, 13.5, 21.0, P.Z_BEARING_2 + 0.5,
                       P.Z_BEARING_2 + W["bock"][1] + 1.0))

    # Anlenkaugen der zwei Auftriebszellen (Stabgelenk in Y, je 30 mm)
    for xl, zl, yl in zip(W["lug_x"], W["zelle_lift_z"], W["lug_y"]):
        s = s.union(B.quader(xl - 7.0, xl + 7.0, Y1 - 6.0, yl + 2.0,
                             zl + 4.0, zl + 14.0))
        # Bohrung für das Stabgelenk, zur Zelle hin offen (bis Rev. 2
        # endete sie 1 mm vor der Stirn: ein geschlossener Hohlraum)
        s = s.cut(B.zylinder_y(Y1 - 7.0, yl - Y1 + 10.0, W["stab_d"] + 0.3,
                               xl, zl + 9.0))
    # Geberhalter über dem Wellenende
    s = s.union(B.quader(X - 15.0, X + 15.0, Y0, 2.0,
                         P.Z_ENCODER, P.Z_ENCODER + 4.0))
    s = s.cut(B.zylinder_z(P.Z_ENCODER - 1.0, 6.0, 10.0, X, 0.0))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

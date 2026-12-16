# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 132: Rauchsondenführung (Bauplan Stufe 6).

Block auf dem Anschlussfeld in der rechten Wand von Modul A (gegenüber
dem Fenster, X = 30, Z = -30). Führt das Messingrohr Ø2 x 0,25 der
Rauchsonde, dichtet es mit einem O-Ring 1 x 1 (Innen-Ø 1,0 ... 1,5,
gedehnt auf 2) und hält es mit einer Madenschraube M3 mit Kunststoff-
spitze (Nylon), die nur auf das Rohr drückt, ohne es zu quetschen.

Die Sonde im Kanal: Rohr in Y von der Wand bis Y = 0, dort um 90 Grad
nach oben bis Z = 0, an der Spitze nach +X gebogen. Der Rauch tritt
also auf halber Spannweite 0,7 c vor der Profilnase aus und streicht in
der Ebene des Fensters über das Profil. Eingebaut wird von innen durch
das offene Fenster (gebogenes Rohr passt nicht durch die Bohrung):
gerades Ende von innen durch die Wand, Führung von außen aufstecken,
Kragen an der Innenwand anlegen, Madenschraube anziehen.

Sicherheit: die Führung hält die Sonde so, dass sie nicht in den
Ventilator gezogen werden kann (Rohr mit Knick und Kragen größer als
die Bohrung). Rauchbetrieb nur bis 10 m/s (P.RAUCHSONDE["v_max"]).

Drucklage: Anlagefläche (Y = 62) auf dem Bett, die Bohrung steht
senkrecht.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

NAME = "Rauchsondenfuehrung"
R = P.RAUCHSONDE


def build():
    px, pz, pt = R["pad"]
    x, z = R["port_x"], R["port_z"]
    y0 = P.MS["w"] / 2.0 + P.MS["wall"] + pt          # 62, Außenfläche des Felds
    t = R["fuehrung_t"]
    s = B.quader(x - px / 2, x + px / 2, y0, y0 + t, z - pz / 2, z + pz / 2)
    # Bohrung für das Rohr, O-Ring-Senkung auf der Anlageseite
    s = s.cut(B.zylinder_y(y0 - 1.0, t + 2.0, R["bohrung_d"], x, z))
    o_t, o_d = R["oring"]
    s = s.cut(B.zylinder_y(y0 - 1.0, o_t + 1.0 - 0.2, o_d, x, z))
    # zwei Schrauben M3 in die Einsätze des Feldes, Köpfe versenkt
    for dz in (-R["schraube_dz"], R["schraube_dz"]):
        s = s.cut(B.zylinder_y(y0 - 1.0, t + 2.0, P.FASTENER_M3["clearance_hole_d"],
                               x, z + dz))
        s = s.cut(B.zylinder_y(y0 + t - 3.2, 4.2, 6.0, x, z + dz))
    # Madenschraube M3 von +X auf das Rohr: Kernloch für Gewinde in Kunststoff
    s = s.cut(B.zylinder_x(x - 0.5, px / 2 + 1.5, 2.5, y0 + t / 2.0, z))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

"""Teil 123: Klemmring der Fangsicherung.

Liegt zwischen dem stromabwärtigen Flansch von Modul B und dem
Austrittsdiffusor und klemmt das Stahldrahtgitter (Ø1,2 mm, Masche
22 mm) ein. Das Gitter fängt Teile, die sich im Kanal lösen, vor dem
Ventilator ab (Konzept 3.7).

Die Dichtnut liegt wie überall auf der stromaufwärtigen Fläche, also
dichtet der Ring gegen die glatte Fläche von Modul B und der Diffusor
gegen die glatte Rückseite des Rings.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402
from scripts import _messstrecke as M   # noqa: E402

NAME = "Klemmring_Fangsicherung"
F = P.MS_FLANGE
FA = P.FANG


def build():
    x0 = P.MS["length"]
    t = FA["ring_t"]
    s = B.quader(x0, x0 + t, -F["outer"] / 2, F["outer"] / 2,
                 -F["outer"] / 2, F["outer"] / 2)
    s = s.cut(B.kanal_innen(x0 - 1.0, x0 + t + 1.0))
    for (a, b) in B.flanschlochkreis(F["bolt_rect"]):
        s = s.cut(B.zylinder_x(x0 - 1.0, t + 2.0, F["bolt_d"], a, b))
    s = s.cut(B.dichtnut_quadrat_x(x0, F["groove_rect"], nach_minus=False))
    for (a, b) in ((F["dowel_pos"], F["dowel_pos"]),
                   (-F["dowel_pos"], -F["dowel_pos"])):
        s = s.cut(B.zylinder_x(x0 - 1.0, t + 2.0, F["dowel_d"], a, b))
    # Rillen für das Drahtgitter auf der Rückseite, Masche 22 mm
    n = int(P.MS["w"] / FA["masche"])
    for i in range(-n, n + 1):
        p = i * FA["masche"]
        if abs(p) > P.MS["w"] / 2 - 4.0:
            continue
        s = s.cut(B.quader(x0 + t - FA["draht_d"] * 0.6, x0 + t,
                           p - FA["draht_d"] / 2, p + FA["draht_d"] / 2,
                           -F["outer"] / 2, F["outer"] / 2))
        s = s.cut(B.quader(x0 + t - FA["draht_d"] * 1.2, x0 + t - FA["draht_d"] * 0.6,
                           -F["outer"] / 2, F["outer"] / 2,
                           p - FA["draht_d"] / 2, p + FA["draht_d"] / 2))
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

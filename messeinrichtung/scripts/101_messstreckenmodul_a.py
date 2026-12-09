"""Teil 101: Messstreckenmodul A (Modellstation).

Quadratischer Kanal 100 x 100, Länge 140, Wand 4 mm, Eckfasen 1 mm.
Enthält die Drehachse des Modells bei X = 70, die beiden
Endscheibentaschen (die untere als Sackloch, Konzept A1), den Sitz der
Labyrinthbuchse, die Dichtfläche des Waagengehäuses, die Reihe von 12
Wanddruckbohrungen in der rechten Wand und den Druckring 1 bei X = 16.
"""

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts import _bau as B           # noqa: E402
from scripts import _messstrecke as M   # noqa: E402

NAME = "Messstreckenmodul_A"


def build():
    return M.modul(0)


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

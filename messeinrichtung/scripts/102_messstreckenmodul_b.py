"""Teil 102: Messstreckenmodul B (Nachlaufstation).

Quadratischer Kanal 100 x 100, Länge 140, Wand 4 mm, Eckfasen 1 mm.
Enthält den Lagersitz der Traversenachse bei X = 250, den Druckring 2
bei X = 150 (Bezugsdruck für die Nachlaufsonde) und dasselbe Fenster
wie Modul A.
"""

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts import _bau as B           # noqa: E402
from scripts import _messstrecke as M   # noqa: E402

NAME = "Messstreckenmodul_B"


def build():
    return M.modul(1)


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

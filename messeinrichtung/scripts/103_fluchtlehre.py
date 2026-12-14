# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 103: Fluchtlehre für die Flanschstöße.

Ersetzt den Zentrierring des Konzepts. Die Module werden über zwei
Stifte Ø3 zentriert (siehe params.MS_FLANGE); diese Lehre weist nach,
dass der Versatz der Innenwand am Stoß unter 0,2 mm bleibt
(Schnittstellen.md 2, Messliste M1).

Aufbau: ein Steg, der innen über den Stoß gelegt wird, mit drei
Fühlerstufen 0,1 / 0,2 / 0,3 mm an der Unterkante. Passt die 0,2er
Stufe nicht mehr unter die Lehre, ist der Stoß in Ordnung.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts import _bau as B           # noqa: E402

NAME = "Fluchtlehre"
IN_BAUGRUPPE = False


def build():
    s = B.quader(0.0, 120.0, 0.0, 24.0, 0.0, 8.0)
    # Griff
    s = s.union(B.quader(50.0, 70.0, 0.0, 24.0, 8.0, 20.0))
    # Fühlerstufen an der Unterkante, je 12 mm breit
    for i, h in enumerate((0.1, 0.2, 0.3)):
        x = 10.0 + i * 35.0
        s = s.cut(B.quader(x, x + 12.0, -1.0, 25.0, 0.0, h))
    s = s.edges("|Z").fillet(1.0)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

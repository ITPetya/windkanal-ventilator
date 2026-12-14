# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 101: Messstreckenmodul A (Modellstation).

Quadratischer Kanal 100 x 100, Länge 140, Wand 4 mm, Eckfasen 1 mm.
Enthält die Drehachse des Modells bei X = 70, die beiden
Endscheibentaschen (die untere als Sackloch, Konzept A1), den Sitz der
Labyrinthbuchse, die Dichtfläche des Waagengehäuses, die Reihe von 12
Wanddruckbohrungen in der rechten Wand und den Druckring 1 bei X = 16.

REFERENZ-MESSSTRECKE DER VEROEFFENTLICHUNG: Dieses Modul ist ein
Druckteil und zugleich die Quelle aller Masse, an denen Waage, Portal,
Endscheibenspalt und Druckbohrungen haengen. Wer die Messstrecke
anders herstellt (von Hand gezeichnet, gefraest, geklebt), haelt sich
an `docs/Anforderungen_Messstrecke.md` und prueft das Ergebnis mit
`scripts/pruefe_handteile.py`. Nicht loeschen: Baugruppe und
Pruefskript rechnen mit diesem Koerper.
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

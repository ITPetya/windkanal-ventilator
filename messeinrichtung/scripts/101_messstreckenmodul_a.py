# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 101: Messstreckenmodul A (Modellstation).

Quadratischer Kanal 100 x 100, Länge 140, Wand 4 mm, Eckfasen 1 mm.
Enthält die Drehachse des Modells bei X = 70, die beiden
Endscheibentaschen (die untere als Sackloch, Konzept A1), den Sitz der
Labyrinthbuchse, die Dichtfläche des Waagengehäuses, die Reihe von 12
Wanddruckbohrungen in der rechten Wand und den Druckring 1 bei X = 16.

REFERENZ, KEIN DRUCKTEIL (Stand 10.12.2026): Die Messstrecke wird von
Hand gezeichnet (`konstruktion-hand/04_messstrecke/`). Dieses Modul ist
die Vorlage dafür und bleibt die Quelle aller Maße, an denen Waage,
Portal, Endscheibenspalt und Druckbohrungen hängen. Anforderungen an
die Handzeichnung: `docs/Anforderungen_Messstrecke.md`. Nicht löschen:
Baugruppe und Prüfskript rechnen mit diesem Körper.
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

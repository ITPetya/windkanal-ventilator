# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Teil 111: Waagengehäuse, Oberschale (Z = 170 bis 275).

Gleicher Querschnitt wie die Unterschale, Außenflansche an beiden
Stößen. Enthält die Pendellänge und den Platz für den Geber.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402
from scripts import _gehaeuse as GH     # noqa: E402

NAME = "Gehaeuse_Oberschale"


def build():
    z0, z1 = P.Z_SHELL_JOINT, P.Z_LID
    s = GH.schale(z0, z1, True, True)
    s = GH.stossschrauben(s, z0, False)          # Durchgang nach unten
    s = GH.stossschrauben(s, z1, True)           # Einsätze für den Deckel
    s = GH.stossnut(s, z1)
    return s


if __name__ == "__main__":
    s = build()
    B.bericht(s, NAME)
    print(B.export_part(s, NAME)[0])

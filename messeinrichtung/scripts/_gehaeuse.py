# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Gemeinsame Geometrie der drei Gehaeuseteile (110, 111, 112)."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

G = P.GEHAEUSE


def schale(z0, z1, flansch_unten, flansch_oben):
    """Rechteckschale mit Außenflanschen an den Stößen."""
    ox, oy = G["outer"]
    ix, iy = G["inner"]
    jf = G["joint_flange"]
    x, y = P.X_MODEL, 0.0
    s = B.quader(x - ox / 2, x + ox / 2, y - oy / 2, y + oy / 2, z0, z1)
    s = s.cut(B.quader(x - ix / 2, x + ix / 2, y - iy / 2, y + iy / 2,
                       z0 - 1.0, z1 + 1.0))
    if flansch_unten:
        s = s.union(B.quader(x - ox / 2 - jf, x + ox / 2 + jf,
                             y - oy / 2 - jf, y + oy / 2 + jf, z0, z0 + 6.0)
                    .cut(B.quader(x - ix / 2, x + ix / 2, y - iy / 2, y + iy / 2,
                                  z0 - 1.0, z0 + 7.0)))
    if flansch_oben:
        s = s.union(B.quader(x - ox / 2 - jf, x + ox / 2 + jf,
                             y - oy / 2 - jf, y + oy / 2 + jf, z1 - 6.0, z1)
                    .cut(B.quader(x - ix / 2, x + ix / 2, y - iy / 2, y + iy / 2,
                                  z1 - 7.0, z1 + 1.0)))
    return s


def stossschrauben(s, z, nach_unten):
    """8 Schrauben im Außenflansch des Schalenstoßes."""
    ox, oy = G["outer"]
    jf = G["joint_flange"]
    rx, ry = ox + jf, oy + jf
    for (a, b) in [(rx / 2, ry / 2), (-rx / 2, ry / 2), (rx / 2, -ry / 2),
                   (-rx / 2, -ry / 2), (0.0, ry / 2), (0.0, -ry / 2),
                   (rx / 2, 0.0), (-rx / 2, 0.0)]:
        if nach_unten:
            s = s.cut(B.einsatzloch_z(z, False, P.X_MODEL + a, b))
        else:
            s = s.cut(B.zylinder_z(z - 1.0, 8.0, P.FASTENER_M3["clearance_hole_d"],
                                   P.X_MODEL + a, b))
    return s



def stossnut(s, z):
    """Dichtnut auf einer Stossflaeche (Aussenflansch)."""
    ox, oy = G["outer"]
    jf = G["joint_flange"]
    w, d = P.SEAL["groove_w"], P.SEAL["groove_d"]
    rx, ry = ox + jf / 2, oy + jf / 2
    aussen = B.quader(P.X_MODEL - (rx + w) / 2, P.X_MODEL + (rx + w) / 2,
                      -(ry + w) / 2, (ry + w) / 2, z - d, z)
    innen = B.quader(P.X_MODEL - (rx - w) / 2, P.X_MODEL + (rx - w) / 2,
                     -(ry - w) / 2, (ry - w) / 2, z - d, z)
    return s.cut(aussen.cut(innen))

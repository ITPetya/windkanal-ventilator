# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Baugruppe der Messeinrichtung: alle Teile in Einbaulage.

Jedes Bauteilskript baut schon in globalen Koordinaten, deshalb ist die
Baugruppe nur eine Sammlung. Dazu kommen die Kaufteile als einfache
Ersatzkörper, damit das Prüfskript auch gegen Welle, Lager, Zellen,
Motor, Aluminiumprofile und Scheiben auf Durchdringung prüfen kann.
"""

import importlib
import pathlib
import sys

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402

# Teilnummer -> Modulname und optionale Mehrfachlage
MODULE = {
    101: ("101_messstreckenmodul_a", [{}]),
    102: ("102_messstreckenmodul_b", [{}]),
    104: ("104_fensterrahmen", [dict(xm=P.X_MODEL), dict(xm=P.X_MODEL + P.MS["module_length"])]),
    106: ("106_endscheibe_oben", [{}]),
    107: ("107_endscheibe_unten", [{}]),
    108: ("108_beispielprofil", [{}]),
    109: ("109_labyrinthbuchse", [{}]),
    110: ("110_gehaeuse_unterschale", [{}]),
    111: ("111_gehaeuse_oberschale", [{}]),
    112: ("112_gehaeuse_deckel", [{}]),
    113: ("113_messrahmen", [{}]),
    114: ("114_festrahmen", [{}]),
    115: ("115_portalfuss", [dict(ix=i, sy=s) for i in (0, 1) for s in (1.0, -1.0)]),
    116: ("116_portalstrebe", [dict(x=-10.0), dict(x=150.0)]),
    117: ("117_portalquerhaupt", [{}]),
    136: ("136_anschlagjoch", [{}]),
    118: ("118_schneckenrad", [{}]),
    119: ("119_schnecke", [{}]),
    120: ("120_traversenarm", [{}]),
    121: ("121_traversenlager", [{}]),
    123: ("123_fanggitter_rahmen", [{}]),
    126: ("126_fanggitter_klemmplatte", [{}]),
    125: ("125_fuss_messstrecke", [dict(x=P.X_MODEL),
                                   dict(x=P.X_MODEL + P.MS["module_length"])]),
}

# Nur für eigene Versuche, nicht im Normalbetrieb verbaut
OPTIONAL = {
    103: ("103_fluchtlehre", [{}]),
    105: ("105_nullwinkellehre", [{}]),
    122: ("122_kalibrierkreuz", [{}]),
    # Bauplan Stufe 1: Waage auf dem Tisch (Kalibrierung)
    127: ("127_wellensperre", [{}]),
    128: ("128_rollenleiste", [dict(sy=1.0), dict(sy=-1.0)]),
    129: ("129_laufrad", [dict(ort=o) for o in (
        [("leiste", s, x) for s in (1.0, -1.0) for x in P.ROLLENLEISTE["rollen_x"]]
        + [("haenger", s, y) for s in (1.0, -1.0) for y in (-40.0, 40.0)])]),
    130: ("130_rollenhaenger", [dict(sx=1.0), dict(sx=-1.0)]),
    131: ("131_gewichtstraeger", [dict(nr=i) for i in range(4)]),
    # Bauplan Stufe 6: Sichtbarmachung
    132: ("132_rauchsondenfuehrung", [{}]),
    133: ("133_tuftlehre", [{}]),
    134: ("134_kamerabruecke", [{}]),
    135: ("135_leuchtenhalter", [dict(oben=True), dict(oben=False)]),
    124: ("124_einlegeschale", [dict(idx=0, sy=-1.0), dict(idx=1, sy=-1.0),
                                dict(idx=0, sy=1.0), dict(idx=1, sy=1.0)]),
}


def teile(mit_optional=False):
    out = {}
    quellen = dict(MODULE)
    if mit_optional:
        quellen.update(OPTIONAL)
    for nr, (modname, varianten) in sorted(quellen.items()):
        mod = importlib.import_module("scripts." + modname)
        for i, kw in enumerate(varianten):
            name = mod.NAME if len(varianten) == 1 else f"{mod.NAME}_{i + 1}"
            out[(nr, name)] = mod.build(**kw)
    return out


def kaufteile():
    """Ersatzkörper der Kaufteile in Einbaulage."""
    W, X = P.WAAGE, P.X_MODEL
    out = {}
    out[(201, "Modellwelle_8h6")] = B.zylinder_z(
        P.Z_CEIL, P.Z_SHAFT_TOP - P.Z_CEIL, 8.0, X, 0.0)
    for i, z in enumerate((P.Z_BEARING_1, P.Z_BEARING_2)):
        z0 = z + 12.0 - W["bearing_w"]
        ring = B.zylinder_z(z0, W["bearing_w"], W["bearing_od"], X, 0.0)
        out[(202, f"Lager_608_{i + 1}")] = ring.cut(
            B.zylinder_z(z0 - 1.0, W["bearing_w"] + 2.0, 8.0, X, 0.0))
    for xr in P.PROFIL["stab_x_rel"]:
        out[(203, f"Stab_3_{xr}")] = B.zylinder_z(
            -P.PROFIL["span"] / 2, P.PROFIL["span"], P.PROFIL["stab_d"],
            P.PROFIL["x_le"] + xr * P.PROFIL["chord"], 0.0)
    z5 = P.ZELLE_500
    for i, (zz, x_lug, zy, yl) in enumerate(zip(
            W["zelle_lift_z"], W["lug_x"], W["zelle_y"], W["lug_y"])):
        sx = 1.0 if x_lug < X else -1.0
        out[(204, f"Zelle_500_{i + 1}")] = B.quader(
            x_lug - sx * 7.0, x_lug - sx * 7.0 + sx * z5["l"],
            zy, zy + z5["w"], zz, zz + z5["h"])
        out[(211, f"Stabgelenk_{i + 1}")] = B.zylinder_y(
            yl, W["stab_l"], W["stab_d"], x_lug, zz + 9.0)
    z1 = P.ZELLE_100
    zx, zy, zz0 = W["zelle_drag"]
    out[(205, "Zelle_100")] = B.quader(zx - z1["w"] / 2, zx + z1["w"] / 2,
                                      zy, zy + z1["h"], zz0, zz0 + z1["l"])
    out[(211, "Stabgelenk_3")] = B.zylinder_x(
        W["lug_drag"][0] - W["stab_l"], W["stab_l"], W["stab_d"],
        W["lug_drag"][1], W["lug_drag"][2])
    mb = P.MOTOR["body"]
    ym = P.SCHNECKE["achsabstand"]
    out[(206, "Motor_NEMA14")] = B.quader(X + 23.0, X + 23.0 + mb[2],
                                         ym - mb[0] / 2, ym + mb[0] / 2,
                                         P.Z_WHEEL - mb[1] / 2, P.Z_WHEEL + mb[1] / 2
                                         ).rotate((0, ym, P.Z_WHEEL), (1, ym, P.Z_WHEEL),
                                                  P.MOTOR["drehung_grad"])
    pr = P.PORTAL
    for i, xl in enumerate(pr["x_legs"]):
        for sy in (-1.0, 1.0):
            out[(207, f"Alu_30x60_{i + 1}_{int(sy)}")] = B.quader(
                xl - pr["profil"][0] / 2, xl + pr["profil"][0] / 2,
                sy * pr["y_leg"] - pr["profil"][1] / 2,
                sy * pr["y_leg"] + pr["profil"][1] / 2,
                -P.AXIS_HEIGHT + P.PORTAL["fuss"][2],
                -P.AXIS_HEIGHT + P.PORTAL["fuss"][2] + pr["laenge"])
    # PMMA-Scheiben der zwei Fenster
    F = P.FENSTER
    y_pad = -(P.MS["w"] / 2 + F["wall"])
    for i, xm in enumerate((P.X_MODEL, P.X_MODEL + P.MS["module_length"])):
        out[(208, f"PMMA_Fenster_{i + 1}")] = B.quader(
            xm - F["pane"][0] / 2, xm + F["pane"][0] / 2,
            y_pad, y_pad + F["pane"][2],
            -F["pane"][1] / 2, F["pane"][1] / 2)
    out[(209, "Traversenachse_6x1")] = B.zylinder_z(
        0.0, P.Z_BOSS_TOP + 25.0, P.TRAVERSE["shaft_d"], P.X_TRAVERSE_PIVOT, 0.0)
    for sx in (-1.0, 1.0):
        out[(210, f"Zugstab_6_{int(sx)}")] = B.zylinder_z(
            P.WAAGE["fest_z"][0], P.Z_CROSSHEAD + 22.0 - P.WAAGE["fest_z"][0],
            P.WAAGE["zugstab_d"], X + sx * P.WAAGE["zugstab_x"],
            P.WAAGE["zugstab_y"])
    return out


def alles(mit_optional=False, mit_kaufteilen=True):
    d = teile(mit_optional)
    if mit_kaufteilen:
        d.update(kaufteile())
    return d


def vereinigt(mit_optional=False):
    s = None
    for obj in teile(mit_optional).values():
        s = obj if s is None else s.union(obj)
    return s


if __name__ == "__main__":
    d = alles(mit_optional=True)
    ges = 0.0
    for (nr, name), obj in sorted(d.items()):
        v = obj.val().Volume() / 1000.0
        if nr < 200:
            ges += v
        print(f"{nr:3d} {name:28s} {v:7.1f} cm3")
    print(f"Summe gedruckt: {ges:.0f} cm3, etwa {ges * 1.27:.0f} g PETG")

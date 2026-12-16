# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Rumpf und Einbauten der beiden Messstreckenmodule (Teile 101 und 102).

Beide Module haben denselben Rumpf: Flansch, 45-Grad-Stützkegel, Rohr,
Stützkegel, Flansch. Unterschiedlich sind nur die Einbauten:

  Modul A (x0 = 0)    Endscheibentaschen, Sitz der Labyrinthbuchse,
                      Dichtfläche und Einsätze für das Waagengehäuse,
                      Reihe der 12 Wanddruckbohrungen, Druckring 1
  Modul B (x0 = 140)  Lagersitz der Traverse, Druckring 2

Druckrichtung ist X (das Modul steht senkrecht auf dem Bett). Deshalb sind
alle Überhänge in X aufgelöst: die Flansche über einen 12 mm langen
45-Grad-Kegel, das Fenster als rundes Loch, die Taschen von außen.
"""

import sys
import pathlib

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P          # noqa: E402
from scripts import _bau as B               # noqa: E402

L = P.MS["module_length"]
T = P.MS_FLANGE["thickness"]
C = P.MS_FLANGE["cone"]
FO = P.MS_FLANGE["outer"]
BO = P.MS["w"] + 2.0 * P.MS["wall"]          # Außenmaß des Rohrs, 108
Y_IN = P.MS["w"] / 2.0                       # 50
Y_BODY = BO / 2.0                            # 54
Z_IN = P.MS["h"] / 2.0
Z_BODY = BO / 2.0


def _kegel(x0, x1, a0, a1):
    return (cq.Workplane("YZ").workplane(offset=x0).rect(a0, a0)
            .workplane(offset=x1 - x0).rect(a1, a1).loft())


def rumpf(x0):
    s = B.quader(x0, x0 + T, -FO / 2, FO / 2, -FO / 2, FO / 2)
    s = s.union(_kegel(x0 + T, x0 + T + C, FO, BO))
    s = s.union(B.quader(x0 + T + C, x0 + L - T - C, -BO / 2, BO / 2, -BO / 2, BO / 2))
    s = s.union(_kegel(x0 + L - T - C, x0 + L - T, BO, FO))
    s = s.union(B.quader(x0 + L - T, x0 + L, -FO / 2, FO / 2, -FO / 2, FO / 2))
    return s


def flansch_features(s, x0):
    """Durchgangslöcher, Dichtnut auf der stromaufwärtigen Fläche,
    Sacklöcher für die zwei Zentrierstifte auf beiden Flächen."""
    F = P.MS_FLANGE
    for (a, b) in B.flanschlochkreis(F["bolt_rect"]):
        s = s.cut(B.zylinder_x(x0 - 1.0, T + 2.0, F["bolt_d"], a, b))
        s = s.cut(B.zylinder_x(x0 + L - T - 1.0, T + 2.0, F["bolt_d"], a, b))
    s = s.cut(B.dichtnut_quadrat_x(x0, F["groove_rect"], nach_minus=False))
    for (a, b) in F["dowel_at"]:
        s = s.cut(B.zylinder_x(x0, F["dowel_depth"], F["dowel_d"], a, b))
        s = s.cut(B.zylinder_x(x0 + L - F["dowel_depth"], F["dowel_depth"],
                               F["dowel_d"], a, b))
    return s


def fenster(s, xm):
    """Rundes Sichtloch mit Tasche für die PMMA-Scheibe in der linken Wand."""
    W = P.FENSTER
    y_pad = -(Y_IN + W["wall"])               # -58
    px, pz = W["pad"]
    # Der Stützkegel der Flansche ragt im Bereich des Fensterfeldes über
    # Y = -58 hinaus; er wird hier abgenommen, damit der Rahmen plan sitzt.
    s = s.cut(B.quader(xm - px / 2, xm + px / 2, y_pad - 20.0, y_pad,
                       -pz / 2 - 6.0, pz / 2 + 6.0))
    s = s.union(B.quader(xm - px / 2, xm + px / 2, y_pad, -Y_BODY, -pz / 2, pz / 2))
    aw, ah, _ = W["pane"]
    s = s.cut(B.quader(xm - aw / 2, xm + aw / 2, y_pad, y_pad + W["rebate_depth"],
                       -ah / 2, ah / 2))
    s = s.cut(B.zylinder_y(y_pad, W["wall"] + 1.0, W["hole_d"], xm, 0.0))
    # O-Ring-Nut im Taschenboden
    gw, gd = W["groove"]
    _, dm = W["oring"]
    y_nut = y_pad + W["rebate_depth"]
    aussen = B.zylinder_y(y_nut - gd, gd, dm + gw, xm, 0.0)
    innen = B.zylinder_y(y_nut - gd, gd, dm - gw, xm, 0.0)
    s = s.cut(aussen.cut(innen))
    for zz in W["screw_z"]:
        for sx in (-1.0, 1.0):
            s = s.cut(B.zylinder_y(y_pad, P.FASTENER_M3["insert_blind_depth"],
                                   P.FASTENER_M3["insert_hole_d"],
                                   xm + sx * W["screw_x"], zz))
    return s


def _tuelle(s, richtung, x, z=0.0, y=0.0):
    """Eine Wanddruckbohrung: Ø0,6 durch die Wand, von außen auf Ø1,6
    aufgebohrt für das Messingröhrchen."""
    W = P.WANDDRUCK
    if richtung == "rechts":
        s = s.cut(B.zylinder_y(Y_IN - 0.5, 20.0, W["bore_d"], x, z))
        s = s.cut(B.zylinder_y(Y_BODY + P.WANDDRUCK["wall_pad"][2] - W["tube_depth"],
                               W["tube_depth"] + 1.0, W["tube_d"], x, z))
    elif richtung == "links":
        s = s.cut(B.zylinder_y(-Y_IN - 19.5, 20.0, W["bore_d"], x, z))
        s = s.cut(B.zylinder_y(-Y_BODY - 1.0, W["tube_depth"] + 1.0,
                               W["tube_d"], x, z))
    elif richtung == "decke":
        s = s.cut(B.zylinder_z(Z_IN - 0.5, 20.0, W["bore_d"], x, y))
        s = s.cut(B.zylinder_z(P.Z_BOSS_TOP - W["tube_depth"], W["tube_depth"] + 1.0,
                               W["tube_d"], x, y))
    elif richtung == "boden":
        s = s.cut(B.zylinder_z(-Z_IN - 19.5, 20.0, W["bore_d"], x, y))
        s = s.cut(B.zylinder_z(-P.Z_BOSS_TOP - 1.0, W["tube_depth"] + 1.0,
                               W["tube_d"], x, y))
    return s


def druckring(s, x, mit_links=True):
    """Vier Bohrungen auf einem Umfang, als Mittelwert des statischen Drucks."""
    s = _tuelle(s, "decke", x)
    s = _tuelle(s, "boden", x)
    s = _tuelle(s, "rechts", x)
    if mit_links:
        s = _tuelle(s, "links", x)
    return s


def wanddruckreihe(s):
    """12 Bohrungen in der rechten Wand auf Höhe der Kanalachse (Frage 12:
    anlegen, aber luftdicht verschließen)."""
    W = P.WANDDRUCK
    px, pz, pt = W["wall_pad"]
    s = s.union(B.quader(P.X_MODEL - px / 2, P.X_MODEL + px / 2,
                         Y_BODY, Y_BODY + pt, -pz / 2, pz / 2))
    for i in range(W["row_n"]):
        s = _tuelle(s, "rechts", W["row_x0"] + i * W["row_dx"], W["row_z"])
    return s


def rauchsondenanschluss(s):
    """Anschluss für die Rauchsonde (Bauplan Stufe 6) in der rechten Wand
    von Modul A: flaches Feld 22 x 32 x 8, Bohrung Ø2,1 für das
    Messingrohr Ø2 und zwei Einsätze M3 für die Führung (Teil 132).
    Ohne Sonde steckt ein Blindstift Ø2 bündig in der Bohrung; die
    Innenwand bleibt glatt (Stufe in der Wand <= 0,05 mm)."""
    R = P.RAUCHSONDE
    px, pz, pt = R["pad"]
    x, z = R["port_x"], R["port_z"]
    s = s.union(B.quader(x - px / 2, x + px / 2, Y_BODY, Y_BODY + pt,
                         z - pz / 2, z + pz / 2))
    s = s.cut(B.zylinder_y(Y_IN - 0.5, Y_BODY + pt - Y_IN + 1.0, R["bohrung_d"], x, z))
    for dz in (-R["schraube_dz"], R["schraube_dz"]):
        s = s.cut(B.zylinder_y(Y_BODY + pt - P.FASTENER_M3["insert_blind_depth"],
                               P.FASTENER_M3["insert_blind_depth"] + 1.0,
                               P.FASTENER_M3["insert_hole_d"], x, z + dz))
    return s


def decke_boden(s, x0, decke=True, boden=None):
    """Verdickung von Decke und Boden auf 12 mm. Die Decke braucht die
    ganze Fläche, weil das Waagengehäuse (120 x 108) darauf dichtet; im
    Boden reicht der Bereich der Endscheibentasche."""
    if decke:
        s = s.union(B.quader(x0 + 10.0, x0 + L - 10.0, -Y_BODY, Y_BODY,
                             Z_IN, P.Z_BOSS_TOP))
    if boden:
        bx, by = boden
        s = s.union(B.quader(x0 + L / 2 - bx / 2, x0 + L / 2 + bx / 2,
                             -by / 2, by / 2, -P.Z_BOSS_TOP, -Z_IN))
    return s


def endscheibentaschen(s, xm):
    """Taschen für die beiden Endscheiben. Die untere ist ein Sackloch
    (A1): kein Durchbruch im Boden."""
    E = P.ENDSCHEIBE
    s = s.cut(B.zylinder_z(Z_IN, E["pocket_depth"], E["pocket_d"], xm, 0.0))
    s = s.cut(B.zylinder_z(-Z_IN - E["pocket_depth"], E["pocket_depth"],
                           E["pocket_d"], xm, 0.0))
    # Verdickung und Sitz der Labyrinthbuchse
    boss_d, boss_h = P.GEHAEUSE["bush_boss"]
    s = s.union(B.zylinder_z(P.Z_BOSS_TOP, boss_h, boss_d, xm, 0.0))
    s = s.cut(B.zylinder_z(P.Z_POCKET, P.Z_BOSS_TOP - P.Z_POCKET + boss_h + 1.0,
                           P.LABYRINTH["seat_d"], xm, 0.0))
    import math
    for k in range(3):
        a = math.radians(90 + k * 120)
        s = s.cut(B.einsatzloch_z(P.Z_BOSS_TOP + boss_h, True,
                                  xm + P.GEHAEUSE["bush_bolt_r"] * math.cos(a),
                                  P.GEHAEUSE["bush_bolt_r"] * math.sin(a)))
    return s


def gehaeuse_sitz(s, xm):
    """Dichtfläche und Einsätze für das Waagengehäuse auf der Decke."""
    G = P.GEHAEUSE
    rx, ry = G["groove_rect"]
    w, d = P.SEAL["groove_w"], P.SEAL["groove_d"]
    aussen = B.quader(xm - (rx + w) / 2, xm + (rx + w) / 2, -(ry + w) / 2, (ry + w) / 2,
                      P.Z_BOSS_TOP - d, P.Z_BOSS_TOP)
    innen = B.quader(xm - (rx - w) / 2, xm + (rx - w) / 2, -(ry - w) / 2, (ry - w) / 2,
                     P.Z_BOSS_TOP - d, P.Z_BOSS_TOP)
    s = s.cut(aussen.cut(innen))
    bx, by = G["bolt_rect"]
    for (a, b) in _rechteck_8(bx, by):
        s = s.cut(B.einsatzloch_z(P.Z_BOSS_TOP, True, xm + a, b))
    return s


def _rechteck_8(rx, ry):
    """Acht Punkte auf einem Rechteck: vier Ecken, vier Seitenmitten."""
    return [(rx / 2, ry / 2), (-rx / 2, ry / 2), (rx / 2, -ry / 2), (-rx / 2, -ry / 2),
            (0.0, ry / 2), (0.0, -ry / 2), (rx / 2, 0.0), (-rx / 2, 0.0)]


def fuesse(s, x_mitte, pad=False):
    """Auflage für einen Fuß der Messstrecke."""
    if pad:
        s = s.union(B.quader(x_mitte - 35.0, x_mitte + 35.0, -45.0, 45.0,
                             -P.Z_BOSS_TOP, -Z_IN))
    for ax in (-25.0, 25.0):
        for ay in (-35.0, 35.0):
            s = s.cut(B.einsatzloch_z(-P.Z_BOSS_TOP, False, x_mitte + ax, ay))
    return s


def traversenboss(s):
    """Örtliche Verdickung der Decke von Modul B am Lagersitz der Traverse."""
    x = P.X_TRAVERSE_PIVOT
    return s.union(B.quader(x - 24.0, x + 24.0, -24.0, 24.0, Z_IN, P.Z_BOSS_TOP))


def traversenlagersitz(s):
    """Lagersitz 686 (6 x 13 x 5) für die Traversenachse in der Decke
    von Modul B, plus vier Einsätze für den Lagerdeckel mit Motorträger."""
    TR = P.TRAVERSE
    x = P.X_TRAVERSE_PIVOT
    s = s.cut(B.zylinder_z(Z_IN - 1.0, 40.0, TR["shaft_d"] + 0.4, x, 0.0))
    s = s.cut(B.zylinder_z(P.Z_BOSS_TOP - TR["bearing_h"] - 0.2,
                           TR["bearing_h"] + 1.2, TR["bearing_d"] + 0.2, x, 0.0))
    for a, b in ((14.0, 0.0), (-14.0, 0.0), (0.0, 18.0), (0.0, -18.0)):
        s = s.cut(B.einsatzloch_z(P.Z_BOSS_TOP, True, x + a, b))
    return s


def modul(idx):
    x0 = idx * L
    xm = x0 + L / 2.0
    s = rumpf(x0)
    s = decke_boden(s, x0, decke=(idx == 0), boden=(100.0, 100.0))
    if idx == 1:
        s = traversenboss(s)
    s = fenster(s, xm)
    if idx == 0:
        s = wanddruckreihe(s)
        s = rauchsondenanschluss(s)
    s = s.cut(B.kanal_innen(x0 - 1.0, x0 + L + 1.0))
    s = flansch_features(s, x0)
    if idx == 0:
        s = endscheibentaschen(s, P.X_MODEL)
        s = gehaeuse_sitz(s, P.X_MODEL)
        s = druckring(s, P.X_TAP_REF)
        s = fuesse(s, xm)
    else:
        s = traversenlagersitz(s)
        s = druckring(s, P.X_TRAVERSE_TIP)
        s = fuesse(s, xm)
    return s

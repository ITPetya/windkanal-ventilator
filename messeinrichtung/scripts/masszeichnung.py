# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Maßskizze der Referenz-Messstrecke als PDF.

Drei bemaßte Ansichten (Draufsicht, Seitenansicht, Schnitt durch den
Flansch) der Module 101 und 102, gezeichnet aus `params/parameters.py`.
Die Skizze ist für den Nachbau gedacht: Wer die Messstrecke nicht
druckt, sondern fräst, klebt oder neu zeichnet, findet hier alle Maße
auf einem Blatt. Die vollständige Liste mit Toleranzen steht in
`docs/Anforderungen_Messstrecke.md`.

Aufruf: python scripts/masszeichnung.py [ziel.pdf]
"""

import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.patches import Rectangle, Circle     # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P                   # noqa: E402

MS, F, FE = P.MS, P.MS_FLANGE, P.FENSTER
ES, WD, TR = P.ENDSCHEIBE, P.WANDDRUCK, P.TRAVERSE
L = MS["module_length"]
GES = MS["length"]
HW = MS["w"] / 2.0                  # halbe Kanalbreite
AW = HW + MS["wall"]                # halbe Außenbreite des Rumpfs
HF = F["outer"] / 2.0

DUENN = dict(lw=0.4, color="0.35")
KANTE = dict(lw=0.9, color="black")
MITTE = dict(lw=0.4, color="0.5", ls=(0, (12, 3, 2, 3)))
HILF = dict(lw=0.3, color="0.6")


def mass(ax, p1, p2, text, abstand=10.0, waagerecht=True, seite=1):
    """Maßlinie mit Pfeilen und Text, Bemaßung außerhalb der Ansicht."""
    if waagerecht:
        y = max(p1[1], p2[1]) + abstand * seite
        ax.annotate("", xy=(p1[0], y), xytext=(p2[0], y),
                    arrowprops=dict(arrowstyle="<->", lw=0.5, color="0.2"))
        for p in (p1, p2):
            ax.plot([p[0], p[0]], [p[1], y], **HILF)
        ax.text((p1[0] + p2[0]) / 2, y + 1.5 * seite, text, ha="center",
                va="bottom" if seite > 0 else "top", fontsize=6.5)
    else:
        x = max(p1[0], p2[0]) + abstand * seite
        ax.annotate("", xy=(x, p1[1]), xytext=(x, p2[1]),
                    arrowprops=dict(arrowstyle="<->", lw=0.5, color="0.2"))
        for p in (p1, p2):
            ax.plot([p[0], x], [p[1], p[1]], **HILF)
        ax.text(x + 1.5 * seite, (p1[1] + p2[1]) / 2, text, rotation=90,
                ha="left" if seite > 0 else "right", va="center", fontsize=6.5)


def hinweis(ax, p, text, dx=14, dy=14):
    ax.annotate(text, xy=p, xytext=(p[0] + dx, p[1] + dy), fontsize=6.0,
                arrowprops=dict(arrowstyle="-", lw=0.4, color="0.4"),
                ha="left", va="center")


def rahmen(ax, titel):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titel, fontsize=8, loc="left", pad=6)


def draufsicht(ax):
    """Blick von oben: x nach rechts, y nach oben."""
    for x0 in (0.0, L):
        ax.add_patch(Rectangle((x0, -HF), F["thickness"], 2 * HF,
                               fill=False, **KANTE))
        ax.add_patch(Rectangle((x0 + L - F["thickness"], -HF),
                               F["thickness"], 2 * HF, fill=False, **KANTE))
    ax.add_patch(Rectangle((0, -AW), GES, 2 * AW, fill=False, **KANTE))
    ax.add_patch(Rectangle((0, -HW), GES, 2 * HW, fill=False, **DUENN))
    ax.plot([0, GES], [0, 0], **MITTE)
    # Schrauben- und Stiftbild der drei Flanschebenen
    for xf in (F["thickness"] / 2, L - F["thickness"] / 2,
               L + F["thickness"] / 2, GES - F["thickness"] / 2):
        # von oben gesehen liegen die acht Schrauben auf y = +-30 und +-60
        for y in sorted({a for a, _ in P.flanschloecher()}):
            ax.add_patch(Circle((xf, y), F["bolt_d"] / 2, fill=False, **DUENN))
        for (a, b) in F["dowel_at"]:
            ax.add_patch(Circle((xf, a), F["dowel_d"] / 2,
                                fill=True, color="0.3"))
    # Fenstertaschen (in beiden Seitenwaenden, Mitte der Module)
    for xm in (L / 2, L + L / 2):
        for sy in (-1, 1):
            ax.add_patch(Rectangle((xm - FE["pad"][0] / 2, sy * AW),
                                   FE["pad"][0], sy * 2.0, fill=False, **DUENN))
        ax.add_patch(Circle((xm, 0), 1.0, fill=False, **HILF))
    # Wanddruckreihe in der rechten Seitenwand
    for i in range(WD["row_n"]):
        ax.add_patch(Circle((WD["row_x0"] + i * WD["row_dx"], HW), 0.8,
                            fill=True, color="0.2"))
    # Traversendurchfuehrung
    ax.add_patch(Circle((P.X_TRAVERSE_PIVOT, 0), TR["bore_d"] / 2,
                        fill=False, **KANTE))
    # Fussbohrungen
    for xm in (L / 2, L + L / 2):
        for ax_ in (-25.0, 25.0):
            for ay in (-35.0, 35.0):
                ax.add_patch(Circle((xm + ax_, ay), 2.0, fill=False, **HILF))
    mass(ax, (0, HF), (GES, HF), "280 gesamt", 34)
    mass(ax, (0, HF), (L, HF), "140 Modul A", 20)
    mass(ax, (L, HF), (GES, HF), "140 Modul B", 20)
    mass(ax, (0, -HF), (P.X_MODEL, -HF), "70 Modellachse", 16, seite=-1)
    mass(ax, (0, -HF), (P.X_TAP_REF, -HF), "16 Druckring 1", 30, seite=-1)
    mass(ax, (0, -HF), (WD["row_x0"], -HF), "38 erste Wandbohrung", 44, seite=-1)
    mass(ax, (0, -HF), (P.X_TRAVERSE_PIVOT, -HF), "250 Traversenachse", 58, seite=-1)
    mass(ax, (GES, -HW), (GES, HW), "100 Kanal", 16, waagerecht=False)
    mass(ax, (GES, -AW), (GES, AW), "108 aussen", 30, waagerecht=False)
    mass(ax, (GES, -HF), (GES, HF), "132 Flansch", 44, waagerecht=False)
    hinweis(ax, (WD["row_x0"] + 5 * WD["row_dx"], HW),
            "12 x Ø0,6, Teilung 8 mm,\nMessingroehrchen Ø1,5 eingeklebt", 10, 26)
    hinweis(ax, (P.X_TRAVERSE_PIVOT, 0), "Ø10,4 Traversenachse\nmit O-Ring 10 x 2", 10, -46)
    hinweis(ax, (F["thickness"] / 2, F["dowel_at"][0][0]),
            "2 x Stift Ø3 diagonal in den Ecken\n(+60,+60) und (-60,-60), Bohrung Ø3,1", -70, 26)
    rahmen(ax, "Draufsicht (Blick von oben, Stroemung nach rechts)")


def seitenansicht(ax):
    """Blick von der Seite: x nach rechts, z nach oben."""
    ah = MS["h"] / 2.0
    aa = ah + MS["wall"]
    ax.add_patch(Rectangle((0, -HF), GES, 2 * HF, fill=False, **HILF))
    ax.add_patch(Rectangle((0, -aa), GES, 2 * aa, fill=False, **KANTE))
    ax.add_patch(Rectangle((0, -ah), GES, 2 * ah, fill=False, **DUENN))
    ax.plot([0, GES], [0, 0], **MITTE)
    for x0 in (0.0, L - F["thickness"], L, GES - F["thickness"]):
        ax.add_patch(Rectangle((x0, -HF), F["thickness"], 2 * HF,
                               fill=False, **KANTE))
    # Decken- und Bodenverdickung von Modul A
    ax.add_patch(Rectangle((10, ah), L - 20, P.Z_BOSS_TOP - ah, fill=False, **DUENN))
    ax.add_patch(Rectangle((10, -P.Z_BOSS_TOP), L - 20, P.Z_BOSS_TOP - ah,
                           fill=False, **DUENN))
    # Endscheibentaschen
    for sz in (1, -1):
        ax.add_patch(Rectangle((P.X_MODEL - ES["pocket_d"] / 2, sz * ah),
                               ES["pocket_d"], sz * ES["pocket_depth"],
                               fill=False, **KANTE))
    # Buchsensitz und Wellenbohrung
    ax.add_patch(Rectangle((P.X_MODEL - 22, P.Z_BOSS_TOP), 44, 6, fill=False, **KANTE))
    ax.plot([P.X_MODEL - 4.5, P.X_MODEL - 4.5], [ah, P.Z_BOSS_TOP + 6], **DUENN)
    ax.plot([P.X_MODEL + 4.5, P.X_MODEL + 4.5], [ah, P.Z_BOSS_TOP + 6], **DUENN)
    # Fenster
    for xm in (L / 2, L + L / 2):
        ax.add_patch(Circle((xm, 0), FE["hole_d"] / 2, fill=False, **KANTE))
        ax.add_patch(Rectangle((xm - FE["pad"][0] / 2, -FE["pad"][1] / 2),
                               FE["pad"][0], FE["pad"][1], fill=False, **DUENN))
    # Fuesse
    for xm in (L / 2, L + L / 2):
        ax.add_patch(Rectangle((xm - 35, -P.Z_BOSS_TOP - 107), 70, 107,
                               fill=False, **DUENN))
    ax.plot([-20, GES + 20], [-P.AXIS_HEIGHT, -P.AXIS_HEIGHT], lw=1.2, color="0.2")
    ax.text(GES + 22, -P.AXIS_HEIGHT, "Tischplatte", fontsize=6.5, va="center")
    mass(ax, (GES, -P.AXIS_HEIGHT), (GES, 0), "169 Achshoehe\n(Fuss mit ±3 Stellweg)",
         70, waagerecht=False)
    mass(ax, (0, aa), (P.X_MODEL, aa), "70", 46)
    mass(ax, (P.X_MODEL - ES["pocket_d"] / 2, aa),
         (P.X_MODEL + ES["pocket_d"] / 2, aa), "Ø81,6 Tasche", 30)
    mass(ax, (GES, -ah), (GES, ah), "100", 16, waagerecht=False)
    mass(ax, (GES, -aa), (GES, aa), "108", 30, waagerecht=False)
    hinweis(ax, (P.X_MODEL, P.Z_BOSS_TOP + 6), "Sitz Labyrinthbuchse Ø44 x 6,\n"
            "Wellenbohrung Ø9, 3 x M3", 130, 34)
    hinweis(ax, (P.X_MODEL - ES["pocket_d"] / 2, -ah),
            "Endscheibentasche Ø81,6 x 6,3,\noben durchgehend, unten Sackloch", -150, -34)
    hinweis(ax, (L / 2 - FE["hole_d"] / 2 * 0.7, -FE["hole_d"] / 2 * 0.7),
            "Fenster Ø90, Tasche 120 x 110 x 3,1,\n"
            "O-Ring-Nut 2,2 x 1,2 auf Ø96", -150, -76)
    rahmen(ax, "Seitenansicht (Schnitt in der Mittelebene)")


def flanschschnitt(ax):
    """Blick in Stroemungsrichtung auf den Flansch."""
    ax.add_patch(Rectangle((-HF, -HF), 2 * HF, 2 * HF, fill=False, **KANTE))
    ax.add_patch(Rectangle((-F["groove_rect"] / 2, -F["groove_rect"] / 2),
                           F["groove_rect"], F["groove_rect"], fill=False, **DUENN))
    ax.add_patch(Rectangle((-HW, -HW), 2 * HW, 2 * HW, fill=False, **KANTE))
    # die acht Schrauben an ihren wirklichen Stellen: zwei je Seite auf
    # +-30, keine in den Ecken (params.flanschloecher)
    for (a, b) in P.flanschloecher():
        ax.add_patch(Circle((a, b), F["bolt_d"] / 2, fill=False, **KANTE))
    for (a, b) in F["dowel_at"]:
        ax.add_patch(Circle((a, b), F["dowel_d"] / 2, fill=True, color="0.3"))
    ax.plot([-HF - 6, HF + 6], [0, 0], **MITTE)
    ax.plot([0, 0], [-HF - 6, HF + 6], **MITTE)
    mass(ax, (-HF, HF), (HF, HF), "132", 12)
    mass(ax, (-F["bolt_rect"] / 2, HF), (F["bolt_rect"] / 2, HF), "120 Lochkreisrechteck", 24)
    mass(ax, (-HW, -HF), (HW, -HF), "100", 12, seite=-1)
    mass(ax, (HF, -F["dowel_at"][0][1]), (HF, F["dowel_at"][0][1]),
         "120 = 2 x 60 (Stifte)", 12, waagerecht=False)
    hinweis(ax, (F["bolt_rect"] / 2, F["bolt_rect"] / 2), "8 x Ø3,4 durchgehend,\nM3 mit Mutter", 14, 12)
    hinweis(ax, (F["groove_rect"] / 2, 0), "Dichtnut 5,5 x 1,5\nauf Rechteck 108,\nnur stromaufwaerts", 16, -28)
    hinweis(ax, (-HW, -HW), "Kanal 100 x 100,\nEcken 1 mm gefast", -60, -24)
    rahmen(ax, "Schnitt A-A: Flansch, Blick in Stroemungsrichtung")


def main(ziel):
    fig = plt.figure(figsize=(16.5, 11.7))     # A3 quer
    fig.suptitle("Referenz-Messstrecke 100 x 100 x 280 mm, Module 101 und 102 "
                 "(Masse in mm, Version 0.9.0-beta)",
                 fontsize=10, x=0.02, ha="left")
    a1 = fig.add_axes([0.04, 0.60, 0.92, 0.32]); draufsicht(a1)
    a2 = fig.add_axes([0.04, 0.22, 0.70, 0.34]); seitenansicht(a2)
    a3 = fig.add_axes([0.74, 0.20, 0.24, 0.30]); flanschschnitt(a3)
    fig.text(0.04, 0.165,
             "Bezugskanten: x = 0 ist die stromaufwaertige Flanschflaeche von Modul A, "
             "y = 0 und z = 0 ist die Kanalachse.\n"
             "Toleranzen, Begruendungen und die Punkte, die hier nicht gezeichnet sind "
             "(Gehaeusesitz, Portalanschluss, Dichtnuten im Detail): "
             "docs/Anforderungen_Messstrecke.md.\n"
             "Vorlage zum Importieren: out/parts/101_Messstreckenmodul_A_FDM_PETG_x1.step "
             "und 102_Messstreckenmodul_B_FDM_PETG_x1.step.\n"
             "Diese Zeichnung ist aus params/parameters.py erzeugt "
             "(scripts/masszeichnung.py); sie ist damit automatisch auf dem Stand des Modells.",
             fontsize=7, va="top")
    # Ziel immer relativ zu messeinrichtung/, nicht zum Arbeitsverzeichnis:
    # sonst landet die Zeichnung dort, wo man das Skript gerade aufruft.
    zp = pathlib.Path(ziel)
    if not zp.is_absolute():
        zp = pathlib.Path(__file__).resolve().parent.parent / zp
    ziel = str(zp)
    zp.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ziel)
    print("geschrieben:", ziel)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs/Masszeichnung_Messstrecke.pdf")

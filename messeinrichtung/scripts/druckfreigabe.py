# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Druckplatten der Messeinrichtung (Bauplan Stufe 1), nach dem Schema
von scripts/druckfreigabe.py auf dem Zweig main.

Je Platte ein Ordner mit Druckanweisung (PDF), stl/ (Teile in Drucklage)
und stp/ (Einbaulage). Plattennummern ab 101, damit sie sich nicht mit
den Platten der Turbine (1 bis 17) mischen.

**Entwurf und Freigabe sind getrennt.** Eine Platte, die nicht in
FREIGABE steht, wird nach `druckvorbereitung/Platte_N/` geschrieben, und
ihre Druckanweisung trägt quer den Vermerk "ENTWURF - nicht freigegeben".
Erst ein Eintrag in FREIGABE (Revision, Datum, wer) schreibt sie nach
`druckfreigabe/Platte_N/` und packt druckfreigabe.zip. So gilt die Regel
aus docs/Bauteilstatus.md auf main ("freigegeben = liegt in
druckfreigabe/") auch hier, und ein Entwurf kann nicht aus Versehen als
Freigabe gelesen werden.

Vor dem Schreiben prüft das Skript jedes Teil in Drucklage mit
scripts/_schichtpruefung.py (eine Hülle, Inseln, Überhänge,
Hohlräume). Eine Platte mit einer Fundstelle wird nicht geschrieben.

Aufruf: python scripts/druckfreigabe.py [--ohne-pruefung]
"""

import datetime
import pathlib
import shutil
import sys
import textwrap
import zipfile

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt                            # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages      # noqa: E402
from matplotlib.collections import PolyCollection         # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts import _schichtpruefung as S                  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = ROOT / "out" / "parts"
ENTWURF = ROOT / "druckvorbereitung"
FREI = ROOT / "druckfreigabe"
BED, GAP, EDGE = 256.0, 8.0, 4.0
REV = "Rev. 3"

# Freigegebene Platten: Nummer -> (Revision, Datum, freigegeben von).
# Leer: nichts ist freigegeben. Eintragen nur durch den Nutzer, nachdem
# die offenen Punkte der Platte (OFFEN) erledigt sind.
FREIGABE = {}

# Gedruckte Platten (Ordner heißt dann Platte_N_gedruckt)
GEDRUCKT = set()

# Teil: Name, Richtung aufs Bett (für _schichtpruefung), Lage in Worten,
# Schicht, Wände, Infill, Stützen, Hinweis, Nacharbeit
T = {
    106: dict(name="Endscheibe oben", unten="+Z", lage="Oberseite (Nabe) unten, Zungentasche oben",
              schicht=0.16, waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
              hinweis="Taschenfläche für die Profilzunge liegt oben; Maß der Tasche nach dem "
                      "Druck mit der Zunge eines Probeprofils prüfen (Presssitz 0,05).",
              nacharbeit="Klemmschlitz entgraten, Bohrung Ø8 mit Reibahle H7 nacharbeiten, "
                         "Einsatz M3 für die Rändelschraube."),
    113: dict(name="Messrahmen", unten="-Y", lage="Rückplatte unten (Außenfläche Y = -30)",
              schicht=0.16, waende="4 (1,6 mm)", infill="30 %, Lagerböcke massiv",
              stuetzen="Nein",
              hinweis="Präzisionsteil der Waage. Lagersitze Ø22 und Ø13 drucken als waagerechte "
                      "Kreise; Bett plan, erste Schicht langsam. Großes Teil (ca. 220 g): "
                      "Slicer-Vorschau prüfen.",
              nacharbeit="Lagersitze 608 mit Lager probieren (Schiebesitz, Loctite 641 erst nach "
                         "Abnahme); 3 Einsätze M3 in der Rückplatte (Joch 136), Einsätze der Zellen "
                         "und des Motors; Bohrungen Ø0,9 der Stabgelenke mit Bohrer 0,9 durchstoßen."),
    114: dict(name="Festrahmen", unten="-Z", lage="Unterseite unten, Stabkrägen oben", schicht=0.16,
              waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
              hinweis="Trägt die Zellen: plan drucken, kein Verzug (Brim 3 mm bei PETG empfohlen).",
              nacharbeit="Einsätze der Zellen, Zugstabbohrungen Ø6 mit Bohrer 6,0 nacharbeiten."),
    115: dict(name="Portalfuß", unten="-Z", lage="Fußplatte unten", schicht=0.2,
              waende="4 (1,6 mm)", infill="25 %", stuetzen="Nein",
              hinweis="Köcher 30,4 x 60,4 für das Profil; nach dem Druck mit dem Profilende probieren.",
              nacharbeit="Gewinde M5 in die Klemmbohrungen schneiden oder M5-Einsätze einschmelzen."),
    116: dict(name="Portalstrebe", unten="-X", lage="auf der Seite liegend (X-Fläche unten)",
              schicht=0.2, waende="4 (1,6 mm)", infill="25 %", stuetzen="Nein",
              hinweis="Bohrungen M5 liegen waagerecht und drucken als Kreise.",
              nacharbeit="keine"),
    117: dict(name="Portalquerhaupt", unten="-Z", lage="Platte unten, Rippen oben", schicht=0.2,
              waende="4 (1,6 mm)", infill="20 %", stuetzen="Nein",
              hinweis="244 mm lang, füllt das Bett fast ganz: Brim nur innen, Bett ganz sauber. "
                      "Größtes Teil der Stufe (ca. 475 g).",
              nacharbeit="Bohrungen Ø1,4 der Pendeldrähte mit Bohrer 1,4 durchstoßen."),
    122: dict(name="Kalibrierkreuz", unten="-Z", lage="Kreuz unten, Zunge oben", schicht=0.16,
              waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
              hinweis="Kerben (1,2 breit) oben auf den Armen: Kerbengrund ist die Schnurhöhe.",
              nacharbeit="Kerbengrund mit Feile 1 mm entgraten, Zunge in die Tasche von 106 probieren."),
    127: dict(name="Wellensperre", unten="-Z", lage="Unterseite unten", schicht=0.2,
              waende="massiv", infill="100 %", stuetzen="Nein",
              hinweis="Zapfen Ø12,9 unten abgeflacht.",
              nacharbeit="Mutter M3 in die Sechskanttasche, Zapfen in den Lagersitz Ø13 probieren."),
    128: dict(name="Rollenleiste", unten="-Y", lage="Anlagefläche am Bein unten, Gabeln stehen",
              schicht=0.2, waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
              hinweis="Achsbohrungen Ø3,1 waagerecht durch die Gabeln.",
              nacharbeit="Achsbohrungen mit Bohrer 3,0 nacharbeiten."),
    129: dict(name="Laufrad", unten="-X", lage="flach, Stirnseite unten", schicht=0.2,
              waende="massiv", infill="100 %", stuetzen="Nein",
              hinweis="Klein: zusammen mit größeren Teilen drucken, Kühlung voll.",
              nacharbeit="Lager 683 einpressen (Bohrung 7,0, Presssitz)."),
    130: dict(name="Rollenhänger", unten="-Z", lage="Querträger unten, Bügel stehen", schicht=0.2,
              waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
              hinweis="136 mm hoch auf schmaler Grundfläche: Brim 5 mm.",
              nacharbeit="Achsbohrungen mit Bohrer 3,0 nacharbeiten."),
    131: dict(name="Gewichtsträger", unten="-Z", lage="Schalenboden unten", schicht=0.2,
              waende="3 (1,2 mm)", infill="100 %", stuetzen="Nein",
              hinweis="Öse Ø1,8 als waagerechte Bohrung.",
              nacharbeit="Jeden Träger auf der Feinwaage wiegen und die Masse aufschreiben."),
    136: dict(name="Anschlagjoch", unten="+Y", lage="Anlagefläche an der Rückplatte unten",
              schicht=0.16, waende="massiv", infill="100 %", stuetzen="Nein",
              hinweis="Anschlagbohrung Ø6,4 steht senkrecht zur Bettebene: maßhaltig.",
              nacharbeit="Anschlagbohrung auf Ø6,40 messen (Stiftlehre), Bohrung Ø0,9 durchstoßen."),
}

# Platten: Nummer, Titel, Material, [(Nr, Anzahl)]
PLATTEN = [
    (101, "Portalquerhaupt", "PETG", [(117, 1)]),
    (102, "Portalfüße und Portalstreben", "PETG", [(115, 4), (116, 2)]),
    (103, "Waage: Messrahmen, Festrahmen, Anschlagjoch, Endscheibe oben, Kalibrierkreuz",
     "PETG", [(113, 1), (114, 1), (136, 1), (106, 1), (122, 1)]),
    (104, "Kalibrieraufbau: Rollenleisten, Rollenhänger, Laufräder, Gewichtsträger, Wellensperre",
     "PETG", [(128, 2), (130, 2), (127, 1), (131, 4), (129, 12)]),
]

# Was vor der Freigabe der Platte erledigt sein muss (docs/Bauplan.md)
OFFEN = {
    101: ["Aluminiumprofile 30 x 60 gekauft und Lage der Kernbohrungen gemessen "
          "(Abstand 30 mm angenommen, PORTAL['kern_y'] = 15)."],
    102: ["Profilmaß 30,0 x 60,0 am gekauften Profil gemessen (Köcher 30,4 x 60,4)."],
    103: ["Wägezellen 500 g und 100 g gekauft und ausgemessen (Messliste 1): Lochbild, "
          "Länge, Lage der Gewinde. Davon hängen 113, 114 und 136 ab.",
          "Lager 608 und 686 gekauft, Außendurchmesser gemessen (Sitz Ø22 und Ø13)."],
    104: ["Lager 683 gekauft, Außendurchmesser gemessen (Laufrad Ø7,0).",
          "Platten 101 bis 103 gedruckt und montiert (Rollen hängen an den Beinen)."],
}

ROT = {k: S.drehung(k) for k in S.ROT}


def quelle(nr, ext):
    f = sorted(PARTS.glob(f"{nr}_*.{ext}"))
    assert f, (nr, ext)
    return f[0]


def drucklage(nr):
    m = trimesh.load(str(quelle(nr, "stl")), force="mesh")
    m.apply_transform(ROT[T[nr]["unten"]])
    m.apply_translation(-m.bounds[0])
    return m


def _drehen90(m):
    m = m.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))
    m.apply_translation(-m.bounds[0])
    return m


def anordnen(items):
    """Regalpackung, größte Teile zuerst, jedes Teil auch um 90 Grad
    gedreht versucht. items: [(nr, mesh, anzahl)] -> [(nr, mesh)]"""
    stuecke = []
    for nr, m, n in items:
        stuecke += [(nr, m)] * n
    stuecke.sort(key=lambda s: -s[1].extents[0] * s[1].extents[1])
    belegt = []                        # (x0, y0, x1, y1)
    out = []
    for nr, m in stuecke:
        gesetzt = False
        for mm_ in (m, _drehen90(m)):
            w, h = mm_.extents[:2]
            kand = [(EDGE, EDGE)] + [(b[2] + GAP, b[1]) for b in belegt] \
                + [(b[0], b[3] + GAP) for b in belegt] + [(EDGE, b[3] + GAP) for b in belegt]
            kand.sort(key=lambda p: (p[1], p[0]))
            for (x, y) in kand:
                if x + w > BED - EDGE + 1e-6 or y + h > BED - EDGE + 1e-6:
                    continue
                if all(x + w + GAP / 2 <= b[0] or x >= b[2] + GAP / 2
                       or y + h + GAP / 2 <= b[1] or y >= b[3] + GAP / 2 for b in belegt):
                    t = mm_.copy()
                    t.apply_translation([x, y, 0])
                    out.append((nr, t))
                    belegt.append((x, y, x + w, y + h))
                    gesetzt = True
                    break
            if gesetzt:
                break
        if not gesetzt:
            raise RuntimeError(f"Teil {nr} passt nicht mehr auf die Platte")
    return out


def bild(ax, layout):
    ax.add_patch(plt.Rectangle((0, 0), BED, BED, fill=False, lw=1.2, ec="#444"))
    farben = plt.cm.tab10.colors
    nrs = []
    for nr, m in layout:
        if nr not in nrs:
            nrs.append(nr)
        c = farben[nrs.index(nr) % 10]
        top = m.triangles[m.face_normals[:, 2] > 0.3][:, :, :2]
        ax.add_collection(PolyCollection(top, facecolors=[c], edgecolors="none", alpha=0.85))
        cx, cy = m.bounds.mean(axis=0)[:2]
        if min(m.extents[:2]) > 25:
            ax.text(cx, cy, str(nr), ha="center", va="center", fontsize=10, weight="bold")
    ax.set_xlim(-4, BED + 4)
    ax.set_ylim(-4, BED + 4)
    ax.set_aspect("equal")
    ax.set_xticks([0, 64, 128, 192, 256])
    ax.set_yticks([0, 64, 128, 192, 256])
    ax.tick_params(labelsize=7)
    ax.set_title("Lage auf dem Bett (Draufsicht, 256 x 256 mm)", fontsize=9)


def _text(fig, y, s, fontsize=8.0, **kw):
    """Text ab y nach unten, von Hand umbrochen; gibt das neue y zurück."""
    breite = int(0.88 * 8.27 * 72 / (fontsize * 0.56))
    zeilen = textwrap.wrap(s, breite) or [""]
    fig.text(0.06, y, "\n".join(zeilen), va="top", fontsize=fontsize, linespacing=1.3, **kw)
    return y - len(zeilen) * fontsize * 1.3 / (11.69 * 72) - 0.006


def pdf(pfad, nummer, titel, material, inhalt, layout, pruef, frei):
    stand = (f"freigegeben am {frei[1]} ({frei[0]}, {frei[2]})" if frei
             else f"{REV}, Stand {datetime.date.today():%d.%m.%Y}, NICHT freigegeben")
    with PdfPages(pfad) as pp:
        fig = plt.figure(figsize=(8.27, 11.69))
        if not frei:
            fig.text(0.5, 0.5, "ENTWURF – nicht freigegeben", rotation=55, fontsize=50,
                     color="#d0302f", alpha=0.18, ha="center", va="center", weight="bold")
        y = _text(fig, 0.975, f"Druckanweisung Platte {nummer}: {titel}", fontsize=12,
                  weight="bold")
        _text(fig, y, f"Windkanal-Messeinrichtung, Bauplan Stufe 1. {stand}. "
                      f"Material: {material}. Drucker mit Bauraum 256 x 256 mm, Düse 0,4 mm.",
              fontsize=8.5)
        kopf = ["Nr", "Bauteil", "Anz.", "Lage auf dem Bett", "Schicht", "Wände", "Infill", "Stützen"]
        zeilen = [[str(nr), T[nr]["name"], str(n), T[nr]["lage"],
                   f"{T[nr]['schicht']:.2f} mm".replace(".", ","), T[nr]["waende"],
                   T[nr]["infill"], T[nr]["stuetzen"]] for nr, n in inhalt]
        ax = fig.add_axes([0.04, 0.70, 0.92, 0.21])
        ax.axis("off")
        tab = ax.table(cellText=zeilen, colLabels=kopf, loc="upper center", cellLoc="left",
                       colWidths=[0.05, 0.17, 0.05, 0.31, 0.08, 0.11, 0.13, 0.08])
        tab.auto_set_font_size(False)
        tab.set_fontsize(6.8)
        tab.scale(1, 1.5)
        for (r, _), cell in tab.get_celld().items():
            if r == 0:
                cell.set_facecolor("#e6ebf2")
                cell.set_text_props(weight="bold")
        ax2 = fig.add_axes([0.2, 0.30, 0.6, 0.38])
        bild(ax2, layout)
        y = _text(fig, 0.27, "Schichtprüfung in Drucklage (scripts/_schichtpruefung.py)",
                  fontsize=9.5, weight="bold")
        for nr, _ in inhalt:
            e = pruef.get(nr)
            if e is None:
                s = f"{nr} {T[nr]['name']}: nicht geprüft (--ohne-pruefung)"
            else:
                s = (f"{nr} {T[nr]['name']}: {e['schichten']} Schichten, "
                     f"{'wasserdicht' if e['wasserdicht'] else 'NICHT wasserdicht'}, "
                     f"{e['huellen']} Hülle, {len(e['inseln'])} Inseln, "
                     f"{len(e['hohlraeume'])} Hohlräume, "
                     f"{sum(1 for o in e['ueberhaenge'] if o['kritisch'])} Überhänge über "
                     f"{S.SPAN_OK:.0f} mm")
            y = _text(fig, y, s, fontsize=7.5)
        if not frei and nummer in OFFEN:
            y = _text(fig, y - 0.01, "Vor der Freigabe offen", fontsize=9.5, weight="bold",
                      color="#d0302f")
            for o in OFFEN[nummer]:
                y = _text(fig, y, "• " + o, fontsize=7.5)
        pp.savefig(fig)
        plt.close(fig)

        fig = plt.figure(figsize=(8.27, 11.69))
        if not frei:
            fig.text(0.5, 0.5, "ENTWURF – nicht freigegeben", rotation=55, fontsize=50,
                     color="#d0302f", alpha=0.18, ha="center", va="center", weight="bold")
        y = _text(fig, 0.965, "Hinweise je Bauteil", fontsize=11, weight="bold")
        for nr, _ in inhalt:
            t = T[nr]
            s = f"{nr} {t['name']}: {t['hinweis'] or 'keine'}  Nacharbeit: {t['nacharbeit']}"
            y = _text(fig, y, s, fontsize=8)
        y = _text(fig, y - 0.01, "Allgemein", fontsize=11, weight="bold")
        for s in ["Im Slicer X-Y-Lochkompensation = 0 lassen.",
                  "Dateien in stl/ sind schon in Drucklage gedreht; Anzahl über 1 im Slicer vervielfachen.",
                  "stp/ enthält die Konstruktion in Einbaulage, zum Nachmessen.",
                  "PETG trocken (4 h bei 65 °C), Bett mit Kleber oder Texturplatte, erste Schicht langsam.",
                  "Gewindeeinsätze M3 senkrecht und bündig einschmelzen.",
                  "Nach dem Druck: Maße der Lagersitze, Bohrungen und Anlageflächen nach "
                  "docs/Bauplan.md, Stufe 1, Prüfschritt P1-1 messen und eintragen."]:
            y = _text(fig, y, "• " + s, fontsize=8)
        _text(fig, y - 0.02, "Gedruckt am ____________  von ____________  Drucker ____________  "
                      "Material/Farbe ____________", fontsize=8)
        pp.savefig(fig)
        plt.close(fig)


def ordner_fuer(nummer):
    if nummer in FREIGABE:
        return FREI / (f"Platte_{nummer}_gedruckt" if nummer in GEDRUCKT else f"Platte_{nummer}")
    return ENTWURF / f"Platte_{nummer}"


def main(pruefen=True):
    fehler = 0
    for nummer, titel, material, inhalt in PLATTEN:
        schichten = {T[nr]["schicht"] for nr, _ in inhalt}
        assert len(schichten) == 1, f"Platte {nummer}: verschiedene Schichthöhen {schichten}"
        pruef = {}
        if pruefen:
            for nr, _ in inhalt:
                e = S.pruefe(quelle(nr, "stl"), T[nr]["unten"], T[nr]["schicht"])
                pruef[nr] = e
                print(S.bericht(f"  {nr} {T[nr]['name']}", e))
        schlecht = [nr for nr, e in pruef.items() if e["kritisch"]]
        if schlecht:
            print(f"Platte {nummer}: NICHT geschrieben, Fundstellen an {schlecht}")
            fehler += 1
            continue
        ordner = ordner_fuer(nummer)
        ordner.mkdir(parents=True, exist_ok=True)
        for sub in ("stl", "stp"):
            if (ordner / sub).exists():
                shutil.rmtree(ordner / sub)
            (ordner / sub).mkdir()
        for alt in ordner.glob("Druckanweisung_Platte_*.pdf"):
            alt.unlink()
        items = []
        for nr, n in inhalt:
            m = drucklage(nr)
            name = f"{nr}_{T[nr]['name'].replace(' ', '_')}"
            m.export(str(ordner / "stl" / f"{name}.stl"))
            shutil.copy(quelle(nr, "step"), ordner / "stp" / f"{name}.stp")
            items.append((nr, m, n))
        layout = anordnen(items)
        pdf(ordner / f"Druckanweisung_Platte_{nummer}.pdf", nummer, titel, material, inhalt,
            layout, pruef, FREIGABE.get(nummer))
        print(f"Platte {nummer}: {titel} ({len(layout)} Teile) -> {ordner.relative_to(ROOT)}")
    if FREIGABE:
        z = ROOT / "druckfreigabe.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(FREI.rglob("*")):
                if f.is_file() and not f.name.endswith(".gcode.3mf"):
                    zf.write(f, f.relative_to(FREI))
        print(z, z.stat().st_size // 1024, "kB")
    else:
        print("Keine Platte freigegeben (FREIGABE ist leer): kein druckfreigabe.zip.")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(pruefen="--ohne-pruefung" not in sys.argv))

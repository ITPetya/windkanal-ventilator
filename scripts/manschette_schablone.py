"""Zuschneideschablone Manschette Austrittsdiffusor (Rev. 10) -> docs/pdf/Manschette_Schablone.pdf.

Seite 1: A3 quer, ein Bogenteil 1:1 (zweimal schneiden). Seiten 2-3: dasselbe Teil auf zwei A4-Kacheln
(quer) mit Passkreuzen und 100-mm-Pruefmass. Seite 4: Belegung der Silikonplatte 500 x 500 (1:5) und
Anzeichnen mit Schnur und Nagel. Masse aus scripts/_manschette.py (params.MANSCHETTE, AUSTRITT).
Typst (Python-Paket), Quelle wird nach docs/pdf/src/manschette_schablone.typ geschrieben."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import typst  # noqa: E402

from params import parameters as P  # noqa: E402
from scripts import _manschette as MZ  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "pdf" / "src"


def fmt(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def _pt(x, y):
    return f"({x:.3f}mm, {y:.3f}mm)"


def _poly(pts, stroke="0.35pt", closed=False, dash=None):
    d = f', stroke: (thickness: {stroke}, dash: "{dash}")' if dash else f", stroke: {stroke}"
    segs = [f"curve.move({_pt(*pts[0])})"] + [f"curve.line({_pt(x, y)})" for x, y in pts[1:]]
    if closed:
        segs.append("curve.close()")
    return f"#place(top + left, curve({d[2:]}, " + ", ".join(segs) + "))\n"


def _text(x, y, s, size="8pt", angle=0.0):
    rot = f"rotate({angle:.2f}deg, origin: center, reflow: false)[" if angle else "["
    return f'#place(top + left, dx: {x:.2f}mm, dy: {y:.2f}mm, {rot}#text(size: {size})[{s}]])\n'


def _cross(x, y, r=6.0):
    out = _poly([(x - r, y), (x + r, y)], "0.3pt") + _poly([(x, y - r), (x, y + r)], "0.3pt")
    k = 24
    circ = [(x + r * 0.55 * math.cos(2 * math.pi * i / k), y + r * 0.55 * math.sin(2 * math.pi * i / k)) for i in range(k + 1)]
    return out + _poly(circ, "0.3pt")


def _scale_bar(x, y):
    out = _poly([(x, y), (x + 100, y)], "0.6pt")
    for i in range(11):
        h = 4.0 if i in (0, 5, 10) else 2.0
        out += _poly([(x + 10 * i, y), (x + 10 * i, y - h)], "0.4pt")
    return out + _text(x, y + 1.5, "Prüfmaß 100 mm: nachmessen, Drucker auf 100 % (keine Anpassung)", "7pt")


def piece(z, ox, oy, clip=None):
    """Bogenteil mit Hilfslinien; ox/oy = Seitenlage des Scheitels aussen (x = 0, y = Ro).
    clip = (x0, x1) Teilbereich in Teilkoordinaten (fuer Kacheln)."""
    ph = math.radians(z["phi_deg"]) / 2.0
    ov = math.radians(z["ov_deg"])
    ri, ro = z["ri"], z["ro"]

    def P_(x, y):
        return ox + x, oy + (ro - y)

    def arc(r, f0, f1, n=160):
        pts = []
        for i in range(n + 1):
            f = f0 + (f1 - f0) * i / n
            x, y = r * math.sin(f), r * math.cos(f)
            if clip is None or clip[0] - 1e-9 <= x <= clip[1] + 1e-9:
                pts.append(P_(x, y))
        return pts

    out = ""
    outline = arc(ro, -ph, ph) + arc(ri, ph, -ph)
    if clip is None:
        outline.append(outline[0])
    out += _poly(arc(ro, -ph, ph), "0.6pt") + _poly(arc(ri, ph, -ph), "0.6pt")
    for f in (-ph, ph):
        x0, x1 = ri * math.sin(f), ro * math.sin(f)
        if clip is None or clip[0] <= min(x0, x1) and max(x0, x1) <= clip[1]:
            out += _poly([P_(ri * math.sin(f), ri * math.cos(f)), P_(ro * math.sin(f), ro * math.cos(f))], "0.6pt")
    # Mitte der Binderzonen (gestrichelt) und Ueberlappung (strichpunktiert)
    out += _poly(arc(ri + z["e_st"], -ph, ph), "0.3pt", dash="dashed")
    out += _poly(arc(ro - z["e_mu"], -ph, ph), "0.3pt", dash="dashed")
    f = ph - ov
    xo = ro * math.sin(f)
    if clip is None or clip[0] <= xo <= clip[1]:
        out += _poly([P_(ri * math.sin(f), ri * math.cos(f)), P_(ro * math.sin(f), ro * math.cos(f))], "0.3pt",
                     dash="dash-dotted")
    return out


def labels(z, ox, oy, part=None):
    ri, ro = z["ri"], z["ro"]
    out = ""
    xs = [0.0] if part is None else ([-70.0] if part == 0 else [70.0])
    for x in xs:
        yi = math.sqrt(ri ** 2 - x ** 2)
        yo = math.sqrt(ro ** 2 - x ** 2)
        a = math.degrees(math.asin(x / ro))
        out += _text(ox + x - 35, oy + (ro - yo) + 2.0, "Muffenseite (Ø168, Rand aussen)", "7pt", a)
        out += _text(ox + x - 35, oy + (ro - yi) - 6.0, "Stutzenseite (Ø158, Rand innen)", "7pt", a)
        out += _text(ox + x - 30, oy + (ro - yo) + 13.0, "-- -- Mitte Kabelbinder", "6.5pt", a)
    return out


def main():
    z = MZ.zuschnitt()
    bl = MZ.belegung(z)
    MS = P.MANSCHETTE
    ph = math.radians(z["phi_deg"]) / 2.0
    w_piece = 2 * z["ro"] * math.sin(ph)
    h_piece = z["sag"]
    doc = ['#set text(font: "DejaVu Sans", lang: "de")\n']
    # --- Seite 1: A3 quer ---
    doc.append('#set page(paper: "a3", flipped: true, margin: 0mm)\n')
    ox, oy = 210.0, 60.0
    doc.append(_text(15, 10, "*Manschette Austrittsdiffusor – Zuschneideschablone 1:1 (Rev. 10)*", "13pt"))
    doc.append(_text(15, 18, f"Silikonplatte 1,0 mm, 40 Shore A. Dieses Teil *2 x* schneiden. Kegelmantel-Abwicklung: "
                             f"R innen {fmt(z['ri'])} mm, R außen {fmt(z['ro'])} mm, Breite {fmt(z['w'])} mm, "
                             f"Winkel je Teil {fmt(z['phi_deg'], 2)}° (davon {fmt(z['ov_deg'], 2)}° = 15 mm Überlappung).", "9pt"))
    doc.append(piece(z, ox, oy))
    doc.append(labels(z, ox, oy))
    doc.append(_text(ox + w_piece / 2 - 70, oy + 3, "strichpunktiert: Überlappung 15 mm (Sil-Poxy)", "7pt"))
    doc.append(_scale_bar(20, 280))
    info = (f"Sehne innen {fmt(z['chord_i'])} mm, außen {fmt(z['chord_o'])} mm; Höhe {fmt(h_piece)} mm.  "
            f"Umfang passt in der Mitte beider Kabelbinderzonen ({fmt(z['e_st'])} mm vom Rand). Schlaufe +{fmt(MS['slack'], 0)} mm "
            f"ist in der Breite enthalten.")
    doc.append(_text(20, 255, info, "8pt"))
    doc.append(_text(20, 262, "Ohne Drucker: Nagel als Mittelpunkt, Schnur mit Stift; Längen siehe Seite 4.", "8pt"))
    # --- Seiten 2-3: A4 quer, Kacheln ---
    half = w_piece / 2.0
    for k, clip in enumerate(((-half - 1, 10.0), (-10.0, half + 1))):
        doc.append('#pagebreak()\n#set page(paper: "a4", flipped: true, margin: 0mm)\n')
        ox_ = 148.5 + (half / 2.0 - 5.0 if k == 0 else -half / 2.0 + 5.0)
        oy_ = 55.0
        doc.append(_text(12, 10, f"*Manschette – Schablone 1:1, Kachel {k + 1} von 2 (A4)*", "11pt"))
        doc.append(_text(12, 17, "Beide Kacheln an den Passkreuzen deckungsgleich übereinanderlegen (10 mm Überlappung, "
                                 "Linie x = 0), festkleben, Teil 2 x schneiden.", "8pt"))
        doc.append(piece(z, ox_, oy_, clip=clip))
        for xx in (0.0, (-8.0 if k == 0 else 8.0)):
            pass
        # Passkreuze auf der Linie x = 0 (Teilkoordinaten), ueber und unter dem Teil
        for yy in (z["ro"] + 8.0, z["ri"] * math.cos(ph) - 10.0):
            doc.append(_cross(ox_, oy_ + (z["ro"] - yy)))
        doc.append(_poly([(ox_, oy_ - 12), (ox_, oy_ + h_piece + 14)], "0.25pt", dash="dotted"))
        doc.append(labels(z, ox_, oy_, part=k))
        doc.append(_scale_bar(20, 195))
    # --- Seite 4: Belegung und Anzeichnen mit Schnur ---
    doc.append('#pagebreak()\n#set page(paper: "a4", flipped: false, margin: 15mm)\n#set text(size: 9pt)\n')
    s = 0.24
    px, py = MS["plate"]
    m = MS["plate_margin"]
    hw, hl = MS["haut_strip"]
    g = MS["kerf"]
    lines = []
    lines.append("= Manschette: Anzeichnen und Plattenbelegung\n")
    lines.append(f"Silikonplatte {fmt(px, 0)} x {fmt(py, 0)} x 1,0 mm (40 Shore A). Oben die Hautstreifen der Kupplung "
                 f"({fmt(hw)} x {fmt(hl, 0)} mm, Platz für {bl['n_haut']}), unten die beiden Bogenteile, gleich "
                 f"ausgerichtet und um {fmt(bl['d'])} mm entlang der Mittellinie versetzt (Skizze, nicht maßstäblich).\n\n")
    doc.append("".join(lines))
    # Plattenskizze (Massstab 0,3 mm je mm -> 150 mm breit)
    sk = '#block(width: 120mm, height: 122mm)[\n'
    sk += f'#place(top + left, rect(width: {px * s:.2f}mm, height: {py * s:.2f}mm, stroke: 0.5pt))\n'
    for i in range(bl["n_haut"]):
        y = m + i * (hw + g)
        sk += f'#place(top + left, dx: {m * s:.2f}mm, dy: {y * s:.2f}mm, rect(width: {hl * s:.2f}mm, height: {hw * s:.2f}mm, stroke: 0.3pt, fill: luma(230)))\n'
    y_arc_top = py - m - bl["h_arcs"]
    for j, dd in enumerate((bl["d"], 0.0)):
        # Teil j: Scheitel aussen bei y = y_arc_top + (d - dd)
        cx = px / 2.0
        top = y_arc_top + (bl["d"] - dd)
        pts = []
        for (x, y) in MZ.piece_outline(z, 60):
            pts.append(((cx + x) * s, (top + (z["ro"] - y)) * s))
        pts.append(pts[0])
        sk += ("#place(top + left, polygon(stroke: 0.4pt, fill: rgb(240, 180, 160), "
               + ", ".join(f"({a:.2f}mm, {b:.2f}mm)" for a, b in pts[:-1]) + "))\n")
    sk += "]\n"
    doc.append(sk)
    ri, ro = z["ri"], z["ro"]
    f = math.radians(z["phi_deg"])
    doc.append(f"""
== Anzeichnen ohne Drucker (Schnur und Nagel)
+ Platte auf eine Unterlage legen, die nach unten mindestens {fmt(ro + 20, 0)} mm Platz hat (Mittelpunkt liegt außerhalb der Platte).
+ Mittellinie des Teils senkrecht zur Plattenkante ziehen; auf ihr den Nagel {fmt(ri, 1)} mm unter dem gewünschten Innenrand einschlagen.
+ Schnur mit Stift: Länge *{fmt(ri, 1)} mm* → Innenrand (Stutzenseite), Länge *{fmt(ro, 1)} mm* → Außenrand (Muffenseite).
+ Enden: auf dem Innenrand von der Mittellinie je *{fmt(z['chord_i'] / 2, 1)} mm* (halbe Sehne) abtragen, auf dem Außenrand je *{fmt(z['chord_o'] / 2, 1)} mm*; Enden geradlinig verbinden (sie zeigen zum Nagel).
+ Überlappung: an einem Ende 15 mm auf dem Innenrand zurück anzeichnen (dort kommt Sil-Poxy hin).
+ Hilfslinien Kabelbinder: Schnur {fmt(ri + z['e_st'], 1)} mm (Stutzen) und {fmt(ro - z['e_mu'], 1)} mm (Muffe).
+ Zweites Teil gleich, um {fmt(bl['d'], 1)} mm auf der Mittellinie nach außen versetzt (Nagel versetzen).

== Kennwerte
Breite {fmt(z['w'])} mm, Winkel je Teil {fmt(z['phi_deg'], 2)}° (Ring {fmt(z['theta_deg'], 2)}° + 2 x 15 mm Überlappung), Sehnen {fmt(z['chord_i'])} / {fmt(z['chord_o'])} mm, Höhe des Teils {fmt(z['sag'])} mm.
Der Umfang passt in der Mitte der Kabelbinderzonen am Stutzen (Ø{fmt(2 * P.AUSTRITT['r_st_o'], 1)}) und an der Muffe (Ø{fmt(2 * P.AUSTRITT['r_mu_o'], 1)}); ein gerader Streifen hätte am Stutzen {fmt(z['straight_excess'], 0)} mm Falten.
Montage: Montageanleitung Abschnitt 8, Schritt 7. Lizenz CC BY-SA 4.0.
""")
    src = SRC / "manschette_schablone.typ"
    src.write_text("".join(doc), encoding="utf-8")
    out = ROOT / "docs" / "pdf" / "Manschette_Schablone.pdf"
    typst.compile(str(src), output=str(out), root=str(SRC), font_paths=["/usr/share/fonts/truetype/dejavu"])
    print(f"Manschette-Schablone: {out.relative_to(ROOT)} (R {z['ri']:.1f} / {z['ro']:.1f} mm, {z['phi_deg']:.2f} Grad)")


if __name__ == "__main__":
    main()

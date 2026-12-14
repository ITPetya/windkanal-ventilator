# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Fremde Kanalteile vermessen und gegen die Schnittstelle prüfen.

Aufruf:  python scripts/pruefe_handteile.py <datei.stl|datei.step> [...]
         python scripts/pruefe_handteile.py --json out/pruefung_handteile.json <datei> ...

Gedacht für Kanalteile, die nicht aus diesem Ordner kommen (Einlauf,
Beruhigungskammer, Düse, Messstrecke, Auslass, Versuchskammer), egal ob
selbst gezeichnet, gekauft oder übernommen. Das Skript liest nur und
ändert nichts. Es misst, was sich aus einem Netz messen lässt, und
vergleicht es mit den Festlegungen aus `docs/Schnittstellen.md` 2 und
`params/parameters.py`.

Jede Prüfung endet auf einem von vier Urteilen:
  ok          gemessen und innerhalb der Toleranz
  FEHLER      gemessen und außerhalb der Toleranz
  Hinweis     auffällig, aber keine harte Grenze verletzt
  offen       nicht prüfbar (das Netz gibt es nicht her)

Grenzen des Verfahrens: ein STL ist nur ein Dreiecksnetz. Rundungen
sind Sehnenzüge, Bohrungen Vielecke, und ob eine Fläche eine Dichtnut
ist oder eine Kerbe, weiß das Netz nicht. Maße werden deshalb mit
0,1 mm Unsicherheit angegeben, und wo das Urteil knapp ausfällt, steht
es als Hinweis und nicht als Fehler. Eine STEP-Datei wäre eindeutig.
"""

import json
import pathlib
import sys

import numpy as np
import trimesh

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P   # noqa: E402

TOL = 0.1          # Messunsicherheit am Netz, mm
BAURAUM = min(P.BUILD_VOLUME)


def lade(pfad):
    p = pathlib.Path(pfad)
    if p.suffix.lower() in (".step", ".stp"):
        import cadquery as cq
        solid = cq.importers.importStep(str(p))
        verts, faces = solid.val().tessellate(0.05)
        return trimesh.Trimesh(vertices=[(v.x, v.y, v.z) for v in verts],
                               faces=faces, process=True)
    return trimesh.load(str(p), process=True)


def netzbefund(m):
    """Ist das überhaupt ein Bauteil? Ein Netz aus einer Bildkonvertierung
    hat ausschließlich achsparallele Flächen und ist nicht geschlossen."""
    n = m.face_normals
    a = trimesh.triangles.area(m.triangles)
    gesamt = a.sum()
    # Entscheidend ist die Neigung gegen die Bauebene: ein Kanalteil mit
    # Düse, Kegel oder Rundung hat Flächen, die weder waagerecht noch
    # senkrecht stehen. Eine 2,5D-Extrusion hat davon keine einzige.
    nz = np.abs(n[:, 2])
    geneigt = a[(nz > 0.01) & (nz < 0.99)].sum()
    anteil_schraeg = geneigt / gesamt if gesamt else 0.0
    z = np.unique(np.round(m.vertices[:, 2], 4))
    raster = None
    if len(z) > 1:
        h = z.max() - z.min()
        for teiler in (64, 128, 256):
            if np.allclose(z / (h / teiler), np.round(z / (h / teiler)), atol=1e-3):
                raster = teiler
                break
    return dict(dreiecke=int(len(m.faces)),
                geschlossen=bool(m.is_watertight),
                volumen_cm3=round(m.volume / 1000.0, 1) if m.is_volume else None,
                flaeche_cm2=round(m.area / 100.0, 1),
                anteil_geneigte_flaechen=round(float(anteil_schraeg), 4),
                z_stufen=int(len(z)),
                z_raster=raster)


def schnitt(m, achse, t):
    """Querschnitt an der Stelle t: Gesamtfläche, Zahl der Konturen,
    größte Innenfläche (das ist der Kanal) und deren Maße."""
    n = np.zeros(3)
    n[achse] = 1.0
    s = m.section(plane_origin=n * t, plane_normal=n)
    if s is None:
        return None
    pl, _ = s.to_planar()
    pol = pl.polygons_full
    if not pol:
        return None
    innen = []
    for q in pol:
        for ring in q.interiors:
            xs, ys = np.array(ring.coords).T
            innen.append((abs(_shoelace(xs, ys)), xs.max() - xs.min(), ys.max() - ys.min()))
    innen.sort(reverse=True)
    b = pl.bounds
    return dict(t=round(float(t), 2),
                aussen_mm2=round(float(sum(q.area for q in pol)), 1),
                konturen=len(pol),
                innen_n=len(innen),
                innen_mm2=round(float(innen[0][0]), 1) if innen else 0.0,
                innen_bb=[round(float(innen[0][1]), 2), round(float(innen[0][2]), 2)] if innen else None,
                aussen_bb=[round(float(b[1][0] - b[0][0]), 2), round(float(b[1][1] - b[0][1]), 2)])


def _shoelace(x, y):
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def pruefe(pfad):
    m = lade(pfad)
    name = pathlib.Path(pfad).name
    erg = dict(datei=name, befunde=[])
    nb = netzbefund(m)
    erg["netz"] = nb
    ext = m.bounds[1] - m.bounds[0]
    erg["bbox_mm"] = [round(float(v), 2) for v in ext]

    def sag(urteil, text):
        erg["befunde"].append(dict(urteil=urteil, text=text))

    # 1. Ist es ein Bauteil?
    ist_bauteil = True
    if nb["anteil_geneigte_flaechen"] < 0.001:
        sag("FEHLER", "Keine einzige Fläche ist gegen die Bauebene geneigt "
                      "(Anteil 0,0 %): das Netz besteht nur aus waagerechten "
                      "Deck- und senkrechten Mantelflächen. Eine Düse, ein "
                      "Kegel oder eine Rundung kann darin nicht vorkommen; "
                      "es ist eine flache Platte mit einem Umriss.")
        ist_bauteil = False
    if not nb["geschlossen"]:
        sag("FEHLER", f"Das Netz ist nicht geschlossen ({nb['dreiecke']} Dreiecke, "
                      "keine zusammenhängende Oberfläche). Es lässt sich weder "
                      "sicher slicen noch das Volumen bestimmen.")
        ist_bauteil = False
    if nb["z_raster"]:
        sag("FEHLER", f"Alle Höhen sind ganzzahlige Vielfache von Bauhöhe/"
                      f"{nb['z_raster']}. Das ist das Raster einer Graustufen-"
                      "umsetzung (Bild nach STL), kein konstruiertes Maß.")
        ist_bauteil = False

    # 2. Bauraum
    passt_bauraum = all(v <= BAURAUM + 1e-6 for v in ext)
    if passt_bauraum:
        sag("ok", f"Bauraum: {ext[0]:.0f} x {ext[1]:.0f} x {ext[2]:.0f} mm "
                  f"passt in {BAURAUM} mm.")
    else:
        sag("FEHLER", f"Bauraum: {ext[0]:.0f} x {ext[1]:.0f} x {ext[2]:.0f} mm, "
                      f"der P2S kann {BAURAUM} mm. Das Teil muss geteilt werden.")

    if not ist_bauteil:
        sag("offen", "Alle weiteren Prüfungen (Querschnitte, Kontraktion, "
                     "Flansch, Wandstärke, Achshöhe) entfallen, weil die Datei "
                     "kein Volumenkörper ist.")
        return erg

    # 3. Querschnitte entlang der längsten Achse
    achse = int(np.argmax(ext))
    erg["stroemungsachse"] = "xyz"[achse]
    lo, hi = m.bounds[0][achse], m.bounds[1][achse]
    schnitte = []
    for t in np.linspace(lo + 0.5, hi - 0.5, 41):
        s = schnitt(m, achse, t)
        if s:
            schnitte.append(s)
    erg["schnitte"] = schnitte
    mit_kanal = [s for s in schnitte if s["innen_mm2"] > 100.0]
    if len(mit_kanal) < 2:
        sag("offen", "Kein durchgehender Innenkanal gefunden, Kontraktion und "
                     "Wandstärke nicht prüfbar.")
        return erg

    a_ein, a_aus = mit_kanal[0], mit_kanal[-1]
    kv = a_ein["innen_mm2"] / a_aus["innen_mm2"]
    erg["kontraktionsverhaeltnis"] = round(kv, 2)
    if kv >= 6.25 - 0.05:
        sag("ok", f"Kontraktionsverhältnis {kv:.2f} (gefordert >= 6,25, "
                  "Schnittstellen 2).")
    elif kv > 1.2:
        sag("FEHLER", f"Kontraktionsverhältnis {kv:.2f} < 6,25. Die "
                      "Beruhigungskammer ist zu klein oder der Austritt zu "
                      "groß; die Turbulenz in der Messstrecke steigt.")

    # 4. Austritt 100 x 100
    bb = a_aus["innen_bb"]
    if bb and abs(bb[0] - 100.0) <= 0.3 and abs(bb[1] - 100.0) <= 0.3:
        sag("ok", f"Austrittsquerschnitt {bb[0]:.2f} x {bb[1]:.2f} mm "
                  "(gefordert 100,0 x 100,0 +-0,3).")
    elif bb:
        sag("FEHLER", f"Austrittsquerschnitt {bb[0]:.2f} x {bb[1]:.2f} mm statt "
                      "100,0 x 100,0. Jede Abweichung ist eine Stufe am Flansch "
                      "zur Messstrecke (zulässig 0,2 mm).")

    # 5. Wandstärke, grob aus Außen- und Innenmaß
    staerken = []
    for s in mit_kanal:
        if s["innen_bb"] and s["aussen_bb"]:
            staerken.append(min((s["aussen_bb"][0] - s["innen_bb"][0]) / 2,
                                (s["aussen_bb"][1] - s["innen_bb"][1]) / 2))
    if staerken:
        w = min(staerken)
        erg["wand_min_mm"] = round(float(w), 2)
        if w >= 2.4:
            sag("ok", f"dünnste gemessene Wand {w:.2f} mm (>= 6 Linien 0,4 mm).")
        elif w >= 1.6:
            sag("Hinweis", f"dünnste gemessene Wand {w:.2f} mm. Druckbar, aber "
                           "bei 620 Pa Unterdruck weich; 3 bis 4 mm sind besser.")
        else:
            sag("FEHLER", f"dünnste gemessene Wand {w:.2f} mm, unter vier "
                          "Wandlinien. Hält den Unterdruck nicht formstabil.")

    # 6. Flansche an den Enden
    for ende, t in (("Eintritt", lo + 0.5), ("Austritt", hi - 0.5)):
        s = schnitt(m, achse, t)
        if not s:
            continue
        soll = P.MS_FLANGE["outer"]
        gross = max(s["aussen_bb"])
        if abs(gross - soll) <= 0.5:
            sag("ok", f"{ende}: Flanschaußenmaß {gross:.1f} mm wie festgelegt "
                      f"({soll} mm).")
        elif gross > soll + 0.5:
            sag("Hinweis", f"{ende}: Außenmaß {gross:.1f} mm statt {soll} mm. "
                           "Das ist kein Fehler, solange Lochkreis und Dichtnut "
                           "stimmen, kostet aber Bauraum.")
        loecher = s["innen_n"] - 1
        if loecher >= 8:
            sag("ok", f"{ende}: {loecher} Durchbrüche im Flanschquerschnitt "
                      "(erwartet 8 Schrauben + 2 Stifte).")
        elif loecher > 0:
            sag("FEHLER", f"{ende}: nur {loecher} Durchbrüche, erwartet 10 "
                          "(8 x M3 auf Rechteck 120, 2 Stifte Ø3 diagonal).")
        else:
            sag("FEHLER", f"{ende}: keine Schraubenlöcher gefunden.")
    return erg


def draufsicht(pfad, out_png, breite=1500):
    """Draufsicht des Netzes als PNG, Material dunkel. Damit sieht man
    sofort, ob die Datei ein Bauteil zeigt oder eine Zeichnung."""
    from PIL import Image
    m = lade(pfad)
    tri = m.triangles[np.abs(m.face_normals[:, 2]) > 0.99]
    lo, hi = m.bounds[0][:2], m.bounds[1][:2]
    sc = (breite - 20) / (hi[0] - lo[0])
    hoehe = int((hi[1] - lo[1]) * sc) + 20
    img = np.zeros((hoehe, breite), dtype=np.float32)
    for p in tri:
        px = (p[:, 0] - lo[0]) * sc + 10
        py = (p[:, 1] - lo[1]) * sc + 10
        x0, x1 = int(np.floor(px.min())), int(np.ceil(px.max())) + 1
        y0, y1 = int(np.floor(py.min())), int(np.ceil(py.max())) + 1
        xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        def kante(i, j):
            return ((xs - px[i]) * (py[j] - py[i])
                    - (ys - py[i]) * (px[j] - px[i]))
        s1, s2, s3 = kante(0, 1), kante(1, 2), kante(2, 0)
        drin = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
        teil = img[y0:y1, x0:x1]
        np.maximum(teil, np.where(drin, p[0, 2], 0), out=teil)
    bild = (255 * (1 - img / max(img.max(), 1e-9))).astype(np.uint8)
    pathlib.Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(bild[::-1]).save(out_png)
    return out_png, round(1 / sc, 4)


def main(argv):
    out_json = None
    bild_dir = None
    while argv and argv[0].startswith("--"):
        if argv[0] == "--json":
            out_json = argv[1]
        elif argv[0] == "--bild":
            bild_dir = argv[1]
        argv = argv[2:]
    if not argv:
        print(__doc__)
        return 1
    alles = []
    for pfad in argv:
        e = pruefe(pfad)
        alles.append(e)
        print("=" * 72)
        print(e["datei"], " bbox", e["bbox_mm"])
        print("  Netz:", json.dumps(e["netz"], ensure_ascii=False))
        for b in e["befunde"]:
            print(f"  {b['urteil']:8s} {b['text']}")
        if bild_dir:
            name = pathlib.Path(pfad).stem + "_draufsicht.png"
            png, mm = draufsicht(pfad, str(pathlib.Path(bild_dir) / name))
            e["bild"] = name
            print(f"  Bild: {png} ({mm} mm je Pixel)")
    if out_json:
        pathlib.Path(out_json).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(out_json).write_text(
            json.dumps(alles, indent=2, ensure_ascii=False))
        print("geschrieben:", out_json)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

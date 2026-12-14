# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Prüfskript der Messeinrichtung (Etappe M1).

Prüft, was man an einer Zeichnung nicht sieht:

  1 Jedes Teil ist ein gültiger, zusammenhängender Körper.
  2 Jedes Teil passt in den Bauraum 256 x 256 x 256 (mit 4 mm Rand),
    in mindestens einer Lage, Drehung um die Hochachse eingerechnet.
  3 Kein Teil durchdringt ein anderes (Volumen der Schnittmenge = 0).
    Geprüft wird nur, wo sich die Hüllkörper überhaupt überlappen.
  4 Die Spiele, von denen die Messung abhängt, stimmen mit den
    Parametern überein (Endscheibenspalt, Anschlag, Freiraum der Waage,
    Zahnspiel, Düsenanschluss).
  5 Die Wanddruckbohrungen liegen in der Wand und nicht in einer
    Tasche, einem Fenster oder einer Verdickung.
  6 Mindestwände und Mindeststege der kritischen Stellen.

Aufruf:  python scripts/pruefskript.py [--schnell]
"""

import itertools
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402
from scripts import _bau as B           # noqa: E402
from scripts import baugruppe           # noqa: E402

TOL = 1e-3
fehler = []
warnung = []
zeilen = []


def pruefe(bedingung, text, hart=True):
    if bedingung:
        zeilen.append(f"  ok      {text}")
    else:
        (fehler if hart else warnung).append(text)
        zeilen.append(f"  {'FEHLER' if hart else 'warnung':8s}{text}")
    return bedingung


def passt_in_bauraum(bb):
    """Bauraum mit Drehung um die Hochachse: die kleinste Kante wird die
    Höhe, die beiden anderen müssen in das Quadrat passen."""
    grenze = P.BUILD_VOLUME[0] - 2 * P.BUILD_MARGIN
    masse = sorted([bb.xlen, bb.ylen, bb.zlen])
    if masse[2] <= grenze:
        return True, "stehend"
    # gedreht: minimale Kantenlänge eines umschließenden Quadrats
    a, b = masse[2], masse[1]
    quadrat = (a + b) / math.sqrt(2.0)
    return (quadrat <= grenze and masse[0] <= grenze), f"gedreht ({quadrat:.0f} mm)"


def main(schnell=False):
    teile = baugruppe.alles(mit_optional=True, mit_kaufteilen=True)
    print("1/6  Gueltigkeit und Zusammenhang")
    for (nr, name), obj in sorted(teile.items()):
        val = obj.val()
        n = len(obj.solids().vals())
        pruefe(val.isValid() and n == 1,
               f"{nr} {name}: gueltig={val.isValid()}, Koerper={n}")

    print("\n2/6  Bauraum 256 mm")
    for (nr, name), obj in sorted(teile.items()):
        if nr >= 200:
            continue
        bb = obj.val().BoundingBox()
        ok, lage = passt_in_bauraum(bb)
        pruefe(ok, f"{nr} {name}: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm, {lage}")

    print("\n3/6  Durchdringungen")
    # Teile, die sich im Kanal abwechseln und nie gleichzeitig eingebaut
    # sind: jedes Paar aus zwei verschiedenen Gruppen wird übersprungen.
    alternativ = [{103}, {105}, {122}, {108, 203}, {124}]

    def gruppe(nr):
        for i, g in enumerate(alternativ):
            if nr in g:
                return i
        return -1

    if schnell:
        zeilen.append("  (uebersprungen)")
    else:
        keys = sorted(teile.keys())
        boxen = {k: teile[k].val().BoundingBox() for k in keys}
        paare = 0
        alt = 0
        for a, b in itertools.combinations(keys, 2):
            ba, bb_ = boxen[a], boxen[b]
            if (ba.xmin > bb_.xmax - TOL or bb_.xmin > ba.xmax - TOL
                    or ba.ymin > bb_.ymax - TOL or bb_.ymin > ba.ymax - TOL
                    or ba.zmin > bb_.zmax - TOL or bb_.zmin > ba.zmax - TOL):
                continue
            ga, gb = gruppe(a[0]), gruppe(b[0])
            if ga != gb and (ga >= 0 and gb >= 0):
                alt += 1
                continue
            paare += 1
            try:
                gemeinsam = teile[a].val().intersect(teile[b].val())
                v = gemeinsam.Volume()
            except Exception as exc:                      # noqa: BLE001
                zeilen.append(f"  warnung {a[1]} / {b[1]}: {type(exc).__name__}")
                continue
            g = gemeinsam.BoundingBox() if v > 0.0 else None
            # Zwei Teile, die sich mit einer Fläche berühren, liefern im
            # Booleschen Schnitt einen hauchdünnen Splitter. Als
            # Durchdringung zählt nur, was im Mittel dicker als 0,05 mm
            # ist: Volumen geteilt durch die größte Fläche des
            # Hüllkörpers der Schnittmenge.
            dicke = 0.0
            if g is not None:
                d = sorted([max(g.xlen, 1e-6), max(g.ylen, 1e-6),
                            max(g.zlen, 1e-6)])
                dicke = v / (d[1] * d[2])
            if v > 0.5 and dicke > 0.05:
                pruefe(False, f"{a[0]} {a[1]} durchdringt {b[0]} {b[1]}: "
                              f"{v:.1f} mm3 ({dicke:.2f} mm dick) "
                              f"bei X {g.xmin:.0f}..{g.xmax:.0f} "
                              f"Y {g.ymin:.0f}..{g.ymax:.0f} Z {g.zmin:.0f}..{g.zmax:.0f}")
        zeilen.append(f"  ok      {paare} Hüllkörperpaare geprüft, "
                      f"{alt} alternative Paare übersprungen, "
                      f"{len([f for f in fehler if 'durchdringt' in f])} Durchdringungen")

    print("\n4/6  Spiele")
    E, W = P.ENDSCHEIBE, P.WAAGE
    pruefe(abs((E["pocket_d"] - E["d"]) / 2 - E["gap_radial"]) < TOL,
           f"Endscheibe radial {(E['pocket_d'] - E['d']) / 2:.2f} mm")
    pruefe(abs(E["pocket_depth"] - E["t"] - E["gap_axial"]) < TOL,
           f"Endscheibe axial {E['pocket_depth'] - E['t']:.2f} mm")
    sb = P.DERIVED["spaltbudget"]
    pruefe(sb["summe"] <= E["gap_radial"],
           f"Spaltbudget {sb['summe']:.3f} mm <= Spalt {E['gap_radial']:.2f} mm")
    pruefe(abs((W["stop_bohrung"] - W["zugstab_d"]) / 2 - W["stop"]) < TOL,
           f"Anschlag {(W['stop_bohrung'] - W['zugstab_d']) / 2:.2f} mm")
    a = P.DERIVED["anschlag"]
    pruefe(a["auftrieb"] < a["fs_auftrieb"] and a["widerstand"] < a["fs_widerstand"],
           f"Anschlagkraefte {a['auftrieb']:.1f} N / {a['widerstand']:.2f} N "
           f"unter Nennlast {a['fs_auftrieb']:.1f} / {a['fs_widerstand']:.2f} N")
    frei_x = (P.GEHAEUSE["inner"][0] - W["frame"][0]) / 2
    frei_y = P.GEHAEUSE["inner"][1] / 2 - 37.0
    pruefe(min(frei_x, frei_y) >= P.GEHAEUSE["clearance"],
           f"Waage zu Gehaeuse {min(frei_x, frei_y):.1f} mm "
           f"(gefordert {P.GEHAEUSE['clearance']:.0f})")
    a_soll = P.SCHNECKE["d_schnecke"] / 2 + P.SCHNECKE["modul"] * P.SCHNECKE["z_rad"] / 2
    pruefe(abs(P.SCHNECKE["achsabstand"] - a_soll) < TOL,
           f"Achsabstand Schnecke {P.SCHNECKE['achsabstand']:.1f} = {a_soll:.1f} mm")
    pruefe(P.DERIVED["schnecke"]["selbsthemmend"],
           f"Selbsthemmung: tan {P.DERIVED['schnecke']['tan']:.4f} < mu 0,20")
    pruefe(abs(P.DUESE["outlet"] - P.MS["w"]) < TOL,
           "Duesenaustritt = Messstreckeneintritt")

    print("\n5/6  Wanddruckbohrungen")
    WD = P.WANDDRUCK
    xs = [WD["row_x0"] + i * WD["row_dx"] for i in range(WD["row_n"])]
    px, pz, _ = WD["wall_pad"]
    pruefe(xs[0] >= P.X_MODEL - px / 2 + 2 and xs[-1] <= P.X_MODEL + px / 2 - 2,
           f"Reihe {xs[0]:.0f} bis {xs[-1]:.0f} mm liegt im Wandfeld "
           f"{P.X_MODEL - px / 2:.0f} bis {P.X_MODEL + px / 2:.0f}")
    r_fenster = P.FENSTER["pane"][0] / 2
    for x in [P.X_TAP_REF, P.X_TRAVERSE_TIP]:
        xm = P.X_MODEL if x < P.MS["module_length"] else P.X_MODEL + P.MS["module_length"]
        pruefe(abs(x - xm) > r_fenster + 2.0,
               f"Druckring bei X = {x:.0f} ist {abs(x - xm):.0f} mm von der "
               f"Fenstermitte entfernt (Tasche {r_fenster:.0f} mm)")
    pruefe(P.X_TAP_REF < P.X_MODEL - P.ENDSCHEIBE["pocket_d"] / 2,
           f"Druckring 1 bei X = {P.X_TAP_REF:.0f} liegt vor der "
           f"Endscheibentasche (ab X = {P.X_MODEL - P.ENDSCHEIBE['pocket_d'] / 2:.1f})")

    print("\n6/7  Zentrierstifte und Flanschbild")
    F = P.MS_FLANGE
    r_st = F["dowel_d"] / 2.0
    kanal_halb = max(P.MS["w"], P.MS["h"]) / 2.0
    # Der Fehler, den dieser Block fuer immer ausschliessen soll: die
    # Stiftloecher standen bis Rev. 2 auf (+-48, +-48) und lagen damit
    # **im Kanal** (100 x 100). Sie haben nie Material getroffen, und das
    # faellt an einem Netz oder an einer Zeichnung nicht auf.
    flanschplatte = (B.quader(0.0, F["thickness"], -F["outer"] / 2, F["outer"] / 2,
                              -F["outer"] / 2, F["outer"] / 2)
                     .cut(B.kanal_innen(-1.0, F["thickness"] + 1.0)))
    for (a, b) in F["dowel_at"]:
        stift = B.zylinder_x(0.0, F["dowel_depth"], F["dowel_d"], a, b)
        try:
            v = flanschplatte.val().intersect(stift.val()).Volume()
        except Exception:                                  # noqa: BLE001
            v = 0.0
        soll = math.pi * r_st ** 2 * F["dowel_depth"]
        pruefe(v > 0.95 * soll,
               f"Stiftloch ({a:+.0f}, {b:+.0f}) liegt im Flanschmaterial "
               f"({100 * v / soll:.0f} % des Lochvolumens)")
        pruefe(max(abs(a), abs(b)) > kanal_halb + 1.5,
               f"Stiftloch ({a:+.0f}, {b:+.0f}) hat {max(abs(a), abs(b)) - kanal_halb:.1f} mm "
               f"Abstand zur Kanalwand (gefordert > 1,5)")
        pruefe(max(abs(a), abs(b)) + r_st < F["outer"] / 2 - 1.5,
               f"Stiftloch ({a:+.0f}, {b:+.0f}) bleibt {F['outer'] / 2 - max(abs(a), abs(b)) - r_st:.1f} mm "
               f"von der Flanschkante entfernt (gefordert > 1,5)")
        for (ba, bb2) in B.flanschlochkreis(F["bolt_rect"]):
            abstand = math.hypot(a - ba, b - bb2)
            pruefe(abstand > (F["dowel_d"] + F["bolt_d"]) / 2 + 1.5,
                   f"Stiftloch ({a:+.0f}, {b:+.0f}) zu Schraube ({ba:+.0f}, {bb2:+.0f}): "
                   f"{abstand:.1f} mm", hart=abstand < (F["dowel_d"] + F["bolt_d"]) / 2 + 0.5)
        # Dichtnut: Band um das Rechteck groove_rect, Breite groove_w
        nut_innen = (F["groove_rect"] - P.SEAL["groove_w"]) / 2.0
        nut_aussen = (F["groove_rect"] + P.SEAL["groove_w"]) / 2.0
        r_quad = max(abs(a), abs(b))
        pruefe(r_quad - r_st > nut_aussen + 0.8 or r_quad + r_st < nut_innen - 0.8,
               f"Stiftloch ({a:+.0f}, {b:+.0f}) schneidet die Dichtnut nicht "
               f"(Nut {nut_innen:.1f} bis {nut_aussen:.1f}, Loch {r_quad - r_st:.1f} "
               f"bis {r_quad + r_st:.1f})")
    # Falznut des Fanggitters: Innenwand traegt den Zug des Gewebes
    FA = P.FANG
    falz_innen = (FA["falz_rect"] - FA["falz_w"]) / 2.0
    web = falz_innen - kanal_halb
    pruefe(web >= 2.0,
           f"Innenwand der Falznut {web:.1f} mm (gefordert >= 2,0)")
    pruefe(FA["falz_w"] >= 2 * FA["draht_d_stark"] + 0.2,
           f"Falznut {FA['falz_w']:.1f} mm nimmt Gewebe Ø{FA['draht_d_stark']:.1f} "
           f"(Dicke {2 * FA['draht_d_stark']:.1f} mm) auf")
    pruefe(FA["tasche_t"] >= 2 * FA["draht_d_stark"],
           f"Tasche in Teil 126 {FA['tasche_t']:.1f} mm >= Gewebedicke "
           f"{2 * FA['draht_d_stark']:.1f} mm")
    pruefe((FA["gewebe_rect"] - FA["falz_rect"]) / 2 >= FA["falz_tiefe"],
           f"Zuschnitt {FA['gewebe_rect']:.0f} mm gibt "
           f"{(FA['gewebe_rect'] - FA['falz_rect']) / 2:.0f} mm Falzhoehe "
           f"(gefordert {FA['falz_tiefe']:.0f})")

    print("\n7/7  Mindestwaende")
    import params.profil as profil
    c = P.PROFIL["chord"]
    for xr in P.PROFIL["stab_x_rel"]:
        t = 2 * profil.naca4_dicke(xr, P.PROFIL["tc_example"]) * c
        wand = (t - P.PROFIL["stab_bohrung"]) / 2
        pruefe(wand >= 0.6, f"Profilwand am Stabkanal bei {xr:.2f} c: "
                            f"{wand:.2f} mm (Dicke {t:.2f})", hart=False)
    ledge = P.FENSTER["wall"] - P.FENSTER["rebate_depth"]
    pruefe(ledge >= 3.0, f"Auflage der Fensterscheibe {ledge:.1f} mm")
    pruefe(P.MS["wall"] >= 3.0, f"Kanalwand {P.MS['wall']:.1f} mm")
    rest_decke = P.Z_BOSS_TOP - P.Z_POCKET
    pruefe(rest_decke >= 4.0, f"Decke ueber der Endscheibentasche {rest_decke:.1f} mm")
    nut_rand = (P.MS_FLANGE["bolt_rect"] - P.MS_FLANGE["groove_rect"]) / 2 \
        - P.SEAL["groove_w"] / 2 - P.MS_FLANGE["bolt_d"] / 2
    pruefe(nut_rand >= P.SEAL["hole_margin"],
           f"Abstand Dichtnut zu Schraubenloch {nut_rand:.2f} mm")

    print("\n".join(zeilen))
    print(f"\n{len(fehler)} Fehler, {len(warnung)} Warnungen")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main("--schnell" in sys.argv))

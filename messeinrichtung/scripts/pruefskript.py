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
  6 Zentrierstifte und Flanschbild.
  7 Mindestwände und Mindeststege der kritischen Stellen.
  8 Bauplan (docs/Bauplan.md): Sichtlinie durch das Fenster, Streben an
    den Beinen, Querhaupt auf den Kernbohrungen, Motorschrauben
    erreichbar, Schnurhöhe des Kalibrieraufbaus, Lage der Rauchsonde.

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


def _schnitt(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:                                     # noqa: BLE001
        return float("nan")


def bauplan(teile):
    """Block 8. Jede Prüfung steht für einen Fehler, der im Entwurf
    schon einmal gemacht wurde (Rev. 2 des Portals und des Messrahmens)."""
    X = P.X_MODEL
    PO = P.PORTAL
    F = P.FENSTER
    # 8.1 Sichtlinie: Zylinder Ø84 (Öffnung des Rahmens 104) von der
    # Außenfläche des Rahmens bis 140 mm davor muss frei sein. Die
    # Teile des Tischaufbaus (Stufe 1) sind in Stufe 6 nicht angebaut.
    y_rahmen = -(P.MS["w"] / 2 + F["wall"] + F["frame_t"])
    sicht = B.zylinder_y(y_rahmen - 140.0, 140.0 - 0.2, F["frame_hole_d"], X, 0.0).val()
    frei = True
    for (nr, name), obj in sorted(teile.items()):
        if nr in (101, 102, 104, 208, 127, 128, 129, 130, 131):
            continue
        v = _schnitt(obj.val(), sicht)
        if not v < 1.0:
            frei = False
            pruefe(False, f"Sichtlinie durch Fenster 104 verdeckt von {nr} {name}: {v:.0f} mm3")
    if frei:
        pruefe(True, "Sichtlinie Ø84 vor dem Fenster frei (Tischaufbau abgebaut)")
    # 8.2 Streben 116 liegen an beiden Beinen ihres Paares an
    alu = {k: v for k, v in teile.items() if k[0] == 207}
    for (nr, name), obj in sorted(teile.items()):
        if nr != 116:
            continue
        bb = obj.val().BoundingBox()
        anliegend = [k for k, a in alu.items()
                     if abs(a.val().BoundingBox().center.x - bb.center.x) < 1.0
                     and obj.val().distance(a.val()) < 0.05]
        pruefe(len(anliegend) == 2,
               f"{name} bei X = {bb.center.x:.0f} liegt an {len(anliegend)} von 2 Beinen an")
    # 8.3 Querhaupt: jede M8-Bohrung über einer Kernbohrung eines Beins
    qh = [o for k, o in teile.items() if k[0] == 117][0].val()
    z_mitte = P.Z_CROSSHEAD + PO["querhaupt"][2] / 2
    n_ok, n = 0, 0
    for xl in PO["x_legs"]:
        for sy in (-1.0, 1.0):
            for ay in (-PO["kern_y"], PO["kern_y"]):
                n += 1
                yk = sy * PO["y_leg"] + ay
                loch = not qh.isInside(B.cq.Vector(xl, yk, z_mitte))
                daneben = qh.isInside(B.cq.Vector(xl + 6.0, yk, z_mitte))
                n_ok += loch and daneben
    pruefe(n_ok == n, f"Querhaupt: {n_ok} von {n} Bohrungen M8 über den Kernbohrungen")
    # 8.4 Motorschrauben: Kopfraum Ø6,6 x 3,5 und Schlüsselweg Ø4 x 25
    # vor der Motorplatte (X + 18) frei von Teil 113
    mr = [o for k, o in teile.items() if k[0] == 113][0].val()
    dk, hk = P.MOTOR["schraube_kopf"]
    for (yb, zb) in P.motorschrauben():
        kopf = B.zylinder_x(X + 18.0 - hk - 0.5, hk + 0.5, dk + 1.0, yb, zb).val()
        weg = B.zylinder_x(X + 18.0 - hk - 25.0, 25.0, 4.0, yb, zb).val()
        vk, vw = _schnitt(mr, kopf), _schnitt(mr, weg)
        pruefe(vk < 0.5 and vw < 0.5,
               f"Motorschraube Y {yb:.1f} Z {zb:.1f}: Kopfraum {vk:.1f} mm3, "
               f"Schlüsselweg {vw:.1f} mm3 im Messrahmen")
    # 8.5 Schnurhöhe: Rillengrund oben = Kerbengrund + halbe Schnur
    R = P.ROLLE
    oben = R["achse_z"] + R["rille_d"] / 2 + P.KALIBRIER["schnur_d"] / 2
    kerbe = P.KALIBRIER["kreuz"][2] / 2 - 1.5 + P.KALIBRIER["schnur_d"] / 2
    pruefe(abs(oben - kerbe) < 0.05,
           f"Schnur an der Rolle Z {oben:.2f} = an der Kerbe Z {kerbe:.2f} mm")
    soll = sorted(X + s * r for s in (-1, 1) for r in (20.0, 40.0))
    pruefe(sorted(P.ROLLENLEISTE["rollen_x"]) == soll
           and sorted(P.ROLLENHAENGER["rollen_y"]) == [-40.0, -20.0, 20.0, 40.0],
           "Rollen fluchten mit den Kerben des Kalibrierkreuzes (r = 20 und 40)")
    # Gewichtsschnur der Rollenleiste läuft außerhalb der Leiste ab
    ab = P.ROLLENLEISTE["achse_y"] + R["rille_d"] / 2
    leiste = P.ROLLENLEISTE["y0"] + P.ROLLENLEISTE["dicke"]
    pruefe(ab - leiste >= 2.0, f"Gewichtsschnur {ab - leiste:.1f} mm neben der Rollenleiste")
    # 8.6 Rauchsonde: Austritt vor der Profilnase, Feld neben Wanddruckreihe
    RS = P.RAUCHSONDE
    x_spitze = RS["port_x"] + RS["biegeradius"] + RS["spitze"]
    abstand = P.PROFIL["x_le"] - x_spitze
    pruefe(abstand >= 0.4 * P.PROFIL["chord"],
           f"Rauchsonde endet {abstand:.0f} mm ({abstand / P.PROFIL['chord']:.2f} c) "
           f"vor der Profilnase")
    x_kegel = P.MS_FLANGE["thickness"] + P.MS_FLANGE["cone"]
    pruefe(RS["port_x"] - RS["pad"][0] / 2 >= x_kegel - TOL,
           f"Anschlussfeld der Rauchsonde beginnt hinter dem Flanschkegel (X {x_kegel:.0f})")
    pz_ober = RS["port_z"] + RS["pad"][1] / 2
    pruefe(pz_ober <= -P.WANDDRUCK["wall_pad"][1] / 2,
           f"Anschlussfeld (bis Z {pz_ober:.0f}) überdeckt keine Wanddruckbohrung")
    a = [o for k, o in teile.items() if k[0] == 101][0].val()
    loch = not a.isInside(B.cq.Vector(RS["port_x"], P.MS["w"] / 2 + 2.0, RS["port_z"]))
    pruefe(loch, "Bohrung der Rauchsonde in Modul A vorhanden")
    # 8.7 Tufts liegen auf dem Profil, nicht in den Endscheibenspalten
    import importlib
    tuft = importlib.import_module("scripts.133_tuftlehre")
    rand = max(abs(z) for _, z in tuft.punkte())
    pruefe(rand <= P.PROFIL["span"] / 2 - 10.0,
           f"Tufts bis |Z| = {rand:.0f} mm, 10 mm vor den Endscheiben")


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
    # Die Tuftlehre 133 sitzt auf dem Profil 108, nie mit den Lehren.
    alternativ = [{103}, {105}, {122}, {108, 203, 133}, {124}]
    # Bauplan Stufe 1: Tischaufbau ohne Kanal und ohne Winkelantrieb.
    # Teile aus TISCH werden nur gegen den Tischaufbau geprüft.
    TISCH = {127, 128, 129, 130, 131}
    IM_TISCHAUFBAU = TISCH | {106, 113, 114, 115, 116, 117, 122, 136,
                              201, 202, 204, 205, 207, 210, 211}

    def nicht_zusammen(na, nb):
        if na in TISCH and nb not in IM_TISCHAUFBAU:
            return True
        return nb in TISCH and na not in IM_TISCHAUFBAU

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
            if (ga != gb and (ga >= 0 and gb >= 0)) or nicht_zusammen(a[0], b[0]):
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

    zeilen.append("")
    zeilen.append("8/8  Bauplan: Portal, Kalibrieraufbau, Sichtbarmachung")
    bauplan(teile)

    print("\n".join(zeilen))
    print(f"\n{len(fehler)} Fehler, {len(warnung)} Warnungen")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main("--schnell" in sys.argv))

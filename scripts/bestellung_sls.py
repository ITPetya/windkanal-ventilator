"""Bestellordner SLS (Rev. 11): STEP-Dateien von Laufrad 03 und Rotoradapter 05 nach bestellung_sls/ kopieren und
eine kurze Bestellnotiz schreiben (Material, Nachbearbeitung, Toleranz, Stueckzahl, kritische Masse).

Alle Masse kommen aus params/parameters.py; die Kopien werden im Pruefskript gegen out/parts verglichen.
Dieses Skript bestellt nichts und gibt nichts frei.
"""
import pathlib
import shutil

from params import parameters as P
from scripts._geom_utils import part_filename_stem

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "bestellung_sls"
TEILE = (3, 5)


def teile():
    return [p for p in P.PARTS if p["nr"] in TEILE]


def kritische_masse():
    LR, RA, NB, HM = P.LAUFRAD, P.ROTOR_ADAPTER, P.NABE, P.HALL_MAGNET
    zapfen = RA["hub_interface_d"] - RA["bore_clearance"]
    return {
        3: [
            f"Spitzendurchmesser (Hüllkreis der 9 Schaufelspitzen) Ø{LR['d_tip']:.2f} mm: Prüfmaß beim Wareneingang "
            f"(Spitzenspiel, Berechnungen Kap. 18)",
            f"Nabenbohrung Ø{NB['bore_d']:.1f} mm (Zapfen 05 Ø{zapfen:.1f}), Nabe Ø{P.D_HUB:.0f} x {NB['length']:.0f} mm",
            f"Bohrungen Ø{P.FASTENER_M3['insert_hole_d']:.1f} mm für Gewindeeinsätze M3 (hinten {NB['adapter_bolt_count']}x "
            f"auf Lochkreis {NB['adapter_bolt_pcd']:.0f}, vorn radial für den Spinner): nicht nacharbeiten",
            "Schaufeln mit Wurzelkehle R 2: keine Stützstrukturreste, Kanten nicht verrunden",
            "Erleichterungstaschen sind nach hinten offen: Pulver vollständig entfernen (Strahlen)",
        ],
        5: [
            f"Zapfen Ø{zapfen:.1f} x {RA['plug_len']:.0f} mm (in Nabenbohrung 03 Ø{NB['bore_d']:.1f})",
            f"Wellenbohrung Ø{RA['shaft_fit_d']:.2f} mm (Sackbohrung, Motorwelle Ø{P.MOTOR['shaft_d']:.0f}; "
            "wird nach dem Druck aufgerieben)",
            f"Kopfsenkungen der Glockenschrauben Ø{RA['bell_counterbore_d']:.1f}, Tiefe {RA['bell_counterbore_depth']:.1f} mm "
            f"(ISO 4762 M3 x {RA['bell_screw_len']:.0f}, Einschraubtiefe {RA['bell_screw_engage']:.1f} mm)",
            f"{HM['anzahl']} Magnettaschen Ø{RA['magnet_d']:.1f} x {RA['magnet_depth']:.1f} mm gegenüber in der Ringstirn "
            "(werden nach dem Druck mit 2,05 aufgerieben)",
            f"Senkungen der Nabenschrauben auf Lochkreis {RA['hub_bolt_pcd']:.0f} (Köpfe bündig, dort liegt die Glockenstirn an)",
        ],
    }


STAND_OFFEN = ("Stand: bestellbereit, **nicht bestellt** und nicht freigegeben. Vor der Bestellung: "
               "Prüfskript ohne Fehler, Freigabe (`scripts/druckfreigabe.py`).")


def stand():
    """Ein von Hand eingetragener Stand ('freigegeben am ...' oder 'bestellt am ...') bleibt erhalten."""
    f = OUT / "BESTELLNOTIZ.md"
    if f.exists():
        for zeile in f.read_text(encoding="utf-8").splitlines():
            if zeile.startswith("Stand:") and ("freigegeben am" in zeile.lower() or "bestellt am" in zeile):
                return zeile
    return STAND_OFFEN


def notiz():
    km = kritische_masse()
    z = ["# Bestellnotiz SLS (Rev. 11)", "", stand(), "",
         "| Teil | Datei | Stückzahl |", "|---|---|---|"]
    for p in teile():
        z.append(f"| {P.nr_txt(p['nr'])} {p['name']} | `{part_filename_stem(p)}.step` | {p['qty']} |")
    z += ["",
          "## Für alle Teile", "",
          f"- Verfahren und Werkstoff: **SLS, PA12** (PA 2200 oder gleichwertig), Farbe natur/grau",
          "- Nachbearbeitung: Pulver entfernen (Strahlen), **kein Vapor Smoothing**, nicht färben, nicht beschichten",
          f"- Allgemeintoleranz: **{P.TOLERANCE_CLASS_SLS_SLA}**",
          "- Einheit mm, Lage wie in der STEP-Datei; Ausrichtung im Bauraum frei",
          f"- Laufrad 03 Hüllmaß ca. 148,5 x 148,5 x 39 mm: Fertiger mit Bauraum > 150 mm "
          f"(geprüft <= {P.LAUFRAD['bbox_sls_max']:.0f} mm)", ""]
    for p in teile():
        z += [f"## {P.nr_txt(p['nr'])} {p['name']}: kritische Maße", ""]
        z += [f"- {x}" for x in km[p["nr"]]]
        z.append("")
    z += ["## Nach dem Wareneingang", "",
          "- Spitzendurchmesser 03 an 3 Stellen messen, Nabenbohrung 03 und Zapfen 05 messen "
          "(Werte in die Klärungsliste)",
          "- Bohrungen aufreiben (Welle 05 Ø4,05, Magnettaschen Ø2,05), Montageanleitung Abschnitt 4",
          ""]
    return "\n".join(z)


def main():
    OUT.mkdir(exist_ok=True)
    for p in teile():
        src = ROOT / "out" / "parts" / f"{part_filename_stem(p)}.step"
        shutil.copyfile(src, OUT / src.name)
    (OUT / "BESTELLNOTIZ.md").write_text(notiz(), encoding="utf-8")
    print(f"Bestellordner: {', '.join(f'{part_filename_stem(p)}.step' for p in teile())} + BESTELLNOTIZ.md -> {OUT}")


if __name__ == "__main__":
    main()

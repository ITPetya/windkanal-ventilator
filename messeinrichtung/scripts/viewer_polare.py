# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Winkelplan der Polare als maschinenlesbare Datei (out/polare.json).

Wer die Messung darstellen will (3D-Viewer, Animation, Vorführung),
zeigt die Polare als Drehung von Profil und Endscheiben. Damit die
Zahlen dafür nirgends abgeschrieben werden müssen (und bei einer
Änderung nicht veralten), schreibt dieses Skript sie aus den Quellen,
die sie ohnehin bestimmen:

- Winkelbereich, Schritt, Zweige, Zeiten: `messrechner/konfig.py`
  (dataclass `Ablauf`), also genau das, was der Messrechner fährt.
- Stellzeit: Rampe der Firmware (`firmware/lib/kern/Festwerte.h`:
  177,78 Schritte je Grad; `src/main.cpp`: 2000 Schritte/s, 8000
  Schritte/s²). Ein Grad ist eine reine Dreiecksrampe, also
  t = 2 sqrt(s/a).
- Drehachse und mitdrehende Teile: `params/parameters.py`.

Aufruf:  python messeinrichtung/scripts/viewer_polare.py
Die Datei liegt im Repo, Zweig `messeinrichtung`, und ist von jedem
anderen Zweig aus lesbar:

    git show messeinrichtung:messeinrichtung/out/polare.json
"""

import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P              # noqa: E402
from messrechner.konfig import Konfig           # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "out" / "polare.json"

SCHRITTE_JE_GRAD = P.SCHNECKE["z_rad"] * 16 / P.MOTOR["step_deg"]
V_SCHRITTE_S = 2000.0        # firmware/src/main.cpp, alpha.fahren
A_SCHRITTE_S2 = 8000.0


def stellzeit_s(dalpha_grad):
    """Fahrzeit für einen Winkelsprung, trapez- oder dreieckförmig."""
    s = abs(dalpha_grad) * SCHRITTE_JE_GRAD
    if s <= 0.0:
        return 0.0
    s_rampe = V_SCHRITTE_S ** 2 / A_SCHRITTE_S2
    if s_rampe >= s:
        return 2.0 * math.sqrt(s / A_SCHRITTE_S2)
    return 2.0 * V_SCHRITTE_S / A_SCHRITTE_S2 + (s - s_rampe) / V_SCHRITTE_S


def plan(k=None):
    k = Konfig() if k is None else k
    a, r = k.ablauf, k.regler
    n = int(round((a.alpha_bis - a.alpha_von) / a.alpha_schritt)) + 1
    winkel = [round(a.alpha_von + i * a.alpha_schritt, 3) for i in range(n)]
    folge = winkel + list(reversed(winkel))[1:] if a.beide_zweige else winkel
    t_stell = stellzeit_s(a.alpha_schritt)
    t_punkt = t_stell + r.einschwingen_s + a.mittelungszeit_s
    return dict(
        quelle="messeinrichtung/scripts/viewer_polare.py",
        stand="M3",
        hinweis=("Alpha ist der Anstellwinkel des Modells. Positiv heisst: "
                 "Nase dreht gegen den Uhrzeigersinn, von oben gesehen "
                 "(Rechtssystem, Drehung um +z)."),
        alpha=dict(von=a.alpha_von, bis=a.alpha_bis, schritt=a.alpha_schritt,
                   beide_zweige=a.beide_zweige, anzahl_punkte=len(folge),
                   folge=folge,
                   grenzen_hardware=dict(min=-12.0, max=22.0,
                                         quelle="firmware Festwerte.h")),
        zeiten_s=dict(stellzeit_je_schritt=round(t_stell, 2),
                      einschwingen=r.einschwingen_s,
                      mittelung=a.mittelungszeit_s,
                      haltezeit=round(r.einschwingen_s + a.mittelungszeit_s, 2),
                      je_punkt=round(t_punkt, 2),
                      nullpunkt_vor_dem_lauf=a.nullpunkt_s,
                      regelgeduld=r.geduld_s,
                      polare_gesamt=round(len(folge) * t_punkt, 0)),
        drehachse=dict(x_mm=P.X_MODEL, y_mm=0.0, achse="z",
                       hinweis="senkrechte Modellwelle, Mitte Messstrecke"),
        dreht_mit=["m108_beispielprofil", "m106_endscheibe_oben",
                   "m107_endscheibe_unten", "m201_modellwelle_8h6",
                   "m118_schneckenrad"],
        steht_fest=["m101_messstreckenmodul_a", "m102_messstreckenmodul_b",
                    "m113_messrahmen", "m114_festrahmen", "m110_gehaeuse_unterschale",
                    "m111_gehaeuse_oberschale", "m112_gehaeuse_deckel",
                    "m115_portalfuss", "m116_portalstrebe", "m117_portalquerhaupt"],
        traverse=dict(
            punkte=a.traverse_punkte,
            bereich_mm=a.traverse_bereich_mm,
            hinweg_alle_winkel=a.traverse_hinweg_alle,
            rueckweg_alphas=list(a.traverse_rueckweg_alphas),
            dreht_mit=["m120_traversenarm"],
            drehachse=dict(x_mm=P.X_TRAVERSE_PIVOT, y_mm=0.0, achse="z"),
            hinweis=("Der Traversenarm schwenkt um +-13 Grad, die Sondenspitze "
                     "faehrt damit +-22,5 mm quer durch den Nachlauf.")),
        geschwindigkeit=dict(
            v_ms=28.6, q_pa=492.0,
            hinweis=("Betriebspunkt Variante B bei 5500 1/min mit dem "
                     "Fanggitter am Austritt der Messstrecke "
                     "(scripts/konzept_rechnung.py Abschnitt 1)."),
        ),
    )


def main():
    d = plan()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    a = d["alpha"]
    print(f"alpha {a['von']} bis {a['bis']} Grad, Schritt {a['schritt']}, "
          f"{a['anzahl_punkte']} Punkte (beide Zweige: {a['beide_zweige']})")
    print(f"Haltezeit je Winkel {d['zeiten_s']['haltezeit']} s "
          f"(einschwingen {d['zeiten_s']['einschwingen']} + Mittelung "
          f"{d['zeiten_s']['mittelung']}), Stellzeit {d['zeiten_s']['stellzeit_je_schritt']} s, "
          f"Polare gesamt {d['zeiten_s']['polare_gesamt'] / 60:.0f} min")
    print(f"geschrieben: {OUT}")


if __name__ == "__main__":
    main()

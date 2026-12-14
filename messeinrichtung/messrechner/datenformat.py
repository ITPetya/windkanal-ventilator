# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Datenformat einer Messreihe (Konzept 10.4).

Je Messreihe ein Verzeichnis:

    2026-12-10T01-14-22_P0042/
        messreihe.json        vollständig, das liest der Optimierer
        punkte.csv            für die Tabellenkalkulation
        nachlauf/alpha_+05_auf.csv    Rohprofile der Traverse

Regeln, die das Format erzwingt und die hier geprüft werden:

- jeder Datensatz trägt die Kalibrierkennung,
- die Korrekturen stehen **neben** den unkorrigierten Werten,
- jede Größe hat eine Unsicherheit,
- Simulationsdaten sind als solche gekennzeichnet,
- `cd_quelle` sagt, woher der verbindliche Widerstand kommt,
- `zweig` unterscheidet Hin- und Rückweg,
- `beruehrung` und `anschlag` machen ungültige Punkte sichtbar,
  statt sie zu verschweigen.
"""

import csv
import datetime
import hashlib
import json
import pathlib

SCHEMA = "windkanal-messreihe/1"

CSV_SPALTEN = ["alpha_grad", "zweig", "cl", "cd", "cm", "u_cl", "u_cd", "u_cm",
               "cl_unkorr", "cd_waage", "cd_nachlauf", "re", "q_pa", "v_m_s",
               "rho", "beruehrung", "anschlag", "flags"]


def messreihen_id(profil_id, zeit=None):
    z = zeit or datetime.datetime.now()
    return z.strftime("%Y-%m-%dT%H-%M-%S") + "_" + profil_id


def sha256_datei(pfad):
    h = hashlib.sha256()
    h.update(pathlib.Path(pfad).read_bytes())
    return "sha256:" + h.hexdigest()


class Messreihe:
    """Sammelt die Punkte einer Messreihe und schreibt sie weg."""

    def __init__(self, profil, kanal, zustand, kalibrierung, korrekturen,
                 software, id_=None):
        self.daten = {
            "schema": SCHEMA,
            "messreihe_id": id_ or messreihen_id(profil.get("id", "Pxxxx")),
            "profil": profil,
            "kanal": kanal,
            "zustand": zustand,
            "kalibrierung": kalibrierung,
            "korrekturen": korrekturen,
            "punkte": [],
            "software": software,
            "warnungen": [],
        }

    # --------------------------------------------------------------- Inhalt
    def punkt_hinzu(self, p):
        pflicht = ("alpha_soll_grad", "zweig", "cl", "cd", "cm_c4",
                   "u_cl", "u_cd", "u_cm", "cl_unkorrigiert", "cd_waage",
                   "cd_quelle", "beruehrung", "anschlag")
        fehlt = [k for k in pflicht if k not in p]
        if fehlt:
            raise ValueError(f"Messpunkt unvollstaendig: {', '.join(fehlt)}")
        self.daten["punkte"].append(p)

    def warnung(self, text):
        if text not in self.daten["warnungen"]:
            self.daten["warnungen"].append(text)

    # -------------------------------------------------------------- Ausgabe
    def schreibe(self, wurzel):
        ziel = pathlib.Path(wurzel) / self.daten["messreihe_id"]
        (ziel / "nachlauf").mkdir(parents=True, exist_ok=True)
        for p in self.daten["punkte"]:
            profil = p.pop("_nachlauf", None)
            if profil:
                name = (f"alpha_{p['alpha_soll_grad']:+05.1f}_"
                        f"{p['zweig']}.csv").replace(" ", "")
                self._nachlauf_schreiben(ziel / "nachlauf" / name, profil)
                p["nachlauf_datei"] = f"nachlauf/{name}"
        (ziel / "messreihe.json").write_text(
            json.dumps(self.daten, indent=2, ensure_ascii=False))
        self._csv_schreiben(ziel / "punkte.csv")
        return ziel

    def _nachlauf_schreiben(self, pfad, profil):
        with open(pfad, "w", newline="", encoding="utf-8") as f:
            f.write("sep=;\n")
            s = csv.writer(f, delimiter=";")
            s.writerow(["y_mm", "q_w_pa", "q_inf_pa"])
            for y, q in zip(profil["y_mm"], profil["q_pa"]):
                s.writerow([f"{y:.2f}", f"{q:.2f}", f"{profil['q_inf_pa']:.2f}"])

    def _csv_schreiben(self, pfad):
        z = self.daten["zustand"]
        with open(pfad, "w", newline="", encoding="utf-8") as f:
            f.write("sep=;\n")
            s = csv.writer(f, delimiter=";")
            s.writerow(CSV_SPALTEN)
            for p in self.daten["punkte"]:
                s.writerow([
                    f"{p['alpha_soll_grad']:.2f}", p["zweig"],
                    f"{p['cl']:.4f}", f"{p['cd']:.5f}", f"{p['cm_c4']:.4f}",
                    f"{p['u_cl']:.4f}", f"{p['u_cd']:.5f}", f"{p['u_cm']:.4f}",
                    f"{p['cl_unkorrigiert']:.4f}", f"{p['cd_waage']:.5f}",
                    "" if p.get("cd_nachlauf") is None else f"{p['cd_nachlauf']:.5f}",
                    f"{p.get('re', z.get('re_ist', 0)):.0f}",
                    f"{p.get('q_pa', z.get('q_pa', 0)):.1f}",
                    f"{p.get('v_m_s', z.get('v_m_s', 0)):.2f}",
                    f"{z.get('rho_kg_m3', 0):.4f}",
                    "ja" if p["beruehrung"] else "nein",
                    "ja" if p["anschlag"] else "nein",
                    "|".join(p.get("flags", []))])


def lies(verzeichnis):
    p = pathlib.Path(verzeichnis) / "messreihe.json"
    daten = json.loads(p.read_text())
    if daten.get("schema") != SCHEMA:
        raise ValueError(f"fremdes Schema: {daten.get('schema')}")
    return daten


def pruefe(daten):
    """Prüft eine Messreihe gegen die Regeln aus Konzept 10.4.

    Rückgabe: Liste von Beanstandungen (leer heißt in Ordnung).
    """
    m = []
    if daten.get("schema") != SCHEMA:
        m.append(f"Schema ist {daten.get('schema')}, erwartet {SCHEMA}")
    if not daten.get("kalibrierung", {}).get("waage", {}).get("kennung"):
        m.append("Kalibrierkennung der Waage fehlt")
    if daten.get("software", {}).get("simulation") is None:
        m.append("Feld software.simulation fehlt (Simulation ja oder nein)")
    k = daten.get("korrekturen", {})
    if not k.get("unkorrigiert_mitgeschrieben"):
        m.append("unkorrigierte Werte sind nicht als mitgeschrieben markiert")
    for i, p in enumerate(daten.get("punkte", [])):
        for feld in ("u_cl", "u_cd", "u_cm"):
            if p.get(feld) is None:
                m.append(f"Punkt {i}: {feld} fehlt")
        if p.get("cl_unkorrigiert") is None:
            m.append(f"Punkt {i}: cl_unkorrigiert fehlt")
        if p.get("cd_quelle") not in ("waage", "nachlauf"):
            m.append(f"Punkt {i}: cd_quelle ist '{p.get('cd_quelle')}'")
        if p.get("zweig") not in ("auf", "ab"):
            m.append(f"Punkt {i}: zweig ist '{p.get('zweig')}'")
    return m

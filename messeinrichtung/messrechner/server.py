# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""HTTP-Server und Schnittstelle der Weboberfläche.

Statisch wie der Viewer des Ventilatorprojekts: keine Bibliothek aus
dem Netz, keine Installation, nur die Standardbibliothek. Die
Oberfläche holt ihren Zustand über `GET /api/zustand` (kurzes
Abfrageintervall) und über einen Ereignisstrom
(`GET /api/strom`, Server-Sent Events).

Aufruf:

    python -m messrechner.server --port 8088 --sim

Schnittstelle:

| Weg | Wirkung |
|---|---|
| `GET  /api/zustand` | Phase, Messwerte, Punkte, Warnungen |
| `GET  /api/strom` | derselbe Zustand als Ereignisstrom |
| `POST /api/start` | Messreihe starten (Profil, Re, Winkelbereich) |
| `POST /api/stopp` | laufende Messreihe abbrechen |
| `POST /api/notaus` | Ventilator sperren (der echte Not-Aus bleibt der Stecker) |
| `GET  /api/messreihen` | Liste der gespeicherten Messreihen |
| `GET  /api/messreihe?id=` | eine Messreihe vollständig |
| `GET  /api/vergleich?profil=&re=` | Vergleichsrechnung (XFOIL oder Panel) |
| `GET  /api/profile` | bekannte Profile |

Der Start einer Messreihe ist immer eine ausdrückliche Bedienhandlung
(Konzept 10.2, Punkt 3). Nach einem Verbindungsabbruch gibt dieser
Server **nicht** von selbst wieder frei.
"""

import argparse
import json
import pathlib
import queue
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import (__stand__, __version__, ablauf, aero, auswertung, datenformat,
               konfig, messknoten, texte, ventilator)

WEB = pathlib.Path(__file__).resolve().parent / "web"
TYPEN = {".html": "text/html; charset=utf-8", ".js": "application/javascript",
         ".css": "text/css; charset=utf-8", ".json": "application/json",
         ".svg": "image/svg+xml", ".png": "image/png"}


class Anlage:
    """Hält Messknoten, Ventilator und die laufende Messreihe zusammen."""

    def __init__(self, k: konfig.Konfig):
        self.k = k
        if k.simulation:
            self.knoten = messknoten.SimMessknoten()
        else:
            self.knoten = messknoten.HardwareMessknoten(
                k.messknoten.geraet, k.messknoten.baud,
                k.messknoten.zeitlimit_s, k.messknoten.n_je_zaehler)
            self.knoten.anmelden()
        if k.ventilator.aktiv and not k.simulation:
            self.vent = ventilator.Client(k.ventilator.basis,
                                          k.ventilator.passwort,
                                          k.ventilator.zeitlimit_s,
                                          k.ventilator.herzschlag_ms)
            self.vent.anmelden()
            self.vent.herzschlag_starten()
        else:
            self.vent = ventilator.Attrappe(kanal=getattr(self.knoten, "kanal", None))
            self.vent.anmelden()
        self.steuerung = None
        self.thread = None
        self.zustand = dict(phase="bereit", laeuft=False, punkte=0,
                            simulation=k.simulation, warnungen=[])
        self.punkte = []
        self.nachlauf = None
        self.letzte_messreihe = None
        self.horcher = []
        self.sperre = threading.Lock()

    # ------------------------------------------------------------ Ereignisse
    def melde(self, z):
        self.zustand = z
        if self.steuerung and self.steuerung.messreihe:
            self.punkte = self.steuerung.messreihe.daten["punkte"]
            for p in reversed(self.punkte):
                if p.get("_nachlauf"):
                    self.nachlauf = p["_nachlauf"]
                    break
        paket = json.dumps(self.schnappschuss())
        with self.sperre:
            tot = []
            for q in self.horcher:
                try:
                    q.put_nowait(paket)
                except queue.Full:
                    tot.append(q)
            for q in tot:
                self.horcher.remove(q)

    def schnappschuss(self):
        z = dict(self.zustand)
        st = {}
        try:
            st = self.knoten.status()
        except NotImplementedError:
            st = dict(hardware="fehlt")
        z["knoten"] = st
        try:
            z["ventilator"] = self.vent.messwerte()
        except Exception as e:
            z["ventilator"] = dict(fehler=str(e))
        z["punkte"] = [{k: v for k, v in p.items() if k != "_nachlauf"}
                       for p in self.punkte]
        z["anzahl"] = len(self.punkte)
        z["nachlauf"] = self.nachlauf
        z["letzte_messreihe"] = self.letzte_messreihe
        z["version"] = __version__
        z["stand"] = __stand__
        return z

    # --------------------------------------------------------------- Ablauf
    def start(self, wunsch):
        if self.thread and self.thread.is_alive():
            raise ablauf.Abbruch("start_laeuft_schon")
        k = self.k
        k.regler.re_soll = float(wunsch.get("re_soll", k.regler.re_soll))
        k.ablauf.alpha_von = float(wunsch.get("alpha_von", k.ablauf.alpha_von))
        k.ablauf.alpha_bis = float(wunsch.get("alpha_bis", k.ablauf.alpha_bis))
        k.ablauf.alpha_schritt = float(wunsch.get("alpha_schritt",
                                                  k.ablauf.alpha_schritt))
        k.ablauf.beide_zweige = bool(wunsch.get("beide_zweige", True))
        k.ablauf.mittelungszeit_s = float(wunsch.get("mittelungszeit_s",
                                                     k.ablauf.mittelungszeit_s))
        name = wunsch.get("profil", "0012")
        punkte = aero.naca4(name) if name.isdigit() and len(name) == 4 else \
            aero.naca4("0012")
        self.knoten.modell = __import__("messrechner.simulation", fromlist=["x"]).Modell(
            punkte=punkte, re=k.regler.re_soll, geo=self.knoten.geo)
        profil = dict(id=wunsch.get("profil_id", f"NACA{name}"),
                      erzeuger=wunsch.get("erzeuger", "hand"),
                      eltern=wunsch.get("eltern", []),
                      geometrie_datei=f"profile/NACA{name}.dat",
                      tiefe_mm=self.knoten.geo.tiefe_mm,
                      spannweite_mm=self.knoten.geo.spannweite_mm,
                      hinterkante_mm=0.6,
                      dicke_rel=round(aero.dicke_rel(punkte), 4),
                      druck=dict(material="PLA", schicht_mm=0.12,
                                 ausrichtung="stehend"))
        raffer = float(wunsch.get("zeitraffer", 1.0))
        self.punkte, self.nachlauf = [], None
        self.steuerung = ablauf.Ablaufsteuerung(
            k, self.vent, self.knoten, profil, geo=self.knoten.geo,
            beobachter=self.melde, takt=ablauf.Takt(raffer=raffer))

        def lauf():
            ziel = self.steuerung.lauf(wurzel=k.datenverzeichnis)
            self.letzte_messreihe = str(ziel) if ziel else None
            self.melde(self.steuerung.zustand)

        self.thread = threading.Thread(target=lauf, name="messreihe", daemon=True)
        self.thread.start()
        return True

    def stopp(self):
        if self.steuerung:
            self.steuerung.abbrechen()

    def notaus(self):
        self.stopp()
        try:
            self.vent.not_halt()
        except Exception:
            pass


class Griff(BaseHTTPRequestHandler):
    anlage = None
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _json(self, daten, code=200):
        leib = json.dumps(daten, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(leib)))
        self.end_headers()
        self.wfile.write(leib)

    def _datei(self, name):
        pfad = (WEB / name).resolve()
        if not str(pfad).startswith(str(WEB.resolve())) or not pfad.is_file():
            return self._json({"fehler": "nicht gefunden"}, 404)
        leib = pfad.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", TYPEN.get(pfad.suffix, "text/plain"))
        self.send_header("Content-Length", str(len(leib)))
        self.end_headers()
        self.wfile.write(leib)

    # -------------------------------------------------------------------- GET
    def do_GET(self):
        teile = urllib.parse.urlparse(self.path)
        frage = urllib.parse.parse_qs(teile.query)
        a = self.anlage
        if teile.path in ("/", "/index.html"):
            return self._datei("index.html")
        if teile.path == "/api/zustand":
            return self._json(a.schnappschuss())
        if teile.path == "/api/strom":
            return self._strom()
        if teile.path == "/api/messreihen":
            wurzel = pathlib.Path(a.k.datenverzeichnis)
            liste = []
            if wurzel.is_dir():
                for d in sorted(wurzel.iterdir(), reverse=True):
                    if (d / "messreihe.json").is_file():
                        try:
                            j = json.loads((d / "messreihe.json").read_text())
                        except json.JSONDecodeError:
                            continue
                        liste.append(dict(id=j.get("messreihe_id", d.name),
                                          profil=j.get("profil", {}).get("id"),
                                          punkte=len(j.get("punkte", [])),
                                          simulation=j.get("software", {}).get("simulation"),
                                          unvollstaendig=j.get("unvollstaendig", False)))
            return self._json(liste)
        if teile.path == "/api/messreihe":
            kennung = (frage.get("id") or [""])[0]
            d = pathlib.Path(a.k.datenverzeichnis) / kennung
            if not (d / "messreihe.json").is_file():
                return self._json({"fehler": "unbekannt"}, 404)
            return self._json(datenformat.lies(d))
        if teile.path == "/api/vergleich":
            name = (frage.get("profil") or ["0012"])[0]
            re = float((frage.get("re") or [a.k.regler.re_soll])[0])
            punkte = aero.naca4(name if len(name) == 4 and name.isdigit() else "0012")
            alphas = [-10 + 0.5 * i for i in range(61)]
            return self._json(aero.polare(punkte, re, alphas, a.k.xfoil))
        if teile.path == "/api/profile":
            return self._json([dict(id="NACA0012", bezeichnung="0012",
                                    zweck="Nullwinkelpruefung, Dauerpruefkoerper"),
                               dict(id="NACA2412", bezeichnung="2412",
                                    zweck="gewoelbtes Vergleichsprofil"),
                               dict(id="NACA4412", bezeichnung="4412",
                                    zweck="stark gewoelbt")])
        return self._datei(teile.path.lstrip("/"))

    def _strom(self):
        q = queue.Queue(maxsize=20)
        with self.anlage.sperre:
            self.anlage.horcher.append(q)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        try:
            self.wfile.write(b": verbunden\n\n")
            self.wfile.flush()
            while True:
                try:
                    paket = q.get(timeout=5.0)
                except queue.Empty:
                    paket = json.dumps(self.anlage.schnappschuss())
                self.wfile.write(b"data: " + paket.encode() + b"\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with self.anlage.sperre:
                if q in self.anlage.horcher:
                    self.anlage.horcher.remove(q)

    # ------------------------------------------------------------------- POST
    def do_POST(self):
        laenge = int(self.headers.get("Content-Length", 0) or 0)
        roh = self.rfile.read(laenge).decode() if laenge else "{}"
        try:
            daten = json.loads(roh) if roh.strip() else {}
        except json.JSONDecodeError:
            return self._json({"fehler": "kein JSON"}, 400)
        pfad = urllib.parse.urlparse(self.path).path
        a = self.anlage
        try:
            if pfad == "/api/start":
                a.start(daten)
                return self._json({"ok": True})
            if pfad == "/api/stopp":
                a.stopp()
                return self._json({"ok": True})
            if pfad == "/api/notaus":
                a.notaus()
                return self._json({"ok": True})
        except ablauf.Abbruch as e:
            return self._json({"ok": False, "fehler": str(e),
                               "fehler_texte": e.texte}, 409)
        except Exception as e:
            return self._json({"ok": False, "fehler": str(e),
                               "fehler_texte": {"de": str(e), "en": str(e)}}, 409)
        return self._json({"fehler": texte.text("unbekannt"),
                           "fehler_texte": texte.beides("unbekannt")}, 404)


def starte(k: konfig.Konfig, port=None):
    Griff.anlage = Anlage(k)
    server = ThreadingHTTPServer(("0.0.0.0", port or k.web_port), Griff)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, Griff.anlage


def main():
    p = argparse.ArgumentParser(description="Messrechner der Messeinrichtung")
    p.add_argument("--port", type=int, default=None)
    p.add_argument("--konfig", default=None)
    p.add_argument("--sim", action="store_true",
                   help="Simulationsbetrieb (Vorgabe, solange es keine Hardware gibt)")
    p.add_argument("--hardware", action="store_true",
                   help="echter Messknoten und echter Ventilator")
    p.add_argument("--ventilator", default=None, help="Adresse der Steuerung")
    p.add_argument("--knoten", default=None,
                   help="serielle Schnittstelle des Messknotens, z. B. /dev/ttyUSB0")
    p.add_argument("--ventilator-passwort", default=None, dest="vpass",
                   help="Passwort der Ventilatorsteuerung. Besser: "
                        "Umgebungsvariable MESSRECHNER_VENTILATOR_PASSWORT "
                        "setzen, dann steht es in keiner Befehlszeile. / "
                        "Controller password; prefer the environment "
                        "variable over this option.")
    a = p.parse_args()
    k = konfig.Konfig.laden(a.konfig)
    k.simulation = not a.hardware
    if a.ventilator:
        k.ventilator.basis = a.ventilator
    if a.knoten:
        k.messknoten.geraet = a.knoten
    if a.vpass:
        k.ventilator.passwort = a.vpass
    server, anlage = starte(k, a.port)
    hafen = server.server_address[1]
    print(f"Messrechner {__version__} ({__stand__}) auf http://localhost:{hafen}")
    print("Betrieb / mode:", "Simulation" if k.simulation else "Hardware",
          "| Ventilator / fan:",
          k.ventilator.basis if not k.simulation else "Attrappe / mock")
    print("Oberflaeche deutsch und englisch, Umschalter oben rechts. / "
          "Interface in German and English, switch at the top right.")
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("Ende")


if __name__ == "__main__":
    main()

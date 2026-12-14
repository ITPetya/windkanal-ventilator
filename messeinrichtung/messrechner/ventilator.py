# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Client der Ventilatorsteuerung (docs/Steuerung-API.md).

Umgesetzt sind genau die Regeln aus `docs/Konzept.md` 10.2:

1. Anmelden, dann **`features` lesen, bevor gefahren wird**. In
   Stufe 1 gibt es keine Drehzahlmessung: `setpoint` und
   `mode=speed` werden abgelehnt. Dieser Client arbeitet deshalb
   grundsätzlich mit `throttle` und liefert Größen, deren
   `*_valid`-Feld false ist, als `None` zurück, nie als 0.
2. **Lebenszeichen alle 500 ms in einem eigenen Thread**, unabhängig
   vom Messablauf.
3. Freigabe (`enable`) und Start nur auf ausdrücklichen Aufruf;
   **nach einem Verbindungsabbruch wird nicht automatisch neu
   freigegeben** (Wiederanlaufschutz).
4. Die Gasgrenze der Firmware bleibt unangetastet: der Client stellt
   nie mehr als `thr_limit`.

Verwendet nur `urllib` aus der Standardbibliothek. Die WebSocket-
Schnittstelle wird nicht gebraucht, weil jede benötigte Nachricht
auch als REST-Aufruf existiert (`POST /api/command`,
`POST /api/heartbeat`).
"""

import json
import threading
import time
import urllib.error
import urllib.request


class VentilatorFehler(RuntimeError):
    pass


class Client:
    def __init__(self, basis="http://windkanal.local", passwort="",
                 zeitlimit_s=2.0, herzschlag_ms=500):
        self.basis = basis.rstrip("/")
        self.passwort = passwort
        self.zeitlimit = zeitlimit_s
        self.herzschlag_s = herzschlag_ms / 1000.0
        self.token = None
        self.features = {}
        self.limits = {}
        self._stop = threading.Event()
        self._thread = None
        self._letzter_status = {}
        self._fehler = None
        self.verbindung_verloren = False
        self.freigegeben = False

    # ------------------------------------------------------------- Transport
    def _ruf(self, pfad, daten=None, methode=None):
        url = f"{self.basis}{pfad}"
        kopf = {"Content-Type": "application/json"}
        if self.token:
            kopf["Authorization"] = f"Bearer {self.token}"
        leib = json.dumps(daten).encode() if daten is not None else None
        anfrage = urllib.request.Request(url, data=leib, headers=kopf,
                                         method=methode or ("POST" if leib else "GET"))
        try:
            with urllib.request.urlopen(anfrage, timeout=self.zeitlimit) as a:
                roh = a.read().decode()
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="ignore")
            raise VentilatorFehler(f"{pfad}: HTTP {e.code} {text[:200]}")
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            self.verbindung_verloren = True
            raise VentilatorFehler(f"{pfad}: keine Verbindung ({e})")
        return json.loads(roh) if roh.strip() else {}

    # ------------------------------------------------------------- Anmeldung
    def anmelden(self):
        if not self.passwort:
            raise VentilatorFehler(
                "Kein Passwort fuer die Ventilatorsteuerung gesetzt. "
                "Umgebungsvariable MESSRECHNER_VENTILATOR_PASSWORT setzen "
                "oder --ventilator-passwort angeben. / No controller "
                "password set: use the environment variable or the "
                "command line option.")
        antwort = self._ruf("/api/login", {"password": self.passwort})
        if not antwort.get("ok"):
            raise VentilatorFehler("Anmeldung abgelehnt")
        self.token = antwort["token"]
        info = self._ruf("/api/info")
        self.features = info.get("features", {})
        self.limits = info.get("limits", {})
        self.throttle_limit = info.get("throttle_limit_pct", 71.6)
        if antwort.get("password_is_default"):
            self._hinweis = "Passwort ist noch das Standardpasswort"
        return self.features

    def kann(self, name):
        """True, wenn die Ausbaustufe diese Größe wirklich misst."""
        return bool(self.features.get(name, False))

    # ---------------------------------------------------------- Lebenszeichen
    def herzschlag_starten(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()

        def lauf():
            while not self._stop.wait(self.herzschlag_s):
                try:
                    self._ruf("/api/heartbeat", {})
                    self.verbindung_verloren = False
                except VentilatorFehler as e:
                    self._fehler = str(e)

        self._thread = threading.Thread(target=lauf, name="herzschlag",
                                        daemon=True)
        self._thread.start()

    def herzschlag_stoppen(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None

    # ---------------------------------------------------------------- Befehle
    def befehl(self, cmd, wert=None, **rest):
        daten = {"cmd": cmd}
        if wert is not None:
            daten["value"] = wert
        daten.update(rest)
        return self._ruf("/api/command", daten)

    def freigeben(self):
        """Freigabe nur auf ausdrückliche Bedienhandlung."""
        if self.verbindung_verloren:
            raise VentilatorFehler(
                "Nach einem Verbindungsabbruch wird nicht automatisch "
                "freigegeben; erst quittieren, dann von Hand freigeben.")
        self.befehl("enable")
        self.freigegeben = True

    def starten(self):
        self.befehl("start")

    def gas(self, prozent):
        grenze = self.status().get("thr_limit", getattr(self, "throttle_limit", 71.6))
        wert = max(0.0, min(float(prozent), float(grenze)))
        self.befehl("throttle", round(wert, 1))
        return wert

    def stopp(self):
        self.befehl("stop")

    def sperren(self):
        self.befehl("disable")
        self.freigegeben = False

    def not_halt(self):
        self.befehl("estop")
        self.freigegeben = False

    # --------------------------------------------------------------- Zustand
    def status(self):
        s = self._ruf("/api/status")
        self._letzter_status = s
        return s

    def messwerte(self):
        """Telemetrie, von der nur echte Messungen übrig bleiben.

        Größen ohne Sensor kommen als None zurück, nie als 0
        (Steuerung-API 4: "Diese Nullen sind keine Messwerte").
        """
        s = self._letzter_status or self.status()
        raus = dict(state=s.get("state"), mode=s.get("mode"),
                    thr=s.get("thr"), thr_limit=s.get("thr_limit"),
                    fault=s.get("fault", "none"), warn=s.get("warn", 0),
                    simulate=bool(s.get("simulate", False)
                                  or self.features.get("simulate", False)))
        for feld, merkmal, gueltig in (("n_act", "speed", "n_valid"),
                                       ("u", "power", "pwr_valid"),
                                       ("i", "power", "pwr_valid"),
                                       ("p", "power", "pwr_valid"),
                                       ("vib", "vibration", "vib_valid"),
                                       ("temp", "temperature", "temp_valid")):
            raus[feld] = s.get(feld) if (self.kann(merkmal)
                                         and s.get(gueltig, False)) else None
        return raus


class Attrappe:
    """Ventilator ohne Ventilator: dieselbe Schnittstelle, lokales Modell.

    Für den Simulationsbetrieb der Oberfläche, wenn keine Steuerung
    erreichbar ist. Wer die echte Schnittstelle prüfen will, nimmt
    `ventilator_attrappe.py`: das ist ein HTTP-Server, gegen den der
    Client oben unverändert läuft.
    """

    def __init__(self, kanal=None):
        from .simulation import Kanal
        self.kanal = kanal or Kanal()
        self.features = dict(stage=1, speed=False, power=False,
                             vibration=False, temperature=False,
                             speed_control=False, resonance=False,
                             blade_order=False, simulate=True)
        self.freigegeben = False
        self.gestartet = False
        self.thr = 0.0
        self.throttle_limit = 71.6
        self.verbindung_verloren = False
        self.token = "attrappe"

    def anmelden(self):
        return self.features

    def kann(self, name):
        return bool(self.features.get(name, False))

    def herzschlag_starten(self):
        pass

    def herzschlag_stoppen(self):
        pass

    def freigeben(self):
        self.freigegeben = True

    def starten(self):
        if not self.freigegeben:
            raise VentilatorFehler("nicht freigegeben")
        self.gestartet = True

    def gas(self, prozent):
        self.thr = max(0.0, min(float(prozent), self.throttle_limit))
        return self.thr

    def stopp(self):
        self.thr = 0.0
        self.gestartet = False

    def sperren(self):
        self.stopp()
        self.freigegeben = False

    def not_halt(self):
        self.sperren()

    def status(self):
        return dict(state="running" if self.gestartet else "ready",
                    mode="throttle", thr=self.thr, thr_limit=self.throttle_limit,
                    fault="none", warn=0, simulate=True, enabled=self.freigegeben)

    def messwerte(self):
        s = self.status()
        s.update(n_act=None, u=None, i=None, p=None, vib=None, temp=None)
        return s

# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Attrappe der Ventilatorsteuerung als HTTP-Server.

Bildet den Teil von `docs/Steuerung-API.md` nach, den der Messrechner
benutzt, und zwar mit denselben Regeln:

- Anmeldung mit Token, `Authorization: Bearer ...`
- `GET /api/info` mit `features` und `throttle_limit_pct`
- `GET /api/status` mit Telemetrie
- `POST /api/command` mit enable, start, stop, disable, throttle,
  setpoint, mode, simulate, clear_fault, estop
- `POST /api/heartbeat`
- **Lebenszeichen-Pflicht**: kommt länger als 2 s keines, geht der
  Motor über die Rampe herunter und es setzt den Fehler `watchdog`.
- **Ausbaustufe 1**: `setpoint` und `mode=speed` werden mit 409
  abgelehnt; `n_act`, `u`, `i`, `p`, `vib`, `temp` bleiben 0 und ihre
  `*_valid`-Felder false.

Damit lässt sich der Messrechner vollständig gegen das echte
Protokoll prüfen, ohne Hardware. Start:

    python -m messrechner.ventilator_attrappe --port 8080
"""

import argparse
import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Zustand:
    def __init__(self, stufe=1, rampe_pct_s=40.0, watchdog_ms=2000):
        self.sperre = threading.Lock()
        self.tokens = set()
        # wird von starte() gesetzt; kein festes Passwort im Quelltext
        self.passwort = secrets.token_urlsafe(9)
        self.stufe = stufe
        self.state = "locked"
        self.enabled = False
        self.thr_req = 0.0
        self.thr = 0.0
        self.fault = "none"
        self.watchdog_ms = watchdog_ms
        self.letzter_hb = time.monotonic()
        self.rampe = rampe_pct_s
        self.start = time.monotonic()
        self.simulate = False
        self.throttle_limit = 71.6
        self._lauf = True
        threading.Thread(target=self._takt, daemon=True).start()

    @property
    def features(self):
        an = self.simulate or self.stufe >= 2
        return dict(stage=self.stufe, speed=an, power=an, vibration=an,
                    temperature=an, speed_control=an, resonance=an,
                    blade_order=False, simulate=self.simulate)

    def _takt(self):
        letzte = time.monotonic()
        while self._lauf:
            time.sleep(0.05)
            jetzt = time.monotonic()
            dt = jetzt - letzte
            letzte = jetzt
            with self.sperre:
                alt_ms = (jetzt - self.letzter_hb) * 1000.0
                if (self.state in ("running", "ready", "arming")
                        and alt_ms > self.watchdog_ms):
                    self.fault = "watchdog"
                    self.state = "fault"
                    self.enabled = False
                    self.thr_req = 0.0
                ziel = self.thr_req if self.state == "running" else 0.0
                d = self.rampe * dt
                self.thr += max(-d, min(d, ziel - self.thr))
                if self.state == "arming" and jetzt - self._arm_start > 1.0:
                    self.state = "ready"

    def telemetrie(self):
        with self.sperre:
            echt = self.simulate
            return dict(
                ms=int((time.monotonic() - self.start) * 1000),
                state=self.state, mode="throttle", enabled=self.enabled,
                n_req=0, n_set=0, n_cmd=0,
                n_act=(5500 * self.thr / 71.6) if echt else 0,
                n_valid=echt,
                thr=round(self.thr, 2), thr_req=round(self.thr_req, 2),
                thr_limit=self.throttle_limit,
                esc_us=1000 + 10 * self.thr,
                u=24.0 if echt else 0, i=6.0 * self.thr / 71.6 if echt else 0,
                p=150.0 * self.thr / 71.6 if echt else 0, pwr_valid=echt,
                vib=0.2 if echt else 0, vib_valid=echt,
                temp=38.0 if echt else 0, temp_valid=echt,
                warn=0, fault=self.fault,
                hb_ms=int((time.monotonic() - self.letzter_hb) * 1000),
                simulate=self.simulate, features=self.features,
                blocked=[], password_is_default=True, clients=1)

    def befehl(self, cmd, value=None, confirm=None):
        with self.sperre:
            if cmd == "enable":
                if self.fault != "none":
                    return False, "erst Stoerung quittieren"
                self.enabled = True
                self.state = "arming"
                self._arm_start = time.monotonic()
                return True, ""
            if cmd == "disable":
                self.enabled, self.state = False, "locked"
                self.thr_req = 0.0
                return True, ""
            if cmd == "start":
                if self.state != "ready":
                    return False, "start nur aus ready"
                self.state = "running"
                return True, ""
            if cmd == "stop":
                self.thr_req = 0.0
                self.state = "stopping" if self.state == "running" else self.state
                self.state = "ready" if self.enabled else "locked"
                return True, ""
            if cmd == "estop":
                self.thr = self.thr_req = 0.0
                self.state, self.fault, self.enabled = "fault", "estop", False
                return True, ""
            if cmd == "clear_fault":
                self.fault, self.state = "none", "locked"
                return True, ""
            if cmd == "throttle":
                if value is None:
                    return False, "value fehlt"
                if float(value) > self.throttle_limit:
                    return False, ("Gaswunsch ueber der Gasgrenze "
                                   f"{self.throttle_limit} %")
                self.thr_req = float(value)
                return True, ""
            if cmd == "setpoint":
                if not self.features["speed_control"]:
                    return False, ("keine Drehzahlmessung vorhanden - "
                                   "Gasvorgabe benutzen (Ausbaustufe 1)")
                return True, ""
            if cmd == "mode":
                if value == "speed" and not self.features["speed_control"]:
                    return False, ("ohne Drehzahlmessung ist nur Gasvorgabe "
                                   "moeglich (Ausbaustufe 1)")
                return True, ""
            if cmd == "simulate":
                if self.state == "running":
                    return False, "nur im Stillstand"
                self.simulate = bool(value)
                return True, ""
            return False, f"unbekannter Befehl {cmd}"


class Griff(BaseHTTPRequestHandler):
    zustand = None
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _sende(self, code, daten):
        leib = json.dumps(daten).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(leib)))
        self.end_headers()
        self.wfile.write(leib)

    def _token_ok(self):
        kopf = self.headers.get("Authorization", "")
        tok = kopf[7:] if kopf.startswith("Bearer ") else ""
        return tok in self.zustand.tokens

    def do_GET(self):
        z = self.zustand
        if self.path.startswith("/api/status"):
            if not self._token_ok():
                return self._sende(401, {"ok": False, "error": "kein Token"})
            return self._sende(200, z.telemetrie())
        if self.path.startswith("/api/info"):
            if not self._token_ok():
                return self._sende(401, {"ok": False, "error": "kein Token"})
            return self._sende(200, dict(
                firmware="attrappe/0.1", stage=z.stufe, features=z.features,
                throttle_limit_pct=z.throttle_limit,
                throttle_limit_test_pct=85.9,
                limits=dict(watchdog_ms=z.watchdog_ms)))
        self._sende(404, {"ok": False, "error": "unbekannt"})

    def do_POST(self):
        z = self.zustand
        laenge = int(self.headers.get("Content-Length", 0) or 0)
        roh = self.rfile.read(laenge).decode() if laenge else "{}"
        try:
            daten = json.loads(roh) if roh.strip() else {}
        except json.JSONDecodeError:
            return self._sende(400, {"ok": False, "error": "kein JSON"})
        if self.path.startswith("/api/login"):
            if daten.get("password") != z.passwort:
                return self._sende(401, {"ok": False, "error": "Passwort falsch"})
            tok = secrets.token_hex(16)
            z.tokens.add(tok)
            return self._sende(200, {"ok": True, "token": tok,
                                     "lifetime_s": 43200,
                                     "password_is_default": False})
        if not self._token_ok():
            return self._sende(401, {"ok": False, "error": "kein Token"})
        if self.path.startswith("/api/heartbeat"):
            z.letzter_hb = time.monotonic()
            return self._sende(200, {"ok": True})
        if self.path.startswith("/api/command"):
            z.letzter_hb = time.monotonic()
            ok, fehler = z.befehl(daten.get("cmd"), daten.get("value"),
                                  daten.get("confirm"))
            if not ok:
                return self._sende(409, {"ok": False, "error": fehler})
            return self._sende(200, {"ok": True})
        self._sende(404, {"ok": False, "error": "unbekannt"})


def starte(port=8080, stufe=1, passwort=None):
    """Attrappe starten. Ohne Vorgabe wird ein Zufallspasswort erzeugt.

    Kein festes Passwort im Quelltext: Wer die Attrappe startet, liest
    das Passwort aus der Ausgabe oder aus `zustand.passwort`.
    """
    Griff.zustand = Zustand(stufe=stufe)
    Griff.zustand.passwort = passwort or secrets.token_urlsafe(9)
    server = ThreadingHTTPServer(("127.0.0.1", port), Griff)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, Griff.zustand


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--stufe", type=int, default=1)
    a = p.parse_args()
    s, z = starte(a.port, a.stufe)
    print(f"Attrappe der Ventilatorsteuerung auf http://127.0.0.1:{a.port}")
    print(f"Passwort dieses Laufs: {z.passwort}")
    print("Ausbaustufe", a.stufe,
          "- Lebenszeichen alle 500 ms noetig, sonst watchdog")
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass

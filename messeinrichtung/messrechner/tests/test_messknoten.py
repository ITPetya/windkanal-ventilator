# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Tests des Hardware-Messknotens gegen eine nachgebaute Firmware.

Die Firmware selbst ist in C++ geschrieben und läuft auf dem ESP32; hier
antwortet ein Python-Faden auf demselben Protokoll über ein Pseudo-
Terminal. Geprüft wird damit die ganze Kette auf der Rechnerseite:
termios-Einstellung, Zeilen schreiben und lesen, Zuordnung von Antwort
zu Befehl, Umrechnung der Rohwerte, Warten auf den Stillstand und das
Verhalten bei Fehlern.

Was damit **nicht** geprüft ist: ob die echte Firmware sich so verhält.
Das steht in `firmware/README.md`, Abschnitt 6.
"""

import json
import os
import pathlib
import pty
import re
import threading
import time
import unittest

from messrechner import messknoten


class Knotenattrappe:
    """Die Firmware des Messknotens, nachgebaut, über ein Pseudoterminal."""

    def __init__(self, antwortzeit_s=0.0):
        self.master, self.slave = pty.openpty()
        self.name = os.ttyname(self.slave)
        self.antwortzeit_s = antwortzeit_s
        self.roh = [82134, -4411, 9120]
        self.alpha = 0.0
        self.alpha_soll = 0.0
        self.y = 0.0
        self.flaggen = 0
        self.faehrt = False
        self.kennlinien = {}
        self.stumm = False          # antwortet nicht mehr (Kabel ab)
        self.befehle = []
        self.nullpunkt_gesetzt = False
        self._lauf = True
        self._rest = b""
        self.faden = threading.Thread(target=self._schleife, daemon=True)
        self.faden.start()

    # ------------------------------------------------------------- Betrieb
    def _schleife(self):
        while self._lauf:
            try:
                daten = os.read(self.master, 4096)
            except OSError:
                return
            if not daten:
                return
            self._rest += daten
            while b"\n" in self._rest:
                zeile, self._rest = self._rest.split(b"\n", 1)
                text = zeile.decode().strip()
                if text:
                    self._behandeln(text)

    def _senden(self, **felder):
        if self.stumm:
            return
        if self.antwortzeit_s:
            time.sleep(self.antwortzeit_s)
        os.write(self.master, (json.dumps(felder) + "\n").encode())

    def _satz(self, nr=None):
        return dict(
            t="m", i=nr if nr is not None else -1, ms=int(time.monotonic() * 1000),
            roh=list(self.roh), n=[0.0, 0.0, 0.0], anteil=0.04,
            alpha=self.alpha, alpha_soll=self.alpha_soll, y=self.y,
            q=[484.12, 479.33, -13.8], t_c=21.4, p=1008.2, rh=41.0,
            flags=self.flaggen, ungueltig=bool(self.flaggen & 0x0B),
            faehrt=self.faehrt, ref=True, stromlos=not self.faehrt)

    def _behandeln(self, text):
        n = json.loads(text)
        c, nr = n.get("c"), n.get("i", -1)
        self.befehle.append(c)
        if c == "hallo":
            self._senden(t="hallo", i=nr, fw="attrappe", knoten="windkanal-messknoten",
                         tiefe_mm=40.0, spannweite_mm=100.0, alpha_min=-12.0,
                         alpha_max=22.0, traverse_max=22.5, zellen=True,
                         geber=True, umwelt=True)
        elif c in ("lies", "status"):
            satz = self._satz(nr)
            satz["t"] = "m"
            self._senden(**satz)
        elif c == "kennlinie":
            self.kennlinien[int(n["zelle"])] = float(n["n_je_zaehler"])
            self._senden(t="ok", i=nr, was="kennlinie")
        elif c == "alpha":
            ziel = float(n["grad"])
            if ziel > 22.0 or ziel < -12.0:
                self._senden(t="fehler", i=nr, grund="Fahrt gesperrt")
                return
            self.alpha_soll = ziel
            self.faehrt = True
            self._senden(t="ok", i=nr, was="alpha")
            threading.Timer(0.12, self._fahrt_fertig, [ziel]).start()
        elif c == "traverse":
            ziel = float(n["mm"])
            self.y = ziel
            self.faehrt = True
            self._senden(t="ok", i=nr, was="traverse")
            threading.Timer(0.08, self._fahrt_fertig, [None]).start()
        elif c == "mitteln":
            self._senden(t="ok", i=nr, was="mitteln")
            dauer = float(n.get("s", 1.0))
            threading.Timer(min(dauer, 0.2), self._mittel_fertig).start()
        elif c == "null":
            self._senden(t="ok", i=nr, was="null")
            threading.Timer(0.1, self._null_fertig).start()
        elif c == "loeschen":
            self.flaggen &= ~0x03
            self._senden(t="ok", i=nr, was="loeschen")
        elif c == "stopp":
            self.faehrt = False
            self._senden(t="ok", i=nr, was="stopp")
        else:
            self._senden(t="fehler", i=nr, grund="unbekannter Befehl")

    def _fahrt_fertig(self, alpha):
        self.faehrt = False
        if alpha is not None:
            self.alpha = alpha + 0.012      # Geber weicht minimal ab
        self._senden(**self._satz())

    def _mittel_fertig(self):
        satz = self._satz()
        satz["mn"] = 400
        satz["mittel"] = [float(r) for r in self.roh]
        satz["streu"] = [120.0, 118.0, 30.0]
        self._senden(**satz)

    def _null_fertig(self):
        self.nullpunkt_gesetzt = True
        self._senden(t="null", i=-1, n=400, mittel=[12.0, -8.0, 3.0],
                     streu=[110.0, 115.0, 28.0], wanderung_n=0.0004)

    def schliessen(self):
        self._lauf = False
        for fd in (self.master, self.slave):
            try:
                os.close(fd)
            except OSError:
                pass


KENN = (2.3e-6, 2.3e-6, 2.3e-6)


class TestLeitung(unittest.TestCase):
    def test_keine_serielle_schnittstelle(self):
        with self.assertRaises(messknoten.KnotenFehler):
            messknoten.SerielleLeitung("/dev/null")

    def test_unbekannte_baudrate(self):
        a = Knotenattrappe()
        try:
            with self.assertRaises(messknoten.KnotenFehler):
                messknoten.SerielleLeitung(a.name, baud=12345)
        finally:
            a.schliessen()


class TestKnoten(unittest.TestCase):
    def setUp(self):
        self.a = Knotenattrappe()
        self.k = messknoten.HardwareMessknoten(self.a.name, n_je_zaehler=KENN)

    def tearDown(self):
        self.k.schliessen()
        self.a.schliessen()

    def test_anmelden_setzt_die_kennlinien(self):
        hallo = self.k.anmelden()
        self.assertEqual(hallo["knoten"], "windkanal-messknoten")
        self.assertEqual(self.a.kennlinien, {1: KENN[0], 2: KENN[1], 3: KENN[2]})

    def test_lies_rechnet_rohwerte_in_newton(self):
        s = self.k.lies()
        self.assertAlmostEqual(s["zellen_n"][0], 82134 * 2.3e-6, places=9)
        self.assertAlmostEqual(s["zellen_n"][2], 9120 * 2.3e-6, places=9)
        self.assertEqual(s["zellen_roh"], (82134, -4411, 9120))
        self.assertAlmostEqual(s["q_pa"], 484.12, places=3)
        self.assertAlmostEqual(s["gehaeuse_dp_pa"], -13.8, places=3)
        self.assertFalse(s["faehrt"])

    def test_alpha_fahren_wartet_auf_stillstand(self):
        ist = self.k.alpha_fahren(4.0)
        self.assertAlmostEqual(ist, 4.012, places=3)
        self.assertFalse(self.k.lies()["faehrt"])
        self.assertIn("alpha", self.a.befehle)

    def test_alpha_ausserhalb_wird_abgelehnt(self):
        with self.assertRaises(messknoten.KnotenFehler):
            self.k.alpha_fahren(40.0)

    def test_winkel_nicht_erreicht_faellt_auf(self):
        # Der Knoten meldet Stillstand, der Geber steht aber woanders:
        # genau der Fall "Schneckenrad durchgerutscht".
        urspruenglich = self.a._fahrt_fertig

        def daneben(alpha):
            self.a.faehrt = False
            if alpha is not None:
                self.a.alpha = alpha - 3.0
            self.a._senden(**self.a._satz())

        self.a._fahrt_fertig = daneben
        try:
            with self.assertRaises(messknoten.KnotenFehler) as e:
                self.k.alpha_fahren(4.0)
            self.assertIn("nicht erreicht", str(e.exception))
        finally:
            self.a._fahrt_fertig = urspruenglich

    def test_traverse_fahren(self):
        self.assertAlmostEqual(self.k.traverse_fahren(-12.0), -12.0, places=3)

    def test_mitteln_kommt_aus_dem_knoten(self):
        m = self.k.mitteln(0.2)
        self.assertEqual(m["n"], 400)
        self.assertAlmostEqual(m["zellen_n"][0], 82134 * 2.3e-6, places=9)
        self.assertAlmostEqual(m["zellen_streuung_n"][0], 120 * 2.3e-6, places=9)

    def test_nullpunkt(self):
        null = self.k.nullpunkt(0.2)
        self.assertAlmostEqual(null[0], 12.0 * 2.3e-6, places=12)
        self.assertTrue(self.a.nullpunkt_gesetzt)

    def test_status_liest_die_flaggen(self):
        self.a.flaggen = (messknoten.FLAGGE["fenster_offen"] |
                          messknoten.FLAGGE["beruehrung_scheibe"] |
                          messknoten.FLAGGE["zelle_ueberlast"])
        self.k.lies()
        st = self.k.status()
        self.assertTrue(st["fenster_offen"])
        self.assertTrue(st["beruehrung"])
        self.assertTrue(st["anschlag"])
        self.assertFalse(st["simulation"])
        self.assertTrue(st["referenziert"])

    def test_beruehrung_loeschen(self):
        self.a.flaggen = messknoten.FLAGGE["beruehrung_scheibe"]
        self.k.beruehrung_loeschen()
        self.k.lies()
        self.assertFalse(self.k.status()["beruehrung"])

    def test_unbekannter_befehl(self):
        with self.assertRaises(messknoten.KnotenFehler):
            self.k.befehl("quatsch")

    def test_schweigender_knoten(self):
        self.a.stumm = True
        with self.assertRaises(messknoten.KnotenFehler) as e:
            self.k.befehl("lies", zeitlimit_s=0.4)
        self.assertIn("keine Antwort", str(e.exception))

    def test_bootmeldung_stoert_nicht(self):
        # Der ESP32 schickt beim Start Text, der kein JSON ist.
        os.write(self.a.master, b"rst:0x1 (POWERON_RESET),boot:0x13\n")
        os.write(self.a.master, b"ets Jun  8 2016 00:22:57\n")
        s = self.k.lies()
        self.assertEqual(s["zellen_roh"][0], 82134)

    def test_datensatz_zwischendurch_geht_nicht_verloren(self):
        # Während auf eine Antwort gewartet wird, kommt ein Datensatz von
        # selbst. Er muss gemerkt werden, nicht verworfen.
        self.a.flaggen = messknoten.FLAGGE["beruehrung_sonde"]
        satz = self.a._satz()
        os.write(self.a.master, (json.dumps(satz) + "\n").encode())
        time.sleep(0.05)
        self.k.befehl("stopp")
        self.assertIsNotNone(self.k.letzter)
        self.assertTrue(self.k.status()["beruehrung"])

    def test_traverse_profil_faehrt_jeden_punkt(self):
        y, q, q_inf = self.k.traverse_profil(punkte=5, bereich_mm=20.0)
        self.assertEqual(len(y), 5)
        self.assertAlmostEqual(y[0], -20.0, places=3)
        self.assertAlmostEqual(y[-1], 20.0, places=3)
        self.assertEqual(len(q), 5)
        self.assertAlmostEqual(q_inf, 484.12, places=2)


class TestFlaggenGegenFirmware(unittest.TestCase):
    """Die Bitwerte in Python müssen die der Firmware sein.

    Dieser Test liest die Header-Datei der Firmware. Läuft sie
    auseinander, fällt es hier auf und nicht erst am Messtag an einer
    falsch gedeuteten Berührung.
    """

    def test_bits_stimmen_mit_sicherheit_h(self):
        kopf = (pathlib.Path(__file__).resolve().parents[2] / "firmware" /
                "lib" / "kern" / "Sicherheit.h")
        self.assertTrue(kopf.is_file(), f"{kopf} fehlt")
        text = kopf.read_text()
        gefunden = {}
        for name, schiebung in re.findall(
                r"F_([A-Z_0-9]+)\s*=\s*1u\s*<<\s*(\d+)", text):
            gefunden[name.lower()] = 1 << int(schiebung)
        self.assertTrue(gefunden, "keine Flaggen in Sicherheit.h gefunden")
        for name, wert in messknoten.FLAGGE.items():
            self.assertIn(name, gefunden,
                          f"Flagge {name} steht nicht in Sicherheit.h")
            self.assertEqual(wert, gefunden[name],
                             f"Flagge {name}: Python {wert}, Firmware "
                             f"{gefunden[name]}")
        for name in gefunden:
            self.assertIn(name, messknoten.FLAGGE,
                          f"Flagge {name} fehlt in messknoten.FLAGGE")


if __name__ == "__main__":
    unittest.main()

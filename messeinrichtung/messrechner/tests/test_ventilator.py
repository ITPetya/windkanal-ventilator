# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import time
import unittest

from messrechner import ventilator, ventilator_attrappe


class TestClientGegenAttrappe(unittest.TestCase):
    """Der Client wird gegen die nachgebaute API geprueft, ueber HTTP."""

    @classmethod
    def setUpClass(cls):
        cls.server, cls.zustand = ventilator_attrappe.starte(0)
        port = cls.server.server_address[1]
        cls.basis = f"http://127.0.0.1:{port}"
        # Die Attrappe erzeugt ihr Passwort selbst (kein festes im Code).
        cls.passwort = cls.zustand.passwort

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def client(self, herzschlag_ms=200):
        c = ventilator.Client(self.basis, self.passwort, 2.0, herzschlag_ms)
        c.anmelden()
        return c

    def test_anmeldung_und_features(self):
        c = self.client()
        self.assertEqual(c.features["stage"], 1)
        self.assertFalse(c.features["speed"])
        self.assertFalse(c.kann("speed_control"))

    def test_falsches_passwort(self):
        c = ventilator.Client(self.basis, "falsch")
        with self.assertRaises(ventilator.VentilatorFehler):
            c.anmelden()

    def test_ohne_passwort_keine_anmeldung(self):
        """Ohne Passwort gar nicht erst anfragen, mit klarer Meldung."""
        c = ventilator.Client(self.basis, "")
        with self.assertRaises(ventilator.VentilatorFehler) as f:
            c.anmelden()
        self.assertIn("MESSRECHNER_VENTILATOR_PASSWORT", str(f.exception))

    def test_ohne_token_kein_status(self):
        c = ventilator.Client(self.basis, "unbenutzt")
        with self.assertRaises(ventilator.VentilatorFehler):
            c.status()

    def test_stufe_1_lehnt_setpoint_ab(self):
        c = self.client()
        with self.assertRaises(ventilator.VentilatorFehler) as e:
            c.befehl("setpoint", 5500)
        self.assertIn("409", str(e.exception))

    def test_stufe_1_lehnt_drehzahlregelung_ab(self):
        c = self.client()
        with self.assertRaises(ventilator.VentilatorFehler):
            c.befehl("mode", "speed")

    def test_gasgrenze_wird_eingehalten(self):
        c = self.client()
        c.herzschlag_starten()
        try:
            gestellt = c.gas(95.0)
            self.assertLessEqual(gestellt, 71.6)
        finally:
            c.herzschlag_stoppen()

    def test_messwerte_sind_none_statt_null(self):
        c = self.client()
        c.status()
        m = c.messwerte()
        for feld in ("n_act", "u", "i", "p", "vib", "temp"):
            self.assertIsNone(m[feld], f"{feld} muss None sein, nicht 0")

    def test_ablauf_freigeben_starten_stoppen(self):
        c = self.client()
        c.herzschlag_starten()
        try:
            c.befehl("clear_fault")
            c.freigeben()
            for _ in range(30):
                if c.status()["state"] == "ready":
                    break
                time.sleep(0.1)
            self.assertEqual(c.status()["state"], "ready")
            c.starten()
            c.gas(40.0)
            time.sleep(0.4)
            self.assertGreater(c.status()["thr"], 1.0)
            c.stopp()
            c.sperren()
            self.assertFalse(c.freigegeben)
        finally:
            c.herzschlag_stoppen()

    def test_watchdog_schlaegt_ohne_lebenszeichen_zu(self):
        c = self.client()
        c.herzschlag_starten()
        c.befehl("clear_fault")
        c.freigeben()
        time.sleep(1.2)
        c.starten()
        c.gas(30.0)
        c.herzschlag_stoppen()
        time.sleep(2.6)
        s = c.status()
        self.assertEqual(s["fault"], "watchdog")
        self.assertEqual(s["state"], "fault")
        c.befehl("clear_fault")

    def test_kein_automatisches_freigeben_nach_abbruch(self):
        c = self.client()
        c.verbindung_verloren = True
        with self.assertRaises(ventilator.VentilatorFehler):
            c.freigeben()


class TestAttrappeDirekt(unittest.TestCase):
    def test_gleiche_schnittstelle(self):
        a = ventilator.Attrappe()
        a.anmelden()
        a.freigeben()
        a.starten()
        self.assertEqual(a.gas(100.0), 71.6)
        self.assertTrue(a.status()["simulate"])
        self.assertIsNone(a.messwerte()["n_act"])
        a.stopp()
        a.sperren()
        self.assertFalse(a.freigegeben)

    def test_start_ohne_freigabe(self):
        a = ventilator.Attrappe()
        with self.assertRaises(ventilator.VentilatorFehler):
            a.starten()


if __name__ == "__main__":
    unittest.main()

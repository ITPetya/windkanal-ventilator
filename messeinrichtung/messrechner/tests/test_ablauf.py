# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import tempfile
import unittest

from messrechner import (ablauf, auswertung, datenformat, konfig, messknoten,
                         ventilator)


def aufbau(**rest):
    k = konfig.Konfig()
    k.ablauf.alpha_von, k.ablauf.alpha_bis, k.ablauf.alpha_schritt = -4, 4, 4
    k.ablauf.mittelungszeit_s = 2.0
    k.ablauf.traverse_punkte = 21
    for name, wert in rest.items():
        gruppe, feld = name.split("__")
        setattr(getattr(k, gruppe), feld, wert)
    knoten = messknoten.SimMessknoten()
    vent = ventilator.Attrappe(kanal=knoten.kanal)
    vent.anmelden()
    steuerung = ablauf.Ablaufsteuerung(k, vent, knoten,
                                       dict(id="P0001", erzeuger="test"),
                                       takt=ablauf.Takt(raffer=0.0))
    return k, knoten, vent, steuerung


class TestRegler(unittest.TestCase):
    def test_haelt_die_reynoldszahl(self):
        k, knoten, vent, s = aufbau()
        for _ in range(400):
            s._regeln(0.5)
        self.assertAlmostEqual(s.zustand["re_ist"], k.regler.re_soll,
                               delta=0.01 * k.regler.re_soll)
        self.assertTrue(s.regler.im_fenster())

    def test_bleibt_unter_der_gasgrenze(self):
        k, knoten, vent, s = aufbau(regler__re_soll=200000.0)
        for _ in range(400):
            s._regeln(0.5)
        self.assertLessEqual(s.zustand["gas_pct"], 71.6 + 1e-9)

    def test_unerreichbare_reynoldszahl_bricht_ab(self):
        k, knoten, vent, s = aufbau(regler__re_soll=200000.0,
                                    regler__geduld_s=20.0)
        with tempfile.TemporaryDirectory() as tmp:
            s.lauf(wurzel=tmp)
        self.assertIn("nicht erreichbar", s.zustand["fehler"])
        self.assertEqual(s.zustand["punkte"], 0)


class TestVollerAblauf(unittest.TestCase):
    def test_hin_und_rueckweg(self):
        k, knoten, vent, s = aufbau()
        self.assertEqual([a for a, _ in s.winkelliste()],
                         [-4, 0, 4, 4, 0, -4])
        self.assertEqual([z for _, z in s.winkelliste()],
                         ["auf"] * 3 + ["ab"] * 3)

    def test_nur_hinweg(self):
        k, knoten, vent, s = aufbau(ablauf__beide_zweige=False)
        self.assertEqual(len(s.winkelliste()), 3)

    def test_messreihe_laeuft_durch_und_ist_pruefbar(self):
        k, knoten, vent, s = aufbau()
        with tempfile.TemporaryDirectory() as tmp:
            ziel = s.lauf(wurzel=tmp)
            self.assertIsNone(s.zustand["fehler"])
            d = datenformat.lies(ziel)
            self.assertEqual(datenformat.pruefe(d), [])
            self.assertEqual(len(d["punkte"]), 6)
            self.assertTrue(d["software"]["simulation"])
            self.assertIn("nullpunkt_vor", d["kalibrierung"])
            self.assertIn("nullpunkt_nach", d["kalibrierung"])
            # Ventilator steht am Ende und ist gesperrt
            self.assertFalse(vent.freigegeben)

    def test_gemessene_polare_trifft_die_wahrheit(self):
        """Die ganze Kette gegen das Modell: Abweichung unter 3 Prozent."""
        k, knoten, vent, s = aufbau()
        knoten.kanal.turbulenz = 0.0
        with tempfile.TemporaryDirectory() as tmp:
            d = datenformat.lies(s.lauf(wurzel=tmp))
        for p in d["punkte"]:
            wahr_cl, wahr_cd, wahr_cm = knoten.modell.wahre_beiwerte(
                p["alpha_ist_grad"])
            if abs(wahr_cl) > 0.1:
                self.assertAlmostEqual(p["cl"], wahr_cl,
                                       delta=0.03 * abs(wahr_cl))
            self.assertAlmostEqual(p["cd"], wahr_cd, delta=0.05 * wahr_cd)

    def test_abbruch_bei_beruehrung(self):
        k, knoten, vent, s = aufbau()
        urspruenglich = knoten.alpha_fahren

        def mit_beruehrung(grad):
            if grad >= 0.0:
                knoten.beruehrung = True
            return urspruenglich(grad)

        knoten.alpha_fahren = mit_beruehrung
        with tempfile.TemporaryDirectory() as tmp:
            ziel = s.lauf(wurzel=tmp)
            d = datenformat.lies(ziel)
        self.assertIn("Beruehrung", s.zustand["fehler"])
        self.assertTrue(d["unvollstaendig"])
        self.assertGreaterEqual(len(d["punkte"]), 1)
        self.assertFalse(vent.freigegeben)

    def test_abbruch_bei_offenem_fenster(self):
        k, knoten, vent, s = aufbau()
        knoten.fenster_offen = True
        with tempfile.TemporaryDirectory() as tmp:
            s.lauf(wurzel=tmp)
        self.assertIn("Fensterschalter", s.zustand["fehler"])

    def test_abbruch_bei_gehaeusedruck(self):
        k, knoten, vent, s = aufbau()
        knoten.gehaeuse_dp_pa = -0.5
        with tempfile.TemporaryDirectory() as tmp:
            s.lauf(wurzel=tmp)
        self.assertIn("Gehaeusedruck", s.zustand["fehler"])

    def test_abbruch_durch_bediener(self):
        k, knoten, vent, s = aufbau()
        beobachtet = []

        def beobachter(z):
            beobachtet.append(z["phase"])
            if z["phase"] == "mitteln" and len(beobachtet) > 3:
                s.abbrechen()

        s.beobachter = beobachter
        with tempfile.TemporaryDirectory() as tmp:
            s.lauf(wurzel=tmp)
        self.assertIn("Bediener", s.zustand["fehler"])

    def test_beobachter_sieht_alle_phasen(self):
        k, knoten, vent, s = aufbau()
        phasen = set()
        s.beobachter = lambda z: phasen.add(z["phase"])
        with tempfile.TemporaryDirectory() as tmp:
            s.lauf(wurzel=tmp)
        for p in ("nullpunkt_vor", "anfahren", "einschwingen", "winkel",
                  "mitteln", "traversieren", "herunterfahren", "fertig"):
            self.assertIn(p, phasen, f"Phase {p} wurde nie gemeldet")


if __name__ == "__main__":
    unittest.main()

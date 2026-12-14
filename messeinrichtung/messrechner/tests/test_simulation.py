# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import random
import unittest

from messrechner import auswertung, korrektur, messknoten, simulation


class TestKanal(unittest.TestCase):
    def test_gas_erzeugt_geschwindigkeit(self):
        k = simulation.Kanal()
        for _ in range(200):
            k.schritt(0.1, 71.6)
        self.assertAlmostEqual(k.v, 30.1, delta=0.2)

    def test_verzoegerung(self):
        k = simulation.Kanal()
        k.schritt(1.5, 71.6)
        self.assertLess(k.v, 30.1 * 0.7)      # eine Zeitkonstante

    def test_staudruck_passt_zur_geschwindigkeit(self):
        k = simulation.Kanal()
        for _ in range(300):
            k.schritt(0.1, 60.0)
        q = sum(k.q_pa() for _ in range(200)) / 200
        self.assertAlmostEqual(q, 0.5 * k.rho * k.v ** 2, delta=0.02 * q)


class TestNachlaufprofil(unittest.TestCase):
    def test_integral_trifft_den_widerstand(self):
        for cd in (0.008, 0.02, 0.06, 0.2):
            y, q = simulation.nachlaufprofil(cd, 500.0, rauschen_pa=0.0)
            zurueck = korrektur.cd_aus_nachlauf(y, q, 500.0, 40.0)
            self.assertAlmostEqual(zurueck, cd, delta=0.02 * cd + 1e-4)

    def test_breiter_nachlauf_bei_grossem_widerstand(self):
        y1, q1 = simulation.nachlaufprofil(0.01, 500.0, rauschen_pa=0.0)
        y2, q2 = simulation.nachlaufprofil(0.2, 500.0, rauschen_pa=0.0)
        self.assertGreater(korrektur.nachlaufbreite(y2, q2, 500.0),
                           korrektur.nachlaufbreite(y1, q1, 500.0))


class TestRueckwaerts(unittest.TestCase):
    """Die Auswertung muss die eingesetzte Wahrheit wiederfinden."""

    def test_kette_wahr_bis_beiwert(self):
        geo = auswertung.Geometrie()
        knoten = messknoten.SimMessknoten(geo=geo)
        # ohne Rauschen und Drift, damit der Vergleich exakt sein kann
        knoten.waage = simulation.Waage(zufall=random.Random(1),
                                        rauschen_500=0.0, rauschen_100=0.0,
                                        drift_n_pro_s=0.0, uebersprechen=0.0)
        knoten.kanal.turbulenz = 0.0
        knoten.geber_streuung_grad = 0.0
        for _ in range(400):
            knoten.schritt(0.1, 68.0)
        for alpha in (-6.0, -2.0, 0.0, 3.0, 7.0):
            knoten.alpha_fahren(alpha)
            s = knoten.lies(dt_s=0.0)
            p = auswertung.punkt(s["zellen_n"], s["q_pa"], alpha,
                                 auswertung.Kalibrierung(), geo,
                                 auswertung.Unsicherheiten())
            self.assertAlmostEqual(p["cl"], s["wahr"]["cl"], places=6)
            self.assertAlmostEqual(p["cd"], s["wahr"]["cd"], places=6)
            self.assertAlmostEqual(p["cm_c4"], s["wahr"]["cm"], places=6)

    def test_rauschen_bleibt_in_der_erwarteten_groesse(self):
        knoten = messknoten.SimMessknoten()
        for _ in range(400):
            knoten.schritt(0.1, 68.0)
        knoten.alpha_fahren(4.0)
        m = knoten.mitteln(5.0)
        # Die Streuung der Einzelwerte ist nicht nur das Zellenrauschen
        # (2,5 mN): die Turbulenz von 0,5 Prozent auf v gibt 1 Prozent
        # auf q und damit auf die Kraft. Bei cl etwa 0,48 und q etwa
        # 500 Pa sind das 0,48 N je Zelle, also 4,8 mN. Zusammen etwa
        # 5,4 mN. Genau das soll hier herauskommen.
        self.assertLess(m["zellen_streuung_n"][0], 0.008)
        self.assertGreater(m["zellen_streuung_n"][0], 0.003)
        # die Widerstandszelle traegt viel weniger Last, also weniger Streuung
        self.assertLess(m["zellen_streuung_n"][2], 0.002)

    def test_nullpunkt_ohne_stroemung(self):
        knoten = messknoten.SimMessknoten()
        for _ in range(200):
            knoten.schritt(0.1, 60.0)
        null = knoten.nullpunkt(3.0)
        for wert in null:
            self.assertLess(abs(wert), 0.01)


if __name__ == "__main__":
    unittest.main()

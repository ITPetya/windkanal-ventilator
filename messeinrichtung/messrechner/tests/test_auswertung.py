# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import math
import unittest

from messrechner import auswertung as A


class TestLuft(unittest.TestCase):
    def test_dichte_normbedingungen(self):
        rho, nu = A.luft(15.0, 1013.25, 0.0)
        self.assertAlmostEqual(rho, 1.2250, delta=0.002)   # ISA
        self.assertAlmostEqual(nu, 1.47e-5, delta=0.05e-5)

    def test_feuchte_luft_ist_leichter(self):
        trocken, _ = A.luft(25.0, 1000.0, 0.0)
        feucht, _ = A.luft(25.0, 1000.0, 90.0)
        self.assertLess(feucht, trocken)

    def test_zaehigkeit_steigt_mit_temperatur(self):
        _, kalt = A.luft(10.0, 1013.0, 40.0)
        _, warm = A.luft(30.0, 1013.0, 40.0)
        self.assertGreater(warm, kalt)
        # 8 Prozent ueber 15 bis 30 Grad, wie im Konzept 10.2 behauptet
        _, n15 = A.luft(15.0, 1013.0, 40.0)
        _, n30 = A.luft(30.0, 1013.0, 40.0)
        self.assertAlmostEqual((n30 - n15) / n15, 0.09, delta=0.03)


class TestBeiwerte(unittest.TestCase):
    def setUp(self):
        self.geo = A.Geometrie()
        self.u = A.Unsicherheiten()
        self.kal = A.Kalibrierung()

    def test_kraefte_aus_zellen(self):
        l, d, m = A.kraefte((1.0, 0.5, 0.02), self.kal, self.geo)
        self.assertAlmostEqual(l, 1.5)
        self.assertAlmostEqual(d, 0.02)
        self.assertAlmostEqual(m, 0.25 * 70.0)       # (1,0-0,5)/2 * Arm

    def test_beiwerte_gegen_handrechnung(self):
        # Konzept 3.2: c = 40, b = 100, q = 542 -> cl = 1 bei L = 2,17 N
        cl, cd, cm = A.beiwerte(2.17, 0.0434, 0.0, 542.0, self.geo)
        self.assertAlmostEqual(cl, 1.0, delta=0.01)
        self.assertAlmostEqual(cd, 0.020, delta=0.0005)

    def test_moment_in_cm(self):
        # cm = -0,10 entspricht 8,67 mNm bei q = 542 (Konzept 3.2)
        _, _, cm = A.beiwerte(0.0, 0.0, -8.67, 542.0, self.geo)
        self.assertAlmostEqual(cm, -0.10, delta=0.002)

    def test_unsicherheit_waechst_bei_kleiner_kraft(self):
        gross = A.punkt((0.5, 0.5, 0.02), 500.0, 4.0, self.kal, self.geo, self.u)
        klein = A.punkt((0.05, 0.05, 0.002), 500.0, 4.0, self.kal, self.geo, self.u)
        self.assertGreater(klein["u_cl"] / abs(klein["cl"]),
                           gross["u_cl"] / abs(gross["cl"]))

    def test_nachlauf_schlaegt_waage(self):
        p = A.punkt((0.5, 0.5, 0.02), 500.0, 4.0, self.kal, self.geo, self.u,
                    cd_nachlauf=0.018)
        self.assertEqual(p["cd_quelle"], "nachlauf")
        self.assertIsNotNone(p["cd_waage"])
        self.assertNotAlmostEqual(p["cd_waage"], p["cd_unkorrigiert"])

    def test_im_abriss_bleibt_die_waage(self):
        p = A.punkt((0.5, 0.5, 0.5), 500.0, 18.0, self.kal, self.geo, self.u,
                    cd_nachlauf=0.2)
        self.assertEqual(p["cd_quelle"], "waage")

    def test_punkt_enthaelt_unkorrigierte_werte(self):
        p = A.punkt((0.5, 0.5, 0.02), 500.0, 4.0, self.kal, self.geo, self.u)
        for feld in ("cl_unkorrigiert", "cd_unkorrigiert", "cm_unkorrigiert",
                     "u_cl", "u_cd", "u_cm", "korrektur"):
            self.assertIn(feld, p)
        self.assertNotAlmostEqual(p["cl"], p["cl_unkorrigiert"])

    def test_staudruck_null_wird_abgelehnt(self):
        with self.assertRaises(ValueError):
            A.beiwerte(1.0, 0.1, 0.0, 0.0, self.geo)


class TestReynolds(unittest.TestCase):
    def test_arbeitspunkt(self):
        rho, nu = A.luft(21.4, 1008.2, 41.0)
        v = A.geschwindigkeit(484.0, rho)
        re = A.reynolds(v, 40.0, nu)
        self.assertAlmostEqual(v, 28.5, delta=0.3)
        self.assertAlmostEqual(re, 75000, delta=2000)


if __name__ == "__main__":
    unittest.main()

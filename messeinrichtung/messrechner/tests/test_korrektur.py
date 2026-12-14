# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import math
import unittest

from messrechner import korrektur


class TestWandkorrektur(unittest.TestCase):
    def test_sigma_wie_im_konzept(self):
        # Konzept 3.3, Tabelle: c = 40 mm, h = 100 mm -> sigma = 0,0329
        self.assertAlmostEqual(korrektur.sigma_von(40, 100), 0.0329, places=4)
        self.assertAlmostEqual(korrektur.sigma_von(25, 100), 0.0129, places=4)
        self.assertAlmostEqual(korrektur.sigma_von(60, 100), 0.0740, places=4)

    def test_eps_sb_wie_im_konzept(self):
        w = korrektur.werte(1.0, 0.020, -0.10, 40, 100, 0.40)
        self.assertAlmostEqual(w.eps_sb, 0.0132, places=4)
        self.assertAlmostEqual(w.eps_wb, 0.0040, places=4)
        self.assertAlmostEqual(w.q_faktor - 1.0, 0.0344, places=3)

    def test_delta_cl_wie_im_konzept(self):
        # erwartet etwa -6,7 Prozent bei c = 40 mm
        _, cl, cd, _, _ = korrektur.korrigiere(5.0, 1.0, 0.020, -0.10, 40, 100)
        self.assertAlmostEqual((cl - 1.0) / 1.0, -0.067, places=3)
        # Konzept nennt -4,8 Prozent, gerundet; gerechnet sind -4,75
        self.assertAlmostEqual((cd - 0.020) / 0.020, -0.048, delta=0.001)

    def test_hin_und_rueckrechnung(self):
        for cl, cd, cm in ((0.8, 0.02, -0.05), (-0.4, 0.03, 0.02),
                           (1.3, 0.30, -0.12)):
            a, k_cl, k_cd, k_cm, _ = korrektur.korrigiere(7.0, cl, cd, cm)
            a2, u_cl, u_cd, u_cm, _ = korrektur.entkorrigiere(a, k_cl, k_cd, k_cm)
            self.assertAlmostEqual(a2, 7.0, places=6)
            self.assertAlmostEqual(u_cl, cl, places=6)
            self.assertAlmostEqual(u_cd, cd, places=6)
            self.assertAlmostEqual(u_cm, cm, places=6)

    def test_stromlinienkruemmung(self):
        w = korrektur.werte(1.0, 0.02, -0.10, 40, 100)
        self.assertAlmostEqual(w.d_alpha_grad, 0.18, places=2)


class TestNachlauf(unittest.TestCase):
    def rechteck(self, tiefe_rel, breite_mm, q_inf=500.0, n=2001):
        y = [(-50 + 100 * i / (n - 1)) for i in range(n)]
        q = [q_inf * (1 - tiefe_rel) if abs(v) <= breite_mm / 2 else q_inf
             for v in y]
        return y, q, q_inf

    def test_jones_gegen_handrechnung(self):
        # Rechteckiges Defizit: cd = 2/c * b * sqrt(r)(1-sqrt(r))
        y, q, q_inf = self.rechteck(0.5, 10.0)
        r = 0.5
        soll = 2.0 / 40.0 * 10.0 * math.sqrt(r) * (1 - math.sqrt(r))
        # Die Trapezregel ueber eine Sprungfunktion liegt um etwa eine
        # Rasterweite daneben; bei 0,05 mm Raster sind das 0,5 Prozent.
        self.assertAlmostEqual(korrektur.cd_aus_nachlauf(y, q, q_inf, 40.0),
                               soll, delta=0.01 * soll)

    def test_kein_defizit_kein_widerstand(self):
        y, q, q_inf = self.rechteck(0.0, 10.0)
        self.assertAlmostEqual(korrektur.cd_aus_nachlauf(y, q, q_inf), 0.0,
                               places=9)

    def test_rauschen_ueber_q_inf_zaehlt_nicht_negativ(self):
        y, q, q_inf = self.rechteck(0.2, 12.0)
        q = [v * 1.02 for v in q]            # alles 2 Prozent zu hoch
        self.assertGreaterEqual(korrektur.cd_aus_nachlauf(y, q, q_inf), 0.0)

    def test_breite(self):
        y, q, q_inf = self.rechteck(0.3, 12.0)
        self.assertAlmostEqual(korrektur.nachlaufbreite(y, q, q_inf), 12.0,
                               delta=0.6)


if __name__ == "__main__":
    unittest.main()

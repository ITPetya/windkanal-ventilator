# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import math
import unittest

from messrechner import aero


class TestGeometrie(unittest.TestCase):
    def test_naca0012_dicke(self):
        self.assertAlmostEqual(aero.dicke_rel(aero.naca4("0012", 160)), 0.12,
                               places=3)

    def test_naca4412_dicke(self):
        self.assertAlmostEqual(aero.dicke_rel(aero.naca4("4412", 160)), 0.12,
                               places=3)

    def test_geschlossen(self):
        p = aero.naca4("0012", 120)
        self.assertAlmostEqual(p[0][0], 1.0, places=6)
        self.assertAlmostEqual(p[-1][0], 1.0, places=6)


class TestPanel(unittest.TestCase):
    def test_auftriebsanstieg(self):
        p = aero.naca4("0012", 200)
        cl5, _, _, _ = aero.panel(p, 5.0)
        cl0, _, _, _ = aero.panel(p, 0.0)
        anstieg = (cl5 - cl0) / math.radians(5.0)
        # duenne Profiltheorie: 2 pi, dickes Profil etwas mehr
        self.assertGreater(anstieg, 2 * math.pi * 0.95)
        self.assertLess(anstieg, 2 * math.pi * 1.15)

    def test_symmetrisches_profil_ohne_auftrieb_bei_null(self):
        cl, cm, _, _ = aero.panel(aero.naca4("0012", 160), 0.0)
        self.assertAlmostEqual(cl, 0.0, places=3)
        self.assertAlmostEqual(cm, 0.0, places=3)

    def test_woelbung_gibt_nickmoment_nach_unten(self):
        cl, cm, _, _ = aero.panel(aero.naca4("2412", 200), 0.0)
        self.assertGreater(cl, 0.15)
        self.assertLess(cm, -0.03)       # Lehrbuch: etwa -0,05
        self.assertGreater(cm, -0.09)

    def test_nickmoment_um_c4_fast_unabhaengig_vom_winkel(self):
        p = aero.naca4("2412", 200)
        werte = [aero.panel(p, a)[1] for a in (-2, 0, 4, 8)]
        self.assertLess(max(werte) - min(werte), 0.03)


class TestErsatzmodell(unittest.TestCase):
    def test_abriss_vorhanden(self):
        pol = aero.ersatzpolare(aero.naca4("0012", 120), 75000,
                                [a for a in range(0, 21, 2)])
        cls = [p["cl"] for p in pol]
        self.assertGreater(max(cls), 0.7)
        self.assertLess(cls[-1], max(cls))          # faellt nach dem Abriss

    def test_widerstand_groessenordnung(self):
        pol = aero.ersatzpolare(aero.naca4("0012", 120), 75000, [0.0])
        self.assertGreater(pol[0]["cd"], 0.012)
        self.assertLess(pol[0]["cd"], 0.035)

    def test_polare_kennzeichnet_die_quelle(self):
        p = aero.polare(aero.naca4("0012", 100), 75000, [0.0, 4.0],
                        xfoil_befehl="gibtesnicht")
        self.assertIn(p["quelle"], ("xfoil", "panel+ersatzmodell"))
        self.assertTrue(p["hinweis"])

    def test_panel_ohne_ersatz_hat_kein_cd(self):
        p = aero.polare(aero.naca4("0012", 100), 75000, [0.0],
                        xfoil_befehl="gibtesnicht", erlaube_ersatz=False)
        self.assertEqual(p["quelle"], "panel")
        self.assertIsNone(p["punkte"][0]["cd"])


class TestXfoilParser(unittest.TestCase):
    BEISPIEL = """
       XFOIL         Version 6.99

 Calculated polar for: PROFIL

  alpha     CL        CD       CDp       CM     Top_Xtr  Bot_Xtr
 ------ -------- --------- --------- -------- ------- -------
 -2.000  -0.2153   0.01712   0.00789  -0.0012  0.7412  0.3921
  0.000   0.0000   0.01602   0.00701   0.0000  0.6001  0.6001
  2.000   0.2153   0.01713   0.00790   0.0012  0.3922  0.7411
"""

    def test_liest_drei_punkte(self):
        p = aero.lies_xfoil_polare(self.BEISPIEL)
        self.assertEqual(len(p), 3)
        self.assertAlmostEqual(p[1]["cl"], 0.0)
        self.assertAlmostEqual(p[2]["cd"], 0.01713)
        self.assertAlmostEqual(p[0]["alpha"], -2.0)

    def test_leerer_text_gibt_none(self):
        self.assertIsNone(aero.lies_xfoil_polare("kein Inhalt"))


if __name__ == "__main__":
    unittest.main()

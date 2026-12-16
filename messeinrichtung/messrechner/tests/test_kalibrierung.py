# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Tests der Gewichtskalibrierung (Bauplan Stufe 1)."""
import json
import random
import tempfile
import pathlib
import unittest

from messrechner import auswertung as A
from messrechner import kalibrierung as K


def _waage(last, s_mat, null, rausch=0.0, rng=None):
    """Synthetische Waage: Zellen = S * (L, D, M/arm) + n + Rauschen."""
    l, d, m = last
    v = (l, d, m / K.ARM_MM)
    f = [sum(s_mat[i][j] * v[j] for j in range(3)) + null[i] for i in range(3)]
    if rausch:
        f = [x + rng.gauss(0.0, rausch) for x in f]
    return tuple(f)


def _plan():
    """Laststufen wie im Bauplan: Auftrieb, Widerstand, Moment, gemischt,
    jeweils auf und ab."""
    lasten = []
    for m_g in (0, 100, 200, 400, 200, 0):
        lasten.append(K.last_aus_schnueren([(m_g / 2, -40, 0, "+y"), (m_g / 2, 40, 0, "+y")]))
    for m_g in (20, 50, 90, 50):
        lasten.append(K.last_aus_schnueren([(m_g / 2, 0, -20, "+x"), (m_g / 2, 0, 20, "+x")]))
    for m_g in (50, 150):
        lasten.append(K.last_aus_schnueren([(m_g, 40, 0, "+y"), (m_g, -40, 0, "-y")]))
    lasten.append(K.last_aus_schnueren([(200, 20, 0, "+y"), (30, 0, 20, "+x")]))
    stufen = []
    gesehen = set()
    for i, last in enumerate(lasten):
        key = tuple(round(x, 9) for x in last)
        stufen.append(dict(stufe=str(i), last=last,
                           richtung="ab" if key in gesehen else "auf"))
        gesehen.add(key)
    return stufen


class TestLast(unittest.TestCase):
    def test_reines_moment(self):
        l, d, m = K.last_aus_schnueren([(100, 40, 0, "+y"), (100, -40, 0, "-y")])
        self.assertAlmostEqual(l, 0.0, places=12)
        self.assertAlmostEqual(d, 0.0, places=12)
        self.assertAlmostEqual(m, 2 * 0.1 * K.G * 40, places=9)

    def test_auftrieb_durch_die_achse(self):
        l, d, m = K.last_aus_schnueren([(50, -40, 0, "+y"), (50, 40, 0, "+y")])
        self.assertAlmostEqual(l, 0.1 * K.G, places=12)
        self.assertAlmostEqual(m, 0.0, places=9)

    def test_widerstand_ohne_moment(self):
        l, d, m = K.last_aus_schnueren([(10, 0, -20, "+x"), (10, 0, 20, "+x")])
        self.assertAlmostEqual(d, 0.02 * K.G, places=12)
        self.assertAlmostEqual(m, 0.0, places=9)


class TestAusgleich(unittest.TestCase):
    S = [[0.52, 0.01, 0.98], [0.49, -0.02, -1.01], [0.015, 1.03, 0.0]]
    N = [0.12, -0.05, 0.008]

    def _stufen(self, rausch=0.0, seed=1):
        rng = random.Random(seed)
        st = _plan()
        for s in st:
            s["zellen"] = _waage(s["last"], self.S, self.N, rausch, rng)
        return st

    def test_findet_matrix_und_nullpunkt_exakt(self):
        st = self._stufen()
        kal = K.ausgleich(st)
        for s in st:
            r = K.anwenden(kal, s["zellen"])
            for k in range(3):
                self.assertAlmostEqual(r[k], s["last"][k], places=7)
        for i in range(3):
            self.assertAlmostEqual(kal["nullpunkt"][i], self.N[i], places=7)

    def test_kennzahlen_mit_rauschen(self):
        st = self._stufen(rausch=2e-4)
        kal = K.ausgleich(st)
        kz = K.kennzahlen(st, kal)
        self.assertLess(kz["rest_proz"]["L"], 0.1)
        # Übersprechen L -> D der synthetischen Waage: 1,5 % / 1,01 * 1
        self.assertAlmostEqual(kz["uebersprechen_proz"]["L->D"], 1.49, delta=0.1)
        ok = K.pruefe(kz)
        self.assertTrue(all(e[3] for e in ok if "Rest" in e[0]))

    def test_hysterese_wird_erkannt(self):
        st = self._stufen()
        for s in st:
            if s["richtung"] == "ab" and s["last"][0] > 1.0:
                f = list(s["zellen"])
                f[0] += 0.01               # 10 mN Rückstand nach Entlastung
                s["zellen"] = tuple(f)
        kal = K.ausgleich(st)
        kz = K.kennzahlen(st, kal)
        self.assertGreater(kz["hysterese_proz"]["L"], K.GRENZEN["hysterese_proz"])

    def test_zu_wenig_stufen(self):
        with self.assertRaises(ValueError):
            K.ausgleich(self._stufen()[:3])

    def test_wiederholung(self):
        a = K.ausgleich(self._stufen(rausch=1e-4, seed=1))
        b = K.ausgleich(self._stufen(rausch=1e-4, seed=2))
        self.assertLess(K.wiederholung(a, b), K.GRENZEN["wiederhol_proz"])


class TestDateien(unittest.TestCase):
    def test_json_wird_zur_kalibrierung_der_auswertung(self):
        st = _plan()
        for s in st:
            s["zellen"] = _waage(s["last"], TestAusgleich.S, TestAusgleich.N)
        kal = K.ausgleich(st)
        kz = K.kennzahlen(st, kal)
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "kal.json"
            K.schreibe(p, kal, kz, kennung="test-1")
            self.assertEqual(json.loads(p.read_text())["kennung"], "test-1")
            k = K.lade(p)
        self.assertIsInstance(k, A.Kalibrierung)
        geo = A.Geometrie()
        last = st[3]["last"]
        l, dd, m = A.kraefte(st[3]["zellen"], k, geo)
        self.assertAlmostEqual(l, last[0], places=6)
        self.assertAlmostEqual(dd, last[1], places=6)
        self.assertAlmostEqual(m, last[2], places=4)

    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "m.csv"
            p.write_text("# Kommentar\nstufe,richtung,L_N,D_N,M_Nmm,F1,F2,F3\n"
                         "0,auf,0,0,0,0.1,0.2,0.3\n", encoding="utf-8")
            st = K.lese_csv(p)
        self.assertEqual(st[0]["zellen"], (0.1, 0.2, 0.3))
        self.assertEqual(st[0]["richtung"], "auf")


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Selbsttest der Schichtprüfung an Testkörpern mit bekanntem Fehler.

Aufruf: python -m unittest scripts.test_schichtpruefung
"""
import unittest

import trimesh

from scripts import _schichtpruefung as S


def _quader(ext, mitte=(0, 0, 0)):
    m = trimesh.creation.box(extents=ext)
    m.apply_translation(mitte)
    return m


class TestSchicht(unittest.TestCase):
    def test_voller_quader_ist_sauber(self):
        e = S.pruefe_netz(_quader((20, 20, 10), (0, 0, 5)), "-Z")
        self.assertEqual(e["kritisch"], 0)
        self.assertEqual(e["huellen"], 1)

    def test_eingeschlossener_hohlraum(self):
        aussen = _quader((20, 20, 10), (0, 0, 5))
        innen = _quader((6, 6, 4), (0, 0, 5))
        m = aussen.difference(innen)
        e = S.pruefe_netz(m, "-Z")
        self.assertEqual(len(e["hohlraeume"]), 1)
        self.assertAlmostEqual(e["hohlraeume"][0]["volumen"], 144.0, delta=15.0)
        self.assertEqual(e["huellen"], 2)

    def test_offene_tasche_ist_kein_hohlraum(self):
        aussen = _quader((20, 20, 10), (0, 0, 5))
        tasche = _quader((6, 6, 8), (0, 0, 7))       # oben offen
        e = S.pruefe_netz(aussen.difference(tasche), "-Z")
        self.assertEqual(e["hohlraeume"], [])
        self.assertEqual(e["huellen"], 1)

    def test_insel_und_ueberhang(self):
        # Pilz: dünner Stiel, breite Platte obendrauf
        m = _quader((4, 4, 10), (0, 0, 5)).union(_quader((30, 30, 2), (0, 0, 11)))
        e = S.pruefe_netz(m, "-Z")
        self.assertTrue(any(o["kritisch"] for o in e["ueberhaenge"]))
        # umgedreht gedruckt ist er sauber
        self.assertEqual(S.pruefe_netz(m, "+Z")["kritisch"], 0)

    def test_schwebende_insel(self):
        # Bügel: zwei Säulen, Brücke 30 mm, darunter freie Luft
        m = _quader((4, 4, 10), (-15, 0, 5)).union(_quader((4, 4, 10), (15, 0, 5)))
        m = m.union(_quader((4, 4, 2), (0, 0, 6)))      # Klotz frei in der Luft
        m = m.union(_quader((34, 4, 2), (0, 0, 11)))
        e = S.pruefe_netz(m, "-Z")
        self.assertGreaterEqual(len(e["inseln"]), 1)


if __name__ == "__main__":
    unittest.main()

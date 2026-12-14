# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Prueft die zweisprachige Oberflaeche ohne Browser.

Der Fehler, der sonst sicher passiert: Ein Text bekommt einen neuen
Schluessel, und in einer der beiden Sprachen fehlt er. Im Browser sieht
man dann den Schluessel statt des Textes, und zwar nur in einer
Sprache. Diese Tests lesen texte.js, index.html und app.js und
vergleichen die Schluesselmengen.
"""

import pathlib
import re
import unittest

from messrechner import texte

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"


def texte_js():
    """Schluessel -> Liste der Sprachtexte aus web/texte.js."""
    roh = (WEB / "texte.js").read_text(encoding="utf-8")
    block = roh.split("const TEXTE = {", 1)[1].split("\n};", 1)[0]
    eintraege = {}
    for stueck in re.finditer(r"(\w+):\s*\[(.*?)\],", block, re.S):
        name, inhalt = stueck.group(1), stueck.group(2)
        werte = re.findall(r'"((?:[^"\\]|\\.)*)"', inhalt)
        eintraege[name] = werte
    return eintraege


class TestWebTexte(unittest.TestCase):
    def setUp(self):
        self.tab = texte_js()

    def test_tabelle_gefunden(self):
        self.assertGreater(len(self.tab), 50, "Tabelle in texte.js nicht gelesen")

    def test_jede_meldung_zwei_sprachen(self):
        for name, werte in self.tab.items():
            self.assertEqual(len(werte), 2,
                             f"{name}: {len(werte)} Sprachen statt 2")
            for w in werte:
                self.assertTrue(w.strip(), f"{name}: leerer Text")

    def test_html_schluessel_vorhanden(self):
        html = (WEB / "index.html").read_text(encoding="utf-8")
        benutzt = set(re.findall(r'data-t(?:-title)?="(\w+)"', html))
        self.assertGreater(len(benutzt), 30)
        fehlt = sorted(benutzt - set(self.tab))
        self.assertEqual(fehlt, [], f"Schluessel fehlen in texte.js: {fehlt}")

    def test_app_schluessel_vorhanden(self):
        app = (WEB / "app.js").read_text(encoding="utf-8")
        benutzt = set(re.findall(r'\bt\("(\w+)"\)', app))
        self.assertGreater(len(benutzt), 20)
        fehlt = sorted(benutzt - set(self.tab))
        self.assertEqual(fehlt, [], f"Schluessel fehlen in texte.js: {fehlt}")

    def test_keine_deutschen_literale_mehr(self):
        """Stichprobe: typische deutsche Woerter duerfen nicht mehr
        fest im Quelltext der Oberflaeche stehen."""
        app = (WEB / "app.js").read_text(encoding="utf-8")
        code = "\n".join(z for z in app.splitlines() if not z.strip().startswith("//"))
        for wort in ("Geschwindigkeit", "Rückweg", "Warnungen", "Berührung erkannt",
                     "noch keine Daten", "Simulation\"", "unvollständig"):
            self.assertNotIn(wort, code, f"{wort!r} steht noch fest im Quelltext")


class TestMeldungenPython(unittest.TestCase):
    """messrechner/texte.py: beide Sprachen, gleiche Platzhalter."""

    def test_beide_sprachen_und_platzhalter(self):
        for name, paar in texte.MELDUNGEN.items():
            self.assertEqual(len(paar), 2, name)
            de, en = paar
            self.assertTrue(de.strip() and en.strip(), name)
            p_de = set(re.findall(r"\{(\w+)", de))
            p_en = set(re.findall(r"\{(\w+)", en))
            self.assertEqual(p_de, p_en,
                             f"{name}: Platzhalter unterschiedlich {p_de} / {p_en}")

    def test_formatierung_laeuft(self):
        """Jede Meldung muss sich mit Platzhaltern formatieren lassen."""
        for name, (de, _) in texte.MELDUNGEN.items():
            namen = set(re.findall(r"\{(\w+)", de))
            kw = {n: 1.0 for n in namen}
            paar = texte.beides(name, **kw)
            self.assertIn("de", paar)
            self.assertIn("en", paar)
            self.assertNotIn("{", paar["en"], f"{name}: Platzhalter nicht ersetzt")

    def test_unbekannter_schluessel_faellt_auf(self):
        paar = texte.beides("gibt_es_nicht")
        self.assertEqual(paar["de"], "gibt_es_nicht")


if __name__ == "__main__":
    unittest.main()

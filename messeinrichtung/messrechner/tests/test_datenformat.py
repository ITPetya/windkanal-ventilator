# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
import json
import pathlib
import tempfile
import unittest

from messrechner import datenformat


def beispielpunkt(alpha=0.0, zweig="auf", **rest):
    p = dict(alpha_soll_grad=alpha, alpha_ist_grad=alpha, zweig=zweig,
             cl=0.5, cd=0.02, cm_c4=-0.04, u_cl=0.004, u_cd=0.0004,
             u_cm=0.002, cl_unkorrigiert=0.53, cd_unkorrigiert=0.021,
             cm_unkorrigiert=-0.042, cd_waage=0.022, cd_nachlauf=0.02,
             cd_quelle="nachlauf", beruehrung=False, anschlag=False,
             roh=dict(zelle_y1_n=0.3, zelle_y2_n=0.3, zelle_x_n=0.01),
             flags=[], re=75000, q_pa=484.0, v_m_s=28.5)
    p.update(rest)
    return p


def beispielreihe():
    return datenformat.Messreihe(
        profil=dict(id="P0042", erzeuger="optimierer/0.3", eltern=["P0031"],
                    tiefe_mm=40.0, spannweite_mm=100.0),
        kanal=dict(variante="B", messstrecke_mm=[100, 100], aufbau_rev=1,
                   endspalt_mm=0.80, gehaeuse_dp_pa=-13.8),
        zustand=dict(re_soll=75000, re_ist=75040, v_m_s=28.4, q_pa=484.0,
                     rho_kg_m3=1.197, t_c=21.4, p_hpa=1008.2, rh_pct=41.0,
                     nu_m2_s=1.52e-5),
        kalibrierung=dict(waage=dict(datei="kal/waage.json",
                                     kennung="sha256:abc", alter_h=18.5)),
        korrekturen=dict(verfahren="Allen/Vincenti 2D", lambda_form=0.40,
                         sigma=0.0329, angewandt=True,
                         unkorrigiert_mitgeschrieben=True),
        software=dict(version="0.9.0-beta", simulation=True))


class TestSchreibenUndLesen(unittest.TestCase):
    def test_vollstaendige_reihe(self):
        m = beispielreihe()
        for a in (-4.0, 0.0, 4.0):
            m.punkt_hinzu(beispielpunkt(a))
        for a in (4.0, 0.0, -4.0):
            m.punkt_hinzu(beispielpunkt(a, "ab"))
        with tempfile.TemporaryDirectory() as tmp:
            ziel = m.schreibe(tmp)
            self.assertTrue((ziel / "messreihe.json").is_file())
            self.assertTrue((ziel / "punkte.csv").is_file())
            d = datenformat.lies(ziel)
            self.assertEqual(datenformat.pruefe(d), [])
            self.assertEqual(len(d["punkte"]), 6)
            kopf = (ziel / "punkte.csv").read_text().splitlines()
            self.assertEqual(kopf[0], "sep=;")
            self.assertEqual(kopf[1].split(";"), datenformat.CSV_SPALTEN)
            self.assertEqual(len(kopf), 8)

    def test_nachlaufdatei_wird_verlinkt(self):
        m = beispielreihe()
        p = beispielpunkt(2.0)
        p["_nachlauf"] = dict(y_mm=[-1.0, 0.0, 1.0], q_pa=[500.0, 400.0, 500.0],
                              q_inf_pa=500.0)
        m.punkt_hinzu(p)
        with tempfile.TemporaryDirectory() as tmp:
            ziel = m.schreibe(tmp)
            d = datenformat.lies(ziel)
            name = d["punkte"][0]["nachlauf_datei"]
            self.assertTrue((ziel / name).is_file())
            self.assertIn("y_mm;q_w_pa;q_inf_pa", (ziel / name).read_text())

    def test_dezimaltrenner_ist_punkt(self):
        m = beispielreihe()
        m.punkt_hinzu(beispielpunkt(1.5))
        with tempfile.TemporaryDirectory() as tmp:
            text = (m.schreibe(tmp) / "punkte.csv").read_text()
            self.assertIn("0.5000", text)
            self.assertNotIn("0,5000", text)


class TestRegeln(unittest.TestCase):
    def test_unvollstaendiger_punkt_wird_abgelehnt(self):
        m = beispielreihe()
        p = beispielpunkt()
        del p["u_cd"]
        with self.assertRaises(ValueError):
            m.punkt_hinzu(p)

    def test_pruefung_findet_fehlende_kalibrierkennung(self):
        m = beispielreihe()
        m.punkt_hinzu(beispielpunkt())
        m.daten["kalibrierung"]["waage"]["kennung"] = ""
        self.assertTrue(any("Kalibrierkennung" in x
                            for x in datenformat.pruefe(m.daten)))

    def test_pruefung_findet_fehlende_simulationskennzeichnung(self):
        m = beispielreihe()
        m.daten["software"].pop("simulation")
        self.assertTrue(any("simulation" in x
                            for x in datenformat.pruefe(m.daten)))

    def test_pruefung_findet_fehlenden_unkorrigierten_wert(self):
        m = beispielreihe()
        p = beispielpunkt()
        p["cl_unkorrigiert"] = None
        m.daten["punkte"].append(p)
        self.assertTrue(any("cl_unkorrigiert" in x
                            for x in datenformat.pruefe(m.daten)))

    def test_fremdes_schema_wird_abgelehnt(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "x"
            d.mkdir()
            (d / "messreihe.json").write_text(json.dumps({"schema": "fremd/9"}))
            with self.assertRaises(ValueError):
                datenformat.lies(d)

    def test_beruehrter_punkt_bleibt_erhalten(self):
        m = beispielreihe()
        m.punkt_hinzu(beispielpunkt(6.0, beruehrung=True))
        with tempfile.TemporaryDirectory() as tmp:
            text = (m.schreibe(tmp) / "punkte.csv").read_text()
        self.assertIn(";ja;", text)


if __name__ == "__main__":
    unittest.main()

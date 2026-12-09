"""Quelle der Messwerte: Simulation heute, Hardware ab Etappe M2.

Die Oberfläche und die Ablaufsteuerung sprechen nur mit dieser
Schnittstelle. Dadurch ist der Simulationsbetrieb kein Sonderweg,
sondern dieselbe Kette mit einer anderen Quelle.

Schnittstelle:

    alpha_fahren(grad)      Anstellwinkel stellen (blockiert, bis erreicht)
    traverse_fahren(y_mm)   Sonde stellen
    lies()                  ein Satz Rohwerte
    nullpunkt(dauer_s)      Nullpunkt mitteln und merken
    status()                Fensterschalter, Berührung, Anschlag, Gehäusedruck
    schritt(dt_s, thr_pct)  Zeit weiterlaufen lassen (nur Simulation)
"""

import math
import statistics

from . import auswertung, simulation


class Messknoten:
    def alpha_fahren(self, grad):
        raise NotImplementedError

    def traverse_fahren(self, y_mm):
        raise NotImplementedError

    def lies(self):
        raise NotImplementedError

    def status(self):
        raise NotImplementedError


class SimMessknoten(Messknoten):
    """Messknoten aus dem Modellkanal (`simulation.py`)."""

    def __init__(self, modell=None, kanal=None, waage=None, geo=None):
        self.geo = geo or auswertung.Geometrie()
        self.kanal = kanal or simulation.Kanal()
        self.modell = modell or simulation.Modell(geo=self.geo)
        self.waage = waage or simulation.Waage()
        self.alpha = 0.0
        self.alpha_ist = 0.0
        self.y_traverse = 0.0
        self.fenster_offen = False
        self.beruehrung = False
        self.anschlag = False
        self.gehaeuse_dp_pa = -13.8
        self.geber_streuung_grad = 0.01

    # -------------------------------------------------------------- Stellen
    def alpha_fahren(self, grad):
        self.alpha = grad
        # Winkelgeber: Auflösung 0,09 Grad je Vollschritt, Streuung dazu
        self.alpha_ist = grad + self.waage.r.gauss(0.0, self.geber_streuung_grad)
        return self.alpha_ist

    def traverse_fahren(self, y_mm):
        self.y_traverse = y_mm
        return y_mm

    def schritt(self, dt_s, thr_pct):
        self.kanal.schritt(dt_s, thr_pct)

    # --------------------------------------------------------------- Messen
    def lies(self, mit_nachlauf=False, dt_s=0.1):
        s = simulation.rohwerte(self.modell, self.kanal, self.waage,
                                self.alpha_ist, dt_s, mit_nachlauf)
        s["alpha_ist_grad"] = self.alpha_ist
        s["t_c"] = self.kanal.t_c
        s["p_hpa"] = self.kanal.p_hpa
        s["rh_pct"] = self.kanal.rh_pct
        s["gehaeuse_dp_pa"] = self.gehaeuse_dp_pa
        return s

    def mitteln(self, dauer_s, takt_hz=10.0, dt_s=None):
        """Über die Mittelungszeit messen: Mittelwert und Streuung."""
        n = max(1, int(dauer_s * takt_hz))
        dt = dt_s if dt_s is not None else 1.0 / takt_hz
        zellen = [[], [], []]
        q = []
        alphas = []
        for _ in range(n):
            s = self.lies(dt_s=dt)
            for i in range(3):
                zellen[i].append(s["zellen_n"][i])
            q.append(s["q_pa"])
            alphas.append(s["alpha_ist_grad"])
        mittel = tuple(statistics.fmean(z) for z in zellen)
        streu = tuple(statistics.pstdev(z) if len(z) > 1 else 0.0 for z in zellen)
        return dict(zellen_n=mittel, zellen_streuung_n=streu,
                    q_pa=statistics.fmean(q),
                    q_streuung_pa=statistics.pstdev(q) if len(q) > 1 else 0.0,
                    alpha_ist_grad=statistics.fmean(alphas),
                    alpha_streuung_grad=(statistics.pstdev(alphas)
                                         if len(alphas) > 1 else 0.0),
                    n=n)

    def nullpunkt(self, dauer_s=3.0):
        """Nullpunkt bei stehendem Ventilator mitteln."""
        alt_v = self.kanal.v
        self.kanal.v = 0.0
        m = self.mitteln(dauer_s)
        self.kanal.v = alt_v
        return m["zellen_n"]

    def traverse_profil(self, punkte=41, bereich_mm=45.0, dt_s=0.05):
        """Nachlauf abfahren: Totaldruck über y."""
        s = self.lies(mit_nachlauf=True, dt_s=dt_s)
        y_soll = [(-bereich_mm + 2 * bereich_mm * i / (punkte - 1))
                  for i in range(punkte)]
        y_roh, q_roh = s["nachlauf"]["y_mm"], s["nachlauf"]["q_pa"]
        q = []
        for y in y_soll:
            # lineare Interpolation auf das Raster der Traverse
            if y <= y_roh[0]:
                q.append(q_roh[0])
            elif y >= y_roh[-1]:
                q.append(q_roh[-1])
            else:
                for i in range(len(y_roh) - 1):
                    if y_roh[i] <= y <= y_roh[i + 1]:
                        t = (y - y_roh[i]) / (y_roh[i + 1] - y_roh[i])
                        q.append((1 - t) * q_roh[i] + t * q_roh[i + 1])
                        break
        self.y_traverse = y_soll[-1]
        return y_soll, q, s["q_pa"]

    def status(self):
        return dict(fenster_offen=self.fenster_offen,
                    beruehrung=self.beruehrung, anschlag=self.anschlag,
                    gehaeuse_dp_pa=self.gehaeuse_dp_pa,
                    alpha_ist_grad=self.alpha_ist,
                    y_traverse_mm=self.y_traverse,
                    simulation=True)


class HardwareMessknoten(Messknoten):
    """Platzhalter für Etappe M2 (ESP32 über USB oder WLAN).

    Absichtlich leer: Die Schnittstelle steht, die Umsetzung gehört in
    M2 zusammen mit der Firmware und dem Elektroschema. Wer sie
    schreibt, muss nur die sechs Methoden oben füllen; Ablauf,
    Auswertung und Oberfläche bleiben unverändert.
    """

    def __init__(self, adresse):
        self.adresse = adresse

    def _fehlt(self, *a, **k):
        raise NotImplementedError(
            "Hardware-Messknoten kommt in Etappe M2. Bis dahin "
            "Simulationsbetrieb benutzen (konfig.simulation = true).")

    alpha_fahren = traverse_fahren = lies = status = _fehlt

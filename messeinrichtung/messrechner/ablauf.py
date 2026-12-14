# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Ablaufsteuerung einer Messreihe (Konzept 10.2 und 10.5).

Der Ablauf ist die Kette aus dem Tab "Ablauf" der Oberfläche:

    Nullpunkt -> Anfahren -> Winkel anfahren -> Einschwingen ->
    Mitteln -> Traversieren -> naechster Winkel -> ... ->
    Herunterfahren -> Nullpunkt

Dazu kommen die Regeln aus 10.2:

- Geschwindigkeit wird **im Messrechner** geregelt, Istwert ist die
  gemessene Reynoldszahl, Stellgröße die Gasvorgabe. Langsamer
  PI-Regler, 2 Hz, Stellgrößenänderung begrenzt. Erreicht er die
  Reynoldszahl nicht, wird der Punkt gekennzeichnet und die Polare
  abgebrochen, statt stillschweigend bei kleinerer Reynoldszahl
  weiterzumessen.
- Polare als **Hin- und Rückweg**, beide Zweige vollständig; die
  Traverse auf dem Hinweg an allen, auf dem Rückweg an sieben Winkeln.
- Abbruch bei Störung, Sperrbereich, Staudruck außerhalb des
  Fensters, Kraft über 80 % des Messbereichs, Berührung oder
  Anschlag, Gehäusedruck außerhalb -5 bis -50 Pa, unplausiblem
  Winkelgeber, offenem Fensterschalter. Abbruch heißt: stop, disable,
  Messreihe als unvollständig kennzeichnen.
- Das Lebenszeichen läuft in einem eigenen Thread und ist von diesem
  Ablauf unabhängig.

Die Zeit läuft über `Takt`. Im Zeitraffer (`raffer = 0`) rechnet
derselbe Ablauf ohne echtes Warten durch; nur so sind Tests möglich.
"""

import time
import traceback

from . import auswertung, datenformat, korrektur, texte


class Takt:
    def __init__(self, raffer=1.0):
        self.raffer = raffer
        self.sim_zeit = 0.0

    def schlafe(self, s):
        self.sim_zeit += s
        if self.raffer > 0:
            time.sleep(s * self.raffer)

    def jetzt(self):
        return self.sim_zeit


class Abbruch(RuntimeError):
    """Abbruch mit zweisprachiger Begruendung.

    `str(e)` gibt den deutschen Text (so bleiben Protokoll und Tests
    lesbar), `e.texte` beide Sprachen fuer die Oberflaeche.
    """

    def __init__(self, schluessel, **kw):
        self.schluessel = schluessel
        self.texte = texte.beides(schluessel, **kw)
        super().__init__(self.texte["de"])


class Regler:
    """PI-Regler auf konstante Reynoldszahl, in Stellungsform.

    Geschrieben als Geschwindigkeitsform (der Regler rechnet die
    Änderung der Gasvorgabe, nicht die Vorgabe selbst):

        d_gas = kp * (e - e_vorher) + ki * e * dt

    Das ist für einen Stellantrieb mit Rampe die natürliche Form und
    wickelt sich nicht auf. Zusätzlich: die Änderung je Takt ist auf
    `delta_max_pct` begrenzt, und solange die Stellgröße an einer
    Grenze steht, wird der Integralanteil nicht weitergeführt
    (Anti-Windup). Die Gasgrenze der Firmware bleibt unberührt, der
    Regler stellt nie mehr als `thr_limit`.
    """

    def __init__(self, k):
        self.k = k
        self.gas = 0.0
        self.re_ist = 0.0
        self.e_vorher = None

    def schritt(self, re_ist, dt, gas_max):
        self.re_ist = re_ist
        e = self.k.re_soll - re_ist
        if self.e_vorher is None:
            self.e_vorher = e
        d_p = self.k.kp * (e - self.e_vorher)
        d_i = self.k.ki * e * dt
        gas_roh = self.gas + d_p + d_i
        if (gas_roh > gas_max and e > 0) or (gas_roh < self.k.gas_min_pct and e < 0):
            gas_roh = self.gas + d_p          # Anti-Windup
        delta = max(-self.k.delta_max_pct,
                    min(self.k.delta_max_pct, gas_roh - self.gas))
        self.gas = max(self.k.gas_min_pct, min(gas_max, self.gas + delta))
        self.e_vorher = e
        return self.gas

    def im_fenster(self):
        return abs(self.re_ist - self.k.re_soll) <= \
            self.k.toleranz_rel * self.k.re_soll


class Ablaufsteuerung:
    def __init__(self, konfig, ventilator, knoten, profil, kalibrierung=None,
                 geo=None, beobachter=None, takt=None):
        self.k = konfig
        self.vent = ventilator
        self.knoten = knoten
        self.profil = profil
        self.kal = kalibrierung or auswertung.Kalibrierung()
        self.geo = geo or auswertung.Geometrie()
        self.u = auswertung.Unsicherheiten()
        self.beobachter = beobachter or (lambda z: None)
        self.takt = takt or Takt()
        self.regler = Regler(konfig.regler)
        self.abbruch_gewuenscht = False
        self.zustand = dict(phase="bereit", alpha=None, zweig=None,
                            fortschritt=0.0, rest_s=None, meldung="",
                            re_ist=0.0, re_soll=konfig.regler.re_soll,
                            q_pa=0.0, v_m_s=0.0, gas_pct=0.0,
                            punkte=0, warnungen=[], fehler=None,
                            laeuft=False, simulation=konfig.simulation)
        self.messreihe = None
        self._alphas = []

    # ------------------------------------------------------------- Hilfen
    def _melde(self, phase=None, schluessel=None, _texte=None, **rest):
        """Zustand melden. `schluessel` ist ein Eintrag aus `texte`.

        Der Zustand traegt die Meldung in beiden Sprachen: `meldung`
        (deutsch, auch fuer Protokoll und Tests) und `meldung_texte`
        mit `de` und `en` fuer die Oberflaeche.
        """
        if phase:
            self.zustand["phase"] = phase
        paar = _texte
        if paar is None and schluessel is not None:
            kw = {k: rest.pop(k) for k in list(rest) if k.startswith("t_")}
            paar = texte.beides(schluessel, **{k[2:]: v for k, v in kw.items()})
        if paar is not None:
            self.zustand["meldung"] = paar["de"]
            self.zustand["meldung_texte"] = paar
        self.zustand.update(rest)
        self.beobachter(dict(self.zustand))

    def _warne(self, schluessel, **kw):
        """Warnung anhaengen, zweisprachig, ohne Doppelung."""
        paar = kw.pop("_texte", None) or texte.beides(schluessel, **kw)
        if paar["de"] not in [w["de"] for w in self.zustand["warnungen"]]:
            self.zustand["warnungen"].append(paar)
        if self.messreihe:
            self.messreihe.warnung(paar["de"])

    def _pruefe_grenzen(self, q_pa=None):
        g = self.k.grenzen
        s = self.knoten.status()
        if self.abbruch_gewuenscht:
            raise Abbruch("abbruch_bediener")
        if s.get("beruehrung"):
            raise Abbruch("abbruch_beruehrung")
        if s.get("anschlag"):
            raise Abbruch("abbruch_anschlag")
        if g.fenster_offen_verbietet_start and s.get("fenster_offen"):
            raise Abbruch("abbruch_fenster")
        dp = s.get("gehaeuse_dp_pa")
        if dp is not None and not (g.gehaeuse_dp_min_pa <= dp <= g.gehaeuse_dp_max_pa):
            raise Abbruch("abbruch_gehaeusedruck", dp=dp,
                          min=g.gehaeuse_dp_min_pa, max=g.gehaeuse_dp_max_pa)
        if q_pa is not None and q_pa > g.q_max_pa:
            raise Abbruch("abbruch_staudruck", q=q_pa)
        if self.vent is not None:
            m = self.vent.messwerte()
            if m.get("fault", "none") not in ("none", None):
                raise Abbruch("abbruch_ventilator", fault=m['fault'])

    def _regeln(self, dt):
        """Einen Reglertakt rechnen und den Kanal weiterlaufen lassen."""
        s = self.knoten.lies(dt_s=dt)
        q = s["q_pa"]
        rho, nu = auswertung.luft(s["t_c"], s["p_hpa"], s["rh_pct"])
        v = auswertung.geschwindigkeit(q, rho)
        re = auswertung.reynolds(v, self.geo.tiefe_mm, nu)
        gas_max = 71.6
        if self.vent is not None:
            gas_max = float(self.vent.status().get("thr_limit", 71.6))
        gas = self.regler.schritt(re, dt, gas_max)
        if self.vent is not None:
            self.vent.gas(gas)
        if hasattr(self.knoten, "schritt"):
            self.knoten.schritt(dt, gas)
        self.zustand.update(re_ist=re, q_pa=q, v_m_s=v, gas_pct=gas)
        return re, q, v, rho, nu

    def _warte(self, dauer_s, phase, schluessel=None, **kw):
        dt = 1.0 / self.k.regler.takt_hz
        n = max(1, int(round(dauer_s / dt)))
        for i in range(n):
            self._regeln(dt)
            self._pruefe_grenzen(self.zustand["q_pa"])
            self._melde(phase, schluessel, rest_s=round((n - i - 1) * dt, 1),
                        **kw)
            self.takt.schlafe(dt)

    def _einregeln(self):
        """Warten, bis die Reynoldszahl im Fenster ist. Gibt True/False."""
        dt = 1.0 / self.k.regler.takt_hz
        t = 0.0
        stabil = 0.0
        while t < self.k.regler.geduld_s:
            self._regeln(dt)
            self._pruefe_grenzen(self.zustand["q_pa"])
            stabil = stabil + dt if self.regler.im_fenster() else 0.0
            self._melde("einschwingen", "meld_einschwingen",
                        t_ist=self.zustand["re_ist"],
                        t_soll=self.k.regler.re_soll,
                        rest_s=round(max(0.0, self.k.regler.einschwingen_s - stabil), 1))
            self.takt.schlafe(dt)
            t += dt
            if stabil >= self.k.regler.einschwingen_s:
                return True
        return False

    # -------------------------------------------------------------- Ablauf
    def winkelliste(self):
        a = self.k.ablauf
        n = int(round((a.alpha_bis - a.alpha_von) / a.alpha_schritt))
        auf = [round(a.alpha_von + i * a.alpha_schritt, 3) for i in range(n + 1)]
        if not a.beide_zweige:
            return [(x, "auf") for x in auf]
        return [(x, "auf") for x in auf] + [(x, "ab") for x in reversed(auf)]

    def lauf(self, wurzel=None):
        self._alphas = self.winkelliste()
        self.zustand.update(laeuft=True, fehler=None, punkte=0,
                            warnungen=[], phase="start")
        unvollstaendig = False
        try:
            self._lauf_inhalt()
        except Abbruch as e:
            unvollstaendig = True
            self.zustand["fehler"] = str(e)
            self.zustand["fehler_texte"] = e.texte
            self._warne("warn_abgebrochen", grund=e.texte["de"],
                        _texte=dict(de=texte.text("warn_abgebrochen", "de",
                                                  grund=e.texte["de"]),
                                    en=texte.text("warn_abgebrochen", "en",
                                                  grund=e.texte["en"])))
            self._melde("abgebrochen", _texte=e.texte)
        except Exception as e:                      # unerwartet
            unvollstaendig = True
            self.zustand["fehler"] = f"{type(e).__name__}: {e}"
            spur = traceback.format_exc(limit=2)
            self.zustand["fehler_texte"] = texte.beides("warn_unerwartet", spur=spur)
            self._warne("warn_unerwartet", spur=spur)
            self._melde("abgebrochen",
                        _texte=texte.beides("warn_unerwartet",
                                            spur=self.zustand["fehler"]))
        finally:
            self._herunterfahren(unvollstaendig)
            self.zustand["laeuft"] = False
        ziel = None
        if self.messreihe is not None:
            if unvollstaendig:
                self.messreihe.daten["unvollstaendig"] = True
            ziel = self.messreihe.schreibe(wurzel or self.k.datenverzeichnis)
            self._melde("fertig" if not unvollstaendig else "abgebrochen",
                        "meld_geschrieben", t_ziel=ziel)
        return ziel

    def _lauf_inhalt(self):
        a = self.k.ablauf
        # 1. Nullpunkt vor der Reihe
        self._melde("nullpunkt_vor", "meld_nullpunkt_vor")
        self._pruefe_grenzen()
        null_vor = self.knoten.nullpunkt(a.nullpunkt_s)
        self.kal.nullpunkt = null_vor

        # 2. Anfahren
        if self.vent is not None:
            self.vent.freigeben()
            self.vent.starten()
        self._melde("anfahren", "meld_anfahren")
        self.regler.gas = max(self.k.regler.gas_min_pct, 20.0)
        if not self._einregeln():
            raise Abbruch("abbruch_re_unerreichbar")

        # Zustand des Kanals festhalten
        s = self.knoten.lies(dt_s=0.0)
        rho, nu = auswertung.luft(s["t_c"], s["p_hpa"], s["rh_pct"])
        v = auswertung.geschwindigkeit(s["q_pa"], rho)
        sim = bool(self.k.simulation or
                   (self.vent is not None and self.vent.messwerte().get("simulate")))
        self.messreihe = datenformat.Messreihe(
            profil=self.profil,
            kanal=dict(variante="B", messstrecke_mm=[self.geo.kanalhoehe_mm,
                                                     self.geo.spannweite_mm],
                       aufbau_rev=1, endspalt_mm=0.80,
                       gehaeuse_dp_pa=s.get("gehaeuse_dp_pa")),
            zustand=dict(re_soll=self.k.regler.re_soll,
                         re_ist=auswertung.reynolds(v, self.geo.tiefe_mm, nu),
                         v_m_s=v, q_pa=s["q_pa"], rho_kg_m3=rho,
                         t_c=s["t_c"], p_hpa=s["p_hpa"], rh_pct=s["rh_pct"],
                         nu_m2_s=nu),
            kalibrierung=dict(waage=dict(datei=self.kal.datei,
                                         kennung=self.kal.kennung,
                                         alter_h=self.kal.alter_h),
                              nullpunkt_vor=list(null_vor)),
            korrekturen=dict(verfahren="Allen/Vincenti 2D (Barlow/Rae/Pope 10.4)",
                             lambda_form=self.geo.lam_form,
                             sigma=korrektur.sigma_von(self.geo.tiefe_mm,
                                                       self.geo.kanalhoehe_mm),
                             angewandt=True, unkorrigiert_mitgeschrieben=True),
            software=dict(version=__import__("messrechner").__version__,
                          simulation=sim))

        # 3. Winkel abfahren
        gesamt = len(self._alphas)
        for i, (alpha, zweig) in enumerate(self._alphas):
            self._melde("winkel", "meld_winkel", t_alpha=alpha, t_zweig=zweig,
                        alpha=alpha, zweig=zweig,
                        fortschritt=round(i / gesamt, 3))
            alpha_ist = self.knoten.alpha_fahren(alpha)
            if abs(alpha_ist - alpha) > self.k.grenzen.alpha_abweichung_grad:
                raise Abbruch("abbruch_winkelgeber", ist=alpha_ist, soll=alpha)
            self._warte(2.0, "winkel", "meld_winkel", t_alpha=alpha, t_zweig=zweig)
            if not self._einregeln():
                self._warne("warn_re_nicht_erreicht", alpha=alpha)
                raise Abbruch("abbruch_re_nicht_gehalten")

            # Mitteln
            self._melde("mitteln", "meld_mitteln", t_sekunden=a.mittelungszeit_s)
            m = self.knoten.mitteln(a.mittelungszeit_s,
                                    dt_s=1.0 / self.k.regler.takt_hz)
            self.takt.schlafe(a.mittelungszeit_s)
            self._pruefe_grenzen(m["q_pa"])

            # Traversieren
            nachlauf = None
            cd_nachlauf = None
            fahren = (zweig == "auf" and a.traverse_hinweg_alle) or \
                     (zweig == "ab" and alpha in a.traverse_rueckweg_alphas)
            if fahren:
                self._melde("traversieren", "meld_traversieren")
                y, qw, q_inf = self.knoten.traverse_profil(
                    a.traverse_punkte, a.traverse_bereich_mm)
                self.takt.schlafe(a.traverse_punkte * 0.3)
                cd_nachlauf = korrektur.cd_aus_nachlauf(y, qw, q_inf,
                                                        self.geo.tiefe_mm)
                nachlauf = dict(y_mm=y, q_pa=qw, q_inf_pa=q_inf)

            p = auswertung.punkt(m["zellen_n"], m["q_pa"], alpha, self.kal,
                                 self.geo, self.u, cd_nachlauf,
                                 m["alpha_ist_grad"])
            st = self.knoten.status()
            rho, nu = auswertung.luft(s["t_c"], s["p_hpa"], s["rh_pct"])
            v = auswertung.geschwindigkeit(m["q_pa"], rho)
            p.update(zweig=zweig,
                     alpha_streuung_grad=m["alpha_streuung_grad"],
                     mittelungszeit_s=a.mittelungszeit_s,
                     streuung_cl=m["zellen_streuung_n"][0],
                     beruehrung=bool(st.get("beruehrung")),
                     anschlag=bool(st.get("anschlag")),
                     q_pa=m["q_pa"], v_m_s=v,
                     re=auswertung.reynolds(v, self.geo.tiefe_mm, nu),
                     flags=[])
            if not self.regler.im_fenster():
                p["flags"].append("re_ausserhalb")
            if nachlauf:
                p["_nachlauf"] = nachlauf
            self.messreihe.punkt_hinzu(p)
            self.zustand["punkte"] = len(self.messreihe.daten["punkte"])
            self._melde("naechster", "meld_naechster",
                        t_nummer=self.zustand["punkte"],
                        fortschritt=round((i + 1) / gesamt, 3))

    def _herunterfahren(self, unvollstaendig):
        try:
            if self.vent is not None:
                self.vent.stopp()
                self.vent.sperren()
        except Exception as e:                       # Verbindung weg
            self._warne("warn_herunterfahren", fehler=e)
        self._melde("herunterfahren", "meld_herunterfahren")
        try:
            if hasattr(self.knoten, "schritt"):
                for _ in range(10):
                    self.knoten.schritt(0.5, 0.0)
                    self.takt.schlafe(0.5)
            null_nach = self.knoten.nullpunkt(self.k.ablauf.nullpunkt_s)
            if self.messreihe is not None:
                self.messreihe.daten["kalibrierung"]["nullpunkt_nach"] = list(null_nach)
                drift = max(abs(a - b) for a, b in
                            zip(null_nach, self.messreihe.daten["kalibrierung"]
                                ["nullpunkt_vor"]))
                self.messreihe.daten["kalibrierung"]["nullpunkt_drift_n"] = drift
                if drift > 0.005:
                    self._warne("warn_nullpunktdrift", drift=drift * 1000,
                                grenze=5.0)
        except Exception as e:
            self._warne("warn_nullpunkt_nach", fehler=e)
        self._melde("nullpunkt_nach", "meld_nullpunkt_nach")

    def abbrechen(self):
        self.abbruch_gewuenscht = True

# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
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

import json
import math
import os
import select
import statistics
import time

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


# ---------------------------------------------------------------------------
# Hardware (Etappe M2): ESP32 am USB-Kabel, JSON-Zeilen
# ---------------------------------------------------------------------------
# Die Flaggen des Knotens. Diese Werte **muessen** mit
# firmware/lib/kern/Sicherheit.h uebereinstimmen; `test_messknoten.py`
# liest die Header-Datei und vergleicht, damit die beiden Seiten nicht
# auseinanderlaufen.
FLAGGE = dict(
    beruehrung_scheibe=1 << 0,
    beruehrung_sonde=1 << 1,
    zelle_warnung=1 << 2,
    zelle_ueberlast=1 << 3,
    fenster_offen=1 << 4,
    geber_unplausibel=1 << 5,
    geber_still=1 << 6,
    referenz_fehlt=1 << 7,
    endlage_alpha=1 << 8,
    endlage_traverse=1 << 9,
    druck_fehlt=1 << 10,
    umwelt_fehlt=1 << 11,
)


class KnotenFehler(RuntimeError):
    pass


class SerielleLeitung:
    """Zeilenweise Verbindung zu einem Gerät an einer seriellen
    Schnittstelle, nur mit der Standardbibliothek (os, termios, select).

    Warum nicht pyserial: der Messrechner soll ohne pip install laufen
    (Entscheidung E9). termios und select reichen für eine Leitung, die
    nur Zeilen überträgt; die 40 Zeilen hier sind der Preis dafür, dass
    nichts nachinstalliert werden muss.
    """

    def __init__(self, geraet, baud=921600, zeitlimit_s=2.0):
        import termios
        self.geraet = geraet
        self.zeitlimit_s = zeitlimit_s
        self.fd = os.open(geraet, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            einst = termios.tcgetattr(self.fd)
        except termios.error as e:                   # z. B. eine Datei
            raise KnotenFehler(f"{geraet} ist keine serielle Schnittstelle: {e}")
        iflag, oflag, cflag, lflag, ispeed, ospeed, cc = einst
        # roh: keine Zeichenumwandlung, kein Echo, keine Steuerzeichen
        iflag &= ~(termios.IXON | termios.IXOFF | termios.ICRNL |
                   termios.INLCR | termios.IGNCR | termios.BRKINT |
                   termios.ISTRIP | termios.INPCK | termios.PARMRK)
        oflag &= ~termios.OPOST
        lflag &= ~(termios.ECHO | termios.ECHONL | termios.ICANON |
                   termios.ISIG | termios.IEXTEN)
        cflag &= ~(termios.PARENB | termios.CSTOPB | termios.CSIZE |
                   termios.CRTSCTS)
        cflag |= termios.CS8 | termios.CREAD | termios.CLOCAL
        name = f"B{int(baud)}"
        tempo = getattr(termios, name, None)
        if tempo is None:
            raise KnotenFehler(f"Baudrate {baud} kennt das System nicht")
        termios.tcsetattr(self.fd, termios.TCSANOW,
                          [iflag, oflag, cflag, lflag, tempo, tempo, cc])
        self._rest = b""

    def schreibe(self, zeile):
        daten = (zeile.rstrip("\n") + "\n").encode()
        geschrieben = 0
        while geschrieben < len(daten):
            select.select([], [self.fd], [], self.zeitlimit_s)
            geschrieben += os.write(self.fd, daten[geschrieben:])

    def lies_zeile(self, zeitlimit_s=None):
        """Eine Zeile oder None, wenn die Zeit abläuft."""
        grenze = time.monotonic() + (zeitlimit_s
                                     if zeitlimit_s is not None
                                     else self.zeitlimit_s)
        while True:
            if b"\n" in self._rest:
                zeile, self._rest = self._rest.split(b"\n", 1)
                text = zeile.decode("utf-8", "replace").strip()
                if text:
                    return text
                continue
            rest_s = grenze - time.monotonic()
            if rest_s <= 0:
                return None
            bereit, _, _ = select.select([self.fd], [], [], min(rest_s, 0.2))
            if not bereit:
                continue
            try:
                neu = os.read(self.fd, 4096)
            except BlockingIOError:
                continue
            except OSError:
                return None
            if neu:
                self._rest += neu

    def leeren(self):
        self._rest = b""
        while True:
            bereit, _, _ = select.select([self.fd], [], [], 0.0)
            if not bereit:
                return
            try:
                if not os.read(self.fd, 4096):
                    return
            except (BlockingIOError, OSError):
                return

    def schliessen(self):
        try:
            os.close(self.fd)
        except OSError:
            pass


class HardwareMessknoten(Messknoten):
    """Messknoten aus Etappe M2: ESP32 am USB-Kabel.

    Protokoll und Begründung: `firmware/README.md`, Abschnitt 3.
    Der Knoten liefert Rohwerte; umgerechnet wird hier, mit der
    Kalibrierung des Messrechners. Damit lässt sich eine Messreihe
    nachträglich mit einer besseren Kalibrierung neu auswerten, und
    genau das ist der Grund für die Teilung (Konzept 10.4).
    """

    def __init__(self, adresse, baud=921600, zeitlimit_s=2.0,
                 n_je_zaehler=(1.0, 1.0, 1.0), geo=None, leitung=None):
        self.adresse = adresse
        self.geo = geo or auswertung.Geometrie()
        self.n_je_zaehler = tuple(n_je_zaehler)
        self.leitung = leitung or SerielleLeitung(adresse, baud, zeitlimit_s)
        self._nr = 0
        self.letzter = None          # letzter Datensatz des Knotens
        self.hallo = None            # Antwort auf "hallo"
        self.alpha_ist = 0.0
        self.y_traverse = 0.0

    # ------------------------------------------------------------ Grundlagen
    def befehl(self, c, zeitlimit_s=3.0, **felder):
        """Befehl senden und auf die Antwort mit derselben Nummer warten.

        Datensätze, die währenddessen von selbst kommen, gehen nicht
        verloren: sie werden in `self.letzter` gemerkt.
        """
        self._nr += 1
        nr = self._nr
        teile = [f'"c":"{c}"', f'"i":{nr}']
        for name, wert in felder.items():
            if isinstance(wert, bool):
                teile.append(f'"{name}":{"true" if wert else "false"}')
            elif isinstance(wert, (int, float)):
                teile.append(f'"{name}":{wert!r}')
            else:
                teile.append(f'"{name}":"{wert}"')
        self.leitung.schreibe("{" + ",".join(teile) + "}")
        grenze = time.monotonic() + zeitlimit_s
        while time.monotonic() < grenze:
            zeile = self.leitung.lies_zeile(grenze - time.monotonic())
            if zeile is None:
                break
            try:
                antwort = json.loads(zeile)
            except json.JSONDecodeError:
                continue            # Bootmeldung oder Zeilenrest
            if antwort.get("t") == "m":
                self.letzter = antwort
            if antwort.get("i") != nr:
                continue
            if antwort.get("t") == "fehler":
                raise KnotenFehler(f"{c}: {antwort.get('grund', 'ohne Grund')}")
            return antwort
        raise KnotenFehler(f"{c}: keine Antwort vom Messknoten")

    def anmelden(self):
        self.leitung.leeren()
        self.hallo = self.befehl("hallo")
        for i, k in enumerate(self.n_je_zaehler, start=1):
            self.befehl("kennlinie", zelle=i, n_je_zaehler=float(k))
        return self.hallo

    def kennlinien_setzen(self, n_je_zaehler):
        self.n_je_zaehler = tuple(n_je_zaehler)
        for i, k in enumerate(self.n_je_zaehler, start=1):
            self.befehl("kennlinie", zelle=i, n_je_zaehler=float(k))

    # ---------------------------------------------------------------- Lesen
    def _satz(self, s):
        """Datensatz des Knotens in die Form von SimMessknoten.lies()."""
        self.letzter = s
        roh = s.get("roh", [0, 0, 0])
        zellen = tuple(r * k for r, k in zip(roh, self.n_je_zaehler))
        q = s.get("q", [0.0, 0.0, 0.0])
        self.alpha_ist = s.get("alpha", 0.0)
        self.y_traverse = s.get("y", 0.0)
        flaggen = int(s.get("flags", 0))
        return dict(zellen_n=zellen, zellen_roh=tuple(roh), q_pa=q[0],
                    q_nachlauf_pa=q[1] if len(q) > 1 else None,
                    gehaeuse_dp_pa=q[2] if len(q) > 2 else None,
                    alpha_ist_grad=self.alpha_ist, y_traverse_mm=self.y_traverse,
                    t_c=s.get("t"), p_hpa=s.get("p"), rh_pct=s.get("rh"),
                    flaggen=flaggen, ungueltig=bool(s.get("ungueltig")),
                    faehrt=bool(s.get("faehrt")), ms=s.get("ms"))

    def lies(self, mit_nachlauf=False, dt_s=None):
        return self._satz(self.befehl("lies"))

    def schritt(self, dt_s, thr_pct):
        """Die Hardware braucht keine Zeitsteuerung: die Zeit läuft von
        selbst. Die Methode bleibt, damit Ablaufsteuerung und Oberfläche
        beide Quellen gleich behandeln können."""
        return None

    def mitteln(self, dauer_s, takt_hz=10.0, dt_s=None):
        """Mittelung im Knoten: dort laufen 80 Werte/s je Zelle auf,
        hier kämen nur 10 an. Der Knoten liefert Mittelwert und
        Streuung in Zählern, umgerechnet wird hier."""
        s = self.befehl("mitteln", zeitlimit_s=dauer_s + 5.0, s=float(dauer_s))
        grenze = time.monotonic() + dauer_s + 5.0
        while time.monotonic() < grenze:
            zeile = self.leitung.lies_zeile(grenze - time.monotonic())
            if zeile is None:
                break
            try:
                satz = json.loads(zeile)
            except json.JSONDecodeError:
                continue
            if satz.get("t") == "m" and satz.get("mn"):
                w = self._satz(satz)
                mittel = satz.get("mittel", [0.0, 0.0, 0.0])
                streu = satz.get("streu", [0.0, 0.0, 0.0])
                return dict(
                    zellen_n=tuple(m * k for m, k in
                                   zip(mittel, self.n_je_zaehler)),
                    zellen_streuung_n=tuple(st * k for st, k in
                                            zip(streu, self.n_je_zaehler)),
                    q_pa=w["q_pa"], q_streuung_pa=0.0,
                    alpha_ist_grad=w["alpha_ist_grad"],
                    alpha_streuung_grad=0.0, n=int(satz["mn"]))
        raise KnotenFehler("Mittelung: kein Ergebnis vom Messknoten")

    def nullpunkt(self, dauer_s=3.0):
        self.befehl("null", zeitlimit_s=dauer_s + 5.0, s=float(dauer_s))
        grenze = time.monotonic() + dauer_s + 5.0
        while time.monotonic() < grenze:
            zeile = self.leitung.lies_zeile(grenze - time.monotonic())
            if zeile is None:
                break
            try:
                satz = json.loads(zeile)
            except json.JSONDecodeError:
                continue
            if satz.get("t") == "null":
                mittel = satz.get("mittel", [0.0, 0.0, 0.0])
                return tuple(m * k for m, k in zip(mittel, self.n_je_zaehler))
        raise KnotenFehler("Nullpunkt: kein Ergebnis vom Messknoten")

    # --------------------------------------------------------------- Stellen
    def _warte_auf_stillstand(self, zeitlimit_s=20.0):
        grenze = time.monotonic() + zeitlimit_s
        while time.monotonic() < grenze:
            s = self.lies()
            if not s["faehrt"]:
                return s
            time.sleep(0.05)
        raise KnotenFehler("Achse kommt nicht zum Stillstand")

    def alpha_fahren(self, grad):
        self.befehl("alpha", grad=float(grad))
        s = self._warte_auf_stillstand()
        if abs(s["alpha_ist_grad"] - grad) > 0.5:
            raise KnotenFehler(
                f"Winkel nicht erreicht: soll {grad:.2f}, "
                f"ist {s['alpha_ist_grad']:.2f} Grad")
        return s["alpha_ist_grad"]

    def traverse_fahren(self, y_mm):
        self.befehl("traverse", mm=float(y_mm))
        s = self._warte_auf_stillstand()
        return s["y_traverse_mm"]

    def traverse_profil(self, punkte=41, bereich_mm=22.0, dt_s=None):
        """Nachlauf abfahren. Anders als in der Simulation ist das hier
        eine wirkliche Fahrt: Punkt für Punkt, mit kurzer Beruhigung."""
        y_soll = [(-bereich_mm + 2 * bereich_mm * i / (punkte - 1))
                  for i in range(punkte)]
        y_ist, q = [], []
        q_inf = self.lies()["q_pa"]
        for y in y_soll:
            self.traverse_fahren(y)
            time.sleep(0.2)
            s = self.lies()
            y_ist.append(s["y_traverse_mm"])
            q.append(s["q_nachlauf_pa"])
            q_inf = s["q_pa"]
        return y_ist, q, q_inf

    def beruehrung_loeschen(self):
        self.befehl("loeschen")

    def stopp(self):
        self.befehl("stopp")

    # --------------------------------------------------------------- Zustand
    def status(self):
        s = self.letzter and self._satz(self.letzter)
        if s is None:
            s = self.lies()
        f = s["flaggen"]
        return dict(
            fenster_offen=bool(f & FLAGGE["fenster_offen"]),
            beruehrung=bool(f & (FLAGGE["beruehrung_scheibe"] |
                                 FLAGGE["beruehrung_sonde"])),
            # Der mechanische Anschlag hat keinen Schalter: er ist
            # erreicht, wenn eine Zelle über ihren Bereich geht
            # (Konzept 4.4, Tabelle der Anschlagkräfte).
            anschlag=bool(f & FLAGGE["zelle_ueberlast"]),
            zelle_warnung=bool(f & FLAGGE["zelle_warnung"]),
            geber_unplausibel=bool(f & (FLAGGE["geber_unplausibel"] |
                                        FLAGGE["geber_still"])),
            referenziert=not bool(f & FLAGGE["referenz_fehlt"]),
            gehaeuse_dp_pa=s["gehaeuse_dp_pa"],
            alpha_ist_grad=s["alpha_ist_grad"],
            y_traverse_mm=s["y_traverse_mm"],
            flaggen=f, simulation=False)

    def schliessen(self):
        self.leitung.schliessen()

# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Konfiguration des Messrechners.

Alles, was der Bediener ändern darf, steht hier oder in einer
JSON-Datei, die diese Werte überschreibt. Die physikalischen
Festlegungen (Profiltiefe, Spannweite, Kanalhöhe) stehen in
`params/parameters.py` und werden von dort gelesen, damit es keine
zweite Wahrheit gibt.
"""

import json
import os
import pathlib
from dataclasses import dataclass, field, asdict


@dataclass
class Ventilator:
    """Zugang zur Ventilatorsteuerung (docs/Steuerung-API.md).

    Das Passwort hat **absichtlich keinen Vorgabewert**. Es kommt aus
    der Umgebungsvariablen `MESSRECHNER_VENTILATOR_PASSWORT`, aus der
    Konfigurationsdatei oder von der Kommandozeile und wird nie
    mitgeliefert und nie gespeichert (`Konfig.speichern`).

    The controller password has no built-in default on purpose: set it
    through the environment variable, the config file or the command
    line. It is never shipped and never written to disk.
    """
    basis: str = "http://windkanal.local"
    passwort: str = ""
    herzschlag_ms: int = 500          # Pflicht laut API, Frist 2000 ms
    zeitlimit_s: float = 2.0
    aktiv: bool = True                # False: Ablauf ohne Ventilator


@dataclass
class Regler:
    """PI-Regler auf konstante Reynoldszahl (Konzept 10.2, Punkt 4)."""
    re_soll: float = 75000.0
    takt_hz: float = 2.0
    # dRe/dGas ist etwa 1100 je Prozent (v = 0,42 m/s je Prozent Gas).
    # kp und ki sind darauf bezogen; ki bestimmt die Anfahrzeit,
    # kp daempft den Einlauf.
    kp: float = 3.0e-4                # % Gas je Einheit Re-Abweichung
    ki: float = 1.2e-3                # % Gas je Einheit Re-Abweichung und s
    delta_max_pct: float = 3.0        # Stellgrößenänderung je Takt
    gas_min_pct: float = 5.0
    toleranz_rel: float = 0.01        # 1 % gilt als eingeregelt
    einschwingen_s: float = 8.0
    geduld_s: float = 60.0            # danach gilt der Punkt als nicht erreichbar


@dataclass
class Ablauf:
    alpha_von: float = -10.0
    alpha_bis: float = 20.0
    alpha_schritt: float = 1.0
    beide_zweige: bool = True
    mittelungszeit_s: float = 5.0
    nullpunkt_s: float = 3.0
    traverse_hinweg_alle: bool = True
    traverse_rueckweg_alphas: tuple = (-8.0, -4.0, 0.0, 4.0, 8.0, 12.0, 16.0)
    traverse_punkte: int = 41
    traverse_bereich_mm: float = 45.0


@dataclass
class Messknoten:
    """Hardware-Messknoten (Etappe M2). Nur im Hardwarebetrieb benutzt."""
    geraet: str = "/dev/ttyUSB0"      # unter Windows z. B. COM3
    baud: int = 921600
    zeitlimit_s: float = 2.0
    # Newton je Zählschritt je Zelle, aus der Kalibrierung. Die Vorgabe
    # 1,0 ist absichtlich falsch: ohne Kalibrierung sollen die Zahlen
    # unbrauchbar aussehen und nicht plausibel.
    n_je_zaehler: tuple = (1.0, 1.0, 1.0)


@dataclass
class Grenzen:
    """Abbruchbedingungen (Konzept 10.2, Punkt 6)."""
    q_min_pa: float = 50.0
    q_max_pa: float = 900.0
    kraft_anteil_max: float = 0.80    # vom Messbereich der Zelle
    gehaeuse_dp_min_pa: float = -50.0
    gehaeuse_dp_max_pa: float = -5.0
    alpha_abweichung_grad: float = 0.5
    fenster_offen_verbietet_start: bool = True


@dataclass
class Konfig:
    ventilator: Ventilator = field(default_factory=Ventilator)
    regler: Regler = field(default_factory=Regler)
    ablauf: Ablauf = field(default_factory=Ablauf)
    messknoten: Messknoten = field(default_factory=Messknoten)
    grenzen: Grenzen = field(default_factory=Grenzen)
    simulation: bool = True
    datenverzeichnis: str = "out/messreihen"
    xfoil: str = "xfoil"
    web_port: int = 8088

    @staticmethod
    def laden(pfad=None):
        """Konfiguration lesen: Vorgaben, Datei, dann Umgebung.

        Reihenfolge absichtlich so: Die Umgebung gewinnt, damit ein
        Passwort nie in einer Datei stehen muss.
        """
        k = Konfig()
        if pfad and pathlib.Path(pfad).exists():
            roh = json.loads(pathlib.Path(pfad).read_text())
            for gruppe, werte in roh.items():
                if isinstance(werte, dict) and hasattr(k, gruppe):
                    ziel = getattr(k, gruppe)
                    for name, wert in werte.items():
                        if hasattr(ziel, name):
                            setattr(ziel, name, wert)
                elif hasattr(k, gruppe):
                    setattr(k, gruppe, werte)
        aus_umgebung = os.environ.get("MESSRECHNER_VENTILATOR_PASSWORT")
        if aus_umgebung:
            k.ventilator.passwort = aus_umgebung
        return k

    def speichern(self, pfad):
        """Konfiguration schreiben, **ohne** das Passwort.

        Sonst landet es im Klartext in einer Datei, die jemand in ein
        Archiv legt. Wer die Datei liest, bekommt ein leeres Feld und
        den Hinweis, woher das Passwort kommt.
        """
        d = asdict(self)
        d["ventilator"]["passwort"] = ""
        d["_hinweis_passwort"] = (
            "Passwort nicht in dieser Datei speichern: Umgebungsvariable "
            "MESSRECHNER_VENTILATOR_PASSWORT oder --ventilator-passwort "
            "benutzen. / Set the controller password through the "
            "environment variable or the command line, not here.")
        pathlib.Path(pfad).write_text(
            json.dumps(d, indent=2, ensure_ascii=False))

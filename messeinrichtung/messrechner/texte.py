# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Meldungen des Messrechners in zwei Sprachen / messages in two languages.

Warum hier und nicht im Quelltext verteilt: Die Oberfläche ist
zweisprachig, und eine Meldung, die nur beim Abbruch erscheint, ist
genau die, die ein Nachbauer verstehen muss. Jede Meldung steht deshalb
einmal, mit beiden Sprachen nebeneinander, und wird als Paar
weitergereicht (`{"de": ..., "en": ...}`). Die Oberfläche sucht sich
die Sprache aus; es gibt keine Schlüsseltabelle in JavaScript, die
veralten könnte.

Why a table here: the web interface is bilingual, and an abort message
is exactly what a builder needs to understand. Each message exists once,
in both languages, and travels as a pair.
"""

SPRACHEN = ("de", "en")

# Schlüssel -> (deutsch, englisch); beide mit denselben {platzhaltern}.
MELDUNGEN = {
    # --- Abbruchgründe / abort reasons
    "abbruch_bediener": (
        "Abbruch durch den Bediener",
        "Aborted by the operator"),
    "abbruch_beruehrung": (
        "Beruehrungserkennung hat angesprochen: Modell liegt an der Wand an",
        "Contact detection triggered: the model touches the wall"),
    "abbruch_anschlag": (
        "Anschlag erreicht: die Waage steht am Weganschlag",
        "End stop reached: the balance is against its travel stop"),
    "abbruch_fenster": (
        "Fensterschalter offen",
        "Window switch open"),
    "abbruch_gehaeusedruck": (
        "Gehaeusedruck {dp:.1f} Pa ausserhalb {min:.0f} bis {max:.0f} Pa",
        "Balance housing pressure {dp:.1f} Pa outside {min:.0f} to {max:.0f} Pa"),
    "abbruch_staudruck": (
        "Staudruck {q:.0f} Pa ueber dem Fenster",
        "Dynamic pressure {q:.0f} Pa above the allowed window"),
    "abbruch_ventilator": (
        "Ventilator meldet {fault}",
        "Fan controller reports {fault}"),
    "abbruch_re_unerreichbar": (
        "Reynoldszahl nicht erreichbar (Gasgrenze oder zu viel Widerstand)",
        "Reynolds number out of reach (throttle limit or too much drag)"),
    "abbruch_re_nicht_gehalten": (
        "Reynoldszahl nicht gehalten",
        "Reynolds number not held"),
    "abbruch_winkelgeber": (
        "Winkelgeber unplausibel: {ist:.2f} statt {soll:.2f} Grad",
        "Angle encoder implausible: {ist:.2f} instead of {soll:.2f} degrees"),
    # --- Warnungen / warnings
    "warn_abgebrochen": (
        "Messreihe abgebrochen: {grund}",
        "Run aborted: {grund}"),
    "warn_unerwartet": (
        "Unerwarteter Fehler: {spur}",
        "Unexpected error: {spur}"),
    "warn_re_nicht_erreicht": (
        "Re bei alpha {alpha:+.1f} nicht erreicht, Punkt wird markiert",
        "Reynolds number not reached at alpha {alpha:+.1f}, point is flagged"),
    "warn_herunterfahren": (
        "Herunterfahren unvollstaendig: {fehler}",
        "Shutdown incomplete: {fehler}"),
    "warn_nullpunktdrift": (
        "Nullpunktdrift {drift:.1f} mN ueber der Grenze {grenze:.1f} mN",
        "Zero drift {drift:.1f} mN above the limit of {grenze:.1f} mN"),
    "warn_nullpunkt_nach": (
        "Nullpunkt danach nicht gemessen: {fehler}",
        "Zero after the run not measured: {fehler}"),
    # --- Phasenmeldungen / phase messages
    "meld_nullpunkt_vor": (
        "Nullpunkt bei stehendem Ventilator",
        "Zero reading with the fan at rest"),
    "meld_anfahren": (
        "Ventilator laeuft an",
        "Fan is spinning up"),
    "meld_einschwingen": (
        "Re {ist:.0f} von {soll:.0f}",
        "Re {ist:.0f} of {soll:.0f}"),
    "meld_winkel": (
        "alpha {alpha:+.1f} Grad, Zweig {zweig}",
        "alpha {alpha:+.1f} degrees, branch {zweig}"),
    "meld_mitteln": (
        "{sekunden:.0f} s mitteln",
        "averaging for {sekunden:.0f} s"),
    "meld_traversieren": (
        "Nachlauf abfahren",
        "Traversing the wake"),
    "meld_naechster": (
        "Punkt {nummer} fertig",
        "Point {nummer} done"),
    "meld_herunterfahren": (
        "Ventilator aus",
        "Fan off"),
    "meld_nullpunkt_nach": (
        "Nullpunkt nach der Reihe",
        "Zero reading after the run"),
    "meld_geschrieben": (
        "geschrieben nach {ziel}",
        "written to {ziel}"),
    # --- Meldungen des Servers / server messages
    "start_laeuft_schon": (
        "Es laeuft schon eine Messreihe",
        "A run is already in progress"),
    "start_fenster_offen": (
        "Fenster offen: Start gesperrt",
        "Window open: start blocked"),
    "kein_json": (
        "kein JSON",
        "not JSON"),
    "nicht_gefunden": (
        "nicht gefunden",
        "not found"),
    "unbekannt": (
        "unbekannt",
        "unknown"),
}


def beides(schluessel, **kw):
    """Meldung in beiden Sprachen: {"de": ..., "en": ...}.

    Ein unbekannter Schlüssel wird nicht verschluckt, sondern als
    Schlüsselname zurückgegeben: ein fehlender Text soll auffallen und
    darf trotzdem keinen Abbruch auslösen.
    """
    paar = MELDUNGEN.get(schluessel)
    if paar is None:
        return {"de": schluessel, "en": schluessel}
    return {s: paar[i].format(**kw) for i, s in enumerate(SPRACHEN)}


def text(schluessel, sprache="de", **kw):
    """Eine Meldung in einer Sprache."""
    return beides(schluessel, **kw).get(sprache, schluessel)

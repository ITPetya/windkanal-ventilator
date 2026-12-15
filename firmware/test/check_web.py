# SPDX-License-Identifier: MIT
# Checks the web interface: HTML well-formedness and translation coverage.
"""Pruefungen fuer die Weboberflaeche.

Nur Standardbibliothek - dieser Test soll auf jedem Rechner laufen, auf
dem jemand das Projekt nachbaut, ohne dass er erst etwas nachinstalliert.

Geprueft wird:

1. Das HTML ist ausgeglichen (jedes Element wird geschlossen).
2. Jeder data-i18n-Schluessel im HTML steht in BEIDEN Sprachen.
3. Jeder t('...')-Aufruf in app.js steht in BEIDEN Sprachen.
4. Kein Eintrag im Katalog ist verwaist.
5. Deutsch und Englisch haben dieselben Schluessel.

Warum das ein Test ist und keine Sorgfaltsfrage: Eine fehlende
Uebersetzung faellt beim Entwickeln nie auf - man arbeitet in der
Quellsprache. Sie faellt dem auf, der die Oberflaeche umschaltet, und
der steht dann vor einem halb englischen Dialogfeld.
"""

import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
WWW = os.path.join(HERE, "..", "data", "www")

VOID = {"meta", "link", "br", "hr", "input", "img", "source", "area",
        "base", "col", "embed", "param", "track", "wbr"}

failures = []
checks = [0]


def check(ok, what):
    checks[0] += 1
    if not ok:
        failures.append(what)


class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.bad = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad.append(tag)


def read(name):
    with open(os.path.join(WWW, name), encoding="utf-8") as f:
        return f.read()


def keys_of(block):
    return set(re.findall(r"^\s*'?([A-Za-z0-9_]+)'?:", block, re.M))


def main():
    html = read("index.html")
    app = read("app.js")
    i18n = read("i18n.js")

    # --- 1. HTML ausgeglichen ---------------------------------------
    b = Balance()
    b.feed(html)
    check(not b.bad, "HTML: unerwartete schliessende Elemente: %s" % b.bad[:5])
    check(not b.stack, "HTML: nicht geschlossene Elemente: %s" % b.stack[:5])

    # --- Kataloge einlesen -------------------------------------------
    def table(const, lang):
        m = re.search(r"const %s = \{(.*?)\n\};" % const, i18n, re.S)
        if not m:
            failures.append("i18n.js: %s nicht gefunden" % const)
            return set()
        mm = re.search(r"%s: \{(.*?)\n  \}," % lang, m.group(1), re.S)
        if not mm:
            failures.append("i18n.js: %s.%s nicht gefunden" % (const, lang))
            return set()
        return keys_of(mm.group(1))

    de = table("I18N", "de")
    en = table("I18N", "en")
    dyn_de = table("I18N_DYN", "de")
    dyn_en = table("I18N_DYN", "en")

    # --- 5. Beide Sprachen gleich bestueckt --------------------------
    check(de == en, "I18N: nur deutsch %s / nur englisch %s"
          % (sorted(de - en), sorted(en - de)))
    check(dyn_de == dyn_en, "I18N_DYN: nur deutsch %s / nur englisch %s"
          % (sorted(dyn_de - dyn_en), sorted(dyn_en - dyn_de)))

    # --- 2. HTML-Schluessel sind uebersetzt --------------------------
    body = re.sub(r"<script.*?</script>", "", html, flags=re.S)
    used = set(re.findall(r'data-i18n="([^"]+)"', body))
    check(not (used - de), "HTML-Schluessel ohne deutschen Eintrag: %s"
          % sorted(used - de))
    check(not (used - en), "HTML-Schluessel ohne englischen Eintrag: %s"
          % sorted(used - en))

    # --- 4. Keine verwaisten Eintraege -------------------------------
    # Ein verwaister Eintrag richtet keinen Schaden an, ist aber ein
    # Zeichen: Meist wurde ein Text im HTML geaendert und damit sein
    # Schluessel - dann steht die alte Uebersetzung noch da und die
    # neue fehlt. Beide Haelften dieses Fehlers faellt man hier auf.
    check(not (de - used), "Katalogeintraege ohne Verwendung im HTML: %s"
          % sorted(de - used))

    # --- 3. t()-Aufrufe sind uebersetzt ------------------------------
    called = set(re.findall(r"\bt\('([A-Za-z0-9_]+)'\)", app))
    check(not (called - dyn_de), "t() ohne deutschen Eintrag: %s"
          % sorted(called - dyn_de))
    check(not (called - dyn_en), "t() ohne englischen Eintrag: %s"
          % sorted(called - dyn_en))

    # --- Zusatz: Ereigniskennungen ------------------------------------
    m = re.search(r"const I18N_EVENTS_EN = \{(.*?)\n\};", i18n, re.S)
    check(m is not None, "i18n.js: I18N_EVENTS_EN nicht gefunden")

    # --- Zusatz: keine deutschen Umlaute im englischen Katalog -------
    # Ein haeufiger Fehler beim Uebersetzen: eine Zeile bleibt stehen.
    m = re.search(r"const I18N = \{.*?en: \{(.*?)\n  \},", i18n, re.S)
    if m:
        leftovers = re.findall(r"^\s*'?[A-Za-z0-9_]+'?: '([^']*[äöüÄÖÜß][^']*)'",
                               m.group(1), re.M)
        check(not leftovers,
              "englischer Katalog enthaelt noch deutsche Umlaute: %s"
              % leftovers[:3])

    # --- Zusatz: keine doppelten ids ---------------------------------
    # Zwei Elemente mit derselben id: document.getElementById liefert
    # das erste, und das zweite ist tot. Beim inzwischen entfernten
    # Zwangsdialog ist das genau passiert - das Feld fuer das
    # bisherige Passwort hiess wie das im Reiter System.
    ids = re.findall(r'\bid="([^"]+)"', html)
    doppelt = sorted({i for i in ids if ids.count(i) > 1})
    check(not doppelt, "doppelte id im HTML: %s" % doppelt)

    # --- Zusatz: Bedienelemente, an denen etwas haengt ----------------
    # Jedes Element hier traegt eine Funktion, die ohne es wortlos
    # ausfaellt: der Hinweis auf das Standardpasswort samt Schliesser,
    # das Aendern im Reiter System, der Selbsttest.
    for ident in ("pwHint", "pwHintText", "pwHintClose",
                  "pwOld", "pwNew", "btnPw",
                  "selftestBtn", "selftestHint"):
        check('id="%s"' % ident in html, "id '%s' fehlt im HTML" % ident)
        check("$('%s')" % ident in app,
              "id '%s' steht im HTML, wird aber in app.js nicht benutzt"
              % ident)

    # --- Zusatz: der Zwangsdialog ist wirklich fort -------------------
    # Er hat niemanden hereingelassen, der sein Passwort nicht mehr
    # kannte. Bleibt ein Rest stehen - ein Aufruf, eine id, ein
    # Ueberbleibsel im HTML -, faellt die Oberflaeche in genau dieses
    # Verhalten zurueck, und zwar erst auf dem Geraet.
    for rest in ("pwForce", "forcePasswordChange", "pendingOldPassword"):
        check(rest not in html, "Rest des Zwangsdialogs im HTML: %s" % rest)
        check(rest not in app, "Rest des Zwangsdialogs in app.js: %s" % rest)

    # --- Zusatz: jeder benutzte Sprachschluessel ist in BEIDEN
    #     Katalogen vorhanden ---------------------------------------
    # t('...') mit einem Schluessel, den es nicht gibt, liefert in
    # dieser Oberflaeche den Schluessel selbst - also steht dann
    # "pw_default_active" in der Kopfzeile statt eines Satzes.
    used = sorted(set(re.findall(r"\bt\('([a-z0-9_]+)'\)", app)))
    # t() liest I18N_DYN, nicht I18N - der erste Katalog gehoert zu
    # data-i18n im HTML.
    dyn = re.search(r"const I18N_DYN = \{(.*?)\n\};", i18n, re.S)
    dyn = dyn.group(1) if dyn else ""
    de_block = re.search(r"de: \{(.*?)\n  \},", dyn, re.S)
    en_block = re.search(r"en: \{(.*?)\n  \},", dyn, re.S)
    if de_block and en_block:
        de_keys = set(re.findall(r"^\s*'?([a-z0-9_]+)'?:",
                                 de_block.group(1), re.M))
        en_keys = set(re.findall(r"^\s*'?([a-z0-9_]+)'?:",
                                 en_block.group(1), re.M))
        fehlt_de = [k for k in used if k not in de_keys]
        fehlt_en = [k for k in used if k not in en_keys]
        check(not fehlt_de, "t() benutzt Schluessel ohne deutschen Text: %s"
              % fehlt_de)
        check(not fehlt_en, "t() benutzt Schluessel ohne englischen Text: %s"
              % fehlt_en)

    print("Weboberflaeche: %d Pruefungen, %d Fehler"
          % (checks[0], len(failures)))
    for f in failures:
        print("    FEHLER  %s" % f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

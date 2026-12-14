#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Prueft die Pintabellen der Dokumentation gegen src/hal/Pins.h.

Warum es diese Pruefung gibt
----------------------------
docs/Elektroschema.md Abschnitt 7 beschreibt, was passiert ist, als
eine Pintabelle in der Dokumentation stehen blieb, waehrend sich die
Firmware weiterbewegte: Sie schlug Pins vor, die inzwischen anderes
taten, und zwei der vier waren nirgends berichtigt. Wer danach
verdrahtet haette, haette die Schutzkontakte auf den
Beschleunigungsaufnehmer gelegt.

Die Antwort darauf war, die Tabelle zu entfernen und auf Pins.h zu
verweisen. Nur: Die Verdrahtungstabellen in Abschnitt 9 und in
Steuerung-Hardware.md kann man nicht entfernen - jemand muss danach
loeten. Also werden sie hier gegen Pins.h geprueft, bei jedem
Testlauf.

Nur die Standardbibliothek, kein Abhaengigkeit.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FW = HERE.parent
ROOT = FW.parent

fehler = 0
pruefungen = 0


def fail(text):
    global fehler
    fehler += 1
    print(f"  FEHLER {text}")


def check(name, ok, detail=""):
    global pruefungen
    pruefungen += 1
    if ok:
        print(f"  {name:<52}ok")
    else:
        print(f"  {name}")
        fail(detail or name)


def pins_aus_header():
    """Liest `constexpr int NAME = ZAHL;` aus Pins.h."""
    text = (FW / "src" / "hal" / "Pins.h").read_text(encoding="utf-8")
    gefunden = {}
    for m in re.finditer(r"^constexpr int (\w+) = (-?\d+);", text, re.M):
        gefunden[m.group(1)] = int(m.group(2))
    return gefunden, text


def tabelle_elektroschema():
    """Ader-Tabelle aus docs/Elektroschema.md Abschnitt 9.5.

    Zeilenform: | 8 | LCD_MOSI | GPIO23 | `SDI(MOSI)` ... |
    """
    text = (ROOT / "docs" / "Elektroschema.md").read_text(encoding="utf-8")
    start = text.find("### 9.5 Flachbandkabel")
    if start < 0:
        return None
    ende = text.find("### 9.6", start)
    block = text[start:ende if ende > 0 else len(text)]
    zeilen = {}
    for m in re.finditer(r"^\|\s*(\d+)\s*\|\s*\**([A-Za-z_0-9+ ,\.]+?)\**\s*\|"
                         r"\s*\**(GPIO\d+|GND|3V3|-)\**\s*\|", block, re.M):
        zeilen[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
    return zeilen


def main():
    pins, header = pins_aus_header()

    print("Dokumentation gegen Pins.h")

    # --- 1. Pins.h selbst: die Namen, auf die sich alles bezieht ------
    erwartet = ["ESC_PWM", "HALL", "I2C_SDA", "I2C_SCL", "INA_ALERT",
                "ONEWIRE", "LCD_SCK", "LCD_MOSI", "LCD_MISO", "LCD_CS",
                "LCD_DC", "LCD_RST", "LCD_BL", "TOUCH_CS", "TOUCH_IRQ",
                "GUARDS"]
    fehlend = [n for n in erwartet if n not in pins]
    check("Pins.h kennt alle erwarteten Namen", not fehlend,
          f"fehlt in Pins.h: {fehlend}")

    # --- 2. Die RGB-LED darf nicht zurueckkommen ----------------------
    # Sie war ein Missverstaendnis ("RGB" = Farbdisplay). Die Konstanten
    # sind ersatzlos entfallen; taucht eine wieder auf, ist entweder die
    # LED zurueck oder jemand hat GPIO4/13/14 belegt, ohne die
    # Dokumentation anzufassen.
    rgb = [n for n in ("LED_R", "LED_G", "LED_B", "LED_RGB") if n in pins]
    check("Keine RGB-LED-Konstanten in Pins.h", not rgb,
          f"wieder da: {rgb} - s. Pins.h, Abschnitt Zustandsanzeige")

    # --- 3. Elektroschema 9.5 gegen Pins.h ----------------------------
    adern = tabelle_elektroschema()
    check("Elektroschema hat eine Ader-Tabelle in 9.5", adern is not None,
          "Abschnitt '### 9.5 Flachbandkabel' nicht gefunden")
    if adern:
        check("Die Tabelle hat 14 Adern", len(adern) == 14,
              f"gefunden: {sorted(adern)}")
        check("Die Adern sind durchnummeriert 1 bis 14",
              sorted(adern) == list(range(1, 15)),
              f"gefunden: {sorted(adern)}")

        # Ader 1 ist die Versorgung - und sie fuehrt 3,3 V, nicht 5 V.
        # Seit dem 14.12.2026 ist J1 auf dem Modul geschlossen und der
        # Regler U1 dort ueberbrueckt; 5 V an dieser Ader liegen dann
        # unmittelbar auf dem 3,3-V-Netz von Panel- und
        # Touch-Controller. Faellt diese Pruefung, hat jemand die
        # Tabelle zurueckgedreht, ohne J1 zu oeffnen.
        versorgung = adern.get(1, ("", ""))[0]
        check("Ader 1 fuehrt 3,3 V (J1 ist geschlossen)",
              "3,3" in versorgung and "5 V" not in versorgung,
              f"Ader 1 steht als '{versorgung}' - 5 V zerstoeren das "
              f"Modul, s. Elektroschema 9.1")

        # Wie viele Masseadern? Vier, und sie muessen MOSI und SCK
        # einrahmen - das ist der Grund fuer die Reihenfolge.
        masse = sorted(n for n, (sig, _) in adern.items() if sig == "GND")
        check("Vier Masseadern", len(masse) == 4, f"gefunden: {masse}")

        nach_signal = {sig: n for n, (sig, _) in adern.items()}
        for schnell in ("LCD_MOSI", "LCD_SCK"):
            n = nach_signal.get(schnell)
            ok = n is not None and (n - 1) in masse and (n + 1) in masse
            check(f"{schnell} hat Masse auf beiden Seiten", ok,
                  f"{schnell} liegt auf Ader {n}, Massen {masse}")

        # Und jetzt der eigentliche Punkt: GPIO-Nummern vergleichen.
        for n, (signal, gpio) in sorted(adern.items()):
            if not gpio.startswith("GPIO"):
                continue
            nummer = int(gpio[4:])
            if signal not in pins:
                check(f"Ader {n:>2}: {signal} steht in Pins.h", False,
                      f"'{signal}' gibt es dort nicht")
                continue
            check(f"Ader {n:>2}: {signal} = {gpio}", pins[signal] == nummer,
                  f"Elektroschema sagt {gpio}, Pins.h sagt "
                  f"GPIO{pins[signal]}")

    # --- 4. Steuerung-Hardware.md: Pintabelle -------------------------
    hw = (ROOT / "docs" / "Steuerung-Hardware.md").read_text(encoding="utf-8")
    # Zeilenform: | **25** | OUT | **ESC-Servosignal** ... |
    gpio_doku = {}
    for m in re.finditer(r"^\|\s*\**(\d+)\**\s*\|\s*(OUT|IN|I/O|-)\s*\|"
                         r"\s*\**([^|*]+)\**", hw, re.M):
        gpio_doku[int(m.group(1))] = m.group(3).strip()
    paare = [("LCD_SCK", "SCK"), ("LCD_MOSI", "MOSI"), ("LCD_MISO", "MISO"),
             ("LCD_CS", "CS"), ("LCD_DC", "DC"), ("LCD_RST", "RST"),
             ("LCD_BL", "Beleuchtung"), ("TOUCH_CS", "Touch CS"),
             ("TOUCH_IRQ", "Touch IRQ"), ("GUARDS", "Schutzeinrichtungen"),
             ("ESC_PWM", "ESC"), ("ONEWIRE", "DS18B20"), ("HALL", "Hall")]
    for name, stichwort in paare:
        if name not in pins:
            continue
        nummer = pins[name]
        text = gpio_doku.get(nummer, "")
        check(f"Steuerung-Hardware: GPIO{nummer} = {stichwort}",
              stichwort.lower() in text.lower(),
              f"GPIO{nummer} steht dort als '{text}', erwartet "
              f"'{stichwort}' ({name})")

    # --- 4b. Die Aufdrucke des 30-poligen Boards ----------------------
    # Vier Pins heissen auf dem Board anders als in der Firmware. Wer
    # nach "GPIO16" sucht, findet auf der Platine nichts - deshalb
    # steht die Zuordnung in der Dokumentation, und deshalb wird sie
    # hier geprueft.
    aufdrucke = {}
    for m in re.finditer(r"^\|\s*(\d+)\s*\|\s*`(\w+)`\s*\|", hw, re.M):
        aufdrucke[int(m.group(1))] = m.group(2)
    for name, aufdruck in (("LCD_DC", "RX2"), ("LCD_RST", "TX2"),
                           ("TOUCH_IRQ", "VN"), ("INA_ALERT", "VP")):
        if name not in pins:
            continue
        nummer = pins[name]
        check(f"Aufdruck von GPIO{nummer} ({name}) ist {aufdruck}",
              aufdrucke.get(nummer) == aufdruck,
              f"Steuerung-Hardware nennt fuer GPIO{nummer} "
              f"'{aufdrucke.get(nummer)}', erwartet '{aufdruck}'")

    # --- 5. GPIO4/13/14 sind als frei beschrieben ---------------------
    for n in (4, 13, 14):
        text = gpio_doku.get(n, "")
        check(f"Steuerung-Hardware: GPIO{n} ist frei",
              "frei" in text.lower(),
              f"GPIO{n} steht dort als '{text}'")

    print(f"\nDokumentation: {pruefungen} Pruefungen, {fehler} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())

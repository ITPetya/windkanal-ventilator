<!-- SPDX-License-Identifier: MIT -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Firmware des Messknotens

Version 0.9.0-beta (`FW_VERSION` in `src/main.cpp`). **Diese Firmware
ist nie an echter Hardware gelaufen**: Was geprueft ist und was nicht,
steht in Abschnitt 6 und in `../docs/Reifegrad.md`.

ESP32-DevKitC V4 (WROOM-32, 4 MB Flash), Arduino-Framework auf
ESP-IDF, PlatformIO. Die Firmware liest drei Waegezellen, drei
Differenzdrucksensoren, den Umgebungssensor und den Absolutgeber, fahrt
zwei Schrittmotoren und meldet alles zeilenweise an den Messrechner.

**Stand: uebersetzt und mit Tests geprueft, aber nie auf Hardware
gelaufen.** Es gibt den Knoten noch nicht. Was damit geprueft ist und
was nicht, steht in Abschnitt 6.

Verdrahtung: `../docs/Elektroschema_Messknoten.md`.
Aufgaben und Bausteine: `../docs/Konzept.md`, Abschnitt 10.1.
Gegenstueck auf dem Rechner: `../messrechner/messknoten.py`.

---

## 1. Uebersetzen und pruefen

```bash
cd messeinrichtung/firmware
pio run -e esp32_messknoten      # Firmware uebersetzen
pio run -e esp32_messknoten -t upload
pio device monitor -b 921600     # mitlesen
test/run_host_tests.sh           # Tests der Logik auf dem Rechner
```

Groesse nach dem Uebersetzen: 332 kByte Flash (25 % von 1,3 MByte),
26 kByte RAM (8 %). Es gibt reichlich Platz; nichts davon ist knapp.

Die Tests brauchen einen Uebersetzer fuer den Rechner. `pio test -e
native` nimmt `g++`; `test/run_host_tests.sh` nimmt, was da ist (g++,
clang++ oder das Python-Paket `ziglang`). 191 Pruefungen, Laufzeit unter
einer Sekunde.

## 2. Aufbau

```
firmware/
  platformio.ini        zwei Ziele: esp32_messknoten und native
  lib/kern/             hardwareunabhaengig, kennt kein Arduino
    Festwerte.h         alle Masse und Grenzen, mit Quelle
    Mittelwert.h        laufender Mittelwert und Streuung (Welford)
    Entprellung.h       Entprellung mit Gedaechtnis
    Winkelgeber.h       Rohwert in Grad, Ueberlauf, Plausibilitaet
    Zellen.h            Rohwert in Newton, Nullpunkt, Ueberlast
    Schrittplaner.h     Rampe nach Austin, Fahrzeit im Voraus
    Sicherheit.h        Flaggen, Sperren, erlaubte Fahrten
    Sensirion.h         CRC-8 und Skalierung der SDP810
    Bme280Rechnung.h    Umrechnung nach Datenblatt
    Protokoll.h         JSON-Zeilen lesen und schreiben
  src/
    main.cpp            Schleife, Befehle, Datensaetze
    hal/Pins.h          Pinbelegung mit Begruendung
    hal/Hx711.h         drei Module mit gemeinsamem Takt
    hal/As5048a.h       SPI, Paritaet, Fehlerbit
    hal/Achse.h         Schrittmotor mit Endschalter
    hal/I2cSensoren.h   BME280, TCA9548A, SDP810
  test/
    test_kern/test_kern.cpp   die Tests
    run_host_tests.sh         Aufruf ohne PlatformIO
```

Die Trennung ist der Punkt: **in `lib/kern` steht die Rechnung, in
`src/hal` stehen die Register.** Alles, was falsch sein kann, ohne dass
man es am Oszilloskop sieht, liegt in `kern` und ist geprueft. Die
Treiber sind so duenn, dass man sie lesen kann.

## 3. Protokoll

Eine Zeile ist eine Nachricht, JSON, 921600 Baud ueber USB. Befehle
tragen eine Nummer `i`, jede Antwort gibt sie zurueck.

| Befehl | Wirkung |
|---|---|
| `{"c":"hallo"}` | Kennung, Version, was der Knoten kann |
| `{"c":"lies"}` | ein Datensatz |
| `{"c":"strom","an":true,"hz":10}` | Datensaetze von selbst |
| `{"c":"alpha","grad":4.0}` | Winkel anfahren |
| `{"c":"traverse","mm":-12.0}` | Traverse anfahren |
| `{"c":"referenz"}` | beide Achsen referenzieren |
| `{"c":"geber_null"}` | aktuellen Geberwert als 0 Grad festlegen |
| `{"c":"null","s":5}` | Nullpunkt der Zellen mitteln und setzen |
| `{"c":"mitteln","s":5}` | mitteln, ohne den Nullpunkt zu aendern |
| `{"c":"loeschen"}` | Beruehrungsgedaechtnis loeschen |
| `{"c":"frei","an":true}` | Treiber stromlos schalten |
| `{"c":"stopp"}` | jede Fahrt abbrechen, Treiber stromlos |
| `{"c":"kennlinie","zelle":1,"n_je_zaehler":2.3e-6}` | Kennlinie setzen |

Ein Datensatz sieht so aus (umgebrochen, in Wirklichkeit eine Zeile):

```json
{"t":"m","i":12,"ms":84213,"roh":[82134,-4411,9120],
 "n":[0.188915,-0.010145,0.020976],"anteil":0.039,
 "alpha":4.012,"alpha_soll":4.000,"y":0.000,
 "q":[484.120,479.330,-13.800],"t":21.40,"p":1008.20,"rh":41.0,
 "flags":0,"ungueltig":false,"faehrt":false,"ref":true,"stromlos":true}
```

Drei Festlegungen dazu:

1. **Der Knoten rechnet keine Beiwerte.** Er liefert Rohwerte (`roh`),
   dazu Newton (`n`) nur als Lesehilfe. Alles, was man nachtraeglich
   anders auswerten koennen muss, bleibt damit offen (Konzept 10.4).
2. **Jeder Datensatz traegt die Flaggen mit.** Eine Beruehrung, die
   zwischen zwei Datensaetzen auftritt, geht nicht verloren: das
   Gedaechtnis der Entprellung haelt sie, bis der Messrechner sie
   loescht.
3. **Kein WLAN.** Der Knoten haengt am USB-Kabel des Messrechners, das
   er ohnehin braucht. Begruendung in docs/Entscheidungen.md (E18).

## 4. Was bewusst fehlt

- **UART der TMC2209.** Die Leitungen sind verdrahtet (GPIO16/17), die
  Treiber laufen aber im Standalone-Betrieb: Mikroschritte per Jumper
  (16), Strom per Potentiometer. Grund: Fuer die Register des TMC2209
  (IHOLD_IRUN, CHOPCONF, Pruefsumme der Datagramme) lag kein
  Datenblatt zur Hand, und **erfundene Registerwerte sind schlimmer als
  ein Jumper**. Was UART braeuchte, braucht der Knoten nicht: die
  Endschalter sind da, und die Treiber werden nach jeder Fahrt ganz
  abgeschaltet.
- **Fremdbibliotheken.** Keine. HX711, AS5048A, BME280, SDP810 und
  TCA9548A sind hier selbst geschrieben, zusammen etwa 350 Zeilen. Eine
  Abhaengigkeit weniger, die am Pruefungstag nicht aufloest.
- **Dateisystem, Weboberflaeche, OTA.** Nichts davon gehoert in den
  Knoten; das macht der Messrechner.
- **Drehzahlregelung, Ventilator.** Nicht Sache des Knotens. Der
  Ventilator wird vom Messrechner ueber seine eigene API gefahren
  (`docs/Steuerung-API.md`), und der Not-Aus bleibt der
  Zwischenstecker.

## 5. Zwei Entscheidungen, die im Code nicht sofort sichtbar sind

**Die Schleife blockiert nie.** Jede Fahrt wird Schritt fuer Schritt in
`Achse::bedienen()` gesetzt, waehrend die Zellen weiterlaufen. Der
erste Entwurf fuhr blockierend und war falsch: der Messrechner braucht
auch waehrend einer Fahrt Datensaetze, sonst sieht er eine Beruehrung
erst, wenn die Fahrt vorbei ist. Genau dann ist sie aber schon
passiert.

**Die Treiber sind im Messtakt stromlos.** Nach jeder Fahrt schaltet
die Firmware EN zurueck. Das ist nicht Energiesparen: ein Haltestrom
heizt das Waagengehaeuse, und Waerme im Gehaeuse ist Nullpunktdrift.
Halten muss nichts: der Schneckentrieb ist selbsthemmend
(`params.selbsthemmung`), die Traverse haelt ueber Lagerreibung und
O-Ring (ANNAHME 39, zu messen).

## 6. Was geprueft ist und was nicht

Geprueft, auf dem Rechner, 191 Pruefungen:

- Festwerte gegen `params/parameters.py` (177,78 Schritte je Grad; ein
  Mikroschritt ist feiner als die Geberauflösung),
- Mittelwert und Streuung gegen eine Lehrbuchreihe und gegen den Fall
  grosser Zahlen, bei dem die naive Summe der Quadrate scheitert,
- Entprellung: 10 ms, prellender Eingang, kurzer Kontakt mitten in
  einer langen Mittelung,
- Winkelgeber: Ueberlauf in beide Richtungen, hin und zurueck,
  umgekehrte Zaehlrichtung, durchgerutschtes Schneckenrad,
- Zellen: Newton aus Rohwert, Warnung bei 60 %, Abbruch bei 80 %,
  Nullpunkt setzen und Wanderung melden,
- Schrittplaner: Schrittzahl, Richtung, Rampe wird schneller,
  Fahrzeit gegen die Vorausrechnung, dreieckiges und trapezfoermiges
  Profil analytisch,
- Sicherheit: jede Flagge, und vor allem die Faelle, die man leicht
  falsch macht (aus der Endlage heraus darf gefahren werden, eine
  Beruehrung sperrt das Fahren **nicht**, ein offenes Fenster macht
  eine schon gemessene Kraft nicht falsch),
- CRC-8 der Sensirion-Sensoren gegen den Pruefvektor des Herstellers
  (0xBEEF ergibt 0x92),
- BME280: Monotonie, abgeschaltete Kanaele, Begrenzung der Feuchte,
- Protokoll: lesen, schreiben, hin und zurueck, zu kleiner Puffer,
  nan und unendlich werden `null` statt kaputtem JSON.

**Nicht geprueft**, weil es Hardware braucht:

- die Register und Zeiten der Treiber (HX711-Takt, SPI-Modus des
  AS5048A, Startbefehl und Skalierung des SDP810, Kalibrierregister des
  BME280),
- ob die Pinbelegung am wirklichen DevKit frei von Nebenwirkungen ist
  (GPIO2 und GPIO15 sind Strapping-Pins, siehe Elektroschema 4),
- Drehrichtungen, Endschalterlogik, Referenzfahrt,
- das Zeitverhalten: 80 Werte/s je Zelle bei gleichzeitigem Fahren ist
  gerechnet, nicht gemessen.

Das alles steht in der Pruefliste in `../docs/Elektroschema_Messknoten.md`,
Abschnitt 8, in der Reihenfolge, in der man es abarbeitet.

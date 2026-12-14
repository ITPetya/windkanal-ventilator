<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Drittbibliotheken / Third-party libraries

Die Firmware steht unter MIT (`LICENSE`). Sie verwendet die folgenden
Bibliotheken, die **ihre eigenen Lizenzen behalten**. Wer die Firmware
weitergibt - als Quelltext oder als fertige `.bin` - gibt diese
Bibliotheken mit weiter und muss ihre Bedingungen einhalten.

The firmware is licensed under MIT (`LICENSE`). It uses the libraries
below, which **keep their own licences**. Anyone redistributing the
firmware, as source or as a compiled `.bin`, redistributes these
libraries too and has to honour their terms.

Stand: 14. Dezember 2026, Versionen wie unter `.pio/libdeps/` aufgeloest.

## Bibliotheken

| Bibliothek | Version | Lizenz | Wofuer |
|---|---|---|---|
| [ArduinoJson](https://github.com/bblanchon/ArduinoJson) | 7.4.3 | MIT | Konfiguration, Telemetrie, API |
| [ESPAsyncWebServer](https://github.com/mathieucarbou/ESPAsyncWebServer) | 3.6.0 | **LGPL-3.0** | Webserver, WebSocket |
| [AsyncTCP](https://github.com/mathieucarbou/AsyncTCP) | 3.3.2 | **LGPL-3.0** | Unterbau des Webservers |
| [OneWire](https://github.com/PaulStoffregen/OneWire) | 2.3.8 | MIT | 1-Wire-Bus (DS18B20) |
| [DallasTemperature](https://github.com/milesburton/Arduino-Temperature-Control-Library) | 3.11.0 | **unklar**, s. unten | Temperaturfuehler DS18B20 |
| [LovyanGFX](https://github.com/lovyan03/LovyanGFX) | 1.3.1 | MIT AND BSD-2-Clause | Anzeige (nur `esp32_display`) |
| [Unity](https://github.com/ThrowTheSwitch/Unity) | 2.6.1 | MIT | nur Testwerkzeug, nicht im Geraet |

Dazu der Unterbau, der nicht ueber `lib_deps` kommt:

| Baustein | Lizenz | Hinweis |
|---|---|---|
| [arduino-esp32](https://github.com/espressif/arduino-esp32) | LGPL-2.1-or-later | Arduino-Kern |
| [ESP-IDF](https://github.com/espressif/esp-idf) | Apache-2.0 | darunterliegendes System |
| Werkzeugkette (xtensa-gcc, newlib) | GPL-3.0 mit Runtime-Ausnahme / BSD | erzeugt nur, laeuft nicht mit |

## Zwei Dinge, die man wissen muss

### 1. Webserver und AsyncTCP sind LGPL-3.0, nicht MIT

Das ist kein Versehen und kein Hindernis, aber es ist auch nicht
dasselbe wie MIT, und wer die Firmware weitergibt, sollte es wissen.

Die LGPL verlangt, dass der Empfaenger die Bibliothek **austauschen**
kann. Bei einem Mikrocontroller wird statisch gelinkt, also ist das
nicht so einfach wie das Ersetzen einer `.so`. Erfuellt ist es hier
dadurch, dass **der vollstaendige Quelltext dieses Projekts
veroeffentlicht ist**: Wer eine geaenderte Fassung der Bibliothek
einsetzen will, aendert `platformio.ini` und uebersetzt neu.

**Folge fuer Nachbauer:** Wer die Firmware veraendert und die fertige
`.bin` weitergibt, ohne seinen Quelltext mitzugeben, erfuellt die LGPL
nicht. Den Quelltext mitzuveroeffentlichen ist der einfachste Weg - bei
einem Projekt, das ohnehin zum Nachbauen gedacht ist, kostet das
nichts.

Wer das nicht will, muesste den Webserver austauschen (z. B. gegen
`esp_http_server` aus dem ESP-IDF, Apache-2.0). Dafuer gibt es in
diesem Projekt keinen Anlass.

### 2. DallasTemperature widerspricht sich selbst

Die Bibliothek traegt:

* im Kopf von `DallasTemperature.h`: **LGPL-2.1-or-later**
  ("either version 2.1 of the License, or (at your option) any later
  version")
* in `README.md`: ein **MIT**-Abzeichen, das auf eine `LICENSE`-Datei
  verweist, die **im ausgelieferten Paket nicht enthalten ist**
* in `library.json`/`library.properties`: **gar keine Angabe**

Welche davon gilt, kann dieses Projekt nicht entscheiden. Wir behandeln
sie deshalb als **LGPL-2.1-or-later**, also als die strengere der
beiden - mit denselben Folgen wie bei Punkt 1.

**Betroffen ist nur Stufe 2.** In `esp32_stufe1` ist der
Temperaturfuehler abgeschaltet (`WK_WITH_DS18B20=0`) und die Bibliothek
wird nicht eingebunden. Wer eine Firmware ausschliesslich unter
permissiven Lizenzen braucht, uebersetzt `esp32_stufe1` - dann bleiben
nur noch Webserver und AsyncTCP als LGPL.

## Was NICHT in diesem Projekt steckt

Keine Analysedienste, keine Schriftarten von fremden Servern, keine
CDN-Verweise, kein JavaScript-Rahmenwerk. Die Weboberflaeche ist
handgeschriebenes HTML, CSS und JavaScript ohne Abhaengigkeiten und
laeuft vollstaendig aus dem Dateisystem des Geraets. Das Geraet ruft
von sich aus **keine** Adresse im Internet auf.

No analytics, no remote fonts, no CDN references, no JavaScript
framework. The web interface is hand-written HTML, CSS and JavaScript
with no dependencies, served entirely from the device's own file
system. The device does not call out to the internet.

Die eingebettete 5x7-Schrift der Anzeige-Vorschau
(`test/display_preview.cpp`) ist fuer dieses Projekt gezeichnet und
steht unter MIT wie der uebrige Quelltext.

## Nur in der Flasher-Seite

| Baustein | Version | Lizenz | Wo |
|---|---|---|---|
| [ESP Web Tools](https://github.com/esphome/esp-web-tools) | 10.x (vom CDN) | Apache-2.0 | nur `tools/flash_index.html.in` |

Das ist der **einzige** Ort in diesem Projekt, an dem etwas von aussen
nachgeladen wird, und er liegt bewusst ausserhalb des Geraets: Die
Flasher-Seite laeuft auf einem Rechner mit Internetverbindung, bevor
das Geraet ueberhaupt Firmware hat. Die Oberflaeche **auf dem Geraet**
kommt ohne jede fremde Adresse aus.

Wer auch das vermeiden will, nimmt PlatformIO
(`pio run -e esp32_stufe1 -t upload`) - dann wird nichts nachgeladen.

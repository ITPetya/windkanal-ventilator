# Firmware: Steuerung des Windkanal-Ventilators (ESP32-DevKitC V4)

PlatformIO-Projekt fuer die Drehzahlregelung, Sicherheitsabschaltung,
Resonanzmessung und Weboberflaeche des Axialventilators.

* Hardware, Schaltplan, Pinbelegung: `../docs/Steuerung-Hardware.md`
* API (REST + WebSocket): `../docs/Steuerung-API.md`
* Inbetriebnahme Schritt fuer Schritt: `../docs/Steuerung-Inbetriebnahme.md`
* Auslegung von Motor, Regelkreis und Messkette:
  `../docs/Auslegungsbericht.md`, Abschnitt 13

```bash
cd firmware
pio run -e esp32_stufe1               # uebersetzen (Standard)
pio run -e esp32_stufe1 -t upload     # per USB flashen
pio run -e esp32_stufe1 -t uploadfs   # Weboberflaeche (data/) nach LittleFS
pio run -e esp32_stufe2               # mit Sensoren (Hall, INA226, ADXL345, DS18B20)
pio test -e native                    # Unit-Tests auf dem PC
```

## Lizenz

Firmware und Weboberflaeche: **MIT**, siehe [`LICENSE`](LICENSE).
Konstruktion und Dokumentation des Projekts: CC BY-SA 4.0, siehe
[`../LICENSE`](../LICENSE). Drittbibliotheken behalten ihre eigenen
Lizenzen, siehe [`THIRD_PARTY.md`](THIRD_PARTY.md) - darunter zwei,
die man kennen sollte: ESPAsyncWebServer und AsyncTCP sind LGPL-3.0,
und DallasTemperature widerspricht sich selbst.

Version **0.9.0-beta**. Name, Geraetename und Version stehen an einer
Stelle: [`lib/core/ProjectInfo.h`](lib/core/ProjectInfo.h). Wer das
Projekt umbenennt, aendert diese Datei (oder uebersetzt mit
`-DWK_PROJECT_NAME=...`) und ist fertig.

---

## Sprache

**Die Oberflaeche ist zweisprachig** (Deutsch, Englisch, in der
Kopfzeile umschaltbar). Der Katalog steht in
[`data/www/i18n.js`](data/www/i18n.js); `test/check_web.py` prueft bei
jedem Testlauf, dass keine Uebersetzung fehlt. Eine fehlende faellt
beim Entwickeln nie auf - man arbeitet in der Quellsprache - sondern
dem, der umschaltet.

Die Firmware schickt zu jedem Ereignis eine **Kennung** und einen
deutschen Text. Uebersetzt wird ueber die Kennung. Fehlt sie im
Katalog, bleibt der deutsche Text stehen: eine unuebersetzte
Protokollzeile ist kein Schaden, eine leere waere einer.

### Warum die Quelltextkommentare deutsch sind

Das ist eine bewusste Entscheidung, keine Nachlaessigkeit.

Dieser Quelltext hat rund 2760 Kommentarzeilen auf 12 500 Zeilen -
gut ein Fuenftel. Sie erklaeren ueberwiegend nicht, *was* der Code
tut, sondern **warum er so ist**: warum die Gasgrenze nach allen
anderen Begrenzungen geprueft wird, warum ein offener Schutzkontakt
mit der normalen Rampe herunterfaehrt statt mit einer Notbremsung,
warum ein zu kurzes Passwort geleert und nicht ersetzt wird.

Diese Begruendungen maschinell oder nebenbei zu uebersetzen, hiesse
sie zu riskieren. In einem Quelltext, der einen Rotor dreht, der
zerbersten kann, ist ein Kommentar, der *fast* das Richtige sagt,
schlechter als ein deutscher, den man uebersetzen laesst.

Was stattdessen getan wurde, damit der Quelltext auch ohne Deutsch
benutzbar ist:

* Jede Datei traegt im Kopf **eine englische Zeile**, die sagt, was
  sie tut.
* Bezeichner, API-Felder und Protokollkennungen sind englisch
  (`throttle`, `release`, `hazard_ack`, `guards.open`).
* [`../docs/Steuerung-API.md`](../docs/Steuerung-API.md) beschreibt
  die Schnittstelle vollstaendig; wer nur anschliessen will, braucht
  den Quelltext nicht.

Wer die Kommentare uebersetzen moechte: gern - aber als eigene Arbeit,
Datei fuer Datei, mit Verstaendnis der Sache. Nicht als Durchlauf.

---

## Ausbaustufen

**Stufe 1** (`esp32_stufe1`, Standard) hat nur Motor und Regler:
Gasvorgabe in Prozent, begrenzt auf die rechnerische Nenndrehzahl,
keine Messwerte. **Stufe 2** (`esp32_stufe2`) bringt Hall, INA226,
ADXL345 (ueber I2C) und DS18B20 und damit PID-Drehzahlregelung und
Resonanzlauf.

Der Code beider Stufen ist derselbe. Die Schalter `WK_WITH_HALL`,
`WK_WITH_INA226`, `WK_WITH_ADXL345` und `WK_WITH_DS18B20` bestimmen
nur, welche Treiber uebersetzt werden und welche Messgroessen die
Steuerung **erwartet** (`lib/core/Features.h`).

Der Unterschied zwischen "nicht vorhanden" und "antwortet nicht" ist
der Kern der Sache: Ein Sensor, der erwartet wird und schweigt, ist
eine Stoerung und verhindert den Betrieb. Ein Sensor, der gar nicht
vorgesehen ist, darf weder Warnung noch Stoerung ausloesen - sonst
waere Stufe 1 nicht bedienbar. Was in Stufe 1 ausfaellt: Drehzahl-
regelung, Resonanzlauf, Ueberdrehzahl-, Ueberstrom-, Vibrations- und
Temperaturabschaltung. Was bleibt: Totmann, Wiederanlaufschutz,
Rampen, Not-Halt, Quittierungszwang und die Gasgrenze.

Der Simulationsbetrieb hebt die Stufe zur Laufzeit auf "alles
vorhanden", weil das Modell alle Groessen liefert - so laesst sich die
Oberflaeche auch in Stufe 1 vollstaendig bedienen und pruefen.

## Warum Arduino-Framework und nicht pures ESP-IDF

Gewaehlt: **Arduino-Framework fuer ESP32 (arduino-esp32 2.0.17, das
seinerseits auf ESP-IDF 4.4 aufsetzt)**, mit direkten ESP-IDF-Aufrufen
dort, wo es auf Zeitverhalten ankommt.

1. **Der Umfang liegt in der Peripherie, nicht im Kern.** Den groessten
   Teil der Arbeit machen Weboberflaeche (HTTP + WebSocket), LittleFS,
   WLAN-Client mit AP-Rueckfall, mDNS und OTA. Dafuer gibt es im
   Arduino-Oekosystem erprobte Bibliotheken (`ESPAsyncWebServer`,
   `LittleFS`, `Update`, `ArduinoOTA`). In reinem ESP-IDF waere das
   deutlich mehr selbstgeschriebener Klebecode - und damit mehr Stellen,
   an denen bei einem selbstgebauten Geraet etwas
   kaputtgehen kann.
2. **Es wird nichts aufgegeben.** arduino-esp32 *ist* eine
   ESP-IDF-Komponente. Alle IDF-Schnittstellen stehen offen und werden
   hier bewusst genutzt: `esp_timer_get_time()` fuer die
   Mikrosekunden-Zeitstempel des Hall-Interrupts, der `ledc`-Treiber
   fuer das Servosignal in Hardware (16 bit -> 0,3 µs Auflösung),
   `spi_master` fuer die 3200-Hz-Abtastung des ADXL345 ueber dessen
   FIFO, FreeRTOS-Tasks mit festen Prioritaeten und Core-Bindung fuer
   die Trennung von Regelung und Netzwerk. Der Regeltakt haengt an
   einem `esp_timer`, nicht an `loop()`.
3. **Die sicherheitsrelevante Logik ist frameworkfrei.** Alles in
   `lib/core/` (PID, Rampen, Sperrbereiche, Sicherheitsueberwachung,
   Resonanzauswertung, Zustandsmaschine, Konfiguration,
   Ereignisprotokoll) ist reines C++17 ohne Arduino- oder
   ESP-Abhaengigkeit und wird auf dem PC per Unit-Test geprueft
   (`pio test -e native`). Die Framework-Wahl ist damit umkehrbar: ein
   spaeterer Wechsel auf pures ESP-IDF betrifft nur `src/hal/` und
   `src/net/`.
4. **Wartbarkeit.** Das Projekt soll von Lehrkraeften und Schuelern
   weitergepflegt werden koennen. Arduino-Code ist dort die bekanntere
   Grundlage.

Gegenargument, das geprueft wurde: Der ESP-IDF-eigene HTTP-Server
(`esp_http_server`) ist sparsamer als `ESPAsyncWebServer`. Das spielt
hier keine Rolle: Von 320 kB RAM sind 16 % belegt, und es ist genau
ein Client (ein Handy) plus spaeter der Messrechner zu versorgen. Die Regelung
laeuft ohnehin in einer eigenen Task auf Core 1, das Netzwerk auf
Core 0.

## Verzeichnisse

```
platformio.ini        Ziele: esp32_stufe1, esp32_stufe2, je mit -ota,
                      und native (Rechnertests)
partitions_4mb.csv    2 OTA-Slots je 1792 kB + LittleFS 384 kB + Coredump
lib/core/             portable Logik ohne Hardwarebezug (host-getestet)
src/hal/              Treiber: ESC, Hall, INA226, ADXL345 (I2C), DS18B20
src/net/              WLAN, Webserver, WebSocket, REST, OTA, CSV
src/main.cpp          Tasks, Verdrahtung der Module, Diagnosekonsole
data/www/             Weboberflaeche (wird nach LittleFS geflasht)
test/test_core/       Unit-Tests fuer lib/core (laufen auf dem PC)
```

Belegung: Stufe 1 60 %, Stufe 2 61 % eines App-Slots; RAM 16 %;
Weboberflaeche 84 kB von 384 kB Dateisystem.

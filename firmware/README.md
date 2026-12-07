# Firmware: Steuerung des Windkanal-Ventilators (ESP32-S3)

PlatformIO-Projekt fuer die Drehzahlregelung, Sicherheitsabschaltung,
Resonanzmessung und Weboberflaeche des Axialventilators.

* Hardware, Schaltplan, Pinbelegung: `../docs/Steuerung-Hardware.md`
* API (REST + WebSocket): `../docs/Steuerung-API.md`
* Inbetriebnahme Schritt fuer Schritt: `../docs/Steuerung-Inbetriebnahme.md`
* Auslegung von Motor, Regelkreis und Messkette:
  `../docs/Auslegungsbericht.md`, Abschnitt 13

```bash
cd firmware
pio run -e esp32s3                    # uebersetzen
pio run -e esp32s3 -t upload          # per USB flashen
pio run -e esp32s3 -t uploadfs        # Weboberflaeche (data/) nach LittleFS
pio test -e native                    # Unit-Tests auf dem PC
```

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
   an denen in einem Schulprojekt etwas kaputtgehen kann.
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
hier keine Rolle - der S3 hat 8 MB PSRAM und es ist genau ein Client
(ein Handy) plus spaeter der Messrechner zu versorgen. Die Regelung
laeuft ohnehin in einer eigenen Task auf Core 1, das Netzwerk auf
Core 0.

## Verzeichnisse

```
platformio.ini        Ziele: esp32s3, esp32s3-ota (OTA-Upload), native (Tests)
partitions_16mb.csv   2 OTA-Slots + LittleFS (8 MB) + Coredump
lib/core/             portable Logik ohne Hardwarebezug (host-getestet)
src/hal/              Treiber: ESC, Hall, INA226, ADXL345, DS18B20, Simulation
src/net/              WLAN, Webserver, WebSocket, REST, OTA, CSV
src/main.cpp          Tasks, Verdrahtung der Module
data/                 Weboberflaeche (wird nach LittleFS geflasht)
test/test_core/       Unit-Tests fuer lib/core (laufen auf dem PC)
```

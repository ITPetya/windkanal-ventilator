# Steuerung: API (REST und WebSocket)

Schnittstelle der Ventilatorsteuerung, damit der Messrechner im
Windkanal spaeter Drehzahlen vorgeben und Messwerte abholen kann.
Dieselbe Schnittstelle benutzt die Weboberflaeche - es gibt keinen
zweiten, bevorzugten Weg.

Basisadresse: `http://windkanal.local/` bzw. `http://<IP>/`
(Port 80, unverschluesseltes HTTP).

---

## 1. Lebenszeichen-Pflicht (gilt auch fuer API-Clients)

> **Kommt von der Bedienoberflaeche oder einem API-Client laenger als
> 2 Sekunden kein Lebenszeichen, faehrt der Motor ueber die Rampe
> herunter und die Steuerung verriegelt mit dem Fehler `watchdog`.**

Das ist keine Nachlaessigkeit, die man abschalten kann, sondern der
Kern der Totmann-Funktion: Wenn das Handy im Taschen landet, das WLAN
abreisst oder das Messprogramm abstuerzt, soll der Ventilator nicht
weiterlaufen.

Lebenszeichen senden - eines von beiden genuegt:

| Weg | Aufruf |
|---|---|
| WebSocket (empfohlen) | `{"t":"hb"}` |
| REST | `POST /api/heartbeat` |

Empfohlener Abstand **500 ms**. Damit liegen vier Lebenszeichen in der
Frist, einzelne verlorene WLAN-Pakete fallen also nicht auf. Jeder
andere Befehl frischt die Frist ebenfalls auf.

Die Frist steht in `limits.watchdog_ms` und laesst sich auf 200 bis
5000 ms setzen - laenger nicht.

---

## 2. Anmeldung

```http
POST /api/login
Content-Type: application/json

{"password": "windkanal"}
```

```json
{"ok": true, "token": "3f0a…", "lifetime_s": 43200,
 "password_is_default": true}
```

Das Token (32 Hexzeichen) gehoert in jede weitere Anfrage:

```http
Authorization: Bearer 3f0a…
```

Alternativ als Parameter `?t=<token>`; das ist nur fuer einfache
Testaufrufe gedacht - ein Token in der Adresszeile landet in
Verlaufslisten und Serverprotokollen.

* Gueltigkeit 12 h, hoechstens 6 Sitzungen gleichzeitig (die aelteste
  faellt heraus).
* Nach **5** Fehlversuchen sind Anmeldungen **30 s** gesperrt
  (HTTP 429).
* `POST /api/logout?t=<token>` beendet eine Sitzung.
* `POST /api/password` mit `{"old": "...", "new": "..."}` aendert das
  Passwort (mindestens 8 Zeichen) und beendet **alle** Sitzungen.

**Beim allerersten Start** gilt das Passwort `windkanal` (ANNAHME).
Die Oberflaeche weist darauf hin, bis es geaendert wurde;
`password_is_default` im Status sagt dasselbe maschinenlesbar.

### Was dieser Schutz nicht leistet

Die Verbindung ist **unverschluesseltes HTTP**. Passwort und Token
gehen im Klartext ueber das WLAN. Das ist eine bewusste Entscheidung:
TLS auf dem ESP32 bedeutet selbstsignierte Zertifikate, Warnseiten im
Browser und deutlich mehr Rechenzeit - bei einem Geraet im abgegrenzten
Schulnetz steht der Aufwand in keinem Verhaeltnis. Der Zugriffsschutz
verhindert versehentliche und neugierige Zugriffe, **keinen Angreifer
im selben Netz**. Wer das braucht, haengt die Steuerung in ein eigenes
WLAN oder VLAN.

Die eigentliche Sicherheit der Anlage haengt nicht an diesem Schutz: Der
Not-Aus wirkt netzseitig und vollkommen unabhaengig von der Firmware,
und nach jedem Neustart ist der Motor gesperrt.

---

## 3. WebSocket

```
ws://<host>/ws
```

Nach dem Verbindungsaufbau schickt der Server
`{"t":"hello","auth_required":true}`. Die **erste** Nachricht des
Clients muss die Anmeldung sein:

```json
{"t": "auth", "token": "3f0a…"}
```

Antwort `{"t":"auth","ok":true}`, danach einmal der vollstaendige
Status. Ohne Anmeldung wird keine Nachricht ausgefuehrt, auch kein
Lebenszeichen.

### Client -> Server

| Nachricht | Wirkung |
|---|---|
| `{"t":"hb"}` | Lebenszeichen |
| `{"t":"sp","v":5500}` | Solldrehzahl in 1/min |
| `{"t":"th","v":40}` | Gasvorgabe in % (nur Betriebsart `throttle`) |
| `{"t":"stop"}` | Stopp ueber die Rampe |
| `{"t":"estop"}` | Not-Halt: sofort Leerlaufsignal, verriegelt |

Abgelehnte Befehle kommen als `{"t":"ack","ok":false,"error":"…"}`
zurueck. Angenommene Befehle werden nicht einzeln bestaetigt - die
Wirkung ist im naechsten Telemetriepaket zu sehen.

### Server -> Client

* `{"t":"tel", …}` - Messwerte, Standard 10 Hz
  (`net.telemetry_hz`, 1 bis 25)
* `{"t":"ev","items":[…]}` - neue Ereignisse, sobald sie entstehen
* `{"t":"status", …}` - wie `tel`, zusaetzlich `blocked`,
  `password_is_default`, `simulate`, `clients`

---

## 4. Telemetriefelder

| Feld | Einheit | Bedeutung |
|---|---|---|
| `ms` | ms | Laufzeit seit dem Start |
| `state` | | `locked`, `arming`, `ready`, `running`, `stopping`, `fault` |
| `mode` | | `speed` (Drehzahlregelung) oder `throttle` (Gasvorgabe) |
| `enabled` | | Freigabe erteilt |
| `test_mode` | | Ueberdrehzahl-Pruefmodus freigeschaltet |
| `sweep` | | Resonanzlauf fuehrt den Sollwert |
| `n_req` | 1/min | Wunsch des Bedieners |
| `n_set` | 1/min | nach Begrenzung und Sperrbereichskorrektur |
| `n_cmd` | 1/min | Ausgang der Rampe = Fuehrungsgroesse des PID |
| `n_act` | 1/min | Istdrehzahl (0, wenn `n_valid` false) |
| `n_valid` | | Hall-Signal vorhanden |
| `n_limit` | 1/min | aktuelle Hoechstdrehzahl |
| `n_trip` | 1/min | Abschaltdrehzahl (= Grenze + 5 %) |
| `thr` | % | Stellwert an den Regler |
| `thr_req` | % | gewuenschte Gasvorgabe (Betriebsart `throttle`) |
| `esc_us` | µs | ausgegebene Pulsbreite (1000 = Leerlauf) |
| `u`, `i`, `p` | V, A, W | INA226 |
| `pwr_valid` | | INA226 antwortet |
| `vib` | g | Effektivwert, Vektorbetrag, ohne Gleichanteil |
| `vib_peak` | g | Spitzenwert im Fenster |
| `vib_o1` | g | Amplitude bei Drehfrequenz (Unwucht) |
| `vib_ob` | g | Amplitude bei Schaufelpassierfrequenz (9. Ordnung) |
| `vib_valid` | | Analysefenster vorhanden |
| `temp` | °C | DS18B20 |
| `temp_valid` | | Fuehler antwortet |
| `estop_ok` | | Not-Aus-Rueckmeldung in Ruhe |
| `warn` | Bitmaske | s. Abschnitt 5 |
| `adj` | | Sollwert lag in einem Sperrbereich und wurde verschoben |
| `trav` | | Sperrbereich wird gerade durchfahren |
| `arm_ms` | ms | Restzeit des Arming |
| `hb_ms` | ms | Alter des letzten Lebenszeichens |
| `fault` | | `none` oder Fehlerkennung (Abschnitt 6) |
| `fault_text`, `fault_value`, `fault_limit`, `fault_sev` | | nur bei Fehler |
| `pid` | | `{ff, p, i, d, sat}` - Anteile in % Gas |
| `sweep_state` | | `{phase, progress, step, steps, n}` |

---

## 5. Warnbits (`warn`)

| Bit | Wert | Bedeutung |
|---|---|---|
| 0 | 1 | Vibration ueber der Warnschwelle |
| 1 | 2 | Temperatur ueber der Warnschwelle |
| 2 | 4 | Strom ueber der Warnschwelle |
| 3 | 8 | Sollwert lag in einem Sperrbereich |
| 4 | 16 | Sperrbereich wird durchfahren |
| 5 | 32 | kein Vibrationssensor |
| 6 | 64 | keine Leistungsmessung |
| 7 | 128 | kein Temperaturfuehler |
| 8 | 256 | Pruefmodus freigeschaltet |
| 9 | 512 | Simulationsbetrieb |

---

## 6. Fehlerkennungen und Reaktion

| `fault` | Schwere | Reaktion | Ausloeser |
|---|---|---|---|
| `estop` | hart | sofort Leerlauf | Not-Aus-Rueckmeldung offen |
| `overspeed` | hart | sofort Leerlauf | Drehzahl > Grenze + 5 % |
| `vibration_trip` | hart | sofort Leerlauf | RMS > `vib_rms_trip_g` |
| `vibration_jump` | hart | sofort Leerlauf | Anstieg > `vib_jump_g` im Fenster |
| `overcurrent` | hart | sofort Leerlauf | Strom > `current_trip_a` |
| `hall_lost` | hart | sofort Leerlauf | kein Drehzahlsignal bei laufendem Motor |
| `manual_stop` | hart | sofort Leerlauf | Not-Halt in der Oberflaeche |
| `overtemp` | weich | Rampe auf null | Temperatur > `temp_trip_c` |
| `undervoltage` | weich | Rampe auf null | Spannung < `voltage_min_v` |
| `overvoltage` | weich | Rampe auf null | Spannung > `voltage_max_v` |
| `watchdog` | weich | Rampe auf null | kein Lebenszeichen |
| `sensor_fail` | weich | Rampe auf null | Messkette antwortet nicht mehr |

**Hart** heisst: im selben Regeltakt 1000 µs, kein Rampenlauf.
**Weich** heisst: die Rampe faehrt mit `ramp.down_rpm_s` auf null,
danach wird verriegelt. In beiden Faellen braucht es anschliessend
`clear_fault` **und** eine neue `enable` - eine Stoerung quittiert sich
nie von selbst.

---

## 7. REST-Endpunkte

Alle Antworten sind JSON (`Content-Type: application/json`). Fehler
kommen als `{"ok":false,"error":"Klartext"}` mit passendem Statuscode:
`400` falsche Anfrage, `401` nicht angemeldet, `409` im jetzigen
Zustand nicht erlaubt, `429` Anmeldung gesperrt, `503` Steuerung belegt.

### Lesen

| Endpunkt | Inhalt |
|---|---|
| `GET /api/status` | Telemetrie + Sperrbereiche + Hinweise |
| `GET /api/info` | Firmware, Chip, Netz, Sensordiagnose, Laufzeitzaehler |
| `GET /api/config` | vollstaendige Konfiguration **ohne** Geheimnisse |
| `GET /api/limits` | nur der Block `limits` |
| `GET /api/blocked` | Sperrbereiche + `n_min`, `n_max`, `n_max_test`, `snap_margin` |
| `GET /api/events?since=N` | Ereignisse mit `seq > N`, neueste zuerst |
| `GET /api/events.log` | Ereignisdatei als Text (Download) |
| `GET /api/resonance` | letzter Resonanzlauf (Stufen + Baender) |
| `GET /api/spectrum` | Amplitudenspektrum des letzten Fensters bis 1200 Hz: `amp[]`, `bin_hz`, `fs_hz` |
| `GET /api/data.csv` | Messdaten des Ringpuffers als CSV (Download) |

### Befehle

```http
POST /api/command
Authorization: Bearer <token>
Content-Type: application/json

{"cmd": "setpoint", "value": 5500}
```

| `cmd` | Parameter | Wirkung |
|---|---|---|
| `enable` | – | Freigabe erteilen (-> `arming`) |
| `disable` | – | Freigabe zurueckziehen |
| `start` | – | nur aus `ready` |
| `stop` | – | Rampe auf null |
| `estop` | – | sofort Leerlaufsignal, verriegelt |
| `clear_fault` | – | quittieren (-> `locked`) |
| `setpoint` | `value` 1/min | Solldrehzahl |
| `throttle` | `value` % | Gasvorgabe (nur `mode=throttle`) |
| `mode` | `value` `speed`\|`throttle` | nur im Stillstand |
| `test_mode` | `value` bool, `confirm` | Ueberdrehzahl, s. unten |
| `simulate` | `value` bool | Simulationsbetrieb, nur im Stillstand |

**Pruefmodus:** `{"cmd":"test_mode","value":true,"confirm":"UEBERDREHZAHL"}`.
Ohne das genaue Bestaetigungswort wird abgelehnt, ebenso im Lauf oder
bei anliegender Stoerung. Der Pruefmodus faellt beim Quittieren einer
Stoerung automatisch weg.

### Einstellungen

```http
POST /api/config
{"ramp": {"up_rpm_s": 400}, "limits": {"temp_trip_c": 68}}
```

Teilangaben genuegen - alles, was fehlt, bleibt unveraendert. Danach
wird validiert und gespeichert. Die Antwort enthaelt `notes` mit allem,
was die Firmware begrenzt hat:

```json
{"ok": true, "notes": ["n_max_test begrenzt", "ramp.traverse auf ramp.up angehoben"]}
```

Nur im Stillstand erlaubt (sonst `409`).

### Sperrbereiche

```http
POST /api/blocked
{"action": "add", "lo": 2800, "hi": 3400, "label": "Gehaeuseresonanz"}
```

| `action` | Parameter |
|---|---|
| `add` | `lo`, `hi`, `label` |
| `update` | `index`, `lo`, `hi`, `label` |
| `delete` | `index` |
| `clear_auto` | – (nur die aus dem Resonanzlauf) |
| `clear_all` | – |

Antwort ist die bereinigte Liste. Hoechstens 12 Baender; ueberlappende
und solche mit weniger als 50 1/min Abstand werden verschmolzen, weil
dazwischen kein Sollwert mit Sicherheitsabstand liegen koennte.

### Resonanzlauf

```http
POST /api/resonance
{"action": "start", "n_from": 1500, "n_to": 6000}
```

| `action` | Wirkung |
|---|---|
| `start` | Lauf beginnen (`n_from`/`n_to` optional) |
| `abort` | geregelt abbrechen; die bisherigen Stufen bleiben erhalten |
| `apply` | gefundene Baender uebernehmen, `replace` (Standard true) loescht die alten automatischen |

Die Uebernahme ist **immer** ein eigener Schritt. Ein Lauf veraendert
die Sperrbereiche nie von selbst.

### Firmware und System

| Endpunkt | Wirkung |
|---|---|
| `POST /api/ota` | Firmware (`multipart/form-data`, Feld `file`) |
| `POST /api/ota/fs` | Weboberflaeche (`littlefs.bin`) |
| `POST /api/restart` | Neustart |

OTA wird abgelehnt, wenn der Motor nicht `locked` oder `fault` ist.
Vor dem Schreiben wird das Leerlaufsignal gesetzt. Nach Erfolg startet
das Geraet neu. Alternativ `pio run -e esp32s3-ota -t upload`
(ArduinoOTA, Passwort aus `net.ota_pass`).

---

## 8. CSV-Format

`GET /api/data.csv` liefert den Ringpuffer (Standard 6000 Zeilen, bei
10 Hz also 10 Minuten). Trennzeichen **Semikolon**, Dezimaltrenner
**Punkt**, erste Zeile `sep=;` fuer Excel mit deutscher
Laendereinstellung.

```
sep=;
uptime_s;zeit_unix_ms;n_soll_rpm;n_fuehrung_rpm;n_ist_rpm;gas_pct;
spannung_V;strom_A;leistung_W;vib_rms_g;vib_o1_g;vib_schaufel_g;
temp_C;zustand;betriebsart;stoerung
```

`zeit_unix_ms` ist 0, solange keine Uhrzeit per SNTP geholt werden
konnte (im Betrieb am eigenen Zugangspunkt der Normalfall) - dann gilt
`uptime_s`.

---

## 9. Beispiel: Kennlinienmessung vom Messrechner

Python 3, nur `requests` und `websocket-client`. Zeigt den
vollstaendigen Ablauf einschliesslich Lebenszeichen in einem eigenen
Thread.

```python
import json, threading, time
import requests
from websocket import create_connection          # pip install websocket-client

HOST = "windkanal.local"
PASSWORD = "windkanal"

s = requests.Session()
token = s.post(f"http://{HOST}/api/login",
               json={"password": PASSWORD}).json()["token"]
s.headers["Authorization"] = f"Bearer {token}"

ws = create_connection(f"ws://{HOST}/ws", timeout=5)
ws.send(json.dumps({"t": "auth", "token": token}))

stop = threading.Event()

def heartbeat():
    """PFLICHT: alle 500 ms, sonst faehrt der Motor nach 2 s herunter."""
    while not stop.is_set():
        ws.send(json.dumps({"t": "hb"}))
        stop.wait(0.5)

threading.Thread(target=heartbeat, daemon=True).start()

def cmd(**kw):
    r = s.post(f"http://{HOST}/api/command", json=kw)
    if r.status_code != 200:
        raise RuntimeError(f"{kw} abgelehnt: {r.json().get('error')}")

def status():
    return s.get(f"http://{HOST}/api/status").json()

def warte_auf(bedingung, timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = status()
        if st["fault"] != "none":
            raise RuntimeError("Stoerung: " + st.get("fault_text", st["fault"]))
        if bedingung(st):
            return st
        time.sleep(0.3)
    raise TimeoutError

try:
    cmd(cmd="enable")
    warte_auf(lambda st: st["state"] == "ready")      # Arming, etwa 3 s
    cmd(cmd="setpoint", value=3500)
    cmd(cmd="start")

    for n_soll in (3500, 4500, 5500):
        cmd(cmd="setpoint", value=n_soll)
        st = warte_auf(lambda st: abs(st["n_act"] - st["n_set"]) < 25
                                  and st["n_cmd"] >= st["n_set"] - 1,
                       timeout=90)
        if st["adj"]:
            print(f"  Hinweis: {n_soll} lag im Sperrbereich, "
                  f"gefahren wird {st['n_set']:.0f}")
        time.sleep(5)                                  # einschwingen lassen
        st = status()
        print(f"n={st['n_act']:7.0f} 1/min  "
              f"P={st['p']:6.1f} W  I={st['i']:5.2f} A  "
              f"vib={st['vib']:.3f} g  T={st['temp']:.1f} C")
        # hier die Drosselblende wechseln und erneut messen

    cmd(cmd="stop")
    warte_auf(lambda st: st["state"] in ("ready", "locked"), timeout=60)

    with open("messdaten.csv", "wb") as f:
        f.write(s.get(f"http://{HOST}/api/data.csv").content)
finally:
    # Aufraeumen: Freigabe zurueck, dann Lebenszeichen einstellen.
    try:
        cmd(cmd="stop")
        cmd(cmd="disable")
    finally:
        stop.set()
        ws.close()
```

### Was ein Client beachten muss

1. **Lebenszeichen in einem eigenen Thread oder Timer**, nicht im
   Messablauf. Ein `time.sleep(10)` im Hauptprogramm ohne laufendes
   Lebenszeichen faehrt den Ventilator herunter.
2. **Nach `setpoint` nicht blind weiterrechnen.** Liegt der Wunschwert
   in einem Sperrbereich, faehrt die Steuerung die naechste zulaessige
   Drehzahl und setzt `adj`. Der wirklich gefahrene Wert steht in
   `n_set`.
3. **`fault` bei jeder Abfrage pruefen.** Eine Abschaltung ist kein
   Verbindungsfehler, sondern eine normale Antwort.
4. **Nicht parallel zur Weboberflaeche steuern.** Lesen geht
   gleichzeitig; wer den Sollwert setzt, sollte einer sein.
5. **`409` ist kein Fehler des Clients**, sondern bedeutet "im jetzigen
   Zustand nicht erlaubt" (z. B. `start` ohne Freigabe). Der Text in
   `error` sagt, was fehlt.

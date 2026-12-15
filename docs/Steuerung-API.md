# Steuerung: API (REST und WebSocket)

Schnittstelle der Ventilatorsteuerung, damit der Messrechner im
Windkanal spaeter Drehzahlen vorgeben und Messwerte abholen kann.
Dieselbe Schnittstelle benutzt die Weboberflaeche - es gibt keinen
zweiten, bevorzugten Weg.

Basisadresse: `http://windkanal.local/` bzw. `http://<IP>/`
(Port 80, unverschluesseltes HTTP).

> **Ausbaustufe zuerst abfragen.** In Stufe 1 hat die Anlage nur Motor
> und Regler: keine Drehzahlmessung, keine Strom-, Vibrations- und
> Temperaturmessung. Ein Client, der blind `setpoint` schickt, bekommt
> dort eine Ablehnung. Welche Groessen es gibt, steht im Block
> `features` von `GET /api/status` und `GET /api/info` - s.
> Abschnitt 4a.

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

**Ab Werk** gilt das Passwort `windkanal` (Abschnitt 7d). Die
Oberflaeche weist darauf hin, bis es geaendert wurde;
`password_is_initial` im Status sagt dasselbe maschinenlesbar. Eine
Sperre ist damit nicht verbunden.

### Was dieser Schutz nicht leistet

Die Verbindung ist **unverschluesseltes HTTP**. Passwort und Token
gehen im Klartext ueber das WLAN. Das ist eine bewusste Entscheidung:
TLS auf dem ESP32 bedeutet selbstsignierte Zertifikate, Warnseiten im
Browser und deutlich mehr Rechenzeit - bei einem Geraet in einem
abgegrenzten lokalen Netz steht der Aufwand in keinem Verhaeltnis. Der Zugriffsschutz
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
| `n_act` | 1/min | Istdrehzahl (0, wenn `n_valid` false; in Stufe 1 immer 0) |
| `n_valid` | | Hall-Signal vorhanden |
| `n_limit` | 1/min | aktuelle Hoechstdrehzahl |
| `n_trip` | 1/min | Abschaltdrehzahl (= Grenze + 5 %) |
| `thr` | % | Stellwert an den Regler |
| `thr_req` | % | gewuenschte Gasvorgabe (Betriebsart `throttle`) |
| `thr_limit` | % | gerechnete Gasgrenze, s. Abschnitt 4b |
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
| `vib_blade_valid` | | Schaufelordnung wurde wirklich gemessen; false heisst, `vib_ob` ist 0 und **keine Messung** (s. Abschnitt 4c) |
| `warn` | Bitmaske | s. Abschnitt 5 |
| `adj` | | Sollwert lag in einem Sperrbereich und wurde verschoben |
| `trav` | | Sperrbereich wird gerade durchfahren |
| `arm_ms` | ms | Restzeit des Arming |
| `hb_ms` | ms | Alter des letzten Lebenszeichens |
| `fault` | | `none` oder Fehlerkennung (Abschnitt 6) |
| `fault_text`, `fault_value`, `fault_limit`, `fault_sev` | | nur bei Fehler |
| `pid` | | `{ff, p, i, d, sat}` - Anteile in % Gas |
| `sweep_state` | | `{phase, progress, step, steps, n}` |
| `boot_id` | | Kennung dieses Starts, aendert sich bei **jedem** Neustart |
| `uptime_s` | s | Laufzeit seit dem Start, in Sekunden |

In Stufe 1 bleiben `n_act`, `u`, `i`, `p`, `vib*` und `temp` bei 0 und
die zugehoerigen `*_valid` bei `false`. **Diese Nullen sind keine
Messwerte.** Ein Client stellt sie nicht dar und speichert sie nicht
als Messung; `features` sagt vorher, was es gibt.

---

## 4a. Ausbaustufe (`features`)

```json
"features": {
  "stage": 1, "speed": false, "power": false, "vibration": false,
  "temperature": false, "speed_control": false, "resonance": false,
  "blade_order": false, "simulate": false
}
```

| Feld | Bedeutung |
|---|---|
| `stage` | Nummer der Ausbaustufe aus der Build-Option (1 oder 2) |
| `speed` | Hall-Sensor vorhanden, also `n_act` ist eine Messung |
| `power` | INA226 vorhanden (`u`, `i`, `p`) |
| `vibration` | ADXL345 vorhanden (`vib`, `vib_o1`) |
| `temperature` | DS18B20 vorhanden (`temp`) |
| `speed_control` | Betriebsart `speed` und `setpoint` sind moeglich |
| `resonance` | Resonanzlauf ist moeglich (braucht `speed` und `vibration`) |
| `blade_order` | Schaufelordnung ist aliasfrei messbar (ueber I2C nie) |
| `simulate` | Simulationsbetrieb; alle Groessen kommen aus einem Modell |

Im **Simulationsbetrieb** sind alle Felder `true`, weil das Modell
alles liefert. Das ist beabsichtigt: So laesst sich ein Client ohne
Hardware vollstaendig entwickeln und pruefen. `simulate` sagt, dass
die Zahlen gerechnet sind - ein Messprogramm sollte sie nicht als
Messergebnis ablegen.

**Im Simulationsbetrieb bleibt der Reglerausgang im Leerlauf**
(1000 µs); ein angeschlossener Motor laeuft nicht an. Das ist keine
Einschraenkung, sondern Voraussetzung: Drehzahl, Strom, Vibration und
Temperatur kommen aus dem Modell, also wuerden Ueberdrehzahl-,
Ueberstrom-, Vibrations- und Temperaturabschaltung einen wirklich
laufenden Motor nicht schuetzen. Alles andere laeuft vollstaendig -
Zustandsmaschine, Rampen, Regler, Abschaltungen, Totmann, Oberflaeche
und diese Schnittstelle. In der Telemetrie zeigt `thr` den gerechneten
Stellwert und `esc_us` den echten Pinzustand (1000); die Abweichung
ist der verlaesslichste Hinweis, dass nichts hinausgeht.

Was in Stufe 1 abgelehnt wird (jeweils `409` mit Klartext):

| Befehl | Grund |
|---|---|
| `setpoint` | "keine Drehzahlmessung vorhanden - Gasvorgabe benutzen (Ausbaustufe 1)" |
| `mode` = `speed` | "ohne Drehzahlmessung ist nur Gasvorgabe moeglich (Ausbaustufe 1)" |
| `POST /api/resonance` | "Resonanzlauf braucht Drehzahl- und Vibrationsmessung (Ausbaustufe 2)" |

Unveraendert wirksam bleiben in **jeder** Stufe: Lebenszeichen-Pflicht,
Freigabe nach jedem Neustart, Rampen, Not-Halt und Quittierungszwang.

---

## 4b. Gasgrenze und Drehzahl in Stufe 1

Ohne Drehzahlmessung laesst sich eine Ueberdrehzahl nicht **erkennen**,
nur **verhindern**. Dafuer gibt es die Gasgrenze. Sie wird aus der
Leerlaufbeziehung des Motors gerechnet:

```
n = KV * U * Gas/100        ->      Gas = 100 * n / (KV * U)
```

Mit KV = 320 1/min/V, U = 24 V und der Nenndrehzahl 5500 1/min ergibt
das **71,6 %** (Pulsbreite 1716 µs). Im Pruefmodus gilt der
1,2-fache Wert, **85,9 %**.

Diese Beziehung gilt **ohne Last** und liefert damit die hoechste
Drehzahl, die eine Gasstellung ueberhaupt erzeugen kann. Mit Laufrad
wird es weniger. Die Grenze irrt also nach unten, nicht nach oben -
die Nenndrehzahl kann rechnerisch nicht ueberschritten werden, der
Ventilator erreicht sie bei dieser Gasstellung aber womoeglich noch
nicht ganz.

Die Werte stehen in `GET /api/info` als `throttle_limit_pct` und
`throttle_limit_test_pct`, und laufend in der Telemetrie als
`thr_limit`. Ein Gaswunsch darueber wird mit `409` abgelehnt.

**Eine aus `thr` zurueckgerechnete Drehzahl ist keine Messung.** Wer
sie trotzdem braucht (etwa fuer die Achsenbeschriftung eines
Diagramms), nimmt die Kennlinie aus `GET /api/config` (`curve`, s.
unten) und kennzeichnet den Wert als gerechnet. Fehlt die Kennlinie,
bleibt `n ~ KV * U * thr/100`.

### Totband und gemessene Kennlinie

Seit der Messung vom 14.12.2026 (BULLET 4108-320, **ohne Laufrad**)
kennt die Konfiguration drei weitere Werte unter `limits` und eine
Tabelle `curve`:

| Feld | Vorgabe | Bedeutung |
|---|---|---|
| `limits.throttle_min_run_pct` | 10,0 | Unter diesem Gas steht der Motor. Ein Gaswunsch dazwischen wird als **0 uebernommen**, nicht abgelehnt. |
| `limits.throttle_start_pct` | 12,0 | Anlaufschwelle. Beim Start springt der Stellwert kurz hierher. |
| `limits.throttle_start_kick_ms` | 500 | Wie lange dieser Stoss gehalten wird. |
| `curve` | 2 Punkte | Stuetzpunkte `[{"pct":35.0,"rpm":2400.0},{"pct":71.5,"rpm":5421.0}]`, linear interpoliert. |

Fuer einen Messrechner heisst das:

* Ein Gaswunsch von z. B. `4.0` wird mit `{"ok":true}` quittiert,
  fuehrt aber zu **Stillstand**. Wer eine Kennlinie faehrt, beginnt
  bei `throttle_min_run_pct`, nicht bei 0. Die Telemetrie zeigt das
  auch: `thr_req` steht danach auf `0`, nicht auf `4`.
* Unmittelbar nach `start` steht fuer die Dauer von
  `throttle_start_kick_ms` ein hoeherer Stellwert an als vorgegeben.
  Messpunkte aus dieser halben Sekunde gehoeren nicht in die Auswertung
  (ohnehin gilt die uebliche Einschwingzeit).
* `curve` darf ergaenzt werden (bis 12 Punkte, aufsteigend nach `pct`,
  doppelte `pct` werden abgewiesen). Beim Schreiben ersetzt eine
  mitgesendete `curve` die ganze Tabelle.

> **Die Kennlinie veraendert die Gasgrenze nicht.** Sie wuerde fuer
> 5500 1/min rund 72,5 % vorschlagen - mehr als die gerechneten
> 71,6 %. Eine Messung ohne Last darf eine Sicherheitsgrenze nicht
> anheben; die Grenze bleibt deshalb bei 71,6 %. Hochgerechnet waeren
> **Vollgas rund 7800 1/min**, weit ueber der Pruefdrehzahl von 6600,
> fuer die das Containment ausgelegt ist.

---

## 4c. Ordnungen und Nyquist

In Stufe 2 haengt der ADXL345 ueber die 8-polige GX12 am **I2C-Bus**;
mehr als 800 Hz Abtastung sind damit nicht uebertragbar
(`docs/Steuerung-Hardware.md`, Abschnitt 4.4). Nyquist liegt also bei
400 Hz, und bei Nenndrehzahl (Drehfrequenz 91,7 Hz) sind die
**Ordnungen 1 bis 4** messbar.

Die Schaufelpassierfrequenz - 9. Ordnung, 825 Hz - ist **nicht**
messbar. Die Firmware liefert dafuer 0 und setzt `vib_blade_valid` auf
`false`, statt einen gefalteten Wert zurueckzugeben, der wie eine
Messung aussaehe. `features.blade_order` sagt es vorher.

`GET /api/spectrum` liefert `fs_hz`; alles oberhalb von `fs_hz/2` im
Spektrum ist Aliasing und nicht auswertbar.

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
| `overspeed` | hart | sofort Leerlauf | Drehzahl > Grenze + 5 % (nur mit Drehzahlmessung) |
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

Es gibt **keinen** Fehlercode fuer den Not-Aus. Der Not-Aus ist ein
Zwischenstecker in der Netzzuleitung: Loest er aus, ist die ganze
Anlage stromlos, der ESP32 eingeschlossen - es ist niemand mehr da,
der eine Meldung abgeben koennte. Ein Client erkennt den Not-Aus
daran, dass die Verbindung abbricht, und findet die Steuerung danach
im Zustand `locked` wieder (Wiederanlaufschutz).

In Stufe 1 koennen `overspeed`, `hall_lost`, `vibration_*`,
`overcurrent`, `overtemp` und die Spannungsfehler nicht auftreten -
die zugehoerigen Sensoren sind nicht vorgesehen und loesen deshalb
auch keinen `sensor_fail` aus. Es bleiben `watchdog` und
`manual_stop`.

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
| `GET /api/info` | Firmware, Chip, Netz, Sensordiagnose, Laufzeitzaehler, `stage`, `features`, `throttle_limit_pct`, `throttle_limit_test_pct` |
| `GET /api/config` | vollstaendige Konfiguration **ohne** Geheimnisse |
| `GET /api/limits` | nur der Block `limits` |
| `GET /api/blocked` | Sperrbereiche + `n_min`, `n_max`, `n_max_test`, `snap_margin` |
| `GET /api/events?since=N` | Ereignisse mit `seq > N`, neueste zuerst |
| `GET /api/events.log` | Ereignisdatei als Text (Download) |
| `GET /api/resonance` | letzter Resonanzlauf (Stufen + Baender) |
| `GET /api/spectrum` | Amplitudenspektrum des letzten Fensters bis 1200 Hz: `amp[]`, `bin_hz`, `fs_hz` |
| `GET /api/data.csv` | Messdaten des Ringpuffers als CSV (Download) |
| `GET /api/alive` | **ohne Anmeldung**: `boot_id`, `uptime_s`, `cause`, `cause_text`, `restarts` |
| `GET /api/info` | zusaetzlich `display_keys` (Kennungen und Beschriftungen der Anzeige) |

### Befehle

```http
POST /api/command
Authorization: Bearer <token>
Content-Type: application/json

{"cmd": "setpoint", "value": 5500}
```

| `cmd` | Parameter | Wirkung |
|---|---|---|
| `enable` | – | Freigabe erteilen (-> `arming`). **Mit Anzeige abgelehnt**, s. Abschnitt 7a |
| `request_release` | `who` (optional) | Freigabe **anfordern**; bestaetigt wird am Geraet |
| `confirm_release` | – | nur bei `release.allow_without_display` |
| `reject_release` | – | nur bei `release.allow_without_display` |
| `disable` | – | Freigabe zurueckziehen |
| `start` | – | nur aus `ready` |
| `stop` | – | Rampe auf null |
| `estop` | – | sofort Leerlaufsignal, verriegelt |
| `clear_fault` | – | quittieren (-> `locked`) |
| `setpoint` | `value` 1/min | Solldrehzahl, Gleitkommazahl |
| `throttle` | `value` % | Gasvorgabe (nur `mode=throttle`), Gleitkommazahl, Auflösung 0,1 % (s. Abschnitt 8a) |
| `mode` | `value` `speed`\|`throttle` | nur im Stillstand |
| `test_mode` | `value` bool, `confirm` | Ueberdrehzahl, s. unten |
| | | in Stufe 1 hebt er allein die Gasgrenze; **es wird dabei keine Drehzahl ueberwacht** |
| `simulate` | `value` bool | Simulationsbetrieb, nur im Stillstand; **der Reglerausgang bleibt dabei im Leerlauf**, und die Einstellung wird mitgespeichert (ueberdauert den Neustart) |

Bei `setpoint` und `throttle` muss `value` eine **Zahl** sein. Eine Zahl
in Anfuehrungszeichen oder ein fehlendes Feld werden mit `409` und
`value fehlt oder ist keine Zahl` abgelehnt, nicht als 0 gelesen.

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
das Geraet neu. Alternativ `pio run -e esp32_stufe1-ota -t upload`
(ArduinoOTA, Passwort aus `net.ota_pass`).

---

## 7a. Freigabe mit Bestaetigung am Geraet

Seit Dezember 2026 gibt es am Steuerkasten eine Anzeige. In einem
Programm **mit** Anzeige (`esp32_display`) aendert sich, wie eine
Freigabe zustande kommt:

```
  Weboberflaeche              Anzeige am Kasten
  oder Messrechner

  request_release   ───────►  blinkende Nachfrage
                              "Freigabe anfordern von <wer>"
                              [Bestaetigen]  [Ablehnen]
                                     │
                              ◄──────┘
  Freigabe erteilt
  start ...
                              alle 5 min erneut nachfragen
```

**Warum getrennt:** Die Bestaetigung bezeugt, dass jemand am Geraet
steht und hinsieht - dass der Kanal frei ist, das Gitter sitzt und
niemand die Haende drin hat. Diese Aussage kann nur treffen, wer dort
steht. Ein Client kann sie nicht ersetzen, und deshalb gibt es auch
keinen Befehl, der sie ersetzt.

**Stopp hat immer Vorrang**, aus jedem Zustand, von ueberall. Nur das
Anfahren braucht zwei Beteiligte.

### Zustaende (`release.state` in der Telemetrie)

| Wert | Bedeutung | Frist |
|---|---|---|
| `no_job` | nichts angefordert | – |
| `requested` | Anzeige fragt nach | 60 s |
| `granted_idle` | freigegeben, Ventilator steht | 60 s zum Anfahren |
| `granted_running` | laeuft | 5 min bis zur Nachbestaetigung |
| `reconfirm` | Nachfrage laeuft, Ventilator laeuft weiter | 30 s |
| `lapsing` | Freigabe erloschen, faehrt mit **normaler Rampe** herunter | – |

### Der Block `release` in der Telemetrie

```json
"release": {
  "state": "granted_running",
  "text": "LAEUFT",
  "granted": true,
  "active": true,
  "remaining_ms": 183000,
  "display": true,
  "no_display_ok": false,
  "last_end": "none"
}
```

| Feld | Bedeutung |
|---|---|
| `active` | ob die Freigabe ueber die Anzeige laeuft (Bauoption) |
| `granted` | darf gefahren werden |
| `remaining_ms` | Restzeit der laufenden Frist |
| `display` | meldet sich die Anzeige |
| `no_display_ok` | `release.allow_without_display` ist an |
| `last_end` | warum die letzte Freigabe endete (s. unten) |
| `prompt` | nur waehrend einer Nachfrage: `{reconfirm, remaining_ms, who}` |

Enden (`last_end`): `rejected`, `request_expired`, `idle_expired`,
`not_reconfirmed`, `stopped_by_web`, `fault`, `display_lost`,
`restart`.

### Was ein Messrechner beachten muss

* **`enable` wird abgelehnt**, mit Klartext und Hinweis auf
  `request_release`. Das ist Absicht: Den Befehl stillschweigend
  anders zu verstehen waere schlechter als eine Ablehnung, die sagt,
  was sich geaendert hat.
* **Nach `request_release` wartet man**, bis `release.granted` true
  ist - hoechstens 60 s. Wird es das nicht, steht in `last_end`, ob
  jemand abgelehnt hat (`rejected`) oder niemand hingesehen hat
  (`request_expired`). Das sind verschiedene Vorgaenge und sollten im
  Messprotokoll verschieden stehen.
* **Anfahren innerhalb von 60 s.** Danach verfaellt die Freigabe
  (`idle_expired`) und muss neu angefordert werden.
* **Alle 5 Minuten geht die Freigabe in `reconfirm`.** Der Ventilator
  laeuft weiter, es ist kein Fehler. Wird nicht bestaetigt, geht es in
  `lapsing` und der Ventilator faehrt herunter - mit der normalen
  Rampe, nicht als Notbremsung. Ein Messlauf, der laenger als 5 min
  dauern soll, braucht also jemanden am Kasten, oder eine groessere
  `release.running_ms` (hoechstens 10 min).
* **`release.active` lesen**, bevor man sich darauf einrichtet. In
  einem Programm ohne Anzeige ist es `false`, und `enable` gilt wie
  frueher.
* **Fallen `display` auf false**, ist Schluss: Ohne Anzeige kann
  niemand bestaetigen. Ein laufender Ventilator faehrt herunter.

### `request_release`

```http
POST /api/command
{"cmd": "request_release", "who": "Messrechner Labor 2"}
```

`who` erscheint auf der Anzeige. Ohne Angabe steht dort die Adresse im
Netz (`Geraet 192.168.1.42`). Es gibt keine Benutzerverwaltung - einen
Namen zu erfinden waere die schlechtere Auskunft, sie saehe nach
Wissen aus, das niemand hat.

Ablehnungen: `409` mit Klartext, wenn eine Anforderung laeuft, eine
Freigabe besteht, oder die Anzeige sich nicht meldet.

---

## 7b. Berstgefahr: `hazard_ack`

`request_release` wird **abgelehnt**, wenn das Feld `hazard_ack` fehlt
oder nicht `true` ist:

```json
{ "cmd": "request_release", "who": "Messrechner A", "hazard_ack": true }
```

Antwort ohne das Feld:

```json
{
  "ok": false,
  "error": "Berstgefahr nicht bestaetigt. Der Rotor besteht aus 3D-gedruckten Teilen und kann zerbersten. Nur mit montiertem Containmentblech, vollstaendig verschlossenem Gehaeuse und Schutzgittern an Einlass und Auslass einschalten. Nicht in der Rotorebene aufhalten. Zum Bestaetigen \"hazard_ack\": true mitschicken."
}
```

**Warum das in der Firmware sitzt und nicht nur in der Oberflaeche:**
Ein Dialogfeld im Browser ist ein Hinweis fuer den, der ihn sieht. Eine
Anforderung kann aber aus einem Messrechnerprogramm kommen, und das
sieht keine Dialogfelder. Soll der Hinweis etwas bedeuten, muss er Teil
der Anforderung sein.

Das Feld heisst deshalb auch nicht `ok` oder `ack`, sondern nennt die
Gefahr beim Namen: Wer `hazard_ack` in sein Programm schreibt, hat
gelesen, worum es geht. Genau das ist der Zweck - mehr kann eine
Schnittstelle nicht leisten, und weniger sollte sie nicht.

**Was es nicht ist:** ein Ersatz fuer das Containmentblech. Es stellt
nur sicher, dass niemand sagen kann, er habe nichts davon gewusst.

---

## 7c. Schutzeinrichtungen (optional, Vorgabe abgeschaltet)

Reihenschaltung von Reedkontakten an Containment und Schutzgittern,
GPIO35. In der Telemetrie:

```json
"guards": { "enabled": false, "mounted": true, "raw_closed": false }
```

| Feld | Bedeutung |
|---|---|
| `enabled` | Ist der Eingang eingeschaltet? Vorgabe `false` |
| `mounted` | Darf gefahren werden? Bei `enabled: false` immer `true` |
| `raw_closed` | Was der Pin gerade sieht - fuer die Inbetriebnahme |

Ist der Eingang eingeschaltet und offen:

* `request_release` wird abgelehnt (`"Schutzeinrichtungen nicht
  montiert - keine Freigabe moeglich"`),
* eine bestehende Freigabe erlischt mit `last_end: "guards_open"`,
* ein laufender Ventilator faehrt mit der **normalen Rampe** herunter.

Keine Notbremsung: Reedkontakte koennen kleben, und eine Notbremsung
waere haeufiger als der Fall, fuer den sie gedacht ist.

Eingestellt wird in `/api/config`:

```json
"guards": {
  "enabled": false,
  "closed_means_mounted": true,
  "open_confirm_ms": 150,
  "close_confirm_ms": 1000
}
```

`close_confirm_ms` muss groesser sein als `open_confirm_ms`; die
Firmware gleicht es sonst an und schreibt es ins Protokoll. In die
sichere Richtung schnell, in die unsichere langsam - sonst flattert ein
wackelnder Kontakt zwischen gesperrt und frei.

---

## 7d. Zugangsdaten

| wofuer | Standardwert |
|---|---|
| Anmeldung an der Oberflaeche und der API | `windkanal` |
| WLAN-Zugangspunkt | `windkanal24` |
| OTA | wird beim ersten Start gewuerfelt, steht in der Konfiguration |

Solange das Anmeldepasswort der Standardwert ist, melden `/api/login`,
`/api/status` und `/api/info`:

```json
{ "ok": true, "token": "...", "password_is_initial": true }
```

**Das sperrt nichts.** Das Feld ist ein Hinweis fuer die Oberflaeche,
die daraufhin einen wegklickbaren Streifen zeigt ("Standardpasswort
aktiv, unter System aenderbar"). Ein Messrechnerprogramm kann es
ignorieren oder in sein eigenes Protokoll schreiben.

Hier stand bis zu dieser Fassung etwas anderes: Jedes Geraet wuerfelte
seine Passwoerter, und `/api/command` lehnte alles ab ausser `stop`,
`disable` und `estop`, bis jemand einmal am Browser gewesen war. Diese
Sperre ist fort, samt dem Zwangsdialog in der Oberflaeche - sie hielt
in erster Linie den Betreiber auf. Ein frisch aufgespieltes Geraet
laesst sich also von Anfang an fernsteuern.

**`password_is_initial` steht weiterhin in drei Antworten**, nicht nur
in der auf die Anmeldung: auch in `/api/status` und in `/api/info`. Die
Oberflaeche holt bei jedem Neuladen `/api/info`, nicht die
Anmeldeantwort; ohne den Wert dort verschwaende der Hinweis beim ersten
Neuladen.

Geaendert wird mit `/api/password`:

```json
{ "old": "windkanal", "new": "mein-neues-passwort" }
```

Mindestens 8 Zeichen, nicht nur Leerraum, und nicht gleich dem alten.
Eine Sperrliste naheliegender Woerter gibt es nicht mehr; auch
`windkanal` darf wieder gesetzt werden. Danach sind **alle Sitzungen
ungueltig** - auch die eigene.

Antwortcodes: `200` geaendert, `400` zu kurz oder gleich dem alten,
`403` das alte Passwort stimmt nicht, `401` keine gueltige Sitzung.

**Update von einer aelteren Fassung:** Steht in der gespeicherten
Konfiguration noch `ui_pass_initial` (also das gewuerfelte
Erstpasswort, das niemand mehr kennt), setzt der Start das
Anmeldepasswort auf `windkanal` zurueck und schreibt
`web.password_default` ins Ereignisprotokoll. Ein selbst gesetztes
Passwort bleibt unangetastet.

---

## 7e. Projekt und Grenzen in `/api/info`

```json
"project": {
  "name": "Windkanal-Ventilator", "name_en": "Wind Tunnel Fan",
  "version": "0.9.0-beta", "beta": true, "beta_tag": "BETA",
  "license": "MIT", "url": "https://github.com/..."
},
"approved": { "throttle_pct": 71.6, "rpm": 5500 }
```

`approved.throttle_pct` ist die **freigegebene Gasgrenze**. Sie wird
von keiner Einstellung ueberschritten - nicht durch `throttle_max_pct`,
nicht durch eine gemessene Gasstellung, nicht durch eine hoehere
angegebene Spannung oder ein hoeheres KV. Wer mehr eintraegt, bekommt
trotzdem 71,6 %.

Ein Messrechnerprogramm sollte diesen Wert **lesen und nicht
nachrechnen**: Sonst stehen zwei Zahlen an zwei Stellen, und die
falsche ist die sichtbare.

---

## 7f. Anzeige: Baustein, Helligkeit, Touch-Kalibrierung

Im Block `release` der Konfiguration (`GET`/`POST /api/config`):

```json
"release": {
  "controller": "auto",
  "backlight_pct": 60,
  "backlight_max_pct": 70,
  "touch_cal": [],
  "...": "..."
}
```

| Feld | Bedeutung |
|---|---|
| `controller` | `auto` (Vorgabe), `ili9486`, `st7796s`. Bei `auto` wird die Kennung beim Start gelesen; laesst sich das Modul nicht auslesen, gilt die Annahme **ST7796S**, und das steht als `display.ready` im Ereignisprotokoll |
| `backlight_pct` | Helligkeit in Prozent, 10 bis `backlight_max_pct` |
| `backlight_max_pct` | **nur lesbar.** Wird mitgesendet, damit eine Oberflaeche den Schieber begrenzen kann; ein geschriebener Wert wird ignoriert |
| `touch_cal` | Acht Rohwerte der Vierpunkt-Kalibrierung (vier Ecken, je x und y) oder leer. Andere Laengen werden verworfen - eine halbe Kalibrierung bildet irgendwohin ab, und zwar moeglicherweise so, dass "Ablehnen" dort liegt, wo man "Bestaetigen" drueckt |

**Die Helligkeitsgrenze ist eine Grenze, kein Vorschlag.** Ein
`backlight_pct` von 100 im JSON wird auf `backlight_max_pct` geklemmt,
und zwar an zwei Stellen: beim Pruefen der Konfiguration und noch
einmal dort, wo der Strom tatsaechlich gestellt wird. Der Grund ist
nicht das Laufrad, sondern der DC/DC-Wandler - Begruendung in
`docs/Elektroschema.md` 9.7.

Die Kalibrierung wird **nicht** ueber die API angestossen. Sie
blockiert die Anzeige, bis vier Marken angetippt sind; ein Befehl, der
das aus der Ferne ausloest, macht aus einem Geraet mit Anzeige ein
Geraet ohne. Angestossen wird sie an der seriellen Konsole (Taste `k`)
und nur bei gesperrtem Motor. Die acht Werte landen danach in
`touch_cal` und lassen sich von dort lesen, sichern und auf ein
zweites Geraet uebertragen.

### `POST /api/display/selftest`

Stoesst den Selbsttest der Anzeige an. **Kein Fahrbefehl** - er aendert
nichts ausser Bild und Helligkeit und setzt beides am Ende zurueck.

```json
{ "ok": true, "seconds": 19 }
```

Er laeuft rund 19 Sekunden: Hintergrundlicht 0 / 50 / 100 % (je 2 s),
Kennung des Anzeigebausteins lesen, Farbflaechen (3 s), Touch-Rohwerte
(10 s). Ergebnis im Ereignisprotokoll (`display.selftest`) und in der
Diagnose der seriellen Konsole (Taste `i`).

**Die Rohwerte des Touch erscheinen nur an der seriellen Konsole**, und
zwar bewusst: Sie sind der Teil, der bei der Fehlersuche zaehlt, und
sie kommen 20-mal je Sekunde. Sie durch den Webserver zu schicken
hiesse, waehrend eines Tests der Anzeige den WLAN-Sender auf
Dauerbetrieb zu stellen - genau die Last, die auf derselben 3,3-V-
Schiene liegt wie die Beleuchtung (Elektroschema 9.7 b).

Warum er anders als die Kalibrierung **doch** ueber die API geht: Er
blockiert die Bedienung nicht unbegrenzt, sondern laeuft nach
19 Sekunden von selbst ab und stellt den vorigen Zustand wieder her.
Die Kalibrierung wartet dagegen darauf, dass jemand vier Marken
antippt - notfalls fuer immer.

Antworten:

| Code | wann |
|---|---|
| 200 | angestossen |
| 409 | Motor nicht gesperrt, Freigabe laeuft, keine Anzeige, oder der Test laeuft schon |
| 401 | nicht angemeldet |

Im Ereignisprotokoll:

| Kennung | wann |
|---|---|
| `display.ready` | Anzeige erkannt, mit Baustein und ob die Kennung gelesen wurde |
| `display.missing` | Anzeige antwortet nicht - **keine Freigabe moeglich** |
| `display.touch` | beim Start: keine Kalibrierung gespeichert |
| `display.touch_cal` | nach einer Kalibrierung, mit den acht Werten |
| `display.selftest` | Start und Ergebnis des Selbsttests; **Warnung**, wenn in zehn Sekunden kein einziger Touch-Rohwert kam |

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

## 8a. Empfohlenes Vorgehen fuer Messrechner

Dieser Abschnitt richtet sich an das zweite Programm - den Messrechner
der Messeinrichtung (`messeinrichtung/docs/Schnittstellen.md`). Er
beschreibt kein neues Verhalten der Firmware, sondern die Annahmen, auf
die sich ein Client stuetzen darf, und die Fehler, die sich sonst
einschleichen.

### Eigene Uhr fuehren, `ms` mitschreiben

`zeit_unix_ms` ist **0**, solange der ESP32 keine Uhrzeit per SNTP
geholt hat - im Inselbetrieb ohne Internet also immer. Verlaesslich ist
dagegen `ms`, die Laufzeit seit dem Einschalten (monoton, 1-ms-Takt,
Ueberlauf erst nach 49 Tagen).

Empfohlen: Der Messrechner fuehrt **seine eigene Uhr** und schreibt zu
jedem Datensatz beides mit - seinen eigenen Zeitstempel und das Feld
`ms` der Steuerung. Die Paare `(eigene Zeit, ms)` sind der Bezug, mit
dem sich die beiden Datenstroeme hinterher zusammenfuehren lassen, auch
wenn die Uhr der Steuerung bei 0 steht oder mitten im Lauf von SNTP
gestellt wird.

Ein Neustart der Steuerung ist daran zu erkennen, dass `ms` **kleiner**
wird als zuvor. Das ist keine Stoerung der Verbindung, sondern ein
Neuanfang: Alles danach gehoert in einen neuen Abschnitt der Messreihe,
und die Steuerung steht wieder in `locked`.

### Lebenszeichen in einem eigenen Thread

Das Lebenszeichen (Abschnitt 1) gehoert in einen **eigenen Thread oder
Timer**, nicht in den Messablauf. Der Grund ist unscheinbar und wirkt
jedes Mal: Ein `time.sleep(10)` im Hauptprogramm, ein langsames
Schreiben auf die Festplatte oder ein blockierender Aufruf an ein
anderes Geraet - und nach 2 s faehrt der Ventilator herunter, mitten in
der Messung.

Richtwert: alle **500 ms**. Das ist ein Viertel der Frist und
verkraftet einen verlorenen Takt.

### Nach einem Abbruch nicht selbsttaetig wieder freigeben

Bricht die Verbindung ab, kann das der **Not-Aus** gewesen sein - er
nimmt die ganze Anlage vom Netz, den ESP32 eingeschlossen. Nach dem
Wiederverbinden steht die Steuerung in `locked`.

Ein Client, der daraufhin selbsttaetig `enable` und `start` schickt,
hebelt den Wiederanlaufschutz aus: Der Ventilator liefe wieder an,
obwohl jemand ihn gerade von Hand abgeschaltet hat - moeglicherweise,
weil er mit den Haenden im Kanal steht.

Deshalb: **Nach einem Abbruch nur lesen, nicht fahren.** Der Client
verbindet sich neu, liest den Zustand, schreibt den Abbruch in sein
Protokoll und wartet darauf, dass ein Mensch in der Oberflaeche wieder
freigibt. Dass nach dem Wiederverbinden `locked` steht, ist kein Fehler
des Clients, den er beheben soll, sondern eine Entscheidung, die nicht
ihm gehoert.

### `boot_id` mitschreiben - er unterscheidet Abbruch von Neustart

Reisst die Verbindung ab, gibt es zwei sehr verschiedene Ursachen, die
am Client gleich aussehen: Das **Netz** war kurz weg, oder die
**Steuerung** hat neu gestartet (Spannungseinbruch beim Motoranlauf,
Not-Aus, Absturz). Im ersten Fall lief der Versuch durch, im zweiten
nicht - und die Messwerte danach gehoeren nicht zur selben Messreihe.

Die Telemetrie fuehrt dafuer `boot_id` und `uptime_s`:

* **`boot_id` unveraendert** - dieselbe Steuerung, durchgelaufen. Die
  Luecke ist eine Netzluecke.
* **`boot_id` anders** - Neustart. Alles davor und danach sind zwei
  Laeufe. Was es war, steht in `GET /api/alive` (`cause`: `brownout`,
  `panic`, `poweron`, ...) und im Ereignisprotokoll als `boot.reason`.

`GET /api/alive` braucht **keine Anmeldung**. Das ist Absicht: Nach
einem Neustart ist der Token ungueltig, und genau dann will man wissen,
warum. Der Endpunkt liefert nur diese fuenf Felder, keine Messwerte und
keine Einstellungen, und nimmt keine Befehle entgegen.

Empfehlung: `boot_id` als Spalte in die Messdatei. Eine Zeile, die sich
dort aendert, erklaert spaeter jeden Sprung in den Daten.

### `features` lesen, bevor gefahren wird

In Stufe 1 gibt es keinen Drehzahlsollwert (Abschnitt 4a). Ein Client,
der `setpoint` schickt, bekommt dort eine `409`-Ablehnung und steht;
schlimmer ist der andere Fall - ein Client, der die Nullen der
fehlenden Sensoren als Messwerte ablegt und damit stillschweigend
Unsinn erzeugt.

Also: einmal beim Verbinden `GET /api/status` lesen, den Block
`features` auswerten und danach entscheiden, ob mit `setpoint` oder mit
`throttle` gefahren wird und welche Spalten die Messdatei ueberhaupt
bekommt. `features.simulate` sagt zusaetzlich, dass die Zahlen aus
einem Modell kommen - solche Laeufe gehoeren nicht in eine Messreihe.

### Gaswerte duerfen Nachkommastellen haben

`throttle` nimmt `value` als **Gleitkommazahl**; die Auflösung der
Schnittstelle ist **0,1 %**, und das ist keine Rundung, sondern die
Breite eines Schritts von 1 µs im Servosignal (1000-2000 µs auf
0-100 %). Der LEDC-Timer des ESP32 loest mit 0,305 µs auf, der Schritt
ist also wirklich darstellbar und nicht nur rechnerisch vorhanden.

```json
{"cmd": "throttle", "value": 42.3}      ->  1423,0 us
{"cmd": "throttle", "value": 42.4}      ->  1424,0 us
```

Feiner als 0,1 % anzugeben ist erlaubt, aber ohne Nutzen: 0,01 % waeren
0,1 µs und damit unter der Auflösung des Timers.

**`value` muss eine Zahl sein.** Eine Zahl in Anfuehrungszeichen
(`"42.3"`) und ein fehlendes Feld werden mit `409` und dem Text
`value fehlt oder ist keine Zahl` abgelehnt. Das ist Absicht: Fruehere
Fassungen haben beides stillschweigend als 0 gelesen und mit
`{"ok":true}` quittiert - der Ventilator fuhr herunter, und der Client
hielt seinen Befehl fuer angekommen. Dasselbe gilt fuer `setpoint` und
fuer die WebSocket-Kurzformen `{"t":"th","v":...}` und
`{"t":"sp","v":...}`.

### Haeufige Vorgaben sind unkritisch

Mehrere Vorgaben je Sekunde sind vorgesehen:

* Eine neue Vorgabe **setzt die Rampe nicht zurueck**. Sie verschiebt
  nur das Ziel; der Rampenbegrenzer behaelt seinen Wert und laeuft
  weiter. Zweimal je Sekunde denselben Wert zu schicken fuehrt deshalb
  zu genau demselben Verlauf wie ein einmaliges Setzen.
* `throttle` erzeugt **keinen** Protokolleintrag.
* `setpoint` erzeugt einen Eintrag nur dann, wenn der Wert in einem
  Sperrbereich liegt und die Firmware ausweichen muss - und auch dann
  nur **einmal**, solange sich weder der Wunsch (um mindestens 1 % der
  Nenndrehzahl) noch die ausgewichene Drehzahl aendert. Eine Stunde
  Messbetrieb mitten in einem Sperrbereich hinterlaesst also eine
  Zeile, nicht 7200.

Das Ereignisprotokoll ist ein Ringpuffer von 150 Eintraegen und wird
zusaetzlich in den Flash geschrieben. Es zuzuschuetten wuerde nicht
"nur" Platz kosten, sondern die Vorgeschichte einer Stoerung
verdraengen - also genau das, wofuer es da ist.

### Obergrenze fuer die Abfragerate

Die Telemetrie kommt von selbst (WebSocket, 10 Hz voreingestellt); sie
abzufragen ist unnoetig. Fuer REST-Abfragen gilt als Richtwert
**hoechstens 5 Anfragen je Sekunde** ueber alle Endpunkte zusammen. Der
Webserver laeuft auf Core 0 und die Regelung auf Core 1, eine
Ueberlastung des Netzwerkteils stoert den Regeltakt also nicht - sie
kostet aber Antwortzeit, und `/api/log` sowie `/api/csv` sind teuer.
Wer schnelle Messwerte braucht, nimmt den WebSocket und hebt
`net.telemetry_hz`.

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

# Ausbaustufe abfragen, BEVOR irgendetwas gefahren wird.
FEAT = status()["features"]
if FEAT["simulate"]:
    print("ACHTUNG: Simulationsbetrieb - die Werte sind gerechnet.")
print(f"Stufe {FEAT['stage']}, "
      f"Drehzahlregelung: {'ja' if FEAT['speed_control'] else 'nein'}")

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

def fahre_drehzahl(n_soll):
    """Stufe 2: geregelt, mit Rueckmeldung ueber die Istdrehzahl."""
    cmd(cmd="setpoint", value=n_soll)
    st = warte_auf(lambda st: abs(st["n_act"] - st["n_set"]) < 25
                              and st["n_cmd"] >= st["n_set"] - 1,
                   timeout=90)
    if st["adj"]:
        print(f"  Hinweis: {n_soll} lag im Sperrbereich, "
              f"gefahren wird {st['n_set']:.0f}")

def fahre_gas(pct):
    """Stufe 1: offene Steuerkette. Es gibt keine Rueckmeldung, auf die
    man warten koennte - also wird gewartet, bis die Rampe am Ziel ist,
    und danach eine feste Beruhigungszeit."""
    cmd(cmd="throttle", value=pct)
    warte_auf(lambda st: abs(st["thr"] - pct) < 0.6, timeout=60)
    time.sleep(5)

def messpunkt():
    st = status()
    teile = [f"Gas={st['thr']:5.1f}/{st['thr_limit']:4.1f}%"]
    # Nur ausgeben, was wirklich gemessen wird. Die Nullen der
    # fehlenden Groessen sind keine Messwerte.
    if FEAT["speed"]:       teile.append(f"n={st['n_act']:7.0f} 1/min")
    if FEAT["power"]:       teile.append(f"P={st['p']:6.1f} W  I={st['i']:5.2f} A")
    if FEAT["vibration"]:   teile.append(f"vib={st['vib']:.3f} g")
    if FEAT["blade_order"]: teile.append(f"O9={st['vib_ob']:.3f} g")
    if FEAT["temperature"]: teile.append(f"T={st['temp']:.1f} C")
    print("  ".join(teile))

try:
    if not FEAT["speed_control"]:
        cmd(cmd="mode", value="throttle")

    cmd(cmd="enable")
    warte_auf(lambda st: st["state"] == "ready")      # Arming, etwa 3 s
    cmd(cmd="start")

    if FEAT["speed_control"]:
        punkte = (3500, 4500, 5500)
        fahren = fahre_drehzahl
    else:
        # Gasstellungen statt Drehzahlen. Die Grenze liefert der Server;
        # ihre Anteile sind rechnerisch proportional zur Drehzahl.
        grenze = status()["thr_limit"]
        punkte = (0.5 * grenze, 0.75 * grenze, grenze)
        fahren = fahre_gas

    for punkt in punkte:
        fahren(punkt)
        messpunkt()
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

0. **Erst `features` lesen, dann fahren.** In Stufe 1 gibt es keinen
   Drehzahlsollwert. Ein Client, der das nicht prueft, bekommt eine
   `409`-Ablehnung und steht; einer, der die Nullen der fehlenden
   Sensoren als Messwerte ablegt, erzeugt stillschweigend Unsinn.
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
6. **Eine abgebrochene Verbindung kann der Not-Aus sein.** Nach dem
   Wiederverbinden steht die Steuerung in `locked` und braucht eine
   neue Freigabe. Ein Client, der automatisch wieder freigibt und
   startet, hebelt den Wiederanlaufschutz aus - das gehoert in die
   Hand des Bedieners.

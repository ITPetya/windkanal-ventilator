# Antwort an die Messeinrichtung: Aenderungswuensche B1 bis B4

Bezug: `messeinrichtung/docs/Schnittstellen.md`, Abschnitt 4
(Branch `messeinrichtung`).
Bearbeitet auf Branch `firmware-nacht`, Stand 9. Dezember 2026.

Kurzfassung: **B1 erledigt** (war bereits erfuellt, jetzt zugesagt und
durch Tests festgehalten), **B2 erledigt** (das Problem lag nicht bei
`throttle`, sondern bei `setpoint`), **B3 erledigt**, **B4 zur
Kenntnis** - nichts davon wurde gebaut. Zusaetzlich wurde beim Pruefen
von Punkt 4 (Simulationsbetrieb) ein Fehler gefunden und behoben, der
die Messeinrichtung betrifft; er steht unten unter "Zusaetzlich
gefunden".

---

## B1: Nimmt `throttle` gebrochene Prozentwerte an?

**Zustand: erledigt.** Ja, und zwar schon vorher - es wird nirgends auf
ganze Prozent gerundet. Nachgemessen ueber die ganze Kette:

| Schritt | Verhalten |
|---|---|
| JSON lesen (REST und WebSocket) | `42.3` wird als Gleitkommazahl gelesen |
| Grenzpruefung, Rampe, Regler | durchgaengig `float` |
| Servosignal | `1000 + 10 * Gas` µs, also 42,3 % -> **1423,0 µs** |
| LEDC-Timer | 16 bit auf 20 ms = 0,305 µs je Schritt |

0,1 % sind damit genau 1 µs und vom Timer aufgeloest (0,305 µs). Der
Wunsch nach einem zusaetzlichen Befehl `esc_us` ist damit gegenstandslos
- `throttle` kann dasselbe, und ein zweiter Weg an die Gasgrenze vorbei
waere eine Schwachstelle.

Was wir geaendert haben, obwohl B1 erfuellt war:

1. **Zugesagt statt zufaellig.** Fuenf Tests halten die Auflösung jetzt
   fest (`firmware/test/test_core/test_messrechner.cpp`), darunter zehn
   aufeinanderfolgende 0,1-%-Schritte und das Verhalten direkt an der
   Gasgrenze. Ohne Tests waere die Eigenschaft eine Beobachtung, auf die
   sich ein fremdes Programm nicht stuetzen sollte.
2. **`value` muss eine Zahl sein.** Das war der eigentliche Fund bei
   B1: `{"cmd":"throttle","value":"42.3"}` - die Zahl in
   Anfuehrungszeichen - wurde **stillschweigend als 0 gelesen** und mit
   `{"ok":true}` quittiert. Der Ventilator fuhr herunter, und der Client
   hielt seinen Befehl fuer angekommen. Ein fehlendes `value` ebenso.
   Beides wird jetzt mit `409` und dem Text
   `value fehlt oder ist keine Zahl` abgelehnt. Gilt auch fuer
   `setpoint` und die WebSocket-Kurzformen `{"t":"th","v":...}` und
   `{"t":"sp","v":...}`.
3. **Oberflaeche nachgezogen.** Der Gasschieber hatte 0,5 % Schrittweite
   und konnte die 0,1 % nicht darstellen; jetzt 0,1 %.

Gasgrenze, Rampen und alle Schutzfunktionen sind unveraendert. Die
Grenze liegt bei 71,6 % (= 5500 1/min gerechnet), im Pruefmodus bei
85,9 %; ein Wert darueber wird abgelehnt und nicht zurechtgebogen.

**Hinweis zur Auflösung:** Feiner als 0,1 % anzugeben ist erlaubt, aber
ohne Wirkung - 0,01 % waeren 0,1 µs und damit unter der Timerauflösung.

## B2: Mehrere Gasvorgaben pro Sekunde

**Zustand: erledigt.** Zwei Vorgaben je Sekunde sind unkritisch. Die
Frage hat allerdings an einer anderen Stelle etwas aufgedeckt als
erwartet:

**`throttle` war schon in Ordnung.** Nachgemessen mit 120 Vorgaben in
60 s:

* Die Rampe wird **nicht** zurueckgesetzt. Der Rampenbegrenzer haelt
  seinen Wert und verschiebt nur das Ziel; zweimal je Sekunde denselben
  Wert zu schicken ergibt genau denselben Verlauf wie ein einmaliges
  Setzen (eigener Gegenprobe-Test).
* **Null Protokolleintraege.** `throttle` wurde noch nie protokolliert.

Die gewuenschte 1-%-Regel fuer `throttle` ist damit nicht noetig - es
gibt dort nichts zu unterdruecken.

**`setpoint` war nicht in Ordnung.** Liegt ein Drehzahlsollwert in einem
Sperrbereich, schrieb die Firmware **bei jeder Vorgabe** eine Warnung
`setpoint.adjusted`. Bei 2 Sollwerten je Sekunde sind das 60 Eintraege
in 30 s - gemessen, nicht vermutet. Das Ereignisprotokoll fasst 150
Eintraege im Ringpuffer und wird zusaetzlich in den Flash geschrieben;
nach 75 s waere die gesamte Vorgeschichte verdraengt, und jede Zeile
kostet einen Flash-Schreibvorgang.

Das trifft die Messeinrichtung, sobald in Stufe 2 mit Drehzahlregelung
und eingetragenen Sperrbereichen gemessen wird - also genau in dem
Betrieb, fuer den die Sperrbereiche gedacht sind.

Behoben: Die Verschiebung ist ein **Zustand**, kein Ereignis, und wird
nur protokolliert, wenn es etwas Neues zu sagen gibt -

* der Wunsch aendert sich um mindestens **1 % der Nenndrehzahl**
  (55 1/min, Ihre vorgeschlagene Regel), **oder**
* die Firmware weicht auf eine **andere** Drehzahl aus (faengt den Fall,
  dass ein neu eingetragener Sperrbereich den Sollwert woanders
  hinschiebt, obwohl der Wunsch derselbe blieb).

Gemessen: aus 60 Eintraegen wird **einer**. Eine Stunde Messbetrieb
mitten in einem Sperrbereich hinterlaesst eine Zeile statt 7200. Sobald
der Sollwert wieder frei liegt, ist das Gedaechtnis geloescht - die
naechste Verschiebung bekommt wieder eine Zeile. Sieben Tests halten
das fest, einer davon prueft ausdruecklich, dass die Startmeldung nach
1200 Vorgaben noch im Protokoll steht.

## B3: Zeitbezug fuer die Messdaten

**Zustand: erledigt.** Keine Aenderung an der Firmware, wie von Ihnen
vorgeschlagen. `docs/Steuerung-API.md` hat einen neuen Abschnitt **8a
"Empfohlenes Vorgehen fuer Messrechner"** mit:

* **Eigene Uhr fuehren, `ms` mitschreiben.** `zeit_unix_ms` ist 0 ohne
  SNTP; `ms` ist monoton. Die Paare `(eigene Zeit, ms)` sind der Bezug
  zum Zusammenfuehren. Dazu der Hinweis, den wir beim Schreiben
  vermisst haben: **Ein Neustart der Steuerung ist daran zu erkennen,
  dass `ms` kleiner wird** - dann beginnt ein neuer Abschnitt der
  Messreihe, und die Steuerung steht wieder in `locked`.
* **Lebenszeichen im eigenen Thread**, Richtwert 500 ms (ein Viertel
  der Frist).
* **Nach einem Abbruch nicht selbsttaetig wieder freigeben** - ein
  Abbruch kann der Not-Aus gewesen sein. Nach einem Abbruch nur lesen,
  nicht fahren; die Freigabe gehoert einem Menschen.
* **`features` lesen, bevor gefahren wird**, und nur die vorhandenen
  Groessen in die Messdatei schreiben.
* Dazu: die 0,1-%-Auflösung als Zusage, die Zahlenpflicht bei `value`,
  die Unkritikalitaet haeufiger Vorgaben und ein Richtwert fuer die
  REST-Abfragerate (5/s; die Telemetrie kommt von selbst).

## B4: Keine weitere Funktion gewuenscht

**Zustand: zur Kenntnis, nichts gebaut.** Es gibt in der Firmware
weiterhin **keine** Geschwindigkeits- oder Staudruckregelung, **keinen**
Eingang fuer den Fensterschalter und **keine** Not-Aus-Rueckmeldung.

Zum Not-Aus zur Klarstellung, weil es in beide Richtungen gilt: Eine
Rueckmeldung ist nicht nur unerwuenscht, sie ist unmoeglich. Der Not-Aus
ist ein Zwischenstecker in der Netzzuleitung und nimmt die ganze Anlage
vom Netz, den ESP32 eingeschlossen - es ist niemand mehr da, der etwas
melden koennte. Der Client merkt es am Verbindungsabbruch und findet die
Steuerung danach in `locked`.

Dass der Messrechner den Pruefmodus nicht anbietet, halten wir fuer
richtig. In Stufe 1 hebt er ohnehin nur die Gasgrenze, **ohne dass eine
Drehzahl ueberwacht wird**; ein Ueberdrehzahlnachweis ohne
Drehzahlmessung ist kein Nachweis
(`docs/Steuerung-Inbetriebnahme.md`, Abschnitt 9).

---

## Zusaetzlich gefunden: Simulationsbetrieb trieb den Motor

Beim Pruefen, ob der Simulationsbetrieb fuer einen Messrechnertest
reicht (Gas hinein, plausible Werte heraus, Totmann wirksam), ist ein
Fehler aufgefallen, der Sie unmittelbar betrifft.

**Vorher:** Im Simulationsbetrieb kamen Drehzahl, Strom, Vibration und
Temperatur aus einem Modell - **der Reglerausgang gab aber weiter den
echten Stellwert aus.** Ein angeschlossener Motor lief also wirklich an,
waehrend Ueberdrehzahl-, Ueberstrom-, Vibrations- und
Temperaturabschaltung die gerechneten Werte sahen und nicht die des
laufenden Motors. Der Motor lief ohne Schutznetz.

Fuer einen Messrechnertest ist das der gefaehrlichste denkbare Zustand:
Ihr Programm faehrt Gasvorgaben in der Annahme, es rede mit einem
Modell.

**Jetzt:** Im Simulationsbetrieb bleibt der Ausgang im Leerlauf
(1000 µs). Alles andere laeuft vollstaendig - Zustandsmaschine, Rampen,
Regler, Abschaltungen, Totmann, Oberflaeche und diese Schnittstelle. In
der Telemetrie zeigt `thr` den gerechneten Stellwert und `esc_us` den
echten Pinzustand (1000); die Abweichung ist der verlaesslichste
Hinweis, dass nichts hinausgeht. Oberflaeche und Ereignisprotokoll
sagen es ausdruecklich.

**Was das fuer Sie bedeutet:** Der Simulationsbetrieb reicht als
Gegenstelle fuer einen Messrechnertest, und zwar jetzt gefahrlos, auch
mit angeschlossenem Motor. Nachgemessen:

| Pruefung | Ergebnis |
|---|---|
| Gas hinein, Drehzahl heraus | 71,6 % -> 5500 1/min |
| Strom, Leistung | 6,35 A, 151 W |
| Spannung | 23,75 V, also Einbruch unter Last (40 mOhm) |
| Temperatur | steigt mit der Verlustleistung, tau = 180 s |
| Vibration | echte Zeitreihe, dieselbe Ordnungsanalyse wie an der Anlage |
| Anlaufsperre | unter 3 % Gas dreht nichts |
| Totmann | ohne Lebenszeichen Abschaltung `watchdog`, Auslauf auf 0 |
| Gasvorgabe mit allen Messgroessen | 42,3 % -> 3250 1/min |

Ein Vorbehalt bleibt: Die Simulation laeuft **auf** dem ESP32. Sie
brauchen also die Steuerung, nur nicht Motor, Netzteil und Sensoren.

Zum Umschalten: `{"cmd":"simulate","value":true}` wirkt sofort und wird
**mitgespeichert**. Nach einem Neustart laeuft die Steuerung also
weiter im Simulationsbetrieb, bis jemand ihn abschaltet. Das ist
seit dieser Aenderung vertretbar, vorher war es es nicht: Wer heute
in diesem Zustand hochfaehrt, bekommt einen Ventilator, der **nicht
anlaeuft** - unangenehm, aber harmlos. Vorher waere ein Motor
angelaufen, dessen Abschaltgrenzen gerechnet sind.

Zu erkennen ist es an drei Stellen: am Abzeichen
"SIMULATION · Ausgang aus" in der Oberflaeche, am Warnbit 9
(`kWarnSimulation`) in der Telemetrie und an `features.simulate`.
Umschalten geht nur im Stillstand; im Lauf wird der Befehl abgelehnt.

Der Motor ist nach jedem Neustart ohnehin gesperrt
(Wiederanlaufschutz).

---

## Geprueft

* **1465 Pruefungen, 0 Fehler** (`bash firmware/test/run_host_tests.sh`),
  davon 78 neu in `firmware/test/test_core/test_messrechner.cpp`
  (18 Faelle; vorher 1387).
* Stufe 1: Flash 60,0 %, RAM 16,2 %. Stufe 2: Flash 61,3 %, RAM 16,4 %.
* Der B2-Fund ist mit und ohne Behebung gemessen worden: 60 Eintraege
  vorher, 1 danach.

## Was wir brauchen

Nichts - die Punkte sind von unserer Seite abgeschlossen. Zwei Bitten:

1. Pruefen Sie, ob Ihr Client `value` **unquotiert** sendet. Falls er
   bisher `"42.3"` geschickt hat, lief er auf Gas 0 und bekam `ok` -
   jetzt bekommt er eine Ablehnung mit Klartext. Das ist die einzige
   Aenderung, die bestehenden Code brechen kann.
2. Wenn Sie in Stufe 2 mit Sperrbereichen messen: Die Verschiebung
   steht weiter in jeder Telemetrie (`adj`), nur nicht mehr in jeder
   Zeile des Protokolls. Werten Sie `adj` aus, nicht das Protokoll.

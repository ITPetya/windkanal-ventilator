# Steuerung: Inbetriebnahme Schritt fuer Schritt

Diese Anleitung fuehrt von der fertig geloeteten Elektronik bis zum
vermessenen Ventilator. Sie ist so aufgebaut, dass **jeder Schritt
abgeschlossen und geprueft ist, bevor der naechste mehr Energie in den
Aufbau steckt**. Die Reihenfolge ist nicht Geschmackssache: Ein Fehler
im Drehzahlsignal faellt bei 1500 1/min ohne Laufrad harmlos auf und bei
6000 1/min mit Laufrad nicht mehr.

Vorab lesen: [Steuerung-Hardware.md](Steuerung-Hardware.md)
(Verdrahtung, Pinbelegung, Not-Aus) und
[Steuerung-API.md](Steuerung-API.md) (Schnittstelle, Lebenszeichen).

> **Der Not-Aus ist die einzige Sicherheitseinrichtung, auf die man sich
> ohne Vorbehalt verlassen darf.** Er trennt netzseitig und ist von der
> Firmware vollkommen unabhaengig. Alles, was in dieser Anleitung an
> Abschaltungen beschrieben wird, ist eine Ergaenzung, kein Ersatz.
> Vor jeder Stufe: Not-Aus in Reichweite, Weg dorthin frei.

## Welche Abschnitte fuer welche Ausbaustufe

Diese Anleitung beschreibt den vollen Aufbau (Stufe 2). In **Stufe 1**
gibt es nur Motor und Regler - keine Drehzahl-, Strom-, Vibrations- und
Temperaturmessung.

| Abschnitt | Stufe 1 | Stufe 2 |
|---|---|---|
| 0 Checkliste | ja, ohne die Sensorzeilen | ja |
| 1 Aufspielen | ja (`-e esp32_stufe1`) | ja (`-e esp32_stufe2`) |
| 2 Trockenlauf Simulation | ja - und zwar vollstaendig | ja |
| 3 Sensoren pruefen | entfaellt | ja |
| 4 Erster Motorlauf ohne Laufrad | ja, **nach Gas statt nach Drehzahl** | ja |
| 5 Regler anpassen | entfaellt (kein Regler, nur Gasvorgabe) | ja |
| 6 Laufrad anbauen | ja, mit Gasvorgabe | ja |
| 7 Resonanzlauf | entfaellt | ja |
| 8 Abschaltungen pruefen | nur Totmann, Not-Halt, Not-Aus | ja |
| 9 Ueberdrehzahl-Test | nur als Gasgrenze, **ohne Ueberwachung** | ja |
| 10 Messbetrieb | nur Gasstellung protokollierbar | ja |

Die Kurzform fuer Stufe 1 steht im [README](../README.md#inbetriebnahme-stufe-1).
Der entscheidende Unterschied: In Stufe 1 **weiss niemand, wie schnell
der Ventilator dreht**. Die Gasgrenze verhindert eine Ueberdrehzahl
rechnerisch, aber sie erkennt sie nicht. Deshalb gilt dort die Regel,
bei jeder Aenderung in 1-%-Schritten vorzugehen und auf Geraeusch und
Lauf zu achten, statt auf eine Zahl.

---

## 0. Checkliste vor dem ersten Einschalten

| | Punkt | Stufe |
|---|---|---|
| ☐ | Not-Aus-Zwischenstecker (mit Wiederanlaufschutz) in der Zuleitung, Funktion geprueft; 230-V-Verdrahtung von einer Elektrofachkraft abgenommen, Netzteil auf 230 V (Elektroschema Abschnitt 6) | 1 + 2 |
| ☐ | Netzteil 24 V, Strombegrenzung oder Sicherung 20 A eingebaut | 1 + 2 |
| ☐ | DC/DC-Wandler 24 V -> 5 V mit eigener Sicherung, ESP32 daran | 1 + 2 |
| ☐ | Massepunkt sternfoermig, Leistungs- und Signalmasse getrennt gefuehrt | 1 + 2 |
| ☐ | ESC-Signalleitung an GPIO25 mit 330 Ohm und gemeinsamer Masse, Leitungslaenge < 30 cm | 1 + 2 |
| ☐ | **10-kOhm-Pull-down von GPIO25 nach GND** vorhanden (haelt die Leitung beim Booten definiert) | 1 + 2 |
| ☐ | Rote Ader (+5 V BEC) des Servosteckers isoliert und **nicht** angeschlossen | 1 + 2 |
| ☐ | **Laufrad abgenommen**, Welle frei drehbar | 1 + 2 |
| ☐ | Schutzbrille auf, nichts Loses im Kanal, Zuschauer hinter dem Kanal | 1 + 2 |
| ☐ | INA226-Shunt in der **Minusleitung**, Shuntwert in der Konfiguration eingetragen | 2 |
| ☐ | ADXL345 fest verschraubt (kein Klebeband - sonst misst man das Klebeband), SDO auf GND, CS auf 3,3 V (I2C-Betrieb) | 2 |
| ☐ | I2C-Pull-ups 2x 4,7 kOhm auf 3,3 V vorhanden | 2 |
| ☐ | DS18B20 an GPIO27, Pull-up 4,7 kΩ vorhanden | 2 |
| ☐ | Hall-Sensor an GPIO34 montiert, Abstand zum Magnet 1 bis 2 mm, **externer 10-kOhm-Pull-up** (GPIO34 hat keinen internen) | 2 |

---

## 1. Firmware und Oberflaeche aufspielen

```bash
cd firmware
pio run -e esp32_stufe1 -t upload    # Firmware
pio run -e esp32_stufe1 -t uploadfs  # Weboberflaeche (LittleFS)
pio device monitor -b 115200        # Diagnoseausgabe
```

Der zweite Befehl wird leicht vergessen. Fehlt er, antwortet der Server
mit dem Hinweis "Die Weboberflaeche ist nicht im Flash" - dann einfach
`uploadfs` nachholen.

Auf der seriellen Konsole steht nach dem Start, welches Netz gefunden
wurde und unter welcher Adresse die Oberflaeche erreichbar ist. `?`
zeigt die Tastenbefehle der Diagnosekonsole, `s` den Status, `d` die
Sensordiagnose.

### Erster Start: die Standardpasswoerter

Ein frisches Geraet startet mit festen Passwoertern, die hier und in
der Oberflaeche stehen:

| wofuer | Wert |
|---|---|
| Oberflaeche `http://windkanal.local` | `windkanal` |
| WLAN-Zugangspunkt `Windkanal-Ventilator` | `windkanal24` |

Dieselben Zeilen schreibt die Firmware beim Start auf die serielle
Konsole, solange das Anmeldepasswort der Standardwert ist:

```
  +---------------------------------------------------------+
  |  STANDARDPASSWORT AKTIV                                   |
  +---------------------------------------------------------+
     Oberflaeche http://windkanal.local
     Passwort:   windkanal
     WLAN-Zugangspunkt "Windkanal-Ventilator"
     Passwort:   windkanal24
```

**Bitte aendern.** Unter *System* > *Passwort aendern*, Feld *bisher*
und ein neues mit mindestens 8 Zeichen. Solange der Standardwert gilt,
zeigt die Oberflaeche oben den Hinweis *"Standardpasswort aktiv, unter
System aenderbar"*. Er laesst sich wegklicken und kommt beim naechsten
Oeffnen der Seite wieder.

**Warum ueberhaupt ein Standardpasswort, wo das Projekt doch
veroeffentlicht ist?** Zwischenzeitlich wuerfelte jedes Geraet eigene
Passwoerter und verlangte beim ersten Anmelden eine Aenderung. Das war
in der Theorie richtig und in der Praxis unbrauchbar: Das Aufspielen
der Firmware loescht die Konfiguration, das Geraet wuerfelt ein neues
Passwort, und wer die serielle Konsole in diesem Moment nicht offen
hatte, stand vor einem Fenster, das nach einem Passwort fragte, das
niemand mehr kannte - und das Fenster liess ihn nicht weiter.

Die Abwaegung dahinter: Wer in Funkreichweite ist, steht neben dem
Ventilator und kann den netzseitigen Not-Aus-Zwischenstecker ziehen.
Dass der Betreiber bei laufendem Geraet nicht mehr an die Oberflaeche
kommt, waere die groessere Gefahr. Wer das Geraet in einem fremden Netz
betreibt, aendert das Passwort - das dauert zehn Sekunden.

Vorgehen:

1. `pio device monitor -b 115200` starten (nicht zwingend - die
   Passwoerter stehen oben in dieser Anleitung).
2. Mit dem WLAN `Windkanal-Ventilator` verbinden, dann
   `http://windkanal.local` oder `http://192.168.4.1` aufrufen.
3. Mit `windkanal` anmelden.
4. Unter *System* ein eigenes Passwort setzen.
5. Ebenfalls unter *System* die Zugangsdaten des vorhandenen WLANs
   eintragen (oder in `firmware/data/config.json` bzw. ueber
   `POST /api/config`).

**Passwort verloren?** An der seriellen Konsole `p` druecken, dann
innerhalb von 5 Sekunden noch einmal `p`. Das Anmeldepasswort steht
danach wieder auf `windkanal`, und alle Sitzungen sind beendet. Wer an
dieser Konsole sitzt, hat das Gehaeuse ohnehin offen - dagegen schuetzt
kein Passwort, und ein Geraet, das man nach einem vergessenen Passwort
wegwerfen muesste, waere schlechter.

**Update von einer aelteren Fassung?** Geraete, die mit gewuerfelten
Passwoertern gelaufen sind und deren Anmeldepasswort nie geaendert
wurde, setzen es beim ersten Start der neuen Firmware selbst auf
`windkanal` zurueck (dazu das AP-Passwort auf `windkanal24`). Das steht
als Ereignis `web.password_default` im Protokoll. Ein selbst gesetztes
Passwort bleibt unangetastet.

---

## 1b. Anzeige im Kastendeckel (nur wenn verbaut)

Vor dem ersten Motorlauf, **Motor abgezogen**. Die vollstaendige
Verdrahtung und die Fehlersuche stehen in
[Elektroschema.md](Elektroschema.md), Abschnitt 9; hier nur, was am
Geraet zu tun ist.

1. **Kabel pruefen**, bevor Spannung anliegt: Durchgang Ader 1 gegen
   Ader 1 des anderen Steckers, und zwischen Ader 1 und Ader 2
   **kein** Durchgang. Der haeufigste Fehler beim Aufpressen von
   Flachbandsteckern ist ein Versatz um eine Ader.
2. **Loetbruecke J1** auf der Anzeigeplatine ist **geschlossen**, und
   **Ader 1 fuehrt 3,3 V** (Stand 14.12.2026). Beides nachsehen, nicht
   annehmen - und zwar am abgezogenen Stecker mit dem Messgeraet:
   3,3 V gegen GND an Pin 1 des Wannensteckers. Stehen dort 5 V, ist
   das Modul nach dem Anstecken hin: Mit geschlossenem J1 ist sein
   Spannungsregler ueberbrueckt, und die 5 V lägen unmittelbar auf dem
   3,3-V-Netz von Panel- und Touch-Controller.
3. Einschalten. Es erscheint ein Bild.
4. **Was erkannt wurde**, an der seriellen Konsole mit `e` nachsehen:

   | Eintrag | bedeutet |
   |---|---|
   | `display.ready` … *(Kennung gelesen)* | Der Baustein hat sich gemeldet. Nichts zu tun. |
   | `display.ready` … *(ANNAHME …)* | Das Modul laesst sich nicht auslesen. Die Firmware nimmt **ST7796S** an. Stimmt das Bild, ist alles gut; ist es verschoben oder verdreht, unter *System* `release.controller` auf `ili9486` stellen. |
   | `display.missing` | Die Anzeige antwortet nicht. **Keine Freigabe moeglich** - sie traegt die Bestaetigung am Geraet. Elektroschema 9.10. |
   | `display.touch` | Noch keine Kalibrierung gespeichert. Siehe Schritt 6. |

5. **Selbsttest:** Taste `t` an der Konsole, oder in der Oberflaeche
   unter *System* der Knopf *Anzeige pruefen*. Er laeuft rund
   19 Sekunden und beantwortet die Frage, welche Ader es ist:

   | Phase | was sie zeigt | was ein Fehler bedeutet |
   |---|---|---|
   | Hintergrundlicht 0 / 50 / 100 %, je 2 s | Ader 3 (`LED`) und Q1 | Licht bleibt dunkel oder stufenlos: Ader 3, oder `LED` ist nicht als Steuereingang verdrahtet |
   | Kennung lesen | Ader 14 (MISO) | „ANNAHME": Das Modul antwortet nicht auf 0xD3 - haeufig und meist harmlos, aber bei falschem Bild die Spur |
   | Farbflaechen, 3 s | Adern 4, 6, 8, 10 | Farben vertauscht oder Streifen: Datenleitung oder Bitreihenfolge |
   | Touch-Rohwerte, 10 s | Adern 12, 13, 14 und der Pull-up | **keine Zahl**: `T_CS`, `T_IRQ` oder der Pull-up fehlt. Zahlen, die springen: Takt oder Masse |

   Das Ergebnis steht danach in der Diagnose (Taste `i`) und im
   Ereignisprotokoll (`display.selftest`). Die Rohwerte erscheinen nur
   an der seriellen Konsole - nicht in der Oberflaeche.

   Der Selbsttest geht **nur bei gesperrtem Motor**. Er faehrt die
   Beleuchtung fuer zwei Sekunden auf 100 %; das ist die einzige
   Stelle, die die Grenze von 70 % ueberfaehrt, und sie tut es
   absichtlich: Die Grenze schuetzt vor Dauerwaerme, nicht vor einem
   Augenblick, und der Unterschied zwischen 70 und 100 % ist genau
   das, was einen halb durchtrennten LED-Pfad sichtbar macht.
6. **Touch grob pruefen:** an den linken und rechten Rand tippen - die
   Seite wechselt. Reagiert nichts, fehlt meist der 10-kOhm-Pull-up an
   `T_IRQ` (Elektroschema 9.4).
7. **Touch kalibrieren:** Taste `k` an der Konsole, dann die vier
   Marken nacheinander antippen. Das geht **nur bei gesperrtem Motor**
   - die Kalibrierung blockiert die Anzeige, und waehrend einer Fahrt
   waere das ein blindes Geraet. Die acht Rohwerte werden gespeichert
   (`release.touch_cal`) und stehen im Protokoll.
8. **Helligkeit:** unter *System* einstellbar von 10 bis **70 %**.
   Mehr geht nicht, und das ist kein Fehler: Der DC/DC-Wandler ist mit
   1 A knapp bemessen, und die Beleuchtung ist der groesste einzelne
   Verbraucher am 5-V-Zweig (Elektroschema 9.7). Die Grenze steigt,
   wenn der >= 2-A-Wandler verbaut ist.

> **Vor dem ersten Lauf mit Laufrad** gehoert der Messauftrag aus
> Elektroschema 9.8 abgearbeitet: neun Messungen - acht am 5-V-Zweig
> und M9 am 3,3-V-Regler des DevKit, der seit dem 14.12.2026 auch die
> Anzeige traegt. Bisher ist dort jede Zahl gerechnet, keine gemessen -
> und ein Regler nahe der Grenze sieht am Ende aus wie ein
> Brownout-Neustart (Abschnitt 9 von
> [Steuerung-Hardware.md](Steuerung-Hardware.md)).

### Wenn die Konsole von selbst Zeilen ausspuckt

Kommen im seriellen Monitor Statuszeilen, ohne dass jemand tippt -
Dutzende mit demselben Zeitstempel -, dann schreibt etwas anderes auf
die Schnittstelle. Auf einem Linux-Rechner ist das fast immer der
**ModemManager**: Er greift nach jedem neuen seriellen Geraet und
schickt AT-Befehlsfolgen hinein, und darin stecken Zeichen, die hier
Kommandos sind.

Die Firmware faengt das ab: Mehr als drei Zeichen auf einmal sind kein
Tippen, sondern ein Schwall - der Puffer wird geleert und **nichts**
ausgefuehrt. Im Monitor steht dann eine Zeile `[Konsole] … Zeichen auf
einmal - verworfen`, und Taste `i` zaehlt mit, wie viele es insgesamt
waren.

Besser ist, es gar nicht erst zuzulassen. Dauerhaft, als
Udev-Regel auf dem Rechner (nicht am Geraet), fuer
CP2102/CH340/FT232-Wandler:

```
# /etc/udev/rules.d/99-wk-kein-modemmanager.rules
SUBSYSTEM=="tty", ENV{ID_VENDOR_ID}=="10c4", ENV{ID_MODEM_MANAGER_IGNORE}="1"
SUBSYSTEM=="tty", ENV{ID_VENDOR_ID}=="1a86", ENV{ID_MODEM_MANAGER_IGNORE}="1"
SUBSYSTEM=="tty", ENV{ID_VENDOR_ID}=="0403", ENV{ID_MODEM_MANAGER_IGNORE}="1"
```

Danach `sudo udevadm control --reload` und das Kabel neu stecken. Die
drei Kennungen sind Silicon Labs, QinHeng und FTDI - welcher Wandler
verbaut ist, sagt `lsusb`.

---

## 2. Trockenlauf in der Simulation (ohne Motor)

Der sinnvollste erste Schritt kostet nichts und kann nichts
beschaedigen: Die Steuerung rechnet Drehzahl, Strom, Temperatur und
Vibration aus einem Modell.

1. *System* -> *Simulationsbetrieb* -> **Einschalten**.
2. *Bedienen* -> **Freigabe** -> nach etwa 3 s **Start**.
3. Sollwert verstellen und beobachten: Die Fuehrungsgroesse laeuft mit
   der Rampe, die Istdrehzahl folgt verzoegert.
4. Handy sperren oder Seite schliessen. Nach 2 s muss die Steuerung mit
   `watchdog` herunterfahren. **Wenn das nicht passiert, nicht
   weitermachen** - dann ist die Totmann-Funktion nicht wirksam.
5. **STOPP** und **NOT-HALT** beide ausprobieren. Not-Halt verriegelt
   und muss quittiert werden, danach ist eine neue Freigabe noetig.
6. Einen Resonanzlauf starten (Reiter *Resonanz*, Bereich 1500 bis
   6000, Schritt 100). Das Modell enthaelt zwei kuenstliche Resonanzen
   bei etwa 2900 und 4700 1/min; sie muessen als Baender erscheinen.
   So lernt man den Ablauf ohne Motor kennen.
7. Simulation **ausschalten**. Sie laesst sich nur im Stillstand
   umschalten.

Parallel dazu laufen die Rechnertests:

```bash
cd firmware
pio test -e native            # oder: bash test/run_host_tests.sh
```

Erwartet: alle Suiten bestanden (zuletzt 1306 Pruefungen, 0 Fehler).

---

## 3. Sensoren einzeln pruefen (Motor stromlos)

> **Stufe 1: entfaellt.** Es sind keine Sensoren bestueckt. Die
> Diagnose (`d` auf der Konsole) muss sie als "nicht bestueckt"
> fuehren, nicht als Stoerung. Erscheint dort eine Stoerung, ist die
> falsche Build-Option geflasht.

24 V **noch nicht** an den Regler. ESP32 nur ueber USB versorgen.

*System* -> *Geraet* zeigt fuer jeden Sensor, ob er erkannt wurde:

| Pruefung | Vorgehen | Erwartung |
|---|---|---|
| INA226 | Tabelle lesen | "erkannt", Spannung etwa 0 V |
| ADXL345 | leicht an den Aufbau klopfen | Vibration schlaegt sichtbar aus |
| Lage des ADXL345 | Aufbau kippen | je Achse etwa 1 g Gleichanteil |
| DS18B20 | Fuehler zwischen die Finger | Temperatur steigt in wenigen Sekunden |
| Hall | Rotoradapter **von Hand** drehen | Impulszaehler steigt, 1 Impuls je Umdrehung |

Der Hall-Test ist der wichtigste. Steigt der Zaehler um zwei oder mehr
pro Umdrehung, sitzt ein zweiter Magnet im Feld oder der Sensor prellt -
dann zeigt die Steuerung die doppelte Drehzahl an und regelt auf die
Haelfte. "Verworfene Impulse" (Glitches) duerfen bei Handdrehung
einzeln auftreten, im Lauf nicht dauerhaft.

Jetzt 24 V einschalten. Spannung in der Oberflaeche muss zwischen 23
und 25 V liegen, Strom nahe 0 A. Steht ein negativer Strom, sind die
Shuntanschluesse getauscht.

---

## 4. Erster Motorlauf **ohne Laufrad**

> **Stufe 1:** Der Abschnitt gilt, aber es wird **nach Gas statt nach
> Drehzahl** gefahren, und zwar in 1-%-Schritten (Taste `+` auf der
> Konsole oder die Schrittknoepfe in der Oberflaeche). Der Motor laeuft
> erfahrungsgemaess bei 4 bis 6 % an. **Hoechstens 10 % und nur wenige
> Sekunden:** Ohne Laufrad fehlt die Last, der Motor dreht mit wenig
> Gas schon sehr hoch, und es gibt keine Drehzahlanzeige, die davor
> warnt. Statt der Drehzahl beobachtet man `esc_us`, das Geraeusch und
> den Rundlauf des Adapters.

Ohne Laufrad fehlt die Last - der Motor dreht mit sehr wenig Gas
sehr hoch. Deshalb hier mit **Gasvorgabe** und kleinen Schritten
arbeiten, nicht mit der Drehzahlregelung.

1. Nur den **Rotoradapter mit Magnet** montieren, Laufrad ab. Adapter
   mit der Hand auf festen Sitz pruefen.
2. Drehzahlgrenze vorlaeufig herunterziehen: *Grenzen* -> *Bearbeiten*
   -> `n_max_normal_rpm` auf **3000**, `temp_trip_c` auf 50.
   So kann man sich bei einem Fehler im Drehzahlsignal nicht
   ueberraschen lassen.
3. *Bedienen* -> Betriebsart **Gasvorgabe**.
4. **Freigabe**. Der Regler quittiert das Leerlaufsignal mit seinem
   Tonsignal. Kommt kein Ton, stimmt die Signalleitung nicht -
   abbrechen, nicht "nochmal probieren".
5. **Start**, dann Gas in Schritten von 1 % bis der Motor anlaeuft
   (erwartet bei 4 bis 6 %).
6. Pruefen, alles bei stehender Hand am Not-Aus:
   * **Drehrichtung** - gegen die spaetere Foerderrichtung gesehen muss
     sie zur Schaufelstellung passen. Falsch? Zwei beliebige
     Motorphasen tauschen.
   * **Angezeigte Drehzahl plausibel?** Querprobe mit dem Handy:
     Zeitlupenvideo oder Drehzahl-App, oder Rechenprobe
     `n ≈ KV · U · Gas/100 = 320 · 24 · 0,05 ≈ 384 1/min` bei 5 %.
     Weicht die Anzeige um Faktor 2 oder 3 ab, ist die Impulszahl
     falsch (Abschnitt 3).
   * **Vibration** - ohne Laufrad unter 0,05 g. Mehr heisst: Adapter
     exzentrisch oder Motorbefestigung lose.
7. **STOPP**. Motortemperatur pruefen, Adapter auf Festsitz pruefen.

**ANNAHME:** KV = 320 1/min/V laut Typenschild. Ist die wirkliche
Drehzahl bei bekannter Gasstellung dauerhaft anders, gehoert der
gemessene Wert in `pid.motor_kv` - davon haengt die Vorsteuerung ab.

---

## 5. Regler anpassen (noch ohne Laufrad, dann mit)

> **Stufe 1: entfaellt.** Ohne Drehzahlmessung gibt es keinen Regler,
> der sich anpassen liesse - das Gas geht direkt an den Steller. Was
> dort eingestellt wird, ist allein die **Rampe**: in Prozent je
> Sekunde, wirksam fuer beide Richtungen. Voreingestellt sind 8 %/s
> hoch und 15 %/s herunter; das ist absichtlich langsam, damit eine
> falsche Eingabe Zeit laesst, den Not-Aus zu erreichen.

Die Startwerte sind gerechnet, nicht geraten:
`kp = 0,007 %/(1/min)`, `ki = 0,026 %/(1/min·s)`, `kd = 0`,
dazu die Vorsteuerung `u = 100 · n_soll / (KV · U)`.

Die Vorsteuerung traegt den Arbeitspunkt, der Regler muss nur die
Abweichung ausbuegeln. Deshalb ist `kd = 0` richtig: Das Hall-Signal
hat bei 1 Impuls je Umdrehung eine zu grobe Zeitaufloesung, um daraus
sinnvoll zu differenzieren, und ein D-Anteil wuerde vor allem Rauschen
verstaerken.

**Vorgehen** (Betriebsart *Drehzahlregelung*):

1. Sollwertsprung 2000 -> 2500 1/min fahren und im Reiter *Messen* die
   Drehzahlkurve ansehen.
2. Beurteilen:

| Beobachtung | Ursache | Abhilfe |
|---|---|---|
| kommt langsam an, kein Ueberschwingen | Regler zu weich | `kp` in Schritten von 25 % erhoehen |
| schwingt um den Sollwert, Strom pumpt | `kp` zu hoch | `kp` halbieren |
| steht dauerhaft daneben | `ki` zu klein | `ki` verdoppeln |
| langsames Pendeln ueber Sekunden | `ki` zu hoch | `ki` halbieren |
| Istwert zappelt, Fuehrung glatt | Messrauschen, nicht der Regler | `hall_average` erhoehen, `kp` **nicht** anfassen |

3. Ziel: Sprung in 1 bis 2 s ausgeregelt, Ueberschwingen unter 2 %,
   Gasstellwert ruhig. Mehr ist bei einem Ventilator nicht noetig -
   die Luft will keine Sprungantwort im Millisekundenbereich.
4. Vorsteuerung pruefen: Bei konstanter Drehzahl soll der I-Anteil
   (Reiter *Grenzen* zeigt die Anteile, oder `pid` in der Telemetrie)
   klein bleiben. Traegt der I-Anteil den ganzen Arbeitspunkt, ist
   `motor_kv` oder `supply_v` falsch.
5. **Nach dem Anbau des Laufrads wiederholen.** Die Last aendert sich
   voellig: Das Lastmoment steigt mit n², die Hochlaufzeit wird
   laenger, und ein Regler, der ohne Laufrad gut war, ist mit Laufrad
   oft zu weich.

Rampen: `up_rpm_s = 500` bedeutet 11 s von null auf Nenndrehzahl. Das
ist bewusst gemuetlich - das Beschleunigungsmoment bleibt mit etwa
0,010 N·m klein gegen das Lastmoment von 0,205 N·m, der Regler muss
also nie an die Stellgrenze. Wer schneller hochfahren will, erhoeht in
Schritten und sieht sich den Strom an.

---

## 6. Laufrad anbauen und einfahren

1. Anlage stromlos, Not-Aus gedrueckt.
2. Laufrad montieren, Drehmoment nach Montageanleitung, Spitzenspiel
   0,75 mm rundum pruefen (Kanal 150 mm, Rotor 148,5 mm).
3. Laufrad von Hand eine Umdrehung durchdrehen: nirgends Beruehrung,
   kein Schleifen.
4. Grenzen zurueckstellen: `n_max_normal_rpm` auf **6000**,
   `temp_trip_c` auf **70**, `vib_rms_trip_g` auf **1,0**.
5. Betriebsart *Drehzahlregelung*, Sollwert **1500 1/min**, Freigabe,
   Start. Eine Minute laufen lassen und beobachten:
   * Vibration bei 1500 1/min erwartet unter 0,15 g. Deutlich mehr
     heisst Unwucht - abschalten, auswuchten, nicht
     "hochdrehen und schauen, ob es besser wird".
   * Die Amplitude der **1. Ordnung** ist das Unwuchtmass. Steht sie
     hoch und der Effektivwert niedrig, ist es eindeutig Unwucht und
     keine Stroemung.
6. In Schritten von 500 1/min bis 4000 1/min hochgehen, auf jeder
   Stufe 30 s stehen bleiben, Vibration und Strom notieren. Beim
   ersten auffaelligen Anstieg: **anhalten und die Ursache klaeren.**
7. Erst wenn der Lauf bis 4000 1/min sauber ist, weiter bis 5500 1/min
   (Nenndrehzahl).

---

## 7. Resonanzlauf

> **Stufe 1: entfaellt**, der Resonanzlauf braucht Drehzahl- und
> Vibrationsmessung. In der Simulation laesst er sich trotzdem
> vollstaendig ueben (Abschnitt 2) - mit zwei kuenstlichen Resonanzen
> bei etwa 2900 und 4700 1/min.
>
> Das heisst aber auch: **In Stufe 1 sind die Resonanzen des Aufbaus
> unbekannt.** Wer dort lange bei einer Gasstellung faehrt, sollte auf
> Geraeusch und Vibration am Gehaeuse achten und bei Auffaelligkeiten
> die Gasstellung aendern statt sie zu halten.

Jetzt kennt die Steuerung den Aufbau noch nicht - der Resonanzlauf
sucht die Drehzahlen, bei denen etwas mitschwingt, und macht daraus
Sperrbereiche.

**Was dabei passiert:** Der Controller faehrt den Bereich in Stufen ab,
beruhigt je Stufe `settle_ms`, misst dann `measure_ms` lang
Effektivwert, 1. Ordnung (Unwucht) und 9. Ordnung
(Schaufelpassierfrequenz, 9 Rotorschaufeln). Auffaellig ist eine Stufe,
wenn sie **gleichzeitig** deutlich ueber der oertlichen Grundlinie
liegt (Faktor 1,8) **und** absolut genug ausmacht (0,08 g). Das
"gleichzeitig" verhindert, dass im ruhigen unteren Drehzahlbereich
Messrauschen als Resonanz durchgeht.

**Ablauf:**

1. Voraussetzungen: Laufrad montiert, Lauf bis zur Nenndrehzahl schon
   einmal sauber gefahren, Kanal zu, Not-Aus in Reichweite.
   Niemand steht in der Rotorebene.
2. Reiter *Resonanz*, Werte: von **1500**, bis **6000**, Schritt
   **100**, beruhigen **1500 ms**, messen **2000 ms**. Die Anzeige
   schaetzt die Dauer (etwa 7 min fuer 46 Stufen).
3. **Lauf starten.** Waehrend des Laufs sind die bestehenden
   Sperrbereiche ausgesetzt - sonst koennte der Lauf nicht durch sie
   hindurchmessen. **Die Abschaltungen bleiben alle wirksam**, und der
   Lauf hat zusaetzlich eine eigene, niedrigere Abbruchschwelle.
4. Zusehen, nicht weggehen. Bei Geraeusch, Geruch oder sichtbarem
   Taumeln: **Abbrechen** oder Not-Aus. Ein Abbruch verwirft die
   Messdaten nicht.
5. Nach dem Lauf: Ergebniskurve ansehen. Erwartet wird ein mit der
   Drehzahl langsam steigender Verlauf (Unwuchtkraft waechst mit n²)
   mit einzelnen Spitzen darueber. Nur die Spitzen sind Resonanzen.
6. **Beurteilen, nicht blind uebernehmen:**
   * Eine Spitze nur in der 1. Ordnung ist meist eine Rotor- oder
     Wellenresonanz.
   * Eine Spitze in der 9. Ordnung deutet auf die Struktur hin, die
     die Schaufelfolge anregt (Gehaeuse, Streben, Sensorhalter).
   * Eine Spitze in beidem und sehr schmal: eher eine Eigenfrequenz
     des Aufbaus, die durch das Tischbein geht - erst den Aufbau
     pruefen, dann sperren.
   * Liegt die hoechste Spitze bei der Nenndrehzahl, hilft kein
     Sperrbereich. Dann muss die Mechanik geaendert werden
     (Daempferfuesse, Versteifung, Auswuchten).
7. **Als Sperrbereiche uebernehmen.** Das ist ein eigener Schritt, der
   bestaetigt werden muss; ein Lauf veraendert die Sperrbereiche nie
   von selbst. Die Baender bekommen `band_margin = 150 1/min`
   Sicherheitsabstand nach beiden Seiten und liegen danach dauerhaft
   im Flash.
8. Gegenprobe: Im Reiter *Bedienen* eine Drehzahl mitten im gesperrten
   Band anwaehlen. Der Schieber muss das Band schraffiert zeigen, die
   Steuerung auf die naechste zulaessige Drehzahl gehen und das
   anzeigen. Beim Durchfahren erscheint der Hinweis "Sperrbereich wird
   durchfahren" und die Drehzahl laeuft mit sichtbar hoeherer Rampe
   darueber hinweg.

Den Lauf wiederholen, wenn am Aufbau etwas geaendert wurde: anderes
Laufrad, andere Aufstellung, neue Sensorhalter, nachgewuchtet. Die
Eigenfrequenzen aendern sich mit der Mechanik, nicht mit der Firmware.

---

## 8. Abschaltungen scharf pruefen

Eine Schutzfunktion, die man nie ausgeloest hat, ist eine Vermutung.
Jede einzelne einmal **absichtlich** ausloesen - bei niedriger
Drehzahl, etwa 2500 1/min:

| Abschaltung | Pruefung | Erwartung |
|---|---|---|
| Totmann | Handy sperren, 3 s warten | `watchdog`, Rampe auf null |
| Not-Halt | Knopf in der Oberflaeche | sofort Leerlauf, verriegelt |
| Not-Aus (Hardware) | Pilzkopf am Zwischenstecker druecken | Geraet stromlos, Motor trudelt aus; nach Entriegeln und Einschalten startet der ESP32 gesperrt |
| Drehzahlsignal | Hall-Stecker im Lauf ziehen | `hall_lost`, sofort Leerlauf |
| Uebertemperatur | `temp_trip_c` kurz auf 30 setzen | `overtemp`, Rampe auf null |
| Ueberstrom | `current_trip_a` kurz auf 1 setzen | `overcurrent`, sofort Leerlauf |
| Vibration | `vib_rms_trip_g` kurz auf 0,05 setzen | `vibration_trip`, sofort Leerlauf |
| Ueberdrehzahl | `n_max_normal_rpm` kurz auf 2000 setzen | `overspeed` bei 2100 |

> **Stufe 1:** Pruefbar sind nur die ersten drei Zeilen - Totmann,
> Not-Halt und der Not-Aus. Die uebrigen brauchen Sensoren und sind
> nicht vorgesehen; sie erscheinen deshalb auch nicht als Stoerung.
>
> Dazu kommt eine Pruefung, die es nur in Stufe 1 gibt: **die
> Gasgrenze.** In der Oberflaeche einen Wert ueber der Grenze
> eintragen (ueber die API `{"cmd":"throttle","value":95}`). Die
> Antwort muss eine Ablehnung mit Klartext sein, und der Schieber darf
> gar nicht so weit gehen. Das ist in Stufe 1 die einzige
> Drehzahlbegrenzung, die es gibt - sie ist es wert, einmal
> angefasst zu werden.

**Die verstellten Grenzwerte danach alle zurueckstellen** und im Reiter
*Grenzen* nachsehen, dass wieder die richtigen Werte stehen. Jede
Abschaltung steht mit Zeitstempel im Ereignisprotokoll - dort laesst
sich die Pruefung belegen.

---

## 9. Ueberdrehzahl-Test (6600 1/min)

6600 1/min sind 1,2 · 5500 - der Containment-Faktor der Auslegung. Der
Lauf dient dem Nachweis, dass das Laufrad die Ueberdrehzahl aushaelt,
und ist **kein Betriebspunkt**.

> **Stufe 1: nicht empfohlen.** Der Pruefmodus hebt dort allein die
> Gasgrenze von 71,6 auf 85,9 %. Rechnerisch sind das 6600 1/min,
> **gemessen wird nichts**: Kommt das Laufrad in eine Resonanz oder
> loest sich eine Schaufel, erfaehrt es die Steuerung nicht und
> schaltet nicht ab. Ein Ueberdrehzahlnachweis ohne Drehzahlmessung
> ist kein Nachweis.
>
> Wer den Lauf trotzdem braucht, bevor Stufe 2 bestueckt ist, misst
> die Drehzahl **unabhaengig** mit (Drehzahl-App, Stroboskop oder
> Zeitlupenvideo), haelt den Lauf auf wenige Sekunden und bleibt mit
> der Hand am Not-Aus. Der uebrige Abschnitt gilt unveraendert,
> insbesondere das Containment.

Voraussetzungen, alle zusammen:

* Containment montiert und geprueft.
* Alle Laeufe bis 6000 1/min unauffaellig, Vibration bei 6000 1/min
  klar unter der Warnschwelle.
* Sperrbereiche eingetragen, Resonanzlauf durchgefuehrt.
* Niemand in der Rotorebene, Beobachtung aus sicherer Entfernung,
  moeglichst hinter einer Abdeckung.
* Abschaltungen aus Abschnitt 8 geprueft.

Ablauf: *Bedienen* -> *Pruefmodus Ueberdrehzahl* -> Bestaetigungswort
`UEBERDREHZAHL` eintippen -> **Freischalten**. Erst dann laesst sich
der Sollwert ueber 6000 1/min stellen. Kurz auf 6600 1/min fahren
(wenige Sekunden genuegen), Vibration beobachten, zurueck auf 5500
1/min, Pruefmodus **zuruecknehmen**.

Der Pruefmodus faellt automatisch weg, wenn eine Stoerung quittiert
wird oder der ESP32 neu startet. Die Abschaltdrehzahl liegt auch im
Pruefmodus 5 % darueber, also bei 6930 1/min - in Stufe 1 gibt es sie
nicht, weil es die Messung nicht gibt.

---

## 10. Messbetrieb

* **Messdaten:** Ringpuffer im Geraet, 6000 Zeilen bei 10 Hz, also
  10 Minuten. Reiter *Messen* -> *CSV herunterladen*. Nach jedem
  Messpunkt herunterladen - der Puffer laeuft um.
* **Vom Messrechner aus:** siehe [Steuerung-API.md](Steuerung-API.md),
  Abschnitt 9 enthaelt ein vollstaendiges Python-Beispiel fuer eine
  Kennlinienmessung. Die Lebenszeichen-Pflicht gilt dort genauso.
* **Zeitstempel:** In einem Netz mit Internetzugang holt sich der ESP32 die Uhrzeit per
  SNTP; am eigenen Zugangspunkt gibt es keine - dann zaehlt die Spalte
  `uptime_s`. Wer absolute Zeiten braucht, notiert die Startzeit.
* **Vor dem Abstellen:** Sollwert auf null oder STOPP, Freigabe
  zuruecknehmen, dann Netz aus. Nach jedem Neustart ist der Motor
  ohnehin gesperrt.

---

## 11. Wenn etwas nicht geht

| Erscheinung | Wahrscheinliche Ursache | Pruefen |
|---|---|---|
| Regler piept nicht beim Freigeben | kein gueltiges Leerlaufsignal | Signalleitung, gemeinsame Masse, `esc_us` in der Telemetrie (muss 1000 sein) |
| Motor laeuft nicht an, Gas steigt | ESC nicht armiert oder Phasen offen | Anlage aus, Phasenstecker, dann Abschnitt 4 wiederholen |
| Drehzahl zeigt Vielfaches | mehr als ein Impuls je Umdrehung | zweiter Magnet, Prellen, `hall_ppr` |
| Drehzahl springt auf 0 und zurueck | Hall-Abstand zu gross | Abstand 1 bis 2 mm, Magnetlage |
| `hall_lost` beim Hochfahren | Signal bricht mit der Drehzahl ab | Leitung schirmen, getrennt von den Motorphasen fuehren |
| Istwert zappelt, Strom pumpt | `kp` zu hoch oder Messrauschen | Abschnitt 5, Tabelle |
| Vibration unglaubwuerdig hoch | Sensor nicht fest oder Kabelzug | Verschraubung, Kabel entlasten |
| 9. Ordnung oberhalb 5300 1/min unglaubwuerdig | Aliasing | `adxl_odr_hz` muss 3200 sein; *System* zeigt die aliasfreie Grenze |
| Oberflaeche leer, nur Hinweistext | LittleFS nicht beschrieben | `pio run -e esp32_stufe1 -t uploadfs` |
| Drehzahl-, Strom- oder Vibrationsfelder fehlen ganz | Stufe 1 geflasht - so gewollt | `i` auf der Konsole zeigt die Stufe; Sensoren bestuecken und `-e esp32_stufe2` flashen |
| Sensor als "nicht bestueckt" statt "NICHT erkannt" | Build-Option ohne diesen Sensor | `pio run -e esp32_stufe2 -t upload` |
| Gaswunsch wird abgelehnt | Wert ueber der gerechneten Gasgrenze | Grenze steht in `/api/info` als `throttle_limit_pct`; hoeher geht nur im Pruefmodus |
| Regler piept dauernd und armiert nicht | Gas beim Einschalten nicht null, oder Pull-down an GPIO25 fehlt | 24 V aus, `esc_us` muss 1000 sein, Pull-down pruefen |
| Verbindung bricht, Motor faellt ab | WLAN-Reichweite | naeher herangehen, `WiFi.setSleep(false)` ist bereits gesetzt |
| `409` bei einer Einstellung | Motor laeuft | Einstellungen gehen nur im Stillstand |
| Nach Neustart ist nichts freigegeben | so gewollt | Freigabe ist nach jedem Neustart erforderlich |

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

---

## 0. Checkliste vor dem ersten Einschalten

| | Punkt |
|---|---|
| ☐ | Not-Aus-Zwischenstecker (mit Wiederanlaufschutz) in der Zuleitung, Funktion geprueft; 230-V-Verdrahtung von einer Elektrofachkraft abgenommen, Netzteil auf 230 V (Elektroschema Abschnitt 6) |
| ☐ | Netzteil 24 V, Strombegrenzung oder Sicherung 20 A eingebaut |
| ☐ | Massepunkt sternfoermig, Leistungs- und Signalmasse getrennt gefuehrt |
| ☐ | INA226-Shunt in der **Minusleitung**, Shuntwert in der Konfiguration eingetragen |
| ☐ | ESC-Signalleitung mit gemeinsamer Masse, Leitungslaenge < 30 cm |
| ☐ | ADXL345 fest verschraubt (kein Klebeband - sonst misst man das Klebeband) |
| ☐ | DS18B20 am Motoradapter, Pull-up 4,7 kΩ vorhanden |
| ☐ | Hall-Sensor montiert, Abstand zum Magnet 1 bis 2 mm |
| ☐ | **Laufrad abgenommen**, Welle frei drehbar |
| ☐ | Schutzbrille auf, nichts Loses im Kanal, Zuschauer hinter dem Kanal |

---

## 1. Firmware und Oberflaeche aufspielen

```bash
cd firmware
pio run -e esp32s3 -t upload        # Firmware
pio run -e esp32s3 -t uploadfs      # Weboberflaeche (LittleFS)
pio device monitor -b 115200        # Diagnoseausgabe
```

Der zweite Befehl wird leicht vergessen. Fehlt er, antwortet der Server
mit dem Hinweis "Die Weboberflaeche ist nicht im Flash" - dann einfach
`uploadfs` nachholen.

Auf der seriellen Konsole steht nach dem Start, welches Netz gefunden
wurde und unter welcher Adresse die Oberflaeche erreichbar ist. `?`
zeigt die Tastenbefehle der Diagnosekonsole, `s` den Status, `d` die
Sensordiagnose.

**WLAN eintragen:** Beim ersten Start oeffnet der ESP32 einen eigenen
Zugangspunkt `Windkanal-Ventilator` (Passwort `windkanal24`).
Darueber anmelden (Passwort der Oberflaeche: `windkanal`), unter
*System* das Passwort aendern, danach die Zugangsdaten des
Schul-WLANs in `firmware/data/config.json` oder ueber
`POST /api/config` eintragen. **ANNAHME:** Die Standardpasswoerter sind
gesetzt, weil das Geraet sonst beim ersten Start nicht bedienbar waere;
sie gehoeren vor dem Einsatz geaendert.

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

**Die verstellten Grenzwerte danach alle zurueckstellen** und im Reiter
*Grenzen* nachsehen, dass wieder die richtigen Werte stehen. Jede
Abschaltung steht mit Zeitstempel im Ereignisprotokoll - dort laesst
sich die Pruefung belegen.

---

## 9. Ueberdrehzahl-Test (6600 1/min)

6600 1/min sind 1,2 · 5500 - der Containment-Faktor der Auslegung. Der
Lauf dient dem Nachweis, dass das Laufrad die Ueberdrehzahl aushaelt,
und ist **kein Betriebspunkt**.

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
Pruefmodus 5 % darueber, also bei 6930 1/min.

---

## 10. Messbetrieb

* **Messdaten:** Ringpuffer im Geraet, 6000 Zeilen bei 10 Hz, also
  10 Minuten. Reiter *Messen* -> *CSV herunterladen*. Nach jedem
  Messpunkt herunterladen - der Puffer laeuft um.
* **Vom Messrechner aus:** siehe [Steuerung-API.md](Steuerung-API.md),
  Abschnitt 9 enthaelt ein vollstaendiges Python-Beispiel fuer eine
  Kennlinienmessung. Die Lebenszeichen-Pflicht gilt dort genauso.
* **Zeitstempel:** Im Schul-WLAN holt sich der ESP32 die Uhrzeit per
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
| Oberflaeche leer, nur Hinweistext | LittleFS nicht beschrieben | `pio run -e esp32s3 -t uploadfs` |
| Verbindung bricht, Motor faellt ab | WLAN-Reichweite | naeher herangehen, `WiFi.setSleep(false)` ist bereits gesetzt |
| `409` bei einer Einstellung | Motor laeuft | Einstellungen gehen nur im Stillstand |
| Nach Neustart ist nichts freigegeben | so gewollt | Freigabe ist nach jedem Neustart erforderlich |

# Elektroschema Grundgestell (Rev. 4)

Verdrahtung der Elektronik auf dem Grundgestell: Netzteil, Sicherung,
Not-Aus, Leistungsrelais, Strommessung, Steuerung, Steckverbinder zum
Ventilator. Mechanische Lage: `scripts/_gestell.py`, Teile 21-27,
Stueckliste Abschnitt "Elektrik". Pinbelegung des ESP32:
`docs/Steuerung-Hardware.md`. Parameter: `params/parameters.py`
(`ELECTRICS`).

**Im Geraet gibt es keine 230-V-Verdrahtung.** Das Netzteil Mean Well
GST360A24-C6P ist ein geschlossenes Tischnetzteil mit Kaltgeraete-
Einbaustecker IEC 320-C14. Es wird mit einem fertigen Kaltgeraetekabel
(Schutzkontaktstecker -> C13) an eine Steckdosenleiste mit Schalter
angeschlossen. Alles hinter dem Netzteil ist 24 V DC (SELV).

---

## 1. Uebersicht

```
 230 V ~ (fertiges Kaltgeraetekabel, Steckdosenleiste mit Schalter)
    |
 [C14] Mean Well GST360A24-C6P  24 V / 15 A / 360 W (-V intern an PE)
    |  Ausgangsleitung 1 m UL2464 4 x 16 AWG, Stecker C6P (Molex 39-01-2060 aeq.)
    |  Pin 1,2,3 = +V    Pin 4,5,6 = -V
    |
 [X1] Gegenstecker Molex Mini-Fit Jr. 39-01-2066 (6-pol., male) im Elektronikgehaeuse
    |
    +V (3 Kontakte gebrueckt) ---- 2,5 mm2 ----+
    |                                          |
    |                                     [F1] 20 A Flachsicherung (ATO), Halter mit 2,5 mm2
    |                                          |
    |                         +----------------+----------------------------+
    |                         |                                             |
    |                    [F2] 2 A (ATO)                            [K1] Leistungsrelais
    |                         |                                       Kontakt NO, >= 40 A / 24 V DC
    |          +--------------+---------------+                          |
    |          |                              |                     [R1] Shunt 2 mOhm (INA226 High-Side)
    |     [S1] Not-Aus NC (11-12)        [U1] DC/DC 24 -> 5 V            |
    |          |                         (>= 1 A)                        |
    |     [K1] Spule 24 V                     |                     [X2] XT60 Buchse (+)
    |          |  || D1 1N4007 + D2 Z 33 V    +--> 5 V ESP32-S3         |
    |          |                              |    (bleibt versorgt)     |  Motorleitung 2 x 2,5 mm2
    |     [Q1] Logik-MOSFET (Drain)           |                          |  (12 AWG Silikon am Motor)
    |          |  Gate <- 1 k <- GPIO6        |                          v
    |          |  100 k Gate -> GND           |                    BULLET 4108-320
    |          |  Source                      |                    (Motor + Regler)
    -V --------+------------------------------+--------------------------+-- [X2] XT60 (-)
    (3 Kontakte gebrueckt, 2,5 mm2, Sternpunkt im Gehaeuse)

 [S1] Not-Aus NO (13-14) ---- GPIO17 (interner Pull-up) / GND  : gedrueckt = LOW
 INA226 VBUS am Relaisausgang (vor dem Shunt) -> zeigt, ob K1 wirklich abgefallen ist
```

Bezeichnungen: F = Sicherung, K = Relais, S = Taster, Q = Transistor,
U = Wandler, X = Steckverbinder, R = Widerstand/Shunt.

---

## 2. Not-Aus und Abschaltwege

Der Not-Aus-Pilztaster (22 mm, rastend, rot auf gelbem Gehaeuse 24,
Kontaktbloecke 1 Oeffner + 1 Schliesser) schaltet die **Motorleistung
auf der 24-V-Seite** ab:

1. **Hardware-Weg (Oeffner S1 11-12).** Der Oeffner liegt in Reihe mit
   der Relaisspule K1. Gedrueckt -> Spulenstrom unterbrochen -> K1
   faellt ab -> der Regler verliert die Versorgung, der Motor trudelt
   aus. Das wirkt ohne Firmware und ohne ESP32. Auch ein Leitungsbruch im
   Not-Aus-Kreis oder ein Ausfall der Steuerspannung laesst K1 abfallen
   (Ruhestromprinzip).
2. **Firmware-Weg (GPIO6 -> Q1).** Der ESP32 schaltet die Spule ueber
   einen Logik-MOSFET auf Masse. Bei Stopp-Fehlern (Ueberstrom,
   Uebertemperatur, Vibration, Verbindungsverlust nach Ablauf der
   Sicherheitszeit) zieht er GPIO6 auf LOW, K1 faellt ab. Nach einem
   Reset ist GPIO6 hochohmig; der 100-kOhm-Pulldown haelt Q1 sperrend,
   d. h. **das Relais zieht erst an, wenn die Firmware es freigibt**.
3. **Rueckmeldung (Schliesser S1 13-14) -> GPIO17.** Gedrueckt = LOW.
   Nur Anzeige und Protokoll, nicht Teil der Abschaltkette.
4. **Kontrolle der Abschaltung:** Der INA226 misst die Busspannung am
   Relaisausgang. Bei abgefallenem Relais muss sie innerhalb von 0,5 s
   unter 2 V fallen (Elkos im Regler entladen sich ueber den Regler).
   Sonst meldet die Firmware "Relais klebt" und laesst keinen Start zu.

Der ESP32 bleibt in allen Faellen versorgt (U1 haengt vor K1), damit er
den Zustand anzeigen und protokollieren kann.

**Entriegeln:** Pilztaster durch Drehen entriegeln. Das Relais zieht
erst wieder an, wenn die Firmware GPIO6 freigibt (in der Oberflaeche
"Freigabe"). Ein Wiederanlauf allein durch das Entriegeln ist damit
ausgeschlossen. Nach dem Anziehen von K1 armiert der Regler mit dem
Leerlaufsignal (Steuerung-Hardware.md Abschnitt 5).

**Einschaltstrom:** Beim Anziehen von K1 laden sich die Eingangs-Elkos
des Reglers (470 µF extern + intern) schlagartig auf; Spitzenstrom
einige 10 A fuer < 1 ms. K1 muss dafuer ausgelegt sein (Einschaltstrom
>= 100 A, z. B. KFZ-Lastrelais 24 V / 40 A oder DC-Leistungsrelais mit
Wolfram-Vorkontakt). Ein Leistungsrelais mit Nennstrom >= 30 A bei
24 V DC **Gleichstrom** (nicht nur AC-Angabe!) verwenden.

---

## 3. Leitungen und Querschnitte

| Strecke | Strom | Leitung | Querschnitt | Absicherung |
|---|---|---|---|---|
| Netzteil -> X1 (Netzteilleitung) | <= 15 A | UL2464 4 x 16 AWG (Lieferumfang) | 3 Adern je Pol parallel (3 x 1,31 mm2) | F1 |
| X1 -> F1 -> K1 -> R1 -> X2 | <= 15 A (Netzteilgrenze) | H07V-K / Silikon | **2,5 mm2** | F1 20 A |
| -V X1 -> Sternpunkt -> X2 | <= 15 A | H07V-K / Silikon | **2,5 mm2** | - |
| X2 -> Motor (Motorleitung) | <= 15 A | Silikon 12 AWG (am Motor, 600 mm) | 3,3 mm2 | F1 |
| F2 -> S1 -> K1-Spule -> Q1 | ca. 0,1 A | LiYY | 0,5 mm2 | F2 2 A |
| F2 -> U1 (24 -> 5 V) | < 0,3 A | LiYY | 0,5 mm2 | F2 2 A |
| U1 -> ESP32 5V/GND | < 0,5 A | LiYY | 0,5 mm2 | - |
| S1 13-14 -> GPIO17 / GND | Signal | LiYY 2 x 0,25 | 0,25 mm2 | - |
| Sensoren (Hall, ADXL345, DS18B20) | Signal | LiYCY 8 x 0,25 geschirmt, GX16-8 | 0,25 mm2 | - |
| ESC-Signal (Puls, GND) | Signal | im Sensorkabel (eigenes Paar) | 0,25 mm2 | - |

Bemessung (Pruefskript Abschnitt 13):

- F1 = 20 A >= Netzteil-Nennstrom 15 A (loest im Normalbetrieb nicht
  aus) und <= Belastbarkeit der geschuetzten Leitungen: 2,5 mm2 PVC,
  Verlegeart B2 = 24 A (DIN VDE 0298-4); Netzteilleitung 3 x 16 AWG je
  Pol, konservativ 10 A je Ader im Buendel = 30 A (ANNAHME).
- Das Netzteil begrenzt den Strom selbst (Ueberlast 105-150 %, Hiccup).
  F1 schuetzt vor einem Kurzschluss in der Verdrahtung und im Regler.
- Spannungsfall bei 15 A: 2 x 0,5 m 2,5 mm2 = 0,11 V; Netzteilleitung
  2 x 1 m 3 x 16 AWG = 0,13 V; zusammen < 1 % von 24 V.

Leistung und Signal laufen getrennt: im Kabelkanal (Teil 25) in zwei
Kammern, am Gehaeuse auf zwei Seiten (Leistung XT60 und Signal GX16
mit Abstand an der Rueckwand, Netzteil- und Not-Aus-Leitung durch zwei
Kabelverschraubungen an der Bedienseite). Die beiden Ventilatorleitungen
haben je eine eigene Zugentlastung am Ventilatortraeger und haengen in
einer losen Schlaufe (kein Kanal), damit sie die Schwingungsentkopplung
nicht ueberbruecken.

---

## 4. Steckverbinder

| Pos | Verbinder | Gegenstueck | Bemerkung |
|---|---|---|---|
| X1 | Netzteil C6P (Molex Mini-Fit Jr. 39-01-2060 aequivalent, 6-pol., female) | **Molex Mini-Fit Jr. 39-01-2066** (6-pol., male, 2-reihig) + 6 Crimpkontakte male 16 AWG (Serie 5558/5559, Teilenummer beim Haendler zur Gehaeuse-Nr. waehlen) | im Gehaeuse in einer Klemmleiste gesichert; 3 Kontakte je Pol, auf der Gehaeuseseite zu 2,5 mm2 zusammengefasst |
| X2 | XT60 Einbaubuchse (female) an der Gehaeuse-Rueckwand | XT60 Stecker am Motorkabel | Ventilator ohne Werkzeug trennbar; verpolsicher |
| X3 | Rundsteckverbinder GX16-8 (Einbaubuchse) | GX16-8 Kabelstecker | Hall, ADXL345 (SPI 4 + INT), DS18B20, ESC-Signal |
| X4 | USB-C am ESP32-S3-DevKitC-1 | - | durch die Oeffnung in der Gehaeuse-Stirnwand erreichbar |

---

## 5. Bauteile (Elektrik)

| Pos | Teil | Typ / Wert |
|---|---|---|
| G1 | Netzteil | Mean Well GST360A24-C6P (24 V, 15 A, 360 W, IEC C14, 220 x 95 x 46 mm, 1,4 kg) |
| - | Netzkabel | Kaltgeraetekabel Schuko -> C13, 1,5-2 m (fertig konfektioniert) |
| F1 | Hauptsicherung | KFZ-Flachsicherung ATO 20 A + Inline-Halter fuer 2,5 mm2 |
| F2 | Steuersicherung | KFZ-Flachsicherung ATO 2 A + Halter |
| K1 | Leistungsrelais | 24 V DC Spule, Schliesser >= 40 A bei 24 V DC, Einschaltstrom >= 100 A (z. B. KFZ-Lastrelais 24 V 40 A) |
| D1 | Freilaufdiode | 1N4007 |
| D2 | Z-Diode | 33 V / 1,3 W in Reihe mit D1 (schnelleres Abfallen von K1) |
| Q1 | Logik-MOSFET | N-Kanal, V_GS(th) < 2 V, >= 30 V / 1 A (z. B. IRLML6344 oder AO3400) |
| R2, R3 | Gate | 1 kOhm (Reihe), 100 kOhm (Pulldown) |
| S1 | Not-Aus | Pilztaster 22 mm, rastend, rot, Drehentriegelung, Kontaktbloecke 1 Oeffner + 1 Schliesser |
| U1 | DC/DC | 24 -> 5 V, >= 1 A (Step-down-Modul) |
| R1 | Shunt | 2 mOhm, >= 3 W, Kelvin (mit INA226) |
| A1 | Steuerung | ESP32-S3-DevKitC-1 N16R8 + INA226-Modul auf Lochraster 70 x 100 |
| X1-X3 | Steckverbinder | siehe Abschnitt 4 |
| - | Kabelverschraubungen | 2 x M16 x 1,5 (Leitung 4-8 mm) |

---

## 6. Pruefung vor dem ersten Lauf

1. Netzteil ohne Motor: Spannung an X2 ohne Freigabe = 0 V (K1 offen).
2. Freigabe in der Oberflaeche: K1 zieht an, X2 = 24 V. Not-Aus druecken:
   K1 faellt ab, X2 < 2 V, GPIO17-Anzeige "Not-Aus".
3. Not-Aus entriegeln: K1 bleibt offen, bis erneut freigegeben wird.
4. Mit Motor (Laufrad montiert, Gitter und Containment montiert): bei
   20 % Drehzahl Not-Aus druecken - Motor trudelt aus, Anzeige und
   Protokoll stimmen.
5. ESP32 waehrend des Laufs per Reset neu starten: K1 faellt ab (GPIO6
   hochohmig, Pulldown).
6. Leitung zum Not-Aus abziehen (Stecker im Gehaeuse 24): K1 faellt ab.

---

## 7. Anpassungen in der Firmware (`firmware/`)

Die Firmware stammt aus einer parallelen Arbeitssitzung und ist in
diesem Stand **nicht** geaendert. Fuer den Rev.-4-Not-Aus-Kreis sind
folgende Aenderungen noetig:

| Datei | Aenderung |
|---|---|
| `firmware/src/hal/Pins.h` | `constexpr int RELAY_EN = 6;` (Ausgang, HIGH = Relais an); `ESTOP_SENSE_ENABLED = true` |
| `firmware/src/hal/SensorHub.cpp` (Zeile ~202) | Polaritaet umkehren: Schliesser gegen GND, gedrueckt = LOW -> `estop_ok = (digitalRead(pins::ESTOP_SENSE) == HIGH);` |
| `firmware/lib/core/SafetySupervisor.*` | neuer Ausgang "Leistung freigeben": nur HIGH in den Zustaenden ARMING/BEREIT/LAUF und nur, wenn kein Fehler und `estop_ok`; bei jedem Stopp-Fehler sofort LOW. Neuer Fehler `RELAY_STUCK`: Relais aus, aber INA226-VBUS > 2 V nach 500 ms |
| `firmware/src/App.cpp` | GPIO6 beim Boot als Ausgang LOW initialisieren (vor allem anderen), danach vom SafetySupervisor steuern lassen; die Freigabe in der Oberflaeche setzt erst das Relais, dann laeuft die Arming-Zeit |
| `firmware/src/hal/Ina226.*` | VBUS jetzt am Relaisausgang: Werte < 2 V bei offenem Relais sind normal (kein Unterspannungsfehler im Zustand GESPERRT) |
| `docs/Steuerung-API.md` | Status um `relay_on` und Fehler `relay_stuck` ergaenzen |

`docs/Steuerung-Hardware.md` ist auf diesen Stand gebracht (Abschnitte
1-5 und 8).

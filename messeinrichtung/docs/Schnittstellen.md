# Schnittstellen und Änderungswünsche

Dieses Dokument hält fest, wo die Messeinrichtung an fremde Bauteile
stößt: an den **Ventilator** (andere Sitzung, CAD), an die **Firmware**
(andere Sitzung) und an **Einlauf und Diffusor**, die bisher niemandem
zugeordnet sind. Es ist der einzige Ort, an dem die Messeinrichtung
Änderungen an fremden Teilen verlangt. Geändert wird außerhalb von
`messeinrichtung/` nichts.

Stand: Etappe M0. Zustände: **offen** (Antwort erbeten), **zugesagt**,
**erledigt**, **abgelehnt**.

---

## 1. Festlegungen, die ich übernehme (keine Änderung gewünscht)

| Nr | Gegenstand | Quelle | Wert |
|---|---|---|---|
| F1 | Flansch am Diffusoraustritt zum Ventilator | `params.FLANGE_DIFFUSOR` | Innen Ø150,0, außen Ø190, 8 x M3 auf Lochkreis 172, Dicke 6 mm |
| F2 | Dichtstelle Diffusor gegen Aderkrone A | `params.SEAL`, Auslegungsbericht 10a | Nut 5,5 x 1,5 mm für Band 5 x 3 mm, Radien 77,8 bis 83,3 mm |
| F3 | Zentrierung Diffusor gegen Ventilator | Zentrierlehre (Teil 19), Auslegungsbericht 16.6 | zulässiger radialer Versatz 0,5 mm |
| F4 | Kanalwand am Übergang | `params.COUPLING` | Diffusoraustritt r = 75,00 mm; Stufen nur nach außen, je ≤ 0,3 mm |
| F5 | Höhe der Kanalachse über dem Tisch | Fussplatte, Auslegungsbericht 17.1 | **169 mm**. Davon hängen Fuß und Portalhöhe der Messstrecke ab |
| F6 | Schwingungsentkopplung | Kupplung mit Silikonhaut, Auslegungsbericht 16 | Die Messstrecke steht auf eigenen Füßen und ist mit dem Ventilator nur über die Kupplung verbunden |
| F7 | Not-Aus | Zwischenstecker, netzseitig | bleibt unverändert, keine Softwarefunktion ersetzt ihn |
| F8 | Steuerschnittstelle | `docs/Steuerung-API.md` | REST und WebSocket, Lebenszeichen alle 500 ms, Ausbaustufe über `features` |
| F9 | Ausbaustufe 1 | keine Drehzahl-, Strom-, Vibrations- und Temperaturmessung | Die Messeinrichtung braucht davon **nichts**: die Geschwindigkeit wird am Kanal gemessen, nicht aus der Drehzahl gerechnet |

Zu F9 ausdrücklich: Der Messrechner fragt `features` ab, fährt in
Stufe 1 ausschließlich mit `mode=throttle`, und speichert die Nullen
der nicht bestückten Sensoren nicht als Messwerte
(`Steuerung-API.md` Abschnitt 4a).

---

## 2. Schnittstelle Messstrecke gegen Einlauf und gegen Diffusor

Diese Schnittstelle legt die Messeinrichtung fest, weil sie die
Messstrecke trägt. Sie ist an beiden Enden der Messstrecke **gleich**,
damit die Messstrecke notfalls gedreht eingebaut werden kann und damit
Einlauf und Diffusor dasselbe Gegenstück haben.

| Merkmal | Festlegung | Begründung |
|---|---|---|
| Strömungsquerschnitt | 100,0 x 100,0 mm, Ecken mit 1 mm Fase | Vorgabe; Fase gegen die Eckgrenzschicht |
| Flanschaußenmaß | 160 x 160 mm, Dicke 7 mm | Platz für Dichtnut innerhalb des Lochkreises und für Gewindeeinsätze M3 x 5,7 (Flansch ≥ 7 mm, wie Auslegungsbericht 11) |
| Verschraubung | 8 x M3, 2 je Seite, Lochkreis als Rechteck 130 x 130 mm | Durchgangsbohrung Ø3,4 im Gegenstück, Gewindeeinsatz in der Messstrecke |
| Zentrierung | Bund 100 x 100 mm, 3,0 mm tief, Spiel 0,15 mm im Maß, Tasche 3,3 mm tief | wie `MODULE_FLANGE` am Ventilator; die Flansche liegen satt an |
| Zentrierstifte | 2 x Ø3 x 12 diagonal | Wiederholgenauigkeit beim Zusammenbau, damit die Düsenkalibrierung erhalten bleibt |
| Dichtung | Nut 5,5 x 1,5 mm, Band 5 x 3 mm selbstklebend, umlaufend innerhalb des Lochkreises, ≥ 1 mm Abstand zu allen Bohrungen | identisch zum Ventilator (`params.SEAL`); bei 620 Pa Unterdruck ist Dichtheit Pflicht |
| Wandstufe am Übergang | ≤ 0,2 mm, nur in Strömungsrichtung nach außen | gleiche Regel wie an der Kupplung |
| Druckentnahme | der Einlauf trägt 4 Wanddruckbohrungen Ø0,6 mm in der Beruhigungskammer, ringförmig verbunden, Anschluss Schlauchtülle 2 mm außen | Geschwindigkeitsmessung ohne Sonde im Strom |

**Druckverlustbudget** (bezogen auf den Staudruck in der Messstrecke,
etwa 480 bis 570 Pa; Herleitung in `Konzept.md` 3.1):

| Bauteil | zulässiger Verlustbeiwert | entspricht | Auflagen |
|---|---|---|---|
| Einlauf gesamt (Glocke, Wabe, Siebe, Düse) | ζ ≤ 0,10 | 48 bis 57 Pa | Kontraktionsverhältnis ≥ 6,25, also Beruhigungskammer ≥ 250 x 250 mm; Wabe plus 2 Siebe; Düsenlänge ≈ Eintrittsseite, Kontur 5. Ordnung (Bell/Mehta) |
| Diffusor 100 x 100 auf Ø150 | ζ ≤ 0,09 | 43 bis 51 Pa | äquivalenter Öffnungswinkel 2θ ≤ 10 Grad, also Länge ≥ 212 mm; weicher Übergang eckig auf rund; keine Stufe am Eintritt |
| Fangsicherung (gehört zu mir) | ζ ≤ 0,12 auf Ø150 | 17 bis 21 Pa | Stahldrahtgitter, Masche 20 bis 25 mm |

Wird das Budget überschritten, sinkt die Messstreckengeschwindigkeit.
Die Empfindlichkeit ist klein (50 % mehr Verlust kosten 0,5 m/s,
`Konzept.md` 3.1), das Budget ist also eine Richtschnur und keine harte
Grenze.

Weitere Auflagen an den **Diffusor**, die aus der Messung folgen:

- Innenwand glatt, keine Rippen oder Schraubenköpfe im Strom. Der
  Diffusor sitzt unmittelbar hinter der Nachlaufmessung; eine Störung
  dort verändert den statischen Druck an der Traversenstation.
- Der Diffusor muss **zerlegbar oder opferbar** sein: ein abgerissenes
  Profil fliegt durch ihn hindurch, bis es am Fanggitter hängt
  (`Konzept.md` 3.7).
- Der Klemmring für das Fanggitter sitzt am **Austritt** des Diffusors
  (Ø150) und wird von mir geliefert; der Diffusor braucht dort nur den
  Flansch nach F1.

---

## 3. Änderungswünsche an den Ventilator

### A1: Austrittsdiffusor Ø150 auf Ø220 (hoher Nutzen, kein Eingriff)

**Zustand: offen** (Frage 2 in `Konzept.md` 15).

**Was:** Ein gedrucktes Kegelstück, Eintritt Ø150, Austritt Ø220,
Länge etwa 250 mm (2θ ≈ 16 Grad), **hinter** dem bestehenden
Schutzgitter (Teil 09). Auf eigenen Füßen stehend, mit einer weichen
Manschette (Streifen der vorhandenen Silikonplatte 1,0 mm oder
Moosgummi) an den Gitterflansch angeschlossen.

**Warum:** Am Auslass Ø150 geht bei 0,30 m³/s die kinetische Energie
von **173 Pa** verloren, also 69 % der Ventilatorarbeit
(Auslegungsbericht 8.1 rechnet sie der Anlage zu, das ist richtig, aber
sie ist vermeidbar). Mit dem Austrittsdiffusor sinkt der Austrittsterm
am Betriebspunkt von 154 auf 68 Pa.

**Wirkung** (gerechnet mit dem Kennfeld aus `web/assets/simulation.json`,
`messeinrichtung/scripts/konzept_rechnung.py`):

| | ohne | mit |
|---|---|---|
| Betriebspunkt | φ = 0,944 | φ = 1,029 |
| Geschwindigkeit in der Messstrecke | 28,3 m/s | **30,9 m/s** |
| Druckbedarf der Anlage | 289 Pa | 229 Pa |
| P_DC am Motor | 160 W | **145 W** |
| Baulänge | | +250 mm |
| Masse | | etwa 350 g Filament |

**Warum das den Ventilator nicht berührt:**

- Keine Änderung an Teil 06 (Stator-Heckmodul) oder Teil 09
  (Schutzgitter). Der Austrittsdiffusor wird nur davorgestellt.
- Eigene Füße, weiche Manschette: **keine zusätzliche Masse auf den
  Dämpferelementen**, kein neuer Kipp-, Rutsch- oder
  Eigenfrequenznachweis (Auslegungsbericht 17.2, 17.5 bleiben gültig).
- Der Fingerschutz bleibt das Schutzgitter mit Schlitz 12 mm und
  237 mm Abstand zur Rotorhinterkante (ISO 13857). Der Diffusor
  vergrößert den Abstand, er verkleinert ihn nicht.
- Der Ventilator läuft mit kleinerer Arbeitszahl, also mit **weniger**
  Leistung, Strom und Lagerlast. Die Fehlanströmung geht von +1,6 auf
  -0,5 Grad, bleibt also innerhalb des Gültigkeitsbereichs des
  Kennfelds (-10 bis +8 Grad, Auslegungsbericht 19).

**Was ich von der Ventilatorsitzung brauche:** nur die Zustimmung, dass
der Austrittsdiffusor zur Messeinrichtung gehört und von mir
konstruiert wird (dann bekommt er eine Teilnummer in
`messeinrichtung/`), oder die Übernahme als Ventilatorteil. Technisch
geändert werden muss am Ventilator nichts.

**Falls abgelehnt:** Variante A mit 28,3 m/s ist voll brauchbar, der
Zielbereich 20 bis 30 m/s wird bis 28,3 m/s abgedeckt. Es ist kein
Ausschlusskriterium.

### A2: Bestätigung der Höhe der Kanalachse (169 mm)

**Zustand: offen.** Fuß, Portal und Waagenhöhe der Messstrecke sind von
F5 abhängig. Bitte bestätigen, dass die Achshöhe 169 mm in Rev. 5
endgültig ist, oder mitteilen, wenn sie sich noch ändern kann. Eine
spätere Änderung um mehr als ±5 mm macht den Fuß der Messstrecke und das
Portal neu (etwa 400 g Filament).

### A3: Bestätigung von Flansch und Dichtstelle am Diffusoraustritt

**Zustand: offen.** Bitte bestätigen, dass `FLANGE_DIFFUSOR` (Ø190,
8 x M3, Lochkreis 172, Dicke 6 mm, innen Ø150) und die Dichtnut nach
Auslegungsbericht 10a so bleiben. Davon hängen der Diffusorflansch und
der Klemmring der Fangsicherung ab.

### A4: Resonanzlauf-Daten, sobald sie vorliegen

**Zustand: offen, nicht dringend.** Falls der Ventilator einen
Resonanzlauf durchläuft (Stufe 2) oder bei der Inbetriebnahme
Sperrbereiche gefunden werden, brauche ich die Liste der
Sperrdrehzahlen. Der Messrechner muss die Geschwindigkeitsregelung
anders führen, wenn ein Gaswert in einen Sperrbereich fällt
(`Steuerung-API.md`, `warn`-Bits 8 und 16, Feld `adj`).

---

## 4. Änderungswünsche an die Firmware

### B1: Nimmt `throttle` gebrochene Prozentwerte an?

**Zustand: offen.** Die Geschwindigkeitsregelung im Messrechner
(`Konzept.md` 10.2) stellt den Gaswert mit **0,1 %** Auflösung, das
entspricht 1 µs Pulsbreite und ist von der LEDC-Auflösung (0,3 µs,
Auslegungsbericht 13) gedeckt. Frage: Verarbeitet
`{"cmd":"throttle","value":42.3}` bzw. `{"t":"th","v":42.3}` den
Nachkommawert, oder wird auf ganze Prozent gerundet? Bei Rundung auf
1 % springt die Geschwindigkeit in Schritten von etwa 0,4 m/s, das ist
für eine Polare bei konstanter Reynoldszahl zu grob.

**Falls gerundet wird, Wunsch:** `value` als Gleitkommazahl mit 0,1 %
Auflösung annehmen, oder alternativ einen Befehl `esc_us` mit direkter
Pulsbreitenvorgabe innerhalb der bestehenden Gasgrenze.

### B2: Mehrere Gasvorgaben pro Sekunde

**Zustand: offen.** Der Regler im Messrechner schickt 2 Gasvorgaben je
Sekunde. Frage: Ist das unkritisch, oder setzt jede neue Vorgabe die
Rampe zurück bzw. erzeugt sie einen Protokolleintrag (das
Ereignisprotokoll würde volllaufen)? Wunsch, falls nötig: Gasvorgaben
nicht protokollieren, solange sie sich um weniger als 1 % unterscheiden.

### B3: Zeitbezug für die Messdaten

**Zustand: offen, Vorschlag zur Klarstellung.** `zeit_unix_ms` ist 0,
solange keine Uhrzeit per SNTP geholt wurde
(`Steuerung-API.md` Abschnitt 8). Der Messrechner führt deshalb seine
eigene Uhr und schreibt zusätzlich das Feld `ms` (Laufzeit) mit, um
beide Datenströme zusammenzuführen. Das braucht keine Änderung, soll
aber in `docs/Steuerung-API.md` als empfohlenes Vorgehen für
Messrechner stehen.

### B4: Keine weitere Funktion gewünscht

Ausdrücklich **nicht** gewünscht: eine Geschwindigkeits- oder
Staudruckregelung in der Ventilatorfirmware, ein Eingang für den
Fensterschalter der Messstrecke, eine Not-Aus-Rückmeldung. Die
Messeinrichtung hält sich an die bestehende Schnittstelle; der
Fensterschalter hängt am Messknoten und wirkt über den Messrechner
(`Konzept.md` 10.3). Der Prüfmodus (6600 1/min) wird vom Messrechner
nicht angeboten.

---

## 5. Rückmeldungen an das Ventilatorprojekt (keine Änderung, nur Hinweis)

| Nr | Hinweis |
|---|---|
| H1 | Die Zählweise "Anlagenkennlinie = Verluste vor dem Ventilator + Austrittsenergie am Auslass" aus Auslegungsbericht 8.1/19 ist in `messeinrichtung/scripts/konzept_rechnung.py` nachgerechnet und reproduziert den Wert 212 Pa für "ohne Kanal" auf 1 Pa. Die Zählweise ist eindeutig und wird übernommen. |
| H2 | Die Vorgabe "Anlage = 250 Pa bei 0,30 m³/s" ist für einen echten Windkanal zu optimistisch: davon sind 173 Pa Austrittsenergie, für den ganzen Kanal blieben 77 Pa, gebraucht werden etwa 135 Pa. Der Ventilator ist dadurch nicht zu klein, der Betriebspunkt wandert nur auf φ = 0,94 (28,3 m/s statt 30 m/s). Für künftige Revisionen wäre eine Anlagenkennlinie von 290 Pa bei 0,30 m³/s die realistischere Vorgabe. |
| H3 | Der Einlaufschutz (Teile 31, 32) wird im Kanalbetrieb nicht verwendet; dort sitzt die Kupplung. Er bleibt für den Betrieb ohne Kanal sinnvoll. |
| H4 | Das Auslassgitter (Teil 09) kostet mit der neuen, druckbaren Lamellenform 31 Pa, also 12 % der Ventilatorarbeit. Mit dem Austrittsdiffusor A1 ließe es sich auf den größeren Austrittsquerschnitt Ø220 verlegen, wo es bei 7,9 m/s nur noch etwa 7 Pa kostet. Das wäre ein weiterer Gewinn von etwa 24 Pa, verlangt aber ein neues Gitter und einen neuen Fingerschutznachweis. **Nicht beantragt**, nur notiert. |

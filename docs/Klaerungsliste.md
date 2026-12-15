# Klärungsliste

Stand 14.12.2026, Rev. 10. Was noch gemessen, entschieden oder geliefert werden muss, und welche Teile daran hängen.

Rev. 10 hat die Messwerte vom 14.12.2026 eingearbeitet (Auslegungsbericht Abschnitt 21). Erledigte Punkte stehen
unten in Abschnitt F. Freigegebene Teile waren davon nicht betroffen.

## A. Messen am Motor (BULLET 4108-320)

| Nr | Was | Wie | Annahme jetzt | Betrifft |
|---|---|---|---|---|
| A3 | Axiale Lage von Flash-Anschluss und Reverse-Schalter am Mantel des Reglerteils (Winkel sind gemessen: 90 / 190 Grad im Uhrzeigersinn von den Kabeln) und ihr Überstand über Ø47 | Messschieber: Abstand von der Grundplatte bis Mitte Anschluss/Schalter; Überstand über den Mantel | ganze Höhe des Reglerteils (0–17 mm), Überstand 1 mm | nur Zugang und Freigang zum Magnetring von 05 (1,5 mm radial), keine Formänderung. Bitte bestätigen: Die Kabel treten an der Unterseite axial aus, mittig zwischen zwei Befestigungslöchern (so gedeutet) |

## B. Kaufteile im Steuerkasten

| Nr | Was | Wie | Betrifft |
|---|---|---|---|
| B1 | C14 im Prüfteil 30 (jetzt Platte 15): welches Feld (1,5 / 2,0 / 2,5 mm) rastet sauber, passt der Ausschnitt 47,2 x 27,5 | Prüfteil drucken, einsetzen, Spiel und Rastung beurteilen | 22 Steuerkasten (`INLET["panel_t"]` bleibt ANNAHME 2,0 mm bis zum Ergebnis) |
| B5a | Lage und Größe des ESP32-Moduls auf der Platine 40 x 60 (Modell: ESP32-DevKitC 54,4 x 27,9 mittig zwischen den Löchern) und Höhe der USB-Buchse | Messschieber: Abstand Modulrand zur langen Platinenkante, Modul über der Platine | USB-Öffnung in 22 und 40 (jetzt 16 x 10 mm mit Reserve) |
| B5b | **Verbaut ist ein 30-poliges DevKit** (2 x 15, Aufdrucke RX2/TX2/VN/VP, kein Pin „5V" sondern „VIN") — gesehen 14.12.2026. `CTRL["esp_board"]` und `["esp_pin_row"]` stehen noch auf DevKitC V4 (2 x 19, Reihenabstand 22,86 mm). Länge, Breite und Reihenabstand messen | Messschieber | Lochrasterplatine 40 x 60, USB-Öffnung in 22 und 40. **Nicht** die Firmware — alle belegten Pins sind herausgeführt |
| B6a | DC/DC: Bauteilhöhe über der Platinenunterseite | Messschieber | Freiraum (ANNAHME 15 mm, darüber viel Platz) |

## C. Display

| Nr | Was | Betrifft |
|---|---|---|
| C2a | Querabstand der Befestigungslöcher (Mitte–Mitte) | 23 Kastendeckel (Pfosten), ANNAHME 55 mm |
| C2b | Platinenlänge nachmessen: gemessen 118 mm, auf dem Foto sitzen die Löcher aber nahe am Rand (eher 108 mm bei 102 mm Lochabstand) | 23 (nur Hülle, 118 bleibt als Reserve) |
| C2c | Glas außen L x B und Höhe über der Platine (Pfosten Ø5,8 auf 102 brauchen Glas ≤ 95,6 mm lang) | 23, ANNAHME 95,5 x 62 / 4,5 mm |
| C4 | IPS oder TN | nur Information: mit 18 Grad Neigung reicht beides |
| C7 | **Controller bestätigen:** Beim ersten Einschalten die Kennung lesen (Ereignisprotokoll `display.ready`: „Kennung gelesen" oder „ANNAHME"). Ist sie nicht lesbar und das Bild falsch, `release.controller` von Hand setzen. Der Selbsttest (Konsole `t`, Reiter System) gibt die Kennung ebenfalls aus | Firmware |
| C8 | **Touch kalibrieren:** serielle Konsole, Taste `k`, vier Marken antippen. Vorher reichen die Eckwerte des Treibers nur für die beiden großen Schaltflächen | Firmware |
| C9 | ~~Pull-up T_IRQ im Deckel unmöglich~~ **entschärft 14.12.2026:** Das Modul wird jetzt aus **3,3 V** versorgt (J1 geschlossen), damit liegt am Steckverbinder 3,3 V statt 5 V. Der 10-kΩ-Pull-up ist gelötet. Eine zweite Bestückung im Deckel wäre zulässig, aber überflüssig (Elektroschema 9.4) | erledigt |
| C10 | **Last am 3,3-V-Regler des DevKit:** Die Anzeige hängt jetzt mit Logik **und** Hintergrundlicht am AMS1117 des DevKit-Boards. Messauftrag M9 (Elektroschema 9.8): Strom am 3,3-V-Pin und Temperatur des Reglers nach 10 min bei 60 % und bei 70 % Helligkeit | Firmware (Helligkeitsgrenze), Kasten (Wärme) |

## D. Entscheidungen und Lieferungen

| Nr | Was | Betrifft |
|---|---|---|
| D1 | Hand-Auslass (Diffusor) mit Flansch nach FLANGE_DIFFUSOR | 14 Klemmring Diffusor, 16 Aderkrone Diffusor |
| D2 | Prüfstück 13 von Xometry: welcher Schlitz passt (0,08 / 0,125 / 0,18 mm) | 03 Nabe, 04 Schaufeln (SLS) |
| D3 | Stufe 2 Drehzahlmessung: Magnet(e) in der Nabe (zwei gegenüber oder Magnet plus Gegengewicht) oder optischer Sensor. **Vor der SLS-Bestellung entscheiden**, weil die Nabe Taschen bekäme. | 03 Nabe |
| D4 | Klopftest am montierten Ventilator | 18 Dämpfer |
| D5 | Containmentblech: Material (S235JR geölt/lackiert oder verzinkt) | H1 |
| D6 | Handteile Einlauf, Kammer, Düse neu als Volumenkörper (STEP und STL aus dem Bauteil, nicht aus der Zeichnung) exportieren; Messstrecke, Auslass, Versuchskammer zeichnen | Windkanal |
| D7 | Fußplatte 21 und Prüfteil 30 als gedruckt bestätigen | Bauteilstatus |
| D8 | Glockenschrauben: Einschraubtiefe 7,0 mm (2,3 d, 1 mm Reserve zum 8-mm-Gewindegrund) bestätigen oder 7,5 mm (2,5 d, Reserve 0,5 mm) wählen | 05 Rotoradapter (nur Senkungstiefe) |
| D9 | Flash-Anschluss / Reverse-Schalter: Zugang nur vor dem Einbau oder bei abgenommenem Laufrad (Fenster in 07 sind nicht möglich, Bericht 21.3) – so akzeptiert? | 05, 07 |
| D10 | **Passwörter: entschieden 15.12.2026.** Zurück zu Standardpasswörtern `windkanal` (Oberfläche) und `windkanal24` (Zugangspunkt), kein Zwang zur Änderung mehr, nur ein wegklickbarer Hinweis. Die gewürfelten Erstpasswörter mit Zwangsdialog sperrten in der Praxis den Betreiber aus. Begründung in `firmware/lib/core/Credentials.h`. **Offen bleibt:** Wer das Gerät außerhalb eines privaten Netzes betreibt, muss das Passwort selbst ändern – darauf weisen Oberfläche, Anleitung und Flasher-Seite hin, mehr kann die Firmware nicht tun | erledigt (Firmware) |

## E. Wer was danach macht

- A3, B5a, B6a, C2a–C2c: Werte eintragen (`params/parameters.py`), `python scripts/generate_all.py`; danach Freigabe von 07, 22 (bzw. 40), 23, 28 und Bestellung SLS 03, 04, 05.
- B1: nach dem Druck von Platte 15 `INLET["panel_t"]` setzen.
- D2, D3, D8: vor der SLS-Bestellung.

## F. Erledigt (Rev. 10, gemessen 14.12.2026)

| Nr | Ergebnis | Folge |
|---|---|---|
| A1 | Gewindetiefe Glockenstirn 8 mm | 05: ISO 4762 M3 x 16, Einschraubtiefe 7,0 mm, Senkung 6,0 mm tief |
| A2 | Gewindetiefe Grundplatte 4 mm | 07: M3 x 12 bleibt, 3,0 mm Einschraubtiefe; keine Formänderung |
| A3 | Flash 90 Grad, Reverse 190 Grad im Uhrzeigersinn von den Kabeln, am Mantel | Modell 315 / 215 Grad; Zugang vor dem Einbau (Montageanleitung Schritt 5) |
| A4 | Reglerteil ca. 17 mm | nur Freigang (Glocke endet 17,5 mm vor der Grundplatte), keine Formänderung |
| B2 | C14: Körper 18,5 mm, mit Flachsteckern und Leitungen 30 mm | 18 mm Platz bis zur Haube 28, Haube unverändert |
| B3 | XT60: Lochabstand 25 mm, Ausschnitt mind. 19 x 12 mm | 22, 40 |
| B4 | Rundstecker ist **GX16-8**: Ø16,5, Abflachung 14,5, Wand max. 4,0 mm | D-Loch in 22, 40; alle Bezeichnungen GX12 -> GX16 |
| B5 | ESP32 auf Lochrasterplatine 40 x 60, Löcher 34 x 54, USB an der 40-mm-Seite | 4 Abstandshalter M3, Wannenstecker 2 x 7 gewinkelt an der inneren Kante |
| B6 | DC/DC 24 x 43, Ausleger 56, Löcher 47 | 2 Augen mit Einsatz M3 |
| B7 | keine separate Lochrasterplatine | Lochraster entfällt als eigenes Teil |
| C1 | Foto der Rückseite: Stiftleiste 1 x 14, Touch-Controller XPT2046, SD-Halter | Elektroschema X5 |
| C2 | Platine 118 x 62, Löcher Ø3,2 (M3), Längsabstand 102 bestätigt | Pfosten M3, Display um 18 Grad geneigt |
| C3 | Löcher Ø3,2 | Pfosten für M3 statt M2,5 |
| C5 | 14 Pins, keine eigene RGB-LED | Flachbandkabel 14-pol. |
| C6 | Transistor Q1 für die Hintergrundbeleuchtung auf dem Modul (Foto) | kein MOSFET auf der ESP32-Platine nötig (Software prüft) |
| – | Manschette Austrittsdiffusor (Nachtrag): Kegelmantel-Abwicklung statt geradem Streifen | Schablone `docs/pdf/Manschette_Schablone.pdf` |

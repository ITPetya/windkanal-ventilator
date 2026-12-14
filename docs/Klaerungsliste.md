# Klärungsliste

Stand 14.12.2026, Rev. 9. Was noch gemessen, entschieden oder geliefert werden muss, und welche Teile daran hängen.

Grundlage: Sensitivitätsprüfung am 14.12.2026. Jeder offene Wert wurde im Modell verändert, alle noch nicht freigegebenen Teile neu erzeugt und verglichen. Teile, deren Form sich dabei nicht ändert, sind freigegeben (Platten 10 bis 14). Ausnahme: Teile, bei denen der Wert zwar nicht die Form, aber die Passung prüft (unten als „Prüfung“ markiert).

## A. Messen am Motor (BULLET 4108-320)

| Nr | Was | Wie | Annahme jetzt | Betrifft |
|---|---|---|---|---|
| A1 | Gewindetiefe Glockenstirn (oben, 4 x M3) | Zahnstocher bis Grund, Markierung, messen; oder M3-Schraube vorsichtig bis zum ersten Widerstand, Überstand messen. Nie mit Kraft. | 3,0 mm | 05 Rotoradapter (Schraubenlänge, Prüfung), SLS-Bestellung |
| A2 | Gewindetiefe Grundplatte (unten, 4 x M3) | wie A1 | 3,0 mm | 07 Motoradapter (Schraubenlänge, Prüfung) |
| A3 | Lage Flash-Anschluss und Reverse-Schalter auf der Unterseite | Radius von der Mitte und Winkel zu einem der unteren Löcher | r = 5 mm | 07 Motoradapter (Fenster, Prüfung) |
| A4 | Länge des stehenden hinteren Teils, Gesamtlänge | Messschieber; Gesamtlänge laut Händler 35,9 mm bestätigen | 12,0 mm | nur Freigang-Prüfung, keine Formänderung |

## B. Kaufteile im Steuerkasten

| Nr | Was | Wie | Betrifft |
|---|---|---|---|
| B1 | C14 im Prüfteil 30: welches Feld (1,5 / 2,0 / 2,5 mm) rastet sauber, passt der Ausschnitt 47,2 x 27,5 | Einsetzen, Spiel und Rastung beurteilen | 22 Steuerkasten |
| B2 | C14 Einbautiefe hinter der Wand bis Ende Flachstecker | Messschieber | 28 Berührungsschutz (Prüfung), 22 |
| B3 | XT60-Einbaubuchse: Typ (XT60BE-F oder XT60E-F), Lochabstand, Ausschnitt | Messschieber | 22, 40 |
| B4 | GX12-8: Gewinde-Ø, nutzbare Gewindelänge (= max. Wanddicke) | Messschieber | 22, 40 |
| B5 | ESP32-DevKitC: Länge x Breite, USB an welcher Schmalseite | Messschieber | 22, 40 |
| B6 | DC/DC 24 auf 5 V: Entscheidung stärkerer Wandler (mind. 3 A empfohlen, Display), dann Maße L x B x H und Löcher | Messschieber | 22, 40 |
| B7 | Lochrasterplatine: Größe | Messschieber | 22, 40 |

## C. Display

| Nr | Was | Betrifft |
|---|---|---|
| C1 | Foto der Rückseite mit Beschriftung der Stiftleiste (Controller, Touch) | Firmware, Verdrahtungsplan |
| C2 | Platine L x B, Glas außen L x B, Höhe über und unter der Platine, Lage der Stiftleiste | 23 Kastendeckel |
| C3 | Lochdurchmesser der Befestigung (geplant M2,5-Pfosten, gemessen Ø3) | 23 |
| C4 | IPS oder TN (Blickwinkel; TN braucht eine schräge Konsole) | 23 |
| C5 | Eigene RGB-LED vorhanden oder nur Farbdisplay? (16 oder 13 Adern) | Stecker im Kasten, Verdrahtungsplan |
| C6 | Hintergrundlicht: Transistor auf dem Modul vorhanden? Sonst MOSFET auf der Adapterplatine | Adapterplatine Deckel |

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

## E. Wer was danach macht

- A1 bis A4, B1 bis B7, C2 bis C4: Werte an die Turbinen-Sitzung, ein Auftrag, danach Freigabe von 07, 22 (bzw. 40), 23, 28 und Bestellung SLS 03, 04, 05.
- C1, C5, C6: an die Software-Sitzung (Pins, Stecker) und in den Verdrahtungsplan.
- D2, D3: vor der SLS-Bestellung.

<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Reifegrad: was nachbaubar ist und was noch ungeprüft

Version 0.9.0-beta. **Nichts an dieser Messeinrichtung ist gebaut
worden.** Alles, was hier "geprüft" heißt, ist gerechnet, gegen eine
Quelle gestellt und von einem Skript oder einem Test nachgerechnet, und
nichts davon ersetzt eine Messung. Diese Tabelle sagt für jeden Teil
des Aufbaus, wie weit er ist, damit niemand eine Zahl für gemessen
hält, die es nicht ist.

## Die vier Stufen

| Stufe | Bedeutung | Was man damit tun kann |
|---|---|---|
| **A** | Geometrie steht, Prüfskript ohne Fehler, Druck- und Montagehinweise da | drucken und bauen; Maße sind nachgerechnet, aber nie an einem Bauteil nachgemessen |
| **B** | Funktion in Simulation oder im Test gezeigt, nie an Hardware | ausprobieren, Abläufe verstehen, vorführen |
| **C** | Entwurf und Rechnung da, aber ein wesentlicher Teil ist unbelegt | als Ausgangspunkt nehmen, mit eigener Prüfung |
| **D** | gerechnet, aber nicht konstruiert | selbst zeichnen, Anforderungen stehen bereit |

## Mechanik

| Teil | Nr | Stufe | Bemerkung |
|---|---|---|---|
| Messstrecke, Modul A und B | 101, 102 | A | Referenzausführung dieser Veröffentlichung, 924 cm3 PETG. Wandstufe am Stoß, Fenster, Druckringe und Taschen sind im Prüfskript |
| Fluchtlehre, Nullwinkellehre, Kalibrierkreuz | 103, 105, 122 | A | Hilfsmittel und Lehren; das Kalibrierkreuz braucht Prüfgewichte, die selbst herzustellen sind (Konzept 12) |
| Fensterrahmen mit Scheibe | 104 | A | Scheibe ist Kaufteil (PMMA 3 mm); Dichtheit **ungemessen** (Messliste 8) |
| Endscheiben, Beispielprofil | 106 bis 108 | A | Zunge und zwei Biegestäbe Ø3 statt durchgehender Welle; Winkelstreuung des Zungensitzes **ungemessen** (Messliste 4) |
| Waage: Messrahmen, Festrahmen, Labyrinthbuchse | 109, 113, 114 | A | Steifigkeit und Eigenfrequenz gerechnet (Konzept 4.1, 4.3); Übersprechen, Drift und Reibmoment der Buchse sind **ungemessen** (Messliste 2, 3, 14a). Rev. 3: 113 druckbar gemacht (E33); 113/114 druckbereit, Platte 103 (Entwurf), Freigabe erst nach Ausmessen der Zellen |
| Waagengehäuse, drei Schalen | 110 bis 112 | A | Dichtheit und Entlastungsschlauch gerechnet (Konzept 3.8); Gehäusedruck im Betrieb **ungemessen** (Messliste 14) |
| Portal: Fuß, Strebe, Querhaupt | 115 bis 117 | A | Rev. 3: vier Beine (E32). Steifigkeit gerechnet (Konzept 4.2), **ungemessen** (Bauplan K1-10). Druckbereit, Platten 101/102 (Entwurf) |
| Anschlagjoch | 136 | A | Rev. 3 (E33); Hysteresefreiheit der Fuge **ungemessen** (Bauplan K1-9) |
| Kalibrieraufbau: Wellensperre, Rollen, Gewichtsträger | 127 bis 131 | A | druckbereit, Platte 104 (Entwurf); Rollenreibung **ungemessen** (Bauplan K1-12) |
| Sichtbarmachung: Rauchsondenführung, Tuftlehre, Kamerabrücke, Leuchtenhalter | 132 bis 135 | A | konstruiert und geprüft (Prüfskript 8), **nie benutzt**; Verfahren in Bauplan 6 |
| Winkelantrieb: gedruckte Schnecke 1:20 und Rad | 118, 119 | A | Selbsthemmung gerechnet; Zahnbild und Verschleiß **ungeprüft** (Messliste 15). Druckrichtung von 119 ist nicht verhandelbar (Montage 1) |
| Nachlauftraverse: Arm und Lager | 120, 121 | A | Haltekraft ohne Strom **ungeprüft** (Messliste 20) |
| Fanggitter: Rahmen und Klemmplatte | 123, 126 | A | Formschluss gerechnet für den 100-g-Fall (45 J, Entscheidungen E25); Gewebe und Bruchdehnung **am Kauf zu prüfen** (Messliste 23, 24) |
| Einlegeschalen für den Wandversuch | 124 | A | nur für den Nachweis der Wandkorrektur nötig, Druck kann warten |
| Füße der Messstrecke | 125 | A | Höhenverstellung ist **gefordert, aber nicht konstruiert** (Entscheidungen E6) |
| Austrittsdiffusor | A1 | C | Maße und Rückgewinnungsgrad 0,70 gerechnet; der Grad ist eine **Annahme** (Messliste 13) |
| Versuchskammer | O | D | Anforderungen vollständig (`Anforderungen_Messstrecke.md` O), Geometrie nicht gezeichnet |
| Einlauf, Beruhigungskammer, Düse, Auslass | M5 | D | Druckbilanz und Siebwahl gerechnet (Konzept 3.1, 6), nicht konstruiert |
| Tausch als Einheit (P1 bis P4) | P | C | Vorschläge, nicht gebaut; Teile 115 und 125 bleiben unverändert |

## Elektronik und Firmware

| Gegenstand | Stufe | Bemerkung |
|---|---|---|
| Elektroschema, Pinbelegung, Sicherungen | A | nur Kleinspannung, zwei getrennte Versorgungen, ein Sternpunkt; **kein Netzteil geöffnet, nichts verdrahtet** |
| Firmware, hardwareunabhängige Logik (`lib/kern`) | B | 191 Prüfungen laufen auf dem Rechner (`test/run_host_tests.sh`) |
| Firmware, Treiber (HX711, AS5048A, TMC2209, BME280, SDP810, TCA9548A) | C | übersetzt, nie an einem Baustein gelaufen. Register, Zeiten und Drehrichtungen sind **ungeprüft**, siehe `firmware/README.md` 6 |
| Protokoll über USB, Messrechner gegen Firmware | B | gegen eine nachgebaute Firmware über ein Pseudoterminal geprüft |
| Berührungserkennung, Endschalter, Fensterschalter | C | Schaltung gerechnet, Funktion **ungeprüft** (Messliste 18) |

## Messrechner

| Gegenstand | Stufe | Bemerkung |
|---|---|---|
| Ablaufsteuerung, Abbruchgründe, Regelung auf Re | B | 102 Tests, Regelung in der Simulation 20 s ohne Überschwingen; Verstärkungen beruhen auf dRe/dGas = 1100 je Prozent, einer **Rechnung** (Messliste 21) |
| Wandkorrekturen, Nachlaufauswertung (Jones) | B | gegen die Quellen gerechnet und in beide Richtungen getestet; der **Nachweis am Kanal** fehlt (Messliste 16) |
| Auswertung, Unsicherheiten, Datenformat | B | vollständig, auch die Prüfung beim Lesen |
| Oberfläche, zweisprachig | B | läuft im Simulationsbetrieb; an Hardware nie bedient |
| Aerodynamik: eigenes Panelverfahren | B | gegen Lehrbuchwerte geprüft (NACA 0012 und 2412, Entscheidungen E13); reibungsfrei, also ohne Abriss |
| Aerodynamik: XFOIL | C | Aufruf, Eingabe und Parser sind da und getestet, **XFOIL selbst ist nicht beigelegt** und bei der Entwicklung nie gelaufen |
| Ersatzmodell für Abriss und Widerstand | C | Simulation, kein Messwert; in der Oberfläche als Simulation gekennzeichnet |
| Hardwarebetrieb (`HardwareMessknoten`), Kalibriereingabe | C | Gegenstelle geschrieben und gegen eine Attrappe geprüft, Kalibrierung ist noch von Hand in die Konfiguration zu tragen |

## Zahlen, die auf Annahmen beruhen

Alle Annahmen stehen mit Nummer, Grund und der Messung, die sie
erledigt, in `Konzept.md` 13; die Messungen selbst in `Konzept.md` 14.
Die vier, die am meisten bewegen:

| Annahme | Wert | Wirkung, wenn sie falsch ist |
|---|---|---|
| Rückgewinnungsgrad des Austrittsdiffusors | 0,70 | ±1,5 m/s in der Höchstgeschwindigkeit, also die Reynoldszahl |
| Kennlinie des Ventilators | aus der Simulationsdatei des Ventilatorprojekts | Betriebspunkt und damit jede Geschwindigkeit |
| Übersprechen der Waage | ≤ 2 % | entscheidet über das Kalibrierverfahren (K1 oder K2) |
| Bruchdehnung des Gitterdrahts | ≥ 30 % | darunter hält das Fanggitter den 100-g-Fall nicht, dann feinere Masche |

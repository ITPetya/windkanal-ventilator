<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Stand vor der Veroeffentlichung

Fassung **0.9.0-beta**, 14. Dezember 2026, Branch `software-1212`.

Diese Liste sagt, was fuer die Veroeffentlichung fertig ist und was
nicht. Der zweite Teil ist der wichtigere.

---

## Fertig

### Rechtliches

- [x] **MIT** fuer die Software (`firmware/LICENSE`), **CC BY-SA 4.0**
      fuer Konstruktion und Dokumentation (`../LICENSE`). Beide sagen
      ausdruecklich, was worunter faellt.
- [x] SPDX-Kopf in allen 101 Quell- und Hilfsdateien, dazu je eine englische Zeile
      zum Inhalt.
- [x] `THIRD_PARTY.md` mit allen Bibliotheken, Versionen und Lizenzen -
      einschliesslich der beiden unbequemen Befunde (LGPL beim
      Webserver, Widerspruch bei DallasTemperature).
- [x] Keine Analysedienste, keine Schriften von fremden Servern, keine
      CDN-Verweise **auf dem Geraet**. Das Geraet ruft von sich aus
      keine Adresse im Internet auf.

### Keine persoenlichen Angaben

- [x] Namen, Schulbezuege, Adressen, E-Mail, Sitzungsverweise aus
      Quelltext, Oberflaeche, Konfiguration und Dokumentation
      entfernt. Geprueft mit `grep` ueber den ganzen Arbeitsbaum.
- [x] Statt dessen: Projektname "Windkanal-Ventilator" /
      "Wind Tunnel Fan", Urheber "die Projektautoren".
- [x] Autorenfeld in `konstruktion-hand/Containmentblech.stp`
      neutralisiert.

### Zugangsdaten

Der Stand von Rev. 10c. Die Zwischenfassung mit gewuerfelten
Erstpasswoertern und erzwungener Aenderung ist zurueckgenommen - sie
sperrte in der Praxis den Betreiber aus, nicht den Fremden. Die
Begruendung steht ausfuehrlich in `lib/core/Credentials.h`; hier nur,
was geprueft ist.

- [x] **Standardpasswoerter** `windkanal` (Oberflaeche) und
      `windkanal24` (Zugangspunkt), an einer Stelle im Quelltext
      (`lib/core/Credentials.h`). OTA bleibt gewuerfelt.
- [x] Beide stehen in `README.md`, `docs/Steuerung-Inbetriebnahme.md`,
      `docs/Steuerung-API.md` und auf der Flasher-Seite, jeweils mit
      der Aufforderung, sie zu aendern.
- [x] **Kein Zwang, keine Sperre.** Der Zwangsdialog ist entfernt,
      ebenso die Ablehnung aller Befehle ausser Stopp. Statt dessen
      ein wegklickbarer Hinweisstreifen; `check_web.py` prueft, dass
      kein Rest des Dialogs stehengeblieben ist.
- [x] **Neues Passwort:** mindestens 8 Zeichen, nicht nur Leerraum,
      nicht gleich dem alten. Keine Sperrliste mehr.
- [x] Konsolenbefehl `p` (zweimal) setzt auf `windkanal` zurueck, wenn
      niemand das Passwort mehr kennt.
- [x] **Altbestand:** Steht `ui_pass_initial` noch, setzt der Start
      Anmelde- und AP-Passwort auf die Standardwerte zurueck und
      schreibt `web.password_default` ins Protokoll. Nur am Rechner
      geprueft (Testfaelle), **noch nicht am Geraet**.
- [x] 14 Testfaelle, darunter: der Standardwert ist als neues Passwort
      erlaubt, die Standardwerte sehen nicht nach gewuerfelten aus
      (sonst setzte der Start sie bei jedem Hochlauf zurueck), alle 31
      Zeichen des OTA-Vorrats erreichbar, 500 Ziehungen ohne
      Wiederholung, kaputte Zufallsquellen haengen nicht.

### Sicherheit

- [x] **Berstgefahr** wird vor jeder Freigabe bestaetigt: in der
      Oberflaeche mit Haekchen (bei jedem Oeffnen neu), auf der
      Anzeige in Rot, und in der Firmware ueber `hazard_ack` - ein
      Dialogfeld im Browser erreicht kein Messrechnerprogramm.
- [x] **Gasgrenze nicht anhebbar.** Feste Zahl (71,6 %), geprueft nach
      allen anderen Begrenzungen. Neun Testfaelle gehen die Wege
      einzeln durch, einschliesslich einer per JSON eingespielten
      Konfiguration.
- [x] **Schutzeinrichtungen** (GPIO35, Vorgabe aus): offen heisst
      keine Freigabe; laufender Betrieb faehrt mit der normalen Rampe
      herunter. 13 Testfaelle fuer den Eingang, 9 fuer sein
      Zusammenspiel mit der Freigabe.
- [x] Freigabe weiterhin nur mit Bestaetigung am Geraet, Stopp in der
      Oberflaeche hat Vorrang, nach jedem Neustart gesperrt.

### Oberflaeche

- [x] Zweisprachig (Deutsch, Englisch), in der Kopfzeile umschaltbar,
      Wahl je Browser.
- [x] BETA-Kennzeichen, Version, Lizenz und Projektadresse sichtbar.
- [x] `test/check_web.py` findet fehlende Uebersetzungen, laeuft im
      Testlauf mit, mit Gegentests nachgewiesen.

### Fuer Nachbauer

- [x] Web-Flasher: `bash tools/make_release.sh`, Anleitung in
      `tools/README.md`.
- [x] Das Skript prueft Offsets und Groessen selbst und bricht ab,
      statt ein Geraet unbrauchbar zu machen.

### Pruefstand

- [x] 4839 Einzelpruefungen in 386 Testfaellen, dazu 36 Pruefungen
      der Oberflaeche und 38 der Dokumentation. Alle gruen.
- [x] Alle fuenf Umgebungen uebersetzen warnungsfrei: `esp32_stufe1`,
      `esp32_stufe2`, `esp32_display`, `esp32_stufe1-ota`,
      `esp32_stufe2-ota`.
- [x] Belegung: Stufe 1 61,8 %, Stufe 2 63,2 %, mit Anzeige 67,5 % des
      App-Slots. Oberflaeche 147 kB von 384 kB Dateisystem.
- [x] `test/check_docs.py` prueft die Pintabellen in
      `docs/Elektroschema.md` 9.5 und `docs/Steuerung-Hardware.md`
      gegen `src/hal/Pins.h` - inklusive der Zusage, dass MOSI und SCK
      im Flachbandkabel Masse auf beiden Seiten haben. Gegenproben
      gemacht: falscher Pin in der Doku, fehlende Begleitmasse,
      wiederauferstandene RGB-LED, Ader 1 wieder auf 5 V, falscher
      Aufdruck - alle fallen auf.
- [x] `test/check_web.py` prueft zusaetzlich auf doppelte HTML-ids,
      darauf, dass die Bedienelemente des Hinweisstreifens, der
      Passwortaenderung und des Selbsttests im HTML stehen **und** in
      `app.js` benutzt werden, darauf, dass vom Zwangsdialog nichts
      uebrig ist, und darauf, dass jeder von `t()` benutzte
      Sprachschluessel in beiden Katalogen steht. Gegenproben gemacht
      (Knopf entfernt, doppelte id eingebaut, Schluessel geloescht,
      `pwForce` wieder eingefuegt).
- [x] `test_console.cpp` wirft die echten Sondierungsfolgen des
      ModemManager gegen die Burst-Regel der seriellen Konsole.
      Gegenproben gemacht: Grenze aufgeweicht, Kommando auf einen
      Grossbuchstaben gelegt - beides faellt auf.

---

## Offen

### Muss vor dem ersten Lauf mit Laufrad geschehen

- [ ] **Der DC/DC-Wandler ist zu knapp bemessen.** In der Stueckliste
      steht **>= 2 A** (E12, Sicherung 3 A) - **verbaut ist der
      1-A-Typ, und er bleibt es vorerst.** Fallen die Spitzen von WLAN
      und Beleuchtung zusammen, sieht das Ergebnis aus wie ein
      Brownout-Neustart, und man sucht an der falschen Stelle.

      Gegenmassnahme seit 14.12.2026: Die Hintergrundbeleuchtung
      laeuft gedimmt - Vorgabe 60 %, harte Obergrenze 70 %
      (`Limits::kBacklightMaxPct`), auch ueber die Konfigurationsdatei
      nicht anhebbar. Das senkt den Mittelwert von 226 auf 178 mA.
      **Den schlechtesten Fall senkt es kaum** (552 -> 488 mA): Dort
      ueberwiegt die 350-mA-Spitze des WLAN, und die haengt nicht an
      der Helligkeit. Das Dimmen kauft Waerme, nicht Spitzenstrom - es
      ersetzt den Tausch nicht.
- [ ] **Messauftrag Strom am 5-V-Zweig abarbeiten**
      (`docs/Elektroschema.md` 9.8, acht Messungen M1-M8). Bisher ist
      jede Zahl gerechnet, keine gemessen. Ergebnis gehoert in
      `docs/Steuerung-Hardware.md` Abschnitt 9, neben die
      Neustart-Diagnose.
- [ ] Die Freigabe-Zustandsmaschine ist **nur am Rechner** geprueft.
      Alle Fristen, Ablehnung, Countdown, Ausfall der Anzeige, Neustart
      und Stopp waehrend des Dialogfelds sind getestet - aber nie mit
      einem Finger auf einem echten Touchscreen.
- [ ] Die Anzeige ist **nie an Hardware gelaufen.** Es gibt sie noch
      nicht (s. unten).

### Haengt an fehlender Hardware

- [x] **Modul bekannt** (14.12.2026, `docs/img/display_rueckseite.jpg`):
      "4.0 TFT SPI 480X320 V1.1", Touch **XPT2046**, Versorgung
      **3,3 V** (Loetbruecke J1 geschlossen, Regler U1 des Moduls
      ueberbrueckt), Hintergrundlicht ueber Q1. Anschluss vollstaendig
      in `docs/Elektroschema.md` Abschnitt 9.
- [ ] **Messauftrag M9**: Last am 3,3-V-Regler des DevKit. Mit
      geschlossenem J1 haengen Logik **und** Hintergrundlicht der
      Anzeige an demselben kleinen Linearregler wie der ESP32 - 0,30 W
      Verlust im Ruhezustand, bis 0,86 W beim Senden, geschaetzt 50 bis
      69 K ueber Umgebung. Gerechnet, nicht gemessen
      (Elektroschema 9.7 b und 9.8).
- [ ] **Verbaut ist ein 30-poliges DevKit** (2 x 15), kein DevKitC V4.
      Fuer die Firmware folgenlos - alle Pins sind herausgefuehrt -,
      aber `CTRL["esp_board"]` und `["esp_pin_row"]` in
      `params/parameters.py` stehen noch auf 2 x 19 mit 22,86 mm
      Reihenabstand. Das betrifft die Lochrasterplatine und die
      USB-Oeffnung, nicht die Firmware (Klaerungsliste B5b).
- [ ] **Der Panelcontroller ist weiterhin ANNAHME** (ST7796S). Vom
      Foto nicht ablesbar. Die Firmware liest die Kennung beim Start;
      laesst sich das Modul nicht auslesen (MISO hinter einem
      einseitigen Pegelwandler), gilt die Annahme, und das steht so im
      Ereignisprotokoll. Dann `release.controller` von Hand setzen.
- [ ] **Touch kalibrieren.** Die Kalibrierung ist jetzt da (serielle
      Konsole, Taste `k`, acht Rohwerte in `release.touch_cal`), aber
      noch nicht durchgefuehrt - das geht erst am Geraet. Bis dahin
      gelten die Eckwerte des Treibers; die reichen fuer die beiden
      grossen Schaltflaechen des Freigabe-Dialogs.
- [x] **Pull-up an T_IRQ geloetet** (10 kOhm nach 3,3 V, im Kasten -
      Elektroschema 9.4). Ohne ihn meldete GPIO39 dauernd "gedrueckt"
      oder nie.
- [ ] **Selbsttest der Anzeige durchfuehren** (Konsole `t` oder
      *System* -> *Anzeige pruefen*). Er ist da und uebersetzt, aber
      noch nie auf dem Geraet gelaufen: Hintergrundlicht 0/50/100 %,
      Kennung, Farbflaechen, zehn Sekunden Touch-Rohwerte. Er ist die
      einzige Stelle, die 100 % Helligkeit fuer zwei Sekunden zulaesst;
      wer das aendert, liest `DisplayPanel.cpp`, Phase `Light100`.
- [ ] **Adapterplatine im Deckel bauen**: drei Bruecken
      (`T_CLK`/`T_DIN`/`T_DO`) und 220 µF, Elektroschema 9.3.
- [ ] **Schutzeinrichtungs-Eingang**: Logik und Konfiguration sind
      fertig und getestet, Reedkontakte und Pull-up sind nicht
      verbaut. Vorgabe abgeschaltet, also ohne Wirkung.

### Bewusst nicht gemacht

- [ ] **Quelltextkommentare bleiben deutsch.** 2764 Kommentarzeilen
      auf 12 511 Zeilen,
      die ueberwiegend *warum* erklaeren und nicht *was*. Sie nebenbei
      zu uebersetzen hiesse, sie zu riskieren; in einem Quelltext, der
      einen berstfaehigen Rotor dreht, ist ein fast richtiger Kommentar
      schlechter als ein deutscher. Stattdessen: eine englische Zeile
      je Datei, englische Bezeichner und API-Felder, vollstaendige
      englische Schnittstellenbeschreibung. Begruendung in
      `README.md`, Abschnitt "Sprache".
- [ ] **LVGL nicht verwendet.** 210 kB Flash und bis 60 kB Heap fuer
      eine Fensterverwaltung, die zwei Schaltflaechen verwaltet - auf
      der Anzeige wird ja nichts eingestellt.

### Vor dem Veroeffentlichen zu entscheiden

- [ ] **Die Git-Historie enthaelt persoenliche Angaben.** Die Commits
      tragen Name und E-Mail des Autors (normal und bei
      Open-Source-Projekten ueblich) sowie in den Texten Verweise auf
      Arbeitssitzungen. Der Arbeitsbaum ist sauber, die Historie nicht.
      Drei Moeglichkeiten:
      1. So lassen - Autorenangaben sind bei Open Source normal.
      2. `git filter-repo` ueber Autor und Commit-Texte laufen lassen -
         aendert alle Pruefsummen.
      3. Mit einem einzelnen Anfangs-Commit neu beginnen - verliert
         die Entstehungsgeschichte, und die ist bei diesem Projekt
         ein Teil des Werts.
      **Das ist keine technische Entscheidung und wurde deshalb nicht
      getroffen.**
- [ ] **Projektadresse** in `ProjectInfo.h` (`WK_PROJECT_URL`) ist ein
      Platzhalter und zeigt auf eine Adresse, die es noch nicht gibt.
      Vor der Veroeffentlichung auf das richtige Verzeichnis setzen -
      sie steht in der Oberflaeche und auf der Flasher-Seite.
- [ ] **Flasher-Seite veroeffentlichen** (GitHub Pages o. ae.). Web
      Serial braucht `https://`; auf einer `http`-Seite bleibt die
      Schaltflaeche grau.

---

## Reihenfolge fuer die Veroeffentlichung

1. `WK_PROJECT_URL` setzen.
2. Entscheiden, was mit der Git-Historie geschieht.
3. `bash test/run_host_tests.sh` - muss gruen sein.
4. `bash tools/make_release.sh` - erzeugt `release/`.
5. `release/` als GitHub Release anhaengen, `release/index.html` auf
   Pages legen.
6. **Vor dem ersten Lauf mit Laufrad:** Messauftrag 9.8 abarbeiten,
   DC/DC-Wandler tauschen.

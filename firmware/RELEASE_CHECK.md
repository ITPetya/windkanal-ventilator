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

- [x] **Kein Standardpasswort.** Jedes Geraet wuerfelt beim ersten
      Start Anmelde-, WLAN- und OTA-Passwort.
- [x] Anzeige auf serieller Konsole **und** auf dem Display, genau
      einmal, mit Rahmen.
- [x] Aenderung beim ersten Anmelden erzwungen; vorher lehnt die
      Firmware alles ab ausser `stop`, `disable`, `estop`.
- [x] Konsolenbefehl `p` (zweimal) wuerfelt neu, wenn niemand es mehr
      kennt.
- [x] 10 Testfaelle, darunter: alle 31 Zeichen erreichbar, keine
      verwechselbaren Zeichen, 500 Ziehungen ohne Wiederholung,
      kaputte Zufallsquellen haengen nicht.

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

- [x] 4699 Einzelpruefungen in 364 Testfaellen, dazu 11 Pruefungen
      der Oberflaeche. Alle gruen.
- [x] `esp32_stufe1`, `esp32_stufe2`, `esp32_display` uebersetzen
      warnungsfrei.
- [x] Belegung: Stufe 1 62,0 %, Stufe 2 63,4 %, mit Anzeige 67,1 % des
      App-Slots.

---

## Offen

### Muss vor dem ersten Lauf mit Laufrad geschehen

- [ ] **Der DC/DC-Wandler ist zu knapp bemessen.** Mit Anzeige 240 mA
      im Mittel, 570 mA Spitze an einem 1-A-Teil im geschlossenen
      Kasten. In der Stueckliste steht bereits **>= 2 A** (E12,
      Sicherung 3 A) - **verbaut ist er noch nicht.** Fallen die
      Spitzen von WLAN und Beleuchtung zusammen, sieht das Ergebnis
      aus wie ein Brownout-Neustart, und man sucht an der falschen
      Stelle.
- [ ] Die Freigabe-Zustandsmaschine ist **nur am Rechner** geprueft.
      Alle Fristen, Ablehnung, Countdown, Ausfall der Anzeige, Neustart
      und Stopp waehrend des Dialogfelds sind getestet - aber nie mit
      einem Finger auf einem echten Touchscreen.
- [ ] Die Anzeige ist **nie an Hardware gelaufen.** Es gibt sie noch
      nicht (s. unten).

### Haengt an fehlender Hardware

- [ ] **Anzeigebaustein und Touch sind ANNAHME.** ILI9486 oder
      ST7796S, XPT2046 oder FT6x36 - beide Paare werden beim Start
      erkannt, aber viele guenstige Module lassen sich gar nicht
      auslesen (MISO nicht belegt). Dann muss `release.controller` von
      Hand gesetzt werden. Klaert sich mit dem Foto des Moduls.
- [ ] **Touch nicht kalibriert.** `getTouch()` wird unkalibriert
      benutzt. Das reicht fuer zwei grosse Schaltflaechen, aber die
      Kalibrierung fehlt und sollte nach dem Einbau nachgeholt werden.
- [ ] **Schutzeinrichtungs-Eingang**: Logik und Konfiguration sind
      fertig und getestet, Reedkontakte und Pull-up sind nicht
      verbaut. Vorgabe abgeschaltet, also ohne Wirkung.

### Haengt an einer anderen Arbeitssitzung

- [ ] **Variante "Plug and Play"** (externes 24-V-Tischnetzteil).
      Das Konfigurationsfeld `variant` ist da und die Oberflaeche
      zeigt es an, aber auf `main` gibt es die Variante baulich noch
      nicht - die Dokumentation kennt nur den LRS-350-24 im Sockel.
      Vorgabe steht deshalb auf leer, und die Oberflaeche sagt "nicht
      angegeben", statt eine Variante zu behaupten. Wird ausgearbeitet,
      sobald sie auf `main` steht (so abgesprochen).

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
6. **Vor dem ersten Lauf mit Laufrad:** DC/DC-Wandler tauschen.

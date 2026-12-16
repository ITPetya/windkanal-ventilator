<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# RELEASE_CHECK: Stand der Veröffentlichung

Version **0.9.0-beta**, Ordner `messeinrichtung/`. Diese Datei sagt, was
für die Veröffentlichung fertig ist, was offen ist und was nur jemand
mit dem Aufbau vor sich entscheiden kann. Sie ist die Übergabe an die
Veröffentlichung des Gesamtprojekts.

**Warum beta:** Die Messeinrichtung ist vollständig gerechnet,
konstruiert, dokumentiert und in Software abgebildet, aber **kein Teil
ist gebaut und keine Zahl ist gemessen**. Was wie weit ist, steht je
Baugruppe in `docs/Reifegrad.md`.

---

## 1. Fertig

### Rechtliches und Neutralität

- [x] `LICENSE.md` mit Zuordnung Pfad zu Lizenz, `LICENSES/CC-BY-SA-4.0.txt`
      (Volltext von creativecommons.org) und `LICENSES/MIT.txt`.
- [x] SPDX-Kopf in **jeder** Quelldatei: `SPDX-License-Identifier` und
      `SPDX-FileCopyrightText`, Werkzeug- und Datendateien eingeschlossen.
- [x] `THIRD_PARTY.md`: kein fremder Quelltext im Ordner; Werkzeuge,
      deren Lizenzen und die verwendete Literatur sind aufgeführt.
- [x] Keine persönlichen Angaben: keine Namen, keine Adressen, keine
      Mailadressen, keine Rechnerpfade, kein Bezug auf eine Schule, eine
      Einrichtung oder einen Anlass.
- [x] Keine Hinweise auf Sitzungen, Chats oder Arbeitsverläufe. Das
      Entscheidungsprotokoll heißt `docs/Entscheidungen.md` und enthält
      nur Sachentscheidungen mit Begründung.
- [x] Kein festes Standardpasswort. Der Messrechner nimmt das Passwort
      der Ventilatorsteuerung aus `MESSRECHNER_VENTILATOR_PASSWORT` oder
      aus `--ventilator-passwort`, speichert es nie in der
      Konfigurationsdatei und verweigert die Anmeldung ohne Passwort mit
      einer Meldung, die beide Wege nennt. Die Attrappe würfelt bei
      jedem Start ein neues Passwort und gibt es aus.

### Oberfläche und Software

- [x] Alle Meldungen zweisprachig: eine Quelle (`messrechner/texte.py`),
      die Deutsch und Englisch als Paar über die Schnittstelle schickt.
- [x] Alle festen Texte der Oberfläche zweisprachig über `data-t`-Schlüssel
      (`messrechner/web/texte.js`), Umschalter DE / EN, Sprache wird
      gemerkt, Vorbelegung aus der Browsersprache.
- [x] Tests erzwingen die Zweisprachigkeit: jeder Schlüssel in beiden
      Sprachen, jeder benutzte Schlüssel vorhanden, gleiche Platzhalter
      in beiden Sprachen, keine deutschen Literale mehr in `app.js`
      (`messrechner/tests/test_oberflaeche.py`).
- [x] Version `0.9.0-beta` an einer Stelle (`messrechner/__init__.py`),
      in der Schnittstelle (`/api/zustand`), im Kopf der Oberfläche und
      in der Firmware (`FW_VERSION`).
- [x] BETA-Kennzeichen sichtbar: Abzeichen neben dem Titel und ein
      Hinweisband über dem Inhalt, beides zweisprachig.
- [x] 102 Tests des Messrechners grün, 191 Prüfungen der Firmwarelogik
      grün, Prüfskript der Geometrie ohne Fehler und ohne Warnung.

### Für Nachbauer

- [x] Die Module 101 und 102 sind die **Referenz-Messstrecke** der
      Veröffentlichung: Druckteile mit Skript, Maßzeichnung (A3-PDF),
      Toleranzliste und Prüfverfahren. Niemand muss eine eigene
      Messstrecke zeichnen, um anzufangen.
- [x] Der Weg **ohne Messeinrichtung** ist beschrieben: Kanal,
      Fanggitter und Versuchskammer, ohne Waage und ohne Elektronik
      (`docs/Anforderungen_Messstrecke.md` O).
- [x] `docs/Reifegrad.md`: vier Stufen, je Baugruppe eingeordnet, mit
      Benennung dessen, was ungemessen ist.
- [x] `SICHERHEIT.md`: Berstgefahr des Ventilators, Unterdruck,
      Fanggitter als Pflicht, Modell sichern, Versuchskammer, Elektrik,
      Lärm, Prüfung vor jedem Lauf. So geschrieben, dass die
      Veröffentlichung des Gesamtprojekts die Datei unverändert
      übernehmen kann.
- [x] Stückliste maschinenlesbar: `stueckliste/stueckliste.csv`
      (32 Kaufteile, drei Stufen) und `stueckliste/fremdfertigung.csv`
      (27 Druckteile einzeln plus Zuschnitte), erzeugt von
      `scripts/stueckliste.py`, Druckteile aus der Geometrie.
- [x] Schnellstart ohne Hardware im `README.md`: Oberfläche im
      Simulationsbetrieb, eine Polare im Zeitraffer in etwa einer Minute.

---

## 2. Offen: Entscheidungen, die jemand treffen muss

| Nr | Entscheidung | Lage | Vorschlag |
|---|---|---|---|
| R1 | **Namentlicher Rechteinhaber** | Alle Dateien nennen "windkanal-ventilator contributors". Das ist zulässig, aber für CC BY-SA ungewöhnlich: Die Namensnennung braucht einen Namen, den Nachnutzer schreiben können. | Entweder bei der neutralen Form bleiben und in `LICENSE.md` eine Namensform für die Nennung vorgeben, oder vor der Veröffentlichung einen Namen oder ein Pseudonym eintragen (eine Zeile je Datei, Skript vorhanden). |
| R2 | **Lizenz der Skripte** | `scripts/` und `params/` sind CC BY-SA, weil die Skripte die Konstruktion **sind**. Für Quelltext ist CC BY-SA aber unüblich (Share-Alike auf Code, keine Patentklausel). | So lassen (die Skripte erzeugen Geometrie, nicht Software) oder `scripts/` auf MIT umstellen und nur `params/`, `docs/`, `out/`, `stueckliste/` bei CC BY-SA lassen. |
| R3 | **Arbeits-Reynoldszahl** | Re = 7,5·10⁴ ist mit dem Fanggitter über die ganze Polare nicht haltbar (27,4 m/s im Abriss gegen 28,4 m/s nötig). | Entweder `re_soll` auf 7,0·10⁴ (eine Zeile in `messrechner/konfig.py`, 3 % Reserve) oder der Ventilator darf dauerhaft 6000 1/min drehen (Änderungswunsch A5 in `docs/Schnittstellen.md`). Bis dahin steht im Bericht eine Zahl, die der Aufbau nicht einhält. |
| R4 | **Zentrierbund statt Stifte** | Die Flansche zentrieren mit zwei Stiften Ø3; die ursprüngliche Vorgabe nannte einen Zentrierbund. | Bei den Stiften bleiben (ein gedruckter Bund wird beim Schrumpfen oval). Ein Bund ändert alle vier Stöße. |
| R5 | **Tausch als Einheit (P1 bis P4)** | Vorschläge gerechnet, nicht gebaut; P1 ändert das Lochbild von 115 und 125. | Erst bauen, wenn jemand die Versuchskammer wirklich oft tauscht. |
| R6 | **Tischmaß, Budgetgrenze, Termine** | Gerechnet wird mit Variante B (Kanal 1423 mm, Bauhöhe 600 mm, Breite 400 mm) und 543 Euro. Ob der Tisch das hergibt, weiß nur, wer ihn hat. | Vor der Bestellung nachmessen; Variante D (1858 mm) ist nur eine andere Zahl in der Parameterdatei. |

## 3. Offen: was nur am gebauten Aufbau geht

- Die **26 Messungen** aus `docs/Konzept.md` 14. Ohne sie bleiben 47
  Annahmen Annahmen (`docs/Konzept.md` 13).
- Alle **Treiber der Firmware** an echten Bausteinen: Register, Zeiten,
  Drehrichtungen, Prüfsummen (`firmware/README.md` 6).
- **Kalibrierung der Waage** samt Übersprechmatrix; die Eingabe erfolgt
  bisher von Hand in die Konfiguration.
- **Geräuschpegel** und damit die Frage nach Gehörschutz
  (`SICHERHEIT.md` 7).
- **Dichtheit** von Messstrecke, Waagengehäuse und Versuchskammer.
- **Bruchdehnung des Fanggitterdrahts**: entscheidet, ob die
  Fangsicherung den 100-g-Fall wirklich hält.

## 4. Offen: was die Veröffentlichung des Gesamtprojekts noch braucht

Diese Punkte liegen außerhalb von `messeinrichtung/` und sind hier
bewusst nicht angefasst worden:

- [ ] Lizenzdateien und SPDX-Köpfe für den **Ventilator** und den Kanal
      (derselbe Schnitt: Konstruktion CC BY-SA, Software MIT).
- [ ] Eine Sicherheitsunterlage des Gesamtprojekts, die `SICHERHEIT.md`
      übernimmt und um die Gefährdungen des Ventilators ergänzt
      (Berstgefahr, Netzspannung im Steuerkasten, Schutzkontakte).
- [ ] `README.md` des Repositorys: Einstieg, Rechtliches, Haftung,
      Hinweis auf den Beta-Stand.
- [ ] Festlegung, wie Beiträge angenommen werden (oder der ausdrückliche
      Hinweis, dass keine angenommen werden).
- [ ] Ein Versionsschild (Tag) und ein Änderungsprotokoll über alle
      Teilprojekte hinweg.
- [ ] Prüfung, ob die beigelegten Ergebnisdateien in `out/` mit
      veröffentlicht werden sollen (sie sind erzeugbar, machen aber den
      Einstieg leichter).

## 5. Prüfung vor dem Veröffentlichen

```bash
cd messeinrichtung
python -m unittest discover -s messrechner/tests -t . -q   # 112 Tests
python -m unittest scripts.test_schichtpruefung            # 5 Tests
python scripts/konzept_rechnung.py                         # Zahlen des Konzepts
python scripts/pruefskript.py                              # Geometrie, 0 Fehler
python scripts/stueckliste.py                              # Stücklisten neu
python scripts/druckfreigabe.py                            # Platten 101-104, Schichtprüfung
firmware/test/run_host_tests.sh                            # 191 Pruefungen
grep -rL SPDX-License-Identifier --include="*.py" --include="*.js" \
     --include="*.css" --include="*.html" --include="*.h" --include="*.cpp" .
```

Der letzte Aufruf muss leer bleiben: Jede Quelldatei trägt einen
Lizenzkopf.

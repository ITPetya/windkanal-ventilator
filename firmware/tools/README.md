<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Firmware aufspielen ohne PlatformIO (Web-Flasher)

Für Nachbauer, die nur den Ventilator wollen und keine
Entwicklungsumgebung. Der Browser spielt die Firmware direkt auf den
ESP32; es wird nichts installiert.

For people rebuilding the fan who do not want a development
environment: the browser flashes the firmware directly onto the ESP32,
with nothing to install.

## Für Nachbauer

1. Die Seite in **Chrome, Edge oder Opera** öffnen. Firefox und Safari
   können kein Web Serial, und am Telefon geht es nicht.
2. Motor **abstecken**. Beim Aufspielen startet das Gerät mehrfach neu.
3. ESP32 per USB anschließen und auf die Schaltfläche drücken.
4. Danach mit dem WLAN-Zugangspunkt `Windkanal-Ventilator` verbinden
   (Passwort `windkanal24`), `http://windkanal.local` öffnen und sich
   mit `windkanal` anmelden.
5. **Passwort ändern** unter *System*. Solange der Standardwert gilt,
   weist die Oberfläche oben darauf hin.

Aufspielen löscht die Konfiguration, einschließlich eines selbst
gesetzten Passworts. Das ist beabsichtigt: Ein frisch aufgespieltes
Gerät ist ein neues Gerät – danach gelten wieder die
Standardpasswörter.

Unter Linux muss der Benutzer in der Gruppe `dialout` sein, sonst
erscheint das Gerät nicht in der Auswahl:

```bash
sudo usermod -aG dialout "$USER"   # danach ab- und wieder anmelden
```

## Für die, die die Seite bauen

```bash
cd firmware
bash tools/make_release.sh              # alle drei Umgebungen
bash tools/make_release.sh esp32_stufe1 # nur eine
```

Das Ergebnis liegt in `firmware/release/` und besteht aus einem Ordner
je Umgebung plus `index.html`. Der Ordner ist **nicht eingecheckt** –
er wird aus dem Quelltext gebaut und gehört an eine Veröffentlichung
(GitHub Release, GitHub Pages).

Ausprobieren:

```bash
cd firmware/release
python3 -m http.server 8000
# dann http://localhost:8000
```

Web Serial gibt es nur über `https://` oder `http://localhost`. Auf
einer `http`-Seite im Netz bleibt die Schaltfläche grau – das ist eine
Browserregel, kein Fehler der Seite.

## Was das Skript prüft

Zwei Dinge, die ein Gerät unbrauchbar machen können:

* **Der Offset des Dateisystems** wird aus `partitions_4mb.csv`
  gelesen, spaltenweise, und muss hinter beiden App-Slots liegen. Beim
  ersten Versuch stand hier ein regulärer Ausdruck, der gierig war und
  die *Größe* (`0x60000`) statt des *Offsets* (`0x390000`) nahm –
  `0x60000` liegt mitten im ersten App-Slot. Der Flasher hätte das
  Dateisystem über die laufende Firmware geschrieben, und der Fehler
  hätte ausgesehen wie ein kaputtes Kabel.
* **Die Größen**: Dateisystemabbild gegen seine Partition, Firmware
  gegen den App-Slot. Das Skript bricht ab, statt etwas Halbes zu
  erzeugen.

Die Version im Manifest kommt aus `lib/core/ProjectInfo.h` und wird
nicht von Hand eingetragen. Eine Versionsnummer, die im Flasher anders
steht als in der Firmware, ist schlimmer als gar keine – man glaubt
dann zu wissen, was auf dem Gerät läuft.

## Ein Hinweis zur Ehrlichkeit

Die Flasher-Seite lädt [ESP Web Tools](https://github.com/esphome/esp-web-tools)
von einem CDN (unpkg.com). Das ist der einzige Ort in diesem Projekt,
an dem etwas von außen nachgeladen wird; die Oberfläche **auf dem
Gerät** kommt ohne jede fremde Adresse aus, und die Firmware ruft von
sich aus nichts im Internet auf.

Wer auch das nicht will, nimmt PlatformIO:

```bash
pio run -e esp32_stufe1 -t upload
pio run -e esp32_stufe1 -t uploadfs
```

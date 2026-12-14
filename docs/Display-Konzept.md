# Anzeige am Steuerkasten - Konzept

**Stand:** 14. Dezember 2026 · Branch `software-1212` · Konzept vor der
Umsetzung, wie beauftragt.

Dieses Dokument legt drei Dinge fest, bevor Code entsteht: den
**Zustandsablauf der Freigabe**, die **Pinbelegung** und den
**Speicherbedarf**. Alles andere (Seitenaufbau, Farben, Schriftgroessen)
folgt daraus und steht in der Umsetzung.

---

## 0. Was die Anzeige ist und was sie nicht ist

Die Anzeige **zeigt an** und **bestaetigt die Freigabe**. Mehr nicht.

Es gibt auf ihr **keine Fahrbefehle**: keinen Start, keinen Sollwert,
keine Voreinstellungen. Gefahren wird weiter ueber die Weboberflaeche.

Der Grund ist nicht Bequemlichkeit, sondern Zustaendigkeit. Die Freigabe
soll bezeugen, dass **jemand am Geraet steht und hinsieht** - dass der
Kanal frei ist, das Gitter sitzt und niemand die Haende drin hat. Diese
Aussage kann nur treffen, wer dort steht. Haette dieselbe Person dort
auch den Startknopf, waere die Freigabe keine zweite Instanz mehr,
sondern nur ein zusaetzlicher Tastendruck auf demselben Weg.

Umgekehrt gilt: **Stopp in der Weboberflaeche hat immer Vorrang.**
Anhalten darf jeder, jederzeit, von ueberall. Nur das Anfahren braucht
zwei Beteiligte.

Der Not-Aus-Zwischenstecker bleibt der einzige Not-Aus. Die Anzeige ist
kein Sicherheitsbauteil im Sinne einer Schutzeinrichtung; sie ist eine
organisatorische Massnahme, die eine technische nicht ersetzt.

---

## 1. Zustandsablauf der Freigabe

### 1.1 Die Zustaende

Die Freigabe ist eine **eigene** Zustandsmaschine, getrennt von
`FanState`. Beide zusammen ergeben erst, was auf der Anzeige steht
(Abschnitt 1.5).

| Zustand | Bedeutung |
|---|---|
| `NoJob` | Keine Freigabe, keine angefordert. Ruhezustand. |
| `Requested` | Jemand hat in der Weboberflaeche angefordert. Auf der Anzeige blinkt die Nachfrage. **60 s** Frist. |
| `GrantedIdle` | Am Geraet bestaetigt, Ventilator steht. **60 s** Frist zum Anfahren. |
| `GrantedRunning` | Ventilator laeuft. Nachbestaetigung alle **5 min**. |
| `Reconfirm` | Die 5 min sind um. Blinkende Nachfrage mit **30-s**-Countdown, Ventilator laeuft weiter. |
| `Lapsing` | Nicht bestaetigt oder abgelehnt. Der Ventilator faehrt mit der **normalen Rampe** herunter, die Freigabe ist weg. |

`Lapsing` ist kein Fehlerzustand. Es wird nicht notgebremst, sondern
heruntergefahren wie bei einem gewoehnlichen Stopp. Ein abgelaufener
Zeitgeber ist kein Grund, das Laufrad hart abzubremsen - das waere
mechanisch die schlechtere Entscheidung als ein geordnetes Austrudeln.

### 1.2 Das Diagramm

```
                  ┌──────────────────────────────────────────────┐
                  │  Einschalten / jeder Neustart  ──►  NoJob    │
                  └──────────────────────────────────────────────┘

                                    NoJob
                                      │
              Web: "Freigabe anfordern"│
                                      ▼
                  ┌───────────────────────────────────────┐
                  │ Requested          Frist 60 s         │
                  │ Anzeige: blinkende Nachfrage          │
                  │ "Freigabe anfordern von <Name>"       │
                  │ [Bestaetigen]        [Ablehnen]       │
                  └───┬───────────────┬──────────────┬────┘
        Bestaetigen   │    Ablehnen   │   60 s um    │
                      ▼               ▼              ▼
                 GrantedIdle        NoJob          NoJob
                                  (Meldung:      (Meldung:
                                  abgelehnt)     verfallen)
                      │
   ┌──────────────────┴───────────────────┐
   │ GrantedIdle        Frist 60 s        │
   │ Anzeige: "Bereit - noch 47 s"        │
   └───┬──────────────────────────┬───────┘
 Web:  │                   60 s   │
 start │                   um     │
       ▼                          ▼
  GrantedRunning                NoJob
       │                     (Meldung:
       │                     Freigabe verfallen,
       │                     nicht angefahren)
       │
       │  alle 5 min
       ▼
  ┌──────────────────────────────────────┐
  │ Reconfirm       Countdown 30 s       │
  │ Anzeige: blinkend, Ventilator laeuft │
  │ [Bestaetigen]        [Ablehnen]      │
  └───┬──────────────┬───────────────┬───┘
      │ Bestaetigen  │ Ablehnen      │ 30 s um
      ▼              ▼               ▼
  GrantedRunning   Lapsing ◄───────────┘
  (5 min neu)        │
                     │ Rampe auf null (normal)
                     ▼
                   NoJob

  Aus JEDEM Zustand:
    Web "Stopp"          ──►  NoJob      (Vorrang, immer)
    Stoerung             ──►  NoJob      (FanState = Fault)
    Anzeige meldet sich  ──►  Lapsing wenn GrantedRunning,
    nicht mehr                sonst NoJob
    Neustart             ──►  NoJob      (Wiederanlaufschutz)
```

### 1.3 Die Fristen

| Frist | Vorgabe | Einstellbereich | Warum begrenzt |
|---|---|---|---|
| Anforderung gilt | 60 s | 15 - 120 s | Kuerzer als 15 s schafft niemand, der erst hinsehen soll. Laenger als 2 min heisst, die Anforderung steht noch, wenn der Anfordernde laengst weg ist. |
| Freigabe im Stillstand | 60 s | 30 - 300 s | Eine Freigabe, die ungenutzt steht, ist eine Einladung. |
| Nachbestaetigung im Lauf | 5 min | **1 - 10 min** | Vom Auftraggeber so vorgegeben. Ueber 10 min waere die Nachbestaetigung Zierrat: Ein Messlauf dauert selten laenger, und wer eine Stunde Ruhe will, bekommt sie nicht. |
| Countdown der Nachbestaetigung | 30 s | 10 - 60 s | Lang genug, um die Hand vom Messrechner zum Kasten zu bringen; kurz genug, dass es nicht zur Gewohnheit wird, es auszusitzen. |

Die Werte stehen in `config.json` unter `release` und sind in der
Weboberflaeche sichtbar. Geaendert werden koennen sie nur **innerhalb
dieser Grenzen**; `Config::validate()` begrenzt, wie bei allen anderen
Grenzwerten auch, und schreibt eine Anmerkung.

Alle Fristen sind in der Weboberflaeche **sichtbar**, auch waehrend sie
laufen (Restzeit in der Telemetrie). Wer anfordert, soll nicht raten
muessen, wie lange er noch hat.

### 1.4 Anzeige fehlt oder faellt aus

**Ohne Anzeige keine Freigabe, also kein Betrieb.** Laeuft der
Ventilator und die Anzeige meldet sich nicht mehr, faehrt er herunter
(`Lapsing`, normale Rampe).

"Meldet sich nicht mehr" heisst: Die Anzeigeaufgabe hat laenger als
**2 s** kein Lebenszeichen an die Freigabelogik gegeben - dieselbe
Frist wie beim Totmann der Bedienoberflaeche, und aus demselben Grund.
Ein eingefrorenes Bild sieht aus wie ein gueltiges; der Unterschied ist
nur am Lebenszeichen zu erkennen.

Erkannt wird ausserdem beim Start, ob der Anzeigebaustein ueberhaupt
antwortet (Lesen der Controller-Kennung ueber SPI). Antwortet er nicht,
steht das als Stoerung im Protokoll und in der Weboberflaeche.

> ### Entscheidung: zwei Stufen statt eines Schalters
>
> Der Auftrag nennt einen Konfigurationsschalter **"Freigabe ohne
> Anzeige"** (Vorgabe aus, mit Warnung). Den gibt es.
>
> Er allein reicht aber nicht, und zwar wegen des bestehenden Aufbaus:
> Im heutigen Steuerkasten ist **keine Anzeige bestueckt**
> (`Pins.h`, `docs/Elektroschema.md` Abschnitt 4.1). Waere die Anzeige
> ab sofort Pflicht und der Schalter aus, liesse sich der fertig
> aufgebaute Windkanal nach dem naechsten Update **nicht mehr fahren**,
> bis jemand den Schalter findet. Ein Update, das die Anlage stillegt,
> ist kein Sicherheitsgewinn - es ist der schnellste Weg dazu, dass der
> Schalter dauerhaft an bleibt und niemand mehr weiss, warum.
>
> Deshalb zwei Stufen:
>
> 1. **Bauoption `WK_WITH_DISPLAY`** - ob diese Firmware ueberhaupt
>    eine Anzeige kennt. In einem Programm ohne Anzeigenunterstuetzung
>    bleibt die Freigabe wie bisher: in der Weboberflaeche erteilt,
>    nach jedem Neustart gesperrt. Der heutige Aufbau laeuft
>    unveraendert weiter.
> 2. **Konfigurationsschalter `release.allow_without_display`**
>    (Vorgabe **aus**) - in einem Programm **mit** Anzeige: ob ohne
>    bestaetigende Anzeige gefahren werden darf. Aus heisst: nein.
>    An heisst: ja, und die Weboberflaeche traegt dann dauerhaft einen
>    roten Streifen "Freigabe ohne Anzeige - nur fuer Pruefzwecke",
>    und jeder Start steht so im Ereignisprotokoll.
>
> Damit gilt die Regel des Auftrags vollstaendig, sobald die Anzeige
> eingebaut ist, und vorher aendert sich nichts.

### 1.5 Begriffe auf der Statuszeile

Der Auftrag nennt "No Job", "Ready", "Running", "Ramping down",
"Idle". Die Oberflaeche und alle Dokumente dieses Projekts sind
deutsch; die Statuszeile wird es auch. Zuordnung:

| Anzeige (gross, Statuszeile) | `FanState` | Freigabe | Auftrag nannte |
|---|---|---|---|
| **KEIN AUFTRAG** | `Locked` | `NoJob` | No Job |
| **ANFORDERUNG** | `Locked` | `Requested` | *(neu)* |
| **ARMIERT** | `Arming` | `GrantedIdle` | *(Zwischenschritt, 2 s)* |
| **BEREIT** | `Ready` | `GrantedIdle` | Ready |
| **LAEUFT** | `Running` | `GrantedRunning` | Running |
| **BESTAETIGEN** | `Running` | `Reconfirm` | *(neu)* |
| **FAEHRT HERUNTER** | `Stopping` | beliebig | Ramping down |
| **STOERUNG** | `Fault` | `NoJob` | *(Klartext, rot)* |

"Idle" aus dem Auftrag hat keine eigene Entsprechung: Ein Ventilator,
der steht und keine Freigabe hat, ist **KEIN AUFTRAG**; steht er mit
Freigabe, ist er **BEREIT**. Ein dritter Begriff dazwischen waere ein
Zustand ohne Unterschied.

`Fault` wird **im Klartext** gezeigt, nicht als Kennung: nicht
`overspeed`, sondern "Drehzahl zu hoch". Die Kennung steht klein
darunter, fuer die Fehlersuche.

---

## 2. Pinbelegung

### 2.1 Belegung

Geprueft gegen `firmware/src/hal/Pins.h`: ESC 25, I2C 21/22, Hall 34,
INA-Alert 36, 1-Wire 27. **Keine Ueberschneidung.**

| Signal | GPIO | Anmerkung |
|---|---|---|
| `SPI_SCK` | 18 | VSPI, Vorgabebelegung |
| `SPI_MOSI` | 23 | VSPI |
| `SPI_MISO` | 19 | VSPI; nur fuer Touch und Kennung noetig |
| `LCD_CS` | **26** | *abweichend vom Vorschlag, s. 2.2* |
| `LCD_DC` | 16 | |
| `LCD_RST` | 17 | |
| `LCD_BL` | 32 | LEDC, s. 2.3 |
| `TOUCH_CS` | 33 | |
| `TOUCH_IRQ` | 39 | nur Eingang, **10 kOhm Pull-up extern** |
| `LED_R` | 4 | LEDC |
| `LED_G` | 13 | LEDC |
| `LED_B` | 14 | LEDC |

Frei bleiben danach: 0, 2, 5, 12, 15, 35 (und die Flash-Pins 6-11,
die nie frei waren).

### 2.2 Warum GPIO26 statt GPIO5

Der Vorschlag nannte GPIO5 fuer `LCD_CS`. **GPIO5 ist ein
Strapping-Pin** des klassischen ESP32 (er bestimmt das SDIO-Timing und
wird beim Reset abgetastet, Sollwert HIGH).

Ein CS-Signal ruht HIGH, passt also zufaellig. Aber: Die Leitung geht
ueber einen Steckverbinder in den Kastendeckel. Ein abgezogener
Stecker, ein Pull-down auf der Anzeigeplatine oder ein
Verdrahtungsfehler zieht sie LOW - und dann bootet der ESP32 anders
oder gar nicht, und niemand sucht den Fehler beim Display-CS.

GPIO26 ist frei, kein Strapping-Pin, nicht am Flash beteiligt und
kostet nichts. Der Auftrag verlangt fuer Strapping-Pins eine
Begruendung; hier gibt es keine, nur Gewohnheit. Also GPIO26.

`TOUCH_IRQ` auf GPIO39 ist dagegen in Ordnung: reiner Eingang, kein
Strapping. GPIO34-39 haben **keine internen Pull-ups** - der externe
10-kOhm-Widerstand ist Pflicht, sonst flattert der Eingang.

### 2.3 Das Reglersignal darf nicht gestoert werden

Das ist die wichtigste technische Bedingung dieses Konzepts.

Der Reglerausgang haengt an **LEDC**: 50 Hz, 16 Bit, 20 ms Periode
(`EscOutput`). LEDC-Kanaele teilen sich **Zeitgeber**, und ein
Zeitgeber hat genau eine Frequenz und eine Aufloesung. Wuerde die
Hintergrundbeleuchtung denselben Zeitgeber benutzen, veraenderte sie
die Pulsbreite am Regler - bei 16 Bit und 20 ms sind das 0,305 µs je
Schritt, also waere der Motor sofort betroffen.

Festlegung:

| Verbraucher | Zeitgeber | Frequenz | Aufloesung |
|---|---|---|---|
| Reglersignal (GPIO25) | **0** (high speed) | 50 Hz | 16 Bit |
| Hintergrundbeleuchtung | **1** (high speed) | 5 kHz | 10 Bit |
| RGB-LED (3 Kanaele) | **2** (high speed) | 1 kHz | 8 Bit |

Der ESP32 hat vier High-Speed- und vier Low-Speed-Zeitgeber; drei zu
belegen ist unkritisch. Die Zuordnung wird in `EscOutput` und im
Anzeigetreiber **als Konstante** hinterlegt und in einem Test
gegeneinander geprueft, damit eine spaetere Ergaenzung nicht
versehentlich Zeitgeber 0 greift.

Zweiter Punkt: Das Zeichnen laeuft **nicht** in der Regelaufgabe. Die
Regelung hat ihre eigene Task mit hoher Prioritaet (`startControlTask`);
die Anzeige bekommt eine eigene mit **niedriger** Prioritaet auf dem
Protokoll-Kern. Ein SPI-Transfer von 38 kB dauert bei 40 MHz rund 8 ms
- das darf einen 20-ms-Regeltakt nicht anhalten.

### 2.4 Steckverbinder zum Deckel

Die Anzeige sitzt im Kastendeckel, der Steuerkasten ist zu oeffnen.
Zwoelf Signale plus 3,3 V, 5 V und zwei Massen = **16 Adern**.

Vorgesehen: **FFC/FPC 16-polig, 1,0 mm, oder 2x8 Stiftleiste 2,54 mm
mit Wannenstecker und Flachbandkabel**. Entschieden wird das mit dem
Foto des Moduls (die Module bringen meist eine 2,54-mm-Leiste mit).
Laenge rund 150 mm. SPI mit 40 MHz ueber Flachbandkabel: SCK und MOSI
bekommen **je eine benachbarte Masseader**, sonst wird die Taktflanke
auf dem Weg zum Deckel rund.

Der Stecker ist **verpolungssicher** auszufuehren (Wannenstecker mit
Nase). Ein um 180 Grad gestecktes Flachbandkabel legt 5 V auf eine
Signalleitung.

Nachzutragen in `docs/Elektroschema.md` Abschnitt 4 und in der
Teileliste.

### 2.5 Strombedarf

| Posten | typ. | max. |
|---|---|---|
| Anzeige-Logik (3,3 V) | 25 mA | 40 mA |
| Hintergrundbeleuchtung (meist 4 LEDs in Reihe, 5 V) | 120 mA | 160 mA |
| Touch-Controller | 1 mA | 2 mA |
| RGB-LED (3 x 5 mA) | 10 mA | 15 mA |
| **zusammen** | **~156 mA** | **~217 mA** |

Dazu der ESP32 mit WLAN: 80 mA Mittel, Spitzen bis 350 mA beim Senden.
Zusammen also rund **240 mA Mittel, Spitzen bis 570 mA**.

> ### Befund: der DC/DC-Wandler ist zu knapp bemessen
>
> Die Teileliste fordert fuer E12 (24 V -> 5 V) bisher nur
> **">= 1 A"** (`docs/Steuerung-Hardware.md` Abschnitt 3), mit einer
> 2-A-Sicherung in der Zuleitung. Bisher reichte das mit grossem
> Abstand: Der ESP32 allein zieht 80 mA Mittel.
>
> Mit der Anzeige sind es **240 mA Mittel und bis zu 570 mA in der
> Spitze** - also 24 % des Mittelwerts und **57 % der Spitzenlast** an
> einem Bauteil mit 1 A Nennstrom. Das ist rechnerisch noch innerhalb,
> aber zwei Dinge sprechen dagegen, es dabei zu belassen:
>
> * Billige 1-A-Module erreichen ihren Nennstrom oft nur bei
>   Raumtemperatur und mit Kuehlflaeche. Im geschlossenen Steuerkasten
>   neben einem 350-W-Netzteil ist beides nicht gegeben.
> * Die Spitzen von WLAN und Hintergrundbeleuchtung koennen
>   zusammenfallen. Ein Wandler nahe der Grenze antwortet darauf mit
>   einem Spannungseinbruch - und der sieht am Ende aus wie ein
>   Brownout-Neustart, dessen Ursache man dann in Abschnitt 9 sucht.
>
> **Festlegung: E12 wird auf ">= 2 A" angehoben**, die Sicherung in
> der Zuleitung auf 3 A. Das kostet wenige Euro und ist die billigste
> Stelle, an der sich dieses Problem loesen laesst. Nachzutragen in der
> Teileliste; ohne diese Aenderung wird die Anzeige nicht in Betrieb
> genommen.

**Unabhaengig davon bleibt der Spitzenstrom zu entkoppeln**, und zwar
aus demselben Grund wie bei der Neustartsuche
(`docs/Steuerung-Hardware.md` Abschnitt 9): Die
Hintergrundbeleuchtung schaltet mit 5 kHz PWM rund 150 mA. Zusammen mit
den WLAN-Spitzen belastet das denselben Wandler, aus dem der ESP32
seine 3,3 V bezieht. Daraus folgen zwei Festlegungen:

1. **Stuetzkondensator 220 µF dicht an der Anzeige**, im Deckel, nicht
   im Kasten. Sonst liegt der PWM-Strom auf 150 mm Flachbandkabel.
2. **Die Hintergrundbeleuchtung faehrt beim Einschalten hoch**
   (ueber rund 200 ms), nicht als Sprung. Ein Sprung von 0 auf 150 mA
   im selben Moment, in dem das WLAN sich verbindet, ist genau der
   Lastwechsel, den man beim ersten Motorlauf schon einmal hatte.

Gemessen wird das bei der Inbetriebnahme: Spannung am 3,3-V-Pin des
ESP32 **und am 5-V-Ausgang des Wandlers** mit dem Oszilloskop, waehrend
die Beleuchtung schaltet und das WLAN sendet. Einbruch unter 3,0 V
(bzw. 4,7 V) heisst nacharbeiten. Dieser Messpunkt gehoert in die
Inbetriebnahmeanleitung, weil er genau den Fehler ausschliesst, der
beim ersten Motorlauf schon einmal Stunden gekostet hat.

---

## 3. Speicher

### 3.1 Ausgangslage (gemessen, Branch `software-1212`)

| | RAM | Flash |
|---|---|---|
| `esp32_stufe1` | 53 252 B (16,3 %) | 1 108 421 B (60,4 %) |
| `esp32_stufe2` | 54 020 B (16,5 %) | 1 133 949 B (61,8 %) |

Verfuegbar: 327 680 B RAM, 1 835 008 B je App-Slot.

Die RAM-Zahl ist der **statische** Teil. Zur Laufzeit kommen WLAN und
Webserver dazu; frei bleiben im Betrieb erfahrungsgemaess rund
**160 bis 180 kB** Heap.

### 3.2 Entscheidung: LovyanGFX ohne LVGL

Der Auftrag nennt "z. B. LovyanGFX + LVGL mit Teilpuffern". LVGL wird
**nicht** verwendet. Begruendung:

| | LovyanGFX allein | + LVGL |
|---|---|---|
| Flash | ~95 kB | ~95 + 210 kB |
| RAM (Zeichenpuffer) | 1 Sprite, 480x40x2 = 38,4 kB | dasselbe |
| RAM (Objektverwaltung) | 0 | 40 - 60 kB Heap |
| Was es leistet | Rechtecke, Text, Sprites, Touch | Widgets, Layouts, Animationen, Themes |

Gebraucht werden: eine Statuszeile, eine Liste aus Beschriftung und
Wert, ein Dialogfeld mit zwei Flaechen und ein Wischen zwischen Seiten.
Das sind Rechtecke und Text. LVGL brauchte man fuer Rollbalken,
Eingabefelder, Tastaturen, Diagramme - und von denen kommt hier keines
vor, weil auf der Anzeige **nichts eingestellt** wird (Abschnitt 0).

270 kB Flash und bis zu 60 kB Heap fuer eine Fensterverwaltung, die
zwei Schaltflaechen verwaltet, waere ein schlechter Tausch - besonders
der Heap, denn er konkurriert direkt mit dem WLAN-Stapel und dem
Webserver, und ein Speicherfehler dort faellt als Neustart auf, dessen
Ursache man dann in Abschnitt 9 sucht.

LVGL bleibt moeglich, wenn die Anzeige spaeter mehr koennen soll. Der
Treiber wird deshalb hinter einer eigenen Schnittstelle gekapselt
(`DisplayView`), damit der Austausch nicht die Freigabelogik beruehrt.

### 3.3 Veranschlagter Bedarf

**RAM - statisch (gemessen)**

| Umgebung | statischer RAM |
|---|---|
| `esp32_stufe1` (ohne Anzeige) | 53 436 B (16,3 %) |
| `esp32_display` (mit Anzeige) | **54 656 B (16,7 %)** |
| Unterschied | **+1 220 B** |

Der statische Teil waechst kaum, weil der Zeichenpuffer **nicht**
statisch ist.

**RAM - zur Laufzeit (veranschlagt)**

| Posten | Bytes | woher |
|---|---|---|
| Zeichenpuffer (Sprite 480 x 40, 16 bpp) | 38 400 | Heap, einmal beim Start |
| Anzeigetask-Stapel | 4 096 | Heap, bei `xTaskCreate` |
| LovyanGFX-Zustand, Zeichenketten | ~3 000 | Heap |
| **zusammen** | **~45 500** | |

Frei bleiben im Betrieb damit noch rund **115 bis 135 kB Heap** (ohne
Anzeige sind es 160 bis 180 kB). Das ist genug, aber nicht ueppig.
Deshalb: Der Sprite wird **einmal beim Start** belegt, nicht je Bild.
Schlaegt die Belegung fehl, laeuft die Anzeige ohne Puffer weiter
(langsamer, direkt auf das Panel) statt die Steuerung zu gefaehrden.

Warum 40 Zeilen: 480 x 40 x 2 = 38,4 kB, acht Streifen ergeben das
Bild. 80 Zeilen waeren 76,8 kB - das halbe freie Heap-Budget fuer
halb so viele SPI-Transfers. Bei 5 Bildern je Sekunde lohnt das nicht.
Ein Vollbildpuffer (307 kB) ist ohne PSRAM ohnehin ausgeschlossen; das
DevKitC V4 hat keines.

**Flash (gemessen)**

| Umgebung | Flash | Anteil am App-Slot |
|---|---|---|
| `esp32_stufe1` (ohne Anzeige) | 1 119 377 B | 61,0 % |
| `esp32_stufe2` (ohne Anzeige) | 1 145 149 B | 62,4 % |
| `esp32_display` (mit Anzeige) | **1 213 629 B** | **66,1 %** |
| Unterschied durch die Anzeige | **+94 252 B** | +5,1 Punkte |

Veranschlagt waren +137 kB, es sind **94 kB** geworden - die
mitgelieferten Schriften von LovyanGFX sind kleiner als angenommen.
Die Schaetzung lag damit auf der sicheren Seite, was bei einer
Flash-Rechnung die richtige Richtung ist.

Reserve: **621 kB**. Die Partitionstabelle muss **nicht** geaendert
werden - genau dafuer waren die 1792 kB je Slot da
(`partitions_4mb.csv`).

Eine Anzeige in Stufe 2 (beides zusammen) kaeme auf rund 1 240 kB =
67,5 %; auch das passt.

**LittleFS** bleibt unberuehrt: Die Anzeige braucht keine Dateien.
Die Reihenfolge der angezeigten Werte steht in `config.json` (rund
200 B) und nicht in einer eigenen Datei.

### 3.4 Rechenzeit

Zu belegen ist: Anzeige + WLAN + Webserver + 10-Hz-Telemetrie
gleichzeitig, ohne das Reglersignal zu stoeren.

| Aufgabe | Kern | Prioritaet | Takt |
|---|---|---|---|
| Regelung | 1 (APP) | hoch | 50 Hz, 20 ms |
| Webserver / WLAN | 0 (PRO) | mittel | ereignisgesteuert |
| Telemetrie | 0 | mittel | 10 Hz |
| **Anzeige** | **0** | **niedrig** | **5 Hz** |

5 Bilder je Sekunde sind fuer Zahlen genug - abgelesen wird ohnehin
langsamer. Das Blinken der Nachfrage laeuft mit 1 Hz, der Countdown
zaehlt in ganzen Sekunden.

Je Bild: 8 Streifen x 8 ms SPI = **64 ms**, dazu das Zeichnen. Bei
5 Hz sind das rund **35 % eines Kerns** - auf Kern 0, neben dem
Webserver. Geht das eng zu, leidet die Bildrate, nicht die Regelung;
sie laeuft auf Kern 1.

**Zwei Maßnahmen, damit es nicht eng wird:**

1. **Nur zeichnen, was sich geaendert hat.** Die Werteliste wird je
   Zeile mit dem letzten gezeigten Text verglichen. Im Ruhezustand
   aendern sich zwei bis drei Zeilen je Bild, nicht dreissig. Damit
   faellt der Normalfall auf ein bis zwei Streifen statt acht.
2. **SPI-Transfer per DMA**, damit die Task waehrend der 8 ms
   schlafen kann statt zu warten.

Die Zahl, die das belegen muss, ist nicht die Rechnung, sondern der
**Jitter am Reglerausgang**. Gemessen wird am Oszilloskop: Pulsbreite
bei festem Gas, mit und ohne Anzeige, ueber eine Minute. Mehr als
±2 µs Abweichung (0,2 % Gas) waere zu viel; LEDC erzeugt den Puls in
Hardware, es sollte **gar keine** Abweichung geben. Zeigt sich doch
eine, stimmt die Zeitgeberzuordnung aus Abschnitt 2.3 nicht.

---

## 4. Noch offen (ANNAHME)

| Punkt | Annahme | Wird geklaert durch |
|---|---|---|
| Anzeigecontroller | ILI9486 **oder** ST7796S | Foto des Moduls |
| Touch | XPT2046 (resistiv) **oder** FT6x36 (kapazitiv) | Foto des Moduls |
| Steckerbauform am Modul | 2,54-mm-Stiftleiste | Foto des Moduls |

**Beide Varianten werden unterstuetzt**, und zwar nicht durch zwei
Programme, sondern durch Erkennung beim Start: Der Controller wird
ueber seine Kennung gelesen (ILI9486 antwortet auf `0xD3`, ST7796S auf
`0xD3` mit anderem Wert), der Touch-Controller daran, ob auf der
I2C-Adresse 0x38 ein FT6x36 antwortet - sonst wird der XPT2046 am
SPI-Bus angenommen. Welche Kombination erkannt wurde, steht im
Ereignisprotokoll und unter *System* in der Weboberflaeche.

**Vorbehalt:** Viele guenstige Module lassen sich **nicht auslesen** -
MISO ist entweder gar nicht herausgefuehrt oder haengt hinter einem
Pegelwandler, der nur in eine Richtung arbeitet. Dann liefert die
Kennungsabfrage 0x00 oder 0xFF, und zwar bei beiden Varianten gleich.
Fuer diesen Fall gibt es `display.controller` in der Konfiguration
(`auto` / `ili9486` / `st7796s`, Vorgabe `auto`): Schlaegt die
Erkennung fehl, steht das im Protokoll, und der Wert wird von Hand
eingetragen. Das ist dann eine Einstellung statt einer Bauoption -
aenderbar, ohne neu zu uebersetzen.

Ob das Modul lesbar ist, zeigt sich am Foto (ist MISO belegt?) und
spaetestens beim ersten Einschalten.

Der Grund fuer die Erkennung statt einer Bauoption: Diese Anzeige wird
einmal eingebaut, und wer sie in drei Jahren ersetzt, bekommt mit
grosser Wahrscheinlichkeit ein Modul mit dem anderen Controller. Eine
Firmware, die das selbst merkt, erspart die Suche nach der richtigen
Bauoption zu einem Zeitpunkt, an dem niemand mehr weiss, dass es eine
gibt.

Die mechanischen Masse sind bekannt und unabhaengig davon:
Anzeigeflaeche 94,0 x 60,5 mm, vier Bohrungen Ø3 auf 102,0 x 55,0 mm.
Der Kastendeckel ist bereits zurueckgezogen worden, um die Anzeige
aufzunehmen (Commit `fb7b162`).

---

## 5. Umsetzung in dieser Reihenfolge

1. **Freigabe-Zustandsmaschine** (`lib/core/ReleaseGate.*`) mit
   Rechnertests: alle Fristen, Ablehnung, Countdown, Ausfall der
   Anzeige, Neustart, Stopp waehrend der Nachfrage. Ohne Anzeige
   testbar, weil die Logik keine kennt - sie bekommt Ereignisse und
   gibt Entscheidungen zurueck.
2. **Anbindung** an `FanController` und `WebServerApp`: neue Endpunkte
   `POST /api/command {"cmd":"request_release"}` und der Zustand in
   Telemetrie und `/api/status`.
3. **Weboberflaeche**: Anfordern statt Freigeben, Restzeiten, die
   Warnung bei `allow_without_display`.
4. **Anzeigetreiber** (`src/hal/DisplayPanel.*`) hinter der
   Schnittstelle `DisplayView`, mit Erkennung der Variante.
5. **Seiten und Werteliste**, Reihenfolge aus der Konfiguration.
   Geblaettert wird durch **Tippen auf den linken oder rechten Rand**,
   nicht durch Wischen: Ein echtes Wischen braucht die Bewegung
   zwischen zwei Abfragen, und bei 5 Hz mit einem resistiven Touch ist
   das zu grob. Ein nicht erkanntes Wischen fuehlt sich kaputt an; eine
   Randflaeche von einem Viertel der Breite trifft man auch ohne
   Hinsehen.
6. **RGB-LED** als Zustandsfarbe.
7. **Simulationsbetrieb**: dieselbe Seitenlogik gegen einen
   Rechner-Rahmen, der ein PNG schreibt - damit die Anzeige im
   Browser-Simulator sichtbar und als Bildvergleich pruefbar ist.
8. Dokumente: `Pins.h`, `docs/Elektroschema.md`, `docs/Steuerung-API.md`,
   Teileliste, README.

Schritt 1 bis 3 sind die Freigabe und damit das Sicherheitsrelevante.
Sie funktionieren auch ohne angeschlossene Anzeige (dann als
"Anzeige fehlt - keine Freigabe") und werden zuerst gebaut und
getestet.

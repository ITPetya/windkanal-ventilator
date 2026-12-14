# Konzept: Kontakte „Schutzeinrichtungen montiert“ (Rev. 9, nicht gebaut)

> Projekt Windkanal – Teilprojekt Turbine (Axialventilator). Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion und Dokumentation), MIT (Software).

Ziel: Der Motor darf nur freigegeben werden, wenn alle drei Schutzeinrichtungen
montiert sind:

1. das **Containmentblech H1** (zwei Halbschalen um das Einlaufmodul in der Rotorebene),
2. der **Einlass**: entweder der Einlaufschutz (Einlaufdüse 31 mit Einlaufgitter 32)
   oder die Kupplung zum Windkanal (Klemmring 15 mit Aderkrone 17),
3. der **Auslass**: das Schutzgitter 09 am Stator-Heckmodul 06.

Dieses Dokument ist ein Konzept. Es wird noch nichts gedruckt, gekauft oder
verdrahtet. Kein freigegebenes Teil wird geändert. Die Halter sind neue Teile;
die Nummern 42 bis 44 sind dafür vorgemerkt.

---

## 1. Prinzip

Je Schutzeinrichtung sitzt ein **Reedkontakt (Schließer)** an einem Teil, das immer
am Ventilator bleibt. Dazu gehört ein **Magnet** an der abnehmbaren
Schutzeinrichtung. Ist die Schutzeinrichtung montiert, steht der Magnet höchstens
5 mm vor dem Reedkontakt, und der Kontakt ist geschlossen.

Die drei Kontakte liegen **in Reihe** auf einer Zweidrahtleitung zu einem Eingang
des ESP32:

```
 3V3 --[R 10 kOhm]--+--[R 1 kOhm]--> GPIO (nur Eingang)
                    |                   |
                    |                 [C 100 nF] -> GND
                    |
     Schleife:  S_C (Containment) -- S_E (Einlass) -- S_A (Auslass) -- GND
```

- Schleife geschlossen (alle montiert): Eingang **LOW**. Nur dann ist eine Freigabe möglich.
- Ein Kontakt offen, Leitung unterbrochen oder Stecker gezogen: Eingang **HIGH**.
  Die Freigabe ist dann gesperrt. Läuft der Motor bereits, fällt er sofort auf
  Leerlauf (Servo-Puls 1000 µs). Danach ist eine **neue Freigabe** nötig, wie nach
  dem Totmann-Stopp. Die Schleife fällt damit bei Drahtbruch in die sichere Richtung.
- Entprellen in der Software: 20–50 ms. Reedkontakte prellen ca. 1 ms;
  Schwingungen bei 92 Hz bewegen den Magneten nur um Zehntelmillimeter.

**Eingang.** Auf dem aktuellen Stand der Software (Display, RGB-LED) ist **GPIO35**
noch frei. Er ist ein reiner Eingang, hat keinen internen Pull-up und ist kein
Strapping-Pin. Der Pull-up 10 kOhm und das RC-Glied 1 kOhm / 100 nF kommen auf die
Lochrasterplatine. Ob GPIO35 frei ist, wird in der Software festgelegt
(`firmware/src/hal/Pins.h`).

**Leitung und Stecker.** Die GX16-8 in der Rückwand ist in Ausbaustufe 2 voll
belegt (Elektroschema 4.1). Die Schleife bekommt deshalb einen **eigenen
3-poligen Rundsteckverbinder GX12-3** in der Rückwand. Pin 1 ist die Schleife,
Pin 2 GND, Pin 3 bleibt frei. Ein vertauschter Stecker kann damit nichts
überbrücken. Den Platz dafür bekommt erst eine spätere Revision von Steuerkasten 22
bzw. 40; heute wird keiner der beiden Kästen geändert. Leitung: LiYY 2 x 0,25 mm²
zusammen mit dem Signalkabel (Kanal 25, Zugentlastung 27).

---

## 2. Einbauorte

Die Reedkontakte sitzen in kleinen **Klemmhaltern** (PETG). Diese werden über den
Rand eines Flansches geschoben und mit einer M3-Schraube gegen den Rand geklemmt.
Es wird nichts gebohrt, und keine vorhandene Verschraubung wird verändert. Die
Magnete sind Scheibenmagnete Ø6 x 3 mm (N45). Sie werden mit 2K-Epoxid auf die
Außenfläche der Schutzeinrichtung geklebt; deren Geometrie ändert sich dadurch
nicht.

| Kontakt | Reedkontakt (fest am Ventilator) | Magnet (an der Schutzeinrichtung) | Abstand |
|---|---|---|---|
| S_C Containment | Halter **42** auf dem Rand des **Rückflansches von Einlaufmodul 01** (Ø184, r 92), auf der Bedienseite (+x) bei 0°, zwischen zwei Schrauben des Lochkreises 174. Der Kontakt steht vor dem Flansch bei r ≈ 95, z ≈ 135. | auf der **Stirnkante der Blechlasche** von H1 an der Bedienseite (Lasche r 80–99, Hinterkante z ≈ 130) | ca. 5 mm |
| S_E Einlass | Halter **43** auf dem Rand des **Vorderflansches von Einlaufmodul 01** (Ø190, r 95) bei 67,5°. Diese Lage liegt zwischen den Schrauben (0°, 45°, …) und weit weg von den Stiften (22,5°, 202,5°). | (a) Rückseite des Flansches der **Einlaufdüse 31** (Rand bis r 108, liegt über dem Halter), (b) Außenseite eines Auges von **Klemmring 15** (r ≈ 91). Je ein Magnet an 31 und an 15. | (a) 3 mm, (b) ca. 6 mm |
| S_A Auslass | Halter **44** auf dem Rand des **Heckflansches von Stator-Heckmodul 06** bei 30°, zwischen zwei Schrauben des Lochkreises 168. | Außenrand des **Schutzgitters 09** (Ø180) | ca. 3 mm |

Hinweise zu den Einbauorten:

- **Freigegebene Teile.** 01, 06, 15 und 09 sind nicht freigegeben; 31 und H1
  sind freigegeben. An keinem dieser Teile ändert sich die Geometrie. Das Aufkleben
  eines Magneten auf 31 und H1 ist ein Anbauteil und muss vorher bestätigt werden.
- **Abstand zum Motor.** Der Motor liegt bei r < 25 mm in der Nabe. Die Kontakte
  liegen bei r > 90 mm, mehr als 65 mm vom Läufer entfernt. Dessen Streufeld fällt
  dort unter die Ansprechschwelle.
- **Containment.** Der Halter 42 sitzt hinter dem Blech, also nicht in der
  Rotorebene. Ein Bruchstück trifft ihn nicht direkt.
- **Kanalbetrieb.** Der Einlass gilt auch dann als geschützt, wenn statt
  Düse 31 und Gitter 32 die Kupplung zum Windkanal montiert ist (Magnet an 15).
  Der Windkanal selbst schützt dann den Zugang zum Laufrad.
- **Austrittsdiffusor.** Der Diffusor (34–36) sitzt hinter dem Schutzgitter. Das
  Gitter bleibt montiert, S_A gilt also für beide Aufstellungen.

---

## 3. Kaufteile (Vorschlag)

| Teil | Menge | Bemerkung |
|---|---|---|
| Reedsensor, Schließer, im Kunststoffgehäuse mit Kabel, ca. 20 x 6 x 3 mm, ≥ 10 W / 0,5 A, Ansprechabstand ≥ 10 mm mit Ø6-Magnet | 3 (+1) | vergossene Bauform, kein loses Glasröhrchen (Bruchgefahr bei Schwingungen) |
| Scheibenmagnet Ø6 x 3 mm, N45, vernickelt | 4 (+2) | 2K-Epoxid |
| Rundsteckverbinder GX12-3, Einbaubuchse und Kabelstecker | 1 | eigener Stecker für die Schleife |
| LiYY 2 x 0,25 mm², ca. 2 m; Schrumpfschlauch; Widerstände 10 kOhm, 1 kOhm; Kondensator 100 nF | – | Lochrasterplatine |
| Halter 42–44 (PETG, neu) | je 1 | noch nicht konstruiert |

---

## 4. Grenzen (ehrlich)

- **Keine Sicherheitsfunktion im Sinne der Normen.** Die Schleife wertet die
  Software des ESP32 aus, ein einkanaliger Mikrocontroller ohne Diagnose. Damit
  ist kein Performance Level nach EN ISO 13849-1 erreichbar. Die Schleife ist eine
  **Plausibilitäts- und Erinnerungsfunktion**: Sie verhindert das versehentliche
  Starten ohne Schutzeinrichtung, nicht das absichtliche.
- **Leicht zu überlisten.** Ein unkodierter Reedkontakt schließt mit jedem
  Magneten (EN ISO 14119: Bauart 4, geringe Kodierstufe). Die Kontakte müssen
  deshalb verdeckt sitzen (Halter mit Abdeckung), und der Betrieb wird beaufsichtigt.
- **Kurzschluss nicht erkannt.** Ein Kurzschluss der Zweidrahtleitung täuscht
  „alles montiert“ vor. Die Leitung wird deshalb geschützt im Kanal geführt.
- **Der Not-Aus bleibt die Abschaltung.** Er ist ein Zwischenstecker vor dem
  Netzteil, in beiden Varianten. Die Schleife ersetzt weder ihn noch das Containment.

**Ausbaustufe (später).** Kodierte Sicherheits-Magnetschalter (RFID oder kodiert,
zweikanalig) an einem Sicherheitsrelais. Bei der Variante Plug and Play schaltet
dieses Relais den 24-V-Zweig zum Regler (nach F3, vor der XT60); in der
Budget-Variante den 24-V-Ausgang des Netzteils. Das kostet etwa 150–250 € mehr und
braucht einen größeren Steuerkasten.

---

## 5. Was die Software tun müsste (Vorgabe, nicht umgesetzt)

1. Eingang `GUARD_LOOP` (Vorschlag GPIO35), entprellt 30 ms, aktiv LOW = montiert.
2. Freigabe nur bei LOW. Bei HIGH: Meldung „Schutzeinrichtung fehlt“ auf dem
   Display und in der Weboberfläche.
3. HIGH während des Laufs: sofort Leerlauf, Zustand GESPERRT, Eintrag ins
   Ereignisprotokoll; danach neue Freigabe nötig.
4. In der Schnittstelle für den Messrechner ein Feld `guards_ok` (bool).

---

## 6. Nächste Schritte

1. Bestätigen, dass auf 31 und H1 je ein Magnet geklebt werden darf.
2. Reedsensor auswählen, Ansprechabstand mit dem Ø6-Magneten messen.
3. Halter 42–44 konstruieren (Klemmung auf dem Flanschrand, Abdeckung) und
   GX12-3 in die nächste Revision von Steuerkasten 22/40 aufnehmen.
4. Software: Punkte aus Abschnitt 5 umsetzen.

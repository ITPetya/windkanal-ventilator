<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Entscheidungen und ihre Begründung

Dieses Dokument ist das Entscheidungsprotokoll der Entwicklung: Was
festgelegt wurde, **warum**, und was die Alternative gewesen wäre. Wer
nachbaut oder etwas ändern will, findet hier den Grund, bevor er eine
Festlegung umwirft.

Die Nummern E1 bis E31 sind die ursprünglichen und bleiben unverändert,
damit Verweise aus anderen Dokumenten gültig bleiben. **E1 und E2
fehlen**: Sie betrafen nur die Arbeitsumgebung der Entwicklung
(Arbeitsverzeichnisse, ein nachinstalliertes Python-Paket) und sagen
über den Aufbau nichts aus.

Offene Punkte und der Stand der Veröffentlichung stehen nicht hier,
sondern in `../RELEASE_CHECK.md`.

---

## Entscheidungen

### E3: Die handgezeichneten Kanalteile werden nur gelesen, nie geändert

Auch dort, wo sie nach der Vermessung unbrauchbar sind. Befund und
Empfehlung stehen in `docs/Pruefung_Handteile.md`, die Änderungswünsche
in der Änderungsliste des Kanalordners. Grund: Die Messeinrichtung und
der Kanal werden getrennt entwickelt; eine Messeinrichtung, die am
Kanal herumändert, macht aus zwei Fehlerquellen eine.

### E4: Die Prüfung ist ein Skript, kein einmaliger Blick

`scripts/pruefe_handteile.py` misst eine beliebige STL- oder STEP-Datei
und urteilt gegen die Schnittstelle. Grund: Messstrecke und Auslass
kommen später dazu; dann soll die Prüfung ein Aufruf sein und keine
neue Handarbeit. Das Skript erzeugt zusätzlich eine Draufsicht als PNG,
weil man daran in zwei Sekunden sieht, ob eine Datei ein Bauteil zeigt
oder eine Zeichnung.

### E5: Die Module 101 und 102 bleiben, werden aber als Referenz gekennzeichnet

Während der Entwicklung war vorgesehen, die Messstrecke von Hand zu
zeichnen; 101 und 102 waren dann nur noch Maßreferenz. Für die
Veröffentlichung sind sie **wieder Druckteile und die
Referenz-Messstrecke**, weil ein Nachbauer sonst ein Loch im Aufbau
hätte, das er selbst zeichnen müsste.
Gelöscht wird nichts: die Baugruppe, das Prüfskript und das
Spaltbudget hängen an dieser Geometrie, und wer die Messstrecke anders
herstellt, braucht sie als Maßvorlage.

### E6: Höhenverstellung der Füße wird gefordert, aber nicht heute konstruiert

Das Ventilatorprojekt empfiehlt 168 mm Nennhöhe mit ±3 mm Stellweg
(Antwort des Ventilatorprojekts). Das ist als Anforderung I3 und I5
aufgenommen, das Modell aber **nicht** auf 168 mm umgestellt.

Grund: Die Endscheiben hängen an der Waage, die Taschen sitzen im
Kanal, axial sind nur 0,3 mm Spiel. Wird die Messstrecke in der Höhe
verstellt, muss das Portal um denselben Betrag mitgehen, sonst läuft
die Scheibe in den Taschenboden. Eine Verstellung nur an der
Messstrecke wäre also eine Verschlechterung. Richtig ist: gemeinsamer
Stellweg an beiden Füßen plus Prüfung des Spalts danach. Das steht
jetzt als I5 in den Anforderungen und als Wunsch 7 in
`AENDERUNGSWUENSCHE.md`. Das Nennmaß bleibt 169 mm, weil das der
Nennwert des Ventilators ist; die 168 mm sind eine Empfehlung für den
Fall eingefederter Dämpfer und werden über Unterlegplatten erreicht.

### E7: Maßskizze wird erzeugt, nicht gezeichnet

`scripts/masszeichnung.py` baut die drei bemaßten Ansichten aus
`params/parameters.py`. Grund: eine von Hand gezeichnete PDF wäre nach
der ersten Parameteränderung falsch, ohne dass es jemand merkt. So ist
die Skizze reproduzierbar und immer auf dem Stand des Modells.

### E8: Kostenliste nach den Sparvorgaben bereinigt

Schneckengetriebesatz (30 Euro) und Prüfgewichtsatz (22 Euro) sind aus
Stufe 2 gestrichen, die Kamera bleibt in Stufe 3 mit dem Vermerk
"später". Stufe 2 fällt damit von 73 auf 21 Euro, Stufe 1 und 2
zusammen auf 543 Euro. Die Begründung steht jetzt im Text der
Kostenliste und nicht nur in der Einleitung, weil die Einleitung schon
von den Streichungen sprach, die Tabellen aber noch die Posten
enthielten. Beim gedruckten Schneckensatz steht die Bedingung dabei,
unter der er doch gekauft wird (Messung 15: Verschleiß oder nachlassende
Selbsthemmung).

### E9: Messrechner nur mit der Standardbibliothek

Keine Fremdbibliothek: kein Flask, kein FastAPI, kein numpy, kein
matplotlib, kein Chart.js, kein React. Server ist
`http.server.ThreadingHTTPServer`, die Diagramme sind handgeschriebenes
SVG.

Grund: Der Messrechner soll auf dem Raspberry Pi laufen, auch wenn der
kein Netz hat, und er soll in fünf Jahren noch starten. Jede
Abhängigkeit ist ein Grund, warum er am Prüfungstag nicht läuft. Der
Preis ist Arbeit an den Diagrammen, etwa 200 Zeilen JavaScript. Das
Gegenargument (schnelleres Entwickeln mit Chart.js) wiegt weniger als
ein Aufbau, der sich offline aufsetzen lässt. Die CAD-Skripte brauchen
weiter CadQuery, der Messrechner nicht.

### E10: Ereignisstrom statt WebSocket

Die Oberfläche bekommt den Zustand über Server-Sent Events
(`GET /api/strom`), nicht über einen WebSocket.

Grund: WebSocket ist in der Standardbibliothek nicht enthalten, SSE
sind nur eine offen gehaltene HTTP-Antwort und damit in 30 Zeilen
erledigt. Gegenrichtung braucht die Oberfläche nicht als Strom, sie
schickt Befehle als normale POST. Fällt der Strom aus, holt die
Oberfläche den Zustand weiter mit `GET /api/zustand`.

### E11: Geschwindigkeitsregler in Stellungsform mit Anti-Windup

Der erste Entwurf (PI in Zuwachsform, kp 8e-5, ki 2e-5) hat die
Reynoldszahl in 45 s nicht erreicht: die Messreihe brach mit
"Reynoldszahl nicht erreichbar" ab, ohne einen einzigen Punkt. Ursache
waren zwei Fehler. Erstens war der Regler doppelt integrierend, weil
ein Zuwachs auf eine Stellung addiert wurde. Zweitens waren die
Verstärkungen um den Faktor zehn zu klein, gemessen an dRe/dGas, das
etwa 1100 je Prozent beträgt.

Jetzt: Geschwindigkeitsform `d_gas = kp (e - e_vorher) + ki e dt` mit
kp 3,0e-4, ki 1,2e-3, höchstens 3 Prozent Stellgrößenänderung je Takt
(2 Hz), und der Integralanteil wird angehalten, solange die Stellgröße
an einer Grenze steht. Damit regelt die Simulation in etwa 20 s auf
75000 ein und hält 1 Prozent. Die Geduld steht auf 60 s, weil Anfahren
(etwa 20 s) plus Einschwingfenster (8 s) sonst nicht hineinpassen.

Das ist nachzumessen, sobald der Kanal steht: `dRe/dGas` hängt am
echten Kanalwiderstand. Der Regler nimmt den Wert nicht an, er findet
ihn selbst, aber die Verstärkungen sind darauf abgestimmt.

### E12: XFOIL ist vorbereitet, nicht übersetzt

XFOIL ist freie Software, aber es muss aus Fortran-Quelltext übersetzt
werden (`gfortran`), und das verlangt Systempakete. Diese
Veröffentlichung setzt das nicht voraus: Sie läuft ohne XFOIL und holt
es sich, sobald es da ist.

Vorbereitet ist der ganze Weg: Prüfung, ob der Befehl existiert,
Eingabeskript, Aufruf mit Zeitgrenze, Parser der Polarendatei (gegen
eine echte XFOIL-Ausgabe getestet) und der Rückfall auf das eigene
Panelverfahren. Sobald `xfoil` im Pfad liegt, nimmt der Messrechner es
ohne Änderung.

### E13: Eigenes Panelverfahren als Rückfallebene

Statt einer Näherungsformel ist das Verfahren von Hess und Smith
umgesetzt (Quellbelegung je Panel plus umlaufende Wirbelstärke,
Kutta-Bedingung an der Hinterkante, 200 Panels). Es rechnet c_l und
c_m reibungsfrei, also ohne Abriss und ohne Widerstand.

Belege: NACA 0012 bei 5 Grad gibt c_l = 0,603 (dünne Profiltheorie
0,548, mit Dickeneinfluss sind 0,59 bis 0,61 zu erwarten), NACA 2412
bei 0 Grad gibt c_l = 0,256 und c_m,c/4 = -0,054 gegen den
Lehrbuchwert -0,05. Der Auftriebsanstieg liegt bei 1,03 mal 2 pi.

Grund: Der Vergleichstab braucht eine Kurve, auch wenn kein XFOIL da
ist, und eine Formel ohne Herkunft wäre im Bericht nicht vertretbar.
Drei Fallen stecken in der Umsetzung, alle drei kosten Stunden: das Vorzeichen der
Tangentialbedingung, die Umlaufrichtung der Punkte (Hess und Smith
braucht Uhrzeigersinn, Selig-Dateien laufen gegen den Uhrzeigersinn)
und das Vorzeichen des Nickmoments, das in der Aerodynamik gegen das
mathematische z-Moment läuft.

### E14: Das Ersatzmodell für Abriss und Widerstand ist als Simulation
gekennzeichnet

Für den Simulationsbetrieb braucht es Abriss und Widerstand, die das
Panelverfahren nicht liefert. `aero.ersatzpolare` erzeugt sie aus
einem Kirchhoff-Ansatz für die Ablösung und einer empirischen
Widerstandsformel, mit Re-abhängigem c_l,max.

Das ist **keine Vorhersage**, und es steht so in `docs/Messrechner.md`.
Jede damit erzeugte Messreihe trägt `software.simulation = true`, die
Oberfläche zeigt oben rechts ein gelbes SIM, und die Quelle der
Vergleichskurve steht in der Legende. Grund: Der größte Fehler, den
ein Simulationsbetrieb machen kann, ist, für eine Messung gehalten zu
werden.

### E15: Die Simulation rechnet rückwärts durch die Auswertung

Die Simulation nimmt die wahre Polare, rechnet mit der **Umkehrung**
der Wandkorrektur auf die unkorrigierten Beiwerte, daraus die Kräfte,
daraus die Zellenwerte, und legt dann Rauschen, Drift und
Übersprechen darauf. Die Auswertung rechnet vorwärts.

Grund: So ist die ganze Kette prüfbar. Ohne Rauschen muss am Ende
genau die eingesetzte Polare herauskommen, und das prüft
`test_simulation.py` auf sechs Stellen. Mit Rauschen prüft
`test_ablauf.py`, dass die gemessene Polare die Wahrheit auf 3 Prozent
in c_l und 5 Prozent in c_d trifft. Ein Vorzeichenfehler in der
Korrektur kann damit nicht unbemerkt bleiben.

### E16: Abbruch statt stillschweigender Notlösung

Die Ablaufsteuerung bricht ab und schreibt die Messreihe als
`unvollstaendig`, wenn die Reynoldszahl nicht erreichbar ist, der
Fensterschalter offen ist, der Gehäusedruck aus dem Fenster -5 bis
-50 Pa läuft, eine Zelle über 80 Prozent ihres Messbereichs geht, eine
Berührung erkannt wird oder der Bediener abbricht. Vorher fährt sie
den Ventilator herunter und sperrt ihn.

Grund: Die Messreihe ist Grundlage für den Optimierer. Ein Punkt, der
bei kleinerer Reynoldszahl als bestellt gemessen wurde, ist schlimmer
als ein fehlender Punkt, weil er falsche Entscheidungen auslöst und
niemandem auffällt. Die bereits gemessenen Punkte gehen trotzdem nicht
verloren: sie werden geschrieben, mit Vermerk.

### E17: Kein automatisches Wiederfreigeben

Nach einem Verbindungsabbruch zum Ventilator gibt der Client von
selbst **nicht** wieder frei; `freigeben()` wirft dann einen Fehler.
Wer weitermachen will, muss die Oberfläche bedienen.

Grund: Ein Ventilator, der nach einem Netzaussetzer von allein wieder
anläuft, ist eine Gefahr, und zwar genau dann, wenn jemand deshalb an
der Anlage steht. Der Not-Aus des Ventilators bleibt unangetastet, das
hier ist nur die Kleinspannungsseite.

### E18: Der Messknoten spricht über USB, nicht über WLAN

Der Knoten hängt am USB-Kabel des Messrechners und schickt JSON-Zeilen
bei 921600 Baud. Kein WLAN, kein eigener Webserver im Knoten.

Gründe, in der Reihenfolge ihres Gewichts:

1. **Der Ventilator hat schon ein WLAN.** Ein zweiter Knoten im selben
   Raum, der auf demselben Kanal funkt, wäre eine neue Fehlerquelle
   mitten in der Messung. Fällt die Verbindung während einer Mittelung
   aus, ist der Punkt verloren.
2. **Die Mittelung braucht gleichmäßige Takte.** Die Zellen laufen mit
   80 Werten je Sekunde; der Knoten mittelt selbst und schickt nur das
   Ergebnis. Über USB ist die Verzögerung konstant, über WLAN nicht.
3. Das Kabel ist sowieso da: der Knoten wird darüber auch versorgt
   (E19).
4. Man kann mitlesen. `pio device monitor` zeigt das Protokoll im
   Klartext, und das spart bei der Fehlersuche mehr Zeit, als die
   Bandbreite kostet (300 Zeichen je Datensatz, 10 Hz, also 3 kByte/s
   von 92 kByte/s).

Preis: Der Messrechner muss neben der Messstrecke stehen. Das tut er
ohnehin, weil dort bedient wird.

### E19: Zwei Versorgungen, ein Sternpunkt, Motoren abschaltbar

ESP32 und alle Sensoren hängen an den 5 V des USB-Kabels (etwa 120 mA);
die beiden Schrittmotoren hängen an einem Steckernetzteil 12 V / 2 A.
Die Massen treffen sich an **einem** Punkt auf der Knotenplatine.

Grund: Die TMC2209 ziehen Stromspitzen im Kilohertzbereich. Die
Waagenbrücken liefern Millivolt. Beides an einem Netzteil wäre
vermeidbares Rauschen. Dazu kommt ein Vorteil, der beim Aufschreiben
erst aufgefallen ist und den Ausschlag gegeben hat: **zur Kalibrierung
zieht man das Steckernetzteil.** Dann gibt es im ganzen Aufbau keine
Stellenergie mehr, und die Waage hängt an einem System, das sich nicht
bewegen kann. Das ist einfacher und sicherer als jede Freigabelogik in
Software.

Der ruhige 3,3-V-Zweig für die Zellen kommt aus einem eigenen Linear-
regler, nicht aus dem 3V3 des DevKits. Zusätzlicher Grund für 3,3 V an
den HX711 statt der üblichen 5 V: die Datenleitungen gehen damit direkt
auf den ESP32, ohne Pegelwandler. Dass die Brückenspannung dabei von
4,3 auf 3,0 V sinkt, kostet nichts, weil der HX711 verhältnisbildend
arbeitet: 500 g Messbereich bleiben bei 3,0 V Erregung mit etwa
8 mg auflösbar, also 0,08 mN gegen 2,5 mN Rauschen aus der Mechanik.

### E20: TMC2209 im Standalone-Betrieb, UART verdrahtet und ungenutzt

Mikroschritte über die Jumper MS1 und MS2 (16), Strom über das
Potentiometer. Die UART-Leitungen sind verdrahtet (GPIO16 und 17 mit
1 kOhm in Reihe), werden aber nicht benutzt.

Grund: Für die Register des TMC2209 (IHOLD_IRUN, CHOPCONF, Aufbau und
Prüfsumme der Datagramme) lag bei der Entwicklung kein Datenblatt vor,
und erfundene Datenblattwerte kommen nicht in dieses Projekt.
**Erfundene
Registerwerte sind schlimmer als ein Jumper**, weil sie aussehen wie
eine Einstellung. Was UART brächte, braucht der Knoten nicht: die
Endschalter sind da, und die Treiber werden nach jeder Fahrt ganz
abgeschaltet.

Auf die Messliste gehört: Stromeinstellung je Achse (Zielwerte 0,3 A
für den NEMA14 am Winkelantrieb, 0,5 A für den NEMA17 an der Traverse)
und die Frage, ob die Traverse ohne Haltestrom stehen bleibt
(ANNAHME 39).

### E21: Keine Fremdbibliothek in der Firmware

HX711, AS5048A, BME280, SDP810 und TCA9548A sind selbst geschrieben,
zusammen etwa 350 Zeilen.

Gründe: Erstens hat der Knoten drei HX711 mit **gemeinsamem Takt**, die
gleichzeitig gelesen werden müssen; die üblichen Bibliotheken takten je
Modul und lesen zeitversetzt, was bei einer schwingenden Waage genau
das Falsche ist. Zweitens ist jede Abhängigkeit ein Grund, warum am
Prüfungstag nichts übersetzt. Drittens muss die Rechnung ohne Hardware
prüfbar sein, und dafür muss sie im eigenen Code liegen.

Die Umrechnung des BME280 ist dabei absichtlich **nicht**
umgeschrieben, sondern 1:1 die Ganzzahlvariante aus dem Datenblatt. Die
Reihenfolge der Verschiebungen gehört zum Verfahren.

### E22: Trennung in `lib/kern` und `src/hal`, geprüft mit Zig

In `lib/kern` steht die Rechnung (Mittelwert, Entprellung, Winkel,
Zellen, Rampe, Überwachung, Protokoll, Sensorumrechnung), in `src/hal`
stehen die Register. `kern` kennt weder Arduino noch Wire noch SPI und
läuft deshalb auf dem Rechner: 191 Prüfungen, Laufzeit unter einer
Sekunde.

Dafür fehlte ein Übersetzer: auf dieser Maschine ist **kein g++
installiert**, und ein Systempaket nachzuinstallieren hätte außerhalb
des Projekts geändert. Lösung ohne Systemeingriff: `pip install
ziglang` in die bestehende Umgebung des Projekts, Zig bringt einen
vollständigen C++-Übersetzer mit. `test/run_host_tests.sh` nimmt, was
da ist: g++, clang++ oder Zig. Auf einer normalen Maschine läuft
derselbe Test mit `pio test -e native`.

Ebenfalls in die Umgebung installiert: PlatformIO 6.2 (für
`pio run`). Beides sind Werkzeuge, keine Projektänderung; die Firmware
selbst hat keine Abhängigkeit darüber hinaus.

### E23: Beide Berührungsringe auf einem Eingang

Die Ringe in Decke und Boden liegen parallel auf GPIO32, der
Traversenarm auf GPIO15.

Grund: Für die Messung zählt nur, **dass** eine Scheibe anliegt, nicht
welche; ein ungültiger Punkt ist in beiden Fällen ungültig. Welche
Tasche es ist, findet man bei der Inbetriebnahme mit dem Finger, und
genau so ist die Prüfung in Konzept 4.4 auch beschrieben. Der freie Pin
bleibt damit für etwas übrig, das ihn wirklich braucht; am ESP32 sind
es nach Abzug von Flash-, Strapping- und Nur-Eingang-Pins nur 20.

### E24: Die Flaggenbits werden gegen die Firmware geprüft

`messknoten.FLAGGE` in Python und `Flagge` in
`firmware/lib/kern/Sicherheit.h` müssen dieselben Bits sein. Statt es
in einen Kommentar zu schreiben, liest ein Test die Header-Datei und
vergleicht beide Listen in beide Richtungen.

Grund: Das ist der Fehler, der sonst mit Sicherheit passiert, und er
fällt im Betrieb nicht auf. Eine falsch gedeutete Berührung heißt, dass
ein Punkt mit Kraftnebenschluss als gültig in die Polare geht, und das
ist nach Konzept 4.4 die gefährlichste Fehlerart im ganzen Aufbau.

---

# Nachtrag: Versuchskammer und Fanggitter (Rev. 2)

Neue Anforderung an den Aufbau: Die Messstrecke soll gegen eine
einfache Versuchskammer tauschbar sein, das Fanggitter wird ein eigenes
Zwischenteil, der Tausch soll als Einheit gehen, und die Winkelangaben
der Polare sollen maschinenlesbar vorliegen (für die Darstellung im
3D-Viewer des Projekts). Daraus folgten diese Entscheidungen:

### E25: Das Gitter wird ein Paket aus zwei Druckteilen, nicht ein Ring

Teil 123 (Rahmen, 12 mm) mit umlaufender Falznut, Teil 126
(Klemmplatte, 8 mm), Gewebe dazwischen, zusammen 20 mm Baulänge mit dem
Flanschbild der Handteile.

Grund: Das Gewebe muss **formschlüssig** gehalten werden. Im 100-g-Fall
zieht es seine Ränder mit 1808 N nach innen; eine Reibklemmung mit acht
M3 in gedrucktem PETG bräuchte dafür 750 N je Schraube, und das hält
kein Gewindeeinsatz in Kunststoff. Mit dem abgekanteten Rand in der Nut
trägt die 2,2 mm starke Innenwand 8 MPa Schub gegen 30 bis 40 MPa
Festigkeit, ohne jede Reibung. Zwei Teile sind nötig, weil eine
geschlossene Nut mit einem Deckel verschlossen werden muss; eine Nut
allein gibt das Gewebe wieder her, sobald niemand dagegen drückt.

### E26: Die Einbuße von 1,5 m/s wird ausgewiesen, nicht weggerechnet

Am neuen Ort sieht das Gitter den vollen Messstreckenstaudruck statt
32 % davon. Dazu kommt, dass der offene Anteil f jetzt gerechnet ist
(0,894 aus Masche 22 und Draht 1,2) und nicht mehr angenommen (0,92).
Zusammen: 75 statt 19 Pa, und die Höchstgeschwindigkeit fällt von 30,1
auf 28,6 m/s.

Grund und Folge: Das ist der Preis dieser Vorgabe, nicht ein Fehler,
und er gehört sichtbar in das Konzept (3.1 Punkt 1, 3.7a) statt in eine
Fußnote. Wichtiger ist die Folge: Nachtrag N1 hatte Re = 7,5·10⁴
gewählt, weil im Abriss noch 28,7 m/s da waren; jetzt sind es 27,4 m/s.
**Damit ist Re = 7,5·10⁴ über die ganze Polare nicht mehr haltbar.**
Die Arbeits-Reynoldszahl ist trotzdem **nicht** geändert worden, weil
sie den ganzen Bericht betrifft und weil es zwei Wege gibt: 7,0·10⁴
(eine Zeile in `konfig.py`) oder 6000 1/min am Ventilator
(Änderungswunsch A5). Diese Wahl steht offen und ist in
`../RELEASE_CHECK.md` vermerkt.

### E27: Weichgeglühter Draht wird zur Bedingung, nicht zur Empfehlung

Der 100-g-Fall dehnt die tragenden Drähte um 24,9 %. Hartgezogener
Edelstahldraht hat 2 bis 3 % Bruchdehnung und reißt dabei sicher.

Grund: Ohne diese Angabe wäre der Prallnachweis wertlos, und man sieht
am Gewebe nicht, welchen Zustand es hat. Deshalb: Kostenliste Pos. 20
ausdrücklich "weichgeglüht, A ≥ 30 %", ANNAHME 45, und Messliste 23
(Werkstoffangabe verlangen oder einen Einzeldraht bis zum Bruch
ziehen). Wenn der Draht die 30 % nicht hat, bleibt Masche 16 oder Draht
Ø1,6; das kostet weitere 0,7 m/s.

### E28: Der Fehler in den Zentrierstiften ist korrigiert, mit Prüfung

Beim Übertragen des Flanschbilds auf das Fanggitter ist aufgefallen,
dass die Zentrierstifte seit M1 auf (±48, ±48) stehen. Der Kanal ist
100 x 100, also |y| und |z| kleiner als 50: **die Bohrungen lagen im
Kanal und haben nie Material getroffen.** Im Modell war die Zentrierung
da, am Teil nicht. Nachgewiesen mit einem Volumenvergleich (Differenz
0,000 mm³), korrigiert auf die Flanschecken (±60, ±60), und das
Prüfskript hat jetzt einen Block, der für jedes Stiftloch prüft, dass
es wirklich im Material liegt, 1,5 mm von Kanalwand und Flanschkante
weg ist, keine Schraube und keine Dichtnut schneidet.

Grund: Das ist genau die Fehlerart, die an einem Netz oder einer
Zeichnung nicht auffällt und erst beim Zusammenbau kostet. Dieselbe
Prüfung hat auch gezeigt, dass die Maßskizze drei Schrauben je Seite
gezeichnet hat, während das Modell zwei je Seite auf ±30 hat. Beides
steht jetzt an einer Stelle (`params.flanschloecher()`), aus der
Modell, Zeichnung und Anforderungsliste lesen.

### E29: Versperrung wird auf 10 % begrenzt, mit Zahlen statt Gefühl

Ein Objekt in der Kammer wirkt doppelt: Der Ventilator liefert weniger
(die Kammer wird zum Widerstand) und am Objekt vorbei steigt die
Geschwindigkeit mit 1/(1-B). Gerechnet für die Fälle 5, 10 und 20 %:
28,5 / 28,2 / 27,3 m/s im Kanal, aber 30,0 / 31,3 / 34,1 m/s am Objekt,
und damit 45 / 49 / 58 J Aufprallenergie bei 100 g.

Grund für die Grenze: Der Prallnachweis des Gitters reicht bis 45 J
(24,9 % Dehnung). Bei 20 % Versperrung wären es 58 J und über 29 %
Dehnung, also außerhalb des Nachweises. 10 % sind 1000 mm² Stirnfläche,
also ein Objekt von 40 x 25 mm; das ist für ein Modellauto im Maßstab
1:64 realistisch und lässt noch 4 % Luft in der Energie.

### E30: Der Tausch als Einheit ist geprüft, aber nicht gebaut

Antwort: So wie die Messeinrichtung jetzt gezeichnet
ist, geht der Tausch **nicht** mit wenigen Schrauben. Es sind 24
Schrauben und 22 Leitungen und Schläuche, und das Portal steht auf dem
Tisch und nicht auf dem Kanal, also ist die Flucht Schneckenrad zu
Modellwelle danach nicht mehr von selbst richtig. Die **Kalibrierung**
der Waage bleibt dagegen gültig (sie ist eine Eigenschaft von Zelle und
Rahmen, und der Rahmen wird nicht geöffnet), der **Nullpunkt** wird
ohnehin vor jedem Lauf neu genommen.

Was fehlt, steht als Vorschlag P1 bis P4 in
`Anforderungen_Messstrecke.md`: eine gemeinsame Grundplatte für Kanal-
und Portalfüße, zwei Zentrierstifte im Tisch, Messknoten und
Druckumschalter auf die Platte, vier statt acht Schrauben je Flansch
für den schnellen Tausch. Damit wären es 4 Schrauben, 8 Flanschschrauben
und 3 Leitungen.

Grund, es nicht zu bauen: P1 ändert das Lochbild der Teile 115 und 125,
und solange niemand die Versuchskammer wirklich gebaut hat, ist das
eine Änderung auf Verdacht. Der Vorschlag steht, die Teile bleiben.

### E31: Der Winkelplan wird erzeugt, nicht abgeschrieben

`scripts/viewer_polare.py` schreibt `out/polare.json` aus
`messrechner/konfig.py`, den Firmware-Festwerten und
`params/parameters.py`: Bereich -10 bis +20 Grad, Schritt 1 Grad, beide
Zweige, 61 Punkte, Stellzeit 0,3 s, Haltezeit 13 s, 14 min je Polare,
Drehachse und die Liste der mitdrehenden Teile.

Grund: Die Darstellung im 3D-Viewer des Projekts liegt außerhalb dieses
Ordners. Eine abgeschriebene Zahl an zwei Stellen veraltet garantiert,
eine erzeugte Datei nicht. Dieselben Zahlen stehen zusätzlich in Worten
in `Montage.md` 4a und `Schnittstellen.md` 6, damit man sie auch ohne
Werkzeug findet.

### E32: Das Portal steht auf vier Beinen vor und hinter dem Fenster

Bis Rev. 2 standen zwei Aluprofile bei X = 80, Y = ±100. Das linke
stand damit 6 mm vor dem Fensterrahmen 104 (Rahmen bei Y = -64,
Fenster bei X = 70). Profilwechsel, Kalibrierschnüre und Kamera wären
nur um das Profil herum möglich gewesen. Dazu kamen drei weitere
Fehler: Die Bohrungen M8 im Querhaupt lagen 10 mm neben den
Kernbohrungen, die Streben 116 berührten die Profile nicht, und die
Fußklemmung zielte auf eine Nut, die es nicht gibt.

Rev. 3: vier Beine bei X = -10 und X = 150, also genau dort, wo die
Streben schon standen. Das Querhaupt wird 190 x 244 mm groß und legt
mit 8 x M8 die Lage aller Beine fest. Die gerechnete Steifigkeit steigt
auf 782 N/mm in Y und 261 N/mm in X (vier Kragarme, die Streben nicht
mitgerechnet; Rev. 2 nannte 462 und 154). Mehrkosten: zwei Profile (20 EUR), zwei Füße (240 g PETG).

Folge: Die Vorschläge P1 bis P4 (E30) gingen von zwei Füßen 115 aus
und sind vor einem Bau neu zu prüfen.

### E33: Anschlag und Widerstandsauge sitzen auf einem eigenen Joch

Die Schichtprüfung (`scripts/_schichtpruefung.py`) hat am Messrahmen
113 zwei Fehler gefunden. Die beiden Bohrungen der Auftriebsaugen
waren beidseitig geschlossene Hohlräume. Außerdem ragten die
Anschlagaugen und das Widerstandsauge 16 mm unter die Rückplatte, und
die vorgeschriebene Drucklage „auf der Rückplatte“ war deshalb nicht
druckbar. Zuvor war beim Nachrechnen der Motorschrauben aufgefallen,
dass drei von vier Köpfen des NEMA14 verbaut waren.

Entscheidung: Die drei Augen kommen auf ein eigenes Teil 136
(Anschlagjoch, 15 g), das mit drei M3 an die Rückplatte geschraubt
wird. Der Motor wird um 45 Grad gedreht, und die Montage beginnt mit
dem Motor. Die Fuge am Joch trägt höchstens 4 N (Anschlag) und 1 N
(Widerstand), die Klemmkraft liegt bei etwa 3 x 400 N. Ob sie
hysteresefrei ist, misst die Abnahme der Stufe 1 (K1-5, K1-9).
Verworfen: die Rückplatte auf 46 mm verdicken (200 g mehr bewegte
Masse) und Stützen unter 9500 mm² Rückplatte.

### E34: Druckbereit ist nicht freigegeben

Nach der Regel in `docs/Bauteilstatus.md` auf main gilt ein Teil als
freigegeben, sobald es in `druckfreigabe/` liegt. Die vorbereiteten
Platten der Stufe 1 liegen deshalb in `druckvorbereitung/`, ihre
Anweisungen tragen den Vermerk ENTWURF, und `druckfreigabe.zip` entsteht
erst, wenn der Nutzer eine Platte in `FREIGABE` einträgt. Neuer Status
„druckbereit“ in `docs/Bauteilstatus.md` dieses Ordners.

Grund: Platte 103 hängt am Lochbild der gekauften Zellen (Messliste 1).
Eine Freigabe vor dem Ausmessen würde ein Teil festschreiben, das sich
noch ändern muss.

### E35: Sensorwahl für die Druckkanäle ist vor der Bestellung zu klären

`Elektroschema_Messknoten.md` 7 nennt drei SDP810 (feste Adresse, daher
der Multiplexer). Die Stückliste nennt SDP810 für den Nachlauf, AMS5915
für den Staudruck und XGZP6847A für die Dichtheit. Beide Varianten
funktionieren. Die Firmware muss aber zur gekauften passen. Offen bis
vor Stufe 3; nichts wird bestellt, bevor das entschieden ist.

### E36: Sichtbarmachung mit Nebelfluid, Rauch nur bei kleiner Geschwindigkeit

Konzept 9 empfahl Rauch nur „wenn der Raum es zulässt“. Rev. 3 legt
das Verfahren fest: CE-Nebelmaschine mit Wasser-Glykol-Fluid,
Pufferbox, 12-V-Pumpe, Sonde Ø2 durch die rechte Wand von Modul A bei
X = 30, Z = -30. Rauch nur bis 10 m/s. Bei der Re-Zahl der Messung
zeigen Wollfäden die Ablösung, auf einem eigenen schwarzen Profil.
Kamera und Licht hängen am Portal bzw. am Fensterrahmen, nicht an der
Waage.

Grund: Offenes Feuer und Ölrauch sind im Wohn- oder Schulraum nicht
vertretbar, und Ölrauch verschmutzt Sensoren und Profil. Bei 26 m/s
zerfasert ein Rauchfaden, und die nötige Nebelmenge wäre groß.

### E37: Kalibrierung auf dem Tisch, Moment über eine Wellensperre

Stufe 1 kalibriert die Waage, bevor der Kanal steht. Das Moment des
Kalibrierkreuzes muss dazu wie im Betrieb als innere Kraft zwischen
Welle und Messrahmen fließen. Die Wellensperre 127 ersetzt dafür das
Schneckenrad und greift in den Sitz des Außenlagers; am Messrahmen wird
nichts geändert. Die Rollen für die Schnüre sitzen an den Beinen
(Rollenleisten 128) und an den Streben (Rollenhänger 130). Ihre Lage
folgt aus den Bohrungen des Querhaupts, angerissen wird nichts.
Kräfte in X gibt es im Kanal später nicht mehr, weil kein Weg durch das
Fenster führt. Die Matrix aus Stufe 1 gilt dort weiter; im Kanal werden
nur Auftrieb und Moment nachgeprüft.

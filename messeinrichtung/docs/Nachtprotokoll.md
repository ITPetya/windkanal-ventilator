# Nachtprotokoll 9. auf 10.12.2026

Auftrag: Prüfung der Handteile, Anforderungsliste Messstrecke,
Kostenliste, Etappe M3, wenn Zeit bleibt M2. Entscheidungen treffe ich
selbst und schreibe sie hier auf. Angehalten habe ich nur, wo etwas
nicht umkehrbar gewesen wäre.

**Die Zusammenfassung steht am Ende der Datei**, damit das Protokoll in
der Reihenfolge der Arbeit lesbar bleibt.

---

## Entscheidungen

### E1: Ich arbeite im Arbeitsbaum `/home/jonas/projekte/wk-mess`

Der Hauptklon `/home/jonas/projekte/windkanal-ventilator` stand auf
`main`, mein Branch `messeinrichtung` ist als eigener Arbeitsbaum unter
`/home/jonas/projekte/wk-mess` ausgecheckt, ein dritter Arbeitsbaum
`/home/jonas/projekte/wk-firmware` hält den Branch `firmware-nacht`.

Entscheidung: Ich arbeite ausschließlich in `wk-mess/messeinrichtung/`
und fasse die beiden anderen Arbeitsbäume nicht an. Den Branch im
Hauptklon habe ich **nicht** umgestellt, weil dort parallel eine andere
Sitzung arbeitet (sie hat um 22:47 `docs/Antwort_Ventilator_Messein
richtung.md` auf `main` committet). Zwei Dateileichen von mir im
Hauptklon (ein leerer Ordner `messeinrichtung/` mit `__pycache__`) habe
ich entfernt, sonst nichts.

Grund: Ein `git checkout` im Hauptklon wäre der anderen Sitzung unter
den Füßen weggezogen worden.

### E2: `shapely` in die virtuelle Umgebung nachinstalliert

`trimesh.section(...).to_planar()` braucht `shapely`; ohne das Paket
lässt sich kein Querschnitt vermessen. Installiert in
`/home/jonas/projekte/windkanal-ventilator/.venv` (Version 2.2.0).
Umkehrbar mit `pip uninstall shapely`. Die Umgebung ist nicht im Repo,
es ändert sich also keine versionierte Datei.

### E3: Die Handteile werden nur gelesen, nie geändert

Auch dort, wo sie nach meiner Messung unbrauchbar sind. Befund und
Empfehlung stehen in `docs/Pruefung_Handteile.md`, die Änderungswünsche
zusätzlich in `konstruktion-hand/AENDERUNGSWUENSCHE.md` (eigener kleiner
Commit auf `main`, nur diese eine Datei).

### E4: Die Prüfung ist ein Skript, kein einmaliger Blick

`scripts/pruefe_handteile.py` misst eine beliebige STL- oder STEP-Datei
und urteilt gegen die Schnittstelle. Grund: Messstrecke und Auslass
kommen erst am Freitag; dann soll die Prüfung ein Aufruf sein und keine
neue Sitzung. Das Skript erzeugt zusätzlich eine Draufsicht als PNG,
weil man daran in zwei Sekunden sieht, ob eine Datei ein Bauteil zeigt
oder eine Zeichnung.

### E5: Die Module 101 und 102 bleiben, werden aber als Referenz gekennzeichnet

Die Messstrecke wird von Hand gezeichnet. 101 und 102 sind ab jetzt
Vorlage und Maßreferenz, kein Druckteil. Gekennzeichnet in `README.md`,
`docs/Montage.md`, `docs/Konzept.md` 16 und im Kopf der beiden Skripte.
Gelöscht wird nichts: die Baugruppe, das Prüfskript und das Spaltbudget
hängen an der Geometrie, und die Handzeichnung braucht sie als Vorlage.

### E6: Höhenverstellung der Füße wird gefordert, aber nicht heute konstruiert

Das Ventilatorprojekt empfiehlt 168 mm Nennhöhe mit ±3 mm Stellweg
(`docs/Antwort_Ventilator_Messeinrichtung.md` 1). Ich habe das als
Anforderung I3 und I5 aufgenommen, das Modell aber **nicht** auf 168 mm
umgestellt.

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

Auf dieser Maschine sind weder `xfoil` noch `gfortran` vorhanden, und
ein Übersetzen hätte Systempakete gebraucht, also eine Änderung
außerhalb des Projekts. Das habe ich gelassen (Auftrag: nur in
`messeinrichtung/` arbeiten, und die Vorgabe hieß ausdrücklich "nicht
übersetzen, wenn es nicht direkt geht").

Vorbereitet ist der ganze Weg: Prüfung, ob der Befehl existiert,
Eingabeskript, Aufruf mit Zeitgrenze, Parser der Polarendatei (gegen
eine echte XFOIL-Ausgabe getestet) und der Rückfall auf das eigene
Panelverfahren. Sobald `xfoil` im Pfad liegt, nimmt der Messrechner es
ohne Änderung.

### E13: Eigenes Panelverfahren als Rückfallebene

Statt einer Näherungsformel habe ich das Verfahren von Hess und Smith
geschrieben (Quellbelegung je Panel plus umlaufende Wirbelstärke,
Kutta-Bedingung an der Hinterkante, 200 Panels). Es rechnet c_l und
c_m reibungsfrei, also ohne Abriss und ohne Widerstand.

Belege: NACA 0012 bei 5 Grad gibt c_l = 0,603 (dünne Profiltheorie
0,548, mit Dickeneinfluss sind 0,59 bis 0,61 zu erwarten), NACA 2412
bei 0 Grad gibt c_l = 0,256 und c_m,c/4 = -0,054 gegen den
Lehrbuchwert -0,05. Der Auftriebsanstieg liegt bei 1,03 mal 2 pi.

Grund: Der Vergleichstab braucht eine Kurve, auch wenn kein XFOIL da
ist, und eine Formel ohne Herkunft wäre im Bericht nicht vertretbar.
Drei Fehler haben mich dabei aufgehalten: das Vorzeichen der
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

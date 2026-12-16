<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Bauplan der Messeinrichtung: vom Papier zum Bau

**Ziel:** die vollständige Profilmessung, also Auftrieb, Widerstand und
Moment über dem Anstellwinkel. Dazu kommen der Nachlauf und eine
sichtbare Verwirbelung. Es gibt keine Frist; die Qualität geht vor.

**Grundsatz:** Gebaut wird in sechs Stufen. Jede Stufe endet mit einer
Abnahme, und jedes Kriterium darin ist eine **Zahl mit Grenze**. Die
nächste Stufe beginnt erst, wenn alle Kriterien erfüllt sind oder
eine Abweichung bewusst in `docs/Entscheidungen.md` eingetragen ist.
So stammt jeder Fehler, der später auftaucht, aus der neuen Stufe und
nicht aus einer alten.

| Stufe | Inhalt | Ergebnis |
|---|---|---|
| 1 | Waage auf dem Tisch, mit Messknoten und Kalibrierkreuz | Kalibriermatrix, Rauschen, Drift, Übersprechen |
| 2 | Winkelantrieb und Winkelgeber | Winkel auf 0,1 Grad, ohne Rückwirkung auf die Waage |
| 3 | Einbau in den Kanal, leere Messstrecke | Geschwindigkeitsprofil, Turbulenzgrad, Gehäusedruck |
| 4 | Referenzpolare NACA 0012 | Vergleich mit der Literatur bei unserer Re-Zahl |
| 5 | Nachlauftraverse gegen Waage | zwei unabhängige Widerstandswerte stimmen überein |
| 6 | Strömungssichtbarmachung | Wollfäden, Rauch, Licht, Kamera |

**Stand dieses Dokuments:** Rev. 3 der Messeinrichtung, 16.12.2026.
**Nichts ist bestellt und nichts ist freigegeben.** Die Platten der
Stufe 1 sind druckbereit vorbereitet (`druckvorbereitung/`, Vermerk
ENTWURF); die Freigabe trägt der Nutzer in `scripts/druckfreigabe.py`
ein, wenn die offenen Punkte der Platte erledigt sind (Abschnitt 1.4).

Preise sind Schätzungen (Stand Dezember 2026, ±30 %, ANNAHME 23 des
Konzepts), keine Angebote. Die Positionsnummern (Pos) verweisen auf
`stueckliste/stueckliste.csv`. Die Spalte **Bauplan** dort ordnet jede
Position einer Stufe zu.

---

## 0. Was sich durch den Bauplan an der Konstruktion geändert hat (Rev. 3)

Beim Vorbereiten der Stufe 1 sind an Teilen, die noch nicht gedruckt
waren, sechs Fehler aufgefallen. Sie sind korrigiert, und jeder hat
jetzt eine Prüfung, die ihn künftig findet (`scripts/pruefskript.py`,
Block 8, und `scripts/_schichtpruefung.py`):

| Teil | Fehler bis Rev. 2 | Korrektur Rev. 3 | Prüfung |
|---|---|---|---|
| Portal 115 bis 117 | Das linke Profil stand bei X = 65 bis 95, Y = -70 bis -130, also **6 mm vor dem Fenster 104** (Rahmen bei Y = -64 bis -58, Öffnung bei X = 70). Damit waren Profilwechsel, Kalibrierschnüre und Kamera verbaut | vier Beine bei X = -10 und X = 150, Y = ±100, also vor und hinter dem Fenster | Sichtlinie Ø84 vor dem Fenster frei (8.1) |
| Querhaupt 117 | Bohrungen M8 bei X = 70, die Kernbohrungen der Profile aber bei X = 80 | 190 x 244 mm, je Bein zwei M8 genau über den Kernbohrungen (Y = ±15 um die Profilmitte) | 8 von 8 Bohrungen über den Kernen (8.3) |
| Strebe 116 | Sie berührte die Profile nicht (Streben bei X = -10/150, Profile bei 80) und hatte einen **geschlossenen Hohlraum** im Balken | sie verbindet jetzt je zwei Beine; der Hohlraum ist entfallen | Anlage an 2 von 2 Beinen (8.2), Hohlraumprüfung |
| Fuß 115 | beide Klemmschrauben bei X ±10 auf der 30 mm breiten Profilseite, die nur eine Nut hat | 4 Stück; Klemmung in die beiden Nuten der 60 mm breiten Seite | - |
| Messrahmen 113 | **3 von 4 Schraubenköpfen des NEMA14 verbaut** (Lagerbock und obere Rippe) | Motor um 45 Grad gedreht, Platte bis an die Kopfplatte verlängert, Rippe auf der Motorseite entfällt, Schlitz im Lagerbock | Kopfraum und Schlüsselweg je Schraube (8.4) |
| Messrahmen 113 | Die beiden Bohrungen der Auftriebsaugen waren **beidseitig geschlossen** (das Stabgelenk ließ sich nicht einführen). Die Anschlag- und Widerstandsaugen ragten 16 mm unter die Rückplatte, deshalb war die vorgesehene Drucklage „auf der Rückplatte“ **nicht druckbar** | Bohrungen zur Zelle hin offen; die drei Augen sitzen auf dem neuen **Anschlagjoch 136**, das mit drei M3 an die Rückplatte geschraubt wird | Schichtprüfung: 1 Hülle, 0 Inseln, 0 Hohlräume, 0 Überhänge |

Neue Teile: 127 bis 131 für den Kalibrieraufbau (Stufe 1), 132 bis
135 für die Sichtbarmachung (Stufe 6) und 136 (Anschlagjoch). Die
Messstrecke 101 hat einen Anschluss für die Rauchsonde in der rechten
Wand bekommen (Stufe 6). Die Maße, die eine handgezeichnete
Messstrecke dafür einhalten muss, stehen in
`docs/Schnittstelle_Handmessstrecke.md`.

**Vorzeichen** (für alle Stufen): X stromab, Y quer, Z nach oben, Z = 0
ist die Kanalachse, die Modellachse liegt bei X = 70. Bei alpha > 0
dreht die Nase von oben gesehen gegen den Uhrzeiger; sie wandert dabei
nach -Y, und der Auftrieb zeigt nach -Y. Die Saugseite liegt dann auf
der Fensterseite. Ob `messrechner/auswertung.py` dieselbe Zuordnung
benutzt, prüft P4-0.

---

## 1. Stufe 1: Waage auf dem Tisch

**Ziel:** Die Waage hängt am Portal auf dem Tisch, noch ohne Kanal und
ohne Winkelantrieb. Mit Gewichten über Rollen wird sie vollständig
kalibriert. Gemessen werden Matrix, Rauschen, Drift, Übersprechen und
Eigenfrequenz.

Warum ohne Kanal: Jede Zahl der Waage, die hier nicht stimmt, wäre im
Kanal nicht mehr vom Wind zu trennen. Auf dem Tisch gibt es nur die
Waage selbst.

### 1.1 Teile

| Nr | Teil | Anzahl | Aufgabe in Stufe 1 |
|---|---|---|---|
| 113 | Messrahmen (Rev. 3) | 1 | bewegter Teil der Waage |
| 136 | Anschlagjoch (neu) | 1 | Anschlag 0,20 mm, Verdrehsicherung, Auge der Widerstandszelle |
| 114 | Festrahmen | 1 | trägt die drei Zellen |
| 115 | Portalfuß (Rev. 3) | 4 | Beine auf dem Tisch |
| 116 | Portalstrebe (Rev. 3) | 2 | verbindet je zwei Beine |
| 117 | Portalquerhaupt (Rev. 3) | 1 | trägt Pendeldrähte und Zugstäbe |
| 106 | Endscheibe oben | 1 | Aufnahme des Kalibrierkreuzes (Zungentasche) |
| 122 | Kalibrierkreuz | 1 | Kraftangriff, Kerben bei r = 20 und 40 mm |
| 127 | Wellensperre (neu, nur Stufe 1) | 1 | sperrt die Welle gegen den Messrahmen, wie später die Schnecke |
| 128 | Rollenleiste (neu) | 2 | 4 Umlenkrollen je Seite für Kräfte in Y |
| 129 | Laufrad (neu) | 12 | Rolle auf Kugellager 683 |
| 130 | Rollenhänger (neu) | 2 | 4 Umlenkrollen an den Streben für Kräfte in X |
| 131 | Gewichtsträger (neu) | 4 | Schale für die Gewichte |
| Kaufteile | 2 Zellen 500 g, 1 Zelle 100 g, 3 HX711, Welle Ø8 h6, 2 Lager 608, 2 Zugstäbe Ø6, Pendeldraht, 4 Aluprofile 30 x 60 x 447 | | |

**Wie der Kalibrieraufbau wirkt.** Das Kreuz steckt mit seiner Zunge in
der Tasche der oberen Endscheibe 106. Die Endscheibe sitzt geklemmt auf
der Welle in den Lagern des Messrahmens, genau wie im Betrieb. Die
Wellensperre 127 ersetzt das Schneckenrad: Sie klemmt auf der Welle und
greift mit einem Zapfen in den Sitz des Außenlagers. So fließt das
Moment als **innere** Kraft vom Kreuz über die Welle in den Messrahmen,
wie später über die selbsthemmende Schnecke. Es gibt keinen Weg zum
Festrahmen und keinen zum Tisch. Von den Kerben laufen die Schnüre
waagerecht zu den Rollen und hängen dort mit den Gewichten senkrecht
herab. Den Rillengrund jeder Rolle legt das Prüfskript (8.5) genau auf
die Höhe des Kerbengrunds (Z = 2,6). Die Kraft kommt deshalb ohne
Kosinusfehler an.

| Last | Schnüre | Wirkung |
|---|---|---|
| Auftrieb +Y | zwei Schnüre bei X = 30 und 110 (oder 50 und 90) über die Rollenleiste +Y, gleiche Gewichte | F durch die Achse, Moment 0 |
| Auftrieb -Y | dasselbe über die Rollenleiste -Y | Umschlag, prüft die Rollenlage |
| Widerstand +X | zwei Schnüre bei Y = -20 und +20 über den Hänger bei X = 150 | F durch die Achse |
| Widerstand -X | dasselbe über den Hänger bei X = -10 | Umschlag |
| reines Moment | X = 110 nach +Y und X = 30 nach -Y, gleiche Gewichte | M = F x 80 mm, keine Kraft |
| gemischt | eine Schnur allein | F und M = F x r |

### 1.2 Einkaufsliste Stufe 1

| Pos | Teil | Menge | Preis EUR | Bemerkung |
|---|---|---|---|---|
| 1 | Wägezelle 500 g (TAL220B o. ä.) | 2 | 24 | **zuerst kaufen und ausmessen**, das Lochbild bestimmt 113, 114, 136 |
| 2 | Wägezelle 100 g (TAL221) | 1 | 13 | ebenso |
| 3 | HX711 | 3 | 9 | |
| 7 | BME280 | 1 | 6 | Temperatur zur Driftmessung (K1-3) |
| 14 | Aufbaumaterial Elektronik | 1 Satz | 30 | Lochraster, Litze, Klemmen |
| 15 | Rundmaterial (Ø8 h6, Ø6, Ø3) | 1 Satz | 14 | Welle und Zugstäbe |
| 16 | Kugellager 608 und 686 | 4 | 8 | 686 erst ab Stufe 2 gebraucht, Sammelbestellung |
| 17 | Pendeldraht Ø0,5, Dyneema 0,2 | 1 Satz | 12 | Dyneema ist die Kalibrierschnur |
| 23 | Wirbelstromdämpfer | 1 Satz | 6 | |
| 27 | Verbindungselemente (Anteil) | 1 Satz | 30 | Einsätze M3, Schrauben |
| 28 | Filament PETG (Anteil Stufe 1) | 2 Rollen | 40 | Platten 101 bis 104, etwa 1,9 kg massiv gerechnet, etwa 1,2 kg mit Füllung |
| 29 | Aluminiumprofil 30 x 60, Nut 8 | **4** x 447 mm | 45 | Rev. 3: vier statt zwei |
| 33 | Kugellager 683 (3 x 7 x 3) | 12 | 10 | Umlenkrollen |
| 34 | Portal-Ergänzung: M8 x 16 (8), M5 x 10 mit Nutstein Nut 8 (16), Holzschrauben 4 x 30 (16), M3 x 16 als Rollenachsen (12) | 1 Satz | 14 | |
| 35 | Prüfgewichtssatz 1 g bis 500 g, Klasse M1 | 1 | 40 | Fehlergrenze 500 g: ±25 mg (0,005 %). Münzen sind kein Ersatz für die Kalibrierung, nur für Schnelltests |
| 36 | Feinwaage 0,01 g / 200 g | 1 | 15 | Gewichtsträger und Schnurstücke wiegen |
| 37 | Fühlerlehre 0,05 bis 1 mm und Messuhr 0,01 mm mit Magnetfuß | 1 Satz | 30 | Anschlagspiel, Portalsteifigkeit |
| - | ESP32-DevKitC V4 | 1 | 0 | vorhanden (Elektroschema A11) |
| **Summe Stufe 1** | | | **≈ 346** | ±30 % |

### 1.3 Druckplatten

Erzeugt mit `python scripts/druckfreigabe.py`. Jedes Teil ist in
Drucklage mit `scripts/_schichtpruefung.py` geprüft: eine Hülle,
wasserdicht, 0 Inseln, 0 geschlossene Hohlräume, 0 Überhänge über
8 mm Spannweite.

| Platte | Inhalt | Schicht | Masse (massiv) | offen vor der Freigabe |
|---|---|---|---|---|
| 101 | 117 Querhaupt | 0,20 | 475 g | Aluprofil gekauft, Abstand der Kernbohrungen gemessen (30 mm angenommen) |
| 102 | 115 Fuß x 4, 116 Strebe x 2 | 0,20 | 662 g | Profilmaß gemessen (Köcher 30,4 x 60,4) |
| 103 | 113 Messrahmen, 114 Festrahmen, 136 Joch, 106 Endscheibe oben, 122 Kreuz | 0,16 | 386 g | **Zellen gekauft und ausgemessen (Messliste 1)**, Lager 608/686 gemessen |
| 104 | 128 x 2, 130 x 2, 127, 131 x 4, 129 x 12 | 0,20 | 372 g | Lager 683 gemessen; Platten 101 bis 103 montiert |

Reihenfolge: 101 und 102 dürfen zuerst, sie hängen nur am Aluprofil.
103 erst nach dem Ausmessen der Zellen. Die Druckanweisungen liegen in
`druckvorbereitung/Platte_10x/` und tragen quer den Vermerk ENTWURF.

### 1.4 Freigabe einer Platte (vom Nutzer)

1. Offene Punkte der Platte erledigen (Tabelle 1.3); gemessene Maße in
   `params/parameters.py` eintragen, `python scripts/generate_all.py`,
   `python scripts/pruefskript.py` (0 Fehler).
2. In `scripts/druckfreigabe.py` die Platte in `FREIGABE` eintragen
   (Revision, Datum, Name).
3. `python scripts/druckfreigabe.py`: Die Platte wandert nach
   `druckfreigabe/Platte_N/`, und `druckfreigabe.zip` entsteht.
4. `docs/Bauteilstatus.md`: Status der Teile auf **freigegeben**.

### 1.5 Prüfanleitung

**P1-1 Maße nach dem Druck.** Lagersitze Ø22,0 (608) und Ø13,0 (686)
mit dem Lager probieren: Schiebesitz, kein Spiel. Anschlagbohrung im
Joch 136 mit einer Stiftlehre messen: Soll 6,40. Köcher der Füße mit
dem Profilende probieren.

**P1-2 Portal aufstellen.** Die Füße 115 werden nur lose aufgelegt, die
Profile eingesetzt und das Querhaupt 117 mit 8 x M8 verschraubt. Erst
dann folgen die Streben 116. Das Querhaupt legt damit die Lage der
Beine fest. Zuletzt die Füße auf den Tisch schrauben.
*Messung:* Querhaupt mit der Wasserwaage in X und Y prüfen; Weg an der
Oberkante unter 50 N Zug in Y mit der Messuhr messen (K1-10).

**P1-3 Waage einhängen** (Montage S6 bis S9, ohne Gehäuse). Die
Reihenfolge am Messrahmen ist neu: zuerst Lager 608, dann das Joch 136
anschrauben, dann die Welle mit der Endscheibe 106 und der
Wellensperre 127. Der Motor kommt erst in Stufe 2.
*Messung:* Anschlagspiel in ±X und ±Y mit der Fühlerlehre (K1-1).
Abstand Messrahmen zu Festrahmen an der engsten Stelle (K1-2).

**P1-4 Messknoten.** HX711 an den Zellen, ESP32 über USB am
Messrechner. Die Firmware läuft im Messknoten-Modus, 10 Hz je Zelle.
Vor jeder Messung 30 min Aufwärmzeit.
*Messung:* 15 min Nullpunkt ohne Last aufzeichnen; Rauschen (Streuung
der 5-s-Mittelwerte) und Drift (Differenz Anfang gegen Ende) je Achse
bestimmen, dazu Temperatur aus dem BME280 (K1-3).

**P1-5 Eigenfrequenz.** Den Messrahmen in X kurz antippen. Zellensignal
mit 80 Hz aufzeichnen und die Frequenz aus dem Abklingen ablesen
(Nulldurchgänge zählen genügt). Danach dasselbe in Y (K1-11).

**P1-6 Gewichtskalibrierung.** Kalibrierkreuz einsetzen, Rollenleisten
an die Beine schrauben (2 x M5 mit Nutstein je Leiste), Rollenhänger
auf die Streben legen. Gewichtsträger und Schnurstücke einzeln wiegen
und die Masse mit aufschreiben. Laststufen nach diesem Plan, jede
Stufe 20 s, aufzeichnen, wenn die Anzeige ruht:

| Folge | Last | Stufen (Masse je Schnur) |
|---|---|---|
| A | Auftrieb +Y, X = 30/110 | 0, 25, 50, 100, 200, 250, 200, 100, 50, 25, 0 g |
| B | Auftrieb -Y, X = 30/110 | wie A |
| C | Widerstand +X, Y = ±20 | 0, 5, 10, 20, 40, 45, 40, 20, 10, 5, 0 g |
| D | Widerstand -X, Y = ±20 | wie C |
| E | Moment, X = 110 +Y und X = 30 -Y | 0, 10, 25, 50, 25, 10, 0 g |
| F | Lage: eine Schnur 100 g nacheinander bei X = 30, 50, 90, 110 | je einmal |
| G | gemischt: Auftrieb 100 g je Schnur, dazu Widerstand 20 g je Schnur | auf und ab |

Die Lasten bleiben unter der Nennlast der Zellen (500 g je
Auftriebszelle, 100 g Widerstand). In Folge A sind es 2 x 250 g =
4,9 N, also je Zelle 2,45 N. Messwerte als CSV mit den Spalten
`stufe, richtung, L_N, D_N, M_Nmm, F1, F2, F3`. Die Last je Stufe
rechnet `kalibrierung.last_aus_schnueren` aus Masse, Kerbenlage und
Richtung. Danach:

```bash
python -m messrechner.kalibrierung messung.csv kalibrierung.json
```

Das Skript gibt die Kriterien K1-4 bis K1-6 mit Wert und Grenze aus.

**P1-7 Wiederholung.** Dieselbe Kalibrierung an einem anderen Tag noch
einmal, Waage dazwischen einmal ab- und wieder eingehängt:
`python -m messrechner.kalibrierung neu.csv neu.json kalibrierung.json`
(K1-7).

**P1-8 Anschlag.** Den Messrahmen von Hand gegen den Anschlag drücken,
in +X, -X, +Y und -Y je dreimal. Den Nullpunkt vorher und nachher
vergleichen (K1-9).

**P1-9 Rollenreibung.** Bei Laststufe 100 g die Stufe einmal von oben
(Last abnehmen) und einmal von unten (Last auflegen) anfahren, ohne an
die Rolle zu tippen; dann dasselbe mit leichtem Antippen der Rolle
(K1-12).

### 1.6 Abnahme Stufe 1

| Nr | Kriterium | Grenze | Grund der Grenze |
|---|---|---|---|
| K1-1 | Anschlagspiel in ±X und ±Y | 0,20 ± 0,05 mm, Unterschied ±X zu ±Y ≤ 0,05 mm | Anschlagkraft 4,0 N und 0,62 N unter der Nennlast (WAAGE["stop"]) |
| K1-2 | freier Abstand Messrahmen zu Festrahmen und Portal | ≥ 5 mm überall (gerechnet 13 mm) | kein Nebenschluss |
| K1-3 | Nullpunkt über 15 min: Rauschen (Streuung der 5-s-Mittel) / Drift | L: ≤ 0,5 / ≤ 2 mN; D: ≤ 0,3 / ≤ 0,5 mN; M: ≤ 0,05 / ≤ 0,1 N·mm | D bei c_d = 0,012 und q = 415 Pa ist 20 mN; 0,5 mN sind 2,5 % (Konzept, Messliste 25) |
| K1-4 | größter Rest nach Matrixausgleich | ≤ 0,10 % des Vollausschlags je Achse (L 9,8 mN, D 1,0 mN, M 0,34 N·mm) | Datenblattgrenze der Zellen 0,05 % (Messliste 24), plus Rollen |
| K1-5 | Hysterese (gleiche Last auf und ab) | ≤ 0,10 % Vollausschlag | ebenso |
| K1-6 | mechanisches Übersprechen L → D (vor dem Ausgleich) | ≤ 2 % | Konzept, Messliste 26: 1 % günstig, 5 % ungünstig; nur ein kleiner Anteil ist korrigierbar |
| K1-7 | Wiederholung zweier Kalibrierungen (Empfindlichkeit je Achse) | ≤ 0,2 % | sonst schwankt c_l zwischen zwei Tagen mehr als die Unsicherheit erlaubt |
| K1-8 | Kraft an verschiedenen X (Folge F) | L gleich auf 0,2 %, M = F x (X - 70) auf 1 % | prüft die Lage der virtuellen Achse |
| K1-9 | Nullpunkt nach Anschlagberührung | L ≤ 10 mN, D ≤ 2 mN | Montage 4.6; sonst Reibung oder Setzen im Anschlag |
| K1-10 | Steifigkeit Portal (Weg am Querhaupt bei 50 N in Y) | ≤ 0,2 mm (gerechnet 0,064 mm, 782 N/mm) | params.portal_steifigkeit |
| K1-11 | Eigenfrequenz Widerstandsachse | 6 bis 12 Hz (gerechnet 8,1 Hz) | Zellsteifigkeit 3,1 N/mm, Masse 1,2 kg |
| K1-12 | Rollenreibung: von oben gegen von unten angefahren | ≤ 0,05 % Vollausschlag | Kugellager 683 |
| K1-13 | Umschlag: Folge A gegen B, C gegen D | Betrag gleich auf 0,2 % | Rollenlage, Schnurrichtung |

### 1.7 Was bei Nichterfüllen geändert wird

| Kriterium | erste Maßnahme | zweite Maßnahme |
|---|---|---|
| K1-1 | Bohrung im Joch 136 aufreiben oder Joch mit geändertem `stop_bohrung` neu drucken (15 g, eine Stunde) | Lage der Zugstäbe im Querhaupt prüfen (Bohrung schief) |
| K1-2 | Stabgelenke spannungsfrei neu einhängen (erst Zelle, dann Stab) | Pendeldrähte gleich lang machen (Messuhr an der Kopfplatte) |
| K1-3 Rauschen | Litzen verdrillen, HX711 näher an die Zellen, Messrechner vom Netz trennen (Elektroschema 6) | 10 Hz statt 80 Hz, längere Mittelung |
| K1-3 Drift | Korrelation mit der Temperatur prüfen: gleichläufig heißt Zellentemperaturgang, dann Temperaturkompensation im Messrechner; sonst Kriechen im PETG unter Vorlast: Waage 24 h unter Last setzen lassen | Zellen tauschen (Datenblatt Kriechen) |
| K1-4/K1-5 | Rollen prüfen (K1-12), Schnurlage in den Kerben, Lasten auf Nennlast begrenzen | Zelle tauschen |
| K1-6 | Ausrichtung des Widerstandsstabs: Er muss senkrecht zur Auftriebsachse stehen (1 Grad entspricht 1,7 % Übersprechen); Joch 136 lösen, ausrichten, anziehen | Anlenkpunkt im Joch ändern (`lug_drag`), neu drucken |
| K1-7 | Stabgelenke und Joch auf Setzen prüfen (nachziehen), Lager 608 mit Loctite 641 sichern | zweite Kalibrierung erst nach 24 h Setzzeit |
| K1-8 | Kerbenlage im Kreuz nachmessen; Zunge in der Tasche spielfrei? | Kreuz neu drucken |
| K1-9 | Anschlagbohrung entgraten; Joch fester anziehen | Anschlag als Messinghülse Ø6,4 einkleben |
| K1-10 | Streben fester anziehen, Füße mit allen 4 Schrauben je Fuß | Diagonalstrebe ergänzen (Konzept 4.2) |
| K1-11 | Masse und Zellsitz prüfen; zu tief heißt lose Verschraubung | Dämpfer nachstellen (Spalt 1,5 mm) |
| K1-12 | Lager 683 entfetten und trocken laufen lassen; Laufrad auf Rundlauf prüfen | andere Lager (ABEC-5) |
| K1-13 | Rollenleiste auf Höhe und Lage prüfen (Schnur waagerecht?) | Leiste mit Unterlegscheibe in Z justieren |

---

## 2. Stufe 2: Winkelantrieb und Winkelgeber

**Ziel:** Das Modell wird auf 0,1 Grad genau gedreht, und der Antrieb
verändert die Waage nicht. Die Wellensperre 127 wird gegen Schneckenrad
und Schnecke getauscht.

### 2.1 Teile

118 Schneckenrad, 119 Schnecke, 105 Nullwinkellehre; Kaufteile NEMA14,
TMC2209, AS5048A mit Diametralmagnet, Referenzschalter, Lager 686
(Außenlager der Schnecke). Kalibrierkreuz 122 bleibt aufgesteckt.

### 2.2 Einkaufsliste Stufe 2

| Pos | Teil | Preis EUR |
|---|---|---|
| 9 | Schrittmotoren NEMA14 (und NEMA17 für Stufe 5) | 28 |
| 10 | TMC2209 (2) | 13 |
| 11 | AS5048A mit Magnet | 12 |
| 12 | Reedkontakt, Referenzschalter | 9 |
| 13 | Versorgung 12 V, 5 V, 3,3 V | 20 |
| 38 | Laserpointer (Linienlaser) mit Halter | 10 |
| | **Summe Stufe 2** | **≈ 92** |

### 2.3 Druckplatte (vorgeschlagen, noch nicht erzeugt)

Platte 105: 118, 119 (Schicht 0,08, beide massiv) und 105
(Nullwinkellehre, PLA, 0,16: eigene Platte 106, weil anderes Material
und andere Schichthöhe).

### 2.4 Prüfanleitung

**P2-1 Montage** nach Montage S6 (Rev. 3): Motor bei ausgebauter
Welle anschrauben (Schrauben DIN 7984 mit niedrigem Kopf), dann
Schnecke, Außenlager 686, Welle mit Rad.
**P2-2 Winkelreferenz:** Linienlaser auf dem Kalibrierkreuz (Arm in X),
Projektion an eine Wand in L ≥ 2 m Abstand. 0,1 Grad sind dort 3,5 mm.
Null mit der Nullwinkellehre 105 setzen.
**P2-3 Fahrt:** -10 bis +20 Grad in Schritten von 2 Grad, hin und
zurück, je Punkt Geberwinkel und Laserposition aufschreiben.
**P2-4 Wiederholung:** 20-mal 8 Grad anfahren, abwechselnd von unten
und von oben.
**P2-5 Selbsthemmung:** Reines Moment 2 x 25 g bei r = 40 (19,6 N·mm)
aufbringen, Motor stromlos; Winkel vorher und nachher.
**P2-6 Rückwirkung:** Kontrollpunkte der Kalibrierung (Folge A mit
100 g, Folge C mit 20 g, Folge E mit 25 g) mit Motor bestromt und
Kabeln am Messrahmen; Nullpunkt vor und nach 20 Winkelfahrten;
30 min Motor haltend (Wärme).

### 2.5 Abnahme Stufe 2

| Nr | Kriterium | Grenze |
|---|---|---|
| K2-1 | Geberwinkel gegen Laser über -10 bis +20 Grad | Abweichung ≤ 0,1 Grad |
| K2-2 | Umkehrspanne (hin gegen zurück) an der Welle | ≤ 0,2 Grad (Montage S6) |
| K2-3 | Wiederholung 20 x 8 Grad | Streuung ≤ ±0,05 Grad |
| K2-4 | Selbsthemmung bei 19,6 N·mm (das Sechsfache des größten aerodynamischen Moments, c_m = 0,05 bei q = 415 Pa: 3,3 N·mm) | Winkeländerung ≤ 0,02 Grad |
| K2-5 | Kontrollpunkte mit Motor und Kabeln gegen Matrix aus Stufe 1 | ≤ 0,2 % Vollausschlag |
| K2-6 | Nullpunkt nach 20 Fahrten | L ≤ 1 mN, D ≤ 0,5 mN |
| K2-7 | Drift bei 30 min Haltestrom | Grenzen von K1-3 |

### 2.6 Bei Nichterfüllen

K2-1: Magnet mittig setzen (Luftspalt 1,0 mm, `GEBER`), Kennlinie des
Gebers in der Firmware einlernen (36 Punkte). K2-2/K2-3: Achsabstand
der Schnecke über die Langlöcher nachstellen, Rad einlaufen lassen;
Fahrt immer aus derselben Richtung beenden (Firmware: Umkehrschleife).
K2-4: Steigung der Schnecke prüfen (tan 0,071 < µ 0,2), sonst Bremse
über Haltestrom. K2-5/K2-6: Kabel als lose Schlaufe mit großem Radius
führen, Silikonlitze 0,14 mm², 10 cm frei hängend; Haltestrom im
TMC2209 auf 30 % senken. K2-7: Haltestrom senken; Motor nur zum Fahren
bestromen.

---

## 3. Stufe 3: Einbau in den Kanal, leere Messstrecke

**Ziel:** Der Kanal wird ohne Modell vermessen: Geschwindigkeit,
Gleichförmigkeit im Kern, Turbulenzgrad, Gehäusedruck und Waage im
Wind. Die Endscheiben sitzen bündig, ein Profil ist nicht eingebaut.

### 3.1 Teile

101, 102 Messstreckenmodule (oder die Handmessstrecke nach
`Schnittstelle_Handmessstrecke.md`), 104 Fensterrahmen x 2, 107
Endscheibe unten, 109 Labyrinthbuchse, 110 bis 112 Gehäuse, 120
Traversenarm und 121 Traversenlager (für das Geschwindigkeitsprofil),
123/126 Fanggitter, 125 Füße x 2, 103 Fluchtlehre. Dazu Düse und
Beruhigungskammer aus dem Projekt main.

### 3.2 Einkaufsliste Stufe 3

| Pos | Teil | Preis EUR |
|---|---|---|
| 4 | SDP810-500 (Nachlauf, hier Pitot) | 38 |
| 5 | Staudrucksensor ±1000 Pa | 45 |
| 6 | Drucksensor Dichtheit | 11 |
| 8 | I2C-Multiplexer | 4 |
| 18 | PMMA-Scheiben | 16 |
| 19 | Siebgewebe Beruhigungskammer | 25 |
| 20 | Drahtgewebe Fanggitter | 15 |
| 21 | Sondenrohr und Schläuche | 14 |
| 22 | Messingröhrchen | 7 |
| 24, 25, 26 | Dichtband, Silikonfolie, Berührungserkennung | 16 |
| 28 | Filament (Anteil Stufe 3) | 25 |
| 30 | Drucksensor Waagengehäuse | 11 |
| 31 | Filament für Reserveteile | 10 |
| | **Summe Stufe 3** | **≈ 237** |

Hinweis: Elektroschema 7 nennt dreimal SDP810, die Stückliste
SDP810 + AMS5915 + XGZP. Das ist vor der Bestellung zu klären
(Entscheidungen E35).

### 3.3 Druckplatten (vorgeschlagen)

107 (Messstrecke A, 101), 108 (Messstrecke B, 102), 109 (Gehäuse
110 und 111, je eigene Platte, wenn zu groß: 109a/109b), 110 (112,
104 x 2, 109, 107, 103), 111 (125 x 2), 112 (123, 126, 120, 121).
Erzeugung nach demselben Schema mit Schichtprüfung, sobald Stufe 2
abgenommen ist. **Achtung:** 110 und 111 brauchen laut Montage 1
Stützen unter den Stoßflanschen; 121 hat eine Brücke von 28 mm. Diese
Teile sind vor der Plattenbildung mit `_schichtpruefung.py` zu prüfen
und gegebenenfalls zu ändern wie 113 in Rev. 3.

### 3.4 Prüfanleitung

**P3-1 Einbau** nach Montage S1 bis S12; Portal steht schon (Stufe 1),
die Messstrecke wird darunter eingeschoben. Kalibrieraufbau vorher
abbauen (Rollenleisten, Rollenhänger, Kreuz, Wellensperre).
**P3-2 Dichtheit:** Gehäusedruck (Druckkanal 4) beim Arbeitspunkt.
**P3-3 Geschwindigkeit:** Staudruck aus Ring 1 (X = 16) gegen
Kammersonde; Pitotrohr an der Traverse bei X = 150 auf der Achse;
Faktor k = q_Pitot / Δp_Ring bestimmen, bei 5, 10, 15, 20, 26 m/s.
**P3-4 Profil:** Traverse über Y = -22 bis +22 (Schwenkbereich ±13
Grad, Radius 100), 45 Punkte, je 5 s; bei 15 und 26 m/s.
**P3-5 Turbulenzgrad:** Pitot auf der Achse, SDP810 mit höchster
Abtastrate (etwa 2 kHz), Schlauch so kurz wie möglich (≤ 10 cm),
60 s. Tu = σ(q) / (2 q). **Das ist eine Untergrenze**: Schlauch und
Sensor dämpfen über einige 100 Hz. Für einen echten Wert braucht es
einen Hitzdraht (optional, nicht in der Liste).
**P3-6 Waage im Wind:** ohne Modell, Endscheiben bündig, Nullpunkt bei
stehendem Ventilator, dann 26 m/s, 60 s, dann wieder aus.
**P3-7 Schwingung:** Rauschen der Waage bei laufendem Ventilator gegen
Stillstand.

### 3.5 Abnahme Stufe 3

| Nr | Kriterium | Grenze |
|---|---|---|
| K3-1 | Gehäusedruck gegen Raum beim Arbeitspunkt | -14 ± 10 Pa (Montage 4.1) |
| K3-2 | Höchstgeschwindigkeit auf der Achse | ≥ 26,3 m/s (Re = 7,0·10⁴ bei c = 40 mm, ν = 1,5·10⁻⁵) |
| K3-3 | Gleichförmigkeit im Kern, \|Y\| ≤ 20 mm, X = 150 | (u_max - u_min) / u_mittel ≤ 1,0 % |
| K3-4 | Turbulenzgrad (bandbegrenzt, Untergrenze) | ≤ 0,5 %, Ziel 0,3 % |
| K3-5 | Stabilität des Staudrucks über 60 s | Streuung der 1-s-Mittel ≤ 0,3 % |
| K3-6 | Faktor k zweimal bestimmt (zwei Tage) | gleich auf 0,3 % |
| K3-7 | Waage im Wind ohne Modell | \|L\| ≤ 2 mN, \|D\| ≤ 1 mN, Nullpunkt danach wie K1-9 |
| K3-8 | Rauschen der Waage mit Ventilator | ≤ 3-fach Stillstand, und ≤ 1,5 mN (L), 1 mN (D) nach 5 s |

### 3.6 Bei Nichterfüllen

K3-1: Dichtband, Labyrinthbuchse, Entlastungsschlauch prüfen; Leck mit
Rauch (Stufe 6, Sonde von außen an den Fugen) suchen. K3-2: Leistung
des Ventilators, Druckverlust des Fanggitters (75 Pa), Lecks. K3-3:
Siebe in der Beruhigungskammer (Falten, Verschmutzung), Düsenstoß auf
Stufe prüfen (Fluchtlehre). K3-4: zweites Sieb, Wabengleichrichter
(Projekt main); prüfen, ob der Ventilator Drall in den Raum bläst, der
zurück in den Einlauf kommt (Abstand Auslass zu Einlauf vergrößern).
K3-7: Spalt der Endscheiben (Fühlerlehre 0,8 mm), Labyrinth, Gehäuse
dicht? Ein Wert in D heißt meist Leckströmung durch das Labyrinth.
K3-8: Kanal und Portal mechanisch trennen (Portal steht auf dem Tisch,
Kanal auf eigenen Füßen: berühren sie sich?), Dämpfer der
Ventilatorfüße.

---

## 4. Stufe 4: Referenzpolare NACA 0012

**Ziel:** Die Polare eines bekannten Profils bei unserer Re-Zahl wird
gemessen und mit der Literatur verglichen. Erst danach sind Messungen
an eigenen Profilen glaubwürdig.

### 4.1 Teile und Einkauf

108 Beispielprofil (NACA 0012, c = 40 mm, Spannweite 100 mm) mit zwei
Stäben Ø3 (Pos 15), zwei Exemplare aus demselben Druckauftrag. Kein
weiterer Einkauf. Druckplatte (vorgeschlagen): 113, 108 x 2, PLA, 0,12.

### 4.2 Literatur (vor der Stufe an der Quelle prüfen)

Bei Re 5·10⁴ bis 1·10⁵ streuen veröffentlichte NACA-0012-Daten stark.
Laminare Ablöseblasen machen c_l(α) nahe α = 0 nichtlinear, und die
Ergebnisse hängen vom Turbulenzgrad ab. Deshalb gilt der Vergleich
gegen ein **Band** aus mehreren Quellen, nicht gegen eine Kurve.
Kandidaten, die vor der Stufe zu beschaffen und deren Werte in
`docs/Literatur_NACA0012.md` einzutragen sind (Quelle, Re, Tu,
Messverfahren, Tabellenwerte):

- Ohtake, Nakae, Motohashi (2007): NACA 0012 bei Re 1·10⁴ bis 1·10⁵,
  Nichtlinearität bei kleinem α. *Zu prüfen.*
- Sheldahl, Klimas (1981), SAND80-2114: Tabellen ab Re 1·10⁴. Die
  Werte bei kleiner Re sind teils gerechnet, nicht gemessen. *Zu
  prüfen.*
- Tank, Smith, Spedding (2017): Streuung zwischen Versuch und Rechnung
  bei mittlerer Re. *Zu prüfen.*
- XFOIL mit dem Vergleichstab des Messrechners (n_crit passend zu K3-4
  wählen, z. B. 9 bei Tu 0,07 %, kleiner bei höherem Tu).

### 4.3 Prüfanleitung

**P4-0 Vorzeichen:** Das Profil von Hand auf +5 Grad stellen (Nase
gegen den Uhrzeiger, von oben gesehen) und einen Finger als Last auf
die Saugseite legen: Die Auswertung muss c_l > 0 anzeigen, wenn der
Auftrieb nach -Y zeigt. Stimmt das nicht, ist das Vorzeichen in
`auswertung.py` anzupassen und zu dokumentieren.
**P4-1 Polare:** Winkelplan aus Montage 4a (-10 bis +20 Grad), Re =
7·10⁴, Nullpunkt vor und nach der Reihe. Ist die Nullpunktdrift größer
als K1-3, wird die Reihe verworfen.
**P4-2 Symmetrie:** Dieselbe Reihe mit dem zweiten Exemplar, um 180
Grad gedreht eingebaut (Oberseite wird Unterseite).
**P4-3 Wiederholung:** P4-1 an einem zweiten Tag.
**P4-4 Wandkorrektur:** mit `korrektur.py`; korrigierte und
unkorrigierte Werte werden beide gespeichert.

### 4.4 Abnahme Stufe 4

| Nr | Kriterium | Grenze |
|---|---|---|
| K4-1 | Nullauftrieb | \|c_l(0)\| ≤ 0,02 |
| K4-2 | Symmetrie | \|c_l(α) + c_l(-α)\| ≤ 0,03 für α ≤ 8 Grad |
| K4-3 | Steigung im Bereich 2 bis 6 Grad gegen das Literaturband | innerhalb ±10 % der Bandmitte oder im Band |
| K4-4 | c_d,min gegen das Literaturband | innerhalb ±15 % der Bandmitte oder im Band |
| K4-5 | Moment um c/4 | \|c_m\| ≤ 0,01 für \|α\| ≤ 6 Grad |
| K4-6 | Wiederholung (zwei Tage) | c_l auf 1 %, c_d auf 3 % (im anliegenden Bereich) |
| K4-7 | zwei Exemplare | c_d,min gleich auf 5 % |

### 4.5 Bei Nichterfüllen

K4-1/K4-2: Nullwinkel neu setzen (105), Profilsymmetrie messen
(Messschieber an drei Schnitten), Exemplar wechseln. K4-3: Wandkorrektur
und Spaltverlust der Endscheiben prüfen (Messliste 12: Spalt abkleben);
Winkelgeber (Stufe 2). K4-4: Oberfläche (Schichtstufen) und
Hinterkante prüfen; Turbulenzgrad (K3-4) beeinflusst c_d,min bei
dieser Re stark, dann gegen XFOIL mit passendem n_crit vergleichen
statt gegen die Literatur. K4-5: Zunge in der Tasche (Spiel), Lage der
Drehachse. K4-6: Temperatur und Dichte (BME280), Drift; K4-7:
Druckqualität, Exemplar mit Fehler verwerfen.

---

## 5. Stufe 5: Nachlauftraverse gegen Waage

**Ziel:** Der Widerstand wird zweimal unabhängig bestimmt, mit der
Waage und aus dem Nachlauf (Impulsverlust nach Jones). Stimmen beide
überein, ist c_d im anliegenden Bereich doppelt belegt.

### 5.1 Teile und Einkauf

120 Traversenarm, 121 Traversenlager (schon in Stufe 3 eingebaut),
NEMA17 (Pos 9), Lager 686 (Pos 16), SDP810 (Pos 4). Kein weiterer
Einkauf.

### 5.2 Prüfanleitung

**P5-1 Plan:** Schrittweite im Kern des Nachlaufs ≤ 0,5 mm (Konzept 5),
außen gröber. **Widerspruch zum jetzigen Plan:** Der Traversenplan mit
41 Punkten über 45 mm hat 1,1 mm Teilung. Er ist vor der Stufe auf
eine verdichtete Teilung umzustellen (z. B. 0,4 mm über ±6 mm um die
Mitte, 2 mm außen; etwa 50 Punkte).
**P5-2 Messung:** α = 0, 2, 4, 6 Grad bei Re 7·10⁴, je Winkel
Waagenwert und Nachlauf in derselben Laufzeit.
**P5-3 Gitter:** Bei α = 2 Grad den Nachlauf mit halber Teilung
wiederholen.
**P5-4 Ränder:** Totaldruckdefizit an den Enden der Traverse.

### 5.3 Abnahme Stufe 5

| Nr | Kriterium | Grenze |
|---|---|---|
| K5-1 | c_d Nachlauf gegen c_d Waage, α = 0 bis 4 Grad | \|Δc_d\| ≤ 2 u_komb (etwa 10 % von c_d) |
| K5-2 | halbe Teilung ändert c_d | ≤ 1 % |
| K5-3 | Nachlauf vollständig erfasst: Defizit an beiden Rändern | ≤ 0,5 % von q |
| K5-4 | Wiederholung c_d Nachlauf | ≤ 2 % |
| K5-5 | Nachlaufmitte gegen Hinterkante (aus Geometrie und α) | ≤ 1 mm |

### 5.4 Bei Nichterfüllen

K5-1: Nullpunkt des SDP810 (Kurzschlussmessung vor jeder Reihe),
statischer Druck in der Nachlaufebene (Ring 2), Sondenversatz (Korrektur
für Scherströmung), Waage: Spaltverlust. Liegt die Waage
systematisch höher, ist meist die Endscheibenleckage der Grund
(Messliste 12). K5-2: Teilung weiter verdichten. K5-3: Schwenkbereich
reicht nicht, Ebene näher an die Hinterkante (X_TRAVERSE_TIP) oder
größere α nicht auswerten. K5-5: Nullwinkel der Traverse
(Referenzschalter).

---

## 6. Stufe 6: Strömungssichtbarmachung (neu konzipiert)

**Ziel:** Ablösung, Umschlag und Nachlauf werden sichtbar, ohne die
Kraftmessung zu verfälschen und ohne Gefahr für Mensch und Gebäude.
Drei Verfahren in dieser Reihenfolge: **Wollfäden** (bei der Re-Zahl der
Messung), **Rauchsonde** (nur bei kleiner Geschwindigkeit) und
**Kamera mit Licht** für beides.

### 6.1 Wollfäden (Tufts)

- **Faden:** kein echtes Wollgarn (zu dick, zu steif), sondern
  fluoreszierendes oder weißes Nähgarn bzw. Glanzgarn, etwa 0,15 mm,
  freie Länge 8 mm (P.TUFT). Auf dunklem Profil gut zu sehen.
- **Profil:** ein **eigenes** Exemplar von 108 in schwarzem PLA, nur
  für die Sichtbarmachung. Es wird nie für Kraftwerte benutzt, deren
  Ergebnisse veröffentlicht werden.
- **Lage:** vier Reihen bei x/c = 0,10, 0,30, 0,50, 0,70 auf der
  Saugseite. Das ist bei α > 0 die Fensterseite (-Y). Reihen 1 und 3
  liegen bei Z = -35, -21, -7, 7, 21, 35, Reihen 2 und 4 auf Lücke
  dazwischen (Z = -28, -14, 0, 14, 28). So liegt kein Faden im
  Nachlauf eines vorderen. Kein Faden näher als 10 mm an den
  Endscheiben (Prüfskript 8.7).
- **Lehre 133 (Tuftlehre):** eine dünne Schale, die sich auf die
  Fensterseite des Profils legt und um die Nase greift. Damit sitzt
  sie ohne Messen. Löcher Ø1,2 markieren die Klebestellen. Fäden am
  vorderen Ende mit einem Tropfen Sekundenkleber oder 3 x 3 mm
  Klebefilm befestigen.
- **Einfluss:** Tufts bringen Rauheit und Masse auf die Oberfläche.
  Deshalb wird gemessen, wie stark das Tuft-Profil vom sauberen Profil
  abweicht (K6-1).

### 6.2 Rauchsonde

- **Rauchquelle:** eine handelsübliche **Nebelmaschine mit CE-Zeichen**
  und Nebelfluid auf Wasser-Glykol-Basis. **Kein offenes Feuer**, keine
  Räucherstäbchen, kein Rauchpatronen, kein Paraffin- oder Ölrauch
  (Ölrauch schlägt sich als Film auf Profil, Sensoren und Fenster
  nieder).
- **Weg:** Die Nebelmaschine gibt kurze Stöße (1 s) in eine
  **Pufferbox** (verschließbarer Kunststoffbehälter, 10 l, mit
  Überlauföffnung). Dort kühlt der Nebel ab und mischt sich. Eine
  **12-V-Membranpumpe** fördert etwa 0,5 l/min über Silikonschlauch
  4 x 6 zur Sonde. Bei 5 m/s tritt der Rauch damit isokinetisch aus:
  Rohr innen Ø1,5, 1,77 mm², 0,53 l/min.
- **Sonde:** Messingrohr Ø2 x 0,25. Es tritt durch einen Anschluss in
  der rechten Wand von Modul A bei X = 30, Z = -30 ein, also gegenüber
  dem Fenster und 30 mm vor der Profilnase. Fenster, Flanschkegel und
  Druckring X = 16 bleiben dadurch frei. Im Kanal läuft das Rohr in Y
  bis Y = 0, biegt nach oben bis Z = 0 und an der Spitze nach +X. Es
  endet 0,5 c vor der Nase (Prüfskript 8.6). Der Rauchfaden liegt
  damit in der Mittelebene und in der Bildebene des Fensters.
- **Teil 132 (Rauchsondenführung):** Block auf dem Anschlussfeld,
  O-Ring 1 x 1 als Dichtung, Madenschraube mit Nylonspitze als Klemmung.
  Eingebaut wird von innen durch das offene Fenster. Ohne Sonde steckt
  ein Blindstift Ø2 bündig in der Bohrung.
- **Geschwindigkeit:** Rauch nur bis **10 m/s** (Re ≤ 2,7·10⁴). Darüber
  zerfasert der Faden, und man braucht viel mehr Nebel. Das Bild bei
  kleiner Re zeigt die Struktur (Ablösung, Nachlauf, Wirbel), aber
  **nicht** das Verhalten bei Re 7·10⁴. Bei der Messgeschwindigkeit
  sind die Wollfäden das Werkzeug.

### 6.3 Kamera und Licht durch das Fenster 104

- **Teil 134 (Kamerabrücke):** Leiste an den beiden Portalbeinen der
  Fensterseite (Y = -130, Z = -104 bis -84), Arm bis Y = -205, dort
  Stativgewinde 1/4" von unten mit Kugelkopf. Das Telefon oder die
  Webcam steht 150 mm vor der Scheibe auf Höhe der Achse. Die Kamera
  hängt am Portal, nicht am Kanal: Sie wackelt nicht mit dem
  Ventilator, und der Kanal trägt keine Last.
- **Teil 135 (Leuchtenhalter, 2 Stück):** Bügel unter den oberen und
  unteren Schrauben des Fensterrahmens 104, mit einem Flügel unter 35
  Grad. Auf den Flügel kommt ein selbstklebender 12-V-LED-Streifen,
  neutralweiß. Das Licht fällt schräg ein, die Spiegelung der Leuchte
  in der Scheibe liegt neben der Sichtachse.
- **Hintergrund:** Die Wand gegenüber dem Fenster (rechte Wand von
  Modul A) muss innen matt dunkel sein. Modul A wird deshalb in
  schwarzem PETG gedruckt; eine Handmessstrecke erfüllt dieselbe
  Forderung (Schnittstelle Q4). Folie innen ist nicht zulässig
  (Wandstufe, Wanddruckbohrungen).
- **Sichtlinie:** Vor dem Fenster muss ein Zylinder Ø84 von 140 mm
  Länge frei sein (Prüfskript 8.1). Die Rollenleiste -Y (Stufe 1)
  verdeckt den unteren Rand; sie wird für Stufe 6 abgeschraubt.

### 6.4 Sicherheit (ergänzt SICHERHEIT.md, Abschnitt 9)

1. **Brandmelder:** Optische Rauchmelder und Brandmeldeanlagen sprechen
   auf Nebel an. Nur in Räumen ohne Aufschaltung auf eine
   Brandmeldeanlage, oder nach Absprache mit dem Betreiber. Melder
   **nicht** abkleben oder abschalten.
2. **Lüftung:** Kurze Läufe (≤ 2 min Nebel), danach Fenster auf. Der
   Ventilator bläst den Nebel in den Raum, und er kommt über den
   Einlauf zurück.
3. **Personen:** Asthmatiker und Allergiker nicht im Raum. Glykolnebel
   reizt in hoher Konzentration Augen und Atemwege.
4. **Heiße Teile:** Die Düse der Nebelmaschine wird heiß (über 200 °C).
   Abstand zu PETG-Teilen ≥ 0,5 m, die Pufferbox kühlt den Nebel.
5. **Elektrik:** Nebelmaschine (230 V) nur an einer Steckdose mit
   FI-Schutzschalter, Kabel fern vom Fanggitter. Pumpe und LED mit
   12 V aus einem CE-Steckernetzteil.
6. **UV:** Wenn fluoreszierende Fäden mit UV-Licht angeregt werden: nur
   UV-A ≥ 385 nm mit kleiner Leistung (≤ 3 W), nicht in die Lampe
   sehen.
7. **Ansaugen:** Sonde mit Madenschraube und Kragen gesichert, Rohr
   geknickt; sie kann nicht in den Ventilator gezogen werden. Vor dem
   Lauf von Hand an der Sonde ziehen (≥ 5 N, hält).
8. **Rauchbetrieb ≤ 10 m/s**, Drehzahl in der Oberfläche begrenzen.
9. Vor Kraftmessungen **Kamerabrücke und Leuchtenhalter abnehmen**
   (Leuchtenhalter sitzen am Kanal, nicht an der Waage; trotzdem
   Wärme und Kabel vom Kanal fern).

### 6.5 Einfluss auf die Waage und Reinigung des Kanals

- Das Waagengehäuse saugt durch das Labyrinth etwas Luft in den Kanal.
  Dabei zieht es Raumluft über den Entlastungsschlauch nach, also im
  Nebelbetrieb auch Nebel. Deshalb gelten kurze Läufe und danach 5 min
  Spülen mit klarer Luft (Ventilator an, Fenster des Raums offen).
- Glykol schlägt sich als dünner Film nieder. **Reinigung:** PMMA-Scheiben
  nur mit Wasser und etwas Spülmittel, weichem Tuch. **Kein Alkohol,
  kein Glasreiniger mit Alkohol** (PMMA reißt). Profil und Kanal innen
  feucht auswischen, trocknen lassen.
- **Druckbohrungen:** Vor dem Ausblasen der Bohrungen die Schläuche von
  den Sensoren abziehen (der Sensor verträgt keinen Blasdruck).
- **Siebe und Fanggitter:** Sichtprüfung; Verschmutzung zeigt sich als
  höherer Druckverlust (K6-5).
- **Nach jeder Sichtbarmachung:** Nullpunkt und Drift wie K1-3 und
  zwei Bezugspunkte der Stufe 4 (α = 0 und 4 Grad) wiederholen (K6-4).

### 6.6 Teile und Einkaufsliste Stufe 6

132 Rauchsondenführung, 133 Tuftlehre, 134 Kamerabrücke, 135
Leuchtenhalter x 2, ein zweites 108 in schwarzem PLA.
Druckplatte (vorgeschlagen): 114 (132, 133, 134, 135 x 2, 108
schwarz; Schicht 0,12 wegen 108 und 133).

| Pos | Teil | Preis EUR |
|---|---|---|
| 32 | Kamera (USB-Webcam) oder Telefon | 40 (oder 0) |
| 39 | Nebelmaschine 400 W mit CE-Zeichen | 40 |
| 40 | Nebelfluid Wasser-Glykol, 1 l | 10 |
| 41 | Membranpumpe 12 V, 0,3 bis 1 l/min, mit Drossel | 14 |
| 42 | Pufferbox 10 l, Silikonschlauch 4 x 6, 2 m | 10 |
| 43 | Messingrohr Ø2 x 0,25, O-Ring 1 x 1, Madenschraube M3 mit Nylonspitze, Blindstift Ø2 | 8 |
| 44 | LED-Streifen 12 V neutralweiß, 2 x 12 cm, mit Netzteil | 15 |
| 45 | Kugelkopf mit 1/4"-Schraube, Telefonklemme | 12 |
| 46 | Glanzgarn fluoreszierend und weiß, Sekundenkleber | 6 |
| 28 | PLA schwarz (Anteil) | 5 |
| | **Summe Stufe 6** | **≈ 160** |

### 6.7 Prüfanleitung

**P6-1 Tufts:** Polare des Tuft-Profils (Re 7·10⁴, -4 bis +16 Grad)
gegen die saubere Polare aus Stufe 4, Video je Winkel 10 s.
**P6-2 Rauch:** 5 m/s, α = 0, 8, 14 Grad; Video 10 s je Winkel.
**P6-3 Bildqualität:** Belichtungszeit ≤ 1/250 s, ≥ 30 Bilder/s, Fäden
im Bild scharf (Faden 0,15 mm auf ≥ 1 Pixel Breite bei 150 mm
Abstand).
**P6-4 Nach dem Rauch:** Spülen, reinigen, dann K1-3 und zwei
Bezugspunkte aus Stufe 4.
**P6-5 Siebe:** Staudruckfaktor k (K3-6) vor und nach einem Rauchtag.

### 6.8 Abnahme Stufe 6

| Nr | Kriterium | Grenze |
|---|---|---|
| K6-1 | Tuft-Profil gegen sauberes Profil, α ≤ 6 Grad | \|Δc_l\| ≤ 0,03; der Abrisswinkel ist anzugeben (keine Grenze, er ist das Ergebnis) |
| K6-2 | Rauchfaden bei 5 m/s, α = 0 | als zusammenhängende Linie ≥ 2 c hinter der Hinterkante sichtbar, Breite an der Nase ≤ 3 mm |
| K6-3 | Sonde gesichert | hält ≥ 5 N Zug, Blindstift bündig (Stufe ≤ 0,05 mm) |
| K6-4 | Waage nach dem Rauch | Nullpunkt wie K1-3; Bezugspunkte c_l auf 1 %, c_d auf 3 % wie in Stufe 4 |
| K6-5 | Siebe nach dem Rauch | Faktor k ändert sich ≤ 0,5 % |
| K6-6 | Rauch im Raum | Raum nach 10 min Lüften ohne sichtbaren Nebel; kein Melder ausgelöst |

### 6.9 Bei Nichterfüllen

K6-1: weniger Fäden (nur Reihen 0,5 und 0,7), kürzer (6 mm),
dünneres Garn; Klebestellen kleiner. K6-2: Pumpe drosseln oder
erhöhen bis isokinetisch, Pufferbox länger ruhen lassen (zu heißer
Nebel steigt), Geschwindigkeit senken; Sondenspitze genau in
Strömungsrichtung biegen. K6-3: O-Ring tauschen, Madenschraube
nachziehen. K6-4/K6-5: gründlicher reinigen, Siebe ausbauen und mit
Wasser spülen; wiederholt es sich, Rauch nur noch mit abgenommenem
Waagengehäuse-Entlastungsschlauch und verschlossenem Labyrinth
(Klebeband), also ohne Waage. K6-6: kürzere Stöße, kleinere
Fluidmenge, anderer Raum.

---

## 7. Gesamtkosten (Schätzung)

| Stufe | EUR |
|---|---|
| 1 | ≈ 346 |
| 2 | ≈ 92 |
| 3 | ≈ 237 |
| 4 | 0 (in 1 enthalten) |
| 5 | 0 (in 2 und 3 enthalten) |
| 6 | ≈ 160 |
| **Summe** | **≈ 835**, ±30 % |

Gegenüber der Stückliste vor Rev. 3 kommen die Kalibriermittel
(Gewichtssatz, Feinwaage, Messuhr, Lager 683, Laser) und die
Sichtbarmachung hinzu. Die Stückliste (`stueckliste.csv`) ist
nachgeführt.

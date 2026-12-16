<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Messeinrichtung für den Windkanal: Konzept und Nachweise

Stand: Etappe M0 mit Nachtrag vom 9.12.2026. Dieses Dokument enthält die
Größenabschätzungen, die Varianten mit Kosten, eine Empfehlung und die
getroffenen Entscheidungen (Abschnitt 15).

**Nachtrag vom 9.12.2026:** Die Fragen aus Abschnitt 15 sind beantwortet,
die Antworten stehen dort. Dazu kamen vier Prüfaufträge, die hier
eingearbeitet sind:

| | Thema | wo |
|---|---|---|
| A1 | Die Wellendurchführung durch die Decke ist nicht gedichtet. Waagengehäuse rechnen. | neu 3.8 |
| A2 | Weg der Waage gegen den Endscheibenspalt, Anschläge, Berührungserkennung | neu 4.4 |
| A3 | Messbereich des Nachlaufsensors (das Verhältnisverfahren sprengt ±500 Pa) | 5, 6 |
| A4 | Maßstabsversuch bei Re 3,4·10⁴ ist in einem ungünstigen Bereich | 3.3 |

**Nachtrag M1 vom 9.12.2026:** Die Mechanik ist konstruiert
(`scripts/`, 27 Teile, Prüfskript ohne Fehler). Beim Konstruieren sind
sieben Festlegungen dieses Konzepts gefallen oder korrigiert worden,
zwei davon waren schlicht falsch. Die Liste steht in **Abschnitt 16**,
die Montage und der Druck in `Montage.md`. Die betroffenen Stellen
unten sind nachgezogen und mit "M1" gekennzeichnet.

Dazu zwei kleinere Punkte: der Austrittsdiffusor wird jetzt mit einem
Rückgewinnungsgrad gerechnet (3.1), und die Formulierung zur laminaren
Ablöseblase ist richtiggestellt (3.3). **Als Rechenbezug gilt seit dem
Nachtrag v = 30,1 m/s und q = 542 Pa** (Variante B mit
Rückgewinnungsgrad 0,70) statt der früheren 30,9 m/s und 571 Pa; alle
Zahlen im Dokument sind darauf umgestellt.

> **Rev. 2 (10.12.), Fanggitter als Zwischenteil.** Seit das Fanggitter
> am Austritt der Messstrecke sitzt und nicht mehr am Diffusoraustritt
> (3.7a), ist der wirkliche Betriebspunkt **v = 28,6 m/s und
> q = 492 Pa**. Die Zahlen in 3.2 bis 11 sind weiter mit 30,1 m/s und
> 542 Pa gerechnet und bleiben so stehen: sie sind damit der
> **Auslegungsfall**, der 9 % über dem wirklichen Betrieb liegt, und
> alles, was damit bemessen wurde (Zellen, Drucksensor, Anschläge,
> Steifigkeiten), ist auf der sicheren Seite. Die laufenden Zahlen
> stehen in `out/konzept.json`; wo die 9 % eine Entscheidung ändern,
> steht es ausdrücklich dort (3.1 Punkt 1, 3.7a, Nachtrag N1).

Alle Zahlen in diesem Dokument kommen aus
`messeinrichtung/scripts/konzept_rechnung.py` (Aufruf
`python messeinrichtung/scripts/konzept_rechnung.py`, Ergebnis zusätzlich
als `messeinrichtung/out/konzept.json`). Die Ventilatorkennlinie wird aus
`web/assets/simulation.json` des Ventilatorprojekts gelesen, nicht
nachgebildet. Annahmen sind mit **ANNAHME** markiert und in Abschnitt 13
durchnummeriert; was gemessen oder geprüft werden muss, steht in
Abschnitt 14.

---

## 1. Auftrag, Abgrenzung, Arbeitsweise

**Zu bauen:** Messstrecke 100 x 100 mm mit Profilaufnahme, motorischem
Winkelantrieb, Kraftwaage, Widerstandsmessung, Geschwindigkeits- und
Umgebungsmessung, Fangsicherung, Kalibriervorrichtung, Messknoten
(ESP32), Messrechner mit Ablaufsteuerung und Weboberfläche.

**Auch zu bauen, aber erst in Etappe M5** (Entscheidung zu Frage 4):
Einlauf (Glocke, Gleichrichter, Siebe, Düse) und Diffusor. Dieses
Konzept legt die Schnittstelle zur Messstrecke und ein
Druckverlustbudget fest (Abschnitt 3.1, `Schnittstellen.md`). Vorgezogen
werden müssen die **Düsenkontur und die Lage der Druckbohrungen**, weil
die Geschwindigkeitsmessung daran hängt (Abschnitt 6): sie werden in M1
mitgezeichnet, der Rest des Einlaufs folgt in M5.

**Nicht zu ändern:** Ventilator und Firmware. Ein Änderungswunsch
(Austrittsdiffusor) steht in `messeinrichtung/docs/Schnittstellen.md`.

**Arbeitsweise** wie im Ventilatorprojekt: zentrale Parameterdatei
(`messeinrichtung/params/`), ein CadQuery-Skript je Bauteil, STEP/STL,
Prüfskript, Berechnungsdokumentation, ANNAHME-Markierung mit Begründung.

---

## 2. Woran die Messeinrichtung gemessen wird

Der Kern des Projekts ist ein Optimierer, der Profile **vergleicht**.
Deshalb sind zwei Genauigkeiten zu unterscheiden, und sie sind
unterschiedlich schwer zu erreichen:

| | Bedeutung | wer braucht das | Treiber |
|---|---|---|---|
| **Wiederholbarkeit** | Streuung zwischen zwei Messungen desselben Zustands bzw. zwischen zwei ähnlichen Profilen | der Optimierer: nur so erkennt er, ob Profil B besser als Profil A ist | Rauschen, Nullpunktdrift, Winkelwiederholbarkeit |
| **Absolutgenauigkeit** | Abweichung von den wahren Beiwerten | der Bericht, der Vergleich mit XFOIL, die Glaubwürdigkeit | Kalibrierung, Staudruck, Wandkorrekturen, Übersprechen der Waage |

Kalibrierfaktoren, Sensorkennlinien und Wandkorrekturen wirken auf **alle**
Profile gleich und fallen aus dem Vergleich weitgehend heraus. Deshalb
muss die Wiederholbarkeit sehr gut sein, die Absolutgenauigkeit nur gut.
Abgeleitete Zielwerte (eigene Festlegung, Begründung in 3.4 und 4):

| Größe | Wiederholbarkeit (Ziel) | Absolutgenauigkeit (Ziel) |
|---|---|---|
| c_l | 0,5 % | 2 % |
| c_d | 1,5 % | 5 % |
| c_m | 2 % | 8 % |
| Anstellwinkel | 0,05 Grad | 0,15 Grad |
| Geschwindigkeit | 0,2 % | 1 % |

---

## 3. Größenabschätzungen

### 3.1 Druckbilanz des Kanals und erreichbare Geschwindigkeit

**Das Entscheidende zuerst.** Der Ventilator liefert
Δp_t,Vent = 250 Pa bei Q = 0,30 m³/s, gemessen vom Kupplungsflansch bis
zum Auslass (Auslegungsbericht 8.1). Die Anlage, die er bedienen muss,
besteht damit aus

> Druckbedarf = alle Totaldruckverluste **vor** dem Ventilator
> + kinetische Energie am **Austritt** (die Austrittsenergie gehört zur
> Anlage, Auslegungsbericht 8.2).

Die Austrittsenergie am Auslass Ø150 ist bei 0,30 m³/s allein
**173 Pa**, also 69 % der Vorgabe. Für den ganzen Windkanal blieben nach
der Vorgabe nur **77 Pa**. Das ist zu wenig: Messstreckenreibung,
Diffusor und Siebe kosten zusammen rund 120 Pa (Tabelle unten). Die
Kontrollrechnung der Anlagenkennlinie "ohne Kanal" aus
Auslegungsbericht 19 (212 Pa bei φ = 1,051) wird mit dieser Zählweise
auf 1 Pa genau reproduziert, die Zählweise ist also richtig verstanden.

Weil die Ventilatorkennlinie steil ist (250 Pa bei φ = 1,0, aber 318 Pa
bei φ = 0,90), kostet der Mehrbedarf wenig Volumenstrom. Betriebspunkt
als Schnittpunkt von Anlagen- und Ventilatorkennlinie bei 5500 1/min:

| Variante | Kontraktion | Siebe | Diffusor 2θ | Austrittsdiffusor | Druckbedarf | φ | **v Messstrecke** | q | Baulänge |
|---|---|---|---|---|---|---|---|---|---|
| **A** kompakt, Ventilator unverändert | 6,25 (250 x 250) | 2 | 9 Grad | nein | 315 Pa | 0,904 | **27,1 m/s** | 441 Pa | 1443 mm |
| **B** empfohlen: A + Austrittsdiffusor | 6,25 | 2 | 9 Grad | Ø220, 333 mm | 283 Pa | 0,954 | **28,6 m/s** | 492 Pa | 1776 mm |
| **C** kurz und sparsam | 4,0 (200 x 200) | 1 | 14 Grad | nein | 325 Pa | 0,888 | **26,6 m/s** | 426 Pa | 1225 mm |
| **D** hohe Strömungsgüte | 9,0 (300 x 300) | 3 | 9 Grad | Ø220, 333 mm | 278 Pa | 0,961 | **28,8 m/s** | 499 Pa | 1878 mm |

(Stand Rev. 2: Fanggitter am Austritt der Messstrecke, 75 Pa statt
19 Pa, und 20 mm mehr Baulänge. Vor Rev. 2 standen hier 28,3 / 30,1 /
27,8 / 30,3 m/s.)

B und D sind mit **Rückgewinnungsgrad 0,70** des Austrittsdiffusors
gerechnet (Punkt 6 unten, **ANNAHME 30**), nicht mit dem idealen Wert.

Druckbilanz im Einzelnen, Variante A (Pa am Betriebspunkt):

| Posten | Modell, Quelle | Δp | Anteil |
|---|---|---|---|
| Einlaufglocke | ζ = 0,05 auf den Kammerstaudruck (**ANNAHME 1**) | 0,6 | 0,2 % |
| Wabengleichrichter | ζ = 0,30 (**ANNAHME 2**, Barlow/Rae/Pope Kap. 3) | 3,7 | 1,3 % |
| 2 Siebe, offener Anteil f = 0,60 | ζ = 1,3(1-f) + ((1-f)/f)² = 0,96 je Sieb (Idelchik) | 23,8 | 8,2 % |
| Düse, Reibung | ζ = 0,03 auf den Messstreckenstaudruck (**ANNAHME 3**) | 14,5 | 5,0 % |
| Messstrecke, Reibung | λ·L/d_h·q, λ = 0,018 (**ANNAHME 4**), L = 280 mm | 24,3 | 8,4 % |
| Profil, c = 40 mm, c_d = 0,02 | c_d·q·c·b/A | 3,9 | 1,3 % |
| Nachlauftraverse, verkleidet | c_D = 0,25 auf 2 x 3 x 100 mm (**ANNAHME 5**) | 6,6 | 2,1 % |
| **Fanggitter 100 x 100, f = 0,894** | ζ = 1,3(1-f) + ((1-f)/f)² = 0,152 (Idelchik), **voller Messstreckenstaudruck** | **67,0** | **21,2 %** |
| Diffusor 100 x 100 auf Ø150, AR 1,77 | K_Reibung + K_Expansion + K_Übergang (Idelchik, **ANNAHME 6**) | 35,8 | 11,4 % |
| **Austrittsenergie Ø150** | ½ρv² | **141,2** | **44,8 %** |
| **Summe** | | **315** | |

Die Zahlen sind Variante A bei 5500 1/min, Stand Rev. 2 (Fanggitter in
der Messstrecke). Vor Rev. 2 stand das Gitter am Diffusoraustritt und
kostete dort 17,2 Pa statt 67 Pa; die Summe war 289 Pa und v = 28,3
statt 27,1 m/s. Der Posten ist damit von 6 % auf 21 % des Druckbedarfs
gewachsen und nach der Austrittsenergie der zweitgrößte.

**Daraus folgt:**

1. **Das Ziel 30 m/s ist nicht erreichbar, seit das Fanggitter in der
   Messstrecke sitzt: 27,1 m/s ohne und 28,6 m/s mit Austrittsdiffusor
   am Ventilator** (vor Rev. 2: 28,3 und 30,1 m/s). Der Zielbereich
   endet damit bei 28,6 m/s statt 30; nach unten reicht er durch
   Gasrücknahme bis etwa 12 m/s (darunter wird der Staudruck für die
   Waage zu klein). Das ist der Preis der Vorgabe, dass das Gitter in
   beiden Betriebsarten schützen soll (3.7a); es ist eine Vorgabe und
   keine Rechenungenauigkeit, und sie ist mit 1,5 m/s bezahlt. Was zu
   entscheiden ist: Arbeits-Reynoldszahl auf 7,0·10⁴ senken
   (empfohlen) oder 6000 1/min am Ventilator erlauben
   (Änderungswunsch A5).
2. **Mehr als die Hälfte der Ventilatorarbeit geht als
   Austrittsenergie verloren.** Ein kurzer gedruckter Austrittsdiffusor
   Ø150 auf Ø220 hinter dem bestehenden Schutzgitter senkt den
   Austrittsterm von 154 auf 78 Pa (bei Rückgewinnungsgrad 0,70),
   bringt 1,8 m/s mehr **und senkt** die Leistungsaufnahme von 160 auf
   150 W (P_DC, aus dem Kennfeld und der Wirkungsgradkette des
   Ventilatorprojekts an den jeweiligen Betriebspunkten; die Rechnung
   gibt im Nennpunkt die veröffentlichten 121,6 W Wellenleistung
   zurück). Er
   ist das billigste Bauteil mit der größten Wirkung im ganzen Projekt.
   Er steht als Änderungswunsch in `Schnittstellen.md` und greift in den
   Ventilator nicht ein (eigene Füße, weiche Manschette).
3. **Das Ergebnis ist robust.** Werden alle Verlustbeiwerte (außer der
   Austrittsenergie, die keine Annahme ist) mit 0,7 bzw. 1,5
   multipliziert, ändert sich die Geschwindigkeit nur um
   +0,4/-0,4 m/s (Variante A: 28,7 / 28,3 / 27,9 m/s). Grund: die
   steile Ventilatorkennlinie und der dominierende, exakt berechenbare
   Austrittsterm. Die Auslegung hängt also nicht an den unsicheren
   Verlustbeiwerten.
4. **Eine höhere Kontraktion kostet keinen Druck**, nur Platz: Variante
   D mit Kontraktion 9 und drei Sieben ist sogar 0,2 m/s schneller als
   B, weil die Siebe bei kleinerer Kammergeschwindigkeit weniger
   kosten. Sie ist 102 mm länger und braucht eine
   Beruhigungskammer 300 x 300 mm.
5. **Ein abgerissenes Profil bremst den Kanal spürbar:** mit c_d = 0,30
   (voller Strömungsabriss) sinkt die Geschwindigkeit von 30,1 auf
   28,7 m/s. Die Geschwindigkeit muss deshalb während der Polare
   **geregelt** werden (Abschnitt 10.2), sonst wandert die Reynoldszahl
   über den Anstellwinkel. **Das begrenzt die Arbeits-Reynoldszahl:**
   bei c = 40 mm sind über die ganze Polare nur
   Re ≤ 7,5·10⁴ haltbar (28,7 m/s im Abriss), nicht die
   gewünschten 8·10⁴ (siehe Antwort zu Frage 9 in Abschnitt 15).
6. **Der Öffnungswinkel des Austrittsdiffusors ist unkritisch, sein
   Rückgewinnungsgrad nicht.** Hinter dem Ventilator liegt der
   Nabennachlauf, die Strömung kann einseitig ablösen; dann gewinnt der
   Diffusor nichts. Gerechnet mit einem Rückgewinnungsgrad η (Anteil der
   theoretisch möglichen Rückgewinnung, der wirklich ankommt; der
   Idelchik-Verlustbeiwert steckt zusätzlich darin):

   | 2θ | Länge | η = 1,0 | η = 0,7 | η = 0,4 | η = 0 |
   |---|---|---|---|---|---|
   | 16 Grad | 249 mm | 29,3 m/s | 28,5 m/s | 27,6 m/s | 26,6 m/s |
   | 12 Grad | 333 mm | 29,5 m/s | **28,6 m/s** | 27,8 m/s | 26,8 m/s |
   | kein Diffusor | 0 mm | | 27,1 m/s | | |

   Der Unterschied zwischen 12 und 16 Grad ist mit 0,2 m/s belanglos,
   der zwischen η = 1,0 und η = 0 beträgt 3,1 m/s. Entscheidend ist
   also nicht der Winkel in der Rechnung, sondern dass die Strömung
   anliegt. Deshalb: **2θ = 12 Grad** (333 mm, Ablösegrenze für
   Kegeldiffusoren liegt bei gleichförmigem Eintritt um 2θ ≈ 14 Grad),
   dazu ein **gerades Zwischenstück Ø150, 60 mm** zwischen Schutzgitter
   und Aufweitung, damit der Nabennachlauf etwas ausmischt. Gerechnet
   wird mit η = 0,70 (**ANNAHME 30**); gemessen wird es bei der
   Inbetriebnahme, indem die Geschwindigkeit mit und ohne
   Austrittsdiffusor aufgenommen wird (Messliste 13). Wird η < 0,4
   gemessen, ist der Diffusor Filamentverschwendung und fliegt wieder
   raus; bei η > 0,7 lohnt sich zusätzlich ein Nabenkegel am Ventilator
   (Hinweis H5 in `Schnittstellen.md`).

**Budgetvorgabe an Einlauf und Diffusor** (für die Konstruktion des Kanals oder
eine spätere Etappe, bezogen auf den Messstreckenstaudruck q):

| Bauteil | zulässiger Verlustbeiwert | entspricht bei q = 481 Pa |
|---|---|---|
| Einlauf gesamt (Glocke, Wabe, Siebe, Düse) | ζ ≤ 0,10 | 48 Pa |
| Diffusor 100 x 100 auf Ø150 | ζ ≤ 0,09 | 43 Pa |

(Das Budget gilt weiter, auch wenn Einlauf und Diffusor jetzt in M5
selbst gebaut werden: es ist die Bedingung dafür, dass die
Geschwindigkeit in der Tabelle oben herauskommt.)

Für den Diffusor heißt das: äquivalenter Öffnungswinkel 2θ ≤ 10 Grad,
also Länge ≥ 212 mm (äquivalenter Eintrittsdurchmesser 112,8 mm,
Austritt 150 mm), weicher Übergang von eckig auf rund, keine Stufe am
Eintritt.

### 3.2 Kräfte, Momente, Reynoldszahl

Bei v = 30,1 m/s (Variante B, q = 542 Pa), Spannweite b = 100 mm,
c_l = 1,0, c_d = 0,020, c_m = -0,10:

| c [mm] | c/h | Re | Auftrieb | Widerstand | Nickmoment |
|---|---|---|---|---|---|
| 25 | 0,25 | 49 600 | 1,36 N | 27,1 mN | 3,39 mN·m |
| 30 | 0,30 | 59 500 | 1,63 N | 32,5 mN | 4,88 mN·m |
| 40 | 0,40 | 79 300 | 2,17 N | 43,4 mN | 8,67 mN·m |
| 50 | 0,50 | 99 100 | 2,71 N | 54,2 mN | 13,55 mN·m |
| 60 | 0,60 | 119 000 | 3,25 N | 65,0 mN | 19,51 mN·m |

(Re und Kräfte skalieren mit v bzw. v²; bei 20 m/s sind es 42 % der
Kräfte und 65 % der Reynoldszahl.)

**Die Vorgabe im Auftrag ist bestätigt:** Auftrieb einige Newton,
Widerstand einige hundertstel Newton. Das Verhältnis ist 1:50 bis 1:100
auf **derselben** Mechanik. Das ist die Kernschwierigkeit der
Kraftmessung und der Grund für Abschnitt 5.

### 3.3 Wandkorrekturen und die Frage der Profiltiefe

Gerechnet nach Allen/Vincenti in der Form, die Barlow, Rae und Pope,
*Low-Speed Wind Tunnel Testing*, 3. Auflage, Abschnitt 10.4 angeben
(geschlossene Messstrecke, 2D, Modell über die ganze Breite):

- σ = (π²/48)(c/h)²
- Festkörperversperrung ε_sb = Λ·σ, Λ = Formfaktor der Dickenverteilung,
  hier **ANNAHME 7**: Λ = 0,40 für t/c ≈ 0,12
- Nachlaufversperrung ε_wb = (c/2h)·c_d,u
- Geschwindigkeit v = v_u(1+ε), Staudruck q = q_u(1+2ε), ε = ε_sb + ε_wb
- Stromlinienkrümmung Δα = (57,3·σ/2π)(c_l,u + 4·c_m,u) in Grad
- c_l = c_l,u(1 - σ - 2ε), c_d = c_d,u(1 - 3ε_sb - 2ε_wb),
  c_m = c_m,u(1 - 2ε) + σ·c_l,u/4

| c [mm] | c/h | σ | ε_sb | ε_wb | Δq | Δc_l | Δc_d | Δα | projizierte Versperrung bei α = 20 Grad |
|---|---|---|---|---|---|---|---|---|---|
| 25 | 0,25 | 0,0129 | 0,0051 | 0,0025 | +1,5 % | -2,8 % | -2,0 % | 0,07 Grad | 11,4 % |
| 30 | 0,30 | 0,0185 | 0,0074 | 0,0030 | +2,1 % | -3,9 % | -2,8 % | 0,10 Grad | 13,6 % |
| 40 | 0,40 | 0,0329 | 0,0132 | 0,0040 | +3,4 % | -6,7 % | -4,8 % | 0,18 Grad | 18,2 % |
| 50 | 0,50 | 0,0514 | 0,0206 | 0,0050 | +5,1 % | -10,3 % | -7,2 % | 0,28 Grad | 22,7 % |
| 60 | 0,60 | 0,0740 | 0,0296 | 0,0060 | +7,1 % | -14,5 % | -10,1 % | 0,41 Grad | 27,3 % |

Im Strömungsabriss (c_l = 1,3, c_d = 0,30) wachsen die Korrekturen stark:

| c [mm] | ε | Δq | Δc_l | Δc_d |
|---|---|---|---|---|
| 30 | 0,052 | +10,5 % | -12,3 % | -11,2 % |
| 50 | 0,096 | +19,1 % | -24,3 % | -21,2 % |

**Ehrliche Bewertung von c = 50 mm (c/h = 0,5):**

- Die Korrektur auf c_l ist mit 10 % **größer als jeder andere
  Fehlerbeitrag im ganzen Messaufbau**. Sie ist dann nicht mehr eine
  kleine Korrektur, sondern ein Modell, das das Ergebnis mitbestimmt.
- Die Theorie ist eine Linearisierung in (c/h)². Üblich ist
  c/h ≤ 0,25 bis 0,35; bei 0,5 liegt man am Rand ihres Gültigkeits-
  bereichs, und es gibt keine Möglichkeit, das mit unseren Mitteln
  nachzuweisen (keine CFD, kein zweiter Kanal).
- Die Stromlinienkrümmung (0,28 Grad) ist dagegen harmlos.
- Die **projizierte** Versperrung bei α = 20 Grad ist 22,7 %. Das steckt
  in der Theorie überhaupt nicht (sie rechnet mit der Dickenverteilung
  bei α = 0). Bei einem Fünftel verengtem Querschnitt ist der
  Anstellwinkelbereich bis +20 Grad mit c = 50 mm quantitativ nicht mehr
  auswertbar.
- Dafür spricht: Re = 9,9·10⁴, also die höchste erreichbare
  Reynoldszahl, und Kräfte, die doppelt so groß sind wie bei
  c = 25 mm.

**Zur Reynoldszahl ehrlich (berichtigt im Nachtrag):** Es gibt in diesem
Bereich keine Grenze, oberhalb derer die laminare Ablöseblase
verschwindet. Bei Re = 8·10⁴ bestimmt sie das Profilverhalten weiterhin
maßgeblich; die UIUC-Messungen am SD7003 zeigen den
widerstandsbestimmenden Einfluss der Blase bis etwa Re = 2·10⁵, und erst
darüber wird die Polare glatt. Von 6·10⁴ auf 8·10⁴ zu gehen verschiebt
die Lage also nur in die richtige Richtung, es verlässt den Bereich
nicht. Daraus folgen drei Dinge, die im Bericht stehen müssen:

1. Die Ergebnisse gelten **für diese Reynoldszahl** und lassen sich
   nicht auf den Verkehrsflugzeugflügel (Re ≈ 2·10⁷) übertragen. Genau
   das ist beim superkritischen Startprofil der Lerneffekt (10.7).
2. Polaren können **hysteretisch** sein. Deshalb wird jede Polare als
   Hin- und Rückweg gefahren (α aufwärts und abwärts) und beide Zweige
   werden gespeichert. Die Hysterese ist Messergebnis, nicht Rauschen
   (10.4, 10.5).
3. Die Oberflächenrauheit des Drucks ist bei diesen Reynoldszahlen eine
   **wirksame Größe**, nicht ein Schönheitsfehler. Sie muss für alle
   verglichenen Profile gleich sein: gleiche Schichthöhe, gleiche
   Druckrichtung, gleiches Material, keine Nachbearbeitung an einem und
   nicht am anderen.

**Empfehlung, inzwischen entschieden: c = 40 mm** (Frage 1, Abschnitt
15). Re = 7,9·10⁴, Auftrieb 2,2 N (bequem messbar), Korrektur auf c_l
6,7 % (vertretbar), projizierte Versperrung bei 20 Grad 18 %. Die
Profiltiefe bleibt ein Parameter in der Parameterdatei; der
Profilhalter nimmt 20 bis 50 mm ohne Umbau auf.

**Überprüfung der Wandkorrektur (Nachtrag A4).** Der zuerst
vorgeschlagene Versuch (40 mm gegen 20 mm bei Re = 3,4·10⁴) war
schlecht gewählt: er liegt mitten im hysteretischen Bereich, und beim
20-mm-Profil sind Hinterkantendicke (0,6 mm = 3 % der Tiefe) und
relative Rauheit doppelt so groß wie beim 40-mm-Profil. Ein Unterschied
wäre dann nicht der Wandkorrektur zuzuordnen. Jetzt sind zwei Versuche
vorgesehen, der erste ist der eigentliche Nachweis:

**Versuch 1, gleiches Modell, engere Messstrecke.** In die beiden
Seitenwände werden je 12,5 mm dicke gedruckte Einlegeschalen gesetzt,
die den Abstand der Wände von 100 auf 75 mm verringern. Die Spannweite
ist davon nicht betroffen (sie liegt zwischen Boden und Decke, weil die
Modellachse senkrecht steht, 4.1), also wird **dasselbe physische
Modell** vermessen: gleiche Rauheit, gleiche Hinterkante, gleiche
Profiltiefe, gleiche Reynoldszahl. Die einzige veränderte Größe ist c/h.

| Zustand | c/h | σ | Δc_l | Δc_d | Δα | v für Re 6·10⁴ | Q |
|---|---|---|---|---|---|---|---|
| normal | 0,400 | 0,0329 | -6,7 % | -4,7 % | 0,18 Grad | 22,7 m/s | 0,227 m³/s |
| Schalen | 0,533 | 0,0585 | -11,6 % | -8,1 % | 0,32 Grad | 22,7 m/s | 0,171 m³/s |

Die Korrektur unterscheidet sich um **4,9 Prozentpunkte** im Auftrieb.
Die Wiederholbarkeit ist 1,0 % (4.2), der Unterschied also mit etwa
fünffachem Abstand nachweisbar. Stimmen die **korrigierten** Polaren
überein, ist die Korrekturrechnung bis c/h = 0,53 belegt und für unsere
0,40 erst recht. Stimmen sie nicht, ist die Abweichung die ehrliche
Unsicherheit der Korrektur und gehört in den Bericht. Kosten: zwei
Druckteile, etwa 200 g Filament. Einschränkung: mit Schalen ist das
Sichtfenster verdeckt, und die Wandgrenzschichten sind andere; der
Versuch läuft deshalb einmal bei der Inbetriebnahme und nicht im
Messbetrieb.

**Versuch 2, zwei Profiltiefen bei gleicher Reynoldszahl.** Wie
vorgeschlagen 40 mm gegen 30 mm bei Re = 6·10⁴ (22,7 m/s und
30,3 m/s), nicht 20 mm und nicht bei 3,4·10⁴:

| c | Δc_l-Korrektur | Hinterkante nach Hoerner | relative Rauheit k/c |
|---|---|---|---|
| 40 mm | -6,7 % | Δc_d = 0,0021 (10 % von c_d) | 0,0030 |
| 30 mm | -3,9 % | Δc_d = 0,0028 (14 % von c_d) | 0,0040 |

Der Unterschied der Auftriebskorrektur ist 2,8 Prozentpunkte, die
Störgröße Hinterkante wirkt nur auf den Widerstand und beträgt dort
3 % von c_d; sie wird mit der Hoerner-Formel herausgerechnet
(**ANNAHME 19**). Dieser Versuch prüft nicht nur die Wandkorrektur,
sondern auch, ob zwei verschieden große Drucke desselben Profils
überhaupt dasselbe Ergebnis liefern. Das ist für den Optimierer eine
eigene, wichtige Information.

**Versuch 3 als Kontrolle, kostet nur Messzeit:** dasselbe 40-mm-Profil
bei Re = 6·10⁴ und bei Re = 7,9·10⁴. Damit ist die
Reynoldszahl-Empfindlichkeit gemessen, und man kann beurteilen, ob der
Unterschied aus Versuch 2 nicht doch von der Reynoldszahl kommt.

### 3.4 Nachlauf: wie groß ist der Impulsverlust wirklich

Widerstandsmessung nach Jones (Impulsverlust im Nachlauf, wiedergegeben
bei Barlow/Rae/Pope Abschnitt 4.?/10.? und in Schlichting,
*Grenzschicht-Theorie*):

c_d = (2/c) ∫ √η · (1 - √η) dy,  η = (p_t,Nachlauf - p_s) / q

Größenordnung eine Profiltiefe hinter der Hinterkante, c_d = 0,02:

| c [mm] | Impulsverlustdicke θ = c_d·c/2 | Nachlaufbreite (**ANNAHME 8**: 0,15 c) | maximales Totaldruckdefizit |
|---|---|---|---|
| 30 | 0,30 mm | 4,5 mm | 145 Pa (27 % von q) |
| 40 | 0,40 mm | 6,0 mm | 145 Pa |
| 50 | 0,50 mm | 7,5 mm | 145 Pa |

**Das ist eine bequem messbare Größe.** 145 Pa Defizit misst ein
Sensor mit 500 Pa Messbereich gut. Entscheidend ist aber, **gegen
welchen Druck** gemessen wird: das Verhältnisverfahren braucht auch den
freien Staudruck (542 Pa) und sprengt damit den Messbereich. Die
Auflösung dieses Widerspruchs steht in Abschnitt 5 (Nachtrag A3). Der
Nachlauf ist mit 5 bis 8 mm außerdem schmal: die Messpunkte müssen 0,3
bis 0,5 mm auseinander liegen, sonst wird das Integral falsch. Das ist
der Grund, warum eine **Traverse** (Abschnitt 5) einem festen Rechen
mit 1,5 mm Teilung überlegen ist.

Grenzen des Verfahrens: Es gilt nur bei anliegender Strömung. Im
Abriss ist der Nachlauf breit, stark schwankend, und der statische Druck
im Nachlauf ist nicht mehr der Wanddruck. Oberhalb von etwa
c_l,max - 1 Grad liefert nur die Waage noch Werte. Beides zu haben ist
deshalb keine Doppelarbeit.

### 3.5 Statischer Druck, Dichtheit

In der Messstrecke herrscht Unterdruck: Verluste bis zum
Messstreckeneintritt (etwa 48 Pa) plus Staudruck, also rund
**-590 Pa** (Variante B). Folgen:

- Eine undichte Fuge bläst mit **31 m/s** in die Messstrecke. Jede Fuge
  muss dichten, mit demselben selbstklebenden Moosgummiband 5 x 3 mm in
  der Nut 5,5 x 1,5 mm wie am Ventilator (`params.SEAL`).
- Eine Traversendurchführung als **Schlitz** ist damit ausgeschlossen
  (sie wäre ein Luftstrahl direkt in den Nachlauf). Die Durchführung
  muss ein rundes, mit einem O-Ring gedichtetes Loch sein; daraus folgt
  die Drehtraverse in Abschnitt 5.
- Die Plexiglasscheiben halten das leicht: 3 mm PMMA, 100 x 280 mm,
  590 Pa ergibt rund 0,02 mm Durchbiegung (Plattenstreifen, eingespannt).
- Der Unterdruck zieht den Deckel der Messstrecke fest, nicht auf. Das
  ist für den Modellwechsel-Deckel günstig.
- Die **Wellendurchführung in der Decke** ist der schwierigste Fall:
  dort darf nichts berühren, weil die Waage frei beweglich sein muss.
  Das ist in 3.8 gerechnet (Nachtrag A1).

### 3.6 Schwingungen

Anregung durch den Ventilator: Drehfrequenz **91,7 Hz** (bis 110 Hz bei
1,2 n), Schaufelpassierfrequenz 825 Hz (bis 990 Hz), Leitradpassage
1192 Hz. Die Messstrecke ist vom Ventilator durch die vorhandene
Kupplung (Silikonhaut, Aderkronen, Auslegungsbericht 16) getrennt, der
Ventilator steht auf TPU-Dämpfern. Gerechnete Eigenfrequenzen der
Waage (Massen und Federsteifigkeiten **ANNAHME 9**, siehe 4.1):

| Teil | Steifigkeit | Masse | Eigenfrequenz | Abstand zur Drehfrequenz |
|---|---|---|---|---|
| Auftriebsachse (2 Zellen 500 g) | 20 N/mm | 0,9 kg | 23,7 Hz | Faktor 3,9 |
| Widerstandsachse (Zelle 100 g) | 3,1 N/mm | 1,2 kg | 8,1 Hz | Faktor 11,3 |
| Pendelaufhängung allein (L = 300 mm) | 0,04 N/mm | 1,2 kg | 0,9 Hz | Faktor 100 |
| Modellwelle Ø8, Lagerabstand 60 mm | 739 N/mm | 0,05 kg | 684 Hz | weit darüber |

Keine Eigenfrequenz liegt in der Nähe von 91,7 bis 110 Hz oder von
825 bis 990 Hz. Wichtig ist außerdem: **der Mittelwert einer Kraft wird
von einer Resonanz nicht verfälscht** (ein lineares System hat bei 0 Hz
die statische Verstärkung), nur die Streuung wächst. Deshalb wird jeder
Messpunkt über mindestens 5 s gemittelt und die Streuung mitgeschrieben.
Gegen die weiche Widerstandsachse kommt eine berührungslose
**Wirbelstromdämpfung** (Neodymmagnet gegen ein Aluminiumblech, etwa
2 Euro, keine Reibung, kein Kriechen). Der Magnet muss weit vom
Winkelgeber entfernt sitzen.

Die Modellwelle wird als Kragarm belastet (Lager oberhalb der Decke):
bei 3 N Auftrieb beträgt die Verschiebung der Profilmitte 38 µm. Das
ist nicht der größte Weg im Spiel; die Wege der Waage selbst sind
zehnmal größer und bestimmen den Spalt an den Endscheiben (4.4,
Nachtrag A2).

### 3.7 Sicherheit: Energie und Fangsicherung

Ein gedrucktes Profil (40 x 100 mm, PLA, etwa **30 g**) hat bei
30,1 m/s die kinetische Energie **13,6 J**. Das zerstört die
SLS-Rotorschaufeln sicher.

| Fangsicherung | Ergebnis |
|---|---|
| gedruckte Lamelle 2 x 10 mm PETG, 150 mm Spannweite | elastisch aufnehmbare Arbeit etwa **0,15 J**, bricht bei 14 J. **Nicht geeignet.** |
| Edelstahldraht Ø1,2 mm, Masche 20 bis 25 mm, 5 Drähte tragen | Durchbiegung **21 mm**, Dehnung 4,0 %, hält (Membranwirkung, R_e = 400 MPa **ANNAHME 10**) |

**Festlegung (bis Rev. 1):** Fangsicherung ist ein **Stahldrahtgitter**
(Kaufteil, kein Druckteil), kuppelförmig 20 mm nach stromab gewölbt, in
einem gedruckten Klemmring **am Diffusoraustritt** (Ø150), nicht am
Diffusoreintritt. Begründung: am Austritt ist die Geschwindigkeit
17 m/s statt 30 m/s, der Druckverlust 19 Pa statt 61 Pa, und hinter dem
Gitter sind noch 109 mm freier Weg bis zur Rotorvorderkante, in die das
Gitter sich durchbiegen kann. Dass ein abgerissenes Teil dafür den
Diffusor durchfliegt, ist hinnehmbar: der Diffusor ist ein Druckteil.

**Diese Festlegung ist mit Rev. 2 überholt**, weil die Messstrecke
gegen eine Versuchskammer tauschbar sein soll und das Gitter in beiden
Varianten schützen muss. Siehe 3.7a.

Die Hauptsicherung ist aber nicht das Gitter, sondern die
**Formschlüssigkeit des Profilhalters**: Die Modellwelle geht durch das
ganze Profil und endet in der unteren Endscheibe. Das Profil ist
zwischen oberer und unterer Scheibe eingeschlossen und kann sich nicht
lösen, auch wenn die Klemmschraube locker wird (es rutscht höchstens
3 mm nach unten und klemmt). Das ist die geforderte doppelte Sicherung;
das Gitter ist die dritte Stufe und fängt Bruchstücke.

Weiter: Der Kanal erzeugt mit 0,3 m³/s und dem Ventilator einen
Geräuschpegel, der **Gehörschutz** nötig machen kann (am Ventilator
nicht gemessen, **ANNAHME 11**, bei der Inbetriebnahme mit einer
Handy-App abschätzen und notieren).

---

### 3.7a Fanggitter als eigenes Zwischenteil (Rev. 2, 10.12.)

**Vorgabe.** Die Messstrecke soll gegen eine einfache Versuchskammer
tauschbar sein; hinter der Kammer muss ein Gitter sitzen, und es soll
beim Tausch eingebaut bleiben. Damit kann das Gitter nicht mehr am
Diffusoraustritt hängen, sondern muss **vor** die Tauschstelle, also
zwischen Austrittsflansch (Messstrecke oder Kammer) und Auslass.

**Ausführung.** Zwei Druckteile mit dem Flanschbild der Handteile:
**123 Fanggitter_Rahmen** (12 mm) mit umlaufender Falznut und **126
Fanggitter_Klemmplatte** (8 mm). Das Gewebe (124 x 124 mm, Rand 8 mm um
90 Grad abgekantet) hängt mit dem Falz in der Nut; die Klemmplatte
presst es gegen eine 1-mm-Flachdichtung. Maße und Begründungen stehen
in `docs/Anforderungen_Messstrecke.md` Abschnitt N.

**Warum Formschluss und nicht Klemmung.** Beim Aufprall zieht das
gespannte Gewebe seine Ränder nach innen; im 100-g-Fall sind das
4 x 452 N = 1808 N. Eine Reibklemmung mit acht M3 in gedrucktem PETG
bräuchte dafür über 6000 N Schraubenkraft, also 750 N je M3 in
Kunststoff. Das hält nicht. Der Falz in der Nut braucht keine
Reibung: der Zug drückt gegen die 2,2 mm starke Innenwand der Nut,
8 MPa Schub gegen 30 bis 40 MPa Festigkeit.

**Was es kostet.** Am Diffusoraustritt sah das Gitter 32 % des
Messstreckenstaudrucks, jetzt 100 %, und der offene Anteil ist
gerechnet statt angenommen (0,894 statt 0,92):

| | Ort alt (Ø150) | Ort neu (100 x 100) |
|---|---|---|
| ζ | 0,112 | 0,152 |
| Δp (Variante B) | 19 Pa | **75 Pa** |
| v bei 5500 1/min | 30,1 m/s | **28,6 m/s** |
| v im Abriss (c_d = 0,30) | 28,7 m/s | **27,4 m/s** |
| Re bei c = 40 mm | 79 400 | 75 500 |

**Folge für die Arbeits-Reynoldszahl.** Nachtrag N1 hatte Re = 7,5·10⁴
(28,4 m/s) gewählt, weil im Abriss noch 28,7 m/s zur Verfügung standen.
Jetzt sind es im Abriss 27,4 m/s, also **Re = 7,5·10⁴ ist über die
ganze Polare nicht mehr haltbar**. Haltbar ist **Re = 7,0·10⁴**
(26,5 m/s, 3 % Reserve im Abriss). Vorschlag: auf 7,0·10⁴ gehen, in
`messrechner/konfig.py` eine Zeile (`re_soll`). Alternative: der
Ventilator darf dauerhaft 6000 1/min drehen, dann sind es 31 m/s und
7,5·10⁴ bleibt mit Reserve; das ist Änderungswunsch A5 in
`docs/Schnittstellen.md`. **Geändert wurde nichts**, weil die Wahl der
Reynoldszahl den ganzen Bericht betrifft; der Punkt steht offen in
`../RELEASE_CHECK.md`.

**Prallnachweis, zwei Fälle** (`scripts/konzept_rechnung.py` 7):

| Fall | E_kin | tragende Drähte | Durchbiegung | Dehnung | hält? |
|---|---|---|---|---|---|
| Profil 30 g, 30,1 m/s | 13,6 J | 4 | 19 mm | 7,5 % | ja |
| Gegenstand 100 g, 30 m/s | **45 J** | 4 | **35 mm** | **24,9 %** | nur weichgeglüht (A ≥ 30 %) |

Zwei Dinge sind daran wichtig und waren vorher nicht im Dokument:

1. **Die Bruchdehnung des Drahtes wird zum Maß.** Hartgezogener
   Edelstahldraht hat A = 2 bis 3 % und reißt bei 24,9 % Dehnung
   sicher. Bestellt wird **weichgeglüht** (ANNAHME 45, beim Kauf
   belegen lassen, Messliste 23).
2. **Hinter der Gitterebene müssen 40 mm frei bleiben.** Stößt das
   Gewebe vorher an, wird aus der Membran ein Biegebalken und es reißt.
   8 mm liefert die Klemmplatte, 32 mm muss der Auslass hergeben
   (Anforderung N7).

Was das Gitter **nicht** kann: Teile kleiner als die Masche (22 mm)
gehen durch. Dagegen hilft nur die Vorschrift, in der Kammer nur
einstückige Objekte zu verwenden
(`Anforderungen_Messstrecke.md` O8).

---

### 3.8 Wellendurchführung in der Decke und Waagengehäuse (Nachtrag A1)

**Das Problem.** Die Modellwelle muss von der Messstrecke (-590 Pa) in
den Raum über der Decke (Umgebungsdruck) treten, und sie darf dabei
**nichts berühren**, weil die Waage frei beweglich sein muss. Eine
schleifende Dichtung ist ausgeschlossen (Reibung, Hysterese, Kriechen,
alles direkt im Kraftpfad). Es bleibt nur eine berührungsfreie
Ringspaltdichtung, und die leckt. Dazu kommt, dass der Spalt der oberen
Endscheibe (3.7, 4.4) **genau am Profilende** liegt, also dort, wo die
Störung am meisten schadet: sie verfälscht die Spannweitenverteilung des
Auftriebs und bläst in den Nachlauf.

**Die Zahlen.** Ringspalt Welle Ø8 in einer Buchse Ø9, also 0,5 mm
radial (so viel ist nötig, weil sich die Welle mit der Waage um bis zu
0,42 mm bewegt, 4.4). Freie Fläche 13,4 mm². Gerechnet als ebener Spalt
mit laminarer Reibung (12·μ·L/h²·v) plus Ein- und Austrittsverlust,
bei einer Labyrinthbuchse je Kammer ein weiterer Staudruck:

| Ausführung | Leckstrom durch den Spalt | davon in % von Q | Strahlgeschwindigkeit |
|---|---|---|---|
| ohne Gehäuse, glatte Buchse 10 mm | 0,283 l/s | 0,094 % | **21,2 m/s** |
| ohne Gehäuse, Labyrinth 40 mm mit 4 Kammern | 0,121 l/s | 0,040 % | 9,1 m/s |
| Gehäuse, Leck wie Ø5 mm, glatte Buchse | 0,243 l/s | 0,081 % | 18,2 m/s |
| Gehäuse, Leck wie Ø1,6 mm, glatte Buchse | 0,049 l/s | 0,016 % | 3,7 m/s |
| Gehäuse, Leck wie Ø0,7 mm, glatte Buchse | 0,010 l/s | 0,003 % | 0,8 m/s |
| Gehäuse, Leck wie Ø1,6 mm, dazu Labyrinth | 0,044 l/s | 0,015 % | 3,3 m/s |
| **Gehäuse + Labyrinth + Entlastungsschlauch** | **0,001 l/s** | **0,000 %** | 0,1 m/s |

Zum Vergleich: der Leckstrom, der im Betrieb **um die Endscheibe
herum** von der Druck- auf die Saugseite fließt (angetrieben von
0,6·q, Spalt 0,60 mm), ist 0,88 l/s bei 12 m/s. Daran gemessen ist der
Beitrag der Durchführung in den ersten beiden Zeilen (20 bis 30 % davon,
mit 21 m/s und aus der Umgebung, also mit falscher Totaltemperatur und
falscher Richtung) **nicht hinnehmbar**, in der letzten Zeile dagegen
belanglos.

**Die Festlegung, in dieser Reihenfolge wirksam:**

1. **Dichtes Waagengehäuse** auf der Decke der Messstrecke, das die
   ganze Waage, den Winkelantrieb und das obere Wellenende einschließt.
   Verklebte oder gedichtete Nähte, Kabel durch verschraubte
   Durchführungen mit Silikon ausgegossen, Deckel mit demselben
   Moosgummiband wie der Kanal.
2. **Entlastungsschlauch Ø8 mm** vom Gehäuse an den **Diffusoreintritt**
   (nicht an eine Wanddruckbohrung, die würde dadurch falsch messen).
   Er ist der Weg des geringsten Widerstands: bei 0,05 l/s braucht der
   Schlauch 3,9 Pa, der Ringspalt 177 Pa. Was ins Gehäuse leckt, geht
   also durch den Schlauch und nicht durch den Endscheibenspalt. Der
   Diffusoreintritt liegt durch die Wandreibung etwa **14 Pa unter** dem
   Druck an der Modellstation; der Spalt bekommt damit eine
   Restströmung von 0,005 l/s mit 0,4 m/s **aus der Messstrecke heraus**.
   Das ist die richtige Richtung: Kanalluft wird abgesaugt, statt dass
   Umgebungsluft hineinbläst.
3. **Labyrinthbuchse** 40 mm lang mit 4 Kammern (gedruckt, ein Teil mit
   dem Gehäuseboden) als Rückfallebene, falls das Gehäuse schlechter
   dicht ist als geplant. Sie kostet nichts und macht das Ergebnis von
   der Gehäusedichtheit fast unabhängig.
4. Die **untere Endscheibe sitzt in einer Sacklochtasche** im Boden.
   Kein Durchbruch nach außen, keine zweite Leckstelle. Die Tasche wird
   beim Modellwechsel von oben gereinigt (Druckluft oder Pinsel), sie
   ist der Ort, an dem sich Staub sammelt.

**Unterdruck auf das Gehäuse.** Das Gehäuse steht innen auf dem Druck
des Diffusoreintritts, außen auf Umgebungsdruck, die Wände tragen also
etwa **590 Pa**:

| Bauteil | Rechnung | Ergebnis |
|---|---|---|
| Kraft auf den Deckel 300 x 250 mm | p·A | **44 N** |
| PETG 4 mm, Spannweite 250 mm | Plattenstreifen | 0,49 mm (eingespannt) bis 2,5 mm (gelenkig) |
| PETG 6 mm, Spannweite 250 mm | Plattenstreifen | 0,15 bis 0,73 mm |
| PMMA-Fenster 3 mm, 150 x 150 mm | Plattenstreifen, gelenkig | 0,45 mm |

Daraus folgen vier Bauregeln:

- **Wandstärke 6 mm mit Rippen**, nicht 4 mm, und der freie
  Innenabstand zu jedem beweglichen Teil der Waage ist **mindestens
  5 mm**. Dann kann die Wand sich um 0,7 mm einziehen, ohne die Waage zu
  berühren. Die gerechneten Werte sind einachsige Streifen und damit
  Obergrenzen; eine allseitig gestützte Platte ist steifer.
- Ein **Sichtfenster** gehört ins Gehäuse ("alles muss sichtbar sein"):
  PMMA 3 mm, 150 x 150 mm, 0,45 mm Durchbiegung, unkritisch.
- **Das Gehäuse darf nicht im Kraftpfad der Waage liegen.** Die 44 N
  verformen alles, woran das Gehäuse angeschraubt ist. Deshalb: Gehäuse
  nur an der Messstrecke befestigen, das Portal mit der Waage steht
  getrennt auf dem Tisch, und die Portalfüße treten durch das Gehäuse
  durch eine **weiche Silikonmanschette** (0,3 mm, 30 mm lang,
  Steifigkeit 0,44 N/mm, Zugkraft aus dem Unterdruck 0,23 N). Zum
  Vergleich: die Auftriebsachse hat 20 N/mm, die Manschette ist also ein
  Nebenpfad von 2 %, und der ist konstant.
- Was danach noch an Verformung übrig bleibt, wirkt als
  **geschwindigkeitsabhängige Nullpunktverschiebung**. Dagegen hilft
  keine Rechnung, sondern die **Tara-Fahrt**: die leere Messstrecke
  (nur Welle und Endscheiben, kein Profil) wird über die ganze
  Geschwindigkeits- und Winkelspanne gefahren und die Waagenwerte
  werden als Tara-Kennfeld gespeichert. Das ist ohnehin nötig
  (Eigenwiderstand der Welle und der Scheiben) und erfasst diesen
  Effekt mit, solange er wiederholbar ist. Ob er wiederholbar ist,
  steht auf der Messliste (Nr. 14).

**Prüfbar ist das alles**, und zwar mit dem dritten Druckkanal:

- Der Kanal **Gehäuse gegen Messstrecke** muss im Betrieb etwa
  **-14 Pa** anzeigen. Zeigt er mehr als -50 Pa, ist der
  Entlastungsschlauch verstopft oder zu dünn.
- Mit **abgeklemmtem Entlastungsschlauch** wird aus demselben Messwert
  die Dichtheit des Gehäuses: -7 Pa entsprechen einem Leck wie Ø0,7 mm,
  -44 Pa einem Leck wie Ø1,6 mm, -457 Pa einem Leck wie Ø5 mm (glatte
  Buchse; mit Labyrinth verschieben sich die Werte, die Rechnung steht
  im Skript). Das ist eine Abnahmemessung ohne jedes Zusatzgerät.

---

## 4. Varianten der Kraftmessung

### 4.1 Die entscheidende Bauentscheidung: Modellachse senkrecht

Vor den Waagenvarianten steht eine Festlegung, die alles andere
vereinfacht: **die Modellachse steht senkrecht**, das Profil spannt
vom Boden zur Decke der Messstrecke, die Welle geht nach oben durch
die Decke, die Waage hängt über der Messstrecke an einem Portal.

| | Achse waagerecht (klassisch) | **Achse senkrecht (gewählt)** |
|---|---|---|
| Gewicht des Modells und des Winkelantriebs | liegt auf den Auftriebszellen, 10 bis 15 N Vorlast; Zellen müssen groß sein, 0,02 % vom Messbereich sind dann 3 mN | wirkt **in Achsrichtung**, nicht auf eine Messachse. Zellen ohne Vorlast, 500 g und 100 g genügen |
| Gewichtstara über dem Anstellwinkel | ändert sich mit α (Schwerpunkt wandert), muss für jedes Profil als Kennlinie über α aufgenommen werden | **entfällt vollständig**: die Schwerkraft ist parallel zur Drehachse, erzeugt also auch kein Moment um sie |
| Aufhängung | muss waagerecht weich, senkrecht steif sein (Blattfedern, Knickgefahr) | **Pendel an Drähten**: senkrecht steif, in beiden waagerechten Richtungen weich (0,033 N/mm), linear, ohne Hysterese |
| Sichtfenster | eine Seitenwand trägt die Welle, Fenster nur teilweise | **beide Seitenwände frei**: ein volles Plexiglasfenster für Kamera, Rauch und Wollfäden, die andere Wand gedruckt (Platz für Wanddruckbohrungen) |
| Modellwechsel | durch ein Fenster oder von der Seite | durch das abnehmbare Seitenfenster, Profil nach oben/seitlich herausziehen |

Der Preis dafür: Die Bauhöhe wächst (Kanalachse 169 mm über dem Tisch,
Portal mit Pendellänge 300 mm, Oberkante etwa 600 mm), und die
Pendelwaage braucht Dämpfung (3.6). Beides ist beherrschbar, der Gewinn
bei der Gewichtstara und bei den Zellengrößen ist dagegen groß.

Aufbau der empfohlenen Waage:

```
          Portal (fest auf dem Tisch, beidseits der Messstrecke)
            |      |      |         3 bis 4 Stahldrähte Ø0,5, L 300 mm
            v      v      v
        +------- Messrahmen (hängend) -------+
        |  2 Kugellager, Modellwelle Ø8      |
        |  Schneckengetriebe 1:20, selbsthemmend
        |  Schrittmotor NEMA17 (im Messtakt stromlos)
        |  Winkelgeber auf dem Wellenende     |
        +---+------------+-------------+------+
            |            |             |     je ein Stab Ø1 x 40 mm
       Zelle Y1       Zelle Y2      Zelle X   (axial 4120 N/mm, quer 1,9 N/mm)
      (Auftrieb)     (Auftrieb)  (Widerstand)
            |            |             |
          fester Rahmen, Wirbelstromdämpfer gegen den Messrahmen
                         |
                 Decke der Messstrecke, Welle durch mitdrehende
                 Endscheibe Ø80, Spalt 0,60 mm (4.4), Labyrinthbuchse,
                 alles in einem dichten Waagengehaeuse (3.8)
                         |
                      Profil (unten zweite Endscheibe)
```

Y1 und Y2 liegen in Strömungsrichtung versetzt (Abstand 120 mm) und
liefern Auftrieb (Summe) und Nickmoment (Differenz x Abstand). X
liefert den Widerstand. Die dünnen Stäbe übertragen Kraft praktisch nur
in ihrer Achse (Verhältnis axial zu quer 2100:1); die Querrichtung der
Auftriebsstäbe liegt parallel zur Widerstandsachse und wird bei der
Kalibrierung als Parallelpfad mitgemessen.

### 4.2 Die drei Varianten

| | **K1: 3 Komponenten** | **K2: 2 Komponenten** | **K3: Moment über die Antriebsreaktion** |
|---|---|---|---|
| Messachsen | Auftrieb, Nickmoment, Widerstand | Auftrieb, Nickmoment; Widerstand nur aus dem Nachlauf | Auftrieb, Widerstand an der Waage; Moment an einer Zelle am Gehäuse des Winkelantriebs |
| Zellen | 2 x 500 g, 1 x 100 g | 2 x 500 g | 2 x 500 g, 1 x 100 g, 1 x 100 g |
| Winkelantrieb | auf dem Messrahmen, Reaktion ist innere Kraft | auf dem Messrahmen | **außerhalb**, über eine dünne Torsionswelle; Reaktionsmoment auf eine Zelle am Hebel 50 mm |
| Vorteil | vollständig, Widerstand im Abriss messbar, Kreuzvergleich mit dem Nachlauf | einfachste Mechanik, höchste Eigenfrequenz, kein Übersprechen auf eine weiche Achse | Nickmoment auf 0,07 % statt 1,2 % genau, vollständig entkoppelt |
| Nachteil | weiche Widerstandsachse (8 Hz), Übersprechen muss kalibriert werden | **kein Widerstand im Abriss**, kein unabhängiger Vergleich | Torsionswelle ist ein Parallelpfad für Auftrieb und Widerstand (16 % des Widerstands), zusätzliche Hysteresequelle; Verdrehung bis 0,9 Grad unter Last |
| Kosten | etwa 50 Euro | etwa 35 Euro | etwa 65 Euro |

Gerechnete Unsicherheit (Variante K1, c = 40 mm, nach Kalibrierung mit
vollständiger 3 x 3 Matrix; "günstig" = Stäbe auf 0,3 Grad ausgerichtet,
"ungünstig" = 5 Grad Fehlausrichtung und nur 10 % davon korrigierbar):

| | v = 30,1 m/s | v = 20 m/s |
|---|---|---|
| c_l, günstig / ungünstig | 1,1 % / 1,1 % | 2,2 % / 2,2 % |
| c_d, günstig / ungünstig | **3,2 % / 25 %** | 5,0 % / 26 % |
| c_m, günstig / ungünstig | 3,7 % / 7,1 % | 8,3 % / 16,1 % |

**Der Auftrieb ist unkritisch, der Widerstand steht und fällt mit dem
Übersprechen.** Rechnung: 2,17 N Auftrieb über einen um 1 Grad
fehlausgerichteten Stab erzeugen 38 mN auf der Widerstandsachse, auf der
43 mN zu messen sind. Nach Kalibrierung bleibt der nicht
reproduzierbare Rest, geschätzt 2 % davon, also 0,8 mN oder 1,8 % des
Widerstands.

Die für den Optimierer entscheidende **Wiederholbarkeit** (Abschnitt 2)
ist deutlich besser, weil Kalibrierfaktoren, Sensorkennlinien und die
Übersprechmatrix für alle Profile dieselben sind. Es bleiben
Nullpunktdrift, Rauschen und die Winkelwiederholbarkeit (c = 40 mm):

| | v = 30,1 m/s | v = 20 m/s | davon Kraftmessung | davon Winkel (0,1 Grad) |
|---|---|---|---|---|
| c_l | 1,02 % | 1,08 % | 0,19 bis 0,42 % | **1,00 %** |
| c_d, Waage | 1,61 % | 3,01 % | | |
| c_d, Nachlauf | 1,41 % | 1,41 % | | |
| c_m | 0,77 % | 1,73 % | | |

**Die Winkelwiederholbarkeit ist der Engpass**, nicht die Kraftmessung
(mit dc_l/dα = 0,1 je Grad schlagen 0,1 Grad voll auf 1 % c_l durch).
Mit den 0,07 Grad, die der Stiftträger nach **ANNAHME 17** schafft,
werden 0,72 % erreicht, mit 0,05 Grad die angestrebten 0,5 %. Deshalb
steht der Nachweis der Lagestreuung gedruckter Stiftlöcher als Punkt 4
auf der Messliste, und deshalb wächst der Stiftradius von 25 auf 35 mm,
falls die Messung schlechter ausfällt. Ob das gelingt, lässt sich **vor** dem Bau nicht
entscheiden, sondern nur bei der Kalibrierung messen (reine
Auftriebslast auflegen und die Widerstandsachse ablesen).

**Empfehlung: K1 bauen, den Nachlauf (Abschnitt 5) als Referenz
daneben.** Die Waage liefert den Widerstand im Abriss und einen
unabhängigen Vergleich, der Nachlauf die belastbaren Zahlen im
Arbeitsbereich. Der Mehraufwand gegenüber K2 ist eine Zelle und ein
Dämpfer. K3 bleibt als Nachrüstoption, falls das Nickmoment zu unruhig
wird.

### 4.3 Kalibrierung

- **Gedruckte Kalibriervorrichtung** statt Profil auf die Welle
  gesteckt: ein Kreuz mit Aufnahmen für Gewichtsschnüre bei
  bekannten Hebelarmen (0, ±50, ±100 mm), ein Kugellager 683 als
  Umlenkrolle für die waagerechte Widerstandslast, Dyneema-Schnur
  0,2 mm.
- Nötige Gewichte: Auftrieb bis **510 g**, Widerstand bis **15 g**
  (bis 90 g für den Abriss), Moment bis **31 g** am Arm 100 mm.
  Beschaffung nach der Antwort auf M0: **selbst hergestellt** aus
  Schrauben, Muttern und Münzen, mit der vorhandenen Feinwaage gewogen,
  beschriftet und in einem gedruckten Halter mit Beschriftung
  aufbewahrt. Wichtig dabei: für die Waage zählt nicht, dass ein Gewicht
  rund ist, sondern dass seine Masse **bekannt und unveränderlich** ist.
  Die Feinwaage selbst wird mit einem Satz Münzen geprüft (eine
  2-Euro-Münze hat 8,50 g, eine 1-Euro-Münze 7,50 g, Sollwerte der
  Europäischen Zentralbank, Toleranz der Prägung etwa 0,5 %), und das
  Ergebnis wird in der Kalibrierdatei notiert. Wird später Stufe 2
  bestellt, ersetzt der Prüfgewichtsatz die Eigenbaugewichte ohne
  Änderung am Ablauf.
- Ablauf: je Achse 5 Laststufen auf und ab (Hysterese), dazu
  **Kreuzlasten** (reiner Auftrieb, reiner Widerstand, reines Moment)
  zur Bestimmung der vollen Matrix. Auswertung als
  Kleinste-Quadrate-Anpassung, Matrix und Datum in der
  Kalibrierdatei, die Kennung landet in jedem Messdatensatz.
- Kalibrierung im eingebauten Zustand durch das geöffnete
  Seitenfenster, nicht an der ausgebauten Waage: nur so sind die
  Kabelschlaufen und die Durchführung mit kalibriert.
- Vor und nach jeder Polare ein Nullpunkt bei stehendem Ventilator,
  Drift dazwischen linear über der Zeit korrigieren.

---

### 4.4 Wege, Anschläge, Berührungserkennung (Nachtrag A2)

Weil die Modellachse senkrecht steht, wirken **Auftrieb und Widerstand
beide waagerecht**, und beide verschieben die Endscheiben in ihren
Taschen. Gerechnet mit 20 N/mm (Auftriebsachse, 2 Zellen) und
3,1 N/mm (Widerstandsachse, 100-g-Zelle) bei c = 40 mm und q = 542 Pa:

| Zustand | Auftrieb | Weg Auftriebsachse | Widerstand | Weg Widerstandsachse | Vektorsumme |
|---|---|---|---|---|---|
| Arbeitspunkt (c_l = 1,0, c_d = 0,020) | 2,17 N | 0,108 mm | 0,043 N | 0,014 mm | 0,109 mm |
| Abriss (c_l = 1,3, c_d = 0,30) | 2,82 N | 0,141 mm | 0,650 N | **0,208 mm** | **0,251 mm** |

**Damit war der ursprünglich geplante Spalt von 0,25 mm aufgebraucht**,
und eine Berührung wäre ein unbemerkter Kraftnebenschluss: ein Teil der
Kraft geht dann an den Zellen vorbei in die Wand, die Messung wird zu
klein, und zwar lastabhängig und ohne jedes Anzeichen. Das ist die
gefährlichste Fehlerart im ganzen Aufbau, weil sie wie ein
Messergebnis aussieht.

**Spaltbudget, daraus die neue Festlegung:**

| Posten | Wert |
|---|---|
| Anschlagweg beider Achsen (Vektorsumme, M1: 0,20 mm je Achse) | 0,209 mm |
| **Biegung des Profils selbst** (M1, neu) | 0,145 mm |
| Durchbiegung des Portals unter 9,8 N | 0,066 mm |
| Wellenbiegung am Scheibenrand | 0,010 mm |
| Schwingungsamplitude (**ANNAHME 31**) | 0,050 mm |
| Zentrierfehler Tasche gegen Scheibe (gedruckt) | 0,100 mm |
| Reserve | 0,040 mm |
| **nötiger Radialspalt** | **0,620 mm, festgelegt 0,80 mm (M1)** |

Die erste Fassung dieser Tabelle hatte einen Fehler: sie bilanzierte nur
den Weg der Waage und vergaß, dass sich **das Profil zwischen den
Scheiben selbst biegt**. Mit zwei Stahlstäben Ø3 in der Spannweite sind
das 0,145 mm (gerechnet in `params.profil_biegung`), ohne Stäbe wären es
0,466 mm. Der Spalt an den Endscheiben wird deshalb von 0,25 auf
**0,80 mm** vergrößert, nicht nur auf 0,60 mm. Der Preis dafür ist der Leckstrom um die Scheibe:
0,88 statt 0,37 l/s, also 0,29 statt 0,12 % des Volumenstroms. Das ist
vertretbar, und zwar aus einem Grund, der zum Entwurf gehört: **die
Endscheiben Ø80 stehen 20 mm über die Profiltiefe hinaus**. Der Spalt
liegt dadurch nicht an der Profilnase, wo die Druckunterschiede groß
sind, sondern weit außerhalb, wo sie klein sind. Genau dafür sind die
Scheiben da. Wie groß der Einfluss wirklich ist, wird gemessen
(Messliste 12: ein Messpunkt mit abgeklebtem Spalt).

**Mechanische Anschläge** (für den Schutz der 100-g-Zelle ohnehin
nötig, sie wäre bei 1,5 N hinüber):

| Achse | Anschlagweg | Kraft am Anschlag | Zellenbereich |
|---|---|---|---|
| Auftrieb | 0,20 mm | 4,0 N | 2 x 4,9 N |
| Widerstand | 0,20 mm | 0,62 N | 0,98 N |

**M1: aus vier justierbaren Backen ist ein Anschlag ohne Justage
geworden.** Die Kopfplatte des Messrahmens läuft mit einer Bohrung
Ø6,4 über den vorderen Zugstab Ø6 des Festrahmens. Das begrenzt den
Weg in **jeder** waagerechten Richtung auf 0,20 mm, ist ein einziges
Maßpaar statt vier Schrauben, und es gibt nichts zu verstellen, was
sich verstellen kann. Die zweite Bohrung Ø7,0 über dem hinteren Stab
verhindert nur das Verdrehen und berührt im Betrieb nie. Folge, die man wissen muss: **über
c_d ≈ 0,43 geht die Waage in den Anschlag** (bei q = 542 Pa und
c = 40 mm). Das ist jenseits des Abrisses und wird im Messrechner
abgefangen, indem die Polare bei Erreichen des Anschlags abgebrochen
wird.

**Elektrische Berührungserkennung.** Beide Taschen (Decke und Boden)
bekommen einen Ring aus Aluminiumklebeband, der mit einer Leitung an
einen GPIO des Messknotens geht (Pull-up, Eingang). Die Endscheiben
tragen auf dem Rand ebenfalls Aluminiumband und liegen über die Welle,
die Kugellager und den Messrahmen auf Masse. Berührt eine Scheibe die
Tasche, zieht der Eingang auf Masse. Die Firmware entprellt (10 ms) und
setzt ein Bit, das in **jedem** Messdatensatz mitläuft; der Messrechner
markiert jeden Punkt mit gesetztem Bit als ungültig und zeigt ihn in
der Oberfläche rot. Kosten: 1 Euro Klebeband, zwei Leitungen, ein GPIO.
Dasselbe Verfahren bekommt der Traversenarm (Berührung Sonde gegen
Wand oder Profil).

Diese Erkennung ist nicht nur eine Sicherung, sie ist auch das
Messmittel für die Inbetriebnahme: man fährt den Anstellwinkel bei
abgeschaltetem Ventilator durch und drückt das Modell mit der Hand
nach, bis der Kontakt anspricht. Damit ist der Spalt an jeder
Winkelstellung geprüft, ohne Fühlerlehre im Kanal.

---

## 5. Varianten der Druck- und Widerstandsmessung

| | **D1: nur Waage** | **D2: fester Rechen, N Sensoren** | **D3: fester Rechen, Druckumschalter** | **D4: Traverse, ein Sensor (empfohlen)** |
|---|---|---|---|---|
| Aufbau | keine Druckmessung im Nachlauf | 24 bis 32 Röhrchen Ø0,8 mm, feste Teilung 1,5 mm, je ein Sensor | wie D2, aber ein guter Sensor und ein gedruckter Drehumschalter (Scanivalve-Prinzip) | ein Totaldruckröhrchen auf einem Dreharm, fährt den Nachlauf ab |
| Ortsauflösung | - | 1,5 mm bei 5 bis 8 mm Nachlaufbreite: **3 bis 5 Punkte**, zu wenig | 1,5 mm, ebenso | **0,16 mm** (Schrittmotor 1:20), 20 bis 40 Punkte im Nachlauf |
| Abdeckung des wandernden Nachlaufs | - | Nachlauf wandert mit α um ±15 mm, Rechen muss 50 mm abdecken, also 34 Röhrchen | ebenso | der Arm sucht den Nachlauf selbst |
| Messzeit je Polare (31 Winkel, Hinweg allein) | **3,6 min** | 3,6 min | 31 x 32 Ports x 1 s = 20 min | 16,5 min (20 Punkte je Winkel) bzw. **6,5 min** (Traverse nur an 7 Winkeln, Waage an allen) |
| Dichtheit der Durchführung | - | keine Durchführung nötig | keine | Drehdurchführung mit O-Ring, **kein Schlitz** (3.5) |
| c_d-Unsicherheit | 3,2 bis 25 % (4.2) | 4 bis 8 % (Teilung zu grob) | 4 bis 8 %, dazu Leckage und Totvolumen des Umschalters | **2,2 %** |
| Kosten | 0 | 24 x 10 Euro (XGZP6847A) + Multiplexer = **260 Euro**, mit Sensirion-Sensoren über 800 Euro | 1 Sensor 35 Euro + Schrittmotor und Umschalter 30 Euro = **65 Euro** | 1 Sensor 35 Euro + Schrittmotor, Getriebe, Arm = **60 Euro** |
| Risiko | Widerstand nicht belastbar | Sensorstreuung zwischen 24 Kanälen, I2C-Adressen, Kabelbaum | **Dichtheit des gedruckten Umschalters** (Gleitdichtung), Totvolumen, Einschwingzeit | Armwiderstand im Kanal (8,6 Pa), Nachlauf wird nicht gleichzeitig erfasst |

**Zur Messzeit:** Mit Hin- und Rückweg über den Anstellwinkel (3.3,
10.2), Traverse auf dem Hinweg an allen 31 und auf dem Rückweg an
7 Winkeln, dauert eine vollständige Polare **23 min**. Ein Profil zu
drucken dauert geschätzt 45 bis 75 min (**ANNAHME 12**, 40 x 100 mm
stehend, 0,12 mm Schichten). Die Messzeit ist damit **nicht der Engpass
des Optimierers**; 260 Euro für 3-fache Messgeschwindigkeit sind
schlecht angelegt. Falls sich das später
ändert, bleibt der Rechen nachrüstbar: Sensor, Messknoten und Auswertung
sind dieselben.

**Empfehlung: D4.** Ein Totaldruckröhrchen (Edelstahlrohr Ø1,2 x 0,3,
stumpf abgeschnitten, gegen die Strömung) sitzt am Ende eines
waagerechten Arms mit 100 mm Radius. Der Arm hängt an einem senkrechten
Stab, der **durch ein rundes, mit O-Ring gedichtetes Loch** in der Decke
geführt ist und sich um seine eigene Achse dreht; ein zweiter
Schrittmotor mit 1:20-Schnecke dreht ihn. Über ±13 Grad überstreicht die
Sondenspitze ±22 mm quer zur Strömung, bei nur 2,6 mm Wanderung in
Strömungsrichtung (Bogen). Der Haltestab sitzt **stromab** der Spitze
und stört sie nicht. Beide Stäbe erhalten eine gedruckte Stromlinien-
verkleidung (c_D = 0,25 statt 1,2), sonst kosten sie 35 statt 8,6 Pa.

Vorteile, die nicht die Hauptsache sind, aber viel wert:

- Dieselbe Traverse vermisst bei der Inbetriebnahme das
  **Geschwindigkeitsprofil der leeren Messstrecke** (Gleichförmigkeit,
  Wandgrenzschicht) und kalibriert damit den Düsen-Wanddruck. Eine
  getrennte Kanalkalibrierung ist dadurch nicht nötig.
- Aus der Schwankung des Totaldrucks lässt sich ein **relatives**
  Turbulenzmaß gewinnen (nicht absolut: die Schlauchleitung dämpft über
  etwa 50 Hz, **ANNAHME 13**). Damit ist der Nutzen eines zweiten oder
  dritten Siebs messbar, auch ohne Hitzdraht.

**Ein einziger Sensor genügt für den Nachlauf.** Gegen welchen Druck er
misst, ist aber eine eigene Entscheidung, und die erste Fassung dieses
Konzepts war darin widersprüchlich (Nachtrag A3): in 3.4 war vom
Defizit (bis 145 Pa) die Rede, hier vom Verhältnis q_Nachlauf/q_frei
mit demselben Sensor, also auch vom freien Staudruck (542 Pa). Das
sprengt einen ±500-Pa-Sensor. Zwei Auflösungen:

| | **Variante R: Verhältnis** | **Variante D: Defizit gegen die Kammer (gewählt)** |
|---|---|---|
| Sonde gegen | Wanddruck der Messstrecke | **Totaldruck der Beruhigungskammer** |
| gemessene Größe | q_Nachlauf(y) = p_t,Sonde - p_s,Wand | Δ(y) = p_t,Kammer - p_t,Sonde |
| Messbereich | 0 bis 542 Pa, braucht **±1000 Pa** | 16 bis 342 Pa (c_d bis 0,05), **±500 Pa genügt** |
| η | q_Nachlauf/q_frei, ein Sensor, Verstärkungsfehler kürzt sich exakt | η = 1 - (Δ(y) - Δ_frei)/q, q aus dem Düsenkanal |
| Auflösung im Nachlauf | 1 Pa auf 400 Pa Anzeige | 1 Pa auf 150 Pa Anzeige, also dreifach feiner |
| Unsicherheit der Sensorkette (η = 0,7) | Δη = 0,0023, c_d auf 0,66 % | Δη = 0,0027, c_d auf **0,80 %** |
| zusätzlich | - | Verstärkung muss einmal gegen den Düsensensor querkalibriert werden (0,5 % Rest), und q geht mit 0,73 % ein |
| gesamt mit 2 % Verfahrensanteil | 2,1 % | **2,2 %** |

Zur Empfindlichkeit: im Jones-Integral ist f(η) = √η(1-√η), und
df/dη = 1/(2√η) - 1. Bei η = 0,70 ist |f'/f| = 2,94, ein Fehler von
0,001 in η erzeugt also 0,29 % in c_d. Deshalb ist nicht die relative
Genauigkeit des Sensors wichtig, sondern die **absolute** Auflösung
beim kleinen Druck, und genau darin ist die Variante D besser.

**Gewählt: Variante D.** Beide Fehlerketten landen bei 2,2 %, die
Entscheidung ist also nicht die Genauigkeit, sondern dass D mit dem
geplanten ±500-Pa-Sensor in den Messbereich passt, dessen Stärke
(Nullpunktstabilität und Auflösung bei kleinen Drücken) nutzt und beim
Abriss, wo das Defizit groß wird, erst bei c_d > 0,09 an den
Messbereichsrand kommt; dort ist das Verfahren ohnehin nicht mehr
gültig und die Waage übernimmt.

Die Auswertung ändert sich damit so:

> Δ_frei wird am Anfang und am Ende jeder Traverse im Freistrom
> gemessen (es ist nichts anderes als der Totaldruckverlust der Düse,
> gerechnet 16 Pa). Dann ist
>
> η(y) = 1 - (Δ(y) - Δ_frei) / q
>
> mit q aus dem Düsenkanal (Abschnitt 6), und
> c_d = (2/c)·∫√η(1-√η) dy. Im Freistrom wird η = 1, das ist die
> eingebaute Kontrolle: wandert der Anfangs- gegen den Endwert, ist
> die Messung während der Traverse weggelaufen und wird verworfen.

Dazu braucht die Beruhigungskammer eine **Totaldrucksonde**: ein
Messingröhrchen Ø3 x 0,5, stumpf abgeschnitten, 60 mm nach der letzten
Siebebene in der Kammermitte, gegen die Strömung. Dort sind nur
4,8 m/s, also ist die Sonde unempfindlich gegen Schräganströmung und
versperrt nichts (0,07 % der Kammerfläche). Sie liegt außerhalb der
Messstrecke, die Vorgabe "keine Sonde im Strom" bleibt also gewahrt.

---

## 6. Geschwindigkeit, Staudruck, Luftdichte

Kette (keine Sonde im Strom der Messstrecke während der Messung, wie
gefordert). Der Nachtrag A3 hat diese Kette vereinfacht: weil die
Beruhigungskammer für die Nachlaufmessung ohnehin eine Totaldrucksonde
bekommt (Abschnitt 5), wird sie auch der Bezug für die Geschwindigkeit.

1. **Totaldrucksonde in der Beruhigungskammer** (Messingröhrchen Ø3,
   60 mm nach dem letzten Sieb, Kammermitte) und
   **Wanddruckbohrungen in der Messstrecke** (Ø0,6 mm, scharfkantig,
   gratfrei, senkrecht; als eingeklebtes Messingröhrchen von außen,
   nicht als gedruckte Bohrung; 4 Stück ringförmig verbunden).
2. **Kanal 1 (±1000 Pa, guter Sensor)** misst dazwischen
   p_t,Kammer - p_s,Messstrecke. Gerechnet **558 Pa** (Variante B) bzw.
   498 Pa (Variante A) bei Nenndrehzahl. Daraus

   > q = (p_t,Kammer - p_s,Messstrecke) - Δ_frei

   wobei Δ_frei (der Totaldruckverlust der Düse, gerechnet 16 Pa) vom
   Nachlaufkanal im Freistrom gemessen wird. **Das ist der eigentliche
   Gewinn:** der Düsenverlust ist damit keine Annahme mehr
   (**ANNAHME 3** fällt aus der Geschwindigkeitskette heraus), sondern
   ein Messwert, und zwar bei jeder Traverse neu. Ein zweites
   Bohrungspaar im Düsenhals (415 Pa, ±500-Pa-Sensor) bleibt als
   Rückfallebene vorgesehen, wird aber nicht bestückt.
3. **Kalibrierung gegen das Totaldruckröhrchen der Traverse** in der
   leeren Messstrecke: v = √(2(p_t,Sonde - p_s,Wand)/ρ) in der
   Kanalmitte, über den Querschnitt gemittelt. Ein gekauftes
   Prandtl-Rohr ist dafür **nicht nötig**: in einer geraden Messstrecke
   ist der statische Druck über dem Querschnitt konstant, und ein
   stumpfes Röhrchen misst den Totaldruck bis etwa 10 Grad Schräg-
   anströmung auf unter 0,5 % genau (**ANNAHME 14**, Literaturwert für
   Pitotröhrchen; gegen die Düsen-Bernoullirechnung gegenprüfen).
   Das spart 60 bis 120 Euro.
4. Unsicherheit bei q = 542 Pa, Sensor ±1000 Pa, nach der Kalibrierung:
   u(q) = 4,0 Pa = 0,75 %, also **0,37 % in v**; reine
   Wiederholbarkeit 0,09 %. Beides besser als das Ziel aus Abschnitt 2.
5. **Luftdichte** aus einem BME280 (Druck, Temperatur, Feuchte) in der
   Ansaugluft, außerhalb der Strömung und weg von der Elektronik
   (Eigenerwärmung): ρ = p/(R_f·T) mit der Feuchtekorrektur. Mit
   ±1 hPa, ±0,5 K, ±3 % r. F. (**ANNAHME 15**, Datenblatt prüfen) wird
   ρ auf etwa **0,3 %** genau, Re also auf 0,4 %.

**Belegung der Druckkanäle** (nach den Nachträgen A1 und A3):

| Kanal | Sensor | plus / minus | Anzeige im Betrieb | wofür |
|---|---|---|---|---|
| 1 | ±1000 Pa, gut | Kammer-Totaldruck / Messstrecke-Wand | 558 Pa | q, v, Re, Regelung |
| 2 | ±500 Pa, gut (SDP810) | Kammer-Totaldruck / Traversensonde | 16 bis 342 Pa | Nachlauf, c_d, Δ_frei |
| 3 | ±1000 Pa, günstig | Messstrecke-Wand / Umgebung | -590 Pa | Dichtheit, Plausibilität, Erkennung verstopfter Bohrungen |
| 4 | ±1000 Pa, günstig | Waagengehäuse / Messstrecke-Wand | -14 Pa | Abnahme und Überwachung des Gehäuses (3.8) |

Kanal 4 ist der einzige neue Posten aus den Nachträgen (11 Euro). Wird
am Budget gespart, übernimmt der Sensor von Kanal 3 diese Messung bei
der Inbetriebnahme im Umstecken; dauerhaft überwacht ist das Gehäuse
dann aber nicht.

Vier I2C-Drucksensoren haben teils feste, gleiche Adressen; gelöst wird
das mit den zwei I2C-Bussen des ESP32 plus einem TCA9548A-Multiplexer
(etwa 4 Euro). Festlegung in Etappe M2.

---

## 7. Anstellwinkel

Anforderung: -10 bis +20 Grad, motorisch, absolut gemessen, 0,1 Grad
oder besser, Polare ohne Eingriff.

**Antrieb:** Schrittmotor NEMA17 mit **selbsthemmendem
Schneckengetriebe 1:20**, nach der Antwort auf M0 **gedruckt** (Schnecke
aus PETG, Rad aus PETG, Modul 1, Achsabstand aus der Parameterdatei).
Das ist vertretbar, weil der Winkel direkt auf der Modellwelle gemessen
wird (Spiel ist für die Messung belanglos) und weil die Laufzeit gering
ist: eine Polare mit 62 Winkelschritten dreht die Schnecke 62 x 20 =
1240 Umdrehungen, 300 Polaren also etwa 370 000 Umdrehungen
(**ANNAHME 37**, nach 50 Polaren prüfen). Der Stahlsatz
steht als Stufe 2 in der Kostenliste bereit. Selbsthemmung
heißt: **der Motor ist während der Messung stromlos.** Das löst zwei
Probleme auf einmal, die Verlustwärme neben den Wägezellen (1 bis 3 W
würden 0,03 % je Kelvin Drift verursachen) und die Motorvibration im
Messsignal.

**Messung:** magnetischer Absolutgeber direkt auf dem Wellenende
(AS5048A, 14 bit = 0,022 Grad Auflösung). Direkt auf der Modellwelle
gemessen bedeutet: **Getriebespiel ist für die Winkelmessung
belanglos.** Die Nichtlinearität des Gebers (Datenblattwert ist
**ANNAHME 16**) wird einmal gegen eine mechanische Referenz kalibriert
und als Tabelle gespeichert.

**Absolute Winkelreferenz mit vorhandenem Werkzeug:** Ein gedruckter
Hebel von 100 mm Länge wird auf die Welle gesteckt; die Höhe seiner
Spitze über einer Anschlagfläche wird mit dem Messschieber gemessen,
α = arcsin(h/L). Mit 0,02 mm Messunsicherheit auf 100 mm sind das
**0,011 Grad**. Ein Winkelmessgerät muss nicht gekauft werden.

**Aerodynamische Nullprüfung:** Ein symmetrisches Kalibrierprofil
(NACA 0012, gedruckt) muss bei α = 0 den Auftrieb 0 liefern. Zusätzlich
wird dasselbe Profil **gedreht eingebaut** gemessen (oben/unten
getauscht): Die halbe Differenz der Nulldurchgänge ist die
Schrägströmung des Kanals, die halbe Summe der Nullpunktfehler des
Aufbaus. Das ist das Standardverfahren und kostet nur einen zweiten
Durchlauf.

**Wiederholbarkeit beim Profilwechsel** ist der kritische Punkt und
begrenzt die c_l-Wiederholbarkeit: Mit dc_l/dα = 0,1 je Grad führen
0,1 Grad Winkelstreuung auf **1 % c_l** und dominieren damit alle
anderen Beiträge (Kraftmessung 0,18 %). Deshalb wird das Profil nicht
über eine Wellenabflachung ausgerichtet, sondern über eine **Zunge
20 x 4,4 mm**, die in eine Tasche der Endscheibe greift (M1, siehe 8):
0,05 mm Breitenstreuung des gedruckten Profils ergeben
arctan(0,05/20) = **0,14 Grad**. Eine Abflachung mit 6 mm Breite und
0,05 mm Spiel ergäbe dagegen 0,95 Grad und wäre unbrauchbar.

Die erste Fassung wollte hier **zwei Stifte Ø2 auf r = 25 mm**
(0,07 Grad). Das ist bei c = 40 mm nicht baubar: ein NACA 0012 ist
25 mm hinter der Drehachse nur noch 1,2 mm dick, ein Stiftloch Ø2
hätte dort keine Wand. Die Zunge ist der halbe Weg, den die Geometrie
hergibt, und mit 0,14 Grad immer noch der dominierende Beitrag zur
c_l-Wiederholbarkeit (1,4 %). Die Streuung ist **ANNAHME 17** und steht
auf der Messliste (M1-3 in `Montage.md`).

---

## 8. Profilschnittstelle und Wechsel in unter 2 Minuten

- **Welle Ø8 h6 Silberstahl** durch die ganze Spannweite, oben in zwei
  Kugellagern im Messrahmen, unten im Profil endend.
- **M1: die Welle endet oberhalb des Profils, sie geht nicht hindurch.**
  Ein NACA 0012 mit c = 40 mm ist bei c/4 nur 4,84 mm dick, eine
  Bohrung Ø8,2 bräuchte 8,2 mm. Die Welle ist 8 mm im Durchmesser, das
  Profil 4,84 mm dick: die ursprüngliche Lösung war unmöglich, nicht nur
  knapp.
- Stattdessen überträgt eine **Zunge 20 x 4,4 x 4 mm** an jedem
  Profilende das Moment in eine Tasche der Endscheibe (Presssitz
  0,05 mm), und **zwei Silberstahlstäbe Ø3** bei 0,25 c und 0,40 c
  laufen durch die ganze Spannweite und nehmen die Biegung auf. Die
  Stäbe stecken 4 mm in jede Endscheibe und sind Dauerteile.
- Jedes gedruckte Profil hat also: zwei Zungen und zwei Kanäle Ø3,15.
  **Keine** Bohrung Ø8,2, **keine** Stiftlöcher, **keine** eigene
  Endscheibe.
- Was das kostet: der Formschluss "Welle durch das Profil" aus 3.7
  entfällt. Dafür halten die zwei Stäbe Ø3 das Profil; sie reißen bei
  weit über 1 kN, die Zunge ist die schwächere Stelle. Die
  Fangsicherung (Drahtgitter, 3.7) bleibt Pflicht.
- Die **untere Endscheibe Ø80** ist ein Dauerteil und wird mit einer
  Rändelschraube von unten auf das Wellenende geklemmt. Sie hält das
  Profil axial.
- Wechsel: Seitenfenster öffnen (zwei Kniehebel), Rändelschraube lösen,
  untere Scheibe abziehen, Profil abziehen, neues Profil aufstecken,
  Scheibe aufsetzen, Rändelschraube fest, Fenster schließen. Geschätzt
  **60 bis 90 s**, ohne Justage, weil die Winkelreferenz im Träger
  sitzt. Danach ein Nullpunkt bei stehendem Ventilator (5 s), **keine**
  Gewichtstara über α (Abschnitt 4.1).
- **Spalt an den Profilenden:** Die Endscheiben liegen bündig in
  Aussparungen in Boden und Decke, Spalt radial **0,80 mm** an r = 40 mm (M1)
  (Begründung und Spaltbudget in 4.4); die untere Aussparung ist ein
  Sackloch, die obere führt in das Waagengehäuse (3.8).
  Der Spalt sitzt damit 15 mm hinter der Profilhinterkante und 27 mm
  vor der Vorderkante, also **weit weg von der Saugspitze**. Leckstrom
  gerechnet: 0,88 l/s, also **0,29 % von Q**; der Einfluss auf den
  Auftrieb ist damit nach **ANNAHME 18** unter 1 %. Geprüft wird das
  einmal, indem der Spalt bei stehendem Modell abgeklebt und derselbe
  Punkt erneut gemessen wird.
- **Druckausrichtung des Profils: stehend, Spannweite in Z.** Jede
  Schicht ist dann ein Profilschnitt; die Kontur kommt aus der
  genauen XY-Bewegung des Druckers, und die Schichtriefen verlaufen
  **in Strömungsrichtung** entlang der Kontur statt quer dazu. Damit
  ist die Rauheit strömungsparallel, es braucht keine Stützen, und die
  dünne Hinterkante ist eine durchgehende Wand.
- **Hinterkantendicke** ist bei kleiner Profiltiefe ein echter
  Fehlerbeitrag: 0,8 mm (zwei Bahnen) sind bei c = 40 mm 2,0 % der
  Tiefe. Nach Hoerner (Fluid-Dynamic Drag, Kapitel 6) kostet eine
  stumpfe Hinterkante Δc_d ≈ 0,14·t_HK/c (**ANNAHME 19**), hier also
  0,0028, bei c_d = 0,02 immerhin **14 %**. Folgen: Die Hinterkante
  wird auf 0,6 mm (eine Bahn plus Aufmaß) gedruckt, bleibt für alle
  Profile gleich, und der Beitrag wird im Datensatz mitgeführt. Für den
  **Vergleich** von Profilen ist er unschädlich, solange er gleich
  bleibt; für den Vergleich mit XFOIL muss er dazugerechnet werden.

---

## 9. Messstrecke

| Festlegung | Wert | Begründung |
|---|---|---|
| Querschnitt | 100 x 100 mm | Vorgabe |
| Länge | 280 mm | 1 Profiltiefe vor dem Modell, Modell in der Mitte, Traversenstation 1 Tiefe hinter der Hinterkante, 40 mm Auslauf. Jede 10 mm mehr kosten 0,9 Pa |
| Bauweise | zwei gedruckte Rahmenmodule (je 140 mm, PETG, Wand 5 mm) mit Zentrierbund und Dichtnut wie am Ventilator | P2S-Bauraum 240 mm; gleiche Flanschlogik wie `MODULE_FLANGE` |
| Seitenwand links | **Plexiglas 3 mm**, abnehmbar mit zwei Kniehebeln, Dichtband | Sicht für Kamera, Rauchsonde, Wollfäden; Modellwechsel; gedrucktes transparentes PETG ist optisch unbrauchbar |
| Seitenwand rechts | gedruckt, austauschbares Einsatzmodul | Platz für die optionale Reihe Wanddruckbohrungen (Auftrieb ohne Waage), dunkler Hintergrund für die Kamera |
| Decke | gedruckt, mit Aussparung für die obere Endscheibe, Durchführung Welle, Drehdurchführung Traverse, 4 Wanddruckbohrungen | |
| Boden | gedruckt, Aussparung untere Endscheibe | |
| Ecken | 1 mm Fase statt scharfer Ecke (Eckgrenzschicht) | **ANNAHME 20**, Einfluss nicht gerechnet |
| Schnittstelle zum Einlauf und zum Diffusor | **M1:** quadratischer Flansch **132 x 132 mm**, 8 x M3 durchgeschraubt auf Lochkreisrechteck 120 mm, Zentrierung über **zwei Stifte Ø3** diagonal statt Zentrierbund, Dichtnut 5,5 x 1,5 für Band 5 x 3 auf der **stromaufwärtigen** Fläche | identisch an beiden Enden, Details in `Schnittstellen.md` |
| Aufstellung | eigener gedruckter Fuß, Achse 169 mm über dem Tisch | Höhe des Ventilators (`Fussplatte`, Rev. 5) ist bindend |

Optional, erst wenn der Grundaufbau läuft (Reihenfolge der Empfehlung):

1. **Kamera** (Raspberry-Pi-Kamera oder Webcam) auf das Fenster, Bild
   in der Weboberfläche, Bild je Messpunkt gespeichert. Billig und für
   die Vorführung das Wertvollste.
2. **Wollfäden** (0,2 mm Nähseide, 5 mm lang, in Reihen aufgeklebt) auf
   einem eigenen Sichtbarmachungs-Profil: zeigt Ablösung sofort.
3. **Wanddruckbohrungen** für den Auftrieb ohne Waage: 2 x 12 Bohrungen
   in Decke und Boden. Das ist ein zweites, unabhängiges
   Auftriebsverfahren und braucht keine Änderung am Modell, aber einen
   Druckumschalter oder 24 Sensoren. Erst sinnvoll, wenn die
   Waagenwerte angezweifelt werden.
4. **Rauch** nur mit Absaugung und nur, wenn der Raum es zulässt
   (Rauchmelder, Lüftung, Hausordnung). Nicht empfohlen für den Dauerbetrieb des
   Optimierers. **Rev. 3:** ausgearbeitet in `Bauplan.md` Stufe 6
   (Nebelmaschine mit Wasser-Glykol-Fluid, kein offenes Feuer, Sonde
   durch die rechte Wand, Rauch nur bis 10 m/s; Wollfäden aus
   Glanzgarn 0,15 mm, 8 mm lang, auf einem eigenen Profil).

---

## 10. Elektronik und Software

### 10.1 Messknoten (ESP32-DevKitC V4, vorhanden)

Aufgaben: 4 Wägezellenkanäle, 3 Drucksensoren, Umweltsensor, zwei
Schrittmotoren (Anstellwinkel, Traverse), Winkelgeber,
Referenzschalter, Tara- und Kalibrierfunktion. Nur Kleinspannung.

| Gruppe | Bausteine | Anbindung |
|---|---|---|
| Kraft | 3 x Wägezelle, je ein HX711 (24 bit, 10 oder 80 Werte/s) | je 2 Leitungen, Takt gemeinsam |
| Druck | 2 bis 3 Differenzdrucksensoren, I2C | 2 Busse plus TCA9548A |
| Umgebung | BME280 | I2C |
| Winkel | AS5048A (SPI oder PWM) + Referenzschalter | SPI |
| Antrieb | 2 x TMC2209 (Step, Dir, Enable, UART) | 12 V, im Messtakt stromlos |
| Versorgung | Steckernetzteil 12 V / 2 A, DC/DC auf 5 V, linear auf 3,3 V für die Zellen | getrennt vom Ventilatorkasten |

Die HX711-Platinen und der Winkelgeber sitzen **auf dem Messrahmen**
(kurze Zellenleitungen, weniger Störung), nach außen gehen nur etwa
12 dünne Silikonlitzen AWG30 in langen Schlaufen, alle **senkrecht zur
Widerstandsrichtung** geführt. Die Schlaufen sind ein Parallelpfad von
wenigen Millinewton und sind mitkalibriert (4.3).

Die Zellenversorgung bekommt einen eigenen, ruhigen 3,3-V-Zweig; die
Schrittmotoren hängen am 12-V-Zweig. Gemeinsamer Sternpunkt der Masse
am Messknoten. Schema im Stil von `docs/Elektroschema.md` in Etappe M2.

**Stand M2** (`docs/Elektroschema_Messknoten.md`, `firmware/`): Das
Schema liegt vor, die Firmware ist übersetzt und geprüft, soweit es
ohne Hardware geht. Zwei Festlegungen weichen von diesem Abschnitt ab
und sind dort begründet: Der ESP32 und die Sensoren hängen am
**USB-Kabel des Messrechners**, das Steckernetzteil 12 V versorgt nur
die Motoren (damit ist die Waage bei gezogenem Netzteil ohne jede
Stellenergie); und der Knoten spricht **JSON-Zeilen über USB** statt
über WLAN.

### 10.2 Messrechner und Ansteuerung des Ventilators

Python auf dem vorhandenen Raspberry Pi (dort läuft schon der Viewer)
oder auf einem Laptop. Ablauf nach `docs/Steuerung-API.md`:

1. Anmelden, **`features` lesen, bevor gefahren wird.** In Stufe 1 gibt
   es keine Drehzahlmessung: `setpoint` wird abgelehnt, `mode=speed`
   ebenso. Der Messrechner arbeitet deshalb grundsätzlich mit
   `mode=throttle` und behandelt `n_act`, `u`, `i`, `p`, `vib*`,
   `temp` als **nicht vorhanden**, wenn das zugehörige `features`-Feld
   `false` ist. Er speichert diese Nullen nie als Messwert.
   Ist `features.simulate` gesetzt, wird der ganze Datensatz als
   gerechnet gekennzeichnet.
2. **Lebenszeichen alle 500 ms in einem eigenen Thread**, nicht im
   Messablauf. Jede Wartezeit im Ablauf (Einschwingen, Mittelung,
   Traversenfahrt) läuft neben dem Lebenszeichen.
3. Freigabe und Start nur auf ausdrückliche Bedienhandlung in der
   Oberfläche. **Nach einem Verbindungsabbruch wird nicht automatisch
   neu freigegeben** (das wäre der ausgehebelte Wiederanlaufschutz,
   `Steuerung-API.md` Abschnitt 9).
4. **Geschwindigkeitsregelung im Messrechner**, nicht im Ventilator:
   Istwert ist die gemessene Reynoldszahl (aus Staudruck, Dichte und
   Zähigkeit), Stellgröße der Gaswert über die WebSocket-Nachricht
   `{"t":"th","v":...}`. Langsamer PI-Regler (Takt 2 Hz,
   Stellgrößenänderung begrenzt), Sollwert konstante Reynoldszahl statt
   konstanter Staudruck: nur dann sind Polaren bei verschiedener
   Raumtemperatur vergleichbar (ν ändert sich über 15 bis 30 Grad C um
   etwa 8 %). Sollwert ist **Re = 7,5·10⁴** (15.3 N1); erreicht der
   Regler die Reynoldszahl nicht (zu viel Widerstand, Gasgrenze
   erreicht), wird der Punkt mit einem Flag versehen und die Polare
   abgebrochen, statt stillschweigend bei kleinerer Reynoldszahl
   weiterzumessen. Die Rampen und die Gasgrenze der Firmware bleiben
   unangetastet; der Regler stellt nur Werte innerhalb von `thr_limit`.
5. **Polare als Hin- und Rückweg:** von -10 Grad aufwärts bis +20 Grad
   und zurück, beide Zweige vollständig gemessen und mit `zweig`
   gekennzeichnet (Begründung in 3.3: Hysterese ist bei diesen
   Reynoldszahlen ein Ergebnis). Das verdoppelt die Messzeit einer
   Polare, deshalb wird die Nachlauftraverse nur auf dem Hinweg an
   allen und auf dem Rückweg an 7 Winkeln gefahren.
6. Abbruch der Messreihe bei: `fault` ungleich `none`, `warn`-Bits für
   Sperrbereiche, Staudruck außerhalb eines Fensters, Kraft über 80 %
   des Messbereichs, **Anschlag oder Berührung erkannt (4.4)**,
   Gehäusedruck außerhalb von -5 bis -50 Pa (3.8), Winkelgeber
   unplausibel, offener Fensterschalter (10.3). Abbruch heißt: `stop`,
   `disable`, Messreihe als unvollständig kennzeichnen.

Offene Frage an die Firmware des Ventilators (steht in `Schnittstellen.md`):
Nimmt `throttle` auch nicht ganzzahlige Prozentwerte an? Für eine
ruhige Regelung werden 0,1 % gebraucht, das ist 1 µs Pulsbreite und
von der LEDC-Auflösung (0,3 µs) gedeckt.

### 10.3 Sicherheit der Bedienung

Der Not-Aus bleibt unverändert der Zwischenstecker. Zusätzlich, rein
in Software und ohne Eingriff in die Ventilatorfirmware:

- **Fensterschalter** (Reedkontakt am Kniehebel des Seitenfensters) am
  Messknoten. Ist das Fenster offen, verweigert der Messrechner Start
  und Gasvorgabe und fährt eine laufende Messung herunter. Das ist
  keine Sicherheitsfunktion im normativen Sinn (dafür ist der Not-Aus
  da), sondern verhindert den häufigsten Fehler: Anfahren mit
  offenem Fenster oder mit der Hand in der Messstrecke.
- Beim Modellwechsel wird in der Oberfläche der Zustand
  "Wechsel" angezeigt, solange die Freigabe zurückgenommen ist.

### 10.4 Datenformat

Ein Verzeichnis je Messreihe, darin `messreihe.json` (vollständig),
`punkte.csv` (für Tabellenkalkulation) und `nachlauf/alpha_+05.csv`
(Rohprofile). Der Optimierer liest nur das JSON.

```json
{
  "schema": "windkanal-messreihe/1",
  "messreihe_id": "2026-12-09T14-22-05_P0042",
  "profil": {
    "id": "P0042", "erzeuger": "optimierer/0.3", "eltern": ["P0031"],
    "geometrie_datei": "profile/P0042.dat", "geometrie_sha256": "...",
    "tiefe_mm": 40.0, "spannweite_mm": 100.0,
    "hinterkante_mm": 0.6, "dicke_rel": 0.121,
    "druck": {"material": "PLA", "schicht_mm": 0.12, "ausrichtung": "stehend"}
  },
  "kanal": {"variante": "B", "messstrecke_mm": [100, 100], "aufbau_rev": 1,
            "endspalt_mm": 0.60, "gehaeuse_dp_pa": -13.8},
  "zustand": {"re_soll": 75000, "re_ist": 75040, "re_streuung": 0.004,
              "v_m_s": 28.4, "q_pa": 484.0, "rho_kg_m3": 1.197,
              "t_c": 21.4, "p_hpa": 1008.2, "rh_pct": 41.0, "nu_m2_s": 1.52e-5},
  "kalibrierung": {"waage": {"datei": "kal/waage_2026-12-08.json",
                             "kennung": "sha256:...", "alter_h": 18.5},
                   "winkel": {"...": "..."}, "staudruck": {"...": "..."}},
  "korrekturen": {"verfahren": "Allen/Vincenti 2D (Barlow/Rae/Pope 10.4)",
                  "lambda_form": 0.40, "sigma": 0.0329,
                  "angewandt": true, "unkorrigiert_mitgeschrieben": true},
  "punkte": [
    {"alpha_soll_grad": -4.0, "alpha_ist_grad": -3.97, "alpha_streuung_grad": 0.008,
     "zweig": "auf",
     "cl": 0.213, "cd": 0.0151, "cd_quelle": "nachlauf", "cm_c4": -0.094,
     "u_cl": 0.0045, "u_cd": 0.00045, "u_cm": 0.0021,
     "cl_unkorrigiert": 0.228, "cd_waage": 0.0163, "cd_nachlauf": 0.0151,
     "roh": {"zelle_y1_n": 0.0712, "zelle_y2_n": 0.0421, "zelle_x_n": 0.0038,
             "null_vorher": {"...": "..."}, "null_nachher": {"...": "..."}},
     "nachlauf_datei": "nachlauf/alpha_-04.csv",
     "mittelungszeit_s": 5.0, "streuung_cl": 0.0031,
     "beruehrung": false, "anschlag": false, "flags": []}
  ],
  "software": {"version": "0.9.0-beta", "git": "...", "simulation": false},
  "warnungen": ["Nachlauf nur bis alpha = 14 Grad ausgewertet (Abriss)"]
}
```

`punkte.csv` mit Semikolon und Punkt als Dezimaltrenner, erste Zeile
`sep=;` (wie `docs/Steuerung-API.md` Abschnitt 8):

```
sep=;
alpha_grad;zweig;cl;cd;cm;u_cl;u_cd;u_cm;cl_unkorr;cd_waage;cd_nachlauf;re;q_pa;v_m_s;rho;beruehrung;anschlag;flags
```

Regeln, die das Format erzwingt: Jeder Datensatz trägt die
Kalibrierkennung, die Korrekturen stehen **neben** den unkorrigierten
Werten (nie nur korrigiert), jede Größe hat eine Unsicherheit, und
Simulationsdaten sind als solche gekennzeichnet.

Vier Felder kommen aus den Nachträgen und den Antworten dazu:

- **`cd_quelle`** sagt, welcher Widerstandswert im Feld `cd` steht.
  Verbindlich ist im anliegenden Bereich der Nachlaufwert, im Abriss der
  Waagenwert; `cd_waage` und `cd_nachlauf` stehen immer beide daneben.
  Der Optimierer bewertet `cd`, muss also nicht entscheiden.
- **`zweig`** ist `auf` oder `ab`. Jede Polare wird in beiden Richtungen
  gefahren, weil die Polaren bei Re 8·10⁴ hysteretisch sein können
  (3.3). Zwei Punkte mit demselben α und verschiedenem Zweig sind kein
  Widerspruch, sondern das Ergebnis.
- **`beruehrung`** und **`anschlag`** kommen aus der
  Berührungserkennung und den Anschlägen (4.4). Ein Punkt mit einem
  gesetzten Bit ist ungültig; er wird trotzdem gespeichert, damit
  nachvollziehbar bleibt, warum die Polare eine Lücke hat.
- **`gehaeuse_dp_pa`** ist der Druckkanal 4 (3.8). Er gehört in die
  Messreihe, weil ein undichtes oder verstopftes Gehäuse die Messung
  verfälscht, ohne dass man es an den Beiwerten sieht.

### 10.5 Weboberfläche

Im Stil des vorhandenen Viewers (`web/`, statisch, kein CDN), eigener
Port, Tabs:

| Tab | Inhalt | für Laien verständlich durch |
|---|---|---|
| **Live** | Geschwindigkeit, Staudruck, Re, Dichte, Anstellwinkel, drei Kräfte als Balken mit Messbereichsanzeige, Gehäusedruck, Kamerabild | Balken statt Zahlen, Farbe bei Überlast, rotes Feld bei Berührung oder Anschlag |
| **Polare** | c_l über α, c_d über c_l, c_m über α, mitlaufend; vorherige Profile blass im Hintergrund | der Punkt wandert sichtbar mit jedem Messpunkt |
| **Ablauf** | Ablaufbild der Messreihe als Kette von Kästen (Nullpunkt, Anfahren, Winkel anfahren, Einschwingen, Mitteln, Traversieren, nächster Winkel, Herunterfahren, Nullpunkt), der aktive Kasten leuchtet, Restzeit | man sieht, wo die Anlage gerade steht und warum sie wartet |
| **Nachlauf** | Totaldruckprofil der laufenden Traverse, Fläche unter der Kurve farbig = Widerstand | der Widerstand wird als Fläche sichtbar |
| **Vergleich** | gemessene Polare gegen Rechnung (10.6), Abweichung in Prozent, Wandkorrektur ein- und ausschaltbar | Umschalter "mit/ohne Wandkorrektur" zeigt, was die Korrektur tut |
| **Kalibrierung** | Führung durch die Kalibrierung, Hysteresekurve, Matrix, Übersprechen in Prozent | Ampelbewertung je Achse |
| **Optimierer** | Stammbaum der Profile, welches Profil von welchem abstammt, Gütezahl | Baumbild |

**Simulationsbetrieb** ohne Hardware: Der Messrechner erzeugt Kräfte
und Nachlaufprofile aus der Vergleichsrechnung (10.6) plus Rauschen,
Drift und Übersprechen nach den Werten aus Abschnitt 4.2, und durchläuft
denselben Ablauf. Damit ist die Oberfläche vorführbar, bevor
irgendetwas gebaut ist, und die Auswertung ist gegen bekannte Wahrheit
prüfbar (die Korrekturrechnung lässt sich invertieren).

### 10.6 Vergleichsrechnung

**XFOIL** (Drela/Youngren, MIT, frei) über einen Unterprozess. Begründung:

- Es ist ein Panelverfahren mit gekoppelter integraler Grenzschicht und
  e^n-Umschlagsmodell. Genau das braucht man bei Re 5·10⁴ bis 1·10⁵,
  weil dort der Umschlag und die laminare Ablöseblase den Widerstand
  bestimmen. Ein reines Panelverfahren ohne Grenzschicht liefert
  c_l gut und c_d überhaupt nicht und wäre für den Optimierer wertlos.
- Es läuft auf dem Raspberry Pi (Fortran, mit gfortran übersetzbar) und
  rechnet eine Polare in Sekunden.
- Ehrlich dazu: XFOIL ist bei diesen Reynoldszahlen bekannt optimistisch
  (zu kleines c_d, zu großes c_l,max) und rechnet den Abriss nicht
  verlässlich. Die Rechnung ist deshalb **Vergleich und
  Plausibilitätsprüfung**, nicht Wahrheit. Der gemessene Unterschied
  zwischen Rechnung und Messung ist selbst ein Ergebnis des Projekts.
- Als Rückfallebene für die Oberfläche (wenn XFOIL nicht übersetzt
  werden kann) ein eigenes Panelverfahren ohne Reibung für c_l und
  c_m, deutlich gekennzeichnet als "ohne Grenzschicht, kein c_d".

### 10.7 Startprofil

Gefordert ist ein Profil "ähnlich einem Airliner-Profil". Vorschlag und
Begründung:

- **Geometrie: NASA SC(2)-0712** (superkritisch, 12 % dick, Entwurfs-c_l
  0,7), Koordinaten veröffentlicht in Harris, *NASA Supercritical
  Airfoils: A Matrix of Family-Related Airfoils*, NASA TP-2969, 1990
  (**ANNAHME 21**: Bericht und Koordinatentabelle müssen beschafft und
  geprüft werden). Die echten A320-Profilkoordinaten sind nicht
  veröffentlicht; jede "A320-Profil"-Datei aus dem Internet ist
  unbelegt. Ein veröffentlichtes superkritisches NASA-Profil ist
  dasselbe Konstruktionsprinzip (flache Oberseite, hintere Wölbung,
  starke Hinterkantenbelastung) und zitierfähig.
- **Ehrlich dazu:** Bei Re ≈ 8·10⁴ ist ein superkritisches Profil weit
  weg von seinem Entwurfspunkt (Re ≈ 2·10⁷, M ≈ 0,76). Es wird
  schlecht abschneiden: die hintere Wölbung wirkt bei niedriger
  Reynoldszahl als Druckanstieg, in dem die laminare Grenzschicht
  ablöst. Das ist **kein Nachteil für das Projekt, sondern der ganze
  Sinn**: Der Optimierer startet bei einem Profil, das für eine andere
  Welt gebaut ist, und muss es in ein Profil für Re 8·10⁴ verwandeln.
  Der Fortschritt ist dadurch groß, sichtbar und erklärbar.
- Als **Gütemaßstab** (nicht als Startpunkt) gehört ein bekanntes
  Niedrig-Reynolds-Profil dazu, etwa SD7003 oder E387. Dafür gibt es
  veröffentlichte Messungen bei Re 6·10⁴ bis 2·10⁵ (UIUC Low-Speed
  Airfoil Tests, Selig u. a., **ANNAHME 22**: Datenquelle prüfen).
  Erreicht der Optimierer dessen Polare, ist die Anlage glaubwürdig und
  der Optimierer gut. Dieses Profil ist zugleich der beste
  Kalibrierkörper für die ganze Messeinrichtung.
- Dazu zwei weitere Dauer-Prüfkörper: **NACA 0012** (symmetrisch, für
  die Winkelnullprüfung, Abschnitt 7) und eine **ebene Platte** 2 mm
  (für die Prüfung der Nachlaufauswertung an einem Körper mit bekanntem,
  einfachem Widerstand).

---

## 11. Empfehlung in einem Bild

```
 Umgebung (BME280)
   |
 [Einlaufglocke]-[Beruhigungskammer 250x250, Wabe, 2 Siebe]-[Duese 250 mm]
                          |  Totaldrucksonde (Bezug fuer q und Nachlauf)
                                      Messstrecke 100x100, 280 mm
                 Plexiglasfenster links  |   gedruckte Wand rechts
                                         |   Wanddruckbohrungen (4)
                    Profil c = 40 mm, Spannweite 100 mm, Achse senkrecht
                    obere/untere Endscheibe Ø80, Spalt 0,60 mm
                    untere Tasche als Sackloch
                                         |
                    Nachlauftraverse, Dreharm r = 100 mm, 1 Sonde
                                         |
                       [Fanggitter 123 + 126: Gewebe 100x100,
                        Draht Ø1,2, Masche 22, Zwischenteil 20 mm]
                                         |
                       [Diffusor 100x100 -> Ø150, 2theta 9 Grad]
                                         |   <- Entlastungsschlauch vom Gehaeuse
                                         |
                       [Kupplung: Silikonhaut, vorhanden]
                                         |
                       [Ventilator, unveraendert]
                                         |
                       [Zwischenstueck Ø150, 60 mm]
                       [Austrittsdiffusor Ø150 -> Ø220, 2theta 12 Grad,
                        333 mm, eigene Fuesse, Aenderungswunsch A1]

 ueber der Messstrecke, in einem dichten Waagengehaeuse (3.8):
   Portal (getrennt aufgestellt), Pendelwaage (2 x 500 g + 1 x 100 g),
   Anschlaege 0,30 mm, Beruehrungserkennung,
   Schnecke 1:20 (gedruckt) + NEMA17 + AS5048A, Wirbelstromdaempfer
```

| Was | Entscheidung | Abschnitt |
|---|---|---|
| Kanalvariante | **B** (Kontraktion 6,25, 2 Siebe, Diffusor 2θ = 9 Grad, Austrittsdiffusor am Ventilator) | 3.1 |
| erreichbare Geschwindigkeit | 12 bis **28,6 m/s** (Rev. 2, Fanggitter in der Messstrecke; vorher 30,1), geregelt auf konstante Reynoldszahl | 3.1, 3.7a, 10.2 |
| Profiltiefe | **40 mm** (entschieden, Frage 1) | 3.3 |
| Arbeits-Reynoldszahl | **7,5·10⁴** (28,4 m/s), zweite Polare 5·10⁴ nur für die Endauswahl | 3.1, Frage 9 |
| Modellachse | **senkrecht**, Waage hängend darüber | 4.1 |
| Kraftmessung | **K1**: 3 Komponenten, 2 x 500 g + 1 x 100 g, Pendelaufhängung, Stabgelenke | 4.2 |
| Wellendurchführung | **dichtes Waagengehäuse** mit Entlastungsschlauch zum Diffusoreintritt, Labyrinthbuchse, Portal getrennt aufgestellt | 3.8 |
| Endscheibenspalt | **0,80 mm** radial (M1), Anschlag 0,20 mm rundum über Zugstab und Bohrung, Berührungserkennung | 4.4, 16 |
| Widerstand | **Nachlauftraverse (D4)** verbindlich im anliegenden Bereich, Waage als Zweitwert und für den Abriss | 5, Frage 5 |
| Nachlaufmessung | **Defizit gegen den Kammertotaldruck** (Variante D), ±500-Pa-Sensor | 5 |
| Geschwindigkeit | Kammertotaldruck gegen Messstreckenwand, ±1000 Pa, kalibriert gegen das Totaldruckröhrchen der Traverse | 6 |
| Druckkanäle | 4: q, Nachlauf, Dichtheit, Waagengehäuse | 6 |
| Anstellwinkel | **NEMA14** (M1) + selbsthemmende Schnecke 1:20 (**gedruckt**), Absolutgeber auf der Welle, Nullpunkt über Hebel und Messschieber | 7, Frage 7, 16 |
| Polarenfahrt | **Hin- und Rückweg** über α, beide Zweige gespeichert | 3.3, 10.4 |
| Profilwechsel | **Zunge 20 x 4,4 mm + 2 Stäbe Ø3** (M1, Stifte waren unbaubar), untere Endscheibe als Dauerteil, 60 bis 90 s | 8, 16 |
| Sicherung | Welle durch das ganze Profil (Formschluss) + Endscheiben + Stahldrahtgitter | 3.7 |
| Fenster | Plexiglas 3 mm links, gedruckte Wand rechts, Fenster auch im Waagengehäuse | 9, 3.8 |
| Wandkorrekturen | Allen/Vincenti 2D, unkorrigierte Werte immer mitgeschrieben, Nachweis mit Einlegeschalen h = 75 mm | 3.3 |
| Vergleichsrechnung | XFOIL, als Vergleich gekennzeichnet | 10.6 |
| Messrechner | Raspberry Pi des Viewers, eigener Port | 10.2, Frage 10 |
| Prüfmodus des Ventilators | wird nicht angeboten | 10.3, Frage 13 |

---

## 12. Kosten

**Maschinenlesbar und zum Bestellen:** `stueckliste/stueckliste.csv`
(Kaufteile) und `stueckliste/fremdfertigung.csv` (was man fertigen
lassen kann), erzeugt von `scripts/stueckliste.py`. Die Tabellen hier
sind die Begründung dazu.

Preise sind Schätzungen mit Stand Dezember 2026, **ANNAHME 23**: ±30 %,
vor der Bestellung prüfen. Quellen: Reichelt, Conrad, Berrybase,
Eckstein, AZ-Delivery, Amazon (Standardbauteile), Mouser oder Digikey
(Sensirion), Modulor oder örtlicher Kunststoffhandel (PMMA), Haberkorn
oder örtlicher Metallhandel (Drahtgewebe).

Die Liste ist nach der Antwort auf M0 in **drei Stufen** geordnet:

- **Stufe 1, zwingend:** ohne das Teil kann die Messeinrichtung nicht
  messen, was der Auftrag verlangt.
- **Stufe 2, spart Zeit:** ersetzt Eigenbau oder Nacharbeit, nicht
  Funktion.
- **Stufe 3, nur schön:** erhöht den Vorführwert, nicht die Messung.

Vier Posten der ersten Fassung sind nach den Sparvorgaben entfallen:
Schneckengetriebe (gedruckt, Spiel ist durch den Geber auf der Welle
belanglos, Laufzeit gering), Prüfgewichte (selbst hergestellt aus
Schrauben, Muttern und Münzen, mit der Feinwaage gewogen und
beschriftet), Kamera (später, notfalls Handy oder vorhandene Webcam) und
der Vielkanalrechen.

### Stufe 1, zwingend

| Pos | Teil | Summe | Bezug |
|---|---|---|---|
| 1 | Wägezelle Biegebalken 500 g (TAL220B, CZL635), 2 Stück | 24 | Berrybase, Amazon |
| 2 | Wägezelle 100 g (TAL221) | 13 | Berrybase, Amazon |
| 3 | HX711-Wandlermodul, 3 Stück | 9 | AZ-Delivery, Eckstein |
| 4 | Differenzdrucksensor ±500 Pa I2C (SDP810-500Pa), Kanal 2 Nachlauf | 38 | Mouser, Digikey |
| 5 | Differenzdrucksensor ±1000 Pa I2C (AMS5915-0010-D oder Honeywell ABP2), Kanal 1 Staudruck | 45 | Mouser, Digikey |
| 6 | Drucksensor ±1000 Pa günstig (XGZP6847A), Kanal 3 Dichtheit | 11 | Eckstein |
| 7 | BME280-Modul | 6 | AZ-Delivery |
| 8 | I2C-Multiplexer TCA9548A | 4 | Berrybase |
| 9 | Schrittmotoren: **NEMA14** 0,1 N·m (Anstellwinkel, M1) und NEMA17 0,4 N·m (Traverse) | 28 | Eckstein, Amazon |
| 10 | Schrittmotortreiber TMC2209, 2 Stück | 13 | Eckstein |
| 11 | Magnetischer Absolutgeber AS5048A-Modul + Magnet | 12 | Eckstein, Mouser |
| 12 | Reedkontakt (Fensterschalter) und Referenzschalter, 3 Stück | 9 | Reichelt |
| 13 | Steckernetzteil 12 V / 2 A + DC/DC 5 V + Linearregler 3,3 V | 20 | Reichelt |
| 14 | Lochraster, Schraubklemmen, Stiftleisten, Silikonlitze, Schrumpfschlauch | 30 | Reichelt |
| 15 | Silberstahl Ø8 h6 500 mm, **Ø3 500 mm (Profilstäbe), Ø6 500 mm (Zugstäbe, M1)**, Messingrohr 6 x 1 | 14 | Maedler, Amazon |
| 16 | Kugellager 608 (Welle) und 686 (Traverse, Schneckenlager), 4 Stück | 8 | Amazon |
| 17 | Stahldraht Ø0,5 (Pendel), Dyneema 0,2 mm, **O-Ring-Schnur Ø2 für die Fenster (M1)** | 12 | Angelbedarf, Dichtungshandel |
| 18 | PMMA 3 mm: Fenster Messstrecke 2 x 102 x 102 und Gehäusedeckel 70 x 70 (M1: kleiner, rundes Fenster) | 16 | Modulor, Kunststoffhandel |
| 19 | Edelstahlgewebe Sieb, Draht 0,2 mm, f = 0,6, 2 Stück 300 x 300 | 25 | Haberkorn, Spoerl |
| 20 | Edelstahl-Drahtgitter Fanggitter, Masche 22, Draht 1,2 mm, **weichgeglüht (A ≥ 30 %)**, 200 x 200 mm (Zuschnitt 124 x 124, Rest als Ersatz) | 15 | Metallhandel |
| 21 | Edelstahlrohr 1,2 x 0,3 (Sonde), Silikonschlauch 2 x 4 mm, 3 m (auch Entlastungsschlauch) | 14 | Modellbau, Laborbedarf |
| 22 | Messingröhrchen Ø1,5 (Wanddruck) und Ø3 (Kammersonde) | 7 | Modellbau |
| 23 | Neodymmagnet + Aluminiumblech (Wirbelstromdämpfer) | 6 | Amazon |
| 24 | Moosgummiband 5 x 3 mm selbstklebend, 3 m | 6 | Baumarkt |
| 25 | Silikonfolie 0,3 mm (Manschetten der Portalfüße, 3.8) | 6 | Modellbau, Amazon |
| 26 | Aluminiumklebeband und Litze (Berührungserkennung, 4.4) | 4 | Baumarkt |
| 27 | Gewindeeinsätze M3 (etwa 60), Schrauben, Kniehebelspanner (2) | 30 | Amazon, Reichelt |
| 28 | **Filament PETG und PLA, 3,5 kg** (M1: gerechnet aus allen 27 Teilen, 3992 cm3; ohne Einlegeschalen 2,7 kg). die Module 101 und 102 (0,9 kg) sind darin enthalten | 70 | vorhanden oder Bambu |
| 29 | **Aluminiumprofil 30 x 60 Nut 8, 2 x 447 mm, mit Nutsteinen und Schrauben (M1, Portal)** | 25 | Motedis, Dold |
| | **Summe Stufe 1** | **522** | |

Spartipp innerhalb der Stufe 1: Pos. 5 lässt sich durch einen zweiten
XGZP6847A ersetzen (11 statt 45 Euro, Summe dann **488 Euro**). Preis:
1 % vom Messbereich statt 0,3 %, also 1,8 % Unsicherheit in q und
0,9 % in v statt 0,37 %. Das Ziel aus Abschnitt 2 (1 % in v) wäre damit
gerade noch gehalten, die Wiederholbarkeit bleibt gut. Empfehlung
trotzdem: der gute Sensor, weil die Geschwindigkeit in **jede**
veröffentlichte Zahl eingeht.

### Stufe 2, spart Zeit

| Pos | Teil | Summe | wofür |
|---|---|---|---|
| 30 | XGZP6847A ±1000 Pa, Kanal 4 | 11 | dauerhafte Überwachung des Waagengehäuses (3.8); ohne ihn wird Kanal 3 zur Abnahme umgesteckt |
| 31 | Filament für Reserveteile (die Einlegeschalen stecken in Pos. 28) | 10 | Versuch 1 in 3.3, Bruchteile, zweite Profilserie |
| | **Summe Stufe 2** | **21** | |

Der Schneckengetriebesatz (30 Euro) und der Prüfgewichtsatz (22 Euro)
standen hier in der ersten Fassung und sind nach den Sparvorgaben
gestrichen:

- **Schnecke und Rad bleiben gedruckt.** Das Spiel der gedruckten
  Verzahnung ist für die Messung belanglos, weil der Absolutgeber auf
  der Modellwelle sitzt und nicht am Motor: gemessen wird, was das
  Modell tut, nicht was der Motor befiehlt. Die Laufzeit ist klein
  (etwa 30 Umdrehungen je Polare). Der Satz wird erst gekauft, wenn
  Messung 15 Verschleiß zeigt oder die Selbsthemmung nachlässt.
- **Prüfgewichte selbst herstellen:** Schrauben, Muttern und Münzen auf
  der Feinwaage wiegen, beschriften, in eine Schaumstoffeinlage legen.
  Für die Kalibrierung zählt nicht die Rückführbarkeit des Gewichts,
  sondern dass sein Wert bekannt ist; 0,1 g auf 100 g sind 0,1 %, und
  das liegt unter der Unsicherheit der Zellen (0,18 %). Eine 2-Euro-
  Münze wiegt 8,50 g ±0,05 g und ist ein brauchbares Prüfstück.

### Stufe 3, nur schön

| Pos | Teil | Summe | wofür |
|---|---|---|---|
| 32 | Kamera (Raspberry-Pi-Kamera oder Webcam) | 40 | Rauchfaden und Wollfäden im Bild, das Wirkungsvollste für die Vorführung; Halterung und Fenster sind in M1 trotzdem vorgesehen. **Bewusst später**; bis dahin Handy oder vorhandene Webcam am zweiten Fenster |
| | **Summe Stufe 3** | **40** | |

**Nicht empfohlen und nicht eingeplant:** fester Nachlaufrechen mit 24
günstigen Sensoren (260 Euro, Begründung in Abschnitt 5) und SLS-Teile
bei Xometry (0 Euro, weil nicht gebraucht).

**Summe Stufe 1 und 2: 543 Euro** (Stand nach M1 und nach den
Sparvorgaben: 49 Euro mehr bei Stufe 1, weil Filament, Aluprofile und
Kleinteile ehrlich gerechnet sind, und 52 Euro weniger bei Stufe 2,
weil Schneckensatz und Prüfgewichte entfallen), mit dem günstigen Sensor für Kanal 1
512 Euro. Einlauf und Diffusor (Etappe M5) kommen hinzu: überwiegend
Filament, geschätzt 1,5 bis 2,5 kg, die Siebe stehen schon in Pos. 19.

**Zeitkritisch, weil möglicherweise aus dem Ausland:** Pos. 4, 5, 6
(Drucksensoren), 19 (Edelstahlgewebe), 11 (Winkelgeber). Diese fünf
Positionen zuerst bestellen, zusammen 131 Euro.

---

## 13. Annahmen

| # | Annahme | Begründung, Prüfung |
|---|---|---|
| 1 | Einlaufglocke ζ = 0,05 auf den Kammerstaudruck | gerundete Lippe; Beitrag 0,6 Pa, Einfluss belanglos |
| 2 | Wabengleichrichter ζ = 0,30 | üblicher Wert (Barlow/Rae/Pope Kap. 3 nennt 0,20 bis 0,30); 3,7 Pa |
| 3 | Düsenreibung ζ = 0,03 auf den Messstreckenstaudruck | kurze Düse, glatte Wand; 14 Pa, über die Kennlinienmessung prüfbar |
| 4 | Rohrreibungszahl Messstrecke λ = 0,018 | glatt wäre 0,0155 bei Re 2·10⁵; Aufschlag für gedruckte Wand und Fugen |
| 5 | Traversenarm und Haltestab verkleidet, c_D = 0,25 | ohne Verkleidung 1,2 und 35 statt 8,6 Pa; Verkleidung ist damit Pflicht |
| 6 | Diffusor: K_Expansion aus Stützstellen (2θ = 4 Grad: 0,08 bis 20 Grad: 0,65), Übergang eckig auf rund ζ = 0,02 | Idelchik-Diagramme, hier als Stützstellenkurve; Empfindlichkeit in 3.1 Punkt 3 geprüft |
| 7 | Formfaktor der Dickenverteilung Λ = 0,40 bei t/c = 0,12 | Barlow/Rae/Pope geben Λ als Funktion der Dickenverteilung; Zahlenwert ist zu belegen, siehe Messliste |
| 8 | Nachlaufbreite 0,15 c eine Profiltiefe hinter der Hinterkante | wird bei der ersten Traverse gemessen und ersetzt |
| 9 | Waage: Messrahmen 0,9 kg, mit Drehgestell 1,2 kg; Zellensteifigkeit 10 N/mm (500 g) bzw. 3 N/mm (100 g) | aus der Nenndurchbiegung handelsüblicher Zellen geschätzt; bestimmt die Eigenfrequenzen (3.6) **und das Spaltbudget (4.4)**, deshalb als erstes nachmessen |
| 10 | Fanggitterdraht R_e = 400 MPa, Membranwirkung, tragende Drähte = Spannweite / Masche (Rev. 2: 4 statt 5, weil die Spannweite 100 mm statt 150 mm ist) | unlegierter Stahldraht; Nachweis ist eine Abschätzung, kein Versuch |
| 11 | Geräuschpegel des Kanals | nicht gemessen; bei der Inbetriebnahme abschätzen, Gehörschutz bereitlegen |
| 12 | Druckzeit eines Profils 45 bis 75 min | begründet die Entscheidung gegen den Vielkanalrechen; beim ersten Profil messen |
| 13 | Schlauchleitung zur Drucksonde dämpft über etwa 50 Hz | nur für das relative Turbulenzmaß wichtig, nicht für Mittelwerte |
| 14 | Stumpfes Totaldruckröhrchen: Fehler unter 0,5 % bis 10 Grad Schräganströmung | Literaturwert für Pitotröhrchen; gegen die Düsenrechnung gegenprüfen |
| 15 | BME280: ±1 hPa, ±0,5 K, ±3 % r. F. | Datenblatt prüfen; Dichte daraus auf 0,3 % |
| 16 | AS5048A: 14 bit, Nichtlinearität klein gegen 0,1 Grad nach Kennlinienkalibrierung | Datenblatt prüfen, Kennlinie selbst aufnehmen (Hebel und Messschieber) |
| 17 | Lagestreuung gedruckter Stiftlöcher 0,03 mm von Teil zu Teil | bestimmt die Winkelwiederholbarkeit und damit die c_l-Wiederholbarkeit; an 5 Trägern messen |
| 18 | Einfluss des Endspalts 0,60 mm auf den Auftrieb unter 1 % | Leckstrom gerechnet 0,29 % von Q; die Endscheiben Ø80 halten den Spalt 20 mm vom Profil weg; einmal mit abgeklebtem Spalt gegenmessen |
| 19 | Hinterkantenwiderstand Δc_d = 0,14·t_HK/c (Hoerner) | begründet t_HK = 0,6 mm; wirkt auf alle Profile gleich |
| 20 | 1-mm-Eckfasen in der Messstrecke, Einfluss nicht gerechnet | Eckgrenzschicht; wird bei der Profilvermessung der leeren Strecke sichtbar |
| 21 | NASA SC(2)-0712, Koordinaten aus NASA TP-2969 (Harris 1990) | Bericht beschaffen, Koordinatentabelle prüfen |
| 22 | Vergleichsdaten SD7003 oder E387 bei Re 6·10⁴ bis 2·10⁵ aus den UIUC-Messungen | Quelle beschaffen und Reynoldszahl abgleichen |
| 23 | Preise Stand 12/2026, ±30 % | vor der Bestellung prüfen |
| 24 | Wägezellen: Linearität, Hysterese, Kriechen und Wiederholbarkeit zusammen 0,05 % vom Messbereich | Datenblätter der gekauften Zellen prüfen; bei der Kalibrierung messen |
| 25 | Nullpunktdrift 0,5 mN zwischen zwei Tarierungen, Rauschen 0,2 mN nach 5 s Mittelung | bei der Inbetriebnahme messen (Dauerlauf ohne Wind) |
| 26 | Übersprechen Auftrieb auf Widerstandsachse mechanisch 1 % (günstig) bis 5 % (ungünstig), davon 5 bis 10 % nach Kalibrierung nicht korrigierbar | die Kalibrierung misst beides; entscheidet, ob die Waage den Widerstand kann |
| 27 | Drucksensoren: Linearität 0,3 % vom Messbereich, Wiederholbarkeit 0,1 %, Kalibrierrest 0,5 % vom Messwert | Datenblätter prüfen |
| 28 | Profilmasse 30 g (40 x 100 mm, PLA) | für die Energie des losgerissenen Teils; nach dem ersten Druck wiegen |
| 29 | Typische Beiwerte des Startprofils c_l = 1,0, c_d = 0,020, c_m = -0,10 | nur für die Größenabschätzung; die Messung ersetzt sie |
| 30 | Rückgewinnungsgrad des Austrittsdiffusors η = 0,70 | Nabennachlauf und mögliche einseitige Ablösung sind nicht rechenbar; Spanne 0 bis 1 entspricht 28,0 bis 31,1 m/s (3.1 Punkt 6). Messen: Geschwindigkeit mit und ohne Diffusor (Messliste 13) |
| 31 | Schwingungsamplitude der Waage im Betrieb 0,05 mm | geht in das Spaltbudget 4.4 ein; bei der Resonanzprüfung mitmessen (Messliste 10) |
| 32 | Äquivalente Leckfläche des Waagengehäuses ≤ 2 mm² (wie Ø1,6 mm) | Abnahme mit abgeklemmtem Entlastungsschlauch über den Gehäusedruck (Messliste 14); mit Schlauch ist auch ein zehnfach größeres Leck unschädlich |
| 33 | PETG E = 2000 MPa, PMMA E = 3300 MPa, ν = 0,35 bzw. 0,37 | Literaturrichtwerte für die Durchbiegungen in 3.8; die Gehäusewand wird ohnehin gerippt ausgeführt, die Rechnung ist eine Obergrenze (einachsiger Streifen) |
| 34 | Ringspaltströmung laminar (Re 300 bis 700) | nachgerechnet, Re bleibt weit unter 2300; der Trägheitsanteil ist mit ζ = 1,5 plus Kammerzahl erfasst |
| 35 | Querkalibrierung des Nachlaufsensors gegen den Staudrucksensor auf 0,5 % | beide einmal an dasselbe Bohrungspaar legen; geht direkt in die c_d-Unsicherheit der Variante D ein (Abschnitt 5) |
| 36 | Die druckabhängige Nullpunktverschiebung der Waage ist wiederholbar | nur dann fängt das Tara-Kennfeld über v sie auf (3.8); Streuung bei der Inbetriebnahme messen (Messliste 14) |
| 37 | Gedruckte Schnecken halten etwa 300 Polaren (370 000 Umdrehungen) | nach 50 Polaren Spiel und Zahnbild prüfen (Messliste 15), Stahlsatz steht als Stufe 2 bereit |
| 38 | Reibzahl PETG auf PETG trocken µ = 0,2 bis 0,4 | trägt die Selbsthemmung des Schneckentriebs (`params.selbsthemmung`); Abnahme M1-7 in `Montage.md`: Hand am Rad |
| 39 | Die Nachlauftraverse bleibt ohne Haltestrom stehen (Lagerreibung 2 x 686 plus O-Ring gegen den Sondenwiderstand von wenigen mN) | M2: die Treiber sind im Messtakt stromlos. Prüfen: Sonde auf 20 mm stellen, Ventilator auf 28 m/s, nach 5 min Lage am Winkelgeber ablesen |
| 40 | SDP810-500Pa: Startbefehl 0x361E, Skalierungsfaktor 60 je Pa | Datenblatt prüfen; der Sensor liefert den Faktor im dritten Wort mit, die Firmware nimmt diesen Wert, wenn er plausibel ist (`firmware/lib/kern/Sensirion.h`) |
| 41 | ESP32-DevKitC zieht ohne WLAN 60 mA, in der Spitze 120 mA | begrenzt die USB-Versorgung des Knotens; mit einem USB-Messadapter nachmessen (Elektroschema Messknoten, Prüfschritt 2) |
| 42 | AS5048A zieht 15 mA | Datenblatt prüfen; geht nur in die Bilanz des 3,3-V-Zweigs ein, Reserve ist reichlich |
| 43 | SDP810 zieht 6 mA je Sensor | wie 42 |
| 44 | Phasenströme 0,3 A (NEMA14, Winkel) und 0,5 A (NEMA17, Traverse) reichen | gerechnet: nötig sind unter 2 mNm gegen 30 mNm bei 0,3 A. Am Treiber einstellen und bei der Inbetriebnahme prüfen, ob eine Fahrt Schritte verliert (Geber gegen Schrittzähler) |
| 45 | Fanggittergewebe **weichgeglüht**, Bruchdehnung A ≥ 30 % | der 100-g-Fall dehnt den Draht um 24,9 % (3.7a); hartgezogen (A = 2 bis 3 %) reißt er. Beim Kauf Werkstoffangabe verlangen, sonst Zugversuch an einem Einzeldraht (Messliste 23) |
| 46 | Widerstandsbeiwert eines Testobjekts in der Kammer c_d = 0,45 (Kugel, stumpfer Körper) | nur für die Abschätzung des Druckverlusts bei Versperrung; ein Modellauto liegt zwischen 0,3 und 0,5 |
| 47 | Durchflusszahl eines Leckspalts 0,62 (scharfkantige Blende) | für die Spaltgrenze 20 mm² der Versuchskammer (Anforderungen O5); Standardwert, Fehler hier ändert die Grenze nur um Faktor 1,2 |

---

## 14. Messliste und Beschaffungsliste

**Was gemessen werden muss (Werte, die noch ANNAHME sind):**

| Nr | Zu messen | Womit | Wofür |
|---|---|---|---|
| 1 | Masse und Abmessungen der gelieferten Wägezellen, Nenndurchbiegung, Datenblattfehler | Datenblatt, Messschieber | Eigenfrequenz, Unsicherheit (ANNAHME 9, 24) |
| 2 | Nullpunktdrift und Rauschen der Waage über 30 min bei stehendem Ventilator | fertiger Messknoten | ANNAHME 25, bestimmt die Wiederholbarkeit |
| 3 | Übersprechen: reine Auftriebslast auflegen, Widerstandsachse ablesen | Kalibriervorrichtung, Gewichte | ANNAHME 26, entscheidet über K1 oder K2 |
| 4 | **M1: Winkelstreuung des Zungensitzes** an 5 gedruckten Profilen (die Stifte entfallen, siehe 16) | Nullwinkellehre 105, Messschieber | ANNAHME 17, Winkelwiederholbarkeit; erwartet 0,14 Grad |
| 5 | Kennlinie des Winkelgebers an 10 Winkeln | Hebel 100 mm + Messschieber | ANNAHME 16 |
| 6 | Geschwindigkeitsprofil und Gleichförmigkeit der leeren Messstrecke | Traverse mit Totaldrucksonde | Kalibrierung des Düsendrucks, ANNAHME 3, 20 |
| 7 | Nachlaufbreite und maximales Defizit beim ersten Profil | Traverse | ANNAHME 8, Punktzahl der Traverse |
| 8 | Dichtheit: Unterdruck in der Messstrecke mit und ohne abgeklebte Fugen | dritter Druckkanal | Leckage |
| 9 | Druckzeit und Masse des ersten Profils | Drucker, Feinwaage | ANNAHME 12, 28 |
| 10 | Eigenfrequenzen der Waage: Ventilator langsam hochfahren, Streuung über der Drehzahl aufzeichnen | Messknoten | ANNAHME 9, Resonanzprüfung |
| 11 | Geräuschpegel bei 20 und 30 m/s | Handy-App | ANNAHME 11, Gehörschutz |
| 12 | Einfluss des Endspalts: ein Messpunkt mit abgeklebtem Spalt | Klebeband | ANNAHME 18 |
| 13 | Geschwindigkeit mit und ohne Austrittsdiffusor bei gleicher Drehzahl | Kanal 1 | ANNAHME 30, Rückgewinnungsgrad; entscheidet, ob der Diffusor bleibt |
| 14a | **M1: acht Messungen an der fertigen Mechanik** (Wandstufe, Endscheibenspalt, Profilbiegung, Portalsteifigkeit, Reibmoment der Labyrinthbuchse, Selbsthemmung der gedruckten Schnecke, Gehäuseleckage, Zungensitz) | siehe `Montage.md` 5, Tabelle M1-1 bis M1-8 | prüfen, ob die gerechneten Spiele und Steifigkeiten stimmen |
| 14 | Gehäusedruck im Betrieb, dann mit abgeklemmtem Entlastungsschlauch; danach Tara-Kennfeld über v von 12 bis 30 m/s, dreimal | Kanal 4, Waage | ANNAHME 32 und 36, Nachtrag A1 |
| 15 | Spiel und Zahnbild der gedruckten Schnecke nach etwa 50 Polaren | Messschieber, Winkelgeber | ANNAHME 37 |
| 16 | Wandkorrektur-Nachweis: dasselbe Profil mit und ohne Einlegeschalen (h = 100 und 75 mm) bei Re 6·10⁴ | komplette Messkette | 3.3 Versuch 1, der eigentliche Nachweis der Korrekturrechnung |
| 17 | Berührungsprüfung: Anstellwinkel bei stehendem Ventilator durchfahren und das Modell von Hand nachdrücken | Berührungserkennung | 4.4, prüft den Spalt an jeder Winkelstellung |
| 18 | **M2: elf Prüfschritte am Messknoten** (Durchgang, Spannungen, Rohwerte und Streuung je Zelle, Geber über eine ganze Umdrehung, Berührung, Fensterschalter, Drucksensoren bei 0 Pa, Ruhestrom der Treiber, Drehrichtungen, Geber gegen Schrittzähler, Dauerlauf) | siehe `Elektroschema_Messknoten.md` 8 | Inbetriebnahme der Elektronik; die Streuung je Zelle ist der Vergleichswert für alle späteren Messungen |
| 19 | **M2: Rauschen der Zellen mit und ohne Netzteil am Messrechner**, und mit und ohne gestecktes 12-V-Netzteil | Messknoten, 30 s Mittelung | Masseschleife über Schutzleiter und USB; entscheidet, ob der Messrechner am Akku laufen muss |
| 20 | **M2: hält die Traverse ohne Haltestrom?** Sonde auf 20 mm, 28 m/s, nach 5 min Lage ablesen | Winkelgeber der Traverse | ANNAHME 39; wenn nicht, bleibt der Treiber während der Traverse bestromt und die Kräfte werden vorher gemessen |
| 21 | **M3: dRe/dGas am fertigen Kanal** (Gas in 5-Prozent-Schritten von 20 auf 70 %, je 20 s mitteln) | Messrechner, Staudruck | Verstärkungen des Reynolds-Reglers (`konfig.Regler`); gerechnet sind 1100 je Prozent |
| 22 | **M3: Anfahrzeit und Überschwingen des Reglers** bei Sollsprung von Re 5·10⁴ auf 1·10⁵ | Messrechner | prüft `kp`, `ki`, `geduld_s`; in der Simulation 20 s ohne Überschwingen |
| 23 | **Bruchdehnung des Fanggitterdrahts**: Werkstoffangabe des Lieferanten, sonst ein Einzeldraht 150 mm im Schraubstock bis zum Bruch ziehen und die Längung messen | Messschieber | ANNAHME 45; unter 30 % hält das Gitter den 100-g-Fall nicht, dann Masche 16 oder Draht Ø1,6 (dann 0,7 m/s weniger) |
| 24 | **Maschenweite und Drahtdurchmesser des gelieferten Gewebes** (10 Maschen messen, durch 10 teilen) | Messschieber | geht quadratisch in den offenen Anteil f und damit in den Druckverlust (3.7a); 1 mm Abweichung in der Masche sind 5 Pa |
| 25 | **Druckverlust des Fanggitters**: Staudruck in der Messstrecke mit und ohne eingelegtes Gewebe bei gleichem Gas | Staudrucksensor | prüft ζ = 0,152 (Idelchik) am Bau; erwartet sind 75 Pa bei 492 Pa Staudruck |
| 26 | **Dichtheit der Versuchskammer** bei 620 Pa Unterdruck, Rauchprobe an allen Fugen und am Deckel | Druckkanal 3, Räucherstäbchen | Anforderung O5, Grenze 20 mm² Spaltfläche (0,14 % des Volumenstroms) |

**Was beschafft werden muss:** Abschnitt 12, Stufe 1 (Pos. 1 bis 28,
522 Euro), danach Stufe 2 (21 Euro). Dieselbe Liste maschinenlesbar:
`stueckliste/stueckliste.csv`. Zeitkritisch, weil möglicherweise
aus dem Ausland: Pos. 4, 5 und 6 (Drucksensoren), Pos. 19
(Edelstahlgewebe) und Pos. 11 (Winkelgeber), zusammen 131 Euro.

**Was beschafft werden muss, ohne dass Geld fließt:** NASA TP-2969
(Profilkoordinaten, öffentlich beim NASA Technical Reports Server) und
die UIUC-Messdaten des Vergleichsprofils.

**SLS bei Xometry wird nicht gebraucht.** Alle Teile der
Messeinrichtung sind FDM-tauglich (PETG, PLA); die Welle, die Lager,
die Siebe, das Drahtgitter und das Plexiglas sind Kaufteile. Das war ein
ausdrückliches Ziel.

---

## 15. Entscheidungen und was noch offen ist

Die 14 Fragen dieses Abschnitts sind am 9.12.2026 beantwortet worden.
Hier steht, was daraus geworden ist. Die ausführlichen Begründungen
stehen in den genannten Abschnitten.

### 15.1 Beantwortet und eingearbeitet

| Nr | Frage | Entscheidung | wirkt auf |
|---|---|---|---|
| 1 | Profiltiefe | **40 mm**, Maßstabsversuch mit 40 gegen 30 mm bei Re 6·10⁴ statt 40 gegen 20 bei 3,4·10⁴ | 3.3, Parameterdatei |
| 2 | Austrittsdiffusor am Ventilator | **ja**, eigene Füße, weiche Manschette, kein Eingriff; Öffnungswinkel auf 2θ = 12 Grad verkleinert und mit Rückgewinnungsgrad gerechnet | 3.1, `Schnittstellen.md` A1 |
| 4 | Einlauf und Diffusor | **wir bauen sie, Etappe M5**; Düsenkontur und Lage der Druckbohrungen werden in M1 vorgezogen | 1, 6, M1 |
| 5 | Widerstandsmessung | **beides**; verbindlich im anliegenden Bereich ist der Nachlauf, die Waage ist Zweitwert und Abriss. Der Optimierer bewertet `cd` mit `cd_quelle` | 5, 10.4 |
| 6 | Nachlauf: Traverse oder Rechen | **Traverse** | 5 |
| 8 | Startprofil | **SC(2)-0712** als Start, **SD7003** als Maßstab (E387 nur bei besserer Datenlage), NACA 0012 und ebene Platte als Prüfkörper | 10.7 |
| 9 | Reynoldszahl | **ein Arbeitspunkt**, zweite Polare bei 5·10⁴ nur für die Endauswahl. **Aber:** 8·10⁴ ist mit c = 40 mm nicht über die ganze Polare haltbar, siehe 15.3 | 3.1, 10.2 |
| 10 | Messrechner | **Raspberry Pi** neben dem Viewer, eigener Port | 10.2 |
| 11 | Kamera | **später**; Halterung und Fenster sind in M1 vorgesehen | 9, 12 Stufe 3 |
| 12 | Wanddruckbohrungen | **anlegen und verschließen**; die Stopfen müssen 590 Pa halten: Messingröhrchen, darüber ein Stück Silikonschlauch, mit einem Edelstahlstift verschlossen und mit Kabelbinder gesichert. Dichtheit über Kanal 3 prüfbar | 9, 6 |
| 13 | Prüfmodus des Ventilators | **wird nicht angeboten**, auch nicht in der Oberfläche | 10.3 |
| 7 | Budget, Teilantworten | Schnecken **gedruckt**, Prüfgewichte **selbst hergestellt**, Kamera **später**, Kostenliste in **drei Stufen** | 7, 12 |
| 14 | Reihenfolge | **M1, M2, M3, M4, M5** wie vorgeschlagen | hier |

### 15.2 Noch nicht beantwortet, blockiert M1 aber nicht

| Nr | Frage | womit bis zur Antwort gerechnet wird | wann es wichtig wird |
|---|---|---|---|
| 3 | Tischlänge und Tischbreite | **Variante B**, Länge 1756 mm, Bauhöhe 600 mm, Breite 400 mm. Entschärfung: der Austrittsdiffusor (333 mm) steht auf eigenen Füßen **hinter** dem Ventilator und muss nicht auf dem Tisch stehen, er darf überhängen oder auf einem Hocker stehen. Der Kanal selbst braucht damit 1423 mm. Variante D (1858 mm) bleibt offen, sie ist nur eine andere Zahl in der Parameterdatei | erst in M5 (Einlauf), weil nur die Beruhigungskammer wächst |
| 7 | Obergrenze in Euro | Stufe 1 = **522 Euro** (M1), mit dem günstigen Staudrucksensor 488 Euro; Stufe 2 = 21 Euro; Stufe 3 (Kamera) = 40 Euro, später | bei der Bestellung, also sofort nach M1 |
| 14 | Termine | keine; die Etappen werden der Reihe nach abgearbeitet | wer eine Vorführung braucht, zieht M3 (Oberfläche mit Simulationsbetrieb) vor: die läuft ohne Hardware |

### 15.3 Neu aufgetaucht und hier entschieden

Diese vier Punkte sind beim Nachrechnen aufgefallen. Sie sind
entschieden, damit die Konstruktion weitergehen konnte; jede
Entscheidung ist widerrufbar und keine kostet mehr als ein Druckteil.

**N1. Die Arbeits-Reynoldszahl wird 7,5·10⁴ und nicht 8·10⁴.**
Mit dem Austrittsdiffusor und η = 0,70 stehen 30,1 m/s zur Verfügung,
im Abriss (c_d = 0,30) nur noch 28,7 m/s. Für Re = 8·10⁴ bei c = 40 mm
sind 30,3 m/s nötig, und zwar **über die ganze Polare**, auch im
Abriss. Das geht nicht. Haltbar ist Re = 7,5·10⁴ (28,4 m/s), und das
mit 1 % Reserve. Alternativen, falls 8·10⁴ gebraucht wird: Profiltiefe
auf 45 mm (dann aber Wandkorrektur 8,4 % statt 6,7 %), oder die Polare
im Abriss mit abfallender Reynoldszahl fahren und das im Datensatz
vermerken (schlecht, weil der Abriss genau von der Reynoldszahl
abhängt). 7,5·10⁴ ist die ehrlichste Lösung. Der Messrechner
regelt auf konstantes Re, schreibt `re_ist` und `re_streuung` mit und
bricht den Punkt ab, wenn er die Reynoldszahl nicht halten kann.

**N2. Austrittsdiffusor 2θ = 12 Grad mit 60 mm Zwischenstück.**
333 statt 249 mm Baulänge, dafür deutlich unterhalb der Ablösegrenze
von etwa 14 Grad. Der Rechengewinn ist mit 0,2 m/s belanglos, der
Unterschied zwischen anliegender und abgelöster Strömung aber 3,1 m/s
(3.1 Punkt 6). Wenn der Platz hinter dem Ventilator knapp ist, nehmen
wir 16 Grad und messen nach.

**N3. Vierter Druckkanal für das Waagengehäuse** (11 Euro, Stufe 2).
Ohne ihn merkt niemand, wenn der Entlastungsschlauch verstopft oder das
Gehäuse undicht wird, und der Fehler sieht wie ein Messergebnis aus.

**N4. Einlegeschalen für den Wandkorrektur-Nachweis** (etwa 200 g
Filament). Sie machen aus dem Maßstabsversuch einen Versuch mit **einer**
veränderten Größe, statt mit drei (3.3 Versuch 1). Das ist der einzige
Weg, die Korrekturrechnung mit unseren Mitteln wirklich zu prüfen.

### 15.4 Was die Antwort zu A1 nicht geändert hat

Das Waagengehäuse ändert die Waage **nicht grundlegend**: Pendel,
Stabgelenke, Zellenbestückung, Modellachse senkrecht, Winkelantrieb und
Kalibrierung bleiben genau wie in 4.1 bis 4.3 beschrieben. Neu sind
drei Gehäuseteile, eine Labyrinthbuchse, ein Schlauch, zwei
Silikonmanschetten und die Regel, dass das Portal getrennt vom Gehäuse
aufgestellt wird. Deshalb war hier kein neuer Konzeptschritt nötig,
sondern der Weg in die Konstruktion (M1).

Was sich dagegen wirklich geändert hat, ist der **Endscheibenspalt**
(0,25 auf 0,60 mm) samt Anschlägen und Berührungserkennung. Das ist
eine Geometrieänderung an Boden, Decke und Endscheiben, und sie geht
direkt in M1 ein.

---

## 16. Stand nach M1: was sich beim Konstruieren geändert hat

Die Mechanik ist konstruiert: 25 Bauteile als CadQuery-Skripte in
`scripts/`, alle Maße in `params/parameters.py`, Baugruppe und
Prüfskript (`scripts/pruefskript.py`: Gültigkeit jedes Körpers,
Bauraum 256 mm, 96 Hüllkörperpaare auf Durchdringung, Spiele,
Mindestwände, Lage der Druckbohrungen; Stand: ohne Fehler und ohne
Warnung). Druck und Montage stehen in `Montage.md`.

Sieben Festlegungen dieses Konzepts haben sich dabei geändert. Zwei
waren falsch, nicht nur unglücklich:

| | was im Konzept stand | was jetzt gilt | warum |
|---|---|---|---|
| 1 | Profil auf zwei Stiften Ø2 auf r = 25 mm, Welle Ø8 durch das Profil | **Zunge 20 x 4,4 x 4 mm in der Endscheibe, zwei Stahlstäbe Ø3 in der Spannweite**, Welle endet über dem Profil | **war unbaubar.** NACA 0012 mit c = 40 ist bei c/4 4,84 mm dick (Welle braucht 8,2) und bei r = 25 nur 1,2 mm (Stiftloch braucht 2,2). Siehe 8 |
| 2 | Endscheibenspalt 0,60 mm | **0,80 mm**, Budget 0,620 mm | **Rechenfehler in 4.4:** die Biegung des Profils selbst (0,145 mm mit zwei Stäben, 0,466 mm ohne) fehlte in der Bilanz |
| 3 | vier justierbare Anschlagbacken mit Messingstiften, 0,25 / 0,30 mm | **eine Bohrung Ø6,4 über dem Zugstab Ø6**, 0,20 mm rundum | ein Maßpaar statt vier Justagen, in jeder Richtung gleich, nichts kann sich verstellen. Kraft am Anschlag 4,0 / 0,62 N |
| 4 | Portal gedruckt | **zwei Aluminiumprofile 30 x 60 x 447 mm** (Rev. 3: vier, bei X = -10 und 150, E32) | gedruckt hohl 30 x 60: I = 11,7 cm⁴ aus PETG (E = 2000) gegen 9 cm⁴ aus Alu (E = 70000), also **7,7-fach weicher**. Die Portalnachgiebigkeit steht direkt im Spaltbudget. Dazu 1,1 kg Filament und etwa 20 h Druckzeit gespart. k = 462 N/mm in Y, 154 N/mm in X |
| 5 | Flansch 160 x 160 mm mit Zentrierbund 100 x 100 | **132 x 132 mm, zwei Stifte Ø3 diagonal** | der Bund wäre an der Messstrecke ein 100-mm-Bund im Kanal 100 x 100, also nicht herstellbar; Stifte zentrieren besser als ein gedruckter Bund (0,05 statt 0,15 mm). Flanschmaß an den Kanal angepasst, siehe `Schnittstellen.md` 2 |
| 6 | Winkelantrieb NEMA17 | **NEMA14** | das Waagengehäuse ist 108 mm breit, NEMA17 passt nicht hinein. Nötiges Moment am Rad 2 mNm (Reibung Labyrinth plus Luftmoment), NEMA14 liefert 100 mNm. Reserve 50-fach |
| 7 | Hebelarm der Auftriebszellen 120 mm | **70 mm** | der Arm muss in das Gehäuse passen. Folge: u(c_m) steigt von 0,77 auf **1,32 %**, bleibt unter dem Ziel 2 % |

Zwei weitere Punkte sind keine Änderung, aber Festlegungen, die das
Konzept offen gelassen hatte:

- **Fenster rund, Ø90 mm**, Scheibe 102 x 102 x 3 von außen in eine
  Tasche mit O-Ring-Schnur Ø2. Rund, weil ein rundes Loch in einer
  senkrecht gedruckten Wand stützfrei ist und weil die Endscheibe Ø80
  beim Profilwechsel hindurchpassen muss.
- **Wanddruckbohrungen in der rechten Seitenwand** (12 in Reihe bei
  X = 38 bis 126 mm, zwei weitere als Referenz). In Boden und Decke
  liegen die Endscheibentaschen, dort ist kein Platz.

**Was teurer wird:** Stufe 1 steigt von 473 auf 522 Euro. Davon sind
20 Euro Filament (die 1,5 bis 2 kg im Konzept waren eine Schätzung,
gerechnet sind 3,5 kg), 25 Euro Aluprofile und 10 Euro Kleinteile
(Stäbe Ø3 und Ø6, O-Ring-Schnur, Messingrohr). Gespart: 6 Euro PMMA
(kleinere Fenster) und 2 Euro Motor.

---

## 17. Quellen

| Kürzel | Quelle | verwendet für |
|---|---|---|
| Barlow/Rae/Pope | J. B. Barlow, W. H. Rae, A. Pope: *Low-Speed Wind Tunnel Testing*, 3. Auflage, Wiley 1999. Kap. 3 (Einlauf, Siebe, Waben), Kap. 10.4 (2D-Wandkorrekturen nach Allen/Vincenti), Kap. 4 (Waagen, Nachlaufverfahren) | Wandkorrekturen, Einlaufbeiwerte, Waagenaufbau |
| Allen/Vincenti | H. J. Allen, W. G. Vincenti: *Wall Interference in a Two-Dimensional-Flow Wind Tunnel*, NACA Report 782, 1944 | Herkunft der Korrekturformeln |
| Jones | B. M. Jones: *Measurement of Profile Drag by the Pitot-Traverse Method*, ARC R&M 1688, 1936 | Widerstand aus dem Impulsverlust |
| Idelchik | I. E. Idelchik: *Handbook of Hydraulic Resistance*, 3. Auflage | Siebe, Gitter, Diffusor, Krümmer |
| Hoerner | S. F. Hoerner: *Fluid-Dynamic Drag*, 1965, Kap. 6 | Widerstand stumpfer Hinterkanten |
| Schlichting | H. Schlichting, K. Gersten: *Grenzschicht-Theorie* | Impulsverlustdicke, Nachlauf |
| Bell/Mehta | J. H. Bell, R. D. Mehta: *Contraction Design for Small Low-Speed Wind Tunnels*, NASA CR-177488, 1988 | Düsenlänge und -kontur |
| XFOIL | M. Drela: *XFOIL: An Analysis and Design System for Low Reynolds Number Airfoils*, Low Reynolds Number Aerodynamics, Springer 1989 | Vergleichsrechnung |
| Harris | C. D. Harris: *NASA Supercritical Airfoils: A Matrix of Family-Related Airfoils*, NASA TP-2969, 1990 | Koordinaten des Startprofils (ANNAHME 21) |
| UIUC | M. S. Selig u. a.: *Summary of Low-Speed Airfoil Data*, Bände 1 bis 5 | Vergleichsdaten des Maßstabsprofils (ANNAHME 22) |
| ISO 13857 | Sicherheitsabstände gegen das Erreichen von Gefahrstellen | Fingerschutz (am Ventilator bereits angewandt) |
| Ventilatorprojekt | `docs/Auslegungsbericht.md` (besonders 8.1, 8.2, 10a, 11, 16, 19), `docs/Steuerung-API.md`, `docs/Elektroschema.md`, `params/parameters.py`, `web/assets/simulation.json` | Kennlinie, Flansche, Dichtnuten, Schnittstelle, Betriebspunkt |

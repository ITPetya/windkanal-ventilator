# Messeinrichtung Schul-Windkanal: Konzept (Etappe M0)

Stand: Etappe M0, noch kein CAD. Dieses Dokument enthält die
Größenabschätzungen, die Varianten mit Kosten, eine Empfehlung und die
offenen Entscheidungen (Abschnitt 15). **Nach M0 wird angehalten, bis die
Fragen in Abschnitt 15 beantwortet sind.**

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

**Nicht zu bauen, aber zu spezifizieren:** Einlauf (Glocke,
Gleichrichter, Siebe, Düse) und Diffusor. Für beide legt dieses Konzept
die Schnittstelle zur Messstrecke **und ein Druckverlustbudget** fest
(Abschnitt 3.1, `Schnittstellen.md`).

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
| **A** kompakt, Ventilator unverändert | 6,25 (250 x 250) | 2 | 9 Grad | nein | 289 Pa | 0,944 | **28,3 m/s** | 481 Pa | 1423 mm |
| **B** empfohlen: A + Austrittsdiffusor | 6,25 | 2 | 9 Grad | Ø220, 250 mm | 229 Pa | 1,029 | **30,9 m/s** | 571 Pa | 1672 mm |
| **C** kurz und sparsam | 4,0 (200 x 200) | 1 | 14 Grad | nein | 301 Pa | 0,927 | **27,8 m/s** | 464 Pa | 1205 mm |
| **D** hohe Strömungsgüte | 9,0 (300 x 300) | 3 | 9 Grad | Ø220, 250 mm | 222 Pa | 1,037 | **31,1 m/s** | 581 Pa | 1774 mm |

Druckbilanz im Einzelnen, Variante A (Pa am Betriebspunkt):

| Posten | Modell, Quelle | Δp | Anteil |
|---|---|---|---|
| Einlaufglocke | ζ = 0,05 auf den Kammerstaudruck (**ANNAHME 1**) | 0,6 | 0,2 % |
| Wabengleichrichter | ζ = 0,30 (**ANNAHME 2**, Barlow/Rae/Pope Kap. 3) | 3,7 | 1,3 % |
| 2 Siebe, offener Anteil f = 0,60 | ζ = 1,3(1-f) + ((1-f)/f)² = 0,96 je Sieb (Idelchik) | 23,8 | 8,2 % |
| Düse, Reibung | ζ = 0,03 auf den Messstreckenstaudruck (**ANNAHME 3**) | 14,4 | 5,0 % |
| Messstrecke, Reibung | λ·L/d_h·q, λ = 0,018 (**ANNAHME 4**), L = 280 mm | 24,3 | 8,4 % |
| Profil, c_d = 0,02 | c_d·q·c·b/A | 4,8 | 1,7 % |
| Nachlauftraverse, verkleidet | c_D = 0,25 auf 2 x 3 x 100 mm (**ANNAHME 5**) | 7,2 | 2,5 % |
| Diffusor 100 x 100 auf Ø150, AR 1,77 | K_Reibung + K_Expansion + K_Übergang (Idelchik, **ANNAHME 6**) | 39,1 | 13,5 % |
| Fangsicherung Ø150, f = 0,92 | ζ = 0,112 (Idelchik, Drahtgitter) | 17,2 | 5,9 % |
| **Austrittsenergie Ø150** | ½ρv² | **154,2** | **53,3 %** |
| **Summe** | | **289** | |

**Daraus folgt:**

1. **Das Ziel 30 m/s ist mit dem Kanal, wie er geplant ist, knapp nicht
   erreichbar (28,3 m/s), mit einem Austrittsdiffusor am Ventilator
   deutlich erreichbar (30,9 m/s).** Der Zielbereich 20 bis 30 m/s ist in
   beiden Fällen abgedeckt, nach unten durch Gasrücknahme bis etwa
   12 m/s (darunter wird der Staudruck für die Waage zu klein).
2. **Mehr als die Hälfte der Ventilatorarbeit geht als
   Austrittsenergie verloren.** Ein kurzer gedruckter Austrittsdiffusor
   Ø150 auf Ø220 (250 mm, 2θ = 16 Grad) hinter dem bestehenden
   Schutzgitter senkt den Austrittsterm von 154 auf 68 Pa, bringt 2,6 m/s mehr
   **und senkt** die Motorleistung von 160 auf 145 W (P_DC, aus dem
   Kennfeld bei den jeweiligen Betriebspunkten). Er ist
   das billigste Bauteil mit der größten Wirkung im ganzen Projekt. Er
   steht als Änderungswunsch in `Schnittstellen.md` und greift in den
   Ventilator nicht ein (eigene Füße, weiche Manschette).
3. **Das Ergebnis ist robust.** Werden alle Verlustbeiwerte (außer der
   Austrittsenergie, die keine Annahme ist) mit 0,7 bzw. 1,5
   multipliziert, ändert sich die Geschwindigkeit nur um
   +0,3/-0,5 m/s (Variante A: 28,6 / 28,3 / 27,8 m/s). Grund: die
   steile Ventilatorkennlinie und der dominierende, exakt berechenbare
   Austrittsterm. Die Auslegung hängt also nicht an den unsicheren
   Verlustbeiwerten.
4. **Eine höhere Kontraktion kostet keinen Druck**, nur Platz: Variante
   D mit Kontraktion 9 und drei Sieben ist sogar 0,2 m/s schneller als
   B, weil die Siebe bei kleinerer Kammergeschwindigkeit weniger
   kosten. Sie ist 100 mm länger und braucht eine
   Beruhigungskammer 300 x 300 mm.
5. **Ein abgerissenes Profil bremst den Kanal spürbar:** mit c_d = 0,30
   (voller Strömungsabriss) sinkt die Geschwindigkeit von 30,9 auf
   29,0 m/s. Die Geschwindigkeit muss deshalb während der Polare
   **geregelt** werden (Abschnitt 10.2), sonst wandert die Reynoldszahl
   über den Anstellwinkel.

**Budgetvorgabe an Einlauf und Diffusor** (für die andere Sitzung oder
eine spätere Etappe, bezogen auf den Messstreckenstaudruck q):

| Bauteil | zulässiger Verlustbeiwert | entspricht bei q = 481 Pa |
|---|---|---|
| Einlauf gesamt (Glocke, Wabe, Siebe, Düse) | ζ ≤ 0,10 | 48 Pa |
| Diffusor 100 x 100 auf Ø150 | ζ ≤ 0,09 | 43 Pa |

Für den Diffusor heißt das: äquivalenter Öffnungswinkel 2θ ≤ 10 Grad,
also Länge ≥ 212 mm (äquivalenter Eintrittsdurchmesser 112,8 mm,
Austritt 150 mm), weicher Übergang von eckig auf rund, keine Stufe am
Eintritt.

### 3.2 Kräfte, Momente, Reynoldszahl

Bei v = 30,9 m/s (Variante B, q = 571 Pa), Spannweite b = 100 mm,
c_l = 1,0, c_d = 0,020, c_m = -0,10:

| c [mm] | c/h | Re | Auftrieb | Widerstand | Nickmoment |
|---|---|---|---|---|---|
| 25 | 0,25 | 52 300 | 1,51 N | 30,2 mN | 3,78 mN·m |
| 30 | 0,30 | 62 800 | 1,81 N | 36,3 mN | 5,44 mN·m |
| 40 | 0,40 | 83 800 | 2,42 N | 48,4 mN | 9,67 mN·m |
| 50 | 0,50 | 104 700 | 3,02 N | 60,5 mN | 15,11 mN·m |
| 60 | 0,60 | 125 600 | 3,63 N | 72,5 mN | 21,76 mN·m |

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
- Dafür spricht: Re = 1,05·10⁵. Unterhalb etwa Re = 7·10⁴ beherrschen
  laminare Ablöseblasen das Profilverhalten, die Polaren werden
  hysteretisch und sehr empfindlich. Für einen Optimierer, der stabile,
  vergleichbare Zahlen braucht, ist das die schlechtere Welt.
  Außerdem sind die Kräfte 4-mal größer als bei c = 25 mm.

**Empfehlung: c = 40 mm.** Re = 8,4·10⁴ (noch oberhalb des kritischen
Bereichs), Auftrieb 2,4 N (bequem messbar), Korrektur auf c_l 6,7 %
(vertretbar), projizierte Versperrung bei 20 Grad 18 %. Dazu zwei
Maßnahmen, die die Entscheidung überprüfbar machen:

1. **Maßstabsversuch:** dasselbe Profil mit c = 40 mm und c = 20 mm
   drucken und bei **gleicher Reynoldszahl** messen (40 mm bei
   12,8 m/s und 20 mm bei 25,6 m/s, beides Re = 3,4·10⁴). Stimmen die
   korrigierten Polaren überein, sind die Korrekturen für c/h = 0,4
   belegt; stimmen sie nicht, ist der Unterschied die Unsicherheit der
   Korrektur und gehört in jeden Bericht.
2. Die Profiltiefe ist ein Parameter in der Parameterdatei. Der
   Profilhalter nimmt 20 bis 50 mm Tiefe ohne Umbau auf, die
   Entscheidung ist also nicht endgültig.

Das ist eine Abwägung und keine technische Notwendigkeit, deshalb
Frage 1 in Abschnitt 15.

### 3.4 Nachlauf: wie groß ist der Impulsverlust wirklich

Widerstandsmessung nach Jones (Impulsverlust im Nachlauf, wiedergegeben
bei Barlow/Rae/Pope Abschnitt 4.?/10.? und in Schlichting,
*Grenzschicht-Theorie*):

c_d = (2/c) ∫ √η · (1 - √η) dy,  η = (p_t,Nachlauf - p_s) / q

Größenordnung eine Profiltiefe hinter der Hinterkante, c_d = 0,02:

| c [mm] | Impulsverlustdicke θ = c_d·c/2 | Nachlaufbreite (**ANNAHME 8**: 0,15 c) | maximales Totaldruckdefizit |
|---|---|---|---|
| 30 | 0,30 mm | 4,5 mm | 161 Pa (27 % von q) |
| 40 | 0,40 mm | 6,0 mm | 161 Pa |
| 50 | 0,50 mm | 7,5 mm | 161 Pa |

**Das ist eine bequem messbare Größe.** 161 Pa Defizit misst ein
Sensor mit 500 Pa Messbereich auf 1 % genau. Der Nachlauf ist mit 5 bis
8 mm aber schmal: die Messpunkte müssen 0,3 bis 0,5 mm auseinander
liegen, sonst wird das Integral falsch. Das ist der Grund, warum eine
**Traverse** (Abschnitt 5) einem festen Rechen mit 1,5 mm Teilung
überlegen ist.

Grenzen des Verfahrens: Es gilt nur bei anliegender Strömung. Im
Abriss ist der Nachlauf breit, stark schwankend, und der statische Druck
im Nachlauf ist nicht mehr der Wanddruck. Oberhalb von etwa
c_l,max - 1 Grad liefert nur die Waage noch Werte. Beides zu haben ist
deshalb keine Doppelarbeit.

### 3.5 Statischer Druck, Dichtheit

In der Messstrecke herrscht Unterdruck: Verluste bis zum
Messstreckeneintritt (etwa 50 Pa) plus Staudruck, also rund
**-620 Pa** (Variante B). Folgen:

- Eine undichte Fuge bläst mit **32 m/s** in die Messstrecke. Jede Fuge
  muss dichten, mit demselben selbstklebenden Moosgummiband 5 x 3 mm in
  der Nut 5,5 x 1,5 mm wie am Ventilator (`params.SEAL`).
- Eine Traversendurchführung als **Schlitz** ist damit ausgeschlossen
  (sie wäre ein Luftstrahl direkt in den Nachlauf). Die Durchführung
  muss ein rundes, mit einem O-Ring gedichtetes Loch sein; daraus folgt
  die Drehtraverse in Abschnitt 5.
- Die Plexiglasscheiben halten das leicht: 3 mm PMMA, 100 x 280 mm,
  620 Pa ergibt rund 0,02 mm Durchbiegung (Plattenstreifen, eingespannt).
- Der Unterdruck zieht den Deckel der Messstrecke fest, nicht auf. Das
  ist für den Modellwechsel-Deckel günstig.

### 3.6 Schwingungen

Anregung durch den Ventilator: Drehfrequenz **91,7 Hz** (bis 110 Hz bei
1,2 n), Schaufelpassierfrequenz 825 Hz (bis 990 Hz), Leitradpassage
1192 Hz. Die Messstrecke ist vom Ventilator durch die vorhandene
Kupplung (Silikonhaut, Aderkronen, Auslegungsbericht 16) getrennt, der
Ventilator steht auf TPU-Dämpfern. Gerechnete Eigenfrequenzen der
Waage (Massen und Federsteifigkeiten **ANNAHME 9**, siehe 4.1):

| Teil | Steifigkeit | Masse | Eigenfrequenz | Abstand zur Drehfrequenz |
|---|---|---|---|---|
| Auftriebsachse (2 Zellen 500 g) | 30 N/mm | 0,9 kg | 29,1 Hz | Faktor 3,2 |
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
bei 3 N Auftrieb beträgt die Verschiebung der Profilmitte 38 µm, der
Spalt von 0,25 mm an den Endscheiben bleibt also frei.

### 3.7 Sicherheit: Energie und Fangsicherung

Ein gedrucktes Profil (40 x 100 mm, PLA, etwa **30 g**) hat bei
30,9 m/s die kinetische Energie **14,3 J**. Das zerstört die
SLS-Rotorschaufeln sicher.

| Fangsicherung | Ergebnis |
|---|---|
| gedruckte Lamelle 2 x 10 mm PETG, 150 mm Spannweite | elastisch aufnehmbare Arbeit etwa **0,15 J**, bricht bei 14 J. **Nicht geeignet.** |
| Edelstahldraht Ø1,2 mm, Masche 20 bis 25 mm, 5 Drähte tragen | Durchbiegung **22 mm**, Dehnung 4,2 %, hält (Membranwirkung, R_e = 400 MPa **ANNAHME 10**) |

**Festlegung:** Fangsicherung ist ein **Stahldrahtgitter** (Kaufteil,
kein Druckteil), kuppelförmig 20 mm nach stromab gewölbt, in einem
gedruckten Klemmring **am Diffusoraustritt** (Ø150), nicht am
Diffusoreintritt. Begründung: am Austritt ist die Geschwindigkeit
17,5 m/s statt 31 m/s, der Druckverlust 20 Pa statt 64 Pa, und hinter dem
Gitter sind noch 109 mm freier Weg bis zur Rotorvorderkante, in die das
Gitter sich durchbiegen kann. Dass ein abgerissenes Teil dafür den
Diffusor durchfliegt, ist hinnehmbar: der Diffusor ist ein Druckteil.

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
                 Endscheibe Ø80, Spalt 0,25 mm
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

| | v = 30,9 m/s | v = 20 m/s |
|---|---|---|
| c_l, günstig / ungünstig | 1,0 % / 1,0 % | 2,2 % / 2,2 % |
| c_d, günstig / ungünstig | **3,1 % / 25 %** | 5,0 % / 26 % |
| c_m, günstig / ungünstig | 3,5 % / 6,8 % | 8,3 % / 16,1 % |

**Der Auftrieb ist unkritisch, der Widerstand steht und fällt mit dem
Übersprechen.** Rechnung: 2,3 N Auftrieb über einen um 1 Grad
fehlausgerichteten Stab erzeugen 40 mN auf der Widerstandsachse, auf der
46 mN zu messen sind. Nach Kalibrierung bleibt der nicht
reproduzierbare Rest, geschätzt 2 % davon, also 0,8 mN oder 1,8 % des
Widerstands.

Die für den Optimierer entscheidende **Wiederholbarkeit** (Abschnitt 2)
ist deutlich besser, weil Kalibrierfaktoren, Sensorkennlinien und die
Übersprechmatrix für alle Profile dieselben sind. Es bleiben
Nullpunktdrift, Rauschen und die Winkelwiederholbarkeit (c = 40 mm):

| | v = 30,9 m/s | v = 20 m/s | davon Kraftmessung | davon Winkel (0,1 Grad) |
|---|---|---|---|---|
| c_l | 1,02 % | 1,08 % | 0,18 bis 0,42 % | **1,00 %** |
| c_d, Waage | 1,56 % | 3,01 % | | |
| c_d, Nachlauf | 1,41 % | 1,41 % | | |
| c_m | 0,73 % | 1,73 % | | |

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
  Beschaffung: Prüfgewichtsatz 1 g bis 200 g, Zwischenwerte mit der
  vorhandenen Feinwaage selbst bestimmen und beschriften.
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

## 5. Varianten der Druck- und Widerstandsmessung

| | **D1: nur Waage** | **D2: fester Rechen, N Sensoren** | **D3: fester Rechen, Druckumschalter** | **D4: Traverse, ein Sensor (empfohlen)** |
|---|---|---|---|---|
| Aufbau | keine Druckmessung im Nachlauf | 24 bis 32 Röhrchen Ø0,8 mm, feste Teilung 1,5 mm, je ein Sensor | wie D2, aber ein guter Sensor und ein gedruckter Drehumschalter (Scanivalve-Prinzip) | ein Totaldruckröhrchen auf einem Dreharm, fährt den Nachlauf ab |
| Ortsauflösung | - | 1,5 mm bei 5 bis 8 mm Nachlaufbreite: **3 bis 5 Punkte**, zu wenig | 1,5 mm, ebenso | **0,16 mm** (Schrittmotor 1:20), 20 bis 40 Punkte im Nachlauf |
| Abdeckung des wandernden Nachlaufs | - | Nachlauf wandert mit α um ±15 mm, Rechen muss 50 mm abdecken, also 34 Röhrchen | ebenso | der Arm sucht den Nachlauf selbst |
| Messzeit je Polare (31 Winkel) | **3,6 min** | 3,6 min | 31 x 32 Ports x 1 s = 20 min | 16,5 min (20 Punkte je Winkel) bzw. **6,5 min** (Traverse nur an 7 Winkeln, Waage an allen) |
| Dichtheit der Durchführung | - | keine Durchführung nötig | keine | Drehdurchführung mit O-Ring, **kein Schlitz** (3.5) |
| c_d-Unsicherheit | 2,9 bis 25 % (4.2) | 4 bis 8 % (Teilung zu grob) | 4 bis 8 %, dazu Leckage und Totvolumen des Umschalters | **2,2 %** |
| Kosten | 0 | 24 x 10 Euro (XGZP6847A) + Multiplexer = **260 Euro**, mit Sensirion-Sensoren über 800 Euro | 1 Sensor 35 Euro + Schrittmotor und Umschalter 30 Euro = **65 Euro** | 1 Sensor 35 Euro + Schrittmotor, Getriebe, Arm = **60 Euro** |
| Risiko | Widerstand nicht belastbar | Sensorstreuung zwischen 24 Kanälen, I2C-Adressen, Kabelbaum | **Dichtheit des gedruckten Umschalters** (Gleitdichtung), Totvolumen, Einschwingzeit | Armwiderstand im Kanal (8,6 Pa), Nachlauf wird nicht gleichzeitig erfasst |

**Zur Messzeit:** Ein Profil zu drucken dauert geschätzt 45 bis 75 min
(**ANNAHME 12**, 40 x 100 mm stehend, 0,12 mm Schichten). Die Messzeit
ist damit **nicht der Engpass des Optimierers**; 260 Euro für 3-fache
Messgeschwindigkeit sind schlecht angelegt. Falls sich das später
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

**Ein einziger Sensor genügt für den Nachlauf**, und zwar aus einem
Grund, der nicht auf der Hand liegt: Gemessen wird das **Verhältnis**
η = q_Nachlauf/q_frei mit demselben Sensor, der Verstärkungsfehler
kürzt sich heraus. Übrig bleibt die Linearität und die
Wiederholbarkeit, also 0,5 bis 1 % statt der 3 % Kennlinienfehler.
Der Freistromwert wird am Anfang und am Ende jeder Traverse mitgemessen.

---

## 6. Geschwindigkeit, Staudruck, Luftdichte

Kette (keine Sonde im Strom während der Messung, wie gefordert):

1. **Wanddruckbohrungen** (Ø0,6 mm, scharfkantig, gratfrei, senkrecht;
   als eingeklebtes Messingröhrchen von außen, nicht als gedruckte
   Bohrung) in der Beruhigungskammer und in der Messstrecke, je 4 Stück
   ringförmig verbunden.
2. Differenzdrucksensor dazwischen misst Δp. Gerechnet:
   **484 Pa** (Variante A) bzw. **574 Pa** (Variante B) bei
   Nenndrehzahl. Das überschreitet einen ±500-Pa-Sensor. Zwei
   Möglichkeiten:
   - Sensor mit ±1000 Pa Messbereich (teurer, 35 bis 55 Euro), oder
   - zweites Bohrungspaar **im Düsenhals** dort, wo der Querschnitt
     doppelt so groß ist wie die Messstrecke: dann nur 368 bzw. 437 Pa,
     ein ±500-Pa-Sensor genügt.
   Empfehlung: ±1000 Pa am Hauptpaar, weil das Paar Kammer gegen
   Messstrecke die ganze Düse umfasst und deshalb der robustere,
   besser kalibrierbare Wert ist.
3. **Kalibrierung gegen das Totaldruckröhrchen der Traverse** in der
   leeren Messstrecke: v = √(2(p_t,Sonde - p_s,Wand)/ρ) in der
   Kanalmitte, über den Querschnitt gemittelt. Ein gekauftes
   Prandtl-Rohr ist dafür **nicht nötig**: in einer geraden Messstrecke
   ist der statische Druck über dem Querschnitt konstant, und ein
   stumpfes Röhrchen misst den Totaldruck bis etwa 10 Grad Schräg-
   anströmung auf unter 0,5 % genau (**ANNAHME 14**, Literaturwert für
   Pitotröhrchen; gegen die Düsen-Bernoullirechnung gegenprüfen).
   Das spart 60 bis 120 Euro.
4. Unsicherheit bei q = 571 Pa, Sensor ±1000 Pa, nach der Kalibrierung:
   u(q) = 4,1 Pa = 0,73 %, also **0,36 % in v**; reine
   Wiederholbarkeit 0,09 %. Beides besser als das Ziel aus Abschnitt 2.
5. **Luftdichte** aus einem BME280 (Druck, Temperatur, Feuchte) in der
   Ansaugluft, außerhalb der Strömung und weg von der Elektronik
   (Eigenerwärmung): ρ = p/(R_f·T) mit der Feuchtekorrektur. Mit
   ±1 hPa, ±0,5 K, ±3 % r. F. (**ANNAHME 15**, Datenblatt prüfen) wird
   ρ auf etwa **0,3 %** genau, Re also auf 0,4 %.
6. Dritter Druckkanal (Messstrecke gegen Umgebung, ±1000 Pa) als
   Plausibilitätsprüfung und für die Dichtheitskontrolle. Zusammen mit
   Kanal 1 ist jede Verstopfung einer Bohrung erkennbar.

Drei I2C-Drucksensoren derselben Baureihe haben feste, gleiche Adressen;
gelöst wird das mit den zwei I2C-Bussen des ESP32 plus einem
TCA9548A-Multiplexer (etwa 4 Euro). Festlegung in Etappe M2.

---

## 7. Anstellwinkel

Anforderung: -10 bis +20 Grad, motorisch, absolut gemessen, 0,1 Grad
oder besser, Polare ohne Eingriff.

**Antrieb:** Schrittmotor NEMA17 mit **selbsthemmendem
Schneckengetriebe 1:20**. Schrittweite 1,8 Grad ergibt am Profil
0,09 Grad je Vollschritt, mit Mikroschritten feiner. Selbsthemmung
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
über eine Wellenabflachung, sondern über **zwei Stifte Ø2 mm auf einem
Radius von 25 mm** auf einen fest auf der Welle sitzenden Träger
gesteckt: 0,03 mm Lagestreuung der gedruckten Löcher ergeben
0,07 Grad. Eine Abflachung mit 6 mm Breite und 0,05 mm Spiel ergäbe
dagegen 0,95 Grad und wäre unbrauchbar. Die Streuung gedruckter
Lochpositionen ist **ANNAHME 17** und steht auf der Messliste.

---

## 8. Profilschnittstelle und Wechsel in unter 2 Minuten

- **Welle Ø8 h6 Silberstahl** durch die ganze Spannweite, oben in zwei
  Kugellagern im Messrahmen, unten im Profil endend.
- Auf der Welle sitzt dauerhaft der **Profilträger**: Bund mit
  Planfläche, zwei Stifte Ø2 auf r = 25 mm, obere Endscheibe Ø80.
- Jedes gedruckte Profil hat: Durchgangsbohrung Ø8,2, zwei Stiftlöcher,
  eine Planfläche. **Keine** eigene Endscheibe (das würde je Profil
  etwa 19 g Material und 25 min Druckzeit kosten).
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
  Aussparungen in Boden und Decke, Spalt radial 0,25 mm an r = 40 mm.
  Der Spalt sitzt damit 15 mm hinter der Profilhinterkante und 27 mm
  vor der Vorderkante, also **weit weg von der Saugspitze**. Leckstrom
  gerechnet: 0,38 l/s, also **0,13 % von Q**; der Einfluss auf den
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
| Schnittstelle zum Einlauf und zum Diffusor | quadratischer Flansch 160 x 160 mm, 8 x M3 (Gewindeeinsätze), Zentrierbund 100 x 100 mm +0,15 Spiel, Dichtnut 5,5 x 1,5 für Band 5 x 3 | identisch an beiden Enden, Details in `Schnittstellen.md` |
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
4. **Rauch** nur mit Absaugung und nach Rücksprache mit der Schule
   (Rauchmelder, Raumluft). Nicht empfohlen für den Dauerbetrieb des
   Optimierers.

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
   etwa 8 %). Die Rampen und die Gasgrenze der Firmware bleiben
   unangetastet; der Regler stellt nur Werte innerhalb von `thr_limit`.
5. Abbruch der Messreihe bei: `fault` ungleich `none`, `warn`-Bits für
   Sperrbereiche, Staudruck außerhalb eines Fensters, Kraft über 80 %
   des Messbereichs, Winkelgeber unplausibel, offener Fensterschalter
   (10.3). Abbruch heißt: `stop`, `disable`, Messreihe als unvollständig
   kennzeichnen.

Offene Frage an die Firmware-Sitzung (steht in `Schnittstellen.md`):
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
  "kanal": {"variante": "B", "messstrecke_mm": [100, 100], "aufbau_rev": 1},
  "zustand": {"re_soll": 80000, "re_ist": 80120, "re_streuung": 0.004,
              "v_m_s": 30.4, "q_pa": 554.0, "rho_kg_m3": 1.197,
              "t_c": 21.4, "p_hpa": 1008.2, "rh_pct": 41.0, "nu_m2_s": 1.52e-5},
  "kalibrierung": {"waage": {"datei": "kal/waage_2026-12-08.json",
                             "kennung": "sha256:...", "alter_h": 18.5},
                   "winkel": {"...": "..."}, "staudruck": {"...": "..."}},
  "korrekturen": {"verfahren": "Allen/Vincenti 2D (Barlow/Rae/Pope 10.4)",
                  "lambda_form": 0.40, "sigma": 0.0329,
                  "angewandt": true, "unkorrigiert_mitgeschrieben": true},
  "punkte": [
    {"alpha_soll_grad": -4.0, "alpha_ist_grad": -3.97, "alpha_streuung_grad": 0.008,
     "cl": 0.213, "cd": 0.0151, "cm_c4": -0.094,
     "u_cl": 0.0045, "u_cd": 0.00045, "u_cm": 0.0021,
     "cl_unkorrigiert": 0.228, "cd_waage": 0.0163, "cd_nachlauf": 0.0151,
     "roh": {"zelle_y1_n": 0.0712, "zelle_y2_n": 0.0421, "zelle_x_n": 0.0038,
             "null_vorher": {"...": "..."}, "null_nachher": {"...": "..."}},
     "nachlauf_datei": "nachlauf/alpha_-04.csv",
     "mittelungszeit_s": 5.0, "streuung_cl": 0.0031,
     "flags": []}
  ],
  "software": {"version": "0.1.0", "git": "...", "simulation": false},
  "warnungen": ["Nachlauf nur bis alpha = 14 Grad ausgewertet (Abriss)"]
}
```

`punkte.csv` mit Semikolon und Punkt als Dezimaltrenner, erste Zeile
`sep=;` (wie `docs/Steuerung-API.md` Abschnitt 8):

```
sep=;
alpha_grad;cl;cd;cm;u_cl;u_cd;u_cm;cl_unkorr;cd_waage;cd_nachlauf;re;q_pa;v_m_s;rho;flags
```

Regeln, die das Format erzwingt: Jeder Datensatz trägt die
Kalibrierkennung, die Korrekturen stehen **neben** den unkorrigierten
Werten (nie nur korrigiert), jede Größe hat eine Unsicherheit, und
Simulationsdaten sind als solche gekennzeichnet.

### 10.5 Weboberfläche

Im Stil des vorhandenen Viewers (`web/`, statisch, kein CDN), eigener
Port, Tabs:

| Tab | Inhalt | für Laien verständlich durch |
|---|---|---|
| **Live** | Geschwindigkeit, Staudruck, Re, Dichte, Anstellwinkel, drei Kräfte als Balken mit Messbereichsanzeige, Kamerabild | Balken statt Zahlen, Farbe bei Überlast |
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
                                                    |  Wanddruckbohrungen (4)
                                      Messstrecke 100x100, 280 mm
                 Plexiglasfenster links  |   gedruckte Wand rechts
                                         |   Wanddruckbohrungen (4)
                    Profil c = 40 mm, Spannweite 100 mm, Achse senkrecht
                    obere/untere Endscheibe Ø80, Spalt 0,25 mm
                                         |
                    Nachlauftraverse, Dreharm r = 100 mm, 1 Sonde
                                         |
                       [Diffusor 100x100 -> Ø150, 2theta 9 Grad]
                                         |
                       [Fangsicherung: Stahldrahtgitter Ø150]
                                         |
                       [Kupplung: Silikonhaut, vorhanden]
                                         |
                       [Ventilator, unveraendert]
                                         |
                       [Austrittsdiffusor Ø150 -> Ø220, Aenderungswunsch]

 ueber der Messstrecke: Portal, Pendelwaage (2 x 500 g + 1 x 100 g),
 Schnecke 1:20 + NEMA17 + AS5048A, Wirbelstromdaempfer
```

| Was | Entscheidung | Abschnitt |
|---|---|---|
| Kanalvariante | **B** (Kontraktion 6,25, 2 Siebe, Diffusor 2θ = 9 Grad, Austrittsdiffusor am Ventilator) | 3.1 |
| erreichbare Geschwindigkeit | 12 bis 30,9 m/s, geregelt auf konstante Reynoldszahl | 3.1, 10.2 |
| Profiltiefe | **40 mm** (Abwägung in 3.3, Entscheidung offen: Frage 1) | 3.3 |
| Modellachse | **senkrecht**, Waage hängend darüber | 4.1 |
| Kraftmessung | **K1**: 3 Komponenten, 2 x 500 g + 1 x 100 g, Pendelaufhängung, Stabgelenke | 4.2 |
| Widerstand | **Nachlauftraverse (D4)** als Referenz, Waage als Zweitwert und für den Abriss | 5 |
| Druckmessung | 1 Sensor für den Nachlauf, 1 bis 2 für Staudruck und Dichtheit; **kein** Vielkanalsystem | 5, 6 |
| Geschwindigkeit | Düsen-Wanddruckdifferenz, kalibriert gegen das Totaldruckröhrchen der Traverse | 6 |
| Anstellwinkel | NEMA17 + selbsthemmende Schnecke 1:20, Absolutgeber auf der Welle, Nullpunkt über Hebel und Messschieber | 7 |
| Profilwechsel | Träger mit 2 Stiften r = 25 mm, untere Endscheibe als Dauerteil, 60 bis 90 s | 8 |
| Sicherung | Welle durch das ganze Profil (Formschluss) + Endscheiben + Stahldrahtgitter | 3.7 |
| Fenster | Plexiglas 3 mm links, gedruckte Wand rechts | 9 |
| Wandkorrekturen | Allen/Vincenti 2D, unkorrigierte Werte immer mitgeschrieben, Maßstabsversuch zur Prüfung | 3.3 |
| Vergleichsrechnung | XFOIL, als Vergleich gekennzeichnet | 10.6 |

---

## 12. Kosten

Preise sind Schätzungen mit Stand Dezember 2026, **ANNAHME 23**: ±30 %,
vor der Bestellung prüfen. Quellen: Reichelt, Conrad, Berrybase,
Eckstein, AZ-Delivery, Amazon (Standardbauteile), Mouser oder Digikey
(Sensirion), Modulor oder örtlicher Kunststoffhandel (PMMA), Haberkorn
oder örtlicher Metallhandel (Drahtgewebe).

| Pos | Teil | Anzahl | Einzeln | Summe | Bezug |
|---|---|---|---|---|---|
| 1 | Wägezelle Biegebalken 500 g (z. B. TAL220B, CZL635) | 2 | 10 bis 14 | 24 | Berrybase, Amazon |
| 2 | Wägezelle 100 g (z. B. TAL221) | 1 | 10 bis 15 | 13 | Berrybase, Amazon |
| 3 | HX711-Wandlermodul | 3 | 2 bis 4 | 9 | AZ-Delivery, Eckstein |
| 4 | Differenzdrucksensor ±500 Pa, I2C (Sensirion SDP810-500Pa) | 1 | 30 bis 45 | 38 | Mouser, Digikey |
| 5 | Differenzdrucksensor ±1000 Pa, I2C (z. B. AMS5915-0010-D oder Honeywell ABP2) | 1 | 35 bis 55 | 45 | Mouser, Digikey |
| 6 | Drucksensor ±1000 Pa, günstig (XGZP6847A), als dritter Kanal und Reserve | 1 | 8 bis 14 | 11 | Eckstein, AliExpress |
| 7 | BME280-Modul | 1 | 4 bis 8 | 6 | AZ-Delivery |
| 8 | I2C-Multiplexer TCA9548A | 1 | 4 | 4 | Berrybase |
| 9 | Schrittmotor NEMA17, 0,4 N·m | 2 | 12 bis 18 | 30 | Eckstein, Amazon |
| 10 | Schrittmotortreiber TMC2209 | 2 | 5 bis 8 | 13 | Eckstein |
| 11 | Schneckengetriebesatz 1:20 (Modul 1, Stahl/Messing), alternativ gedruckt | 2 | 10 bis 20 | 30 | Maedler, Amazon |
| 12 | Magnetischer Absolutgeber AS5048A-Modul + Magnet | 1 | 8 bis 15 | 12 | Eckstein, Mouser |
| 13 | Reedkontakt (Fensterschalter) + Referenzschalter optisch | 3 | 2 bis 4 | 9 | Reichelt |
| 14 | Steckernetzteil 12 V / 2 A + DC/DC 5 V + Linearregler 3,3 V | 1 | | 20 | Reichelt |
| 15 | Lochraster, Schraubklemmen, Stiftleisten, Silikonlitze AWG30, Schrumpfschlauch | | | 30 | Reichelt |
| 16 | Silberstahl Ø8 h6, 500 mm | 1 | | 8 | Maedler, Amazon |
| 17 | Kugellager 608 (Welle) und 683 (Kalibrierrolle) | 4 | | 8 | Amazon |
| 18 | Stahldraht Ø0,5 (Pendel), Dyneema 0,2 mm | | | 8 | Angelbedarf |
| 19 | Plexiglas (PMMA) 3 mm, 2 Scheiben 120 x 300 | 1 | | 18 | Modulor, Kunststoffhandel |
| 20 | Edelstahlgewebe Sieb, Draht 0,2 mm, offener Anteil 0,6, 2 Stück 300 x 300 | 1 | | 25 | Haberkorn, Spoerl |
| 21 | Edelstahl-Drahtgitter Fangsicherung, Masche 20 bis 25 mm, Draht 1,2 mm, 250 x 250 | 1 | | 15 | Metallhandel |
| 22 | Edelstahlrohr 1,2 x 0,3 mm (Sonde), Silikonschlauch 2 x 4 mm, 3 m | | | 14 | Modellbau, Laborbedarf |
| 23 | Messingröhrchen Ø1,5 (Wanddruckbohrungen), 10 Stück | | | 6 | Modellbau |
| 24 | Prüfgewichtsatz 1 g bis 200 g (Klasse M2) | 1 | | 22 | Laborbedarf, Amazon |
| 25 | Neodymmagnet + Aluminiumblech (Dämpfer) | | | 6 | Amazon |
| 26 | Moosgummiband 5 x 3 mm selbstklebend, 3 m | | | 6 | Baumarkt |
| 27 | Gewindeeinsätze M3 (etwa 60), Schrauben, Kniehebelspanner (2) | | | 30 | Amazon, Reichelt |
| 28 | Filament PETG und PLA, etwa 1,5 kg | | | 40 | vorhanden oder Bambu |
| | **Summe Messeinrichtung** | | | **etwa 500 Euro** | |
| | davon noch nicht beschafft, Kernbedarf für M1 und M2 | | | etwa 350 Euro | |
| | Kamera (Raspberry-Pi-Kamera oder Webcam), optional | 1 | | 25 bis 60 | |
| | Fester Nachlaufrechen mit 24 günstigen Sensoren, optional, **nicht empfohlen** | | | 260 | |

Einlauf und Diffusor sind nicht enthalten (anderer Auftrag); überwiegend
Filament, geschätzt 1,5 bis 2,5 kg, dazu die Siebe aus Pos. 20.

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
| 9 | Waage: Messrahmen 0,9 kg, mit Drehgestell 1,2 kg; Zellensteifigkeit 10 N/mm (500 g) bzw. 3 N/mm (100 g) | aus der Nenndurchbiegung handelsüblicher Zellen geschätzt; Eigenfrequenzen am Aufbau nachmessen |
| 10 | Fanggitterdraht R_e = 400 MPa, 5 Drähte tragen, Membranwirkung | unlegierter Stahldraht; Nachweis ist eine Abschätzung, kein Versuch |
| 11 | Geräuschpegel des Kanals | nicht gemessen; bei der Inbetriebnahme abschätzen, Gehörschutz bereitlegen |
| 12 | Druckzeit eines Profils 45 bis 75 min | begründet die Entscheidung gegen den Vielkanalrechen; beim ersten Profil messen |
| 13 | Schlauchleitung zur Drucksonde dämpft über etwa 50 Hz | nur für das relative Turbulenzmaß wichtig, nicht für Mittelwerte |
| 14 | Stumpfes Totaldruckröhrchen: Fehler unter 0,5 % bis 10 Grad Schräganströmung | Literaturwert für Pitotröhrchen; gegen die Düsenrechnung gegenprüfen |
| 15 | BME280: ±1 hPa, ±0,5 K, ±3 % r. F. | Datenblatt prüfen; Dichte daraus auf 0,3 % |
| 16 | AS5048A: 14 bit, Nichtlinearität klein gegen 0,1 Grad nach Kennlinienkalibrierung | Datenblatt prüfen, Kennlinie selbst aufnehmen (Hebel und Messschieber) |
| 17 | Lagestreuung gedruckter Stiftlöcher 0,03 mm von Teil zu Teil | bestimmt die Winkelwiederholbarkeit und damit die c_l-Wiederholbarkeit; an 5 Trägern messen |
| 18 | Einfluss des Endspalts 0,25 mm auf den Auftrieb unter 1 % | Leckstrom gerechnet 0,13 % von Q; einmal mit abgeklebtem Spalt gegenmessen |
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

---

## 14. Messliste und Beschaffungsliste

**Was ich messen muss (Werte, die noch ANNAHME sind):**

| Nr | Zu messen | Womit | Wofür |
|---|---|---|---|
| 1 | Masse und Abmessungen der gelieferten Wägezellen, Nenndurchbiegung, Datenblattfehler | Datenblatt, Messschieber | Eigenfrequenz, Unsicherheit (ANNAHME 9, 24) |
| 2 | Nullpunktdrift und Rauschen der Waage über 30 min bei stehendem Ventilator | fertiger Messknoten | ANNAHME 25, bestimmt die Wiederholbarkeit |
| 3 | Übersprechen: reine Auftriebslast auflegen, Widerstandsachse ablesen | Kalibriervorrichtung, Gewichte | ANNAHME 26, entscheidet über K1 oder K2 |
| 4 | Lagestreuung der Stiftlöcher an 5 gedruckten Profilträgern | Messschieber | ANNAHME 17, Winkelwiederholbarkeit |
| 5 | Kennlinie des Winkelgebers an 10 Winkeln | Hebel 100 mm + Messschieber | ANNAHME 16 |
| 6 | Geschwindigkeitsprofil und Gleichförmigkeit der leeren Messstrecke | Traverse mit Totaldrucksonde | Kalibrierung des Düsendrucks, ANNAHME 3, 20 |
| 7 | Nachlaufbreite und maximales Defizit beim ersten Profil | Traverse | ANNAHME 8, Punktzahl der Traverse |
| 8 | Dichtheit: Unterdruck in der Messstrecke mit und ohne abgeklebte Fugen | dritter Druckkanal | Leckage |
| 9 | Druckzeit und Masse des ersten Profils | Drucker, Feinwaage | ANNAHME 12, 28 |
| 10 | Eigenfrequenzen der Waage: Ventilator langsam hochfahren, Streuung über der Drehzahl aufzeichnen | Messknoten | ANNAHME 9, Resonanzprüfung |
| 11 | Geräuschpegel bei 20 und 30 m/s | Handy-App | ANNAHME 11, Gehörschutz |
| 12 | Einfluss des Endspalts: ein Messpunkt mit abgeklebtem Spalt | Klebeband | ANNAHME 18 |

**Was ich beschaffen muss:** Abschnitt 12, Pos. 1 bis 28. Die
zeitkritischen Teile zuerst, weil sie aus dem Ausland kommen können:
Sensirion-Drucksensor (Pos. 4), Drucksensor ±1000 Pa (Pos. 5),
Edelstahlgewebe (Pos. 20), Schneckengetriebe (Pos. 11),
Prüfgewichte (Pos. 24).

**Was ich beschaffen muss, ohne dass Geld fließt:** NASA TP-2969
(Profilkoordinaten, öffentlich beim NASA Technical Reports Server) und
die UIUC-Messdaten des Vergleichsprofils.

**SLS bei Xometry wird nicht gebraucht.** Alle Teile der
Messeinrichtung sind FDM-tauglich (PETG, PLA); die Welle, die Lager,
die Siebe, das Drahtgitter und das Plexiglas sind Kaufteile. Das war ein
ausdrückliches Ziel.

---

## 15. Offene Entscheidungen

Diese Fragen entscheiden über Geometrie, Bestellungen oder Aufwand und
sollten vor Etappe M1 beantwortet sein. Zu jeder steht meine Empfehlung
dabei; wo ich allein entscheiden kann, habe ich es getan und es in
Abschnitt 11 eingetragen.

**1. Profiltiefe: 50, 40 oder 30 mm?**
Abwägung in Abschnitt 3.3. Meine Empfehlung ist **40 mm**: Re 8,4·10⁴
(oberhalb des kritischen Bereichs der laminaren Ablöseblase),
Auftriebskorrektur 6,7 % statt 10,3 %, projizierte Versperrung bei
α = 20 Grad 18 % statt 23 %. Mit 50 mm bekommen wir die beste
Reynoldszahl und die größten Kräfte, zahlen aber mit einer
Wandkorrektur, die größer ist als alle Messfehler zusammen und am Rand
ihres Gültigkeitsbereichs liegt. Mit 30 mm sind die Korrekturen
unkritisch, aber Re = 6,3·10⁴ ist schon in dem Bereich, in dem Polaren
hysteretisch werden. Das ist deine Vorgabe (50 mm), deshalb frage ich.

**2. Darf der Ventilator einen Austrittsdiffusor bekommen?**
Ein gedrucktes Kegelstück Ø150 auf Ø220, 250 mm lang, hinter dem
bestehenden Schutzgitter, auf **eigenen Füßen** und über eine weiche
Manschette angeschlossen, also **ohne Eingriff in den Ventilator, ohne
zusätzliche Masse auf den Dämpfern und ohne neuen Kipp- oder
Schwingungsnachweis**. Gewinn: 2,6 m/s mehr (30,9 statt 28,3 m/s) und
15 W weniger Motorleistung. Kosten: etwa 350 g Filament und 250 mm
Baulänge. Meine Empfehlung: **ja**. Details in `Schnittstellen.md`.

**3. Wie viel Platz steht zur Verfügung?**
Variante B braucht **1672 mm** Länge, Variante D (bessere Strömungsgüte,
Kontraktion 9) 1774 mm, Variante A ohne Austrittsdiffusor 1423 mm,
Variante C 1205 mm. Die Bauhöhe ist etwa **600 mm** über der
Tischplatte (Kanalachse 169 mm wie beim Ventilator, darüber das Portal
mit der Pendelwaage), die Breite etwa 400 mm. Meine Empfehlung: **B**,
und **D**, wenn 1,8 m vorhanden sind und die Beruhigungskammer
300 x 300 mm nicht stört, weil D die Strömungsgüte erkennbar verbessert
und nichts an Geschwindigkeit kostet. Was ist auf dem Tisch möglich?

**4. Wer baut Einlauf und Diffusor?**
Ohne sie gibt es keinen Kanal, und sie sind derzeit niemandem
zugeordnet. Ich habe ihre Schnittstellen und ihr Druckbudget
festgelegt (3.1, `Schnittstellen.md`). Soll ich sie in einer späteren
Etappe (M5) mitkonstruieren, oder übernimmt das eine andere Sitzung?
Meine Empfehlung: **ich mache sie in M5**, weil der Diffusorverlust und
die Düsenkalibrierung direkt in meine Messkette hineinwirken.

**5. Widerstandsmessung: Waage und Nachlauf, oder erst nur eines?**
Meine Empfehlung: **beides von Anfang an**. Der Nachlauf kostet
60 Euro und liefert die belastbaren Zahlen (2,2 %), die Waage liefert
den Abriss und den unabhängigen Vergleich. Ob die Waage den Widerstand
überhaupt kann, steht erst nach der Kalibrierung fest (2,9 % bis 25 %,
Abschnitt 4.2). Ohne den Nachlauf hätten wir dann keine Rückfallebene
und müssten mitten im Projekt umbauen.

**6. Nachlauf: Traverse mit einer Sonde oder fester Rechen?**
Meine Empfehlung: **Traverse** (Abschnitt 5): 60 statt 260 Euro,
0,16 statt 1,5 mm Ortsauflösung, keine 24 Sensoren mit 24 Kennlinien,
und sie vermisst zusätzlich die leere Messstrecke. Der Rechen ist
3-mal schneller, aber die Messzeit ist nicht der Engpass (die Druckzeit
eines Profils ist 45 bis 75 min). Einverstanden, oder ist dir
Messgeschwindigkeit wichtiger?

**7. Budgetrahmen?**
Abschnitt 12 kommt auf **etwa 500 Euro** für die ganze Messeinrichtung,
davon etwa 350 Euro kurzfristig. Gibt es eine Obergrenze? Zwei Posten
sind verzichtbar und lassen sich ersetzen: die beiden guten
Drucksensoren (83 Euro) durch günstige Module (22 Euro, dann 1 % vom
Messbereich statt 0,3 %, also c_d-Unsicherheit 4 statt 2,2 %) und die
Schneckengetriebe (30 Euro) durch gedruckte (dann Verschleiß und
jährlicher Austausch).

**8. Startprofil: NASA SC(2)-0712 als Start und SD7003 (oder E387) als
Maßstab?**
Begründung in 10.7, einschließlich der ehrlichen Feststellung, dass das
superkritische Profil bei Re 8·10⁴ schlecht abschneiden wird und genau
das der Sinn der Sache ist. Echte A320-Koordinaten sind nicht
veröffentlicht; ich will nichts einbauen, dessen Herkunft wir nicht
belegen können. Einverstanden?

**9. Welche Reynoldszahl ist der Arbeitspunkt des Optimierers?**
Meine Empfehlung: **Re = 8·10⁴ konstant** (bei c = 40 mm also 30,4 m/s)
als Hauptpunkt, dazu eine zweite Polare bei Re = 5·10⁴ (19 m/s) für
jedes Profil, das in die engere Wahl kommt. Geregelt wird auf konstante
Reynoldszahl, nicht auf konstanten Staudruck (10.2). Reicht ein
Arbeitspunkt, oder soll der Optimierer über zwei Reynoldszahlen
bewerten? Das verdoppelt die Messzeit je Profil.

**10. Messrechner: Raspberry Pi (der mit dem Viewer) oder Laptop?**
Meine Empfehlung: **Raspberry Pi**, als zweiter Dienst neben dem
Viewer, mit eigenem Port. Dann läuft die Anlage unbeaufsichtigt weiter
und ist im Schulnetz immer erreichbar. Voraussetzung: XFOIL lässt sich
dort übersetzen (gfortran, sollte gehen, in M3 zu prüfen). Soll es
stattdessen ein Laptop sein, ändert sich nichts außer dem
Installationsweg.

**11. Kamera jetzt oder später?**
25 bis 60 Euro, in der Oberfläche das Wirkungsvollste für die
Vorführung ("alles muss sichtbar sein"). Meine Empfehlung: **in M3
vorsehen, in M1 nur die Halterung und das Fenster dafür einplanen.**

**12. Wanddruckbohrungen für den Auftrieb ohne Waage: vorbereiten?**
Zwei Reihen mit je 12 Bohrungen in Decke und Boden kosten im CAD
nichts, aber sie brauchen 24 Druckkanäle, um nutzbar zu sein. Meine
Empfehlung: **Bohrungen in M1 anlegen und mit Stopfen verschließen**,
Nutzung erst, wenn die Waagenwerte angezweifelt werden. Dann ist der
Umbau ein Druckumschalter und keine neue Messstrecke.

**13. Prüfmodus des Ventilators (6600 1/min, 37 m/s): wird er gebraucht?**
Meine Empfehlung: **nein, niemals im Messbetrieb.** Der Messrechner
soll `test_mode` nicht einmal anbieten. 30,9 m/s bei Nenndrehzahl
genügen, und die Gasgrenze ist in Stufe 1 die einzige
Drehzahlbegrenzung, die es gibt. Einverstanden?

**14. Termine und Reihenfolge.**
Reihenfolge, die ich vorschlage: M1 Mechanik (Messstrecke, Waage,
Winkelantrieb, Profilhalter, Kalibriervorrichtung, Fangsicherung,
Prüfskript), parallel die Bestellungen aus Abschnitt 12; M2 Elektronik
und Firmware des Messknotens; M3 Messrechner und Oberfläche mit
Simulationsbetrieb (vorführbar ohne Hardware); M4 Doku; M5 Einlauf und
Diffusor (siehe Frage 4). Wann muss was vorführbar sein, und wann
können die Bestellungen raus?

---

## 16. Quellen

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

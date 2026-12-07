# Auslegungsbericht: Axialventilator fuer Schul-Windkanal

Dieser Bericht dokumentiert die vollstaendige Handrechnung (keine CFD) fuer
den Axialventilator am Ende eines saugenden Eiffel-Windkanals. Alle
Annahmen sind mit **ANNAHME** markiert und werden begruendet. Alle hier
hergeleiteten Zahlenwerte stehen als benannte Parameter in
`params/parameters.py` und werden von dort in die Bauteilskripte
uebernommen - dieser Bericht und der Code verwenden dieselben Symbole.

## 1. Auslegungspunkt und Randbedingungen

> **Rev. 3** (Motor und Gewicht): realer Motor D-Power BULLET 4108-320 mit
> integriertem Regler (Abschnitt 8), Kuehlluftweg durch den Nabenraum,
> groesserer Kabelkanal, erleichterte SLS-Teile (Abschnitt 12), Ansteuerung
> und Messkette mit ESP32 (Abschnitt 13). Aerodynamik unveraendert.
> Nachtrag: Schwingungsentkopplung (TPU-Faltenbalg mit innenliegendem
> Gummiband, Daempferfuesse) und Sensorhalter (Abschnitt 16).
>
> **Rev. 2** (Design-Review, `docs/Design-Review.md`): Die Abschnitte 1-8,
> 10-12, 14 und 15 wurden neu gerechnet. Rev. 1 erreichte nach Nachrechnung
> an der Geometrie nur ca. 34 Pa (Stator spiegelverkehrt, Rotor zu wenig
> Solidity/Woelbung, Minderumlenkung und Spaltverlust nicht beruecksichtigt).

| Groesse | Symbol | Wert | Herkunft |
|---|---|---|---|
| Luftdichte | ρ | 1,20 kg/m³ | Vorgabe (20 °C) |
| Volumenstrom | Q | 0,30 m³/s | Vorgabe |
| Totaldruckerhoehung | Δp_t | 250 Pa | Vorgabe |
| Kanal-Innendurchmesser | D_Kanal | 150 mm | Vorgabe |
| Spitzenspiel (radial) | δ_tip | 0,75 mm | Vorgabe |
| Nabendurchmesser | D_Nabe | 60 mm | **ANNAHME**, s. Abschnitt 2 (Rev. 1: 56 mm) |
| Drehzahl | n | 5500 1/min | **ANNAHME**, s. Abschnitt 2 |
| Drehrichtung | — | im Uhrzeigersinn, von der Einlaufseite gesehen | **Festlegung** (`ROTATION_SIGN = +1`); Rev. 1 hatte keine |

## 2. Wahl von Nabendurchmesser und Drehzahl

Die Vorgabe nennt D_Nabe ≈ 50 mm (45-60 mm erlaubt) und n ≈ 4700 1/min
(4000-6000 1/min erlaubt), beide "begruendet anpassbar". Mit dem
Potentialwirbel-Drallgesetz (Abschnitt 4) ist die spezifische Rotorarbeit
w = ω·K auf jedem Radius gleich, die Drallaenderung waechst aber zur Nabe
hin wie ΔC_u(r) = K/r, waehrend U(r) = ω·r nur linear waechst. Fuer eine
positive Relativabstroemung (β2 > 0) an der Nabe muss K < ω·r_Nabe² sein;
fuer ein gut belastbares Nabenprofil braucht es eine deutliche Marge.

- **ANNAHME 1:** D_Nabe = **60 mm** (obere Grenze der Spanne). Rev. 1 hatte
  56 mm mit 6 % Marge gerechnet; mit dem in Rev. 1 vergessenen Spaltverlust
  (Abschnitt 4) waeren es nur noch 1,8 % gewesen (β2,Nabe = 0,8°, Umlenkung
  an der Nabe 38° - mit einem Profil praktisch nicht erreichbar).
- **ANNAHME 2:** n = 5500 1/min (oberer Bereich), unveraendert.

Mit diesen Werten ist K = 0,4432 m²/s gegenueber der Grenze
ω·r_Nabe² = 0,5184 m²/s um **14,5 %** kleiner, β2 an der Nabe 6,9°.

## 3. Kanalgeometrie

- r_Nabe = 30,00 mm, r_tip = 74,25 mm (Kanal-ID − 2·δ_tip) → ν = 0,404
- A = π·(r_tip² − r_Nabe²) = **0,014492 m²**
- C_a = Q/A = **20,70 m/s** (radial konstant angenommen)
- ω = 2π·5500/60 = **575,96 rad/s**

## 4. Drallverteilung und radiale Schnitte

Gewaehlt: **Potentialwirbel** C_u·r = K (radiales Gleichgewicht bei
konstanter Axialgeschwindigkeit, jede Stromlinie erhaelt dieselbe Arbeit;
Eck, Dixon). Fuenf Schnitte mit gleicher Ringflaeche.

Benoetigte Eulerarbeit: w = Δp_t / (ρ·η_aero), mit
η_aero = η_h − Δη_Spalt = 0,85 − 2·δ_tip/h = 0,85 − 2·0,75/44,25 = **0,816**
(**ANNAHME** η_h = 0,85 fuer Profil- und Sekundaerverluste; Spaltabschlag
"2 Prozentpunkte je Prozent δ/h", Faustregel nach Lakshminarayana).
Rev. 1 rechnete ohne Spaltabschlag.

w = 250 / (1,2·0,816) = **255,3 J/kg**, K = w/ω = **0,4432 m²/s**

| Schnitt | r [mm] | U [m/s] | ΔC_u [m/s] | α2 [°] |
|---|---|---|---|---|
| 1 (Nabe) | 30,00 | 17,28 | 14,77 | 35,5 |
| 2 | 45,31 | 26,10 | 9,78 | 25,3 |
| 3 | 56,63 | 32,61 | 7,83 | 20,7 |
| 4 | 66,03 | 38,03 | 6,71 | 18,0 |
| 5 (Spitze) | 74,25 | 42,76 | 5,97 | 16,1 |

## 5. Geschwindigkeitsdreiecke Rotor

Drallfreier Eintritt. β1 = atan(U/C_a), β2 = atan((U − ΔC_u)/C_a), von der
Achse gemessen.

| Schnitt | β1 [°] | β2 [°] | W1 [m/s] | W2 [m/s] | de Haller W2/W1 |
|---|---|---|---|---|---|
| 1 | 39,85 | 6,90 | 26,96 | 20,85 | **0,773** |
| 2 | 51,58 | 38,25 | 33,31 | 26,36 | **0,791** |
| 3 | 57,60 | 50,13 | 38,63 | 32,29 | **0,836** |
| 4 | 61,44 | 56,54 | 43,30 | 37,54 | **0,867** |
| 5 | 64,17 | 60,64 | 47,51 | 42,22 | **0,889** |

de Haller ≥ 0,72 an allen Schnitten (knappste Stelle Nabe, 7 % Marge).

## 6. Rotorschaufel: Profil, Sehne, Woelbung, Staffelung, Verwindung

**Schaufelzahl Z = 9**, **Solidity** linear ueber r von **1,30 (Nabe) auf
0,70 (Spitze)** (uebliche Werte; Rev. 1: 0,97 → 0,27). Die Sehne folgt aus
c = σ·2πr/Z und **nimmt zur Spitze hin zu** (27 → 37 mm).

**Profil (ANNAHME):** Kreisbogen-Skelettlinie mit NACA-4-Ziffern-
Dickenverteilung (runde Nase), t/c = 10 % (Nabe) → 7 % (Spitze),
Hinterkante 1,0 mm (SLS-Mindestwand). Re = W̄1·c̄/ν = 37,9·0,0345/1,516·10⁻⁵
≈ **8,6·10⁴**.

**Metallwinkel mit Minderumlenkung (Carter):** Die Stroemung verlaesst das
Gitter nicht unter dem Metallwinkel κ2, sondern um δ = m·θ/√σ
(m = 0,23 + κ2/500) weniger umgelenkt. Der Austrittsmetallwinkel wird
iterativ so bestimmt, dass β2 erreicht wird: κ2 = β2 − δ. Eintritt
κ1 = β1 (Inzidenz 0). Rev. 1 setzte κ2 = β2 und erreichte damit nur 58 %
der Arbeit.

| Schnitt | c [mm] | σ | κ1 [°] | κ2 [°] | δ [°] | Staffelung ξ [°] | Woelbung θ [°] | t/c | Lieblein D |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 27,2 | 1,300 | 39,9 | −1,6 | 8,5 | 19,1 | 41,4 | 0,100 | **0,437** |
| 2 | 34,6 | 1,092 | 51,6 | 33,0 | 5,3 | 42,3 | 18,6 | 0,090 | 0,343 |
| 3 | 37,1 | 0,939 | 57,6 | 46,4 | 3,7 | 52,0 | 11,2 | 0,082 | 0,272 |
| 4 | 37,4 | 0,811 | 61,4 | 53,6 | 2,9 | 57,5 | 7,8 | 0,076 | 0,229 |
| 5 | 36,3 | 0,700 | 64,2 | 58,1 | 2,5 | 61,2 | 6,0 | 0,070 | 0,201 |

**Verwindung** (Staffelung Spitze − Nabe): **42,0°**.
Diffusionszahl D = 1 − W2/W1 + ΔC_u/(2σW1) < 0,45 an allen Schnitten
(Rev. 1: 0,52 an der Nabe).

**Geometrie:** Die Schnitte werden auf **Zylinderflaechen** r = const
abgewickelt (s = r·φ) und im Flaechenschwerpunkt radial gestapelt; ein
B-Spline-Loft durch 5 Schnitte plus je einen Verlaengerungsschnitt ergibt
zwei glatte Profilflaechen. Die Spitze wird mit dem exakten Zylinder
r_tip = 74,25 mm beschnitten (Rev. 1: Ebene → Spiel nur 0,32 mm an VK/HK).
Fuss: Plattform (Aussenflaeche = Nabenzylinder r = 30) mit
Schwalbenschwanz in einer axialen Nut der Nabe.

## 7. Statorschaufel (Leitrad)

Der Stator nimmt den Drall vollstaendig heraus (α3 = 0). **Schaufelzahl
Z = 13** (teilerfremd zu 9), Solidity 1,35 → 0,80. **Orientierung:** Der
Eintrittsmetallwinkel κ1 = α2 liegt **in Drehrichtung des Rotors** (der
Rotor schleppt die Luft in Drehrichtung mit). In Rev. 1 waren Rotor und
Stator mit demselben Staffelungsvorzeichen erzeugt; damit lag die
Inzidenz bei 21-64°. Der Austrittsmetallwinkel wird mit Carter (m = 0,23)
ueberumgelenkt (κ2 < 0), damit die Abstroemung axial wird.

| Schnitt | c [mm] | σ | κ1 = α2 [°] | κ2 [°] | ξ [°] | θ [°] | C2 [m/s] | de Haller C3/C2 | D |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 19,6 | 1,350 | 35,5 | −9,7 | 12,9 | 45,2 | 25,43 | 0,814 | 0,401 |
| 2 | 25,4 | 1,160 | 25,3 | −7,4 | 8,9 | 32,7 | 22,90 | 0,904 | 0,280 |
| 3 | 27,9 | 1,019 | 20,7 | −6,6 | 7,1 | 27,3 | 22,13 | 0,935 | 0,238 |
| 4 | 28,8 | 0,902 | 18,0 | −6,2 | 5,9 | 24,1 | 21,76 | 0,951 | 0,220 |
| 5 | 28,7 | 0,800 | 16,1 | −6,0 | 5,1 | 22,1 | 21,54 | 0,961 | 0,212 |

Profil wie Rotor (NACA-4-Dicke, t/c = 10 %, Hinterkante 0,8 mm). Die
Leitungen laufen nicht durch eine Leitschaufel (Rev. 1: 4-mm-Kanal in
2 mm dicker Schaufel), sondern durch eine eigene **Kabelstrebe**
(symmetrisches Profil in der drallfreien Zone hinter dem Leitrad;
Rev. 3: Sehne 50 mm, t/c = 0,24, Langloch 5,5 x 22 mm, s. Abschnitt 8).

## 8. Leistungsbilanz, Wirkungsgrad, Motorwahl

P_fluid = Δp_t·Q = **75,0 W**.

η_Vent = η_aero · η_Rest = 0,816 · 0,78 = **0,637**, mit **ANNAHME**
η_Rest = 0,78 fuer Rauheit (FDM/SLS), Radseiten-/Gehaeusereibung und
Austrittsverluste (Rev. 1: η_h·η_Massstab = 0,85·0,75 = 0,64; der
Spaltverlust ist jetzt explizit in η_aero, der Rest entsprechend kleiner,
das Produkt praktisch unveraendert).

P_Welle = 75,0/0,637 = **117,8 W**; η_Motor = 0,80 inkl. integriertem Regler (**ANNAHME**) →
P_el = **147,3 W**. Bei 1,2-facher Drehzahl (P ~ n³): P_Welle = 203,6 W,
P_el = 254,5 W.

### Motorwahl (Rev. 3)

Rev. 2 nahm einen "T-Motor MN2806 KV300" an. Diese Variante gibt es nicht
(nur KV400/KV650), und der MN2806 hat nur ca. 190-220 W fuer 180 s,
keine Dauerleistung. Rev. 3 verwendet den **gekauften** Motor (2 Stueck,
einer als Ersatz):

| Groesse | **D-Power BULLET 4108-320** (Art.-Nr. BT4108320) |
|---|---|
| Bauart | Aussenlaeufer mit **integriertem Regler** im Gehaeuse ("Motor & Regler System") |
| KV | 320 1/min/V |
| Betrieb | 2-6S (7,4-22,2 V Nennspannung) |
| Dauerstrom / max. Leistung | 40 A / 630 W |
| Gehaeuse | Ø47 mm x 35,9 mm, Welle Ø4 mm |
| Stator | Ø40,6 mm, Hoehe 8 mm, 24 Nuten, 22 Pole (11 Polpaare) |
| Masse | 196 g inkl. Kabel; Motor- und Signalkabel je 600 mm |
| Bedienung | Reverse-Schalter (Drehrichtung), Flash-Anschluss an der Gehaeuseunterseite |

**Datenquelle:** Haendlerangaben D-Power / Derkum Modellbau (Artikel
BT4108320). Ein Massblatt liegt nicht vor. **Nicht angegeben und deshalb
als ANNAHME parametriert** (`params.MOTOR`, bis zur Messung, Anleitung in
`README.md` "Motor vermessen"): Lochbild der Grundplatte (4x M3,
Lochkreis 25), Befestigung an der Glocke (4x M3, Lochkreis 19),
Einschraubtiefen (3 mm), Laenge des stehenden hinteren Gehaeuseteils mit
Regler (12 mm), Wellenueberstand vorn (15 mm), Lage von Flash-Anschluss
und Reverse-Schalter (Radius 5 mm), Innenwiderstand (0,05 Ω).

**Leistungsreserve:** P_el = 147 W im Nennpunkt, 255 W bei 1,2-facher
Drehzahl, also 23 % bzw. 40 % der Maximalleistung 630 W. Strom bei 24 V:
6,1 A bzw. 10,6 A, das sind 15 % bzw. 27 % des Dauerstroms 40 A.

**Versorgung 24 V:** 6S hat 22,2 V Nennspannung und 25,2 V Ladeschluss
(4,2 V/Zelle). Ein 24-V-Netzteil liegt innerhalb des Bereichs, den der
Regler im Akkubetrieb ohnehin sieht (24 V ≤ 25,2 V). Netzteil 24 V,
≥ 15 A (360 W): Reserve gegen den Anlaufstrom und die 10,6 A bei 1,2 n.
**Hinweis:** Die Haendlerangabe "bis 22,2 V" ist die 6S-Nennspannung.
Ein dauerhafter Betrieb bei 24 V entspricht einem zu ca. 80 % geladenen
6S-Akku. Vor dem Erstlauf mit dem Haendler abklaeren, dass das zulaessig
ist; Alternative: 22,2-V-Netzteil (Gasstellung dann 77 %).

**Gasstellung bei 5500 1/min:** 5500 / (320 · 24 V) = **71,6 %**
(Vorgabe 70-85 %), entsprechend ca. 1716 µs Servo-Impuls bei
1000-2000 µs. Unter Last liegt sie hoeher (Schlupf, Spannungsabfall); das
gleicht die Drehzahlregelung (Abschnitt 13) aus. 1,2-fache Drehzahl:
6600/320 = 20,6 V Gegenspannung + 0,05 Ω · 10,6 A ≈ 21,2 V < 24 V
→ erreichbar bei ca. 88 % Gas.

**Kuehlung im Nabenraum (wichtig):** Der Regler sitzt im Motorgehaeuse und
damit im Raum, den Nabenmantel, Deckplatte und Statornabe einschliessen.
Rev. 3 sieht dafuer einen Kuehlluftweg vor (naechster Abschnitt). Die
Verlustleistung ist trotzdem nur abgeschaetzt. **Beim Probelauf Temperatur
messen** (Thermoelement oder IR-Sensor an der Motorunterseite bzw. am
Motoradapter, durch die Statornabe gefuehrt): Bei mehr als 60 °C am
Motoradapter abschalten; PETG erweicht ab ca. 75-80 °C. Dann den
Motoradapter aus ASA oder PA12 fertigen und die Kuehlluftoeffnungen
vergroessern.

### Kuehlluftweg durch den Nabenraum (Rev. 3)

Prinzip: Der statische Druck steigt durch das Leitrad. An der Nabe hinter
dem Leitrad (p3) ist er hoeher als an der Nabe zwischen Rotor und Leitrad
(p2). Diese Differenz treibt Luft rueckwaerts durch die hohle Nabe:

1. **Eintritt:** 8 radiale Bohrungen Ø6 in die Statornabe zwischen Leitrad
   und Kabelstrebe (eigene 10-mm-Zone).
2. Durch die Statornabenbohrung Ø32 nach vorn, durch das Mittelfenster
   Ø16 des Motoradapters.
3. Unter der **Motorunterseite (Regler)** radial nach aussen durch den
   3-mm-Spalt zwischen den vier Auflageaugen.
4. Zwischen Glocke (Ø47) und Nabenmantel (Ø57) nach vorn, ueber die
   ganze Glockenlaenge.
5. **Austritt:** 8 Bohrungen Ø4 im Nabenmantel direkt hinter der
   Deckplatte und der 1,5-mm-Spalt zwischen Mantelende und Statornabe,
   beide auf Druck p2.

Abschaetzung (Nabenschnitt, Abschnitt 7): p3 − p2 ≈ ½ρ(C2² − C3²)·0,8 =
½·1,2·(25,4² − 20,7²)·0,8 ≈ **105 Pa**. Querschnitte in Reihe:
Eintritt 226 mm², Fenster 201 mm² minus Kabel ≈ 155 mm², Spalt unter dem
Motor 347 mm², Austritt 100 + 264 mm². Daraus wirksamer Querschnitt
≈ 114 mm², mit Ausflusszahl 0,6 → 68 mm². Kuehlluftstrom
Q_K = 68·10⁻⁶ m² · √(2·105/1,2) m/s ≈ **0,9 l/s**. Die Fliehkraftwirkung
der mitdrehenden Luft im Mantel foerdert zusaetzlich nach aussen; sie ist
nicht eingerechnet.

Erwaermung der Kuehlluft bei konservativ 29 W Verlust (η_Motor+Regler =
0,8 bei 147 W): ΔT = 29 W / (1,2 · 1005 · 0,0009) ≈ **27 K**. Das ist
vertretbar. Ohne Luftweg waere der Raum geschlossen und die Waerme koennte
nur ueber den schlecht leitenden PA12-Mantel abgegeben werden.

**Einfluss auf die Aerodynamik:** Der Kuehlluftstrom ist 0,3 % des
Hauptstroms und umstroemt das Leitrad rueckwaerts (Leckage). Leistungs-
verlust ≈ Q_K · (p3 − p2) = 0,0009 · 105 ≈ 0,1 W von 75 W Nutzleistung,
das entspricht **< 0,5 Pa**. Die Ein- und Austrittsgeschwindigkeiten
(ca. 4 bzw. 2,5 m/s gegen 21 m/s Hauptstroemung) stoeren nur die
Grenzschicht an der Nabe. Gesamtwirkung deutlich unter 1 % der
Druckerhoehung.

### Kabelfuehrung und Kabelstrebe (Rev. 3)

Durch die Kabelstrebe laufen jetzt (statt drei Motorphasen):

- 2 Versorgungsleitungen, ausgelegt fuer 40 A Dauerstrom: **3,3 mm²
  (AWG 12) Silikon**, Aussen-Ø ca. 4,4 mm. Mindestens 2,5 mm²
  verwenden. Im Betrieb fliessen nur 6-11 A; Spannungsabfall ueber
  2 x 0,6 m AWG 12 bei 11 A ca. 0,07 V. Sind die mitgelieferten 600-mm-
  Leitungen duenner, ist der Kanal entsprechend weniger gefuellt.
- 1 Signalkabel (3 Adern, Servo-Kabel, ca. Ø3,2 als Rundquerschnitt)
- 1 Hall-Sensor-Kabel (3 Adern, ca. Ø3,0)

Kabelquerschnitt zusammen 46 mm². Der Kanal ist deshalb ein **Langloch
5,5 x 22 mm** (114 mm², Fuellgrad 40 %, Rev. 2: Bohrung Ø4,5 = 16 mm²).
Damit das Langloch mit ≥ 1,6 mm Wand umschlossen bleibt, ist die Strebe
groesser: Sehne 40 → **50 mm**, t/c 0,20 → **0,24** (Restwand min.
1,9 mm, vom Pruefskript gerechnet).

Stroemungsverlust der Strebe (Widerstandsbeiwert nach Hoerner
c_W = 2c_f(1 + 2t/c + 60(t/c)⁴), c_f = 0,074·Re^−0,2, Anstroemung
C3 = 20,7 m/s): Rev. 2 c_W = 0,025, Δp ≈ 0,8 Pa; Rev. 3 c_W = 0,027,
Δp ≈ **1,1 Pa**. Mehrverlust ca. 0,3 Pa (0,1 % von 250 Pa).
Versperrung des Ringquerschnitts 3,7 % statt 2,4 %, lokal hinter dem
Leitrad in der drallfreien Zone. Die Strebe liegt dort, wo die
Stroemung schon drallfrei ist; der Einfluss ist vernachlaessigbar.

## 9. Containment: Energieabschaetzung (keine normative Nachweisrechnung)

Ueberdrehzahl fuer die Abschaetzung: n_1,2 = 1,2·5500 = 6600 1/min,
ω_1,2 = **691,15 rad/s**.

**Abgerissene Schaufel** (Rev. 2, mit Plattform und Fuss, **aus dem
CAD-Modell**): m = 4,88 g, Schwerpunktradius r_cg = 45,9 mm.

v = 691,15 · 0,0459 = 31,7 m/s, E_Schaufel = ½·0,00488·31,7² ≈ **2,45 J**

**Abgerissenes Nabensegment** (1/9 der Nabe 67,23 g = 7,47 g,
konservativ auf r = r_Nabe = 30 mm): v = 20,7 m/s, E ≈ 1,61 J.

Massgebend: **E_max ≈ 2,45 J** (Rev. 1: 1,76 J; die neue Schaufel ist
wegen hoeherer Solidity und Plattform 2,5-mal so schwer).

**Grobe Abschaetzung der Durchschlagfestigkeit** des verzinkten
Stahlblechs (R_m ≈ 300 MPa, τ ≈ 180 MPa, **ANNAHME** DX51D+Z-aehnlich) mit
Scherstanz-Modell, Kontaktdurchmesser d ≈ 10 mm, Versagensweg 2·t:

| Blechdicke t | F_scher = τ·π·d·t | E_aufgenommen ≈ F·2t | Faktor zu 2,45 J |
|---|---|---|---|
| 0,50 mm (Rev. 1) | 2827 N | 2,8 J | 1,15 - zu knapp |
| **0,75 mm (Rev. 2)** | **4241 N** | **6,4 J** | **2,6** |

**Rev. 2: Blechdicke 0,75 mm** (innerhalb der Vorgabe 0,5-1,0 mm).

**Dies ist ausdruecklich eine grobe Abschaetzung, kein Nachweis nach einer
Containment-Norm** (z. B. UL 507). Das Modell erfasst weder Membran-/
Beuldehnung (eher guenstig) noch sproedes Aufreissen am Ueberlapp oder
unguenstige Treffer-Kanten (eher unguenstig). **Empfehlung fuer den
Schulbetrieb:** Betrieb nur mit montiertem Blech, Sicherheitsabstand,
niemand axial vor/hinter der Oeffnung, Erst-Probelauf bei 1,2× Drehzahl
nur hinter einer zusaetzlichen, provisorischen Schutzabdeckung.

## 10. Containment: Geometrie und Blechzuschnitt

- Laufrad (Nabe mit Schaufeln, axial gleich lang): L = 39 mm, in der
  Baugruppe z = 56-95 mm
- Zugabe vor/hinter dem Laufrad je eine mittlere Sehne c̄ = 34,5 mm
- **L_Containment = ⌈(39 + 2·34,5)/5⌉·5 = 110 mm**, z = 19,5-129,5 mm
  (aus `params.axial_layout()`, vom Pruefskript gegen die gemessene
  Laufradlage geprueft)
- Wand Einlaufmodul im Bereich 4 mm, Aussendurchmesser 158 mm
- Anschlaege: unten eine 2-mm-Schulter (45°-Unterseite, stuetzfrei),
  oben der 45°-Stuetzkegel des Rueckflansches
- **Blechzuschnitt:** Breite π·(158 + 0,75) + 20 mm Ueberlappung =
  **519 mm**, Hoehe 110 − 0,5 = **109,5 mm**, Dicke **0,75 mm**, verzinktes
  Stahlband (z. B. DX51D+Z)

## 11. Toleranzkonzept und Spitzenspiel

Das Spitzenspiel (0,75 mm radial) entsteht ausschliesslich durch die
gedruckte Gehaeusebohrung Ø150. In Rev. 2 ist es an der Geometrie
**gemessen**: 0,750 mm an allen 9 Schaufeln und entlang der ganzen
Spitzensehne (Rev. 1: 0,318 mm an Vorder- und Hinterkante, weil die
Spitze eben statt zylindrisch beschnitten war).

- Toleranzbudget Rundheit + Koaxialitaet Bohrung/Motorachse
  **≤ 0,25 mm radial** → Spiel im unguenstigsten Fall ≥ 0,50 mm.
  Einzeltoleranzen: Rundheit der Bohrung ≤ 0,15 mm, Position der
  Bohrungsachse ⌀ 0,30 mm.
- Allgemeintoleranzen: FDM ISO 2768-m, SLS/SLA ISO 2768-f.
- Schaufelfuss in Nabennut: Spielpassung **0,125 mm je Seite**, Plattform
  in der Plattformtasche ebenso.
- Zentrierbund Einlauf → Stator-Heckmodul: **0,15 mm Spiel im
  Durchmesser**, Bund 3,0 mm tief in 3,3 mm tiefer Tasche (die Flansche
  liegen satt an; in Rev. 1 blieben 3 mm Luft und der Bund griff nicht).
- Gewindeeinsaetze M3 x 5,7: Bohrung Ø4,0, Sackloch 6,2 mm; alle Flansche
  mit Einsaetzen sind ≥ 7 mm dick oder haben einen Stuetzkegel
  (Rev. 1: 4-5 mm Flansch, Einsatz stand durch). Durchgangsbohrungen Ø3,4.

## 12. Fliehkraft und Festigkeit (bei 1,2× Nenndrehzahl)

PA12 (SLS) R_m = 48 MPa (**ANNAHME**, Datenblattwert), Schub gegen
R_m/√3 = 27,7 MPa. Gefordert: SF ≥ 4. Gerechnet von
`scripts/festigkeit.py` (vom Pruefskript aufgerufen) mit Masse und
Schwerpunkt der Schaufel aus dem CAD-Modell und den tatsaechlichen
Taschenmassen. Handrechnung, keine FEM.

Schaufel: m = 4,88 g, r_cg = 45,9 mm, ω_1,2 = 691,2 1/s →
**F = m·ω²·r_cg = 106,9 N** je Schaufel.

**Rev. 3: Erleichterung der SLS-Teile.** Nabe: je Nut eine Tasche von
hinten (offen zur Rueckseite, kein eingeschlossenes Pulver), r = 16,6 …
22,9 mm, z = 8 … 39 mm; Restwand 1,5 mm zur Bohrung, **2,0 mm zum
Nutgrund**, Rippen 2 mm mittig zwischen den Nuten, Augen Ø7 um die
Gewindeeinsaetze, vorn 8 mm massiv (Spinnerbund). Rotoradapter: 3 Taschen
von hinten in der Deckplatte (Restwand vorn 1,5 mm), Mantelwand 1,5 mm.
Mindestwand an tragenden Stellen ≥ 1,5 mm.

| Nachweisstelle | Modell | σ bzw. τ [MPa] | SF |
|---|---|---|---|
| Schaufelhals, Zug | F / (6 mm × 28,8 mm Nutlaenge) | 0,62 | 77,6 |
| Schaufelhals, Zug, sehr konservativ | F / (6 × 3 mm), wie Rev. 1/2 | 5,94 | **8,1** |
| Nabensteg ueber der Flanke, Abscheren | F / (2 × 3 mm × 28,8 mm) | 0,62 | 44,8 |
| **Nabenring unter der Nut (erleichtert)** | Ringzug T = n·F/2π = 153 N anteilig auf Restwand 2,0 mm + Bohrungswand 1,5 mm, dazu Ringbiegung zwischen 9 Einzellasten M = F·R/2·(1/sin(π/n) − n/π) = 75 N·mm (Roark) auf 2,0 × 31 mm, dazu Eigenfliehkraft | 5,33 | **9,0** |
| Stegfuss zwischen den Nuten, Zug | F / (8,1 × 31 mm) | 0,43 | 113 |
| Rotoradapter-Mantel (Wand 1,5 mm) an den 8 Lueftungsbohrungen Ø4 | ρω²r² · K_t (K_t = 3) | 1,24 | 38,8 |
| Rotoradapter-Deckplatte, rotierende Scheibe | (3+ν)/8·ρω²R² | 0,18 | 260 |

Kleinster Sicherheitsfaktor **8,1** (konservativer Halsquerschnitt);
massgebend fuer die Erleichterung ist der Nabenring unter der Nut mit
**SF 9,0** (Rev. 2 massiv, gleiche Formel: SF ≈ 58). Die Restwand 2,0 mm
zum Nutgrund ist bewusst dicker als die SLS-Mindestwand, weil dort die
Ringbiegung zwischen den Schaufeln wirkt; mit 1,5 mm laege der SF bei ca. 5,7.

**Laufrad-Verbindung:** 4×M3 Rotoradapter → Glockenstirn (zentriert auf
der Welle Ø4, Lochbild ANNAHME bis zur Messung) und 3×M3-Senkschrauben
Rotoradapter → Nabe; Antriebsmoment
nur ca. 0,2 N·m (118 W / 576 1/s).

Die Fliehkraft bleibt bei dieser Baugroesse unkritisch; begrenzend sind
Unwucht und Schwingungen (statisches Auswuchten, Montageanleitung).

## 13. Ansteuerung, Drehzahlregelung und Validierung (Rev. 3)

### Ansteuerung

Kein VESC: Der Regler ist im Motor integriert und wird wie ein
Modellbau-ESC mit einem **Servo-PWM-Signal (50 Hz, 1000-2000 µs)** vom
**ESP32** angesteuert (LEDC-Kanal, 16 bit → 0,3 µs Aufloesung). Signal-
masse des Reglers mit der ESP32-Masse verbinden. Den 5-V-Ausgang des
Signalkabels (falls BEC vorhanden) **nicht** mit dem 3,3-V-Netz verbinden.
Drehrichtung mit dem Reverse-Schalter am Motor, nicht in Software.

### Drehzahlregelung (PID im ESP32)

Istwert: Hall-Sensor (Statornaben-Stirn) und ein Magnet im Rotoradapter
ergeben 1 Impuls je Umdrehung, also 91,7 Hz bei 5500 1/min. Messung der
Periodendauer per Interrupt mit `esp_timer`/µs-Zeitstempel, gleitender
Mittelwert ueber 4 Impulse; n = 60 / T_Periode.

Regelkreis (Takt 50 Hz = PWM-Takt, Δt = 20 ms):

```
e      = n_soll(rampe) - n_ist
I      = I + Ki * e * dt           (nur wenn Ausgang nicht in der Begrenzung: Anti-Windup)
D      = Kd * d(n_ist)/dt          (auf den Istwert, nicht auf e)
u_ff   = 100 % * n_soll / (KV * U_Netzteil)       Vorsteuerung, 71,6 % bei 5500 1/min
u      = clamp(u_ff + Kp*e + I - D, 0 %, 90 %)
PWM    = 1000 µs + u * 10 µs/%
```

Sollwert mit Rampe (max. 500 1/min pro s), damit Anlaufstrom und
Containment-Belastung klein bleiben. Ausgang auf 90 % begrenzt;
Abschaltung bei fehlendem Hall-Signal laenger als 0,5 s, bei
n > 7000 1/min oder bei I > 15 A (INA226).

**Startwerte** (`params.CONTROL`) aus einem Streckenmodell PT1:
- Verstaerkung K ≈ 5500 / 71,6 ≈ 77 (1/min)/%.
- Zeitkonstante τ = J / (dM/dω): Traegheitsmoment des Laufrads mit
  Motorglocke J ≈ 1,9·10⁻⁴ kg·m². Luefterlast M ~ ω², M = 0,205 N·m,
  dM/dω = 2M/ω = 7,1·10⁻⁴ N·m·s. Daraus **τ ≈ 0,27 s**.

PI-Auslegung mit Kompensation der Streckenzeitkonstante (T_i = τ) fuer
eine geschlossene Zeitkonstante von 0,5 s:
**Kp = τ / (K · 0,5 s) ≈ 0,007 %/(1/min), Ki = Kp / τ ≈ 0,026 %/(1/min·s),
Kd = 0.** Beispiel: Eine Abweichung von 100 1/min ergibt 0,7 % Gas
sofort und 2,6 % je Sekunde dazu.

**Einstellen beim ersten Lauf** (Laufrad montiert, Gehaeuse geschlossen,
Schutzabdeckung):
1. Nur Vorsteuerung (Kp = Ki = 0), 2000 → 4000 1/min Sollwert: Abweichung
   Ist/Soll notieren. Ist die Abweichung > 15 %, U_Netzteil bzw. KV in der
   Vorsteuerung anpassen (Lastschlupf).
2. Kp = 0,007 aktivieren, Sollwertsprung 4000 → 4500 1/min: Antwort
   ohne Schwingen. Kp in Schritten x1,5 erhoehen, bis ein leichtes
   Ueberschwingen auftritt, dann auf 60 % davon zurueck.
3. Ki = 0,026 aktivieren: Die bleibende Abweichung muss innerhalb von
   1-2 s verschwinden. Bei Schwingen Ki halbieren.
4. Kd nur verwenden, wenn mit Ki > 0 Ueberschwinger > 5 % bleiben (Start
   Kd = 0,0005). Das Hall-Signal ist verrauscht; deshalb nur gefiltert.
5. Pruefen bei 5500 und 6600 1/min: Drehzahl stabil auf ±1 %.

### Leistungsmessung

**INA226** auf der High-Side zwischen Netzteil (+24 V) und Motor-Plus,
Shunt **2 mΩ, ≥ 3 W** (Kelvin-Anschluss): Messbereich 81,92 mV / 2 mΩ
= **40,96 A** (gefordert ≥ 20 A). Verlust bei 11 A 0,24 W, bei 20 A 0,8 W.
Kalibrierung: Current_LSB = 40,96 A / 32768 = 1,25 mA,
CAL = 0,00512 / (1,25 mA · 2 mΩ) = **2048**, Power_LSB = 31,25 mW.
Busspannungseingang direkt an +24 V (zulaessig bis 36 V). Mittelung 16 x,
Wandlungszeit 1,1 ms → neuer Wert alle ca. 35 ms. Anschluss an den
ESP32 per I²C (3,3 V). Alternative **INA228** (20 bit, gleicher Shunt).

Netzteil: **24 V, ≥ 15 A**. 24 V liegt innerhalb des 6S-Bereichs
(max. 25,2 V), siehe Abschnitt 8. Strom im Nennpunkt 6,1 A, bei 1,2 n
10,6 A.

### Kennlinienmessung

Eine CFD-Simulation wurde bewusst nicht durchgefuehrt; die Auslegung wird
am gebauten Windkanal gemessen:

1. **Aufbau:** Ventilator am Kanalende, Diffusor-Einlauf wie im Betrieb.
   Am Auslass austauschbare Drosselblenden/Lochbleche, um den
   Betriebspunkt entlang der Kennlinie zu verschieben.
2. **Druck:** Differenzdrucksensor zwischen einer ruhenden Stelle vor dem
   Diffusor (Totaldruck ≈ Umgebungsdruck) und einer Messbohrung kurz vor
   dem Ventilator.
3. **Volumenstrom:** kalibrierte Messduese/Venturi im 150-mm-Kanal oder
   Traversierung mit einem Anemometer, gemittelt ueber den Querschnitt.
4. **Drehzahl:** Hall-Sensor (wie Regelung), vom ESP32 mitgeschrieben.
5. **Elektrische Leistung:** INA226 (U, I, P) vom ESP32 mitgeschrieben,
   zusammen mit Drehzahl, Sollwert und PWM-Wert, z. B. als CSV ueber USB.
6. **Temperatur:** Thermoelement/NTC an Motorunterseite bzw. Motoradapter
   (durch die Statornabe gefuehrt), im ersten Dauerlauf alle 10 s.
   Abbruch bei > 60 °C am Adapter (Abschnitt 8).
7. **Messreihen:** n = 3500 / 4500 / 5500 / 6200 1/min (geregelt), je
   mehrere Blendenstufen von frei durchstroemt bis nahezu abgesperrt,
   daraus Δp-Q-Kennlinien je Drehzahl.
8. **Auswertung:** gemessener Punkt bei 5500 1/min und 0,30 m³/s gegen
   Δp_t = 250 Pa; Gesamtwirkungsgrad η = Δp_t·Q / P_el (P_el aus dem
   INA226, inkl. Regler) gegen die Annahme η_Vent·η_Motor = 0,637·0,80
   = 0,51 (Abschnitt 8).

## 14. Pruefergebnisse (aus `scripts/pruefskript.py`, tatsaechlich ausgefuehrt)

Rev. 4 (neue Kupplung, Daempferelemente, Grundgestell mit Elektronik,
gestaffelte Explosion), ausgefuehrt mit allen 27 Teilnummern und der Baugruppe inkl.
vereinfachtem Modell des D-Power BULLET 4108-320 (Haendlermasse, Rest
ANNAHME) und vereinfachten Kaufteilen (Profile, Netzteil, Elektronik,
Not-Aus). **Gesamtergebnis: 73/73 bestanden.** Spiel, Kollisionen und
Anlagen sind in der Baugruppe gemessen (BRepExtrema/Boolesche Schnitte).

| Pruefung | Ergebnis |
|---|---|
| Bauraum je Verfahren, gueltige Volumenkoerper (13 Teile) | OK - groesstes FDM-Teil 190 mm (Stator-Heckmodul 189 mm hoch), groesstes SLS-Teil 60 mm |
| Spitzenspiel gemessen, 9 Schaufeln und entlang der Spitze | OK - 0,750 mm ueberall |
| Spalt Profil/Nabe an Vorder- und Hinterkante | OK - 0,000 mm |
| Schaufel/Nachbarschaufel | OK - Abstand 7,57 mm |
| Rotierend gegen stehend ohne Schaufelspitze, ≥ 1,0 mm (Motormasse noch nicht gemessen) | OK - min. 1,50 mm (Nabenmantel/Statornabe, axial); Mantelring/Motor-Reglerteil 2,50 mm; Mantelring/Motoradapter 2,50 mm |
| Glocke Ø47 im Nabenmantel, ≥ 2,5 mm radial | OK - 2,50 mm am Magnetring (Ø52), 5,00 mm am Mantel (Ø57) |
| Anlagen ohne Durchdringung (8 Verbindungen inkl. Motor/Motoradapter, Rotoradapter/Glocke, Heckkegel/Statornabe) | OK - Abstand 0,000 mm, Ueberschneidung 0,000 mm³ |
| Schaufelfuesse in den Nuten | OK |
| Laufrad ± c̄ im Containment | OK - Laufrad z = 56-95, Containment 19,5-129,5 |
| Aerodynamische Kriterien (D, de Haller, Solidity, Z, Nabenmarge) | OK - unveraendert gegen Rev. 2 |
| Schwerpunkt Laufrad auf der Achse | OK - x = y = 0,000 mm |
| Fliehkraft 1,2 n, SF ≥ 4 an allen Nachweisstellen (Abschnitt 12) | OK - min. SF 8,1 |
| SLS-Mindestwand 1,5 mm an tragenden Stellen | OK |
| 24 V ≤ 25,2 V; Strom 1,2 n ≤ 40 A und ≤ Netzteil | OK - 10,6 A |
| Leistung 1,2 n ≤ halbe Motor-Maximalleistung | OK - 254 W / 630 W |
| Gasstellung bei 5500 1/min 70-85 % | OK - 71,6 % |
| 1,2 n mit 24 V erreichbar | OK - ca. 21,2 V noetig |
| Flash-Anschluss/Reverse-Schalter im Mittelfenster Ø16 | OK - **fuer die ANNAHME-Lage**, nach Messung erneut pruefen |
| Kabelkanal-Fuellgrad ≤ 45 % / Wand der Strebe ≥ 1,6 mm | OK - 42 % (Hall + DS18B20 in einem Kabel) / 1,90 mm |
| Anlagen Krone B/Einlauf, Klemmringe/Kronen, Traeger/Anschraubaugen, Daempfer/Traeger und Gestell, Netzteil, Elektronik- und Not-Aus-Gehaeuse/Profile | OK - Abstand 0,000 mm, ohne Durchdringung |
| Alle 6 Starrkoerper-Eigenfrequenzen < 30 Hz (Abschnitt 16) | OK - max. 25,0 Hz (Faktor 3,7); obere Schaetzung 35,3 Hz (Faktor 2,6, Pruefung ≥ 2,5) |
| Kanalwand-Stufen 0 … 0,3 mm, nur nach aussen | OK - +0,20 / +0,10 / +0,15 / +0,20 mm (± 0,10) |
| Haut bei 300 Pa ≤ 0,15 mm / Adern ≤ 0,2 mm und ≤ 0,2 Rm_Z | OK - 0,138 mm / 0,147 mm, 1,25 MPa |
| Adern A/B beruehren sich nicht (−Verdrehung beim Anlauf) / Aderspitzen zum Gegenbund | OK - 9,0 − 0,69 mm / 4,0 − 0,23 mm |
| Kupplung ≤ 1/3 der Rev.-3-Masse / Klemmringe ≤ 10 mm / Baulaenge ≤ 50 mm | OK - 127 g (22 %) / 8 mm / 41 mm |
| Daempfer: Einfederung, Lastteilung, symmetrisch zum Schwerpunkt | OK - 0,88 mm, 49 % vorn, Δz 1,0 mm |
| Daempferspannung dauernd ≤ 5 MPa / kurzzeitig mit 1,19 N·m ≤ 7,8 MPa | OK - 4,07 / 6,57 MPa |
| Gestell/Traeger ohne Verbindung zur Kanalseite | OK - 39,9 mm |
| ADXL345-Sockel ueber dem Leitrad / DS18B20-Bohrung Wand ≥ 1,5 mm | OK / OK - 2,3 mm |
| Explosion: ≥ 50 Stellungen, Netzkollision, alle frei bei 100 % (Abschnitt 17.4) | OK - 7390 Stellungen, 0 Durchdringungen, min. 6,2 mm |
| Kippen Schub / Moment + Schub / Rutschen | OK - SF 10 / 4,1 / 3,8 |
| Sicherung 20 A, Relais ≥ 30 A, Antenne/USB, Not-Aus auf der Bedienseite | OK |

Laufrad (Nabe + 9 Schaufeln + Rotoradapter + Spinner): **141,0 g**
(Rev. 2: 170,7 g), Schwerpunkt z = 78,0 mm.

| Nr | Bauteil | Verfahren | Begrenzungsquader [mm] | Masse |
|---|---|---|---|---|
| 1 | Einlaufmodul | FDM | 190 × 190 × 148,9 | 505,1 g |
| 2 | Spinner | FDM | 60 × 60 × 54 | 17,5 g |
| 3 | Nabe | SLS | 60 × 60 × 39 | 50,3 g |
| 4 | Schaufel_Rotor (je Stk., 9 Stk.) | SLS | 49,3 × 31,9 × 28,8 | 4,88 g |
| 5 | Rotoradapter | SLS | 60 × 60 × 52,4 | 29,2 g |
| 6 | Stator_Heckmodul | FDM | 190 × 189 × 180 (mit Anschraubaugen) | 828,1 g |
| 7 | Motoradapter | FDM | 48 × 48 × 9 | 11,8 g |
| 8 | Heckkegel | FDM | 60 × 60 × 74,8 | 22,9 g |
| 9 | Schutzgitter | FDM | 180 × 180 × 4 | 64,5 g |
| 10-13 | Pruefkoerper | FDM/SLS | — | 1,4-36,8 g |
| 14 / 15 | Klemmring Diffusor / Ventilator | FDM | 182 × 182 × 8 | 31,9 / 32,7 g |
| 16 / 17 | Aderkrone Diffusor / Ventilator | FDM TPU for AMS 68D | 183 × 183 × 27,1 | 28,6 / 30,3 g |
| 18 | Daempferelement (je Stk., 4 Stk.) | FDM TPU for AMS 68D | 53,6 × 50 × 24 | 9,3 g |
| 19 | Zentrierlehre | FDM | 150,3 × 150,3 × 23 | 43,6 g |
| 20 | Ventilatortraeger | FDM | 197,9 × 130 × 8 | 179,9 g |
| 21 | Netzteilhalter (je Stk., 2 Stk.) | FDM | 128 × 49,5 × 20 | 17,2 g |
| 22 / 23 | Elektronikgehaeuse / -deckel | FDM | 150 × 100 × 62 / 5,4 | 143,9 / 45,4 g |
| 24 | Not-Aus-Gehaeuse | FDM PETG gelb | 91 × 62 × 50 | 47,4 g |
| 25 / 26 | Kabelkanal / Deckel (je 5 Stk.) | FDM | 104 × 31,6 × 16 / 5,2 | 14,7 / 6,7 g |
| 27 | Zugentlastung (3 Stk.) | FDM | 32 × 12 × 11,9 | 1,7 g |

**Ausdruecklich NICHT geprueft:** die tatsaechlichen Motormasse
(Lochbilder, Reglerteil, Lage Flash/Reverse - ANNAHME bis zur Messung);
Rundheit/Koaxialitaet der gedruckten Bohrung; Festigkeit nur als
Handrechnung; Kuehlluftstrom und Temperaturen nur abgeschaetzt (Messung
beim Probelauf); keine CFD, keine Festigkeits-FEM; Schwingungen nur als
Starrkoerpermodell mit Ersatzfedern (Haut aus einem ebenen FE-Modell,
Daempfer aus einem Stabwerk); Elektrik nur Bemessung.

## 15. Zusammenfassung aller Annahmen

| # | Annahme | Begruendung |
|---|---|---|
| 1 | D_Nabe = 60 mm (Rev. 1: 56 mm) | Potentialwirbel-Nabenmarge 14,5 % inkl. Spaltverlust (Abschnitt 2) |
| 2 | n = 5500 1/min | Nabenmarge, Gasstellung 76 % |
| 3 | η_h = 0,85, Spaltabschlag 2·δ/h → η_aero = 0,816 | Literaturwert Einzelstufe; Spaltverlust in Rev. 1 vergessen |
| 4 | η_Rest = 0,78 | Rauheit, Radseitenreibung, Austritt; η_Vent = 0,637 |
| 5 | η_Motor = 0,80 (Motor + integrierter Regler) | typischer BLDC-Wirkungsgrad mit Regler im Teillastbereich |
| 6 | Profil: Kreisbogen + NACA-4-Dicke, t/c 10 → 7 %, HK 1,0 mm | niedriges Re (8,6·10⁴), SLS-Mindestwand |
| 7 | Minderumlenkung nach Carter, m = 0,23 + κ2/500 | Standardkorrelation fuer Kreisbogengitter |
| 8 | Solidity Rotor 1,30 → 0,70, Stator 1,35 → 0,80; Z = 9 / 13 | uebliche Werte, D < 0,45; teilerfremd |
| 9 | Drehrichtung im Uhrzeigersinn (von der Einlaufseite) | Festlegung; Schaufeln, Montageanleitung und Reverse-Schalter am Motor danach |
| 10 | Motor D-Power BULLET 4108-320: Haendlerangaben (KV, Ø47 x 35,9, Welle Ø4, 40 A, 630 W). Lochbilder (Grundplatte 4x M3 Lk 25, Glocke 4x M3 Lk 19), Einschraubtiefen 3 mm, Laenge Reglerteil 12 mm, Wellenueberstand 15 mm, Lage Flash/Reverse r = 5 mm, R_i = 0,05 Ω | **ANNAHME** bis zur Messung (README "Motor vermessen"), alles in `params.MOTOR` |
| 11 | Blech R_m ≈ 300 MPa, τ ≈ 180 MPa; Dicke 0,75 mm | typischer Wert; Dicke wegen schwererer Schaufel erhoeht (Abschnitt 9) |
| 12 | PA12 R_m = 48 MPa | typischer SLS-PA12-Datenblattwert |
| 13 | Schaufel-/Nabensegmentmasse aus CAD: 4,88 g / 7,47 g | Abschnitt 9, 12 |
| 14 | Schwalbenschwanz mit Plattform | Fliehkraft gering (SF ≥ 8); Plattform schliesst die Nabenkontur |
| 15 | STL-Winkeltoleranz 5° statt 0,5° (Sehnenfehler 0,01 mm absolut bleibt) | 0,5° ergaebe > 100 MB je Schaufel ohne Genauigkeitsgewinn |
| 16 | Kuehlluftweg: p3 − p2 ≈ 105 Pa an der Nabe, Ausflusszahl 0,6, Verlust Motor + Regler 29 W | Abschaetzung, beim Probelauf Temperatur messen (Abschnitt 8, 13) |
| 17 | Versorgungsleitungen AWG 12 (3,3 mm², Ø4,4), Signal Ø3,2, Hall Ø3,0 | fuer 40 A Dauerstrom; Kanal 5,5 x 22 mm, Fuellgrad 40 % |
| 18 | Regelstrecke PT1: K ≈ 77 (1/min)/%, τ ≈ 0,27 s; PI-Startwerte Kp 0,007, Ki 0,026 | aus J ≈ 1,9·10⁻⁴ kg·m² und M ~ ω² (Abschnitt 13), beim ersten Lauf nachstellen |
| 19 | 24-V-Netzteil am 6S-Regler | 24 V ≤ 25,2 V (6S voll); Zulaessigkeit fuer Dauerbetrieb beim Haendler bestaetigen lassen |
| 20 | TPU for AMS 68D: Datenblatt E 1190/600 MPa (X-Y/Z), Rm 22,4/11,2 MPa; ν = 0,45 und dynamisch x1,2 **ANNAHME**; Daempfer nominal mit E_Z | Datenblatt Bambu Lab V1.0; stehend gedruckt laeuft die Biegespannung an den Ringflanken quer zu den Schichten |
| 21 | Naturkautschukfolie 0,25 mm: E = 1,5 MPa, ν = 0,49, dynamisch x1,3; Vordehnung 8 % (Umfang) / 4 % (axial) | ca. 40 Shore A |
| 22 | Haut-FE: Scheibe + Balken (Adern), Unterdruck als vorgespannte Membran auf Ringbettung | Abschnitt 16.3; Adernanbindung an die Haut als starr verklebt |
| 23 | Diffusoraustritt Ø150,0, Flansch Ø190, 8x M3 auf Lk 172, Dicke 6 mm | Vorgabe/ANNAHME; Zentrierung von Ring A mit der Zentrierlehre |
| 24 | Exzentrizitaet/Toleranz je Wandstufe ± 0,10 mm | Zentrierlehre (Krone A), Stifte (Krone B), Folienstaerke ± 0,05 |
| 25 | ADXL345-Platine GY-291: 20,3 x 15,4 mm, 2 Loecher Abstand 15 mm | ANNAHME, an der Platine pruefen (`params.SENSORS`) |
| 26 | Schub 4,4 N, Anlauf-/Bremsmoment 1,19 N·m (Kt = 0,0298 N·m/A aus Kv, 40 A), Reibbeiwert Fuss/Tisch 0,3 | konservativ: das Netzteil liefert nur ca. 15-22 A |
| 27 | Massen Kaufteile: Profil 0,45 kg/m, Netzteil 1,4 kg (Datenblatt), Elektronik 125 g, Not-Aus 110 g | Herstellerangaben/Schaetzung |
| 28 | Strombelastbarkeit 16 AWG im Buendel 10 A je Ader; 2,5 mm² 24 A | DIN VDE 0298-4, Verlegeart B2; konservativ |

## 16. Schwingungsentkopplung und Kupplung (Rev. 4)

Ziel: Der Ventilator steht auf Daempferelementen und ist mit dem Kanal
nur ueber eine weiche Kupplung verbunden. Alle Starrkoerper-
Eigenfrequenzen sollen unter 30 Hz liegen, also mindestens Faktor 3
unter der Drehfrequenz von 91,7 Hz bei 5500 1/min. Dann werden
Unwuchtkraefte nur mit 1/(r²−1) ≤ 1/8 uebertragen. Rechnung:
`scripts/schwingung.py` und `scripts/_haut_fe.py`, Pruefung im
Pruefskript Abschnitt 11. Rev. 3 (Ringe, Faltenbalg TPU 95A, Gummiband)
ist ersetzt: 585 g und 130,8 mm Baulaenge werden zu **127 g und 41 mm**.

### 16.1 Werkstoff TPU for AMS (68D) und das Konzept Haut + Adern

Vorgegeben ist Bambu Lab TPU for AMS (Shore 68D). Laut Datenblatt hat es
E = 1190 MPa in der Druckebene und 600 MPa quer dazu, ist also
fast so steif wie PETG. Eine geschlossene duennwandige 68D-Huelle Ø150 waere
in Torsion und Querschub viel zu steif: schon 0,4 mm Wand ergeben
3000-9000 N·m/rad Torsion. Fuer Rollen < 30 Hz sind ≤ ca. 280 N·m/rad
zulaessig. Die Weichheit muss deshalb aus der Geometrie kommen:

- **Gummihaut** (Kaufteil, 0,25 mm Naturkautschuk): bildet die glatte
  Kanalwand und dichtet. Sie ist in je einen 6-mm-Sitz der beiden
  Kronen buendig eingeklebt und mit 8 % Umfangs- und 4 % Axialvordehnung
  faltenfrei gespannt.
- **Aderkronen 16/17** (68D): Flansch mit Lappen fuer 8x M3 (Lk 172),
  Bund 78,55 mm und je 10 Adern. Die Adern sind 0,8 mm breit
  (Umfangsrichtung) und 3 mm hoch (radial). Sie verzweigen sich nach 5 mm
  Stamm in zwei Aeste unter 45° mit je einem Seitenzweig und enden 4 mm
  vor dem Gegenbund. Die Adern von A und B greifen auf Luecke ineinander,
  lichter Abstand 9,0 mm. Radial sind sie steif, in der Hautebene
  biegeweich. Die Haut ist auf ihnen verklebt, sie halten sie gegen den
  Unterdruck. Die 45°-Aeste drucken ohne Stuetzen.
- **Klemmringe 14/15** (PETG, 8 mm hoch): klemmen die Kronenflansche,
  tragen die Gewindeeinsaetze. Krone A wird mit der Zentrierlehre
  zentriert, Krone B mit zwei Stiften.

Zwischen Kanal und Ventilator gibt es keinen steifen Weg: Haut und
Adern von A enden frei vor B und umgekehrt.

### 16.2 Kanalwand: Stufen und Einfluss auf die Stroemung

Die Wandradien steigen in Stroemungsrichtung nur nach aussen. Eine
rueckspringende Stufe ist bei duenner Grenzschicht verlustarm:

| Uebergang | Radius vorher → nachher | Stufe nominal | mit ± 0,10 mm |
|---|---|---|---|
| Diffusor → Krone A | 75,00 → 75,20 | +0,20 | +0,10 … +0,30 |
| Krone A → Haut | 75,20 → 75,30 | +0,10 | 0 … +0,20 |
| Haut → Krone B | 75,30 → 75,45 | +0,15 | +0,05 … +0,25 |
| Krone B → Einlauf | 75,45 → 75,65 | +0,20 | +0,10 … +0,30 |

Danach verengt sich der Einlauf mit einem flachen Kegel auf Ø150,0
(unveraendert gegen Rev. 3). Stufen ≤ 0,3 mm sind um zwei
Groessenordnungen kleiner als die Grenzschichtdicke; der
Erweiterungsverlust liegt unter 0,01 Pa. Die Haut beult bei 300 Pa
zwischen den Adern hoechstens 0,14 mm ein (16.4).

### 16.3 Steifigkeiten

**Kupplung (Haut-FE, `scripts/_haut_fe.py`):** abgewickelter Sektor mit
je einer Ader von A und B (periodisch). Haut als Scheibe (Q4-Elemente,
0,33 mm), Adern als ebene Balken (E_Z = 600 MPa), knotengleich verklebt,
Aderwurzeln eingespannt. Ergebnis fuer die ganze Kupplung:

| Richtung | nominal | obere Schaetzung (Haut x1,3, Adern x1,2) |
|---|---|---|
| axial | 26,5 N/mm | 34,3 N/mm |
| Umfang (Schub) | 9,2 N/mm | 11,9 N/mm |
| quer (= Umfang/2) | 4,6 N/mm | 5,9 N/mm |
| Torsion (= k_Umfang·R²) | 53 N·m/rad | 68 N·m/rad |
| Kippen (= k_ax·R²/2) | 75 N·m/rad | 98 N·m/rad |

**Daempferelement** (3 elliptische Ringe 52 x 44 mm, Wand 1,6 mm, je
6 mm breit, 3 mm Luft; Stabwerk mit 160 Balken je Ring):

| Richtung | E_Z = 600 MPa (nominal) | E_XY x 1,2 (obere Schaetzung) |
|---|---|---|
| quer x (in der Ringebene) | 0,84 N/mm | 2,0 N/mm |
| senkrecht y | 6,55 N/mm | 15,6 N/mm |
| axial z (aus der Ringebene) | 3,40 N/mm | 8,1 N/mm |

Die Ringe liegen quer zur Achse: seitlich und beim Rollen sind sie
weich, axial steifer (Unterdruckzug + Schub). Schmale Ringe statt eines
breiten halten auch die Steifigkeit aus der Ebene klein (∝ b³).

### 16.4 Eigenfrequenzen, Lasten, Unterdruck

Abgestuetzte Masse **2,36 kg** (Ventilator mit Motor, Containment,
Krone B, Klemmring B, halbe Haut, Traeger, halbe Daempfer). Schwerpunkt
z = 145,0 mm, 11,1 mm unter der Achse. Masse und Traegheitstensor kommen
aus dem CAD. Die Daempfer liegen axial ± 65 mm um z = 144 mm,
seitlich ± 45 mm.

| Mode | nominal | obere Schaetzung | Faktor zu 91,7 Hz |
|---|---|---|---|
| quer (x) | 6,5 Hz | 8,8 Hz | 14,0 / 10,4 |
| senkrecht (y) | 16,5 Hz | 20,2 Hz | 5,6 / 4,5 |
| Gieren | 16,8 Hz | 21,1 Hz | 5,5 / 4,3 |
| Rollen um die Achse | 18,4 Hz | 26,1 Hz | 5,0 / 3,5 |
| axial (z) | 19,2 Hz | 27,1 Hz | 4,8 / 3,4 |
| Nicken | 25,0 Hz | 35,3 Hz | 3,7 / 2,6 |

**Hoechste Eigenfrequenz nominal 25,0 Hz (Faktor 3,7), Vorgabe erfuellt.**
In der oberen Schaetzung steigt Nicken auf 35,3 Hz (Faktor 2,6; die
Uebertragung bleibt ≤ 18 %). Ob die Daempfer nahe E_Z oder E_XY liegen,
zeigt der Klopftest (16.7); bei Bedarf die Wand `DAMPER["t"]` von 1,6 auf
1,2 mm reduzieren.

Lasten (Superposition, Betraege addiert):

- Gewicht: Einfederung 0,88 mm, Last vorn/hinten 49/51 %.
- Unterdruckzug der Haut p·πR² = 5,4 N plus Schub 4,4 N: axial 0,23 mm.
- Anlauf-/Bremsmoment 1,19 N·m (40 A, konservativ): Rollen 0,52°,
  0,69 mm am Umfang - weit unter dem Aderabstand von 9 mm.
- Daempferspannung dauernd 4,07 MPa (≤ 5 MPa = 0,45 Rm_Z, Kriechen),
  kurzzeitig mit Moment 6,57 MPa (≤ 7,8 MPa = 0,7 Rm_Z).

Unterdruck 300 Pa: Die Haut ist vorgespannt und auf den Adern sowie in
den Sitzen verklebt. Der groesste freie Fleck hat 10,2 mm Durchmesser,
die Einbeulung betraegt **0,138 mm**. Die laengste Ader (20,6 mm) biegt
sich unter der Last der halben Hautflaeche um 0,147 mm durch, bei 1,25 MPa.

### 16.5 Kupplung ausrichten

Die Ventilatorachse liegt 193 mm ueber dem Boden. Der Kanal ist auf
diese Hoehe auszurichten (Unterlegscheiben unter den Gestellfuessen),
damit die Kupplung im Stand keine Last traegt. Die statische
Verschiebung unter Gewicht (0,70 mm senkrecht) stellt sich beim
Aufsetzen ein und wird mit dem Ausrichten ausgeglichen.

### 16.6 Sensorhalter

- **ADXL345** (Teil des Stator-Heckmoduls): ebener Sockel aussen auf der
  Schale direkt ueber dem Leitrad, 17-43 mm hinter der Statorstirn. Die
  13 Leitschaufeln verbinden die Statornabe mit Motoradapter und
  Motorlager steif mit dieser Stelle. Der Sockel ist Teil des Druckteils
  und keine weiche Lasche: die Platine liegt plan, wird mit 2 Schrauben
  befestigt und zusaetzlich mit Sekundenkleber fixiert. Die SPI-Leitung
  (7 Adern) laeuft in einer Rinne 4,5 x 3 mm zum Kabel-Langloch der
  Strebe.
- **DS18B20** (wie in `docs/Steuerung-Hardware.md`): Durchgangsbohrung
  Ø6,2 im Motoradapter zwischen zwei Auflageaugen. Der Fuehler wird von
  hinten durch die hohle Statornabe eingeschoben, die Spitze liegt mit
  Waermeleitpaste an der Motorunterseite (integrierter Regler). Er misst
  damit genau die Grenztemperatur von 60 °C am PETG-Adapter. Leitung
  gemeinsam mit dem Hall-Sensor in einem 4-adrigen Kabel (Ø3,5): der
  Kanal ist zu 42 % gefuellt.

### 16.7 Pruefung am Aufbau

1. Klopftest ohne Motor: ADXL345 mit 3200 Hz abtasten und in drei
   Richtungen gegen das Stator-Heckmodul klopfen. Die Spitzen im Spektrum
   muessen unter 30 Hz liegen. Liegen sie hoeher, Daempfer mit duennerer
   Wand nachdrucken (siehe 16.4).
2. Hochlauf 0 → 6600 1/min mit Rampe, Schwingbeschleunigung ueber der
   Drehzahl aufzeichnen. Resonanzen duerfen nur unter ca. 1800 1/min
   auftreten. Die Firmware kann solche Bereiche als Sperrbereiche
   schnell durchfahren.
3. Im Betrieb: 1x-Ordnung (91,7 Hz) am Ventilator und, mit dem Sensor kurz
   am Diffusor angeklebt, am Kanal messen. Das Verhaeltnis ist die
   erreichte Isolation (Erwartung ≤ 0,15).

## 17. Grundgestell, Elektrik und Explosionsansicht (Rev. 4)

### 17.1 Aufbau

Gemeinsames Grundgestell aus Alu-Profil 20 x 20 (2 Laengsprofile
380 mm bei x = ± 210 mm, 4 Querprofile 400 mm), vier Geraetefuesse
(Achse 193 mm ueber dem Boden). Auf den beiden Daempfer-Querprofilen
stehen der Ventilator (4 Daempfer), links das Netzteil Mean Well
GST360A24-C6P (flach, 2 Halter 21, Kaltgeraetebuchse hinten frei) und
rechts das Elektronikgehaeuse 22/23. Hinten auf dem Laengsprofil der
Bedienseite sitzt der Not-Aus (Gehaeuse 24, gelb). Kabelkanaele (25/26)
fuehren Leistung und Signal in zwei Kammern; die Ventilatorleitungen
haengen in einer losen Schlaufe (Zugentlastungen 27 am Traeger).
Lagen: `scripts/_gestell.py`, Parameter `params.FRAME`.

### 17.2 Standsicherheit

Geraet ohne Kanalseite 5,71 kg, Schwerpunkt 102 mm ueber dem Boden
(Netzteil und Profile liegen tief).

| Fall | Kippmoment | Rueckstellmoment | Sicherheit |
|---|---|---|---|
| Schub 4,4 N auf Achshoehe 193 mm, um die vorderen Fuesse | 0,85 N·m | m·g·Hebel z | 10 |
| Anlauf-/Bremsmoment 1,19 N·m + Schub, kleinster Hebel | 2,04 N·m | m·g·Hebel | 4,1 |
| Rutschen unter Schub (µ = 0,3) | 4,4 N | 16,8 N | 3,8 |

### 17.3 Elektrik

Schaltplan, Querschnitte, Sicherungen und Pruefung: `docs/Elektroschema.md`.
Im Geraet gibt es keine 230-V-Verdrahtung. Der Not-Aus (Oeffner) liegt
im Spulenkreis eines 40-A-Leistungsrelais in der 24-V-Motorleitung. Der
ESP32 kann das Relais ueber GPIO6 zusaetzlich abschalten und bleibt selbst
versorgt. 20-A-Flachsicherung direkt nach dem Netzteilstecker, XT60 zum
Ventilator.

### 17.4 Explosionsansicht

Bis Rev. 3 hatte jedes Teil einen festen, linearen Explosionsvektor. Dabei
teilten sich Containment-Blech und Einlauf einen Vektor, Band und
Balg ueberlappten auch bei 100 %, und in Zwischenstellungen liefen
Teile durcheinander (Heckkegel/Stator, Spinner/Einlauf). Rev. 4
(`scripts/_explosion.py`):

- 30 Stufen in umgekehrter Montagereihenfolge, aeussere und
  umschliessende Teile zuerst; der Regler steuert den Gesamtablauf, im
  Viewer steht der Name der laufenden Stufe.
- Wege aus der Geometrie: fuer jedes Paar wird exakt berechnet, in welchem
  Wegintervall die Huellquader sich schneiden oder seitlich naeher als
  3,5 mm kommen (Slab-Verfahren). Umschlossene Teile fahren ganz heraus;
  steht ein frueher bewegtes Teil im Weg, wird dessen Stufe verlaengert.
- Motor (Glocke + Grundplatte) ist eine Gruppe. Die Schaufeln heben erst
  aus den Taschen ab und faechern dann radial auf. Das Containment-Blech
  wird wie beim Ausbau aufgeweitet (Radius x 1,24 aus der Geometrie),
  nach vorn abgezogen und wieder geschlossen. Stumpf gestossene Kanal-
  abschnitte fahren abwechselnd verschieden weit.

**Pruefung mit echter Netzkollision** (`scripts/_explosion_check.py`,
Pruefskript Abschnitt 12, Ergebnis in `out/explosion_check.json`):
Viewer-Netze (Toleranz 0,03 mm) als geschlossene manifold3d-Koerper,
0,05 mm nach innen versetzt (anliegende Flaechen zaehlen nicht). Die
Abtastung ist so fein, dass sich kein Teil zwischen zwei Stellungen mehr
als 1 mm bewegt: **7390 Stellungen**, 7317 exakte Schnitttests.

| Ergebnis | Wert |
|---|---|
| Durchdringungen > 0,5 mm³ | **0** |
| Rastverbindungen Kanal/Clip-Deckel (Haken federn ueber den Wulst, gewollt) | 5 Paare, max. 115 mm³ ≤ 158 mm³ Hakenvolumen |
| kleinster Abstand bei 100 % | **6,2 mm** (Steuerplatine), alle Teile frei |


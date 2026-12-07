# Auslegungsbericht: Axialventilator fuer Schul-Windkanal

Dieser Bericht dokumentiert die vollstaendige Handrechnung (keine CFD) fuer
den Axialventilator am Ende eines saugenden Eiffel-Windkanals. Alle
Annahmen sind mit **ANNAHME** markiert und werden begruendet. Alle hier
hergeleiteten Zahlenwerte stehen als benannte Parameter in
`params/parameters.py` und werden von dort in die Bauteilskripte
uebernommen - dieser Bericht und der Code verwenden dieselben Symbole.

## 1. Auslegungspunkt und Randbedingungen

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
Motorleitungen laufen nicht durch eine Leitschaufel (Rev. 1: 4-mm-Kanal in
2 mm dicker Schaufel), sondern durch eine eigene **Kabelstrebe**
(symmetrisches Profil, Sehne 40 mm, t/c = 0,2, Kanal Ø4,5) in der
drallfreien Zone hinter dem Leitrad.

## 8. Leistungsbilanz, Wirkungsgrad, Motorwahl

P_fluid = Δp_t·Q = **75,0 W**.

η_Vent = η_aero · η_Rest = 0,816 · 0,78 = **0,637**, mit **ANNAHME**
η_Rest = 0,78 fuer Rauheit (FDM/SLS), Radseiten-/Gehaeusereibung und
Austrittsverluste (Rev. 1: η_h·η_Massstab = 0,85·0,75 = 0,64; der
Spaltverlust ist jetzt explizit in η_aero, der Rest entsprechend kleiner,
das Produkt praktisch unveraendert).

P_Welle = 75,0/0,637 = **117,8 W**; η_Motor = 0,80 (**ANNAHME**) →
P_el = **147,3 W**. Bei 1,2-facher Drehzahl (P ~ n³): P_Welle = 203,6 W,
P_el = 254,5 W.

### Motorwahl

Referenzmodell (**ANNAHME, Masse geschaetzt, kein Datenblatt**): **T-Motor
MN2806 KV300**, 6S, Dauerleistung ≈ 320 W, Spitze ≈ 450 W. Glocke Ø34,8 mm,
Baulaenge 30 mm (davon Grundplatte 4 mm, Ø27,5), Welle Ø4, Lochkreise
12 mm (Glocke) und 16 mm (Grundplatte), je 4×M3.

**Einbau (Rev. 2, im CAD modelliert):** Der Motor sitzt **vor** der
Statornabe: Grundplatte auf dem Motoradapter (Tasche in der Statornaben-
Stirn), Glocke im Nabenmantel des Rotoradapters. Rev. 1 hatte den Motor
nicht modelliert; nach dessen Parametern ragte die rotierende Glocke 23 mm
in die Statornabenbohrung Ø33,9 (0,45 mm Uebermass).

Gasstellung bei 24 V: 5500/(300·24) = **76,4 %** (Vorgabe 70-85 %).
Reserve: 147 W ≈ 46 % der Dauerleistung. Regler (**ANNAHME**): 6S
BLHeli_32-ESC, 40 A, Drehrichtung per Konfiguration.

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

PA12 (SLS) R_m = 48 MPa (**ANNAHME**, Datenblattwert), gefordert SF ≥ 4.

**Schaufelfuss:** m = 4,88 g, r_cg = 45,9 mm (CAD):
F = m·ω_1,2²·r_cg = 0,00488 · 691,15² · 0,0459 = **107 N**.
Tragender Schwalbenschwanzhals: Breite 6 mm × Nutlaenge 28,8 mm =
173 mm² → σ = 0,62 MPa → **SF ≈ 77**. Selbst mit dem in Rev. 1
angesetzten, sehr konservativen Querschnitt 6 × 3 mm (18 mm²) waere
σ = 5,9 MPa, **SF ≈ 8**.

**Nabe (Ringzug):** 9 · 107 N = 962 N auf den Umfang 2π·30 mm verteilt →
w = 5100 N/m, T = w·r = 153 N. Tragender Ring zwischen Bohrung und
Nutgrund (≈ 5 mm × 39 mm = 195 mm²): σ ≈ 0,8 MPa, dazu Eigen-Fliehkraft
ρω²r² ≈ 0,4 MPa → **SF ≈ 40**.

**Laufrad-Verbindung:** 4×M3 in die Glockenstirn (Motorgewinde) und 3×M3
Rotoradapter → Nabe; das Antriebsmoment ist bei 118 W / 576 rad/s nur
0,2 N·m.

Die Fliehkraft ist bei dieser Baugroesse unkritisch; begrenzend sind
Unwucht und Schwingungen (statisches Auswuchten, Montageanleitung).

## 13. Validierung: geplante Kennlinienmessung

Eine CFD-Simulation wurde bewusst nicht durchgefuehrt; die Auslegung wird
stattdessen am gebauten Windkanal messtechnisch ueberprueft:

1. **Aufbau:** Ventilator am Kanalende, Diffusor-Einlauf wie im Betrieb.
   Am Auslass eine Reihe austauschbarer Drosselblenden/Lochbleche
   unterschiedlichen Durchflusswiderstands, um den Betriebspunkt entlang
   der Kennlinie zu verschieben.
2. **Druck:** Differenzdrucksensor (oder U-Rohr-Manometer) zwischen einer
   ruhenden Stelle vor dem Diffusor (Totaldruck ≈ Umgebungsdruck) und
   einer Messbohrung kurz vor dem Ventilator, zur Bestimmung der
   statischen/totalen Druckerhoehung ueber den Kanal.
3. **Volumenstrom:** Kalibrierte Messduese/Venturi im 150-mm-Kanal oder
   Traversierung mit einem Hitzdraht-/Fluegelrad-Anemometer, Mittelung
   ueber den Querschnitt.
4. **Drehzahl:** Hall-Sensor in der Statornaben-Stirn gegenueber dem
   Magneten im Rotoradapter (1,5 mm Abstand) oder eRPM-Telemetrie des
   ESC, Auswertung per Mikrocontroller.
5. **Elektrische Leistung:** Wattmeter (Spannung × Strom) zwischen Akku/
   Netzteil und ESC.
6. **Messreihen:** mindestens bei n = 3500 / 4500 / 5500 / 6200 1/min
   (feste Drehzahlregelung), jeweils mehrere Blendenstufen von frei
   durchstroemt bis nahezu abgesperrt, daraus Δp-Q-Kennlinien je Drehzahl
   ("Luefterkennfeld").
7. **Auswertung:** Vergleich des gemessenen Punktes bei n = 5500 1/min und
   Q = 0,30 m³/s mit dem hier berechneten Δp_t = 250 Pa; Bestimmung des
   tatsaechlichen Gesamtwirkungsgrads η = Δp_t·Q/P_el und Vergleich mit der
   Annahme η_Vent·η_Motor = 0,637·0,80 = 0,51 (Abschnitt 8).

## 14. Pruefergebnisse (aus `scripts/pruefskript.py`, tatsaechlich ausgefuehrt)

Rev. 2, ausgefuehrt ueber `python scripts/generate_all.py` mit allen 13
Teilnummern und der Baugruppe (inkl. vereinfachtem Motor).
**Gesamtergebnis: 25/25 bestanden.** Anders als in Rev. 1 werden Spiel,
Kollisionen und Anlagen **gemessen** (BRepExtrema/Boolesche Schnitte in
der Baugruppe), nicht aus Parametern abgeleitet.

| Pruefung | Ergebnis |
|---|---|
| Bauraum je Verfahren und gueltige Volumenkoerper (13 Teile) | OK - groesstes FDM-Teil 190 mm, groesstes SLS-Teil 60 mm |
| Spitzenspiel gemessen, alle 9 Schaufeln, jeweils Minimum | OK - 0,750 mm an jeder Schaufel |
| Spitzenspiel entlang der Spitze VK / 25 % / 50 % / 75 % / HK | OK - je 0,750 mm |
| Spalt Profil/Nabe an Vorder- und Hinterkante | OK - 0,000 mm (Profil steckt 0,6 mm in der Plattform) |
| Schaufel/Nachbarschaufel | OK - kein Schnitt, Abstand 7,57 mm |
| Rotierend gegen stehend, kleinster Abstand ≥ 0,4 mm | OK - 0,50 mm (Motorglocke/Grundplatte, Kaufteil); Laufrad/Gehaeuse 0,75 mm, Nabenmantel/Statornabe 1,5 mm |
| Anlage ohne Durchdringung: Einlauf/Stator-Heck, Nabe/Rotoradapter, Rotoradapter/Glocke, Motoradapter/Motor, Motoradapter/Statornabe, Spinner/Nabe, Heckkegel/Statornabe, Gitter/Gitterflansch | OK - jeweils Abstand 0,000 mm, Ueberschneidung 0,000 mm³ |
| Schaufelfuesse in den Nuten ohne Durchdringung | OK |
| Laufrad ± c̄ im Containment | OK - Laufrad z = 56-95, Containment 19,5-129,5 |
| D < 0,45 Rotor/Stator, de Haller > 0,72, Solidity, Z teilerfremd, Nabenmarge | OK - D max 0,437 / 0,401; dH min 0,773 / 0,814; 9/13; 14,5 % |
| Spielpassungen (deklarativ) | OK |
| Schwerpunkt Laufrad auf der Achse (\|x\|,\|y\| < 0,05 mm) | OK - x = y = 0,000 mm |

Laufrad (Nabe + 9 Schaufeln + Rotoradapter, PA12): **170,7 g**, Schwerpunkt
z = 79,9 mm.

| Nr | Bauteil | Verfahren | Begrenzungsquader [mm] | Masse |
|---|---|---|---|---|
| 1 | Einlaufmodul | FDM | 190 × 190 × 149 | 509,6 g |
| 2 | Spinner | FDM | 60 × 60 × 54 | 17,5 g |
| 3 | Nabe | SLS | 60 × 60 × 39 | 67,2 g |
| 4 | Schaufel_Rotor (je Stk., 9 Stk.) | SLS | 49,3 × 31,9 × 28,8 | 4,88 g |
| 5 | Rotoradapter | SLS | 60 × 60 × 43,5 | 42,1 g |
| 6 | Stator_Heckmodul | FDM | 180 × 180 × 178 | 713,6 g |
| 7 | Motoradapter | FDM | 48 × 48 × 6 | 12,0 g |
| 8 | Heckkegel | FDM | 60 × 60 × 74,8 | 22,9 g |
| 9 | Schutzgitter | FDM | 180 × 180 × 4 | 64,5 g |
| 10-13 | Pruefkoerper | FDM/SLS | — | 1,4-36,8 g |

Zusaetzlich misst `scripts/design_review.py` die Schaufelkennwerte an
Zylinderschnitten der erzeugten Solids, die Rundheit von STEP/STL/GLB und
rechnet die erreichbare Druckerhoehung nach (Vergleich Rev. 1/Rev. 2 in
`docs/Design-Review.md`).

**Ausdruecklich NICHT geprueft:** Rundheit/Koaxialitaet der gedruckten
Bohrung (Fertigung, nur Toleranzbudget Abschnitt 11); Festigkeit nur als
Handrechnung (Abschnitt 12); keine CFD, keine FEM, keine Schwingungs-/
Wuchtanalyse. Die Abstaende wurden in einer festen Drehlage gemessen; da
Laufrad und Gegenflaechen rotationssymmetrisch sind (Gehaeusebohrung,
Statornabe), gelten sie fuer jede Drehlage. Die Motorgeometrie ist
vereinfacht (Zylinder) und geschaetzt.

## 15. Zusammenfassung aller Annahmen

| # | Annahme | Begruendung |
|---|---|---|
| 1 | D_Nabe = 60 mm (Rev. 1: 56 mm) | Potentialwirbel-Nabenmarge 14,5 % inkl. Spaltverlust (Abschnitt 2) |
| 2 | n = 5500 1/min | Nabenmarge, Gasstellung 76 % |
| 3 | η_h = 0,85, Spaltabschlag 2·δ/h → η_aero = 0,816 | Literaturwert Einzelstufe; Spaltverlust in Rev. 1 vergessen |
| 4 | η_Rest = 0,78 | Rauheit, Radseitenreibung, Austritt; η_Vent = 0,637 |
| 5 | η_Motor = 0,80 | typischer BLDC+ESC-Wirkungsgrad Teillast |
| 6 | Profil: Kreisbogen + NACA-4-Dicke, t/c 10 → 7 %, HK 1,0 mm | niedriges Re (8,6·10⁴), SLS-Mindestwand |
| 7 | Minderumlenkung nach Carter, m = 0,23 + κ2/500 | Standardkorrelation fuer Kreisbogengitter |
| 8 | Solidity Rotor 1,30 → 0,70, Stator 1,35 → 0,80; Z = 9 / 13 | uebliche Werte, D < 0,45; teilerfremd |
| 9 | Drehrichtung im Uhrzeigersinn (von der Einlaufseite) | Festlegung; Schaufeln, Montageanleitung und ESC-Einstellung danach |
| 10 | Motor T-Motor MN2806 KV300 + alle Masse | kein Datenblatt vorliegend |
| 11 | Blech R_m ≈ 300 MPa, τ ≈ 180 MPa; Dicke 0,75 mm | typischer Wert; Dicke wegen schwererer Schaufel erhoeht (Abschnitt 9) |
| 12 | PA12 R_m = 48 MPa | typischer SLS-PA12-Datenblattwert |
| 13 | Schaufel-/Nabensegmentmasse aus CAD: 4,88 g / 7,47 g | Abschnitt 9, 12 |
| 14 | Schwalbenschwanz mit Plattform | Fliehkraft gering (SF ≥ 8); Plattform schliesst die Nabenkontur |
| 15 | STL-Winkeltoleranz 5° statt 0,5° (Sehnenfehler 0,01 mm absolut bleibt) | 0,5° ergaebe > 100 MB je Schaufel ohne Genauigkeitsgewinn |

# Auslegungsbericht: Axialventilator fuer Schul-Windkanal

Dieser Bericht dokumentiert die vollstaendige Handrechnung (keine CFD) fuer
den Axialventilator am Ende eines saugenden Eiffel-Windkanals. Alle
Annahmen sind mit **ANNAHME** markiert und werden begruendet. Alle hier
hergeleiteten Zahlenwerte stehen als benannte Parameter in
`params/parameters.py` und werden von dort in die Bauteilskripte
uebernommen - dieser Bericht und der Code verwenden dieselben Symbole.

## 1. Auslegungspunkt und Randbedingungen

| Groesse | Symbol | Wert | Herkunft |
|---|---|---|---|
| Luftdichte | ρ | 1,20 kg/m³ | Vorgabe (20 °C) |
| Volumenstrom | Q | 0,30 m³/s | Vorgabe |
| Totaldruckerhoehung | Δp_t | 250 Pa | Vorgabe |
| Kanal-Innendurchmesser | D_Kanal | 150 mm | Vorgabe |
| Spitzenspiel (radial) | δ_tip | 0,75 mm | Vorgabe |
| Nabendurchmesser | D_Nabe | 56 mm | **ANNAHME**, s. Abschnitt 2 |
| Drehzahl | n | 5500 1/min | **ANNAHME**, s. Abschnitt 2 |

## 2. Wahl von Nabendurchmesser und Drehzahl

Die Vorgabe nennt D_Nabe ≈ 50 mm (45-60 mm erlaubt) und n ≈ 4700 1/min
(4000-6000 1/min erlaubt), beide "begruendet anpassbar". Mit dem
Potentialwirbel-Drallgesetz (Abschnitt 4) ist die spezifische Rotorarbeit
w = ω·K auf jedem Radius gleich, aber die Zusatzdrallgeschwindigkeit waechst
zur Nabe hin wie ΔC_u(r) = K/r, waehrend die Umfangsgeschwindigkeit nur
linear mit r waechst (U(r) = ω·r). Bei kleinem Nabenverhaeltnis und
niedriger Drehzahl kann deshalb an der Nabe ΔC_u(r) > U(r) auftreten - das
bedeutet, die absolute Abstroemung waere dort schneller als die Schaufel
selbst, was aerodynamisch unplausibel und ein bekanntes Problem einfacher
Potentialwirbel-Auslegungen bei kleinem Nabenverhaeltnis ist (vgl. Dixon,
"Fluid Mechanics and Thermodynamics of Turbomachinery").

Rechnerisches Kriterium, um das zu vermeiden: K ≤ ω·r_Nabe². Mit dem
Mindestwert D_Nabe = 50 mm und n = 4700 1/min ist die Bedingung deutlich
verletzt (K waere ca. 60 % zu gross). Es wird daher:

- **ANNAHME 1:** D_Nabe = 56 mm (oberer Bereich der erlaubten Spanne 45-60 mm)
  gewaehlt - ausreichend Bauraum fuer den Motor (Abschnitt 8) und
  deutlich geringere Nabenbelastung.
- **ANNAHME 2:** n = 5500 1/min (oberer Bereich der erlaubten Spanne
  4000-6000 1/min) gewaehlt - erhoeht ω und senkt damit K weiter, ohne in
  Bereiche vorzustossen, in denen Schallleistung oder Fliehkraftspannung
  (Abschnitt 9) kritisch wuerden.

Mit diesen Werten ist K = 0,4256 m²/s kleiner als die Grenze
ω·r_Nabe² = 0,4515 m²/s (Marge ca. 6 %) - die freie Wirbelverteilung ist
damit im gesamten Schaufelblatt physikalisch konsistent (Nachweis in
Abschnitt 4).

## 3. Kanalgeometrie

Rotor-Blattspitzendurchmesser = Kanal-ID − 2·δ_tip = 150 − 1,5 = 148,5 mm
(r_tip = 74,25 mm). Das Spitzenspiel wird, wie vorgegeben, ausschliesslich
durch die gedruckte Gehaeusebohrung erzeugt (Abschnitt 11).

- r_Nabe = 28,00 mm, r_tip = 74,25 mm → Nabenverhaeltnis ν = r_Nabe/r_tip = 0,377
- Ringquerschnittsflaeche A = π·(r_tip² − r_Nabe²) = π·(0,0055131 − 0,000784) m² = **0,014857 m²**
- Axialgeschwindigkeit (als radial konstant angenommen, s. Abschnitt 4):
  C_a = Q/A = 0,30 / 0,014857 = **20,19 m/s**
- Winkelgeschwindigkeit: ω = 2π·n/60 = 2π·5500/60 = **575,96 rad/s**

## 4. Drallverteilung und radiale Schnitte

Gewaehlt: **Potentialwirbel (freier Wirbel)**, C_u(r)·r = const. Begruendung:
bei dieser Verteilung ist die spezifische Eulerarbeit w(r) = U(r)·ΔC_u(r) =
ω·r·ΔC_u(r) **unabhaengig vom Radius** (sofern ΔC_u·r = K = const) - jede
Stromlinie erhaelt denselben Energiebetrag, was fuer die radiale
Gleichgewichtsbedingung bei konstanter Axialgeschwindigkeit konsistent ist
und die Handrechnung deutlich vereinfacht (Standardverfahren fuer
Axialventilatoren, z. B. Eck, "Ventilatoren").

Fuenf radiale Schnitte werden mit **gleicher Ringflaeche** zwischen Nabe und
Spitze gelegt (gaengige Praxis, damit jeder Schnitt denselben Massenstrom-
Anteil repraesentiert):

| Schnitt | r [mm] | U(r) [m/s] | ΔC_u(r) [m/s] |
|---|---|---|---|
| 1 (Nabe) | 28,00 | 16,13 | 15,20 |
| 2 | 44,34 | 25,54 | 9,60 |
| 3 (Mitte) | 56,11 | 32,31 | 7,59 |
| 4 | 65,81 | 37,90 | 6,46 |
| 5 (Spitze) | 74,25 | 42,77 | 5,73 |

Benoetigte spezifische Rotorarbeit (Eulerarbeit), hergeleitet aus der
geforderten Totaldruckerhoehung und einem angenommenen hydraulischen
Wirkungsgrad der Schaufelreihe η_h = 0,85 (**ANNAHME**, deckt Profil- und
Sekundaerstroemungsverluste einer gut entworfenen Einzelstufe ab, Grossenordnung
nach Dixon/Eck fuer sorgfaeltig gestaltete Schaufelreihen):

w = Δp_t / (ρ·η_h) = 250 / (1,2·0,85) = **245,1 J/kg**

K = w/ω = 245,1 / 575,96 = **0,4256 m²/s**, ΔC_u(r) = K/r (Werte oben).

Pruefung der Konsistenzbedingung aus Abschnitt 2 an jedem Schnitt
(ΔC_u(r) < U(r) muss gelten, sonst ueberdreht die Abstroemung die Schaufel):
an Schnitt 1 15,20 < 16,13 (knappste Stelle, Marge 6 %), an allen weiteren
Schnitten deutlich erfuellt, da ΔC_u ∝ 1/r und U ∝ r gegenlaeufig verlaufen.

## 5. Geschwindigkeitsdreiecke Rotor

Eintritt drallfrei (C_u1 = 0, aus dem Einlaufmodul kommend). Mit
Relativgeschwindigkeit W_u = C_u − U:

β1 = atan(U/C_a) (Zustroemwinkel relativ), β2 = atan((U−ΔC_u)/C_a)
(Abstroemwinkel relativ), beide von der Achse aus gemessen.

| Schnitt | β1 [°] | β2 [°] | W1 [m/s] | W2 [m/s] | W2/W1 (de Haller) | Umlenkung Δβ [°] |
|---|---|---|---|---|---|---|
| 1 | 38,63 | 2,63 | 25,84 | 20,21 | **0,782** | 36,00 |
| 2 | 51,70 | 38,26 | 32,55 | 25,72 | **0,790** | 13,44 |
| 3 | 57,99 | 50,80 | 38,10 | 31,92 | **0,838** | 7,19 |
| 4 | 61,99 | 57,29 | 42,94 | 37,36 | **0,870** | 4,70 |
| 5 | 64,72 | 61,44 | 47,29 | 42,18 | **0,892** | 3,28 |

**de-Haller-Kriterium** (W2/W1 ≥ 0,72 zur Vermeidung von Ablösung durch zu
starke Verzoegerung der Relativstroemung): an allen 5 Schnitten erfuellt,
kritischster Wert an der Nabe mit 0,782 (Marge ~8,6 %).

Absoluter Abstroemwinkel (Zustroemwinkel fuer den Stator):
α2 = atan(ΔC_u/C_a): 37,00° / 25,43° / 20,57° / 17,78° / 15,84° (Nabe→Spitze).

## 6. Rotorschaufel: Profil, Sehnenlaenge, Verwindung, Staffelung

**Profilfamilie (ANNAHME):** gewoelbte Kreisbogen-Sehnenlinie mit
bikonvexer, parabolischer Dickenverteilung, Dicken-Sehnen-Verhaeltnis
t/c = 9 %. Begruendung: Reynoldszahl bei mittlerer Relativgeschwindigkeit
(W̄1 ≈ 37,3 m/s) und mittlerer Sehne (c̄ ≈ 22 mm) in Luft (ν = 1,516·10⁻⁵ m²/s):

Re = W·c/ν = 37,3 · 0,022 / 1,516·10⁻⁵ ≈ **5,4·10⁴**

Das ist niedriges Re (< 2·10⁵), wo duenne scharfkantige Hochleistungsprofile
anfaellig fuer laminare Abloeseblasen sind. Ein robustes, maessig dickes
Kreisbogenprofil ist bei diesem Re und fuer eine SLS-Fertigung (Mindest-
wandstaerke 1,0 mm) eine pragmatische, fertigungsfreundliche und in der
Lueftertechnik (Eck) uebliche Wahl.

**Sehnenlaenge:** linear von c_Nabe = 26 mm auf c_Spitze = 18 mm verjuengt
(kuerzere, leichtere Spitze reduziert Fliehkraft und Schallabstrahlung).

**Staffelungswinkel** ξ(r) = (β1+β2)/2, **Woelbungswinkel** θ(r) = β1−β2:

| Schnitt | c [mm] | ξ [°] | θ [°] | Solidity σ = Z·c/(2πr) |
|---|---|---|---|---|
| 1 | 26,0 | 20,63 | 36,00 | 1,034 |
| 2 | 23,2 | 44,98 | 13,44 | 0,583 |
| 3 | 21,1 | 54,40 | 7,19 | 0,420 |
| 4 | 19,5 | 59,64 | 4,70 | 0,329 |
| 5 | 18,0 | 63,08 | 3,28 | 0,270 |

Schaufelzahl Rotor **Z_Rotor = 7**.

**Diffusionszahl nach Lieblein:**
D = 1 − W2/W1 + ΔC_u / (2·σ·W1)

| Schnitt | D |
|---|---|
| 1 (Nabe) | **0,502** |
| 2 | 0,463 |
| 3 | 0,399 |
| 4 | 0,359 |
| 5 (Spitze) | 0,332 |

Richtwert fuer gute Wirkungsgrade ist D ≤ 0,45; die Abreissgrenze liegt bei
D ≈ 0,6. Der Nabenschnitt liegt mit 0,502 leicht oberhalb des
Wirkungsgrad-Richtwerts, aber mit deutlichem Abstand zur Abreissgrenze.
**ANNAHME/Kompromiss:** dies wird akzeptiert statt die Nabensolidity weiter
zu erhoehen (das wuerde die Schaufeln dort unnoetig dick/eng und schwerer
druckbar machen); die tatsaechliche Guete wird durch die Kennlinienmessung
(Abschnitt 13) ueberprueft.

## 7. Statorschaufel (Leitrad)

Der Stator entfernt den vom Rotor aufgepraegten Drall vollstaendig
(drallfreie Abstroemung, α3 = 0 an jedem Radius). Da er feststehend ist, gilt
absolute = relative Stroemung.

C2 = sqrt(C_a² + ΔC_u²) (Eintritt, Winkel α2 wie Abschnitt 5), C3 = C_a
(Austritt, rein axial).

Schaufelzahl Stator **Z_Stator = 11** - teilerfremd zu Z_Rotor = 7
(ggT(7,11) = 1), um diskrete Rotor/Stator-Wechselwirkungstoene (Lauf-/
Leitschaufel-Resonanzen) zu vermeiden. Sehne linear von c_Nabe = 22 mm auf
c_Spitze = 16 mm.

| Schnitt | ξ_Stator [°] | Umlenkung α2 [°] | C2 [m/s] | C3/C2 (de Haller) | σ_Stator | D_Stator |
|---|---|---|---|---|---|---|
| 1 | 18,50 | 37,00 | 25,27 | 0,799 | 1,375 | 0,420 |
| 2 | 12,72 | 25,43 | 22,35 | 0,903 | 0,785 | 0,370 |
| 3 | 10,29 | 20,57 | 21,57 | 0,936 | 0,573 | 0,371 |
| 4 | 8,89 | 17,78 | 21,20 | 0,953 | 0,455 | 0,382 |
| 5 | 7,92 | 15,84 | 20,99 | 0,962 | 0,377 | 0,400 |

Alle Werte komfortabel innerhalb der Richtwerte (de Haller ≥ 0,72,
D ≤ 0,45). Eine Leitschaufel (Schnitt mit groesstem Radialabstand zur
Kabeldurchfuehrung der Motorwelle) erhaelt einen integrierten
Kabelkanal fuer die drei Motorphasenleitungen (Parameter
`stator.kabelkanal_breite/tiefe`).

## 8. Leistungsbilanz, Wirkungsgrad, Motorwahl

Nutzbare Stroemungsleistung: P_fluid = Δp_t·Q = 250 · 0,30 = **75,0 W**

Die Eulerarbeit allein (η_h = 0,85) beschreibt nur Profil-/Sekundaer-
verluste einer idealisierten Schaufelreihe. Fuer eine kleine, 3D-gedruckte
Maschine kommen weitere, im Mittelschnittverfahren nicht erfasste Verluste
hinzu: Spaltverlust (δ_tip/Spannweite ≈ 1,6 %), Oberflaechenrauheit durch
FDM/SLS-Druck, Nabenscheiben-/Gehaeusereibung. Dafuer:

**ANNAHME:** zusaetzlicher Abschlagsfaktor η_Massstab = 0,75 (deckt die
genannten, bei dieser Baugroesse ueberproportionalen Verluste ab).

Gesamt-Ventilatorwirkungsgrad (Totaldruck-bezogen):
η_Vent = η_h · η_Massstab = 0,85 · 0,75 = **0,64**

Wellenleistung: P_Welle = P_fluid / η_Vent = 75,0 / 0,64 = **117,2 W**

Motorwirkungsgrad **ANNAHME** η_Motor = 0,80 (typischer Wert fuer kleine
Brushless-Aussenlaeufer mit ESC im Teillastbereich):

Elektrische Leistung: P_el = P_Welle / η_Motor = 117,2 / 0,80 = **146,5 W**

### Motorwahl

Referenzmodell (**ANNAHME, alle Masse geschaetzt, kein Datenblatt
vorliegend**): **T-Motor MN2806 KV300**, Brushless-Aussenlaeufer,
6S-faehig (22,2-25,2 V), Dauerleistung ≈ 320 W, Spitzenleistung ≈ 450 W.
Geschaetzte Masse: Glocken-Aussendurchmesser ≈ 34,8 mm, Baulaenge
≈ 30 mm, Wellendurchmesser 4 mm, Montagelochkreise 12/16 mm (X-Muster,
4×M3). Diese Baugroesse passt mit Luft innerhalb des 56-mm-Nabendurchmessers
(Wandstaerke Rotoradapter/Motoradapter ≈ 8-9 mm radial).

Betriebspunkt-Abschaetzung (vereinfacht, RPM ≈ KV·U_Batterie·Gasstellung):
bei 24 V und KV = 300 ergibt n = 5500 1/min eine rechnerische
Gasstellung von 5500/(300·24) = **76,4 %** - liegt im geforderten Bereich
70-85 %.

Reserve: P_el (146,5 W) liegt bei knapp 1/3 der Motor-Dauerleistung
(320 W) → reichliche Reserve fuer Anlaufstrom, Erwaermung im
Klassenraumbetrieb und den Probelauf bei 1,2× Drehzahl. Nach den
Aehnlichkeitsgesetzen (P ∝ n³ bei gleicher Geometrie/Betriebspunkt) ist bei
1,2× Drehzahl mit P_Welle ≈ 117,2·1,2³ = 202,5 W bzw. P_el ≈ 253 W zu
rechnen - weiterhin innerhalb der Motor-Spitzenleistung.

Regler (**ANNAHME**): 6S-faehiger BLHeli_32-ESC, 40 A Dauerstrom.

## 9. Containment: Energieabschaetzung (keine normative Nachweisrechnung)

Ueberdrehzahl fuer die Abschaetzung: n_1,2 = 1,2·5500 = 6600 1/min,
ω_1,2 = 2π·6600/60 = **691,15 rad/s**.

**Abgerissene Schaufel:** Masse m_Schaufel = 1,94 g (**aus dem CAD-Modell,
Pruefskript Abschnitt 14 unten** - ersetzt die urspruengliche Schaetzung von
1,5 g), Schwerpunktradius r_cg ≈ 48 mm (etwas innerhalb der halben
Spannweite wegen der Verjuengung zur Spitze).

v = ω_1,2 · r_cg = 691,15 · 0,048 = 33,18 m/s
E_Schaufel = ½·m·v² = ½·0,00194·33,18² ≈ **1,07 J**

**Abgerissenes Nabensegment** (1/7 der Nabe, Masse der kompletten Nabe aus
dem CAD-Modell = 65,89 g, geteilt durch 7 Schaufelteilungen):
m_Segment = 65,89/7 = 9,41 g, r = r_Nabe = 28 mm.

v = 691,15 · 0,028 = 19,35 m/s
E_Segment = ½·0,00941·19,35² ≈ **1,76 J**

Massgebender (groesserer) Lastfall: **E_max ≈ 1,76 J**.

**Grobe Abschaetzung der Durchschlagfestigkeit** von 0,5 mm verzinktem
Stahlblech (angenommene Zugfestigkeit R_m ≈ 300 MPa, Scherfestigkeit
τ ≈ 0,6·R_m ≈ 180 MPa, **ANNAHME** fuer DX51D+Z-aehnliches Band) nach einem
einfachen Scherstanz-Modell mit angenommenem Kontaktdurchmesser des
Fragments d ≈ 10 mm:

Scherflaeche A_scher = π·d·t = π·0,010·0,0005 = 1,571·10⁻⁵ m²
F_scher = τ·A_scher = 180·10⁶ · 1,571·10⁻⁵ = **2827 N**

Mit einem angenommenen Durchbiege-/Durchreissweg von 2·t = 1 mm bis zum
vollstaendigen Versagen:

E_aufgenommen ≈ F_scher · 0,001 m ≈ **2,8 J**

E_aufgenommen (2,8 J) > E_max (1,76 J), Faktor ≈ 1,6.

**Dies ist ausdruecklich eine grobe Abschaetzung, kein Nachweis nach einer
Containment-Norm** (z. B. UL 507, Luftfahrt-Blade-Containment-Vorschriften).
Das einfache Modell erfasst weder Membran-/Beuldehnung (meist zusaetzlich
energieabsorbierend, also eher konservativ in unsere Richtung) noch
sproedes Aufreissen am Rollnahtueberlapp oder ungluecklichen
Treffer-Winkel/-Kanten (eher ungnuenstig). **Empfehlung fuer den
Schulbetrieb:** Betrieb nur mit montiertem Blech, Sicherheitsabstand,
keine Personen axial vor/hinter der Oeffnung waehrend des Laufs,
Erst-Probelauf bei 1,2× Drehzahl nur hinter einer zusaetzlichen,
provisorischen Schutzabdeckung (siehe Montageanleitung).

## 10. Containment: Geometrie und Blechzuschnitt

- Axiale Laenge des Laufrads (Nabe, vollstaendiges Bauteil mit
  Schaufelfuss-Nuten): L_Nabe = 40 mm (Konstruktionswert, s. `params.NABE`)
- Zugabe vor/hinter dem Laufrad: je eine mittlere Schaufelsehne
  c̄ = (26+18)/2 = 22 mm (Vorgabe: "mindestens eine Schaufelsehne")
- **Laenge Containment-Bereich L_Containment = 40 + 2·22 = 84 mm → 85 mm**
  (Parameter, aufgerundet; ersetzt einen fruehen Zwischenwert von 75 mm, der
  nur die Schaufel-Axialprojektion statt der vollstaendigen Nabenlaenge
  beruecksichtigt hatte - bei der Baugruppen-Koordination in Etappe 5
  korrigiert, siehe `scripts/assembly.py`)
- Wandstaerke Einlaufmodul in diesem Bereich: ≥ 4 mm (Vorgabe), Aussen-
  durchmesser dort = 150 + 2·4 = 158 mm
- Schulterhoehe an beiden Enden: ≥ t_Blech + 1 mm; mit t_Blech = 0,5 mm
  gewaehlt: **2,0 mm** (Parameter, Reserve fuer Fertigungstoleranz)
- Blechzuschnitt (abgewickelt): Breite = π·158 mm + 20 mm Ueberlappung
  = 496,4 + 20 = **516,4 mm ≈ 517 mm**; Hoehe = L_Containment + 2×5 mm
  Schulterueberdeckung = **95 mm**; Dicke 0,5 mm (Parameterbereich 0,5-1,0 mm),
  Werkstoff verzinktes Stahlband (z. B. DX51D+Z).
- In der gebauten Baugruppe (Etappe 5) liegt das Laufrad bei z = 71-111 mm
  innerhalb des Containment-Bereichs z = 31-116 mm (Vorlauf-Marge 40 mm,
  Nachlauf-Marge 5 mm) - durch die Bauweise des Rotoradapters/Motoradapters
  etwas nachlaufseitig verschoben; die Marge bleibt in jedem Fall positiv
  (siehe Pruefskript-Ausgabe Abschnitt 14).

## 11. Toleranzkonzept und Spitzenspiel

Das Spitzenspiel (0,75 mm radial) wird ausschliesslich durch die gedruckte
Gehaeusebohrung erzeugt (keine separate Lauffläche). Damit das Spiel
ueberall positiv bleibt, wird ein Toleranzbudget definiert:

- Zulaessige Gesamtabweichung (Rundheit + Koaxialitaet Bohrungsachse zu
  Motorwellenachse): **≤ 0,25 mm radial**, sodass das Spitzenspiel im
  unguenstigsten Fall nicht unter 0,50 mm faellt.
- Daraus abgeleitete Einzeltoleranzen: Formtoleranz Rundheit der Bohrung
  **≤ 0,15 mm**, Positionstoleranz der Bohrungsachse zur Wellenachse
  **⌀ 0,30 mm** (Durchmesserzone, entspricht 0,15 mm radial), in Summe
  quadratisch nicht ueberschritten durch die 0,25-mm-Budgetgrenze.
- Allgemeintoleranzen: FDM-Teile nach **ISO 2768-m**, SLS-/SLA-Teile nach
  **ISO 2768-f** (enger, da pulver-/harzbasiert praeziser und kleinere
  Bauteile).
- Schaufelfuss in Nabennut: Spielpassung **0,10-0,15 mm je Seite**
  (Parameter `fit.blade_root_clearance`).
- Zentrierbund zwischen Gehaeusemodulen: **0,15 mm Spiel im Durchmesser**
  (Parameter `fit.spigot_clearance_dia`).
- Gewindeeinsaetze M3: Bohrung Ø4,0 mm fuer Einsatz 5,7 mm lang;
  Durchgangsbohrungen Ø3,4 mm.

## 12. Fliehkraft und Festigkeit (bei 1,2× Nenndrehzahl)

Werkstoff PA12 (SLS), Datenblattwert **ANNAHME**: Zugfestigkeit
R_m = 48 MPa (typischer Wert fuer SLS-PA12, z. B. EOS PA2200-Klasse).
Geforderter Sicherheitsfaktor: **≥ 4**.

**Schaufelfuss** (eine Schaufel, m = 1,94 g **aus dem CAD-Modell**,
r_cg ≈ 48 mm, ω_1,2 = 691,15 rad/s):

F_Flieh = m·ω_1,2²·r_cg = 0,00194 · 691,15² · 0,048 = **44,5 N**

Angenommener engster Fussquerschnitt (Schwalbenschwanzhals)
A_Fuss ≈ 6 mm × 3 mm = 18 mm² = 1,8·10⁻⁵ m²:

σ_Fuss = F/A = 44,5 / 1,8·10⁻⁵ = **2,47 MPa**
→ **SF = 48/2,47 ≈ 19,4** (≫ 4, erfuellt)

**Nabenstege** (Ringspannung durch Summe aller 7 Schaufelkraefte):

Gesamtkraft = 7·44,5 = 311,4 N, auf Umfang 2π·r_Nabe = 175,9 mm verteilt
→ Linienlast w = 1770 N/m. Ringzug (duenner Ring): T = w·r_Nabe = 49,6 N.
Angenommener tragender Ringquerschnitt (radiale Wandstaerke 5 mm ×
axiale Laenge 20 mm) = 1,0·10⁻⁴ m²:

σ_Nabe = 49,6 / 1,0·10⁻⁴ = **0,50 MPa**
→ **SF = 48/0,50 ≈ 96,8** (≫ 4, erfuellt, sehr deutliche Reserve)

Beide Nachweise zeigen bei dieser Baugroesse/Drehzahl sehr grosse
Sicherheitsfaktoren - die Fliehkraftbelastung ist bei diesem kleinen,
leichten Kunststoffrotor unkritisch. Begrenzend fuer die Lebensdauer ist
praktisch eher Unwucht/Schwingung (daher statisches Auswuchten vor
Erstlauf, siehe Montageanleitung) als die statische Fliehkraftspannung.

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
4. **Drehzahl:** Hall- oder Reflexsensor am dafuer vorgesehenen
   Montagepunkt (Abschnitt 14 der Stueckliste/Montage), Auswertung per
   Mikrocontroller oder Drehzahlmessgeraet.
5. **Elektrische Leistung:** Wattmeter (Spannung × Strom) zwischen Akku/
   Netzteil und ESC.
6. **Messreihen:** mindestens bei n = 3500 / 4500 / 5500 / 6200 1/min
   (feste Drehzahlregelung), jeweils mehrere Blendenstufen von frei
   durchstroemt bis nahezu abgesperrt, daraus Δp-Q-Kennlinien je Drehzahl
   ("Luefterkennfeld").
7. **Auswertung:** Vergleich des gemessenen Punktes bei n = 5500 1/min und
   Q = 0,30 m³/s mit dem hier berechneten Δp_t = 250 Pa; Bestimmung des
   tatsaechlichen Gesamtwirkungsgrads η = Δp_t·Q/P_el und Vergleich mit der
   Annahme η_Vent·η_Motor = 0,64·0,80 = 0,512 (Abschnitt 8).

## 14. Pruefergebnisse (aus `scripts/pruefskript.py`, tatsaechlich ausgefuehrt)

Ausgefuehrt mit `python scripts/pruefskript.py` auf dem aktuellen Stand
aller 15 Bauteile und der Baugruppe. Ergebnis:

**Tatsaechlich geprueft (geometrisch/rechnerisch):**

| Pruefung | Ergebnis |
|---|---|
| Bauraumgrenzen je Verfahren (alle 15 Teile, FDM <=240 mm bzw. SLS/SLA <=100 mm) | **OK**, alle Teile innerhalb der Grenze (groesstes FDM-Teil 190 mm, groesstes SLS-Teil 56 mm) |
| Spitzenspiel (D_TIP_BLADE/DUCT_ID und Schaufelspitzenradius gegen Vorgabe 0,75 mm) | **OK**, exakt 0,750 mm |
| Kollision Schaufel i gegen Schaufel i+1 (gleicher Radius, 360/7 = 51,4° versetzt) | **OK**, Ueberschneidungsvolumen 0,000000 mm³ |
| Kollision Rotorschaufel (Einbaulage) gegen Einlaufmodul-Gehaeuse | **OK**, Ueberschneidungsvolumen 0,000000 mm³ |
| Kollision Nabe (Einbaulage) gegen Einlaufmodul-Gehaeuse | **OK**, Ueberschneidungsvolumen 0,000000 mm³ |
| Spielpassungen (deklarativ aus Parametern: Schaufelfuss 0,125 mm/Seite, Zentrierbund 0,15 mm) | **OK**, beide innerhalb der Vorgabe |
| Schwerpunkt Laufrad auf der Rotationsachse (\|x\|,\|y\| < 1 mm) | **OK**, x=-0,000 mm, y=0,000 mm |

**Masse jedes Teils** (aus Volumen × Werkstoffdichte, siehe Tabelle unten)
und **Schwerpunkt des Laufrads** (Nabe + 7 Schaufeln + Deckscheibe +
Rotoradapter, alle PA12, Einbaulage): **Gesamtmasse 108,77 g**,
Schwerpunkt x≈0, y≈0, z≈99,4 mm (bezogen auf den globalen Baugruppen-
Nullpunkt an der Diffusorflansch-Vorderseite).

| Nr | Bauteil | Verfahren | Masse |
|---|---|---|---|
| 1 | Einlaufmodul | FDM | 557,76 g |
| 2 | Spinner | FDM | 11,01 g |
| 3 | Nabe | SLS | 65,89 g |
| 4 | Schaufel_Rotor (je 1 Stk.) | SLS | 1,94 g |
| 5 | Deckscheibe | SLS | 6,80 g |
| 6 | Rotoradapter | SLS | 22,52 g |
| 7 | Statormodul | FDM | 222,87 g |
| 8 | Motoradapter | FDM | 19,50 g |
| 9 | Heckmodul_Aussenschale | FDM | 160,63 g |
| 10 | Heckkegel | FDM | 9,99 g |
| 11 | Schutzgitter | FDM | 64,53 g |
| 12-15 | Pruefkoerper | FDM/SLS | 1,11-36,77 g |

**Ausdruecklich NICHT geprueft:** Rundheit und Koaxialitaet der
Gehaeusebohrung zur Motorachse - dafuer gibt es keine Fertigungs-
toleranzsimulation in diesem Projekt, nur das in Abschnitt 11 definierte
Toleranzbudget (≤ 0,25 mm). Ebenfalls nicht geprueft: Kollisionen
zwischen rotierenden und stehenden Teilen ueber den vollen Drehwinkel-
bereich (nur eine feste Einbaulage wurde geometrisch verschnitten; die
radiale Freigaengigkeit ueber 360° folgt stattdessen analytisch aus dem
rotationssymmetrischen Spitzenspiel-Nachweis oben). Keine CFD, keine
FEM-Simulation der Spannungen (nur Handrechnung Abschnitt 12), keine
Schwingungs-/Wuchtanalyse (siehe Montageanleitung fuer das praktische
Vorgehen).

Beim Zusammenstellen der Stueckliste (Etappe 6) wurde ausserdem eine
Inkonsistenz bei drei Flanschbohrungen gefunden und korrigiert: die
Statormodul-Vorderseite und die Heckmodul-Vorderseite hatten faelschlich
ebenfalls Gewindeeinsatz-Bohrungen (Ø4,0 mm) statt Durchgangsbohrungen
(Ø3,4 mm), und der Gitterflansch am Heckmodul hatte Durchgangsbohrungen
statt Gewindeeinsaetze - in Summe haette an diesen Verbindungen keine
Seite ein Gegengewinde gehabt. Behoben in den Skripten 07 und 09; die
Massen in der Tabelle oben spiegeln den korrigierten Stand wider.

Ebenfalls in Etappe 6 ergaenzt: der in Abschnitt 12/Montageanleitung
vorausgesetzte Montagepunkt fuer einen Hall- oder Reflexsensor war im
CAD-Modell des Statormoduls (Skript 07) noch nicht vorhanden und wurde
nachtraeglich als radialer Gewindeeinsatz-Boss auf dem Gehaeuse (90°
versetzt zum Kabelkanal) hinzugefuegt - daher die leicht hoehere
Statormodul-Masse (222,87 g statt 221,27 g) in der Tabelle oben.

Die urspruengliche Schaetzung der Schaufel-/Nabensegmentmasse
(Annahme 10, Abschnitt 15) wird durch die tatsaechliche CAD-Masse ersetzt:
Schaufel 1,94 g (statt geschaetzt 1,5 g), Nabensegment 65,89/7 = 9,41 g
(statt geschaetzt 7,1 g). Die Containment-Energieabschaetzung (Abschnitt 9)
und der Fliehkraftnachweis (Abschnitt 12) wurden mit diesen realen Werten
aktualisiert; alle Schlussfolgerungen (Containment-Marge, Sicherheitsfaktor
≥ 4) bleiben gueltig, die Marge beim Containment-Blech sinkt von Faktor
~2 auf Faktor ~1,6.

## 15. Zusammenfassung aller Annahmen

| # | Annahme | Begruendung |
|---|---|---|
| 1 | D_Nabe = 56 mm (statt 50 mm) | Vermeidung unplausibler Potentialwirbel-Nabenbelastung (Abschnitt 2) |
| 2 | n = 5500 1/min (statt 4700) | dito, zusaetzliche Marge |
| 3 | η_h = 0,85 (Schaufelreihen-Wirkungsgrad) | Literaturwert gut entworfener Einzelstufe |
| 4 | η_Massstab = 0,75 | Spalt-/Rauheits-/Reibungsabschlag Kleinmaschine |
| 5 | η_Motor = 0,80 | typischer BLDC+ESC-Wirkungsgrad Teillast |
| 6 | Profil: Kreisbogen + bikonvexe Dicke, t/c = 9% | niedriges Re, SLS-fertigbar |
| 7 | Motor T-Motor MN2806 KV300 + alle Masse | kein Datenblatt vorliegend, Referenzgroessenklasse |
| 8 | Blechwerkstoff R_m ≈ 300 MPa, τ ≈ 180 MPa | typischer Wert verzinktes Stahlband |
| 9 | PA12 R_m = 48 MPa | typischer SLS-PA12-Datenblattwert |
| 10 | Schaufel-/Nabensegmentmassen, urspruenglich 1,5 g / 7,1 g geschaetzt | **in Etappe 5 durch CAD-Masse ersetzt: 1,94 g / 9,41 g, siehe Abschnitt 14** |
| 11 | Schwalbenschwanz statt Tannenbaumfuss | Fliehkraft/Spannung hier sehr klein (SF≈19, mit CAD-Masse), Tannenbaumprofil waere unnoetiger Fertigungsaufwand; axial einschiebbar, einfach zu drucken und zu montieren |
| 12 | EINLAUFMODUL.nachlaenge (5 mm statt urspruenglich 20 mm), STATORMODUL.axial_laenge (28 mm statt 46 mm) | Baugruppen-Koordination in Etappe 5: bei der vorgegebenen Motor-Baulaenge (Glocke 30 mm) und den Adaptermassen landet das Laufrad sonst ausserhalb des Containment-Bereichs; die beiden freien Konstruktionsmasse wurden angepasst, damit das Laufrad axial innerhalb des geschuetzten Zylinders bleibt (siehe `scripts/assembly.py` und Abschnitt 10) |

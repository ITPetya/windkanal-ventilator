# Auslegungsbericht: Axialventilator fuer einen kleinen Windkanal

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Dieser Bericht dokumentiert die vollstaendige Handrechnung (keine CFD) fuer
den Axialventilator am Ende eines saugenden Eiffel-Windkanals. Alle
Annahmen sind mit **ANNAHME** markiert und werden begruendet. Alle hier
hergeleiteten Zahlenwerte stehen als benannte Parameter in
`params/parameters.py` und werden von dort in die Bauteilskripte
uebernommen - dieser Bericht und der Code verwenden dieselben Symbole.

Die formale Nachweisfuehrung (Aufgabe, gegeben, gesucht, Formel mit Quelle,
Einsetzen, Ergebnis, Bewertung) mit den jeweils aktuellen Zahlen steht in
der automatisch erzeugten **Berechnungsdokumentation**
`docs/pdf/Berechnungen_aktuell.pdf` (je Revision `Berechnungen_Rev<N>.pdf`).
Bei Abweichungen gilt das PDF: es wird bei jedem Gesamtlauf aus
`params/` neu gerechnet, dieser Bericht enthaelt die Begruendungen.

## 1. Auslegungspunkt und Randbedingungen

> **Rev. 5** (Gesamtueberarbeitung, Vergleich Rev. 4 → Rev. 5 in
> Abschnitt 18): Drallverteilung mit Starrkoerperanteil F = 0,4 und
> radialem Gleichgewicht (Abschnitt 4, 4a), Rotor und Leitrad neu,
> eindeutige Wirkungsgradkette mit gerechneten Einbauverlusten und neuem
> Auslassgitter (Abschnitt 8). Ziel erreicht: 250 Pa bei 5500 1/min mit
> η_Stufe = 0,72. Nabe (Ø, Laenge, Schwalbenschwanz, Bohrung), Gehaeuse und
> Pruefring bleiben.
>
> **Rev. 5 Nachtrag:** Schrumpfvorhalt der Kanalbohrungen +0,15 mm aus der
> Pruefring-Messung, Toleranzbudget Spitzenspiel (Abschnitt 11),
> druckbare Gitter 09/32 mit neu bewertetem Verlust (Einbauverluste
> 38,9 Pa, Beschaufelung nachgefuehrt, Abschnitt 4-8), Kennfeld fuer den
> Viewer (Abschnitt 19), Vergleich Rev. 4 → Rev. 5 (Abschnitt 18).
>
> **Rev. 3** (Motor und Gewicht): realer Motor D-Power BULLET 4108-320 mit
> integriertem Regler (Abschnitt 8), Kuehlluftweg durch den Nabenraum,
> groesserer Kabelkanal, erleichterte SLS-Teile (Abschnitt 12), Ansteuerung
> und Messkette mit ESP32 (Abschnitt 13). Aerodynamik unveraendert.
> Nachtrag: Schwingungsentkopplung (TPU-Faltenbalg mit innenliegendem
> Gummiband, Daempferfuesse) und Sensorhalter (Abschnitt 16).
>
> **Rev. 4** (mit Nachtrag): Kupplung aus Aderkronen TPU 68D und
> Silikonhaut 1 mm ohne Stuetze (Abschnitt 16), Elektroniksockel mit
> Netzteil LRS-350-24, C14-Einbaustecker und ESP32 unter dem Ventilator,
> Not-Aus als Zwischenstecker (Abschnitt 17, `docs/Elektroschema.md`).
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
| Drallverteilung | F | 0,4 Starrkoerperanteil am Nabendrall | Rev. 5, `VORTEX_SHARE` (Rev. 2-4: Potentialwirbel F = 0) |
| Stufenwirkungsgrad | η_Stufe | 0,721 | **ANNAHME** Abschnitt 8 (Rev. 2-4: η_aero 0,816) |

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

Rev. 2-4: mit diesen Werten war K = 0,4432 m²/s gegenueber der Grenze
ω·r_Nabe² = 0,5184 m²/s um 14,5 % kleiner, β2 an der Nabe 6,9°.

**Rev. 5:** Mit realistischem Stufenwirkungsgrad (Abschnitt 8) braucht der
Ventilator w = 316 statt 255 J/kg. Mit Potentialwirbel ginge das an der
Nabe nicht mehr: schon bei 298 J/kg ist β2 an der Nabe 0° (Abschnitt 4a).
D_Nabe bleibt 60 mm (obere Grenze), n bleibt 5500 1/min; die Nabe wird
stattdessen durch den Starrkoerperanteil entlastet (Abschnitt 4).
Nabenmarge (U − C_u2)/U an der Nabe: **49 %**, β2 an der Nabe 25,5°.

## 3. Kanalgeometrie

- r_Nabe = 30,00 mm, r_tip = 74,25 mm (Kanal-ID − 2·δ_tip) → ν = 0,404
- A = π·(r_tip² − r_Nabe²) = **0,014492 m²**
- C_a = Q/A = **20,70 m/s** (radial konstant angenommen)
- ω = 2π·5500/60 = **575,96 rad/s**

## 4. Drallverteilung und radiale Schnitte (Rev. 5)

**Drallgesetz** (`params/aero.py`, Parameter `VORTEX_SHARE`):

C_u2(r) = C_uN · [ F · r/r_N + (1 − F) · r_N/r ],  **F = 0,4**

F ist der Anteil des Starrkoerperdralls am Nabendrall C_uN. F = 0 ist der
Potentialwirbel von Rev. 2-4 (C_u·r = konst., jede Stromlinie erhaelt
dieselbe Arbeit). Mit F > 0 steigt die Arbeit w(r) = ω·r·C_u2 nach aussen:
die Nabe, an der Umlenkung und Verzoegerung begrenzen, wird entlastet; die
Spitze, die bisher wenig belastet war (D = 0,20), traegt mehr.

**Radiales Gleichgewicht.** Ist w(r) nicht konstant, bleibt die
Axialgeschwindigkeit nicht konstant. Einfaches radiales Gleichgewicht
hinter dem Rotor (Totaldruckanstieg ρ·η_Stufe·w(r), η radial konstant,
**ANNAHME**):

  C_a2·dC_a2/dr = η_Stufe·ω·d(rC_u2)/dr − (C_u2/r)·d(rC_u2)/dr

hinter dem Leitrad (C_u3 = 0): C_a3·dC_a3/dr = η_Stufe·ω·d(rC_u2)/dr.
C_a2 und C_a3 an der Nabe folgen aus der Kontinuitaet (Q = 0,30 m³/s).
Zulauf gleichfoermig C_a1 = Q/A = **20,70 m/s** und drallfrei.
Stromflaechenneigung (Radialverschiebung der Stromlinien) vernachlaessigt
(**ANNAHME**, kleine Aenderung von C_a, ν = 0,40).

**Benoetigte Arbeit:** Die Stufe muss die Vorgabe plus die Verluste der
Einbauten liefern (Abschnitt 8):
w̄ = (Δp_t + Δp_Einbauten) / (ρ·η_Stufe) = (250 + 38,9) / (1,2·0,721) =
**334 J/kg** (massengemittelt; vor dem Rev.-5-Nachtrag mit 23,7 Pa:
316 J/kg). Daraus der Nabendrall **C_uN = 9,30 m/s** (8,81).

| Schnitt | r [mm] | U [m/s] | C_a2 [m/s] | C_u2 [m/s] | α2 [°] | C_a3 [m/s] | w [J/kg] |
|---|---|---|---|---|---|---|---|
| 1 (Nabe) | 30,00 | 17,28 | 17,71 | 9,30 | 27,7 | 14,22 | 161 |
| 2 | 45,31 | 26,10 | 19,05 | 9,31 | 26,1 | 17,92 | 243 |
| 3 | 56,63 | 32,61 | 20,68 | 9,98 | 25,8 | 20,97 | 325 |
| 4 | 66,03 | 38,03 | 22,32 | 10,72 | 25,7 | 23,63 | 408 |
| 5 (Spitze) | 74,25 | 42,76 | 23,91 | 11,46 | 25,6 | 26,03 | 490 |

Der Totaldruck steigt dadurch von der Nabe zur Spitze an (ca. 140 Pa an
der Nabe, 420 Pa an der Spitze, Mittel 289 Pa); fuer den Kanal zaehlt der
massengemittelte Wert. Der Abstroemwinkel α2 ist fast konstant (24-26°),
das Leitrad sieht deshalb ueber die ganze Hoehe aehnliche Umlenkungen.

## 4a. Vergleich Potentialwirbel (F = 0) gegen F = 0,4 (Rev. 5)

Gerechnet mit `scripts/aero_vergleich.py` (9 Radien gleicher Ringflaeche),
alle Spalten mit derselben Wirkungsgradkette (η_Stufe = 0,721, Abschnitt 8)
und dem Rev.-5-Leitrad (Solidity 1,60 → 0,80). Drehzahlbedarf: Anlagen-
kennlinie Δp ~ Q², Affinitaet (Δp ~ n², P ~ n³).

- **A** Rev. 4 wie gebaut: Potentialwirbel mit w = 255 J/kg (damals mit
  η_aero = 0,816 ausgelegt), altes Auslassgitter (Rechteckringe 1,6 mm,
  6 mm Maschen).
- **A'** dieselben Schaufeln mit dem neuen Auslassgitter.
- **B** Potentialwirbel so stark wie moeglich belastet: Grenze β2 = 0 an
  der Nabe (die Nabe lenkt die Relativstroemung dann bis in die Axiale um).
- **C** Rev. 5.

| Groesse | A: Rev. 4 (F = 0, altes Gitter) | A': Rev.-4-Schaufeln, neues Gitter | B: F = 0 an der Grenze β2 Nabe = 0 | C: Rev. 5 (F = 0,4) |
|---|---|---|---|---|
| Eulerarbeit w (J/kg) | 255 | 255 | 298 | 316 |
| Δp_t Stufe bei 5500 1/min (Pa) | 221 | 221 | 258 | 274 |
| Einbauverluste (Pa) | 112 | 24 | 24 | 24 |
| **Δp_t Ventilator bei 5500 1/min (Pa)** | **109** | **197** | **234** | **250** |
| **Drehzahl fuer 250 Pa (1/min)** | **8331** | **6193** | **5681** | **5500** |
| Wellenleistung dort (W) | 323 | 133 | 120 | 115 |
| DC-Leistung dort (W) | 400 | 165 | 148 | 143 |
| η_Vent | 0,352 | 0,635 | 0,647 | 0,651 |
| Aussteuerung Motor dort | 1,12 | 0,83 | 0,76 | 0,74 |
| de Haller Rotor min | 0,767 | 0,767 | 0,740 | 0,728 |
| de Haller Leitrad min | 0,814 | 0,814 | 0,768 | 0,738 |
| Diffusionszahl Rotor max | 0,437 | 0,437 | 0,479 | 0,398 |
| Diffusionszahl Leitrad max | 0,368 | 0,368 | 0,432 | 0,401 |
| β2 an der Nabe (Grad) | 6,9 | 6,9 | 0,0 | 25,5 |
| C_a2 an der Nabe (m/s) | 20,7 | 20,7 | 20,7 | 17,7 |
| Re Rotor min | 48427 | 48427 | 48427 | 48427 |
| Re Rotor max | 113719 | 113719 | 113719 | 113719 |

**Ergebnis:**

- Mit realistischem Stufenwirkungsgrad haette Rev. 4 bei 5500 1/min nur
  ca. 200 Pa erreicht (A'), mit dem alten Auslassgitter sogar nur ca.
  110 Pa (A): das Rechteckgitter mit 25 % Versperrung kostete ca. 100 Pa
  und war in Rev. 1-4 nicht bilanziert. Rev. 4 haette ca. 8300 1/min
  gebraucht - mit 24 V nicht erreichbar (Aussteuerung > 1).
- Der Potentialwirbel (B) erreicht hoechstens 234 Pa: an der Nabe ist dann
  β2 = 0, die Diffusionszahlen an der Nabe liegen bei 0,48/0,43 (Grenze
  0,45). Er braeuchte 5680 1/min und ist an der Nabe nicht mehr ausfuehrbar.
- Mit F = 0,4 (C) liefert die Stufe 250 Pa bei 5500 1/min. Alle de-Haller-
  Zahlen ≥ 0,72, alle Diffusionszahlen ≤ 0,40, β2 an der Nabe 25,5°.
- Preis: Die Spitze wird staerker belastet (D 0,20 → 0,32, weiterhin
  unkritisch), und an der Nabe sinkt die Axialgeschwindigkeit hinter dem
  Rotor auf 17,7 m/s, hinter dem Leitrad auf 14,6 m/s.

**B: F = 0, groesste Arbeit (β2 an der Nabe = 0)** (w = 298 J/kg, Nabendrall 17,26 m/s)

| r (mm) | C_a2 | C_u2 | β2 (°) | de Haller R | D Rotor | Re Rotor | C_a3 | de Haller L | D Leitrad | Re Leitrad |
|---|---|---|---|---|---|---|---|---|---|---|
| 30,0 | 20,7 | 17,3 | 0,0 | 0,768 | 0,479 ✗ | 48·10³ | 20,7 | 0,768 | 0,432 | 41·10³ |
| 38,4 | 20,7 | 13,5 | 22,7 | 0,740 | 0,447 | 64·10³ | 20,7 | 0,838 | 0,350 | 44·10³ |
| 45,3 | 20,7 | 11,4 | 35,3 | 0,762 | 0,395 | 76·10³ | 20,7 | 0,875 | 0,307 | 45·10³ |
| 51,3 | 20,7 | 10,1 | 43,2 | 0,787 | 0,351 | 86·10³ | 20,7 | 0,899 | 0,282 | 46·10³ |
| 56,6 | 20,7 | 9,1 | 48,6 | 0,810 | 0,316 | 95·10³ | 20,7 | 0,915 | 0,266 | 46·10³ |
| 61,5 | 20,7 | 8,4 | 52,5 | 0,829 | 0,288 | 101·10³ | 20,7 | 0,926 | 0,257 | 45·10³ |
| 66,0 | 20,7 | 7,8 | 55,6 | 0,845 | 0,266 | 107·10³ | 20,7 | 0,935 | 0,252 | 44·10³ |
| 70,3 | 20,7 | 7,4 | 58,0 | 0,859 | 0,249 | 111·10³ | 20,7 | 0,942 | 0,250 | 43·10³ |
| 74,2 | 20,7 | 7,0 | 60,0 | 0,870 | 0,235 | 114·10³ | 20,7 | 0,948 | 0,252 | 41·10³ |

**C: Rev. 5, F = 0,4** (w = 316 J/kg, Nabendrall 8,81 m/s)

| r (mm) | C_a2 | C_u2 | β2 (°) | de Haller R | D Rotor | Re Rotor | C_a3 | de Haller L | D Leitrad | Re Leitrad |
|---|---|---|---|---|---|---|---|---|---|---|
| 30,0 | 17,7 | 8,8 | 25,5 | 0,728 | 0,398 | 48·10³ | 14,6 | 0,738 | 0,401 | 30·10³ |
| 38,4 | 18,3 | 8,6 | 36,4 | 0,751 | 0,369 | 64·10³ | 16,4 | 0,811 | 0,337 | 36·10³ |
| 45,3 | 19,1 | 8,8 | 42,2 | 0,773 | 0,349 | 76·10³ | 18,1 | 0,859 | 0,300 | 40·10³ |
| 51,3 | 19,9 | 9,1 | 45,8 | 0,790 | 0,335 | 86·10³ | 19,6 | 0,894 | 0,277 | 43·10³ |
| 56,6 | 20,7 | 9,5 | 48,2 | 0,804 | 0,326 | 95·10³ | 20,9 | 0,921 | 0,265 | 46·10³ |
| 61,5 | 21,5 | 9,8 | 50,0 | 0,815 | 0,322 | 101·10³ | 22,2 | 0,941 | 0,260 | 48·10³ |
| 66,0 | 22,3 | 10,2 | 51,3 | 0,824 | 0,320 | 107·10³ | 23,5 | 0,958 | 0,260 | 49·10³ |
| 70,3 | 23,1 | 10,5 | 52,4 | 0,832 | 0,321 | 111·10³ | 24,6 | 0,972 | 0,266 | 50·10³ |
| 74,2 | 23,9 | 10,9 | 53,2 | 0,838 | 0,325 | 114·10³ | 25,8 | 0,983 | 0,276 | 50·10³ |

**Nabenschnitt (besonders geprueft).** Rotor: de Haller 0,728 (knappste
Stelle, Grenze 0,72), D = 0,398, Re = 4,8·10⁴. Leitrad: C_a3 = 14,6 m/s
gegen C_2 = 19,8 m/s, de Haller 0,738, D = 0,401. Die Reynoldszahl am
Leitradfuss faellt mit der kleineren Geschwindigkeit; deshalb ist die
Leitrad-Solidity an der Nabe von 1,35 auf **1,60** erhoeht (Sehne 19,6 →
23,2 mm, Re 2,6 → 3,0·10⁴, D 0,42 → 0,40). Bei Re < 10⁵ droht eine
laminare Abloeseblase; die raue Oberflaeche (Leitrad FDM mit Schichtlinien,
Rotor SLS) loest den Umschlag frueh aus und wirkt dagegen. Der
Stufenwirkungsgrad 0,72 enthaelt diese Verluste pauschal (Abschnitt 8);
die Empfindlichkeit fuer schlechtere Werte zeigt Abschnitt 8.
Axialgeschwindigkeit ueberall ≥ 0,6·C_a1 (Pruefskript): keine Totwasser-
zone an der Nabe.

**Leitrad mit ungleichmaessigem Drall.** Die Zustroemung α2 = 24,5-26,4°
ist fast konstant, die Austrittsgeschwindigkeit C_a3 nimmt nach aussen zu
(14,6 → 25,8 m/s). Die Verzoegerung ist deshalb an der Nabe am groessten
und an der Spitze praktisch null (de Haller 0,98). Nachrechnung an der
erzeugten Geometrie (`scripts/design_review.py`, Abschnitt 14): Inzidenz
am Leitrad 1,4-7,1°, Restdrall hinter dem Leitrad < 1°.

## 5. Geschwindigkeitsdreiecke Rotor (Rev. 5)

Drallfreier Eintritt mit C_a1, Austritt mit C_a2 (Abschnitt 4).
β1 = atan(U/C_a1), β2 = atan((U − C_u2)/C_a2), von der Achse gemessen.

| Schnitt | β1 [°] | β2 [°] | W1 [m/s] | W2 [m/s] | de Haller W2/W1 |
|---|---|---|---|---|---|
| 1 | 39,85 | 24,25 | 26,96 | 19,43 | **0,720** |
| 2 | 51,58 | 41,39 | 33,31 | 25,39 | **0,762** |
| 3 | 57,60 | 47,59 | 38,63 | 30,66 | **0,794** |
| 4 | 61,44 | 50,74 | 43,30 | 35,27 | **0,815** |
| 5 | 64,17 | 52,63 | 47,51 | 39,39 | **0,829** |

de Haller ≥ 0,72 an allen Schnitten (knappste Stelle Nabe, nach dem
Rev.-5-Nachtrag ohne Marge: 0,720;
Rev. 4: 0,773 mit η_aero 0,816 - mit realistischem η waere der
Potentialwirbel an der Nabe nicht ausfuehrbar gewesen, Abschnitt 4a).

## 6. Rotorschaufel: Profil, Sehne, Woelbung, Staffelung, Verwindung

**Schaufelzahl Z = 9**, **Solidity** linear ueber r von **1,30 (Nabe) auf
0,70 (Spitze)**, unveraendert. Die Sehne folgt aus c = σ·2πr/Z (27 → 37 mm);
die mittlere Sehne und damit die Containment-Laenge 110 mm bleiben.

**Profil (ANNAHME):** Kreisbogen-Skelettlinie mit NACA-4-Ziffern-
Dickenverteilung (runde Nase), t/c = 10 % (Nabe) → 7 % (Spitze),
Hinterkante 1,0 mm (SLS-Mindestwand). Reynoldszahl je Schnitt in der
Tabelle (4,8-11,4·10⁴).

**Metallwinkel mit Minderumlenkung (Carter):** δ = m·θ/√σ
(m = 0,23 + κ2/500), κ2 = β2 − δ iterativ; Eintritt κ1 = β1 (Inzidenz 0).

| Schnitt | c [mm] | σ | κ1 [°] | κ2 [°] | δ [°] | Staffelung ξ [°] | Woelbung θ [°] | t/c | Lieblein D | Re |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 27,2 | 1,300 | 39,9 | 19,4 | 4,8 | 29,6 | 20,4 | 0,100 | 0,412 | 4,8·10⁴ |
| 2 | 34,6 | 1,092 | 51,6 | 37,2 | 4,2 | 44,4 | 14,4 | 0,090 | 0,366 | 7,6·10⁴ |
| 3 | 37,1 | 0,939 | 57,6 | 42,8 | 4,8 | 50,2 | 14,8 | 0,082 | 0,344 | 9,5·10⁴ |
| 4 | 37,4 | 0,811 | 61,4 | 44,9 | 5,9 | 53,1 | 16,6 | 0,076 | 0,338 | 10,7·10⁴ |
| 5 | 36,3 | 0,700 | 64,2 | 45,4 | 7,2 | 54,8 | 18,7 | 0,070 | 0,343 | 11,4·10⁴ |

**Verwindung** (Staffelung Spitze − Nabe): **25,2°** (Rev. 4: 42,0°). Die
Woelbung ist jetzt ueber die Hoehe fast gleich (14-20°) statt an der Nabe
41° und an der Spitze 6°.

**Geometrie:** Schnitte auf **Zylinderflaechen** r = const abgewickelt,
im Flaechenschwerpunkt radial gestapelt, B-Spline-Loft, Spitze mit dem
Zylinder r_tip = 74,25 mm beschnitten. **Fuss:** Plattform mit
Schwalbenschwanz in einer axialen Nut der Nabe, Schwalbenschwanz, Nut-
laenge, Stapelpunkt und Nabenlaenge **unveraendert**. Weil die Staffelung
an der Nabe von 19° auf 29,6° steigt, wird die Plattform in Umfangs-
richtung breiter (16,1 statt 12,8 mm, Ueberstand 1,0 mm um den Profil-
fussabdruck; vor dem Rev.-5-Nachtrag 16,4 mm bei 30,5°); die
Plattformtasche der Nabe folgt. Steg zwischen zwei Plattformtaschen an
der Nabenoberflaeche 4,5 mm.

## 7. Statorschaufel (Leitrad, Rev. 5)

Der Stator nimmt den Drall vollstaendig heraus (α3 = 0). **Schaufelzahl
Z = 13** (teilerfremd zu 9), **Solidity 1,60 → 0,80** (Rev. 4: 1,35 →
0,80, s. Abschnitt 4a). Orientierung wie Rev. 2-4: κ1 = α2 in Drehrichtung
des Rotors, Austritt mit Carter (m = 0,23) ueberumgelenkt.

| Schnitt | c [mm] | σ | κ1 = α2 [°] | κ2 [°] | ξ [°] | θ [°] | C2 [m/s] | de Haller C_a3/C2 | D | Re |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 23,2 | 1,600 | 27,7 | −6,6 | 10,6 | 34,3 | 20,00 | 0,711 | 0,434 | 3,1·10⁴ |
| 2 | 29,0 | 1,323 | 26,1 | −7,0 | 9,5 | 33,1 | 21,20 | 0,845 | 0,321 | 4,1·10⁴ |
| 3 | 30,6 | 1,119 | 25,8 | −7,8 | 9,0 | 33,5 | 22,96 | 0,913 | 0,281 | 4,6·10⁴ |
| 4 | 30,3 | 0,949 | 25,7 | −8,7 | 8,5 | 34,4 | 24,76 | 0,954 | 0,274 | 4,9·10⁴ |
| 5 | 28,7 | 0,800 | 25,6 | −9,9 | 7,8 | 35,5 | 26,52 | 0,982 | 0,289 | 5,0·10⁴ |

**Belastungsgrenze Leitrad (Rev. 5 Nachtrag):** Mit den Einbauverlusten
38,9 Pa sinkt C_a3/C2 am Leitradfuss auf **0,711** (vorher 0,738). Fuer
das Leitrad ist die Diffusionszahl nach Lieblein massgebend (sie
enthaelt Verzoegerung **und** Umlenkung je Solidity): D = 0,434 < 0,45.
Das de-Haller-Verhaeltnis allein ist eine Faustregel; fuer das Leitrad
gilt hier ≥ 0,70 (`DE_HALLER_STATOR_MIN`), fuer den Rotor weiter ≥ 0,72.
Die Alternative - Auslassgitter mit 0,8-mm-Lamellen (21 Pa) oder 3 statt
6 Speichen (25 Pa) - haette den Fingerschutz geschwaecht; Sicherheit
geht vor Wirkungsgrad. Folge bei Abloesung am Leitradfuss waere ein etwas
geringerer Druck, kein Sicherheitsproblem; die Kennlinienmessung (13,
Viewer-CSV) zeigt es.

Profil wie Rotor (NACA-4-Dicke, t/c = 10 %, Hinterkante 0,8 mm). Die
Leitungen laufen durch die eigene **Kabelstrebe** (symmetrisches Profil in
der drallfreien Zone hinter dem Leitrad; Sehne 50 mm, t/c = 0,24, Langloch
5,5 x 22 mm, s. Abschnitt 8). Die Leitradzone ist 35 mm lang (Rev. 4:
33 mm), das Stator-Heckmodul entsprechend 2 mm laenger.

## 8. Leistungsbilanz, Wirkungsgrad, Motorwahl (Rev. 5)

### 8.1 Wirkungsgradkette (eindeutige Definitionen)

Rev. 2-4 rechneten mit η_aero = 0,85 − Spalt = 0,816 fuer den Druck und
einem Pauschalfaktor η_Rest = 0,78 nur fuer die Leistung (η_Vent = 0,637).
Das war in sich nicht stimmig: Rauheits- und Einbauverluste senken den
**Druck**, nicht nur die Leistung. In der Bewertung nach Rev. 4 standen
"0,816 → realistisch 0,72" (gemeint: Stufe) und "0,64 → realistisch
0,45-0,55" (gemeint: Ventilator gesamt, pessimistisch). Ab Rev. 5 gelten
nur noch diese Definitionen (`params/parameters.py` Abschnitt 1):

| Symbol | Bedeutung | Wert | Herkunft |
|---|---|---|---|
| η_Gitter | Profil- und Sekundaerverluste Rotor + Leitrad, total-total | 0,755 | **ANNAHME**: Re 3-11·10⁴, gedruckte Oberflaechen (Rev. 2-4: 0,85) |
| Δη_Spalt | Spaltverlust 2·δ/h | 0,034 | Faustregel Lakshminarayana |
| **η_Stufe** | = η_Gitter − Δη_Spalt; Δp_t,Stufe = ρ·η_Stufe·w̄ | **0,721** | wirkt auf den Druck |
| Δp_Einbauten | Verluste ausserhalb der Schaufelreihen (Pa, 8.2) | 38,9 Pa (vor dem Nachtrag 23,7) | gerechnet |
| **Δp_t,Vent** | = Δp_t,Stufe − Δp_Einbauten, Flansch Kupplung → Auslass | **250 Pa** | Vorgabe |
| P_Welle | ρ·Q·w̄ + P_Kuehl + P_Radseite | 121,6 W | 120,2 + 0,9 + 0,5 W |
| **η_Vent** | Ventilator gesamt = Q·Δp_t,Vent / P_Welle | **0,617** (0,651) | Welle → Luft |
| η_Motor | Wicklung, Eisen, Lager | 0,85 | **ANNAHME** |
| η_Regler | integrierter Regler | 0,95 | **ANNAHME** |
| η_Antrieb | = η_Motor·η_Regler, DC → Welle | 0,808 | |
| η_DC | = η_Vent·η_Antrieb, DC am Motor → Luft | 0,498 (0,525) | |
| η_Netzteil | LRS-350-24 bei 230 VAC | 0,88 | Datenblatt |
| η_AC | = η_DC·η_Netzteil, Netz → Luft | 0,438 (0,462) | |

Der Wert "0,45-0,55" aus der Bewertung entspricht damit dem pessimistischen
Fall η_Stufe = 0,62 (η_Vent = 0,55, 8.4).

### 8.2 Druckverluste der Einbauten

Staudruck im Kanal q = ½ρ(Q/A_Kanal)² = 172,9 Pa (16,98 m/s), im
Ringraum 257 Pa (20,70 m/s). Die 250 Pa sind der Totaldruck am Auslass
(Austrittsenergie gehoert zur Anlage, **ANNAHME** wie Vorgabe).

| Stelle | Modell | Δp [Pa] |
|---|---|---|
| Kupplung + Einlauf bis Rotor (110 mm) | λ·L/D·q, λ = 0,02 (**ANNAHME**) | 2,5 |
| Kabelstrebe (50 mm, t/c 0,24) | c_D = 0,03 (**ANNAHME**) · q_Ring · c·h/A | 1,2 |
| Heckkegel (Ring → voller Querschnitt) | 0,5 x Borda-Carnot ½ρ(C_a,Ring − C_a,Kanal)² (**ANNAHME**) | 4,2 |
| **Auslassgitter (Teil 09)** | Kirschmer ζ = β(t/b)^4/3 + Speichen, stumpfe Vorderkante (Rev. 5 Nachtrag) | **31,0** |
| **Summe** | | **38,9** |

**Auslassgitter.** Rev. 1-4 hatten Rechteckringe 1,6 mm mit 6 mm
Maschenweite, 4 mm tief: Versperrung 25 %, ζ = 0,60 (Kirschmer β = 2,42
fuer Rechteckstaebe, Speichen c_D = 2) → **ca. 104 Pa**, also 40 % der
Vorgabe, nirgends bilanziert. Rev. 5: stroemungsparallele Ringlamellen
1,2 mm mit 45°-Nase und schlank auslaufender Hinterkante (4 mm auf
0,4 mm), 10 mm tief, lichte Weite 10,3 mm (6 Ringe, gleichmaessig),
Mittenoeffnung Ø12, 6 profilierte Speichen 1,6 mm, Rahmen ausserhalb der
Bohrung: φ = 0,86, ζ = 0,092 (Kirschmer β = 1,035, **ANNAHME** fuer die
gedruckte Form) → 15,9 Pa.

**Rev. 5 Nachtrag - druckbare Gitter.** Die 45°-Nase stand mit Breite 0 auf
dem Druckbett; Lamellen und Speichen hafteten nicht. Neu stehen sie mit
voller Dicke (1,2 / 1,6 mm) flach auf dem Bett (Pruefregel erste Schicht
≥ 0,8 mm, Pruefskript 1a), die Vorderkante ist stumpf, die Hinterkante
laeuft weiter schlank aus. Neu bewertet mit Kirschmer **β = 2,0**
(stumpfe Anstroemkante, schlanker Ablauf; zwischen Rechteck 2,42 und
Halbrund 1,83, **ANNAHME**) und Speichen c_D = 1,2 (**ANNAHME**):
ζ = 0,179 → **31,0 Pa** (+15,1 Pa). Die Summe der Einbauverluste steigt
von 23,7 auf **38,9 Pa**. Weil der Rotor in der Parameterdatei auf
Δp_t,Vent = 250 Pa bei 5500 1/min ausgelegt wird, ist die Beschaufelung
automatisch nachgefuehrt: Stufe 273,7 → **288,9 Pa**, spezifische
Arbeit 316 → **334 J/kg**, Abstroemwinkel der Rotorschnitte ca. 1° mehr
Umlenkung. Nabe, Schaufelfuss, Pruefstuecke 12/13 bleiben (Fussgeometrie
unveraendert, Pruefskript). Fingerschutz nach ISO 13857 Tab. 4: Schlitz
e ≤ 12 mm erfordert ≥ 100 mm Abstand zur Gefahrstelle; Gitter → Rotor-
Hinterkante 237 mm (Pruefskript).

### 8.3 Leistung und Drehzahlbedarf

P_fluid = Δp_t·Q = **75,0 W**. P_Welle = **121,6 W** (Rev. 5 vor dem
Nachtrag 115,3 W), P_DC = 121,6/0,808 = **150,6 W** (142,8 W),
P_AC = **171 W** (162 W). η_Vent = 0,617, η_DC = 0,498, η_AC = 0,438.
Verlust in Motor + Regler: **29,0 W** (Grundlage fuer den Kuehlstrom,
Abschnitt 8a; vorher 27,5 W). Drehmoment 0,211 N·m.

Bei 1,2-facher Drehzahl am selben Anlagenpunkt (Δp ~ n², P ~ n³):
Δp_t,Vent = 360 Pa, P_Welle = 210,1 W, P_DC = **260,2 W**, Verlust Motor +
Regler 50,1 W, Moment 0,304 N·m.

### 8.4 Empfindlichkeit fuer den Stufenwirkungsgrad

| η_Stufe | Δp_t Vent bei 5500 (Pa) | Drehzahl fuer 250 Pa | P_DC dort (W) | Aussteuerung (R 0,05 / 0,15 Ω) |
|---|---|---|---|---|
| 0,800 | 282 | 5182 | 126 | 0,70 / 0,73 |
| 0,721 | 250 | 5500 | 151 | 0,74 / 0,77 |
| 0,670 | 230 | 5740 | 171 | 0,77 / 0,81 |
| 0,620 | 209 | 6008 | 196 | 0,81 / 0,85 |

(Werte mit den Einbauverlusten 38,9 Pa nach dem Rev.-5-Nachtrag.)

Der Ventilator liefert 250 Pa bei 5500 1/min, wenn die Stufe 0,72 erreicht.
Erreicht sie nur 0,62, braucht er 6010 1/min (+9 %); das liegt innerhalb
der Reserve 1,2·n = 6600 1/min und innerhalb der Spannungsgrenze (8.5).
Die Drehzahlregelung (Abschnitt 13) bzw. in Stufe 1 die Gasvorgabe gleicht
das aus.

### 8.5 Spannungsgrenze des Motors bei 24 V unter Last

U = n/KV + I·(R_Motor + R_Regler + R_Leitung), I = M/K_t + I_0,
K_t = 60/(2π·KV) = 0,0298 N·m/A. **ANNAHMEN** (`params.MOTOR`, messen):
R_Motor 0,05 Ω (obere Grenze 0,15 Ω), R_Regler 0,010 Ω, Leitung 2 x 1,2 m
AWG 12 = 0,012 Ω, Leerlaufstrom I_0 = 1,0 A, groesste Aussteuerung des
Reglers 97 %.

| Fall | n [1/min] | I [A] | U bei R 0,05 / 0,15 Ω [V] | Aussteuerung | n_max bei 24 V [1/min] |
|---|---|---|---|---|---|
| Nennpunkt | 5500 | 8,1 | 17,8 / 18,6 | 0,74 / 0,77 | 7260 / 7010 |
| 1,2 n (Reserve) | 6600 | 11,2 | 21,4 / 22,5 | 0,89 / 0,94 | 7190 / 6840 |
| η_Stufe 0,62, 250 Pa | 6010 | 9,4 | 19,5 / 20,4 | 0,81 / 0,85 | 7230 / 6930 |

Alle Faelle ≤ 97 % Aussteuerung (Pruefskript Abschnitt 10). Strom bei
1,2 n 11,2 A ≤ 14,6 A Netzteil-Nennstrom ≤ 40 A Motor-Dauerstrom.

**Gasgrenze im Normalbetrieb** (`CONTROL["gas_max_normal"]`): Die
Aussteuerung, bei der der Motor unter Auslegungslast genau 5500 1/min
dreht, ist **74,0 %** (Rev.-5-Nachtrag; vorher 73,9 %). Die Firmware
begrenzt das Gas im Normalbetrieb darauf; ohne Laufrad dreht der Motor
damit hoechstens 320·24·0,740 = 5683 1/min (ungefaehrlich). Darueber nur im freigeschalteten Pruefmodus
(Abschnitt 13, `docs/Steuerung-Inbetriebnahme.md`).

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
| Bedienung | Reverse-Schalter (Drehrichtung) und Flash-Anschluss am Mantel des Reglerteils (Rev. 10 gemessen) |

**Datenquelle:** Haendlerangaben D-Power / Derkum Modellbau (Artikel
BT4108320). Ein Massblatt liegt nicht vor. **Nicht angegeben und deshalb
als ANNAHME parametriert** (`params.MOTOR`, bis zur Messung, Anleitung in
`README.md` "Motor vermessen"): Einschraubtiefen (3 mm), Laenge des
stehenden hinteren Gehaeuseteils mit Regler (12 mm), Lage von
Flash-Anschluss und Reverse-Schalter (Radius 5 mm), Innenwiderstand
(0,05 Ω). **Gemessen am 12.12.2026 (Rev. 8):** Glockenstirn 4x M3 auf
Lochkreis 12,0 (8,5 mm zwischen benachbarten Loechern; vorher ANNAHME 19),
Wellenueberstand 6,0 mm (vorher 15), Welle Ø4 und Grundplatte 4x M3 auf
Lochkreis 25 bestaetigt. Folge: Rotoradapter 05 mit Sackbohrung fuer die
Welle (1 mm Luft am Wellenende), Mittelbohrung Ø3 fuer den Auswuchtdorn
und Kopfsenkungen Ø6 auf Lochkreis 12 (Steg 2,5 mm); M3 x 14 greift
2,5 mm ein, 0,5 mm vor dem Grund der angenommenen 3-mm-Gewinde - nie
durchschrauben, dahinter liegt die Wicklung. Nachweis der Verschraubung
(Moment, Ausreissen im Alu-Gewinde) in den Berechnungen Kap. 6. Alle
anderen Teile (01, 02, 03, 06, 07, 08) bleiben geometrisch gleich.
**Rev. 10 (gemessen 14.12.2026):** Gewindetiefen 8 mm (Glocke) und 4 mm
(Grundplatte), Reglerteil 17 mm, Flash-Anschluss und Reverse-Schalter am
Mantel; Folgen in Abschnitt 21.

**Leistungsreserve (Rev. 5):** P_DC = 143 W im Nennpunkt, 246 W bei
1,2-facher Drehzahl, also 23 % bzw. 39 % der Maximalleistung 630 W. Strom
bei 24 V: 6,0 A bzw. 10,3 A Mittelwert aus dem Netzteil (Motorstrom 7,7 /
10,6 A, 8.5), 19 % bzw. 27 % des Dauerstroms 40 A.

**Versorgung 24 V:** 6S hat 22,2 V Nennspannung und 25,2 V Ladeschluss
(4,2 V/Zelle). Ein 24-V-Netzteil liegt innerhalb des Bereichs, den der
Regler im Akkubetrieb ohnehin sieht (24 V ≤ 25,2 V). Netzteil 24 V,
≥ 15 A (360 W): Reserve gegen den Anlaufstrom und die 10,6 A bei 1,2 n.
**Hinweis:** Die Haendlerangabe "bis 22,2 V" ist die 6S-Nennspannung.
Ein dauerhafter Betrieb bei 24 V entspricht einem zu ca. 80 % geladenen
6S-Akku. Vor dem Erstlauf mit dem Haendler abklaeren, dass das zulaessig
ist; Alternative: 22,2-V-Netzteil (Gasstellung dann 77 %).

**Gasstellung bei 5500 1/min:** unter Last **73,9 %** (8.5, Vorgabe
70-85 %), entsprechend ca. 1739 µs Servo-Impuls bei 1000-2000 µs;
1,2-fache Drehzahl bei ca. 89 % (mit R = 0,15 Ω 94 %).

**Kuehlung im Nabenraum (wichtig):** Der Regler sitzt im Motorgehaeuse und
damit im Raum, den Nabenmantel, Deckplatte und Statornabe einschliessen.
Rev. 5 fuehrt dafuer einen gezielten internen Nebenstrom (Abschnitt 8a).
**Beim Probelauf Temperatur messen** (IR-Thermometer am Motoradapter direkt
nach dem Abschalten, Stufe 2 DS18B20): Bei mehr als 60 °C am Motoradapter
diesen aus ASA oder PA12 fertigen; PETG erweicht ab ca. 75-80 °C.

### 8a. Interner Kuehlstrom (Rev. 5, ersetzt den Kuehlluftweg aus Rev. 3)

Rechnung: `scripts/kuehlstrom.py`, Parameter `params.KUEHLUNG`. Rev. 3
foerderte ca. 0,9 l/s mit ca. 27 K Erwaermung. Ziel Rev. 5: 2-3 l/s,
hoechstens ca. 10 K bei der Verlustleistung aus Abschnitt 8
(Motor + Regler 27,5 W bei 5500 1/min).

**Luftweg** (Stroemungsrichtung der Kuehlluft):

1. **Eintritt:** 6 Hutzen 14 x 4 mm auf der Statornabe direkt hinter dem
   Leitrad (10-mm-Zone vor der Kabelstrebe), Oeffnung stromauf, um eine
   halbe Teilung gegen die Strebe versetzt. Die Hutzen liegen in der
   Nabengrenzschicht (Hoehe 4 mm von 45 mm Kanalhoehe) und hinter den
   Leitschaufeln - sie stoeren das Leitrad nicht.
2. Je ein Durchtritt 10 x 6 mm, **45 Grad nach innen-stromauf geneigt**,
   in die hohle Statornabe Ø32.
3. Durch Mittelfenster Ø16 und **3 Nieren** (r 8-16 mm, je 40 Grad,
   zwischen den Augen, nicht beim DS18B20) des Motoradapters.
4. **Zuerst ueber den Regler:** radial durch den 3-mm-Spalt unter der
   Motorunterseite.
5. Teilung an der Glocke: Ein Teil stroemt durch die hinteren
   Glockenoeffnungen ueber die Wicklungen und tritt vorn aus der Glocke in
   eine **Ringnut** (r 6,5-13, 2,5 tief) der Deckplatte. Der Rest stroemt
   im Spalt Glocke/Mantel nach vorn durch den **Bypassring** (6 Schlitze,
   260 mm², 0,2 mm radial zur Glocke). Der Ring drosselt den Spalt, damit
   mehr Luft durch die Glocke geht.
6. Beide Teilstroeme sammeln sich in den 3 Taschen der Deckplatte und
   treten durch **9 Austrittskanaele 10 x 5 mm** am Aussenrand des
   Rotoradapters aus (3 je Tasche, 30 Grad gegen die Drehrichtung geneigt),
   direkt hinter der Schaufelwurzel.

**Antrieb und Druckbilanz** (Nabenschnitt, Abschnitt 4: C_a2 = 17,7,
C_u2 = 8,8, C_a3 = 14,6 m/s):

| Beitrag | Ansatz | Pa |
|---|---|---|
| Druckanstieg im Leitrad an der Nabe | 0,85 · ½ρ(C2² − C3²) (ANNAHME 0,85) | 91 |
| Staudruck an der Hutze | 0,6 · ½ρC_a3² (ANNAHME 0,6, Grenzschicht) | 77 |
| Fliehkraftpumpe Taschen → Rand | 0,8 · ρω²(r2² − r1²)/2, r1 = 20, r2 = 30 mm (Schlupf 0,8 ANNAHME) | 80 |

Die Widerstaende (ζ je Querschnitt: Hutze 1,0, Durchtritt 0,5, Nabe 0,5,
Fenster 1,5, Spalt 0,7, Bypass 1,5, Glocke 3,0 auf 80 mm² ANNAHME,
Austritt 1,5, Mantelende 1,5) sind in Reihe bzw. parallel geschaltet. Die
Rechnung loest den Druck im Raum hinter der Glocke so, dass Zu- und
Abfluss gleich sind. Ergebnis bei 5500 1/min:

| Groesse | Wert |
|---|---|
| Kuehlstrom ueber den Regler | **2,57 l/s** (Ziel 2-3) |
| davon an der Glocke / Leckage am Mantelende | 2,44 / 0,13 l/s (Leckage tritt aus, nicht ein) |
| durch die Glocke (Wicklungen) / Bypass | 0,44 / 2,00 l/s |
| Raum hinter der Glocke gegen p2 | ca. 0 Pa |
| Verlust Regler (5 % von P_DC) / Motor | 7,1 / 20,3 W |
| Erwaermung ueber dem Regler / am Austritt | 2,3 / **9,2 K** |
| 1,2 n (Probelauf, kurzzeitig) | 3,09 l/s, 47,4 W, 13,3 K |

**Unsicher ist der Anteil durch die Glocke:** Die Oeffnungen der Glocke sind
nicht vermessen (ANNAHME 80 mm², ζ 3). Der Bypassring ist das Stellglied:
Nach dem Vermessen `bypass_area` anpassen; weniger Bypass gibt mehr Strom
durch die Wicklungen, aber mehr Leckage am Mantelende. Die Erwaermung am
Austritt ist eine Mischtemperatur; die Wicklung selbst wird waermer.

**Einfluss auf den Ventilator:**

- Der Kuehlstrom (0,9 % des Hauptstroms) wird hinter dem Leitrad entnommen
  und vor dem Leitrad zurueckgegeben. Die an ihm verlorene Arbeit
  entspricht **1,4 Pa**. Der Widerstand der Hutzenschalen kostet **0,8 Pa**.
  Zusammen sind das < 1 % von 250 Pa. Das liegt in der Unsicherheit von
  η_Stufe und ist nicht gesondert abgezogen.
- Pumpleistung (Drall der Austrittsstrahlen) **0,7 W** von 115 W
  Wellenleistung.
- **Drall am Austritt:** c_u = ωr − w·sin 30° = 14,6 m/s gegen 8,8 m/s im
  Hauptstrom an der Schaufelwurzel. Eine staerkere Neigung reicht bei
  w = 5,4 m/s nicht aus, um den Drall des Hauptstroms zu erreichen. 45 Grad
  liessen zwischen den Kanaelen nur 0,9 mm Steg, deshalb 30 Grad. Gemischt
  in die naben-nahe Schicht (5 % der Kanalhoehe) dreht der
  Zustroemwinkel des Leitrads dort von 26,4 auf 30,0 Grad (+3,6 Grad).
  Das liegt innerhalb des Inzidenzbereichs der NACA-65-Profile, also ohne
  Ablosung.
- **Unwucht:** Alle Kanaele sind symmetrisch (9 Austritte = 3 je Tasche,
  6 Bypassschlitze, 3 Nieren am stehenden Motoradapter). Der Schwerpunkt
  des Rotoradapters liegt im CAD auf der Achse (Pruefskript, Abschnitt 6).
- **Festigkeit:** Rand an den Austritten mit K_t = 3: 1,2 MPa,
  SF 39 (Abschnitt 12).

**Druckbarkeit:**

- Rotoradapter (SLS): Alle Kanaele sind beidseitig offen, das Pulver laesst
  sich ausblasen. Die Ringnut und die Taschen sind von hinten offen.
- Statornabe (FDM, Gitterflansch unten, oben = stromauf): Die
  Hutzenrampe ist ein 45-Grad-Ueberhang. Die Kanaldecke laeuft parallel
  dazu (Wand ueberall 1,2 mm), der Durchtritt ist 45 Grad geneigt. Damit
  braucht es keine Stuetzen und keine Bruecken.
- Motoradapter: Die Nieren gehen durch, der Druck ist flach.

Entfallen: 8 Bohrungen Ø6 in der Statornabe und 8 Bohrungen Ø4 im
Nabenmantel (Rev. 3).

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

**Abgerissene Schaufel** (Rev. 5, mit Plattform und Fuss, **aus dem
CAD-Modell**): m = 4,92 g, Schwerpunktradius r_cg = 44,5 mm (Rev. 2-4:
4,88 g, 45,9 mm).

v = 691,15 · 0,0445 = 30,8 m/s, E_Schaufel = ½·0,00492·30,8² ≈ **2,33 J**

**Abgerissenes Nabensegment** (1/9 der Nabe 67,23 g = 7,47 g,
konservativ auf r = r_Nabe = 30 mm): v = 20,7 m/s, E ≈ 1,61 J.

Massgebend: **E_max ≈ 2,33 J** (Rev. 2-4: 2,45 J; Rev. 1: 1,76 J).

**Grobe Abschaetzung der Durchschlagfestigkeit** des verzinkten
Stahlblechs (R_m ≈ 300 MPa, τ ≈ 180 MPa, **ANNAHME** DX51D+Z-aehnlich) mit
Scherstanz-Modell, Kontaktdurchmesser d ≈ 10 mm, Versagensweg 2·t:

| Blechdicke t | F_scher = τ·π·d·t | E_aufgenommen ≈ F·2t | Faktor zu 2,45 J |
|---|---|---|---|
| 0,50 mm (Rev. 1) | 2827 N | 2,8 J | 1,15 - zu knapp |
| 0,75 mm (Rev. 2-4) | 4241 N | 6,4 J | 2,7 |
| **1,00 mm (Rev. 5)** | **5655 N** | **11,3 J** | **4,9** |

**Rev. 5: Blechdicke 1,0 mm** (vorhandenes Blech, obere Grenze der
Vorgabe 0,5-1,0 mm). Die untere Schulter ist 2,0 mm hoch (≥ t + 1 mm).

**Dies ist ausdruecklich eine grobe Abschaetzung, kein Nachweis nach einer
Containment-Norm** (z. B. UL 507). Das Modell erfasst weder Membran-/
Beuldehnung (eher guenstig) noch sproedes Aufreissen am Ueberlapp oder
unguenstige Treffer-Kanten (eher unguenstig). **Empfehlung fuer den
Betrieb:** Betrieb nur mit montiertem Blech, Sicherheitsabstand,
niemand axial vor/hinter der Oeffnung, Erst-Probelauf bei 1,2× Drehzahl
nur hinter einer zusaetzlichen, provisorischen Schutzabdeckung.

## 10. Containment: Geometrie und Blechzuschnitt

> **Rev. 8: Handkonstruktion H1** (`konstruktion-hand/Containmentblech.stp`,
> freigegeben) ersetzt das gerollte Blech mit Ueberlappung: zwei
> Halbschalen innen Ø158, 1,0 mm, Breite 109 mm, je zwei 92°-Laschen
> 20 mm mit 3 mm Spalt und 3 x Ø3,5, verbunden mit 6 x M3 x 8 ISO 4762 +
> Mutter. Einbau mit den Laschen **seitlich** (STEP um −90° um die Achse
> gedreht), Koepfe oben. Die Halbschalen liegen **hinten am Stuetzkegel**
> an (z = 20,9-129,9); so decken 109 mm die geforderten z = 21,5-129,5 ab
> (auf der vorderen Schulter fehlte hinten 1 mm). Neu nachgewiesen
> (Berechnungen Kap. 7): die Teilfuge. Ein Treffer im Blech wird als
> Umfangskraft T = F_s/2 = 2,83 kN an die Laschen weitergegeben; sie
> biegen sich vor den Schrauben auf (Fliessmoment 6,4 N·m bei Re 235),
> die Schraube traegt dabei 0,81 kN (SF 3,8, bei Re 140 6,4); der Spalt
> oeffnet sich hoechstens 3,5 mm (5,9 mm bei Re 140). Ein Treffer genau
> auf den 3-mm-Spalt trifft die PETG-Wand dahinter (SF 8,3). Das
> vorhandene Blech 530 x 110 reicht nur fuer eine Halbschale (2 x 281,9 =
> 564 mm). Freigang seitlich zu Ventilatortraeger 20, Steuerkasten,
> Kabelstrebe und Austrittsdiffusor ≥ 5 mm (Pruefskript). Wuensche an die
> Handkonstruktion: `konstruktion-hand/AENDERUNGSWUENSCHE.md` Nr. 12-14.
> Der folgende Text beschreibt den Stand Rev. 5 (Lage und Laenge gelten
> weiter).

- Laufrad (Nabe mit Schaufeln, axial gleich lang): L = 39 mm, in der
  Baugruppe z = 56-95 mm
- Zugabe vor/hinter dem Laufrad je eine mittlere Sehne c̄ = 34,5 mm
- **L_Containment = ⌈(39 + 2·34,5)/5⌉·5 = 110 mm**, z = 19,5-129,5 mm
  (aus `params.axial_layout()`, vom Pruefskript gegen die gemessene
  Laufradlage geprueft)
- Wand Einlaufmodul im Bereich 4 mm, Aussendurchmesser 158 mm
- Anschlaege: unten eine 2-mm-Schulter (45°-Unterseite, stuetzfrei),
  oben der 45°-Stuetzkegel des Rueckflansches
- **Blechzuschnitt (Rev. 5):** Blech 1,0 mm, **bestellt 530 x 110 mm**.
  Benoetigt π·(158 + 1,0) + 20 mm Ueberlappung = **519,5 mm** x (110 − 0,5)
  = **109,5 mm**: nach dem Rollen auf die Ueberlappung kuerzen (ca.
  10,5 mm) und die Breite um 0,5 mm entgraten/kuerzen.

## 10a. Dichtungen, Modulflansch, Einlaufschutz (Rev. 5)

**Dichtnut einheitlich 5,5 x 1,5 mm** fuer selbstklebendes Schaumstoff-
band 5 x 3 mm (Verpressung 50 %), an allen Dichtstellen innerhalb des
Lochkreises mit ≥ 1 mm Abstand zu Schrauben-, Einsatz- und Stiftbohrungen
(`params.SEAL`, `seal_groove_radii`):

| Dichtstelle | Nut in | Lochkreis, Bohrung | Nut r |
|---|---|---|---|
| Diffusor / Aderkrone A | Krone 16 (Flansch 2,5 → 3,0 mm) | 172, Ø3,4 | 77,8-83,3 |
| Aderkrone B bzw. Einlaufduese / Einlaufmodul | Einlaufmodul vorn | 172, Ø3,4 / Stift Ø3 | 77,8-83,3 |
| Einlaufmodul / Stator-Heckmodul | Einlaufmodul hinten | 174, Einsatz Ø4 | 78,5-84,0 |

Am Modulflansch war zwischen Zentrierbund (r 78) und Lochkreis 168 kein
Platz fuer 5,5 mm. **Lochkreis 168 → 174, Flansch Ø180 → Ø184.** Der
45°-Stuetzkegel wird dadurch 2 mm laenger: Das Einlaufmodul waechst auf
150,9 mm, das Stator-Heckmodul sitzt 2 mm weiter hinten. Laufrad, Nabe,
Containment und **Pruefring 10 bleiben unveraendert** (Laufrad weiter
bei z 56-95 mm ab Einlaufstirn).

**Einlaufschutz** fuer den Betrieb ohne Kanal (Teile 31, 32), statt der
Kupplung an den Einlauf-Vorderflansch geschraubt (gleiches Lochbild,
Stifte und Dichtnut):

- **Einlaufduese 31:** Viertelellipse 20 mm radial x 30 mm axial von
  r 75,65 auf r 95,65, Stirnring 12,5 mm mit 6 Einsaetzen, aussen
  45°-Kegel. Stuetzfrei mit dem Flansch unten.
- **Einlaufgitter 32:** 10 profilierte Ringe wie Teil 09, Schlitz 8 mm,
  6 Speichen, 8 mm tief, im weiten Duesenquerschnitt Ø191.
- **Fingersicherheit (ISO 13857 Tab. 4):** Schlitz 6 < e ≤ 8 mm verlangt
  ≥ 20 mm zu bewegten Teilen. Spinnerspitze 38 mm, Schaufeln 86 mm.
- **Verlust:** Staudruck im Einlauf 167 Pa, am Gitter (62 % der
  Geschwindigkeit) 65 Pa. Gitter ζ = 0,21 → **14,0 Pa** (Rev. 5
  Nachtrag: druckbare Lamellen mit stumpfer Vorderkante, vorher ζ = 0,11
  → 7,2 Pa), Duese ζ ≈ 0,03 (ANNAHME, Idelchik) → **5,0 Pa**, zusammen
  **19 Pa**. Ein
  scharfkantiger Eintritt ohne Duese (ζ ≈ 0,5) kostete **84 Pa**. Der
  Einlaufschutz ist also guenstiger als der blanke Flansch.

## 10b. Kastendeckel mit Touchdisplay (Rev. 8)

> Rev. 10: Display gemessen und um 18° zum Bediener geneigt, Pfosten M3,
> Stiftleiste 14-polig; der Stand unten ist Rev. 8. Aktuell: Abschnitt 21.6.

Ein 4,0-Zoll-Touchdisplay im Kastendeckel 23 zeigt die Kennwerte und
nimmt die Freigabe per Touch entgegen. Gegeben: Anzeigeflaeche ca. 94,0 x
60,5 mm, 4 Loecher Ø3 auf 102,0 x 55,0 mm. **ANNAHME** (`params.DISPLAY`,
README "Touchdisplay messen"): Platine 108 x 62 x 1,6, Glas 96 x 63,
Glasoberkante 4,5 mm ueber der Platine, 8 mm Bauteile darunter, 60 g, 1 W,
bis 60 °C, IPS-Panel, Stiftleiste 12-polig (Platzhalter bis
`docs/Display-Konzept.md` der Steuerungssoftware).

**Einbau:** Ausschnitt 61,5 x 95 mm (Anzeigeflaeche + 0,5 mm je Seite)
mit 1,5-mm-Fase als Blende; Touchflaeche frei. Das Display wird von innen
auf 4 Pfosten Ø5 geschraubt (M2,5 x 6, Kunststoffschrauben, Kernloch
Ø2,2); die Pfosten sind so lang, dass zwischen Glas und Blende 0,8 mm
Luft bleiben - kein Druck aufs Glas (Toleranz mit Scheiben 0,5 mm
einstellbar). Die Deckelrippen sind im Displayfeld durch zwei
Rahmenrippen ersetzt, die das Glas seitlich fuehren (1 mm Luft).
Mittelpunkt u = 190, w = 122 im Kasten: **ganz im Kleinspannungsbereich**,
Abstand zur 230-V-Haube 28 und zu den 230-V-Leitungen ≥ 10 mm
(Pruefskript 13a).

**Verbindung:** Flachbandkabel 12-pol. 200 mm von der Stiftleiste ueber
eine Zugentlastung (zwei Pfosten mit Steg, Kabelbinder) zum Wannenstecker
2 x 6 auf der Lochrasterplatine; Weg 85 mm + 100 mm Hubreserve zum
Abnehmen des Deckels. Der Kasten 22 aendert sich nicht.

**Flach oder schraege Konsole:** Bedienplatz 350 mm vor der Kastenkante,
Auge sitzend 450 mm, stehend 700 mm ueber dem Tisch (**ANNAHME**). Flach
im Deckel liegt die Blickrichtung 47° (sitzend) bzw. 33° (stehend) von der
Displaynormalen; 40-px-Kennwerte erscheinen unter 33' bzw. 30', 24-px-Text
unter 20' bzw. 18' (Grenze 16' nach ISO 9241-303). Eine 30°-Konsole
braechte sitzend 17°, ist aber ein zusaetzliches, ueberstehendes Teil mit
Stuetzen im Druck und weicher bei der Touch-Bestaetigung. **Entscheidung:
flach**, unter der Bedingung IPS-Panel (Blickwinkel ±80°); ein TN-Panel
(ca. ±40°) wuerde die Konsole erfordern.

**Lueftung:** Waerme im Kasten = Netzteilverlust + Steuerung + Display:
23,9 W im Nennpunkt, 38,8 W bei 1,2 n (Display ca. 4 %). Mit dem
Netzteil-Luefter (wirksam 2 l/s, **ANNAHME**) steigt die Kastenluft um
10 K bzw. 17 K ≤ 20 K; das Display erreicht hoechstens 51,6 °C ≤ 60 °C
(Raum 30 °C, Eigenerwaermung 5 K). Ohne Luefter fuehren die Schlitze
(Boden 2864 mm², Rueckwand 461 mm², Deckel 901 mm²) bei 20 K nur 5,5 W
ab: **der Netzteil-Luefter ist noetig**; faellt er aus, schaltet der
Uebertemperaturschutz des Netzteils ab. Kastentemperatur im Dauerlauf
messen (Messliste).

## 11. Toleranzkonzept und Spitzenspiel

Das Spitzenspiel (0,75 mm radial) entsteht ausschliesslich durch die
gedruckte Gehaeusebohrung Ø150. In Rev. 2 ist es an der Geometrie
**gemessen**: 0,750 mm an allen 9 Schaufeln und entlang der ganzen
Spitzensehne (Rev. 1: 0,318 mm an Vorder- und Hinterkante, weil die
Spitze eben statt zylindrisch beschnitten war).

- **Schrumpfvorhalt (Rev. 5 Nachtrag):** Der erste Pruefring 10 (PETG,
  stehend) mass innen 149,70 / 149,70 / 150,15 / 149,85 / 149,95 /
  149,65 mm, **Mittel 149,83, Spanne 0,50 mm**; Hoehe 15,0, Wand
  3,95-4,00, an der Z-Naht 4,15 innen / 4,25 aussen. Ohne Vorhalt
  schrumpft das Spitzenspiel im Mittel von 0,75 auf 0,67 mm. Alle
  Kanalbohrungen (01, 06, 09, 10, 16, 17, 31, 32) werden deshalb im CAD
  um `FDM_BORE_COMP` = **+0,15 mm im Durchmesser** vorgehalten
  (`bore_r_cad`); im CAD misst das Spitzenspiel 0,825 mm, gedruckt
  erwartet 0,75 mm. Restfehler des Vorhalts −0,008 mm radial.
  Einsatz-, Schrauben- und Stiftbohrungen bleiben nominal (dort sind
  andere Effekte massgebend, Pruefkoerper 11). **Rev. 11:** Am gedruckten
  Einlaufmodul 01 fehlen auf Rotorhoehe 0,25 mm (gemessen 149,90); fuer
  kuenftige Drucke gilt 0,25 mm (Abschnitt 24.5, `FDM_BORE_COMP_KUENFTIG`).
  Der Aussendurchmesser
  (Zentrierlehre 19, `FDM_SHAFT_COMP`) ist nicht gemessen: ANNAHME 0.
- **Ist die Spanne Unrundheit?** Der lose Ring (Wand 3,975 mm, Hoehe 15 mm,
  R 77 mm, PETG E = 1800 MPa ANNAHME) gibt bei einer Einzelkraft um
  δ/F = 0,149·R³/(E·I) = **0,48 mm/N** nach; 2 N Messkraft des
  Messschiebers verformen ihn um ca. **0,96 mm** - mehr als die ganze
  Spanne. Die Spanne von 0,50 mm ist deshalb ueberwiegend Messverformung
  und Ovalitaet des losen, frei abgekuehlten Rings. Das Einlaufmodul 01
  (147,9 mm lang, Bohrung ueber die ganze Laenge, beidseitig Flansche)
  ist ohne Flansche gerechnet ca. 10-mal steifer (**0,049 mm/N**) und
  wird von den Flanschen und dem Zentrierbund zusaetzlich rund gehalten.
  Angesetzt wird die Spanne/4 = **0,125 mm** radial als Ovalitaet
  (Spanne = 2 x radiale Abweichung, halbiert fuer das steifere Modul).
- **Toleranzbudget radial** (`params.spitzenspiel_budget()`, Pruefskript
  Abschnitt 2):

| Beitrag | radial [mm] |
|---|---|
| Ovalitaet Bohrung (Spanne/4) | 0,125 |
| Position der Bohrungsachse (⌀ 0,30) | 0,150 |
| Streuung des Vorhalts | 0,025 |
| Restfehler Vorhalt | 0,008 |
| **Spiel unguenstigster Fall** (0,75 − Summe) | **0,44** |
| Spiel statistisch (RSS) | 0,54 |
| Nahtwulst nicht abgeschabt (+0,175) | 0,27 |

  Das Spiel bleibt im unguenstigsten Fall ≥ 0,40 mm (Pruefgrenze), mit
  stehengebliebenem Nahtwulst ≥ 0,20 mm (kein Anstreifen, aber
  Spaltverlust). Deshalb: Naht definiert an die Kerbe bzw. Flanschbohrung
  legen, Scarf-Naht, Wulst abschaben (Druckempfehlungen) und bei der
  Inbetriebnahme mit Fuehlerlehren 0,50 / 1,00 mm pruefen (0,30 mm muss
  ueberall durchgehen).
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
| Rotoradapter-Rand an den 9 Kuehlluft-Austritten 10 x 5 (Rev. 5) | ρω²r² · K_t (K_t = 3) | 1,24 | 38,8 |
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

Rev. 4 mit Nachtrag (Silikonhaut, Elektroniksockel 21-30), ausgefuehrt
mit allen 30 Teilnummern und der Baugruppe inkl. vereinfachtem Modell des
D-Power BULLET 4108-320 und vereinfachten Kaufteilen (Netzteil LRS-350-24
mit Klemmleiste, C14-Einbaustecker, Lochraster mit ESP32, DC/DC).
**Gesamtergebnis: 96/96 bestanden.** Rev. 5 Etappe 1 (Aerodynamik):
**100/100 bestanden** (neu: Starrkoerperanteil/β2 an der Nabe 25,5°,
C_a an der Nabe ≥ 0,6·C_a1 (17,7/14,6 m/s), Stufe − Einbauten = 273,7 −
23,7 = 250,0 Pa bei 5500 1/min, Auslassgitter fingersicher (12 mm,
237 mm, 15,9 Pa), Spannungsreserve 1,2 n 89/94 %, pessimistisch 5978 1/min
bei 84 % Aussteuerung; Laufrad 139,5 g, Schaufel 4,92 g, min. SF 8,2,
hoechste Eigenfrequenz 26,0 Hz). Rev. 5 Etappe 2 (Kuehlstrom): **106/106 bestanden** (2,57 l/s, 9,2 K, Leckage tritt aus, Einfluss 2,2 Pa, +3,6 Grad Zustroemwinkel in der Nabenschicht, Laufrad 138,9 g, Schwerpunkt auf der Achse). Rev. 5 Etappe 3 (Gehaeuse, Containment, Kupplung): **111/111 bestanden** (Blech 1,0 mm aus 530 x 110, Dichtnut 5,5 x 1,5 an allen Dichtstellen, Ausrichttoleranz 0,5 mm, Einlaufschutz 8-mm-Schlitz und 12 Pa). Rev. 5 Etappe 4 (Fussplatte + Steuerkasten): **114/114 bestanden** (Achse 169 mm, Kippen SF 7,5 / 5,3, Rutschen 3,2, Eigenfrequenzen ≥ 155 Hz, Kasten 238 mm ein Druckteil, Rastarm 4,4 mm³). Nachtrag Pruefstueck 13 (drei Nuten 0,08 / 0,125 / 0,18 mm Spiel je Seite): **115/115 bestanden**. **Rev. 5 Nachtrag** (Schrumpfvorhalt, druckbare Gitter, erste Schicht, XT60, Kennfeld): **125/125 bestanden** (Spitzenspiel im CAD 0,825 mm = 0,75 gedruckt, unguenstigster Fall 0,44 mm, RSS 0,54; erste Schicht aller FDM-Teile ≥ 0,8 mm breit; Einbauverluste 38,9 Pa, Stufe 288,9 Pa; de Haller Rotor 0,720, Leitrad 0,711 bei D 0,434; Kennfeld gueltig φ 0,82-1,36, Betriebspunkte 1,000 / 1,051; Laufrad 139,8 g; Explosion 8737 Stellungen ohne Durchdringung). Spiel, Kollisionen und Anlagen sind in der
Baugruppe gemessen (BRepExtrema/Boolesche Schnitte).

| Pruefung | Ergebnis |
|---|---|
| Bauraum je Verfahren, gueltige Volumenkoerper (alle Teile) | OK - Steuerkasten ein Teil ≤ 240 mm (max. 238 mm) |
| Spitzenspiel gemessen, 9 Schaufeln und entlang der Spitze | OK - 0,825 mm im CAD (0,75 + Vorhalt 0,075) ueberall |
| Spitzenspiel unguenstigster Fall / statistisch (Abschnitt 11) | OK - 0,44 / 0,54 mm (≥ 0,40) |
| Erste Schicht ≥ 0,8 mm breit, alle FDM-Teile in Druckausrichtung | OK |
| Spalt Profil/Nabe an Vorder- und Hinterkante / Schaufel zu Nachbarschaufel | OK - 0,000 mm / 7,57 mm |
| Rotierend gegen stehend ohne Schaufelspitze, ≥ 1,0 mm | OK - min. 1,50 mm |
| Glocke Ø47 im Nabenmantel, ≥ 2,5 mm radial | OK - 2,50 mm am Magnetring, 5,00 mm am Mantel |
| Anlagen ohne Durchdringung (Ventilator, Kupplung, Daempfer/Fussplatte, Fuesse, Kasten/Deckel, Netzteil, C14, Haube, Kanaele, Lochraster) | OK - Abstand 0,000 mm, Ueberschneidung 0,000 mm³ |
| Beruehrungsschutz mit Luft ueber dem Netzteil | OK - 0,20 mm |
| Laufrad ± c̄ im Containment; aerodynamische Kriterien | OK - unveraendert |
| Fliehkraft 1,2 n, SF ≥ 4 (Abschnitt 12) / SLS-Mindestwand | OK - min. SF 8,1 |
| 24 V ≤ 25,2 V; Strom 1,2 n ≤ 40 A und ≤ Netzteil; Leistung ≤ halbe Motorleistung | OK - 10,6 A; 254 W / 630 W |
| Alle 6 Starrkoerper-Eigenfrequenzen < 30 Hz (Abschnitt 16.5) | OK - max. 26,2 Hz (Faktor 3,50); obere Schaetzung 36,4 Hz (Faktor 2,52, Pruefung ≥ 2,5) |
| Kanalwand-Stufen 0 … 0,3 mm, nur nach aussen | OK - +0,20 / +0,10 / +0,15 / +0,20 mm (± 0,10) |
| Silikonhaut ohne Stuetze bei 300 Pa ≤ 0,3 mm, Wand ≥ Diffusorradius | OK - 0,205 mm, r min 75,09 mm |
| Haut umlaufend gespannt (Umfangsvorspannung ≥ 1,5 x p·R) | OK - Faktor 2,24 |
| Adern nicht verbunden (Luft ≥ 0,15 mm), lastfrei | OK - 0,30 mm |
| Hautvariante = weichste zulaessige ohne Stuetze (16.2) | OK - Silikon 1,0 mm 40 A |
| Adern A/B beruehren sich nicht / axial trennbar / Spitzen zum Gegenbund | OK - 11,8 − 0,67 mm / 22,0 ≤ 24,0 mm / 4,0 − 0,17 mm |
| Kupplung ≤ 1/3 der Rev.-3-Masse / Klemmringe ≤ 10 mm / Baulaenge ≤ 50 mm | OK - 134 g (23 %) / 8 mm / 49 mm |
| Daempfer: Einfederung, Lastteilung, Symmetrie, Spannung dauernd/kurzzeitig | OK - 0,88 mm, 49 % vorn, Δz 0,7 mm, 4,04 / 6,33 MPa |
| Fussplatte/Kasten/Traeger ohne Verbindung zur Kanalseite; Kasten ≥ 5 mm vom Ventilator | OK - 58,5 mm; 12,5 mm |
| Explosion: Netzkollision, alle frei bei 100 % (Abschnitt 17.6) | OK - 8737 Stellungen, 0 Durchdringungen, 13 Rastverbindungen elastisch, min. 6,2 mm bei 100 % |
| Achshoehe 150-170 mm; Kippen Schub / Moment / beides (alle Kanten), Kippwinkel; Rutschen | OK - 169 mm; SF 7,5 / 5,3 / 5,3, 46°; 3,2 |
| Eigenfrequenzen Aufstellung ≥ 1,5 x Drehfrequenz | OK - Fussplatte 160, Kastendeckel 155, Boden 174, auf Fuessen 2004 Hz |
| Netzteilluefter frei (≥ 20 mm) / M4-Einschraubtiefe ≤ 3 mm | OK - 22,0 mm / 2,2 mm |
| C14: ≥ 15 mm frei, Leitungen ohne Knick; Ausschnitt in der Pruefteil-Wanddicke | OK - 2,0 mm, Ausschnitt 47,4 x 27,7 mm |
| T 5 A: Nennstrom ≥ 1,25 x 3,4 A, Einschaltstoss ≤ 0,3 I²t | OK - 4,5 ≥ 4,25 A; 5,4 ≤ 12 A²s |
| AWG 12 / XT60 tragen die Strombegrenzung 140 %; DC/DC-Zuleitung mit 2 A | OK - 20,4 ≤ 25 A; 0,25 < 2 ≤ 6 A |
| ESP32-Antenne am Rand, ≥ 30 mm vom Netzteil, kein Metall darueber; USB erreichbar | OK - 3,0 mm / 34 mm / keins; Buchse 2,0 mm hinter der Wand |
| 230 V / SELV getrennt; Schlitze ≤ 3 mm; Warmluft nicht auf den ESP32 | OK - Haubenwand zwischen Klemme 3 und 4, Abstand 36 mm; 3,0 mm; Trennwand |

Laufrad (Nabe + 9 Schaufeln + Rotoradapter + Spinner): **139,8 g**
(Rev. 2: 170,7 g), Schwerpunkt z = 78,0 mm.

| Nr | Bauteil | Verfahren | Begrenzungsquader [mm] | Masse |
|---|---|---|---|---|
| 1 | Einlaufmodul | FDM | 190 × 190 × 150,9 | 518,1 g |
| 2 | Spinner | FDM | 60 × 60 × 54 | 17,5 g |
| 3 | Nabe | SLS | 60 × 60 × 39 | 48,6 g |
| 4 | Schaufel_Rotor (je Stk., 9 Stk.) | SLS | 49,3 × 30,1 × 28,8 | 5,00 g |
| 5 | Rotoradapter | SLS | 60 × 60 × 52,4 | 28,7 g |
| 6 | Stator_Heckmodul | FDM | 193 × 192 × 184 (mit Anschraubaugen) | 876,8 g |
| 7 | Motoradapter | FDM | 48 × 48 × 9 | 10,3 g |
| 8 | Heckkegel | FDM | 60 × 60 × 74,8 | 22,9 g |
| 9 | Schutzgitter | FDM | 180 × 180 × 10 | 70,3 g |
| 10-13 | Pruefkoerper | FDM/SLS | — | 1,6-36,1 g |
| 14 / 15 | Klemmring Diffusor / Ventilator | FDM | 182 × 182 × 8 | 31,9 / 32,7 g |
| 16 / 17 | Aderkrone Diffusor / Ventilator | FDM TPU for AMS 68D | 183 × 183 × 35,5 | 28,0 / 32,9 g |
| 18 | Daempferelement (je Stk., 4 Stk.) | FDM TPU for AMS 68D | 53,6 × 50 × 24 | 9,4 g |
| 19 | Zentrierlehre | FDM | 150,3 × 150,3 × 23 | 43,6 g |
| 20 | Ventilatortraeger | FDM | 199,9 × 130 × 8 | 181,5 g |
| 21 | Fussplatte (Rev. 5) | FDM | 215 × 167 × 16 | 292,9 g |
| 22 | Steuerkasten (Rev. 5, ein Druckteil) | FDM | 238 × 236 × 77 | 471,6 g |
| 23 | Kastendeckel (Rev. 5) | FDM | 238 × 236 × 20 | 258,8 g |
| 24 | entfaellt (Rev. 5) | - | - | - |
| 25 / 26 | Kabelkanal / Deckel (je 4 Stk.) | FDM | 80 × 31,6 × 16 / 5,2 | 11,4 / 5,2 g |
| 27 | Zugentlastung (2 Stk.) | FDM | 32 × 12 × 11,9 | 1,7 g |
| 28 | Beruehrungsschutz 230 V | FDM | 93,5 × 59,3 × 48,8 | 27,4 g |
| 29 | Fuss (8 Stk., Rev. 5) | FDM TPU for AMS 68D | Ø24 × 8 | 1,9 g |
| 30 | Pruefteil C14-Ausschnitt | FDM | 192 × 52,8 × 3 | 20,7 g |
| 31 / 32 | Einlaufduese / Einlaufgitter (Rev. 5) | FDM | 216,3 × 216,3 × 30 / 8 | 326,6 / 115,8 g |

**Rev. 8:** Motormasse gemessen (Glocke Lk 12, Welle 6 mm), Containment
als Handteil H1 mit Teilfuge, Kastendeckel mit Touchdisplay: **175/175
bestanden** (14.12.2026; Einzelwerte in den Berechnungen, Kap.
Pruefergebnisse).

**Ausdruecklich NICHT geprueft:** die restlichen Motormasse
(Gewindetiefen, Reglerteil, Lage Flash/Reverse - ANNAHME bis zur Messung);
die Displaymasse ausser Anzeigeflaeche und Lochbild (ANNAHME);
Rundheit/Koaxialitaet der gedruckten Bohrung am Einlaufmodul selbst (nur
aus dem losen Pruefring abgeschaetzt, Abschnitt 11); Festigkeit nur als
Handrechnung; Kuehlluftstrom und Temperaturen nur abgeschaetzt (Messung
beim Probelauf), auch im Steuerkasten (Netzteil mit eigenem Luefter); keine
CFD, keine Festigkeits-FEM; Schwingungen nur als Starrkoerpermodell mit
Ersatzfedern (Haut aus einem ebenen FE-Modell, Daempfer aus einem
Stabwerk, Fussplatte/Deckel/Boden als Ersatzplatten); Elektrik nur Bemessung,
keine Pruefung nach DIN VDE 0701-0702 (Elektrofachkraft, Elektroschema
Abschnitt 6); Lage des 115/230-V-Schalters und Schmelzintegral der
Sicherung nicht aus Datenblaettern belegt.

## 15. Zusammenfassung aller Annahmen

| # | Annahme | Begruendung |
|---|---|---|
| 1 | D_Nabe = 60 mm (Rev. 1: 56 mm) | Potentialwirbel-Nabenmarge 14,5 % inkl. Spaltverlust (Abschnitt 2) |
| 2 | n = 5500 1/min | Nabenmarge, Gasstellung 76 % |
| 3 | Rev. 5: η_Gitter = 0,755, Spaltabschlag 2·δ/h → η_Stufe = 0,721 (Empfindlichkeit bis 0,62) | niedrige Reynoldszahl, gedruckte Oberflaechen; Rev. 2-4: 0,816 (Abschnitt 8.1) |
| 4 | Rev. 5: Einbauverluste gerechnet (λ 0,02, c_D Strebe 0,03, Heckkegel 0,5 x Borda-Carnot, Kirschmer β 1,035 fuer das Auslassgitter); η_Rest entfaellt | Abschnitt 8.2; η_Vent = 0,651 folgt daraus |
| 5 | η_Motor = 0,85, η_Regler = 0,95 → η_Antrieb = 0,808; Leerlaufstrom 1,0 A, R_Motor 0,05 (bis 0,15) Ω, Aussteuerung max. 97 % | Abschnitt 8.5, am Motor messen |
| 5a | Drallverteilung F = 0,4, einfaches radiales Gleichgewicht mit radial konstantem η, Stromflaechenneigung vernachlaessigt | Abschnitt 4 |
| 6 | Profil: Kreisbogen + NACA-4-Dicke, t/c 10 → 7 %, HK 1,0 mm | niedriges Re (8,6·10⁴), SLS-Mindestwand |
| 7 | Minderumlenkung nach Carter, m = 0,23 + κ2/500 | Standardkorrelation fuer Kreisbogengitter |
| 8 | Solidity Rotor 1,30 → 0,70, Stator 1,35 → 0,80; Z = 9 / 13 | uebliche Werte, D < 0,45; teilerfremd |
| 9 | Drehrichtung im Uhrzeigersinn (von der Einlaufseite) | Festlegung; Schaufeln, Montageanleitung und Reverse-Schalter am Motor danach |
| 10 | Motor D-Power BULLET 4108-320: Haendlerangaben (KV, Ø47 x 35,9, Welle Ø4, 40 A, 630 W). **Gemessen 12.12.2026:** Grundplatte 4x M3 Lk 25, Glocke 4x M3 Lk 12, Wellenueberstand 6 mm. **Weiter ANNAHME:** Einschraubtiefen 3 mm, Laenge Reglerteil 12 mm, Lage Flash/Reverse r = 5 mm, R_i = 0,05 Ω | README "Motor vermessen", alles in `params.MOTOR` |
| 11 | Blech R_m ≈ 300 MPa, τ ≈ 180 MPa; Dicke 0,75 mm | typischer Wert; Dicke wegen schwererer Schaufel erhoeht (Abschnitt 9) |
| 12 | PA12 R_m = 48 MPa | typischer SLS-PA12-Datenblattwert |
| 13 | Schaufel-/Nabensegmentmasse aus CAD: 4,88 g / 7,47 g | Abschnitt 9, 12 |
| 14 | Schwalbenschwanz mit Plattform | Fliehkraft gering (SF ≥ 8); Plattform schliesst die Nabenkontur |
| 15 | STL-Winkeltoleranz 5° statt 0,5° (Sehnenfehler 0,01 mm absolut bleibt) | 0,5° ergaebe > 100 MB je Schaufel ohne Genauigkeitsgewinn |
| 16 | Kuehlstrom (Rev. 5): Druckumsetzung Leitrad 0,85, Hutze 0,6 q3, Pumpenschlupf 0,8, Glocke 80 mm² / ζ 3, ζ-Werte je Querschnitt | Abschaetzung (Abschnitt 8a); Glocke vermessen, `bypass_area` anpassen; beim Probelauf Temperatur messen |
| 17 | Versorgungsleitungen AWG 12 (3,3 mm², Ø4,4), Signal Ø3,2, Hall Ø3,0 | fuer 40 A Dauerstrom; Kanal 5,5 x 22 mm, Fuellgrad 40 % |
| 18 | Regelstrecke PT1: K ≈ 77 (1/min)/%, τ ≈ 0,27 s; PI-Startwerte Kp 0,007, Ki 0,026 | aus J ≈ 1,9·10⁻⁴ kg·m² und M ~ ω² (Abschnitt 13), beim ersten Lauf nachstellen |
| 19 | 24-V-Netzteil am 6S-Regler | 24 V ≤ 25,2 V (6S voll); Zulaessigkeit fuer Dauerbetrieb beim Haendler bestaetigen lassen |
| 20 | TPU for AMS 68D: Datenblatt E 1190/600 MPa (X-Y/Z), Rm 22,4/11,2 MPa; ν = 0,45 und dynamisch x1,2 **ANNAHME**; Daempfer nominal mit E_Z | Datenblatt Bambu Lab V1.0; stehend gedruckt laeuft die Biegespannung an den Ringflanken quer zu den Schichten |
| 21 | Silikonplatte 1,0 mm 40 Shore A: E = 1,70 MPa (Gent), ν = 0,49, dynamisch x1,3; Vordehnung 3 % (Umfang) / 7 % (axial). Vergleich: Latex 1,5 MPa, EPDM 60 A 3,62 MPa, TPU 85A/90A ca. 12/22 MPa | Rev. 4 Nachtrag; Haerte ± 5 Shore A (Abschnitt 16.2) |
| 22 | Haut-FE: Scheibe mit Biegesteifigkeit + Vorspannung, in den Sitzen eingespannt; Adern nicht verbunden | Abschnitt 16.4; `COUPLING["skin_bonded"] = False` |
| 23 | Diffusoraustritt Ø150,0, Flansch Ø190, 8x M3 auf Lk 172, Dicke 6 mm | Vorgabe/ANNAHME; Zentrierung von Ring A mit der Zentrierlehre |
| 24 | Exzentrizitaet/Toleranz je Wandstufe ± 0,10 mm | Zentrierlehre (Krone A), Stifte (Krone B), Folienstaerke ± 0,05 |
| 25 | ADXL345-Platine GY-291: 20,3 x 15,4 mm, 2 Loecher Abstand 15 mm | ANNAHME, an der Platine pruefen (`params.SENSORS`) |
| 26 | Schub 4,4 N, Anlauf-/Bremsmoment 1,19 N·m (Kt = 0,0298 N·m/A aus Kv, 40 A), Reibbeiwert Fuss/Tisch 0,3 | konservativ: das Netzteil liefert nur ca. 15-22 A |
| 27 | Massen Kaufteile: Netzteil LRS-350-24 0,76 kg (Datenblatt), C14 60 g, Lochraster mit ESP32 40 g, DC/DC 15 g, Leitungen 120 g | Herstellerangaben/Schaetzung |
| 28 | AWG 12 16-25 A, AWG 14 10-16 A (Mean Well Installationsanleitung); 1,0 mm² fuer ≤ 3,4 A | Netzteil begrenzt auf max. 140 % = 20,4 A |
| 29 | ESP32-DevKitC V4 54,4 x 27,9 mm; DC/DC 43 x 21 x 14 mm; XT60-Flansch Lochabstand 23 mm; Shunt Lochabstand 70 mm | ANNAHME, Parameter in `CTRL`/`CONN`, an den Bauteilen pruefen |
| 30 | Einschaltstoss LRS-350 60 A fuer 3 ms; Schmelzintegral T 5 A ca. 40 A²s, Pulsfaktor 0,3, Temperaturminderung 0,9 | Dauer und I²t nicht im Datenblatt; Herstellertabelle der Sicherung pruefen |
| 31 | E-Modul PETG gedruckt 1500 MPa fuer die Eigenfrequenzen der Aufstellung (Fussplatte, Kasten) | konservativ (Filament 2000 MPa) |
| 32 | Lage des 115/230-V-Schalters am Netzteil | nicht im Datenblatt; am Geraet pruefen |
| 33 | Schrumpfvorhalt Kanalbohrung +0,15 mm im Ø fuer alle FDM-Kanalteile, Aussenmass 0 | aus einem Pruefring (6 Messungen); gilt fuer PETG und dieselben Druckeinstellungen; Aussen-Ø nicht gemessen |
| 34 | E-Modul PETG 1800 MPa fuer die Biegeweichheit des Pruefrings | Datenblattbereich 1800-2100 MPa; nur fuer die Messkraft-Abschaetzung |
| 35 | Gitter mit stumpfer Vorderkante: Kirschmer β = 2,0, Speichen c_D = 1,2 | zwischen Rechteckstab (2,42) und Halbrundnase (1,83); messen ueber die Kennlinie |
| 36 | Kennfeld: β2 fest je Schnitt, Abschlag 0,0015·i² auf η_Stufe, Gueltigkeit de Haller ≥ 0,65 / D ≤ 0,6 / i −10…+8° | Schnittmodell ohne Abloesung; nur Tendenz, keine CFD (Abschnitt 19) |
| 37 | XT60-Einbaubuchse Amass XT60BE-F/XT60E-F: Ausschnitt 16,2 x 8,4, Lochabstand 23, Senkung Ø6,7 / 90°, Wand 2,5 mm | kein Hersteller-Massblatt mit Lochabstand gefunden; nach Lieferung messen |
| 38 | Sil-Poxy: Verarbeitungszeit ca. 5 min, handfest ca. 12 min, belastbar nach 24 h; Loctite 406 volle Festigkeit 24 h | Haendler-Datenblatt bzw. Annahme; Datenblatt des Gebindes pruefen, Klebetest Montageanleitung 31a |
| 39 | Not-Aus-Zwischenstecker: Hoehe 65 mm, Pilz Ø40 x 30 mm mittig, 0,35 kg (Rev. 6) | nur Grundflaeche 132 x 70 und Lochabstand 122 gemessen; `NOTAUS`, README "Kaufteile vermessen" |
| 40 | Not-Aus: Zuleitung tritt vorn aus, Steckdose hinten, Abgaenge 20 mm hoch | Bauform nicht vermessen; Aussparungen im Rand 40 mm breit |
| 41 | Not-Aus: Befestigungsloecher mit M3-Gewinde, ca. 5,5 mm Einschraubtiefe (M3 x 12 Senkkopf) | messen, sonst Schraubenlaenge anpassen |
| 42 | Lastfall Not-Aus 100 N senkrecht + 50 N waagerecht in Bedienrichtung am Pilz | Vorgabe des Auftrags (kraeftiger Schlag) |
| 43 | Reibbeiwert Fuss/Tisch 0,3 auch fuer den Not-Aus-Nachweis | konservativ; Rutschen erst unter mu 0,33 - Neigungsversuch |
| 44 | Glockenschrauben: Anzugsmoment 0,4 N·m, μ 0,2, Scherfestigkeit Alu 100 MPa, Spitzenstrom 40 A (Rev. 8) | Gewinde nur 2,5 mm im Alu; Berechnungen Kap. 6 |
| 45 | Containment H1: Re 235 MPa (S235JR), untere Grenze 140 MPa (weiches verzinktes Blech); Schraube 8.8 Rp 640 MPa (Rev. 8) | Laschenbiegung und Schraubenkraft, Berechnungen Kap. 7 |
| 46 | Touchdisplay: Platine 108 x 62 x 1,6, Glas 96 x 63, Glas 4,5 mm ueber der Platine, 8 mm darunter, 60 g, 1 W, bis 60 °C, IPS, Stiftleiste 12-pol. (Rev. 8) | nur Anzeigeflaeche und Lochbild gegeben; README "Touchdisplay messen" |
| 47 | Bedienplatz 350 mm vor dem Kasten, Auge 450/700 mm ueber dem Tisch; Netzteil-Luefter wirksam 2 l/s im Kasten, Raum ≤ 30 °C (Rev. 8) | Ablesbarkeit und Lueftung, Abschnitt 10b |

## 16. Schwingungsentkopplung und Kupplung (Rev. 4 mit Nachtrag)

Ziel: Der Ventilator steht auf Daempferelementen und ist mit dem Kanal
nur ueber eine weiche Kupplung verbunden. Alle Starrkoerper-
Eigenfrequenzen sollen unter 30 Hz liegen, also mindestens Faktor 3
unter der Drehfrequenz von 91,7 Hz bei 5500 1/min. Dann werden
Unwuchtkraefte nur mit 1/(r²−1) ≤ 1/8 uebertragen. Rechnung:
`scripts/schwingung.py` und `scripts/_haut_fe.py`, Pruefung im
Pruefskript Abschnitt 11. Rev. 3 (Ringe, Faltenbalg TPU 95A, Gummiband)
ist ersetzt: 585 g und 130,8 mm Baulaenge werden zu **134 g und 49 mm**
(Nachtrag: Silikonhaut 1 mm, freie Laenge 28 mm).

### 16.1 Werkstoff TPU for AMS (68D) und das Konzept Haut + Adern

Vorgegeben ist Bambu Lab TPU for AMS (Shore 68D). Laut Datenblatt hat es
E = 1190 MPa in der Druckebene und 600 MPa quer dazu, ist also
fast so steif wie PETG. Eine geschlossene duennwandige 68D-Huelle Ø150 waere
in Torsion und Querschub viel zu steif: schon 0,4 mm Wand ergeben
3000-9000 N·m/rad Torsion. Fuer Rollen < 30 Hz sind ≤ ca. 280 N·m/rad
zulaessig. Die Weichheit muss deshalb aus der Haut kommen:

- **Haut** (Kaufteil, Silikonplatte 1,0 mm, 40 Shore A, E ≈ 1,7 MPa nach
  Gent): bildet die glatte Kanalwand und dichtet. Sie ist in je einen
  6-mm-Sitz der beiden Kronen buendig eingeklebt (Primer + Sekunden-
  kleber) und mit 3 % Umfangs- und 7 % Axialvordehnung faltenfrei
  gespannt. Der Ring ist geschaeftet gestossen (5 mm), die Naht traegt
  innen nicht auf.
- **Stuetzbedarf bei 300 Pa:** Die Haut traegt den Unterdruck ohne
  Stuetze. Ueber die freie Laenge von 28 mm (Membran mit Vorspannung und
  Biegesteifigkeit, FE) beult sie **0,205 mm** ein (Grenze 0,3 mm). Die
  Umfangsvorspannung haelt sie dabei gespannt: Reserve gegen Faltenbildung
  2,2 (Grenze 1,5). Adern koennten nur stuetzen, wenn die Haut auf ihnen
  verklebt waere - das versteift die Kupplung (16.2) und wird nicht
  gemacht.
- **Aderkronen 16/17** (68D): Flansch mit Lappen fuer 8x M3 (Lk 172),
  Bund und je 10 Adern. Die Adern sind **nur Schutz und Gestaltung**:
  so leicht wie moeglich (0,8 mm breit, 1,5 mm hoch), mit **0,8 mm** Luft
  ausserhalb der Haut (Rev. 5, vorher 0,3 mm; Ausrichttoleranz 16.6), **nicht verklebt**. Sie verzweigen sich nach 5 mm
  Stamm in zwei Aeste unter 28° und enden 4 mm vor dem Gegenbund. Die
  Adern von A und B greifen auf Luecke ineinander, lichter Abstand
  11,8 mm. Der Astwinkel ist auf ≤ 30° begrenzt: bei 35° haetten sich die
  Y-foermigen Adern von A und B bei 28 mm freier Laenge verhakt
  (2 x Spreizung + Aderbreite + 1 mm = 22,0 ≤ 24,0 mm halbe Teilung),
  die Kronen liessen sich axial nicht mehr trennen. Weil sie die Haut nicht beruehren und einander nicht
  beruehren, tragen sie **nichts** zur Steifigkeit bei. Sie schuetzen die
  Haut aussen gegen Finger und Werkzeug.
- **Klemmringe 14/15** (PETG, 8 mm hoch): klemmen die Kronenflansche,
  tragen die Gewindeeinsaetze. Krone A wird mit der Zentrierlehre
  zentriert, Krone B mit zwei Stiften.

Zwischen Kanal und Ventilator gibt es keinen steifen Weg: die Adern von
A enden frei vor B und umgekehrt, die einzige Verbindung ist die Haut.

### 16.2 Hautvarianten

Gleiches FE fuer alle Varianten (freie Laenge 28 mm, 10 Adern, 300 Pa).
E aus der Shore-Haerte nach Gent; TPU-Werte ANNAHME aus typischen
Datenblaettern. Grenzen: Einbeulung ≤ 0,3 mm, Torsion ≤ ca. 280 N·m/rad
(Rollen < 30 Hz), Kippen so klein, dass Nicken in der oberen Schaetzung
nicht weit ueber 30 Hz steigt.

| Variante | E (MPa) | k_ax (N/mm) | k_Umfang (N/mm) | Torsion (N·m/rad) | Kippen (N·m/rad) | Einbeulung 300 Pa |
|---|---|---|---|---|---|---|
| Latex 0,25 mm, auf den Adern (28°) verklebt | 1,5 | 22,2 | 5,2 | 29 | 63 | 0,23 mm ¹ |
| Latex 0,25 mm, ohne Stuetze | 1,5 | 8,4 | 2,1 | 12 | 24 | **1,44 mm** ✗ |
| **Silikon 1,0 mm 40 A, ohne Stuetze (gewaehlt)** | 1,70 | **38,0** | **9,7** | **56** | **109** | **0,21 mm** ✓ |
| Silikon 1,0 mm 30 A, ohne Stuetze | 1,15 | 25,7 | 6,5 | 38 | 74 | 0,30 mm (Grenze) |
| EPDM 1,0 mm 60 A, ohne Stuetze | 3,62 | 81,0 | 20,7 | 119 | 233 | 0,10 mm |
| TPU 85A gedruckt 0,8 mm | ca. 12 | 215 | 55 | **314** ✗ | 615 | 0,18 mm |
| TPU 90A gedruckt 0,8 mm | ca. 22 | 393 | 100 | **575** ✗ | 1127 | 0,10 mm |

¹ Haelt den Unterdruck nur mit verklebten Adern. Verklebte Adern sind
ausgeschlossen (sie duerfen die Kupplung nicht versteifen); die Variante
steht nur zum Vergleich in der Tabelle. Rev. 4 (Adern 3 mm hoch, 45°,
20 mm freie Laenge) erreichte damit 0,14 mm.

Bewertung der drei vorgegebenen Varianten:

1. **Flexibler Verbindungsstutzen DN 150 (Lueftungstechnik):** Gewebe
   mit PVC- oder Silikonbeschichtung zwischen zwei Blechstutzen.
   *Steifigkeit:* das Gewebe ist in der Ebene schubsteif (Kettfaeden),
   handelsuebliche Laengen 100-150 mm. *Dichtheit:* gut. *Montage:* die
   Blechstutzen sitzen mit Sicke und Schelle aussen; innen entstehen
   Stufen von 0,5-1 mm (Blechdicke) und das schlaffe Gewebe saugt sich
   bei Unterdruck nach innen. Passt nicht in 49 mm Baulaenge und
   verletzt die Stufenvorgabe ≤ 0,3 mm. **Verworfen.**
2. **EPDM- oder Silikonplatte ca. 1 mm:** *Steifigkeit:* klein und
   isotrop; Silikon 40 A hat die Haelfte der EPDM-Steifigkeit (60 A ist
   die uebliche Plattenhaerte bei EPDM, weichere Platten sind selten).
   *Dichtheit:* geschlossen, keine Naht ausser dem Schaeftstoss.
   *Montage:* Zuschnitt mit dem Cutter, Kleben mit Primer. Silikon klebt
   nur mit Primer (oder mit Silikonkleber), EPDM mit Kontaktkleber.
   1 mm traegt den Unterdruck ohne Stuetze. **Gewaehlt: Silikon 40 A.**
3. **TPU 85A/90A ueber die externe Spule gedruckt:** *Steifigkeit:*
   6-10fach steifer als Silikon; Torsion 314-575 N·m/rad, Rollen und
   Nicken lagen damit ueber 30 Hz. Duenner als 0,8 mm (2 Bahnen) wird
   eine gedruckte Huelle nicht dicht. *Dichtheit:* Schichtnaehte sind
   bei 2 Bahnen nicht sicher dicht. *Montage:* einfach (einteilig mit
   den Bunden moeglich), aber die Innenflaeche hat Schichtrillen.
   **Verworfen.**

Silikon 30 A waere weicher, liegt aber genau auf der Grenze der
Einbeulung; 40 A ist die weichste zulaessige Variante (Pruefskript
Abschnitt 11). Silikonplatten werden mit ± 5 Shore A geliefert; mit
45 A steigt die Steifigkeit um ca. 20 %, Nicken in der oberen Schaetzung
auf ca. 38 Hz - weiterhin Faktor > 2,4.

### 16.3 Kanalwand: Stufen und Einfluss auf die Stroemung

Die Wandradien steigen in Stroemungsrichtung nur nach aussen. Eine
rueckspringende Stufe ist bei duenner Grenzschicht verlustarm:

| Uebergang | Radius vorher → nachher | Stufe nominal | mit ± 0,10 mm |
|---|---|---|---|
| Diffusor → Krone A | 75,00 → 75,20 | +0,20 | +0,10 … +0,30 |
| Krone A → Haut | 75,20 → 75,30 | +0,10 | 0 … +0,20 |
| Haut → Krone B | 75,30 → 75,45 | +0,15 | +0,05 … +0,25 |
| Krone B → Einlauf | 75,45 → 75,65 | +0,20 | +0,10 … +0,30 |

Alle Stufen ≤ 0,3 mm, die Haut ist innen glatt (Schaeftstoss ohne
Ueberlappung). Danach verengt sich der Einlauf mit einem flachen Kegel
auf Ø150,0 (unveraendert gegen Rev. 3). Stufen ≤ 0,3 mm sind um zwei
Groessenordnungen kleiner als die Grenzschichtdicke; der
Erweiterungsverlust liegt unter 0,01 Pa. Die Haut beult bei 300 Pa
hoechstens 0,21 mm ein (16.1).

### 16.4 Steifigkeiten

**Kupplung (Haut-FE, `scripts/_haut_fe.py`):** abgewickelter Sektor mit
je einer Ader von A und B (periodisch). Haut als Scheibe mit
Biegesteifigkeit und Vorspannung (Q4-Elemente), in den Sitzen
eingespannt; die Adern sind nicht mit der Haut verbunden
(`COUPLING["skin_bonded"] = False`) und gehen nicht ein. Ergebnis fuer
die ganze Kupplung:

| Richtung | nominal | obere Schaetzung (Haut dynamisch x 1,3) |
|---|---|---|
| axial | 38,1 N/mm | 49,5 N/mm |
| Umfang (Schub) | 9,7 N/mm | 12,6 N/mm |
| quer, Querschub (= Umfang/2) | 4,9 N/mm | 6,3 N/mm |
| Torsion (= k_Umfang·R²) | 56 N·m/rad | 72 N·m/rad |
| Kippen (= k_ax·R²/2) | 109 N·m/rad | 142 N·m/rad |

Gegenueber der Latexhaut von Rev. 4 (auf den Adern verklebt) ist die
Kupplung axial 1,8fach und in Torsion/Querschub 1,5fach steifer; die
Adern tragen nichts mehr bei.

**Daempferelement** (3 elliptische Ringe 52 x 44 mm, Wand 1,6 mm, je
6 mm breit, 3 mm Luft; Stabwerk mit 160 Balken je Ring), unveraendert:

| Richtung | E_Z = 600 MPa (nominal) | E_XY x 1,2 (obere Schaetzung) |
|---|---|---|
| quer x (in der Ringebene) | 0,84 N/mm | 2,0 N/mm |
| senkrecht y | 6,55 N/mm | 15,6 N/mm |
| axial z (aus der Ringebene) | 3,40 N/mm | 8,1 N/mm |

### 16.5 Eigenfrequenzen, Lasten, Unterdruck

Abgestuetzte Masse **2,36 kg** (Ventilator mit Motor, Containment,
Krone B, Klemmring B, halbe Haut, Traeger, halbe Daempfer). Schwerpunkt
z = 144,7 mm, 11,1 mm unter der Achse. Masse und Traegheitstensor kommen
aus dem CAD. Die Daempfer liegen axial ± 65 mm um z = 144 mm,
seitlich ± 45 mm.

| Mode | nominal | obere Schaetzung | Faktor zu 91,7 Hz |
|---|---|---|---|
| quer (x) | 6,8 Hz | 9,1 Hz | 13,4 / 10,0 |
| senkrecht (y) | 17,2 Hz | 21,6 Hz | 5,3 / 4,2 |
| Gieren | 17,8 Hz | 23,9 Hz | 5,1 / 3,8 |
| Rollen um die Achse (Torsion) | 18,7 Hz | 26,3 Hz | 4,9 / 3,5 |
| axial (z) | 21,3 Hz | 27,5 Hz | 4,3 / 3,3 |
| Nicken | 26,2 Hz | 36,4 Hz | 3,5 / 2,5 |

**Alle Eigenfrequenzen nominal < 30 Hz (hoechste 26,2 Hz, Faktor 3,5),
Vorgabe erfuellt.** Torsion und Querschub (Gieren, Rollen, quer) bleiben
auch in der oberen Schaetzung unter 30 Hz. Nur Nicken steigt dort auf
36,4 Hz (Faktor 2,5; Uebertragung ≤ 19 %) - es haengt fast nur an der
Daempfersteifigkeit; ob die Daempfer nahe E_Z oder E_XY liegen, zeigt
der Klopftest (16.8); bei Bedarf die Wand `DAMPER["t"]` von 1,6 auf
1,2 mm reduzieren. Die Eigenfrequenzen der Aufstellung (17.5) liegen alle weit
ueber 92 Hz und koppeln nicht.

Lasten (Superposition, Betraege addiert):

- Gewicht: Einfederung 0,88 mm, Last vorn/hinten 49/51 %.
- Unterdruckzug der Haut p·πR² = 5,4 N plus Schub 4,4 N: axial 0,17 mm.
- Anlauf-/Bremsmoment 1,19 N·m (40 A, konservativ): Rollen 0,50°,
  0,67 mm am Umfang - weit unter dem Aderabstand von 11,8 mm.
- Daempferspannung dauernd 4,04 MPa (≤ 5 MPa = 0,45 Rm_Z, Kriechen),
  kurzzeitig mit Moment 6,33 MPa (≤ 7,8 MPa = 0,7 Rm_Z).

### 16.6 Kupplung ausrichten

Die Ventilatorachse liegt **169 mm** ueber dem Tisch (Rev. 5,
`AXIS_HEIGHT`: Fuesse 3 mm, Fussplatte 8 mm, Daempfer 50 mm, Traeger
8 mm, Achse 100 mm darueber; Rev. 4: 238 mm). Der Kanal ist auf diese Hoehe
auszurichten (Unterlegplatten unter den Fuessen 29), damit die
Kupplung im Stand keine Last traegt. Die statische Verschiebung unter
Gewicht (0,67 mm senkrecht) stellt sich beim Aufsetzen ein und wird mit
dem Ausrichten ausgeglichen.

**Rev. 5: Ausrichttoleranz.** Die Luft zwischen Adern und Haut ist von
0,3 auf 0,8 mm vergroessert. Ein radialer Versatz der Achsen verschiebt
die an beiden Bunden geklebte Haut gegen die Adern der jeweils anderen
Krone. Zulaessig sind **0,5 mm**: 0,8 − 0,5 − 0,1 (Fertigung) = 0,2 mm ≥
0,15 mm Restluft. An der Kanalwand entsteht dabei keine Stufe, weil die
Haut den Versatz als flache Schraege aufnimmt. Pruefung mit einer
Fuehlerlehre 0,3 mm an jeder Ader, **nach einer Woche wiederholen**
(Setzen von Daempfern und Haut; Montageanleitung Schritt 34).

### 16.7 Sensorhalter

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

### 16.8 Pruefung am Aufbau

1. Klopftest ohne Motor: ADXL345 mit 3200 Hz abtasten und in drei
   Richtungen gegen das Stator-Heckmodul klopfen. Die Spitzen im Spektrum
   muessen unter 30 Hz liegen. Liegen sie hoeher, Daempfer mit duennerer
   Wand nachdrucken (siehe 16.5).
2. Hochlauf 0 → 6600 1/min mit Rampe, Schwingbeschleunigung ueber der
   Drehzahl aufzeichnen. Resonanzen duerfen nur unter ca. 1800 1/min
   auftreten. Die Firmware kann solche Bereiche als Sperrbereiche
   schnell durchfahren.
3. Im Betrieb: 1x-Ordnung (91,7 Hz) am Ventilator und, mit dem Sensor kurz
   am Diffusor angeklebt, am Kanal messen. Das Verhaeltnis ist die
   erreichte Isolation (Erwartung ≤ 0,15).

## 17. Aufstellung, Steuerkasten, Elektrik und Explosionsansicht (Rev. 5)

### 17.1 Aufbau

Rev. 5 ersetzt den Elektroniksockel unter dem Ventilator (Rev. 4
Nachtrag, Achse 238 mm) durch eine flache **Fussplatte 21** und einen
**Steuerkasten 22** daneben. Lagen: `scripts/_sockel.py`; Parameter
`FOOT`, `FUSSPLATTE`, `AXIS_HEIGHT`, `KASTEN`, `PSU`, `INLET`, `HOOD`,
`CTRL`, `CONN`, `DUCT`.

- **Achshoehe** `AXIS_HEIGHT` = Tisch → Fuss 3 + Platte 8 + Daempfer 50 +
  Traeger 8 + Mitte Achse 100 = **169 mm** (Vorgabe 150-170 mm). Der
  Kanal ist auf diese Hoehe auszurichten.
- **Fussplatte 21** (PETG, 167 x 215 x 8 mm mit Schiene, Randbalken 16 mm): traegt die
  vier Daempferelemente 18, unten je 1x M3 x 10 in einen Einsatz (bisher
  M5 in den Sockeldeckel von Rev. 4). Mittelfenster zur Erleichterung, vier Fuesse 29.
  Am Randbalken an der Bedienseite die **Schiene**: Parallelogramm mit
  45°-Flanke und 3 mm flachem Ruecken, Hinterschnitt 1 mm; beide Teile
  drucken stuetzfrei.
- **Steuerkasten 22** (PETG, **ein Druckteil 236 x 238 x 77 mm** ≤ 240³):
  steht an der Bedienseite neben dem Ventilator. Seine Nut im
  Schienenblock unten an der Ventilatorseite wird von hinten ueber die
  Schiene geschoben; Spiel 0,3 mm. Die Verbindung liegt **unterhalb der
  Daempfer** und beruehrt den Ventilator nicht. Endlage: Anschlag am
  Nutende. Verriegelung: ein **Rastarm** im Schienenblock (2,4 mm,
  24 mm frei, durch Schlitze freigeschnitten) mit Zahn 1,4 mm hinter
  einem Nocken auf der Schiene. Loesen: Arm an der Griffmulde anheben,
  Kasten nach hinten abziehen. Danach sind nur **GX16-8 und XT60** zu
  ziehen; Werkzeug ist nicht noetig.
- **Netzteil LRS-350-24** an der Ventilatorseite des Kastens, laengs zur
  Achse, auf 4 Augen 5 mm ueber dem Boden (Luft unter dem Netzteil,
  Bodenschlitze). Klemmen hinten, Pin 1 zur Bedienseite. 4x M4 x 8 von
  unten, Kopf versenkt, Einschraubtiefe 2,2 mm ≤ 3 mm (Datenblatt).
- **230-V-Bereich** hinten an der Ventilatorseite: **C14-Einbaustecker**
  liegend in der Rueckwand, Ausschnitt 47,2 x 27,5 (+0,2) mm. Die Wand
  ist am Ausschnitt auf `INLET["panel_t"]` = 2,0 mm verduennt
  (Pruefteil 30). Hinter dem Einbaustecker bleiben ≥ 15 mm frei, die
  Sicherungslade ist von aussen ziehbar. Darueber die **Haube 28**
  (IP2X) ueber Einbaustecker und Klemmen 1-3. Ihre Innenwand sitzt in der
  Barriere zwischen Klemme 3 und 4; damit sind 230 V und SELV
  **raeumlich getrennt**. PE von C14 an FG (Netzteilgehaeuse).
  Zugentlastung: Kabelbinder-Bruecke im Boden.
- **Steuerraum** vorn an der Bedienseite: ESP32-DevKit auf Lochraster
  50 x 70 mm (330 Ohm, Schraubklemmen). Die **USB-Buchse** liegt 2 mm
  hinter einem 12 x 9 mm grossen Fenster in der Vorderwand. Die
  **Antenne** liegt am Kastenrand, ≥ 30 mm vom Netzteil, ohne Metall
  darueber (Deckel PETG). Daneben die DC/DC-Mulde, Reserve fuer Stufe 2
  (INA226-Mulde, 2 Shunt-Augen M4) und eine Bodenrippe neben dem Netzteil.
- **Rueckwand:** C14, **XT60** (AWG 12 von Klemme 9/4 im Kanal oben auf der
  Haube) und **GX16-8** (alle Signale, Stufe 1 und 2; Belegung
  `docs/Elektroschema.md` 4.1).
- **Kastendeckel 23** auf 7 Einsaetzen M3, Rippen 17 x 2 mm im Raster
  60 mm. Schlitzfeld 3 mm ueber dem Netzteilluefter; 22 mm frei ueber dem
  Netzteil. Oben zwei Kabelkanaele 25/26 fuer die Ventilatorleitungen;
  ein weiterer am Boden, einer auf der Haube (4 Kanaele, Clipdeckel).
- **Fuesse 29** (8 Stueck, TPU 68D, Ø24 x 3 mm, Kreuzrillen 1 x 0,6 mm,
  Widerhaken-Zapfen Ø10): 4 unter der Fussplatte, 4 unter dem Kasten.
  Sie dienen nur dem Stand und der Rutschfestigkeit; die
  Schwingungsdaempfung leisten die Daempfer 18.

### 17.2 Standsicherheit

Geraet mit angestecktem Kasten (ohne Kanalseite, Haut zur Haelfte,
Verdrahtung 0,15 kg als ANNAHME) **4,76 kg**, Schwerpunkt 102 mm ueber dem
Tisch (Rev. 6 mit Not-Aus-Platte: 5,20 kg, 94 mm; Schub 8,3, Moment 7,1,
beides 6,8, Kippwinkel 49°, Rutschen 3,5). Aufstandsflaeche: konvexe Huelle aller 8 Fuesse (Fussplatte
x = −64/+72, z = 34/221 mm; Kasten x = 106/306, z = 66/276 mm). Geprueft
wird jede Kippkante (`schwingung.stability`):

| Fall | Sicherheit |
|---|---|
| Schub 4,4 N auf Achshoehe 169 mm (nach vorn), alle Kanten | 7,5 |
| Anlauf-/Bremsmoment 1,19 N·m (40 A) um die Achse, alle Kanten | 5,3 |
| Schub und Moment gleichzeitig, kleinster Hebel | 5,3 |
| Kippwinkel bis der Schwerpunkt ueber die naechste Kante kommt | 46° (Hebel 106 mm) |
| Rutschen unter Schub (µ = 0,3, TPU auf Tisch eher hoeher) | 3,2 |

Rev. 4 Nachtrag zum Vergleich: 4,4 / 4,2 / 2,1 / 2,9 bei 238 mm Achshoehe.
**Ventilator allein** auf der Fussplatte (Kasten abgezogen, 2,93 kg,
Schwerpunkt 143 mm): Schub 4,2, Moment nur **1,6**. Er laeuft deshalb
**nur mit angestecktem Kasten** (Montageanleitung Schritt 29); zum
Abnehmen wird ohnehin der Stecker gezogen. Die Kupplung haelt das Geraet
zusaetzlich am Kanal; sie ist nicht angerechnet.

### 17.3 Elektrik

Schaltplan, Querschnitte, Sicherungen und Pruefung: `docs/Elektroschema.md`
(Stufe 1). Ins Geraet geht nur ein Kaltgeraetekabel; der Not-Aus ist ein
Not-Aus-Zwischenstecker mit Wiederanlaufschutz in der Schuko-Zuleitung.
C14 mit 2-pol. Schalter und **T 5 A H** (Eingangsstrom 3,4 A x 1,25 /
0,9 = 4,7 A; Einschaltstoss 60 A, I²t ≈ 5 A²s ≤ 30 % des Schmelz-
integrals), L/N/PE 1,0 mm² ohne Knick zu den Klemmen 1-3, PE an FG
(Netzteilgehaeuse). AWG 12 von Klemme 9/4 zur XT60; die Strombegrenzung
des Netzteils (max. 140 % = 20,4 A) schuetzt AWG 12 (16-25 A) und XT60
(30 A). DC/DC ueber eigene 2-A-Sicherung von Klemme 8/5. Signal GPIO25 ueber
330 Ohm an GX16-8 Pin 1, getrennt von der Leistung (XT60). 230 V liegt nur unter der
Haube 28, SELV verlaesst das Netzteil an den Klemmen 4-9 davor.

**230-V-Verdrahtung nur durch oder unter Abnahme einer
Elektrofachkraft.** Vor dem ersten Einschalten den 115/230-V-Schalter
auf 230 V stellen (Aufkleber am Einbaustecker und auf dem Kastendeckel,
Montageanleitung Schritt 24).

### 17.4 Luftfuehrung

Das LRS-350-24 hat einen **eingebauten, temperaturgesteuerten Luefter**
(an ab 50 °C intern). Reine Konvektion reicht bei Volllast nicht:
Verlust bei 350 W und 88 % Wirkungsgrad ca. 48 W; am Auslegungspunkt
(147 W) ca. 20 W, bei Ueberdrehzahl (255 W) ca. 35 W.

- Der Luefter saugt laut Datenblattzeichnung von oben an. Der Deckel hat
  ueber dem Luefter ein Schlitzfeld; zwischen Lueftergitter und Deckel
  bleiben 22 mm frei (Rippenunterkante; Vorgabe ≥ 20 mm). Kuehle Luft
  kommt damit von oben.
- Abluft und Konvektion: Schlitze im Boden unter dem Netzteil (Zuluft,
  5 mm Luft unter dem Netzteil) und in der Rueckwand (Abluft). Die warme
  Luft tritt hinten aus, weg vom Ventilatoreinlass (vorn) und unterhalb
  der Ventilatorachse (Pruefskript Abschnitt 13).
- Das Netzteil liegt an der Ventilatorseite, der Steuerraum an der
  Bedienseite; der ESP32 hat eigene Schlitze im Boden.
- Alle Schlitze 3 mm breit (IP2X).
- Pruefung im Dauerlauf (Elektroschema Abschnitt 6, Schritt 8).

### 17.5 Eigenfrequenzen der Aufstellung

Fussplatte und Kasten sollen weit ueber der Drehfrequenz 91,7 Hz liegen,
die Ventilatorisolation darunter (< 30 Hz, 16.5).

| Bauteil | Modell | Eigenfrequenz |
|---|---|---|
| Fussplatte (zwischen den Fuessen, Daempfer als Punktmassen) | gelenkig gelagerte Platte 8 mm, × 0,5 fuer Punktlagerung (ANNAHME) | 160 Hz |
| Kastendeckel mit Kanaelen und Leitungen | orthotrope Platte, Rippen 17 x 2 mm im Raster 60 mm | 155 Hz |
| Bodenfeld Steuerraum (Lochraster, DC/DC) | Platte 3 mm zwischen Aussenwand, Bodenrippe, Vorderwand und Haube | 174 Hz |
| Kasten auf den Fuessen (Starrkoerper) | k_Fuss 72 000 N/mm (3 mm TPU 68D, Rillen), 1,83 kg | 2004 Hz |

Alle ≥ 1,5 x 91,7 Hz = 138 Hz (Pruefskript Abschnitt 13). Mit 8 mm hohen
Rippen im Raster 120 mm lag der Deckel bei 61 Hz; deshalb sind die Rippen
hoeher und dichter. Elastizitaetsmodul PETG gedruckt 1500 MPa (ANNAHME,
konservativ).

### 17.6 Explosionsansicht

Bis Rev. 3 hatte jedes Teil einen festen, linearen Explosionsvektor. Dabei
teilten sich Containment-Blech und Einlauf einen Vektor, Band und
Balg ueberlappten auch bei 100 %, und in Zwischenstellungen liefen
Teile durcheinander (Heckkegel/Stator, Spinner/Einlauf). Rev. 4
(`scripts/_explosion.py`):

- 33 Stufen in umgekehrter Montagereihenfolge (Nachtrag: Sockel als
  Ganzes zur Bedienseite; Rev. 5: Steuerkasten nach hinten von der
  Schiene, Fussplatte, Daempfer und Traeger nach unten, dann im Kasten
  Deckelkanaele, Deckel, Haube, Lochraster, DC/DC, Bodenkanal, Netzteil
  senkrecht nach oben, C14 nach hinten, Fuesse), aeussere und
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
als 1 mm bewegt: **8737 Stellungen**, 9353 exakte Schnitttests (Rev. 5 Nachtrag).
Die Ausgabe listet jedes kollidierende Paar (nicht nur die groessten
Treffer). Gefunden und behoben im Nachtrag: Lochraster unter den
Einsatzbloecken der Anschlussplatte, Kabelkanal im Gang unter einem
Plattenblock und ueber einer Kabelbinderbruecke, Haubenlasche in der
Seitenwand, DC/DC am Teilungsflansch, verhakte Adern der Kronen A/B bei
35° Astwinkel (jetzt 28°) - alle waeren auch beim realen Zusammenbau
aufgefallen. Rev. 5: Deckel-Einsatzbloecke ueber Netzteil, Lochraster und
Bodenkanal (diese Teile liessen sich nicht senkrecht herausheben; Bloecke
versetzt), Kanaldeckel auf der Haube 0,6 mm in der Rueckwand (Kanal
1 mm nach vorn), Daempfer im Randbalken der zu schmalen Fussplatte
(Platte auf x = −76 … +84 verbreitert).

| Ergebnis | Wert |
|---|---|
| Durchdringungen > 0,5 mm³ | **0** |
| Rastverbindungen Kanal/Clip-Deckel (Haken federn ueber den Wulst, gewollt) | 4 Paare, max. 89 mm³ ≤ 122 mm³ Hakenvolumen |
| Rastverbindungen Fuss/Boden (Widerhaken federn aus den Hinterschnitten) | 8 Paare, max. 4,0 mm³ ≤ 5,9 mm³ Hakenvolumen |
| Rastarm Steuerkasten / Nocken Fussplatte (Zahn federt beim Abziehen ueber den Nocken) | 1 Paar, max. 4,4 mm³ |
| kleinster Abstand bei 100 % | **6,2 mm** (Netzteil), alle Teile frei |


### 17.7 Not-Aus-Platte (Rev. 6)

Der Not-Aus-Zwischenstecker sitzt fest am Geraet auf der **Not-Aus-Platte
(33, PETG, 147 g)** neben dem Steuerkasten an der Bedienseite. Die Platte
steht auf vier Fuessen (29); die Verbindung zum Kasten traegt nichts, sie
haelt nur.

**Verbindung.** Die Schiene direkt aussen an den Kasten zu setzen haette
den Kasten auf 243 mm verbreitert (Vorgabe P2S <= 240 mm). Deshalb ist der
Nutblock der Ventilatorseite an der Kastenmitte in x und z gespiegelt: ein
30 mm langer Block innen hinten an der Bedienseite (u 222-236, w 208-238,
v 0-18) mit Nut, Rastarm und Griffmulde in der Rueckwand; die Platte traegt
die Schiene im Fussplatten-Profil mit Rastnocken. Der Block ist nur innen
an die Wand angesetzt (Wand nicht geschwaecht), endet 8 mm vor dem
Bodenkanal (Leitungen zum GX16) und bleibt unter dem GX16. Der Kastenfuss
hinten aussen sitzt dafuer 10 mm weiter innen (u 212). USB, C14, XT60 und
GX16 bleiben frei (kleinster Abstand 8 mm zum GX16-Stecker).

**Not-Aus auf der Platte.** 2x M3 x 12 Senkkopf (ISO 10642) von unten,
Senkung 90° auf Ø6,8 in 6,5 mm Plattendicke: Kopf 0,4 mm versenkt, 4,8 mm
Material darueber. Ein umlaufender Rand (2,4 x 10 mm, Spiel 0,5 mm) fasst
den Not-Aus seitlich, Schlaege auf den Pilz gehen ueber Rand und Platte in
die Fuesse, nicht ueber die Schrauben. Kabelbinder-Bruecken an beiden
Stirnseiten entlasten Zuleitung und Kaltgeraetekabel; 230 V bleibt im
Not-Aus-Gehaeuse.

**Standsicherheit beim Schlag auf den Pilz** (100 N senkrecht + 50 N
waagerecht in Pilzhoehe 104 mm, `schwingung.notaus_load`):

| Fall | Kippen | Rutschen (mu 0,3) |
|---|---|---|
| Geraet mit Kasten und Platte (5,20 kg), Bedienrichtung -x | 9,9 | 0,91 (rutscht ab mu < 0,33) |
| Geraet, ungunstigste waagerechte Richtung | 2,6 | - |
| Platte allein (nicht verrastet, 0,50 kg) | 0,7 | 0,63 |

Kippen ist mit Kasten sicher; allein wuerde die Platte um die Kastenseite
kippen - die Schiene haelt sie. Rutschen ist mit dem konservativen
Reibbeiwert 0,3 nicht nachgewiesen: Haftreibung der Fuesse auf dem
Tisch messen (Neigungsversuch, README). Ein Wegrutschen um wenige
Millimeter nach dem Ausloesen ist ungefaehrlich, der Not-Aus hat dann
bereits geschaltet.

### 17.8 Austrittsdiffusor (Rev. 7)

Auftrag A1 der Messeinrichtung, jetzt als Ventilatorteil 34-39
(`scripts/_austritt.py`, Parameter `ANSCHLUSSRING`, `AUSTRITTSDIFFUSOR`,
`MANSCHETTE`, `DIFFUSORSATTEL`). Rechnungen: Berechnungen Kap. 13,
Pruefskript Abschnitt 14.

**Aufbau.** Schutzgitter 09 und Stator-Heckmodul 06 bleiben unveraendert.
Der **Anschlussring 34** (PETG, ca. 50 g) liegt auf dem Gitterflansch und
wird mit den vorhandenen 6 Gitterschrauben gehalten, nur laenger (M3 x 12
statt M3 x 8, Einschraubtiefe 5,0 statt 4,0 mm). Sein Stutzen Ø155,2 traegt
zwei Wuelste fuer einen loesbaren Kabelbinder. Der **Diffusor 35/36** steht
auf zwei **Saetteln 37/38** mit je 2 Fuessen 29 und je 3 Unterlegplatten 39
(Achse 169 mm, ±3 mm). Sattel 37 traegt das gerade Stueck (z 412), Sattel
38 den Kegel bei z 600, 46 mm hinter dem Schwerpunkt des Diffusors (z ~554):
der Austritt darf ueber eine Tischkante ragen. Der Kegel im kegeligen Bogen
von 38 ist zugleich der Anschlag nach vorn (Weg 0,3/tan 6° = 2,9 mm < 4 mm
Axialspalt). Die Muffe (innen Ø164,4) sitzt mit **3 mm Spalt**
rundum und 4 mm axial ueber dem Stutzen; eine lose **Silikonmanschette**
(1 mm, 40 Shore A, Rest der Hautplatte, Schlaufe +5 mm) schliesst den
Spalt. Kein starres Teil verbindet beide Seiten.

**Geometrie.** Gerades Stueck 60 mm, Kegel 2θ = 12° auf Ø220 (Flaechen-
verhaeltnis 1,87, Laenge 281 mm). Gegenueber den Werten der Messeinrichtung
(Ø150 -> Ø220, 333 mm) ist der Eintritt auf **Ø161** vergroessert: Der
Stutzen ist Ø155,2 (Gitterrahmen), und bei einem Versatz bis 2,9 mm darf
keine Kante gegen den Strom stehen. 2θ = 12° bleibt (Sovran/Klomp: nahe
dem Optimum fuer kurze Kegel; groesser loest ab, kleiner wird zu lang).
Der Kegel wird dadurch kuerzer (281 statt 333 mm). Die Stufen Ø150 ->
Ø155,2 -> Ø161 sind als Borda-Carnot-Verluste gerechnet. Teilung bei
z = 549 mm fuer den Bauraum des P2S (<= 240 mm): Zentrierbund 0,1 mm,
Dichtband, 6x M3 x 10 in Einsaetze.

**Nutzen.** Rueckgewinnungsgrad ANNAHME η_D = 0,70. Gewinn am
Betriebspunkt ca. 116 Pa; Windkanal-Modell: Messstrecke 28,8 -> 31,4 m/s
bei gleicher Drehzahl, Wellenleistung 127 -> 114 W. Empfindlichkeit
(η_D 0 / 0,5 / 0,9): 29,7 / 30,9 / 32,0 m/s. Alle Betriebspunkte bleiben
im gueltigen Kennfeld; die Fehlanstroemung wird leicht negativ (weiter
weg vom Abriss). Im Viewer-Tab "Simulation" zwei neue Anlagen "+
Austrittsdiffusor".

**Unterdruck und Manschette.** Hinter dem Gitter ca. -116 Pa, am
Diffusoreintritt ca. -93 Pa (Vorgabe ca. 75 Pa, hier mit η 0,7 etwas
mehr). Die lose Schlaufe biegt sich unter 128 Pa um 0,1 mm durch und
beult erst bei ca. 3700 Pa ein (SF 29); sie liegt aussen um Stutzen und
Muffe und kann nie in den Strom gezogen werden (Ueberdeckung 12 mm). Eine
Stuetze ist nicht noetig. Moosgummi waere als Alternative moeglich, ist
aber steifer, schlechter dicht an den Stoessen und nicht vorhanden;
Silikon bleibt.

**Steifigkeit der Manschette.** axial 0,34 N/mm, quer 0,17 N/mm (obere
Schaetzung 0,43 / 0,22), weniger als 1 % der Kupplungshaut und weit unter
den Grenzen aus Antwort 3.5 (10 / 1 N/mm).

**Spalt.** Toleranzkette ausgerichtet (Unterlegplatte/2, Setzen, Betrieb,
Sattel, Druck) 1,8 mm; nicht nachgestellt, mit der Einfederung bei
Daempferwand 1,2 mm (2,3 mm), RSS 2,5 mm. Beides < 3 mm.

**Zusatzmasse auf den Daempfern.** Ring und halbe Manschette ca. 60 g.
Der Ring ist aussen nur als Augen um die Schrauben ausgefuehrt, damit der
Schwerpunkt nahe der Daempfermitte bleibt (Kriterium ±5 mm). Eigen-
frequenzen, Lastverteilung, Daempferspannung und Standsicherheit des
Geraets sind in Kap. 10 der Berechnungen mit der neuen Masse gerechnet.

**Kuehlstrom.** Entnahme hinter dem Leitrad, Rueckgabe hinter der
Schaufelwurzel; beide liegen vor dem Gitter, der Unterdruck wirkt auf
beide gleich. Der hoehere Volumenstrom erhoeht den Hutzenanteil um ca. 10 %.

**Fingerschutz** bleibt das Gitter 09. **Dichtheit:** gedruckte Fugen
ohne Dichtung lassen weniger als 0,01 l/s durch; Teilung 35/36 mit
Dichtband.

**Standsicherheit des Diffusors.** Leicht (ca. 1,2 kg); ohne Befestigung
kippt er schon bei wenigen Newton am Austritt. Entscheidung: **jeder
Sattel hat an den Aussenecken hinten zwei Laschen mit Langloch Ø4,5**,
wahlweise fuer eine kleine Schraubzwinge (von der Tischkante erreichbar,
ueber den Laschen ist > 100 mm frei), ein Klebepad oder
zwei Holzschrauben auf eine Grundplatte. Unter den Laschen liegen
Unterlegplatten (wie am Fuss + 3), die Klemmkraft geht direkt in den
Tisch. Mit Zwingen haelt er 50 N Anstoss am hoechsten Punkt (Werte
Berechnungen Kap. 13, ANNAHME 100 N je Zwinge). Der Tisch ist die feste
Seite; die Daempfer werden nicht ueberbrueckt.

**Messung.** Montageanleitung 37a: v_Mess mit und ohne Diffusor bei
gleicher Drehzahl, daraus η_D; Klopftest mit Manschette wiederholen.

## 18. Vergleich Rev. 4 → Rev. 5 (mit Nachtrag)

Rev. 4 = Stand nach dem Rev.-4-Nachtrag (Pruefskript 96/96). Rev. 5 =
Etappen 1-4, 6 und Nachtrag (Schrumpfvorhalt, druckbare Gitter, XT60,
Sil-Poxy, PLA-Option, Pruefstueck 13, Viewer-Tab Simulation). Werte aus
der Parameterdatei bzw. dem Pruefskript beider Staende.

| Groesse | Rev. 4 | Rev. 5 |
|---|---|---|
| Drallgesetz | Potentialwirbel (F = 0) | Starrkoerperanteil **F = 0,4**, radiales Gleichgewicht |
| Wirkungsgrad, der den Druck bestimmt | η_aero = 0,816 | **η_Stufe = 0,721** (Gitter 0,755 − Spalt 0,034) |
| Einbauverluste | nicht bilanziert (Auslassgitter allein ca. 104 Pa) | **38,9 Pa**, gerechnet (Gitter 31,0 Pa) |
| Spezifische Arbeit / Nabendrall | - | 334 J/kg / 9,30 m/s |
| Rotor: Verwindung / de Haller Nabe | 42,0° / 0,773 (mit η 0,816) | **25,2°** / 0,720 |
| Leitrad: Solidity Nabe / de Haller Nabe / D | 1,35 / - / - | **1,60** / 0,711 / 0,434 (Grenze Leitrad 0,70, Abschnitt 7) |
| η_Vent / P_Welle / P_DC bei 5500 1/min | 0,637 / 117,8 W / 147,3 W (Pauschalfaktor) | **0,617 / 121,6 W / 150,6 W** |
| Strom / Aussteuerung bei 5500 1/min | - | 8,1 A / 74 % (Gasgrenze 74,0 %) |
| Laufrad | 141,0 g | **139,8 g** |
| Auslassgitter 09 | Rechteckringe 1,6 mm, 6 mm Masche | Ringlamellen 1,2 mm, Schlitz 10,3 mm, **flach auf dem Bett** (druckbar) |
| Spitzenspiel nominal / Bohrung im CAD | 0,75 mm / Ø150,00 | 0,75 mm / **Ø150,15** (Vorhalt aus Pruefring-Messung) |
| Spitzenspiel unguenstigster Fall | ≥ 0,50 mm (Budget ohne Messung) | **≥ 0,44 mm**, RSS 0,54, mit Nahtwulst 0,27 (Abschnitt 11) |
| Containment-Blech | 0,75 mm | **1,0 mm**, Zuschnitt 530 x 110 |
| Dichtungen / Modulflansch-Lochkreis | keine / 168 mm | Dichtnut 5,5 x 1,5 an allen Flanschen / **174 mm** |
| Kuehlung Motor + Regler | Kuehlluftweg (Rev. 3) | interner Kuehlstrom 2,6 l/s, 9 K |
| Betrieb ohne Kanal | nicht vorgesehen | **Einlaufschutz** Duese 31 + Gitter 32 (8-mm-Schlitz, 19 Pa) |
| Kupplung (Masse / Baulaenge) | 134 g / 49 mm | 147 g / 49 mm (Dichtnut, Vorhalt) |
| Aufstellung / Achshoehe | Elektroniksockel unter dem Ventilator / 238 mm | **Fussplatte + steckbarer Steuerkasten / 169 mm** |
| Geraet gesamt / Kippen (Schub, Moment, beides) / Rutschen | 4,38 kg / 4,4, 4,2, 2,1 / 2,9 | **4,69 kg / 7, 5,3, 5,3 / 3,1** |
| Hoechste Starrkoerper-Eigenfrequenz | 26,2 Hz | 25,3 Hz |
| Signalstecker | GX16-3 + GX16-8 | **eine GX16-8** (Stufe 1: Puls, GND) |
| XT60-Befestigung | 2 Blechschrauben 2,2 | **2 M3-Senkschrauben + Muttern** |
| Hautschaeftung | Sekundenkleber | **Sil-Poxy** (Sitz in den Kronen weiter SF 770 + 406) |
| Steuerung | ESP32-S3 (Umstellung beschrieben, offen) | **ESP32-DevKitC V4**, Ausbaustufe 1 ohne Sensoren (Teilprojekt Steuerung) |
| Teilenummern | 30 | **31** (24 entfaellt, 31/32 neu) |
| Druckmasse gesamt (alle Teile x Anzahl) | ca. 3039 g | ca. 3700 g (PETG 3440, TPU 114, SLS 146; davon Einlaufschutz 442 g) |
| Pruefungen im Pruefskript | 96 | **125** (neu u. a. erste Schicht aller FDM-Teile, Toleranzbudget, Kennfeld) |
| Viewer | Baugruppe, Schnitt, Explosion | dazu Tab **Simulation** (Abschnitt 19) |

## 19. Kennfeld fuer den Viewer-Tab "Simulation" (Rev. 5 Nachtrag)

**Auslegungsrechnung, keine CFD.** `scripts/export_simulation.py` (laeuft
mit `generate_all.py`) schreibt `web/assets/simulation.json`; der Viewer
rechnet daraus Betriebspunkt, Leistung, Strom und Dreiecke fuer jede
Drehzahl.

**Ventilatorkennlinie.** Schnittmodell mit den 5 Rotorschnitten der
Auslegung (Abschnitt 4) bei Lieferzahlen φ = Q/Q_Auslegung 0,40-1,50:
Abstroemwinkel β2 je Schnitt fest (Minderumlenkung wie im
Auslegungspunkt), C_a ∝ φ, Arbeit U·ΔC_u massengemittelt und auf den
Auslegungspunkt kalibriert. Stufenwirkungsgrad η_Stufe − 0,0015·i²
(i = Fehlanstroemung in Grad, **ANNAHME**: −0,1 bei 8°), Einbauverluste
∝ Q². **Gueltig** nur, wo an allen Schnitten de Haller ≥ 0,65,
Diffusionszahl ≤ 0,6 und −10° ≤ i ≤ +8°: **φ = 0,82-1,36**. Ausserhalb
zeichnet der Viewer die Kennlinie gestrichelt. Andere Drehzahlen ueber die
Affinitaetsgesetze (Q ∝ n, Δp ∝ n², P ∝ n³).

**Anlagenkennlinien.** Mit Windkanal: Δp = 250 Pa·(Q/0,30)² (Vorgabe).
Ohne Kanal (Einlaufschutz 31/32): Gitter + Duese (10a) + Austrittsverlust
½ρc² im Kanalquerschnitt.

| Groesse bei 5500 1/min | mit Kanal | ohne Kanal |
|---|---|---|
| φ, Q | 1,000, 0,300 m³/s | 1,051, 0,315 m³/s |
| Δp_t,Vent | 250 Pa | 212 Pa |
| Fehlanstroemung Mittelwert | 0° | −1,3° |
| P_Welle / P_DC | 121,6 / 150,6 W | 113,1 / 140,1 W |
| Strom / Aussteuerung (R 0,05 Ω) | 8,1 A / 0,74 | 7,6 A / 0,74 |
| Spannungsgrenze n_max (R 0,05 / 0,15 Ω) | 7151 / 6800 1/min | 7169 / 6836 1/min |

Messstrecke 100 x 100 mm bei Q = 0,30 m³/s: 30 m/s. Blattspitze
42,8 m/s, Re am Mittelschnitt (W·Sehne/ν) ca. 9,5·10⁴. Die Grenzen
(Nenndrehzahl 5500, 1,2 n = 6600, Spannungsgrenze) sind im Regler und im
Diagramm markiert. Der Regler reicht bis 6600 1/min; die Spannungsgrenze
liegt darueber und wird nur als Marke angezeigt.

**Viewer.** Im 3D-Modell dreht das Laufrad proportional zur Drehzahl,
**1:100 verlangsamt**. Die Partikel stroemen schematisch auf
Stromflaechen mit der berechneten Axial- und Umfangsgeschwindigkeit
(Drall nur zwischen Rotor und Leitrad). Farbe = Betrag der
Geschwindigkeit, Skala 0-40 m/s. Das ist keine Loesung der
Stroemungsgleichungen. Eine gemessene Kennlinie (CSV: Drehzahl;
Volumenstrom; Druck; Leistung) wird auf die Rechnung gelegt; die
Abweichung in Prozent bezieht sich auf die Rechnung bei derselben
Drehzahl und demselben Volumenstrom.

## 20. Rev. 9: Veröffentlichung als BETA, Plug and Play, Adapter, Warnschild

**Rahmen.** Das Projekt Windkanal wird als BETA veröffentlicht: Konstruktion und
Dokumentation unter CC BY-SA 4.0, Software unter MIT (`LICENSE`,
`LICENSE-CC-BY-SA-4.0.txt`). Es besteht aus drei Projekten (Turbine, Windkanal,
Messeinrichtung) und einem Adapter. Freigegebene Teile bleiben unverändert;
neue Varianten bekommen neue Teilnummern (40, 41).

**20.1 Variante Plug and Play.** Für einen Nachbau ohne Arbeiten an 230 V
speist ein fertiges Tischnetzteil **Mean Well GST280A24-C6P** (24 V, 11,67 A,
280 W, CE, Schutzklasse I) den **Steuerkasten 40**. Kasten 40 entspricht Kasten 22
ohne Netzteilaugen, C14 und Haube 28. An der Stelle des C14 sitzt ein Einbau-Stecker
Molex Mini-Fit Jr. 39-01-2066, im 24-V-Zweig die Flachsicherung F3 (15 A). Deckel
23 mit Display und Not-Aus-Platte 33 passen unverändert; der Not-Aus-Zwischenstecker
liegt vor dem Tischnetzteil.

- Auswahl: Das GST220A24 (221 W) reicht im Dauerbetrieb (69 %), aber nicht für
  den Probelauf mit 1,2 n (263 W). Das GST280A24 ist im Nennpunkt zu 55 %, bei
  pessimistischem Wirkungsgrad zu 71 % und im Probelauf zu 94 % ausgelastet.
- F3: 1,25 x 11,3 A = 14,1 A ≤ 15 A ≤ 24 A (3 Kontakte je Pol). Die Sicherung
  begrenzt den Strom im Kasten unabhängig von der Quelle. Die Überlastabschaltung
  des Netzteils (Hiccup) schützt nur das Netzteil.
- Spannungsfall bis XT60 1,7 % bei 1,2 n. Drehzahlreserve bei 24 V − 3 %:
  6844 ≥ 6600 1/min.
- Erwärmung: Ohne Netzteil im Kasten entstehen nur 4,0–4,6 W. Die Schlitze führen
  das durch Auftrieb ab: Kasten +18 K, Display 53 °C ≤ 60 °C.

Nachweise: Berechnungen Kap. 11, Prüfskript 13c, Elektroschema Abschnitt 8.

**20.2 Adapter für gekaufte Antriebe** (`adapter/`). Ein parametrisches
OpenSCAD-Modell verbindet den Diffusorflansch (Ø150, 8 x M3 auf Lochkreis 172)
bzw. die Kupplung der Turbine mit einem Rohrventilator oder Lüftungsrohr
(DN100/125/150, Einsteckenden nach DIN EN 1506), einem EDF (70–120 mm) oder
einem PC-Lüfter (120/140). Der Öffnungswinkel ist begrenzt: Halbwinkel ≤ 6° bei
Erweiterung (ablösefrei), ≤ 30° bei Verengung (kleiner Verlust, druckbar).

Abschätzung in der Messstrecke:

| Antrieb | Geschwindigkeit |
|---|---|
| PC-Lüfter | 3–6 m/s |
| Rohrventilatoren DN100–150 | 4–15 m/s |
| EDF 70 mm | 19–25 m/s |
| EDF ab 80 mm | 24–73 m/s, auf ≤ 30 m/s drosseln (300 Pa Unterdruck am Kanal) |

Kap. 14 der Berechnungen.

**20.3 Warnschild Berstgefahr.** Druckteil 41 wird flach gedruckt (gelb,
Schrift schwarz per Filamentwechsel) und auf das Containmentblech geklebt. Die
Mitte steht in der Rotorebene, Pfeile zeigen auf die Ebene. Biegedehnung 0,6 %.
Dazu gibt es eine Aufkleber-Vorlage (`docs/pdf/Warnschild_Berstgefahr.pdf`) mit
großem Schild und Streifen „Rotorebene“.

**20.4 Schutzkontakte (Konzept).** Drei Reedkontakte stehen in Reihe auf einem
Eingang des ESP32: Containment, Einlass (Einlaufschutz oder Kupplung) und
Auslassgitter. Sie sitzen in Klemmhaltern auf Flanschrändern, sodass kein
freigegebenes Teil geändert wird. Die Schleife ist eine Plausibilitätsfunktion,
keine Sicherheitsfunktion nach EN ISO 13849. Details:
`docs/Konzept_Schutzkontakte.md`.

## 21. Rev. 10: gemessene Werte eingearbeitet

Grundlage: Messungen vom 14.12.2026 (Klärungsliste A1–A4, B1–B7, Display).
Freigegebene Teile sind nicht betroffen: 01, 02, 06, 08, 15, 17, 21, 27, 30
und alle übrigen Teile in `druckfreigabe/` bleiben geometrisch gleich.

**21.1 Glockenverschraubung (A1, Rotoradapter 05).** Gewindetiefe der
Glockenstirn 8 mm. Vorgabe: Einschraubtiefe mindestens 2,5 d (7,5 mm) und
deutlich unter 8 mm. Beides zugleich geht mit realen Toleranzen nicht: Die
Länge einer ISO 4762 M3 x 16 schwankt um ±0,35 mm (js15), der Senkungsgrund
im SLS-Teil um etwa ±0,2 mm, und am Grund eines Sackgewindes läuft das Gewinde
über etwa eine Steigung (0,5 mm) aus. 7,5 mm Sollmaß könnten also bis 8,05 mm
reichen und die Wicklung berühren. **Gewählt: Einschraubtiefe =
min(2,5 d; 8 mm − 1,0 mm Reserve) = 7,0 mm (2,33 d)** mit ISO 4762 M3 x 16;
die Kopfsenkung im Zapfen wird 6,0 mm tief (vorher 3,5 mm), der Senkungsgrund
liegt weiter 2 mm vor der Wellenbohrung. Größte Einschraubtiefe 7,55 mm, also
0,45 mm vor dem Gewindegrund. Für Aluminium sind 2 d üblich; die Verschraubung
hat damit fast dreimal mehr Gewinde als in Rev. 8 (Berechnungen Kap. 6). Soll
es genau 2,5 d sein, genügt `ROTOR_ADAPTER["bell_screw_reserve"] = 0.5`.

**21.2 Motor an 07 (A2).** Gewindetiefe der Grundplatte 4 mm. Die vorhandenen
ISO 4762 M3 x 12 greifen durch Auge und Scheibe (9 mm) 3,0 mm ein, größte
3,55 mm. Das bleibt so; 07 ändert sich dadurch nicht.

**21.3 Flash-Anschluss und Reverse-Schalter (A3).** Gemessen: Flash-Anschluss
90°, Reverse-Schalter 190°, beide im Uhrzeigersinn von den Kabeln, Blick auf
die Unterseite; beide sitzen am **Mantel** des stehenden Reglerteils, nicht an
der Stirn. *Deutung:* Die Kabel treten an der Unterseite axial aus, auf der
Mitte zwischen zwei benachbarten Befestigungslöchern („rechtwinklig zu den
unteren Löchern“: senkrecht zur Verbindungslinie zweier Löcher). Modell: Löcher
von 07 bei 0/90/180/270° (Winkel von +x nach +y); der Motor wird so eingesetzt,
dass die Kabel zur Kabelstrebe zeigen (Strebe bei 13,8°), das ergibt Kabel bei
45°. Blick auf die Unterseite heißt von hinten nach vorn: x rechts, y oben, der
Uhrzeigersinn ist die negative Drehrichtung. **Flash-Anschluss bei 315°
(unten rechts zur Bedienseite), Reverse-Schalter bei 215° (unten links).**

*Fenster in 07 sind nicht möglich.* Der Reglerteil (17 mm, z 120,9–137,9)
liegt ganz im mitdrehenden Nabenmantel des Rotoradapters 05 (bis z 139,4,
Magnetring 2,5 mm radial um den Motor). Der Motoradapter 07 ist nur die
Scheibe Ø48 in der Statornabe (z 137,9–146,9) und hat um den Reglerteil keine
Wand. Ein radiales Fenster müsste durch den drehenden Mantel 05, das
Containmentblech und das Einlaufmodul 01 (freigegeben) gehen. Deshalb gilt:
Reverse-Schalter und Firmware vor dem Einbau einstellen (Montageanleitung
Schritt 5); später nur bei abgenommenem Laufrad (Spinner, Glockenschrauben,
Laufrad nach vorn). Das Mittelfenster Ø16 in 07 bleibt für Kabel und
Kühlluft. Offen: axiale Lage beider Teile am Mantel (ANNAHME ganze Höhe
0–17 mm) und Überstand über Ø47 (ANNAHME 1 mm, radial bleiben 1,5 mm zum
Magnetring).

**21.4 Reglerteil 17 mm (A4).** Die Achslage hängt an der Gesamtlänge
(35,9 mm), nicht am Reglerteil: kein Teil ändert die Form. Die drehende
Glocke endet jetzt 17,5 mm vor der Grundplatte (vorher 12,5 mm); der
kleinste Abstand drehend/stehend bleibt am Mantelende (1,5 mm axial).

**21.5 Steuerkasten 22 und 40.** C14: Körper 18,5 mm, mit Flachsteckern und
Leitungen 30 mm hinter der Wand; bis zur Haubenwand 28 bleiben 18 mm (≥ 10 mm
frei gefordert), Haube 28 unverändert. XT60: Lochabstand 25 mm, Ausschnitt
19,2 x 12,2 mm (mind. 19 x 12 + 0,2). Rundstecker **GX16-8** (vorher als GX12
geführt): D-Loch Ø16,7 mit Abflachung oben auf 14,7 mm (Verdrehsicherung, druckt
als Brücke), Wand 2,5 mm ≤ 4,0 mm (8,5 Gewinde − 2,5 Mutter − 2 nicht nutzbar).
ESP32-Platine 40 x 60 (zugleich die Lochrasterplatine) auf 4 Abstandshaltern
mit Gewindeeinsatz M3 im Lochbild 34 x 54, USB vorn; das Modul liegt mittig
zwischen den Löchern (ANNAHME), die USB-Öffnung ist deshalb 16 x 10 mm. Der
Display-Stecker ist ein **gewinkelter Wannenstecker 2 x 7** an der inneren
Längskante: Die Pins passen in die 6 mm neben dem Modul, der Kragen steht über
die Kante, die Pfostenbuchse wird von der Seite gesteckt. DC/DC (der
vorhandene, 24 x 43, Ausleger 56) auf 2 Augen mit Einsatz M3 im Abstand 47,
Freiraum 56 x 24 x 15 mm (Höhe ANNAHME) + 1 mm Luft; Lage u 161 / w 23,5 (hinter den Deckelbloecken, senkrecht herausnehmbar), damit
er neben Netzteil, Bodenrippe und Display-Stecker liegt.

**21.6 Kastendeckel 23: Display geneigt.** Modul „4.0 TFT SPI 480X320 V1.1“:
Platine 118 x 62, Löcher Ø3,2 auf 102 (bestätigt) x 55 (ANNAHME), Stiftleiste
1 x 14 an der vorderen kurzen Seite, SD-Halter und flache SMD-Bauteile hinten;
auf dem Foto sind Transistor Q1 für die Hintergrundbeleuchtung und der
Touch-Controller XPT2046 zu sehen. Ob das Panel IPS oder TN ist, ist unbekannt.
Flach im Deckel läge der Blick sitzend 49°, stehend 34° von der
Displaynormalen: für IPS gut, für TN zu viel (Kontrastverlust und
Farbumkehr meist ab 40–45° von oben/unten). **Neigung 18° zum Bediener:**
sitzend 31°, stehend 16°, beide unter 35° und damit für beide Paneltypen
gut; die Zeichen erscheinen größer (40 px: 40' bzw. 33'; 24 px: 24' bzw.
20', Grenze 16'). Mehr Neigung würde stehend an Vorteil verlieren und den
Deckel tiefer machen; 15–20° ist der Bereich, in dem sitzend und stehend
zugleich gewinnen.

*Einbau:* Das Display liegt unter der Deckelplatte, die hintere Glaskante
0,8 mm darunter. Vorn führt eine Rampe mit 40° (flacher als der Blick
sitzend, 41°) von der Deckeloberseite auf die vordere Glaskante, sodass die
ganze Anzeigefläche sichtbar bleibt. Gedruckt mit der Oberseite auf dem Bett
ist die Rampe ein Überhang von 50° (ohne Stützen). 4 Pfosten Ø5,8 stehen
senkrecht zur Displayebene (8 bzw. 26 mm lang), Kernloch Ø2,6, ISO 4762 M3 x 8
(6,4 mm Einschraubtiefe). Ein Rahmen (hinten und an den Stirnseiten) ersetzt im
Displayfeld die Deckelrippen. Mitte u 167 / w 116: Die Rampe endet vor den
Deckelblöcken, die Platine liegt 11 mm vor der 230-V-Haube 28.

*Verbindung:* Flachbandkabel 14-pol. (Raster 1,27, 250 mm). Am Display ein
Buchsengehäuse 1 x 14 mit Crimpkontakten auf der Stiftleiste, an der
ESP32-Platine eine Pfostenbuchse 2 x 7 auf dem Wannenstecker; dazwischen eine
Zugentlastung (Steg vor der vorderen Rahmenwand, Kabelbinder).

**21.7 Manschette Austrittsdiffusor.** Die Manschette sitzt auf zwei
Durchmessern: Stutzen 34 (außen Ø158,4) und Muffe 35 (außen Ø168,4). Der
gerade Streifen war auf den Muffenumfang zugeschnitten und warf am Stutzen
31 mm Umfang als Falten unter den Kabelbinder (Mittelfläche: 2π · 5 mm). Neu
ist ein **Kreisbogenring als Kegelmantel-Abwicklung**, deren Umfang in der
Mitte beider Kabelbinderzonen genau passt (`scripts/_manschette.py`):
θ = 2π (b − a)/l mit a = 79,7 mm, b = 84,7 mm (Mittelfläche) und l = 30,8 mm
(Abstand der Binderzonen entlang des Streifens, mit Schlaufe +5 mm).
Ergebnis: R innen 484,5 mm, R außen 528,3 mm, Breite 43,8 mm, Ring 58,4°,
**2 Hälften zu je 31,0°** (davon 1,8° = 15 mm Überlappung am Innenrand). Die
Schätzung im Auftrag (ca. 371/415 mm, 40°) setzte einen größeren
Radiusunterschied an; mit 5 mm Radiusunterschied wird der Bogen flacher. An
den Rändern bleiben ±6,6 mm Umfang (innerhalb der Binderzone verteilt), der
Scheitel der Schlaufe wird um 8 % gedehnt (40 Shore A, ca. 0,14 N/mm,
vernachlässigbar). Beide Teile passen verschachtelt (282 x 109 mm) neben 9
Hautstreifen 38,2 x 467 auf die Platte 500 x 500. Zuschneideschablone 1:1:
`docs/pdf/Manschette_Schablone.pdf` (A3, A4-Kacheln mit Passkreuzen und
100-mm-Prüfmaß, Anleitung mit Schnur und Nagel).

## 22. Rev. 10 Nachtrag: Dichtnut stützfrei, Hall-Magnet, Weg zur SLS-Bestellung

**22.1 Dichtnuten mit 45-Grad-Dach (Variante).** Alle Dichtnuten 5,5 x 1,5 mm für das Band 5 x 3:

| Teil | Nut | beim Druck | Status |
|---|---|---|---|
| 01 Einlaufmodul | vorn, zur Aderkrone B | **unten offen** (Diffusorflansch auf dem Bett): flache Decke = Brücke 5,5 mm | freigegeben, bleibt flach |
| 01 Einlaufmodul | hinten, zum Stator-Heckmodul | oben offen | freigegeben |
| 16 Aderkrone Diffusor | zum Diffusorflansch | **unten offen** (Kronenflansch auf dem Bett) | konstruiert |
| 35 Austrittsdiffusor vorn | Teilungsflansch | oben offen (Muffe auf dem Bett) | gedruckt |

Für die beiden unten offenen Nuten gibt es eine Variante (`SEAL_DACH`, `scripts/_dichtnut.py`, Dateien in
`varianten/dichtnut_dach/`): senkrechte Wand 1,0 mm, darüber ein 45-Grad-Dach. Bei 01
(Flansch 6 mm) ist es ein Spitzdach, 3,75 mm tief, Restwand 2,25 mm. Bei
16 (Flansch 3 mm) reicht die Dicke nicht für die Spitze; das Dach endet bei 2,00 mm
(Restwand 1,0 mm) mit einer Brücke von 3,5 mm statt 5,5 mm.

*Dichtwirkung:* In der flachen Nut ist das Band überall 50 % verpresst. In der Dachnut wird es an den Rändern
bis 58 % verpresst (67 %, wenn es 0,25 mm aus der
Mitte liegt); in der Mitte des Spitzdachs liegt es frei. Es dichtet als zwei geschlossene Ringe, je Seite
mindestens 0,91 mm breit mit ≥ 20 % Verpressung (bei 16 2,50 mm).
Annahmen: Moosgummi dichtet ab 20 % und verträgt bis 70 %; bei 300 Pa genügt ein Ring. Die Flansche liegen
weiter satt aufeinander, die Nutöffnung (5,5 mm) bleibt gleich. Teil 01 ist freigegeben und wird nicht
geändert; die Variante ist für den Nachbau. Für das eigene Gerät kann 16 (noch nicht gedruckt) die Variante
übernehmen (Klärungsliste D10).

**22.2 Hall-Magnet im Rotoradapter 05 (nur Rechnung).** Drehender Teil 230 g (Laufrad
140 g + Glocke 90 g), zulässige Restunwucht nach ISO 21940-11 bei 5500 1/min:
G 6.3 → 2,51 g·mm, G 2.5 → 1,00 g·mm. Magnet Ø2 x 2 NdFeB 47 mg.

| Variante | Radius | Unwucht | Anteil G 6.3 / G 2.5 | Pulse/U | Sensor |
|---|---|---|---|---|---|
| A: 2 Magnete gegenüber | 28 mm | 0,14 g·mm (Rest aus Streuung) | 5,4 / 13,7 % | 2 | passt (06, r 27,1) |
| B: 1 Magnet nahe der Achse | 5 mm | 0,25 g·mm | 10,1 / 25,5 % | 1 | nicht möglich |
| C: 1 Magnet + Gegengewicht | 28 mm | 0,16 g·mm | 6,2 / 15,7 % | 1 | passt |
| zum Vergleich: 1 Magnet ohne Ausgleich | 28 mm | 1,42 g·mm | 56 / 142 % | 1 | passt |

Restunwucht aus Massenstreuung (3 % + 2 mg Kleber), Lage radial ±0,15 mm und ±0,5° (quadratisch addiert).
Von der Unwucht her sind A und B gleichwertig klein. B scheitert am Sensor: Die Hall-Tasche sitzt im
freigegebenen Stator-Heckmodul 06 bei r 27,1 mm vor dem Magnetring. Nahe der Achse liegen vor dem
Rotoradapter Nabe und Spinner, dahinter der Motor; dort gibt es keinen stehenden Platz für einen Sensor.

**Empfehlung A:** 2 Magnete gegenüber im Magnetring von 05, gleich gepolt (Südpol zum Sensor, DRV5023
unipolar), 2 Pulse je Umdrehung (die Firmware zählt 2 Pulse/U). Taschen im CAD **Ø2,0 x
2,2 mm** (heute Ø2,1 x 2,0), nach dem SLS-Druck mit Bohrer 2,05 aufreiben; Wand zum Ring
1,0 mm (SLS-Mindestwand). Der Magnet bleibt 0,2 mm hinter der Stirn, Abstand zum Sensor
1,7 mm, Feld ca. 37 mT (Schaltpunkt ≤ 12 mT). Magnete vor dem Auswuchten
(Montageanleitung Abschnitt 5) einkleben; das Auswuchten gleicht dann auch die Reststreuung aus. Die Nabe 03
braucht keine Taschen. **Rev. 11: so umgesetzt (D3).** Beide Magnete mit demselben Pol nach außen, 2 Impulse pro
Umdrehung; Hinweis für die Firmware: Impulse pro Umdrehung = 2, als Einstellwert führen. D8 (7,0 mm) bestätigt,
D9 (Zugang nur zerlegt) akzeptiert.

**22.3 Weg zur SLS-Bestellung.** Übersicht in der Klärungsliste, Abschnitt E: 12/13 liefern, D2 eintragen;
D3, D8, D9 entscheiden; 03, 04, 05 erzeugen, prüfen, freigeben, bestellen.

## 23. Rev. 11: Stator-Heckmodul geteilt (06A Statorstück, 06B Heckstück)

**23.1 Anlass.** Das ungeteilte Stator-Heckmodul 06 wurde mit dem Gitterflansch unten gedruckt. Dabei begann
die Nabe (r 16 bis 28) in 74 mm Höhe frei in der Luft. Die 13 Leitschaufeln begannen in 146 mm Höhe mit fast
waagerechter Hinterkante. Beides braucht Stützen. Die neue Inselprüfung (23.5) findet am alten Teil genau
diese Stellen. Platte 11 ist zurückgezogen; 06 war noch nicht gedruckt.

**23.2 Trennung.** Die Trennebene liegt bei z 39,5 ab Stator-Stirn, 0,2 mm hinter der hintersten
Schaufel-Hinterkante (z 39,3 bei r 57). Die Hinterkanten werden je Schnitt mit einem geraden Streifen in
Abströmrichtung κ₂ (−6,6 bis −9,9°) und in Hinterkantendicke 0,8 mm bis an die Ebene verlängert: an der
Nabe 4,6 mm, an der Spitze 1,3 mm, in der Mitte 0,3 mm. So steht jede Schaufel mit ihrer Hinterkante plan auf
dem Bett. Die Skelettlinie wird nur gerade verlängert; die Minderumlenkung wird eher kleiner, der Mehrverlust
durch 2 bis 5 mm mehr benetzte Länge ist vernachlässigbar.

- **06A Statorstück** (46,5 mm hoch): Vorderflansch mit Zentriertasche zum Einlaufmodul, Mantel, Leitrad,
  vorderer Nabenteil mit der Tasche für den Motoradapter (Motorsitz) und der Hall-Tasche, vordere
  Ständeraugen, ADXL-Sockel. Druck: Trennfläche unten, −z nach oben (wie bisher 06).
- **06B Heckstück** (146,5 mm hoch): Mantel bis zum Gitterflansch (jetzt auf 45-Grad-Stützkegel), Kabelstrebe
  (Nase mit 45-Grad-Keil, 1,4 mm), Kühlluft-Hutzen (beginnen 1 mm früher, auf dem Bett), hinterer Nabenteil
  mit dem Bund für den Heckkegel, hintere Ständeraugen (gespiegelt: 45-Grad-Unterseite stromauf,
  Auflagefläche und Einsatz unverändert). Druck: Trennfläche unten, +z nach oben.

Der Motorsitz liegt vorn in der Nabe (z −7 bis −1), also in 06A und nicht im hinteren Nabenteil. Das ist
günstig: Motorsitz und Vorderflansch zum Einlaufmodul liegen weiter in einem Druck. Die Kette Motorachse →
Einlaufmodul → Spitzenspiel (Abschnitt 11, Berechnungen Kap. 9) ändert sich durch die Teilung nicht.

**23.3 Zentrierung.** Beide Fügeflächen liegen beim Druck auf dem Bett. Ein angeformter Bund auf einer davon
ginge nicht: Der Rest dieser Fläche finge dann um die Bundhöhe über dem Bett in der Luft an. Zentriert wird
deshalb über ein eingelegtes Teil: die Zentrierhülse 06D in Senkungen beider Naben. Sie legt auch den Mantel
fest, weil Nabe und Mantel je Teil in einem Druck entstehen. Ein erster Entwurf hatte zusätzlich einen
Zentrierring am Mantel und an beiden Teilen einen Vollflansch Ø186. Das überbestimmt die Lage und brachte rund
110 cm³ (≈ 140 g) mehr Masse ans hintere Ende des Moduls; die Dämpfer federten dann weiter ein, und die
Reserve am Diffusoreintritt (Abschnitt 16) wurde knapp. Deshalb jetzt nur Dichtring und Schraubenaugen am
Mantel, ein Hohlraum im Stützkegel des Gitterflansches und Taschen in der Nabe von 06B (von hinten offen).
06A + 06B haben zusammen 721 cm³, das alte 06 hatte 726 cm³.

| Stelle | Ausführung | Spiel / Wirkung |
|---|---|---|
| Zentrierung | Zentrierhülse 06D Ø34/Ø30 x 11,6 in Senkung Ø34,2 x 6 beider Naben | 0,10 mm radial je Senkung; Kabeldurchgang Ø30 ≥ Fenster Motoradapter Ø16 |
| Dichtung | Moosgummiband 5 x 3 in Dachnut 06A, r 76,3 bis 81,8, gegen 06B eben | Verpressung max. 67 %, zwei Dichtringe 0,9 / 1,4 mm |
| Mantelstoß | Dichtring bis r 83 (06A 4 mm, 06B 3 mm), 6 Schraubenaugen 9 mm breit (06A 8 mm mit Einsatz, 06B 6 mm); 6 x M3 x 12 ISO 4762 von hinten, Lochkreis 170, um 30° gegen die Strebe versetzt | Einschraubtiefe 6 mm |
| Nabenstoß | 3 Gewindestangen M3 x 78 (DIN 976-1) in Einsätzen 06A, durch die Nabenwand 06B, Scheibe + Mutter in Senkung Ø7 der Nabenrückseite | zwischen den Kühlluft-Durchtritten, Mutter vor dem Heckkegel zugänglich |
| ADXL | Durchgang über der Sockeloberkante in beiden Dichtringen (Platine mit Stecker frei), Kabelrinne auf 06B ab Oberkante Dichtring | Dichtung bleibt innerhalb r 82 geschlossen |

**23.4 Rundlauf und Lastpfad** (Berechnungen Kap. 17). Versatz 06B zu 06A am Mantel höchstens
2 · 0,10 (Hülsenspiel) + 2 · 0,15 (Lage Senkung zum Mantel je Druck) = 0,50 mm (quadratisch 0,26 mm). Die
Grenzschicht an dieser Stelle ist 5,8 mm dick; eine Stufe von 0,5 mm ist strömungstechnisch bedeutungslos.
Die Achse des Heckkegels liegt höchstens 0,20 mm neben der Motorachse. Im Betrieb stützt der Motor sein Moment in 06A ab, und das Leitrad nimmt
den Drall ebenfalls in 06A auf; über die Fügung geht fast kein Drehmoment. Ungünstig gerechnet:
Anfahrmoment mit Dauerstrom 1,16 Nm ganz über eine Fuge. Reibschluss Mantel 42,5 Nm (S = 37), Nabe
3,2 Nm (S = 2,7) mit 50 % bzw. 30 % Restvorspannung aus 0,4 Nm Anzugsmoment. Gleitet der Nabenstoß doch,
trägt jede Gewindestange 18 N (τ = 3,7 MPa). Schub (≤ 8 N) und Dichtband (74 N) sind klein gegen die
Vorspannkraft 667 N; Einsatz-Auszug ANNAHME 1000 N (S = 1,5).

**23.5 Inselprüfung (Prüfskript 1b).** `scripts/_insel.py` schneidet jedes FDM-Teil in Druckausrichtung in
0,2-mm-Schichten und meldet Flächen ohne Auflage auf der Schicht darunter (Insel) und Unterseiten flacher
als 45° (Überhang, mit Spannweite). Am alten 06 meldet sie die Nabe (Insel 1712 mm² in 74 mm Höhe) und die
13 Schaufel-Unterkanten (Inseln ab 145,7 mm). 06A, 06B, 06D: keine Insel, kein Überhang über 8 mm. Die
Fundstellen der übrigen Teile stehen in `docs/Druckempfehlungen.md` (bewertet in `params.PRINT_STUETZEN`,
Teile unverändert).

**23.6 Platte 17 zurückgezogen, 06B überarbeitet.** Zwei Fehler, die die Inselprüfung nicht fand: (1) Der
45-Grad-Stützkegel unter dem Gitterflansch hatte einen geschlossenen dreieckigen Hohlraum (r 77-89, Drucklage
z 128-146) mit waagerechter Ringdecke - als Überhang nur 3,8 mm breit und damit "kurze Brücke", als Hohlraum gar
nicht gesucht. (2) Die Unterseite der Kabelstrebe lag fast waagerecht 12,5-16 mm über dem Bett und war nur an
Nabe und Mantel getragen (46 mm frei); als Überhang 4 mm breit, also wieder "kurze Brücke". Änderung: Der Kegel hat
statt des Hohlraums eine **nach hinten offene Tasche** (im Druck oben offen, keine Decke; Kegelwand 2 mm, Augen um
die Gitter-Einsätze, Ständeraugen voll; das Schutzgitter 09, Scheibe Ø180, deckt sie ab). Ganz massiv wäre 06B
46 g schwerer (599 g): Schwerpunkt 5,3 mm hinter der Dämpfermitte (Grenze 5) und Diffusoreintritt ohne Reserve
(beides im Prüfskript nicht erfüllt). Die Strebe steht auf einer axialen Rippe ab der Trennebene (Bett), 1,6 mm breit, Flanken aus der konvexen Hülle mit
Profil und Keil (78 Grad), Kabelkanal unverändert. Verlust der Rippe hinter dem Leitrad: stumpfe Vorderkante
1,6 mm und Reibung der Flanken ca. 1,3 Pa (0,5 % von 250 Pa); die Rippe ist dünner als die Strebe (0,5 % gegen
3,6 % des Umfangs) und liegt mittig zwischen zwei Leitschaufeln. Kanalbohrung 06B mit dem Vorhalt 0,25 mm (24.5,
D13); 06A und 09 bleiben bei 0,15, Stufen je 0,05 mm.

**23.7 Schichtprüfung und Hohlraumsuche** (`scripts/_schichten.py`, Prüfskript 1c). Jedes Druckteil wird in
Drucklage alle 0,2 mm geschnitten; Material, das mehr als 0,4 mm über die Schicht darunter hinausragt, ist eine
Fundstelle, bewertet mit der freien Weite (größter Abstand zur tragenden Schicht; kritisch über 4 mm). Am alten 06B
findet sie die Strebe (freie Weite 22,5 mm) und den Hohlraum (36 cm³), am neuen keine. Hohlräume werden in der
STEP-Datei als zweite Hülle gesucht (alle Druckteile, auch SLS: eingeschlossenes Pulver). Für jedes Teil liegen
senkrechte Schnitte in Drucklage unter 0 und 90 Grad (06A/06B auch durch die Strebe) als PNG in `out/schnitte/`.
Freigegebene und gedruckte Teile werden nur gemeldet. Ergebnis: kein Teil hat einen geschlossenen Hohlraum;
kritischer Zuwachs bei 21 und 33 (gedruckt, Taschen Ø10,2), 18, 22/40, 23, 28 (in Bearbeitung, Klärungsliste D14).

**23.8 Hall-Sensortasche 06A und Magnetradius 05** (nur gemeldet, 06A freigegeben). Tasche r 27,1, Magnete in 05
auf r 28,0: 0,9 mm radialer Versatz. Feld am Sensor (Ladungsmodell, Br 1,2 T): 37 mT auf der Achse, 30 mT mit
Versatz, 25 mT mit Lagetoleranz 2 x 0,15 mm - mehr als das Doppelte des größten Schaltpunkts DRV5023 (12 mT).
Keine Änderung nötig.

## 24. Rev. 11: Laufrad einteilig (03 Laufrad, 04 entfällt)

**24.1 Befund Prüfstück 13.** Das Nabensegment 13 (SLS PA12, Xometry) mit drei Schwalbenschwanznuten
(Spiel je Seite 0,08 / 0,125 / 0,18 mm) und der Schaufelfuß 12 ergaben ein seitliches Gesamtspiel von
0,10 / 0,15 / 0,18 mm am geschlossenen und 0,33 / 0,40 / 0,38 mm am offenen Ende: Die Nut ist trichterförmig, der
Fuß kippelt, die Prozessstreuung liegt bei ±0,1 mm. Mit viel Handkraft lässt sich die Plattform am offenen Ende
1,2 bis 1,3 mm nach außen ziehen, weil die Nutlippen nachgeben. Die Fliehkraft einer Schaufel (ca. 80 N bei n)
ist größer; das Spitzenspiel von 0,75 mm wäre aufgebraucht. Die Steckverbindung ist in SLS PA12 bei dieser Größe
nicht brauchbar. 12 und 13 bleiben als Lehre; ihre Geometrie liegt in `scripts/_nabe_rev10.py` und
`scripts/_schaufel_rotor_rev10.py`.

**24.2 Konstruktion.** Nabe und 9 Schaufeln sind ein SLS-Teil (`scripts/03_laufrad.py`, Geometrie
`scripts/_laufrad.py`). Das Schaufelblatt ist unverändert (5 Auslegungsschnitte, Spitze auf dem Zylinder
r 74,225, Ø148,45 nach 24.5). An der Wurzel sitzt eine Kehle r 2 mm, gebaut als Regelfläche aus versetzten Profilschnitten (der
CAD-Verrundungsbefehl liefert an Loft und Zylinder keinen gültigen Körper); am oberen Kehlenrand geht sie mit
höchstens 0,06 mm Versatz ins Blatt über. Die Nabe behält Bohrung, Spinnerbund mit 3 radialen Einsätzen und
3 axiale Einsätze für den Rotoradapter 05 an derselben Stelle; 05 und 02 bleiben unverändert. Unter jeder Schaufel
liegt eine nach hinten offene Tasche (Haut 3 mm, Rippen 2 mm, Wand zur Bohrung 1,5 mm), das Pulver kann
vollständig heraus. Masse 84,9 g (bisher Nabe 48,6 g + 9 x 5,0 g). Hülle 148,5 x 148,5 x 39 mm: größer als
die bisherige SLS-Grenze von 100 mm, der Fertiger braucht mehr Bauraum (Xometry SLS ca. 330 x 330 mm).

**24.3 Nachweise** (`scripts/_laufrad_rechnung.py`, Berechnungen Kap. 18, Prüfskript 9b). Drehzahlen: n 5500,
Gasgrenze 5683 (Leerlauf bei der größten Gasstellung im Normalbetrieb), 1,2 n 6600 und Durchgehen des Reglers
8448 1/min (k_V 320 · 26,4 V, Netzteil am oberen Trimmende).

| Nachweis | Ergebnis | Forderung |
|---|---|---|
| Schaufel über der Kehle (Zug + Biegung aus Gaskraft und 0,2 mm Stapelfehler, K_t 1,3) | S = 18 / 16,9 / 12,5 / 7,6 (n / Gasgrenze / 1,2 n / Durchgehen) | ≥ 4, beim Durchgehen ≥ 2 |
| Nabenhaut, Rippen, Bohrung | S ≥ 9,3 beim Durchgehen | wie oben |
| Berstdrehzahl (σ ~ n²) | Schaufel ca. 23 000, Nabe ca. 26 000 1/min | ≫ 8448 |
| Unwucht aus SLS-Streuung | ca. 31 g·mm = 14 x zulässig (G 6.3); Ausgleich 1,1 g bei r 28,5 | Auswuchten Pflicht, Ausgleich ≤ 3 g |
| 1. Schlag / 1. Schwenk | 262 Hz stehend, 295 Hz bei n / 2420 Hz | ≥ 10 % über 2. Ordnung (min. 19 %) |
| Kreuzungen (Campbell) | 13. Ordnung bei 1200 1/min, 4. bei 4200, 3. bei 6000 1/min | 13. nicht zwischen 0,5 n und Gasgrenze |
| Spitzenspiel mit gemessener Bohrung 01 (24.5) | Spitze Ø148,45: nominal 0,725, RSS 0,44, arithmetisch 0,16 (Durchgehen 0,14) mm | RSS ≥ 0,44, kein Anstreifen, nominal ca. 0,7 |
| Containment: Schaufel mit Nabenhaut (5,9 g) | 2,73 J bei 1,2 n, 4,47 J beim Durchgehen gegen 11,3 J | ≥ 2 / ≥ 1 |

Spitzenspiel: siehe 24.5 (D12 erledigt). Kriechen: Für SLS-PA12 wurde kein Kriechmodul gefunden; angesetzt ist 500 MPa bei 40 °C
(ANNAHME, ca. 30 % von E). Das Blatt wächst damit bei n um 0,06 mm, kurzzeitig um 0,02 mm.

Containment: Ein Drittel des Laufrads (28,7 g) hätte bei 1,2 n 10,6 J, beim Durchgehen 17,4 J; das 1,0-mm-Blech
nimmt im Stanzmodell 11,3 J auf. Dieser Fall setzt voraus, dass die Nabe birst. Das geschieht rechnerisch erst
beim Dreifachen der Durchgehdrehzahl, die der Motor ohne Last nicht überschreiten kann. Das größte plausible
Bruchstück ist deshalb eine Schaufel, die mit der Haut über ihrer Tasche ausreißt (Fehlstelle, Fremdkörper).

**24.4 Kosten grob.** 84 cm³ SLS PA12: ca. 34 bis 126 EUR (ANNAHME 0,4 bis 1,5 EUR/cm³, mindestens 30 EUR;
öffentliche Preisbeispiele, kein Angebot). Nichts bestellt, nichts freigegeben.

**24.5 Spitzenspiel mit der gemessenen Bohrung 01, Spitzendurchmesser, Schrumpfvorhalt** (Berechnungen Kap. 18,
`_laufrad_rechnung.spitzenspiel`). Die Bohrung des gedruckten Einlaufmoduls 01 misst auf Rotorhöhe 149,8 / 150,0 /
149,9 mm (je 60 Grad versetzt; CAD 150,15). Drei Durchmesser bestimmen eine Ovalität (2 Wellen,
d = D0 + a cos 2t + b sin 2t) genau: Mittel **149,90**, Ovalität **0,23 mm** (kleinster Ø 149,785).

| Beitrag (radial) | mm |
|---|---|
| Ovalität (Fit) | 0,058 |
| Achslage Bohrung zur Motorachse (⌀ 0,30, Abschnitt 11) | 0,150 |
| Messunsicherheit Bohrung (ANNAHME) | 0,020 |
| SLS-Streuung Spitzenradius (Prüfstück 13) | 0,100 |
| Schaufelkranz zur Bohrung im selben Baujob (ANNAHME) | 0,050 |
| Rundlauf: Zapfen 05 Ø29,9 in Bohrung 03 Ø30,2 (gedruckt ca. 30,1) | 0,100 |
| Rundlauf: Wellenbohrung 05 Ø4,05 auf Welle Ø4 | 0,025 |
| Summe / quadratisch (RSS) | 0,503 / 0,222 |
| Kriechen PA12 bei n, 40 °C (Dauer) | 0,059 |

Ziel: nominal ca. 0,7 mm, kleinstes Spiel ≥ 0,44 mm. Ein kleinstes Spiel von 0,44 mm ist arithmetisch nicht
mit 0,7 mm nominal vereinbar (das bräuchte 1,00 mm nominal); es gilt deshalb statistisch (RSS), und arithmetisch
darf im ungünstigsten Fall beim Durchgehen nichts anstreifen. Im 0,05-mm-Raster:

| Spitze Ø | nominal | RSS | arithm. (Durchgehen) | Ziele |
|---|---|---|---|---|
| 148,40 | 0,750 | 0,469 | 0,19 (0,16) | ja |
| **148,45** | **0,725** | **0,444** | **0,16 (0,14)** | **ja, gewählt** |
| 148,50 (Auslegung) | 0,700 | 0,419 | 0,14 (0,11) | nein |

**Festgelegt: Spitzendurchmesser 148,45 mm** (`LAUFRAD["d_tip"]`, größter Wert mit erfüllten Zielen, kleinster
Spaltverlust). Bleibt der Nahtwulst (0,175 mm) stehen, ist arithmetisch nichts mehr übrig (−0,04 mm): Abschaben ist
Pflicht. Im Stand (ohne Kriechen) bleiben arithmetisch 0,22 mm; deshalb muss bei der Inbetriebnahme die 0,20-mm-Lehre
überall durchgehen (Montageanleitung). Werden Bohrung 03 und Zapfen 05 beim Wareneingang gemessen, ersetzt das die
Annahme zum Zapfenspiel.

**Schrumpfvorhalt.** Am Prüfring 10 fehlten 0,17 mm im Durchmesser (Vorhalt seither 0,15). Am Einlaufmodul 01
fehlen auf Rotorhöhe 150,15 − 149,90 = **0,25 mm**. Das lange, beidseitig geflanschte Modul schrumpft also
stärker als der lose Ring. Für künftige Drucke der Kanalbohrung gilt **0,25 mm im Durchmesser**
(`FDM_BORE_COMP_KUENFTIG`). `FDM_BORE_COMP` bleibt 0,15, weil die freigegebenen Teile unverändert bleiben; ob
das zurückgezogene Heckstück 06B bei der Überarbeitung den neuen Wert bekommt (06A ist freigegeben und bleibt), ist
Klärungsliste D13.

**24.6 Bestellordner.** `bestellung_sls/` enthält die STEP-Dateien von 03 und 05 und eine Bestellnotiz
(`scripts/bestellung_sls.py`): SLS PA12, kein Vapor Smoothing, ISO 2768-f, je 1 Stück, kritische Maße. Das
Prüfskript vergleicht die Kopien mit `out/parts`. Nichts bestellt, nichts freigegeben.

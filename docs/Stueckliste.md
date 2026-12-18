# Stueckliste (Rev. 11)

> Projekt Windkanal – Teilprojekt Turbine. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software).

Begrenzungsquader und Massen aus `scripts/pruefskript.py` (tatsaechlich
berechnet). Toleranzklassen nach Auslegungsbericht Abschnitt 11.
Gegenueber Rev. 1 entfallen die Deckscheibe (in den Rotoradapter
integriert) und die Heckmodul-Aussenschale (mit dem Statormodul zum
Stator-Heckmodul zusammengelegt): 15 → 13 Teilnummern. Rev. 3: Motor
D-Power BULLET 4108-320 mit integriertem Regler (kein separater ESC),
Nabe und Rotoradapter erleichtert, Kuehlluftweg, groesserer Kabelkanal.
Nachtrag zu Rev. 3: Schwingungsentkopplung (Kupplung 14-16, Staender 17,
Daempferfuesse 18, Zentrierlehre 19) und Sensorhalter (ADXL345-Sockel am
Stator-Heckmodul, DS18B20-Bohrung im Motoradapter): 19 Teilnummern.
Rev. 4: neue Kupplung (Klemmringe 14/15 PETG, Aderkronen 16/17 aus TPU for
AMS 68D, Gummihaut als Kaufteil; 127 g statt 585 g), Daempferelemente 18
(68D), Ventilatortraeger 20 und Grundgestell mit Elektronik (21-27):
27 Teilnummern. Staender 17 und Daempferfuesse 18 aus Rev. 3 entfallen.
**Rev. 4 Nachtrag:** Haut aus Silikonplatte 1,0 mm (nicht auf den Adern
verklebt, Adern nur Schutz, freie Laenge 28 mm); Elektroniksockel unter
dem Ventilator statt Alu-Grundgestell (21-30): Netzteil Mean Well
LRS-350-24 im Sockel, C14-Einbaustecker mit Schalter und Sicherung,
Not-Aus als Zwischenstecker in der Zuleitung. Entfallen: Alu-Profile,
Netzteil GST360, Relais, Not-Aus-Taster und -Gehaeuse, Gummifuesse.
30 Teilnummern.
**Rev. 5:** Ventilator auf flacher **Fussplatte 21** (Achse 169 mm statt
238 mm ueber dem Tisch); daneben der **Steuerkasten 22** (ein Druckteil)
mit **Kastendeckel 23**, ueber Schwalbenschwanz-Schiene und Rastarm
werkzeuglos an die Fussplatte gesteckt. Teil 24 (Anschlussplatte)
entfaellt, Kabelkanaele 25/26 je 4, Fuesse 29 je 8, Signalstecker
GX16-8 (bis Rev. 9 als GX12-8 gefuehrt) statt GX12-3 und GX16-8. Neu: Einlaufduese 31 und Einlaufgitter 32.
**Rev. 5 Nachtrag:** Kanalbohrungen der FDM-Teile 01, 06, 09, 10, 16, 17,
31, 32 um +0,15 mm vorgehalten (Pruefring-Messung, Bericht 11); Gitter
09/32 mit flach aufliegenden Lamellen (druckbar, Verlust neu bewertet);
XT60 mit M3-Senkschrauben; Hautschaeftung mit Sil-Poxy; PLA als
Alternative fuer 09, 19, 25, 26, 31, 32. Massen und Quader unten aus dem
Pruefskript nach dem Nachtrag.
**Rev. 6:** Not-Aus-Platte 33 (PETG) traegt den Not-Aus-Zwischenstecker fest
am Geraet neben dem Steuerkasten (Bedienseite); Steuerkasten 22 mit zweitem
Nutblock hinten an der Bedienseite, Fuss hinten aussen 10 mm nach innen;
Fuesse 29 jetzt 12 (4 Fussplatte, 4 Kasten, 4 Not-Aus-Platte). 32 Teilnummern.
**Rev. 7:** Austrittsdiffusor als Ventilatorteil (A1 der Messeinrichtung):
Anschlussring 34 auf dem unveraenderten Schutzgitter 09 (Gitterschrauben
**M3 x 12 statt M3 x 8**), Austrittsdiffusor vorn/hinten 35/36 (Ø161 ->
Ø220, 2θ = 12°), Diffusorsattel vorn/hinten 37/38, Unterlegplatten 39,
Silikonmanschette aus dem Rest der Hautplatte. Fuesse 29 jetzt 16 (dazu 2
je Sattel). Saettel mit je 2 Laschen (Langloch Ø4,5) fuer Zwinge, Klebepad
oder Holzschrauben. Unterlegplatten 39: 48 (36 fuer die Nennhoehe unter
Fuessen und Laschen, 12 zum Stellen). 38 Teilnummern.
**Rev. 8:** Motor gemessen (12.12.2026): Glocke 4 x M3 auf Lochkreis 12
(statt ANNAHME 19), Welle 6 mm vor der Stirn (statt 15) - Rotoradapter 05
mit Sackbohrung fuer die Welle, Mittelbohrung Ø3 (Auswuchtdorn) und
Kopfsenkungen fuer M3 x 14 mit 2,5 mm Einschraubtiefe. Containmentblech
jetzt **Handkonstruktion H1** (2 Halbschalen, 6 x M3 x 8 + Mutter, Laschen
seitlich) statt gerolltem Blech. Kastendeckel 23 mit **4,0-Zoll-
Touchdisplay** (flach, Blende, 4 Pfosten, Rahmenrippen, Zugentlastung fuer
das Flachkabel).
**Rev. 10 (Messwerte):** Glockenschrauben jetzt **ISO 4762 M3 x 16** (7,0 mm
Einschraubtiefe, Gewinde 8 mm tief), Motorschrauben M3 x 12 bleiben (3 mm von
4 mm). Rundstecker **GX16-8** (bisher als GX12 gefuehrt), XT60 mit 25 mm
Lochabstand, ESP32 auf seiner Lochrasterplatine 40 x 60 (kein eigenes
Lochraster mehr) mit Wannenstecker 2 x 7, DC/DC auf 2 Augen M3 (Abstand 47).
Kastendeckel 23: Display 4.0 TFT SPI um 18 Grad geneigt, Pfosten M3,
Flachbandkabel 14-pol. Manschette Austrittsdiffusor als
Kegelmantel-Abwicklung (Schablone `docs/pdf/Manschette_Schablone.pdf`).
**Rev. 11 Laufrad:** Nabe 03 und 9 Schaufeln 04 sind jetzt ein SLS-Teil
**03 Laufrad** (04 entfaellt; Pruefstuecke 12/13 als Lehre, Klaerungsliste D2).
Nicht bestellt.
**Rev. 11:** Stator-Heckmodul 06 (Platte 11, nicht gedruckt) zurueckgezogen und
an der Leitschaufel-Hinterkante geteilt: **06A Statorstueck** und **06B
Heckstueck**, beide stuetzfrei mit der Trennflaeche auf dem Bett. Zentriert
wird ueber die **Zentrierhuelse 06D** in beiden Naben.
Neu: 6x M3 x 12 in den Schraubenaugen am Mantelstoss, 3 Gewindestangen M3 x 78 mit Mutter und
Scheibe an der Nabe, 9 Einsaetze mehr, 0,5 m Dichtband.

> **230-V-Verdrahtung im Steuerkasten (Einbaustecker -> Netzteil) nur durch eine
> Elektrofachkraft oder unter ihrer Abnahme.** Vor dem ersten Einschalten
> den 115/230-V-Schalter des Netzteils auf 230 V stellen.

## Gedruckte Bauteile

| Nr | Bauteil | Anzahl | Verfahren | Werkstoff | Toleranzklasse | Begrenzungsquader (mm) | Masse/Stk. | Druckausrichtung | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 190 x 150,9 | 518,1 g | stehend, Diffusorflansch unten | Einsaetze (6x Rueckflansch); Vorderflansch: 8 Durchgangsbohrungen, 2 Stiftbohrungen Ø3 nachbohren; Dichtnut pruefen |
| 02 | Spinner | 1 | FDM (P2S) | PETG¹ | ISO 2768-m | 60 x 60 x 54 | 17,5 g | stehend, Spitze oben | Stuetzen in der Kuppel entfernen; Senkungen pruefen |
| 03 | Laufrad (Rev. 11, einteilig) | 1 | SLS | PA12 | ISO 2768-f | 147,7 x 148,45 x 39 | **84,9 g** (bisher 48,6 + 9 x 5,0 = 93,6 g) | beliebig (Bauraum > 150 mm) | Entpulvern (9 Taschen, nach hinten offen); Spitzendurchmesser messen (Soll 148,45, aus Bohrung 01 festgelegt); Einsaetze (3x radial vorn, 3x hinten); auswuchten |
| 04 | ~~Schaufel_Rotor~~ | 0 | – | – | – | – | – | – | Rev. 11 entfallen (im Laufrad 03) |
| 05 | Rotoradapter | 1 | SLS | PA12 | ISO 2768-f | 60 x 60 x 52,4 | **28,4 g** (Rev. 2: 42,1 g) | beliebig | Entpulvern (3 Taschen und Ringnut nach hinten offen, 9 Kuehlluft-Austritte und 6 Bypassschlitze frei); **Rev. 8:** Sackbohrung Ø4,05 (7 mm, von hinten) aufreiben, Mittelbohrung Ø3 von vorn frei; **Rev. 11 (D3):** Magnettaschen 2x Ø2,0 x 2,2 mit 2,05 aufreiben, 2 Magnete gleich gepolt einkleben; **Rev. 10:** Kopfsenkungen 6,0 mm tief fuer M3 x 16 |
| 06A | Statorstueck (Rev. 11) | 1 | FDM (P2S) | PETG | ISO 2768-m | 192 x 184 x 46,5 | 348,1 g | stehend, Trennflaeche unten | Einsaetze (6x Schraubenaugen Mantelstoss, 3x Nabe fuer Gewindestangen, 4x Motoradapter, 2x vordere Staenderaugen); Hinterkanten auf dem Bett entgraten (Elefantenfuss), Kernloecher ADXL345 entgraten |
| 06B | Heckstueck (Rev. 11) | 1 | FDM (P2S) | PETG | ISO 2768-m | 190 x 180 x 146,5 | 553,1 g | stehend, Trennflaeche unten | Einsaetze (3x radial Heckkegel, 6x Gitterflansch, 2x hintere Staenderaugen); Kabel-Langloch, 6 Kuehlluft-Hutzen (Muendung und Durchtritt frei) |
| 06D | Zentrierhuelse_Nabe (Rev. 11) | 1 | FDM (P2S) | PETG | ISO 2768-m | 34 x 34 x 11,6 | 3,0 g | stehend | in die Senkungen beider Naben |
| 07 | Motoradapter | 1 | FDM (P2S) | PETG (bei > 60 °C im Probelauf: ASA oder SLS-PA12) | ISO 2768-m | 48 x 48 x 9 | 10,3 g | liegend, Augen oben | Bohrung Ø6,2 fuer DS18B20 frei |
| 08 | Heckkegel | 1 | FDM (P2S) | PETG | ISO 2768-m | 60 x 60 x 74,8 | 22,9 g | stehend, Spitze oben | Senkungen pruefen |
| 09 | Schutzgitter | 1 | FDM (P2S) | PETG oder **PLA** (Druckempfehlungen) | ISO 2768-m | 180 x 180 x 10 | 70,3 g | liegend, Flansch unten, Lamellen mit voller Dicke auf dem Bett | Entgraten |
| 10 | Pruefring_Gehaeusebohrung | 1 | FDM (P2S) | PETG | ISO 2768-m | 158 x 158 x 15 | 36,1 g | stehend, 4 Wandlinien, Naht an die Kerbe | Nahtwulst abschaben, dann messen (README "Gehaeusebohrung messen")
| 11 | Pruefstueck_Flansch | 1 | FDM (P2S) | PETG | ISO 2768-m | 94,4 x 63,3 x 6 | 15,6 g | liegend | Einsatz probeweise einschmelzen |
| 12 | Pruefstueck_Schaufelfuss | 1 | SLS | PA12 | ISO 2768-f | 28,8 x 15,9 x 5 | 1,57 g | beliebig | mit Nabe/Schaufeln bestellen; wie die Schaufeln **ohne Vapor Smoothing** |
| 13 | Pruefstueck_Nabensegment | 1 | SLS | PA12 | ISO 2768-f | 59,1 x 39 x 26,7 | 22,4 g | beliebig | mit Nabe/Schaufeln bestellen; 3 Nuten, Spiel 0,08 / 0,125 / 0,18 mm je Seite (1/2/3 Punkte) |
| 14 | Klemmring_Diffusor | 1 | FDM (P2S) | PETG | ISO 2768-m | 182 x 182 x 8 | 31,9 g | liegend | 8 Einsaetze |
| 15 | Klemmring_Ventilator | 1 | FDM (P2S) | PETG | ISO 2768-m | 182 x 182 x 8 | 32,7 g | liegend | 8 Einsaetze; 2 Stiftbohrungen Ø3 nachbohren, Stifte einpressen |
| 16 | Aderkrone_Diffusor | 1 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 183 x 183 x 35,5 | 28,0 g | stehend, Flansch unten | Dichtnut pruefen |
| 17 | Aderkrone_Ventilator | 1 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 183 x 183 x 35,5 | 32,9 g | stehend, Flansch unten | Stiftbohrungen Ø3 nachbohren |
| 18 | Daempferelement | 4 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | 53,6 x 50 x 24 | 9,40 g | stehend, M3-Platte unten | Stuetze im Ringscheitel entfernen |
| 19 | Zentrierlehre (Montagehilfe) | 1 | FDM (P2S) | PETG oder **PLA** (Druckempfehlungen) | ISO 2768-m | 150,3 x 150,3 x 23 | 43,6 g | Griffsteg unten | keine |
| 20 | Ventilatortraeger | 1 | FDM (P2S) | PETG | ISO 2768-m | 199,9 x 130 x 8 | 181,5 g | liegend | 8 Einsaetze (4 Daempfer unten, 4 Zugentlastungen oben) |
| 21 | Fussplatte | 1 | FDM (P2S) | PETG | ISO 2768-m | 215 x 167 x 16 | 292,9 g | Unterseite unten | 4 Einsaetze M3 (Daempfer unten); Schiene + Rastnocken fuer den Kasten |
| 22 | Steuerkasten | 1 | FDM (P2S) | PETG | ISO 2768-m | 238 x 236 x 77 | 474,9 g | Boden unten | 7 Einsaetze M3 (Deckel), 2 (Haube), 4 (ESP32-Platine), 2 (DC/DC), 2 M4 (Shunt, erst Stufe 2); Rev. 10: GX16-D-Loch, XT60 25 mm; C14-Ausschnitt mit dem Pruefteil 30 abgestimmt; Rastarm-Schlitze frei halten |
| 23 | Kastendeckel | 1 | FDM (P2S) | PETG | ISO 2768-m | 238 x 236 x 30 | 240,8 g | Oberseite unten | Rev. 10: Displayfeld mit Rampe 40 Grad (Ueberhang 50 Grad, ohne Stuetzen), Oeffnung mit Fase entgraten, Kernloecher Ø2,6 der 4 schraegen Pfosten frei; Aufkleber "230 V" |
| 24 | *entfaellt (Rev. 5)* | - | - | - | - | - | - | - | Anschlussplatte: XT60 und GX16-8 sitzen in der Rueckwand des Steuerkastens |
| 25 | Kabelkanal | 4 | FDM (P2S) | PETG oder **PLA** (Druckempfehlungen) | ISO 2768-m | 80 x 31,6 x 16 | 11,3 g | Boden unten | keine |
| 26 | Kabelkanal_Deckel | 4 | FDM (P2S) | PETG oder **PLA** (Druckempfehlungen) - Rasthaken in PLA bruchempfindlich | ISO 2768-m | 80 x 34,3 x 5,2 | 5,17 g | Oberseite unten | keine |
| 27 | Zugentlastung | 2 | FDM (P2S) | PETG | ISO 2768-m | 32 x 12 x 11,9 | 1,74 g | Grundplatte unten | keine |
| 28 | Beruehrungsschutz_230V | 1 | FDM (P2S) | PETG (rot oder mit Aufkleber "230 V") | ISO 2768-m | 93,5 x 59,3 x 48,8 | 27,4 g | Oberseite unten | keine |
| 29 | Fuss | 16 | FDM (P2S, AMS) | **TPU for AMS 68D** | ISO 2768-m | Ø24 x 8 | 1,89 g | Kontaktflaeche unten, 100 % Infill | keine (4 Fussplatte, 4 Kasten, 4 Not-Aus-Platte, 4 Diffusorsaettel; nur Stand, keine Daempfung) |
| 30 | Pruefteil_C14_Ausschnitt | 1 | FDM (P2S) | PETG | ISO 2768-m | 192 x 52,8 x 3 | 20,7 g | liegend | Einbaustecker probeweise einrasten (1,5 / 2,0 / 2,5 mm) |
| 31 | Einlaufduese (Einlaufschutz, Rev. 5) | 1 | FDM (P2S) | PETG oder **PLA** (Druckempfehlungen) | ISO 2768-m | 216,3 x 216,3 x 30 | 326,6 g | Flansch unten | 8 Einsaetze Flansch + 6 Einsaetze Stirn; nur fuer Betrieb ohne Kanal statt Kupplung |
| 32 | Einlaufgitter (Einlaufschutz, Rev. 5) | 1 | FDM (P2S) | PETG oder **PLA** (Druckempfehlungen) | ISO 2768-m | 216,3 x 216,3 x 8 | 115,8 g | Stirn unten, Lamellen mit voller Dicke auf dem Bett | Schlitz 8 mm; 6x M3 x 12 auf die Duese |

| 33 | Notaus_Platte (Rev. 6) | 1 | FDM (P2S) | PETG | ISO 2768-m | 173,8 x 90,8 x 16,5 | 147,4 g | Unterseite unten | 2 Senkungen M3 von unten; Schiene + Rastnocken fuer den Nutblock des Kastens; 4 Fusssockel |
| 34 | Anschlussring (Rev. 7) | 1 | FDM (P2S) | PETG | ISO 2768-m | 176 x 161,6 x 42,4 | 49,6 g | Flansch unten | mit den 6 Gitterschrauben (jetzt M3 x 12 ISO 4762) auf das Schutzgitter 09; Grat innen am Flansch entfernen |
| 35 | Austrittsdiffusor_vorn (Rev. 7) | 1 | FDM (P2S) | PETG | ISO 2768-m | 214 x 214 x 181,7 | 416,2 g | Muffe unten | 6 Einsaetze M3 in den Teilungsflansch; Dichtband 5 x 3 in die Nut |
| 36 | Austrittsdiffusor_hinten (Rev. 7) | 1 | FDM (P2S) | PETG | ISO 2768-m | 229,2 x 229,2 x 179,7 | 351,9 g | Teilungsflansch unten | 6x M3 x 10 ISO 4762 in 35 |
| 37 | Diffusorsattel_vorn (Rev. 7) | 1 | FDM (P2S) | PETG | ISO 2768-m | 237 x 123,6 x 64 | 208,3 g | Grundplatte unten | 2 Fuesse 29; 2 Laschen mit Langloch Ø4,5 (Zwinge, Klebepad oder Holzschraube) |
| 38 | Diffusorsattel_hinten (Rev. 7) | 1 | FDM (P2S) | PETG | ISO 2768-m | 237 x 115,2 x 64 | 193,7 g | Grundplatte unten | wie 37; kegeliger Bogen = Anschlag nach vorn, Halteband (Kabelbinder) durch die Schlitze |
| 39 | Unterlegplatte (Rev. 7) | 48 | FDM (P2S) | PETG | ISO 2768-m | Ø28 x 1 | 0,76 g | liegend | Loch Ø4,6; 3 je Fuss, 6 je Lasche (Nennhoehe), 12 zum Stellen |
| 40 | Steuerkasten_24V (Rev. 9, Plug and Play) | 1 | FDM (P2S) | PETG | ISO 2768-m | 238 x 236 x 77 | 477,4 g | Boden unten | statt 22 (und 28) bei Tischnetzteil GST280A24; Einbau-Stecker Mini-Fit Jr. statt C14, keine Netzteilaugen/Haubenaugen; 7 Einsaetze M3 (Deckel), 4 (ESP32-Platine), 2 (DC/DC); Deckel 23 und Not-Aus-Platte 33 unveraendert |
| 41 | Warnschild_Berstgefahr (Rev. 9) | 1 | FDM (P2S) | PETG gelb + schwarz | ISO 2768-m | 96 x 62 x 1,6 | 8,5 g | flach | Filamentwechsel bei 1,0 mm; mit VHB auf das Containmentblech, Mitte in der Rotorebene |

¹ Alternative: SLA Tough-Resin. FDM/PETG als Standard, da auf dem P2S druckbar.

## Kaufteile

Stand der Beschaffung (Rev.-5-Auftrag und Nachtrag): **vorhanden/bestellt** = liegt vor oder ist bestellt; *kaufen* = noch zu beschaffen.

### Stufe 1 (Betrieb mit Gasvorgabe, ohne Sensoren)

| Bezeichnung | Anzahl | Stand | Bemerkung |
|---|---|---|---|
| **D-Power BULLET 4108-320** Brushless Motor & Regler System (Art.-Nr. BT4108320), KV 320, 2-6S, 40 A, max. 630 W, Ø47 x 35,9 mm, Welle Ø4, 196 g, Kabel 600 mm | **2** (1 Ersatz) | **vorhanden** (beide, Ersatzmotor gekauft) | Regler im Motor integriert, **kein separater ESC**. **Gemessen 12.12.2026:** Glocke 4 x M3 auf Lochkreis 12, Welle 6 mm vor der Stirn, Grundplatte 4 x M3 auf Lochkreis 25. **Gemessen 14.12.2026:** Gewindetiefe Glocke 8 mm, Grundplatte 4 mm, Reglerteil ca. 17 mm, Flash-Anschluss / Reverse-Schalter am Mantel (90 / 190 Grad von den Kabeln). Offen: axiale Lage beider (Klaerungsliste A3) |
| **ESP32 auf Lochrasterplatine 40 x 60 mm** (Rev. 10 gemessen: Befestigungsloecher 34 x 54, USB an einer 40-mm-Seite; Modul ANNAHME ESP32-DevKitC 54,4 x 27,9 mittig) + 4x ISO 4762 M3 x 6 | 1 | **vorhanden** (aufgebaut) | Steuerung Stufe 1, Firmware `firmware/` (esp32dev, 4 MB); zugleich die Lochrasterplatine: 330 Ω, Schraubklemmen, **gewinkelter Wannenstecker 2 x 7** fuer das Display an der inneren Laengskante. Abstandshalter mit Gewindeeinsatz M3 im Kasten |
| **4,0-Zoll-Touchdisplay "4.0 TFT SPI 480X320 V1.1"** (rote Platine 118 x 62 mm, Anzeigeflaeche ca. 94,0 x 60,5 mm, 4 Loecher Ø3,2 auf 102 x 55 (quer ANNAHME), Stiftleiste 1 x 14, SD-Halter unbenutzt) | 1 | **vorhanden**; Querabstand der Loecher messen | Kastendeckel 23, um 18 Grad zum Bediener geneigt, von innen auf 4 Pfosten geschraubt |
| Zylinderschraube **ISO 4762 M3 x 8** + 4 Scheiben M3 (zum Einstellen) | 4 + 4 | kaufen | Display an die Pfosten im Deckel (furcht in Kernloch Ø2,6) |
| Flachbandkabel **14-pol.**, Raster 1,27 mm, **250 mm**; Buchsengehaeuse 1 x 14 (Raster 2,54) mit 14 Crimpkontakten; Pfostenbuchse 2 x 7; Wannenstecker 2 x 7 **gewinkelt**; Kabelbinder 2,5 mm | 1 | kaufen | Display -> ESP32-Platine |
| Widerstand 330 Ω 0,25 W | 1 | **vorhanden/bestellt** | Signal GPIO25 -> Regler |
| **Netzteil Mean Well LRS-350-24** (24 V, 14,6 A, 350 W, 215 x 115 x 30 mm, 0,76 kg) | 1 | **vorhanden/bestellt** | im Steuerkasten auf 4 Augen, 4 x **M4 x 8** + Scheiben 0,8 von unten, Kopf versenkt (Einschraubtiefe 2,2 mm <= 3 mm); **Schalter 115/230 V auf 230 V** |
| **C14-Einbaustecker mit 2-pol. Netzschalter und Sicherungshalter 5 x 20**, Snap-in, Ausschnitt 47,2 x 27,5 mm, Flachstecker 4,8 x 0,8 | 1 | **vorhanden/bestellt** | Rueckwand Steuerkasten, liegend; Wanddicke mit Pruefteil 30 |
| **Feinsicherung T 5 A H 250 V, 5 x 20 mm, Keramik** | 2 | **vorhanden/bestellt** | F1 im Einbaustecker + Ersatz (Bemessung Elektroschema Abschnitt 3) |
| Kaltgeraetekabel Schuko -> C13, 3G1,0 mm², ca. 2 m | 1 | **vorhanden/bestellt** | einzige Zuleitung |
| **Not-Aus-Zwischenstecker** Schuko 230 V / 16 A, Pilztaster rastend, mit Wiederanlaufschutz (Grundflaeche 132 x 70, Lochabstand 122 mm gemessen) | 1 | **vorhanden/bestellt** | Rev. 6: auf der Not-Aus-Platte 33; Hoehe, Pilz, Abgaenge, Gewinde messen (README) |
| Senkschraube **M3 x 12 ISO 10642** | 2 | kaufen | Not-Aus von unten an die Platte 33 (Laenge nach Einschraubtiefe im Not-Aus) |
| Schuko-Verlaengerung 3G1,5 mm², <= 5 m | 1 | kaufen | Wandsteckdose -> Not-Aus (Elektroschema 1/4) |
| Aderleitung H07V-K **1,0 mm²** braun, blau, gruen-gelb | je 0,3 m | **vorhanden/bestellt** | Einbaustecker -> Netzteil (L, N, PE) |
| Vollisolierte Flachsteckhuelsen 4,8 x 0,8 fuer 0,5-1,5 mm² | 3 (+2) | **vorhanden/bestellt** | am Einbaustecker |
| Aderendhuelsen 1,0 mm² / 0,5 mm² | nach Bedarf | **vorhanden/bestellt** |  |
| Isolierte Gabelkabelschuhe M3,5 fuer 0,5-1,5 mm² / fuer 4-6 mm² | 5 / 2 | kaufen | Netzteilklemmen (L, N, FG, DC/DC-Zuleitung; AWG 12) |
| Silikonlitze **AWG 12 (3,3 mm²)** rot/schwarz | je 0,3 m | **vorhanden/bestellt** | Netzteil Klemme 9/4 -> XT60 |
| **XT60-Einbaubuchse** Amass XT60BE-F bzw. XT60E-F (genauer Typ nach Lieferung) mit **2 M3-Senkschrauben + Muttern** (Lieferumfang) | 1 | **vorhanden/bestellt** | Rueckwand Steuerkasten, Senkungen aussen (Ø3,1 / Ø6,7), Muttern innen; Masse `CONN["xt60"]` ANNAHME, nach Lieferung messen. Gegenstueck am Motorkabel |
| Rundsteckverbinder **GX16-8** Einbaubuchse + Kabelstecker | 1 | **vorhanden/bestellt** (GX16 3- bis 8-polig) | Rueckwand Steuerkasten; Stufe 1: Puls, GND; Stufe 2: I2C, Hall, 1-Wire, 3,3 V (Elektroschema 4.1) |
| DC/DC-Wandler 24 -> 5 V (der vorhandene; Rev. 10 gemessen: Platine 24 x 43, Ausleger mit 2 Loechern M3 im Abstand 47, Laenge 56; Hoehe ANNAHME 15 mm) + 2x ISO 4762 M3 x 6 | 1 | **vorhanden** | auf 2 Augen mit Gewindeeinsatz im Steuerraum; Ausgang vor dem Anschluss der ESP32-Platine auf 5,0 V |
| Mini-Flachsicherung **2 A** + Inline-Halter 0,5-1 mm² | 1 | kaufen | F2 in der DC/DC-Zuleitung |
| Litze LiYY 0,5 mm² rot/schwarz | je 0,6 m | kaufen | DC/DC-Zuleitung und 5 V |
| Litze LiYY 2 x 0,25 mm² bzw. LiYCY 2 x 0,25 geschirmt | 0,5 m + Laenge Kasten -> Ventilator | kaufen | Signal im Kasten und GX16-Kabel zum Regler-Signalkabel |
| Kabelbinder 2,5 mm | 10 | kaufen | Zugentlastung an den Bruecken im Kastenboden und an den Kabelkanaelen (AWG 12), Wandler |
| Aufkleber "Achtung 230 V" und "Netzteil vor dem ersten Einschalten auf 230 V stellen" | 1 / 2 | kaufen | Haube 28; neben dem Einbaustecker und auf dem Kastendeckel |
| Gewindeeinsatz M3 x 5,7 mm (Heatset, Messing) | 66 (+6 Rev. 7) | **vorhanden/bestellt** | 6 Einlaufmodul + 17 Stator-Heckmodul + 6 Nabe + 8 Klemmring 14 + 8 Klemmring 15 + 8 Ventilatortraeger + 7 Kastendeckel + 2 Haube + 4 Fussplatte (Daempfer); dazu 14 fuer den Einlaufschutz (8 Duese Flansch + 6 Stirn) |
| Zylinderschraube M3 x 10 | 4 + 7 + 4 | **vorhanden/bestellt** | Daempfer unten an die Fussplatte; Kastendeckel; Ventilatortraeger an die Anschraubaugen |
| Zylinderschraube M3 x 8 (+ Mutter M3 fuer die Kanaele) | 8 + 8; 2; 18 | **vorhanden/bestellt** | Kabelkanaele (2 je Kanal); Haube 28; Motoradapter in Statornabe 4, Schutzgitter 6 (Rev. 7: M3 x 12, s. unten), Daempfer oben 4, Zugentlastungen 4 |
| Senkschraube M3 x 6 / M3 x 12 (ISO 10642) | 6 / 3 | **vorhanden/bestellt** | Spinner 3, Heckkegel 3 (radial) / Rotoradapter an Nabe |
| Zylinderschraube M3 x 12 | 10 + 6 + 8 | **vorhanden/bestellt** | Einlauf/Statorstueck 06A 6, Motor an Motoradapter 4; Einlaufgitter auf Duese 6; Duese an Einlauf 8 |
| Zylinderschraube M3 x 14 | 8 | **vorhanden/bestellt** | Einlauf-Vorderflansch + Krone 17 in Klemmring 15 |
| Zylinderschraube **ISO 4762 M3 x 16** (8.8) | 4 (+2) | kaufen | Rev. 10: Laufrad an Glockenstirn (Lochkreis 12, Einschraubtiefe 7,0 mm bei 8 mm Gewindetiefe, 0,4 N·m, Loctite 243); Laenge vor dem Einbau nachmessen, nicht laenger als 16,0 mm |
| Schrauben Diffusorflansch M3 | 8 | **vorhanden/bestellt** | durch Krone 16 in Klemmring 14; Laenge = Diffusorflanschdicke + 8 mm (bei 6 mm: M3 x 14) |
| Zylinderstift Ø3 x 12 (ISO 8734) | 2 + 2 | **vorhanden/bestellt** | Klemmring 15 / Krone 17 / Einlaufmodul; Einlaufduese |
| **Silikonplatte 500 x 500 x 1,0 mm, 40 Shore A** | 1 | **vorhanden** (gekauft) | **Haut**: Streifen **38,2 x 467 mm** (462 mm + 5 mm Schaeftung), reicht fuer ca. 10 Streifen (Ersatz und Klebetest); 3 % Umfangs-, 7 % Axialvordehnung; nicht auf den Adern verklebt (Bericht 16.1) |
| **Rev. 7 Austrittsdiffusor:** Zylinderschraube **ISO 4762 M3 x 12** (A2 oder 8.8) | 6 | kaufen | **ersetzen die 6x M3 x 8 am Schutzgitter 09**: durch Anschlussring 34 (3 mm) und Gitterflansch (4 mm) in die Einsaetze des Heckstuecks 06B, Einschraubtiefe 5,0 mm (Einsatz 5,7, Sackloch 6,2) |
| Zylinderschraube **ISO 4762 M3 x 10** + Gewindeeinsatz M3 x 5,7 | 6 + 6 | kaufen (Einsaetze: vorhanden) | Teilung Austrittsdiffusor 36 -> 35 (Flansch 36 5 mm, 5 mm im Einsatz) |
| Silikonmanschette (Rev. 10): **2 Bogenteile, Kegelmantel-Abwicklung R 484,5 / 528,3 mm, Breite 43,8 mm, je 31,0 Grad** (Sehne aussen 282 mm) aus dem Rest der Silikonplatte 500 x 500 x 1,0 mm (40 Shore A; daneben Platz fuer 9 Hautstreifen), Stoesse 15 mm ueberlappt, Sil-Poxy | 1 Ring | **vorhanden** (Restplatte) | Spalt Stutzen 34 (Ø158,4) / Muffe 35 (Ø168,4), lose Schlaufe +5 mm; Schablone `docs/pdf/Manschette_Schablone.pdf` |
| **Loesbarer Kabelbinder 7,6 x 750 mm** (wiederverwendbar) | 1 (+1) | kaufen | Manschette am Stutzen, werkzeuglos loesbar |
| Kabelbinder 4,8 x 500 mm | 2 (+2) | kaufen | Manschette an der Muffe (zwei zusammengesteckt, Ø >= 175 mm) |
| Dichtband 5 x 3 mm (wie Dichtnuten) | ca. 0,65 m | aus dem vorhandenen Band | Nut im Teilungsflansch 35 |
| Befestigung der Saettel 37/38 an den 4 Laschen (Langloch Ø4,5), **wahlweise**: kleine Schraubzwinge (Spannweite >= 60 mm, ca. 100 N handfest) / doppelseitiges Montageklebepad 19 x 19 mm / Holzschraube 4 x 20 Halbrundkopf + Scheibe 4,3 | 4 | kaufen | von der Tischkante bzw. auf eine Grundplatte (Montageanleitung 8.3b Schritt 6) |
| **Smooth-On Sil-Poxy** (elastischer Silikonkleber) | 1 Tube | kaufen | **Schaeftstoss der Haut** (Rev. 5 Nachtrag, statt Sekundenkleber); 24 h aushaerten |
| Primer **Loctite SF 770** + Sekundenkleber **Loctite 406** | wenig | kaufen | nur Sitz der Haut in den Kronen 16/17 (ungedehnt); Klebetest Montageanleitung 31a |
| Isopropanol | wenig | kaufen | Klebeflaechen entfetten |
| Unterlegplatten 0,5-1 mm | nach Bedarf | kaufen | Hoehenausgleich unter den Fuessen 29 (Ausrichten der Kupplung) |
| **Containmentblech H1 (Handkonstruktion, Rev. 8):** 2 Halbschalen aus Stahlblech **1,0 mm, S235JR oder verzinkt (DX51D+Z)**, Zuschnitt je **281,9 x 109 mm**, Laschen 20 mm 92° gekantet, je Lasche 3 x Ø3,5 (`konstruktion-hand/Containmentblech.stp`) | 2 | Blech **nachkaufen**: das vorhandene 530 x 110 mm reicht nur fuer eine Halbschale (2 x 281,9 = 564 mm) | Containment, Bericht Abschnitt 9/10, Berechnungen Kap. 7 |
| Zylinderschraube **ISO 4762 M3 x 8** (8.8, verzinkt) + Sechskantmutter **ISO 4032 M3** | 6 + 6 | kaufen | Laschen des Containmentblechs, Koepfe oben; Schraubensicherung: Loctite 243 (Aenderungswunsch 12: M3 x 10 + DIN 985) |
| **Loctite 243** (mittelfest) | 1 | kaufen | Glockenschrauben M3 x 16, Laschenschrauben Containment |
| Silberstahl **Ø3 x 100 mm** + Messingrohr **4 x 0,5 mm**, 7 mm lang | 1 + 1 | kaufen | Auswuchtdorn (Rev. 8: Rotoradapter ohne durchgehende Wellenbohrung), Montageanleitung Schritt 15 |
| Schaumstoff-/Moosgummiband **5 x 3 mm, selbstklebend** | ca. 1,6 m | kaufen | Dichtnuten 5,5 x 1,5 an Krone 16, Einlaufmodul vorn und hinten |
| **Rev. 11 Teilung 06A/06B:** Zylinderschraube **ISO 4762 M3 x 12** (A2) | 6 | kaufen | Schraubenaugen 06B (6 mm) in die Einsaetze von 06A, Einschraubtiefe 6 mm |
| Gewindestange **M3 x 78 DIN 976-1** (A2; oder M3 x 1 m abgelaengt) + Mutter M3 ISO 4032 + Scheibe 3,2 ISO 7089 | 3 + 3 + 3 | kaufen | Nabenstoss 06A/06B: in den Nabeneinsaetzen von 06A (Loctite 243), hinten an der Nabe von 06B gekontert |
| Gewindeeinsatz M3 x 5,7 | 26 statt 17 (+9) | aus dem Vorrat | 06A 15 (6 Mantelstoss, 3 Nabe, 4 Motoradapter, 2 Augen), 06B 11 (3 Heckkegel, 6 Gitter, 2 Augen) |
| Dichtband 5 x 3 mm (wie Dichtnuten) | ca. 0,50 m | aus dem vorhandenen Band | Dichtnut im Dichtring 06A (r 76,3 bis 81,8) |
| Dichtmasse (z. B. Silikon) | wenig | kaufen | Kabel-Langloch aussen abdichten (Kuehlluftweg) |
| Servo-Verlaengerung 3-adrig | 1 | kaufen (falls noetig) | falls 600 mm Signalkabel nicht reichen |
| Filament **PETG** (Teile ca. 3,4 kg inkl. Einlaufschutz und Pruefkoerper, mit Stuetzen und Fehldrucken ca. 4 kg) und **Bambu TPU for AMS 68D** (Teile 0,11 kg); optional **PLA** fuer 09, 19, 25, 26, 31, 32 | - | **vorhanden** (PETG, TPU) | Druckempfehlungen |
| Werkzeug Inbetriebnahme: Fuehlerlehren 0,30 / 0,50 / 1,00 mm (schmal), IR-Thermometer, Schutzbrille, Handy-App (Spektrum) oder optischer Drehzahlmesser | - | kaufen | Montageanleitung Schritt 36 |

### Variante Plug and Play (Rev. 9, statt Budget-Stromversorgung)

Ersetzt **Netzteil LRS-350-24, C14-Einbaustecker, Sicherung F1, Flachsteckhuelsen,
Gabelkabelschuhe M3,5 und Beruehrungsschutz 28**; Steuerkasten **40** statt 22.
Alles andere aus Stufe 1 bleibt (Not-Aus-Zwischenstecker, Verlaengerung,
Kaltgeraetekabel, ESP32, DC/DC, F2, XT60, GX16-8, Display). Begruendung:
`docs/Elektroschema.md` Abschnitt 8.

| Bezeichnung | Anzahl | Stand | Bemerkung |
|---|---|---|---|
| **Tischnetzteil Mean Well GST280A24-C6P** (24 V, 11,67 A, 280 W, C14-Eingang, Schutzklasse I, CE, 220 x 95 x 46 mm, 1,25 kg) | 1 | kaufen | ca. 97 EUR netto / 116 EUR brutto (Distributoren DE, 12/2026). Stecker Molex Mini-Fit Jr. 39-01-2060, Pin 1-3 +V, Pin 4-6 -V |
| **Einbau-Stecker Molex Mini-Fit Jr. 39-01-2066** (6-pol., Rastohren, UL94 V-0) + **6 Stiftkontakte** Mini-Fit Jr. fuer 16 AWG | 1 + 6 | kaufen | Rueckwand Kasten 40; Ausschnitt/Wand ANNAHME, nach Lieferung messen. Crimpzange fuer Mini-Fit oder vorkonfektionierte Litzen |
| **Kfz-Flachsicherung ATO 15 A** (32 V) + Ersatz, Inline-Sicherungshalter ATO wasserdicht 2,5 mm2 | 2 + 1 | kaufen | F3 im 24-V-Zweig |
| Hebelklemmen WAGO 221-415 (5-fach) und 221-413 (3-fach), 4 mm2, 32 A | 2 + 1 | kaufen | K1-K3 |
| Silikonlitze AWG 14 rot und schwarz, je 0,5 m; Litze 16 AWG rot/schwarz je 0,3 m | - | kaufen | Verteilung im Kasten |

### Warnschild und Schutzkontakte (Rev. 9)

| Bezeichnung | Anzahl | Stand | Bemerkung |
|---|---|---|---|
| Doppelklebeband 3M VHB, 1,1 mm, ca. 96 x 62 mm | 1 | kaufen | Warnschild 41 auf das Containmentblech |
| Klebefolie A4 (gelb oder weiss) fuer die Aufkleber-Vorlage | 1 | kaufen | `docs/pdf/Warnschild_Berstgefahr.pdf` |
| Reedsensoren, Magnete Ø6 x 3, GX16-3 | - | *Konzept* | `docs/Konzept_Schutzkontakte.md`, noch nicht kaufen |

### Stufe 2 (Messtechnik, spaeter)

Platz, Befestigung und GX16-Pins sind im Steuerkasten und am Ventilator vorbereitet; fuer Stufe 1 wird nichts davon gebraucht.

| Bezeichnung | Anzahl | Stand | Bemerkung |
|---|---|---|---|
| **INA226**-Modul + Shunt 20 A / 75 mV (ANNAHME Lochabstand 70 mm) + 2 Gewindeeinsaetze M4 | 1 | **bestellt 18.12.2026** | Leistungsmessung; Mulde und Shunt-Augen im Kasten vorhanden |
| Hall-Sensor **TI DRV5033AJQLPGM (TO-92, omnipolar)**, LCSC C201608 | 5 | **bestellt 18.12.2026** (LCSC) | omnipolar: Pol der Magnete egal; BOP max 12 mT, Halter auf <= 2 mm Luft Magnet/Gehaeuseflaeche (Element ca. 1 mm hinter der beschrifteten Flaeche). Rev. 12 vorgesehen: neuer Sensorhalter fuer TO-92, weil der Motor auf Distanz kommt (Tasche Ø3,4 in 06A entfaellt); Pin 1 VCC, 2 GND, 3 OUT; GX16 Pin 6, Pull-up nach 3,3 V |
| Magnet NdFeB Ø2 x 2 mm, **oder je 2 gestapelte Ø2 x 1 mm** (2 gleiche Stapel, Rev. 11: D3) | 2 (bzw. 4 x 2 x 1) | **bestellt 18.12.2026** | Rotoradapter, gegenueberliegende Taschen, gleicher Pol nach aussen (Suedpol zum Sensor), 2 Impulse/U |
| ADXL345-Modul (GY-291 o. ae.) + 2 Blechschrauben 2,5 x 8 | 1 | **bestellt 18.12.2026** | Sockel am Stator-Heckmodul, **I2C** an der GX16-8 (Pins 4/5); Lochbild ANNAHME |
| DS18B20 (wasserdichter Fuehler Ø6 oder TO-92) + Waermeleitpaste + 4,7 kΩ | 1 | **bestellt 18.12.2026** | im Motoradapter an der Motorunterseite; GX16 Pin 7 |
| Leitung LiYCY 8 x 0,25 geschirmt + GX16-8-Kabelstecker | Laenge Kasten -> Ventilator | kaufen (Stecker **vorhanden/bestellt**) | alle Stufe-2-Signale ueber die eine GX16-8 (Elektroschema 4.1) |

Schraubenlaengen fuer Motor und Glocke: Lochbilder seit 12.12.2026
gemessen; die Gewindetiefen (3 mm) sind weiter ANNAHME - vor dem Einbau
messen (Montageanleitung Schritt 17). Entfallen mit Rev. 8: gerolltes
Containmentblech 519,5 x 109,5 mm mit Ueberlappung. Entfallen gegenueber
Rev. 2: separater ESC 40 A. Entfallen gegenueber Rev. 3: 2 Schlauch-
schellen, 0,3-mm-Gummiband, 4 Gewindeeinsaetze des Staenders. Entfallen
mit dem Rev.-4-Nachtrag: Alu-Profile, Eckwinkel, Nutensteine,
**Gummi-Geraetefuesse** (ersetzt durch Fuesse 29 aus TPU 68D),
Netzteil GST360 mit Mini-Fit-Gegenstecker, Leistungsrelais mit Treiber,
Not-Aus-Taster und -Gehaeuse, ATO-Sicherungen 20 A, Kabelverschraubungen. Ventilator
und Kanal haben getrennte Unterbauten; die Kanalseite (Diffusor, Krone 16,
Klemmring 14) gehoert nicht zum Ventilator. Entfallen mit Rev. 5:
Anschlussplatte 24, Gewindeeinsaetze M5 und Schrauben M5 x 12,
Teilungsflansch-Schrauben, GX16-3 und GX16-8. Entfallen mit dem
Rev.-5-Nachtrag: Blechschrauben 2,2 x 6,5 am XT60 (jetzt M3-Senkschrauben
aus dem Lieferumfang der Buchse).

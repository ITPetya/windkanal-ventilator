# Druckempfehlungen (Bambu Lab P2S, PETG) - Rev. 3

Allgemein: Duese 0,4 mm, Wandlinien/Infill als Vielfache von 0,4 mm bzw.
gaengige Slicer-Prozentwerte. Die Bauteile haben an der Druckbett-Seite
eine 0,4-mm-Fase (Elefantenfuss, im CAD modelliert). Ueberhaenge sind aus
der Geometrie abgeschaetzt, **nicht** mit einem Slicer simuliert - vor dem
Druck grosser Teile die Slicer-Vorschau pruefen.

Die STL-Dateien sind mit absolutem Sehnenfehler 0,01 mm vernetzt
(Rev. 1: relativ zur Kantenlaenge, bis 0,6 mm Fehler, Bohrungen als
30-Ecke). Die Bohrung Ø150 ist damit im STL ein Kreis mit ca. 200
Segmenten.

| Nr | Bauteil | Lage auf dem Bett | Schichthoehe | Wandlinien | Infill | Stuetzen |
|---|---|---|---|---|---|---|
| 01 | Einlaufmodul | stehend, Diffusorflansch unten | 0,20 mm | 4 (1,6 mm) | 15 % | Nein - Rueckflansch auf 45°-Stuetzkegel, untere Blechschulter mit 45°-Unterseite |
| 02 | Spinner | stehend, Spitze oben | 0,12 mm | 3 (1,2 mm) | massiv (Wand 1,6 mm) | Innen: Baumstuetzen nur in der Kuppel (oberste ca. 30 %, Innenseite nicht sichtbar); alternativ SLA Tough-Resin |
| 06 | Stator-Heckmodul | stehend, **Gitterflansch unten** | 0,20 mm | 4 (1,6 mm) | 20 %, Leit­schaufeln/Strebe massiv | Nein - Vorderflansch auf 45°-Stuetzkegel; Leitschaufelflaechen max. ca. 40° gegen die Senkrechte (Nabe, Vorderkante); Kabel-Langloch 5,5 x 22 mm steht senkrecht (nur 5,5 mm Bruecke oben); Kuehlluftbohrungen Ø6 waagerecht |
| 07 | Motoradapter | liegend, Scheibe unten (Augen oben) | 0,20 mm | 5 (2,0 mm) | 60 % | Nein. **Waermebelastung:** sitzt direkt unter dem Regler im Motor; bei > 60 °C im Probelauf aus ASA oder als SLS-PA12 nachfertigen |
| 08 | Heckkegel | stehend, Spitze oben | 0,16 mm | 3 (1,2 mm) | massiv (Wand 1,6 mm) | Nein - Parabelkontur, Innenseite erst auf den letzten mm steiler als 45° |
| 09 | Schutzgitter | liegend | 0,20 mm | 3 (1,2 mm) | 100 % | Nein |
| 10 | Pruefring Gehaeusebohrung | stehend | 0,20 mm | 3 (1,2 mm) | 15 % | Nein |
| 11 | Pruefstueck Flansch | liegend | 0,20 mm | 3 (1,2 mm) | 20 % | Nein |

Gehaeusemodule (01, 06) stehend mit der Rotationsachse senkrecht drucken,
damit die Bohrung rund wird. Das Stator-Heckmodul ist 189 mm hoch
(Bauraum 256 mm) und vereint Rev.-1-Statormodul und Heckmodul.

SLS-Teile (03 Nabe, 04 Schaufeln x 9, 05 Rotoradapter, 12, 13) werden beim
Dienstleister ohne Stuetzstruktur gedruckt, Ausrichtung beliebig.
Schaufel-Hinterkante 1,0 mm (SLS-Mindestwand), runde Profilnase.
Nabe und Rotoradapter haben Erleichterungstaschen, die zur Rueckseite
offen sind: beim Dienstleister "Entpulvern mit Druckluft" angeben.
Tragende Waende ≥ 1,5 mm, Nabenring unter den Nuten 2,0 mm.

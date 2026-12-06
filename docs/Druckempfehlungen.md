# Druckempfehlungen (Bambu Lab P2S, PETG)

Allgemein: Duese 0,4 mm, Wandlinienzahl/Infill-Werte unten sind
Vielfache von 0,4 mm bzw. gaengige Slicer-Prozentwerte. Alle Teile haben
eine 0,4-mm-Fase an der untersten Kante (Elefantenfuss-Kompensation, im
CAD bereits modelliert). Ueberhangwinkel sind rechnerisch aus der
Geometrie abgeschaetzt, **nicht** mit einem Slicer simuliert - vor dem
Druck grosser Teile einmal die Slicer-Vorschau pruefen.

| Nr | Bauteil | Schichthoehe | Wandlinien | Infill | Stuetzen |
|---|---|---|---|---|---|
| 01 | Einlaufmodul | 0,20 mm | 4 (1,6 mm) | 15 % | Nein - Flansch-OD-Uebergang hat ca. 33° Neigung von der Vertikalen (< 45°) |
| 02 | Spinner | 0,16 mm | 3 (1,2 mm) | 10 % | Nein - Kegelwinkel < 45°; Spitze ggf. mit 0,16 mm fuer glatte Rundung |
| 07 | Statormodul | 0,20 mm | 4 (1,6 mm) | 20 % (Nabe/Gehaeuse), Leitschaufeln massiv | **Ggf. ja** - die Leitschaufeln sind an der Nabe flach gestaffelt (~18° zur Achse); im Slicer pruefen, ob dort minimale Stuetzstruktur noetig ist |
| 08 | Motoradapter | 0,20 mm | 4 (1,6 mm) | 25 % | Nein |
| 09 | Heckmodul_Aussenschale | 0,20 mm | 4 (1,6 mm) | 15 % | Nein |
| 10 | Heckkegel | 0,16 mm | 3 (1,2 mm) | 10 % | Nein - Kegelwinkel < 45° |
| 11 | Schutzgitter | 0,20 mm | 3 (1,2 mm) | 100 % (duenne Ringe/Speichen, flach liegend) | Nein |
| 12 | Pruefring_Gehaeusebohrung | 0,20 mm | 3 (1,2 mm) | 15 % | Nein |
| 13 | Pruefstueck_Flansch | 0,20 mm | 3 (1,2 mm) | 20 % | Nein |

Gehaeusemodule (01, 07, 09) stehend mit der Rotationsachse senkrecht
drucken, damit die Bohrung rund wird (Vorgabe). Kegelteile (02, 10)
ebenfalls stehend, Spitze oben.

SLS-Teile (03-06, 14, 15) werden beim Dienstleister ohne Stuetzstruktur
im Pulverbett gedruckt, Ausrichtung spielt dort keine Rolle (siehe
Stueckliste).

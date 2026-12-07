# Montageanleitung (Rev. 3)

Sicherheitshinweis vorab: Sicherheit hat in diesem Projekt Vorrang vor
Wirkungsgrad. Den Probelauf (Schritt 24) nicht ohne Abdeckung und
Sicherheitsabstand durchfuehren - siehe Bericht Abschnitt 9 (Containment
ist eine Abschaetzung, kein normativer Nachweis).

**Drehrichtung:** Der Rotor dreht - von der Einlaufseite (Diffusor) in
Stroemungsrichtung gesehen - **im Uhrzeigersinn**. Rotor- und
Statorschaufeln sind fuer diese Richtung ausgelegt; in Gegenrichtung
foerdert der Ventilator praktisch nichts. Die Richtung wird mit dem
Reverse-Schalter am Motor eingestellt - **vor dem Einbau** (Schritt 5).

Die Teilenummern beziehen sich auf die Stueckliste (13 Teilnummern,
Rev. 1 hatte 15: Deckscheibe und Heckmodul-Aussenschale sind entfallen).
Im 3D-Viewer zeigt die Explosionsansicht dieselbe Reihenfolge.

## 1. Pruefkoerper vor dem Hauptdruck

1. FDM-Pruefring (10) und Pruefstueck Flansch (11) drucken, Bohrungs-
   durchmesser 150,0 mm messen, Gewindeeinsaetze probeweise einschmelzen.
2. SLS-Schaufelwurzel (12) und Nabensegment (13) mitbestellen. Die
   Wurzel (Plattform + Schwalbenschwanz) von hinten in die Nut schieben:
   sie muss sich mit leichtem Widerstand von Hand schieben lassen, ohne
   zu klemmen oder zu klappern (0,10-0,15 mm/Seite), und die Plattform
   muss buendig mit dem Nabenzylinder abschliessen. Bei Klemmen
   `BLADE_ROOT.clearance_per_side` in `params/parameters.py` um 0,05 mm
   erhoehen und neu erzeugen.

## 2. Stator-Heckmodul vorbereiten (06)

3. Gewindeeinsaetze M3 einschmelzen: 4x axial in den Boden der
   Motoradapter-Tasche (Statornaben-Stirn), 3x radial in den Bund am
   Ende der Statornabe (Heckkegel), 6x in den Gitterflansch.
4. Hall-Sensor (optional) in die Tasche Ø3,4 in der Statornaben-Stirn
   einkleben, Leitung durch die Ø1,6-Bohrung (erst axial, dann radial
   unter dem Taschenboden) in die Nabenbohrung fuehren.

## 3. Motor einbauen (07 + Motor D-Power BULLET 4108-320)

5. **Motor auf dem Tisch vorbereiten** (vor dem Einbau, solange alles
   zugaenglich ist): Motor mit Kabelbinder auf einer Unterlage sichern, ohne
   Laufrad an Netzteil (ueber INA226) und ESP32 anschliessen, bei
   niedrigem Gas (ca. 1150 µs) die Drehrichtung kontrollieren:
   **im Uhrzeigersinn, von vorn (Glockenseite) gesehen**. Falls falsch:
   Reverse-Schalter umschalten. Ein Firmware-Update/Einstellen ueber den
   Flash-Anschluss ebenfalls jetzt durchfuehren. Masse nach `README.md`
   ("Motor vermessen") nehmen, falls noch nicht geschehen.
6. Motoradapter (07) mit der Scheibe in die Tasche der Statornabe, die
   vier Augen nach vorn; 4x M3 x 8 von vorn (Kopfsenkungen) in die
   Einsaetze.
7. Versorgungs- und Signalleitungen des Motors durch das Mittelfenster
   des Motoradapters in die hohle Statornabe und weiter durch das
   Langloch in der Kabelstrebe nach aussen ziehen (das Hall-Sensor-Kabel
   ebenso). Das Langloch aussen nach dem Einziehen mit etwas Dichtmasse
   verschliessen, damit dort keine Nebenluft in die Nabe gelangt.
8. Motor auf die vier Augen setzen; 4x M3 x 12 (ISO 4762) von hinten durch
   die hohle Statornabe (Innensechskant mit langem Schaft ≥ 120 mm oder
   Kugelkopf) in die Motorunterseite. Einschraubtiefe ca. 3 mm - nicht
   laenger, sonst kann der Regler im Gehaeuse beschaedigt werden.
9. Heckkegel (08) ueber den Bund am Nabenende schieben, 3x M3-Senk-
   schrauben radial.

**Spaeterer Zugang zu Reverse-Schalter/Flash-Anschluss:** Schutzgitter
(6 Schrauben) und Heckkegel (3 Schrauben) abnehmen. Die Motorunterseite
ist dann durch die hohle Statornabe Ø32 und das Mittelfenster Ø16 des
Motoradapters erreichbar (Pinzette/abgewinkelter Stecker). Laufrad und
Einlaufmodul bleiben montiert. Liegen Schalter oder Anschluss nach dem
Vermessen ausserhalb des Fensters, meldet das Pruefskript das; dann
gilt nur der Weg ueber Schritt 5.

## 4. Laufrad (03 Nabe, 04 Schaufeln, 05 Rotoradapter)

10. Nabe und Rotoradapter vollstaendig entpulvern - die Erleichterungs-
    taschen sind zur Rueckseite offen (Druckluft hineinblasen).
    Zentrierbohrung Ø4,05 im Rotoradapter mit einer 4-mm-Reibahle
    aufreiben, bis die Motorwelle saugend hineingeht. Die 8 Bohrungen Ø4
    im Nabenmantel (Kuehlluft-Austritt) muessen frei sein.
11. Gewindeeinsaetze in die Nabe: 3x radial in den Spinnerbund vorn,
    3x axial in die Augen auf der Rueckseite.
12. Die 9 Rotorschaufeln von der Nabenrueckseite aus axial in die Nuten
    schieben, bis die Plattform vorn an der Nutstirn anliegt.
13. Drehzahlmagnet (Ø2 x 2) in eine der beiden Taschen am Ring des
    Rotoradapters kleben, in die gegenueberliegende Tasche ein gleich
    schweres Gegenstueck.
14. Rotoradapter mit dem Zapfen in die Nabenbohrung stecken, 3x M3 x 12
    Senkschrauben (ISO 10642) von hinten in die Nabe - die Koepfe
    muessen buendig oder leicht versenkt sein, weil dort spaeter die
    Glockenstirn anliegt.

## 5. Statisches Auswuchten (vor jedem Erstlauf)

15. Laufrad auf einen Dorn Ø4 durch die Wellenbohrung legen
    ("Knife-Edge"-Methode, zwei parallele Schienen) und auspendeln lassen.
16. Die jeweils unten verbleibende (schwere) Seite markieren, an der
    leichten Seite kleine Ausgleichsmassen anbringen (Klebeband/Harz am
    Mantelinneren), wiederholen, bis das Laufrad in jeder Stellung
    stehen bleibt.

## 6. Laufrad auf den Motor

17. Ggf. Spannzange/Propelleradapter des Motors abnehmen. Laufrad mit der
    Zentrierbohrung auf die Motorwelle schieben, bis die Deckplatte an der
    Glockenstirn anliegt; 4x M3 x 14 von vorn durch die Nabenbohrung
    (Koepfe in den Senkungen des Zapfens) in die Glockenstirn
    (Einschraubtiefe ca. 3 mm, Lochbild nach Messung).
18. Von Hand drehen: der Nabenmantel laeuft mit 1,5 mm axialem Abstand vor
    der Statornabe, nichts darf schleifen.
19. Spinner (02) auf den Bund vorn an der Nabe schieben, 3x M3-Senk-
    schrauben radial.

## 7. Gehaeuse schliessen

20. Containment-Blech (Zuschnitt aus der Stueckliste, 0,75 mm verzinkt)
    um das Einlaufmodul (01) rollen - zwischen der unteren Schulter und
    dem Stuetzkegel unter dem Rueckflansch -, 20 mm Ueberlappung
    verschrauben oder vernieten. Gewindeeinsaetze einschmelzen: 8x
    Diffusorflansch, 6x Rueckflansch.
21. Einlaufmodul vorsichtig ueber Spinner und Laufrad schieben, bis der
    Zentrierbund in der Tasche des Stator-Heckmoduls sitzt und die
    Flansche satt aufeinander liegen. 6x M3 x 12 von hinten durch den
    Stator-Vorderflansch (Kopfsenkungen im Stuetzkegel) in die Einsaetze.
    Laufrad von Hand drehen: kein Schleifen an der Blattspitze (Spalt
    0,75 mm).
22. Schutzgitter (09) auf den Gitterflansch, 6x M3 x 8.

## 8. Diffusor-Anschluss und Inbetriebnahme

23. Moosgummi-Dichtband (3 mm) in die Dichtnut des Diffusorflansches,
    Einlaufmodul mit 8x M3 an den Diffusor schrauben. Netzteil 24 V
    (≥ 15 A) ueber den INA226 (Shunt 2 mΩ, High-Side) an die beiden
    Versorgungsleitungen, Signalkabel an den ESP32 (PWM 50 Hz, gemeinsame
    Masse). Bei niedriger Drehzahl kontrollieren, dass die Luft zum Gitter
    hin austritt. Drehzahlregler nach Bericht Abschnitt 13 einstellen.
24. **Temperatur messen:** Fuehler an die Motorunterseite/den Motoradapter
    (durch die Statornabe). Erster Dauerlauf 10 min bei 5500 1/min, alle
    10 s ablesen; **bei mehr als 60 °C am Motoradapter abschalten** (der
    Regler sitzt im eingeschlossenen Nabenraum, s. Bericht Abschnitt 8).
    **Probelauf bei 1,2-facher Nenndrehzahl (6600 1/min) ausschliesslich
    hinter einer zusaetzlichen, provisorischen Schutzabdeckung und mit
    Sicherheitsabstand.** Niemand haelt sich waehrend des Laufs axial vor
    oder hinter der Oeffnung auf.
25. Erst nach erfolgreichem, vibrationsarmem Probelauf fuer den
    Schulbetrieb freigeben; Kennlinienmessung nach Bericht Abschnitt 13.

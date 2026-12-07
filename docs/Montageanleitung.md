# Montageanleitung (Rev. 2)

Sicherheitshinweis vorab: Sicherheit hat in diesem Projekt Vorrang vor
Wirkungsgrad. Den Probelauf (Schritt 22) nicht ohne Abdeckung und
Sicherheitsabstand durchfuehren - siehe Bericht Abschnitt 9 (Containment
ist eine Abschaetzung, kein normativer Nachweis).

**Drehrichtung:** Der Rotor dreht - von der Einlaufseite (Diffusor) in
Stroemungsrichtung gesehen - **im Uhrzeigersinn**. Rotor- und
Statorschaufeln sind fuer diese Richtung ausgelegt; in Gegenrichtung
foerdert der Ventilator praktisch nichts. Die Richtung wird im ESC
eingestellt (Schritt 21).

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
   einkleben, Leitung durch die Ø1,6-Bohrung in die Nabenbohrung fuehren.

## 3. Motor einbauen (07 + Kaufteil Motor)

5. Motor auf die Vorderseite des Motoradapters (07) setzen, 4x M3 x 6
   von hinten (Senkungen) durch den Adapter in das Gewinde der
   Motor-Grundplatte. Die drei Motorphasen durch die Kabelbohrung Ø6
   neben der Grundplatte fuehren.
6. Motoradapter mit Motor in die Tasche der Statornabe setzen, alle
   Leitungen durch die Nabenbohrung nach hinten, 4x M3 x 8 von vorn
   (versenkt) in die Einsaetze.
7. Leitungen von der Nabenbohrung durch den Kabelkanal Ø4,5 in der
   Kabelstrebe nach aussen ziehen.
8. Heckkegel (08) ueber den Bund am Nabenende schieben, 3x M3-Senk-
   schrauben radial. (Motorwechsel spaeter: Heckkegel ab, die vier
   Motorschrauben sind dann durch die hohle Statornabe erreichbar.)

## 4. Laufrad (03 Nabe, 04 Schaufeln, 05 Rotoradapter)

9. Gewindeeinsaetze in die Nabe: 3x radial in den Spinnerbund vorn,
   3x axial in die Rueckseite.
10. Die 9 Rotorschaufeln von der Nabenrueckseite aus axial in die Nuten
    schieben, bis die Plattform vorn an der Nutstirn anliegt. Die
    Plattformen schliessen buendig mit dem Nabenzylinder ab.
11. Drehzahlmagnet (Ø3 x 2) in eine der beiden Taschen am Mantelende des
    Rotoradapters kleben, in die gegenueberliegende Tasche ein gleich
    schweres Gegenstueck (zweiter Magnet oder Stahlstift gleicher Masse).
12. Rotoradapter mit dem Zapfen in die Nabenbohrung stecken, 3x M3 x 12
    von hinten (Koepfe liegen innerhalb des Mantels) in die Nabe
    schrauben. Die Deckplatte haelt jetzt alle Schaufeln axial.

## 5. Statisches Auswuchten (vor jedem Erstlauf)

13. Laufrad auf einen Dorn Ø4 durch die Wellenbohrung legen
    ("Knife-Edge"-Methode, zwei parallele Schienen) und auspendeln lassen.
14. Die jeweils unten verbleibende (schwere) Seite markieren, an der
    leichten Seite kleine Ausgleichsmassen anbringen (Klebeband/Harz am
    Mantelinneren), wiederholen, bis das Laufrad in jeder Stellung
    stehen bleibt.

## 6. Laufrad auf den Motor

15. Laufrad auf die Motorglocke setzen, 4x M3 x 18 von vorn durch die
    Nabenbohrung (durch Zapfen und Deckplatte) in die Glockenstirn.
16. Von Hand drehen: der Nabenmantel laeuft mit ca. 1,5 mm axialem
    Abstand vor der Statornabe, nichts darf schleifen.
17. Spinner (02) auf den Bund vorn an der Nabe schieben, 3x M3-Senk-
    schrauben radial.

## 7. Gehaeuse schliessen

18. Containment-Blech (Zuschnitt aus der Stueckliste, 0,5 mm verzinkt)
    um das Einlaufmodul (01) rollen - zwischen der unteren Schulter und
    dem Stuetzkegel unter dem Rueckflansch -, 20 mm Ueberlappung
    verschrauben oder vernieten. Gewindeeinsaetze einschmelzen: 8x
    Diffusorflansch, 6x Rueckflansch.
19. Einlaufmodul vorsichtig ueber Spinner und Laufrad schieben, bis der
    Zentrierbund in der Tasche des Stator-Heckmoduls sitzt und die
    Flansche satt aufeinander liegen. 6x M3 x 12 von hinten durch den
    Stator-Vorderflansch (Kopfsenkungen im Stuetzkegel) in die Einsaetze.
    Laufrad von Hand drehen: kein Schleifen an der Blattspitze (Spalt
    0,75 mm).
20. Schutzgitter (09) auf den Gitterflansch, 6x M3 x 8.

## 8. Diffusor-Anschluss und Inbetriebnahme

21. Moosgummi-Dichtband (3 mm) in die Dichtnut des Diffusorflansches,
    Einlaufmodul mit 8x M3 an den Diffusor schrauben. ESC/Motor
    anschliessen (6S, Bericht Abschnitt 8), **Drehrichtung im ESC auf
    "im Uhrzeigersinn von der Einlaufseite gesehen" einstellen und bei
    niedriger Drehzahl kontrollieren** (Luft muss zum Gitter hin
    austreten). Drehzahl ueber den Hall-Sensor oder alternativ ueber die
    eRPM-Telemetrie des BLHeli_32-ESC.
22. **Probelauf bei 1,2-facher Nenndrehzahl (6600 1/min) ausschliesslich
    hinter einer zusaetzlichen, provisorischen Schutzabdeckung und mit
    Sicherheitsabstand.** Niemand haelt sich waehrend des Laufs axial vor
    oder hinter der Oeffnung auf.
23. Erst nach erfolgreichem, vibrationsarmem Probelauf fuer den
    Schulbetrieb freigeben; Kennlinienmessung nach Bericht Abschnitt 13.

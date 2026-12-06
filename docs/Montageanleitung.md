# Montageanleitung

Sicherheitshinweis vorab: Sicherheit hat in diesem Projekt Vorrang vor
Wirkungsgrad. Schritte 11 und 12 (Probelauf) nicht ohne Abdeckung und
Sicherheitsabstand durchfuehren - siehe Bericht Abschnitt 9 (Containment
ist eine Abschaetzung, kein normativer Nachweis).

## 1. Pruefkoerper vor dem Hauptdruck

1. FDM-Pruefring (12) und Pruefstueck Flansch (13) drucken, Gewinde-
   einsaetze probeweise einschmelzen.
2. SLS-Schaufelfuss-Probe (14) und Nabensegment (15) mitbestellen,
   Fuss in die Nut schieben - er muss sich mit leichtem Widerstand von
   Hand schieben lassen, ohne zu klemmen oder zu klappern
   (Spielpassung 0,10-0,15 mm/Seite). Bei Klemmen: Nut im Slicer/CAD um
   0,05 mm je Seite vergroessern (Parameter `BLADE_ROOT.clearance_per_side`
   in `params/parameters.py`), neu drucken.

## 2. Laufrad (Nabe, Schaufeln, Deckscheibe)

3. Alle Gewindeeinsaetze in die Nabe einschmelzen (3x Spinner, 3x
   Rotoradapter, 7x Deckscheibe).
4. Die 7 Rotorschaufeln von der Nabenrueckseite aus axial in die
   Schwalbenschwanznuten schieben, bis sie am vorderen Anschlag
   anliegen.
5. Deckscheibe mit 7x M3-Schrauben auf die Nabenrueckseite schrauben -
   sie sichert alle Schaufeln axial gegen Herausrutschen.

## 3. Statisches Auswuchten (vor jedem Erstlauf, Vorgabe)

6. Laufrad auf eine waagerechte Achse/Dorn durch die Nabenbohrung
   legen (z. B. zwei parallele Schienen, "Knife-Edge"-Methode) und
   drehen lassen, bis es zum Stillstand kommt.
7. Die jeweils oben verbleibende Seite markieren, kleine Ausgleichs-
   massen (z. B. etwas Klebeband/Harz) an der leichten Seite anbringen,
   wiederholen, bis das Laufrad in jeder Stellung ruhen bleibt.
8. Erst nach erfolgreichem Auswuchten weiterbauen.

## 4. Antrieb

9. Motor in den Motoradapter einsetzen und mit den motorseitigen
   Schrauben fixieren (Lochkreis nach Motor-Datenblatt - bei Abweichung
   vom Referenzmotor nur `scripts/06_rotoradapter.py` und
   `scripts/08_motoradapter.py` anpassen und neu erzeugen).
10. Rotoradapter auf die Motorwelle/-glocke schrauben, dann das
    Laufrad (Schritt 2-3) auf den Rotoradapter schrauben (3x M3).
11. Motoradapter mit dem Statormodul verschrauben (4x M3), Motorkabel
    durch den Kabelkanal in der markierten Leitschaufel nach aussen
    fuehren.

## 5. Gehaeusemodule

12. Containment-Blech (517 x 95 x 0,5 mm, verzinkt) um den
    Containment-Bereich des Einlaufmoduls rollen, 20 mm Ueberlappung
    verschrauben oder vernieten, gegen die beiden Anschlagschultern
    setzen.
13. Einlaufmodul und Statormodul ueber den Zentrierbund zusammenstecken,
    6x M3 verschrauben. Pruefen, dass sich das Laufrad frei und ohne
    Schleifen drehen laesst (von Hand drehen, auf das Containment-Blech
    achten).
14. Statormodul und Heckmodul-Aussenschale ebenso verschrauben (6x M3).
15. Heckkegel auf die Motoradapter-Rueckseite schrauben (3x M3).
16. Spinner auf die Nabenvorderseite schrauben (3x M3).
17. Schutzgitter auf den Gitterflansch des Heckmoduls schrauben (6x M3).

## 6. Drehzahlsensor

18. Hall- oder Reflexsensor am dafuer vorgesehenen Montagepunkt am
    Statormodul-Gehaeuse (radial, auf Hoehe der Nabe) montieren.
19. Bei Hall-Variante: kleinen Magneten in der Deckscheibe oder im
    Rotoradapter einkleben, Sensor auf 2-3 mm Abstand zur Laufbahn
    justieren.

## 7. Diffusor-Anschluss

20. Moosgummi-Dichtband (3 mm) in die Dichtnut des Diffusorflansches
    einlegen, Einlaufmodul mit 8x M3 an den Diffusor schrauben.

## 8. Erstinbetriebnahme

21. Alle Schraubverbindungen nachziehen, Laufrad nochmals von Hand auf
    freien Lauf pruefen.
22. ESC/Motor elektrisch anschliessen (6S, siehe Bericht Abschnitt 8),
    Verkabelung auf Kurzschluss/Polung pruefen.
23. **Probelauf bei 1,2-facher Nenndrehzahl (6600 1/min) ausschliesslich
    hinter einer zusaetzlichen, provisorischen Schutzabdeckung und mit
    Sicherheitsabstand durchfuehren** (Containment ist nur eine
    Abschaetzung, s. Bericht Abschnitt 9). Niemand haelt sich waehrend
    des Laufs axial vor oder hinter der Oeffnung auf.
24. Erst nach erfolgreichem, vibrationsarmem Probelauf fuer den
    regulaeren Schulbetrieb freigeben; Kennlinienmessung gemaess
    Bericht Abschnitt 13 durchfuehren.

"""Druckfreigabe: erzeugt druckfreigabe/Platte_N/ mit Druckanweisung (PDF),
stl/ (in Drucklage) und stp/ (Einbaulage) fuer alle freigegebenen Teile,
dazu druckfreigabe.zip mit genau derselben Struktur.

Freigegeben = konstruiert und von keiner offenen Messung oder Entscheidung
mehr abhaengig. Der Status aller Teile steht in docs/Bauteilstatus.md.

Aufruf: python scripts/druckfreigabe.py
"""
import datetime
import pathlib
import shutil
import zipfile

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate, Spacer,  # noqa: E402
                                Table, TableStyle)

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = ROOT / "out" / "parts"
OUT = ROOT / "druckfreigabe"
BED, GAP, EDGE = 256.0, 8.0, 4.0
DATUM = "11.12.2026"
REV = "Rev. 7"
# Abweichende Freigabestaende je Platte (Nummer -> (Rev, Datum))
FREIGABE = {10: ("Rev. 9", "14.12.2026"), 11: ("Rev. 9", "14.12.2026"), 12: ("Rev. 9", "14.12.2026"),
            13: ("Rev. 9", "14.12.2026"), 14: ("Rev. 9", "14.12.2026"), 15: ("Rev. 10", "14.12.2026"),
            16: ("Rev. 11", "15.12.2026"), 17: ("Rev. 11", "15.12.2026"), 18: ("Rev. 11", "16.12.2026"), 19: ("Rev. 11", "16.12.2026"), 20: ("Rev. 11c", "19.12.2026"), 21: ("Rev. 11c", "19.12.2026"), 22: ("Rev. 12", "20.12.2026"), 24: ("Rev. 11b", "19.12.2026"), 25: ("Rev. 11b", "19.12.2026"), 26: ("Rev. 13a", "20.12.2026"), 27: ("Rev. 13", "20.12.2026"), 28: ("Rev. 13a", "20.12.2026"), 29: ("Rev. 13", "20.12.2026")}

ROT = {
    "flach": trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]),       # Unterseite (-y) aufs Bett
    "kopf": trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]),       # Oberseite (+y) aufs Bett
    "achse": np.eye(4),                                                           # stromauf (-z) aufs Bett
    "achse_umgekehrt": trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]),  # stromab (+z) aufs Bett
}

# Teil: Nr, Datei-Praefix, Name, Lage (Rotation), Text Lage, Schicht, Waende, Infill, Stuetzen, Hinweise, Nacharbeit
T = {
    "21": dict(name="Fussplatte", rot="flach", lage="Unterseite unten", schicht="0,20 mm", waende="4 (1,6 mm)",
               infill="30 % Gyroid oder Kubisch", stuetzen="Nein",
               hinweis="Schiene am Randbalken ist ein 45-Grad-Parallelogramm mit flachem Ruecken, Fusssockel liegen auf dem Bett.",
               nacharbeit="4 Einsaetze M3 (Daempfer) von oben."),
    "30": dict(name="Pruefteil C14-Ausschnitt", rot="flach", rotz=90, lage="liegend, glatte Seite unten", schicht="0,20 mm",
               waende="3 (1,2 mm)", infill="100 %", stuetzen="Nein",
               hinweis="Drei Felder 1,5 / 2,0 / 2,5 mm (1/2/3 Punkte). ZUERST drucken: davon haengt der Steuerkasten ab.",
               nacharbeit="Kaltgeraete-Einbaustecker in jedes Feld einrasten, das passende Feld melden."),
    "30B": dict(name="Pruefteil C14 duenn", rot="flach", rotz=90, lage="liegend, glatte Seite unten", schicht="0,20 mm",
                waende="3 (1,2 mm)", infill="100 %", stuetzen="Nein",
                hinweis="Wie Pruefteil 30, aber Felder 0,8 / 1,0 / 1,2 mm (1/2/3 Punkte). In 30 hat kein Feld gerastet.",
                nacharbeit="Einbaustecker in jedes Feld druecken. Melden, in welchem Feld er sicher rastet und ohne Spiel sitzt."),
    "41": dict(name="Warnschild Berstgefahr", rot="achse", lage="flach, Rueckseite unten (Schrift oben)", schicht="0,20 mm",
               waende="2", infill="100 %", stuetzen="Nein",
               hinweis="Zweifarbig mit AMS: Grundplatte gelb bis 1,0 mm, ab 1,0 mm schwarz (Schrift, Symbol, Rahmen 0,6 mm erhaben). "
                       "In Bambu Studio: Objekt gelb zuweisen, dann Rechtsklick auf das SCHILD, Hoehenbereich hinzufuegen, ab 1,0 mm Filament schwarz (nur dieses Objekt; die anderen Teile bleiben einfarbig). "
                       "Glattes Bett fuer eine glatte Klebeflaeche.",
               nacharbeit="Mit VHB 1,1 mm auf das Containmentblech H1 kleben, Mitte in der Rotorebene, bei 60 Grad am Umfang (Montageanleitung 22a). "
                          "Das Schild biegt sich auf den Radius des Blechs."),
    "18P": dict(name="Daempferpuck", rot="achse", lage="stehend", schicht="0,20 mm",
                waende="2 (0,8 mm)", infill="Gyroid 15 % (Startwert, s. Test)", stuetzen="Nein",
                hinweis="Rev. 13: ersetzt die gekrochenen Ringdaempfer 18. Arbeitet auf Druck wie die bewaehrten TPU-Druckerfuesse. "
                        "Deck- und Bodenschichten je 4. ZUERST EINEN Puck drucken und testen: mit 1 kg (z. B. volle 1-l-Flasche) "
                        "auf einer kleinen Platte belasten, Hoehe nach 1 min und nach 1 h messen, dann entlasten. "
                        "Ziel: 0,5 bis 1,5 mm Einfederung, nach dem Entlasten wieder auf Ausgangshoehe. Zu weich: Infill +10 %, "
                        "zu hart: -5 %. Vorne (Rotorseite) duerfen die Pucks 5 bis 10 % mehr Infill bekommen.",
                nacharbeit="Infilldichte der gedruckten Pucks notieren und melden (vorn/hinten)."),
    "18K": dict(name="Daempferkappe", rot="achse", lage="stehend, Boden unten (Becher oben)", schicht="0,20 mm",
                waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
                hinweis="Rev. 13: 8 Stueck, 4 an den Traeger 20 (Becher nach unten), 4 an die Fussplatte 21 (Becher nach oben). "
                        "Je 1 Zylinderschraube ISO 4762 M3 x 6 mittig in den vorhandenen Einsatz, Kopf liegt versenkt im Boden.",
                nacharbeit="Puck oben und unten in die Becher druecken (leichter Presssitz, 0,2 mm Uebermass)."),
    "22": dict(name="Steuerkasten", rot="flach", lage="Boden unten (offen nach oben)", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="20 % Gyroid", stuetzen="Nein",
               hinweis="Rev. 13a: 236 x 238 mm, fuellt das Bett fast ganz (Platte gerade, Rand vorher reinigen). Ueberhaenge entfernt: Deckelbloecke mit 45-Grad-Schraege zur Wand, Schlitz und Griffmulde am Rastarm mit 45-Grad-Decke, C14- und XT60-Tasche mit 45-Grad-Decke, USB-Oeffnung mit Spitzdach. Verbleibend nur noetige kurze Bruecken: Kabelbinder-Bruecken (3 mm), Senkungen im Boden, Oberkanten der Ausschnitte C14/XT60/GX16 (Passflaechen) und die 3-mm-Decke der Schienennut. C14-Feld 1,2 mm (Pruefteil 30B). "
                       "USB-Oeffnung 24 x 16 mm (vergroessert, B5a nicht gemessen). PETG verzieht bei grossen Flaechen: Bett 80 Grad, keine Zugluft.",
               nacharbeit="Gewindeeinsaetze M3 setzen (Netzteil, ESP32-Platine, DC/DC, Haube 28, Deckel). Rastarm vorsichtig gangbar machen."),
    "28": dict(name="Beruehrungsschutz 230 V", rot="kopf", lage="Oberseite unten", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="30 %", stuetzen="Nein",
               hinweis="Schlitze 3 mm (fingersicher). Rev. 13a: Laschen mit je zwei 45-Grad-Rippen (kopfueber gedruckt sonst frei haengend). Muss die 230-V-Klemmen und die C14-Rueckseite ganz abdecken.",
               nacharbeit="Mit 2 x M3 + Mutter unter dem Boden befestigen. Vor dem ersten Einschalten mit dem Finger pruefen: keine 230-V-Teile erreichbar."),
    "23A": dict(name="Kastendeckel ohne Display", rot="kopf", lage="Oberseite unten (Rippen oben)", schicht="0,20 mm",
                waende="4 (1,6 mm)", infill="20 % Gyroid", stuetzen="Nein",
                hinweis="Rev. 13: Deckel ohne Displayfeld fuer den Betrieb ueber die Weboberflaeche. Rippen 17 x 2 mm stehen senkrecht. "
                        "Spaeter durch 23 (mit Display) ersetzbar, gleiche Schrauben.",
                nacharbeit="Aufkleber \"230 V\" anbringen. 7 x M3 in die Einsaetze der Wandbloecke."),
    "01": dict(name="Einlaufmodul", rot="achse", lage="stehend, Diffusorflansch unten", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="15 %", stuetzen="Nein",
               hinweis="Rueckflansch auf 45-Grad-Stuetzkegel, Blechschulter mit 45-Grad-Unterseite. Naht in der Bohrung "
                       "auf die Linie der oberen Flanschbohrung (Einbaulage oben) malen, Scarf-Naht, Wulst abschaben. "
                       "Grosses Teil (ca. 518 g): Slicer-Vorschau pruefen.",
               nacharbeit="6 Einsaetze im Rueckflansch; Vorderflansch: 8 Durchgangsbohrungen, 2 Stiftbohrungen Ø3 nachbohren; "
                          "Dichtnut pruefen."),
    "02": dict(name="Spinner", rot="achse_umgekehrt", lage="stehend, Spitze oben", schicht="0,12 mm",
               waende="3 (1,2 mm)", infill="massiv (Wand 1,6 mm)", stuetzen="nur innen",
               hinweis="Baumstuetzen nur in der Kuppel (oberste ca. 30 %, Innenseite nicht sichtbar). Alternativ SLA.",
               nacharbeit="Stuetzen in der Kuppel entfernen, Senkungen pruefen."),
    # Rev. 11 (noch nicht freigegeben, keiner Platte zugeordnet)
    "06A": dict(name="Statorstueck", rot="achse_umgekehrt", lage="stehend, Trennflaeche unten (Schaufel-Hinterkanten auf dem Bett)",
                schicht="0,20 mm", waende="4 (1,6 mm)", infill="20 %, Leitschaufeln massiv", stuetzen="Nein",
                hinweis="Alle 13 Hinterkanten stehen plan auf dem Bett (0,8 mm breit): erste Schicht langsam, Bett sauber. "
                        "Dichtnut liegt unten offen, mit 45-Grad-Dach (keine Bruecke). Vorderflansch oben "
                        "auf 45-Grad-Stuetzkegel; Kopfauflagen der Vorderflansch-Schrauben sind kurze Bruecken (Ø7,2).",
                nacharbeit="Einsaetze: 6 Schraubenaugen Mantelstoss, 3 Nabe (Gewindestangen), 4 Motoradapter, 2 Staenderaugen; Nut entgraten."),
    "06B": dict(name="Heckstueck", rot="achse", lage="stehend, Trennflaeche unten, Gitterflansch oben",
                schicht="0,20 mm", waende="4 (1,6 mm)", infill="20 %, Kabelstrebe massiv", stuetzen="Nein",
                hinweis="Rev. 11 nach Platte 17: Gitterflansch auf 45-Grad-Stuetzkegel, Tasche nach hinten offen (kein Hohlraum). Kabelstrebe steht mit "
                        "einer 1,6 mm Rippe auf dem Bett und wird nach oben stromlinienfoermig breiter; Kabelkanal 5 mm mit rundem Dach. Hintere Staenderaugen "
                        "mit 45-Grad-Unterseite. Erste Schicht an der Rippe beobachten. Naht an die Kabelstrebe malen.",
                nacharbeit="Einsaetze: 6 Gitterflansch, 3 radial Heckkegel, 2 Staenderaugen; Kabel-Langloch und Hutzen frei machen."),
    "06D": dict(name="Zentrierhuelse Nabe", rot="achse", lage="stehend", schicht="0,20 mm", waende="massiv",
                infill="100 %", stuetzen="Nein", hinweis="", nacharbeit="Entgraten, in beide Senkungen probieren."),
    "07": dict(name="Motoradapter", rot="achse_umgekehrt", lage="liegend, Scheibe unten (Augen oben)", schicht="0,20 mm",
               waende="5 (2,0 mm)", infill="60 %", stuetzen="Nein",
               hinweis="Rev. 12 (20.12.2026): Augen 8 mm statt 3 mm hoch, Platz fuer die umgeloeteten Motorkabel; Motor und Laufrad sitzen dadurch 5 mm weiter vorn. Sitzt direkt unter dem Regler im Motor. Beim Probelauf Temperatur beobachten: ueber 60 Grad aus ASA oder SLS-PA12 nachfertigen.",
               nacharbeit="Motorschrauben jetzt ISO 4762 M3 x 16 (flache Senkung 1 mm auf der Rueckseite, greift 3 mm; nicht laenger!). Bohrung Ø6,2 fuer DS18B20 frei machen; der Fuehler muss jetzt 8 mm bis zur Motorunterseite ueberstehen. Senkungen entgraten."),
    "08": dict(name="Heckkegel", rot="achse", lage="stehend, Spitze oben", schicht="0,16 mm (auf Platte 0,12)",
               waende="3 (1,2 mm)", infill="massiv (Wand 1,6 mm)", stuetzen="Nein",
               hinweis="Parabelkontur, innen erst auf den letzten mm steiler als 45 Grad.", nacharbeit="Senkungen pruefen."),
    "14": dict(name="Klemmring Diffusor", rot="achse", lage="liegend, Fase unten", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein",
               hinweis="8 Augen fuer Einsaetze. Gegenflansch ist der handgezeichnete Auslass: Innen Ø150, aussen Ø190, 8 x Ø3,4 auf Lochkreis 172, 6 mm, plan.",
               nacharbeit="8 Einsaetze M3 setzen."),
    "16": dict(name="Aderkrone Diffusor", rot="achse", lage="stehend, Flansch unten, Bund oben", schicht="0,16 mm",
               waende="4 (1,6 mm)", infill="100 %", stuetzen="Nur in der Dichtnut (malen)",
               hinweis="Dichtnut 5,5 x 1,5 liegt unten auf dem Bett (Ringbrücke). Stützen nur in die Nut malen, Material Stütze und Kontaktschicht PLA über das AMS, Z-Abstand 0 (PLA haftet nicht an TPU). Rev. 11c: ohne Adern (Flansch und Bund, 11 mm hoch). Allein auf der Platte.",
               nacharbeit="PLA aus der Nut ziehen, Schaumstoffband 5 x 3 einkleben."),
    "18": dict(name="Daempferelement", rot="achse", abstand=10, lage="auf der Seite: Ringebenen waagerecht, Ringachse senkrecht", schicht="0,16 mm",
               waende="Ring 4 Bahnen (1,6 mm)", infill="100 %", stuetzen="Ja, PLA ueber das AMS, nur in den zwei Spalten zwischen den Ringen",
               hinweis="Rev. 11a (18.12.2026, Vorschlag Nutzer): auf der Seite gedruckt. Jede Schicht enthaelt den ganzen Ellipsenring, "
                       "die Biegespannung in den Ringflanken laeuft damit in der Schicht statt quer zu den Schichtfugen; Wand ueberall exakt 1,6 mm. "
                       "Ring 2 und 3 liegen ueber je 3 mm Luft: Stuetze Normal oder Baum, auch auf dem Modell, Stuetze und Kontaktschicht PLA, "
                       "Z-Abstand 0, Kontaktschicht dicht. Die Platten-Bohrungen liegen waagerecht und drucken ohne Stuetze. "
                       "Nach dem Klopftest (Spitzen unter 30 Hz) evtl. mit 1,2 mm Wand nachdrucken.",
               nacharbeit="PLA-Streifen aus den zwei Spalten zwischen den Ringen herausbrechen; Ringunterseiten kurz pruefen."),
    "15": dict(name="Klemmring Ventilator", rot="achse", lage="liegend, Fase unten", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="40 %", stuetzen="Nein", hinweis="8 mm hoch, Augen fuer Einsaetze.",
               nacharbeit="8 Einsaetze; 2 Stiftbohrungen Ø3 nachbohren, Stifte einpressen."),
    "17": dict(name="Aderkrone Ventilator", rot="achse", lage="stehend, Flansch unten, Bund oben", schicht="0,16 mm",
               waende="4 (1,6 mm)", infill="100 %", stuetzen="Nein",
               hinweis="TPU for AMS 68D, allein auf der Platte. Rev. 11c: ohne Adern (Flansch und Bund, 11 mm hoch).",
               nacharbeit="Stiftbohrungen Ø3 nachbohren."),
    "27": dict(name="Zugentlastung", rot="flach", lage="Grundplatte unten", schicht="0,20 mm", waende="3 (1,2 mm)",
               infill="100 %", stuetzen="Nein", hinweis="Buegel Ø9 wird ueberbrueckt.", nacharbeit="keine"),
    "11": dict(name="Pruefstueck Flansch", rot="achse", lage="liegend (flach, Fase unten)", schicht="0,20 mm", waende="3 (1,2 mm)",
               infill="20 %", stuetzen="Nein", hinweis="Testteil fuer Gewindeeinsaetze.",
               nacharbeit="Einsatz probeweise einschmelzen (Temperatur und Tiefe pruefen, bevor die grossen Teile drankommen)."),
    "19": dict(name="Zentrierlehre (Montagehilfe)", rot="achse", lage="stehend, Griffsteg unten", schicht="0,20 mm",
               waende="3 (1,2 mm)", infill="100 %", stuetzen="Nein", hinweis="PETG oder PLA.", nacharbeit="keine"),
    "20": dict(name="Ventilatortraeger", rot="flach", lage="liegend", schicht="0,20 mm", waende="4 (1,6 mm)",
               infill="40 %", stuetzen="Nein", hinweis="",
               nacharbeit="8 Gewindeeinsaetze M3: 4 Daempfer (unten), 4 Zugentlastungen (oben)."),
    "23": dict(name="Kastendeckel", rot="kopf", lage="Oberseite unten (Rippen oben)", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="30 % Gyroid oder Kubisch", stuetzen="Nein",
               hinweis="Rippen 17 x 2 mm stehen senkrecht.", nacharbeit="keine (Aufkleber \"230 V\")"),
    "29": dict(name="Fuss", rot="flach", abstand=12, lage="Kontaktflaeche (Riffelung) unten, Zapfen oben", schicht="0,16 mm",
               waende="massiv", infill="100 %", stuetzen="Nein",
               hinweis="TPU for AMS 68D. Brim 5 mm an jedem Fuss (Riffelung unten = kleine Haftflaeche). Platte entfetten, Texturplatte duenn Klebestift. Z-Hop beim Rueckzug 0,4 mm (Spirale), damit die Duese die Fuesse nicht verschiebt. Widerhaken am Zapfen 45 Grad angefast. Langsam drucken wie TPU ueblich.",
               nacharbeit="Brim mit dem Cutter abschneiden."),
    "31": dict(name="Einlaufduese (Einlaufschutz)", rot="achse", lage="stehend, Flansch unten",
               schicht="0,20 mm", waende="4 (1,6 mm)", infill="15 %", stuetzen="Nein",
               hinweis="PETG oder PLA. Nur fuer den Betrieb ohne Kanal (Probelauf). Die Ellipse oeffnet sich nach oben.",
               nacharbeit="8 Einsaetze im Flansch, 6 Einsaetze an der Stirn."),
    "33": dict(name="Not-Aus-Platte", rot="flach", lage="Unterseite unten", schicht="0,20 mm",
               waende="4 (1,6 mm), Rand 6 Linien (2,4 mm)", infill="40 % Gyroid oder Kubisch", stuetzen="Nein",
               hinweis="Senkungen 90 Grad an der Unterseite sind stuetzfrei. Schiene muss leicht in den Nutblock "
                       "des Kastens gleiten.", nacharbeit="Grat am Rastnocken entfernen."),
    "34": dict(name="Anschlussring", rot="achse", lage="Flansch unten (Stutzen nach oben)", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="100 %", stuetzen="Nein", hinweis="Wuelste mit 45-Grad-Flanken.",
               nacharbeit="Grat innen an der Flanschkante entfernen (liegt am Gitter an). Montage mit den 6 "
                          "Gitterschrauben, jetzt M3 x 12 ISO 4762."),
    "35": dict(name="Austrittsdiffusor vorn", rot="achse", lage="Muffe unten (Kegel waechst nach oben)",
               schicht="0,20 mm", waende="3 (1,2 mm)", infill="15 %", stuetzen="Nein",
               hinweis="Brim 5 mm (hohes, duennes Teil). Hoehe 182 mm, vor dem Druck die Slicer-Vorschau pruefen.",
               nacharbeit="6 Einsaetze M3 in den Teilungsflansch, Dichtband 5 x 3 in die Nut."),
    "36": dict(name="Austrittsdiffusor hinten", rot="achse", lage="Teilungsflansch unten", schicht="0,20 mm",
               waende="3 (1,2 mm)", infill="15 %", stuetzen="Nein", hinweis="Brim 5 mm empfohlen.",
               nacharbeit="Mit 6 x M3 x 10 ISO 4762 an Teil 35."),
    "37": dict(name="Diffusorsattel vorn", rot="flach", lage="Grundplatte unten (Steg steht)", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="30 % Gyroid oder Kubisch", stuetzen="Nein",
               hinweis="Laschen mit Langloch liegen flach auf dem Bett.", nacharbeit="2 Fuesse 29 einsetzen."),
    "38": dict(name="Diffusorsattel hinten", rot="flach", lage="Grundplatte unten (Steg steht)", schicht="0,20 mm",
               waende="4 (1,6 mm)", infill="30 % Gyroid oder Kubisch", stuetzen="Nein",
               hinweis="Wie 37.", nacharbeit="2 Fuesse 29 einsetzen."),
    "39": dict(name="Unterlegplatte", rot="flach", lage="liegend", schicht="0,20 mm", waende="massiv",
               infill="100 %", stuetzen="Nein", hinweis="1 mm dick, Loch Ø4,6.", nacharbeit="keine"),
}

# Platten: Titel, Material, [(Nr, Anzahl auf dieser Platte)]
PLATTEN = [
    (1, "Ventilatortraeger und Not-Aus-Platte", "PETG", [("20", 1), ("33", 1)]),
    # Platte 2 (Kastendeckel 23) am 11.12.2026 zurueckgezogen: Display wird integriert.
    (3, "Austrittsdiffusor vorn", "PETG", [("35", 1)]),
    (4, "Austrittsdiffusor hinten", "PETG", [("36", 1)]),
    (5, "Diffusorsaettel und Unterlegplatten", "PETG", [("37", 1), ("38", 1), ("39", 21)]),
    (6, "Anschlussring und Unterlegplatten", "PETG", [("34", 1), ("39", 19)]),
    (7, "Einlaufduese", "PETG oder PLA", [("31", 1)]),
    (8, "Zentrierlehre, Pruefstueck Flansch, Unterlegplatten", "PETG (Zentrierlehre auch PLA)",
     [("19", 1), ("11", 1), ("39", 8)]),
    # Platten 9 und 14 (nicht gedruckt) am 16.12.2026 in Platte 20 zusammengelegt
    # Freigabe 14.12.2026: Form haengt an keinem offenen Messwert (Sensitivitaetspruefung)
    (10, "Einlaufmodul", "PETG", [("01", 1)]),
    # Platte 11 (Stator-Heckmodul 06) am 15.12.2026 zurueckgezogen (nicht gedruckt): Stuetzen an Nabe und
    # Leitschaufeln noetig. Rev. 11: 06A/06B stuetzfrei, Freigabe folgt (Eintraege "06A".."06D" in T vorbereitet).
    (12, "Spinner und Heckkegel", "PETG (Spinner alternativ SLA)", [("02", 1), ("08", 1)]),
    (13, "Klemmring Ventilator und Zugentlastungen", "PETG", [("15", 1), ("27", 2)]),
    (15, "Fussplatte und Pruefteil C14", "PETG", [("21", 1), ("30", 1)]),
    # Freigabe 15.12.2026 (Rev. 11): 06A/06B haengen an keinem offenen Messwert; Insel-/Ueberhangpruefung 0 Fundstellen
    (16, "Statorstueck und Zentrierhuelse", "PETG", [("06A", 1), ("06D", 1)]),
    (18, "Heckstueck", "PETG", [("06B", 1)]),
    # Freigabe 16.12.2026: Motoradapter, D9 bestaetigt (Flash/Reverse nur zerlegt erreichbar), Motormasse gemessen
    (19, "Motoradapter und Klemmring Diffusor", "PETG", [("07", 1), ("14", 1)]),
    # 19.12.2026 (Rev. 11b): Platte 20 zweimal oben an den Adern fehlgeschlagen, Fuesse verrutscht -> TPU-Teile einzeln
    (20, "TPU: Aderkrone Ventilator", "TPU for AMS 68D", [("17", 1)]),
    # 16.12.2026: 14 und 16 freigegeben, der handgezeichnete Auslass passt sich an (Nutzerentscheidung). Daempfer 18 als Erstausfuehrung (Wand 1,6) dazu, der Klopftest entscheidet ueber einen Nachdruck.
    (21, "TPU: Aderkrone Diffusor", "TPU for AMS 68D", [("16", 1)]),
    # 17.12.2026: Warnschild 41 haengt an nichts; eigene Platte wegen Farbwechsel. Pruefteil 30B: in 30 rastete kein Feld.
    # 20.12.2026: 22 und 23 zusammengelegt, dazu 07 Rev. 12 (Augen 8 mm). Farbwechsel nur am Schild (Hoehenbereich am Objekt).
    (22, "Warnschild, Pruefteil C14 duenn, Motoradapter Rev. 12", "PETG (Schild gelb + schwarz per Hoehenbereich nur am Schild)", [("41", 1), ("30B", 1), ("07", 1)]),
    (24, "TPU: Fuesse", "TPU for AMS 68D", [("29", 16)]),
    (25, "TPU: Daempfer", "TPU for AMS 68D", [("18", 4)]),
    # 20.12.2026 (Rev. 13): Ringdaempfer 18 gekrochen -> Puck auf Druck zwischen PETG-Kappen
    (26, "Daempferkappen und Beruehrungsschutz 230 V", "PETG", [("18K", 8), ("28", 1)]),
    (28, "Steuerkasten", "PETG", [("22", 1)]),
    (29, "Kastendeckel ohne Display", "PETG", [("23A", 1)]),
    (27, "TPU: Daempferpucks", "TPU for AMS 68D", [("18P", 4)]),
    # Platte 17 (06B Heckstueck) am 15.12.2026 zurueckgezogen (nicht gedruckt): Kabelstrebe mit fast waagerechter
    # Unterseite (z 12 bis 16, 46 mm frei), Gitterflansch-Kegel mit geschlossenem Hohlraum. Neue Freigabe nach Korrektur.
]


def quelle(nr, ext):
    f = sorted(PARTS.glob(f"{nr}_*.{ext}"))
    assert f, (nr, ext)
    return f[0]


def drucklage(nr):
    m = trimesh.load(str(quelle(nr, "stl")))
    m.apply_transform(ROT[T[nr]["rot"]])
    if T[nr].get("rotz"):
        m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(T[nr]["rotz"]), [0, 0, 1]))
    m.apply_translation(-m.bounds[0])
    return m


def anordnen(items):
    """Einfache Regalpackung auf dem Bett. items: [(nr, mesh, anzahl)] -> [(nr, mesh_verschoben)]"""
    out = []
    x = y = EDGE
    zeile_h = 0.0
    grosse = sorted([i for i in items if i[2] == 1], key=lambda i: -i[1].extents[1])
    kleine = [i for i in items if i[2] > 1]
    for nr, m, _ in grosse:
        w, h = m.extents[:2]
        if x + w > BED - EDGE + 1e-6:
            x, y, zeile_h = EDGE, y + zeile_h + GAP, 0.0
        mm_ = m.copy(); mm_.apply_translation([x, y, 0]); out.append((nr, mm_))
        x += w + GAP; zeile_h = max(zeile_h, h)
    # kleine Teile in die freien Flaechen (Raster), Kollision gegen Quader der grossen Teile
    boxes = [o[1].bounds for o in out]
    for nr, m, n in kleine:
        w, h = m.extents[:2]
        sp = T.get(nr, {}).get("abstand", 4)   # mm Abstand, z. B. Platz fuer einen Brim
        gesetzt = 0
        yy = EDGE
        while yy + h <= BED - EDGE and gesetzt < n:
            xx = EDGE
            vorher = gesetzt
            while xx + w <= BED - EDGE and gesetzt < n:
                frei = all(xx + w + sp <= b[0][0] or xx - sp >= b[1][0] or yy + h + sp <= b[0][1] or yy - sp >= b[1][1]
                           for b in boxes)
                if frei:
                    mm_ = m.copy(); mm_.apply_translation([xx, yy, 0]); out.append((nr, mm_))
                    boxes.append(mm_.bounds); gesetzt += 1
                    xx += w + sp
                else:
                    xx += 4
            yy += (h + sp) if gesetzt > vorher else 4
        assert gesetzt == n, f"Teil {nr}: nur {gesetzt} von {n} passen"
    for nr, m in out:
        b = m.bounds
        assert b[1][0] <= BED + 1e-6 and b[1][1] <= BED + 1e-6, (nr, b)
    return out


def bild(layout, pfad):
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.add_patch(plt.Rectangle((0, 0), BED, BED, fill=False, lw=1.2, ec="#444"))
    farben = plt.cm.tab10.colors
    nrs = []
    for nr, m in layout:
        if nr not in nrs:
            nrs.append(nr)
        c = farben[nrs.index(nr) % 10]
        top = m.triangles[m.face_normals[:, 2] > 0.3][:, :, :2]
        ax.add_collection(PolyCollection(top, facecolors=[c], edgecolors="none", alpha=0.85))
        cx, cy = m.bounds.mean(axis=0)[:2]
        if m.extents[0] > 40:
            ax.text(cx, cy, nr, ha="center", va="center", fontsize=11, weight="bold", color="black")
    ax.set_xlim(-4, BED + 4); ax.set_ylim(-4, BED + 4); ax.set_aspect("equal")
    ax.set_xticks([0, 64, 128, 192, 256]); ax.set_yticks([0, 64, 128, 192, 256])
    ax.tick_params(labelsize=7); ax.set_title("Lage auf dem Bett (Draufsicht, 256 x 256 mm)", fontsize=9)
    fig.tight_layout(); fig.savefig(pfad, dpi=160); plt.close(fig)


def pdf(nummer, titel, material, inhalt, layout, ordner):
    pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    H1 = ParagraphStyle("h1", fontName="DVB", fontSize=16, leading=20, spaceAfter=2)
    H2 = ParagraphStyle("h2", fontName="DVB", fontSize=11, leading=14, spaceBefore=8, spaceAfter=3)
    P = ParagraphStyle("p", fontName="DV", fontSize=8.6, leading=11.4)
    S = ParagraphStyle("s", fontName="DV", fontSize=7.8, leading=10)
    png = ordner / "_layout.png"
    bild(layout, png)
    el = [Paragraph(f"Druckanweisung Platte {nummer}: {titel}", H1),
          Paragraph(f"Windkanal-Ventilator, {FREIGABE.get(nummer, (REV, DATUM))[0]}, freigegeben am {FREIGABE.get(nummer, (REV, DATUM))[1]}. Material: <b>{material}</b>. "
                    "Drucker Bambu Lab P2S oder gleichwertig (Bauraum 256 x 256 mm), Düse 0,4 mm.", P),
          Spacer(1, 4)]
    kopf = ["Nr", "Bauteil", "Anz.", "Lage auf dem Bett", "Schicht", "Wände", "Infill", "Stützen"]
    rows = [kopf]
    for nr, n in inhalt:
        t = T[nr]
        rows.append([nr, Paragraph(t["name"], S), str(n), Paragraph(t["lage"], S), t["schicht"],
                     Paragraph(t["waende"], S), Paragraph(t["infill"], S), t["stuetzen"]])
    tab = Table(rows, colWidths=[9 * mm, 36 * mm, 10 * mm, 42 * mm, 15 * mm, 26 * mm, 24 * mm, 14 * mm], repeatRows=1)
    tab.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "DVB", 8), ("FONT", (0, 1), (-1, -1), "DV", 8),
                             ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6ebf2")),
                             ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#999999")),
                             ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    el += [tab, Spacer(1, 6), Image(str(png), width=95 * mm, height=95 * mm)]
    el.append(Paragraph("Dateien", H2))
    el.append(Paragraph("<b>stl/</b>: je Bauteil eine Datei, bereits in Drucklage gedreht. Teile mit Anzahl über 1 "
                        "im Slicer vervielfachen. <b>stp/</b>: Konstruktion in Einbaulage, zum Nachmessen.", P))
    el.append(Paragraph("Hinweise je Bauteil", H2))
    for nr, _ in inhalt:
        t = T[nr]
        txt = t["hinweis"] or "keine"
        el.append(Paragraph(f"<b>{nr} {t['name']}</b>: {txt} <b>Nacharbeit:</b> {t['nacharbeit']}", P))
    el.append(Paragraph("Allgemein", H2))
    for s in ["Im Slicer <b>X-Y-Lochkompensation = 0</b> lassen. Die Schrumpfung ist im CAD schon vorgehalten.",
              "Die Teile haben an der Bettseite eine 0,4-mm-Fase gegen Elefantenfuß. Keine zusätzliche Kompensation.",
              "Überhänge sind aus der Geometrie abgeschätzt, nicht simuliert: vor großen Teilen die Slicer-Vorschau prüfen.",
              "Bett sauber, PETG mit Kleber oder Texturplatte nach Herstellerangabe. Erste Schicht langsam.",
              "Gewindeeinsätze M3 mit dem Lötkolben einschmelzen, senkrecht und bündig. Vorher am Prüfstück 11 üben."]:
        el.append(Paragraph("• " + s, P))
    el.append(Paragraph("Nach dem Druck", H2))
    el.append(Paragraph("Gedruckt am ____________  von ____________  Drucker ____________  Material/Farbe ____________", P))
    el.append(Spacer(1, 3))
    el.append(Paragraph("Danach in GitHub den Status der Teile in <b>docs/Bauteilstatus.md</b> von "
                        "<b>freigegeben</b> auf <b>gedruckt</b> setzen (mit Datum).", P))
    SimpleDocTemplate(str(ordner / f"Druckanweisung_Platte_{nummer:02d}.pdf"), pagesize=A4,
                      leftMargin=14 * mm, rightMargin=14 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
                      title=f"Druckanweisung Platte {nummer}", author="Windkanal-Projekt").build(el)
    png.unlink()


# Platten, die gedruckt sind: Ordner heisst dann Platte_N_gedruckt
# (Inhalt bleibt, damit nachdrucken moeglich ist).
GEDRUCKT = {1, 3, 4, 5, 6, 7, 8, 10, 12, 13, 15, 16, 18, 19, 20, 21, 22, 24, 25}


def ordnername(nummer):
    return f"Platte_{nummer:02d}_gedruckt" if nummer in GEDRUCKT else f"Platte_{nummer:02d}"


def main():
    # Nur erzeugte Inhalte ersetzen (PDF, stl/, stp/). Alles andere in den
    # Plattenordnern (z. B. gesliced .gcode.3mf vom Team) bleibt erhalten.
    OUT.mkdir(exist_ok=True)
    for nummer, titel, material, inhalt in PLATTEN:
        ordner = OUT / ordnername(nummer)
        for alt_ordner in (OUT / f"Platte_{nummer}", OUT / f"Platte_{nummer}_gedruckt", OUT / f"Platte_{nummer:02d}", OUT / f"Platte_{nummer:02d}_gedruckt"):
            if alt_ordner != ordner and alt_ordner.exists():
                if ordner.exists():
                    for f in alt_ordner.iterdir():
                        if not (ordner / f.name).exists():
                            shutil.move(str(f), ordner / f.name)
                    shutil.rmtree(alt_ordner)
                else:
                    alt_ordner.rename(ordner)
        ordner.mkdir(exist_ok=True)
        for sub in ("stl", "stp"):
            if (ordner / sub).exists():
                shutil.rmtree(ordner / sub)
            (ordner / sub).mkdir()
        for alt in ordner.glob("Druckanweisung_Platte_*.pdf"):
            alt.unlink()
        items = []
        for nr, n in inhalt:
            m = drucklage(nr)
            name = f"{nr}_{T[nr]['name'].split(' (')[0].replace(' ', '_')}"
            m.export(str(ordner / "stl" / f"{name}.stl"))
            shutil.copy(quelle(nr, "step"), ordner / "stp" / f"{name}.stp")
            items.append((nr, m, n))
        layout = anordnen(items)
        pdf(nummer, titel, material, inhalt, layout, ordner)
        print(f"Platte {nummer}: {titel} ({len(layout)} Teile)")
    z = ROOT / "druckfreigabe.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(OUT.rglob("*")):
            if f.is_file() and "_zurueckgezogen" not in f.parts and not f.name.endswith(".gcode.3mf"):
                zf.write(f, f.relative_to(OUT))
    print(z, z.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()

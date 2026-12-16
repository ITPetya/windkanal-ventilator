# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Zentrale Parameterdatei der Messeinrichtung (Etappe M1).

Alle Maße in mm, Winkel in Grad, Kräfte in N, Drücke in Pa. Jede Zahl, die
in einem Bauteilskript auftaucht, steht hier; die Skripte rechnen nur noch.
Begründungen stehen in docs/Konzept.md, die Abschnittsnummern sind
angegeben. Werte, die nicht belegt sind, tragen ANNAHME mit Nummer nach
docs/Konzept.md Abschnitt 13.

Koordinaten (global, Messeinrichtung):
  X  Strömungsrichtung, X = 0 an der Eintrittsflanschfläche der Messstrecke
  Y  waagerecht quer zur Strömung; Y = 0 Kanalmitte. Y ist die Richtung,
     in der die Wände den Auftrieb behindern (h in c/h) und in der der
     Auftrieb wirkt
  Z  senkrecht, Z = 0 Kanalachse; Spannweite des Profils liegt in Z.
     Tischplatte bei Z = -AXIS_HEIGHT

Diese Datei braucht nur die Standardbibliothek, damit das Prüfskript auch
ohne CadQuery läuft.
"""

import math

# ---------------------------------------------------------------------------
# 0. Herkunft und Schnittstellen zum Ventilatorprojekt
# ---------------------------------------------------------------------------
# Übernommen aus ../params/parameters.py bzw. docs/Schnittstellen.md
# Abschnitt 1 (F1 bis F9). Hier bewusst als Zahlenkopie, damit die
# Messeinrichtung ohne das Ventilatorpaket rechenbar bleibt; das Prüfskript
# vergleicht die Kopien mit dem Original, wenn es importierbar ist.
AXIS_HEIGHT = 169.0            # F5, Höhe der Kanalachse über dem Tisch
FLANGE_DIFFUSOR = dict(inner_d=150.0, outer_d=190.0, n_bolts=8, pcd=172.0,
                       thickness=6.0)                      # F1
SEAL = dict(tape=(5.0, 3.0), groove_w=5.5, groove_d=1.5, hole_margin=1.0)  # F2
FASTENER_M3 = dict(insert_hole_d=4.0, insert_length=5.7, insert_blind_depth=6.2,
                   clearance_hole_d=3.4, head_d=5.5)
MESH_STL = dict(tolerance=0.01, angular_deg=5.0)

# Bauraum des vorhandenen Druckers (Bambu Lab P2S)
BUILD_VOLUME = (256.0, 256.0, 256.0)
BUILD_MARGIN = 4.0             # mm Rand, den der Slicer für Skirt braucht

# ---------------------------------------------------------------------------
# 1. Betriebsdaten (Ergebnis von M0, scripts/konzept_rechnung.py)
# ---------------------------------------------------------------------------
RHO = 1.20                     # kg/m^3
NU = 1.516e-5                  # m^2/s
V_MAX = 30.1                   # m/s, Variante B, Rückgewinnungsgrad 0,70
Q_MAX = 542.0                  # Pa, Staudruck dazu
P_STAT_MS = -590.0             # Pa, statischer Druck in der Messstrecke
RE_WORK = 7.5e4                # Arbeits-Reynoldszahl (Konzept 15.3 N1)
CL_MAX = 1.3                   # ANNAHME 29, für die Lastfälle
CD_MAX = 0.30

# ---------------------------------------------------------------------------
# 2. Messstrecke (Konzept 9)
# ---------------------------------------------------------------------------
MS = dict(
    w=100.0,                   # Y, Wandabstand
    h=100.0,                   # Z, Spannweite
    length=280.0,              # gesamt
    n_modules=2,               # 280 > Bauraum 256, also zweiteilig
    corner_chamfer=1.0,        # Eckfase gegen die Eckgrenzschicht
    wall=4.0,                  # Grundwandstärke des Kanalrohrs
    boss=12.0,                 # örtliche Wandstärke an den Scheibentaschen
    step_max=0.2,              # zulässige Wandstufe am Übergang
)
MS["module_length"] = MS["length"] / MS["n_modules"]

# Flansch, an beiden Enden jedes Moduls gleich (Schnittstellen.md 2).
# Zentriert wird mit einem eingelegten Ring, nicht mit einem Bund: nur so
# sind beide Flanschseiten gleich und die Module tauschbar.
# Der Flansch ist in M1 kleiner geworden als in Schnittstellen.md
# angekündigt (132 statt 160 mm) und zentriert mit zwei Stiften statt mit
# einem Bund oder Ring. Gründe: 160 mm hätten je Flansch 109 cm3 Filament
# gekostet (vier Flansche = 545 g, mehr als die Kanalwände selbst), und
# zwischen Dichtnut und Lochkreis war bei 132 mm kein Platz für beides.
# Zwei Stifte Ø3 im Abstand 136 mm halten die Wandstufe unter 0,1 mm und
# sind damit besser als ein gedruckter Bund (Schnittstellen.md 2).
MS_FLANGE = dict(
    outer=132.0,               # quadratisch
    thickness=7.0,
    n_bolts=8,                 # 2 je Seite, Durchgangsloch; M3 x 25 mit Mutter
    bolt_rect=120.0,
    bolt_d=FASTENER_M3["clearance_hole_d"],
    groove_rect=108.0,         # Nutmitte; Nut 5,5 breit -> 51,25 bis 56,75
    dowel_d=3.1,
    dowel_depth=6.5,
    # Zwei Stifte diagonal, in den **Ecken** des Flansches. Rev. 2:
    # vorher stand hier dowel_pos = 48, also (+-48, +-48) - und das liegt
    # im Kanal (100 x 100, also |y| und |z| < 50). Die Bohrungen haben
    # deshalb nie Material getroffen: die Zentrierung war im Modell
    # vorhanden, am Teil aber nicht. Gefunden beim Entwurf des
    # Fanggitters, Nachweis in `pruefskript.py` ("Stiftloch ohne
    # Material"). Die Schrauben sitzen auf (+-30, +-60) und (+-60, +-30),
    # die Ecken sind also frei; bei (+-60, +-60) bleiben 6 mm zur
    # Flanschkante und 1,7 mm zur Dichtnut.
    dowel_at=((60.0, 60.0), (-60.0, -60.0)),
    cone=12.0,                 # 45-Grad-Stützkegel 132 -> 108, stützfrei
)

def flanschloecher(rect=None, n=8):
    """Die acht Flanschschrauben: zwei je Seite, auf +-rect/4 von der Mitte.

    Eine Stelle fuer alle: `scripts/_bau.py`, `scripts/masszeichnung.py`
    und `docs/Anforderungen_Messstrecke.md` (B3) muessen dieselben acht
    Punkte nennen. In den **Ecken** sitzt keine Schraube; dort sind die
    Zentrierstifte (`MS_FLANGE["dowel_at"]`).
    """
    assert n == 8, "nur 8 Schrauben vorgesehen"
    rect = MS_FLANGE["bolt_rect"] if rect is None else rect
    s_, q = rect / 2.0, rect / 4.0
    pos = []
    for v in (-q, q):
        pos += [(v, s_), (v, -s_), (s_, v), (-s_, v)]
    return pos


# Lage der Einbauten, gemessen von X = 0
X_MODEL = 70.0                 # Drehachse des Modells (= c/4), Mitte Modul A
X_TRAVERSE_TIP = 150.0         # Sondenspitze in Nullstellung (1,25 c hinter HK)
X_TRAVERSE_PIVOT = 250.0       # Drehachse des Traversenarms
X_TAP_REF = 16.0               # Wanddruckring 1 (Bezug für q)
X_TAP_WAKE = X_TRAVERSE_TIP    # Wanddruckring 2 (Statik an der Traverse)

# Wanddruckbohrungen: in der **rechten Seitenwand** auf Höhe der Kanalachse.
# Korrektur gegenüber Konzept 5: in Boden und Decke liegen die Taschen der
# Endscheiben (Ø81,2), dort ist keine Bohrung möglich. Die Seitenwand auf
# halber Spannweite ist aerodynamisch sogar der richtige Ort.
WANDDRUCK = dict(
    bore_d=0.6,                # Messbohrung, scharfkantig
    tube_d=1.6,                # Aufnahme für Messingröhrchen Ø1,5
    tube_depth=6.0,   # bleibt 2 mm Messbohrung, also l/d = 3,3
    n_ring=4,                  # je Ring: Decke, Boden, beide Seiten
    # Reihen für den Auftrieb ohne Waage (Frage 12): verschlossen vorbereiten
    row_n=12,
    row_x0=38.0,
    row_dx=8.0,                # 12 Bohrungen von 38 bis 126 mm, also
                               # von 0,55 c vor der Vorderkante bis
                               # 0,65 c hinter der Hinterkante
    row_z=0.0,                 # auf halber Spannweite
    wall_pad=(120.0, 24.0, 4.0),  # örtliche Verdickung der rechten Wand
)

# Fenster: rundes Loch Ø90 in einem flachen Feld der linken Wand. Rund,
# weil ein rundes Loch in einer senkrecht gedruckten Wand stützfrei ist
# (jede Schicht kragt nur wenig vor), und weil die Endscheibe Ø80 dadurch
# beim Profilwechsel hindurchpasst. Die Scheibe liegt von außen in einer
# Tasche und wird vom Unterdruck selbst gegen die Dichtung gezogen
# (590 Pa auf Ø90 = 3,8 N); die Schrauben halten sie nur bei stehendem
# Ventilator.
FENSTER = dict(
    hole_d=90.0,
    pane=(102.0, 102.0, 3.0),  # PMMA, quadratisch gesägt
    rebate_depth=3.1,
    pad=(120.0, 110.0),        # X, Z des flachen Feldes
    wall=8.0,                  # örtliche Wandstärke
    oring=(2.0, 96.0),         # Schnurstärke, Nutmitte-Durchmesser
    groove=(2.2, 1.2),
    frame_t=6.0,
    frame_hole_d=84.0,
    screw_x=56.0,
    screw_z=(-38.0, 0.0, 38.0),
)

# ---------------------------------------------------------------------------
# 3. Modell, Profilträger, Endscheiben (Konzept 4.4, 8)
# ---------------------------------------------------------------------------
# Aufnahme des Profils, in M1 neu gelöst.
#
# Konzept 8 wollte die Welle Ø8 durch die ganze Spannweite stecken und den
# Winkel über zwei Stifte auf r = 25 mm übertragen. Beides geht bei c = 40
# nicht: ein NACA 0012 ist bei c/4 nur 4,84 mm dick (die Welle bräuchte
# 8,2 mm), und auf r = 25 mm hinter der Achse ist das Profil 1,2 mm dick.
# Das war ein Rechenfehler im Konzept, nicht ein Fertigungsproblem.
#
# Neue Lösung, Arbeitsteilung zwischen zwei Elementen:
#   Moment   eine rechteckige **Zunge** 20 x 4,8 x 4 am Profilende greift
#            in eine Tasche in der Endscheibe, einseitig mit einer
#            Rändelschraube angedrückt (kein Spiel, Hebel 20 mm)
#   Biegung  zwei **Stahlstäbe Ø3** (Silberstahl) in Kanälen bei 25 % und
#            45 % Tiefe, durch die ganze Spannweite und 4 mm in beide
#            Endscheiben; EI steigt von 0,76 auf 2,43e6 Nmm2, die
#            Auslenkung an der unteren Scheibe fällt von 0,45 auf 0,145 mm
# Das Profil muss zum Wechsel nur 4 mm nach unten (in die Bodentasche)
# und kommt dann seitlich durch das Fenster Ø90 heraus.
PROFIL = dict(
    chord=40.0,                # entschieden (Konzept 3.3, Frage 1)
    span=MS["h"],
    te=0.6,                    # Hinterkantendicke, ANNAHME 19
    axis_rel=0.25,             # Drehachse bei c/4
    layer=0.12,                # Druckschicht des Profils
    zunge=(20.0, 4.4, 4.0),    # Länge in X, Dicke in Y, Höhe in Z
    zunge_x=15.0,              # Mitte der Zunge hinter der Drehachse, damit
                               # die Wellenbohrung Ø8,05 frei bleibt
    zunge_presse=0.05,         # Tasche = Zunge + 0,05 (Presssitz); daraus
                               # 0,05/20 = 0,14 Grad Winkelspiel
    stab_d=3.0,                # Silberstahl, 2 Stück je Profil
    stab_bohrung=3.15,
    stab_x_rel=(0.25, 0.40),   # Tiefenlage der Kanäle (Wand 0,85 und 0,75 mm)
    stab_ueberstand=4.0,       # ragt in jede Endscheibe
    example="NACA 0012",       # parametrisches Beispielprofil
    tc_example=0.12,
)
PROFIL_BIEGUNG = dict(e_petg=2000.0, e_stahl=210000.0)
PROFIL["x_le"] = X_MODEL - PROFIL["axis_rel"] * PROFIL["chord"]
PROFIL["x_te"] = PROFIL["x_le"] + PROFIL["chord"]

ENDSCHEIBE = dict(
    d=80.0,                    # hält den Spalt 20 mm von der Profilnase weg
    t=6.0,
    gap_radial=0.80,           # Spaltbudget, in M1 von 0,60 auf 0,80 erhöht:
                               # das Konzept hatte die Biegung des Profils
                               # selbst (0,145 mm an der unteren Scheibe)
                               # nicht im Budget. 0,80 mm an r = 40 sind
                               # 2 % des Radius und liegen 10 mm hinter der
                               # Hinterkante
    gap_axial=0.30,
    screw="M3 x 10 Rändelschraube",
    hub_slot=1.2,              # Klemmschlitz der oberen Scheibe
    hub_r=15.0,                # Länge des Schlitzes ab der Bohrung
    shaft_fit=8.05,
)
ENDSCHEIBE["pocket_d"] = ENDSCHEIBE["d"] + 2 * ENDSCHEIBE["gap_radial"]
ENDSCHEIBE["pocket_depth"] = ENDSCHEIBE["t"] + ENDSCHEIBE["gap_axial"]

# ---------------------------------------------------------------------------
# 4. Waage (Konzept 4.1, 4.2, 4.4)
# ---------------------------------------------------------------------------
ZELLE_500 = dict(l=80.0, w=12.7, h=12.7, fs_n=4.90, k_n_mm=10.0,
                 hole_d=4.2, hole_a=15.0)     # Bohrungsabstand je Seite
ZELLE_100 = dict(l=55.0, w=12.7, h=12.7, fs_n=0.98, k_n_mm=3.1,
                 hole_d=3.2, hole_a=10.0)

WAAGE = dict(
    # Der Hebelarm ist in M1 von 120 (Konzept) über 86 auf 70 mm
    # gefallen, weil Gehäuse (innen 112 x 100) und Motor keinen Platz
    # lassen. Folge für das Moment: u(c_m) steigt mit 1/arm, aus 0,77 %
    # werden 1,32 % Wiederholbarkeit. Das Ziel war 2 %.
    arm=70.0,                  # Abstand der beiden Auftriebszellen in X
    pendel_l=73.0,             # Pendellänge; k = m g / L = 0,161 N/mm,
                               # f = 1,8 Hz (Konzept 3.6). Kürzer als die
                               # 300 mm des Konzepts, weil sonst das Gehäuse
                               # 300 mm höher würde. Der Nebenpfad ist damit
                               # 5,2 % der Widerstandsachse (0,161 von 3,1
                               # N/mm). Er ist linear und steckt in der
                               # Gewichtskalibrierung, verschlechtert aber
                               # die Auflösung um diesen Faktor.
    pendel_d=0.5,              # Stahldraht
    pendel_n=4,
    pendel_x=30.0,             # Aufhängepunkte, relativ zur Modellachse
    pendel_y=25.0,
    zugstab_d=6.0,             # zwei Stäbe vom Querhaupt zum Festrahmen
    zugstab_x=43.0,            # Lage relativ zur Modellachse
    zugstab_y=-40.0,           # außen neben der Rückplatte: dort kreuzen
                               # die Stäbe weder Welle noch Zellen noch Motor
    zugstab_n=2,
    # Stabgelenke: Ø0,6 x 20 statt Ø1 x 40. Querfederrate gleich
    # (k ~ d^4/L^3: 0,6^4 * 2^3 = 1,04), axial immer noch 2970 N/mm
    # gegen 20 N/mm der Zelle, Knicklast 33 N gegen 5 N Last. Der kurze
    # Stab spart 20 mm in Y, und genau die fehlten im Gehäuse.
    stab_d=0.6,
    stab_l=30.0,               # 30 statt 20: so bleiben die Zellen 4 mm von
                               # der Modellwelle weg (quer 0,58 N/mm,
                               # axial 1980 N/mm, Knicklast 14,6 N)
    # Anschlag (M1, einfacher als im Konzept): die Kopfplatte des
    # Messrahmens läuft mit einer Bohrung Ø6,4 auf dem vorderen Zugstab
    # Ø6. Das begrenzt den Weg in **jeder** waagerechten Richtung auf
    # 0,20 mm, mit einem Teil und ohne Justage. Kräfte am Anschlag:
    # 4,0 N auf der Auftriebsachse (von 9,8 N Nennlast) und 0,62 N auf
    # der Widerstandsachse (von 0,98 N).
    stop=0.20,
    stop_bohrung=6.4,
    stop_lose=7.0,             # hintere Bohrung, nur gegen Verdrehen
    bearing="608",             # 8 x 22 x 7
    bearing_od=22.0,
    bearing_w=7.0,
    bearing_a=60.0,            # Lagerabstand auf der Modellwelle
    frame=(80.0, 60.0, 10.0),  # Rückplatte des Messrahmens (X, Y, Dicke)
    frame_h=122.0,             # Höhe des Messrahmens (Lager, Rad, Geber)
    frame_x=(30.0, 110.0),     # Rückplatte in X
    bock=(34.0, 12.0),         # Lagerbock: Breite in X, Höhe in Z
    daempfer_gap=1.5,          # Luftspalt Magnet gegen Aluminiumblech
    # Anordnung der drei Zellen (M1). Die beiden Auftriebszellen liegen
    # in X, messen in Y und sitzen auf zwei Höhen, damit sich ihre
    # 80 mm langen Körper nicht überlappen; dadurch sind beide
    # Stabgelenke gleich lang (40 mm) und der Nebenpfad ist symmetrisch.
    rueckplatte_y=(-30.0, -22.0),
    zelle_y=(8.0, 24.0),       # Y der beiden Auftriebszellen. Verschieden,
                               # weil der Sockel der oberen Zelle sonst die
                               # untere kreuzt. Die Anlenkaugen sind
                               # entsprechend lang, damit beide Stabgelenke
                               # 30 mm lang bleiben.
    zelle_lift_z=(114.0, 132.0),
    # Die Widerstandszelle steht senkrecht und misst in X; sie sitzt
    # außen neben der Rückplatte, wo sonst nichts ist.
    zelle_drag=(60.35, -45.0, 110.0),  # X, Y, Z der Einspannung
    lug_y=(-22.0, -6.0),       # Y der beiden Anlenkpunkte am Messrahmen
    lug_x=(35.0, 105.0),       # Anlenkpunkte der Auftriebsachse in X
    lug_drag=(96.7, -38.65, 165.0),   # X, Y, Z der Widerstandsanlenkung;
                               # Y ist die Mittelebene der stehenden
                               # Widerstandszelle, X ihr freies Ende plus
                               # 30 mm Stabgelenk
    fest_z=(100.0, 110.0),     # Festrahmenplatte
    fest_outer=(100.0, 92.0),  # X, Y der Ringplatte
    fest_slot=(84.0, 12.0),    # Durchlass für die Rückplatte (X, Y)
    fest_oeffnung=(44.0, 42.0),
)
WAAGE["masse_kg"] = 1.2        # ANNAHME 9

LABYRINTH = dict(
    bore_d=9.0,                # Welle Ø8, Radialspalt 0,5 (Konzept 3.8)
    length=40.0,
    n_chambers=4,
    chamber_w=5.0,
    chamber_d=2.0,
    outer_d=24.0,
    seat_d=24.2,               # Sitz in der Decke
)

GEHAEUSE = dict(
    outer=(120.0, 108.0),      # X, Y; passt auf die Deckenverdickung
    inner=(112.0, 100.0),      # X, Y
    wall=4.0,                  # 590 Pa von außen geben 0,086 mm
                               # Durchbiegung der größten Wand; der Abstand
                               # zur Waage ist 8 mm (Konzept 3.8, A1)
    rib=(3.0, 8.0),            # Dicke, Höhe
    clearance=5.0,             # Freiraum zu bewegten Teilen
    n_shells=2,
    lid_t=8.0,
    window=(70.0, 70.0, 3.0),  # Sichtfenster im Deckel
    seal_groove=(SEAL["groove_w"], SEAL["groove_d"]),
    base_flange=18.0,          # nach innen gezogener Fußflansch der Schale
    groove_rect=(90.0, 78.0),  # Nutmitte auf der Deckenverdickung
    bolt_rect=(108.0, 96.0),   # 8 Einsätze in der Decke, außerhalb der Nut
    joint_flange=10.0,         # nach außen gezogener Flansch am Schalenstoß
    bush_boss=(44.0, 6.0),     # Verdickung der Decke um die Labyrinthbuchse
    bush_bolt_r=15.0,
    vent_hose_d=8.0,           # Entlastungsschlauch
    sleeve_wire_d=4.0,         # Durchführung der Pendeldrähte im Deckel
    sleeve_rod_d=14.0,         # Durchführung der Zugstäbe Ø6 im Deckel
    sleeve_t=0.3,              # Silikonfolie darüber
    n_bolts=8,
)

# Das Portal trägt den Festrahmen der Waage. Es ist der einzige Teil der
# Messeinrichtung, der **nicht** gedruckt wird: zwei Aluminiumprofile
# 30 x 60 (Nutprofil, Baumarkt oder Motedis, etwa 25 Euro mit Zubehör).
# Begründung: gedruckt wären für die gleiche Steifigkeit 1,1 kg Filament und
# 20 h Druckzeit nötig, und die Nachgiebigkeit des Portals geht direkt in
# das Spaltbudget der Endscheiben ein (Konzept 4.4).
#   E I (Alu 30x60, I_y = 9 cm^4)  = 6,3e9 N mm^2
#   E I (PETG 30x60 hohl, 3 mm)    = 8,2e8 N mm^2, also 7,7-fach weicher
#
# Rev. 3 (Bauplan Stufe 1): vier Beine statt zwei. Bis Rev. 2 standen
# zwei Profile bei X = 80, Y = +-100. Das linke stand damit 6 mm vor dem
# Fenster 104 (Fenster X 25 bis 115, Profil X 65 bis 95) und verdeckte
# dessen Mitte: kein Profilwechsel durch das Fenster, keine
# Kalibrierschnur in Y, keine Kamera. Dazu lagen die M8-Bohrungen des
# Querhaupts bei X = 70, also 10 mm neben den Kernbohrungen der Profile,
# und die Streben 116 bei X = -10 und 150 berührten die Profile nicht.
# Die Streben zeigen, wo die Beine hingehören: jetzt stehen vier Profile
# bei X = -10 und X = 150, Y = +-100, die Streben verbinden je ein Paar,
# und vor dem Fenster sind X 5 bis 135 frei (Entscheidungen E32).
PORTAL = dict(
    profil=(30.0, 60.0),       # X, Y
    laenge=447.0,   # Oberkante genau an der Unterkante des Querhaupts
    e_alu=70000.0,
    i_y=90000.0,               # mm^4, Biegung in Y (Auftriebsrichtung)
    i_x=30000.0,               # mm^4, Biegung in X (Widerstandsrichtung)
    y_leg=100.0,               # Abstand der Profilmitten von der Kanalmitte;
                               # innen bleiben 4 mm Luft zum Flansch der
                               # Messstrecke (132 breit), außen bleibt das
                               # Querhaupt mit 244 mm im Bauraum 256
    x_legs=(-10.0, 150.0),     # vor und hinter dem Fenster, +-80 um X_MODEL
    n_legs=4,
    kern_y=15.0,               # Kernbohrungen des Profils 30 x 60 bei +-15
    fuss=(70.0, 80.0, 12.0),   # X, Y, Dicke der Fußplatte
    fuss_y=(60.0, 140.0),      # |Y| der Fußplatte: 5 mm Luft zu Teil 125
    fuss_hoehe=30.0,           # Köcher um das Profil
    querhaupt=(190.0, 244.0, 8.0),    # X, Y, Plattendicke
    querhaupt_rippe=(10.0, 14.0),     # Breite, Höhe der Rippen
    querhaupt_steg=25.0,
)

# ---------------------------------------------------------------------------
# 5. Winkelantrieb (Konzept 7)
# ---------------------------------------------------------------------------
SCHNECKE = dict(
    modul=1.0,
    z_rad=20.0,                # 1:20
    d_schnecke=14.0,           # Teilkreis der Schnecke
    gaenge=1,
    breite_rad=10.0,
    laenge_schnecke=26.0,
    schaft_d=6.0,
    druckwinkel=20.0,
    kopfspiel=0.0,
    # Vereinfachung: das Rad ist nicht gehobelt, sondern als Stirnrad mit
    # geraden Trapezflanken gedruckt und anschließend mit dem
    # Außendurchmesser der Schnecke ausgekehlt (Ø16,4 quer über die
    # Zahnbreite). Das gibt Linienberührung statt Punktberührung, ohne
    # Wälzfräser. Zulässig, weil das Moment nur 2 mNm ist und der
    # Absolutgeber den wirklichen Winkel misst, nicht die Schnecke.
    kehlung=16.4,
)
SCHNECKE["lead"] = math.pi * SCHNECKE["modul"] * SCHNECKE["gaenge"]
SCHNECKE["lead_angle"] = math.degrees(math.atan(
    SCHNECKE["lead"] / (math.pi * SCHNECKE["d_schnecke"])))
SCHNECKE["d_rad"] = SCHNECKE["modul"] * SCHNECKE["z_rad"]
SCHNECKE["achsabstand"] = (SCHNECKE["d_rad"] + SCHNECKE["d_schnecke"]) / 2.0

# Winkelantrieb: NEMA14 statt NEMA17. Begründung: der Motor sitzt im
# Waagengehäuse (sein Reaktionsmoment muss eine innere Kraft bleiben), und
# das Gehäuse ist durch die Breite der Messstrecke auf 108 mm begrenzt.
# Das nötige Moment ist winzig: 9,1 mNm Nickmoment durch 20 (Getriebe) plus
# Lagerreibung, also unter 2 mNm gegen 100 mNm Haltemoment.
MOTOR = dict(typ="NEMA14", body=(35.2, 35.2, 28.0), shaft_d=5.0,
             bolt_pcd=26.0, bolt_d=3.1, flange_boss_d=22.0, step_deg=1.8,
             haltemoment_nm=0.10,
             # Rev. 3: Motor um 45 Grad um seine Achse gedreht. In der
             # alten Lage waren drei der vier Schraubenköpfe vom oberen
             # Lagerbock und von der oberen Rippe verdeckt (Prüfskript
             # Block 8). Gedreht liegen die Schrauben auf 0, 90, 180 und
             # 270 Grad, also 18,4 mm über, unter, vor und hinter der Achse.
             drehung_grad=45.0,
             schraube_kopf=(5.6, 3.0))         # Ø und Höhe des Kopfes, ISO 4762
MOTOR_TRAVERSE = dict(typ="NEMA17", body=(42.3, 42.3, 40.0), shaft_d=5.0,
                      bolt_pcd=31.0, bolt_d=3.4, step_deg=1.8)
GEBER = dict(typ="AS5048A", board=(20.0, 20.0, 1.6), magnet_d=6.0,
             magnet_h=2.5, air_gap=1.0)
ALPHA = dict(min=-10.0, max=20.0, step=1.0, resolution=0.09)

# Senkrechte Kette über der Messstrecke (alles global, Z = 0 Kanalachse)
Z_CEIL = MS["h"] / 2.0                          # innere Deckenfläche, +50
Z_BOSS_TOP = Z_CEIL + MS["boss"]                # Außenfläche der Verdickung, +62
Z_POCKET = Z_CEIL + ENDSCHEIBE["pocket_depth"]  # Taschenboden, +56,3
Z_BUSH_TOP = Z_POCKET + LABYRINTH["length"]     # Oberkante Labyrinthbuchse
Z_BEARING_1 = 100.0                             # unteres Lager 608
Z_BEARING_2 = Z_BEARING_1 + WAAGE["bearing_a"]  # oberes Lager
Z_WHEEL = Z_BEARING_2 + 22.0                    # Schneckenrad über dem Lager
Z_ENCODER = Z_WHEEL + 12.0                      # Geberplatine
Z_FRAME_BOT = Z_BEARING_1 - 5.0
Z_FRAME_TOP = Z_FRAME_BOT + WAAGE["frame_h"]
Z_SHELL_JOINT = 170.0                           # Stoß der beiden Schalen
Z_LID = 275.0                                   # Unterkante Gehäusedeckel
Z_CROSSHEAD = Z_LID + GEHAEUSE["lid_t"] + 7.0   # Unterkante Querhaupt
assert abs(Z_CROSSHEAD - Z_FRAME_TOP - WAAGE["pendel_l"]) < 1e-9
Z_SHAFT_TOP = Z_ENCODER - GEBER["magnet_h"] if False else Z_ENCODER - 2.0
Z_SHAFT_BOT = -(Z_CEIL + ENDSCHEIBE["t"])       # Ende in der unteren Scheibe

# ---------------------------------------------------------------------------
# 6. Nachlauftraverse (Konzept 5)
# ---------------------------------------------------------------------------
TRAVERSE = dict(
    radius=100.0,
    sweep=13.0,                # +- Grad, ergibt +- 22,5 mm in Y
    probe_od=1.2,
    probe_id=0.6,
    probe_len=25.0,
    arm=(12.0, 8.0),           # Verkleidungsquerschnitt (Dicke, Tiefe)
    shaft_d=6.0,
    bearing="686",             # 6 x 13 x 5, zwei Stück
    bearing_d=13.0,
    bearing_h=5.0,
    oring=(10.0, 2.0),         # Innendurchmesser, Schnurstärke
    bore_d=10.4,
    schlitz=(60.0, 4.0),       # Schlitz im Deckel für den Hebel (Länge, Breite)
)
TRAVERSE["sweep_y"] = TRAVERSE["radius"] * math.sin(math.radians(TRAVERSE["sweep"]))
TRAVERSE["sweep_x"] = TRAVERSE["radius"] * (1 - math.cos(math.radians(TRAVERSE["sweep"])))

# ---------------------------------------------------------------------------
# 7. Kalibrierung, Fangsicherung, Einlegeschalen (Konzept 4.3, 3.7, 3.3)
# ---------------------------------------------------------------------------
KALIBRIER = dict(arm_steps=(0.0, 50.0, 100.0), rolle="Kugellager 683",
                 schnur_d=0.2, kreuz=(80.0, 80.0, 8.0),
                 gewicht_auftrieb_g=510.0, gewicht_widerstand_g=15.0,
                 gewicht_moment_g=31.0)

# Fanggitter (Konzept 3.7, Rev. 2). Aus dem Klemmring am Diffusoraustritt
# (Ø150) ist ein eigenstaendiges Zwischenteil mit dem Flanschbild der
# Handteile geworden: es sitzt zwischen dem Austrittsflansch der
# Messstrecke (oder der Versuchskammer) und dem Auslass und bleibt beim
# Tausch drin. Preis dieser Verlegung: der Staudruck am Gitter steigt von
# 0,32 q_ms auf 1,0 q_ms, der Druckverlust von 19 auf 75 Pa und die
# Hoechstgeschwindigkeit sinkt von 30,1 auf 28,6 m/s
# (scripts/konzept_rechnung.py, Abschnitt 7).
FANG = dict(
    draht_d=1.2, masche=22.0,        # Gewebe Normalbetrieb (Kaufteil)
    draht_d_stark=1.6, masche_stark=25.0,   # starke Einlage fuer die Kammer
    rahmen_t=12.0,                   # Teil 123, x = 280 .. 292
    platte_t=8.0,                    # Teil 126, x = 292 .. 300
    falz_rect=108.0,                 # Mitte der Falznut (also +-54)
    falz_w=3.6,                      # nimmt Gewebe bis Ø1,6 (Dicke 2 d)
    falz_tiefe=8.0,                  # Falzhoehe des Gewebes
    gewebe_rect=124.0,               # Zuschnitt: 124 x 124, Falz bei +-54
    tasche_rect=112.0,               # Tasche in Teil 126 fuer die Gewebedicke
    tasche_t=3.4,                    # Dicke des Gewebes 2 x 1,6 plus Luft
    flachdichtung_t=1.0,             # Flachdichtung zwischen 123 und 126
)

SCHALE = dict(thickness=12.5, length=MS["length"], height=MS["h"],
              h_reduced=75.0)

# ---------------------------------------------------------------------------
# 7a. Stufe 1 des Bauplans: Waage auf dem Tisch (docs/Bauplan.md)
# ---------------------------------------------------------------------------
# Schnurhöhe: Mitte der Dyneema-Schnur in den Kerben des Kalibrierkreuzes
# (Kerbengrund bei kt/2 - 1,5 = 2,5 mm über der Kanalachse, Schnur 0,2).
KAL_SCHNUR_Z = KALIBRIER["kreuz"][2] / 2.0 - 1.5 + KALIBRIER["schnur_d"] / 2.0

# Wellensperre (Teil 127): ersetzt in Stufe 1 das Schneckenrad. Nabe auf
# der Welle an der Stelle des Rades, Arm zum Außenlagerbock der Schnecke,
# Zapfen in dessen Lagersitz Ø13. Verbindet Welle und Messrahmen, also
# eine innere Kraft wie später der Schneckentrieb; kein Nebenpfad.
WELLENSPERRE = dict(nabe_d=20.0, hoehe=13.0, zapfen_d=12.9, zapfen_l=6.0,
                    ohr=(16.0, 12.0), schlitz=1.2)

# Anschlagjoch (Teil 136): trägt die zwei Augen auf den Zugstäben
# (Anschlag 0,20 mm und Verdrehsicherung) und das Auge der
# Widerstandsanlenkung. Bis Rev. 2 waren sie Teil des Messrahmens 113 und
# ragten 16 mm unter dessen Rückplatte; so war 113 nicht druckbar.
# Drei Schrauben M3 in Einsätze der Rückplatte.
ANSCHLAGJOCH = dict(dicke=4.0, z_leiste=(203.0, 217.0),
                    schrauben=((55.0, 212.0), (85.0, 212.0), (96.7, 182.0)))

# Umlenkrolle: Kugellager 683 (3 x 7 x 3) in einem gedruckten Laufrad
# (Teil 129) auf einer Schraube M3 als Achse. Die Schnur liegt im
# Rillengrund; dessen Oberkante liegt auf KAL_SCHNUR_Z.
ROLLE = dict(lager="683", lager_d=7.0, lager_b=3.0, achse_d=3.0,
             rille_d=11.0, rand_d=13.0, breite=4.0, spiel=0.5, wange=3.0)
ROLLE["achse_z"] = KAL_SCHNUR_Z - KALIBRIER["schnur_d"] / 2.0 - ROLLE["rille_d"] / 2.0

# Rollenleiste (Teil 128, 2 Stück): an den Außenflächen der zwei Beine
# einer Seite, Rollen für Kräfte in Y bei X = 70 -+ 20 und -+ 40 (die
# Kerben des Kreuzes). Die Lage folgt aus den Beinen, also aus den
# Bohrungen des Querhaupts: keine Ausrichtung auf dem Tisch nötig.
ROLLENLEISTE = dict(y0=PORTAL["y_leg"] + PORTAL["profil"][1] / 2.0,   # 130
                    dicke=12.0, z=(-46.0, -20.0),
                    rollen_x=tuple(X_MODEL + d for d in (-40.0, -20.0, 20.0, 40.0)),
                    achse_y=140.0, schraube_z=-33.0)

# Rollenhänger (Teil 130, 2 Stück): auf den Streben 116 bei X = 150 und
# X = -10, Rollen für Kräfte in X bei Y = -+ 20 und -+ 40.
ROLLENHAENGER = dict(achse_x_abstand=30.0,          # Achse 30 mm vor der Strebenmitte
                     rollen_y=(-40.0, -20.0, 20.0, 40.0),
                     traeger_z=(-20.0, -12.0), band_y=50.0, band_t=6.0)

# Gewichtsträger (Teil 131, 4 Stück): Schale mit Stift, Eigenmasse wird
# gewogen und gehört zur Last.
GEWICHTSTRAEGER = dict(schale_d=30.0, schale_h=16.0, wand=1.6, boden=2.0,
                       stift_d=4.5, stift_h=46.0, oese_d=1.8)

# ---------------------------------------------------------------------------
# 7b. Stufe 6 des Bauplans: Sichtbarmachung (docs/Bauplan.md, Stufe 6)
# ---------------------------------------------------------------------------
# Rauchsonde: Messingrohr 2 x 0,25 durch einen Anschluss in der rechten
# Wand von Modul A (gegenüber dem Fenster), stromauf des Modells. Das Rohr
# läuft in Y bei z = port_z, steigt am Ende senkrecht auf die Höhe der
# Beobachtung und biegt in Strömungsrichtung. Ohne Sonde steckt ein
# Blindstift Ø2 bündig in der Bohrung.
RAUCHSONDE = dict(port_x=30.0, port_z=-30.0, rohr_d=2.0, rohr_innen=1.5,
                  bohrung_d=2.1, pad=(22.0, 32.0, 8.0),       # X, Z, Dicke in Y
                  schraube_dz=11.0, fuehrung_t=10.0, oring=(1.0, 4.2),
                  steig=30.0, spitze=6.0, biegeradius=4.0,
                  v_max=10.0)                                  # m/s im Rauchbetrieb

# Wollfäden (Tufts): Lehre zum Anzeichnen der Klebestellen auf der dem
# Fenster zugewandten Profilseite (Teil 133).
TUFT = dict(laenge=8.0, xc=(0.10, 0.30, 0.50, 0.70),
            z=(-35.0, -21.0, -7.0, 7.0, 21.0, 35.0),           # Reihen 1 und 3
            z_versetzt=(-28.0, -14.0, 0.0, 14.0, 28.0),        # Reihen 2 und 4
            lehre_t=1.6, lehre_spalt=0.15, loch_d=1.2, lehre_h=90.0)

# Kamera und Licht durch Fenster 104 (Teile 134, 135)
KAMERA = dict(bruecke_z=(-104.0, -84.0), bruecke_t=12.0, schraube_z=-94.0,
              arm_x=(55.0, 85.0), arm_y=-205.0, arm_z=(-104.0, -92.0),
              stativ_d=6.6)                                    # 1/4-20 UNC
LEUCHTE = dict(neigung=35.0, breite=12.0, laenge=120.0, t=5.0)

# ---------------------------------------------------------------------------
# 8. Düse (vorgezogen aus M5, Konzept 6)
# ---------------------------------------------------------------------------
DUESE = dict(
    contraction=6.25,
    inlet=250.0,               # Beruhigungskammer 250 x 250
    outlet=MS["w"],
    length=250.0,              # etwa Eintrittsseite (Bell/Mehta)
    x_match=0.5,               # Lage des Wendepunkts
    kammer_sonde=dict(tube_d=3.0, wall=0.5, x_behind_screen=60.0),
)


def duese_kontur(n=41):
    """Düsenkontur nach Bell/Mehta (NASA CR-177488): Polynom 5. Ordnung
    mit Wendepunkt bei x/L = x_match, Steigung und Krümmung an beiden
    Enden null. Rückgabe [(x, halbe Seitenlänge)].

      H(xi) = H1 - (H1 - H2) * f(xi)
      f(xi) = 6 xi^5 - 15 xi^4 + 10 xi^3            (x_match = 0,5)

    Für x_match != 0,5 wird die in der Quelle angegebene Form mit zwei
    Polynomen verwendet; hier wird nur 0,5 gebraucht und geprüft.
    """
    assert abs(DUESE["x_match"] - 0.5) < 1e-9, "nur x_match = 0,5 belegt"
    h1 = DUESE["inlet"] / 2.0
    h2 = DUESE["outlet"] / 2.0
    pts = []
    for i in range(n):
        xi = i / (n - 1.0)
        f = 6 * xi ** 5 - 15 * xi ** 4 + 10 * xi ** 3
        pts.append((xi * DUESE["length"], h1 - (h1 - h2) * f))
    return pts


# ---------------------------------------------------------------------------
# 9. Bauteilliste
# ---------------------------------------------------------------------------
# process: FDM; material: PETG (steif, zäh, 590 Pa Unterdruck) oder PLA
# (steifer, besser für das Profil und Maßhaltigkeit, aber kriecht).
PARTS = [
    dict(nr=101, name="Messstreckenmodul_A", process="FDM", material="PETG", qty=1),
    dict(nr=102, name="Messstreckenmodul_B", process="FDM", material="PETG", qty=1),
    dict(nr=103, name="Fluchtlehre", process="FDM", material="PETG", qty=1),
    dict(nr=104, name="Fensterrahmen", process="FDM", material="PETG", qty=2),
    dict(nr=105, name="Nullwinkellehre", process="FDM", material="PLA", qty=1),
    dict(nr=106, name="Endscheibe_oben", process="FDM", material="PETG", qty=1),
    dict(nr=107, name="Endscheibe_unten", process="FDM", material="PETG", qty=1),
    dict(nr=108, name="Beispielprofil", process="FDM", material="PLA", qty=1),
    dict(nr=109, name="Labyrinthbuchse", process="FDM", material="PETG", qty=1),
    dict(nr=110, name="Gehaeuse_Unterschale", process="FDM", material="PETG", qty=1),
    dict(nr=111, name="Gehaeuse_Oberschale", process="FDM", material="PETG", qty=1),
    dict(nr=112, name="Gehaeuse_Deckel", process="FDM", material="PETG", qty=1),
    dict(nr=113, name="Messrahmen", process="FDM", material="PETG", qty=1),
    dict(nr=114, name="Festrahmen", process="FDM", material="PETG", qty=1),
    dict(nr=115, name="Portalfuss", process="FDM", material="PETG", qty=4),
    dict(nr=116, name="Portalstrebe", process="FDM", material="PETG", qty=2),
    dict(nr=117, name="Portalquerhaupt", process="FDM", material="PETG", qty=1),
    dict(nr=118, name="Schneckenrad", process="FDM", material="PETG", qty=1),
    dict(nr=119, name="Schnecke", process="FDM", material="PETG", qty=1),
    dict(nr=120, name="Traversenarm", process="FDM", material="PETG", qty=1,
         note="Hebel im Kanal, Sondenhalter"),
    dict(nr=121, name="Traversenlager", process="FDM", material="PETG", qty=1),
    dict(nr=122, name="Kalibrierkreuz", process="FDM", material="PETG", qty=1),
    dict(nr=123, name="Fanggitter_Rahmen", process="FDM", material="PETG", qty=1,
         note="Zwischenteil, haelt das Gewebe im Falz"),
    dict(nr=124, name="Einlegeschale", process="FDM", material="PETG", qty=4),
    dict(nr=125, name="Fuss_Messstrecke", process="FDM", material="PETG", qty=2),
    dict(nr=126, name="Fanggitter_Klemmplatte", process="FDM", material="PETG",
         qty=1, note="Zwischenteil, klemmt das Gewebe gegen 123"),
    # Bauplan Stufe 1 (Waage auf dem Tisch, Kalibrierung)
    dict(nr=127, name="Wellensperre", process="FDM", material="PETG", qty=1,
         note="nur Stufe 1, ersetzt das Schneckenrad"),
    dict(nr=128, name="Rollenleiste", process="FDM", material="PETG", qty=2),
    dict(nr=129, name="Laufrad", process="FDM", material="PETG", qty=12),
    dict(nr=130, name="Rollenhaenger", process="FDM", material="PETG", qty=2),
    dict(nr=131, name="Gewichtstraeger", process="FDM", material="PETG", qty=4),
    dict(nr=136, name="Anschlagjoch", process="FDM", material="PETG", qty=1,
         note="Rev. 3: Anschlag und Widerstandsauge, vorher an 113"),
    # Bauplan Stufe 6 (Sichtbarmachung)
    dict(nr=132, name="Rauchsondenfuehrung", process="FDM", material="PETG", qty=1),
    dict(nr=133, name="Tuftlehre", process="FDM", material="PLA", qty=1),
    dict(nr=134, name="Kamerabruecke", process="FDM", material="PETG", qty=1),
    dict(nr=135, name="Leuchtenhalter", process="FDM", material="PETG", qty=2),
]

# Bauplan-Stufe je Teil (docs/Bauplan.md). Teile ohne Eintrag gehören zu
# Stufe 3 (Einbau in den Kanal).
STUFE = {106: 1, 113: 1, 114: 1, 136: 1, 115: 1, 116: 1, 117: 1, 122: 1, 127: 1,
         128: 1, 129: 1, 130: 1, 131: 1,
         105: 2, 118: 2, 119: 2,
         108: 4, 124: 4,
         120: 5,
         132: 6, 133: 6, 134: 6, 135: 6}


def motorschrauben():
    """(y, z) der vier Schrauben des NEMA14 am Messrahmen, Lage nach
    MOTOR['drehung_grad'] um die Motorachse (Y = Achsabstand, Z = Rad)."""
    r = MOTOR["bolt_pcd"] / 2.0 * math.sqrt(2.0)
    out = []
    for k in range(4):
        a = math.radians(MOTOR["drehung_grad"] + 45.0 + 90.0 * k)
        out.append((SCHNECKE["achsabstand"] + r * math.cos(a),
                    Z_WHEEL + r * math.sin(a)))
    return out

# ---------------------------------------------------------------------------
# 10. Abgeleitete Größen und Nachweise (das Prüfskript liest sie)
# ---------------------------------------------------------------------------
def lasten():
    """Kräfte und Wege im Arbeitspunkt und im Abriss (Konzept 4.4)."""
    s = PROFIL["chord"] * PROFIL["span"] * 1e-6        # m^2
    out = {}
    for name, cl, cd in (("arbeit", 1.0, 0.020), ("abriss", CL_MAX, CD_MAX)):
        L = cl * Q_MAX * s
        D = cd * Q_MAX * s
        k_l = 2 * ZELLE_500["k_n_mm"]
        k_d = ZELLE_100["k_n_mm"]
        out[name] = dict(
            L=L, D=D, M=0.10 * Q_MAX * s * PROFIL["chord"] * 1e-3,
            weg_l=L / k_l, weg_d=D / k_d,
            weg=math.hypot(L / k_l, D / k_d))
    return out


def portal_steifigkeit():
    """Kragarm vom Tisch bis zum Querhaupt, zwei Profile parallel.
    k = n * 3 E I / L^3 (eingespannter Kragarm; die Füße sind auf der
    Tischplatte verschraubt)."""
    L = AXIS_HEIGHT + Z_CROSSHEAD
    k_y = PORTAL["n_legs"] * 3 * PORTAL["e_alu"] * PORTAL["i_y"] / L ** 3
    k_x = PORTAL["n_legs"] * 3 * PORTAL["e_alu"] * PORTAL["i_x"] / L ** 3
    return dict(L=L, k_lift=k_y, k_drag=k_x)


def profil_biegung(f_n=None):
    """Auslenkung der unteren Endscheibe durch die Biegung des Profils.

    Das Modell ist ein Kragträger: die Welle hält es nur oben, unten darf
    nichts berühren (sonst flösse Auftrieb in den Boden statt in die
    Waage). Gleichlast über die Spannweite:
        delta_Spitze = F L^3 / (8 E I)
    I des gedruckten Querschnitts (als Rechteck c x t gerechnet, also
    konservativ) plus zwei Stahlstäbe Ø3 in der neutralen Faser.
    """
    E = PROFIL_BIEGUNG
    c = PROFIL["chord"]
    t = 0.121 * c              # Dicke bei 25 % Tiefe, NACA 0012
    i_kunststoff = c * t ** 3 / 12.0
    i_stab = math.pi * PROFIL["stab_d"] ** 4 / 64.0
    ei = E["e_petg"] * i_kunststoff + 2 * E["e_stahl"] * i_stab
    f = lasten()["abriss"]["L"] if f_n is None else f_n
    L = PROFIL["span"]
    return dict(ei=ei, f=f, delta=f * L ** 3 / (8.0 * ei),
                ei_ohne_stab=E["e_petg"] * i_kunststoff,
                delta_ohne_stab=f * L ** 3 / (8.0 * E["e_petg"] * i_kunststoff))


def spaltbudget():
    """Nötiger Radialspalt an den Endscheiben (Konzept 4.4, in M1 um die
    Nachgiebigkeit des Portals erweitert)."""
    kp = portal_steifigkeit()
    a = anschlagkraefte()
    pb = profil_biegung()
    weg_l = WAAGE["stop"] + a["auftrieb"] / kp["k_lift"] + pb["delta"]
    weg_d = WAAGE["stop"] + a["widerstand"] / kp["k_drag"]
    posten = dict(
        anschlag_vektor=math.hypot(weg_l, weg_d),
        welle=0.010,
        schwingung=0.050,          # ANNAHME 31
        zentrierung=0.100,
        reserve=0.050,
    )
    return dict(posten=posten, summe=sum(posten.values()),
                weg_lift=weg_l, weg_drag=weg_d, portal=kp, profil=pb,
                gewaehlt=ENDSCHEIBE["gap_radial"])


def anschlagkraefte():
    return dict(auftrieb=WAAGE["stop"] * 2 * ZELLE_500["k_n_mm"],
                widerstand=WAAGE["stop"] * ZELLE_100["k_n_mm"],
                fs_auftrieb=2 * ZELLE_500["fs_n"], fs_widerstand=ZELLE_100["fs_n"])


def selbsthemmung(mu=0.20):
    """Schneckentrieb: selbsthemmend, wenn tan(Steigungswinkel) < mu.
    mu für PETG auf PETG trocken 0,2 bis 0,4 (ANNAHME 38)."""
    t = math.tan(math.radians(SCHNECKE["lead_angle"]))
    return dict(lead_angle=SCHNECKE["lead_angle"], tan=t, mu=mu,
                selbsthemmend=t < mu, reserve=mu / t)


def re_bei(v, c=None):
    return v * (c or PROFIL["chord"]) * 1e-3 / NU


def v_fuer_re(re, c=None):
    return re * NU / ((c or PROFIL["chord"]) * 1e-3)


DERIVED = dict(
    lasten=lasten(),
    portal=portal_steifigkeit(),
    profil_biegung=profil_biegung(),
    spaltbudget=spaltbudget(),
    anschlag=anschlagkraefte(),
    schnecke=selbsthemmung(),
    v_arbeit=v_fuer_re(RE_WORK),
    duesenkontur=duese_kontur(),
)

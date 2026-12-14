// Windkanal-Adapter für gekaufte Antriebe (parametrisch)
// Projekt Windkanal (Turbine, Windkanal, Messeinrichtung, Adapter) - BETA
// Lizenz: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
//
// Verbindet den Kanal (Ø150) mit einem gekauften Antrieb: Rohrventilator,
// Lüftungsrohr, EDF-Impeller oder PC-Lüfter. Der Windkanal arbeitet saugend:
// die Luft strömt vom Kanal (unten, z = 0) durch den Adapter zum Antrieb (oben).
// Kompatibel mit dem OpenSCAD-Customizer und dem MakerWorld Parametric Model
// Maker (eine Datei, keine Bibliotheken). Parametersätze: windkanal_adapter.json.
// Druck: Kanalseite auf dem Bett, stützfrei (alle Überhänge <= 45 Grad).
// Rechnung und Hinweise: README.md in diesem Ordner.

/* [Kanalseite] */
// Anschluss am Kanal: Diffusorflansch (Gewindeeinsätze M3, Schrauben vom Diffusor her) oder Kupplung wie die Turbine (Teile 14-17, Schrauben von hinten in Klemmring B)
kanal_anschluss = "flansch"; // [flansch:Diffusorflansch 8 x M3 LK 172, kupplung:Kupplung wie Turbine]
// Zugabe im Durchmesser für die Kanalbohrung (FDM-Schrumpf, gemessen am Prüfring)
bohrung_zugabe = 0.15; // [0:0.05:0.5]

/* [Antriebsseite] */
// Form des Anschlusses am Antrieb
antrieb_form = "rund_aussen"; // [rund_aussen:Stutzen außen (Rohr oder Muffe wird übergeschoben), rund_innen:Muffe innen (Antrieb wird eingesteckt), quadrat:Quadratflansch mit Lochbild (PC-Lüfter)]
// rund_aussen: Außen-Ø des Stutzens. rund_innen: Außen-Ø des Antriebs (messen!)
antrieb_d = 99.0; // [40:0.1:200]
// rund_innen: Durchmesserspiel der Muffe
spiel = 0.4; // [0:0.1:2]
// rund_innen: Innen-Ø am Anschlag (Strömungsquerschnitt des Antriebs, z. B. Rotor-Ø des EDF)
anschlag_d = 70.0; // [30:0.5:190]
// Länge Stutzen bzw. Muffe (Einstecktiefe)
stutzen_laenge = 40; // [15:1:80]
// rund_innen: Anzahl Längsschlitze für die Schlauchschelle (0 = keine)
schlitze = 4; // [0:1:8]
// quadrat: Kantenlänge des Flansches
quadrat_kante = 120; // [60:1:200]
// quadrat: Lochabstand (Mitte-Mitte, quadratisches Lochbild)
quadrat_lochabstand = 105; // [40:0.5:190]
// quadrat: Kernloch für die Befestigungsschraube (3,7 für Blechschraube 4,2)
quadrat_loch_d = 3.7; // [2:0.1:6]
// quadrat: Tiefe der Kernlöcher
quadrat_loch_tiefe = 18; // [5:1:40]
// quadrat: Öffnungs-Ø im Flansch (Innen-Ø des Lüfterrahmens)
quadrat_oeffnung_d = 116; // [30:0.5:190]
// quadrat: Flanschdicke
quadrat_dicke = 5; // [3:0.5:10]

/* [Übergang] */
// Gewünschte Länge des Übergangs (Kegel); wird verlängert, wenn der Öffnungswinkel sonst zu groß wäre
uebergang_laenge = 40; // [0:1:300]
// Grenze Halbwinkel, wenn sich der Querschnitt erweitert (Diffusor; ablösefrei bis ca. 6-7 Grad)
max_halbwinkel_erweiterung = 6; // [3:0.5:7]
// Grenze Halbwinkel, wenn sich der Querschnitt verengt (Düse; Druck stützfrei, Verlust klein bis ca. 30 Grad)
max_halbwinkel_verengung = 30; // [10:1:40]
// Wandstärke (Vielfaches der Linienbreite 0,4)
wand = 2.4; // [1.6:0.4:4.8]

/* [Dichtung] */
// Dichtnut für Moosgummiband 5 x 3 (Kanalflansch, Stutzen bzw. Muffe, Quadratflansch)
dichtnut = true;
// Nutbreite
nut_b = 5.5; // [3:0.5:8]
// Nuttiefe
nut_t = 1.5; // [0.5:0.1:3]

/* [Hidden] */
$fn = 160;
// Kanal (Projektparameter, nicht ändern): FLANGE_DIFFUSOR und COUPLING der Turbine
R_KANAL = 75.0;            // Kanal-ID 150
FL_OD = 190;  FL_LK = 172;  FL_N = 8;
FL_T = (kanal_anschluss == "flansch") ? 8 : 6;   // Einsatz 6,2 tief + 1,8 Boden bzw. wie Einlaufmodul
EINSATZ_D = 4.0;  EINSATZ_TIEFE = 6.2;  M3_D = 3.4;  STIFT_D = 3.0;  STIFT_WINKEL = [22.5, 202.5];
R_EINTRITT = 75.65;  LAND = 4.0;  KEGEL_ENDE = 18.0;   // Kupplung: Eintritt wie Einlaufmodul
LOCH_D = (kanal_anschluss == "flansch") ? EINSATZ_D : M3_D;
NUT_RO = FL_LK / 2 - LOCH_D / 2 - 1.0;                 // Dichtnut innerhalb des Lochkreises, 1 mm vor den Bohrungen
NUT_RI = NUT_RO - nut_b;
eps = 0.01;

zg = bohrung_zugabe / 2;
r1 = R_KANAL + zg;                                     // Innenradius am Kegelanfang
w_s = max(wand, dichtnut ? nut_t + 1.6 : wand);        // Wand an Stutzen/Muffe (Nut + 4 Bahnen)
r2 = (antrieb_form == "rund_aussen") ? antrieb_d / 2 - w_s
   : (antrieb_form == "rund_innen") ? anschlag_d / 2
   : quadrat_oeffnung_d / 2;                            // Innenradius am Kegelende
z_c0 = (kanal_anschluss == "kupplung") ? KEGEL_ENDE : FL_T;
grenze = (r2 > r1) ? max_halbwinkel_erweiterung : max_halbwinkel_verengung;
l_min = abs(r1 - r2) / tan(grenze);
l_t = max(uebergang_laenge, l_min, 1);
alpha = atan(abs(r1 - r2) / l_t);                      // tatsächlicher Halbwinkel
z_c1 = z_c0 + l_t;
wn = wand / cos(alpha);                                // waagerechte Wand am Kegel
r_ms = (antrieb_d + spiel) / 2;                         // Muffe innen
z_s0 = z_c1 + max(r_ms + w_s - (r2 + wand), 0);        // Anschlag der Muffe (45-Grad-Stütze darunter)
r_diag = quadrat_kante / sqrt(2);
z_p0 = z_c1 + max(r_diag - (r2 + wn), 0);              // Unterseite Quadratflansch (45-Grad-Stütze)
z_top = (antrieb_form == "rund_aussen") ? z_c1 + stutzen_laenge
      : (antrieb_form == "rund_innen") ? z_s0 + stutzen_laenge
      : z_p0 + quadrat_dicke;

echo(str("ADAPTER: Halbwinkel ", alpha, " Grad (Grenze ", grenze, "), Übergang ", l_t,
         " mm (Wunsch ", uebergang_laenge, ", Mindestlänge ", l_min, "), Gesamthöhe ", z_top, " mm"));
if (uebergang_laenge < l_min)
    echo(str("ADAPTER HINWEIS: Übergang auf ", l_min, " mm verlängert (Öffnungswinkel begrenzt)"));
if (antrieb_form == "rund_innen" && anschlag_d > antrieb_d - 1)
    echo("ADAPTER WARNUNG: anschlag_d muss kleiner als antrieb_d sein (Anschlag für den Antrieb)");
if (antrieb_form == "quadrat" && quadrat_lochabstand / sqrt(2) - quadrat_loch_d / 2 < r2 + (dichtnut ? nut_b + 2 : 1))
    echo("ADAPTER WARNUNG: Löcher liegen in der Öffnung oder in der Dichtnut");

// --- Rotationsprofil (r, z) der Wand -------------------------------------------------
function profil() =
    let(
        rk_in = (kanal_anschluss == "kupplung")
            ? [[R_EINTRITT + zg, 0], [R_EINTRITT + zg, LAND]]
            : [[r1, 0]],
        ende_innen =
            (antrieb_form == "rund_aussen") ? [[r2, z_c1], [r2, z_top]]
          : (antrieb_form == "rund_innen") ? [[r2, z_c1], [r2, z_s0], [r_ms, z_s0], [r_ms, z_top]]
          : [[r2, z_c1], [r2, z_top]],
        ende_aussen =
            (antrieb_form == "rund_aussen") ? [[antrieb_d / 2, z_top], [antrieb_d / 2, z_c1]]
          : (antrieb_form == "rund_innen") ? [[r_ms + w_s, z_top], [r_ms + w_s, z_s0], [r2 + wn, z_c1]]
          : [[r2 + wn, z_top], [r2 + wn, z_c1]]
    )
    concat(rk_in, [[r1, z_c0]], ende_innen, ende_aussen,
           [[r1 + wn, z_c0], [r1 + wn, FL_T]], [[FL_OD / 2, FL_T], [FL_OD / 2, 0]]);

module koerper() {
    rotate_extrude(convexity = 6) polygon(profil());
    if (antrieb_form == "quadrat") quadratflansch();
}

module quadratflansch() {
    difference() {
        intersection() {
            union() {
                translate([0, 0, z_c1]) cylinder(r1 = r2 + wn, r2 = r2 + wn + (z_p0 - z_c1), h = z_p0 - z_c1 + eps);
                translate([0, 0, z_p0]) cylinder(r = r_diag + 1, h = quadrat_dicke);
            }
            translate([-quadrat_kante / 2, -quadrat_kante / 2, z_c1]) cube([quadrat_kante, quadrat_kante, z_top - z_c1]);
        }
        translate([0, 0, z_c1 - 1]) cylinder(r = r2, h = z_top - z_c1 + 2);
    }
}

module loecher_kanal() {
    for (i = [0 : FL_N - 1]) rotate([0, 0, 360 * i / FL_N]) translate([FL_LK / 2, 0, 0]) {
        if (kanal_anschluss == "flansch")
            translate([0, 0, -1]) cylinder(d = EINSATZ_D, h = EINSATZ_TIEFE + 1, $fn = 32);
        else
            translate([0, 0, -1]) cylinder(d = M3_D, h = FL_T + 2, $fn = 32);
    }
    if (kanal_anschluss == "kupplung")
        for (a = STIFT_WINKEL) rotate([0, 0, a]) translate([FL_LK / 2, 0, -1]) cylinder(d = STIFT_D, h = FL_T + 2, $fn = 32);
    if (dichtnut)
        translate([0, 0, -1]) difference() {
            cylinder(r = NUT_RO, h = nut_t + 1);
            translate([0, 0, -1]) cylinder(r = NUT_RI, h = nut_t + 3);
        }
}

module nut_antrieb() {
    if (dichtnut && antrieb_form == "rund_aussen")      // Nut aussen am Stutzen, 5 mm vom Ende
        translate([0, 0, z_top - 5 - nut_b]) difference() {
            cylinder(r = antrieb_d / 2 + 1, h = nut_b);
            translate([0, 0, -1]) cylinder(r = antrieb_d / 2 - nut_t, h = nut_b + 2);
        }
    if (dichtnut && antrieb_form == "rund_innen")       // Nut innen in der Muffe, 3 mm ueber dem Anschlag
        translate([0, 0, z_s0 + 3]) difference() {
            cylinder(r = r_ms + nut_t, h = nut_b);
            translate([0, 0, -1]) cylinder(r = r_ms - 1, h = nut_b + 2);
        }
    if (dichtnut && antrieb_form == "quadrat")          // Ringnut in der Flanschflaeche um die Oeffnung
        translate([0, 0, z_top - nut_t]) difference() {
            cylinder(r = r2 + 1 + nut_b, h = nut_t + 1);
            translate([0, 0, -1]) cylinder(r = r2 + 1, h = nut_t + 3);
        }
}

module schlitze_muffe() {
    if (antrieb_form == "rund_innen" && schlitze > 0) {
        l = 0.6 * stutzen_laenge;
        for (i = [0 : schlitze - 1]) rotate([0, 0, 360 * i / schlitze + 45])
            translate([r_ms - 1, -1, z_top - l]) cube([w_s + 2, 2, l + 1]);
    }
}

module loecher_quadrat() {
    if (antrieb_form == "quadrat")
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * quadrat_lochabstand / 2, sy * quadrat_lochabstand / 2, z_top - quadrat_loch_tiefe])
                cylinder(d = quadrat_loch_d, h = quadrat_loch_tiefe + 1, $fn = 32);
}

difference() {
    koerper();
    loecher_kanal();
    nut_antrieb();
    schlitze_muffe();
    loecher_quadrat();
}

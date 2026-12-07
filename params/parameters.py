"""
Zentrale Parameterdatei fuer den Windkanal-Axialventilator.

Alle Bauteilskripte importieren ausschliesslich aus diesem Modul. Die
Geschwindigkeitsdreieck-/Schaufelauslegung wird hier als Funktion der
Eingabegroessen berechnet (nicht als feste Tabelle) - sie folgt exakt der
Herleitung in docs/Auslegungsbericht.md, sodass eine Aenderung von Q,
Delta p_t, n, D_Nabe etc. automatisch durch alle Bauteile durchschlaegt.
Auch die axiale Lage aller Bauteile (AXIAL) wird hier aus den
Bauteilmassen hergeleitet.

Alle Masse in mm, Winkel in Grad, sofern nicht anders vermerkt. Interne
Rechnungen (Geschwindigkeiten, Kraefte) in SI-Einheiten (m, m/s, N, Pa).

Revision 2 (Design-Review, docs/Design-Review.md): Rotor neu ausgelegt
(Z=9, Solidity 1,30 -> 0,70, Woelbung mit Minderumlenkung nach Carter),
Stator mit richtig orientierten, gewoelbten Profilen (Z=13), Drehrichtung
festgelegt, D_Nabe 60 mm, Spaltverlust in der Arbeitszahl beruecksichtigt.
"""

import math
from dataclasses import dataclass, field

from params import profil as PROFIL


# ---------------------------------------------------------------------------
# 1. Auslegungspunkt (Vorgabe + begruendete ANNAHMEN, s. Bericht Abschnitt 1-2)
# ---------------------------------------------------------------------------

RHO_LUFT = 1.20                 # kg/m^3, 20 C (Vorgabe)
Q_DESIGN = 0.30                 # m^3/s (Vorgabe)
DP_T_DESIGN = 250.0              # Pa, Totaldruckerhoehung (Vorgabe)
N_RPM_DESIGN = 5500.0            # 1/min, ANNAHME (Bericht Abschnitt 2)
N_OVERSPEED_FACTOR = 1.2         # Probelauf-/Containment-Faktor (Vorgabe)

DUCT_ID = 150.0                  # mm, Kanal-Innendurchmesser (Vorgabe)
TIP_CLEARANCE = 0.75             # mm, radiales Spitzenspiel (Vorgabe)

D_HUB = 60.0                     # mm, ANNAHME (Rev. 2: 60 statt 56 mm, obere Grenze
                                 # der Vorgabe 45-60 mm, Bericht Abschnitt 2)
D_TIP_BLADE = DUCT_ID - 2 * TIP_CLEARANCE   # mm, Rotor-Blattspitzendurchmesser

N_STATIONS = 5                   # radiale Auslegungsschnitte, Nabe bis Spitze (>=5)

# Drehrichtung des Rotors um die +Z-Achse (= Stroemungsrichtung).
# +1: mathematisch positiv um +Z, d.h. von der Einlaufseite (stromauf, in
# Stroemungsrichtung blickend) gesehen IM UHRZEIGERSINN. Die Schaufel-
# geometrie von Rotor UND Stator wird aus diesem Vorzeichen erzeugt.
ROTATION_SIGN = +1

ETA_HYDRAULISCH = 0.85           # ANNAHME: Profil-/Sekundaerverluste der Schaufelreihen
# Spaltverlust (Rev. 2 neu): ca. 2 Prozentpunkte Wirkungsgrad je 1 % Spalt/Schaufelhoehe
ETA_SPALT_ABSCHLAG = 2.0 * TIP_CLEARANCE / ((D_TIP_BLADE - D_HUB) / 2.0)
ETA_AERO = ETA_HYDRAULISCH - ETA_SPALT_ABSCHLAG   # wirkt auf den Druck -> Arbeitszahl
ETA_REST = 0.78                  # ANNAHME: Radseiten-/Lagerreibung, Rauheit (nur Leistung)
ETA_MOTOR = 0.80                 # ANNAHME: Motor + integrierter Regler, Teillast

# ---------------------------------------------------------------------------
# 2. Schaufelgeometrie-Eingaben
# ---------------------------------------------------------------------------

Z_ROTOR = 9                      # Schaufelzahl Rotor
Z_STATOR = 13                    # Schaufelzahl Stator (teilerfremd zu Z_ROTOR)
assert math.gcd(Z_ROTOR, Z_STATOR) == 1, "Rotor/Stator-Schaufelzahl muss teilerfremd sein"

# Solidity sigma = Z*c/(2*pi*r), linear ueber der Schaufelhoehe; daraus folgt die Sehne
ROTOR_SIGMA_HUB = 1.30
ROTOR_SIGMA_TIP = 0.70
STATOR_SIGMA_HUB = 1.35
STATOR_SIGMA_TIP = 0.80

ROTOR_T_OVER_C_HUB = 0.10        # Dicken-Sehnen-Verhaeltnis Nabe (Festigkeit Wurzel)
ROTOR_T_OVER_C_TIP = 0.07        # Spitze
ROTOR_T_TE = 1.0                 # mm, Hinterkantendicke (SLS-Mindestwand 1,0 mm)
STATOR_T_OVER_C = 0.10
STATOR_T_TE = 0.8                # mm, Hinterkantendicke (2 FDM-Bahnen a 0,4 mm)

INCIDENCE_ROTOR = 0.0            # Grad, Auslegungsinzidenz (Kreisbogenprofil)
INCIDENCE_STATOR = 0.0

# Schaufelfuss: Schwalbenschwanz + Plattform (Rev. 2), axial einschiebbar
BLADE_ROOT = dict(
    neck_width=6.0,              # mm, engster Querschnitt (Spannungsnachweis)
    neck_height=3.0,             # mm
    base_width=9.0,              # mm, Fussbreite
    dovetail_angle_deg=60.0,
    clearance_per_side=0.125,    # mm, Spielpassung 0,10-0,15 mm/Seite (Mittelwert)
    platform_t=2.0,              # mm, Plattformdicke (Aussenflaeche = Nabenzylinder)
    platform_margin=1.5,         # mm, Plattform-Ueberstand um den Profilfussabdruck
    front_wall=4.0,              # mm, geschlossene Nutstirn an der Nabenvorderseite
    airfoil_embed=0.6,           # mm, Profil reicht so tief in die Plattform hinein
)

# ---------------------------------------------------------------------------
# 3. Mittelschnitt-Berechnung (Bericht Abschnitt 3-7)
# ---------------------------------------------------------------------------

def _omega(n_rpm: float) -> float:
    return 2.0 * math.pi * n_rpm / 60.0


def _annulus_area_m2(r_hub_m: float, r_tip_m: float) -> float:
    return math.pi * (r_tip_m ** 2 - r_hub_m ** 2)


def carter_m(kappa2_deg: float) -> float:
    """Carter-Koeffizient fuer Kreisbogenprofile (Woelbungsruecklage a/c = 0,5)."""
    return 0.23 + abs(kappa2_deg) / 500.0


def metal_angles(flow_in_deg, flow_out_deg, sigma, incidence_deg=0.0):
    """Metallwinkel aus Zu-/Abstroemwinkel (Betraege, Umlenkung von flow_in
    nach flow_out) mit Minderumlenkung nach Carter: delta = m*theta/sqrt(sigma).
    Rueckgabe (kappa1, kappa2, theta, delta)."""
    k1 = flow_in_deg - incidence_deg
    k2 = flow_out_deg
    for _ in range(100):
        theta = k1 - k2
        delta = carter_m(k2) * theta / math.sqrt(sigma)
        k2_new = flow_out_deg - delta
        if abs(k2_new - k2) < 1e-10:
            break
        k2 = k2_new
    theta = k1 - k2
    return k1, k2, theta, carter_m(k2) * theta / math.sqrt(sigma)


@dataclass
class Station:
    index: int
    r_mm: float
    span_f: float
    U: float            # m/s, Umfangsgeschwindigkeit
    dCu: float          # m/s, vom Rotor aufgepraegte Zusatzdrallgeschwindigkeit
    beta1_deg: float
    beta2_deg: float
    W1: float
    W2: float
    de_haller: float
    alpha2_deg: float   # absoluter Abstroemwinkel Rotor = Zustroemwinkel Stator
    # Rotor (Betraege; Vorzeichen aus ROTATION_SIGN in den Bauteilskripten)
    chord_rotor: float
    solidity_rotor: float
    kappa1_rotor_deg: float
    kappa2_rotor_deg: float
    stagger_rotor_deg: float
    camber_rotor_deg: float
    deviation_rotor_deg: float
    t_over_c_rotor: float
    diffusion_rotor: float
    # Stator
    chord_stator: float
    solidity_stator: float
    kappa1_stator_deg: float
    kappa2_stator_deg: float
    stagger_stator_deg: float
    camber_stator_deg: float
    deviation_stator_deg: float
    diffusion_stator: float
    de_haller_stator: float


@dataclass
class MeanlineResult:
    r_hub_m: float
    r_tip_m: float
    omega: float
    ca: float
    w_specific: float
    k_vortex: float
    hub_margin: float          # (omega*r_hub^2 - K) / (omega*r_hub^2), muss > 0 sein
    stations: list = field(default_factory=list)


def _lerp(a: float, b: float, f: float) -> float:
    return a + (b - a) * f


def compute_meanline(
    n_rpm: float = N_RPM_DESIGN,
    q: float = Q_DESIGN,
    dp_t: float = DP_T_DESIGN,
    rho: float = RHO_LUFT,
    eta_aero: float = ETA_AERO,
    d_hub: float = D_HUB,
    d_tip_blade: float = D_TIP_BLADE,
    n_stations: int = N_STATIONS,
    z_rotor: int = Z_ROTOR,
    z_stator: int = Z_STATOR,
) -> MeanlineResult:
    """Freier-Wirbel-Mittelschnittauslegung, siehe Auslegungsbericht Abschnitt 3-7."""
    r_hub_m = d_hub / 2.0 / 1000.0
    r_tip_m = d_tip_blade / 2.0 / 1000.0

    omega = _omega(n_rpm)
    area = _annulus_area_m2(r_hub_m, r_tip_m)
    ca = q / area

    w_specific = dp_t / (rho * eta_aero)   # J/kg, erforderliche Euler-Arbeit
    k_vortex = w_specific / omega          # m^2/s, Potentialwirbel-Konstante

    hub_limit = omega * r_hub_m ** 2
    hub_margin = (hub_limit - k_vortex) / hub_limit

    stations = []
    for i in range(n_stations):
        f = i / (n_stations - 1)
        r_m = math.sqrt(_lerp(r_hub_m ** 2, r_tip_m ** 2, f))   # gleiche Ringflaechen
        span_f = (r_m - r_hub_m) / (r_tip_m - r_hub_m)

        U = omega * r_m
        dCu = k_vortex / r_m
        beta1 = math.degrees(math.atan2(U, ca))
        beta2 = math.degrees(math.atan2(U - dCu, ca))
        W1 = math.hypot(ca, U)
        W2 = math.hypot(ca, U - dCu)
        de_haller = W2 / W1
        alpha2 = math.degrees(math.atan2(dCu, ca))

        # Rotor
        sig_r = _lerp(ROTOR_SIGMA_HUB, ROTOR_SIGMA_TIP, span_f)
        chord_r = sig_r * 2 * math.pi * r_m / z_rotor * 1000.0
        k1r, k2r, thr, devr = metal_angles(beta1, beta2, sig_r, INCIDENCE_ROTOR)
        D_r = (1 - de_haller) + dCu / (2 * sig_r * W1)

        # Stator: Zustroemung alpha2, Abstroemung drallfrei (0 Grad)
        sig_s = _lerp(STATOR_SIGMA_HUB, STATOR_SIGMA_TIP, span_f)
        chord_s = sig_s * 2 * math.pi * r_m / z_stator * 1000.0
        k1s, k2s, ths, devs = metal_angles(alpha2, 0.0, sig_s, INCIDENCE_STATOR)
        c2 = math.hypot(ca, dCu)
        dh_s = ca / c2
        D_s = (1 - dh_s) + dCu / (2 * sig_s * c2)

        stations.append(Station(
            index=i + 1, r_mm=r_m * 1000.0, span_f=span_f,
            U=U, dCu=dCu, beta1_deg=beta1, beta2_deg=beta2, W1=W1, W2=W2,
            de_haller=de_haller, alpha2_deg=alpha2,
            chord_rotor=chord_r, solidity_rotor=sig_r,
            kappa1_rotor_deg=k1r, kappa2_rotor_deg=k2r,
            stagger_rotor_deg=0.5 * (k1r + k2r), camber_rotor_deg=thr,
            deviation_rotor_deg=devr,
            t_over_c_rotor=_lerp(ROTOR_T_OVER_C_HUB, ROTOR_T_OVER_C_TIP, span_f),
            diffusion_rotor=D_r,
            chord_stator=chord_s, solidity_stator=sig_s,
            kappa1_stator_deg=k1s, kappa2_stator_deg=k2s,
            stagger_stator_deg=0.5 * (k1s + k2s), camber_stator_deg=ths,
            deviation_stator_deg=devs, diffusion_stator=D_s, de_haller_stator=dh_s,
        ))

    return MeanlineResult(
        r_hub_m=r_hub_m, r_tip_m=r_tip_m, omega=omega, ca=ca, w_specific=w_specific,
        k_vortex=k_vortex, hub_margin=hub_margin, stations=stations,
    )


MEANLINE = compute_meanline()


def rotor_station(i: int) -> Station:
    """1-indiziert, 1 = Nabe, N_STATIONS = Spitze."""
    return MEANLINE.stations[i - 1]


def rotor_sections():
    """Signierte Schnittdaten fuer den Loft: (r, chord, kappa1, kappa2, t/c, t_te).
    Rotor: Winkel zeigen GEGEN die Drehrichtung (Relativstroemung)."""
    sg = -ROTATION_SIGN
    return [(s.r_mm, s.chord_rotor, sg * s.kappa1_rotor_deg, sg * s.kappa2_rotor_deg,
             s.t_over_c_rotor, ROTOR_T_TE) for s in MEANLINE.stations]


def stator_sections():
    """Stator: Zustroemung zeigt IN Drehrichtung (Drall des Rotors)."""
    sg = ROTATION_SIGN
    return [(s.r_mm, s.chord_stator, sg * s.kappa1_stator_deg, sg * s.kappa2_stator_deg,
             STATOR_T_OVER_C, STATOR_T_TE) for s in MEANLINE.stations]


def _footprint(sec):
    """Fussabdruck (s-Bereich, z-Bereich) eines gestapelten Schnitts."""
    r, c, k1, k2, tc, tte = sec
    pts = PROFIL.stacked_section(c, k1, k2, tc, tte)
    ss = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    return min(ss), max(ss), min(zs), max(zs)


ROTOR_HUB_FOOTPRINT = _footprint(rotor_sections()[0])
STATOR_AXIAL_EXTENT = max(_footprint(s)[3] - _footprint(s)[2] for s in stator_sections())
ROTOR_MEAN_CHORD = sum(s.chord_rotor for s in MEANLINE.stations) / N_STATIONS


# ---------------------------------------------------------------------------
# 4. Leistungsbilanz (Bericht Abschnitt 8)
# ---------------------------------------------------------------------------

def power_balance(
    q: float = Q_DESIGN, dp_t: float = DP_T_DESIGN,
    eta_rest: float = ETA_REST, eta_motor: float = ETA_MOTOR,
) -> dict:
    p_fluid = dp_t * q
    eta_vent = ETA_AERO * eta_rest
    p_shaft = p_fluid / eta_vent
    p_elec = p_shaft / eta_motor
    return dict(
        p_fluid_w=p_fluid, eta_vent=eta_vent,
        p_shaft_w=p_shaft, p_elec_w=p_elec,
        p_shaft_overspeed_w=p_shaft * N_OVERSPEED_FACTOR ** 3,
        p_elec_overspeed_w=p_elec * N_OVERSPEED_FACTOR ** 3,
    )


POWER = power_balance()


# ---------------------------------------------------------------------------
# 5. Motor (D-Power BULLET 4108-320 mit integriertem Regler, s. Bericht Abschn. 8)
#    -> wird NUR ueber Motoradapter / Rotoradapter eingebunden.
# ---------------------------------------------------------------------------

# Rev. 3: gekaufter Motor (2 Stueck, einer Ersatz). Datenquelle: Haendler-
# angaben D-Power / Derkum Modellbau, Artikel BT4108320 "BULLET 4108-320
# Brushless Motor & Regler System". Aussenlaeufer mit INTEGRIERTEM Regler im
# Gehaeuse (kein separater ESC), Ansteuerung per Servo-PWM.
# Alle mit ANNAHME markierten Werte sind NICHT angegeben und muessen am Motor
# gemessen werden (Messanleitung in README.md, Abschnitt "Motor vermessen").
# Danach nur diese Parameter aendern und `python scripts/generate_all.py`.
MOTOR = dict(
    bezeichnung="D-Power BULLET 4108-320 (Motor + integrierter Regler, Art.-Nr. BT4108320)",
    quelle="Haendlerangaben D-Power / Derkum Modellbau",
    kv=320,                   # 1/min/V
    zellen_min=2, zellen_max=6,   # 7,4-22,2 V Nennspannung
    spannung_max_v=25.2,      # 6S voll geladen (4,2 V/Zelle)
    dauerstrom_a=40.0,
    max_leistung_w=630.0,
    widerstand_ohm=0.05,      # ANNAHME (nicht angegeben), nur fuer die Drehzahlreserve
    bell_od=47.0,             # mm, Gehaeuse-Ø (Haendler)
    body_length=35.9,         # mm, Gehaeuselaenge (Haendler)
    shaft_d=4.0,              # mm (Haendler)
    stator_d=40.6, stator_h=8.0, nuten=24, pole=22,
    gewicht_g=196.0,          # inkl. Kabel
    kabel_laenge_mm=600.0,    # Motor- und Signalkabel je 600 mm
    # --- ANNAHMEN, am Motor messen -------------------------------------
    base_length=12.0,         # mm, stehender hinterer Gehaeuseteil (Regler + Montageflaeche)
    base_od=47.0,             # mm, Ø stehender Teil
    shaft_front=15.0,         # mm, Wellenueberstand vor der Glockenstirn
    shaft_rear=0.0,           # mm, Wellenstummel hinten
    bell_mount_pcd=19.0,      # mm, Lochkreis Glockenstirn
    bell_mount_count=4,
    bell_mount_thread="M3",
    bell_screw_max_depth=3.0, # mm, Einschraubtiefe Glockenstirn
    base_mount_pcd=25.0,      # mm, Lochkreis Grundplatte (Montageflaeche hinten)
    base_mount_count=4,
    base_mount_thread="M3",
    base_screw_max_depth=3.0, # mm
    flash_port_r=5.0,         # mm, Lage Flash-Anschluss auf der Gehaeuseunterseite (Radius)
    flash_port_deg=0.0,
    reverse_switch_r=5.0,     # mm, Lage Reverse-Schalter (Radius, 0 = mittig)
    reverse_switch_deg=180.0,
)

# Leitungen durch die Kabelstrebe (Rev. 3)
CABLES = dict(
    power_mm2=3.3,            # 2 Versorgungsleitungen AWG 12 Silikon (40 A dauernd)
    power_od=4.4,             # mm, Aussen-Ø AWG 12 Silikon (typisch 4,0-4,4)
    power_count=2,
    signal_od=3.2,            # mm, Servokabel 3 x 0,25 mm2 (als Rundquerschnitt angesetzt)
    hall_od=3.5,              # mm, Hall-Sensor + DS18B20 in EINEM 4-adrigen Kabel (3,3 V/GND gemeinsam)
    fill_max=0.45,            # max. Fuellgrad Kanalquerschnitt (Einziehen von Hand)
)

MOTOR_ADAPTER = dict(
    od=48.0,                  # mm, sitzt buendig in einer Tasche der Statornabe
    thickness=6.0,
    standoff_h=3.0,           # mm, 4 Auflageaugen: Kuehlluft stroemt unter der Motorunterseite
    standoff_d=8.0,           # mm, Augen um die Motorschrauben
    window_d=16.0,            # mm, Mittelfenster: Kuehlluft, Kabel, Zugang Flash/Reverse
    recess_clearance_dia=0.3, # mm, Spiel im Durchmesser zur Tasche
    stator_bolt_pcd=41.0,     # mm, 4x M3 von vorn in Gewindeeinsaetze der Statornabe
    stator_bolt_count=4,
    counterbore_d=6.0,        # Kopfsenkung M3 (vorn)
    counterbore_depth=3.2,
)

ROTOR_ADAPTER = dict(
    plate_t=7.0,              # mm, Deckplatte (haelt zugleich die Schaufeln axial)
    plug_len=8.0,             # mm, Zentrierzapfen in der Nabenbohrung
    hub_interface_d=30.0,     # mm, Passdurchmesser Zapfen/Nabenbohrung
    bore_clearance=0.10,      # mm, Spiel im Durchmesser
    shaft_fit_d=4.05,         # mm, Zentrierbohrung auf der Motorwelle Ø4 (nach SLS aufreiben)
    skirt_id=57.0,            # mm, Nabenmantel (Wand 1,5 mm, nicht tragend) ueber der Glocke Ø47
    lip_id=52.0,              # mm, Ring am Mantelende (Magnet), 2,5 mm radial zur Glocke
    lip_len=4.0,
    gap_to_stator=1.5,        # mm, axialer Spalt rotierender Mantel / Statornabe
    hub_bolt_pcd=42.0,        # mm, 3x M3-Senkschrauben von hinten in Einsaetze der Nabe
    hub_bolt_count=3,
    hub_countersink_d=6.5,    # mm, Senkkopf buendig: die Glockenstirn liegt an der Platte
    bell_counterbore_d=6.0,   # mm, Kopfsenkung der Glockenschrauben im Zapfen
    bell_counterbore_depth=4.0,
    magnet_d=2.1,             # mm, Tasche fuer Drehzahlmagnet Ø2 x 2 (Hall-Sensor)
    magnet_depth=2.0,
    # Kuehlluft-Austritt (Rev. 3): Bohrungen im Mantel direkt hinter der Deckplatte
    vent_count=8,
    vent_d=4.0,
    vent_z=10.5,              # mm hinter der Plattenvorderseite (Mantel beginnt bei plate_t)
    # Erleichterung (Rev. 3): 3 Taschen von hinten in der Deckplatte
    pocket_r_in=12.7,         # mm, ausserhalb der Glockenschrauben (r 9,5 + 1,7 + 1,5)
    pocket_skin=1.5,          # mm, Restwand vorn (SLS-Mindestwand)
    pocket_wall=1.5,          # mm, Wand zum Mantel und um die Schraubenaugen
)

# Rev. 3: kein separater Regler (im Motor integriert). Ansteuerung und Messkette:
CONTROL = dict(
    pwm_hz=50.0,              # Servo-Signal vom ESP32
    pwm_min_us=1000.0, pwm_max_us=2000.0,
    netzteil_v=24.0, netzteil_a_min=15.0,
    ina="INA226",             # Leistungsmessung zwischen Netzteil und Motor (High-Side)
    shunt_mohm=2.0,           # 81,92 mV / 2 mOhm = 40,96 A Messbereich
    shunt_w=3.0,
    pid_kp=0.007, pid_ki=0.026, pid_kd=0.0,  # Startwerte (Bericht 13): %-Gas je 1/min bzw. je 1/min*s
    pid_ff=True,              # Vorsteuerung Gas = n_soll / (KV * U)
    pid_dt_s=0.02,            # 50 Hz Regeltakt (= PWM-Takt)
)

# ---------------------------------------------------------------------------
# 6. Containment (Bericht Abschnitt 9-10)
# ---------------------------------------------------------------------------

CONTAINMENT = dict(
    sheet_thickness=0.75,         # mm, Parameterbereich 0.5-1.0 (Rev. 2: schwerere Schaufel, s. Bericht Abschn. 9)
    wall_min=4.0,                 # mm, Mindestwandstaerke Einlaufmodul im Bereich
    shoulder_height=2.0,          # mm, >= sheet_thickness + 1 mm
    shoulder_width=3.0,           # mm
    blank_overlap=20.0,           # mm, Ueberlappung Blechzuschnitt
    material="verzinktes Stahlband, DX51D+Z-aehnlich (ANNAHME)",
    rm_mpa=300.0,
    tau_mpa=180.0,
    # length: wird in Abschnitt 7c aus Nabenlaenge + 2 mittleren Sehnen berechnet
)

# ---------------------------------------------------------------------------
# 7. Flansche
# ---------------------------------------------------------------------------

FLANGE_DIFFUSOR = dict(
    inner_d=150.0,
    outer_d=190.0,
    n_bolts=8,
    pcd=172.0,
    seal_width=3.0,            # mm, Moosgummi-Dichtband
    seal_groove_depth=1.0,     # mm
    thickness=6.0,             # mm, Flanschdicke
)

MODULE_FLANGE = dict(
    bore_id=150.0,
    outer_d=180.0,
    n_bolts=6,
    pcd=168.0,
    spigot_d=156.0,            # mm, Zentrierbund Aussendurchmesser (Vaterteil)
    spigot_clearance_dia=0.15, # mm Spiel im Durchmesser (Bericht Abschn. 11)
    spigot_depth=3.0,
    spigot_pocket_extra=0.3,   # mm, Tasche tiefer als der Bund -> Flansche liegen satt an
    thickness=5.0,
    wall=3.2,                  # mm, Vielfaches von 0.4
)

# ---------------------------------------------------------------------------
# 7a. Schwingungsentkopplung (Rev. 4): Kupplung Diffusor/Ventilator,
#     Ventilatortraeger auf TPU-68D-Daempferelementen, Grundgestell,
#     Sensorhalter. Bericht Abschnitt 16-17, Rechnung scripts/schwingung.py
#     und scripts/_haut_fe.py.
#
# Kupplung (Rev. 4, ersetzt Ringe/Faltenbalg/Gummiband aus Rev. 3), in
# Stroemungsrichtung:
#   Diffusorflansch | Aderkrone A (TPU for AMS 68D: Flansch + Bund + Adern)
#   geklemmt von Klemmring A (PETG, 8 mm, Einsaetze) ... freie Haut ...
#   Aderkrone B, geklemmt von Klemmring B | Einlaufmodul.
# Die glatte Kanalwand bildet eine 0,25-mm-Naturkautschukhaut, buendig in
# Sitzen der beiden Bunde verklebt und auf den Adern verklebt. Die Adern
# (0,8 mm breit in Umfangsrichtung, 3 mm hoch radial) halten die Haut gegen
# den Unterdruck (radial steif), sind in der Hautebene aber biegeweich
# (45-Grad-Aeste): die Weichheit der Kupplung kommt aus der Geometrie.
# Die Adern von A und B greifen ineinander, beruehren sich aber nicht;
# zwischen den starren Teilen gibt es keinen steifen Weg.
# TPU for AMS ist mit E = 1190 MPa zu steif fuer eine weiche geschlossene
# Huelle (Bericht 16.1) - es traegt hier Flansch, Bund und Adern.
# ---------------------------------------------------------------------------

COUPLING = dict(
    # Kanalwand: Radien steigen in Stroemungsrichtung in Stufen <= 0,3 mm
    r_diffusor=75.0,          # mm, Diffusoraustritt (ANNAHME = Kanal-ID/2)
    r_crown_a=75.2,           # Bohrung Aderkrone A (+0,20 gegen Diffusor)
    r_skin=75.3,              # Innenflaeche Haut (+0,10)
    r_crown_b=75.45,          # Bohrung Aderkrone B (+0,15)
    r_einlauf_entry=75.65,    # Einlauf-Eintritt (+0,20), zylindrischer Absatz ...
    einlauf_land=4.0,         # ... 4 mm lang, dann Kegel
    einlauf_taper_end=18.0,   # mm, auf r = 75,0 (Halbwinkel ca. 2,7 Grad)
    step_tol=0.10,            # mm, Exzentrizitaet/Fertigungstoleranz je Uebergang (ANNAHME)
    # Haut (Kaufteil Naturkautschuk-/Latexfolie)
    skin_t=0.25,              # mm
    skin_e_mpa=1.5,           # ANNAHME Naturkautschuk ca. 40 Shore A
    skin_nu=0.49,
    skin_dyn_factor=1.3,      # ANNAHME dynamische Versteifung bei 20-30 Hz
    skin_prestretch=0.08,     # Umfangsvorspannung: Zuschnitt 8 % kuerzer als der Umfang
    skin_prestretch_ax=0.04,  # axial beim Einkleben 4 % gedehnt (Markierungen auf der Haut)
    skin_seat_len=6.0,        # mm, Klebesitz je Bund
    free_len=20.0,            # mm, freie Hautlaenge zwischen den Bunden (= freier Spalt)
    # Aderkronen (TPU for AMS, Shore 68D) - Datenblatt Bambu Lab V1.0
    tpu68_e_xy=1190.0,        # MPa, ISO 527, X-Y
    tpu68_e_z=600.0,          # MPa, Z (quer zu den Schichten)
    tpu68_rm_xy=22.4,         # MPa
    tpu68_rm_z=11.2,          # MPa
    tpu68_nu=0.45,            # ANNAHME (nicht im Datenblatt)
    tpu68_dyn_factor=1.2,     # ANNAHME dynamische Versteifung -> obere Abschaetzung
    crown_flange_t=2.5,       # mm, Flansch (zwischen Gegenflansch und Klemmring)
    crown_web_r=83.0,         # mm, durchgehender Ring des Flansches (Dichtung bei r 80,5)
    crown_lobe_w=11.0,        # mm, Lappen um die 8 Schrauben
    crown_flange_r=91.5,      # mm, Aussenradius der Lappen (Lochkreis 172)
    crown_collar_ro=78.55,    # mm, Bund aussen = Aderhoehe (Adern laufen buendig weiter)
    n_veins=10,               # Adern je Krone
    vein_w=0.8,               # mm, Breite in Umfangsrichtung (2 Bahnen)
    vein_h=3.0,               # mm, Hoehe radial (r_skin + skin_t .. crown_collar_ro)
    vein_trunk=5.0,           # mm, Stamm axial ab Bundende
    vein_tip_clear=4.0,       # mm, Aderende bis zum gegenueberliegenden Bund
    vein_branch_deg=45.0,     # Aeste <= 45 Grad zur Achse: stuetzfrei druckbar
    vein_twig_frac=0.5,       # Seitenzweig ab halber Astlaenge, axial
    seal_groove=True,         # Moosgummi-Dichtnut in Krone A (zum Diffusor)
    # Klemmringe (PETG)
    ring_h=8.0,               # mm (Vorgabe <= 10)
    ring_ri=80.0,             # mm, innen (1,45 mm Luft zu Bund/Adern)
    ring_web_ro=85.5,         # mm, Steg aussen zwischen den Augen
    ring_boss_d=10.0,         # mm, Augen um die Einsaetze (Lochkreis 172)
    pin_d=3.0,                # mm, 2 Zylinderstifte Einlauf / Krone B / Ring B
    pin_deg=(22.5, 202.5),
    p_design_pa=300.0,        # Unterdruck-Auslegung (Vorgabe)
)

STAND = dict(                 # Ventilatortraeger (PETG) unter den Anschraubaugen
    lug_x=35.0,               # mm, Anschraubaugen am Stator-Heckmodul, seitlich
    lug_w=12.0,               # mm, Augenbreite (x) und -laenge (z)
    lug_front_zl=17.0,        # mm ab Stator-Heckmodul-Stirn
    lug_rear_zl=95.0,
    lug_y=-100.0,             # Unterkante der Augen = Oberseite Traeger
    plate_t=8.0,              # mm
    plate_w=130.0,            # mm (x)
    damper_x=45.0,            # mm, Daempfer seitlich
    damper_span_half=65.0,    # mm, Daempfer axial +- um den Schwerpunkt
    damper_z_center=144.0,    # mm, = Schwerpunkt z des abgestuetzten Ventilators (schwingung.py: 144,4)
)

DAMPER = dict(                # TPU-for-AMS-68D-Federpaket: 3 elliptische Ringe nebeneinander
    axis="z",                 # Ringachse laengs zur Ventilatorachse (quer weich: Rollen)
    a=26.0,                   # mm, Halbachse waagerecht (Ringmitte der Wand)
    c=22.0,                   # mm, Halbachse senkrecht
    t=1.6,                    # mm, Wand (4 Bahnen)
    b=6.0,                    # mm, Breite eines Rings
    n_rings=3,
    ring_gap=3.0,             # mm, Luft zwischen den Ringen
    pad_t=3.0,                # mm, Anschraub-/Standplatte
    pad_l=24.0,               # mm, Plattenlaenge (x)
    pad_arc_deg=25.0,         # Ringbereich +- um die Platte gilt als starr angebunden
    pad_sink=0.8,             # mm
    sigma_allow=5.0,          # MPa, Dauerlast (0,45 Rm_Z = 11,2 MPa, Kriechen)
    sigma_peak=7.8,           # MPa, kurzzeitig beim Anlauf/Bremsen (0,7 Rm_Z)
)
DAMPER["width"] = DAMPER["n_rings"] * DAMPER["b"] + (DAMPER["n_rings"] - 1) * DAMPER["ring_gap"]
DAMPER["height"] = 2 * (DAMPER["c"] + DAMPER["t"] / 2.0 + DAMPER["pad_t"] - DAMPER["pad_sink"])

FRAME = dict(                 # Grundgestell: Alu-Profil 20 x 20 Nut 6 (Kaufteil)
    profile=20.0,
    profile_kg_m=0.45,        # ANNAHME, 2020 B-Typ ca. 0,4-0,5 kg/m
    rail_x=210.0,             # mm, Laengsprofile (Mitte), laufen in z
    z_front=-25.0,            # mm, Gestell vorn (Kupplungsseite)
    z_rear=355.0,             # mm, Gestell hinten
    foot_h=15.0,              # mm, Geraetefuesse (Kaufteil)
    foot_d=30.0,
    # Querprofile (Mitte z): vorn, unter den Daempferreihen, hinten - die
    # mittleren werden aus STAND["damper_*"] gesetzt (unten)
    # Netzteil Mean Well GST360A24-C6P (Datenblatt: 220 x 95 x 46 mm, 1,4 kg,
    # Eingang IEC C14, Ausgang 1 m UL2464 4 x 16 AWG, Stecker C6P = Molex
    # 39-01-2060 aeq., Pin 1-3 +V, 4-6 -V; Standard: -V an Schutzleiter)
    psu=(220.0, 95.0, 46.0), psu_kg=1.4,
    psu_x=(-185.0, -90.0),    # liegt flach auf den beiden Daempfer-Querprofilen
    # Elektronikgehaeuse (ESP32-S3, INA226 + Shunt, 24->5 V, Relais, Sicherung)
    box=(100.0, 62.0, 150.0), # mm aussen (x, y, z)
    box_x0=76.0,
    box_wall=2.4,
    # Not-Aus-Gehaeuse (gelb), auf dem Laengsprofil der Bedienseite (+x)
    estop=(62.0, 50.0, 62.0), estop_z0=238.0,
    # Kabelkanal 2-Kammer (Leistung | Signal), Clip-Deckel
    duct=(30.0, 16.0), duct_wall=1.6,
)
FRAME["crossbars_z"] = [FRAME["z_front"] + 10.0,
                        STAND["damper_z_center"] - STAND["damper_span_half"],
                        STAND["damper_z_center"] + STAND["damper_span_half"],
                        FRAME["z_rear"] - 10.0]
FRAME["top_y"] = STAND["lug_y"] - STAND["plate_t"] - DAMPER["height"]   # Oberkante Profile
FRAME["floor_y"] = FRAME["top_y"] - FRAME["profile"] - FRAME["foot_h"]
# Kabelkanal-Abschnitte auf den Profilen: (Achse, fest, von, bis) - Achse x:
# auf einem Querprofil bei z = fest; Achse z: auf einem Laengsprofil bei x = fest
FRAME["duct_len"] = 104.0     # alle Abschnitte gleich lang (ein Druckteil)
FRAME["relief_psu_x"] = -138.5  # Zugentlastung Netzteilleitung auf dem vorderen Querprofil
# vorn: 3 Abschnitte bis kurz vor den Kanal auf dem Laengsprofil (Deckel 1 mm frei),
# Laengsprofil Bedienseite: 2 Abschnitte, dahinter das Not-Aus-Gehaeuse
_x_end = FRAME["rail_x"] - 17.15 - 1.0 - 0.35
_z_beg = FRAME["crossbars_z"][0] + 17.15 + 1.35
FRAME["ducts"] = [("x", FRAME["crossbars_z"][0], _x_end - (3 - i) * 104.0, _x_end - (2 - i) * 104.0)
                  for i in range(3)] + \
                 [("z", FRAME["rail_x"], _z_beg + i * 104.0, _z_beg + (i + 1) * 104.0) for i in range(2)]

# Elektrik im Grundgestell (Rev. 4, Schaltplan docs/Elektroschema.md)
ELECTRICS = dict(
    psu="Mean Well GST360A24-C6P", psu_a=15.0, psu_v=24.0,
    psu_plug="Molex Mini-Fit Jr. 39-01-2066 (Stecker 6-polig, male) + Crimpkontakte 16 AWG",
    psu_wire_awg=16, psu_wire_per_pole=3,         # Netzteilleitung UL2464 4 x 16 AWG ... je Pol 3 Kontakte
    awg16_a=10.0,                 # A je Ader 1,3 mm2 im Buendel (ANNAHME, konservativ)
    main_mm2=2.5,                 # Hauptstrompfad Sicherung -> Relais -> Shunt -> XT60
    main_a=24.0,                  # A, Strombelastbarkeit 2,5 mm2 PVC, Verlegeart B2 (DIN VDE 0298-4)
    motor_mm2=2.5,                # Motorleitung (12 AWG Silikon am Motor, 600 mm)
    fuse_main_a=20.0,             # Flachsicherung (ATO), direkt nach dem Netzteilstecker
    fuse_ctrl_a=2.0,              # Steuerkreis (Spule, Wandler)
    relay_a=40.0,                 # Leistungsrelais 24 V DC Spule, Kontakt >= 30 A bei 24 V DC
    relay_inrush_a=100.0,         # Einschaltstrom (Elkos im Regler), Relais muss ihn vertragen
    signal_mm2=0.25,
    estop_contacts="1 Oeffner (Spulenkreis) + 1 Schliesser (Meldung ESP32 GPIO17)",
    relay_gpio=6,                 # ESP32-S3 GPIO -> Logik-MOSFET -> Relaisspule (zweiter Abschaltweg)
    motor_kt=60.0 / (2 * math.pi * 320.0),   # N*m/A aus Kv (= 0,0298)
    i_peak_a=40.0,                # A, Anlauf/Bremsen (Dauerstrom Motor; Netzteil begrenzt auf ~15 A)
)

SENSORS = dict(
    # ADXL345-Modul (GY-291, 20,3 x 15,4 mm; Lochbild ANNAHME, nachmessen)
    adxl_board=(20.3, 15.4),
    adxl_hole_spacing=15.0,   # mm, 2 Loecher an einer Schmalseite (ANNAHME)
    adxl_hole_edge=2.5,       # mm, Lochmitte vom Platinenrand
    adxl_pilot_d=2.1,         # mm, Kernloch fuer M2,5-Blechschraube / gewindeformend
    adxl_pad_zl=17.0,         # mm ab Stator-Stirn: ueber dem Leitrad (traegt den Motor)
    adxl_pad_h=4.0,           # mm, Aufdickung in Plattenmitte
    adxl_groove=(4.5, 3.0),   # mm, Kabelrinne zum Langloch: SPI, 7 Adern (Breite, Tiefe)
    # Temperatur: DS18B20 (wie docs/Steuerung-Hardware.md, GPIO16, 1-Wire) -
    # wasserdichter Fuehler Ø6 oder TO-92 - von hinten durch die hohle
    # Statornabe in eine Durchgangsbohrung des Motoradapters, Spitze mit
    # Waermeleitpaste an der Motorunterseite (integrierter Regler).
    temp_hole_d=6.2, temp_r=12.0, temp_deg=45.0,
)

GRILLE_MOUNT = dict(
    outer_d=180.0,
    n_bolts=6,
    pcd=168.0,
    max_opening=6.0,           # mm, Maschenweite (ANNAHME, finger-sicher, ISO 13857)
    rim_width=4.0,
    thickness=4.0,             # mm, Rahmendicke
    n_rings=5,
)

# ---------------------------------------------------------------------------
# 7b. Bauteilgeometrie
# ---------------------------------------------------------------------------

SHELL_WALL = 3.2                 # mm, Standard-Gehaeusewandstaerke FDM
SHELL_OD = DUCT_ID + 2 * SHELL_WALL

# Spinner und Heckkegel werden ueber einen Zentrierbund geschoben und radial
# mit 3 Senkschrauben M3 gehalten (Rev. 1: Schrauben im Inneren der
# geschlossenen Kappe - nicht montierbar).
SPIGOT_COVER = dict(
    length=6.0,                   # mm, axiale Bundlaenge
    clearance_dia=0.2,            # mm, Spiel im Durchmesser
    screw_count=3,
    countersink_d=6.0,            # mm, Senkkopf M3 (DIN EN ISO 10642)
)

_BR = BLADE_ROOT
_fp = ROTOR_HUB_FOOTPRINT
PLATFORM = dict(
    z_min=_fp[2] - _BR["platform_margin"],        # relativ zum Stapelpunkt
    z_max=_fp[3] + _BR["platform_margin"],        # = Nabenrueckseite
    s_min=_fp[0] - _BR["platform_margin"],
    s_max=_fp[1] + _BR["platform_margin"],
)
PLATFORM["length"] = PLATFORM["z_max"] - PLATFORM["z_min"]

NABE = dict(
    length=math.ceil(PLATFORM["length"] + _BR["front_wall"] + SPIGOT_COVER["length"]),
    bore_d=ROTOR_ADAPTER["hub_interface_d"] + 0.2,
    adapter_bolt_pcd=ROTOR_ADAPTER["hub_bolt_pcd"],
    adapter_bolt_count=ROTOR_ADAPTER["hub_bolt_count"],
    bolt_start_deg=180.0 / Z_ROTOR,   # Einsaetze mittig zwischen den Nuten
    # Erleichterung (Rev. 3): je Schaufelnut eine Tasche von hinten unter der
    # Nut; Rippen mittig zwischen den Nuten tragen die Stege (Lastpunkte).
    pocket_wall_bore=1.5,     # mm, Restwand zur Bohrung (SLS-Mindestwand)
    pocket_floor=2.0,         # mm, Restwand zum Nutgrund (Ringbiegung, s. Bericht 12)
    pocket_rib=2.0,           # mm, Rippenbreite
    pocket_boss_d=7.0,        # mm, Auge um die Gewindeeinsaetze (Ø4 + 2 x 1,5)
    pocket_front=8.0,         # mm, massiver Bereich vorn (Spinnerbund mit radialen Einsaetzen)
)
# Stapelpunkt der Schaufel (z=0 im Schaufelskript) in Nabenkoordinaten
NABE["z_stack"] = NABE["length"] - PLATFORM["z_max"]

SPINNER = dict(
    length=48.0,                  # mm, elliptische Nase (Halbachsen length / D_HUB/2)
    wall=1.6,
    shape="ellipse",
)

STATOR = dict(
    hub_od=D_HUB,
    hub_bore=32.0,                # mm, Durchgang zu den Motorschrauben / Kabeln
    vane_margin=2.0,              # mm, axialer Rand vor/nach den Leitschaufeln
    strut_chord=50.0,             # mm, Kabelstrebe (symmetrisches Profil, drallfreie Zone)
    strut_t_over_c=0.24,          # Rev. 3: dicker fuer den Langloch-Kanal (Rev. 2: 40 mm / 0,20)
    strut_channel_w=5.5,          # mm, Langloch-Kabelkanal: Breite (Umfangsrichtung) ...
    strut_channel_l=22.0,         # ... und Laenge (axial); 2 x AWG 12 + Signal + Hall
    vent_zone=10.0,               # mm, Zone zwischen Leitrad und Strebe: Kuehlluft-Eintritt
    vent_count=8,                 # radiale Bohrungen in die hohle Statornabe
    vent_d=6.0,
    strut_margin=3.0,
    sensor_r=27.1,                # mm, Hall-Sensor-Tasche in der Statornaben-Stirn (= Magnetradius)
    sensor_pocket_d=3.4,
    sensor_pocket_depth=5.0,
    sensor_wire_d=1.6,
    sensor_wire_z=8.0,            # mm hinter der Stirn: unter dem Taschenboden des Motoradapters
)
STATOR["vane_zone"] = math.ceil(STATOR_AXIAL_EXTENT + 2 * STATOR["vane_margin"])
# Strebe ist im Flaechenschwerpunkt gestapelt (ca. 42 % der Sehne): Vorder-/
# Hinterkante liegen deshalb unsymmetrisch zum Stapelpunkt.
_strut_sec = PROFIL.stacked_section(STATOR["strut_chord"], 0.0, 0.0, STATOR["strut_t_over_c"],
                                    STATOR_T_TE)
STATOR["strut_z_min"] = min(p[1] for p in _strut_sec)
STATOR["strut_z_max"] = max(p[1] for p in _strut_sec)
STATOR["strut_zone"] = (STATOR["strut_z_max"] - STATOR["strut_z_min"]) + 2 * STATOR["strut_margin"]
STATOR["hub_len_behind_flange"] = (STATOR["vane_zone"] + STATOR["vent_zone"] + STATOR["strut_zone"]
                                   + SPIGOT_COVER["length"])   # Bund fuer den Heckkegel

HECKKEGEL = dict(
    laenge=70.0,                  # mm, parabolischer Abstroemkegel (tangential an Nabe)
    wall=1.6,
    shape="parabola",
)

STATOR_HECK = dict(
    tail_zone=HECKKEGEL["laenge"] + 4.0,   # Aussenschale hinter der Statornabe
    rear_flange_t=7.0,            # mm, Gitterflansch (Gewindeeinsatz 5,7 mm muss hineinpassen)
)

TESTPIECES = dict(
    ring_bore_test_height=15.0,
    flansch_test_arc_deg=70.0,
    nabensegment_test_arc_deg=80.0,
)

# ---------------------------------------------------------------------------
# 7c. Axiale Kette (globale Z-Koordinate, 0 = Diffusorflansch-Vorderseite,
#     Stroemung in +Z). Alles aus den Bauteilmassen hergeleitet.
# ---------------------------------------------------------------------------

def axial_layout():
    FL, MF, RA, MO = FLANGE_DIFFUSOR, MODULE_FLANGE, ROTOR_ADAPTER, MOTOR
    c_bar = ROTOR_MEAN_CHORD
    containment_len = math.ceil((NABE["length"] + 2 * c_bar) / 5.0) * 5.0
    # Zwischen Containment-Ende und Rueckflansch sitzt der 45-Grad-Stuetzkegel
    # des Rueckflansches (stuetzfrei druckbar); er ist zugleich die obere
    # Anschlagschulter des Blechs.
    nachlauf_min = MF["outer_d"] / 2.0 - (DUCT_ID / 2.0 + CONTAINMENT["wall_min"])

    # relativ zur Stirnflaeche des Stator-Heckmoduls (s = 0):
    # Statornaben-Stirn liegt um 'protrusion' vor der Modulstirn, damit das
    # Laufrad samt Zugabe ganz im Containment des Einlaufmoduls liegt.
    rel_rotor_hub_rear_minus_hubfront = -(MOTOR_ADAPTER["standoff_h"] + MO["body_length"]
                                          + RA["plate_t"])
    # Containment-Ende = Nabe hinten + c_bar <= -MF.thickness - nachlauf_min
    protrusion = max(0.0, (rel_rotor_hub_rear_minus_hubfront + c_bar)
                     + MF["thickness"] + nachlauf_min + MF["thickness"])
    protrusion = math.ceil(protrusion)
    s_hub_front = MF["thickness"] - protrusion         # Statornaben-Stirn
    s_rotor_hub_rear = s_hub_front + rel_rotor_hub_rear_minus_hubfront
    s_rotor_hub_front = s_rotor_hub_rear - NABE["length"]
    s_cont_end = s_rotor_hub_rear + c_bar
    s_cont_start = s_cont_end - containment_len

    # Einlauf: Diffusorflansch (FL.thickness) + Vorlauf bis Containment-Beginn;
    # Spinnerspitze soll innerhalb des Moduls liegen.
    s_spinner_tip = s_rotor_hub_front - SPINNER["length"]
    s_zero = min(s_cont_start, s_spinner_tip) - FL["thickness"] - 2.0
    off = -s_zero

    L = dict(
        containment_len=containment_len,
        protrusion=protrusion,
        einlauf_start=0.0,
        containment_start=s_cont_start + off,
        containment_end=s_cont_start + off + containment_len,
        einlauf_rear_face=off,                  # = Stirn Stator-Heckmodul
        stator_offset=off,
        stator_hub_front=s_hub_front + off,
        motor_base=s_hub_front + off - MOTOR_ADAPTER["standoff_h"],   # Motorunterseite
        bell_front=s_hub_front + off - MOTOR_ADAPTER["standoff_h"] - MO["body_length"],
        rotor_adapter_plate_front=s_rotor_hub_rear + off,
        nabe_rear=s_rotor_hub_rear + off,
        nabe_front=s_rotor_hub_front + off,
        spinner_tip=s_spinner_tip + off,
        spinner_base=s_rotor_hub_front + off,   # Ring der Kappe sitzt auf dem Nabenbund
        blade_stack_z=s_rotor_hub_front + off + NABE["z_stack"],
    )
    L["vorlaenge"] = L["containment_start"] - FL["thickness"]
    L["nachlaenge"] = L["einlauf_rear_face"] - MF["thickness"] - L["containment_end"]
    L["einlauf_len"] = L["einlauf_rear_face"] + MF["spigot_depth"]
    L["vane_zone_start"] = L["stator_offset"] + MF["thickness"]
    L["vane_center"] = L["vane_zone_start"] + STATOR["vane_zone"] / 2.0
    L["vent_center"] = L["vane_zone_start"] + STATOR["vane_zone"] + STATOR["vent_zone"] / 2.0
    L["strut_center"] = (L["vane_zone_start"] + STATOR["vane_zone"] + STATOR["vent_zone"]
                         + STATOR["strut_margin"] - STATOR["strut_z_min"])   # Stapelpunkt
    L["stator_hub_rear"] = L["vane_zone_start"] + STATOR["hub_len_behind_flange"]
    L["heckkegel_offset"] = L["stator_hub_rear"]
    L["grille_offset"] = L["stator_hub_rear"] + STATOR_HECK["tail_zone"]
    L["stator_heck_len"] = L["grille_offset"] - L["stator_offset"]
    assert L["nachlaenge"] >= nachlauf_min - 1e-9, L
    assert L["vorlaenge"] >= 0.0, L
    return L


AXIAL = axial_layout()
CONTAINMENT["length"] = AXIAL["containment_len"]


def coupling_layout():
    """Axiale Lage der Kupplung (Rev. 4), z < 0 stromauf der Einlauf-Stirn z = 0."""
    K = COUPLING
    tf, h, L, seat = K["crown_flange_t"], K["ring_h"], K["free_len"], K["skin_seat_len"]
    b_end = -(tf + h)                  # Bundende Krone B (= Beginn freie Haut, stromab)
    a_end = b_end - L                  # Bundende Krone A
    return dict(
        crown_b_flange=(-tf, 0.0), ring_b=(b_end, -tf), b_end=b_end,
        free=(a_end, b_end), a_end=a_end,
        ring_a=(a_end - h, a_end), crown_a_flange=(a_end - h - tf, a_end - h),
        diffusor_face=a_end - h - tf,
        skin=(a_end - seat, b_end + seat),
        length=tf + h + L + h + tf,
        r_skin_o=K["r_skin"] + K["skin_t"],
    )


COUPLING_AX = coupling_layout()


def containment_blank_size() -> dict:
    od = DUCT_ID + 2 * CONTAINMENT["wall_min"]
    width = math.pi * (od + CONTAINMENT["sheet_thickness"]) + CONTAINMENT["blank_overlap"]
    # Blech liegt zwischen unterer Schulter und Stuetzkegel, 0,5 mm Luft
    height = CONTAINMENT["length"] - 0.5
    return dict(od_casing=od, blank_width=width, blank_height=height)


CONTAINMENT_BLANK = containment_blank_size()

# ---------------------------------------------------------------------------
# 8. Verbindungselemente / Toleranzen
# ---------------------------------------------------------------------------

FASTENER_M3 = dict(
    insert_hole_d=4.0,
    insert_length=5.7,
    insert_blind_depth=6.2,     # mm, Sackloch = Einsatzlaenge + 0.5 mm Reserve
    clearance_hole_d=3.4,
    head_d=5.5,
)

FITS = dict(
    blade_root_clearance_per_side=BLADE_ROOT["clearance_per_side"],
    spigot_clearance_dia=MODULE_FLANGE["spigot_clearance_dia"],
    bore_runout_budget_radial=0.25,
    bore_roundness_max=0.15,
    bore_position_tol_dia=0.30,
)

TOLERANCE_CLASS_FDM = "ISO 2768-m"
TOLERANCE_CLASS_SLS_SLA = "ISO 2768-f"

# Vernetzung (absolut, nicht relativ zur Kantenlaenge!). Massgebend ist der
# Sehnenfehler 0,01 mm (Lastenheft). Die Lastenheft-Winkeltoleranz 0,5 Grad
# wurde bewusst auf 5 Grad gelockert: bei 0,5 Grad ergaebe die runde
# Schaufelnase (Radius < 1 mm) > 100 MB je Schaufel-STL ohne
# Genauigkeitsgewinn - der Sehnenfehler bleibt ueberall <= 0,01 mm.
MESH_STL = dict(tolerance=0.01, angular_deg=5.0)      # Fertigungs-STL
MESH_VIEWER = dict(tolerance=0.03, angular_deg=8.0)   # GLB fuer den Handy-Viewer

# ---------------------------------------------------------------------------
# 9. Fertigungsrandbedingungen
# ---------------------------------------------------------------------------

PRINT_FDM = dict(
    printer="Bambu Lab P2S",
    build_volume=(256.0, 256.0, 256.0),
    part_envelope_max=(240.0, 240.0, 240.0),
    nozzle_d=0.4,
    wall_multiple=0.4,
    max_overhang_deg=45.0,
    base_chamfer=0.4,
)

PRINT_SLS = dict(
    bbox_max=(100.0, 100.0, 100.0),
    min_wall=1.0,
)

PRINT_SLA = dict(
    bbox_max=(100.0, 100.0, 100.0),
    min_wall=0.8,
)

# ---------------------------------------------------------------------------
# 10. Werkstoffe
# ---------------------------------------------------------------------------

MATERIALS = dict(
    PA12=dict(density_kg_m3=1010.0, rm_mpa=48.0, e_mpa=1650.0, process="SLS"),
    PETG=dict(density_kg_m3=1270.0, process="FDM"),
    TPU68D=dict(density_kg_m3=1260.0, process="FDM"),      # Bambu TPU for AMS, Datenblatt
    GUMMI=dict(density_kg_m3=930.0, process="Kaufteil (Naturkautschuk-/Latexfolie)"),
    ALU=dict(density_kg_m3=2700.0, process="Kaufteil (Alu-Profil 20x20)"),
    PETG_GELB=dict(density_kg_m3=1270.0, process="FDM"),   # Not-Aus-Gehaeuse (gelbes PETG)
    ELEKTRONIK=dict(density_kg_m3=400.0, process="Kaufteil"),   # Ersatzdichte Huellquader (ANNAHME)
    NOTAUS=dict(density_kg_m3=900.0, process="Kaufteil"),
    TOUGH_RESIN=dict(density_kg_m3=1100.0, process="SLA"),
    STAHLBLECH_VERZINKT=dict(density_kg_m3=7850.0, rm_mpa=300.0, process="Blech, gerollt"),
)

STAHL_FESTIGKEIT_SF_MIN = 4.0

# ---------------------------------------------------------------------------
# 11. Stueckliste-Grundgeruest (Rev. 2: 13 statt 15 Teile - Deckscheibe im
#     Rotoradapter, Heckmodul im Stator-Heckmodul aufgegangen)
# ---------------------------------------------------------------------------

PARTS = [
    dict(nr=1, name="Einlaufmodul", process="FDM", material="PETG", qty=1),
    dict(nr=2, name="Spinner", process="FDM", material="PETG", qty=1),
    dict(nr=3, name="Nabe", process="SLS", material="PA12", qty=1),
    dict(nr=4, name="Schaufel_Rotor", process="SLS", material="PA12", qty=Z_ROTOR),
    dict(nr=5, name="Rotoradapter", process="SLS", material="PA12", qty=1),
    dict(nr=6, name="Stator_Heckmodul", process="FDM", material="PETG", qty=1),
    dict(nr=7, name="Motoradapter", process="FDM", material="PETG", qty=1),
    dict(nr=8, name="Heckkegel", process="FDM", material="PETG", qty=1),
    dict(nr=9, name="Schutzgitter", process="FDM", material="PETG", qty=1),
    dict(nr=10, name="Pruefring_Gehaeusebohrung", process="FDM", material="PETG", qty=1),
    dict(nr=11, name="Pruefstueck_Flansch", process="FDM", material="PETG", qty=1),
    dict(nr=12, name="Pruefstueck_Schaufelfuss", process="SLS", material="PA12", qty=1),
    dict(nr=13, name="Pruefstueck_Nabensegment", process="SLS", material="PA12", qty=1),
    dict(nr=14, name="Klemmring_Diffusor", process="FDM", material="PETG", qty=1),
    dict(nr=15, name="Klemmring_Ventilator", process="FDM", material="PETG", qty=1),
    dict(nr=16, name="Aderkrone_Diffusor", process="FDM", material="TPU68D", qty=1),
    dict(nr=17, name="Aderkrone_Ventilator", process="FDM", material="TPU68D", qty=1),
    dict(nr=18, name="Daempferelement", process="FDM", material="TPU68D", qty=4),
    dict(nr=19, name="Zentrierlehre", process="FDM", material="PETG", qty=1),
    dict(nr=20, name="Ventilatortraeger", process="FDM", material="PETG", qty=1),
    dict(nr=21, name="Netzteilhalter", process="FDM", material="PETG", qty=2),
    dict(nr=22, name="Elektronikgehaeuse", process="FDM", material="PETG", qty=1),
    dict(nr=23, name="Elektronikdeckel", process="FDM", material="PETG", qty=1),
    dict(nr=24, name="NotAus_Gehaeuse", process="FDM", material="PETG", qty=1),
    dict(nr=25, name="Kabelkanal", process="FDM", material="PETG", qty=5),
    dict(nr=26, name="Kabelkanal_Deckel", process="FDM", material="PETG", qty=5),
    dict(nr=27, name="Zugentlastung", process="FDM", material="PETG", qty=3),
]


if __name__ == "__main__":
    ml = MEANLINE
    print(f"omega = {ml.omega:.2f} rad/s, Ca = {ml.ca:.2f} m/s, eta_aero = {ETA_AERO:.3f}")
    print(f"w = {ml.w_specific:.1f} J/kg, K = {ml.k_vortex:.4f} m^2/s, "
          f"Nabenmarge = {ml.hub_margin*100:.1f} %")
    assert ml.hub_margin > 0, "Potentialwirbel an der Nabe nicht konsistent (dCu > U)"
    for s in ml.stations:
        assert s.de_haller >= 0.72, f"de-Haller-Kriterium verletzt an Schnitt {s.index}"
        assert s.de_haller_stator >= 0.72, f"Stator de-Haller verletzt an Schnitt {s.index}"
        assert s.diffusion_rotor < 0.45, f"Rotor-Diffusionszahl >= 0,45 an Schnitt {s.index}"
        assert s.diffusion_stator < 0.45, f"Stator-Diffusionszahl >= 0,45 an Schnitt {s.index}"
        print(f"  {s.index}: r={s.r_mm:5.1f}  R: c={s.chord_rotor:4.1f} sig={s.solidity_rotor:.2f} "
              f"xi={s.stagger_rotor_deg:5.1f} th={s.camber_rotor_deg:5.1f} D={s.diffusion_rotor:.3f} "
              f"dH={s.de_haller:.3f} | S: c={s.chord_stator:4.1f} sig={s.solidity_stator:.2f} "
              f"xi={s.stagger_stator_deg:5.1f} th={s.camber_stator_deg:5.1f} D={s.diffusion_stator:.3f}")
    print("Plattform:", {k: round(v, 2) for k, v in PLATFORM.items()})
    print("Nabe:", NABE)
    print("Axial:", {k: round(v, 1) for k, v in AXIAL.items()})
    print("Leistungsbilanz:", {k: round(v, 2) for k, v in POWER.items()})
    print("Containment-Blechzuschnitt:", {k: round(v, 1) for k, v in CONTAINMENT_BLANK.items()})
    print("OK: alle Konsistenzpruefungen bestanden.")

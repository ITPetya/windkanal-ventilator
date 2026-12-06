"""
Zentrale Parameterdatei fuer den Windkanal-Axialventilator.

Alle Bauteilskripte importieren ausschliesslich aus diesem Modul. Die
Geschwindigkeitsdreieck-/Schaufelauslegung wird hier als Funktion der
Eingabegroessen berechnet (nicht als feste Tabelle) - sie folgt exakt der
Herleitung in docs/Auslegungsbericht.md, sodass eine Aenderung von Q,
Delta p_t, n, D_Nabe etc. automatisch durch alle Bauteile durchschlaegt.

Alle Masse in mm, Winkel in Grad, sofern nicht anders vermerkt. Interne
Rechnungen (Geschwindigkeiten, Kraefte) in SI-Einheiten (m, m/s, N, Pa).
"""

import math
from dataclasses import dataclass, field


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

D_HUB = 56.0                     # mm, ANNAHME (statt ca. 50 mm, Bericht Abschn. 2)
D_TIP_BLADE = DUCT_ID - 2 * TIP_CLEARANCE   # mm, Rotor-Blattspitzendurchmesser

N_STATIONS = 5                   # radiale Schnitte, Nabe bis Spitze (Vorgabe: >=5)

ETA_HYDRAULISCH = 0.85           # ANNAHME: Schaufelreihen-Wirkungsgrad
ETA_MASSSTAB = 0.75              # ANNAHME: Spalt-/Rauheits-/Reibungsabschlag
ETA_MOTOR = 0.80                 # ANNAHME: BLDC+ESC Wirkungsgrad Teillast

# ---------------------------------------------------------------------------
# 2. Schaufelgeometrie-Eingaben (Sehnenverjuengung, Schaufelzahlen, Profil)
# ---------------------------------------------------------------------------

Z_ROTOR = 7                      # Schaufelzahl Rotor
Z_STATOR = 11                    # Schaufelzahl Stator (teilerfremd zu Z_ROTOR)
assert math.gcd(Z_ROTOR, Z_STATOR) == 1, "Rotor/Stator-Schaufelzahl muss teilerfremd sein"

ROTOR_CHORD_HUB = 26.0           # mm
ROTOR_CHORD_TIP = 18.0           # mm
ROTOR_T_OVER_C = 0.09            # Dicken-Sehnen-Verhaeltnis (ANNAHME, niedriges Re)

STATOR_CHORD_HUB = 22.0          # mm
STATOR_CHORD_TIP = 16.0          # mm
STATOR_T_OVER_C = 0.09

# Schaufelfuss (Schwalbenschwanz, axial einschiebbar - Begruendung Bericht 15)
BLADE_ROOT = dict(
    neck_width=6.0,              # mm, engster Querschnitt (Spannungsnachweis)
    neck_height=3.0,             # mm
    base_width=9.0,              # mm, Fussbreite an der Nabenaussenseite
    dovetail_angle_deg=60.0,     # Flankenwinkel gegen Herausziehen
    engagement_length=20.0,      # mm, axiale Einschublaenge in die Nabennut
    clearance_per_side=0.125,    # mm, Spielpassung 0,10-0,15 mm/Seite (Mittelwert)
)

# ---------------------------------------------------------------------------
# 3. Mittelschnitt-Berechnung (identisch zu Bericht Abschnitt 3-7)
# ---------------------------------------------------------------------------

def _omega(n_rpm: float) -> float:
    return 2.0 * math.pi * n_rpm / 60.0


def _annulus_area_m2(r_hub_m: float, r_tip_m: float) -> float:
    return math.pi * (r_tip_m ** 2 - r_hub_m ** 2)


@dataclass
class Station:
    index: int
    r_mm: float
    U: float            # m/s, Umfangsgeschwindigkeit
    dCu: float          # m/s, vom Rotor aufgepraegte Zusatzdrallgeschwindigkeit
    beta1_deg: float
    beta2_deg: float
    W1: float
    W2: float
    de_haller: float
    alpha2_deg: float   # absoluter Abstroemwinkel Rotor = Zustroemwinkel Stator
    chord_rotor: float
    stagger_rotor_deg: float
    camber_rotor_deg: float
    solidity_rotor: float
    diffusion_rotor: float
    chord_stator: float
    stagger_stator_deg: float
    camber_stator_deg: float
    solidity_stator: float
    diffusion_stator: float
    de_haller_stator: float


@dataclass
class MeanlineResult:
    r_hub_m: float
    r_tip_m: float
    omega: float
    ca: float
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
    eta_h: float = ETA_HYDRAULISCH,
    d_hub: float = D_HUB,
    d_tip_blade: float = D_TIP_BLADE,
    n_stations: int = N_STATIONS,
    z_rotor: int = Z_ROTOR,
    z_stator: int = Z_STATOR,
    chord_rotor_hub: float = ROTOR_CHORD_HUB,
    chord_rotor_tip: float = ROTOR_CHORD_TIP,
    chord_stator_hub: float = STATOR_CHORD_HUB,
    chord_stator_tip: float = STATOR_CHORD_TIP,
) -> MeanlineResult:
    """Freier-Wirbel-Mittelschnittauslegung, siehe Auslegungsbericht Abschnitt 3-7."""
    r_hub_m = d_hub / 2.0 / 1000.0
    r_tip_m = d_tip_blade / 2.0 / 1000.0

    omega = _omega(n_rpm)
    area = _annulus_area_m2(r_hub_m, r_tip_m)
    ca = q / area

    w_specific = dp_t / (rho * eta_h)     # J/kg, erforderliche Euler-Arbeit
    k_vortex = w_specific / omega          # m^2/s, Potentialwirbel-Konstante

    hub_limit = omega * r_hub_m ** 2
    hub_margin = (hub_limit - k_vortex) / hub_limit

    # radiale Schnitte mit gleicher Ringflaeche
    r2_hub = r_hub_m ** 2
    r2_tip = r_tip_m ** 2
    stations = []
    for i in range(n_stations):
        f = i / (n_stations - 1)
        r2 = _lerp(r2_hub, r2_tip, f)
        r_m = math.sqrt(r2)
        span_f = (r_m - r_hub_m) / (r_tip_m - r_hub_m)

        U = omega * r_m
        dCu = k_vortex / r_m

        beta1 = math.degrees(math.atan2(U, ca))
        beta2 = math.degrees(math.atan2(U - dCu, ca))
        W1 = math.hypot(ca, U)
        W2 = math.hypot(ca, U - dCu)
        de_haller = W2 / W1

        alpha2 = math.degrees(math.atan2(dCu, ca))

        chord_rotor = _lerp(chord_rotor_hub, chord_rotor_tip, span_f)
        stagger_rotor = (beta1 + beta2) / 2.0
        camber_rotor = beta1 - beta2
        solidity_rotor = z_rotor * (chord_rotor / 1000.0) / (2 * math.pi * r_m)
        diffusion_rotor = (1 - de_haller) + dCu / (2 * solidity_rotor * W1)

        chord_stator = _lerp(chord_stator_hub, chord_stator_tip, span_f)
        c2 = math.hypot(ca, dCu)
        de_haller_stator = ca / c2
        stagger_stator = alpha2 / 2.0
        camber_stator = alpha2
        solidity_stator = z_stator * (chord_stator / 1000.0) / (2 * math.pi * r_m)
        diffusion_stator = (1 - de_haller_stator) + dCu / (2 * solidity_stator * c2)

        stations.append(Station(
            index=i + 1,
            r_mm=r_m * 1000.0,
            U=U, dCu=dCu,
            beta1_deg=beta1, beta2_deg=beta2, W1=W1, W2=W2, de_haller=de_haller,
            alpha2_deg=alpha2,
            chord_rotor=chord_rotor, stagger_rotor_deg=stagger_rotor,
            camber_rotor_deg=camber_rotor, solidity_rotor=solidity_rotor,
            diffusion_rotor=diffusion_rotor,
            chord_stator=chord_stator, stagger_stator_deg=stagger_stator,
            camber_stator_deg=camber_stator, solidity_stator=solidity_stator,
            diffusion_stator=diffusion_stator, de_haller_stator=de_haller_stator,
        ))

    return MeanlineResult(
        r_hub_m=r_hub_m, r_tip_m=r_tip_m, omega=omega, ca=ca,
        k_vortex=k_vortex, hub_margin=hub_margin, stations=stations,
    )


MEANLINE = compute_meanline()


def rotor_station(i: int) -> Station:
    """1-indiziert, 1 = Nabe, N_STATIONS = Spitze."""
    return MEANLINE.stations[i - 1]


# ---------------------------------------------------------------------------
# 4. Leistungsbilanz (Bericht Abschnitt 8)
# ---------------------------------------------------------------------------

def power_balance(
    q: float = Q_DESIGN, dp_t: float = DP_T_DESIGN,
    eta_massstab: float = ETA_MASSSTAB, eta_motor: float = ETA_MOTOR,
) -> dict:
    p_fluid = dp_t * q
    eta_vent = ETA_HYDRAULISCH * eta_massstab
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
# 5. Motor (ANNAHME: Referenzmodell T-Motor MN2806 KV300, s. Bericht Abschn. 8)
#    -> wird NUR ueber motoradapter.py / rotoradapter.py eingebunden, damit
#       bei Motorwechsel nur diese zwei Teile neu erzeugt werden muessen.
# ---------------------------------------------------------------------------

MOTOR = dict(
    bezeichnung="T-Motor MN2806 KV300 (Referenz, ANNAHME)",
    kv=300,
    spannung_v=24.0,
    bell_od=34.8,            # mm, Aussendurchmesser Motorglocke (ANNAHME)
    bell_length=30.0,         # mm, Baulaenge der Glocke ab Montageflansch (ANNAHME)
    can_od=27.5,              # mm, Statorgehaeuse-Durchmesser unter der Glocke (ANNAHME)
    shaft_d=4.0,              # mm, Wellendurchmesser (ANNAHME)
    shaft_free_length=8.0,    # mm, freies Wellenende ab Montageflansch (ANNAHME)
    mount_pcd_inner=12.0,     # mm, innerer Lochkreis X-Muster (ANNAHME)
    mount_pcd_outer=16.0,     # mm, aeusserer Lochkreis X-Muster (ANNAHME)
    mount_screw="M3",
    mount_hole_count=4,
    gewicht_g=95.0,
)

MOTOR_ADAPTER = dict(
    wall=3.2,                 # mm, Wandstaerke (Vielfaches 0.4)
    screw_boss_d=7.0,         # mm, Aussendurchmesser der Schraubendome
)

ROTOR_ADAPTER = dict(
    bore_clearance=0.10,      # mm, Spiel auf Motorglocken-Aussendurchmesser
    wall=3.0,                 # mm
    hub_interface_d=30.0,     # mm, Passdurchmesser zur Nabenbohrung
)

ESC = dict(
    bezeichnung="6S BLHeli_32 ESC 40A (ANNAHME)",
    dauerstrom_a=40.0,
)

# ---------------------------------------------------------------------------
# 6. Containment (Bericht Abschnitt 9-10)
# ---------------------------------------------------------------------------

CONTAINMENT = dict(
    sheet_thickness=0.5,          # mm, Parameterbereich 0.5-1.0
    wall_min=4.0,                 # mm, Mindestwandstaerke Einlaufmodul im Bereich
    shoulder_height=2.0,          # mm, >= sheet_thickness + 1 mm
    length=85.0,                  # mm, Laufrad (Nabe, 40 mm) axial + 2x mittlere Schaufelsehne (22 mm)
    blank_overlap=20.0,           # mm, Ueberlappung Blechzuschnitt
    material="verzinktes Stahlband, DX51D+Z-aehnlich (ANNAHME)",
    rm_mpa=300.0,                 # ANNAHME, Zugfestigkeit Blech
    tau_mpa=180.0,                # ANNAHME, Scherfestigkeit ~ 0.6*Rm
)

def containment_blank_size() -> dict:
    od = DUCT_ID + 2 * CONTAINMENT["wall_min"]
    width = math.pi * od + CONTAINMENT["blank_overlap"]
    height = CONTAINMENT["length"] + 2 * 5.0
    return dict(od_casing=od, blank_width=width, blank_height=height)


CONTAINMENT_BLANK = containment_blank_size()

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

# Generischer Gehaeuseflansch zwischen Einlauf-/Stator-/Heckmodul
MODULE_FLANGE = dict(
    bore_id=150.0,
    outer_d=180.0,
    n_bolts=6,
    pcd=168.0,
    spigot_d=156.0,            # mm, Zentrierbund Aussendurchmesser (Vaterteil)
    spigot_clearance_dia=0.15, # mm Spiel im Durchmesser (Bericht Abschn. 11)
    spigot_depth=3.0,
    thickness=5.0,
    wall=3.2,                  # mm, Vielfaches von 0.4
)

GRILLE_MOUNT = dict(
    outer_d=180.0,
    n_bolts=6,
    pcd=168.0,
    max_opening=6.0,           # mm, Maschenweite (ANNAHME, finger-sicher, ISO 13857)
    rim_width=4.0,
    thickness=4.0,             # mm, Rahmendicke
    n_rings=5,                 # konzentrische Ringe als Fingerschutz
)

# ---------------------------------------------------------------------------
# 7b. Modul- und Bauteilgeometrie (Laengen, Naben, Spinner, Deckscheibe, ...)
# ---------------------------------------------------------------------------

SHELL_WALL = 3.2                 # mm, Standard-Gehaeusewandstaerke FDM (Vielfaches 0.4)
SHELL_OD = DUCT_ID + 2 * SHELL_WALL   # mm, Aussendurchmesser der Kanalwand ausserhalb des Containment-Bereichs

NABE = dict(
    length=40.0,                 # mm, axiale Baulaenge der Nabe
    bore_d=ROTOR_ADAPTER["hub_interface_d"] + 0.2,   # mm, Bohrung fuer Rotoradapter (0.1mm Spiel/Seite)
    adapter_bolt_pcd=42.0,        # mm, Lochkreis Rotoradapter<->Nabe (zwischen Bohrung und Nabenaussenradius)
    adapter_bolt_count=3,
    spinner_boss_pcd=40.0,        # mm, Lochkreis fuer Spinner-Befestigung
    spinner_boss_count=3,
    deckscheibe_bolt_pcd=48.0,    # mm, Lochkreis Deckscheibe<->Nabe (zwischen den Schaufeln)
)

DECKSCHEIBE = dict(
    thickness=4.0,                # mm
    bore_d=NABE["bore_d"],
)

SPINNER = dict(
    length=45.0,                  # mm, Baulaenge Nasenkappe
    wall=1.6,                     # mm, Vielfaches 0.4
    tip_radius=3.0,                # mm, Rundung an der Spitze
    bolt_pcd=NABE["spinner_boss_pcd"],
    bolt_count=NABE["spinner_boss_count"],
)

EINLAUFMODUL = dict(
    vorlaenge=25.0,                 # mm, Uebergang Flansch -> Containment-Beginn
    nachlaenge=5.0,                  # mm, Containment-Ende -> Rueckflansch (klein gehalten,
    # damit das Laufrad bei der gegebenen Motor-/Adapter-Baulaenge innerhalb
    # des Containment-Bereichs bleibt, s. scripts/assembly.py)
    # Gesamtlaenge = vorlaenge + CONTAINMENT.length + nachlaenge
)

STATORMODUL = dict(
    hub_od=D_HUB,                  # mm, zentrale Nabe fuer Motoradapter (gleich wie Rotor-Nabe)
    axial_laenge=28.0,              # mm, Baulaenge (>= Statorsehne ~21 mm + Randbereiche;
    # klein gehalten, damit das Laufrad axial im Containment-Bereich bleibt)
    cable_channel_w=4.0,             # mm, Kabelkanal-Breite (3 Motorphasenleitungen)
    cable_channel_h=3.0,             # mm, Kabelkanal-Tiefe
    cable_channel_vane_index=0,      # welche Leitschaufel den Kanal erhaelt
)

HECKMODUL = dict(
    auslass_laenge=40.0,            # mm, Laenge der Aussenschale hinter dem Stator bis Gitterflansch
)

HECKKEGEL = dict(
    laenge=40.0,                    # mm, Kegellaenge ab Statornabe-Rueckflaeche
    spitzenradius=3.0,               # mm
    bolt_pcd=22.0,                    # mm, gleich wie Nabe-Rotoradapter fuer Normteile
    bolt_count=3,
)

TESTPIECES = dict(
    ring_bore_test_height=15.0,     # mm, Gehaeusebohrungs-Pruefring
    ring_bore_test_wall=4.0,         # mm
    flansch_test_arc_deg=70.0,       # mm, Bogenausschnitt mit 2 Einsatzbohrungen
    schaufelfuss_test_length=25.0,   # mm, axiale Laenge der Fuss-Probe
    nabensegment_test_arc_deg=90.0,  # Grad, Ausschnitt der Nabe mit einer Nut
)

# ---------------------------------------------------------------------------
# 8. Verbindungselemente / Toleranzen
# ---------------------------------------------------------------------------

FASTENER_M3 = dict(
    insert_hole_d=4.0,
    insert_length=5.7,
    insert_blind_depth=6.2,     # mm, Sackloch = Einsatzlaenge + 0.5 mm Reserve
    clearance_hole_d=3.4,
)

FITS = dict(
    blade_root_clearance_per_side=BLADE_ROOT["clearance_per_side"],
    spigot_clearance_dia=MODULE_FLANGE["spigot_clearance_dia"],
    bore_runout_budget_radial=0.25,   # mm, Rundheit+Koaxialitaet zur Motorachse
    bore_roundness_max=0.15,          # mm
    bore_position_tol_dia=0.30,       # mm (Durchmesserzone)
)

TOLERANCE_CLASS_FDM = "ISO 2768-m"
TOLERANCE_CLASS_SLS_SLA = "ISO 2768-f"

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
    base_chamfer=0.4,             # mm, gegen Elefantenfuss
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
    TOUGH_RESIN=dict(density_kg_m3=1100.0, process="SLA"),
    STAHLBLECH_VERZINKT=dict(density_kg_m3=7850.0, rm_mpa=300.0, process="Blech, gerollt"),
)

STAHL_FESTIGKEIT_SF_MIN = 4.0

# ---------------------------------------------------------------------------
# 11. Stueckliste-Grundgeruest (Prozess/Werkstoff/Anzahl je Bauteil)
#     Masse (bbox, Gewicht, Schwerpunkt) werden vom Pruefskript aus dem
#     tatsaechlichen CAD-Modell ergaenzt, nicht hier geschaetzt.
# ---------------------------------------------------------------------------

PARTS = [
    dict(nr=1, name="Einlaufmodul", process="FDM", material="PETG", qty=1),
    dict(nr=2, name="Spinner", process="FDM", material="PETG", qty=1),
    dict(nr=3, name="Nabe", process="SLS", material="PA12", qty=1),
    dict(nr=4, name="Schaufel_Rotor", process="SLS", material="PA12", qty=Z_ROTOR),
    dict(nr=5, name="Deckscheibe", process="SLS", material="PA12", qty=1),
    dict(nr=6, name="Rotoradapter", process="SLS", material="PA12", qty=1),
    dict(nr=7, name="Statormodul", process="FDM", material="PETG", qty=1),
    dict(nr=8, name="Motoradapter", process="FDM", material="PETG", qty=1),
    dict(nr=9, name="Heckmodul_Aussenschale", process="FDM", material="PETG", qty=1),
    dict(nr=10, name="Heckkegel", process="FDM", material="PETG", qty=1),
    dict(nr=11, name="Schutzgitter", process="FDM", material="PETG", qty=1),
    dict(nr=12, name="Pruefring_Gehaeusebohrung", process="FDM", material="PETG", qty=1),
    dict(nr=13, name="Pruefstueck_Flansch", process="FDM", material="PETG", qty=1),
    dict(nr=14, name="Pruefstueck_Schaufelfuss", process="SLS", material="PA12", qty=1),
    dict(nr=15, name="Pruefstueck_Nabensegment", process="SLS", material="PA12", qty=1),
]


if __name__ == "__main__":
    # Kurze Konsistenzpruefung beim direkten Aufruf (python params/parameters.py)
    print(f"omega = {MEANLINE.omega:.2f} rad/s, Ca = {MEANLINE.ca:.2f} m/s")
    print(f"K = {MEANLINE.k_vortex:.4f} m^2/s, Nabenmarge = {MEANLINE.hub_margin*100:.1f} %")
    assert MEANLINE.hub_margin > 0, "Potentialwirbel an der Nabe nicht konsistent (ΔCu > U)"
    for s in MEANLINE.stations:
        assert s.de_haller >= 0.72, f"de-Haller-Kriterium verletzt an Schnitt {s.index}"
        assert s.de_haller_stator >= 0.72, f"Stator de-Haller verletzt an Schnitt {s.index}"
        print(f"  Schnitt {s.index}: r={s.r_mm:6.2f} mm  beta1={s.beta1_deg:5.2f}  "
              f"beta2={s.beta2_deg:5.2f}  deHaller={s.de_haller:.3f}  D={s.diffusion_rotor:.3f}")
    print("Leistungsbilanz:", {k: round(v, 2) for k, v in POWER.items()})
    print("Containment-Blechzuschnitt:", {k: round(v, 1) for k, v in CONTAINMENT_BLANK.items()})
    print("OK: alle Konsistenzpruefungen bestanden.")

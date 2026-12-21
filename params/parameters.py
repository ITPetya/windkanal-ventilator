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

# Rev. 5 Nachtrag: Schrumpfkompensation der Kanalbohrung (FDM). Pruefring 10
# (PETG, P2S, stehend, 4 Wandlinien): Ø149,70 / 149,70 / 150,15 / 149,85 /
# 149,95 / 149,65, Mittel 149,83 (-0,17). Alle Bohrungen, die den
# Stroemungskanal bilden (01, 06, 09, 10, 16, 17, 31, 32), werden im CAD um
# FDM_BORE_COMP im Durchmesser groesser gezeichnet; gedruckt ergeben sie das
# Nennmass. Nicht auf Bohrungen fuer Einsaetze/Schrauben/Stifte. Alle
# Rechnungen (Spitzenspiel, Stufen, Druckverluste) laufen mit Nennmassen.
FDM_BORE_COMP = 0.15             # mm im Durchmesser (gemessen -0,17, gerundet)
# Aussendurchmesser (Wellen) gedruckter Lehren: ANNAHME 0 - Aussendurchmesser
# des Pruefrings (Soll 158,0) messen; ist er um x zu klein, x eintragen (Teil 19).
FDM_SHAFT_COMP = 0.0


def bore_r_cad(r_nominal):
    """CAD-Radius einer Kanalbohrung (FDM) fuer den gedruckten Nennradius."""
    return r_nominal + FDM_BORE_COMP / 2.0

D_HUB = 60.0                     # mm, ANNAHME (Rev. 2: 60 statt 56 mm, obere Grenze
                                 # der Vorgabe 45-60 mm, Bericht Abschnitt 2)
D_TIP_BLADE = DUCT_ID - 2 * TIP_CLEARANCE   # mm, Rotor-Blattspitzendurchmesser

N_STATIONS = 5                   # radiale Auslegungsschnitte, Nabe bis Spitze (>=5)

# Drehrichtung des Rotors um die +Z-Achse (= Stroemungsrichtung).
# +1: mathematisch positiv um +Z, d.h. von der Einlaufseite (stromauf, in
# Stroemungsrichtung blickend) gesehen IM UHRZEIGERSINN. Die Schaufel-
# geometrie von Rotor UND Stator wird aus diesem Vorzeichen erzeugt.
ROTATION_SIGN = +1

# Rev. 5: Drallverteilung mit Starrkoerperanteil (Bericht Abschnitt 4,
# params/aero.py). C_u2(r) = C_uN [F r/r_N + (1-F) r_N/r]; F = 0 ist der
# Potentialwirbel von Rev. 2-4. Mit F > 0 wird die Nabe entlastet und die
# Spitze staerker belastet, die Axialgeschwindigkeit folgt aus dem radialen
# Gleichgewicht (an der Nabe kleiner, an der Spitze groesser).
VORTEX_SHARE = 0.40              # Anteil Starrkoerperdrall am Nabendrall (Vorgabe ca. 0,4)

# ---------------------------------------------------------------------------
# Wirkungsgradkette (Rev. 5, eindeutige Definitionen, Bericht Abschnitt 8):
#   eta_Gitter  Profil- und Sekundaerverluste von Rotor + Leitrad (total-total)
#   eta_Stufe   = eta_Gitter - Spaltabschlag; Dp_t,Stufe = rho * eta_Stufe * w_Euler
#   Dp_t,Vent   = Dp_t,Stufe - Druckverluste der Einbauten (DRUCKBUDGET, in Pa)
#   P_Welle     = rho Q w_Euler + P_Kuehlstrom + P_Radseite
#   eta_Vent    = Q Dp_t,Vent / P_Welle               (Ventilator gesamt, Welle -> Luft)
#   eta_Antrieb = eta_Motor * eta_Regler              (DC-Leistung -> Welle)
#   eta_DC      = eta_Vent * eta_Antrieb              (Luft / DC-Leistung am Motor)
#   eta_AC      = eta_DC * eta_Netzteil               (Luft / Netzleistung)
# Rev. 2-4 rechneten eta_aero = 0,85 - Spalt = 0,816 fuer den Druck und
# einen pauschalen Faktor eta_Rest = 0,78 nur fuer die Leistung.
# ---------------------------------------------------------------------------
ETA_GITTER = 0.755               # ANNAHME: Re 5-11*10^4, gedruckte Oberflaeche (Rev. 2-4: 0,85)
# Spaltverlust: ca. 2 Prozentpunkte Wirkungsgrad je 1 % Spalt/Schaufelhoehe (Lakshminarayana)
ETA_SPALT_ABSCHLAG = 2.0 * TIP_CLEARANCE / ((D_TIP_BLADE - D_HUB) / 2.0)
ETA_STUFE = ETA_GITTER - ETA_SPALT_ABSCHLAG      # = 0,721, wirkt auf den Druck
ETA_STUFE_PESSIMISTISCH = 0.62   # Empfindlichkeit: damit muss die Drehzahlreserve reichen
ETA_MOTOR = 0.85                 # ANNAHME: Wicklung, Eisen, Lager bei ca. 20 % Last
ETA_REGLER = 0.95                # ANNAHME: integrierter Regler
ETA_ANTRIEB = ETA_MOTOR * ETA_REGLER
ETA_NETZTEIL = 0.88              # LRS-350-24, Datenblatt (230 VAC)

# Auslassgitter (Teil 09). Rev. 5: stroemungsparallele, profilierte Ringlamellen.
# Fingerschutz nach ISO 13857 Tab. 4: Schlitz e <= 12 mm -> Sicherheitsabstand
# >= 100 mm; Gitter bis Rotor ca. 235 mm. Rev. 1-4: Ringe 1,6 mm rechteckig,
# 6 mm Maschenweite, 4 mm tief.
AUSLASSGITTER = dict(
    opening=12.0,             # mm, lichte Weite zwischen den Ringen (Schlitz)
    slat_t=1.2,               # mm, Lamellendicke (3 Bahnen)
    depth=10.0,               # mm, Lamellentiefe in Stroemungsrichtung (Steifigkeit)
    spokes=6, spoke_t=1.6,    # Speichen, ebenfalls profiliert
    profiled=True,            # profiliert: spitz auslaufende Hinterkante (4 mm, 0,4 mm Kante)
    # Rev. 5 Nachtrag: Bettseite (= stromauf) flach in voller Lamellendicke, keine
    # 45-Grad-Nase mehr (stand mit Breite 0 auf dem Bett). Stumpfe Vorderkante.
    le_flat=True,
    foot_h=0.6,               # mm, mindestens so hoch volle Dicke ab dem Bett (Pruefskript)
    safety_distance=100.0,    # mm, ISO 13857 Tab. 4, Schlitz 10 < e <= 12
)

# Kuehlstrom durch Motor und Regler (Etappe 2, Bericht Abschnitt 8a)
KUEHLSTROM_LS = 2.5              # l/s, Auslegungswert (Ziel 2-3 l/s)

# Druckverluste der Einbauten zwischen Kupplung und Auslass (Pa bei Q_DESIGN)
# und Zusatzleistungen. Rechnung in einbau_verluste() (Abschnitt 4 unten).
DRUCKBUDGET = dict(
    lambda_wand=0.02,         # Rohrreibung Kupplung + Einlauf bis Rotor (gedruckt, ANNAHME)
    l_zulauf=110.0,           # mm, Kupplung (49) + Einlauf bis Rotor-Vorderkante (ca. 60)
    cd_strebe=0.03,           # Widerstandsbeiwert Kabelstrebe (t/c 0,24, Re ca. 7*10^4, ANNAHME)
    heck_faktor=0.5,          # Heckkegel: Anteil des Borda-Carnot-Verlusts (ANNAHME)
    kirschmer_beta_profil=1.035,   # Kirschmer: runde Nase, spitzes Ende
    kirschmer_beta_rechteck=2.42,  # Kirschmer: Rechteckstab
    # Rev. 5 Nachtrag: stumpfe (flache) Vorderkante, spitzes Ende - ANNAHME zwischen
    # Rechteck (2,42) und Rechteck mit runder Nase (1,83), das spitze Ende nur teilweise angerechnet
    kirschmer_beta_stumpf=2.0,
    cd_speiche_profil=0.6, cd_speiche_rechteck=2.0,
    cd_speiche_stumpf=1.2,    # ANNAHME: Rechteckstab L/t ~ 6 mit spitzem Ende
    p_radseite_w=0.5,         # W, Reibung der rotierenden Innenflaechen (ANNAHME, klein)
)

# ---------------------------------------------------------------------------
# 2. Schaufelgeometrie-Eingaben
# ---------------------------------------------------------------------------

Z_ROTOR = 9                      # Schaufelzahl Rotor
Z_STATOR = 13                    # Schaufelzahl Stator (teilerfremd zu Z_ROTOR)
assert math.gcd(Z_ROTOR, Z_STATOR) == 1, "Rotor/Stator-Schaufelzahl muss teilerfremd sein"

# Solidity sigma = Z*c/(2*pi*r), linear ueber der Schaufelhoehe; daraus folgt die Sehne
ROTOR_SIGMA_HUB = 1.30
ROTOR_SIGMA_TIP = 0.70
STATOR_SIGMA_HUB = 1.60              # Rev. 5: 1,35 -> 1,60, Re an der Nabe 26 -> 31*10^3 (Drall an der Nabe bei kleinerem C_a3)
STATOR_SIGMA_TIP = 0.80

ROTOR_T_OVER_C_HUB = 0.10        # Dicken-Sehnen-Verhaeltnis Nabe (Festigkeit Wurzel)
ROTOR_T_OVER_C_TIP = 0.07        # Spitze
ROTOR_T_TE = 1.0                 # mm, Hinterkantendicke (SLS-Mindestwand 1,0 mm)
STATOR_T_OVER_C = 0.10
STATOR_T_TE = 0.8                # mm, Hinterkantendicke (2 FDM-Bahnen a 0,4 mm)

INCIDENCE_ROTOR = 0.0            # Grad, Auslegungsinzidenz (Kreisbogenprofil)
INCIDENCE_STATOR = 0.0
# Grenzen der Schaufelbelastung. Rotor: de Haller W2/W1 >= 0,72. Leitrad:
# massgebend ist die Diffusionszahl nach Lieblein D < 0,45; de Haller C3/C2
# >= 0,70 (Rev. 5 Nachtrag: mit den stumpfen, druckbaren Gittern steigen die
# Einbauverluste auf 38,9 Pa, am Leitradfuss sinkt C3/C2 auf 0,711 bei
# D = 0,434. Ein duenneres oder leichter gestuetztes Auslassgitter wuerde den
# Fingerschutz schwaechen - Sicherheit vor Wirkungsgrad, Bericht Abschnitt 7.)
DE_HALLER_ROTOR_MIN = 0.72
DE_HALLER_STATOR_MIN = 0.70
DIFFUSION_MAX = 0.45

# Schaufelfuss: Schwalbenschwanz + Plattform (Rev. 2), axial einschiebbar
BLADE_ROOT = dict(
    neck_width=6.0,              # mm, engster Querschnitt (Spannungsnachweis)
    neck_height=3.0,             # mm
    base_width=9.0,              # mm, Fussbreite
    dovetail_angle_deg=60.0,
    clearance_per_side=0.125,    # mm, Spielpassung je Seite; per Pruefstueck 13
                                 # (0,08 / 0,125 / 0,18) bestimmen, README "Schaufelnut-Spiel"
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
    dCu: float          # m/s, Drall hinter dem Rotor (Zulauf drallfrei)
    ca1: float          # m/s, Axialgeschwindigkeit vor dem Rotor
    ca2: float          # m/s, hinter dem Rotor (radiales Gleichgewicht)
    ca3: float          # m/s, hinter dem Leitrad
    w_euler: float      # J/kg, Eulerarbeit dieser Stromlinie
    beta1_deg: float
    beta2_deg: float
    W1: float
    W2: float
    de_haller: float
    alpha2_deg: float   # absoluter Abstroemwinkel Rotor = Zustroemwinkel Stator
    re_rotor: float     # W1 * c / nu
    re_stator: float    # C2 * c / nu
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
    ca: float                  # m/s, Zulauf (gleichfoermig) = Q / A
    w_specific: float          # J/kg, massengemittelte Eulerarbeit
    cu_hub: float              # m/s, Drall an der Nabe
    vortex_share: float
    hub_margin: float          # (U - C_u2) / U an der Nabe, muss > 0 sein (beta2 > 0)
    dp_stufe: float            # Pa, Totaldruckerhoehung der Stufe (eta_Stufe)
    dp_einbauten: float        # Pa, Verluste der Einbauten
    dp_vent: float             # Pa, Ventilator gesamt (= Vorgabe)
    flow: dict = field(default_factory=dict)
    stations: list = field(default_factory=list)


def _lerp(a: float, b: float, f: float) -> float:
    return a + (b - a) * f


def grille_gap(g=None):
    """Tatsaechliche lichte Weite: Ringe gleichmaessig zwischen der
    Mittenoeffnung (Ø = opening) und der Bohrung (s. Teil 09)."""
    g = g or AUSLASSGITTER
    r = g.get("r", DUCT_ID / 2.0)
    a = g["opening"] / 2.0
    k = math.ceil((r - a) / (g["slat_t"] + g["opening"]))
    return (r - a) / k - g["slat_t"], k


def grille_phi(g=None):
    """Offene Flaeche und Speichenanteil des Auslassgitters."""
    g = g or AUSLASSGITTER
    r = g.get("r", DUCT_ID / 2.0)
    gap, k = grille_gap(g)
    a_sp = g["spokes"] * g["spoke_t"] * r / (math.pi * r * r)
    phi = 1.0 - k * g["slat_t"] * 2 * math.pi * (r / 2.0) / (math.pi * r * r) - a_sp
    return phi, a_sp


def grille_loss_pa(q_pa, g=None):
    """Druckverlust des Auslassgitters: Kirschmer fuer die Ringlamellen,
    Speichen als Einzelwiderstand in der beschleunigten Spaltstroemung."""
    g = g or AUSLASSGITTER
    B = DRUCKBUDGET
    phi, a_sp = grille_phi(g)
    if g["profiled"] and g.get("le_flat"):
        beta, cd = B["kirschmer_beta_stumpf"], B["cd_speiche_stumpf"]
    elif g["profiled"]:
        beta, cd = B["kirschmer_beta_profil"], B["cd_speiche_profil"]
    else:
        beta, cd = B["kirschmer_beta_rechteck"], B["cd_speiche_rechteck"]
    gap, _ = grille_gap(g)
    zeta = beta * (g["slat_t"] / gap) ** (4.0 / 3.0) + cd * a_sp / phi ** 2
    return zeta * q_pa, zeta, phi


STRUT_CHORD = 50.0               # mm, Kabelstrebe (s. STATOR)
STRUT_T_OVER_C = 0.24


def einbau_verluste(q=Q_DESIGN, rho=RHO_LUFT, grille=None):
    """Druckverluste zwischen Kupplung und Auslass ausser den Schaufelreihen (Pa)."""
    B = DRUCKBUDGET
    r_h, r_t, r_d = D_HUB / 2000.0, D_TIP_BLADE / 2000.0, DUCT_ID / 2000.0
    a_duct = math.pi * r_d ** 2
    a_ann = math.pi * (r_t ** 2 - r_h ** 2)
    v_duct, v_ann = q / a_duct, q / a_ann
    q_duct, q_ann = 0.5 * rho * v_duct ** 2, 0.5 * rho * v_ann ** 2
    zulauf = B["lambda_wand"] * B["l_zulauf"] / DUCT_ID * q_duct
    strebe = B["cd_strebe"] * q_ann * (STRUT_CHORD / 1000.0) * (r_t - r_h) / a_ann
    heck = B["heck_faktor"] * 0.5 * rho * (v_ann - v_duct) ** 2
    gitter, zeta, phi = grille_loss_pa(q_duct, grille)
    return dict(zulauf=zulauf, strebe=strebe, heckkegel=heck, gitter=gitter,
                gitter_zeta=zeta, gitter_phi=phi, q_duct=q_duct,
                summe=zulauf + strebe + heck + gitter)


def compute_meanline(
    n_rpm: float = N_RPM_DESIGN,
    q: float = Q_DESIGN,
    dp_t: float = DP_T_DESIGN,
    rho: float = RHO_LUFT,
    eta_stufe: float = ETA_STUFE,
    share: float = None,
    w_euler: float = None,
    d_hub: float = D_HUB,
    d_tip_blade: float = D_TIP_BLADE,
    n_stations: int = N_STATIONS,
    z_rotor: int = Z_ROTOR,
    z_stator: int = Z_STATOR,
) -> MeanlineResult:
    """Auslegung mit Starrkoerperanteil und radialem Gleichgewicht (Bericht 3-7).
    Die Stufe muss Dp_t + Einbauverluste liefern; w_euler kann vorgegeben
    werden (Vergleichsrechnungen)."""
    from params import aero as AERO
    share = VORTEX_SHARE if share is None else share
    r_hub_m = d_hub / 2.0 / 1000.0
    r_tip_m = d_tip_blade / 2.0 / 1000.0
    omega = _omega(n_rpm)
    ca = q / _annulus_area_m2(r_hub_m, r_tip_m)

    dp_ein = einbau_verluste(q, rho)["summe"]
    if w_euler is None:
        w_euler = (dp_t + dp_ein) / (rho * eta_stufe)
    cu_hub = AERO.solve_hub_swirl(w_euler, share, omega, q, r_hub_m, r_tip_m, eta_stufe)
    fld = AERO.flow_field(cu_hub, share, omega, q, r_hub_m, r_tip_m, eta_stufe)
    w_mean = fld["w_mean"]
    dp_stufe = rho * eta_stufe * w_mean

    stations = []
    for i in range(n_stations):
        f = i / (n_stations - 1)
        r_m = math.sqrt(_lerp(r_hub_m ** 2, r_tip_m ** 2, f))   # gleiche Ringflaechen
        span_f = (r_m - r_hub_m) / (r_tip_m - r_hub_m)
        v = AERO.sample(fld, r_m)
        ca1, ca2, ca3, dCu = v["ca1"], v["ca2"], v["ca3"], v["cu"]

        U = omega * r_m
        beta1 = math.degrees(math.atan2(U, ca1))
        beta2 = math.degrees(math.atan2(U - dCu, ca2))
        W1 = math.hypot(ca1, U)
        W2 = math.hypot(ca2, U - dCu)
        de_haller = W2 / W1
        alpha2 = math.degrees(math.atan2(dCu, ca2))

        sig_r = _lerp(ROTOR_SIGMA_HUB, ROTOR_SIGMA_TIP, span_f)
        chord_r = sig_r * 2 * math.pi * r_m / z_rotor * 1000.0
        k1r, k2r, thr, devr = metal_angles(beta1, beta2, sig_r, INCIDENCE_ROTOR)
        D_r = (1 - de_haller) + dCu / (2 * sig_r * W1)

        sig_s = _lerp(STATOR_SIGMA_HUB, STATOR_SIGMA_TIP, span_f)
        chord_s = sig_s * 2 * math.pi * r_m / z_stator * 1000.0
        k1s, k2s, ths, devs = metal_angles(alpha2, 0.0, sig_s, INCIDENCE_STATOR)
        c2 = math.hypot(ca2, dCu)
        dh_s = ca3 / c2
        D_s = (1 - dh_s) + dCu / (2 * sig_s * c2)

        stations.append(Station(
            index=i + 1, r_mm=r_m * 1000.0, span_f=span_f,
            U=U, dCu=dCu, ca1=ca1, ca2=ca2, ca3=ca3, w_euler=v["w"],
            beta1_deg=beta1, beta2_deg=beta2, W1=W1, W2=W2,
            de_haller=de_haller, alpha2_deg=alpha2,
            re_rotor=W1 * chord_r / 1000.0 / AERO.NU_LUFT,
            re_stator=c2 * chord_s / 1000.0 / AERO.NU_LUFT,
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

    U_hub = omega * r_hub_m
    return MeanlineResult(
        r_hub_m=r_hub_m, r_tip_m=r_tip_m, omega=omega, ca=ca, w_specific=w_mean,
        cu_hub=cu_hub, vortex_share=share, hub_margin=(U_hub - cu_hub) / U_hub,
        dp_stufe=dp_stufe, dp_einbauten=dp_ein, dp_vent=dp_stufe - dp_ein,
        flow=fld, stations=stations,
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

def kuehlstrom_leistung_w(q_k_ls=None, omega=None, r_out_m=None, rho=RHO_LUFT):
    """Wellenleistung fuer den Kuehlstrom: die Luft verlaesst die rotierende
    Nabe mit der Umfangsgeschwindigkeit omega*r_out (Drall = Pumparbeit).
    Wird in Etappe 2 aus der Kanalgeometrie verfeinert (KUEHLUNG)."""
    q_k = (KUEHLSTROM_LS if q_k_ls is None else q_k_ls) / 1000.0
    om = _omega(N_RPM_DESIGN) if omega is None else omega
    r2 = D_HUB / 2000.0 if r_out_m is None else r_out_m
    return rho * q_k * (om * r2) ** 2


def power_balance(n_rpm: float = N_RPM_DESIGN, ml: "MeanlineResult" = None,
                  eta_stufe: float = ETA_STUFE, q: float = Q_DESIGN) -> dict:
    """Leistungsbilanz nach der Wirkungsgradkette (Abschnitt 1). Fuer eine
    Drehzahl n am selben Anlagenpunkt (Anlagenkennlinie Dp ~ Q^2, Affinitaet):
    Q ~ n, Dp ~ n^2, P ~ n^3."""
    ml = ml or MEANLINE
    k = n_rpm / N_RPM_DESIGN
    dp_stufe = RHO_LUFT * eta_stufe * ml.w_specific * k ** 2
    dp_ein = ml.dp_einbauten * k ** 2
    dp_vent = dp_stufe - dp_ein
    qq = q * k
    p_euler = RHO_LUFT * qq * ml.w_specific * k ** 2
    p_kuehl = kuehlstrom_leistung_w(omega=_omega(n_rpm))
    p_shaft = p_euler + p_kuehl + DRUCKBUDGET["p_radseite_w"] * k ** 3
    p_fluid = dp_vent * qq
    p_dc = p_shaft / ETA_ANTRIEB
    p_ac = p_dc / ETA_NETZTEIL
    return dict(
        n=n_rpm, q=qq, dp_stufe=dp_stufe, dp_einbauten=dp_ein, dp_vent=dp_vent,
        p_fluid_w=p_fluid, p_euler_w=p_euler, p_kuehl_w=p_kuehl,
        p_shaft_w=p_shaft, p_dc_w=p_dc, p_elec_w=p_dc, p_ac_w=p_ac,
        eta_stufe=eta_stufe, eta_vent=p_fluid / p_shaft, eta_dc=p_fluid / p_dc,
        eta_ac=p_fluid / p_ac, p_verlust_antrieb_w=p_dc - p_shaft,
        torque_nm=p_shaft / _omega(n_rpm),
    )


def n_required(dp_target=DP_T_DESIGN, ml=None, eta_stufe=ETA_STUFE):
    """Drehzahl, bei der der Ventilator am Anlagenpunkt dp_target liefert."""
    ml = ml or MEANLINE
    dp = RHO_LUFT * eta_stufe * ml.w_specific - ml.dp_einbauten
    return N_RPM_DESIGN * math.sqrt(dp_target / dp) if dp > 0 else float("inf")


POWER = power_balance()
POWER_OVERSPEED = power_balance(N_RPM_DESIGN * N_OVERSPEED_FACTOR)
POWER["p_shaft_overspeed_w"] = POWER_OVERSPEED["p_shaft_w"]
POWER["p_elec_overspeed_w"] = POWER_OVERSPEED["p_dc_w"]
# Empfindlichkeit: pessimistische Stufe -> Drehzahl, die 250 Pa liefert
N_REQ_PESSIMISTISCH = n_required(eta_stufe=ETA_STUFE_PESSIMISTISCH)
POWER_PESSIMISTISCH = power_balance(N_REQ_PESSIMISTISCH, eta_stufe=ETA_STUFE_PESSIMISTISCH)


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
    widerstand_max_ohm=0.15,  # ANNAHME obere Grenze (3 x), Nachweis der Spannungsreserve
    leerlaufstrom_a=1.0,      # ANNAHME bei 24 V (Eisen-/Lagerverluste), messen
    r_regler_ohm=0.010,       # ANNAHME, Durchlasswiderstand der Endstufe
    r_leitung_ohm=0.012,      # 2 x 1,2 m AWG 12 (5,2 mOhm/m)
    aussteuerung_max=0.97,    # ANNAHME, groesste Aussteuerung des Reglers
    bell_od=47.0,             # mm, Gehaeuse-Ø (Haendler)
    body_length=35.9,         # mm, Gehaeuselaenge (Haendler)
    shaft_d=4.0,              # mm (Haendler; gemessen 12.12.2026: Ø4 bestaetigt)
    stator_d=40.6, stator_h=8.0, nuten=24, pole=22,
    gewicht_g=196.0,          # inkl. Kabel
    kabel_laenge_mm=600.0,    # Motor- und Signalkabel je 600 mm
    # --- gemessen 12.12.2026 (Motor BULLET 4108-320 am Projekt) ---------
    shaft_front=6.0,          # mm, Wellenueberstand vor der Glockenstirn, gemessen 12.12.2026 (vorher ANNAHME 15)
    bell_mount_pcd=12.0,      # mm, Lochkreis Glockenstirn, gemessen 12.12.2026: 8,5 mm zwischen benachbarten
                              # Loechern -> 8,5 / sin 45 Grad = 12,0 (vorher ANNAHME 19)
    bell_mount_count=4,       # gemessen 12.12.2026
    bell_mount_thread="M3",   # gemessen 12.12.2026: Schrauben-Aussen-Ø 2,9 mm = M3
    bell_mount_spacing_meas=8.5,   # mm, gemessener Abstand benachbarter Loecher (Pruefskript: Lochkreis passt)
    base_mount_pcd=25.0,      # mm, Lochkreis Grundplatte (Montageflaeche hinten), bestaetigt 12.12.2026
    base_mount_count=4,       # bestaetigt 12.12.2026
    base_mount_thread="M3",   # bestaetigt 12.12.2026
    # --- gemessen 14.12.2026 (Rev. 10) ----------------------------------
    base_length=17.0,         # mm, stehender hinterer Gehaeuseteil (Regler + Montageflaeche), gemessen 14.12.2026
                              #    (vorher ANNAHME 12): nur Freigang, keine Formaenderung (Achslage aus body_length)
    base_od=47.0,             # mm, Ø stehender Teil
    shaft_rear=0.0,           # mm, Wellenstummel hinten
    bell_screw_max_depth=8.0, # mm, Gewindetiefe Glockenstirn, gemessen 14.12.2026 (dahinter die Wicklung: nie durchschrauben)
    base_screw_max_depth=4.0, # mm, Gewindetiefe Grundplatte, gemessen 14.12.2026
    # Flash-Anschluss und Reverse-Schalter (gemessen 14.12.2026): beide am MANTEL des stehenden Teils (nicht
    # an der Stirn), Winkel im Uhrzeigersinn von den Kabeln, Blick auf die Unterseite. Die Kabel treten an der
    # Unterseite axial aus, auf der Mitte zwischen zwei benachbarten Befestigungsloechern (Deutung von
    # "rechtwinklig zu den unteren Loechern": senkrecht zur Verbindungslinie zweier Loecher, Bericht Abschnitt 21).
    cable_exit_hole_offset_deg=45.0,   # Kabelaustritt gegen das naechste Befestigungsloch (Deutung, Bericht Abschnitt 21)
    flash_port_cw_deg=90.0,   # gemessen: Flash-Anschluss 90 Grad im Uhrzeigersinn von den Kabeln
    reverse_switch_cw_deg=190.0,   # gemessen: Reverse-Schalter 190 Grad im Uhrzeigersinn von den Kabeln
    flash_port_r=23.5,        # mm, am Mantel (= base_od / 2)
    reverse_switch_r=23.5,
    side_axial=(0.0, 17.0),   # mm ab der Grundplatte: ANNAHME ganze Hoehe des Reglerteils (axiale Lage nicht gemessen)
    side_protrusion=1.0,      # mm, Ueberstand von Anschluss/Schalter ueber den Mantel Ø47 (ANNAHME, messen)
)
# Lage im Modell (Rev. 10): Befestigungsloecher der Grundplatte bei 0/90/180/270 Grad (07, Winkel von +x nach +y).
# Der Motor wird so eingesetzt, dass der Kabelaustritt zur Kabelstrebe zeigt (Strebe bei 180/Z_STATOR = 13,8 Grad):
# naechste moegliche Lage 45 Grad. "Blick auf die Unterseite" = von hinten (+z) nach vorn: x rechts, y oben, der
# Uhrzeigersinn ist dort die negative Drehrichtung des Modells.
MOTOR["cable_exit_deg"] = MOTOR["cable_exit_hole_offset_deg"]
MOTOR["flash_port_deg"] = (MOTOR["cable_exit_deg"] - MOTOR["flash_port_cw_deg"]) % 360.0      # = 315 Grad
MOTOR["reverse_switch_deg"] = (MOTOR["cable_exit_deg"] - MOTOR["reverse_switch_cw_deg"]) % 360.0   # = 215 Grad



def motor_spannung(n_rpm, p_shaft_w, r_motor=None, u_supply=24.0):
    """Benoetigte Klemmenspannung des Motors unter Last (Bericht Abschnitt 8):
    U = n / KV + I * (R_Motor + R_Regler + R_Leitung), I = M / Kt + I_0,
    Kt = 60 / (2 pi KV). Rueckgabe dict mit Aussteuerung und Reserve."""
    M = MOTOR
    kt = 60.0 / (2.0 * math.pi * M["kv"])
    torque = p_shaft_w / _omega(n_rpm)
    i = torque / kt + M["leerlaufstrom_a"]
    r = (M["widerstand_ohm"] if r_motor is None else r_motor) + M["r_regler_ohm"] + M["r_leitung_ohm"]
    u = n_rpm / M["kv"] + i * r
    duty = u / u_supply
    n_max = M["kv"] * (M["aussteuerung_max"] * u_supply - i * r)
    return dict(i=i, u=u, duty=duty, ok=duty <= M["aussteuerung_max"], n_max=n_max, kt=kt,
                torque=torque)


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
    standoff_h=3.0,           # mm, 4 Auflageaugen: Kuehlluft stroemt unter der Motorunterseite (Lage im Achsplan, NICHT aendern:
                              # daraus folgen die gedruckten Teile 01/06A)
    standoff_extra=5.0,       # Rev. 12 (20.12.2026): Augen 5 mm hoeher (3 -> 8) fuer die umgeloeteten Motorkabel. Nur 07 aendert
                              # sich; Motor, Rotoradapter und Laufrad sitzen real 5 mm weiter vorn als im Achsplan AXIAL
                              # (Spitzen z 65-87 bleiben im Zylinder von 01 und im Containment; Spalt Mantel/Statornabe 6,5 mm)
    standoff_d=8.0,           # mm, Augen um die Motorschrauben
    window_d=16.0,            # mm, Mittelfenster: Kuehlluft, Kabel, Zugang Flash/Reverse
    recess_clearance_dia=0.3, # mm, Spiel im Durchmesser zur Tasche
    stator_bolt_pcd=41.0,     # mm, 4x M3 von vorn in Gewindeeinsaetze der Statornabe
    stator_bolt_count=4,
    counterbore_d=6.0,        # Kopfsenkung M3 (vorn)
    counterbore_depth=3.2,
    # Rev. 10: Motor an 07: 4x ISO 4762 M3 x 12 von hinten; Klemmlaenge = Auge + Scheibe (9 mm) ->
    # Einschraubtiefe 3,0 mm, Gewindetiefe gemessen 4,0 mm (Reserve 1,0 mm wie an der Glocke)
    base_screw_len=16.0,      # Rev. 12: M3 x 16 (Auge 8 + Platte 6 - Senkung 1 = 13 -> Einschraubtiefe 3,0)
    base_screw_cbore_d=6.5,   # Rev. 12: Senkung fuer den Schraubenkopf von hinten (Kopf Ø5,5)
    base_screw_cbore=1.0,     # mm tief
    base_screw_reserve=1.0,
)

# Rev. 5: interner Kuehlstrom fuer Motor und Regler (Bericht Abschnitt 8a,
# Rechnung scripts/kuehlstrom.py). Ersetzt die 8 radialen Bohrungen der
# Statornabe und die 8 Mantelbohrungen des Rotoradapters (Rev. 3).
KUEHLUNG = dict(
    # Eintritt: Hutzen an der Statornabe direkt hinter dem Leitrad, Oeffnung stromauf
    scoop_count=6,            # gleichmaessig, versetzt zur Kabelstrebe
    scoop_w=14.0,             # mm, Breite (Umfang)
    scoop_h=4.0,              # mm, Hoehe (radial)
    scoop_len=9.0,            # mm, Hutzenlaenge (in der 10-mm-Kuehlluftzone)
    scoop_wall=1.2,           # mm, Hutzenwand (3 Bahnen)
    scoop_recovery=0.6,       # ANNAHME: Anteil des Staudrucks C_a3^2/2 in der Naben-Grenzschicht
    stator_diff_eta=0.85,     # ANNAHME: Umsetzung (C2^2 - C3^2)/2 in Druck an der Nabe
    hood_cd=0.5,              # ANNAHME: Widerstand der Hutzenschale (nur Wandflaeche)
    port_w=10.0, port_ax=6.0, # mm, Durchtritt je Hutze in die Statornabe (Umfang x axial)
    # Motoradapter: Mittelfenster + Nieren zwischen den Augen (nicht beim DS18B20)
    kidney_r=(8.0, 16.0),     # mm, aussen 1,5 mm Wand zur Kopfsenkung der Statorschrauben (r 20,5 - 3)
    kidney_deg=40.0,          # Winkel je Niere
    kidney_count=3,
    # Glocke: Durchtritt hinten -> Wicklungen -> vordere Oeffnungen (ANNAHME, messen)
    bell_area=80.0,           # mm^2, kleinster Querschnitt des Wegs durch die Glocke
    bell_zeta=3.0,
    # Bypassring auf der Deckplatte um die Glocke (rotiert mit), 6 Schlitze
    bypass_area=260.0,        # mm^2, 6 Schlitze im Bypassring (gewaehlt: Leckage am Mantelende klein)
    bypass_ring_len=3.0,      # mm, axial
    bypass_clear=0.2,         # mm, radial zur Glocke (beide rotieren, keine Relativbewegung)
    # Austritt: Kanaele aus den Taschen der Deckplatte, gegen die Drehrichtung geneigt
    exit_count=9,              # 3 je Tasche der Deckplatte (Rev. 5: 6 -> 9, Erwaermung 10,6 -> 9,1 K)
    exit_w=10.0,              # mm, Kanalbreite (Umfang)
    exit_h=5.0,               # mm, Kanalhoehe (axial)
    exit_skin=1.0,            # mm, Rev. 13b (21.12.2026, Rueckfrage PCBWay): Restwand hinter den Kanaelen; vorher 0,25 mm
                              # (Kanal mittig in der Tasche, z 1,75-6,75 bei Platte 7). Kanal 0,75 mm nach vorn: z 1,0-6,0
    exit_sweep_deg=30.0,       # Neigung gegen die Drehrichtung (45 Grad liess nur 0,9 mm Steg, 30 Grad: 3,5 mm)
    inner_groove_r=(6.5, 13.0),   # mm, Ringnut in der Platte unter den vorderen Glockenoeffnungen
    inner_groove_depth=2.5,
    # Pumpe: Luft tritt bei ca. r 20 mm in den mitdrehenden Raum, Austritt r = D_Nabe/2
    pump_r_entry=20.0,        # mm
    pump_slip=0.8,            # ANNAHME: Mitdrehen der Luft in den Taschen
    zeta=dict(scoop=1.0, port=0.5, hub=0.5, window=1.5, gap=0.7, bypass=1.5, exit=1.5, leak=1.5),
    q_target_ls=(2.0, 3.0),
    dt_max_k=10.0,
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
    bell_counterbore_d=6.0,   # mm, Kopfsenkung der Glockenschrauben im Zapfen (Kopf ISO 4762 M3: Ø5,5)
    # Rev. 10: Gewindetiefe der Glocke gemessen 8 mm. Einschraubtiefe = min(2,5 d, Gewindetiefe - Reserve);
    # Reserve 1,0 mm = Laengentoleranz ISO 4762 (+-0,35) + Senkungsgrund SLS (+-0,2) + Gewindeauslauf (ca. 1 P
    # = 0,5): die Schraubenspitze bleibt sicher vor dem Grund (Wicklung). Ergebnis 7,0 mm (2,3 d).
    bell_screw_len=16.0,      # mm, Zylinderschraube ISO 4762 M3 x 16 (Rev. 8: M3 x 14 mit 2,5 mm)
    bell_screw_engage=None,   # mm, wird unten berechnet
    bell_screw_reserve=1.0,   # mm, Abstand Schraubenspitze / Gewindegrund (s. oben)
    bell_screw_engage_d=2.5,  # Vorgabe Einschraubtiefe in d (Auftrag Rev. 10)
    shaft_tip_clear=1.0,      # mm, Luft Wellenende / Grund der Sackbohrung
    balance_hole_d=3.0,       # mm, Mittelbohrung von vorn bis zur Sackbohrung: Auswuchtdorn Ø3 (+ Huelse 4 x 0,5
                              # in der Wellenbohrung); Wand zu den Kopfsenkungen 1,5 mm (SLS-Mindestwand)
    # Senkung von vorn: Plattendicke + Zapfen - (Schraubenlaenge - Einschraubtiefe)
    bell_counterbore_depth=None,   # wird unten aus Schraubenlaenge und Einschraubtiefe berechnet
    # Rev. 11 (Entscheidung D3): 2 gleiche Magnete Ø2 x 2 gegenueber im Ring, gleicher Pol nach aussen
    # (zum Sensor), unipolarer Hall-Sensor, 2 Impulse je Umdrehung. Tasche Ø2,0 x 2,2 (Magnet 0,2 hinter der
    # Stirn, Kleber); nach dem SLS-Druck mit Bohrer 2,05 aufreiben (HALL_MAGNET)
    magnet_d=2.0,             # mm, Tasche fuer Drehzahlmagnet Ø2 x 2 (Rev. 10: 2,1)
    magnet_depth=2.2,         # mm (Rev. 10: 2,0)
    # Rev. 5: Kuehlluft-Austritt ueber die Taschen der Deckplatte (KUEHLUNG),
    # die 8 Mantelbohrungen von Rev. 3 entfallen
    # Erleichterung (Rev. 3): 3 Taschen von hinten in der Deckplatte
    pocket_r_in=12.7,         # mm, ausserhalb der Glockenschrauben (Rev. 3 fuer Lochkreis 19; Rev. 8 Lochkreis 12:
                              # r 6 + 1,7 + 1,5 = 9,2 < 12,7, Taschen bleiben, Kuehlnut r 6,5-13 bleibt)
    pocket_skin=1.5,          # mm, Restwand vorn (SLS-Mindestwand)
    pocket_wall=1.5,          # mm, Wand zum Mantel und um die Schraubenaugen
)

# Rev. 8: Glockenverschraubung (Nachweis Berechnungen Kap. 6)
ROTOR_ADAPTER.update(
    bell_torque_nm=0.4,       # Anzugsmoment M3 in die Glocke (ANNAHME, mit Loctite 243; Rev. 10: 7 mm Gewinde, Wert bleibt)
    bell_mu=0.2,              # Reibwert PA12 / Alu (ANNAHME)
    bell_k_nut=0.2,           # Anzugsbeiwert (F_V = M / (K d))
    bell_tau_alu=100.0,       # MPa, Scherfestigkeit Glocke (ANNAHME Alu-Guss/-Knet, unterer Wert)
    i_peak_a=40.0,            # A, Dauerstrom = Strombegrenzung des Reglers (Anlauf, Bremsen)
)
ROTOR_ADAPTER["bell_screw_engage"] = min(ROTOR_ADAPTER["bell_screw_engage_d"] * 3.0,
                                         MOTOR["bell_screw_max_depth"] - ROTOR_ADAPTER["bell_screw_reserve"])
ROTOR_ADAPTER["bell_counterbore_depth"] = (ROTOR_ADAPTER["plug_len"] + ROTOR_ADAPTER["plate_t"]
                                           - (ROTOR_ADAPTER["bell_screw_len"] - ROTOR_ADAPTER["bell_screw_engage"]))

# Rev. 3: kein separater Regler (im Motor integriert). Ansteuerung und Messkette:
CONTROL = dict(
    pwm_hz=50.0,              # Servo-Signal vom ESP32
    pwm_min_us=1000.0, pwm_max_us=2000.0,
    netzteil_v=24.0, netzteil_a_min=14.6,   # LRS-350-24: 14,6 A Nennstrom
    ina="INA226",             # Leistungsmessung zwischen Netzteil und Motor (High-Side)
    shunt_mohm=1.5,           # 21.12.2026: Shunt 50 A / 75 mV gekauft -> 81,92 mV / 1,5 mOhm = 54,6 A Messbereich
    shunt_w=3.0,
    pid_kp=0.007, pid_ki=0.026, pid_kd=0.0,  # Startwerte (Bericht 13): %-Gas je 1/min bzw. je 1/min*s
    pid_ff=True,              # Vorsteuerung Gas = n_soll / (KV * U)
    pid_dt_s=0.02,            # 50 Hz Regeltakt (= PWM-Takt)
)
# Rev. 5: groesste Gasstellung im Normalbetrieb = Aussteuerung, bei der der
# Motor unter Auslegungslast (Wellenleistung bei 5500 1/min, R nominal)
# die Nenndrehzahl erreicht. Ohne Laufrad dreht der Motor damit hoechstens
# KV * 24 V * Gas (Leerlauf, ungefaehrlich). Darueber nur im Pruefmodus.
_gas = motor_spannung(N_RPM_DESIGN, POWER["p_shaft_w"])
CONTROL["gas_max_normal"] = math.floor(_gas["duty"] * 1000.0) / 1000.0
CONTROL["n_leerlauf_bei_gas_max"] = MOTOR["kv"] * CONTROL["netzteil_v"] * CONTROL["gas_max_normal"]

# ---------------------------------------------------------------------------
# 6. Containment (Bericht Abschnitt 9-10)
# ---------------------------------------------------------------------------

CONTAINMENT = dict(
    sheet_thickness=1.0,          # mm, Rev. 5: Stahlblech 1,0 mm (vorhanden; Rev. 2-4: 0,75)
    wall_min=4.0,                 # mm, Mindestwandstaerke Einlaufmodul im Bereich
    shoulder_height=2.0,          # mm, >= sheet_thickness + 1 mm (wird unten erzwungen)
    shoulder_width=3.0,           # mm
    blank_overlap=20.0,           # mm, Ueberlappung Blechzuschnitt (nach dem Rollen gekuerzt)
    order_size=(530.0, 110.0),    # mm, bestellter Zuschnitt (Laenge x Breite), vorhanden
    material="verzinktes Stahlband, DX51D+Z-aehnlich (ANNAHME)",
    rm_mpa=300.0,
    tau_mpa=180.0,
    # length: wird in Abschnitt 7c aus Nabenlaenge + 2 mittleren Sehnen berechnet
)
CONTAINMENT["shoulder_height"] = max(CONTAINMENT["shoulder_height"], CONTAINMENT["sheet_thickness"] + 1.0)

# Rev. 8: Das Blech ist eine Handkonstruktion (konstruktion-hand/Containmentblech.stp, NUR LESEN):
# 2 Halbschalen innen Ø158, 1,0 mm, Laschen 20 mm (Biegung 92 Grad), Spalt 3 mm, je Lasche
# 3 x Ø3,5, verschraubt mit 6 x M3 x 8 ISO 4762 + Mutter. Abwicklung je 281,9 x 109 mm.
# Im STEP liegen die Laschen oben/unten (y), eingebaut seitlich (links/rechts): um die Achse
# gedreht. rot_deg = -90: Schraubenkoepfe oben, Muttern unten (Schluessel von oben).
# Die Werte unten beschreiben das Handteil (gemessen am STEP); das Pruefskript vergleicht sie
# mit der Datei und meldet Abweichungen.
CONTAINMENT_HAND = dict(
    file="konstruktion-hand/Containmentblech.stp",
    rot_deg=-90.0,
    id=158.0, t=1.0, width=109.0,
    lug_len=20.0, lug_r_out=99.0, gap=3.0, bend_deg=92.0, bend_ri=1.0,
    holes_per_lug=3, hole_d=3.5, hole_r=88.96, hole_z=(-45.0, 0.0, 45.0),   # z relativ zur Blechmitte
    blank=(281.9, 109.0),
    screw="Zylinderschraube ISO 4762 M3 x 8 (8.8, verzinkt)", screw_len=8.0, screw_n=6,
    nut="Sechskantmutter ISO 4032 M3 (8, verzinkt)", nut_h=2.4, nut_n=6, thread_pitch=0.5,
    material="S235JR blank (lackiert/geoelt) oder verzinktes Stahlblech DX51D+Z, 1,0 mm",
    re_mpa=235.0,             # ANNAHME Streckgrenze S235JR (DX51D+Z: 140-300, ungünstiger Fall 140 -> Pruefskript)
    re_min_mpa=140.0,         # unterer Wert DX51D+Z
    screw_rp_mpa=640.0,       # 8.8: Rp0,2 = 640 MPa
    screw_as=5.03,            # mm2, Spannungsquerschnitt M3
    head_d=5.5, nut_af=5.5,   # Kopf-Ø ISO 4762 M3, Schluesselweite Mutter
)

# Rev. 5: einheitliche Dichtnut an allen Dichtstellen fuer selbstklebendes
# Moosgummi-/Schaumstoffband 5 x 3 mm (Diffusor/Krone A, Krone B/Einlauf,
# Einlauf/Stator-Heckmodul). Nut innerhalb des Lochkreises, >= 1 mm zu den
# Bohrungen (auch Einsatzbohrungen und Stifte). Verpressung 3 -> 1,5 mm (50 %).
SEAL = dict(tape=(5.0, 3.0), groove_w=5.5, groove_d=1.5, hole_margin=1.0)
# Rev. 10 Nachtrag: stuetzfrei druckbare Dichtnut (nur Variante fuer die Veroeffentlichung, scripts/_dichtnut.py,
# Ausgabe varianten/dichtnut_dach/). Gilt fuer Nuten, die beim Drucken nach unten offen liegen (01 vorn, 16).
# Freigegebene Teile bleiben mit flacher Nut (aktiv=False).
SEAL_DACH = dict(
    aktiv=False,
    wall_d=1.0,               # mm, senkrechte Nutwand bis zum Dachansatz (Verpressung am Bandrand 58 %)
    angle_deg=45.0,           # Dachneigung zur Flaeche (stuetzfrei)
    rest_min=1.0,             # mm, Restwand hinter der Nut; reicht der Flansch nicht, wird das Dach gestutzt
    c_min=0.20,               # Verpressung, ab der das Band dichtet (geschlossenzelliges Moosgummi, ANNAHME)
    c_max=0.70,               # groesste zulaessige Verpressung (Herstellerbereich 25-70 %, ANNAHME)
    w_ring_min=0.75,          # mm, je Bandseite mindestens so breit mit c >= c_min, auch bei 0,25 mm seitlich verrutschtem
                              #    Band (zwei geschlossene Dichtringe; einer allein dichtet 300 Pa)
    band_offset=0.25,         # mm, unguenstigste seitliche Lage des Bands in der 5,5-mm-Nut
)


def seal_groove_radii(pcd, hole_d):
    """(r_innen, r_aussen) der Dichtnut: aussen hole_margin vor der Bohrung."""
    r_o = pcd / 2.0 - hole_d / 2.0 - SEAL["hole_margin"]
    return r_o - SEAL["groove_w"], r_o

# ---------------------------------------------------------------------------
# 7. Flansche
# ---------------------------------------------------------------------------

FLANGE_DIFFUSOR = dict(
    inner_d=150.0,
    outer_d=190.0,
    n_bolts=8,
    pcd=172.0,
    # Dichtnut: SEAL (Rev. 5, 5,5 x 1,5 mm statt 3 x 1)
    thickness=6.0,             # mm, Flanschdicke
)

MODULE_FLANGE = dict(
    bore_id=150.0,
    outer_d=184.0,             # Rev. 5: 180 -> 184 (Platz fuer die Dichtnut innerhalb des Lochkreises)
    n_bolts=6,
    pcd=174.0,                 # Rev. 5: 168 -> 174, Nut r 78,5-84 neben dem Zentrierbund (r 78)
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
# Die glatte Kanalwand bildet eine 1,0-mm-Silikonhaut (Plattenware 40
# Shore A, Schaeftstoss), buendig in Sitzen der beiden Bunde verklebt und
# vorgespannt. Rev. 4 Nachtrag: Bei 300 Pa braucht die Haut keine Stuetze
# (Bericht 16.3, Variantenvergleich) - die Adern sind NICHT mit der Haut
# verbunden, stehen 0,3 mm frei und sind nur Schutz und Gestaltung; sie
# tragen nichts zur Steifigkeit bei.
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
    align_tol_radial=0.5,     # mm, Rev. 5: zulaessiger radialer Versatz Diffusor/Ventilator beim Ausrichten
    # Haut (Kaufteil Silikonplatte 1,0 mm, 40 +- 5 Shore A)
    skin_t=1.0,               # mm
    skin_shore_a=40.0,
    skin_e_mpa=1.70,          # ANNAHME aus Shore A nach Gent (1958), 40 A -> 1,70 MPa
    skin_nu=0.49,
    skin_dyn_factor=1.3,      # ANNAHME dynamische Versteifung bei 20-30 Hz
    skin_prestretch=0.03,     # Umfangsvorspannung: Zuschnitt 3 % kuerzer als der Umfang
    skin_prestretch_ax=0.07,  # axial beim Einkleben 7 % gedehnt (Markierungen auf der Haut)
    skin_bonded=False,        # Haut nicht auf den Adern verklebt (nur in den Sitzen)
    skin_w_allow=0.30,        # mm, Einbeulung bei 300 Pa (Wand bleibt >= r_diffusor - Toleranz)
    skin_seat_len=6.0,        # mm, Klebesitz je Bund
    free_len=28.0,            # mm, freie Hautlaenge zwischen den Bunden (Rev. 4 Nachtrag: 20 -> 28, Silikonhaut weicher)
    # Aderkronen (TPU for AMS, Shore 68D) - Datenblatt Bambu Lab V1.0
    tpu68_e_xy=1190.0,        # MPa, ISO 527, X-Y
    tpu68_e_z=600.0,          # MPa, Z (quer zu den Schichten)
    tpu68_rm_xy=22.4,         # MPa
    tpu68_rm_z=11.2,          # MPa
    tpu68_nu=0.45,            # ANNAHME (nicht im Datenblatt)
    tpu68_dyn_factor=1.2,     # ANNAHME dynamische Versteifung -> obere Abschaetzung
    crown_flange_t=3.0,       # mm, Flansch (Rev. 5: 2,5 -> 3,0, unter der Dichtnut 1,5 mm Rest)
    crown_web_r=85.0,         # mm, durchgehender Ring des Flansches (Rev. 5: Dichtnut r 77,8-83,3)
    crown_lobe_w=11.0,        # mm, Lappen um die 8 Schrauben
    crown_flange_r=91.5,      # mm, Aussenradius der Lappen (Lochkreis 172)
    crown_collar_ro=None,     # mm, Bund aussen = r_skin + skin_t + vein_gap + vein_h (Adern buendig), unten
    veins=False,              # Rev. 11c (19.12.2026, Nutzerentscheidung): Adern entfallen. Sie tragen laut Auslegung nichts
                              # (Haut traegt 300 Pa allein, Adern frei mit Luft) und scheiterten zweimal im Druck.
    n_veins=10,               # Adern je Krone (nur wenn veins=True)
    vein_w=0.8,               # mm, Breite in Umfangsrichtung (2 Bahnen)
    vein_h=1.5,               # mm, Hoehe radial (Schutz, nicht tragend)
    vein_gap=0.8,             # mm, radial frei zur Hautaussenseite (Rev. 5: 0,3 -> 0,8, Ausricht-Toleranz)
    vein_trunk=5.0,           # mm, Stamm axial ab Bundende
    vein_tip_clear=4.0,       # mm, Aderende bis zum gegenueberliegenden Bund
    vein_branch_deg=28.0,     # Aeste <= 45 Grad zur Achse (stuetzfrei); <= 30 Grad, damit A und B axial trennbar sind
    vein_twig_frac=None,      # kein Seitenzweig (Adern so leicht wie moeglich)
    seal_groove=True,         # Moosgummi-Dichtnut in Krone A (zum Diffusor)
    # Klemmringe (PETG)
    ring_h=8.0,               # mm (Vorgabe <= 10)
    ring_ri=80.0,             # mm, innen (Rev. 5: 1,4 mm Luft zu Bund/Adern r 78,6)
    ring_web_ro=85.5,         # mm, Steg aussen zwischen den Augen
    ring_boss_d=10.0,         # mm, Augen um die Einsaetze (Lochkreis 172)
    pin_d=3.0,                # mm, 2 Zylinderstifte Einlauf / Krone B / Ring B
    pin_deg=(22.5, 202.5),
    p_design_pa=300.0,        # Unterdruck-Auslegung (Vorgabe)
)

# Rev. 5: abnehmbarer Einlaufschutz fuer den Betrieb ohne Kanal, statt der
# Kupplung an den Einlauf-Vorderflansch geschraubt (8 x M3, 2 Stifte).
# Einlaufduese (Teil 31, Viertelellipse, stuetzfrei mit dem Flansch unten)
# + Einlaufgitter (Teil 32, profilierte Ringe, Schlitz <= 8 mm: ISO 13857
# Tab. 4 -> Abstand >= 20 mm zu bewegten Teilen; vorne an der Duese, wo
# die Geschwindigkeit nur 62 % der Kanalgeschwindigkeit betraegt).
EINLAUFSCHUTZ = dict(
    nozzle_len=30.0,          # mm, axial (Halbachse der Ellipse)
    lip_a=20.0,               # mm, radial (Halbachse); Eintritt r = r_einlauf_entry + lip_a
    flange_t=5.0,             # mm
    rim_w=12.5,               # mm, Stirnring fuer das Gitter (Einsaetze)
    opening=8.0,              # mm, Schlitz zwischen den Ringen
    slat_t=1.2, depth=8.0, spokes=6, spoke_t=1.6, profiled=True, le_flat=True, foot_h=0.6,
    grid_bolts=6,
    safety_distance=20.0,     # mm, ISO 13857 Tab. 4, Schlitz 6 < e <= 8
    zeta_duese=0.03,          # elliptische Einlaufduese r/D ~ 0,13 (Idelchik; ANNAHME)
    zeta_scharf=0.5,          # scharfkantiger Eintritt ohne Duese (Vergleich)
)
EINLAUFSCHUTZ["r"] = COUPLING["r_einlauf_entry"] + EINLAUFSCHUTZ["lip_a"]
EINLAUFSCHUTZ["grid_pcd"] = 2.0 * (EINLAUFSCHUTZ["r"] + EINLAUFSCHUTZ["rim_w"] / 2.0)
EINLAUFSCHUTZ["frame_ro"] = EINLAUFSCHUTZ["r"] + EINLAUFSCHUTZ["rim_w"]



def einlaufschutz_verlust(q=Q_DESIGN, rho=RHO_LUFT):
    """Verluste des Einlaufschutzes (Betrieb ohne Kanal) in Pa, bezogen auf
    den Staudruck im Einlauf (r_einlauf_entry); Vergleich scharfkantig."""
    E = EINLAUFSCHUTZ
    a_e = math.pi * (COUPLING["r_einlauf_entry"] / 1000.0) ** 2
    a_g = math.pi * (E["r"] / 1000.0) ** 2
    q_e = 0.5 * rho * (q / a_e) ** 2
    q_g = 0.5 * rho * (q / a_g) ** 2
    dp_g, zeta_g, phi_g = grille_loss_pa(q_g, E)
    return dict(q_einlauf=q_e, q_gitter=q_g, gitter=dp_g, zeta_gitter=zeta_g, phi=phi_g,
                duese=E["zeta_duese"] * q_e, scharf=E["zeta_scharf"] * q_e,
                gesamt=dp_g + E["zeta_duese"] * q_e)


COUPLING["crown_collar_ro"] = (COUPLING["r_skin"] + COUPLING["skin_t"] + COUPLING["vein_gap"]
                               + COUPLING["vein_h"])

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

# Rev. 13 (20.12.2026): Die Ringdaempfer 18 sind unter Dauerlast nach 1 bis 2 h stark eingefedert und gekrochen
# (Auslegung: 4 MPa Biegespannung dauernd, Steifigkeit aus Datenblatt-E viel zu hoch angesetzt). Ersatz nach
# bewaehrtem Muster der TPU-Druckerfuesse: ein TPU-Puck auf DRUCK (Gyroid-Infill, Steifigkeit ueber die Infill-
# dichte im Slicer einstellbar) zwischen zwei PETG-Kappen. Die Kappen werden mit je 1 M3 x 6 an Traeger 20 und
# Fussplatte 21 geschraubt (Kopf versenkt im Kappenboden), der Puck steckt mit leichtem Presssitz in beiden Kappen.
# Gesamthoehe wie 18 (50 mm), Achshoehe bleibt. Nennspannung im Puck ca. 0,01 MPa statt 4 MPa.
DAMPER2 = dict(
    h_total=DAMPER["height"],  # 50 mm, wie 18
    puck_d=30.0,               # mm
    cap_floor=5.0,             # mm, Kappenboden
    cap_cbore_d=6.5, cap_cbore=3.2,   # Senkung fuer den Kopf ISO 4762 M3 (Rest 1,8 mm, M3 x 6 greift 4,2 mm)
    cap_wall=2.5,              # mm
    cap_cup=6.0,               # mm, Becherhoehe ueber dem Boden
    cap_fit=-0.2,              # mm, Becher-Innen-Ø = puck_d + cap_fit (TPU leicht eingepresst)
    infill_start=15,           # %, Gyroid, Startwert fuer den Belastungstest (ANNAHME)
)
DAMPER2["puck_h"] = DAMPER2["h_total"] - 2 * DAMPER2["cap_floor"]
DAMPER2["cap_od"] = DAMPER2["puck_d"] + DAMPER2["cap_fit"] + 2 * DAMPER2["cap_wall"]

# ---------------------------------------------------------------------------
# Rev. 5: Aufstellung. Der Ventilator steht ueber die 4 Daempfer (18) auf
# einer flachen Fussplatte (21). Der Steuerkasten (22, ein Druckteil) steht
# daneben auf der Bedienseite (+x) und ist mit der Fussplatte ueber eine
# Schwalbenschwanz-Schiene mit Rastnase verbunden (unterhalb der Daempfer,
# werkzeuglos loesbar; danach nur GX12 und XT60 abziehen). Beide stehen auf
# TPU-68D-Fuessen (29) mit Kreuzrillen: Standsicherheit und Rutschfestigkeit,
# keine Schwingungsdaempfung (das leisten die Daempferelemente 18).
# Baugruppenkoordinaten: Achse z (vorn = Kupplung), y nach oben (Achse
# y = 0), Bedienseite +x. Kasten-lokal: u = x - x0, v = y - y0, w = z - z0.
# Ins Geraet geht nur ein Kaltgeraetekabel; der Not-Aus ist ein fertiger
# Not-Aus-Zwischenstecker in der Schuko-Zuleitung.
# ---------------------------------------------------------------------------

FOOT = dict(d=24.0, h=3.0, peg_d=10.0, peg_l=5.0, texture=(1.0, 0.6))   # TPU 68D, Rillen b x t

FUSSPLATTE = dict(
    t=8.0,                    # mm, Plattendicke (M3-Einsaetze der Daempfer von oben)
    x=(-76.0, 84.0), z=(20.0, 235.0),   # Daempfer (x +-45, 53,6 breit) ganz auf der Platte, Balken >= 4 mm daneben
    beam_w=8.0, beam_h=16.0,  # Randbalken an der Bedienseite (traegt die Schiene)
    # Schiene: Parallelogramm 45 Grad (stuetzfrei, haelt den Kasten in u und v),
    # Wurzel an der Plattenkante, Unterkante 1 mm ueber der Plattenunterseite
    rail_depth=7.0, rail_h=6.0, rail_bottom=1.0, rail_flat=3.0, rail_clear=0.3,
    rail_z=(22.0, 233.0),
    bump=(1.5, 3.5),          # Rastnocken auf der Schiene: Hoehe, Laenge (Rampe hinten)
    feet=((-64.0, 34.0), (72.0, 34.0), (-64.0, 221.0), (72.0, 221.0)),
)
AXIS_HEIGHT = (-STAND["lug_y"] + STAND["plate_t"] + DAMPER["height"] + FUSSPLATTE["t"] + FOOT["h"])
TABLE_Y = -AXIS_HEIGHT
FUSSPLATTE["y0"] = TABLE_Y + FOOT["h"]                    # Unterseite
FUSSPLATTE["y1"] = FUSSPLATTE["y0"] + FUSSPLATTE["t"]     # Oberseite (Daempfer)

KASTEN = dict(
    gap=0.3,                  # mm, Luft Plattenkante / Kasteninnenwand
    size=(236.0, 80.0, 238.0),  # u (x) x v (y) x w (z) aussen, P2S <= 240^3
    z0=52.0,                  # Vorderkante (Daempfermitte z = 144)
    wall=2.5, floor=3.0, lid_t=3.0,
    block=(14.0, 18.0),       # Schienenblock innen an der Ventilatorseite (u, v)
    latch_len=24.0, latch_t=2.4, latch_w=4.0, latch_tooth=1.4,   # Rastarm vor der Vorderwand
    # Rev. 6: Fuss hinten an der Bedienseite 10 mm nach innen (Platz fuer den Nutblock der Not-Aus-Platte)
    feet_uw=((22.0, 14.0), (222.0, 14.0), (22.0, 224.0), (212.0, 224.0)),
    vent_slot_w=3.0,          # mm, alle Schlitze (IP2X: Pruefinger Ø12 kommt nicht hinein)
    max_part=240.0,           # mm, Druckraum P2S (Vorgabe <= 240^3)
    psu_fan_free=20.0,        # mm, frei ueber dem Netzteilluefter (ANNAHME; Datenblatt: "frei halten")
    psu_boss_h=5.0,           # mm, Luft unter dem Netzteil (Konvektion, Bodenschlitze)
    lid_ribs_h=17.0, lid_rib_t=2.0,
    lid_rib_pos=(60.0, 120.0, 180.0),   # Rippenraster 60 mm in u und w (Deckel >= 1,5 x Drehfrequenz)
    lid_rib_wmax=198.0,                 # Rippen in w enden vor dem Kanal ueber der Haube
)
KASTEN["x0"] = FUSSPLATTE["x"][1] + KASTEN["gap"]
KASTEN["y0"] = FUSSPLATTE["y0"]
KASTEN["in_floor"] = KASTEN["floor"]                       # v Bodenoberkante innen
KASTEN["wall_top"] = KASTEN["size"][1] - KASTEN["lid_t"]   # v Wandoberkante (Deckel liegt auf)

# Netzteil Mean Well LRS-350-24 (Datenblatt LRS-350-SPEC 2025-09-12, Case 207A)
# Lage (Rev. 5): flach im Kasten an der Ventilatorseite, laengs z, Klemmen
# hinten, Pin-1-Kante (AC) zur Bedienseite. Kasten-lokal u/w.
PSU = dict(
    name="Mean Well LRS-350-24",
    size=(215.0, 115.0, 30.0), kg=0.76,
    v_out=24.0, i_out=14.6, p_out=350.4, eff=0.88,
    i_in_230=3.4,             # A typ. bei 230 VAC, Volllast
    inrush_230=60.0,          # A typ., Kaltstart 230 VAC
    inrush_ms=3.0,            # ms, ANNAHME (nicht im Datenblatt): Dauer Ladestromspitze
    leakage_ma=2.0,
    olp=(1.10, 1.40),         # Ueberlast: 110-140 % -> Hiccup
    peak=(1.50, 1.0),         # 150 % fuer max. 1 s
    fan_on_c=50.0, fan_off_c=40.0,       # interner Luefter (RTH3), Luftrichtung laut Zeichnung von oben
    derate=((50.0, 1.0), (70.0, 0.6)),  # Last ueber Umgebungstemperatur (waagerecht)
    holes_bottom=((32.5, 32.5), (182.5, 32.5), (32.5, 82.5), (182.5, 82.5)),  # ab Klemmenende / ab Pin-1-Kante
    hole_thread="M4", hole_max_depth=3.0,   # Boden: L = 3 mm
    side_max_depth=5.0,
    terminal_pitch=9.5, pin1_edge=10.2,     # Klemme 1 (AC/L) 10,2 mm von der Pin-1-Kante (Zeichnung)
    terminal_depth=14.0,
    terminal_screw="M3.5", terminal_torque_nm=(0.78, 0.98),   # Installationsanleitung: 8-10 kgf*cm
    pins={1: "AC/L", 2: "AC/N", 3: "FG", 4: "-V", 5: "-V", 6: "-V", 7: "+V", 8: "+V", 9: "+V"},
    fan_center=(167.55, 79.0),          # ab Klemmenende / ab Pin-1-Kante, Luefter ca. Ø60
    fan_d=60.0,
    voltage_switch=True,      # 115/230-V-Wahlschalter: VOR dem ersten Einschalten auf 230 V
    u0=14.5, w0=4.0,          # Kasten-lokal: Ventilatorseite / Vorderende
)
PSU["u1"] = PSU["u0"] + PSU["size"][1]        # Pin-1-Kante (Bedienseite)
PSU["w1"] = PSU["w0"] + PSU["size"][0]        # Klemmenende (hinten)
PSU["v0"] = KASTEN["in_floor"] + KASTEN["psu_boss_h"]


def psu_pin_u(n):
    return PSU["u1"] - PSU["pin1_edge"] - (n - 1) * PSU["terminal_pitch"]


# Kaltgeraete-Einbaustecker C14 mit Netzschalter und Sicherungshalter 5x20,
# waagerecht in der Rueckwand neben dem Netzteil (Lade von aussen ziehbar)
INLET = dict(
    cutout=(47.2, 27.5), cutout_tol=0.2,
    frame=(50.0, 30.8),
    depth_body=18.5,          # mm, Koerper hinter der Wand, gemessen 14.12.2026
    depth=30.0,               # mm, mit Flachsteckern und Leitungen, gemessen 14.12.2026 (vorher ANNAHME 29,7)
    free_behind=10.0,         # mm, frei hinter den Leitungen (Biegung, Kabelbinder), Rev. 10
    tab=(4.8, 0.8),
    panel_t=1.2,              # mm Wand am Ausschnitt; GEMESSEN 20.12.2026: Pruefteil 30B, Feld 3 (1,2 mm) rastet
    test_t=(1.5, 2.0, 2.5),
    test_t_b=(0.8, 1.0, 1.2),  # Pruefteil 30B (17.12.2026): in 30 rastete kein Feld, Wand zu dick
    vertical=False,
    u=158.0, v=26.0,          # Mitte, Kasten-lokal
)

# Beruehrungsschutz 230 V (IP2X) ueber Einbaustecker-Rueckseite und Klemmen 1-3:
# Barriere zwischen Klemme 3 und 4, vorn bis w_front (neben dem Netzteil) bzw.
# w_front_psu (ueber dem Netzteil, vor den Klemmschrauben), Deckel bei v_top
HOOD = dict(u0=(psu_pin_u(3) + psu_pin_u(4)) / 2.0 - 1.0, u1=188.0, t=2.0,
            w_front=186.0, w_front_psu=PSU["w1"] - PSU["terminal_depth"] - 4.0, v_top=52.0)

# Steuerraum (SELV, Bedienseite vorn): ESP32 auf seiner Lochrasterplatine, DC/DC,
# Reserve Stufe 2 (INA226 + Shunt, nur Befestigungspunkte)
# Rev. 10 (gemessen 14.12.2026): ESP32 auf Lochrasterplatine 40 x 60 geloetet, Befestigungsloecher 34 x 54,
# USB an einer 40-mm-Seite. Diese Platine ist zugleich die Lochrasterplatine (kein eigenes Teil mehr). Darauf
# an der inneren Laengskante der Wannenstecker 2 x 7 (gewinkelt) fuer das Display-Flachkabel.
CTRL = dict(
    esp_board=(54.4, 27.9),   # ANNAHME ESP32-DevKitC (Laenge in w, Breite in u), mittig zwischen den Loechern
    esp_pin_row=22.86,        # Reihenabstand der Stiftleisten (ANNAHME)
    esp_gap=2.5,              # mm, Modul ueber der Platine (Kunststoff der Stiftleiste, direkt geloetet; ANNAHME)
    usb_set_back=2.0,         # mm, USB-Buchse hinter der Wand-Innenseite
    usb_overhang=1.5,         # mm, USB-Buchse ragt ueber die Platinenkante (ANNAHME)
    usb_opening=(24.0, 16.0), # mm, u x v: Rev. 13 (20.12.2026) vergroessert statt B5a zu messen: Modullage +-6 mm, Hoehe +-5 mm
    perf=(40.0, 60.0),        # mm, ESP32-Platine (u, w), gemessen 14.12.2026
    perf_holes=(34.0, 54.0),  # mm, Lochabstand (u, w), gemessen 14.12.2026
    perf_u1=232.0,            # Aussenkante der Platine (zur Bedienseite)
    perf_hole_d=None,         # Gewindeeinsatz M3 (FASTENER_M3), s. unten
    standoff_d=8.0, standoff_h=8.0,
    perf_screw="Zylinderschraube ISO 4762 M3 x 6 in Gewindeeinsatz",
    # Display-Stecker auf der ESP32-Platine: Wannenstecker 2 x 7 gewinkelt an der inneren Laengskante,
    # Kragen ueber die Kante (Pins in den 6 mm neben dem Modul), Pfostenbuchse von -u gesteckt
    plug_w=50.0,              # Mitte in w (zwischen den Loechern, 1,8 mm hinter dem DC/DC)
    plug_size=(6.5, 25.4, 9.0),   # mm: Ueberstand ueber die Kante in -u, Laenge (w), Hoehe ueber der Platine
    plug_idc=9.5,             # mm, Pfostenbuchse 2 x 7 vor dem Kragen (-u)
    # DC/DC 24 -> 5 V (bleibt der vorhandene; gemessen 14.12.2026): Platine 24 x 43, zwei Befestigungsloecher
    # auf seitlichen Auslegern, Lochabstand 47 in Laengsrichtung, mittig auf der Breite, Laenge mit Auslegern 56.
    dcdc_board=(43.0, 24.0),  # mm, Platine L (u) x B (w)
    dcdc_len_tabs=56.0,       # mm, mit Auslegern
    dcdc_holes=47.0,          # mm, Lochabstand (M3)
    dcdc_h=15.0,              # mm, Bauteilhoehe ueber der Platinenunterseite (ANNAHME: Speicherdrossel und Elko
                              #    typischer 3-A-Module 12-15 mm; kein Datenblatt)
    dcdc_boss_h=5.0,          # mm, Augen mit Gewindeeinsatz M3: Platine liegt 5 mm ueber dem Boden (Loetstellen, Luft)
    dcdc_air=1.0,             # mm, Luft um den Freiraum 56 x 24
    dcdc_uw=(161.0, 23.5),    # Mitte: hinter den Deckelbloecken der Vorderwand (bis w 10,5), damit er senkrecht herausgeht
    dcdc=None,                # Huelle (u, w, Hoehe), s. unten
    ina=(23.0, 20.0),         # Reserve Stufe 2: INA226-Modul (ANNAHME)
    ina_uw=(160.0, 60.0),
    shunt_holes=((140.0, 100.0), (140.0, 170.0)),   # Reserve Shunt 20 A / 75 mV, Lochabstand 70 (ANNAHME)
)
CTRL["dcdc"] = (CTRL["dcdc_len_tabs"], CTRL["dcdc_board"][1], CTRL["dcdc_boss_h"] + CTRL["dcdc_h"])
CTRL["usb_v"] = (KASTEN["in_floor"] + CTRL["standoff_h"] + 1.6 + CTRL["esp_gap"] + 1.6 + 1.5)

# Steckverbinder in der Rueckwand (Bedienseite, hinter dem Steuerraum):
# Motorleistung nur ueber XT60, Signale nur ueber GX16-8 (Rev. 10: gemessen, vorher als GX12 gefuehrt)
CONN = dict(
    # XT60-Einbaubuchse, befestigt mit den mitgelieferten M3-Senkschrauben + Muttern (innen), Senkung aussen.
    # Rev. 10 gemessen 14.12.2026: Lochabstand 25 mm, Ausschnitt mindestens 19 x 12 mm (+ 0,2 Spiel).
    # Senkung Ø6,2 (Kopf real <= Ø6,0); sie beruehrt den Ausschnitt aussen auf 0,1 mm (Pruefskript).
    xt60=dict(u=204.0, v=62.0, cut=(19.2, 12.2), cut_min=(19.0, 12.0), holes=25.0, hole_d=3.1, csk_d=6.2,
              csk_deg=90.0, wall_t=2.5, nut_af=5.5),
    # Rundstecker GX16-8 (gemessen 14.12.2026): Gewinde-Ø 16,5 mit Abflachung auf 14,5 (D-Loch, Verdrehsicherung),
    # Gewindelaenge 8,5, Mutter 2,5, 2 mm Gewinde nicht nutzbar -> Wand hoechstens 4,0 mm. Abflachung oben
    # (druckt als Bruecke). Pinbelegung unveraendert (Elektroschema).
    gx16=dict(u=218.0, v=30.0, d=16.5, flat=14.5, clear=0.2, pins=8, thread_len=8.5, nut_t=2.5, unusable=2.0,
              nut_d=22.0),        # nut_d: Ueberwurf-/Rundmutter innen (ANNAHME Ø22, Freiraum)
)
CONN["gx16"]["wall_max"] = CONN["gx16"]["thread_len"] - CONN["gx16"]["nut_t"] - CONN["gx16"]["unusable"]

# ---------------------------------------------------------------------------
# Rev. 10: 4,0-Zoll-Touchdisplay im Kastendeckel 23, Modul "4.0 TFT SPI 480X320 V1.1" (Foto
# docs/img/display_rueckseite.jpg). Quer liegend: lange Seite in w, Stiftleiste an der vorderen kurzen Seite
# (w-, zur ESP32-Platine). Rev. 10: um tilt_deg zum Bediener (+u) geneigt, im Deckel versenkt: die hintere
# Glaskante liegt knapp unter der Deckelplatte, vorn fuehrt eine Rampe (Sichtkante) auf die Glaskante.
# Begruendung der Neigung: Bericht Abschnitt 10b, Pruefskript 13a. Display von innen auf 4 Pfosten
# geschraubt (Pfosten senkrecht zur Displayebene), Glas mit gap_glass Luft zur Deckelplatte.
# ---------------------------------------------------------------------------
DISPLAY = dict(
    name="4,0-Zoll-TFT SPI 480 x 320 mit Touch (Modul \"4.0 TFT SPI 480X320 V1.1\")",
    active=(94.0, 60.5),      # mm, Anzeigeflaeche (gegeben), lange Seite in w
    holes=(102.0, 55.0),      # mm, Lochabstand laengs 102 gemessen 14.12.2026; quer 55 ANNAHME (messen)
    hole_d=3.2,               # mm, gemessen (M3)
    pcb=(118.0, 62.0),        # mm, rote Platine (w x u), gemessen 14.12.2026
    pcb_t=1.6,
    glass=(95.5, 62.0),       # mm, Glas mit Touch, Aussenmass (w x u) ANNAHME "mittig" (Pfosten Ø5,8 auf 102 brauchen <= 95,6)
    glass_h=4.5,              # mm, Glas + Touch + Hintergrundbeleuchtung ueber der Platine ANNAHME
    back_h=3.0,               # mm, flache SMD-Bauteile und SD-Kartenhalter auf der Rueckseite (Foto; ANNAHME Hoehe)
    sd_holder=(27.0, 29.0),   # mm, SD-Kartenhalter (w x u) an der hinteren kurzen Seite (Foto), unbenutzt, Platz frei
    mass_g=60.0,              # g ANNAHME
    power_w=1.0,              # W, Hintergrundbeleuchtung + Logik ANNAHME (aus dem 5-V-Wandler)
    t_max_c=60.0,             # Grad C, Betriebstemperatur obere Grenze ANNAHME (guenstige TFT: 60-70)
    panel="unbekannt (IPS oder TN)",
    resolution=(480, 320),    # px
    font_px=(40, 24),         # px, Ziffernhoehe Kennwerte / kleinster Text (Vorgabe an die Software)
    header_pins=14,           # Stiftleiste 1 x 14 (T_IRQ ... VCC, Foto), Raster 2,54
    header_edge=1.0,          # mm, Stiftleiste 1 mm vom Rand (gemessen), mittig an der kurzen Seite
    header_h=14.0,            # mm, Stiftleiste + gesteckte Buchse 1 x 14 unter der Platine (ANNAHME)
    tilt_deg=18.0,            # Grad, Neigung zum Bediener (Auftrag 15-20 Grad)
    # --- Konstruktion (Deckel) ---
    center_uw=(167.0, 116.0), # Mitte, Kasten-lokal: so weit nach -u, dass die Rampe vor den Deckelbloecken endet;
                              #    w so, dass die Platine >= 10 mm vor der 230-V-Haube 28 liegt
    opening_margin=0.3,       # mm je Seite um die Anzeigeflaeche (Touchflaeche frei)
    opening_chamfer=1.5,      # mm, 45-Grad-Fase aussen (Finger erreicht den Rand)
    gap_glass=0.8,            # mm, Luft hintere Glaskante / Deckelplatte (mit Scheiben M3 auf 0,3-1 mm einstellen)
    ramp_deg=40.0,            # Grad, Rampe vorn (Sichtkante): < Blickhoehe sitzend; Ueberhang beim Druck 50 Grad
    ramp_t=2.0,
    post_d=5.8, post_hole_d=2.6,   # Pfosten fuer M3 (Rev. 10, vorher M2,5): Kernloch 2,6 in PETG, Wand 1,6 mm
    post_into_lid=1.5,        # mm, Pfosten reicht so weit (achsial) in die Deckelplatte
    screw="Zylinderschraube ISO 4762 M3 x 8 (furcht sich in das Kernloch Ø2,6), Scheibe M3", screw_len=8.0,
    frame_t=2.0, frame_clear=1.0,  # Rahmen um das Displayfeld (ersetzt dort die Deckelrippen)
    # Zugentlastung Flachkabel: Steg vor der vorderen Rahmenwand, Kabel als Schlaufe + Kabelbinder
    relief_w=24.0, relief_bar=(3.0, 2.0), relief_v=50.0,
    ribbon="Flachbandkabel 14-pol., Raster 1,27 mm (17,8 mm breit), 250 mm; Display: Buchsengehaeuse 1 x 14 "
           "(Crimpkontakte, Raster 2,54) auf die Stiftleiste; ESP32-Platine: Pfostenbuchse 2 x 7 auf den Wannenstecker",
    ribbon_len=250.0, ribbon_w=17.8,
    lift_reserve=100.0,       # mm, Deckel so weit anheben, dass man den Stecker erreicht
)
# Bedienplatz (ANNAHME, fuer die Ablesbarkeit): Bediener an der Bedienseite (+x) des Kastens
BEDIENPLATZ = dict(
    eye_seated=450.0, eye_standing=700.0,   # mm ueber dem Tisch
    dist_edge=350.0,                         # mm, Auge waagerecht vor der Kastenkante (Bedienseite)
    view_max_deg=60.0,                       # Grenze fuer IPS (Kontrast >= 10 bis ca. 80 Grad), mit Reserve
    char_min_arcmin=(20.0, 16.0),            # ISO 9241-303: >= 16', bevorzugt 20-22'
    view_max_tn_deg=35.0,                    # Rev. 10: Grenze, die auch ein TN-Panel einhaelt (Kontrast/Farbumkehr
                                             #    typ. ab 40-45 Grad von oben/unten), mit Reserve
)
# Lueftung Steuerkasten (Rev. 8, mit Display): Netzteil-Luefter + Schlitze
KASTEN_WAERME = dict(
    t_amb_max=30.0,           # Grad C, Raum im Sommer ANNAHME
    q_fan_ls=2.0,             # l/s, wirksamer Luftstrom des Netzteil-Luefters im Kasten ANNAHME (frei ca. 4 l/s)
    cd=0.6,                   # Ausflusszahl der Schlitze
    dt_box_max=20.0,          # K, zulaessige Kastenuebertemperatur (Netzteil-Derating ab 50 Grad C)
    dt_self=5.0,              # K, Eigenerwaermung des Displays ueber der Kastenluft ANNAHME
)

# Kabelkanal 2-Kammer (Leistung | Signal) mit Clip-Deckel, alle Abschnitte gleich (Teil 25/26)
DUCT = dict(w=30.0, h=16.0, wall=1.6, len=80.0)
# Abschnitte: (Achse, fest, von, Ebene) Kasten-lokal - Achse "u": laeuft in u ab
# 'von' bei w = fest; Achse "w": laeuft in w ab 'von' bei u = fest; Ebene: v Unterkante
DUCT["segments"] = [
    ("w", 215.0, 120.0, KASTEN["in_floor"]),        # Steuerraum -> Rueckwand (GX12), Gang an der Aussenwand
    ("u", 218.0, 100.0, HOOD["v_top"]),            # ueber der 230-V-Haube: Netzteil -V/+V -> XT60, DC/DC
    ("u", 218.0, 20.0, KASTEN["size"][1]),         # auf dem Deckel: Leitungen Ventilator -> Rueckwand
    ("u", 218.0, 125.0, KASTEN["size"][1]),
]

# ---------------------------------------------------------------------------
# Rev. 6: Not-Aus-Platte (33). Der Not-Aus-Zwischenstecker sitzt fest am
# Geraet auf einer Platte neben dem Steuerkasten (Bedienseite +x). Die Platte
# steht auf 4 Fuessen (29) und traegt an der Kastenseite eine Schiene im
# Profil der Fussplatte (Feder mit Rastnocken). Der Kasten hat dafuer hinten
# an der Bedienseite einen kurzen Nutblock - gespiegelt zum Nutblock an der
# Ventilatorseite (Kasten bleibt 236 mm breit, P2S <= 240). Aufschieben von
# hinten nach vorn, Rastarm im Kasten (Griffmulde in der Rueckwand).
# ---------------------------------------------------------------------------

NOTAUS = dict(
    name="Not-Aus-Zwischenstecker Schuko 230 V / 16 A",
    size=(132.0, 70.0),       # mm Grundflaeche (gemessen): laengs z x quer x
    holes=122.0,              # mm Lochabstand laengs, mittig quer (gemessen)
    screw="M3 x 12 Senkkopf ISO 10642 (von unten)",
    screw_len=12.0,           # mm (Plattendicke 6,5 + ca. 5,5 Einschraubtiefe; ANNAHME Gewinde im Not-Aus)
    height=65.0,              # mm Gehaeusehoehe ohne Pilz (ANNAHME, messen)
    pilz_d=40.0, pilz_h=30.0, # mm Pilztaster Ø / Hoehe ueber dem Gehaeuse (ANNAHME, messen)
    pilz_off=(0.0, 0.0),      # mm Pilzmitte gegen Gehaeusemitte (z, x) (ANNAHME Mitte, messen)
    kabel_ein="vorn",         # Zuleitung (Kabel mit Schuko-Stecker) tritt an der vorderen Stirnseite aus (ANNAHME)
    steckdose="hinten",       # Schuko-Steckdose fuer das Kaltgeraetekabel an der hinteren Stirnseite (ANNAHME)
    abgang_v=20.0,            # mm Hoehe der Abgaenge ueber der Unterseite (ANNAHME, messen)
    kg=0.35,                  # ANNAHME, wiegen
)

NOTAUS_PLATTE = dict(
    t=6.5,                    # mm Plattendicke: Senkung 90 Grad Ø6,8 (1,7 mm tief) + 4,8 mm Material darueber,
                              #    Fusszapfen (Bohrung 5,5 tief) mit 1 mm Deckel
    clear=0.5,                # mm Spiel je Seite zwischen Not-Aus und Rand
    rim_t=2.4, rim_h=10.0,    # Rand (6 Wandlinien), Hoehe ueber der Platte
    rim_gap=40.0,             # mm Aussparung in den Stirnraendern (Kabel/Stecker)
    csk_d=6.8,                # mm Senkung Ø an der Unterseite (M3 ISO 10642: Kopf theor. 6,72, real <= 6,0 ->
                              #    Kopf sitzt 0,4 mm unter der Unterseite)
    beam_w=8.0, beam_h=16.0,  # Randbalken an der Kastenseite (traegt die Schiene, wie Fussplatte)
    end_len=18.0,             # mm Laenge der Kabelzone an jeder Stirnseite (Kabelbinder-Bruecken)
    rear_over=10.0,           # mm Platte (und Schiene) ragt hinten ueber die Kastenrueckwand
    block_len=30.0,           # mm Nutblock im Kasten (w = SW - 30 .. SW; davor 8 mm frei fuer die Leitungen
                              #    vom Bodenkanal zum GX12)
    groove_end=3.0,           # mm Stirnwand am geschlossenen Nutende
    feet_inset=13.0,          # mm Fussmitte vom Plattenrand
    load_v=100.0,             # N senkrecht auf den Pilz (Vorgabe)
    load_h=50.0,              # N waagerecht in Bedienrichtung (-x, auf das Geraet zu) am Pilz (Vorgabe)
)
NOTAUS_PLATTE["gap"] = KASTEN["gap"]


ELECTRICS = dict(
    stage=1,
    mains_mm2=1.0,            # H05V-K/H07V-K 1,0 mm2 (L braun, N blau, PE gruen-gelb)
    cord="Kaltgeraetekabel C13 / Schuko, 3G1,0 mm2, 10 A, ca. 2 m",
    estop="Not-Aus-Zwischenstecker Schuko 230 V / 16 A, Pilztaster rastend, mit Wiederanlaufschutz",
    fuse_in="T 5 A H 250 V, 5 x 20 mm, Keramik",
    fuse_in_a=5.0,
    fuse_in_i2t=40.0,         # A2s Schmelzintegral T5A 5x20 (ANNAHME, Herstellertabelle pruefen)
    fuse_pulse_factor=0.3,    # zulaessiger Anteil fuer wiederholte Einschaltstoesse (ANNAHME)
    fuse_temp_factor=0.9,     # Minderung bei ca. 40 C im Sockel
    dc_awg=12, dc_mm2=3.3, dc_a=25.0,   # Mean Well Installationsanleitung: AWG 12 = 16-25 A
    dc_pins=(9, 4),           # +V, -V Hauptleitung (Gabelkabelschuh M3,5 fuer 4-6 mm2)
    dcdc_pins=(8, 5),         # +V, -V Zuleitung DC/DC 0,5 mm2
    fuse_dcdc_a=2.0,          # Mini-Flachsicherung in der DC/DC-Zuleitung
    dcdc_mm2=0.5,
    signal_mm2=0.25,
    signal_r=330.0,
    esc_gpio=25,              # klassischer ESP32 (Vorschlag, Firmware anpassen)
    motor_kt=60.0 / (2 * math.pi * 320.0),   # N*m/A aus Kv (= 0,0298)
    i_peak_a=40.0,            # A, konservativ fuer Kippnachweis (Netzteil begrenzt auf ca. 20 A)
)

# ---------------------------------------------------------------------------
# Rev. 9: Variante "Plug and Play" (externes 24-V-Tischnetzteil, keine 230-V-Verdrahtung
# im Geraet). Steuerkasten 40 = Kasten 22 ohne Netzteil LRS, ohne C14, ohne Haube 28; in der
# Rueckwand an der Stelle des C14 eine Einbau-Steckerbuchse fuer den Ausgangsstecker des
# Tischnetzteils, im 24-V-Zweig eine Flachsicherung F3. Gleiche Elektronik, gleicher Deckel 23
# mit Display, gleiche Not-Aus-Platte 33 (der Not-Aus-Zwischenstecker liegt VOR dem
# Tischnetzteil). Budget-Variante (22, 28, LRS-350-24) bleibt unveraendert.
# Datenblaetter: Mean Well GST280A-SPEC (2026-04-03), GST220A-SPEC (2024-10-30);
# Molex Mini-Fit Jr. (39-01-2060 Buchsengehaeuse am Netzteilkabel, 39-01-2066 Einbau-Stecker).
# Begruendung und Nachweise: docs/Elektroschema.md Abschnitt 8, Berechnungen Kap. 11.
# ---------------------------------------------------------------------------
PLUGPLAY = dict(
    psu="Mean Well GST280A24-C6P",
    psu_alt="Mean Well GST220A24-R7B",
    # Datenblatt GST280A24 (24 V): Kennwerte; Vergleich GST220A24 in PSU_VERGLEICH
    v_out=24.0, v_tol=0.03, i_out=11.67, p_out=280.08, eff=0.93,
    i_in_230=1.5,             # A typ. bei 230 VAC
    inrush_a=95.0,            # A max., Kaltstart (Datenblatt 115 VAC-Wert, 230 VAC ANNAHME gleich)
    leakage_ma=1.5,           # mA max. bei 240 VAC
    olp=(1.05, 1.35),         # Ueberlast 105-135 % der Nennleistung -> Hiccup (selbst rueckstellend)
    ovp=(1.05, 1.35),         # Ueberspannung -> Abschalten, erneut einschalten
    otp="Abschalten, erneut einschalten",
    size=(220.0, 95.0, 46.0), kg=1.25,
    inlet="IEC 60320 C14 (Schutzklasse I, -V am Schutzleiter)",
    hold_up_ms=16.0,
    t_full_load_c=40.0,       # ANNAHME aus der Derating-Kurve (Volllast bis 40 Grad C, dann linear bis 70 Grad C)
    plug="Molex Mini-Fit Jr. 39-01-2060 (6-pol., Pin 1-3 +V, Pin 4-6 -V), Kabel UL2464 4 x 16 AWG, 1000 mm",
    cable_len_m=1.0, cable_awg=16, cable_mm2=1.31, cable_wires_per_pole=2,
    contacts_per_pole=3,
    contact_a=8.0,            # A je Kontakt Mini-Fit Jr. bei 6 Kontakten und 16 AWG (ANNAHME aus der Molex-Tabelle, 9 A bei 2-3 Kontakten)
    contact_r_ohm=0.010,      # Ohm je Kontakt (Molex max. 10 mOhm)
    price_eur=(97.0, 116.0),  # netto, brutto (Distributoren DE, 12/2026, schwankt)
    # Einbau-Stecker Molex 39-01-2066 (Mini-Fit Jr., 6-pol., Panel-Rastohren, UL94 V-0) + 6 Stiftkontakte 16 AWG.
    # Ausschnitt und Wanddicke ANNAHME (Zeichnung Molex), nach Lieferung messen (README "Kaufteile vermessen").
    socket="Molex Mini-Fit Jr. 39-01-2066 (Stecker 6-pol. mit Panel-Rastohren) + 6 Stiftkontakte 16 AWG",
    socket_cut=(13.9, 10.0),  # mm, Ausschnitt b x h (ANNAHME)
    socket_wall_t=1.6,        # mm, Wand am Ausschnitt fuer die Rastohren (ANNAHME 1,2-1,6)
    socket_body=(15.0, 11.0, 19.0),   # mm, Gehaeuse hinter der Wand (Huelle, ANNAHME)
    socket_uv=(158.0, 26.0),  # Mitte, Kasten-lokal (an der Stelle des C14)
    # Sicherung F3 im 24-V-Zweig (Begruendung Elektroschema 8.3)
    fuse="Kfz-Flachsicherung ATO 15 A (32 V) im Inline-Halter 2,5 mm2, wasserdicht",
    fuse_a=15.0, fuse_r_ohm=0.0055,   # Kaltwiderstand 15-A-Flachsicherung (ANNAHME, Herstellertabellen 4-6 mOhm)
    fuse_min_factor=1.25,     # Bemessung: >= 1,25 x groesster Betriebsstrom
    # Verteilung im Kasten: Hebelklemmen statt Netzteilklemmen
    wago="WAGO 221-415 (5-fach, 4 mm2, 32 A) fuer +V und -V, + 221-413 (3-fach) nach F3",
    wire_main_mm2=2.08, wire_main_awg=14, wire_main_len_m=0.30,   # Silikonlitze Buchse -> F3 -> XT60 (2 x)
    wire_pin_mm2=1.31, wire_pin_len_m=0.10,                       # 3 x 16 AWG je Pol Buchse -> Hebelklemme
    tie_uw=(80.0, 196.0),     # zusaetzliche Kabelbinder-Bruecke fuer Netzteilkabel und Sicherungshalter
)
# Vergleich der geprueften Tischnetzteile (Datenblaetter, 24-V-Modelle)
PSU_VERGLEICH = [
    dict(name="GST220A24-R7B", i=9.2, p=221.0, eff=0.935, i_in=2.0, inrush=None, leak=0.75,
         olp=(1.05, 1.35), plug="KYCON KPPX-4P (4-pol. Mini-DIN, 2 Kontakte je Pol, 7,5 A je Kontakt)",
         size=(210.0, 85.0, 46.0), kg=1.1, price=(79.0, 94.0)),
    dict(name="GST280A24-C6P", i=11.67, p=280.08, eff=0.93, i_in=1.5, inrush=95.0, leak=1.5,
         olp=(1.05, 1.35), plug="Molex Mini-Fit Jr. 39-01-2060 (6-pol., 3 Kontakte je Pol)",
         size=(220.0, 95.0, 46.0), kg=1.25, price=(97.0, 116.0)),
]

# Rev. 9: Warnschild "Berstgefahr" (Teil 41), flach gedruckt (PETG gelb, Schrift/Symbol schwarz
# per Filamentwechsel), beim Aufkleben auf das Containmentblech gebogen (Doppelklebeband
# 3M VHB 1,1 mm). Mitte axial in der Rotorebene, in Umfangsrichtung zur Bedienseite geneigt.
WARNSCHILD = dict(
    size=(96.0, 62.0),        # mm: axial (Lesrichtung) x Umfang (Bogen)
    t=1.0,                    # mm Grundplatte (gelb), biegt sich auf R 80 (Dehnung 0,6 %)
    relief=0.6,               # mm erhabene Schrift/Symbole (schwarz, Filamentwechsel bei 1,0 mm)
    corner_r=4.0,
    tape_t=1.1,               # mm Schaumklebeband (VHB) zwischen Blech und Schild
    center_deg=60.0,          # Mittellage am Umfang, gemessen von +x (Bedienseite) nach +y (oben)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    min_text_h=4.0,           # mm Versalhoehe (Strichbreite >= 2 Bahnen)
)

SENSORS = dict(
    # ADXL345-Modul (GY-291, 20,3 x 15,4 mm; Lochbild ANNAHME, nachmessen)
    adxl_board=(20.4, 16.0),  # GEMESSEN 21.12.2026 (Lochbild 15 / 2,5 bestaetigt); Sockel 06A unveraendert, passt
    adxl_hole_spacing=15.0,   # mm, 2 Loecher an einer Schmalseite (GEMESSEN 21.12.2026)
    adxl_hole_edge=2.5,       # mm, Lochmitte vom Platinenrand (GEMESSEN 21.12.2026)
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
    max_opening=AUSLASSGITTER["opening"],   # mm, Rev. 5: 12 mm Schlitz (ISO 13857, Abstand >= 100 mm)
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
# Rev. 5: Plattform axial wie Rev. 2-4 (Nabenlaenge, Stapelpunkt und alle
# axialen Lagen bleiben), in Umfangsrichtung aus dem neuen Fussabdruck (die
# Nabenstaffelung steigt mit dem Starrkoerperanteil von 19 auf ca. 31 Grad).
PLATFORM_Z_REV4 = (-13.054, 15.756)   # mm, Rev. 4 (Plattformlaenge 28,8 mm)
PLATFORM_S_MARGIN = 1.0               # mm, Ueberstand in Umfangsrichtung
PLATFORM = dict(
    z_min=min(PLATFORM_Z_REV4[0], _fp[2] - _BR["platform_margin"]),   # relativ zum Stapelpunkt
    z_max=max(PLATFORM_Z_REV4[1], _fp[3] + _BR["platform_margin"]),   # = Nabenrueckseite
    s_min=_fp[0] - PLATFORM_S_MARGIN,
    s_max=_fp[1] + PLATFORM_S_MARGIN,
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

# Rev. 11: einteiliges Laufrad 03 (Nabe + Schaufeln ein SLS-Teil; 04 und die Schaufelnut entfallen)
LAUFRAD = dict(
    fillet_r=2.0,             # mm, Wurzelkehle (ca. 0,75 x Profildicke an der Nabe)
    skin=3.0,                 # mm, Aussenhaut der Nabe ueber den Erleichterungstaschen (Schaufelfuss + Kehle)
    fillet_top_inside=0.92,   # Profilmassstab am oberen Kehlenrand (Kehle taucht ins Blatt ein, nur CAD-Robustheit)
    fuse_tol=1e-3,            # mm, Toleranz der Booleschen Vereinigung Nabe/Schaufeln/Kehlen (CAD)
    # Nachweise (scripts/_laufrad_rechnung.py, Berechnungen Kap. 18)
    e_lean=0.2,               # mm, Schwerpunktversatz der Schaufel quer zur Fliehkraft (Stapelung, SLS-Verzug), ANNAHME
    kt_kehle=1.3,             # Kerbfaktor an der Wurzelkehle (rho/t ca. 0,7; Peterson, Absatz unter Biegung), ANNAHME
    sls_tol=0.1,              # mm, Prozessstreuung SLS PA12 (Befund Pruefstueck 13: +-0,1 mm), am Spitzenradius angesetzt
    mess_tip=0.02,            # mm radial, Messunsicherheit Spitzendurchmesser beim Wareneingang (Messschieber)
    ecc_bore=0.05,            # mm, Lage Schaufelkranz zur Bohrung im selben SLS-Teil, ANNAHME
    e_betrieb_mpa=1400.0,     # MPa, E-Modul PA12 bei ca. 40 Grad C (Kurzzeit), ANNAHME (1650 bei 23 Grad C)
    e_kriech_mpa=500.0,       # MPa, Kriechmodul PA12 bei 40 Grad C, 1000 h, niedrige Spannung, ANNAHME (ca. 30 % von E)
    resonanz_abstand=0.10,    # Mindestabstand 1. Schlag zur 2. Ordnung bis zum Durchgehen
    u_trim_max=1.10,          # Netzteil am oberen Ende des Trimmbereichs (Mean Well LRS-350-24: +-10 %)
    impact_d_drittel=10.0,    # mm, Kontaktdurchmesser Laufrad-Drittel (wie Einzelschaufel, ungunstig klein)
    containment_sf_durch=1.0, # Mindestfaktor Blech/Energie beim Durchgehen (Ausnahmefall; 2,0 bei 1,2 n bleibt)
    m_adapter_kg=0.0284,      # kg, Rotoradapter 05 (Stueckliste)
    bbox_sls_max=330.0,       # mm, Bauraum des Fertigers (Xometry SLS ca. 330 x 330 x 508 mm); PRINT_SLS 100 mm gilt sonst
    m_korr_max_g=3.0,         # g, groesste Ausgleichsmasse (Harz/Klebeband innen im Mantel 05), ANNAHME
    kosten_eur_cm3=(0.4, 1.5),  # EUR/cm³ Teilevolumen, SLS PA12 Online-Fertiger, ANNAHME (kein Angebot)
    kosten_min_eur=30.0,      # EUR Mindestpreis je Teil, ANNAHME
    # Rev. 11 Zusatz: Spitzendurchmesser aus der gemessenen Bohrung 01 festgelegt (_laufrad_rechnung.spitzenspiel;
    # Pruefskript prueft, dass es der groesste Wert im 0,05-mm-Raster ist, der die Ziele erfuellt)
    d_tip=148.45,             # mm, Spitzendurchmesser Laufrad 03 (Rev. 10 / Auslegung: D_TIP_BLADE = 148,50)
    d_tip_raster=0.05,        # mm, Raster fuer die Festlegung
    spiel_nom_ziel=0.70,      # mm, Ziel Spitzenspiel nominal (ca.)
    spiel_min_ziel=0.44,      # mm, Ziel kleinstes Spitzenspiel (statistisch, RSS)
    mess_bohrung=0.02,        # mm radial, Messunsicherheit Bohrung 01 (Messschieber; steifes Modul 0,05 mm/N), ANNAHME
    sls_bohrung_schrumpf=0.10,  # mm im Ø, SLS-Bohrungen fallen 0,1-0,2 kleiner aus (HALL_MAGNET); fuer das Spiel
                              # Zapfen 05 / Bohrung 03 (CAD 30,2 / 29,9) der kleine Wert = groesstes Spiel, ANNAHME
)

# Rev. 11 Zusatz: Bohrung des gedruckten Einlaufmoduls 01 auf Rotorhoehe gemessen, 3 Durchmesser je 60 Grad versetzt.
# CAD-Soll 150,15 (DUCT_ID + FDM_BORE_COMP). Auswertung: Mittel + Ovalitaet (2-Wellen-Fit), Spitzenspiel-Budget.
EINLAUF_BOHRUNG_MESSUNG = dict(
    d=(149.8, 150.0, 149.9),  # mm
    winkel_deg=(0.0, 60.0, 120.0),
)
# Schrumpfvorhalt fuer kuenftige Drucke der Kanalbohrung (Bericht 11/24.5): gemessen am Modul 01 fehlen 0,25 mm
# im Durchmesser (Pruefring 10: 0,17). FDM_BORE_COMP bleibt 0,15, weil die freigegebenen Teile (01, 09, 10, 16, 17,
# ...) unveraendert bleiben; neue Teile/Varianten der Kanalbohrung mit diesem Wert zeichnen.
FDM_BORE_COMP_KUENFTIG = 0.25    # mm im Durchmesser

SPINNER = dict(
    length=48.0,                  # mm, elliptische Nase (Halbachsen length / D_HUB/2)
    wall=1.6,
    shape="ellipse",
)

STATOR = dict(
    hub_od=D_HUB,
    hub_bore=32.0,                # mm, Durchgang zu den Motorschrauben / Kabeln
    vane_margin=2.0,              # mm, axialer Rand vor/nach den Leitschaufeln
    strut_chord=STRUT_CHORD,      # mm, Kabelstrebe (symmetrisches Profil, drallfreie Zone)
    strut_t_over_c=STRUT_T_OVER_C,  # Rev. 3: dicker fuer den Langloch-Kanal (Rev. 2: 40 mm / 0,20)
    strut_channel_w=5.5,          # mm, Langloch-Kabelkanal: Breite (Umfangsrichtung) ...
    strut_channel_l=22.0,         # ... und Laenge (axial); 2 x AWG 12 + Signal + Hall
    vent_zone=10.0,               # mm, Zone zwischen Leitrad und Strebe: Kuehlluft-Hutzen (KUEHLUNG)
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

# Rev. 11: 06 geteilt in 06A Statorstueck (Druck: Trennebene unten, -z nach oben) und 06B Heckstueck
# (Druck: Trennebene unten, +z nach oben); beide ohne Stuetzen (scripts/_stator_heck.py, Bericht Abschn. 23).
# Beide Fuegeflaechen liegen auf dem Bett -> kein angeformter Bund moeglich (ein Bund auf einer Bettflaeche laesst
# den Rest dieser Flaeche in der Luft beginnen). Zentrierung daher ueber eine eingelegte Zentrierhuelse 06D in
# Senkungen beider Naben; sie legt auch den Mantel fest (Nabe und Mantel je Teil in einem Druck). Ein zusaetzlicher
# Zentrierring am Mantel (06C im ersten Entwurf) ueberbestimmt nur und kostet Masse - entfallen.
STATOR_TEILUNG = dict(
    z_split=39.5,             # mm ab Stator-Stirn: hinterste Schaufel-Hinterkante z 39,3 + 0,2
    te_overlap=0.5,           # mm, Verlaengerungsstreifen der Hinterkante beginnt so weit in der Schaufel
    # Mantelstoss: schmaler Dichtring an beiden Teilen (Dichtnut in 06A) + 6 Schraubenaugen; Schraubenkoepfe auf 06B
    # (Zugang von hinten), Einsaetze in 06A. Kein durchgehender Flansch: die Teilung soll die Masse auf den Daempfern
    # (Einfederung, Diffusoreintritt) kaum erhoehen.
    land_r=83.0,              # mm, Aussenradius Dichtring (Dichtnut r 76,3-81,8 + Wand 1,2)
    t_land_a=4.0,             # mm, Dichtring 06A (Dachnut, gestutzt)
    t_land_b=3.0,             # mm, Dichtring 06B (eben)
    t_a=8.0,                  # mm, Schraubenauge 06A (Einsatz 5,7 + Bohrspitze)
    t_b=6.0,                  # mm, Schraubenauge 06B (Kopfauflage)
    boss_w=9.0,               # mm, Breite der Augen (Einsatz Ø4 + 2 x 2,5)
    n_bolts=6,
    pcd=170.0,
    bolt_offset_deg=30.0,     # Lochkreis um 30 Grad gegen die Kabelstrebe versetzt (Strebe mittig zwischen 2 Schrauben)
    screw_len=12.0,           # M3x12 ISO 4762: 6 Auge 06B + 6 im Einsatz
    seal_gap=1.2,             # mm, Wand zwischen Kanal und Dichtnut (Nut in 06A, mit 45-Grad-Dach)
    adxl_margin=1.0,          # mm, Durchgang fuer ADXL-Platine/-Kabel in beiden Flanschen (u > Sockeloberkante)
    te_bed_w=1.0,             # mm, Breite der verlaengerten Hinterkante auf dem Bett (>= 0,8 Mindestauflage + Reserve)
    # Rev. 11 (Platte 17 zurueckgezogen): der geschlossene Hohlraum im Stuetzkegel unter dem Gitterflansch entfaellt,
    # Kegel massiv (keine geschlossenen Hohlraeume in Druckteilen). Kabelstrebe: axiale Rippe vom Bett (Trennebene)
    # bis an die Strebennase, Breite auf dem Bett t_bett, Flanken aus der konvexen Huelle (steiler als 45 Grad)
    strut_rib=dict(t_bett=1.6),   # mm (4 Bahnen 0,4)
    # Masse/Schwerpunkt wie bisher (Daempfer, Diffusoreintritt): statt des Hohlraums eine nach hinten OFFENE Tasche im
    # Stuetzkegel (im Druck oben offen, keine Decke); Kegelwand normal 2,0 mm, Augen um die Gitter-Einsaetze, die
    # Staenderaugen bleiben voll. Das Schutzgitter 09 (Scheibe Ø180) deckt sie im Einbau ab.
    grille_pocket=dict(wall=2.0, boss_d=7.6),
    bore_comp_b=FDM_BORE_COMP_KUENFTIG,   # mm im Ø, Kanalbohrung 06B (D13; 06A freigegeben mit FDM_BORE_COMP)
    # Taschen in der Nabe 06B von hinten (offen nach oben im Druck), zwischen Gewindestangen und Heckkegel-Einsaetzen
    hub_pocket=dict(wall=1.6, gap_rod_deg=16.0, gap_insert_deg=12.0, z_clear=3.0),
    # Nabenstoss: Zentrierhuelse in Senkungen (zentriert 06B auch am Mantel), 3 Gewindestangen M3 von 06A (Einsatz)
    # bis zur Nabenrueckseite 06B
    sleeve_cb_r=17.1,         # mm, Senkung fuer die Huelse (Bohrung r 16)
    sleeve_cb_d=6.0,          # mm tief je Teil, Grund 45 Grad zur Bohrung
    sleeve_clear=0.1,         # mm radial
    sleeve_wall=2.0,
    rod_r=21.0,               # mm, Gewindestangen M3 (DIN 976-1, A2), zwischen den Kuehlluft-Durchtritten
    rod_n=3,
    nut_cb=(7.0, 3.5),        # mm, Senkung fuer Scheibe + Mutter in der Nabenrueckseite (Ø, Tiefe)
    # Rechenwerte (Bericht Kap. 17)
    pos_tol=0.15,             # mm radial, Lage Senkung zum Mantel im selben Druck (= SPITZENSPIEL_TOL axis_pos_dia/2)
    m_a_nm=0.4,               # Nm, Anzugsmoment M3 in Einsatz / Mutter (ANNAHME, Herstellerbereich Heatset 0,3-0,5)
    k_reib=0.2,               # F_V = M_A / (k d) (ANNAHME, trocken)
    rest_vorspann=0.5,        # Anteil der Vorspannkraft nach Setzen/Kriechen des PETG (ANNAHME)
    rest_vorspann_stange=0.3, # Gewindestange ueber 72 mm PETG-Nabenwand (ANNAHME, mehr Kriechlaenge)
    mu=0.25,                  # Haftreibung PETG/PETG (ANNAHME)
    f_aus_n=1000.0,           # N, Auszugkraft Gewindeeinsatz M3 x 5,7 in PETG (ANNAHME, Herstellerangaben 1-2 kN)
    seal_p_mpa=0.03,          # MPa, Flaechenpressung Moosgummiband bei 40 % Verpressung (ANNAHME, weich)
)

TESTPIECES = dict(
    ring_bore_test_height=15.0,
    ring_mark_w=1.6, ring_mark_d=0.8,   # mm, Kerbe aussen bei 0 Grad = Naht- und Messbezug
    flansch_test_arc_deg=70.0,
    nabensegment_test_arc_deg=80.0,   # Grad, Bogen um eine Nut (Pruefstueck 13: + 2 Teilungen)
    # Pruefstueck 13: drei Schaufelnuten nebeneinander, Spiel je Seite in mm,
    # Kennzeichnung 1 / 2 / 3 Punkte (Reihenfolge wie hier)
    nabensegment_clearances=(0.08, 0.125, 0.18),
    mark_dot_d=1.4,                   # mm, eingepraegte Kennpunkte (SLS)
    mark_dot_depth=0.6,
    mark_dot_pitch=2.4,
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


# ---------------------------------------------------------------------------
# Rev. 7: Austrittsdiffusor (A1 der Messeinrichtung, als Ventilatorteil).
# Anschlussring 34 sitzt mit den vorhandenen 6 Gitterschrauben (nur laenger)
# hinter dem unveraenderten Schutzgitter 09. Der Diffusor (35 vorn, 36 hinten)
# steht auf zwei Saetteln (37, 38) mit TPU-Fuessen 29 und Unterlegplatten 39
# (+-3 mm), die Saettel werden mit Zwingen am Tisch gehalten. Die Muffe des
# Diffusors greift beruehrungsfrei ueber den Stutzen des Anschlussrings; den
# Spalt ueberbrueckt eine lose Silikonmanschette (Rest der Hautplatte).
# Baugruppenkoordinaten: z Stroemung, Achse y = 0.
# ---------------------------------------------------------------------------
ANSCHLUSSRING = dict(
    flange_t=3.0,             # mm, Flansch zwischen Gitterflansch und Schraubenkopf
    flange_ro=88.0,           # mm, Kopf M3 (Ø5,5) auf Lochkreis 168 reicht bis r 86,75
    flange_ring_ro=80.8,      # mm, voller Ring nur innen, aussen 6 Augen um die Schrauben (Masse)
    boss_d=9.0,
    r_i=77.6,                 # mm, Stutzen innen: 0,5 mm Luft zum Gitterrahmen (r 75,075 + 2,0)
    wall=1.6,                 # mm, 4 Bahnen
    head_zone=4.0,            # mm, Zylinderkopf ISO 4762 M3 (k = 3) + Schluessel
    bead_h=1.2, bead_w=3.2,   # Wulst gegen Abrutschen der Manschette (45-Grad-Flanken, 0,8 flach)
    tie_w=9.0,                # mm, Klemmzone fuer den Kabelbinder
    free_ax=8.0,              # mm, axial frei zwischen Wulst und Muffe (Schlaufe der Manschette)
    overlap=12.0,             # mm, Ueberdeckung Stutzen / Muffe (Manschette nie im Strom)
    screw="Zylinderschraube ISO 4762 M3 x 12 (statt M3 x 8)",
    screw_len=12.0, screw_len_alt=8.0,
)
AUSTRITTSDIFFUSOR = dict(
    gap_r=3.0,                # mm, Luft Stutzen / Muffe radial (Toleranzkette Pruefskript)
    gap_ax=4.0,               # mm, Luft Stutzenende / Muffenschulter axial
    wall=2.0,                 # mm, 5 Bahnen
    d_in=161.0,               # mm, Eintritt (Stutzen 155,2 + 2 x 2,9 Versatzreserve: nie Kante gegen den Strom)
    l_gerade=60.0,            # mm, gerades Stueck (Ausmischen des Nabennachlaufs, Messeinrichtung)
    d_out=220.0,              # mm, Austritt (Messeinrichtung)
    two_theta=12.0,           # Grad, Oeffnungswinkel (Messeinrichtung, unter der Abloesegrenze ca. 14)
    muffe_bead=(1.2, 3.2),    # Wulst an der Muffe (Hoehe, Breite)
    tie_w=9.0,
    flange_t_a=7.0,           # mm, Flansch Teil 35 (Gewindeeinsatz 5,7 mm)
    flange_t_b=5.0,           # mm, Flansch Teil 36
    flange_ro=107.0,
    n_bolts=6, pcd=205.0,
    screw="Zylinderschraube ISO 4762 M3 x 10",
    spigot_h=3.0, spigot_clear=0.1,   # Zentrierbund (Wand von 35 laeuft 3 mm in 36), Spiel radial
    lip=(3.0, 3.0),           # mm, Austrittskragen radial x axial (Versteifung des Austritts)
    eta=0.70,                 # ANNAHME 30 der Messeinrichtung: Rueckgewinnungsgrad Kegel
    eta_range=(0.0, 0.5, 0.7, 0.9),
)
MANSCHETTE = dict(            # Rev. 7: Silikonmanschette Anschlussring -> Muffe
    material="Silikonplatte 1,0 mm, 40 Shore A (Rest der Hautplatte 500 x 500)",
    slack=5.0,                # mm, Ueberlaenge der Schlaufe gegen die Sehne (lose, nie straff)
    n_strips=2,               # ein Streifen reicht nicht um den Umfang (Platte 500 mm)
    overlap=15.0,             # mm, Stoss ueberlappt, mit Sil-Poxy verklebt
    # Rev. 10: Zuschnitt als Kegelmantel-Abwicklung (Kreisbogenring, scripts/_manschette.py), Umfang passt in
    # der Mitte beider Kabelbinderzonen (vorher gerader Streifen auf den Muffenumfang: Falten am Stutzen)
    edge=2.0,                 # mm, Rand ausserhalb der Binderzonen
    plate=(500.0, 500.0),     # mm, Silikonplatte (Haut und Manschette aus einer Platte)
    plate_margin=5.0,         # mm, Rand der Platte (Schnittkante)
    kerf=2.0,                 # mm, Abstand zwischen zwei Zuschnitten
    haut_strip=(38.2, 467.0), # mm, Hautstreifen der Kupplung (Montageanleitung 32c)
    haut_strips_min=8,        # mindestens so viele Hautstreifen muessen neben der Manschette Platz haben
                              #    (1 + Ersatz + Klebetests)
    tie_stutzen="loesbarer Kabelbinder 7,6 x 750 mm (werkzeuglos)",
    tie_muffe="Kabelbinder 4,8 x 500 mm (Ø >= 175 mm buendeln)",
    bump_n=50.0,              # N, Anstossen beim Vorbeigehen, waagerecht am hoechsten Punkt (ANNAHME)
    clamp_n=100.0,            # N, Haltekraft je Zwinge (ANNAHME, handfest; kleine Zwingen 300-1000 N)
)
DIFFUSORSATTEL = dict(
    web_t=6.0,                # mm, Steg (z)
    base_t=5.0, base_d=40.0,  # mm, Grundplatte (Zwingenflaeche)
    wrap_deg=60.0,            # Grad, Auflage +- um die Unterseite
    rim=8.0,                  # mm, Steg ueber der Auflage
    clear=0.3,                # mm, Luft zur Diffusorwand
    feet_x=106.0,             # mm, Fuesse bei x = +-106 (Sattel 237 mm <= 240)
    shim_t=1.0, shim_n=3, shim_max=6,   # Unterlegplatten 39: 3 Stueck = Achse 169 mm, 0..6 = +-3 mm
    shim_d=28.0,
    z_vorn=412.0,             # mm, Steg Sattel 37 (gerades Stueck)
    z_hinten=600.0,           # mm, Steg Sattel 38 auf dem Kegel (Teil 36): hinter dem Schwerpunkt
                              # des Diffusors (z ~ 554), weit genug vorn, dass der Austritt ueber
                              # die Tischkante ragen darf; der Kegel im kegeligen Bogen ist der
                              # Anschlag nach vorn (Weg <= clear / tan 6 Grad)
    slot=(8.0, 3.0),          # Schlitze fuer ein Halteband ueber den Diffusor
    # Laschen an den Aussenecken, nach hinten (+z): Zwinge von der Tischkante, Klebepad
    # oder 2 Holzschrauben (Ø4 Spanplatte/Holz) auf eine Grundplatte; ausserhalb des
    # Diffusorumrisses, also auch erreichbar, wenn der Austritt ueber die Kante ragt
    lug_w=22.0, lug_l=24.0,   # mm, Breite (x) und Ueberstand hinter der Grundplatte (z)
    lug_slot_d=4.5, lug_slot_l=10.0,    # Langloch Ø4,5, 10 mm lang in z
    lug_shims=3,              # Unterlegplatten unter der Lasche zusaetzlich (= Fusshoehe 3 mm)
    shim_hole_d=4.6,          # Loch in der Unterlegplatte fuer die Holzschraube
)


def austritt_layout():
    """Axiale Lage (z) und Radien von Anschlussring und Diffusor."""
    R, D = ANSCHLUSSRING, AUSTRITTSDIFFUSOR
    zg = AXIAL["grille_offset"] + GRILLE_MOUNT["thickness"]      # Rueckseite Gitterflansch
    L = dict(z_ring=zg, z_flange_end=zg + R["flange_t"])
    s0 = L["z_flange_end"]
    L["r_st_i"] = R["r_i"]
    L["r_st_o"] = R["r_i"] + R["wall"]
    L["bead1"] = (s0 + R["head_zone"], s0 + R["head_zone"] + R["bead_w"])
    L["tie_st"] = (L["bead1"][1], L["bead1"][1] + R["tie_w"])
    L["bead2"] = (L["tie_st"][1], L["tie_st"][1] + R["bead_w"])
    L["z_muffe"] = L["bead2"][1] + R["free_ax"]                  # Stirn der Muffe
    L["z_st_end"] = L["z_muffe"] + R["overlap"]
    L["r_mu_i"] = L["r_st_o"] + D["gap_r"]
    L["r_mu_o"] = L["r_mu_i"] + D["wall"]
    bh, bw = D["muffe_bead"]
    L["bead_m1"] = (L["z_muffe"], L["z_muffe"] + bw)
    L["tie_mu"] = (L["bead_m1"][1], L["bead_m1"][1] + D["tie_w"])
    L["bead_m2"] = (L["tie_mu"][1], L["tie_mu"][1] + bw)
    L["z_schulter"] = L["z_st_end"] + D["gap_ax"]
    L["r_in"] = D["d_in"] / 2.0
    L["z_gerade"] = L["z_schulter"] + (L["r_mu_i"] - L["r_in"])  # 45-Grad-Schulter
    L["z_kegel"] = L["z_gerade"] + D["l_gerade"]
    L["l_kegel"] = (D["d_out"] - D["d_in"]) / 2.0 / math.tan(math.radians(D["two_theta"] / 2.0))
    L["z_aus"] = L["z_kegel"] + L["l_kegel"]
    L["r_out"] = D["d_out"] / 2.0
    L["z_split"] = round((L["z_muffe"] + L["z_aus"]) / 2.0)
    L["r_split"] = L["r_in"] + (L["z_split"] - L["z_kegel"]) * math.tan(math.radians(D["two_theta"] / 2.0))
    return L


AUSTRITT = austritt_layout()


def austritt_rueckgewinn(q=Q_DESIGN, eta=None, rho=RHO_LUFT):
    """Wirkung des Austrittsdiffusors (Pa) bei Volumenstrom q [m3/s]:
    Ausgangslage freier Strahl aus dem Gitter (Ø150, Staudruck q1 geht
    verloren). Mit Diffusor: Stufe Ø150 -> Stutzen und Stutzen -> Ø161
    (Borda-Carnot, statischer Gewinn 2 q sigma (1 - sigma)), dann Kegel mit
    Cp = eta (1 - 1/AR^2) (eta ANNAHME), Rest q_aus geht verloren.
    Ergebnis: Gewinn = Minderung des Anlagenbedarfs, p_ein = statischer
    Druck am Diffusoreintritt gegen Umgebung."""
    A_ = AUSTRITT
    eta = AUSTRITTSDIFFUSOR["eta"] if eta is None else eta
    a1 = math.pi * (DUCT_ID / 2000.0) ** 2
    a2 = math.pi * (A_["r_st_i"] / 1000.0) ** 2
    a3 = math.pi * (A_["r_in"] / 1000.0) ** 2
    a4 = math.pi * (A_["r_out"] / 1000.0) ** 2
    q1, q2, q3, q4 = (0.5 * rho * (q / a) ** 2 for a in (a1, a2, a3, a4))
    s12, s23 = a1 / a2, a2 / a3
    dp12 = 2 * q1 * s12 * (1 - s12)                     # statischer Anstieg an der Stufe
    dp23 = 2 * q2 * s23 * (1 - s23)
    cp = eta * (1 - (a3 / a4) ** 2)
    dp34 = cp * q3
    stat = dp12 + dp23 + dp34                           # statischer Anstieg Gitter -> Austritt
    verlust = q1 - q4 - stat                            # Totaldruckverlust im Diffusor
    return dict(q1=q1, q3=q3, q4=q4, dp_stufen=dp12 + dp23, verlust_stufen=(q1 - q2 - dp12) + (q2 - q3 - dp23),
                cp=cp, ar=a4 / a3, stat=stat, verlust=verlust, gewinn=q1 - q4 - verlust,
                p_ein=-(dp23 + dp34), p_gitter=-stat)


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

# Rev. 5 Nachtrag: Messung Pruefring 10 und Toleranzbudget Spitzenspiel
PRUEFRING_MESSUNG = dict(
    d=(149.70, 149.70, 150.15, 149.85, 149.95, 149.65),   # mm, Innen-Ø, 6 Messungen
    h=15.0, wall=(3.95, 4.00), seam_wall_in=4.15, seam_wall_out=4.25,
    walls=4,                  # Wandlinien
)
SPITZENSPIEL_TOL = dict(
    axis_pos_dia=0.30,        # mm, Positionstoleranz Bohrungsachse zur Motorachse (Bericht 11)
    comp_scatter=0.05,        # mm im Ø, Streuung des Mittelwerts von Druck zu Druck (ANNAHME)
    probe_force_n=2.0,        # N, Messkraft Messschieber innen (ANNAHME 1-3 N)
)


def spitzenspiel_budget():
    """Toleranzbudget des Spitzenspiels aus der Pruefring-Messung.
    Rundheit: Spanne Dmax-Dmin; bei Ovalitaet ist der kleinste Radius um
    Spanne/4 kleiner als der mittlere. Biegeweichheit: duenner Ring unter
    zwei gegenueberliegenden Kraeften F, Durchmesseraenderung
    0,149 F R^3 / (E I) (Roark, Fall Ring unter Diametral-Last)."""
    M, T = PRUEFRING_MESSUNG, SPITZENSPIEL_TOL
    d = M["d"]
    mean = sum(d) / len(d)
    span = max(d) - min(d)
    t = sum(M["wall"]) / 2.0
    R = DUCT_ID / 2.0 + t / 2.0
    E = MATERIALS["PETG"]["e_mpa"]
    def flex(h):                          # mm Durchmesseraenderung je N
        return 0.149 * R ** 3 / (E * h * t ** 3 / 12.0)
    L01 = AXIAL["einlauf_rear_face"]
    f_ring, f_mod = flex(M["h"]), flex(L01)
    rest_comp = (mean + FDM_BORE_COMP - DUCT_ID) / 2.0     # radial, nach Kompensation
    seam = M["seam_wall_in"] - t                              # Nahtwulst innen
    ov = span / 4.0                                           # Radius-Abweichung bei Ovalitaet
    e_axis = T["axis_pos_dia"] / 2.0
    sc = T["comp_scatter"] / 2.0
    worst = TIP_CLEARANCE - ov - e_axis - sc + min(0.0, rest_comp)
    rss = TIP_CLEARANCE + min(0.0, rest_comp) - (ov ** 2 + e_axis ** 2 + sc ** 2) ** 0.5
    return dict(mean=mean, span=span, wall=t, R=R, flex_ring=f_ring, flex_module=f_mod,
                probe_ring=f_ring * T["probe_force_n"], probe_module=f_mod * T["probe_force_n"],
                L01=L01, rest_comp=rest_comp, seam=seam, ov=ov, e_axis=e_axis, sc=sc,
                worst=worst, rss=rss, worst_seam=worst - seam)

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
    # Rev. 5 Nachtrag: Auflage in der ersten Schicht (Pruefskript, scripts/_erste_schicht.py)
    first_layer_h=0.2,         # mm, Schnitt in halber Hoehe der ersten Schicht
    min_bed_width=0.8,         # mm, jeder Bereich der ersten Schicht mindestens so breit
)

# Druckausrichtung der FDM-Teile (Druckempfehlungen): Richtung im
# Bauteil-Koordinatensystem, die auf dem Bett liegt ("-Z" = kleinstes z unten).
PRINT_ORIENT = {
    1: "-Z", 2: "+Z", "06A": "+Z", "06B": "-Z", "06D": "-Z", 7: "+Z", 8: "-Z", 9: "-Z", 10: "-Z", 11: "-Z",
    14: "-Z", 15: "-Z", 16: "-Z", 17: "-Z", 18: "-Y", 19: "-Z", 20: "-Y",
    21: "-Y", 22: "-Y", 23: "+Y", 25: "-Y", 26: "+Y", 27: "-Y", 28: "+Y",
    29: "-Y", 30: "-Y", 31: "-Z", 32: "-Z", 33: "-Y",
    34: "-Z", 35: "-Z", 36: "-Z", 37: "-Y", 38: "-Y", 39: "-Y",
    40: "-Y", 41: "-Z",
}

# Rev. 11: Fundstellen der Inselpruefung (scripts/_insel.py) mit Bewertung. Jedes FDM-Teil mit Insel oder Ueberhang
# flacher als 45 Grad ueber 8 mm Spannweite muss hier stehen (Pruefskript 1b); die Teile selbst sind nicht geaendert.
PRINT_STUETZEN = {
    2: "Kuppel innen Ø28,5 (Stuetzen nur innen, Druckanweisung Platte 12)",
    21: "4 Taschen von unten Ø10,2, Decke 5,5 mm ueber dem Bett: Bruecke ohne Stuetzen (wie 33, gedruckt)",
    22: "2 Inseln je 9 mm² in 11,5 mm Hoehe (Kastenecken) - vor der Freigabe klaeren (Klaerungsliste B8)",
    23: "Rampe am Displayfeld 40 Grad (DISPLAY ramp_deg) - Stuetzen am Displayfeld oder Rampe 45 Grad (Klaerungsliste C7)",
    28: "2 Taschen Ø10 von unten, Decke 40,5 mm: Bruecke ohne Stuetzen",
    29: "Unterseite: Mulde Ø18 x 0,6 und Bohrung Ø10,7 (TPU, Bruecke); freigegeben, nicht geaendert",
    33: "4 Taschen von unten Ø10,2 wie 21: Bruecke ohne Stuetzen, so gedruckt",
    40: "wie 22: 2 Inseln je 9 mm² in 11,5 mm Hoehe (Kastenecken) - vor der Freigabe klaeren (Klaerungsliste B8)",
    # Rev. 11 (Schichtpruefung 1c): Polsterplatte oben mit waagerechter Unterseite, freie Weite 4,6 mm (Bruecke ca.
    # 9 mm, TPU), von der Inselpruefung als kurze Bruecke durchgelassen. Teil nicht geaendert: Klaerungsliste D14
    18: "Polsterplatte oben, Unterseite waagerecht, Bruecke ca. 9 mm in TPU - vor dem Druck klaeren (Klaerungsliste D14)",
}

# Rev. 11 (nach Platte 17): geschlossene Hohlraeume in Druckteilen nur mit Begruendung (Pruefskript 1c)
HOHLRAUM_BEGRUENDET = {}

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
    PETG=dict(density_kg_m3=1270.0, process="FDM", e_mpa=1800.0),   # E: ANNAHME (gedruckt, XY)
    TPU68D=dict(density_kg_m3=1260.0, process="FDM"),      # Bambu TPU for AMS, Datenblatt
    GUMMI=dict(density_kg_m3=1150.0, process="Kaufteil (Silikonplatte 1,0 mm, 40 Shore A)"),
    ALU=dict(density_kg_m3=2700.0, process="Kaufteil (Alu-Profil 20x20)"),
    ELEKTRONIK=dict(density_kg_m3=400.0, process="Kaufteil"),   # Ersatzdichte Huellquader (ANNAHME)
    TOUGH_RESIN=dict(density_kg_m3=1100.0, process="SLA"),
    STAHLBLECH_VERZINKT=dict(density_kg_m3=7850.0, rm_mpa=300.0, process="Blech, 2 Halbschalen (Handkonstruktion)"),
    STAHL=dict(density_kg_m3=7850.0, process="Kaufteil (Normteil Stahl 8.8)"),
)

STAHL_FESTIGKEIT_SF_MIN = 4.0

# ---------------------------------------------------------------------------
# 11. Stueckliste-Grundgeruest (Rev. 2: 13 statt 15 Teile - Deckscheibe im
#     Rotoradapter, Heckmodul im Stator-Heckmodul aufgegangen)
# ---------------------------------------------------------------------------

PARTS = [
    dict(nr=1, name="Einlaufmodul", process="FDM", material="PETG", qty=1),
    dict(nr=2, name="Spinner", process="FDM", material="PETG", qty=1),
    # Rev. 11: Nabe 03 + Schaufeln 04 als ein SLS-Teil (Befund Pruefstueck 13); 04 entfaellt
    dict(nr=3, name="Laufrad", process="SLS", material="PA12", qty=1),
    dict(nr=5, name="Rotoradapter", process="SLS", material="PA12", qty=1),
    # Rev. 11: 06 (Stator_Heckmodul) geteilt -> 06A/06B, dazu die Zentrierhuelse 06D (Nummer als Text; 06C entfallen)
    dict(nr="06A", name="Statorstueck", process="FDM", material="PETG", qty=1),
    dict(nr="06B", name="Heckstueck", process="FDM", material="PETG", qty=1),
    dict(nr="06D", name="Zentrierhuelse_Nabe", process="FDM", material="PETG", qty=1),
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
    dict(nr="18P", name="Daempferpuck", process="FDM", material="TPU68D", qty=4),
    dict(nr="18K", name="Daempferkappe", process="FDM", material="PETG", qty=8),
    dict(nr=19, name="Zentrierlehre", process="FDM", material="PETG", qty=1),
    dict(nr=20, name="Ventilatortraeger", process="FDM", material="PETG", qty=1),
    dict(nr=21, name="Fussplatte", process="FDM", material="PETG", qty=1),
    dict(nr=22, name="Steuerkasten", process="FDM", material="PETG", qty=1),
    dict(nr=23, name="Kastendeckel", process="FDM", material="PETG", qty=1),
    dict(nr="23A", name="Kastendeckel_ohne_Display", process="FDM", material="PETG", qty=1),
    dict(nr=25, name="Kabelkanal", process="FDM", material="PETG", qty=4),
    dict(nr=26, name="Kabelkanal_Deckel", process="FDM", material="PETG", qty=4),
    dict(nr=27, name="Zugentlastung", process="FDM", material="PETG", qty=2),
    dict(nr=28, name="Beruehrungsschutz_230V", process="FDM", material="PETG", qty=1),
    dict(nr=29, name="Fuss", process="FDM", material="TPU68D", qty=16),
    dict(nr=30, name="Pruefteil_C14_Ausschnitt", process="FDM", material="PETG", qty=1),
    dict(nr="30B", name="Pruefteil_C14_duenn", process="FDM", material="PETG", qty=1),
    dict(nr=31, name="Einlaufduese", process="FDM", material="PETG", qty=1),
    dict(nr=32, name="Einlaufgitter", process="FDM", material="PETG", qty=1),
    dict(nr=33, name="Notaus_Platte", process="FDM", material="PETG", qty=1),
    dict(nr=34, name="Anschlussring", process="FDM", material="PETG", qty=1),
    dict(nr=35, name="Austrittsdiffusor_vorn", process="FDM", material="PETG", qty=1),
    dict(nr=36, name="Austrittsdiffusor_hinten", process="FDM", material="PETG", qty=1),
    dict(nr=37, name="Diffusorsattel_vorn", process="FDM", material="PETG", qty=1),
    dict(nr=38, name="Diffusorsattel_hinten", process="FDM", material="PETG", qty=1),
    dict(nr=39, name="Unterlegplatte", process="FDM", material="PETG", qty=48),   # 4 Fuesse x 3 + 4 Laschen x 6 = 36, +12 zum Stellen
    # Rev. 9
    dict(nr=40, name="Steuerkasten_24V", process="FDM", material="PETG", qty=1),     # Variante Plug and Play (statt 22 + 28)
    dict(nr=41, name="Warnschild_Berstgefahr", process="FDM", material="PETG", qty=1),
]


def nr_txt(nr):
    """Teilenummer als Text: 1 -> "01", "06A" bleibt "06A" (Rev. 11: geteilte Teile tragen einen Buchstaben)."""
    return nr if isinstance(nr, str) else f"{nr:02d}"


# ---------------------------------------------------------------------------
# 12. Berechnungsdokumentation (docs/pdf, scripts/berechnungen.py)
# ---------------------------------------------------------------------------

REVISION = 11                    # Revisionsnummer -> docs/pdf/Berechnungen_Rev11.pdf
REVISION_LABEL = "Rev. 11 (Stator-Heckmodul 06 geteilt in 06A/06B, stuetzfrei; Inselpruefung)"
# Revisionsvergleich: Parameterdatei dieser Commits wird aus git gelesen
REV_COMMITS = {1: "201007d", 2: "19306c1", 3: "b1df1ab", 4: "c949f8e", 5: "0d1f9e1", 6: "9e81bbe"}

# Saugender Eiffel-Windkanal vor dem Ventilator (Kapitel 1-2 der Berechnungen).
# Die Vorgabe 250 Pa ist der Totaldruck des Ventilators; hier wird
# abgeschaetzt, was der Kanal bei Q_DESIGN tatsaechlich verlangt.
# Beiwerte nach Barlow/Rae/Pope (Low-Speed Wind Tunnel Testing, Kap. 3) und
# Idelchik; alle Geometrie- und Beiwertangaben ANNAHME (Kanal nicht vermessen).
WINDKANAL = dict(
    mess_b=0.100, mess_h=0.100,  # m, Messstrecke 100 x 100 mm (Vorgabe Viewer/Auftrag)
    mess_l=0.300,                # m, Laenge der Messstrecke (ANNAHME)
    kontraktion=9.0,             # Flaechenverhaeltnis Beruhigungskammer/Messstrecke (ANNAHME, 300 x 300 mm)
    duese_l=0.300,               # m, Duesenlaenge (ANNAHME)
    zeta_einlauf=0.05,           # gerundeter Einlauf aus dem Raum, bez. auf Kammer (ANNAHME, Idelchik)
    zeta_wabe=0.50,              # Waben (Gleichrichter), bez. auf Kammer (ANNAHME, Barlow 0,2-0,5)
    siebe=2,                     # Anzahl Siebe (ANNAHME)
    sieb_porositaet=0.60,        # offene Flaeche beta (ANNAHME, typ. 0,57-0,64)
    sieb_k_mesh=1.0,             # Barlow: K_mesh = 1,0 fuer Metalldraht, Re_Draht > 400
    modell_blockage=0.05,        # Stirnflaeche Modell / Messstrecke (ANNAHME, typisches Modell)
    modell_cd=1.0,               # Widerstandsbeiwert stumpfes Modell (ANNAHME, konservativ)
    diffusor_eta=0.85,           # Diffusorwirkungsgrad Messstrecke -> Ø150 (ANNAHME, Barlow 0,8-0,9)
)


def windkanal_verluste(q=Q_DESIGN, rho=RHO_LUFT):
    """Totaldruckverluste des Windkanals vor dem Ventilator und Austrittsverlust
    hinter dem Ventilator (freier Strahl), alle in Pa bei Volumenstrom q."""
    W = WINDKANAL
    nu = 1.516e-5
    a_mess = W["mess_b"] * W["mess_h"]
    d_h = 2 * W["mess_b"] * W["mess_h"] / (W["mess_b"] + W["mess_h"])
    a_kammer = a_mess * W["kontraktion"]
    a_kanal = math.pi * (DUCT_ID / 2000.0) ** 2
    v_mess, v_kammer, v_kanal = q / a_mess, q / a_kammer, q / a_kanal
    q_mess, q_kammer, q_kanal = (rho / 2 * v ** 2 for v in (v_mess, v_kammer, v_kanal))
    re_mess = v_mess * d_h / nu
    lam = 0.3164 / re_mess ** 0.25                     # Blasius, glattes Rohr
    beta = W["sieb_porositaet"]
    k_sieb = W["sieb_k_mesh"] * (1 - beta) + ((1 - beta) / beta) ** 2
    k_duese = 0.32 * lam * W["duese_l"] / d_h          # Barlow Gl. 3.x
    k_mess = lam * W["mess_l"] / d_h
    k_modell = W["modell_cd"] * W["modell_blockage"]
    ar = a_mess / a_kanal
    k_diff = (1 - W["diffusor_eta"]) * (1 - ar ** 2)
    teile = dict(
        einlauf=W["zeta_einlauf"] * q_kammer,
        wabe=W["zeta_wabe"] * q_kammer,
        siebe=W["siebe"] * k_sieb * q_kammer,
        duese=k_duese * q_mess,
        messstrecke=k_mess * q_mess,
        modell=k_modell * q_mess,
        diffusor=k_diff * q_mess,
    )
    kanal = sum(teile.values())
    austritt = q_kanal
    return dict(teile=teile, kanal=kanal, austritt=austritt, gesamt=kanal + austritt,
                v_mess=v_mess, v_kammer=v_kammer, v_kanal=v_kanal, q_mess=q_mess, q_kammer=q_kammer,
                q_kanal=q_kanal, re_mess=re_mess, lam=lam, k_sieb=k_sieb, k_duese=k_duese,
                k_mess=k_mess, k_modell=k_modell, k_diff=k_diff, d_h=d_h, a_mess=a_mess,
                a_kammer=a_kammer, a_kanal=a_kanal, ar=ar)


# Auswuchten (Kapitel 10): Guete nach ISO 21940-11, Ventilatoren ISO 14694
# Rev. 10 Nachtrag: Hall-Magnet im Rotoradapter 05 - nur Rechnung fuer die Entscheidung vor der SLS-Bestellung
# (scripts/_hallmagnet.py, Klaerungsliste D3). Rev. 11: Variante A in 05 umgesetzt (D3 entschieden).
HALL_MAGNET = dict(
    d=2.0, h=2.0,             # mm, Magnet Ø2 x 2 NdFeB (N35-N52), wie die heutigen Taschen
    rho=7.5,                  # g/cm3 NdFeB
    mass_tol=0.03,            # relative Massenstreuung der Magnete (ANNAHME, Toleranz +-0,05 mm auf Ø und Hoehe)
    glue_tol_g=0.002,         # g, Kleber je Tasche (ANNAHME, Tropfen Sekundenkleber/Epoxid, Streuung)
    cw_tol=0.05,              # relative Massenstreuung eines Gegengewichts (Stahlstift abgelaengt, ANNAHME)
    pos_tol_r=0.15,           # mm, Lage der Tasche radial (SLS ISO 2768-f + Spiel)
    pos_tol_deg=0.5,          # Grad, Lage im Winkel
    r_achse=5.0,              # mm, "nahe der Achse": kleinster Radius neben Mittelbohrung und Glockenschrauben
    pocket_clear_d=0.0,       # mm: Tasche im CAD Ø2,0 = Magnet; SLS-Bohrungen fallen 0,1-0,2 mm kleiner aus, nach dem
                              #    Druck mit Bohrer 2,05 aufreiben. Wand zum Magnetring (r 26-30) im CAD 1,0 mm (SLS-Mindestwand)
    sensor_bop_mt=12.0,       # mT, groesster Schaltpunkt DRV5023 (Variante FA, Datenblatt); Sensor unipolar (Suedpol)
    pocket_extra_h=0.2,       # mm, Tasche tiefer als der Magnet (Kleber, Magnet bleibt hinter der Stirn)
    anzahl=2,                 # Rev. 11 (D3): 2 Magnete gegenueber, gleicher Pol nach aussen
    impulse_je_u=2,           # Hinweis fuer die Firmware: Impulse pro Umdrehung = 2 (dort einstellbar halten)
)

BALANCING = dict(
    grade_mm_s=6.3,              # G 6.3: Ventilatoren Kategorie BV-3 (ISO 14694), ANNAHME fuer Laborbetrieb
    blade_mass_scatter=0.01,     # relative Massenstreuung der SLS-Schaufeln (ANNAHME, 1 %)
    motor_rotor_kg=0.090,        # mitdrehende Motormasse (Glocke mit Magneten), ANNAHME ca. 46 % von 196 g
)

# Containment (Kapitel 7): Scherstanz-Modell
CONTAINMENT["impact_d"] = 10.0   # mm, Kontaktdurchmesser des Bruchstuecks (ANNAHME)
CONTAINMENT["sf_min"] = 2.0      # geforderter Faktor Blech-Arbeitsvermoegen / Energie (ANNAHME)

# Elektrik (Kapitel 11)
ELECTRICS["p_steuerung_w"] = 2.0  # W, ESP32 + DC/DC + Signal (ANNAHME, ESP32 mit WLAN ca. 0,5-1 W)
ELECTRICS["u_netz"] = 230.0

# Temperaturen (Kapitel 8)
UMGEBUNG_C = 25.0                # Raumtemperatur Laborraum (ANNAHME)
TEMP_GRENZEN = dict(             # Dauergebrauchsgrenzen (Waermeformbestaendigkeit HDT/A 1,8 MPa bzw. B 0,45 MPa)
    PETG=dict(hdt_c=69.0, quelle="Bambu Lab PETG HF TDS (HDT 0,45 MPa)", grenze_c=60.0),
    PA12=dict(hdt_c=86.0, quelle="EOS PA 2200 Datenblatt (HDT/A 1,8 MPa)", grenze_c=70.0),
    TPU68D=dict(hdt_c=None, quelle="Bambu TPU for AMS TDS", grenze_c=60.0),
)

if __name__ == "__main__":
    ml = MEANLINE
    print(f"omega = {ml.omega:.2f} rad/s, Ca1 = {ml.ca:.2f} m/s, eta_Stufe = {ETA_STUFE:.3f}, F = {ml.vortex_share}")
    print(f"w = {ml.w_specific:.1f} J/kg, Cu_Nabe = {ml.cu_hub:.2f} m/s, Dp Stufe {ml.dp_stufe:.1f} - "
          f"Einbauten {ml.dp_einbauten:.1f} = {ml.dp_vent:.1f} Pa, Nabenmarge {ml.hub_margin*100:.1f} %")
    assert ml.hub_margin > 0, "Drall an der Nabe groesser als U"
    for s in ml.stations:
        assert s.de_haller >= DE_HALLER_ROTOR_MIN, f"de-Haller-Kriterium verletzt an Schnitt {s.index}"
        assert s.de_haller_stator >= DE_HALLER_STATOR_MIN, f"Stator de-Haller verletzt an Schnitt {s.index}"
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

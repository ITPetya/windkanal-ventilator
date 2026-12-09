"""Etappe M0: Groessenabschaetzungen fuer die Messeinrichtung (Konzept).

Rechnet die Zahlen, die in messeinrichtung/docs/Konzept.md stehen:

  1. Druckbilanz des Windkanals und Betriebspunkt gegen die
     Ventilatorkennlinie (Kennfeld aus web/assets/simulation.json,
     Auslegungsbericht Abschnitt 19)
  2. Kraefte, Momente, Reynoldszahl am Profil ueber der Profiltiefe
  3. Wandkorrekturen nach Allen/Vincenti (Barlow/Rae/Pope, 2D)
  4. Messunsicherheit je Variante (Kraftwaage, Nachlauftraverse)
  5. Nachlauf: Impulsverlust, Aufloesung, Messzeit
  6. Eigenfrequenzen von Waage, Welle, Profil
  7. Energie eines losgerissenen Profils, Fangsicherung

Keine CAD-Abhaengigkeit. Aufruf:  python messeinrichtung/scripts/konzept_rechnung.py
Ergebnis zusaetzlich als JSON: messeinrichtung/out/konzept.json
"""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# ---------------------------------------------------------------------------
# Konstanten (Ventilatorprojekt, params/parameters.py)
# ---------------------------------------------------------------------------
RHO = 1.20                  # kg/m^3, 20 C (Vorgabe Ventilator)
NU = 1.516e-5               # m^2/s, 20 C (params/aero.py)
G = 9.80665

A_MS = 0.100 * 0.100        # m^2, Messstrecke 100 x 100 mm (Vorgabe)
H_MS = 0.100                # m, Messstreckenhoehe = Spannweite
D_DUCT = 0.150              # m, Kanal am Ventilator (FLANGE_DIFFUSOR)
A_DUCT = math.pi * D_DUCT ** 2 / 4.0

Q_DESIGN = 0.30             # m^3/s
N_NOM = 5500.0
N_TEST = 6600.0


def q_dyn(v):
    return 0.5 * RHO * v * v


def v_from_q(q):
    return math.sqrt(2.0 * q / RHO)


# ---------------------------------------------------------------------------
# 1. Ventilatorkennlinie aus dem Kennfeld des Ventilatorprojekts
# ---------------------------------------------------------------------------
def fan_curve():
    """[(Q, dp)] bei N_NOM; dp = Delta p_t,Vent (Flansch Kupplung -> Auslass)."""
    p = ROOT / "web" / "assets" / "simulation.json"
    d = json.loads(p.read_text())
    pts = [(c["q"], c["dp"], c["valid"]) for c in d["curve"]]
    return pts, d["valid_phi"]


def fan_dp(q, n, pts):
    """Kennlinie bei Drehzahl n (Affinitaet: Q ~ n, dp ~ n^2)."""
    k = n / N_NOM
    qq = q / k
    xs = [a for a, _, _ in pts]
    ys = [b for _, b, _ in pts]
    if qq <= xs[0]:
        return ys[0] * k * k
    if qq >= xs[-1]:
        return ys[-1] * k * k
    for i in range(len(xs) - 1):
        if xs[i] <= qq <= xs[i + 1]:
            f = (qq - xs[i]) / (xs[i + 1] - xs[i])
            return (ys[i] + f * (ys[i + 1] - ys[i])) * k * k
    return 0.0


# ---------------------------------------------------------------------------
# 2. Druckverluste des Kanals (alle Beiwerte auf den jeweils angegebenen
#    Staudruck bezogen; Quellen in docs/Konzept.md)
# ---------------------------------------------------------------------------
def sieb_zeta(f_open):
    """Sieb (Drahtgewebe), Idelchik: zeta = 1,3(1-f) + ((1-f)/f)^2."""
    b = 1.0 - f_open
    return 1.3 * b + (b / f_open) ** 2


def gitter_zeta_runddraht(f_open):
    """Grobes Drahtgitter (Fangsicherung), gleiche Formel wie Sieb."""
    return sieb_zeta(f_open)


def diffusor_k(ar, two_theta_deg, lam=0.02, k_trans=0.02):
    """Diffusorverlust, auf den Eintrittsstaudruck bezogen (Idelchik-Form):
       K = K_reibung + K_expansion + K_uebergang
       K_reibung   = (1 - 1/AR^2) * lambda / (8 sin(theta))
       K_expansion = K_e(2theta) * (1 - 1/AR)^2      (Borda-Carnot abgemindert)
    """
    th = math.radians(two_theta_deg / 2.0)
    k_f = (1.0 - 1.0 / ar ** 2) * lam / (8.0 * math.sin(th))
    # K_e(2theta): Stuetzstellen (ANNAHME, Idelchik Diagramm Kegeldiffusor)
    tab = [(4, 0.08), (6, 0.13), (8, 0.18), (10, 0.24), (12, 0.32),
           (14, 0.41), (16, 0.50), (20, 0.65), (180, 1.0)]
    x = two_theta_deg
    if x <= tab[0][0]:
        k_e = tab[0][1]
    else:
        k_e = tab[-1][1]
        for i in range(len(tab) - 1):
            if tab[i][0] <= x <= tab[i + 1][0]:
                f = (x - tab[i][0]) / (tab[i + 1][0] - tab[i][0])
                k_e = tab[i][1] + f * (tab[i + 1][1] - tab[i][1])
                break
    k_x = k_e * (1.0 - 1.0 / ar) ** 2
    return dict(k=k_f + k_x + k_trans, k_f=k_f, k_x=k_x, k_trans=k_trans, k_e=k_e)


KANAL_VARIANTEN = dict(
    A=dict(label="A kompakt (Ventilator unveraendert)", contraction=6.25,
           siebe=2, f_sieb=0.60, wabe=0.30, glocke=0.05, duese=0.03,
           l_ms=0.28, lam_ms=0.018, two_theta=9.0, fang_f=0.92,
           austritt_diffusor=None, austritt_two_theta=16.0),
    B=dict(label="B empfohlen (A + Austrittsdiffusor)", contraction=6.25,
           siebe=2, f_sieb=0.60, wabe=0.30, glocke=0.05, duese=0.03,
           l_ms=0.28, lam_ms=0.018, two_theta=9.0, fang_f=0.92,
           austritt_diffusor=0.220, austritt_two_theta=16.0),
    C=dict(label="C kurz und sparsam", contraction=4.0, siebe=1, f_sieb=0.60,
           wabe=0.30, glocke=0.05, duese=0.03, l_ms=0.25, lam_ms=0.018,
           two_theta=14.0, fang_f=0.92, austritt_diffusor=None,
           austritt_two_theta=16.0),
    D=dict(label="D hohe Stroemungsguete (Kontraktion 9)", contraction=9.0,
           siebe=3, f_sieb=0.60, wabe=0.30, glocke=0.05, duese=0.03,
           l_ms=0.28, lam_ms=0.018, two_theta=9.0, fang_f=0.92,
           austritt_diffusor=0.220, austritt_two_theta=16.0),
)


def kanal_budget(cfg, q, cd_modell=0.02, traverse=True):
    """Druckbedarf der Anlage (Pa) bei Volumenstrom q (m^3/s).

    Anlage = alle Totaldruckverluste vor dem Ventilator + kinetische
    Energie am Ventilatoraustritt (so ist Delta p_t,Vent definiert,
    Auslegungsbericht 8.1/19).
    """
    v_ms = q / A_MS
    q_ms = q_dyn(v_ms)
    c = cfg["contraction"]
    q_kammer = q_ms / c ** 2

    items = []
    items.append(("Einlaufglocke", cfg["glocke"] * q_kammer))
    items.append(("Wabengleichrichter", cfg["wabe"] * q_kammer))
    z_sieb = sieb_zeta(cfg["f_sieb"])
    items.append((f"{cfg['siebe']} Siebe (f={cfg['f_sieb']:.2f}, zeta={z_sieb:.2f})",
                  cfg["siebe"] * z_sieb * q_kammer))
    items.append(("Duese (Reibung)", cfg["duese"] * q_ms))
    k_ms = cfg["lam_ms"] * cfg["l_ms"] / H_MS
    items.append((f"Messstrecke Reibung (L={cfg['l_ms']*1000:.0f} mm)", k_ms * q_ms))
    # Modell: Widerstand / Querschnitt (Spannweite = Hoehe)
    items.append(("Profil (cd=%.3f)" % cd_modell, cd_modell * q_ms * 0.05 * H_MS / A_MS))
    if traverse:
        # Traversenarm + Haltestab, verkleidet: cd 0.25, 2 x 3 mm x 100 mm
        a_tr = 2 * 0.003 * 0.100
        items.append(("Nachlauftraverse (verkleidet)", 0.25 * q_ms * a_tr / A_MS))
    # Diffusor 100x100 -> Ø150
    ar = A_DUCT / A_MS
    dif = diffusor_k(ar, cfg["two_theta"])
    items.append((f"Diffusor (AR={ar:.2f}, 2theta={cfg['two_theta']:.0f} Grad)",
                  dif["k"] * q_ms))
    # Fangsicherung am Diffusoraustritt (Ø150)
    q_duct = q_dyn(q / A_DUCT)
    z_fang = gitter_zeta_runddraht(cfg["fang_f"])
    items.append((f"Fangsicherung Ø150 (f={cfg['fang_f']:.2f}, zeta={z_fang:.3f})",
                  z_fang * q_duct))
    # Austritt hinter dem Ventilator
    if cfg["austritt_diffusor"]:
        d2 = cfg["austritt_diffusor"]
        a2 = math.pi * d2 ** 2 / 4.0
        ar2 = a2 / A_DUCT
        dif2 = diffusor_k(ar2, cfg.get("austritt_two_theta", 16.0), k_trans=0.0)
        items.append((f"Austrittsdiffusor Ø150->Ø{d2*1000:.0f}", dif2["k"] * q_duct))
        items.append((f"Austrittsenergie Ø{d2*1000:.0f}", q_dyn(q / a2)))
    else:
        items.append(("Austrittsenergie Ø150", q_duct))
    total = sum(v for _, v in items)
    return dict(total=total, items=items, v_ms=v_ms, q_ms=q_ms, q_kammer=q_kammer,
                q_duct=q_duct, diffusor=dif, ar=ar)


def betriebspunkt(cfg, n, pts, cd_modell=0.02, traverse=True):
    """Schnittpunkt Anlagen-/Ventilatorkennlinie (Bisektion)."""
    lo, hi = 0.05, 0.45
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        need = kanal_budget(cfg, mid, cd_modell, traverse)["total"]
        have = fan_dp(mid, n, pts)
        if have > need:
            lo = mid
        else:
            hi = mid
    q = 0.5 * (lo + hi)
    b = kanal_budget(cfg, q, cd_modell, traverse)
    b["q"] = q
    b["dp"] = fan_dp(q, n, pts)
    b["phi"] = q / Q_DESIGN
    return b


# ---------------------------------------------------------------------------
# 3. Kraefte, Momente, Reynoldszahl
# ---------------------------------------------------------------------------
def kraefte(v, c, cl=1.0, cd=0.020, cm=-0.10):
    q = q_dyn(v)
    s = c * H_MS
    return dict(v=v, q=q, c=c, s=s,
                L=cl * q * s, D=cd * q * s, M=cm * q * s * c,
                re=v * c / NU)


# ---------------------------------------------------------------------------
# 4. Wandkorrekturen, 2D, geschlossene Messstrecke
#    Allen/Vincenti, wiedergegeben in Barlow/Rae/Pope,
#    "Low-Speed Wind Tunnel Testing", 3. Aufl., Abschnitt 10.4
# ---------------------------------------------------------------------------
def wandkorrektur(c, h, cl_u, cd_u, cm_u, lam_shape=0.40):
    """lam_shape = Formfaktor Lambda der Dickenverteilung (ANNAHME 0,40 fuer
    t/c ca. 0,12; Barlow/Rae/Pope Tabelle/Bild zu Gl. 10.?)"""
    sigma = (math.pi ** 2 / 48.0) * (c / h) ** 2
    e_sb = lam_shape * sigma
    e_wb = (c / (2.0 * h)) * cd_u
    e = e_sb + e_wb
    d_alpha = (57.3 * sigma / (2.0 * math.pi)) * (cl_u + 4.0 * cm_u)
    cl = cl_u * (1.0 - sigma - 2.0 * e)
    cm = cm_u * (1.0 - 2.0 * e) + sigma * cl_u / 4.0
    cd = cd_u * (1.0 - 3.0 * e_sb - 2.0 * e_wb)
    return dict(sigma=sigma, e_sb=e_sb, e_wb=e_wb, e=e, d_alpha=d_alpha,
                cl=cl, cd=cd, cm=cm,
                dcl_pct=100.0 * (cl / cl_u - 1.0),
                dcd_pct=100.0 * (cd / cd_u - 1.0),
                dq_pct=200.0 * e)


# ---------------------------------------------------------------------------
# 5. Messunsicherheit
# ---------------------------------------------------------------------------
def waage_unsicherheit(L, D, M, fs_lift=5.0, fs_drag=1.0, arm=0.120,
                       fs_err=0.0005, tara_mn=0.5, rausch_mn=0.2,
                       kopplung=0.01, kopplung_rest=0.05):
    """Absolutunsicherheit der Kraftwaage (N bzw. N*m).

    fs_err         zusammengefasster Zellenfehler (Linearitaet, Hysterese,
                   Kriechen, Wiederholbarkeit) als Anteil vom Messbereich
    tara_mn        Nullpunktdrift zwischen zwei Tarierungen (mN je Achse)
    rausch_mn      Rauschen nach Mittelung (mN)
    kopplung       mechanisches Uebersprechen Auftrieb -> Widerstandsachse
    kopplung_rest  nicht korrigierbarer Rest davon (nach Kalibriermatrix)
    """
    u_zelle_l = fs_err * fs_lift
    u_l = math.hypot(math.hypot(u_zelle_l, tara_mn * 1e-3), rausch_mn * 1e-3)
    u_zelle_d = fs_err * fs_drag
    u_kopp = kopplung * kopplung_rest * abs(L)
    u_d = math.sqrt(u_zelle_d ** 2 + (tara_mn * 1e-3) ** 2
                    + (rausch_mn * 1e-3) ** 2 + u_kopp ** 2)
    # Moment aus der Differenz zweier Auftriebszellen
    u_m = u_l * arm / math.sqrt(2.0) * math.sqrt(2.0)
    return dict(u_l=u_l, u_d=u_d, u_m=u_m, u_kopp=u_kopp,
                rel_l=u_l / abs(L) if L else float("nan"),
                rel_d=u_d / abs(D) if D else float("nan"),
                rel_m=u_m / abs(M) if M else float("nan"))


def q_unsicherheit(q_ms, fs_pa=500.0, fs_err=0.01, kal_rest=0.005):
    """Unsicherheit des Staudrucks aus der Duesen-Wanddruckdifferenz."""
    u_sensor = fs_err * fs_pa
    u = math.hypot(u_sensor, kal_rest * q_ms)
    return dict(u_q=u, rel_q=u / q_ms, rel_v=0.5 * u / q_ms)


def nachlauf_unsicherheit(cd, c, q_ms, n_punkte=40, u_eta_rel=0.008,
                          u_pos_mm=0.1, breite_mm=10.0):
    """Jones-Verfahren: cd = (2/c) * Integral sqrt(eta)(1-sqrt(eta)) dy.
    Abschaetzung: Integralfehler aus Punktfehler (unkorreliert) +
    Kalibrier-/Positionsfehler (korreliert)."""
    # Punktfehler wirken auf das Integral mit 1/sqrt(N)
    rel_punkt = u_eta_rel / math.sqrt(n_punkte)
    rel_pos = u_pos_mm / breite_mm / math.sqrt(n_punkte)
    rel_korr = u_eta_rel          # korrelierter Anteil (Sensorkennlinie)
    rel_modell = 0.02             # Abschneiden des Nachlaufs, Statikannahme
    rel = math.sqrt(rel_punkt ** 2 + rel_pos ** 2 + rel_korr ** 2 + rel_modell ** 2)
    return dict(rel=rel, u=rel * cd)


def nachlauf_groessen(cd, c, q_ms):
    """Groessenordnung des Nachlaufs 1 Profiltiefe hinter der Hinterkante."""
    # Impulsverlustdicke theta = cd*c/2; Nachlaufbreite ca. 0,15 c (ANNAHME)
    theta = cd * c / 2.0
    breite = 0.15 * c
    # Gaussfoermiges Defizit: theta ~ 0,5 * dq_max/q * breite  (ANNAHME grob)
    dq_rel_max = min(0.6, 2.0 * theta / (0.5 * breite))
    return dict(theta_mm=theta * 1000.0, breite_mm=breite * 1000.0,
                dq_max_pa=dq_rel_max * q_ms, dq_rel_max=dq_rel_max)


# ---------------------------------------------------------------------------
# 6. Eigenfrequenzen
# ---------------------------------------------------------------------------
def eigenfrequenz(k_n_per_mm, m_kg):
    k = k_n_per_mm * 1000.0
    return math.sqrt(k / m_kg) / (2.0 * math.pi)


def welle_biegung(d_mm, l_mm, f_n, e_mpa=210000.0):
    i = math.pi * d_mm ** 4 / 64.0
    k = 48.0 * e_mpa * i / l_mm ** 3            # N/mm, Mitte, 2 Lager
    return dict(i=i, k=k, f_delta_mm=f_n / k)


# ---------------------------------------------------------------------------
# 7. Fangsicherung
# ---------------------------------------------------------------------------
def fang(m_kg, v, n_draehte=5, d_draht_mm=1.2, l_mm=150.0, rp_mpa=400.0):
    ekin = 0.5 * m_kg * v * v
    a = math.pi * d_draht_mm ** 2 / 4.0
    t_y = rp_mpa * a                             # N Zugkraft je Draht
    # Membranwirkung: W = 2*n*T*delta^2/L
    delta = math.sqrt(ekin * 1000.0 * l_mm / (2.0 * n_draehte * t_y))
    dehnung = 2.0 * delta ** 2 / l_mm ** 2
    return dict(ekin=ekin, t_y=t_y, delta_mm=delta, dehnung_pct=100 * dehnung)



# ---------------------------------------------------------------------------
# 7a. Baulaengen (Abschaetzung, fuer die Tischplanung)
# ---------------------------------------------------------------------------
def baulaenge(cfg, l_fan=345.0, l_kupplung=49.0):
    """mm, Einlaufglocke bis Austritt."""
    b = math.sqrt(cfg["contraction"]) * 100.0        # Kammerseite, mm
    ar = A_DUCT / A_MS
    d1 = math.sqrt(4.0 * A_MS / math.pi) * 1000.0    # aequivalenter Durchmesser
    l_dif = (D_DUCT * 1000.0 - d1) / (2.0 * math.tan(math.radians(cfg["two_theta"] / 2.0)))
    teile = [("Einlaufglocke", 0.25 * b),
             ("Beruhigungskammer mit Wabe und Sieben", 0.8 * b),
             ("Duese (L = Eintrittsseite)", 1.0 * b),
             ("Messstrecke", cfg["l_ms"] * 1000.0),
             (f"Diffusor (2theta={cfg['two_theta']:.0f} Grad)", l_dif),
             ("Kupplung", l_kupplung),
             ("Ventilator (Einlaufmodul bis Gitter)", l_fan)]
    if cfg["austritt_diffusor"]:
        d2 = cfg["austritt_diffusor"] * 1000.0
        tt = cfg.get("austritt_two_theta", 16.0)
        teile.append((f"Austrittsdiffusor (2theta={tt:.0f} Grad)",
                      (d2 - D_DUCT * 1000.0)
                      / (2.0 * math.tan(math.radians(tt / 2.0)))))
    return dict(kammer_mm=b, teile=teile, total=sum(v for _, v in teile))


# ---------------------------------------------------------------------------
# 7b. Geschwindigkeitsmessung an der Duese
# ---------------------------------------------------------------------------
def duesen_dp(cfg, q_ms, zeta_duese=None):
    """Wanddruckdifferenz Beruhigungskammer -> Messstrecke (Pa)."""
    c = cfg["contraction"]
    z = cfg["duese"] if zeta_duese is None else zeta_duese
    dp_voll = q_ms * (1.0 - 1.0 / c ** 2) + z * q_ms
    # Alternative: Anbohrung im Duesenhals, wo A = 2 * A_Messstrecke
    dp_halb = q_ms * (1.0 - 1.0 / 4.0) + 0.5 * z * q_ms
    return dict(voll=dp_voll, halb=dp_halb)


def v_unsicherheit(q_ms, fs_pa, lin_fs=0.003, kal_rest=0.005, wdh_fs=0.001):
    """Staudruck- und Geschwindigkeitsunsicherheit nach der Kalibrierung
    gegen das Staurohr (kal_rest) und reine Wiederholbarkeit."""
    u_abs = math.hypot(lin_fs * fs_pa, kal_rest * q_ms)
    u_wdh = wdh_fs * fs_pa
    return dict(u_abs=u_abs, rel_abs=u_abs / q_ms, rel_v_abs=0.5 * u_abs / q_ms,
                u_wdh=u_wdh, rel_wdh=u_wdh / q_ms, rel_v_wdh=0.5 * u_wdh / q_ms)


# ---------------------------------------------------------------------------
# 7c. Wiederholbarkeit (das, was der Optimierer braucht)
# ---------------------------------------------------------------------------
def wiederholbarkeit(L, D, M, q_ms, fs_pa=1000.0, tara_mn=0.5, rausch_mn=0.2,
                     arm=0.120, d_alpha_deg=0.10, dcl_dalpha=0.10, cl=1.0,
                     cd=0.020, dcd_dalpha=0.002):
    """Streuung zwischen zwei Messungen desselben Zustands bzw. zwischen
    zwei Profilen. Kennlinienfehler der Sensoren und Kalibrierfaktoren
    fallen heraus, weil sie fuer alle Profile gleich sind."""
    u_f = math.hypot(tara_mn, rausch_mn) * 1e-3          # N je Achse
    u_q = 0.001 * fs_pa                                   # Pa, Wiederholbarkeit
    rel_cl_kraft = math.hypot(u_f / L, u_q / q_ms)
    rel_cl_alpha = d_alpha_deg * dcl_dalpha / cl
    rel_cd_kraft = math.hypot(u_f / D, u_q / q_ms)
    rel_cd_alpha = d_alpha_deg * dcd_dalpha / cd
    rel_cm = math.hypot(u_f * arm / abs(M), u_q / q_ms)
    return dict(cl=math.hypot(rel_cl_kraft, rel_cl_alpha),
                cl_kraft=rel_cl_kraft, cl_alpha=rel_cl_alpha,
                cd_waage=math.hypot(rel_cd_kraft, rel_cd_alpha),
                cd_traverse=math.hypot(0.010, rel_cd_alpha),
                cm=rel_cm)


# ---------------------------------------------------------------------------
# 7d. Spalt an den Profilenden
# ---------------------------------------------------------------------------
def endspalt(spalt_mm=0.25, r_scheibe_mm=40.0, q_ms=600.0, dcp=0.6):
    """Leckstrom um die mitdrehende Endscheibe (halber Umfang als Flaeche)."""
    a = spalt_mm * math.pi * r_scheibe_mm          # mm^2, halber Umfang
    dp = dcp * q_ms
    zeta = 3.0                                     # ANNAHME: Ein-/Austritt + Reibung
    v = math.sqrt(2.0 * dp / (RHO * (1.0 + zeta)))
    qleck = v * a * 1e-6
    return dict(a_mm2=a, dp_pa=dp, v=v, q_leck=qleck,
                anteil=qleck / 0.30)


# ---------------------------------------------------------------------------
# 7e. Kalibrierung: benoetigte Gewichte
# ---------------------------------------------------------------------------
def kalibriergewichte(L_max, D_max, M_max, arm_m=0.100):
    return dict(auftrieb_g=L_max / G * 1000.0,
                widerstand_g=D_max / G * 1000.0,
                moment_g=M_max / arm_m / G * 1000.0, arm_mm=arm_m * 1000.0)

# ---------------------------------------------------------------------------
# Ausgabe
# ---------------------------------------------------------------------------
def main():
    out = {}
    pts, valid_phi = fan_curve()
    print("=" * 74)
    print("M0 Groessenabschaetzung Messeinrichtung")
    print("=" * 74)

    print("\n--- 1. Druckbilanz und Betriebspunkt -------------------------------")
    print(f"Ventilatorkennfeld: gueltig phi = {valid_phi[0]} .. {valid_phi[1]}")
    print(f"Pruefung: Anlage des Ventilatorprojekts bei Q=0,30: "
          f"250 Pa (Vorgabe) = Verluste + Austrittsenergie Ø150 "
          f"({q_dyn(Q_DESIGN/A_DUCT):.0f} Pa) -> Kanal durfte {250-q_dyn(Q_DESIGN/A_DUCT):.0f} Pa kosten")
    out["austrittsenergie_150_pa"] = q_dyn(Q_DESIGN / A_DUCT)
    out["kanalbudget_vorgabe_pa"] = 250.0 - q_dyn(Q_DESIGN / A_DUCT)

    out["varianten"] = {}
    for key, cfg in KANAL_VARIANTEN.items():
        print(f"\n  Variante {cfg['label']}: Kontraktion {cfg['contraction']},"
              f" {cfg['siebe']} Siebe, Diffusor 2theta={cfg['two_theta']} Grad,"
              f" Austrittsdiffusor: {cfg['austritt_diffusor'] or 'nein'}")
        b = betriebspunkt(cfg, N_NOM, pts)
        print(f"    Betriebspunkt {N_NOM:.0f} 1/min: Q={b['q']:.4f} m^3/s "
              f"(phi={b['phi']:.3f}), v={b['v_ms']:.1f} m/s, q={b['q_ms']:.0f} Pa, "
              f"Druckbedarf={b['total']:.0f} Pa")
        for name, pa in b["items"]:
            print(f"      {name:<48s} {pa:6.1f} Pa  ({100*pa/b['total']:4.1f} %)")
        b2 = betriebspunkt(cfg, N_TEST, pts)
        print(f"    Betriebspunkt {N_TEST:.0f} 1/min (Pruefmodus): "
              f"v={b2['v_ms']:.1f} m/s, Q={b2['q']:.4f}, phi={b2['phi']:.3f}")
        bs = betriebspunkt(cfg, N_NOM, pts, cd_modell=0.30)
        print(f"    mit abgerissenem Profil (cd=0,30): v={bs['v_ms']:.1f} m/s")
        out["varianten"][key] = dict(
            label=cfg["label"], cfg={k: v for k, v in cfg.items()},
            nom=dict(q=b["q"], v=b["v_ms"], q_ms=b["q_ms"], dp=b["total"],
                     phi=b["phi"], items=b["items"]),
            test=dict(q=b2["q"], v=b2["v_ms"], q_ms=b2["q_ms"], phi=b2["phi"]),
            stall=dict(v=bs["v_ms"], q=bs["q"]))

    # Bezugsfall fuer alles Weitere: Variante B bei Nenndrehzahl
    ref = betriebspunkt(KANAL_VARIANTEN["B"], N_NOM, pts)
    v_ref = ref["v_ms"]
    q_ref = ref["q_ms"]
    refA = betriebspunkt(KANAL_VARIANTEN["A"], N_NOM, pts)
    print(f"\n  Bezug fuer die Messtechnik: v = {v_ref:.1f} m/s (Variante B), "
          f"q = {q_ref:.0f} Pa; Variante A: {refA['v_ms']:.1f} m/s")
    out["ref"] = dict(v=v_ref, q=q_ref, v_a=refA["v_ms"], q_a=refA["q_ms"])

    print("\n--- 2. Kraefte und Reynoldszahl ------------------------------------")
    print("  c [mm] | Re      | L(cl=1) | D(cd=0,02) | M(cm=-0,1) | c/h")
    out["kraefte"] = []
    for c_mm in (25, 30, 40, 50, 60):
        k = kraefte(v_ref, c_mm / 1000.0)
        print(f"  {c_mm:6d} | {k['re']:7.0f} | {k['L']:6.2f} N | "
              f"{k['D']*1000:7.1f} mN | {k['M']*1000:7.2f} mNm | {c_mm/100:.2f}")
        out["kraefte"].append(dict(c_mm=c_mm, **{kk: vv for kk, vv in k.items()}))

    print("\n  Dieselben Groessen bei 20 m/s (unteres Ende des Zielbereichs):")
    for c_mm in (30, 50):
        k = kraefte(20.0, c_mm / 1000.0)
        print(f"  {c_mm:6d} | {k['re']:7.0f} | {k['L']:6.2f} N | "
              f"{k['D']*1000:7.1f} mN | {k['M']*1000:7.2f} mNm")

    print("\n--- 3. Wandkorrekturen (Allen/Vincenti, 2D) ------------------------")
    print("  c [mm] | c/h  | sigma  | e_sb   | e_wb   | dq %  | d_cl %  | d_cd % | dalpha")
    out["wandkorrektur"] = []
    for c_mm in (25, 30, 40, 50, 60):
        w = wandkorrektur(c_mm / 1000.0, H_MS, 1.0, 0.020, -0.10)
        print(f"  {c_mm:6d} | {c_mm/100:.2f} | {w['sigma']:.4f} | {w['e_sb']:.4f} | "
              f"{w['e_wb']:.4f} | {w['dq_pct']:5.2f} | {w['dcl_pct']:6.2f} | "
              f"{w['dcd_pct']:6.2f} | {w['d_alpha']:5.2f} Grad")
        out["wandkorrektur"].append(dict(c_mm=c_mm, **w))
    print("\n  Projizierte Versperrung (Hoehe des Profils quer zur Stroemung"
          " / Messstreckenhoehe)")
    print("  c [mm] | alpha=0 | alpha=10 | alpha=20 Grad   (t/c = 0,12)")
    out["versperrung"] = []
    for c_mm in (25, 30, 40, 50, 60):
        t_mm = 0.12 * c_mm
        row = []
        for al in (0.0, 10.0, 20.0):
            hp = (c_mm * math.sin(math.radians(al))
                  + t_mm * math.cos(math.radians(al))) / (H_MS * 1000.0)
            row.append(hp)
        print(f"  {c_mm:6d} | {100*row[0]:6.1f} %| {100*row[1]:7.1f} %| {100*row[2]:7.1f} %")
        out["versperrung"].append(dict(c_mm=c_mm, a0=row[0], a10=row[1], a20=row[2]))

    print("\n  im Abriss (cl=1,3, cd=0,30):")
    for c_mm in (30, 50):
        w = wandkorrektur(c_mm / 1000.0, H_MS, 1.3, 0.30, -0.10)
        print(f"  {c_mm:6d} | e={w['e']:.4f} | dq={w['dq_pct']:5.1f} % | "
              f"d_cl={w['dcl_pct']:6.1f} % | d_cd={w['dcd_pct']:6.1f} % | "
              f"dalpha={w['d_alpha']:5.2f} Grad")
        out["wandkorrektur"].append(dict(c_mm=c_mm, fall="abriss", **w))

    print("\n--- 4. Messunsicherheit --------------------------------------------")
    out["unsicherheit"] = {}
    for c_mm in (30, 40, 50):
        for v in (v_ref, 20.0):
            k = kraefte(v, c_mm / 1000.0)
            uq = q_unsicherheit(k["q"])
            uw_gut = waage_unsicherheit(k["L"], k["D"], k["M"])
            uw_schlecht = waage_unsicherheit(k["L"], k["D"], k["M"],
                                             kopplung=0.05, kopplung_rest=0.10,
                                             fs_err=0.001, tara_mn=1.0)
            un = nachlauf_unsicherheit(0.020, c_mm / 1000.0, k["q"])
            print(f"\n  c={c_mm} mm, v={v:.1f} m/s: L={k['L']:.2f} N, "
                  f"D={k['D']*1000:.1f} mN, M={k['M']*1000:.2f} mNm, q={k['q']:.0f} Pa")
            print(f"    Staudruck q:         u={uq['u_q']:.1f} Pa = {100*uq['rel_q']:.2f} %"
                  f"  -> v auf {100*uq['rel_v']:.2f} %")
            print(f"    Waage, guenstig:     cl {100*math.hypot(uw_gut['rel_l'], uq['rel_q']):5.2f} %"
                  f"   cd {100*math.hypot(uw_gut['rel_d'], uq['rel_q']):6.1f} %"
                  f"   cm {100*math.hypot(uw_gut['rel_m'], uq['rel_q']):6.1f} %")
            print(f"    Waage, unguenstig:   cl {100*math.hypot(uw_schlecht['rel_l'], uq['rel_q']):5.2f} %"
                  f"   cd {100*math.hypot(uw_schlecht['rel_d'], uq['rel_q']):6.1f} %"
                  f"   cm {100*math.hypot(uw_schlecht['rel_m'], uq['rel_q']):6.1f} %")
            print(f"    Nachlauftraverse:    cd {100*un['rel']:6.1f} %  "
                  f"(Uebersprechen entfaellt)")
            nl = nachlauf_groessen(0.020, c_mm / 1000.0, k["q"])
            print(f"    Nachlauf: theta={nl['theta_mm']:.3f} mm, "
                  f"Breite ca. {nl['breite_mm']:.1f} mm, "
                  f"max. Defizit ca. {nl['dq_max_pa']:.0f} Pa "
                  f"({100*nl['dq_rel_max']:.0f} % von q)")
            out["unsicherheit"][f"c{c_mm}_v{v:.0f}"] = dict(
                L=k["L"], D=k["D"], M=k["M"], q=k["q"],
                u_q_pa=uq["u_q"], rel_q=uq["rel_q"],
                waage_gut=uw_gut, waage_schlecht=uw_schlecht,
                nachlauf=un, nachlauf_groessen=nl)

    print("\n--- 5. Messzeit ----------------------------------------------------")
    n_alpha = 31
    t_waage = n_alpha * (2.0 + 5.0)
    t_trav_pkt = 0.25 + 1.0
    for n_p in (20, 40):
        t = n_alpha * (2.0 + 5.0 + n_p * t_trav_pkt)
        print(f"  Polare {n_alpha} Winkel, Traverse mit {n_p} Punkten je Winkel: "
              f"{t/60:.1f} min  (nur Waage: {t_waage/60:.1f} min)")
    print(f"  Traverse nur an 7 Winkeln (20 Punkte): "
          f"{(t_waage + 7*20*t_trav_pkt)/60:.1f} min")
    print(f"  Fester Rechen mit 24 Sensoren: {(n_alpha*(2.0+5.0))/60:.1f} min")
    print("  Vergleich: Druckzeit eines Profils (Spannweite stehend, 0,12 mm,")
    print("  50 x 100 mm) ANNAHME 45-75 min -> Messzeit ist nicht der Engpass.")
    out["messzeit"] = dict(n_alpha=n_alpha, waage_min=t_waage / 60.0,
                           trav40_min=n_alpha * (7.0 + 40 * t_trav_pkt) / 60.0,
                           trav_7winkel_min=(t_waage + 7 * 20 * t_trav_pkt) / 60.0)

    print("\n--- 6. Eigenfrequenzen ---------------------------------------------")
    f_dreh = N_NOM / 60.0
    f_dreh_max = N_TEST / 60.0
    f_schaufel = f_dreh * 9
    print(f"  Anregung Ventilator: Drehfrequenz {f_dreh:.1f} Hz "
          f"(max. {f_dreh_max:.1f} Hz), Schaufelfrequenz {f_schaufel:.0f} Hz "
          f"(max. {f_dreh_max*9:.0f} Hz), Leitradpassage {f_dreh*13:.0f} Hz")
    for name, k, m in (("Auftriebsachse (3 Zellen 500 g, k=10 N/mm je Zelle)", 30.0, 0.9),
                       ("Widerstandsachse (Zelle 100 g 3 N/mm + Pendel)", 3.1, 1.2),
                       ("Pendelaufhaengung allein (L=300 mm)", 0.04, 1.2)):
        f = eigenfrequenz(k, m)
        print(f"  {name}: f = {f:.1f} Hz  "
              f"(Abstand zur Drehfrequenz: Faktor {f_dreh/f:.2f})")
        out.setdefault("eigenfrequenzen", {})[name] = f
    w = welle_biegung(8.0, 60.0, 3.0)
    print(f"  Modellwelle Ø8 Silberstahl, Lagerabstand 60 mm, 3 N: "
          f"Durchbiegung {w['f_delta_mm']*1000:.1f} um")
    # Kragarm Profilmitte 100 mm unter dem unteren Lager
    a = 100.0
    i = math.pi * 8.0 ** 4 / 64.0
    delta = 3.0 * a ** 3 / (3.0 * 210000.0 * i) + 3.0 * a ** 2 * 60.0 / (3.0 * 210000.0 * i)
    print(f"  Kragarm (Profilmitte 100 mm unter dem Lager): {delta*1000:.0f} um "
          f"-> Spalt 0,25 mm bleibt frei")
    out["welle"] = dict(delta_kragarm_mm=delta)

    print("\n--- 7. Fangsicherung ------------------------------------------------")
    m_profil = 0.030
    for v in (v_ref, 30.0):
        f = fang(m_profil, v)
        print(f"  Profil {m_profil*1000:.0f} g bei {v:.1f} m/s: E = {f['ekin']:.1f} J; "
              f"Drahtgitter Ø1,2 (5 Draehte tragen): Durchbiegung "
              f"{f['delta_mm']:.0f} mm, Dehnung {f['dehnung_pct']:.1f} %")
        out.setdefault("fang", {})[f"v{v:.0f}"] = f
    print("  Gedruckte Lamelle 2 x 10 mm PETG, 150 mm Spannweite: "
          "elastisch aufnehmbare Arbeit ca. 0,15 J -> bricht. "
          "Also Stahldraht, nicht gedruckt.")

    print("\n--- 8. Statischer Druck in der Messstrecke --------------------------")
    # Verluste bis zur Messstrecke + Staudruck
    b = ref
    vor = sum(pa for name, pa in b["items"]
              if name.split()[0] in ("Einlaufglocke", "Wabengleichrichter", "2", "1", "Duese"))
    p_stat = -(vor + b["q_ms"])
    print(f"  Verluste bis Messstreckeneintritt: {vor:.0f} Pa; "
          f"statischer Druck in der Messstrecke ca. {p_stat:.0f} Pa (Unterdruck)")
    print(f"  Leckstrahl durch eine undichte Fuge: v = {v_from_q(abs(p_stat)):.0f} m/s "
          "-> alle Fugen dichten, Traversendurchfuehrung ohne Schlitz")
    out["p_stat_ms_pa"] = p_stat

    print("\n--- 9. Empfindlichkeit der Druckbilanz -----------------------------")
    print("  (alle Kanalverluste ausser Austrittsenergie mit einem Faktor belegt)")
    out["empfindlichkeit"] = {}
    for key in ("A", "B", "D"):
        cfg = KANAL_VARIANTEN[key]
        zeile = []
        for faktor in (0.7, 1.0, 1.5):
            orig = {k: cfg[k] for k in ("wabe", "glocke", "duese", "lam_ms", "siebe")}
            cfg2 = dict(cfg)
            cfg2["wabe"] = cfg["wabe"] * faktor
            cfg2["glocke"] = cfg["glocke"] * faktor
            cfg2["duese"] = cfg["duese"] * faktor
            cfg2["lam_ms"] = cfg["lam_ms"] * faktor
            cfg2["two_theta"] = cfg["two_theta"]
            b = betriebspunkt(cfg2, N_NOM, pts)
            # Diffusor- und Fangverlust zusaetzlich skalieren: ueber k_trans
            zeile.append((faktor, b["v_ms"], b["total"]))
        print(f"  Variante {cfg['label']}: " + "   ".join(
            f"x{f:.1f} -> {v:.1f} m/s ({t:.0f} Pa)" for f, v, t in zeile))
        out["empfindlichkeit"][key] = zeile

    print("\n--- 10. Baulaengen -------------------------------------------------")
    out["baulaenge"] = {}
    for key, cfg in KANAL_VARIANTEN.items():
        bl = baulaenge(cfg)
        print(f"  Variante {cfg['label']}: Kammer {bl['kammer_mm']:.0f} x "
              f"{bl['kammer_mm']:.0f} mm, Gesamtlaenge {bl['total']:.0f} mm")
        for name, l in bl["teile"]:
            print(f"      {name:<44s} {l:6.0f} mm")
        out["baulaenge"][key] = bl

    print("\n--- 11. Geschwindigkeitsmessung an der Duese -----------------------")
    for key in ("A", "B", "D"):
        cfg = KANAL_VARIANTEN[key]
        b = betriebspunkt(cfg, N_NOM, pts)
        d = duesen_dp(cfg, b["q_ms"])
        print(f"  Variante {cfg['label']}: q={b['q_ms']:.0f} Pa, "
              f"Delta p Kammer->Messstrecke = {d['voll']:.0f} Pa, "
              f"Anbohrung bei A=2A_ms = {d['halb']:.0f} Pa")
        out.setdefault("duese", {})[key] = d
    for fs in (500.0, 1000.0):
        u = v_unsicherheit(q_ref, fs)
        print(f"  Sensor Messbereich +-{fs:.0f} Pa bei q={q_ref:.0f} Pa: "
              f"absolut u(q)={u['u_abs']:.1f} Pa ({100*u['rel_abs']:.2f} %) "
              f"-> v {100*u['rel_v_abs']:.2f} %; "
              f"Wiederholbarkeit v {100*u['rel_v_wdh']:.2f} %")
        out.setdefault("v_unsicherheit", {})[int(fs)] = u

    print("\n--- 12. Wiederholbarkeit (Profilvergleich im Optimierer) -----------")
    for c_mm in (30, 40, 50):
        for v in (v_ref, 20.0):
            k = kraefte(v, c_mm / 1000.0)
            w = wiederholbarkeit(k["L"], k["D"], k["M"], k["q"])
            print(f"  c={c_mm} mm, v={v:.1f} m/s: cl {100*w['cl']:.2f} % "
                  f"(Kraft {100*w['cl_kraft']:.2f} %, Winkel {100*w['cl_alpha']:.2f} %), "
                  f"cd Waage {100*w['cd_waage']:.2f} %, "
                  f"cd Traverse {100*w['cd_traverse']:.2f} %, cm {100*w['cm']:.2f} %")
            out.setdefault("wiederholbarkeit", {})[f"c{c_mm}_v{v:.0f}"] = w

    print("\n--- 13. Endspalt und Kalibriergewichte -----------------------------")
    e = endspalt(q_ms=q_ref)
    print(f"  Spalt 0,25 mm um die Endscheibe r=40 mm: Flaeche {e['a_mm2']:.0f} mm^2, "
          f"Leckstrom {e['q_leck']*1000:.2f} l/s = {100*e['anteil']:.2f} % von Q")
    kg = kalibriergewichte(5.0, 0.15, 0.030)
    print(f"  Kalibriergewichte: Auftrieb bis {kg['auftrieb_g']:.0f} g, "
          f"Widerstand bis {kg['widerstand_g']:.0f} g, "
          f"Moment bis {kg['moment_g']:.0f} g am Arm {kg['arm_mm']:.0f} mm")
    out["endspalt"] = e
    out["kalibriergewichte"] = kg

    outdir = ROOT / "messeinrichtung" / "out"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "konzept.json").write_text(json.dumps(out, indent=1, default=str))
    print(f"\nGeschrieben: {outdir/'konzept.json'}")


if __name__ == "__main__":
    main()

# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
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
FANG_DRAHT = 1.2            # mm, gewaehltes Fanggitter (params.FANG)
FANG_MASCHE = 22.0          # mm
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


def gitter_f_offen(masche_mm, draht_mm):
    """Offene Flaeche eines gewebten Quadratgitters aus der Geometrie:
    f = ((M - d) / M)^2 mit M = Maschenweite von Drahtmitte zu Drahtmitte.

    Das Konzept hatte f = 0,92 gesetzt; geometrisch sind es bei
    M = 22 mm und d = 1,2 mm nur 0,894. Der Unterschied kostet 5 Pa und
    wird hier nicht mehr geschaetzt, sondern gerechnet.
    """
    f = ((masche_mm - draht_mm) / masche_mm) ** 2
    return f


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
           l_ms=0.28, lam_ms=0.018, two_theta=9.0, fang_f=0.92, fang_ort="messstrecke", fang_f_geo=0.894,
           austritt_diffusor=None, austritt_two_theta=12.0),
    B=dict(label="B empfohlen (A + Austrittsdiffusor)", contraction=6.25,
           siebe=2, f_sieb=0.60, wabe=0.30, glocke=0.05, duese=0.03,
           l_ms=0.28, lam_ms=0.018, two_theta=9.0, fang_f=0.92, fang_ort="messstrecke", fang_f_geo=0.894,
           austritt_diffusor=0.220, austritt_two_theta=12.0,
           austritt_eta=0.70),
    C=dict(label="C kurz und sparsam", contraction=4.0, siebe=1, f_sieb=0.60,
           wabe=0.30, glocke=0.05, duese=0.03, l_ms=0.25, lam_ms=0.018,
           two_theta=14.0, fang_f=0.92, fang_ort="messstrecke", fang_f_geo=0.894, austritt_diffusor=None,
           austritt_two_theta=12.0),
    D=dict(label="D hohe Stroemungsguete (Kontraktion 9)", contraction=9.0,
           siebe=3, f_sieb=0.60, wabe=0.30, glocke=0.05, duese=0.03,
           l_ms=0.28, lam_ms=0.018, two_theta=9.0, fang_f=0.92, fang_ort="messstrecke", fang_f_geo=0.894,
           austritt_diffusor=0.220, austritt_two_theta=12.0,
           austritt_eta=0.70),
)


def kanal_budget(cfg, q, cd_modell=0.02, traverse=True, austritt_eta=None,
                 c_modell=0.040, versperrung=0.0, cd_objekt=0.45):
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
    items.append((f"Profil (c={c_modell*1000:.0f} mm, cd={cd_modell:.3f})",
                  cd_modell * q_ms * c_modell * H_MS / A_MS))
    if traverse:
        # Traversenarm + Haltestab, verkleidet: cd 0.25, 2 x 3 mm x 100 mm
        a_tr = 2 * 0.003 * 0.100
        items.append(("Nachlauftraverse (verkleidet)", 0.25 * q_ms * a_tr / A_MS))
    if versperrung > 0.0:
        # Gegenstand in der Versuchskammer: Widerstand des Koerpers, bezogen
        # auf den Kanalquerschnitt. A_objekt / A_MS ist genau die Versperrung.
        # cd_objekt ist auf die Stirnflaeche bezogen und auf die *erhoehte*
        # Geschwindigkeit im versperrten Querschnitt angesetzt (Kontinuitaet),
        # deshalb der Faktor 1/(1-B)^2.
        dp_obj = (cd_objekt * q_ms * versperrung / (1.0 - versperrung) ** 2)
        items.append((f"Gegenstand in der Kammer (B={100*versperrung:.0f} %, "
                      f"cd={cd_objekt:.2f})", dp_obj))
    # Fanggitter als Zwischenteil am Austritt der Messstrecke (100 x 100).
    # Vorher stand es am Diffusoraustritt Ø150; dort war der Staudruck nur
    # 32 % so gross. Die Entscheidung und der Preis stehen in Konzept 3.7.
    if cfg.get("fang_ort", "diffusoraustritt") == "messstrecke":
        f_fang = cfg.get("fang_f_geo", gitter_f_offen(22.0, 1.2))
        z_fang_ms = gitter_zeta_runddraht(f_fang)
        items.append((f"Fanggitter 100x100 (f={f_fang:.3f}, "
                      f"zeta={z_fang_ms:.3f})", z_fang_ms * q_ms))
    # Diffusor 100x100 -> Ø150
    ar = A_DUCT / A_MS
    dif = diffusor_k(ar, cfg["two_theta"])
    items.append((f"Diffusor (AR={ar:.2f}, 2theta={cfg['two_theta']:.0f} Grad)",
                  dif["k"] * q_ms))
    q_duct = q_dyn(q / A_DUCT)
    if cfg.get("fang_ort", "diffusoraustritt") == "diffusoraustritt":
        # Fangsicherung am Diffusoraustritt (Ø150), alter Stand
        z_fang = gitter_zeta_runddraht(cfg["fang_f"])
        items.append((f"Fangsicherung Ø150 (f={cfg['fang_f']:.2f}, "
                      f"zeta={z_fang:.3f})", z_fang * q_duct))
    # Austritt hinter dem Ventilator
    if cfg["austritt_diffusor"]:
        d2 = cfg["austritt_diffusor"]
        a2 = math.pi * d2 ** 2 / 4.0
        ar2 = a2 / A_DUCT
        tt2 = cfg.get("austritt_two_theta", 12.0)
        dif2 = diffusor_k(ar2, tt2, k_trans=0.0)
        eta = cfg.get("austritt_eta", 1.0) if austritt_eta is None else austritt_eta
        q_aus = q_dyn(q / a2)
        items.append((f"Austrittsdiffusor Ø150->Ø{d2*1000:.0f} "
                      f"(2theta={tt2:.0f}, zeta={dif2['k']:.3f})",
                      dif2["k"] * q_duct))
        items.append((f"Austrittsenergie Ø{d2*1000:.0f} (eta_rueck={eta:.2f})",
                      q_duct - eta * (q_duct - q_aus)))
    else:
        items.append(("Austrittsenergie Ø150", q_duct))
    total = sum(v for _, v in items)
    return dict(total=total, items=items, v_ms=v_ms, q_ms=q_ms, q_kammer=q_kammer,
                q_duct=q_duct, diffusor=dif, ar=ar)


def betriebspunkt(cfg, n, pts, cd_modell=0.02, traverse=True,
                  austritt_eta=None, c_modell=0.040, versperrung=0.0,
                  cd_objekt=0.45):
    """Schnittpunkt Anlagen-/Ventilatorkennlinie (Bisektion)."""
    lo, hi = 0.05, 0.45
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        need = kanal_budget(cfg, mid, cd_modell, traverse,
                            austritt_eta, c_modell, versperrung,
                            cd_objekt)["total"]
        have = fan_dp(mid, n, pts)
        if have > need:
            lo = mid
        else:
            hi = mid
    q = 0.5 * (lo + hi)
    b = kanal_budget(cfg, q, cd_modell, traverse, austritt_eta, c_modell,
                     versperrung, cd_objekt)
    b["q"] = q
    b["dp"] = fan_dp(q, n, pts)
    b["phi"] = q / Q_DESIGN
    return b


def fan_leistung(phi):
    """Leistung am Betriebspunkt bei Nenndrehzahl, aus dem Kennfeld des
    Ventilatorprojekts (web/assets/simulation.json).

      P_Welle = (dp_Vent + dp_Einbauten) * Q / eta_Stufe + P_Rest

    P_Rest (Kuehlstrom, Radseitenreibung) wird so bestimmt, dass im
    Nennpunkt der im Auslegungsbericht (Zeile 1510) veroeffentlichte Wert
    P_Welle = 121,6 W herauskommt; es bleiben 1,4 W, das ist plausibel.
    eta_Antrieb = 0,85 * 0,95 und eta_Netzteil = 0,88 aus params/parameters.py.
    """
    d = json.loads((ROOT / "web" / "assets" / "simulation.json").read_text())
    c = d["curve"]

    def interp(x):
        for i in range(len(c) - 1):
            if c[i]["phi"] <= x <= c[i + 1]["phi"]:
                f = (x - c[i]["phi"]) / (c[i + 1]["phi"] - c[i]["phi"])
                return {k: c[i][k] + f * (c[i + 1][k] - c[i][k])
                        for k in ("q", "dp", "dp_ein", "eta_stufe")}
        return None

    n, r = interp(1.0), interp(phi)
    if n is None or r is None:
        return None
    p_nenn = (n["dp"] + n["dp_ein"]) * n["q"] / n["eta_stufe"]
    rest = 121.6 - p_nenn
    p_welle = (r["dp"] + r["dp_ein"]) * r["q"] / r["eta_stufe"] + rest
    p_dc = p_welle / (0.85 * 0.95)
    return dict(p_welle=p_welle, p_dc=p_dc, p_ac=p_dc / 0.88, rest=rest)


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
def fang(m_kg, v, n_draehte=5, d_draht_mm=1.2, l_mm=150.0, rp_mpa=400.0,
         masche_mm=None, vorwoelbung_mm=0.0):
    """Prallnachweis des Fanggitters (Membranmodell).

    Ein Draht der Spannweite L, der um delta ausgebeult wird, nimmt die
    Arbeit W = 2 T delta^2 / L auf (T = Zugkraft im Draht, hier die
    Kraft an der Streckgrenze). Bei n tragenden Draehten entsprechend
    n-fach. Daraus die noetige Ausbeulung:

        delta = sqrt(E_kin * L / (2 n T) + vorwoelbung^2)

    Die Dehnung der Drahtsehne ist eps = 2 (delta^2 - vorwoelbung^2)/L^2.
    Die Vorwoelbung schafft also Platz, aber keine Dehnungsreserve: sie
    kuerzt nur den Weg, den das Gitter noch nach hinten braucht.

    Bestehen heisst: eps < Bruchdehnung des Drahtes (weiches
    Edelstahlgewebe 1.4301 geglueht: A > 30 %; hartgezogen: 2 bis 3 %,
    dann haelt es *nicht*) und der freie Raum hinter dem Gitter ist
    groesser als delta.

    Wird `masche_mm` angegeben, wird die Zahl der tragenden Draehte aus
    Spannweite und Maschenweite gerechnet statt vorgegeben: ueber der
    Trefferstelle tragen die Draehte, die der Koerper ueberdeckt, plus
    die beiden Nachbarn.
    """
    ekin = 0.5 * m_kg * v * v
    a = math.pi * d_draht_mm ** 2 / 4.0
    t_y = rp_mpa * a                             # N Zugkraft je Draht
    if masche_mm:
        n_draehte = max(2, int(l_mm / masche_mm))
    delta = math.sqrt(ekin * 1000.0 * l_mm / (2.0 * n_draehte * t_y)
                      + vorwoelbung_mm ** 2)
    dehnung = 2.0 * (delta ** 2 - vorwoelbung_mm ** 2) / l_mm ** 2
    return dict(ekin=ekin, t_y=t_y, n_draehte=n_draehte, delta_mm=delta,
                dehnung_pct=100 * dehnung, raum_mm=delta)


def fanggitter_optionen(q_ms, faelle=((0.030, 30.1), (0.100, 30.0)),
                        l_mm=100.0, bruchdehnung_pct=30.0,
                        optionen=((1.2, 22.0), (1.2, 16.0), (1.6, 25.0),
                                  (1.6, 16.0), (2.0, 25.0))):
    """Gitteroptionen fuer das Zwischenteil: Druckverlust gegen Prallreserve.

    q_ms ist der Staudruck am Ort des Gitters (Austritt der Messstrecke,
    also der volle Messstreckenstaudruck). Rueckgabe je Option: offene
    Flaeche, zeta, Druckverlust und je Lastfall Ausbeulung und Dehnung.
    """
    reihen = []
    for d, m in optionen:
        f = gitter_f_offen(m, d)
        z = gitter_zeta_runddraht(f)
        zeile = dict(draht=d, masche=m, f=f, zeta=z, dp=z * q_ms, faelle=[])
        for mass, v in faelle:
            r = fang(mass, v, d_draht_mm=d, l_mm=l_mm, masche_mm=m)
            r["haelt"] = r["dehnung_pct"] < bruchdehnung_pct
            r["m_kg"] = mass
            r["v"] = v
            zeile["faelle"].append(r)
        zeile["haelt"] = all(x["haelt"] for x in zeile["faelle"])
        reihen.append(zeile)
    return reihen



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
             # Rev. 2: Fanggitter als Zwischenteil, Teile 123 und 126
             ("Fanggitter (Zwischenteil)", 20.0),
             (f"Diffusor (2theta={cfg['two_theta']:.0f} Grad)", l_dif),
             ("Kupplung", l_kupplung),
             ("Ventilator (Einlaufmodul bis Gitter)", l_fan)]
    if cfg["austritt_diffusor"]:
        d2 = cfg["austritt_diffusor"] * 1000.0
        tt = cfg.get("austritt_two_theta", 12.0)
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
# 7f. Wellendurchfuehrung durch die Decke und Waagengehaeuse (Nachtrag A1)
# ---------------------------------------------------------------------------
MU = RHO * NU                  # Pa*s, dynamische Viskositaet


def ringspalt_dp(q, d_welle_mm=8.0, spalt_mm=0.5, l_mm=10.0, zeta=1.5):
    """Druckverlust eines Ringspalts: laminare Spaltreibung (Hagen-Poiseuille
    fuer den ebenen Spalt, Breite = Umfang) plus Ein- und Austrittsverlust.
       dp = 12 mu L / h^2 * v   +   zeta * rho/2 * v^2
    Bei einer Labyrinthbuchse mit n Kammern wird zeta um n erhoeht, weil
    jede Kammer einen Staudruck vernichtet."""
    h = spalt_mm * 1e-3
    b = math.pi * (d_welle_mm + spalt_mm) * 1e-3
    a = b * h
    v = q / a if a > 0 else 0.0
    dp_f = 12.0 * MU * (l_mm * 1e-3) / h ** 2 * v
    dp_k = zeta * RHO * v * v / 2.0
    return dict(dp=dp_f + dp_k, dp_f=dp_f, dp_k=dp_k, v=v, a_mm2=a * 1e6)


def blende_dp(q, a_mm2, zeta=1.5):
    v = q / (a_mm2 * 1e-6)
    return dict(dp=zeta * RHO * v * v / 2.0, v=v)


def schlauch_dp(q, d_mm=8.0, l_mm=300.0, zeta=2.0):
    """Entlastungsschlauch Gehaeuse -> Kanal."""
    a = math.pi * (d_mm * 1e-3) ** 2 / 4.0
    v = q / a
    re = v * d_mm * 1e-3 / NU
    lam = 64.0 / re if re < 2300.0 else 0.3164 / re ** 0.25
    return dict(dp=(lam * l_mm / d_mm + zeta) * RHO * v * v / 2.0, v=v, re=re)


def _loese_reihe(dp_soll, widerstaende):
    """Volumenstrom, bei dem die Summe der Teilwiderstaende dp_soll ergibt."""
    lo, hi = 0.0, 0.05
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if sum(w(mid) for w in widerstaende) < dp_soll:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def deckendurchfuehrung(dp_umgebung, d_welle_mm=8.0, spalt_mm=0.5, l_mm=10.0,
                        n_kammern=0, a_leck_mm2=None, schlauch=None):
    """Leckstrom Umgebung -> Messstrecke durch die Wellendurchfuehrung.

    a_leck_mm2 = None: kein Gehaeuse, der volle Unterdruck der Messstrecke
                 liegt am Ringspalt.
    a_leck_mm2 = Zahl: dichtes Gehaeuse mit dieser aequivalenten Leckflaeche;
                 Gehaeuseleck und Ringspalt liegen in Reihe.
    schlauch:    dict(d_mm, l_mm) eines Entlastungsschlauchs vom Gehaeuse in
                 den Kanal stromab. Dann teilt sich der Gehaeuseleckstrom auf
                 Schlauch und Ringspalt auf (parallel, gleicher Druckabfall).
    """
    zeta = 1.5 + n_kammern
    w_ring = lambda q: ringspalt_dp(q, d_welle_mm, spalt_mm, l_mm, zeta)["dp"]
    if a_leck_mm2 is None:
        q = _loese_reihe(dp_umgebung, [w_ring])
        q_ring = q
        p_geh = 0.0
    else:
        w_leck = lambda q: blende_dp(q, a_leck_mm2)["dp"]
        if schlauch is None:
            q = _loese_reihe(dp_umgebung, [w_ring, w_leck])
            q_ring = q
        else:
            # Parallelschaltung: der Druck ueber Ringspalt und Schlauch ist
            # gleich; iteriere den Gesamtstrom.
            def aufteilung(q_ges):
                lo, hi = 0.0, q_ges
                for _ in range(80):
                    qr = 0.5 * (lo + hi)
                    dpr = w_ring(qr)
                    dps = schlauch_dp(q_ges - qr, **schlauch)["dp"]
                    if dpr < dps:
                        lo = qr
                    else:
                        hi = qr
                return 0.5 * (lo + hi)

            def gesamt(q_ges):
                qr = aufteilung(q_ges)
                return blende_dp(q_ges, a_leck_mm2)["dp"] + w_ring(qr)

            lo, hi = 0.0, 0.05
            for _ in range(120):
                mid = 0.5 * (lo + hi)
                if gesamt(mid) < dp_umgebung:
                    lo = mid
                else:
                    hi = mid
            q = 0.5 * (lo + hi)
            q_ring = aufteilung(q)
        p_geh = -(dp_umgebung - blende_dp(q, a_leck_mm2)["dp"])
    r = ringspalt_dp(q_ring, d_welle_mm, spalt_mm, l_mm, zeta)
    return dict(q=q, q_ls=q * 1000.0, q_ring_ls=q_ring * 1000.0,
                v_spalt=r["v"], dp_ring=r["dp"], a_spalt_mm2=r["a_mm2"],
                anteil_Q=q_ring / Q_DESIGN, p_geh_rel=p_geh)


def platte_durchbiegung(p_pa, a_mm, t_mm, e_mpa=2000.0, nu=0.35,
                        eingespannt=True):
    """Durchbiegung eines Plattenstreifens der Spannweite a (konservativ:
    einachsig gerechnet, also Obergrenze fuer eine allseitig gelagerte
    Platte)."""
    d = e_mpa * t_mm ** 3 / (12.0 * (1.0 - nu ** 2))
    f = 1.0 / 384.0 if eingespannt else 5.0 / 384.0
    return f * (p_pa * 1e-6) * a_mm ** 4 / d


# ---------------------------------------------------------------------------
# 7g. Wege der Waage gegen den Endscheibenspalt (Nachtrag A2)
# ---------------------------------------------------------------------------
def wege(q_ms, c_m, k_lift=20.0, k_drag=3.1, cl_max=1.3, cd_max=0.30,
         cd_norm=0.020, cl_norm=1.0, k_pendel=0.033):
    """Weg der Modellachse je Messachse (mm). Auftrieb und Widerstand wirken
    beide waagerecht, weil die Modellachse senkrecht steht."""
    s = c_m * H_MS
    out = {}
    for name, cl, cd in (("Arbeitspunkt", cl_norm, cd_norm),
                         ("Abriss", cl_max, cd_max)):
        L = cl * q_ms * s
        D = cd * q_ms * s
        d_l = L / (k_lift + k_pendel)
        d_d = D / (k_drag + k_pendel)
        out[name] = dict(L=L, D=D, weg_lift_mm=d_l, weg_drag_mm=d_d,
                         weg_mm=math.hypot(d_l, d_d))
    return out


def spaltbudget(weg_lift_anschlag=0.25, weg_drag_anschlag=0.30,
                welle_mm=0.010, schwingung_mm=0.05, zentrierung_mm=0.10,
                reserve_mm=0.05):
    posten = [("Anschlagweg Auftriebsachse", weg_lift_anschlag),
              ("Anschlagweg Widerstandsachse", weg_drag_anschlag)]
    vektor = math.hypot(weg_lift_anschlag, weg_drag_anschlag)
    posten += [("beide Achsen gleichzeitig (Vektorsumme)", vektor),
               ("Wellenbiegung am Scheibenrand", welle_mm),
               ("Schwingungsamplitude", schwingung_mm),
               ("Zentrierfehler Tasche gegen Scheibe", zentrierung_mm),
               ("Reserve", reserve_mm)]
    noetig = vektor + welle_mm + schwingung_mm + zentrierung_mm + reserve_mm
    return dict(posten=posten, noetig_mm=noetig)


def anschlag_kraft(weg_mm, k_n_per_mm):
    return weg_mm * k_n_per_mm


# ---------------------------------------------------------------------------
# 7h. Nachlaufsensor: Messbereich und Fehlerkette (Nachtrag A3)
# ---------------------------------------------------------------------------
def df_deta(eta):
    """Ableitung von f(eta) = sqrt(eta) * (1 - sqrt(eta))."""
    return 1.0 / (2.0 * math.sqrt(eta)) - 1.0


def nachlauf_sensor(q_ms, dp_duese_verlust, cd_fall=(0.020, 0.050, 0.100),
                    c_m=0.040):
    """Variante R (Verhaeltnis gegen den Wanddruck, ein Sensor, braucht
    +-1000 Pa) gegen Variante D (Defizit gegen den Kammertotaldruck,
    +-500 Pa genuegt)."""
    faelle = []
    for cd in cd_fall:
        nl = nachlauf_groessen(cd, c_m, q_ms)
        d_max = nl["dq_max_pa"]
        faelle.append(dict(cd=cd, d_max=d_max,
                           r_max=q_ms, d_mess_max=d_max + dp_duese_verlust,
                           eta_min=1.0 - nl["dq_rel_max"]))
    # Fehlerkette an einem typischen Nachlaufpunkt (eta = 0.7)
    eta = 0.70
    d = (1.0 - eta) * q_ms
    f = math.sqrt(eta) * (1.0 - math.sqrt(eta))
    sens = abs(df_deta(eta) / f)                     # d(cd)/cd je d(eta)
    # Variante R: ein Sensor +-1000 Pa, Verstaerkungsfehler kuerzt sich,
    # uebrig bleibt der Kennlinienrest an zwei Stellen
    lin_rest_1000 = 0.001 * 1000.0                   # Pa, nach eigener Kennlinie
    d_eta_r = eta * math.hypot(lin_rest_1000 / (eta * q_ms),
                               lin_rest_1000 / q_ms)
    # Variante D: Defizit mit +-500-Pa-Sensor, Verstaerkung gegen den
    # Duesensensor querkalibriert (0,5 % Rest), dazu q aus dem Duesenkanal
    d_d = math.sqrt((0.005 * d) ** 2 + 0.3 ** 2 + 0.1 ** 2)
    rel_q = 0.0073
    d_eta_d = math.hypot(d_d / q_ms, (1.0 - eta) * rel_q)
    return dict(faelle=faelle, eta=eta, d=d, sens=sens,
                d_eta_r=d_eta_r, d_eta_d=d_eta_d,
                rel_cd_r=sens * d_eta_r, rel_cd_d=sens * d_eta_d,
                lin_rest_1000=lin_rest_1000, d_d=d_d,
                dp_duese_verlust=dp_duese_verlust)


# ---------------------------------------------------------------------------
# 7i. Massstabsversuch (Nachtrag A4)
# ---------------------------------------------------------------------------
def massstab_varianten(re_ziel=6.0e4):
    """Variante 1: gleiches Modell, Messstreckenhoehe mit Einlegeschalen
    verkleinert (nur c/h aendert sich).
    Variante 2: zwei Profiltiefen bei gleicher Reynoldszahl."""
    v1 = []
    for h_mm in (100.0, 75.0):
        c = 0.040
        v = re_ziel * NU / c
        w = wandkorrektur(c, h_mm / 1000.0, 1.0, 0.020, -0.10)
        q = q_dyn(v)
        v1.append(dict(h_mm=h_mm, c_mm=40.0, v=v, q=q, re=re_ziel,
                       q_vol=v * (h_mm / 1000.0) * 0.100, **w))
    v2 = []
    for c_mm in (40.0, 30.0):
        c = c_mm / 1000.0
        v = re_ziel * NU / c
        w = wandkorrektur(c, H_MS, 1.0, 0.020, -0.10)
        hk = 0.14 * 0.6 / c_mm                       # Hoerner, t_HK = 0,6 mm
        v2.append(dict(c_mm=c_mm, v=v, re=re_ziel, dcd_hk=hk,
                       rauheit=0.12 / c_mm, **w))
    return dict(liner=v1, tiefen=v2)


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
    print("  Leistung am Betriebspunkt (Kennfeld + Wirkungsgradkette des "
          "Ventilatorprojekts):")
    for name, b in (("A ohne Austrittsdiffusor", refA), ("B mit", ref)):
        L = fan_leistung(b["phi"])
        print(f"    {name:<26s} phi={b['phi']:.3f}: P_Welle={L['p_welle']:.1f} W, "
              f"P_DC={L['p_dc']:.0f} W, P_Netz={L['p_ac']:.0f} W")
        out.setdefault("leistung", {})[name] = L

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
    # Hin- und Rueckweg (Hysterese, Abschnitt 3.3): 2 x 31 Winkel, Traverse
    # auf dem Hinweg an allen 31, auf dem Rueckweg an 7 Winkeln
    t_hin_zurueck = 2 * n_alpha * 7.0 + (31 + 7) * 20 * t_trav_pkt
    print(f"  Hin- und Rueckweg (2 x {n_alpha} Winkel, Traverse an 31 + 7 "
          f"Winkeln mit 20 Punkten): {t_hin_zurueck/60:.1f} min")
    out["messzeit_hin_zurueck_min"] = t_hin_zurueck / 60.0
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
    for name, k, m in (("Auftriebsachse (2 Zellen 500 g, k=10 N/mm je Zelle)", 20.0, 0.9),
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
          f"je 3 N (geht in das Spaltbudget, Abschnitt 15 ein)")
    out["welle"] = dict(delta_kragarm_mm=delta)

    print("\n--- 7. Fangsicherung ------------------------------------------------")
    m_profil = 0.030
    for v in (v_ref, 36.1):
        f = fang(m_profil, v)
        print(f"  Profil {m_profil*1000:.0f} g bei {v:.1f} m/s: E = {f['ekin']:.1f} J; "
              f"Drahtgitter Ø1,2 (5 Draehte tragen): Durchbiegung "
              f"{f['delta_mm']:.0f} mm, Dehnung {f['dehnung_pct']:.1f} %")
        out.setdefault("fang", {})[f"v{v:.0f}"] = f
    print("  Gedruckte Lamelle 2 x 10 mm PETG, 150 mm Spannweite: "
          "elastisch aufnehmbare Arbeit ca. 0,15 J -> bricht. "
          "Also Stahldraht, nicht gedruckt.")

    print("\n  Rev. 2: Gitter als Zwischenteil am Austritt der Messstrecke")
    print("  (Spannweite 100 mm statt 150, voller Staudruck statt 32 %).")
    B_cfg = KANAL_VARIANTEN["B"]
    alt_b = betriebspunkt(B_cfg, N_NOM, pts)
    out["fanggitter"] = dict(v_alt=alt_b["v_ms"], optionen=[])
    print(f"  Vergleich: Gitter am Diffusoraustritt -> v = {alt_b['v_ms']:.2f} m/s")
    print("    Draht/Masche  f      zeta   dp      v      Re_max   "
          "30 g (13,6 J)        100 g (45 J)")
    for z in fanggitter_optionen(alt_b["q_ms"]):
        cfg = dict(B_cfg)
        cfg["fang_ort"] = "messstrecke"
        cfg["fang_f_geo"] = z["f"]
        b = betriebspunkt(cfg, N_NOM, pts)
        dp = [pa for n_, pa in b["items"] if "Fanggitter" in n_][0]
        re_max = b["v_ms"] * 0.040 / NU
        f30, f100 = z["faelle"]
        print(f"    Ø{z['draht']:.1f}/{z['masche']:.0f} mm  {z['f']:.3f}  "
              f"{z['zeta']:.3f}  {dp:4.0f} Pa  {b['v_ms']:5.2f}  {re_max:7.0f}  "
              f"n={f30['n_draehte']} d={f30['delta_mm']:4.1f} e={f30['dehnung_pct']:4.1f} %  "
              f"n={f100['n_draehte']} d={f100['delta_mm']:4.1f} e={f100['dehnung_pct']:4.1f} %")
        out["fanggitter"]["optionen"].append(dict(
            draht_mm=z["draht"], masche_mm=z["masche"], f_offen=z["f"],
            zeta=z["zeta"], dp_pa=dp, v_ms=b["v_ms"], re_max=re_max,
            dehnung_30g_pct=f30["dehnung_pct"], dehnung_100g_pct=f100["dehnung_pct"],
            raum_100g_mm=f100["delta_mm"]))
    print("  Bewertung: Die Dehnung muss unter der Bruchdehnung des Drahtes")
    print("  bleiben. Geglueht (1.4301, A > 30 %) halten alle Optionen den")
    print("  100-g-Fall; hartgezogener Draht (A = 2 bis 3 %) haelt keine.")
    print("  Gewaehlt: Ø1,2 / Masche 22 (Kaufteil des Konzepts), weil nur")
    print("  damit Re = 7,5e4 noch erreichbar bleibt. Bedingung: geglueht.")

    print("\n--- 7b. Versuchskammer: Versperrung ---------------------------------")
    cfg = dict(B_cfg)
    cfg["fang_ort"] = "messstrecke"
    cfg["fang_f_geo"] = gitter_f_offen(FANG_MASCHE, FANG_DRAHT)
    out["versperrung"] = []
    print("    B      A_Objekt   v_Kanal  v_am_Objekt  q       Bedarf   E_kin(100 g)")
    for vers in (0.0, 0.05, 0.10, 0.20):
        b = betriebspunkt(cfg, N_NOM, pts, traverse=False, versperrung=vers)
        v_lokal = b["v_ms"] / (1.0 - vers)
        ekin = 0.5 * 0.100 * v_lokal ** 2
        print(f"    {100*vers:4.0f} % {10000*vers:7.0f} mm2 {b['v_ms']:7.2f} "
              f"{v_lokal:10.2f} {b['q_ms']:8.0f} {b['total']:7.0f} {ekin:10.1f} J")
        out["versperrung"].append(dict(b=vers, a_mm2=10000 * vers, v_kanal=b["v_ms"],
                                       v_objekt=v_lokal, q_pa=b["q_ms"],
                                       bedarf_pa=b["total"], ekin_j=ekin))
    print("  Die Geschwindigkeit am Objekt steigt mit 1/(1-B), der Volumenstrom")
    print("  sinkt leicht: bei 10 % Versperrung verliert der Kanal 2,2 % Tempo,")
    print("  das Objekt sieht aber 8,6 % mehr (31,3 statt 28,8 m/s). Bei 20 %")
    print("  sind es 34,1 m/s und 58 J Aufprallenergie bei 100 g, also mehr,")
    print("  als das Gitter nachgewiesen hat. Deshalb Grenze 10 % in den")
    print("  Anforderungen (Stirnflaeche 1000 mm2) und Objektmasse 100 g.")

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
    for sp in (0.25, 0.60):
        e = endspalt(spalt_mm=sp, q_ms=q_ref)
        print(f"  Spalt {sp:.2f} mm um die Endscheibe r=40 mm: "
              f"Flaeche {e['a_mm2']:.0f} mm^2, "
              f"Leckstrom {e['q_leck']*1000:.2f} l/s = {100*e['anteil']:.2f} % von Q, "
              f"v={e['v']:.0f} m/s")
    kg = kalibriergewichte(5.0, 0.15, 0.030)
    print(f"  Kalibriergewichte: Auftrieb bis {kg['auftrieb_g']:.0f} g, "
          f"Widerstand bis {kg['widerstand_g']:.0f} g, "
          f"Moment bis {kg['moment_g']:.0f} g am Arm {kg['arm_mm']:.0f} mm")
    out["endspalt"] = e
    out["kalibriergewichte"] = kg


    print("\n--- 14. Nachtrag A1: Wellendurchfuehrung und Waagengehaeuse --------")
    dp_u = abs(p_stat)
    print(f"  Treibender Druck Umgebung -> Messstrecke: {dp_u:.0f} Pa")
    out["durchfuehrung"] = {}
    faelle = [
        ("ohne Gehaeuse, glatte Buchse 10 mm", dict(l_mm=10.0, n_kammern=0,
                                                    a_leck_mm2=None)),
        ("ohne Gehaeuse, Labyrinth 40 mm, 4 Kammern",
         dict(l_mm=40.0, n_kammern=4, a_leck_mm2=None)),
        ("Gehaeuse, Leck wie Ø5 (A=20 mm2), glatte Buchse",
         dict(l_mm=10.0, n_kammern=0, a_leck_mm2=20.0)),
        ("Gehaeuse, Leck wie Ø1,6 (A=2 mm2), glatte Buchse",
         dict(l_mm=10.0, n_kammern=0, a_leck_mm2=2.0)),
        ("Gehaeuse, Leck wie Ø0,7 (A=0,4 mm2), glatte Buchse",
         dict(l_mm=10.0, n_kammern=0, a_leck_mm2=0.4)),
        ("Gehaeuse Ø1,6 + Labyrinth 40 mm, 4 Kammern",
         dict(l_mm=40.0, n_kammern=4, a_leck_mm2=2.0)),
        ("Gehaeuse Ø1,6 + Labyrinth + Entlastungsschlauch Ø8/300",
         dict(l_mm=40.0, n_kammern=4, a_leck_mm2=2.0,
              schlauch=dict(d_mm=8.0, l_mm=300.0))),
    ]
    for name, kw in faelle:
        d = deckendurchfuehrung(dp_u, spalt_mm=0.5, **kw)
        print(f"    {name:<52s} Spalt: {d['q_ring_ls']:6.3f} l/s "
              f"({100*d['anteil_Q']:5.3f} % von Q), v={d['v_spalt']:5.1f} m/s, "
              f"Gehaeusedruck {d['p_geh_rel']:7.1f} Pa gegen die Messstrecke")
        out["durchfuehrung"][name] = d
    d = deckendurchfuehrung(14.0, spalt_mm=0.5, l_mm=40.0, n_kammern=4)
    print(f"  Mit Entlastung zum Diffusoreintritt bleiben 14 Pa Restdruck "
          f"(Wandreibung Modell -> Diffusor): {d['q_ring_ls']:.3f} l/s "
          f"({100*d['anteil_Q']:.3f} % von Q) stroemen dann AUS der "
          f"Messstrecke ins Gehaeuse, v={d['v_spalt']:.1f} m/s")
    out["durchfuehrung_entlastet"] = d
    for q_ls in (0.05, 0.30):
        sch = schlauch_dp(q_ls * 1e-3, 8.0, 300.0)
        rin = ringspalt_dp(q_ls * 1e-3, 8.0, 0.5, 40.0, 5.5)
        print(f"  Aufteilung bei {q_ls:.2f} l/s Gehaeuseleck: "
              f"Schlauch Ø8/300 mm braucht {sch['dp']:.1f} Pa, "
              f"Ringspalt braucht {rin['dp']:.0f} Pa "
              f"-> der Schlauch nimmt den Strom")
    e = endspalt(spalt_mm=0.60, q_ms=q_ref)
    print(f"  Zum Vergleich der Umlaufleckstrom am Scheibenrand (0,60 mm): "
          f"{e['q_leck']*1000:.2f} l/s ({100*e['anteil']:.2f} % von Q), "
          f"v={e['v']:.0f} m/s")
    out["endspalt_060"] = e
    print(f"  Gehaeuse unter {dp_u:.0f} Pa Unterdruck:")
    a_deckel = 0.300 * 0.250
    print(f"    Kraft auf den Deckel 300 x 250 mm: {dp_u*a_deckel:.1f} N")
    for t in (4.0, 6.0):
        f_e = platte_durchbiegung(dp_u, 250.0, t)
        f_g = platte_durchbiegung(dp_u, 250.0, t, eingespannt=False)
        print(f"    PETG {t:.0f} mm, Spannweite 250 mm: {f_e:.2f} mm "
              f"(eingespannt) bis {f_g:.2f} mm (gelenkig gelagert)")
        out.setdefault("gehaeuse_platte", {})[f"petg{t:.0f}"] = (f_e, f_g)
    f_pmma = platte_durchbiegung(dp_u, 150.0, 3.0, e_mpa=3300.0, nu=0.37,
                                 eingespannt=False)
    print(f"    PMMA-Fenster 3 mm, 150 x 150 mm: {f_pmma:.2f} mm")
    out["gehaeuse_fenster_mm"] = f_pmma
    k_sleeve = 0.7 * (math.pi * 20.0 * 0.3) / 30.0
    print(f"    Silikonmanschette 0,3 x 30 mm um einen Ø20-Portalfuss: "
          f"Steifigkeit {k_sleeve:.2f} N/mm, Zugkraft aus dem Unterdruck "
          f"auf den Ringspalt Ø20/Ø30: "
          f"{dp_u * math.pi/4*(0.030**2-0.020**2):.2f} N")
    out["manschette"] = dict(k=k_sleeve)

    print("\n--- 15. Nachtrag A2: Wege der Waage gegen den Spalt ---------------")
    w = wege(q_ref, 0.040)
    for name, d in w.items():
        print(f"  {name:<14s} L={d['L']:.2f} N -> {d['weg_lift_mm']:.3f} mm, "
              f"D={d['D']:.3f} N -> {d['weg_drag_mm']:.3f} mm, "
              f"Vektor {d['weg_mm']:.3f} mm")
    out["wege"] = w
    sb = spaltbudget()
    print("  Spaltbudget am Scheibenrand:")
    for name, val in sb["posten"]:
        print(f"    {name:<44s} {val:.3f} mm")
    print(f"    noetiger Spalt (Summe ohne Doppelzaehlung)   {sb['noetig_mm']:.2f} mm "
          f"-> Festlegung 0,60 mm")
    print(f"  Anschlaege: Auftriebsachse 0,25 mm = "
          f"{anschlag_kraft(0.25, 20.0):.1f} N (Zellen 2 x 4,9 N), "
          f"Widerstandsachse 0,30 mm = {anschlag_kraft(0.30, 3.1):.2f} N "
          f"(Zelle 0,98 N)")
    out["spaltbudget"] = sb

    print("\n--- 16. Nachtrag A3: Messbereich des Nachlaufsensors ---------------")
    dp_verlust = KANAL_VARIANTEN["B"]["duese"] * q_ref
    ns = nachlauf_sensor(q_ref, dp_verlust)
    print(f"  Totaldruckverlust Kammer -> Messstrecke (= Nullwert der "
          f"Variante D): {dp_verlust:.0f} Pa")
    for f in ns["faelle"]:
        print(f"    cd={f['cd']:.3f}: max. Defizit {f['d_max']:.0f} Pa, "
              f"Variante D misst bis {f['d_mess_max']:.0f} Pa "
              f"(+-500 Pa: {'ok' if f['d_mess_max'] < 500 else 'zu klein'}), "
              f"Variante R misst bis {f['r_max']:.0f} Pa "
              f"(+-500 Pa: {'ok' if f['r_max'] < 500 else 'zu klein'})")
    print(f"  Fehlerempfindlichkeit bei eta=0,70: d(cd)/cd = "
          f"{ns['sens']:.2f} je Einheit d(eta)")
    print(f"    Variante R (+-1000 Pa, Verhaeltnis): d(eta)={ns['d_eta_r']:.4f} "
          f"-> cd auf {100*ns['rel_cd_r']:.2f} % (Sensorkette)")
    print(f"    Variante D (+-500 Pa, Defizit):     d(eta)={ns['d_eta_d']:.4f} "
          f"-> cd auf {100*ns['rel_cd_d']:.2f} % (Sensorkette)")
    print(f"    dazu in beiden Faellen 2 % Verfahrensanteil (Abschneiden des "
          f"Nachlaufs, Statikannahme) -> gesamt "
          f"{100*math.hypot(ns['rel_cd_d'], 0.02):.1f} %")
    out["nachlauf_sensor"] = ns

    print("\n--- 17. Nachtrag A4: Massstabsversuch ------------------------------")
    ms = massstab_varianten(6.0e4)
    print("  Variante 1 (gleiches Modell, Seitenwaende eingezogen):")
    for d in ms["liner"]:
        print(f"    h={d['h_mm']:.0f} mm: c/h={40/d['h_mm']:.3f}, v={d['v']:.1f} m/s, "
              f"Q={d['q_vol']:.3f} m^3/s, sigma={d['sigma']:.4f}, "
              f"d_cl={d['dcl_pct']:.1f} %, d_cd={d['dcd_pct']:.1f} %, "
              f"dalpha={d['d_alpha']:.2f} Grad")
    d1, d2 = ms["liner"]
    print(f"    Unterschied der Auftriebskorrektur: "
          f"{abs(d2['dcl_pct']-d1['dcl_pct']):.1f} Prozentpunkte "
          f"gegen 1,0 % Wiederholbarkeit")
    print("  Variante 2 (zwei Profiltiefen, gleiche Reynoldszahl):")
    for d in ms["tiefen"]:
        print(f"    c={d['c_mm']:.0f} mm: v={d['v']:.1f} m/s, "
              f"d_cl={d['dcl_pct']:.1f} %, Hinterkante dcd={d['dcd_hk']:.4f} "
              f"({100*d['dcd_hk']/0.020:.0f} % von cd=0,02), "
              f"Rauheit k/c={d['rauheit']:.4f}")
    t1, t2 = ms["tiefen"]
    print(f"    Unterschied der Auftriebskorrektur: "
          f"{abs(t2['dcl_pct']-t1['dcl_pct']):.1f} Prozentpunkte; "
          f"Stoergroesse Hinterkante {100*abs(t2['dcd_hk']-t1['dcd_hk'])/0.020:.0f} % "
          f"von cd")
    out["massstab"] = ms

    print("\n--- 18. Austrittsdiffusor: Rueckgewinnungsgrad und Winkel ----------")
    out["austritt"] = {}
    for tt in (16.0, 12.0):
        for eta in (1.0, 0.7, 0.4, 0.0):
            cfg = dict(KANAL_VARIANTEN["B"])
            cfg["austritt_two_theta"] = tt
            b = betriebspunkt(cfg, N_NOM, pts, austritt_eta=eta)
            l = (0.220 - D_DUCT) / (2.0 * math.tan(math.radians(tt / 2.0))) * 1000
            print(f"  2theta={tt:4.0f} Grad (L={l:3.0f} mm), eta_rueck={eta:.1f}: "
                  f"v={b['v_ms']:.1f} m/s, Anlage {b['total']:.0f} Pa")
            out["austritt"][f"tt{tt:.0f}_eta{eta:.1f}"] = dict(
                v=b["v_ms"], dp=b["total"], l_mm=l)
    bA = betriebspunkt(KANAL_VARIANTEN["A"], N_NOM, pts)
    print(f"  ohne Austrittsdiffusor: v={bA['v_ms']:.1f} m/s")

    print("\n--- 19. Reynoldszahl-Obergrenze im Abriss --------------------------")
    for key in ("A", "B"):
        cfg = KANAL_VARIANTEN[key]
        for cd in (0.020, 0.100, 0.300):
            b = betriebspunkt(cfg, N_NOM, pts, cd_modell=cd, c_modell=0.040)
            print(f"  Variante {key}, cd={cd:.3f}: v={b['v_ms']:.1f} m/s, "
                  f"Re(c=40) = {b['v_ms']*0.040/NU:.0f}")
            out.setdefault("re_grenze", {})[f"{key}_cd{cd:.3f}"] = dict(
                v=b["v_ms"], re=b["v_ms"] * 0.040 / NU)

    outdir = ROOT / "messeinrichtung" / "out"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "konzept.json").write_text(json.dumps(out, indent=1, default=str))
    print(f"\nGeschrieben: {outdir/'konzept.json'}")


if __name__ == "__main__":
    main()

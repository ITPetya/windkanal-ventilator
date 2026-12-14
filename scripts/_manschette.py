"""Manschette Austrittsdiffusor (Rev. 10): Zuschnitt als Kegelmantel-Abwicklung.

Die Manschette sitzt auf zwei Durchmessern: Stutzen des Anschlussrings 34 (aussen r_st_o) und Muffe des
Austrittsdiffusors 35 (aussen r_mu_o). Ein gerader Streifen, auf den Muffenumfang zugeschnitten, wirft am
Stutzen den Umfangsunterschied als Falten unter dem Kabelbinder. Rev. 10: Zuschnitt als Kreisbogenring
(Abwicklung eines Kegelstumpfs), so dass der Umfang in der Mitte beider Kabelbinderzonen genau passt.

Abwicklung: Mittelflaeche der Haut (Radius + t/2) an der Stutzen-Binderzone a, an der Muffen-Binderzone b,
Abstand der beiden Binderzonen entlang des Streifens l. Kegel: Oeffnungswinkel der Abwicklung
theta = 2 pi (b - a) / l, Radius an der Stutzenzone R_a = a l / (b - a), an der Muffenzone R_b = b l / (b - a).
Der Ring wird in n_strips gleiche Teile geteilt, jedes mit overlap Ueberlappung (Bogen am Innenrand).
"""
import math

from params import parameters as P


def zuschnitt():
    L, AR, AD, MS = P.AUSTRITT, P.ANSCHLUSSRING, P.AUSTRITTSDIFFUSOR, P.MANSCHETTE
    t = P.COUPLING["skin_t"]
    # Schlaufe (wie schwingung.manschette): Sehne zwischen den Wuelsten, Bogen = Sehne + slack
    r1 = L["r_st_o"] + AR["bead_h"]
    z1 = L["bead2"][0] + AR["bead_h"] + 0.8
    r2 = L["r_mu_o"] + AD["muffe_bead"][0]
    z2 = L["z_muffe"]
    c = math.hypot(z2 - z1, r2 - r1)
    # Streifenbreite (flach): Binderzonen + Schlaufe + Wulste + je 2 mm Rand
    edge = MS["edge"]
    w = (L["tie_mu"][1] - L["tie_st"][0]) + MS["slack"] + 2 * AR["bead_h"] + 2 * edge
    tw_st = L["tie_st"][1] - L["tie_st"][0]
    tw_mu = L["tie_mu"][1] - L["tie_mu"][0]
    e_st = edge + tw_st / 2.0                       # Rand -> Mitte Binderzone Stutzen
    e_mu = edge + tw_mu / 2.0
    l_tc = w - e_st - e_mu
    a = L["r_st_o"] + t / 2.0
    b = L["r_mu_o"] + t / 2.0
    theta = 2 * math.pi * (b - a) / l_tc            # rad, ganzer Ring
    R_a = a * l_tc / (b - a)
    ri = R_a - e_st
    ro = ri + w
    n = MS["n_strips"]
    ov_ang = MS["overlap"] / ri                     # rad, 15 mm am Innenrand (aussen etwas mehr)
    phi = theta / n + ov_ang                        # rad je Teil mit Ueberlappung
    # Pruefung der Abwicklung: Umfang an den Raendern und am Scheitel der Schlaufe gegen den Sitz
    circ = lambda R: theta * R                      # noqa: E731
    r_top = L["r_mu_o"] + AD["muffe_bead"][0] + 3.0 + t / 2.0    # Scheitel (wie _austritt.manschette)
    R_mid = 0.5 * (ri + ro)
    strain_top = 2 * math.pi * r_top / circ(R_mid) - 1.0
    straight_excess = 2 * math.pi * (b - a)        # gerader Streifen (Muffenumfang) am Stutzen zu lang
    kink_st = circ(ri) - 2 * math.pi * a            # Rand Stutzenseite: Umfang ueber dem Sitz (Falte < 0 = gedehnt)
    kink_mu = circ(ro) - 2 * math.pi * b
    return dict(w=w, c=c, s=c + MS["slack"], a=a, b=b, l_tc=l_tc, theta_deg=math.degrees(theta), R_a=R_a,
                R_b=R_a + l_tc, ri=ri, ro=ro, e_st=e_st, e_mu=e_mu, phi_deg=math.degrees(phi),
                ov_deg=math.degrees(ov_ang), chord_i=2 * ri * math.sin(phi / 2), chord_o=2 * ro * math.sin(phi / 2),
                sag=ro - ri * math.cos(phi / 2), strain_top=strain_top, straight_excess=straight_excess,
                edge_st=kink_st, edge_mu=kink_mu, n=n)


def piece_outline(z, steps=180):
    """Umriss eines Teils (x, y) in mm, Mittelpunkt der Kreisboegen bei (0, 0), Symmetrieachse +y."""
    ph = math.radians(z["phi_deg"]) / 2.0
    pts = []
    for i in range(steps + 1):
        f = -ph + 2 * ph * i / steps
        pts.append((z["ro"] * math.sin(f), z["ro"] * math.cos(f)))
    for i in range(steps + 1):
        f = ph - 2 * ph * i / steps
        pts.append((z["ri"] * math.sin(f), z["ri"] * math.cos(f)))
    return pts


def belegung(z=None):
    """Belegung der Silikonplatte 500 x 500: oben die Hautstreifen (quer), unten die beiden Bogenteile,
    gleich orientiert, entlang der Symmetrieachse versetzt (verschachtelt)."""
    z = z or zuschnitt()
    MS = P.MANSCHETTE
    g = MS["kerf"]
    ph = math.radians(z["phi_deg"]) / 2.0
    ri, ro = z["ri"], z["ro"]
    # kleinster Versatz d: Innenrand von Teil 2 bleibt >= Ro + g vom Mittelpunkt von Teil 1 (Ecken massgebend)
    target = ro + g
    d = -ri * math.cos(ph) + math.sqrt((ri * math.cos(ph)) ** 2 - ri ** 2 + target ** 2)
    h_arcs = d + ro - ri * math.cos(ph)
    w_arcs = 2 * ro * math.sin(ph)
    px, py = MS["plate"]
    m = MS["plate_margin"]
    hw, hl = MS["haut_strip"]
    n_haut = int((py - 2 * m - h_arcs - g) // (hw + g))
    return dict(d=d, h_arcs=h_arcs, w_arcs=w_arcs, n_haut=n_haut, plate=(px, py), margin=m,
                ok=w_arcs <= px - 2 * m and hl <= px - 2 * m and n_haut >= MS["haut_strips_min"])

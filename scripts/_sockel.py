"""Aufstellung Rev. 5: Fussplatte unter dem Ventilator und Steuerkasten
daneben. Geometrie aller Teile in Baugruppenkoordinaten (Achse z, y nach
oben, Bedienseite +x). Von den Bauteilskripten 21-23, 25-30, der Baugruppe
und dem Pruefskript genutzt.

Draufsicht (vorn = Kupplungsseite = kleines z), Kasten rechts neben der
Fussplatte:

                 Fussplatte     | Steuerkasten (ein Druckteil, 236 x 238 x 80)
    hinten   +--------------+   +-----------------+------------+--------+
             |  Daempfer    |   | Netzteil-       | 230-V-Haube| GX16   |  Rueckwand:
             |              |   | klemmen 9..4 |B|  C14        | XT60   |  C14, XT60, GX16
             |              |===|  (SELV)      |3..1           | Kanal  |
             |  (Ventilator |   | Netzteil        +------------+        |
             |   darueber)  |   | LRS-350-24      Reserve Stufe 2 Kanal |
             |  Daempfer    |   | (Luefter vorn,  DC/DC      Lochraster |
    vorn     +--------------+   |  Deckelschlitze)           ESP32 USB  |
                Schiene ====    +-----------------+-------------------+

Die Schiene (Parallelogramm 45 Grad) an der Plattenkante greift in die Nut
des Schienenblocks im Kasten; der Kasten wird von hinten aufgeschoben, bis
die Schiene hinten anschlaegt und der Rastarm vor der Vorderwand ueber den
Nocken der Schiene schnappt. Loesen: Rastarm anheben, Kasten nach hinten
abziehen - ohne Werkzeug.
"""
import math
import cadquery as cq
from params import parameters as P

K = P.KASTEN
FP = P.FUSSPLATTE
PSU = P.PSU
IN = P.INLET
HD = P.HOOD
CT = P.CTRL
CN = P.CONN
DU = P.DUCT
M3 = P.FASTENER_M3
FO = P.FOOT

X0, Y0, Z0 = K["x0"], K["y0"], K["z0"]
SU, SV, SW = K["size"]
W = K["wall"]
FL = K["floor"]
VT = K["wall_top"]
SLOT = K["vent_slot_w"]


def X(u):
    return X0 + u


def Y(v):
    return Y0 + v


def Z(w):
    return Z0 + w


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def lbox(u0, u1, v0, v1, w0, w1):
    """Quader in Kasten-Koordinaten."""
    return box(X(u0), X(u1), Y(v0), Y(v1), Z(w0), Z(w1))


def vcyl(x, z, d, y0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))


def lvcyl(u, w, d, v0, h):
    return vcyl(X(u), Z(w), d, Y(v0), h)


def lzcyl(u, v, d, w0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(X(u), Y(v), Z(w0)),
                                                        cq.Vector(0, 0, 1)))


# ---------------------------------------------------------------------------
# Schiene (Fussplatte) und Nut (Kasten)
# ---------------------------------------------------------------------------

def rail_profile(off=0.0):
    """Schienenquerschnitt (x, y) an der Plattenkante, optional um off
    vergroessert (Nut). Unterseite und Oberseite 45 Grad, oben ein flaches
    Stueck fuer Rastarm und Nocken."""
    x0 = FP["x"][1]
    yb = FP["y0"] + FP["rail_bottom"]
    d, h, fl = FP["rail_depth"], FP["rail_h"], FP["rail_flat"]
    yt = yb + h
    if off == 0.0:   # Rev. 5 Nachtrag: nicht unter die Plattenunterseite (1-mm-Grat auf dem Bett)
        start = [(x0 - 2.0, FP["y0"]), (x0 - FP["rail_bottom"], FP["y0"])]
    else:
        start = [(x0 - 2.0, yb - 2.0 - off)]
    pts = start + [(x0, yb - off), (x0 + d + off, yb + d - off),
           (x0 + d + off, yt + (d - fl) + off), (x0 + d - fl, yt + (d - fl) + off),
           (x0, yt + off), (x0 - 2.0, yt + off)]
    return pts


def rail_top_y():
    return FP["y0"] + FP["rail_bottom"] + FP["rail_h"] + FP["rail_depth"] - FP["rail_flat"]


def rail_solid(z0, z1, off=0.0):
    return (cq.Workplane("XY").polyline(rail_profile(off)).close().extrude(z1 - z0)
            .translate((0, 0, z0)))


def latch_geometry():
    """Rastarm im Schienenblock direkt hinter der Vorderwand (durch Schlitze
    freigeschnitten, Wurzel bei w = latch_len), Zahn an der Spitze ueber dem
    flachen Schienenruecken; Nocken auf der Schiene direkt hinter dem Zahn.
    Loesen: Arm an der Spitze (Griffmulde in der Vorderwand) anheben."""
    x0 = FP["x"][1] + FP["rail_depth"] - FP["rail_flat"]
    x1 = FP["x"][1] + FP["rail_depth"]
    yt = rail_top_y()
    bh, bl = FP["bump"]
    arm_y0 = yt + bh + 0.4                       # Unterkante Arm ueber dem Nocken
    tooth_y0 = arm_y0 - K["latch_tooth"]
    z_back = Z0 + 4.0                            # Rueckflaeche des Zahns (rastet am Nocken)
    return dict(x0=x0 - 0.5, x1=x1 + 0.3, arm_y0=arm_y0, tooth_y0=tooth_y0, z_tip=Z0, z_back=z_back,
                z_root=Z0 + K["latch_len"], bump=(z_back + 0.3, z_back + 0.3 + bl), yt=yt,
                arm_top=Y(K["block"][1]) - 2.8)


def bump_solid():
    """Rastnocken auf der Schiene (Rampe nach hinten, senkrechte Flaeche vorn)."""
    L = latch_geometry()
    bh, _ = FP["bump"]
    b0, b1 = L["bump"]
    return (cq.Workplane("YZ").polyline([(L["yt"] - 0.01, b0), (L["yt"] + bh, b0), (L["yt"] + bh, b0 + 1.0),
                                          (L["yt"] - 0.01, b1)]).close()
            .extrude(L["x1"] - L["x0"] - 1.0).translate((L["x0"] + 0.5, 0, 0)))


def latch_cuts(w_end):
    """Nut, Schlitze um den Rastarm und Griffmulde im Schienenblock (an der
    Ventilatorseite, Nut vorn offen, geschlossen bei w_end) und der Zahn."""
    L = latch_geometry()
    cut = rail_solid(Z0 - 1.0, Z(w_end), off=FP["rail_clear"])
    xr = FP["x"][1] + FP["rail_depth"] + FP["rail_clear"]
    cut = cut.union(box(X0 - 1, xr + 0.7, L["arm_top"], L["arm_top"] + 1.6, Z0 - 1, L["z_root"]))
    # Rev. 13: Decke ueber dem Schlitz 45 Grad nach aussen steigend (vorher 7,7 mm waagerecht frei ueber dem
    # Arm: beim Druck haengt sie durch und kann den 1,6-mm-Schlitz zudruecken)
    yc, dx = L["arm_top"] + 1.6, (xr + 0.7) - (X0 - 1)
    cut = cut.union(cq.Workplane("XY").polyline([(X0 - 1, yc - 0.01), (xr + 0.7, yc - 0.01), (X0 - 1, yc + dx)])
                    .close().extrude(L["z_root"] - (Z0 - 1)).translate((0, 0, Z0 - 1)))
    cut = cut.union(box(xr, xr + 0.7, L["yt"], L["arm_top"] + 0.1, Z0 - 1, L["z_root"]))
    cut = cut.union(box(L["x0"], xr, L["yt"], L["arm_y0"], Z0 - 1, L["bump"][1] + 1.5))
    # Griffmulde ueber der Armspitze (Arm mit dem Fingernagel anheben)
    yg = L["arm_top"] + 1.6       # Rev. 13: Mulde mit 45-Grad-Decke statt waagerecht
    cut = cut.union(cq.Workplane("XY").polyline([(X0 - 1, yg - 0.01), (X0 + 9.0, yg - 0.01), (X0 + 9.0, yg + 0.5),
                                                 (X0 - 1, yg + 10.5)]).close().extrude(7.0).translate((0, 0, Z0 - 1)))
    tooth = (cq.Workplane("YZ").polyline([(L["arm_y0"] + 0.01, Z0), (L["tooth_y0"] + 0.6, Z0),
                                           (L["tooth_y0"], Z0 + 1.2), (L["tooth_y0"], L["z_back"]),
                                           (L["arm_y0"] + 0.01, L["z_back"])]).close()
             .extrude(L["x1"] - L["x0"] - 0.6).translate((L["x0"] + 0.3, 0, 0)))
    return cut, tooth


# ---------------------------------------------------------------------------
# Rev. 6: Not-Aus-Platte (33) an der Bedienseite. Verbindung = Nutblock +
# Schiene der Ventilatorseite, gespiegelt an der Kastenmitte in x und z:
# Nutblock hinten an der Aussenwand (Nut hinten offen), Rastarm hinten
# (Griffmulde in der Rueckwand), Schiene an der Plattenkante.
# ---------------------------------------------------------------------------

NP = P.NOTAUS_PLATTE
NA = P.NOTAUS


def mirror_bedienseite(wp):
    """Spiegelt einen Koerper der Ventilatorseite (vorn) auf die Bedienseite (hinten)."""
    return (wp.mirror("YZ", (X0 + SU / 2.0, 0, 0)).mirror("XY", (0, 0, Z0 + SW / 2.0)))


def notaus_nutblock():
    """(Block, Schnitte, Zahn) fuer den Kasten, schon an der Bedienseite."""
    bu, bv = K["block"]
    lb = NP["block_len"]
    blk = lbox(0, bu, 0, bv, 0, lb)
    cut, tooth = latch_cuts(lb - NP["groove_end"])
    return mirror_bedienseite(blk), mirror_bedienseite(cut), mirror_bedienseite(tooth)


def notaus_schiene():
    """Schiene mit Rastnocken an der Plattenkante (Bedienseite)."""
    z_end = Z(NP["block_len"] - NP["groove_end"] - 0.5)
    rail = rail_solid(Z0 - NP["rear_over"], z_end).union(bump_solid())
    return mirror_bedienseite(rail)


def notaus_lage():
    """Lage der Not-Aus-Platte und des Not-Aus (Baugruppenkoordinaten)."""
    xp0 = X0 + SU + NP["gap"]
    na_x0 = xp0 + NP["beam_w"] + NP["rim_t"] + NP["clear"]
    na_x1 = na_x0 + NA["size"][1]
    xp1 = na_x1 + NP["clear"] + NP["rim_t"]
    zp1 = Z0 + SW + NP["rear_over"]
    na_z1 = zp1 - NP["end_len"] - NP["rim_t"] - NP["clear"]
    na_z0 = na_z1 - NA["size"][0]
    zp0 = na_z0 - NP["clear"] - NP["rim_t"] - NP["end_len"]
    y0 = FP["y0"]
    yt = y0 + NP["t"]
    xc, zc = (na_x0 + na_x1) / 2.0, (na_z0 + na_z1) / 2.0
    e = NP["feet_inset"]
    feet = [(xp0 + e, zp0 + e), (xp1 - e, zp0 + e), (xp0 + e, zp1 - e), (xp1 - e, zp1 - e)]
    holes = [(xc, zc - NA["holes"] / 2.0), (xc, zc + NA["holes"] / 2.0)]
    pilz = (xc + NA["pilz_off"][1], yt + NA["height"] + NA["pilz_h"], zc + NA["pilz_off"][0])
    ties = [(xc + dx, z) for z in (zp0 + NP["end_len"] / 2.0, zp1 - NP["end_len"] / 2.0) for dx in (-9.0, 9.0)]
    return dict(x=(xp0, xp1), z=(zp0, zp1), y0=y0, yt=yt, na_x=(na_x0, na_x1), na_z=(na_z0, na_z1),
                xc=xc, zc=zc, feet=feet, holes=holes, pilz=pilz, ties=ties)


def notaus_platte():
    G = notaus_lage()
    (xp0, xp1), (zp0, zp1) = G["x"], G["z"]
    y0, yt = G["y0"], G["yt"]
    (a0, a1), (c0, c1) = G["na_x"], G["na_z"]
    cl, rt, rh = NP["clear"], NP["rim_t"], NP["rim_h"]
    m = box(xp0, xp1, y0, yt, zp0, zp1)
    m = m.union(box(xp0, xp0 + NP["beam_w"], y0, y0 + NP["beam_h"], zp0, zp1))
    m = m.union(notaus_schiene())
    # Rand um den Not-Aus (seitlich fassen, Spiel cl), Stirnseiten mit Kabelaussparung
    rim = box(a0 - cl - rt, a1 + cl + rt, yt - 0.01, yt + rh, c0 - cl - rt, c1 + cl + rt)
    rim = rim.cut(box(a0 - cl, a1 + cl, yt - 1, yt + rh + 1, c0 - cl, c1 + cl))
    g = NP["rim_gap"]
    rim = rim.cut(box(G["xc"] - g / 2, G["xc"] + g / 2, yt, yt + rh + 1, c0 - cl - rt - 1, c1 + cl + rt + 1))
    m = m.union(rim)
    # Senkschrauben M3 von unten: Durchgang + Senkung 90 Grad
    M3 = P.FASTENER_M3
    csk = (NP["csk_d"] - M3["clearance_hole_d"]) / 2.0
    for (x, z) in G["holes"]:
        m = m.cut(vcyl(x, z, M3["clearance_hole_d"], y0 - 1, NP["t"] + 2))
        m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCone(NP["csk_d"] / 2.0 + 0.5, M3["clearance_hole_d"] / 2.0,
                                                            csk + 0.5, cq.Vector(x, y0 - 0.5, z), cq.Vector(0, 1, 0))))
    # Kabelbinder-Bruecken an beiden Stirnseiten (Zugentlastung Zuleitung / Kaltgeraetekabel)
    for (x, z) in G["ties"]:
        br = box(x - 1.5, x + 1.5, yt - 0.5, yt + 7.0, z - 6.0, z + 6.0)
        br = br.cut(box(x - 2.0, x + 2.0, yt - 1.0, yt + 4.5, z - 3.0, z + 3.0))
        m = m.union(br)
    for (x, z) in G["feet"]:
        m = _foot_socket(m, x, z, y0, NP["t"])
    return m


def notaus_koerper():
    """Not-Aus-Zwischenstecker vereinfacht (Gehaeuse + Pilz), Kaufteil."""
    G = notaus_lage()
    (a0, a1), (c0, c1) = G["na_x"], G["na_z"]
    m = box(a0, a1, G["yt"], G["yt"] + NA["height"], c0, c1).edges("|Y").fillet(4.0)
    px, py, pz = G["pilz"]
    m = m.union(vcyl(px, pz, 22.0, G["yt"] + NA["height"] - 0.01, NA["pilz_h"] - 12.0))
    m = m.union(vcyl(px, pz, NA["pilz_d"], py - 12.0, 12.0))
    return m


# ---------------------------------------------------------------------------
# Fussplatte
# ---------------------------------------------------------------------------

def damper_points():
    zc, d = P.STAND["damper_z_center"], P.STAND["damper_span_half"]
    return [(sx * P.STAND["damper_x"], zc + sz * d) for sz in (-1, 1) for sx in (-1, 1)]


def _foot_socket(m, x, z, y_bottom, t_avail):
    """Bohrung fuer den Fusszapfen mit Hinterschnitten (Rastung)."""
    m = m.cut(vcyl(x, z, FO["peg_d"] + 0.2, y_bottom - 1, FO["peg_l"] + 1.5))
    for k in range(2):
        m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCone(
            FO["peg_d"] / 2 + 0.4, FO["peg_d"] / 2 - 0.15, 1.7,
            cq.Vector(x, y_bottom + 1.2 + 2.2 * k, z), cq.Vector(0, 1, 0))))
    return m


def fussplatte():
    x0, x1 = FP["x"]
    za, zb = FP["z"]
    y0, y1 = FP["y0"], FP["y1"]
    m = box(x0, x1, y0, y1, za, zb)
    m = m.union(box(x1 - FP["beam_w"], x1, y0, y0 + FP["beam_h"], za, zb))
    m = m.union(rail_solid(*FP["rail_z"]))
    m = m.union(bump_solid())
    # Daempfer: je 1 Einsatz M3 von oben
    for (x, z) in damper_points():
        m = m.cut(vcyl(x, z, M3["insert_hole_d"], y1 - M3["insert_blind_depth"], M3["insert_blind_depth"] + 1))
    # Erleichterung: Mittelfenster zwischen den Daempfern (Kanten gerundet)
    m = m.cut(box(-30.0, 30.0, y0 - 1, y1 + 1, 60.0, 195.0).edges("|Y").fillet(10.0))
    for (x, z) in FP["feet"]:
        m = _foot_socket(m, x, z, y0, FP["t"])
    return m


# ---------------------------------------------------------------------------
# Steuerkasten - Lagen der Einbauten (Kasten-lokal u, v, w)
# ---------------------------------------------------------------------------

def psu_box():
    return (X(PSU["u0"]), X(PSU["u1"]), Y(PSU["v0"]), Y(PSU["v0"] + PSU["size"][2]),
            Z(PSU["w0"]), Z(PSU["w1"]))


def psu_holes_uw():
    """Gewinde M4 im Netzteilboden (u, w): a ab Klemmenende, b ab Pin-1-Kante."""
    return [(PSU["u1"] - b, PSU["w1"] - a) for (a, b) in PSU["holes_bottom"]]


def psu_fan_uw():
    a, b = PSU["fan_center"]
    return (PSU["u1"] - b, PSU["w1"] - a)


def inlet_cut_uv():
    cw, ch = IN["cutout"]
    if IN["vertical"]:
        cw, ch = ch, cw
    t = IN["cutout_tol"]
    return (IN["u"] - (cw + t) / 2, IN["u"] + (cw + t) / 2, IN["v"] - (ch + t) / 2, IN["v"] + (ch + t) / 2)


def inlet_body():
    """Einbaustecker hinter der Rueckwand (Huellquader) und freier Raum davor."""
    u0, u1, v0, v1 = inlet_cut_uv()
    wp = SW - IN["panel_t"]
    body = (X(u0 + 0.1), X(u1 - 0.1), Y(v0 + 0.1), Y(v1 - 0.1), Z(wp - IN["depth"]), Z(wp))
    free = (X(u0), X(u1), Y(v0), Y(v1), Z(wp - IN["depth"] - IN["free_behind"]), Z(wp - IN["depth"]))
    return body, free


def lid_blocks():
    """Einsatzbloecke 8 x 8 x 14 oben an den Waenden (u, w). Kein Block steht
    ueber Netzteil, Lochraster oder Bodenkanal: diese Teile werden senkrecht
    eingesetzt und herausgehoben (Vorderwand bei u 140 / 176 zwischen
    Netzteil, DC/DC und Lochraster; Aussenwand vor dem Bodenkanal)."""
    a, b = W + 4.0, SU - W - 4.0
    c, d = W + 4.0, SW - W - 4.0
    w_out = DU["segments"][0][2] - DU["w"] / 2.0 - 4.0 - 6.0
    return [(a, c), (176.0, c), (a, d), (b, d), (140.0, c), (a, SW / 2.0), (b, w_out)]


def perf_box():
    """ESP32-Platine 40 x 60 (Rev. 10, zugleich Lochraster): u x w, USB-Seite vorn."""
    pu, pw = CT["perf"]
    u1 = CT["perf_u1"]
    w0 = W + CT["usb_set_back"] + CT["usb_overhang"]
    v0 = FL + CT["standoff_h"]
    return (X(u1 - pu), X(u1), Y(v0), Y(v0 + 1.6), Z(w0), Z(w0 + pw))


def perf_holes_uw():
    x0, x1, _, _, z0, z1 = perf_box()
    hu, hw = CT["perf_holes"]
    xc, zc = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    return [(xc + su * hu / 2 - X0, zc + sw * hw / 2 - Z0) for su in (-1, 1) for sw in (-1, 1)]


def esp_u():
    """Modulmitte in u: mittig auf der Platine zwischen den Loechern (ANNAHME)."""
    return CT["perf_u1"] - CT["perf"][0] / 2.0


def esp_box():
    L, Wd = CT["esp_board"]
    y0 = perf_box()[3] + CT["esp_gap"]
    w0 = W + CT["usb_set_back"]
    return (X(esp_u() - Wd / 2), X(esp_u() + Wd / 2), y0, y0 + 1.6 + 3.2, Z(w0), Z(w0 + L))


def dcdc_box():
    """Freiraum DC/DC (mit Auslegern 56 x 24, Hoehe ab Boden inkl. Augen)."""
    lu, lw, h = CT["dcdc"]
    u, w = CT["dcdc_uw"]
    return (X(u - lu / 2), X(u + lu / 2), Y(FL + CT["dcdc_boss_h"]), Y(FL + h), Z(w - lw / 2), Z(w + lw / 2))


def dcdc_holes_uw():
    u, w = CT["dcdc_uw"]
    return [(u - CT["dcdc_holes"] / 2.0, w), (u + CT["dcdc_holes"] / 2.0, w)]


def esp_plug_box():
    """Wannenstecker 2 x 7 gewinkelt an der inneren Laengskante der ESP32-Platine + Pfostenbuchse (-u)."""
    x0, _, _, y1, _, _ = perf_box()
    ou, lw, h = CT["plug_size"]
    u_edge = x0 - X0
    w = CT["plug_w"]
    return (X(u_edge - ou - CT["plug_idc"]), X(u_edge + 4.0), y1, y1 + h, Z(w - lw / 2), Z(w + lw / 2))


def duct_place(seg):
    """Lage eines Kanalabschnitts: (Achse, fest, von, v) -> Funktion fuer Teil 25/26."""
    ax, fix, a0, v0 = seg
    return ax, fix, a0, v0


def duct_holes_uw(ax, fix, a0):
    """Schraubenlagen eines Kanalabschnitts (Teil 25: 20 / L-20 entlang, -5 quer)."""
    out = []
    for d in (20.0, DU["len"] - 20.0):
        out.append((a0 + d, fix - 5.0) if ax == "u" else (fix + 5.0, a0 + d))
    return out


def tie_bridges():
    """Kabelbinder-Bruecken im Boden (u, w, Laufrichtung)."""
    return [(160.0, 196.0, "u"),        # 230 V: L/N/PE hinter dem Einbaustecker (in der Haube)
            (157.0, 42.0, "u"),         # DC/DC-Ausgang
            (200.0, 88.0, "w")]         # Signal / 5 V zur Lochrasterplatine


def hood_tabs_uw():
    return [(150.0, HD["w_front"] - 5.0), (176.0, HD["w_front"] - 5.0)]


# ---------------------------------------------------------------------------
# Steuerkasten - Koerper
# ---------------------------------------------------------------------------

def _slots_floor(us, w0, w1, v_top=None):
    m = None
    for u in us:
        s = lbox(u - SLOT / 2, u + SLOT / 2, -1, FL + 1, w0, w1).edges("|Y").fillet(SLOT / 2 - 0.01)
        m = s if m is None else m.union(s)
    return m


def _slots_rear(us, v0, v1):
    m = None
    for u in us:
        s = lbox(u - SLOT / 2, u + SLOT / 2, v0, v1, SW - W - 1, SW + 1).edges("|Z").fillet(SLOT / 2 - 0.01)
        m = s if m is None else m.union(s)
    return m


def _free(xs, keep_out, margin):
    return [x for x in xs if all(abs(x - k) > margin + SLOT / 2 for k in keep_out)]


def _poly_loft(p0, p1):
    """Gerader Koerper zwischen zwei gleich langen Polygonen (globale Punkte)."""
    w0 = cq.Wire.makePolygon([cq.Vector(*p) for p in p0], close=True)
    w1 = cq.Wire.makePolygon([cq.Vector(*p) for p in p1], close=True)
    return cq.Workplane("XY").add(cq.Solid.makeLoft([w0, w1], True))


def lprism_vw(poly_vw, u0, u1):
    """Prisma in Kasten-Koordinaten: Profil (v, w), extrudiert von u0 bis u1."""
    return _poly_loft([(X(u0), Y(v), Z(w)) for (v, w) in poly_vw], [(X(u1), Y(v), Z(w)) for (v, w) in poly_vw])


def lprism_uv(poly_uv, w0, w1):
    """Prisma in Kasten-Koordinaten: Profil (u, v), extrudiert von w0 bis w1."""
    return _poly_loft([(X(u), Y(v), Z(w0)) for (u, v) in poly_uv], [(X(u), Y(v), Z(w1)) for (u, v) in poly_uv])


def lid_block_support(u, w, v_bot, a=4.0):
    """Rev. 13: 45-Grad-Schraege unter einem Deckelblock (2a x 2a) zur naechsten Wand, damit die
    Blockunterseite beim Druck (Boden unten) nicht frei ueberhaengt."""
    d = 2 * a
    if u - a <= W + 0.05:          # Wand bei u = W
        return lprism_uv([(u - a, v_bot), (u + a, v_bot), (u - a, v_bot - d)], w - a, w + a)
    if u + a >= SU - W - 0.05:     # Wand bei u = SU - W
        return lprism_uv([(u - a, v_bot), (u + a, v_bot), (u + a, v_bot - d)], w - a, w + a)
    if w - a <= W + 0.05:          # Wand bei w = W
        return lprism_vw([(v_bot, w - a), (v_bot, w + a), (v_bot - d, w - a)], u - a, u + a)
    if w + a >= SW - W - 0.05:     # Wand bei w = SW - W
        return lprism_vw([(v_bot, w - a), (v_bot, w + a), (v_bot - d, w + a)], u - a, u + a)
    raise AssertionError(f"Deckelblock ({u}, {w}) liegt an keiner Wand")


def kasten(variante="netz"):
    """Steuerkasten. variante="netz": Teil 22 (Budget, LRS-350-24, C14, Haube 28).
    variante="24v": Teil 40 (Plug and Play, Rev. 9): ohne Netzteil-Augen, ohne C14 und ohne
    Haubenaugen; an der Stelle des C14 der Einbau-Stecker fuer das Tischnetzteil
    (P.PLUGPLAY), zusaetzliche Kabelbinder-Bruecke fuer Zuleitung und Sicherungshalter F3.
    Aussenmasse, Schiene, Rastarm, Not-Aus-Nutblock, Deckelbloecke, Steuerraum, XT60, GX16
    und Lueftungsschlitze sind gleich: Deckel 23 und Not-Aus-Platte 33 passen unveraendert."""
    netz = variante == "netz"
    assert variante in ("netz", "24v")
    m = lbox(0, SU, 0, VT, 0, SW)
    m = m.cut(lbox(W, SU - W, FL, VT + 1, W, SW - W))
    # Schienenblock an der Ventilatorseite, Nut fuer die Schiene (vorn offen, hinten Anschlag)
    bu, bv = K["block"]
    m = m.union(lbox(0, bu, 0, bv, 0, SW))
    # Rastarm im Block: oben Schlitz 1,6 mm, seitlich Schlitz 0,7 mm, vorne
    # ueber dem Nocken freigeraeumt, Zahn mit Einlaufschraege vorn, Griffmulde
    w_stop = FP["rail_z"][1] - Z0 + 0.5
    cut, tooth = latch_cuts(w_stop)
    m = m.cut(cut).union(tooth)
    # Rev. 6: Nutblock fuer die Not-Aus-Platte hinten an der Bedienseite (gespiegelt)
    blk, cut, tooth = notaus_nutblock()
    m = m.union(blk).cut(cut).union(tooth)
    # Deckel-Einsatzbloecke
    for (u, w) in lid_blocks():
        m = m.union(lbox(u - 4, u + 4, VT - 14.0, VT, w - 4, w + 4))
        m = m.union(lid_block_support(u, w, VT - 14.0))          # Rev. 13: 45 Grad statt Ueberhang
        m = m.cut(lvcyl(u, w, M3["insert_hole_d"], VT - M3["insert_blind_depth"], 7))
    # Fussaufnahmen (Zapfen von unten)
    for (u, w) in K["feet_uw"]:
        m = m.union(lvcyl(u, w, 16.0, FL - 0.5, FO["peg_l"] - FL + 1.0))
        m = _foot_socket(m, X(u), Z(w), Y0, FL)
    # Netzteil: 4 Augen (Luft darunter), M4 von unten mit versenktem Kopf
    hb = K["psu_boss_h"]
    for (u, w) in (psu_holes_uw() if netz else []):
        m = m.union(lvcyl(u, w, 10.0, FL - 0.5, hb + 0.5))
        m = m.cut(lvcyl(u, w, 4.5, -1, FL + hb + 2))
        m = m.cut(lvcyl(u, w, 8.0, -1, 3.0 + 1))
    # Rev. 10: Abstandshalter der ESP32-Platine (Lochbild 34 x 54) mit Gewindeeinsatz M3
    for (u, w) in perf_holes_uw():
        m = m.union(lvcyl(u, w, CT["standoff_d"], FL - 0.5, CT["standoff_h"] + 0.5)).cut(
            lvcyl(u, w, M3["insert_hole_d"], FL + CT["standoff_h"] - M3["insert_blind_depth"], M3["insert_blind_depth"] + 1))
    # Rev. 10: DC/DC auf 2 Augen mit Gewindeeinsatz M3 im Abstand 47 (Ausleger), Freiraum 56 x 24 + Luft
    for (u, w) in dcdc_holes_uw():
        m = m.union(lvcyl(u, w, 8.0, FL - 0.5, CT["dcdc_boss_h"] + 0.5)).cut(
            lvcyl(u, w, M3["insert_hole_d"], FL + CT["dcdc_boss_h"] - 4.5, 5.0))
    # Reserve Stufe 2 (INA226-Mulde, Shunt-Augen fuer M4-Einsaetze)
    for (bu_, bw_, cu, cw) in ((CT["ina"][0], CT["ina"][1]) + tuple(CT["ina_uw"]),):
        rim = lbox(cu - bu_ / 2 - 2, cu + bu_ / 2 + 2, FL - 0.5, FL + 3, cw - bw_ / 2 - 2, cw + bw_ / 2 + 2)
        rim = rim.cut(lbox(cu - bu_ / 2 - 0.3, cu + bu_ / 2 + 0.3, FL, FL + 4, cw - bw_ / 2 - 0.3, cw + bw_ / 2 + 0.3))
        rim = rim.cut(lbox(cu - 6, cu + 6, FL, FL + 4, cw - bw_ / 2 - 3, cw + bw_ / 2 + 3))
        m = m.union(rim)
    for (u, w) in CT["shunt_holes"]:
        m = m.union(lvcyl(u, w, 9.0, FL - 0.5, 7.5)).cut(lvcyl(u, w, 4.0, FL + 0.5, 7.5))
    # Haube: 2 Augen mit Einsatz
    for (u, w) in (hood_tabs_uw() if netz else []):
        m = m.union(lvcyl(u, w, 9.0, FL - 0.5, 6.5)).cut(lvcyl(u, w, M3["insert_hole_d"], FL + 0.1, 6.5))
    # Bodenrippe neben dem Netzteil (begrenzt das Bodenfeld des Steuerraums)
    m = m.union(lbox(PSU["u1"] + 1.5, PSU["u1"] + 3.5, FL - 0.5, FL + 6.0, 40.0, HD["w_front"] - 8.0))
    # Kabelbinder-Bruecken
    for (u, w, run) in tie_bridges() + ([] if netz else [P.PLUGPLAY["tie_uw"] + ("u",)]):
        if run == "u":
            br = lbox(u - 6, u + 6, FL - 0.5, FL + 7, w - 1.5, w + 1.5).cut(lbox(u - 3, u + 3, FL - 1, FL + 4, w - 2, w + 2))
        else:
            br = lbox(u - 1.5, u + 1.5, FL - 0.5, FL + 7, w - 6, w + 6).cut(lbox(u - 2, u + 2, FL - 1, FL + 4, w - 3, w + 3))
        m = m.union(br)
    # Kabelkanal im Boden: M3 von unten, Mutter im Kanal
    for seg in DU["segments"]:
        ax, fix, a0, v0 = seg
        if abs(v0 - FL) > 1e-6:
            continue
        for (u, w) in duct_holes_uw(ax, fix, a0):
            m = m.cut(lvcyl(u, w, M3["clearance_hole_d"], -1, FL + 2))
            m = m.cut(lvcyl(u, w, 6.2, -1, 2.0 + 1))
    # --- Oeffnungen ---
    if netz:
        # C14 waagerecht in der Rueckwand, Wand lokal auf panel_t (von innen)
        u0, u1, v0, v1 = inlet_cut_uv()
        m = m.cut(lbox(u0, u1, v0, v1, SW - W - 1, SW + 1))
        fw, fh = IN["frame"]
        m = m.cut(lbox(IN["u"] - fw / 2 - 3, IN["u"] + fw / 2 + 3, max(FL, IN["v"] - fh / 2 - 3), IN["v"] + fh / 2 + 3,
                       SW - W - 0.01, SW - IN["panel_t"]))
        # Rev. 13: Decke der Tasche 45 Grad statt waagerecht (Ueberhang ueber die volle Taschenbreite)
        vt_, dt_ = IN["v"] + fh / 2 + 3, W - IN["panel_t"]
        m = m.cut(lprism_vw([(vt_ - 0.01, SW - W - 0.01), (vt_ - 0.01, SW - IN["panel_t"]), (vt_ + dt_, SW - W - 0.01)],
                            IN["u"] - fw / 2 - 3, IN["u"] + fw / 2 + 3))
    else:
        # Einbau-Stecker Mini-Fit Jr. (Rastohren): Ausschnitt, Wand lokal von innen auf socket_wall_t
        u0, u1, v0, v1 = socket_cut_uv()
        m = m.cut(lbox(u0, u1, v0, v1, SW - W - 1, SW + 1))
        m = m.cut(lbox(u0 - 4, u1 + 4, v0 - 4, v1 + 4, SW - W - 0.01, SW - P.PLUGPLAY["socket_wall_t"]))
    # GX16-8 (D-Loch, Abflachung oben) und XT60 in der Rueckwand
    m = m.cut(gx16_hole())
    xt = CN["xt60"]
    m = m.cut(lbox(xt["u"] - xt["cut"][0] / 2, xt["u"] + xt["cut"][0] / 2, xt["v"] - xt["cut"][1] / 2,
                   xt["v"] + xt["cut"][1] / 2, SW - W - 1, SW + 1))
    assert xt["wall_t"] <= W + 1e-9, "XT60: Wand duenner als verlangt - Parameter pruefen"
    if xt["wall_t"] < W - 1e-9:          # Wand lokal von innen auf wall_t (wie C14)
        fw = xt["holes"] + xt["csk_d"] + 2.0
        m = m.cut(lbox(xt["u"] - fw / 2, xt["u"] + fw / 2, xt["v"] - 7.0, xt["v"] + 7.0,
                       SW - W - 0.01, SW - xt["wall_t"]))
        dt_ = W - xt["wall_t"]
        m = m.cut(lprism_vw([(xt["v"] + 6.99, SW - W - 0.01), (xt["v"] + 6.99, SW - xt["wall_t"]),
                             (xt["v"] + 7.0 + dt_, SW - W - 0.01)], xt["u"] - fw / 2, xt["u"] + fw / 2))
    csk_h = (xt["csk_d"] - xt["hole_d"]) / 2.0 / math.tan(math.radians(xt["csk_deg"] / 2.0))
    for du in (-xt["holes"] / 2, xt["holes"] / 2):
        m = m.cut(lzcyl(xt["u"] + du, xt["v"], xt["hole_d"], SW - W - 1, W + 2))
        # Senkung von aussen (Rueckwand-Aussenflaeche w = SW), Kegel nach innen
        cone = cq.Solid.makeCone(xt["csk_d"] / 2.0 + 0.5, xt["hole_d"] / 2.0, csk_h + 0.5,
                                 cq.Vector(X(xt["u"] + du), Y(xt["v"]), Z(SW + 0.5)), cq.Vector(0, 0, -1))
        m = m.cut(cq.Workplane("XY").add(cone))
    # USB (Vorderwand)
    uw, uh = CT["usb_opening"]
    m = m.cut(lbox(esp_u() - uw / 2, esp_u() + uw / 2, CT["usb_v"] - uh / 2, CT["usb_v"] + uh / 2,
                   -1, W + 1).edges("|Z").fillet(2.0))
    # Rev. 13: spitzes 45-Grad-Dach ueber der Oeffnung (keine waagerechte Bruecke)
    vt_ = CT["usb_v"] + uh / 2 - 2.0
    m = m.cut(lprism_uv([(esp_u() - uw / 2, vt_), (esp_u() + uw / 2, vt_), (esp_u(), vt_ + uw / 2)], -1, W + 1))
    # Lueftung: Boden unter dem Netzteil, Rueckwand oben ueber den Klemmen 4-9 (Abluft nach hinten)
    keep = [a for (a, _) in psu_holes_uw()] + [u for (u, _) in K["feet_uw"]]
    us = _free([PSU["u0"] + 6.0 + 7.0 * i for i in range(16) if PSU["u0"] + 6.0 + 7.0 * i < PSU["u1"] - 5],
               keep, 6.0)
    m = m.cut(_slots_floor(us, 50.0, 170.0))
    m = m.cut(_slots_rear([22.0 + 7.0 * i for i in range(10)], 44.0, 60.0))
    return m


def gx16_hole():
    """D-Loch fuer den GX16-8 in der Rueckwand: Ø d + Spiel, Abflachung oben auf flat + Spiel."""
    g = CN["gx16"]
    r = (g["d"] + g["clear"]) / 2.0
    hole = lzcyl(g["u"], g["v"], 2 * r, SW - W - 1, W + 2)
    v_flat = g["v"] - r + g["flat"] + g["clear"]
    return hole.cut(lbox(g["u"] - r - 1, g["u"] + r + 1, v_flat, g["v"] + r + 1, SW - W - 2, SW + 2))


def socket_cut_uv():
    """Ausschnitt des Einbau-Steckers (Teil 40) in der Rueckwand (u0, u1, v0, v1)."""
    PP = P.PLUGPLAY
    (cw, ch), (cu, cv) = PP["socket_cut"], PP["socket_uv"]
    return (cu - cw / 2, cu + cw / 2, cv - ch / 2, cv + ch / 2)


def socket_body():
    """Huelle des Einbau-Steckers hinter der Rueckwand (Teil 40) und Stecker aussen (Netzteilkabel)."""
    PP = P.PLUGPLAY
    bw, bh, bd = PP["socket_body"]
    cu, cv = PP["socket_uv"]
    wp = SW - PP["socket_wall_t"]
    inner = (X(cu - bw / 2), X(cu + bw / 2), Y(cv - bh / 2), Y(cv + bh / 2), Z(wp - bd), Z(wp))
    return inner


def hood():
    t = HD["t"]
    u0, u1, vt = HD["u0"], HD["u1"], HD["v_top"]
    wf, wfp = HD["w_front"], HD["w_front_psu"]
    wr = SW - W - 0.2
    vpsu = PSU["v0"] + PSU["size"][2]
    top = lbox(u0, u1, vt - t, vt, wf, wr)
    front = lbox(PSU["u1"] + 0.3, u1, FL + 0.2, vt, wf, wf + t)
    front_psu = lbox(u0, PSU["u1"] + 0.3 + t, vpsu + 0.2, vt, wfp, wfp + t)
    side_in = lbox(u0, u0 + t, vpsu + 0.2, vt, wfp, wr).union(lbox(u0, u0 + t, FL + 0.2, vt, PSU["w1"] + 0.3, wr))
    side_out = lbox(u1 - t, u1, FL + 0.2, vt, wf, wr)
    m = top.union(front).union(front_psu).union(side_in).union(side_out)
    for (u, w) in hood_tabs_uw():
        tab = lbox(u - 5, u + 5, FL + 6.0, FL + 8.5, w - 5, wf + 0.01)
        m = m.union(tab.cut(lvcyl(u, w, M3["clearance_hole_d"], FL, 12)))
        # Rev. 13: zwei 45-Grad-Rippen an den Laschenkanten (gedruckt kopfueber haengt die Lasche sonst frei);
        # Mitte frei fuer den Schraubenkopf
        L_ = wf - (w - 5)
        for (a0, a1) in ((u - 5, u - 3.5), (u + 3.5, u + 5)):
            m = m.union(lprism_vw([(FL + 8.49, wf + 0.01), (FL + 8.49, w - 5), (FL + 8.5 + L_, wf + 0.01)], a0, a1))
    for i in range(6):                         # Schlitze 3 mm (fingersicher)
        u = u1 - 14.0 - 8.0 * i
        m = m.cut(lbox(u - SLOT / 2, u + SLOT / 2, vt - t - 1, vt + 1, wf + 6, wf + 26).edges("|Y").fillet(1.49))
    return m


def display_geom():
    """Lage des Touchdisplays im Deckel (Rev. 10), Kasten-lokal u/v/w.
    Display quer (lange Seite in w), um tilt_deg zum Bediener (+u) geneigt. Lokale Achsen: a (in der
    Displayebene, + zum Bediener), n (Displaynormale, + zum Betrachter), w. Ursprung O = Mitte der
    Glasoberflaeche. Umrechnung: u = uc + a cos t + n sin t, v = vO - a sin t + n cos t.
    Die hintere Glaskante (a = -Glas/2) liegt gap_glass unter der Deckelplatte."""
    D = P.DISPLAY
    t = math.radians(D["tilt_deg"])
    uc, wc = D["center_uw"]
    ga = D["glass"][1] / 2.0
    vO = VT - D["gap_glass"] - ga * math.sin(t)

    def uv(a, n):
        return uc + a * math.cos(t) + n * math.sin(t), vO - a * math.sin(t) + n * math.cos(t)

    m = D["opening_margin"]
    aa = D["active"][1] / 2.0
    n_pcb = -D["glass_h"]                       # Platinenvorderseite
    n_back = n_pcb - D["pcb_t"]                 # Platinenrueckseite
    pa, pw = D["pcb"][1] / 2.0, D["pcb"][0] / 2.0
    # Oeffnung in der Deckelplatte: hinten ueber der Anzeigekante, vorn bis zur Oberkante der Rampe
    u_far = uv(-aa, 0.0)[0] - m
    ub, vb = uv(aa + m, D["gap_glass"])         # Unterkante der Rampe (Sichtkante) knapp ueber dem Glas
    rho = math.radians(D["ramp_deg"])
    u_e = ub + (SV - vb) / math.tan(rho)
    corners = [uv(sa * pa, n) for sa in (-1, 1) for n in (0.0, n_back - D["back_h"])]
    u_min = min(c[0] for c in corners)
    fc, ft = D["frame_clear"], D["frame_t"]
    holes_an = [(sa * D["holes"][1] / 2.0, wc + sw * D["holes"][0] / 2.0) for sa in (-1, 1) for sw in (-1, 1)]
    w_hdr = wc - pw + D["header_edge"] + 1.27
    return dict(
        t=t, uc=uc, wc=wc, vO=vO, uv=uv, n_pcb=n_pcb, n_back=n_back,
        opening=(u_far, u_e, wc - D["active"][0] / 2 - m, wc + D["active"][0] / 2 + m),
        ramp=dict(ub=ub, vb=vb, ue=u_e, rho=rho),
        frame_far=(u_min - fc - ft, u_min - fc),
        frame_w=(wc - pw - fc - ft, wc - pw - fc, wc + pw + fc, wc + pw + fc + ft),
        holes_an=holes_an,
        header_an=(0.0, w_hdr),
        relief_posts=[(uc + sd * D["relief_w"] / 2.0, wc - pw - fc - ft - D["relief_bar"][0] / 2.0 - 0.5)
                      for sd in (-1, 1)],
    )


def _disp_local(solid):
    """Koerper in lokalen Displaykoordinaten (x = a, y = n, z = w - wc) an die Einbaulage bringen."""
    g = display_geom()
    return (solid.rotate((0, 0, 0), (0, 0, 1), -P.DISPLAY["tilt_deg"])
            .translate((X(g["uc"]), Y(g["vO"]), Z(g["wc"]))))


def display_body():
    """Display als Kaufteil (Huellkoerper): Glas, Platine mit Loechern, Bauteile/SD-Halter darunter,
    Stiftleiste 1 x 14 mit gesteckter Buchse an der vorderen kurzen Seite."""
    D, g = P.DISPLAY, display_geom()
    ga, gw = D["glass"][1] / 2.0, D["glass"][0] / 2.0
    pa, pw = D["pcb"][1] / 2.0, D["pcb"][0] / 2.0
    m = box(-ga, ga, g["n_pcb"], 0.0, -gw, gw)
    pcb = box(-pa, pa, g["n_back"], g["n_pcb"], -pw, pw)
    for (a, w) in g["holes_an"]:
        pcb = pcb.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(D["hole_d"] / 2.0, D["pcb_t"] + 2,
                                                                   cq.Vector(a, g["n_back"] - 1, w - g["wc"]),
                                                                   cq.Vector(0, 1, 0))))
    m = m.union(pcb)
    hu, hw = D["holes"][1] / 2.0, D["holes"][0] / 2.0
    m = m.union(box(-hu + 3, hu - 3, g["n_back"] - D["back_h"], g["n_back"], -hw + 4, hw - 4))
    _, w_hdr = g["header_an"]
    L = D["header_pins"] * 2.54 / 2.0 + 1.0
    m = m.union(box(-L, L, g["n_back"] - D["header_h"], g["n_back"], w_hdr - g["wc"] - 2.5, w_hdr - g["wc"] + 2.5))
    return _disp_local(m)


def display_plug_box():
    """Wannenstecker 2 x 7 (gewinkelt) mit Pfostenbuchse auf der ESP32-Platine (Rev. 10)."""
    return box(*esp_plug_box())


def header_bottom():
    """Unterkante der Display-Stiftleiste mit Buchse (u, v, w), Kasten-lokal."""
    D, g = P.DISPLAY, display_geom()
    _, w_hdr = g["header_an"]
    u, v = g["uv"](0.0, g["n_back"] - D["header_h"])
    return u, v, w_hdr


def display_ribbon_envelope():
    """Raum, den das Flachkabel zwischen Wannenstecker und Display-Stiftleiste einnimmt."""
    D = P.DISPLAY
    x0, x1, y0, y1, z0, z1 = esp_plug_box()
    hu, hv, hw = header_bottom()
    half = D["ribbon_w"] / 2 + 2.0
    u_p = x0 - X0
    return lbox(min(u_p, hu) - half, max(u_p, hu) + half, y1 - Y0, hv, z0 - Z0, hw + 3.0)


def display_ribbon_path():
    """Laenge Display-Stiftleiste -> Schlaufe am Steg -> Wannenstecker (mm)."""
    D, g = P.DISPLAY, display_geom()
    x0, _, y0, y1, z0, z1 = esp_plug_box()
    hu, hv, hw = header_bottom()
    (ru0, rw), (ru1, _) = g["relief_posts"]
    ru = 0.5 * (ru0 + ru1)
    rv = D["relief_v"]
    up = math.sqrt((hw - rw) ** 2 + (hv - rv) ** 2 + (hu - ru) ** 2)
    loop = math.pi * 3.0 + 2 * D["relief_bar"][1]
    u_p, v_p, w_p = x0 - X0, (y0 + y1) / 2.0 - Y0, (z0 + z1) / 2.0 - Z0
    run = math.sqrt((rw - w_p) ** 2 + (ru - u_p) ** 2 + (rv - v_p) ** 2)
    return up + loop + run


def vent_areas():
    """Offene Flaechen der Lueftungsschlitze (mm^2): Boden, Rueckwand, Deckel (Netzteilluefter)."""
    def slot(len_):
        return len_ * SLOT - (4 - math.pi) * (SLOT / 2) ** 2
    keep = [a for (a, _) in psu_holes_uw()] + [u for (u, _) in K["feet_uw"]]
    us = _free([PSU["u0"] + 6.0 + 7.0 * i for i in range(16) if PSU["u0"] + 6.0 + 7.0 * i < PSU["u1"] - 5],
               keep, 6.0)
    floor = len(us) * slot(170.0 - 50.0)
    rear = 10 * slot(60.0 - 44.0)
    fu, fw = psu_fan_uw()
    r = PSU["fan_d"] / 2.0 - 2
    lid_a = 0.0
    for k in range(-4, 5):
        u = fu + 6.0 * k
        h = math.sqrt(max(r * r - (6.0 * k) ** 2, 0.0))
        if h > 8 and all(abs(u - ur) > 4.0 for ur in K["lid_rib_pos"]):
            lid_a += slot(2 * h)
    hood = 6 * slot(20.0)
    return dict(floor=floor, rear=rear, lid=lid_a, hood=hood, n_floor=len(us))


def lid(display=True):
    """display=False: Deckel 23A ohne Displayfeld (geschlossen, volle Rippen), Rev. 13."""
    m = lbox(0, SU, VT, SV, 0, SW)
    rh, rt = K["lid_ribs_h"], K["lid_rib_t"]
    for u in K["lid_rib_pos"]:
        m = m.union(lbox(u - rt / 2, u + rt / 2, VT - rh, VT, W + 12, K["lid_rib_wmax"]))
    for w in K["lid_rib_pos"]:
        m = m.union(lbox(W + 12, SU - W - 12, VT - rh, VT, w - rt / 2, w + rt / 2))
    # Rev. 10: Displayfeld (geneigtes Display, Rampe, Rahmen, Pfosten M3)
    if display:
        add, cut, bores = display_mount()
        m = m.cut(display_field_cut()).cut(cut).union(add).cut(bores)
    for (u, w) in lid_blocks():
        m = m.cut(lvcyl(u, w, M3["clearance_hole_d"], VT - 1, K["lid_t"] + 2))
        m = m.cut(lvcyl(u, w, 6.2, SV - 1.8, 2))
    # Kanaele auf dem Deckel: M3 + Mutter im Kanal
    for seg in DU["segments"]:
        ax, fix, a0, v0 = seg
        if abs(v0 - SV) > 1e-6:
            continue
        for (u, w) in duct_holes_uw(ax, fix, a0):
            m = m.cut(lvcyl(u, w, M3["clearance_hole_d"], VT - rh - 1, K["lid_t"] + rh + 2))
    # Schlitze ueber dem Netzteilluefter (zwischen den Rippen)
    fu, fw = psu_fan_uw()
    r = PSU["fan_d"] / 2.0 - 2
    for k in range(-4, 5):
        u = fu + 6.0 * k
        h = math.sqrt(max(r * r - (6.0 * k) ** 2, 0.0))
        if h > 8 and all(abs(u - ur) > 4.0 for ur in K["lid_rib_pos"]):
            m = m.cut(lbox(u - SLOT / 2, u + SLOT / 2, VT - rh - 1, SV + 1, fw - h, fw + h).edges("|Y").fillet(1.49))
    return m


def display_field_cut():
    """Raum unter der Deckelplatte, in dem die Deckelrippen fuer das Displayfeld entfallen."""
    g = display_geom()
    f0, _ = g["frame_far"]
    _, wi0, wi1, _ = g["frame_w"]
    r = g["ramp"]
    u1 = r["ue"] + P.DISPLAY["ramp_t"] / math.sin(r["rho"]) + 1.0
    return lbox(f0, u1, 0.0, VT, wi0, wi1)


def post_bore_len():
    """Kernloch ab 1 mm vor der Pfostenstirn: Platine + Einschraubtiefe + 1 mm Luft."""
    D = P.DISPLAY
    return 1.0 + D["screw_len"] - D["pcb_t"] + 1.0


def display_posts():
    """Lage der Pfosten: (a, w, Laenge ab Platinenvorderseite) - Laenge bis in die Deckelplatte."""
    D, g = P.DISPLAY, display_geom()
    out = []
    for (a, w) in g["holes_an"]:
        _, v0 = g["uv"](a, g["n_pcb"])
        out.append((a, w, (VT - v0) / math.cos(g["t"]) + D["post_into_lid"]))
    return out


def display_mount():
    """Rev. 10: Displayfeld im Deckel. Oeffnung mit Fase in der Platte, Rampe vorn (Sichtkante), Rahmenwaende
    hinten und an den Stirnseiten (ersetzen die Rippen), 4 Pfosten senkrecht zur Displayebene mit Kernloch
    fuer M3, Steg fuer die Zugentlastung des Flachkabels. Liefert (Zugabe, Oeffnung, Kernloecher)."""
    D, g = P.DISPLAY, display_geom()
    rh = K["lid_ribs_h"]
    f0, f1 = g["frame_far"]
    wo0, wi0, wi1, wo1 = g["frame_w"]
    r = g["ramp"]
    rt = D["ramp_t"]
    u_back = r["ue"] + rt / math.sin(r["rho"])
    add = lbox(f0, f1, VT - rh, VT + 0.01, wo0, wo1)                       # Wand hinten
    add = add.union(lbox(f0, u_back, VT - rh, VT + 0.01, wo0, wi0))        # Stirnwaende
    add = add.union(lbox(f0, u_back, VT - rh, VT + 0.01, wi1, wo1))
    # Rampe (Querschnitt u/v, ueber die ganze Rahmenbreite)
    ms, mc = math.sin(r["rho"]), math.cos(r["rho"])
    pts = [(r["ub"], r["vb"]), (r["ue"], SV), (u_back, SV), (r["ub"] + rt * ms, r["vb"] - rt * mc)]
    ramp = (cq.Workplane("XY").polyline([(X(u), Y(v)) for (u, v) in pts]).close()
            .extrude(wo1 - wo0).translate((0, 0, Z(wo0))))
    # Oeffnung mit Fase (wird vor der Rampe abgezogen)
    ou0, ou1, ow0, ow1 = g["opening"]
    c = D["opening_chamfer"]
    cut = lbox(ou0, ou1, VT - 1, SV + 1, ow0, ow1)
    cham = cq.Solid.makeLoft([
        cq.Wire.makePolygon([cq.Vector(X(ou0), Y(SV - c), Z(ow0)), cq.Vector(X(ou1), Y(SV - c), Z(ow0)),
                             cq.Vector(X(ou1), Y(SV - c), Z(ow1)), cq.Vector(X(ou0), Y(SV - c), Z(ow1))], close=True),
        cq.Wire.makePolygon([cq.Vector(X(ou0 - c - 0.5), Y(SV + 0.5), Z(ow0 - c - 0.5)),
                             cq.Vector(X(ou1 + c + 0.5), Y(SV + 0.5), Z(ow0 - c - 0.5)),
                             cq.Vector(X(ou1 + c + 0.5), Y(SV + 0.5), Z(ow1 + c + 0.5)),
                             cq.Vector(X(ou0 - c - 0.5), Y(SV + 0.5), Z(ow1 + c + 0.5))], close=True)])
    cut = cut.union(cq.Workplane("XY").add(cham))
    # Pfosten senkrecht zur Displayebene: von der Platinenvorderseite bis in die Deckelplatte
    posts, bores = None, None
    for (a, w, L) in display_posts():
        pc = cq.Workplane("XY").add(cq.Solid.makeCylinder(D["post_d"] / 2.0, L, cq.Vector(a, g["n_pcb"], w - g["wc"]),
                                                          cq.Vector(0, 1, 0)))
        hc = cq.Workplane("XY").add(cq.Solid.makeCylinder(D["post_hole_d"] / 2.0, post_bore_len(),
                                                          cq.Vector(a, g["n_pcb"] - 1.0, w - g["wc"]),
                                                          cq.Vector(0, 1, 0)))
        posts = pc if posts is None else posts.union(pc)
        bores = hc if bores is None else bores.union(hc)
    posts = _disp_local(posts).cut(lbox(-10, SU + 10, SV, SV + 30, -10, SW + 10))
    # Zugentlastung: zwei Pfosten vor der vorderen Stirnwand, Steg bei relief_v
    bt, bh = D["relief_bar"]
    rv = D["relief_v"]
    (pu0, pw_), (pu1, _) = g["relief_posts"]
    for pu in (pu0, pu1):
        add = add.union(lbox(pu - 1.5, pu + 1.5, rv, VT + 0.01, pw_ - bt / 2, pw_ + bt / 2))
    add = add.union(lbox(pu0, pu1, rv, rv + bh, pw_ - bt / 2, pw_ + bt / 2))
    return add.union(ramp).union(posts), cut, _disp_local(bores)


def foot():
    """Fuss TPU 68D, Koordinaten: Kontaktflaeche y = 0, Zapfen nach oben."""
    d, h = FO["d"], FO["h"]
    m = vcyl(0, 0, d, 0, h).edges(">Y").chamfer(0.8)
    pd, pl = FO["peg_d"], FO["peg_l"]
    peg = vcyl(0, 0, pd, h - 0.01, pl)
    for k in range(2):                         # Widerhaken
        y = h + 1.2 + 2.2 * k
        peg = peg.union(cq.Workplane("XY").add(cq.Solid.makeCone(pd / 2 + 0.35, pd / 2 - 0.2, 1.6,
                                                                  cq.Vector(0, y, 0), cq.Vector(0, 1, 0))))
    peg = peg.cut(vcyl(0, 0, 4.0, h + 0.8, pl))                      # federt beim Einstecken
    peg = peg.cut(box(-0.75, 0.75, h + 1.5, h + pl + 1, -pd, pd))
    m = m.union(peg)
    gw, gd = FO["texture"]
    n = int(d / 3.0) + 1
    for i in range(-n, n + 1):                 # Kreuzrillen in der Kontaktflaeche
        m = m.cut(box(i * 3.0 - gw / 2, i * 3.0 + gw / 2, -1, gd, -d, d))
        m = m.cut(box(-d, d, -1, gd, i * 3.0 - gw / 2, i * 3.0 + gw / 2))
    return m


def c14_test(test_t=None):
    """Pruefplatte mit dem C14-Ausschnitt in den Wanddicken test_t (liegend, y = Dicke)."""
    test_t = IN["test_t"] if test_t is None else test_t
    cw, ch = IN["cutout"]
    t = IN["cutout_tol"]
    fw, fh = IN["frame"]
    n = len(test_t)
    pitch = fw + 12.0
    L = n * pitch + 6.0
    H = fh + 22.0
    m = box(0, L, 0, 3.0, 0, H)
    for i, tt in enumerate(test_t):
        xc = 3.0 + pitch * (i + 0.5)
        zc = H / 2.0 + 4.0
        m = m.cut(box(xc - fw / 2 - 3, xc + fw / 2 + 3, tt, 4.0, zc - fh / 2 - 3, zc + fh / 2 + 3))
        m = m.cut(box(xc - (cw + t) / 2, xc + (cw + t) / 2, -1, 4, zc - (ch + t) / 2, zc + (ch + t) / 2))
        for k in range(i + 1):                 # Kennung: 1/2/3 Punkte = 1,5/2,0/2,5 mm
            m = m.cut(vcyl(xc + (k - i / 2.0) * 5.0, 6.0, 2.5, 2.2, 2))
    return m


def masses_purchased():
    """Huellquader der Kaufteile im Kasten (fuer Baugruppe/Kollision)."""
    body, _ = inlet_body()
    fw, fh = IN["frame"]
    if IN["vertical"]:
        fw, fh = fh, fw
    return dict(
        netzteil=psu_box(),
        c14=body,
        c14_front=(X(IN["u"] - fw / 2), X(IN["u"] + fw / 2), Y(IN["v"] - fh / 2), Y(IN["v"] + fh / 2),
                   Z(SW), Z(SW + 4.0)),
        lochraster=perf_box(),
        esp32=esp_box(),
        dcdc=dcdc_box(),
    )


def display_ablesung():
    """Blickwinkel und Zeichengroesse vom Bedienplatz (Rev. 10): flach (Vergleich) und um tilt_deg zum Bediener
    geneigt (Ausfuehrung). Dazu die Sicht ueber die Rampe auf die vordere Anzeigekante."""
    D, B, g = P.DISPLAY, P.BEDIENPLATZ, display_geom()
    h_lid = FO["h"] + SV                                   # Deckeloberseite ueber dem Tisch
    horiz = B["dist_edge"] + (SU - g["uc"])                # Auge -> Displaymitte waagerecht
    mm_px = D["active"][1] / D["resolution"][1]            # Zeichenhoehe laeuft in u (kurze Seite)
    out = dict(h_lid=h_lid, horiz=horiz, mm_px=mm_px)
    for pos in ("seated", "standing"):
        vert = B[f"eye_{pos}"] - h_lid
        dist = math.hypot(horiz, vert)
        elev = math.degrees(math.atan2(vert, horiz))         # Blickhoehe ueber der Deckelebene
        out[f"elev_{pos}"] = elev
        for name, tilt in (("flach", 0.0), ("geneigt", D["tilt_deg"])):
            theta = abs(90.0 - elev - tilt)                   # Winkel zur Displaynormalen
            arc = [h * mm_px * math.cos(math.radians(theta)) / dist * 180 / math.pi * 60 for h in D["font_px"]]
            out[f"{pos}_{name}"] = dict(theta=theta, dist=dist, arcmin=arc)
    ge = [out["seated_geneigt"], out["standing_geneigt"]]
    out["theta_max"] = max(x["theta"] for x in ge)
    out["ok"] = (out["theta_max"] <= B["view_max_tn_deg"]
                 and min(x["arcmin"][0] for x in ge) >= B["char_min_arcmin"][0]
                 and min(x["arcmin"][1] for x in ge) >= B["char_min_arcmin"][1])
    out["ramp_ok"] = D["ramp_deg"] <= min(out["elev_seated"], out["elev_standing"]) - 1.0
    return out

"""Elektroniksockel (Rev. 4 Nachtrag): Geometrie aller Sockelteile in
Baugruppenkoordinaten (Achse z, y nach oben, Bedienseite +x). Von den
Bauteilskripten 21-24, 28-30, der Baugruppe und dem Pruefskript genutzt.

Aufbau (Draufsicht, vorn = Kupplungsseite = kleines z):

    hinten  +----------------------------------------------+--------+
            | Netzteil LRS-350-24 (laengs x)    Klemmen -> | 230 V  |  C14 hochkant
            |   Luefter oben (Deckelschlitze darueber)     | Haube  |  in der Rueckwand
            |                                              +--------+
            |                                              | Gang   |  Anschlussplatte
            +----------------- Trennwand ------------------+ (SELV) |  (XT60, GX12, GX16)
            | Reserve Stufe 2   DC/DC   Kanal    Lochraster + ESP32 |
    vorn    +---------------------------------- USB ---------------+

Wanne geteilt bei x = split_x (Druckraum 240 mm), verbunden ueber
Flansche in Vorder-, Rueck- und Trennwand; Deckel (Daempfer darauf) und
Anschlussplatte uebergreifen die Teilung.
"""
import math
import cadquery as cq
from params import parameters as P

S = P.SOCKEL
PSU = P.PSU
IN = P.INLET
HD = P.HOOD
CT = P.CTRL
CN = P.CONN
DU = P.DUCT
M3 = P.FASTENER_M3

X0, X1 = S["x"]
Z0, Z1 = S["z"]
W = S["wall"]
YF, YI, YT, YW = S["floor_y"], S["in_floor"], S["top_y"], S["wall_top"]
SLOT = S["vent_slot_w"]
PZ = S["partition_z"]
PX0 = S["plate_x0"]


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def vcyl(x, z, d, y0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))


def zcyl(x, y, d, z0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x, y, z0), cq.Vector(0, 0, 1)))


def xcyl(y, z, d, x0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2.0, h, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))


# ---------------------------------------------------------------------------
# Lagen
# ---------------------------------------------------------------------------

def psu_box():
    return (PSU["x0"], PSU["x1"], YI, YI + PSU["size"][2], PSU["z0"], PSU["z1"])


def psu_holes():
    """Gewinde M4 im Netzteilboden (x, z)."""
    return [(PSU["x1"] - a, PSU["z1"] - b) for (a, b) in PSU["holes_bottom"]]


def psu_fan():
    a, b = PSU["fan_center"]
    return (PSU["x1"] - a, PSU["z1"] - b)


def inlet_cut():
    """C14-Ausschnitt in der Rueckwand (hochkant): x0, x1, y0, y1 inkl. Toleranz."""
    cw, ch = IN["cutout"]
    if IN["vertical"]:
        cw, ch = ch, cw
    t = IN["cutout_tol"]
    return (IN["x"] - (cw + t) / 2, IN["x"] + (cw + t) / 2, IN["y"] - (ch + t) / 2, IN["y"] + (ch + t) / 2)


def inlet_body():
    """Einbaustecker hinter der Wand (Huellquader) und freier Raum dahinter."""
    x0, x1, y0, y1 = inlet_cut()
    zp = Z1 - IN["panel_t"]
    body = (x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, zp - IN["depth"], zp)
    free = (x0, x1, y0, y1, zp - IN["depth"] - IN["free_behind"], zp - IN["depth"])
    return body, free


def lid_blocks():
    """Einsatzbloecke (8 x 8 x 14) oben an den Waenden fuer die Deckelschrauben (x, z)."""
    li = X0 + W + 4.0
    return ([(li, z) for z in (70.0, 146.0, 222.0)] +
            [(x, Z0 + W + 4.0) for x in (-90.0, -20.0, 40.0)] +
            [(x, Z1 - W - 4.0) for x in (-90.0, -20.0, 40.0)])


def plate_blocks():
    # nicht ueber dem Lochraster (z bis ca. 88) und nicht ueber dem Kabelkanal im Gang
    # (z 118-198): Brett und Kanal heben senkrecht heraus
    # vorn liegt das Lochraster unter der ganzen Plattenbreite: dort keine Schraube
    return [(X1 - W - 4.0, z) for z in (105.0, 199.5)]


def ledge_inserts():
    return [(PX0 - S["ledge_w"] / 2.0, z) for z in (80.0, 180.0)]


def damper_points():
    zc, d = P.STAND["damper_z_center"], P.STAND["damper_span_half"]
    return [(sx * P.STAND["damper_x"], zc + sz * d) for sz in (-1, 1) for sx in (-1, 1)]


def perf_box():
    px, pz = CT["perf"]
    x1 = CT["perf_x1"]
    z0 = Z0 + W + CT["usb_set_back"] + 1.5
    y0 = YI + CT["standoff_h"]
    return (x1 - px, x1, y0, y0 + 1.6, z0, z0 + pz)


def perf_holes():
    x0, x1, _, _, z0, z1 = perf_box()
    e = CT["perf_hole_edge"]
    return [(x, z) for x in (x0 + e, x1 - e) for z in (z0 + e, z1 - e)]


def esp_box():
    L, Wd = CT["esp_board"]
    y0 = perf_box()[3] + CT["header_h"]
    z0 = Z0 + W + CT["usb_set_back"]
    return (CT["esp_x"] - Wd / 2, CT["esp_x"] + Wd / 2, y0, y0 + 1.6 + 3.2, z0, z0 + L)


def dcdc_box():
    lx, lz, h = CT["dcdc"]
    x, z = CT["dcdc_xz"]
    return (x - lx / 2, x + lx / 2, YI + 1.5, YI + 1.5 + h, z - lz / 2, z + lz / 2)


def duct_holes(ax, fix, a0):
    """Schraubenlagen eines Kanalabschnitts (Teil 25: x = 20 / L-20, z = -5 lokal)."""
    out = []
    for d in (20.0, DU["len"] - 20.0):
        out.append((a0 + d, fix - 5.0) if ax == "x" else (fix + 5.0, a0 + d))
    return out


def tie_bridges():
    """Kabelbinder-Bruecken im Boden (x, z, Laufrichtung der Leitung)."""
    return [(112.0, 214.0, "x"),        # 230 V: L/N/PE hinter dem Einbaustecker (in der Haube)
            (25.0, 58.0, "x"),          # DC/DC-Ausgang
            (90.0, 100.0, "x")]         # Signal / 5 V zur Lochrasterplatine


def joint_bolts():
    """Teilungsflansche: (Wand, z-Mitte, [y...]) - Bolzen M3 in x-Richtung."""
    return [("vorn", Z0 + W + 6.0, (-215.0, -175.0)),
            ("hinten", Z1 - W - 6.0, (-215.0, -175.0)),
            ("trenn", PZ + 2.0 + 5.0, (-200.0,))]


# ---------------------------------------------------------------------------
# Wanne
# ---------------------------------------------------------------------------

def _slots_floor(xs, z0, z1):
    m = None
    for x in xs:
        s = box(x - SLOT / 2, x + SLOT / 2, YF - 1, YI + 1, z0, z1).edges("|Y").fillet(SLOT / 2 - 0.01)
        m = s if m is None else m.union(s)
    return m


def _slots_wall_z(xs, zw, y0, y1):
    """Schlitze in einer Wand quer zu z (Vorder-/Rueckwand)."""
    m = None
    for x in xs:
        s = box(x - SLOT / 2, x + SLOT / 2, y0, y1, zw - 1, zw + W + 1).edges("|Z").fillet(SLOT / 2 - 0.01)
        m = s if m is None else m.union(s)
    return m


def _free_x(xs, keep_out, margin=3.0):
    return [x for x in xs if all(abs(x - k) > margin + SLOT / 2 for k in keep_out)]


def tub_full():
    m = box(X0, X1, YF, YW, Z0, Z1)
    m = m.cut(box(X0 + W, X1 - W, YI, YW + 1, Z0 + W, Z1 - W))
    # Trennwand mit Durchfuehrung (Kanten gerundet = Kantenschutz) zum Gang
    part = box(X0 + W, X1 - W, YI, S["partition_top"], PZ, PZ + 2.0)
    part = part.cut(box(100.0, 124.0, YI - 1, YI + 12.0, PZ - 1, PZ + 3).edges("|Z").fillet(2.0))
    ft, fd = S["plate_flange"]
    part = part.cut(box(PX0 - 1.5, PX0 + ft + 1.5, YW - fd - 2.0, YW, PZ - 1, PZ + 3))   # Steg Anschlussplatte
    m = m.union(part)
    # Einsatzbloecke Deckel/Platte
    for (x, z) in lid_blocks() + plate_blocks():
        blk = box(x - 4, x + 4, YW - 14.0, YW, z - 4, z + 4)
        m = m.union(blk).cut(vcyl(x, z, M3["insert_hole_d"], YW - M3["insert_blind_depth"], 7))
    # Fussaufnahmen
    for (x, z) in S["feet"]:
        m = m.union(vcyl(x, z, 16.0, YI - 0.5, S["foot_peg_l"] - S["floor"] + 0.5))
        m = m.cut(vcyl(x, z, S["foot_peg_d"] + 0.2, YF - 1, S["foot_peg_l"] + 1.0))
        for k in range(3):                   # Hinterschnitte fuer die Widerhaken des Fusses (Rastung)
            m = m.cut(cq.Workplane("XY").add(cq.Solid.makeCone(S["foot_peg_d"] / 2 + 0.4, S["foot_peg_d"] / 2 - 0.15, 1.7,
                                                               cq.Vector(x, YF + 1.45 + 2.4 * k, z), cq.Vector(0, 1, 0))))
    # Netzteil: 4x M4 von unten (M4 x 6 + Scheibe 0,8 -> 2,2 mm im Netzteil)
    for (x, z) in psu_holes():
        m = m.cut(vcyl(x, z, 4.5, YF - 1, S["floor"] + 2))
    # Kabelkanaele im Boden: M3 von unten mit Mutter im Kanal
    for (ax, fix, a0, y0) in DU["segments"]:
        if y0 != YI:
            continue
        for (x, z) in duct_holes(ax, fix, a0):
            m = m.cut(vcyl(x, z, M3["clearance_hole_d"], YF - 1, S["floor"] + 2))
    # Lochraster-Abstandshalter (M2,5 selbstschneidend)
    for (x, z) in perf_holes():
        m = m.union(vcyl(x, z, 6.0, YI - 0.5, CT["standoff_h"] + 0.5)).cut(
            vcyl(x, z, CT["perf_hole_d"], YI, CT["standoff_h"] + 1))
    # DC/DC-Mulde (Waende 3 mm hoch) + Reserve Stufe 2: INA226-Mulde, Shunt-Augen
    for (bx, bz, cx, cz) in ((CT["dcdc"][0], CT["dcdc"][1]) + tuple(CT["dcdc_xz"]),
                             (CT["ina"][0], CT["ina"][1]) + tuple(CT["ina_xz"])):
        rim = box(cx - bx / 2 - 2, cx + bx / 2 + 2, YI - 0.5, YI + 3, cz - bz / 2 - 2, cz + bz / 2 + 2)
        rim = rim.cut(box(cx - bx / 2 - 0.3, cx + bx / 2 + 0.3, YI, YI + 4, cz - bz / 2 - 0.3, cz + bz / 2 + 0.3))
        rim = rim.cut(box(cx - 6, cx + 6, YI, YI + 4, cz - bz / 2 - 3, cz + bz / 2 + 3))   # Kabelbinder quer
        m = m.union(rim)
    for (x, z) in CT["shunt_holes"]:
        m = m.union(vcyl(x, z, 9.0, YI - 0.5, 7.5)).cut(vcyl(x, z, 4.0, YI + 0.5, 7.5))
    # Kabelbinder-Bruecken
    for (x, z, run) in tie_bridges():
        if run == "x":
            br = box(x - 1.5, x + 1.5, YI - 0.5, YI + 7, z - 6, z + 6).cut(box(x - 2, x + 2, YI - 1, YI + 4, z - 3, z + 3))
        else:
            br = box(x - 6, x + 6, YI - 0.5, YI + 7, z - 1.5, z + 1.5).cut(box(x - 3, x + 3, YI - 1, YI + 4, z - 2, z + 2))
        m = m.union(br)
    # Haube 230 V: 2 Laschen mit M3 + Mutter unter dem Boden
    for x in hood_tab_x():
        m = m.cut(vcyl(x, HD["z0"] - 5.0, M3["clearance_hole_d"], YF - 1, S["floor"] + 2))
    # --- Oeffnungen ---
    # C14 (hochkant) in der Rueckwand, Wand lokal auf panel_t abgedueunnt (von innen)
    x0, x1, y0, y1 = inlet_cut()
    m = m.cut(box(x0, x1, y0, y1, Z1 - W - 1, Z1 + 1))
    pw = (IN["frame"][1] if IN["vertical"] else IN["frame"][0]) / 2 + 3
    ph = (IN["frame"][0] if IN["vertical"] else IN["frame"][1]) / 2 + 3
    m = m.cut(box(IN["x"] - pw, min(IN["x"] + pw, X1 - W), IN["y"] - ph, IN["y"] + ph,
                  Z1 - W - 0.01, Z1 - IN["panel_t"]))
    # USB (Vorderwand)
    uw, uh = CT["usb_opening"]
    m = m.cut(box(CT["esp_x"] - uw / 2, CT["esp_x"] + uw / 2, CT["usb_y"] - uh / 2, CT["usb_y"] + uh / 2,
                  Z0 - 1, Z0 + W + 1).edges("|Z").fillet(2.0))
    # Lueftung: Boden vor und hinter dem Netzteil (Zuluft), Rueckwand oben (Abluft),
    # Vorderwand unten/oben (Steuerraum)
    xs = [-117.0 + 7.0 * i for i in range(28) if -117.0 + 7.0 * i < HD["x0"] - 4]
    feet_x = [f[0] for f in S["feet"]]
    m = m.cut(_slots_floor(_free_x(xs, [S["split_x"]] + feet_x, 4.0), PZ + 3.0, PSU["z0"] - 1.5))
    m = m.cut(_slots_floor(_free_x(xs, [S["split_x"]] + feet_x, 9.0), PSU["z1"] + 2.0, Z1 - W - 3.0))
    blk_x = [b[0] for b in lid_blocks()]
    m = m.cut(_slots_wall_z(_free_x(xs, blk_x + [S["split_x"]], 6.0), Z1 - W, -190.0, -178.0))
    xf = [-112.0 + 8.0 * i for i in range(19) if -112.0 + 8.0 * i < 60.0]
    m = m.cut(_slots_wall_z(_free_x(xf, [S["split_x"]] + blk_x, 6.0), Z0, YI + 3.0, YI + 13.0))
    m = m.cut(_slots_wall_z(_free_x(xf, [S["split_x"]] + blk_x, 6.0), Z0, -186.0, -178.0))
    return m


def hood_tab_x():
    return (102.0, 113.0)      # Laschen nicht unter den Plattenbloecken (x >= 121): Haube hebt senkrecht ab


def _joint_flanges(side):
    """Flansche an der Teilung: side -1 links (x -3..0), +1 rechts (0..3)."""
    sx = S["split_x"]
    xa, xb = (sx - 3.0, sx) if side < 0 else (sx, sx + 3.0)
    m = None
    for (wall, zc, ys) in joint_bolts():
        if wall == "trenn":
            f = box(xa, xb, YI, S["partition_top"], PZ + 2.0, PZ + 12.0)
        else:
            f = box(xa, xb, YI, YW, zc - 6.0, zc + 6.0)
        for y in ys:
            f = f.cut(xcyl(y, zc, M3["clearance_hole_d"], xa - 1, 5))
        m = f if m is None else m.union(f)
    return m


def tub_half(side):
    full = tub_full()
    sx = S["split_x"]
    if side < 0:
        m = full.intersect(box(X0 - 1, sx, YF - 1, YT + 1, Z0 - 1, Z1 + 1))
    else:
        m = full.intersect(box(sx, X1 + 1, YF - 1, YT + 1, Z0 - 1, Z1 + 1))
    return m.union(_joint_flanges(side))


# ---------------------------------------------------------------------------
# Deckel, Anschlussplatte, Haube, Fuss, Pruefteil
# ---------------------------------------------------------------------------

def lid():
    xr = PX0
    m = box(X0, xr, YW, YT, Z0, Z1)
    rh, rt = S["lid_rib_h"], S["lid_rib_t"]
    xa, xb = X0 + W + 10.0, xr - S["ledge_w"] - 2.0
    za, zb = Z0 + W + 10.0, Z1 - W - 10.0
    for x in S["lid_ribs_x"]:
        # Rippe ueber der Teilung endet vor den Teilungsflanschen (z = 40 / 252 +- 6)
        a, b = (Z0 + W + 16.0, Z1 - W - 16.0) if abs(x - S["split_x"]) < 4.0 else (za, zb)
        m = m.union(box(x - rt / 2, x + rt / 2, YW - rh, YW, a, b))
    for z in S["lid_ribs_z"]:
        m = m.union(box(xa, xb, YW - rh, YW, z - rt / 2, z + rt / 2))
    for (x, z) in damper_points():           # M5-Einsaetze fuer die Daempfer
        m = m.union(vcyl(x, z, 12.0, YW - rh, rh + 0.1)).cut(vcyl(x, z, 6.4, YT - 12.0, 13))
    for (x, z) in lid_blocks() + ledge_inserts():
        m = m.cut(vcyl(x, z, M3["clearance_hole_d"], YW - 1, S["lid_t"] + 2))
        m = m.cut(vcyl(x, z, 6.2, YT - 1.8, 2))
    # Schlitze: ueber dem Netzteilluefter (Ansaugung) und an der Hinterkante (Abluft)
    fx, fz = psu_fan()
    r = PSU["fan_d"] / 2.0 - 2
    for k in range(-4, 5):
        x = fx + 6.0 * k
        h = math.sqrt(max(r * r - (6.0 * k) ** 2, 0.0))
        if h > 8:
            m = m.cut(box(x - SLOT / 2, x + SLOT / 2, YW - 1, YT + 1, fz - h, fz + h).edges("|Y").fillet(1.49))
    for i in range(26):
        x = -115.0 + 7.0 * i
        if x > xr - S["ledge_w"] - 6 or any(abs(x - rx) < 4 for rx in S["lid_ribs_x"]):
            continue
        m = m.cut(box(x - SLOT / 2, x + SLOT / 2, YW - 1, YT + 1, 238.0, 252.0).edges("|Y").fillet(1.49))
    return m


def plate():
    ft, fd = S["plate_flange"]
    m = box(PX0, X1, YW, YT, Z0, Z1)
    m = m.union(box(PX0, PX0 + ft, YW - fd, YW, Z0 + W + 0.5, Z1 - W - 0.5))
    m = m.union(box(PX0 - S["ledge_w"], PX0 + 0.01, YW - 4.0, YW, Z0 + W + 0.5, Z1 - W - 0.5))   # Auflage Deckel
    for (x, z) in ledge_inserts():
        m = m.union(box(x - 3, x + 3, YW - 10.0, YW - 3.99, z - 5, z + 5))
    for (x, z) in ledge_inserts():
        m = m.cut(vcyl(x, z, M3["insert_hole_d"], YW - M3["insert_blind_depth"], M3["insert_blind_depth"] + 1))
    for (x, z) in plate_blocks():
        m = m.cut(vcyl(x, z, M3["clearance_hole_d"], YW - 1, S["lid_t"] + 2))
        m = m.cut(vcyl(x, z, 6.2, YT - 1.8, 2))
    # Steckverbinder
    xc = CN["x"]
    xt = CN["xt60"]
    m = m.cut(box(xc - xt["cut"][1] / 2, xc + xt["cut"][1] / 2, YW - 1, YT + 1,
                  xt["z"] - xt["cut"][0] / 2, xt["z"] + xt["cut"][0] / 2))
    for dz in (-xt["holes"] / 2, xt["holes"] / 2):
        m = m.cut(vcyl(xc, xt["z"] + dz, xt["hole_d"], YW - 1, S["lid_t"] + 2))
    m = m.cut(vcyl(xc, CN["gx12"]["z"], CN["gx12"]["d"], YW - 1, S["lid_t"] + 2))
    g = CN["gx16"]
    m = m.cut(vcyl(xc, g["z"], g["d"], YW - 1, S["lid_t"] - g["knockout"] + 1))      # Ausbrechscheibe oben
    m = m.cut(vcyl(xc, g["z"], g["d"] + 0.8, YT - g["knockout"] - 0.4, 0.4))          # Sollbruchrille
    # Kanal Sockel -> Ventilator: M3 + Mutter unter der Platte
    ax, fix, a0, y0 = DU["segments"][2]
    for (x, z) in duct_holes(ax, fix, a0):
        m = m.cut(vcyl(x, z, M3["clearance_hole_d"], YW - 1, S["lid_t"] + 2))
    return m


def hood():
    t = HD["t"]
    x0, z0, yt = HD["x0"], HD["z0"], HD["top"]
    xw, zw = X1 - W - 0.3, Z1 - W - 0.3
    ypsu = YI + PSU["size"][2]
    top = box(x0, xw, yt - t, yt, z0, zw)
    front = box(x0, xw, YI + 0.2, yt, z0, z0 + t)
    front = front.cut(box(x0 - 1, PSU["x1"] + 0.3, YI - 1, ypsu + 0.3, z0 - 1, z0 + t + 1))
    side = box(x0, x0 + t, ypsu + 0.2, yt, z0, zw)
    back = box(x0, PSU["x1"] + 0.3, YI + 0.2, yt, PSU["z1"] + 1.0, PSU["z1"] + 1.0 + t)
    m = top.union(front).union(side).union(back)
    for x in hood_tab_x():                    # Laschen am Boden, M3 + Mutter unter dem Boden
        tab = box(x - 5, x + 5, YI, YI + 2.5, z0 - 10.0, z0 + t)
        m = m.union(tab.cut(vcyl(x, z0 - 5.0, M3["clearance_hole_d"], YI - 1, 5)))
    for i in range(5):                        # Schlitze 3 mm (fingersicher)
        x = x0 + 12.0 + 8.0 * i
        m = m.cut(box(x - SLOT / 2, x + SLOT / 2, yt - t - 1, yt + 1, z0 + 8, z0 + 30).edges("|Y").fillet(1.49))
    return m


def foot():
    """Fuss TPU 68D, Koordinaten: Kontaktflaeche y = 0, Zapfen nach oben."""
    d, h = S["foot_d"], S["foot_h"]
    m = vcyl(0, 0, d, 0, h).edges(">Y").chamfer(1.0)
    pd, pl = S["foot_peg_d"], S["foot_peg_l"]
    peg = vcyl(0, 0, pd, h - 0.01, pl)
    for k in range(3):                         # Widerhaken
        y = h + 1.5 + 2.4 * k
        peg = peg.union(cq.Workplane("XY").add(cq.Solid.makeCone(pd / 2 + 0.35, pd / 2 - 0.2, 1.6,
                                                                  cq.Vector(0, y, 0), cq.Vector(0, 1, 0))))
    peg = peg.cut(vcyl(0, 0, 4.0, h + 1.0, pl))                      # federt beim Einstecken
    peg = peg.cut(box(-0.75, 0.75, h + 2.0, h + pl + 1, -pd, pd))
    m = m.union(peg)
    gw, gd = S["foot_texture"]
    n = int(d / 3.0) + 1
    for i in range(-n, n + 1):                 # Kreuzrillen in der Kontaktflaeche
        m = m.cut(box(i * 3.0 - gw / 2, i * 3.0 + gw / 2, -1, gd, -d, d))
        m = m.cut(box(-d, d, -1, gd, i * 3.0 - gw / 2, i * 3.0 + gw / 2))
    return m


def c14_test():
    """Pruefplatte mit dem C14-Ausschnitt in den Wanddicken test_t (liegend, y = Dicke)."""
    cw, ch = IN["cutout"]
    t = IN["cutout_tol"]
    fw, fh = IN["frame"]
    n = len(IN["test_t"])
    pitch = fw + 12.0
    L = n * pitch + 6.0
    H = fh + 22.0
    m = box(0, L, 0, 3.0, 0, H)
    for i, tt in enumerate(IN["test_t"]):
        xc = 3.0 + pitch * (i + 0.5)
        zc = H / 2.0 + 4.0
        m = m.cut(box(xc - fw / 2 - 3, xc + fw / 2 + 3, tt, 4.0, zc - fh / 2 - 3, zc + fh / 2 + 3))
        m = m.cut(box(xc - (cw + t) / 2, xc + (cw + t) / 2, -1, 4, zc - (ch + t) / 2, zc + (ch + t) / 2))
        for k in range(i + 1):                 # Kennung: 1/2/3 Punkte = 1,5/2,0/2,5 mm
            m = m.cut(vcyl(xc + (k - i / 2.0) * 5.0, 6.0, 2.5, 2.2, 2))
    return m


def masses_purchased():
    """Huellquader der Kaufteile im Sockel (fuer Baugruppe/Kollision)."""
    body, _ = inlet_body()
    x0, x1, y0, y1 = inlet_cut()
    fw, fh = IN["frame"]
    if IN["vertical"]:
        fw, fh = fh, fw
    return dict(
        netzteil=psu_box(),
        c14=body,
        c14_front=(IN["x"] - fw / 2, IN["x"] + fw / 2, IN["y"] - fh / 2, IN["y"] + fh / 2, Z1, Z1 + 4.0),
        lochraster=perf_box(),
        esp32=esp_box(),
        dcdc=dcdc_box(),
    )

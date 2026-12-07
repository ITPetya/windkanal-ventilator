"""Grundgestell Rev. 4: Lagen der Profile, Halter und Kanaele (Baugruppen-
koordinaten: Achse z, y nach oben, Bedienseite +x). Von den Bauteil-
skripten 21-27, der Baugruppe und dem Pruefskript gemeinsam genutzt."""
from params import parameters as P

F = P.FRAME
PR = F["profile"]
TOP = F["top_y"]                     # Oberkante aller Profile


def rails():
    """Laengsprofile (x-Mitte, z0, z1)."""
    return [(sx * F["rail_x"], F["z_front"], F["z_rear"]) for sx in (-1, 1)]


def crossbars():
    """Querprofile zwischen den Laengsprofilen (z-Mitte, x0, x1)."""
    xi = F["rail_x"] - PR / 2.0
    return [(z, -xi, xi) for z in F["crossbars_z"]]


def feet():
    return [(sx * F["rail_x"], z) for sx in (-1, 1) for z in (F["z_front"] + 25.0, F["z_rear"] - 25.0)]


def psu_box():
    """Netzteil: (x0, x1, y0, y1, z0, z1); liegt flach auf den Daempfer-Querprofilen."""
    L, W, H = F["psu"]
    x0, x1 = F["psu_x"]
    zc = P.STAND["damper_z_center"]
    return (x0, x1, TOP, TOP + H, zc - L / 2.0, zc + L / 2.0)


def psu_holder_z():
    return F["crossbars_z"][1:3]


def elec_box():
    bx, by, bz = F["box"]
    zc = P.STAND["damper_z_center"]
    return (F["box_x0"], F["box_x0"] + bx, TOP, TOP + by, zc - bz / 2.0, zc + bz / 2.0)


def estop_box():
    ex, ey, ez = F["estop"]
    x = F["rail_x"]
    return (x - ex / 2.0, x + ex / 2.0, TOP, TOP + ey, F["estop_z0"], F["estop_z0"] + ez)


def duct_segments():
    """Kabelkanal-Abschnitte: Liste (Achse, fest, von, bis) mit gleicher Laenge."""
    return F["ducts"]

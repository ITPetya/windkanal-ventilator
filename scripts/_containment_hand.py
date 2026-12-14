"""Containmentblech als Handkonstruktion (Rev. 8).

Liest konstruktion-hand/Containmentblech.stp (nur lesen, nichts aendern),
sortiert die Koerper in 2 Halbschalen, 6 Schrauben und 6 Muttern und legt
sie in Einbaulage: um die Achse um CONTAINMENT_HAND["rot_deg"] gedreht
(Laschen seitlich, im STEP oben/unten), nach hinten gegen den
Stuetzkegel des Rueckflansches geschoben (vorn bleibt Luft zur Schulter).

Genutzt von assembly.py (Baugruppe, Viewer) und vom Pruefskript.
"""
import pathlib
import functools
import cadquery as cq
from params import parameters as P

ROOT = pathlib.Path(__file__).resolve().parent.parent
CH = P.CONTAINMENT_HAND


@functools.lru_cache(maxsize=1)
def raw():
    """Koerper der STEP-Datei, sortiert: (schalen, schrauben, muttern)."""
    sh = cq.importers.importStep(str(ROOT / CH["file"]))
    shells, screws, nuts = [], [], []
    for s in sh.solids().vals():
        cyl = [f for f in s.Faces() if f.geomType() == "CYLINDER"]
        rads = [round(2 * f._geomAdaptor().Cylinder().Radius(), 2) for f in cyl]
        if s.Volume() > 1000.0:
            shells.append(s)
        elif CH["head_d"] in rads:
            screws.append(s)
        else:
            nuts.append(s)
    return shells, screws, nuts


def cone_start():
    """z, an dem der 45-Grad-Stuetzkegel des Rueckflansches am Gehaeuse (r = 79) beginnt
    (wie in 01_einlaufmodul.py)."""
    MF = P.MODULE_FLANGE
    rf = P.AXIAL["einlauf_rear_face"] - MF["thickness"]
    return rf - (MF["outer_d"] / 2.0 - P.CONTAINMENT_BLANK["od_casing"] / 2.0)


def z_offset():
    """Verschiebung in z: Das Blech wird nach hinten gegen den Stuetzkegel geschoben
    (Hinterkante innen = Kegelbeginn). Auf der Schulter (vorn) bliebe hinten 1 mm der
    Zugabe Laufrad + mittlere Sehne unbedeckt (109 mm Blech, 108 mm verlangt)."""
    zmax = max(s.BoundingBox().zmax for s in raw()[0])
    return cone_start() - zmax


def _place(solid):
    return solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), CH["rot_deg"]).translate(cq.Vector(0, 0, z_offset()))


def parts():
    """dict key -> cq.Workplane in Baugruppenkoordinaten."""
    shells, screws, nuts = raw()
    placed = [_place(s) for s in shells]
    placed.sort(key=lambda s: -s.Center().y)          # oben zuerst
    out = {"00_containment_oben": cq.Workplane("XY").add(placed[0]),
           "00_containment_unten": cq.Workplane("XY").add(placed[1]),
           "00_containment_schrauben": cq.Workplane("XY").add(cq.Compound.makeCompound([_place(s) for s in screws])),
           # Mutter im Modell ohne Gewinde: Schraubenschaft ausgeschnitten (sonst ueberlappen die Kaufteile im
           # eingebauten Zustand um das Gewindevolumen; die Blechteile selbst bleiben unveraendert)
           "00_containment_muttern": cq.Workplane("XY").add(cq.Compound.makeCompound(
               [_place(n).cut(cq.Compound.makeCompound([_place(s) for s in screws])) for n in nuts]))}
    return out


def measured():
    """Masse aus dem STEP (fuer den Vergleich mit CONTAINMENT_HAND)."""
    shells, screws, nuts = raw()
    r_in, r_out, holes = [], [], []
    for s in shells:
        for f in s.Faces():
            if f.geomType() != "CYLINDER":
                continue
            c = f._geomAdaptor().Cylinder()
            d = c.Axis().Direction()
            if abs(d.Z()) > 0.99 and c.Radius() > 50:
                (r_in if abs(c.Radius() - CH["id"] / 2) < 0.6 else r_out).append(c.Radius())
            elif abs(d.Z()) < 0.01 and c.Radius() < 3:
                holes.append(f.Center())
    bb = [s.BoundingBox() for s in shells]
    return dict(n_shells=len(shells), n_screws=len(screws), n_nuts=len(nuts),
                id=2 * min(r_in), od=2 * max(r_out) if r_out else None,
                width=max(b.zlen for b in bb), lug_r_out=max(max(abs(b.ymin), abs(b.ymax)) for b in bb),
                gap=2 * min(min(abs(b.xmin), abs(b.xmax)) for b in bb),
                n_holes=len(holes), hole_d=CH["hole_d"],
                vol_shell=[s.Volume() for s in shells],
                screw_len=max(max(s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen) for s in screws))


def fuge(e_max_j, re_mpa=None):
    """Teilfuge des geteilten Blechs (Rev. 8, grobe Handrechnung, keine Norm).

    Ein Bruchstueck drueckt das Blech hoechstens mit der Durchstanzkraft
    F_s = tau pi d t nach aussen; das um das Gehaeuse gelegte Band traegt
    das mit der Umfangskraft T = F_s/2 je Seite, also an jeder Teilfuge.
    Die Laschen sind um e (Mitte Blech -> Schraubenachse) aus der Kraftlinie
    versetzt und werden auf Biegung beansprucht: Fliessgelenk an der
    Biegekante, M_p = Re b t^2/4 je Lasche, zwei Laschen je Fuge ->
    T_p = 2 M_p / e. Ist T_p < T, oeffnen die Laschen plastisch und begrenzen
    damit die Schraubenkraft; die Arbeit 2 M_p phi nimmt Energie auf.
    Nachgewiesen wird: Schrauben und Kopf-/Mutterdurchzug halten die
    Fugenkraft, und selbst wenn die ganze Bruchstueckenergie in eine Fuge
    ginge, oeffnet sie sich nur wenige Millimeter. Ein Treffer genau auf den
    Spalt trifft die 4-mm-PETG-Wand des Einlaufmoduls dahinter."""
    import math
    CT = P.CONTAINMENT
    re = CH["re_mpa"] if re_mpa is None else re_mpa
    t, b, d_i = CH["t"], CH["width"], CT["impact_d"]
    f_s = CT["tau_mpa"] * math.pi * d_i * t
    t_max = f_s / 2.0
    e = CH["hole_r"] - (CH["id"] / 2.0 + t / 2.0)
    m_p = re * b * t ** 2 / 4.0                       # N mm je Lasche
    t_p = 2.0 * m_p / e
    k_v = 1.2                                         # Verfestigung (ANNAHME)
    k_u = 1.5                                         # ungleiche Verteilung auf die 3 Schrauben (ANNAHME)
    f_joint = min(t_max, k_v * t_p)
    f_screw = f_joint / CH["holes_per_lug"] * k_u
    f_y = CH["screw_rp_mpa"] * CH["screw_as"]
    f_pull = CT["tau_mpa"] * math.pi * CH["head_d"] * t   # Kopf bzw. Mutter zieht durch die Lasche
    phi = e_max_j * 1000.0 / (2.0 * m_p)              # rad, ganze Energie in einer Fuge
    ds = 2.0 * e * math.sin(min(phi, math.pi / 2))
    tau_petg, t_w = 20.0, P.CONTAINMENT["wall_min"]  # ANNAHME PETG gedruckt, Wand Einlaufmodul
    e_petg = tau_petg * math.pi * d_i * t_w * 2 * t_w / 1000.0
    return dict(f_s=f_s, t_max=t_max, e=e, m_p=m_p, t_p=t_p, k_v=k_v, k_u=k_u, f_joint=f_joint,
                f_screw=f_screw, f_y=f_y, f_pull=f_pull, sf_screw=min(f_y, f_pull) / f_screw,
                phi_deg=math.degrees(phi), ds=ds, re=re, e_max=e_max_j,
                tau_petg=tau_petg, t_w=t_w, e_petg=e_petg, sf_petg=e_petg / e_max_j)


def schraube():
    """Klemmlaenge und Ueberstand der M3 x 8 (Lasche + Spalt + Lasche + Mutter)."""
    grip = 2 * CH["t"] + CH["gap"]
    over = CH["screw_len"] - grip - CH["nut_h"]
    return dict(grip=grip, over=over, ok=over >= CH["thread_pitch"])

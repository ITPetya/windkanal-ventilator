# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Gemeinsame Geometriehilfen der Messeinrichtung.

Alle Maße in mm. Die Bauteilskripte bauen in **globalen** Koordinaten
(Konvention oben in params/parameters.py), damit die Baugruppe nur noch
vereinigt und das Prüfskript Durchdringungen direkt rechnen kann. Die
Druckausrichtung steht in docs/Montage.md, sie ist nicht in der Geometrie
abgebildet.
"""

import math
import pathlib
import sys

import cadquery as cq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from params import parameters as P      # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "out"


# ---------------------------------------------------------------------------
# Grundkörper
# ---------------------------------------------------------------------------
def quader(x0, x1, y0, y1, z0, z1):
    """Achsparalleler Quader aus zwei Eckpunkten, Reihenfolge beliebig."""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def kanal_innen(x0, x1, w=None, h=None, fase=None):
    """Strömungsquerschnitt als Körper (zum Abziehen), mit Eckfasen."""
    w = P.MS["w"] if w is None else w
    h = P.MS["h"] if h is None else h
    fase = P.MS["corner_chamfer"] if fase is None else fase
    k = quader(x0, x1, -w / 2.0, w / 2.0, -h / 2.0, h / 2.0)
    if fase:
        k = k.edges("|X").chamfer(fase)
    return k


def zylinder_x(x0, length, d, y=0.0, z=0.0):
    return (cq.Workplane("YZ").workplane(offset=x0)
            .center(y, z).circle(d / 2.0).extrude(length))


def zylinder_y(y0, length, d, x=0.0, z=0.0):
    return (cq.Workplane("XZ").workplane(offset=-y0)
            .center(x, z).circle(d / 2.0).extrude(-length))


def zylinder_z(z0, length, d, x=0.0, y=0.0):
    return (cq.Workplane("XY").workplane(offset=z0)
            .center(x, y).circle(d / 2.0).extrude(length))


def kapsel_yz(x_mitte, laenge, hoehe, y0, y1, z_mitte=0.0):
    """Kapselförmiges Loch durch eine Wand senkrecht zu Y: in der XZ-Ebene
    ein Rechteck mit zwei Halbkreisen an den X-Enden. Die runden Enden
    liegen in Druckrichtung X und sind deshalb stützfrei druckbar."""
    r = hoehe / 2.0
    gerade = max(0.0, laenge - hoehe)
    sk = (cq.Workplane("XZ")
          .center(x_mitte, z_mitte)
          .rect(gerade if gerade > 0 else 0.01, hoehe)
          .extrude(1))            # Platzhalter, wird unten ersetzt
    body = (cq.Workplane("XZ").workplane(offset=-y0)
            .center(x_mitte, z_mitte)
            .rect(max(gerade, 0.01), hoehe).extrude(-(y1 - y0)))
    for s in (-1, 1):
        body = body.union(
            cq.Workplane("XZ").workplane(offset=-y0)
            .center(x_mitte + s * gerade / 2.0, z_mitte)
            .circle(r).extrude(-(y1 - y0)))
    return body


# ---------------------------------------------------------------------------
# Verbindungselemente
# ---------------------------------------------------------------------------
def einsatzloch_z(z_face, nach_unten, x, y, d=None, tiefe=None):
    """Sackloch für einen M3-Gewindeeinsatz, von der Fläche z_face aus."""
    d = P.FASTENER_M3["insert_hole_d"] if d is None else d
    tiefe = P.FASTENER_M3["insert_blind_depth"] if tiefe is None else tiefe
    z0 = z_face - tiefe if nach_unten else z_face
    return zylinder_z(z0, tiefe, d, x, y)


def einsatzloch_x(x_face, nach_minus, y, z, d=None, tiefe=None):
    d = P.FASTENER_M3["insert_hole_d"] if d is None else d
    tiefe = P.FASTENER_M3["insert_blind_depth"] if tiefe is None else tiefe
    x0 = x_face - tiefe if nach_minus else x_face
    return zylinder_x(x0, tiefe, d, y, z)


def einsatzloch_y(y_face, nach_minus, x, z, d=None, tiefe=None):
    d = P.FASTENER_M3["insert_hole_d"] if d is None else d
    tiefe = P.FASTENER_M3["insert_blind_depth"] if tiefe is None else tiefe
    y0 = y_face - tiefe if nach_minus else y_face
    return zylinder_y(y0 if not nach_minus else y_face, tiefe, d, x, z)


def flanschlochkreis(rect, n=8):
    """Positionen der n Schrauben auf einem quadratischen Lochkreis
    (2 je Seite, symmetrisch). Rückgabe [(a, b)] in Flanschebene.

    Die Rechnung steht in `params.flanschloecher`, damit Zeichnung,
    Modell und Anforderungsliste nicht auseinanderlaufen koennen."""
    return P.flanschloecher(rect, n)


def dichtnut_quadrat(ebene_z, mitte_rect, w=None, d=None, nach_unten=False):
    """Umlaufende Dichtnut auf einer Fläche z = ebene_z, Nutmitte auf einem
    Quadrat der Kantenlänge mitte_rect."""
    w = P.SEAL["groove_w"] if w is None else w
    d = P.SEAL["groove_d"] if d is None else d
    z0 = ebene_z - d if not nach_unten else ebene_z
    aussen = quader(-(mitte_rect + w) / 2.0, (mitte_rect + w) / 2.0,
                    -(mitte_rect + w) / 2.0, (mitte_rect + w) / 2.0, z0, z0 + d)
    innen = quader(-(mitte_rect - w) / 2.0, (mitte_rect - w) / 2.0,
                   -(mitte_rect - w) / 2.0, (mitte_rect - w) / 2.0, z0, z0 + d)
    return aussen.cut(innen)


def dichtnut_quadrat_x(ebene_x, mitte_rect, w=None, d=None, nach_minus=True):
    """Dasselbe auf einer Fläche x = ebene_x (Flansche der Messstrecke)."""
    w = P.SEAL["groove_w"] if w is None else w
    d = P.SEAL["groove_d"] if d is None else d
    x0 = ebene_x - d if nach_minus else ebene_x
    aussen = quader(x0, x0 + d, -(mitte_rect + w) / 2.0, (mitte_rect + w) / 2.0,
                    -(mitte_rect + w) / 2.0, (mitte_rect + w) / 2.0)
    innen = quader(x0, x0 + d, -(mitte_rect - w) / 2.0, (mitte_rect - w) / 2.0,
                   -(mitte_rect - w) / 2.0, (mitte_rect - w) / 2.0)
    return aussen.cut(innen)


# ---------------------------------------------------------------------------
# Export und Bericht
# ---------------------------------------------------------------------------
def find_part(name):
    for p in P.PARTS:
        if p["name"] == name:
            return p
    raise KeyError(name)


def dateiname(part):
    return f"{part['nr']:03d}_{part['name']}_{part['process']}_{part['material']}_x{part['qty']}"


def export_part(solid, name, out_dir=None, suffix=""):
    part = find_part(name)
    out_dir = pathlib.Path(out_dir or (OUT / "parts"))
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = dateiname(part) + suffix
    step = out_dir / f"{stem}.step"
    stl = out_dir / f"{stem}.stl"
    cq.exporters.export(solid, str(step))
    cq.exporters.export(solid, str(stl), tolerance=P.MESH_STL["tolerance"],
                        angularTolerance=math.radians(P.MESH_STL["angular_deg"]))
    return step, stl


def kennzahlen(solid, name=""):
    """Kurzbericht eines Bauteils: gültig, Körperzahl, Maße, Volumen."""
    val = solid.val() if hasattr(solid, "val") else solid
    bb = val.BoundingBox()
    solids = solid.solids().vals() if hasattr(solid, "solids") else [val]
    return dict(name=name, valid=val.isValid(), n_solids=len(solids),
                bbox=(bb.xlen, bb.ylen, bb.zlen),
                bbmin=(bb.xmin, bb.ymin, bb.zmin),
                bbmax=(bb.xmax, bb.ymax, bb.zmax),
                volume=val.Volume(),
                masse_petg=val.Volume() * 1.27e-3,
                masse_pla=val.Volume() * 1.24e-3)


def bericht(solid, name):
    k = kennzahlen(solid, name)
    print(f"{name}: {k['bbox'][0]:.1f} x {k['bbox'][1]:.1f} x {k['bbox'][2]:.1f} mm, "
          f"V = {k['volume']/1000.0:.1f} cm3 ({k['masse_petg']:.0f} g PETG), "
          f"gueltig {k['valid']}, Koerper {k['n_solids']}")
    return k


def zungentasche(x_axis, z_face, nach_oben, extra=0.0):
    """Tasche für die Profilzunge in einer Endscheibe (Presssitz)."""
    lx, ty, hz = P.PROFIL["zunge"]
    pr = P.PROFIL["zunge_presse"] + extra
    x = x_axis + P.PROFIL["zunge_x"]
    z0 = z_face if nach_oben else z_face - hz
    return quader(x - (lx + pr) / 2, x + (lx + pr) / 2,
                  -(ty + pr) / 2, (ty + pr) / 2, z0, z0 + hz)


def klemmschlitz_z(x_axis, z0, z1, richtung=-1.0, bohrung_d=None):
    """Klemmschlitz einer Nabe plus Querloch für die Klemmschraube.
    richtung = -1: Schlitz nach -X."""
    E = P.ENDSCHEIBE
    w = E["hub_slot"]
    r = E["hub_r"]
    schlitz = quader(x_axis + (0.0 if richtung > 0 else -r), x_axis + (r if richtung > 0 else 0.0),
                     -w / 2, w / 2, z0, z1)
    x_s = x_axis + richtung * 10.0
    zm = (z0 + z1) / 2.0
    loch = zylinder_y(-12.0, 24.0, P.FASTENER_M3["clearance_hole_d"], x_s, zm)
    mutter = quader(x_s - 3.0, x_s + 3.0, -9.0, -6.2, zm - 2.8, zm + 2.8)
    return schlitz.union(loch).union(mutter)

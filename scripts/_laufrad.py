"""Rev. 11: einteiliges Laufrad 03 (Nabe + 9 Schaufeln in einem SLS-Teil, PA12).

Anlass: Pruefstueck 13 (Schwalbenschwanz-Nut, SLS) - Spiel am offenen Nutende 0,33-0,40 mm, Nut
trichterfoermig, Fuss kippelt; mit viel Kraft laesst sich die Plattform 1,2-1,3 mm nach aussen ziehen.
Die Fliehkraft (ca. 80 N je Schaufel) wuerde das Spitzenspiel 0,75 mm aufbrauchen. Entscheidung: Rotor
einteilig; die Schaufel-Nut-Verbindung (bis Rev. 10: 03 Nabe + 04 Schaufeln) entfaellt.

Geometrie:
- Schaufeln wie bisher (B-Spline-Loft durch die 5 Auslegungsschnitte, Spitze auf r = D_TIP_BLADE/2),
  gestapelt wie bisher (z_stack in Nabenkoordinaten), direkt auf dem Nabenzylinder r = D_HUB/2.
- Wurzelkehle Radius LR.fillet_r als eigener Loft aus versetzten Profilen (die OCC-Verrundung der
  Verschneidungskante Loft/Zylinder liefert hier ungueltige Koerper). Je Hoehe h ueber der Nabe wird das
  Profil um d(h) = rf - sqrt(rf^2 - (rf - h)^2) nach aussen versetzt (Kreisbogen tangential an Nabe und
  Schaufel); die Schnittdaten werden zwischen Naben- und zweitem Auslegungsschnitt linear interpoliert.
- Nabe: Zylinder wie bisher (Laenge, Bohrung fuer den Zapfen des Rotoradapters, vorn Spinnerbund mit
  3 radialen Einsaetzen, hinten 3 axiale Einsaetze fuer 05) - Anschluss 05 unveraendert.
- Erleichterung: je Schaufel eine Tasche von hinten (offen -> Entpulvern), Rippen mittig zwischen den
  Schaufeln, Augen um die hinteren Einsaetze, vorn massiv (Spinnerbund). Ohne Nuten kann die Tasche
  weiter nach aussen reichen (Aussenhaut LR.skin).
"""
import math

import numpy as np
import cadquery as cq

from params import parameters as P
from params import profil
from scripts._geom_utils import (
    blade_loft, annulus_solid, annular_sector, section_wire, bolt_circle_positions, radial_holes,
)

LR = P.LAUFRAD
NB = P.NABE
FAST = P.FASTENER_M3
SC = P.SPIGOT_COVER
R_HUB = P.D_HUB / 2.0
R_TIP = LR["d_tip"] / 2.0         # Rev. 11 Zusatz: aus der gemessenen Bohrung 01 (Auslegung D_TIP_BLADE 148,5)
R_SPIGOT = R_HUB - P.SPINNER["wall"] - SC["clearance_dia"] / 2.0


# --------------------------------------------------------------------------- Schaufel
def airfoil():
    """Schaufelblatt (Schaufel auf +X, Stapelpunkt z = 0), von r_hub - 1 bis zur Spitze."""
    blade = blade_loft(P.rotor_sections(), r_in=R_HUB - 3.0, r_out=R_TIP + 2.5)
    return blade.intersect(annulus_solid(R_HUB - 1.0, R_TIP))


def _section_at(r):
    """Schnittdaten bei r zwischen Naben- und zweitem Schnitt, linear interpoliert."""
    s0, s1 = P.rotor_sections()[0], P.rotor_sections()[1]
    f = (r - s0[0]) / (s1[0] - s0[0])
    return tuple(a + f * (b - a) for a, b in zip(s0, s1))


def _offset(pts, d):
    """Profilpunkte (s, z) um d nach aussen versetzen (Winkelhalbierende, an Ecken begrenzt)."""
    pts = np.asarray(pts)
    n = len(pts)
    area = 0.5 * np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
    sgn = 1.0 if area > 0 else -1.0
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]

        def nrm(a, b):
            t = (b - a) / np.linalg.norm(b - a)
            return sgn * np.array([t[1], -t[0]])
        n1, n2 = nrm(p0, p1), nrm(p1, p2)
        b = (n1 + n2) / np.linalg.norm(n1 + n2)
        out.append(tuple(p1 + b * d / max(float(np.dot(b, n1)), 0.3)))
    return out


def fillet_d(h, rf=None):
    rf = LR["fillet_r"] if rf is None else rf
    if h <= 0.0:
        return rf
    if h >= rf:
        return 0.0
    return rf - math.sqrt(rf ** 2 - (rf - h) ** 2)


FILLET_H = (0.0, 0.08, 0.2, 0.35, 0.55, 0.8, 1.0)     # Anteile von rf


def root_fillet():
    """Wurzelkehle (Schaufel auf +X, Stapelpunkt z = 0): gestufter Loft (ruled) durch versetzte Profile.
    Die Profile sind zwischen Naben- und zweitem Auslegungsschnitt linear interpoliert; der Spline-Loft des
    Blatts weicht davon am oberen Kehlenrand um weniger als die SLS-Toleranz ab (Pruefskript misst den
    Versatz, uebergang_kehle())."""
    rf = LR["fillet_r"]
    foil = airfoil().val()

    def area_blatt(r):
        return foil.intersect(annulus_solid(r - 0.05, r + 0.05).val()).Volume() / 0.1

    def prof(r, d, inside=1.0):
        _, c, k1, k2, tc, tte = _section_at(max(r, R_HUB))
        pts = np.asarray(profil.stacked_section(c, k1, k2, tc, tte, 60))
        # flaechengleich zum tatsaechlichen Blattschnitt (der Spline-Loft weicht an der Nabe vom
        # Auslegungsprofil ab), Skalierung um den Flaechenschwerpunkt (= Stapelpunkt, 0/0)
        a_ref = 0.5 * abs(np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1]))
        k = math.sqrt(area_blatt(min(max(r, R_HUB + 0.06), R_HUB + rf + 0.3)) / a_ref)
        return _offset(pts * k * inside, d)
    ws = [section_wire(R_HUB - 3.0, prof(R_HUB, rf), planar=True),
          section_wire(R_HUB - 0.8, prof(R_HUB, rf))]
    for f in FILLET_H:
        h = f * rf
        ws.append(section_wire(R_HUB + h, prof(R_HUB + h, fillet_d(h, rf))))
    # oben taucht die Kehle sauber in das Blatt ein (Profil 8 % kleiner), statt tangential auszulaufen:
    # fast deckungsgleiche Flaechen machen die Booleschen Operationen unzuverlaessig
    ws[-1] = section_wire(R_HUB + rf, prof(R_HUB + rf, 0.0, LR["fillet_top_inside"]))
    ws.append(section_wire(R_HUB + rf + 0.3, prof(R_HUB + rf + 0.3, 0.0, LR["fillet_top_inside"])))
    ws.append(section_wire(R_HUB + rf + 3.0, prof(R_HUB + rf + 3.0, 0.0, LR["fillet_top_inside"]), planar=True))
    s = cq.Solid.makeLoft(ws, ruled=True)
    assert s.isValid() and s.Volume() > 0, "Wurzelkehle: Loft ungueltig"
    return s.intersect(annulus_solid(R_HUB - 0.5, R_HUB + rf + 0.2).val())


def uebergang_kehle():
    """Mittlerer Versatz Kehle/Blatt am oberen Kehlenrand (mm): Mehrflaeche des Schnitts mit Kehle
    gegenueber dem Blatt allein, geteilt durch den Profilumfang. Rueckgabe dict(r, versatz_mm, ...)."""
    rf = LR["fillet_r"]
    foil = airfoil().val()
    full = blade()
    out = []
    for h in (0.7 * rf, 0.9 * rf, rf + 0.1):
        r0, r1 = R_HUB + h - 0.1, R_HUB + h + 0.1
        a_f = full.intersect(annulus_solid(r0, r1).val()).Volume() / 0.2
        a_b = foil.intersect(annulus_solid(r0, r1).val()).Volume() / 0.2
        _, c, k1, k2, tc, tte = _section_at(R_HUB + h)
        pts = np.asarray(profil.stacked_section(c, k1, k2, tc, tte, 60))
        umf = float(np.sum(np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1)))
        soll = umf * fillet_d(h, rf)
        out.append(dict(h=h, a_blatt=a_b, a_mit=a_f, soll=soll, versatz=max(0.0, (a_f - a_b - soll) / umf)))
    return out


def blade():
    """Schaufelblatt mit Wurzelkehle (ein Koerper), Schaufel auf +X, Stapelpunkt z = 0."""
    b = airfoil().val().fuse(root_fillet(), tol=LR["fuse_tol"])
    assert len(b.Solids()) == 1 and b.isValid(), "Schaufel mit Kehle: kein einzelner gueltiger Koerper"
    return b


# --------------------------------------------------------------------------- Nabe
def pocket_geometry():
    r_in = NB["bore_d"] / 2.0 + NB["pocket_wall_bore"]
    r_out = R_HUB - LR["skin"]
    return dict(r_in=r_in, r_out=r_out, z0=NB["pocket_front"], z1=NB["length"])


def pockets():
    """Je Schaufel eine Tasche von hinten (unter der Schaufel), Rippen mittig zwischen den Schaufeln,
    Augen um die 3 hinteren Einsaetze (wie die Nabe bis Rev. 10)."""
    g = pocket_geometry()
    pitch = 360.0 / P.Z_ROTOR
    bolt_angles = [(NB["bolt_start_deg"] + 360.0 * k / NB["adapter_bolt_count"]) % 360.0
                   for k in range(NB["adapter_bolt_count"])]
    r_bolt = NB["adapter_bolt_pcd"] / 2.0
    out = None
    for i in range(P.Z_ROTOR):
        a_c = pitch * i
        lo, hi = a_c - pitch / 2.0, a_c + pitch / 2.0

        def half_gap(ang_rib):
            near_bolt = any(abs(((ang_rib - b) + 180.0) % 360.0 - 180.0) < 1e-6 for b in bolt_angles)
            w = NB["pocket_boss_d"] if near_bolt else NB["pocket_rib"]
            rr = g["r_in"] if not near_bolt else max(g["r_in"], r_bolt - NB["pocket_boss_d"] / 2.0)
            return math.degrees((w / 2.0) / rr)
        sec = annular_sector(g["r_in"], g["r_out"], lo + half_gap(lo), hi - half_gap(hi),
                             g["z0"], g["z1"] - g["z0"] + 1.0)
        out = sec if out is None else out.union(sec)
    return out


def hub():
    length = NB["length"]
    model = cq.Workplane("XY").circle(R_HUB).circle(NB["bore_d"] / 2.0).extrude(length)
    return model


def hub_cuts():
    """Spinnerbund vorn, Einsatzbohrungen, Erleichterungstaschen."""
    start = NB["bolt_start_deg"]
    length = NB["length"]
    bund = cq.Workplane("XY").workplane(offset=-1.0).circle(R_HUB + 5.0).circle(R_SPIGOT).extrude(SC["length"] + 1.0)
    c1 = radial_holes(SC["screw_count"], R_SPIGOT, FAST["insert_blind_depth"],
                      FAST["insert_hole_d"], SC["length"] / 2.0, start_deg=start)
    c2 = (cq.Workplane("XY").workplane(offset=length - FAST["insert_blind_depth"])
          .pushPoints(bolt_circle_positions(NB["adapter_bolt_count"], NB["adapter_bolt_pcd"], start))
          .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"] + 1.0))
    return bund.union(c1).union(c2).union(pockets())


def build():
    """Laufrad in Nabenkoordinaten (z = 0 Nabenvorderseite, Stroemung +Z), Schaufel 1 auf +X."""
    b = blade().translate(cq.Vector(0, 0, NB["z_stack"]))
    blades = [b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * i / P.Z_ROTOR) for i in range(P.Z_ROTOR)]
    # erst die Nabe fertig schneiden (Taschen, Bund, Bohrungen liegen alle innerhalb r_hub - skin bzw.
    # vor den Schaufeln), dann die Schaufeln anfuegen
    model = hub().cut(hub_cuts()).val().fuse(*blades, tol=LR["fuse_tol"])
    assert len(model.Solids()) == 1 and model.isValid(), "Laufrad: kein einzelner gueltiger Koerper"
    return cq.Workplane("XY").add(model.Solids()[0])

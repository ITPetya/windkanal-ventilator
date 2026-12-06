"""
Wiederverwendbare Geometrie-Hilfsfunktionen fuer die Bauteilskripte.

Alle Funktionen arbeiten in mm. Winkel-Parameter in Grad.
"""

import math
import cadquery as cq


def airfoil_profile_points(chord_mm: float, t_over_c: float, camber_deg: float,
                            n_per_side: int = 16):
    """Kreisbogen-Sehnenlinie + parabolische (bikonvexe) Dickenverteilung.

    Siehe Auslegungsbericht Abschnitt 6: Profilfamilie fuer niedrige
    Reynoldszahlen, gut SLS-druckbar. Rueckgabe: geschlossene Punktliste
    (x,y), x=0 an der Vorderkante (LE), x=chord an der Hinterkante (TE),
    Sehne zentriert um x=0 (x in [-chord/2, chord/2]) fuer symmetrische
    radiale Stapelung ("Mid-Chord-Stacking").
    """
    c = chord_mm
    t_max = t_over_c * c
    cam = math.radians(max(camber_deg, 0.01))  # Division durch 0 vermeiden

    # Kreisbogenradius aus Sehnenlaenge und Umlenkwinkel (voller Bogenwinkel = camber_deg)
    R = c / (2.0 * math.sin(cam / 2.0))
    half_c = c / 2.0
    y_edge = math.sqrt(max(R * R - half_c * half_c, 0.0))

    def camber_line(x_from_le):
        xc = x_from_le - half_c
        return math.sqrt(max(R * R - xc * xc, 0.0)) - y_edge

    def thickness(x_from_le):
        f = x_from_le / c
        return 4.0 * t_max * f * (1.0 - f)

    upper = []
    lower = []
    for i in range(n_per_side + 1):
        x = c * i / n_per_side
        yc = camber_line(x)
        th = thickness(x)
        upper.append((x - half_c, yc + th / 2.0))
        lower.append((x - half_c, yc - th / 2.0))

    pts = upper + list(reversed(lower[1:-1]))
    return pts


def rotated_profile_points(chord_mm, t_over_c, camber_deg, stagger_deg, n_per_side=16):
    """Profilpunkte, um den Staffelungswinkel (von der Axialrichtung aus) gedreht.

    Lokales (c, t) -> (a, b) mit a = c*sin(stagger) + t*cos(stagger)
    (Umfangsrichtung), b = c*cos(stagger) - t*sin(stagger) (Axialrichtung).
    """
    pts = airfoil_profile_points(chord_mm, t_over_c, camber_deg, n_per_side)
    s = math.radians(stagger_deg)
    sin_s, cos_s = math.sin(s), math.cos(s)
    return [(c_ * sin_s + t_ * cos_s, c_ * cos_s - t_ * sin_s) for c_, t_ in pts]


def loft_blade(stations, radii_mm, n_per_side=16):
    """Lofted Schaufel/Leitschaufel-Solid aus einer Liste von Station-Objekten
    (mit .chord_rotor/.stagger_rotor_deg/.camber_rotor_deg oder die
    Stator-Entsprechungen - der Aufrufer uebergibt bereits die passenden
    (chord, stagger, camber)-Tripel) und zugehoerigen Radien.

    stations: Liste von (chord_mm, stagger_deg, camber_deg)
    radii_mm: Liste gleicher Laenge, aufsteigende Radien (erste = Nabe)
    Rueckgabe: cq.Workplane mit dem gelofteten Solid, Nabenschnitt bei X=radii[0].
    """
    assert len(stations) == len(radii_mm)
    wp = cq.Workplane("YZ")
    prev_r = 0.0
    for (chord, stagger, camber), r in zip(stations, radii_mm):
        pts = rotated_profile_points(chord, t_over_c=0.09, camber_deg=camber, stagger_deg=stagger,
                                      n_per_side=n_per_side)
        wp = wp.workplane(offset=(r - prev_r)).polyline(pts).close()
        prev_r = r
    return wp.loft(combine=True)


def dovetail_foot_solid(r_hub_mm, neck_width, base_width, neck_height,
                         length, overlap=1.0):
    """Schwalbenschwanz-Fuss, axial (lokale Z-Richtung) extrudiert.

    Querschnitt in der (radial=X, umfangs=Y)-Ebene: schmal (neck_width) am
    Hals bei X=r_hub, breit (base_width) an der Basis bei
    X=r_hub-neck_height. `overlap` verlaengert den Hals geringfuegig ueber
    r_hub hinaus, damit die Vereinigung mit dem Schaufelblatt garantiert
    ueberlappt.
    """
    pts = [
        (overlap, -neck_width / 2.0),
        (overlap, neck_width / 2.0),
        (-neck_height, base_width / 2.0),
        (-neck_height, -base_width / 2.0),
    ]
    plane = cq.Plane(origin=(r_hub_mm, 0, -length / 2.0), normal=(0, 0, 1), xDir=(1, 0, 0))
    return cq.Workplane(plane).polyline(pts).close().extrude(length)


def dovetail_slot_cutter(r_hub_mm, neck_width, base_width, neck_height,
                          length, clearance_per_side):
    """Negativform (Nut) fuer dovetail_foot_solid, mit Spielpassung je Seite
    und etwas Ueberlaenge radial nach aussen, damit der Schnitt die
    Nabenaussenfläche sicher durchdringt (offenes Nutende)."""
    pts = [
        (3.0, -(neck_width / 2.0 + clearance_per_side)),
        (3.0, neck_width / 2.0 + clearance_per_side),
        (-neck_height - clearance_per_side, base_width / 2.0 + clearance_per_side),
        (-neck_height - clearance_per_side, -(base_width / 2.0 + clearance_per_side)),
    ]
    plane = cq.Plane(origin=(r_hub_mm, 0, -length / 2.0), normal=(0, 0, 1), xDir=(1, 0, 0))
    return cq.Workplane(plane).polyline(pts).close().extrude(length)


def bolt_circle_positions(n: int, pcd_mm: float, start_deg: float = 0.0):
    """Liste (x,y) der Schraubenpositionen auf einem Lochkreis."""
    r = pcd_mm / 2.0
    pts = []
    for i in range(n):
        a = math.radians(start_deg + 360.0 * i / n)
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def add_base_chamfer(wp: cq.Workplane, chamfer_mm: float) -> cq.Workplane:
    """Elefantenfuss-Fase an der untersten Kante (Z=0) eines stehend
    gedruckten Rotationsteils. Erwartet, dass die unterste Kante die
    kleinste Z-Koordinate aller Kanten ist."""
    try:
        return wp.edges("<Z").chamfer(chamfer_mm)
    except Exception:
        return wp


def tube(outer_d, inner_d, length, origin_z=0.0):
    """Hohlzylinder entlang Z, von origin_z bis origin_z+length."""
    return (cq.Workplane("XY").workplane(offset=origin_z)
            .circle(outer_d / 2.0).circle(inner_d / 2.0).extrude(length))


def bolt_holes_cut(wp_target, n, pcd, hole_d, z0, depth, start_deg=0.0):
    """Schneidet n Bohrungen Ø hole_d auf Lochkreis pcd in wp_target, von z0
    aus depth in +Z gebohrt (depth kann negativ sein fuer -Z-Richtung)."""
    pts = bolt_circle_positions(n, pcd, start_deg)
    cutter = (cq.Workplane("XY").workplane(offset=min(z0, z0 + depth))
              .pushPoints(pts).circle(hole_d / 2.0).extrude(abs(depth)))
    return wp_target.cut(cutter)


def flange_disk(outer_d, bore_d, thickness, n_bolts, pcd, hole_d,
                 origin_z=0.0, start_deg=0.0):
    """Flanschscheibe (Ring) mit Schraubenbohrungen, origin_z..origin_z+thickness."""
    disk = (cq.Workplane("XY").workplane(offset=origin_z)
            .circle(outer_d / 2.0).circle(bore_d / 2.0).extrude(thickness))
    return bolt_holes_cut(disk, n_bolts, pcd, hole_d, origin_z, thickness, start_deg)


def spigot_male(d, depth, origin_z, bore_d=0.0):
    """Zentrierbund (Vaterteil): Ring-Vorsprung Aussendurchmesser d ab origin_z."""
    wp = cq.Workplane("XY").workplane(offset=origin_z).circle(d / 2.0)
    if bore_d > 0:
        wp = wp.circle(bore_d / 2.0)
    return wp.extrude(depth)


def spigot_female_cut(wp_target, d_clearance, depth, origin_z):
    """Schneidet die Zentrierbund-Aufnahme (Mutterteil) mit Durchmesserspiel."""
    cutter = cq.Workplane("XY").workplane(offset=origin_z).circle(d_clearance / 2.0).extrude(depth)
    return wp_target.cut(cutter)


def export_part(solid, out_dir, filename_stem):
    """Exportiert ein Solid als STEP und fein vernetztes STL (siehe
    Lastenheft: Sehnenabweichung <=0.01 mm, Winkel <=0.5 Grad, Einheit mm)."""
    import pathlib
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    step_path = out_dir / f"{filename_stem}.step"
    stl_path = out_dir / f"{filename_stem}.stl"
    cq.exporters.export(solid, str(step_path))
    cq.exporters.export(solid, str(stl_path), tolerance=0.01, angularTolerance=0.5)
    return step_path, stl_path


def part_filename_stem(part: dict) -> str:
    """Dateiname nach Muster Nr_Bauteil_Verfahren_Werkstoff_Anzahl."""
    return f"{part['nr']:02d}_{part['name']}_{part['process']}_{part['material']}_x{part['qty']}"


def find_part(parts, name):
    for p in parts:
        if p["name"] == name:
            return p
    raise KeyError(name)


def load_part_module(script_path):
    """Laedt ein Bauteilskript (Dateiname beginnt mit Ziffern, daher kein
    regulaerer Modulname) als Python-Modul, ohne dessen __main__-Block
    auszufuehren (der Export passiert hier nicht automatisch)."""
    import importlib.util
    import pathlib
    script_path = pathlib.Path(script_path)
    spec = importlib.util.spec_from_file_location(script_path.stem, script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

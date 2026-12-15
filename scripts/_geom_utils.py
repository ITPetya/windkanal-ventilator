"""
Wiederverwendbare Geometrie-Hilfsfunktionen fuer die Bauteilskripte.

Alle Funktionen arbeiten in mm. Winkel-Parameter in Grad.
"""

import math
import cadquery as cq


def section_wire(r_mm, pts_sz, z_offset=0.0, planar=False):
    """Profilschnitt auf dem Zylinder Radius r: (s, z) -> (r cos(s/r),
    r sin(s/r), z). Ein Spline laeuft von der Hinterkante ueber die runde
    Nase zurueck zur Hinterkante, eine Gerade schliesst die (endlich dicke)
    Hinterkante. Ergebnis: glatte Flaeche ohne Facetten.
    planar=True: Schnitt in der Ebene x = r (nur fuer die Loft-Endschnitte,
    die anschliessend weggeschnitten werden - ebene Endschnitte sind noetig,
    damit der Loft ein geschlossener, gueltiger Volumenkoerper wird)."""
    if planar:
        pts3 = [cq.Vector(r_mm, s, z + z_offset) for s, z in pts_sz]
    else:
        pts3 = [cq.Vector(r_mm * math.cos(s / r_mm), r_mm * math.sin(s / r_mm), z + z_offset)
                for s, z in pts_sz]
    spline = cq.Edge.makeSpline(pts3)
    te = cq.Edge.makeLine(pts3[-1], pts3[0])
    return cq.Wire.assembleEdges([spline, te])


def blade_loft(sections, r_in, r_out, n_profile=60):
    """Gelofteter Schaufel-Solid (B-Spline-Flaechen) durch Zylinderschnitte.

    sections: Liste (r, chord, kappa1, kappa2, t/c, t_te), aufsteigende r,
              Winkel vorzeichenbehaftet (siehe params/profil.py).
    r_in/r_out: Schnitte werden mit den Daten des ersten/letzten Schnitts bis
              zu diesen Radien verlaengert (ebene Endschnitte x = r_in bzw.
              x = r_out); der Aufrufer schneidet anschliessend mit exakten
              Zylindern auf die gewuenschten Radien zurueck.
    """
    from params import profil
    secs = list(sections)
    ext = [(r_in,) + tuple(secs[0][1:])] + secs + [(r_out,) + tuple(secs[-1][1:])]
    wires = []
    for i, (r, c, k1, k2, tc, tte) in enumerate(ext):
        pts = profil.stacked_section(c, k1, k2, tc, tte, n_profile)
        wires.append(section_wire(r, pts, planar=(i == 0 or i == len(ext) - 1)))
    solid = cq.Solid.makeLoft(wires, ruled=False)
    assert solid.isValid(), "Schaufel-Loft ist kein gueltiger Volumenkoerper"
    return cq.Workplane("XY").add(solid)


def annulus_solid(r_in, r_out, z0=-500.0, length=1000.0):
    """Exakter Kreisring (Zylinderflaechen) fuer den Beschnitt von Schaufeln."""
    return (cq.Workplane("XY").workplane(offset=z0)
            .circle(r_out).circle(r_in).extrude(length))


def sector_prism(phi_min_deg, phi_max_deg, r_big, z0, length):
    """Keil (radiale Ebenen bei phi_min/phi_max) entlang Z."""
    n = max(2, int(abs(phi_max_deg - phi_min_deg) / 5.0) + 2)
    pts = [(0.0, 0.0)]
    for i in range(n + 1):
        a = math.radians(phi_min_deg + (phi_max_deg - phi_min_deg) * i / n)
        pts.append((r_big * math.cos(a), r_big * math.sin(a)))
    return (cq.Workplane("XY").workplane(offset=z0).polyline(pts).close()
            .extrude(length))


def annular_sector(r_in, r_out, phi_min_deg, phi_max_deg, z0, length):
    """Kreisringsektor: Zylinderflaechen innen/aussen, radiale Seitenflaechen."""
    ring = annulus_solid(r_in, r_out, z0, length)
    wedge = sector_prism(phi_min_deg, phi_max_deg, 2.5 * r_out, z0 - 1.0, length + 2.0)
    return ring.intersect(wedge)


def revolve_profile(pts_rz, segments=None):
    """Rotationskoerper um Z aus einem geschlossenen (r, z)-Linienzug ->
    exakte Zylinder-/Kegel-/Kreisringflaechen."""
    wp = cq.Workplane("XZ").polyline(pts_rz).close()
    return wp.revolve(360.0, (0, 0, 0), (0, 1, 0))


def revolve_spline_shell(r_base, length, wall, direction=+1, ring_len=6.0, shape="ellipse"):
    """Duennwandige, glatte Rotations-Verkleidung (Spinner/Heckkegel).

    Kontur = Spline, tangential an den Nabenzylinder bei (r_base, z = 0),
    Spitze bei z = direction*length; um Z rotiert -> SurfaceOfRevolution,
    jeder Querschnitt ist ein exakter Kreis.
      shape="ellipse":  Ellipsenviertel (stumpfe, runde Nase - Spinner)
      shape="parabola": r = R*(1-(z/L)^2), schlanker Abstroemkegel
    Innenkontur um `wall` versetzt. Auf der Gegenseite (z von 0 bis
    -direction*ring_len) ein zylindrischer Ring gleicher Wandstaerke, der
    ueber den Zentrierbund der Nabe geschoben und radial verschraubt wird.
    """
    d = direction
    r_end = 1.0   # Kontur endet bei r = 1 mm, kleine ebene Stirnflaeche
    # (eine bis auf die Achse laufende Rotationsflaeche hat einen entarteten
    # Pol, an dem die feine Vernetzung haengen bleibt)

    def contour(rb, L, n=40):
        if shape == "ellipse":
            t_end = math.acos(r_end / rb)
            return [(rb * math.cos(t_end * i / n), L * math.sin(t_end * i / n))
                    for i in range(n + 1)]
        f_end = math.sqrt(1.0 - r_end / rb)
        return [(rb * (1.0 - (f_end * i / n) ** 2), L * f_end * i / n) for i in range(n + 1)]

    L_in = length - wall * (1.0 if shape == "ellipse" else 2.5)
    outer = contour(r_base, length)
    inner = contour(r_base - wall, L_in)
    o_edge = cq.Edge.makeSpline([cq.Vector(x, 0, d * z) for x, z in outer])
    i_edge = cq.Edge.makeSpline([cq.Vector(x, 0, d * z) for x, z in reversed(inner)])
    zo, zi = outer[-1][1], inner[-1][1]
    p_ir = cq.Vector(r_base - wall, 0, -d * ring_len)
    p_or = cq.Vector(r_base, 0, -d * ring_len)
    wire = cq.Wire.assembleEdges([
        o_edge,
        cq.Edge.makeLine(cq.Vector(r_end, 0, d * zo), cq.Vector(0, 0, d * zo)),
        cq.Edge.makeLine(cq.Vector(0, 0, d * zo), cq.Vector(0, 0, d * zi)),
        cq.Edge.makeLine(cq.Vector(0, 0, d * zi), cq.Vector(r_end, 0, d * zi)),
        i_edge,
        cq.Edge.makeLine(cq.Vector(r_base - wall, 0, 0), p_ir),
        cq.Edge.makeLine(p_ir, p_or),
        cq.Edge.makeLine(p_or, cq.Vector(r_base, 0, 0))])
    face = cq.Face.makeFromWires(wire)
    solid = cq.Solid.revolve(face, 360.0, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
    return cq.Workplane("XY").add(solid)


def radial_holes(n, r_outer, depth, d, z, start_deg=0.0, countersink_d=None):
    """n radiale Bohrungen (von aussen nach innen) auf Hoehe z; optional mit
    90-Grad-Senkung fuer Senkkopfschrauben."""
    cut = None
    for i in range(n):
        a = start_deg + 360.0 * i / n
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        pl = cq.Plane(origin=(r_outer * ux, r_outer * uy, z), xDir=(0, 0, 1),
                      normal=(-ux, -uy, 0))
        c = cq.Workplane(pl).workplane(offset=-1.0).circle(d / 2.0).extrude(depth + 1.0)
        if countersink_d:
            rk = countersink_d / 2.0 + 0.5
            k = cq.Solid.makeCone(rk, 0.0, rk, cq.Vector((r_outer + 0.5) * ux, (r_outer + 0.5) * uy, z),
                                  cq.Vector(-ux, -uy, 0))
            c = c.union(cq.Workplane("XY").add(k))
        cut = c if cut is None else cut.union(c)
    return cut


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


def export_stl(shape, path, tolerance, angular_deg):
    """STL mit ABSOLUTER Sehnenabweichung (mm) und Winkeltoleranz (Grad).
    Hinweis: cq.exporters.export() rechnet die Toleranz standardmaessig
    RELATIV zur Kantenlaenge (relative=True) und den Winkel im Bogenmass -
    das ergab in Rev. 1 Sehnenfehler bis 0,6 mm (30-Ecke statt Kreisen)."""
    s = shape.val() if isinstance(shape, cq.Workplane) else shape
    s.exportStl(str(path), tolerance, math.radians(angular_deg), False, False, True)


def export_part(solid, out_dir, filename_stem):
    """Exportiert ein Solid als STEP und fein vernetztes STL (Lastenheft:
    Sehnenabweichung <= 0,01 mm, Winkel <= 0,5 Grad, Einheit mm)."""
    import pathlib
    from params import parameters as P
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    step_path = out_dir / f"{filename_stem}.step"
    stl_path = out_dir / f"{filename_stem}.stl"
    cq.exporters.export(solid, str(step_path))
    export_stl(solid, stl_path, P.MESH_STL["tolerance"], P.MESH_STL["angular_deg"])
    return step_path, stl_path


def part_filename_stem(part: dict) -> str:
    """Dateiname nach Muster Nr_Bauteil_Verfahren_Werkstoff_Anzahl."""
    from params import parameters as P
    return f"{P.nr_txt(part['nr'])}_{part['name']}_{part['process']}_{part['material']}_x{part['qty']}"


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

"""Design-Review: misst die aerodynamisch und fertigungstechnisch relevanten
Ist-Werte direkt an der erzeugten Geometrie (nicht an den Eingabeparametern)
und schaetzt die erreichbare Druckerhoehung am Auslegungspunkt ab.

Gemessen bzw. berechnet werden:
  1. Rotor und Stator je Schnitt: Sehne, Solidity, Staffelung, Woelbung,
     Metallwinkel - aus Zylinderschnitten der Schaufel-Solids
     (BRepAlgoAPI_Section mit Zylinder r = const, abgewickelt auf (r*phi, z)).
     Dazu die Auslegungs-Diffusionszahl nach Lieblein und das
     de-Haller-Verhaeltnis mit der gemessenen Solidity.
  2. Vorzeichen-/Orientierungspruefung: passt der Stator-Eintrittswinkel zur
     Drallrichtung, die der Rotor erzeugt?
  3. Spitzenspiel in der Baugruppe: exakter Minimalabstand (BRepExtrema)
     jeder Schaufel zum Gehaeuse, plus Verlauf entlang der Spitzensehne.
  4. Spalt Schaufelwurzel/Nabenoberflaeche an Vorder- und Hinterkante.
  5. Rundheit: STEP (Flaechentypen, Knickwinkel zwischen Teilflaechen),
     STL und GLB (n-Eck-Zahl und Sehnenfehler der Kanalbohrung,
     Sehnenfehler gegen das exakte BREP).
  6. Leistungsnachrechnung: Abstroemwinkel aus Metallwinkel + Minderumlenkung
     (Carter) bzw. Einzelprofiltheorie, Eulerarbeit, Inzidenz- und
     Restdrallverluste -> nutzbare Totaldruckerhoehung bei Q = 0,30 m^3/s.

Aufruf:  python scripts/design_review.py [ausgabe.json]
"""
import sys
import json
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import numpy as np
import cadquery as cq
import trimesh
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepGProp import BRepGProp_Face
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.BRep import BRep_Tool
from OCP.gp import gp_Pnt, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.TopoDS import TopoDS

from params import parameters as P
from scripts._geom_utils import load_part_module
from scripts import assembly as asm_mod

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
RHO = P.RHO_LUFT

# ---------------------------------------------------------------------------
# Geometrie-Hilfen
# ---------------------------------------------------------------------------


def _wp_shape(x):
    return x.val() if isinstance(x, cq.Workplane) else x


def cylinder_section_points(shape, r, n_per_edge=400):
    """Schnitt des Solids mit dem Zylinder Radius r (Achse Z) ->
    Punktwolke (s = r*phi, z) in mm."""
    shape = _wp_shape(shape)
    cyl = cq.Solid.makeCylinder(r, 1000.0, cq.Vector(0, 0, -500.0))
    face = [f for f in cyl.Faces() if f.geomType() == "CYLINDER"][0]
    sec = BRepAlgoAPI_Section(shape.wrapped, face.wrapped)
    sec.Build()
    edges = cq.Shape.cast(sec.Shape()).Edges()
    pts = []
    for e in edges:
        for t in np.linspace(0.0, 1.0, n_per_edge):
            p = e.positionAt(t)
            pts.append((r * math.atan2(p.y, p.x), p.z))
    return np.array(pts)


def profile_metrics(pts):
    """Sehne, Staffelung, Metallwinkel, Woelbung aus einer abgewickelten
    Profil-Punktwolke. Winkel vorzeichenbehaftet, von der Achse (+z) zur
    Umfangsrichtung (+s) gemessen, Grad."""
    # Vorder-/Hinterkante = am weitesten voneinander entfernte Punkte
    sub = pts[:: max(1, len(pts) // 1500)]
    d = np.linalg.norm(sub[:, None, :] - sub[None, :, :], axis=2)
    i, j = np.unravel_index(np.argmax(d), d.shape)
    a, b = sub[i], sub[j]
    le, te = (a, b) if a[1] < b[1] else (b, a)
    chord_vec = te - le
    chord = float(np.linalg.norm(chord_vec))
    ex = chord_vec / chord
    ey = np.array([ex[1], -ex[0]])  # Normale
    loc = np.c_[(pts - le) @ ex, (pts - le) @ ey]
    xs = np.linspace(0.04, 0.96, 47) * chord
    camber_y, thick = [], []
    for x in xs:
        m = np.abs(loc[:, 0] - x) < chord * 0.012
        if m.sum() < 2:
            camber_y.append(np.nan); thick.append(np.nan); continue
        yu, yl = loc[m, 1].max(), loc[m, 1].min()
        camber_y.append(0.5 * (yu + yl)); thick.append(yu - yl)
    camber_y = np.array(camber_y); thick = np.array(thick)
    ok = ~np.isnan(camber_y)
    # Mittellinie mit Polynom 3. Grades glaetten, Steigung an LE/TE
    coef = np.polyfit(xs[ok] / chord, camber_y[ok] / chord, 3)
    dcoef = np.polyder(coef)
    slope_le = np.polyval(dcoef, 0.0)
    slope_te = np.polyval(dcoef, 1.0)

    def global_angle(slope):
        v = ex * 1.0 + ey * slope
        return math.degrees(math.atan2(v[0], v[1]))

    stagger = math.degrees(math.atan2(ex[0], ex[1]))
    k1, k2 = global_angle(slope_le), global_angle(slope_te)
    return dict(chord=chord, stagger=stagger, kappa1=k1, kappa2=k2,
                camber=k1 - k2, max_camber_rel=float(np.nanmax(np.abs(camber_y)) / chord),
                t_max=float(np.nanmax(thick)), t_over_c=float(np.nanmax(thick) / chord),
                t_le=float(thick[ok][0]), t_te=float(thick[ok][-1]))


def min_distance(a, b):
    ext = BRepExtrema_DistShapeShape(_wp_shape(a).wrapped, _wp_shape(b).wrapped)
    ext.Perform()
    return ext.Value(), ext.PointOnShape1(1), ext.PointOnShape2(1)


def mesh_of(shape, tol=0.005, ang=0.05):
    vs, fs = _wp_shape(shape).tessellate(tol, ang)
    return np.array([(v.x, v.y, v.z) for v in vs]), np.array(fs)


# ---------------------------------------------------------------------------
# Leistungsnachrechnung je Schnitt
# ---------------------------------------------------------------------------


def carter_deviation(theta_deg, kappa2_deg, sigma):
    """Minderumlenkung nach Carter fuer Kreisbogenprofile (a/c = 0,5)."""
    m = 0.23 + abs(kappa2_deg) / 500.0
    return m * abs(theta_deg) / math.sqrt(sigma)


def isolated_airfoil_dcu(U, ca, xi_m, theta_m, sigma, k_lift=0.9, cl_max=1.0):
    """Einzelprofil (Profiltheorie duenner Profile): C_L = k*2pi*(alpha + theta/2),
    tan(b1) - tan(b2) = sigma*C_L/(2 cos bm). Liefert erreichtes dCu."""
    tb1 = U / ca
    b2 = math.atan(tb1)
    for _ in range(200):
        tbm = 0.5 * (tb1 + math.tan(b2))
        bm = math.atan(tbm)
        alpha = bm - math.radians(xi_m)
        cl = min(k_lift * 2 * math.pi * (alpha + math.radians(theta_m) / 2.0), cl_max)
        tb2 = tb1 - sigma * cl / (2.0 * math.cos(bm))
        b2_new = math.atan(tb2)
        if abs(b2_new - b2) < 1e-9:
            break
        b2 = 0.5 * b2 + 0.5 * b2_new
    return ca * (tb1 - math.tan(b2)), cl


def trapz_r2(radii_mm, values):
    """Flaechengewichteter Mittelwert ueber den Ringquerschnitt (Trapez in r^2)."""
    r2 = np.array(radii_mm) ** 2
    v = np.array(values)
    return float(np.trapezoid(v, r2) / (r2[-1] - r2[0]))


# ---------------------------------------------------------------------------
# Hauptprogramm
# ---------------------------------------------------------------------------


def _geom_rows(solid, radii_meas, Z):
    rows = []
    for r in radii_meas:
        pts = cylinder_section_points(solid, r)
        g = profile_metrics(pts)
        g["r"] = r
        g["sigma"] = Z * g["chord"] / (2 * math.pi * r)
        rows.append(g)
    return rows


def aero_review():
    ml = P.MEANLINE
    st = ml.stations
    ca = ml.ca
    r_hub = P.D_HUB / 2.0
    r_tip = P.D_TIP_BLADE / 2.0

    m04 = load_part_module(SCRIPTS / "_schaufel_rotor_rev10.py")   # Rev. 11: Blattgeometrie unveraendert
    stator_script = next(f for f in (SCRIPTS / "_stator_heck.py", SCRIPTS / "06_stator_heckmodul.py",
                                     SCRIPTS / "07_statormodul.py") if f.exists())   # Rev. 11: Geometrie 06A/06B
    m07 = load_part_module(stator_script)
    blade = m04.build()
    vane = m07.vane_solid()

    # Messradien: Auslegungsschnitte, an Nabe/Spitze leicht nach innen
    # versetzt, damit der Zylinder die Wurzel-/Spitzenflaeche nicht tangiert.
    radii = [s.r_mm for s in st]
    # Innere Schnitte um 0,2 mm versetzt: genau auf einer Loft-Schnittkurve
    # liefert der Zylinderschnitt sonst Teilkanten (Rev. 5: Sehne 20,6 statt 34,6 mm).
    meas = [r + 0.2 for r in radii]
    meas[0] = r_hub + 1.5
    meas[-1] = r_tip - 0.3

    rot = _geom_rows(blade, meas, P.Z_ROTOR)
    sta = _geom_rows(vane, meas, P.Z_STATOR)

    # Drehrichtung: aus der Parameterdatei, sonst "best case" aus der
    # Rotorgeometrie (Rotor-Eintrittsmetallwinkel zeigt gegen die Drehrichtung).
    rot_sign = getattr(P, "ROTATION_SIGN", None)
    rot_sign_source = "Parameterdatei"
    if rot_sign is None:
        rot_sign = -int(np.sign(rot[len(rot) // 2]["kappa1"]))
        rot_sign_source = "nicht festgelegt - aus Rotorgeometrie abgeleitet (guenstigster Fall)"

    eta_h = P.ETA_GITTER
    h_span = r_tip - r_hub
    d_eta_gap = 2.0 * P.TIP_CLEARANCE / h_span   # ~2 % Wirkungsgrad je 1 % Spalt/Schaufelhoehe

    out_rows = []
    for s, gr, gs in zip(st, rot, sta):
        U, dcu = s.U, s.dCu
        ca1, ca2, ca3 = s.ca1, s.ca2, s.ca3   # Rev. 5: radiales Gleichgewicht
        ca = ca1
        # --- Rotor, Betragskonvention (Winkel positiv gegen Drehrichtung) ---
        sg = -rot_sign
        k1, k2, xi = sg * gr["kappa1"], sg * gr["kappa2"], sg * gr["stagger"]
        th = k1 - k2
        beta1 = math.degrees(math.atan(U / ca))
        beta2_soll = math.degrees(math.atan((U - dcu) / ca2))
        W1 = math.hypot(U, ca)
        W2_soll = math.hypot(U - dcu, ca2)
        dh = W2_soll / W1
        D = 1 - dh + dcu / (2 * gr["sigma"] * W1)
        inc_r = beta1 - k1
        dev_r = carter_deviation(th, k2, gr["sigma"])
        beta2_ist = k2 + math.copysign(dev_r, th)
        dcu_carter = U - ca2 * math.tan(math.radians(beta2_ist))
        dcu_iso, cl_iso = isolated_airfoil_dcu(U, ca, xi, th, gr["sigma"])
        # Bewertung: bei kleiner Solidity Einzelprofil, bei grosser Gitter
        wgt = min(max((gr["sigma"] - 0.5) / 0.5, 0.0), 1.0)
        dcu_ist = wgt * dcu_carter + (1 - wgt) * dcu_iso
        cl_req = 2.0 / gr["sigma"] * (U / ca - (U - dcu) / ca2) * math.cos(
            math.atan(0.5 * (U / ca + (U - dcu) / ca2)))

        # --- Stator (Betragskonvention: positiv in Drallrichtung) ---
        k1s, k2s, xis = rot_sign * gs["kappa1"], rot_sign * gs["kappa2"], rot_sign * gs["stagger"]
        ths = k1s - k2s
        alpha2_ist = math.degrees(math.atan(dcu_ist / ca2))
        alpha2_soll = math.degrees(math.atan(dcu / ca2))
        C2_soll = math.hypot(ca2, dcu)
        dh_s = ca3 / C2_soll
        D_s = 1 - dh_s + dcu / (2 * gs["sigma"] * C2_soll)
        inc_s = alpha2_ist - k1s
        dev_s = carter_deviation(ths, k2s, gs["sigma"])
        alpha3 = k2s + math.copysign(dev_s, ths)
        cu3 = ca3 * math.tan(math.radians(alpha3))
        C2_ist = math.hypot(ca2, dcu_ist)

        w_ist = U * dcu_ist
        dp_euler = RHO * (eta_h - d_eta_gap) * w_ist
        dp_inc_r = 0.5 * RHO * (W1 * math.sin(math.radians(inc_r))) ** 2
        dp_inc_s = 0.5 * RHO * (C2_ist * math.sin(math.radians(inc_s))) ** 2
        dp_swirl = 0.5 * RHO * cu3 ** 2
        dp_net = dp_euler - dp_inc_r - dp_inc_s - dp_swirl

        out_rows.append(dict(
            r=s.r_mm, r_meas=gr["r"], U=U, dCu_soll=dcu,
            rotor=dict(chord=gr["chord"], sigma=gr["sigma"], stagger=xi, camber=th,
                       kappa1=k1, kappa2=k2, t_over_c=gr["t_over_c"], t_le=gr["t_le"],
                       t_te=gr["t_te"], max_camber_rel=gr["max_camber_rel"],
                       beta1=beta1, beta2_soll=beta2_soll, incidence=inc_r,
                       deviation=dev_r, beta2_ist=beta2_ist, de_haller=dh, lieblein_D=D,
                       cl_required=cl_req, dCu_carter=dcu_carter, dCu_einzelprofil=dcu_iso,
                       dCu_ist=dcu_ist),
            stator=dict(chord=gs["chord"], sigma=gs["sigma"], stagger=xis, camber=ths,
                        kappa1=k1s, kappa2=k2s, t_over_c=gs["t_over_c"], t_le=gs["t_le"],
                        t_te=gs["t_te"], alpha2_soll=alpha2_soll, alpha2_ist=alpha2_ist,
                        incidence=inc_s, deviation=dev_s, alpha3=alpha3, cu3=cu3,
                        de_haller=dh_s, lieblein_D=D_s,
                        orientation_ok=bool(np.sign(k1s) == 1 and abs(inc_s) < 12.0)),
            w_ist=w_ist, w_soll=U * dcu, dp_euler=dp_euler, dp_inc_rotor=dp_inc_r,
            dp_inc_stator=dp_inc_s, dp_restdrall=dp_swirl, dp_net=dp_net,
        ))

    hub_twist = out_rows[0]["rotor"]["stagger"] - out_rows[-1]["rotor"]["stagger"]
    hub_twist_s = out_rows[0]["stator"]["stagger"] - out_rows[-1]["stator"]["stagger"]
    rs = [r["r"] for r in out_rows]
    perf = dict(
        q=P.Q_DESIGN, n=P.N_RPM_DESIGN, ca=ca,
        eta_h=eta_h, d_eta_spalt=d_eta_gap,
        w_soll=trapz_r2(rs, [r["w_soll"] for r in out_rows]),
        w_ist=trapz_r2(rs, [r["w_ist"] for r in out_rows]),
        dp_euler=trapz_r2(rs, [r["dp_euler"] for r in out_rows]),
        dp_inc_rotor=trapz_r2(rs, [r["dp_inc_rotor"] for r in out_rows]),
        dp_inc_stator=trapz_r2(rs, [r["dp_inc_stator"] for r in out_rows]),
        dp_restdrall=trapz_r2(rs, [r["dp_restdrall"] for r in out_rows]),
        dp_net=trapz_r2(rs, [r["dp_net"] for r in out_rows]),
        dp_soll=P.DP_T_DESIGN,
    )
    return dict(rotation_sign=rot_sign, rotation_source=rot_sign_source,
                z_rotor=P.Z_ROTOR, z_stator=P.Z_STATOR,
                gcd=math.gcd(P.Z_ROTOR, P.Z_STATOR),
                twist_rotor=hub_twist, twist_stator=hub_twist_s,
                stations=out_rows, performance=perf)


def _find(info, key):
    for p in info["parts"]:
        if p["key"] == key:
            return p
    return None


def placed_of(part):
    return asm_mod.place(part["raw_shape"], part["z"], do_flip=part["flip"], rot_z=part["rot_z"])


def blades_placed():
    """Rev. 11: Schaufeln des einteiligen Laufrads (Blatt + Wurzelkehle aus scripts/_laufrad.py) in Einbaulage,
    je Schaufel (Winkel, Workplane) - fuer Spitzenspiel und Nachbarschaufel-Abstand."""
    from scripts import _laufrad as LRD
    b = cq.Workplane("XY").add(LRD.blade().translate(cq.Vector(0, 0, P.NABE["z_stack"])))
    out = []
    for i in range(P.Z_ROTOR):
        ang = 360.0 * i / P.Z_ROTOR
        out.append((ang, asm_mod.place(b, P.AXIAL["nabe_front"], rot_z=ang)))
    return out


def clearance_review(info):
    casing_part = _find(info, "01_einlaufmodul")
    casing = placed_of(casing_part)
    r_hub = P.D_HUB / 2.0
    r_bore = P.DUCT_ID / 2.0
    per_blade = []
    along = None
    root_gaps = []
    for ang, b in blades_placed():
        p = dict(angle_deg=ang)
        d, _, _ = min_distance(b, casing)
        per_blade.append(dict(angle=p["angle_deg"], min_clearance=d))
        V, _ = mesh_of(b, tol=0.003, ang=0.03)
        r = np.hypot(V[:, 0], V[:, 1])
        if along is None:
            tipm = r > (P.D_TIP_BLADE / 2.0 - 1.0)
            z = V[tipm, 2]; rr = r[tipm]
            z0, z1 = z.min(), z.max()
            along = []
            for k, f in enumerate([0.0, 0.25, 0.5, 0.75, 1.0]):
                zc = z0 + f * (z1 - z0)
                m = np.abs(z - zc) < max(0.4, 0.04 * (z1 - z0))
                along.append(dict(pos=["Vorderkante", "25 %", "50 %", "75 %", "Hinterkante"][k],
                                  clearance=float(r_bore - rr[m].max())))
        # Spalt Schaufelwurzel / Nabenoberflaeche an Vorder- und Hinterkante
        band = (r > r_hub - 0.01) & (r < r_hub + 5.0)
        Vb, rb = V[band], r[band]
        gaps = []
        for zsel in (Vb[:, 2].min(), Vb[:, 2].max()):
            m = np.abs(Vb[:, 2] - zsel) < 0.3
            gaps.append(float(max(0.0, rb[m].min() - r_hub)))
        root_gaps.append(gaps)
    root_gaps = np.array(root_gaps)
    return dict(per_blade=per_blade, along_tip=along,
                min=min(x["min_clearance"] for x in per_blade),
                max=max(x["min_clearance"] for x in per_blade),
                soll=P.TIP_CLEARANCE,
                root_gap_le=float(root_gaps[:, 0].max()),
                root_gap_te=float(root_gaps[:, 1].max()))


def interface_review(info):
    """Kraftschluss Laufrad, Flanschanlage, Nabenkontur, Motor-Freigang."""
    res = {}
    pk = {p["key"]: p for p in info["parts"]}
    k03 = next((k for k in ("03_laufrad", "03_nabe") if k in pk), None)
    if k03 and "05_rotoradapter" in pk:
        n_s, r_s = placed_of(pk[k03]), placed_of(pk["05_rotoradapter"])
        res["abstand_rotoradapter_nabe"] = min_distance(n_s, r_s)[0]
        res["ueberdeckung_rotoradapter_nabe_mm3"] = _wp_shape(n_s).intersect(_wp_shape(r_s)).Volume()
    k06 = next((k for k in ("06A_statorstueck", "06_stator_heckmodul") if k in pk), None)
    if "01_einlaufmodul" in pk and k06:
        res["abstand_flansch_einlauf_stator"] = min_distance(
            placed_of(pk["01_einlaufmodul"]), placed_of(pk[k06]))[0]
    # Nabenkontur: Laenge, auf der bei r = r_Nabe - 0,5 mm kein Bauteil liegt
    r_t = P.D_HUB / 2.0 - 0.5
    inner = []
    for p in info["parts"]:
        if p.get("purchased"):
            continue
        sh = _wp_shape(placed_of(p))
        inner.append((sh, sh.BoundingBox()))
    z0 = info.get("nabe_front", info.get("nabe_offset"))
    z1 = info.get("stator_hub_rear", info.get("hub_rear"))
    step = 0.25
    free, z = 0.0, z0 + step / 2
    angles = [math.radians(a) for a in (10.0, 100.0, 190.0, 280.0)]
    while z < z1:
        covered = False
        for a in angles:
            pt = cq.Vector(r_t * math.cos(a), r_t * math.sin(a), z)
            if any(bb.zmin <= z <= bb.zmax and sh.isInside(pt, 1e-4) for sh, bb in inner):
                covered = True
                break
        if not covered:
            free += step
        z += step
    res["freie_nabenkontur_laenge"] = free
    if "00_motor_glocke" in pk:
        bell = placed_of(pk["00_motor_glocke"])
        worst = min(min_distance(bell, placed_of(p))[0] for p in info["parts"]
                    if not p.get("rotating"))
        res["motorglocke_min_abstand_stehend"] = worst
    return res


def roundness_review(info):
    """STEP: Flaechentypen + Knickwinkel; STL/GLB: n-Eck der Bohrung und
    Sehnenfehler gegen das exakte BREP."""
    out = {"step": {}, "stl": {}, "glb": {}}
    parts_dir = ROOT / "out" / "parts"
    for f in sorted(parts_dir.glob("*.step")):
        shp = cq.importers.importStep(str(f)).val()
        types = {}
        for fc in shp.Faces():
            types[fc.geomType()] = types.get(fc.geomType(), 0) + 1
        edges_t = {}
        for e in shp.Edges():
            edges_t[e.geomType()] = edges_t.get(e.geomType(), 0) + 1
        out["step"][f.stem] = dict(faces=types, edges=edges_t,
                                   max_kink_deg=_max_smooth_kink(shp))
    for f in sorted(parts_dir.glob("*.stl")):
        stem = f.stem
        m = trimesh.load(str(f))
        step = cq.importers.importStep(str(parts_dir / f"{stem}.step")).val()
        out["stl"][stem] = _mesh_quality(m, step)
    glb_dir = ROOT / "web" / "assets" / "glb"
    for p in info["parts"]:
        g = glb_dir / f"{p['key']}.glb"
        if not g.exists() or (p.get("is_blade") and not p["key"].endswith("_1")):
            continue
        sc = trimesh.load(str(g))
        m = sc.to_geometry() if hasattr(sc, "to_geometry") else sc
        out["glb"][p["key"]] = _mesh_quality(m, _wp_shape(placed_of(p)))
        out["glb"][p["key"]]["has_normals"] = _glb_has_normals(g)
    return out


def _glb_has_normals(path):
    import struct
    data = open(path, "rb").read()
    jlen = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + jlen])
    return all("NORMAL" in pr["attributes"] for me in js.get("meshes", []) for pr in me["primitives"])


def _max_smooth_kink(shp, limit_deg=30.0):
    """Groesster Knickwinkel zwischen zwei benachbarten Flaechen, der kleiner
    als limit_deg ist (also keine gewollte Kante, sondern eine Facette)."""
    emap = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shp.wrapped, TopAbs_EDGE, TopAbs_FACE, emap)
    worst = 0.0
    n_kinks = 0
    for i in range(1, emap.Extent() + 1):
        faces = list(emap.FindFromIndex(i))
        if len(faces) != 2:
            continue
        edge = cq.Edge(TopoDS.Edge_s(emap.FindKey(i)))
        p = edge.positionAt(0.5)
        normals = []
        for fsh in faces:
            fc = cq.Face(TopoDS.Face_s(fsh))
            try:
                normals.append(fc.normalAt(p))
            except Exception:
                normals = []
                break
        if len(normals) != 2:
            continue
        ang = math.degrees(normals[0].getAngle(normals[1]))
        if 0.05 < ang < limit_deg:
            n_kinks += 1
            worst = max(worst, ang)
    return dict(max_deg=worst, count=n_kinks)


def _mesh_quality(m, brep_shape, n_sample=600):
    """n-Eck der groessten Kreisbohrung (Schnitt in Bauteilmitte) und
    Sehnenfehler (Abstand Dreiecksmittelpunkt -> exaktes BREP)."""
    res = dict(triangles=int(len(m.faces)))
    zmid = 0.5 * (m.bounds[0][2] + m.bounds[1][2])
    # Kreis-Kontur: Schnitt in Bauteilmitte; Ring = Segmente, deren Endpunkte
    # alle (fast) denselben Radius haben und die den ganzen Umfang abdecken.
    # Aequivalente n-Eck-Zahl aus dem groessten Sehnenfehler: n = pi/acos(r_mid/R).
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, zmid])
    if len(segs):
        r_end = np.hypot(segs[:, :, 0], segs[:, :, 1])
        r_seg = r_end.max(axis=1)
        best = None
        for R0 in np.unique(np.round(r_seg, 0)):
            sel = np.abs(r_seg - R0) < 0.75
            if sel.sum() < 6 or np.ptp(r_end[sel]) > 0.02 * R0 + 0.05:
                continue
            ang = np.sort(np.arctan2(segs[sel][:, :, 1], segs[sel][:, :, 0]).ravel())
            if np.max(np.diff(np.r_[ang, ang[0] + 2 * np.pi])) > 0.6:
                continue  # kein geschlossener Vollkreis
            if best is None or R0 > best:
                best = R0
        if best is not None:
            sel = np.abs(r_seg - best) < 0.75
            R = float(r_end[sel].max())
            mids = segs[sel].mean(axis=1)
            r_mid = float(np.hypot(mids[:, 0], mids[:, 1]).min())
            res["kreis_radius"] = R
            res["kreis_sehnenfehler"] = R - r_mid
            res["kreis_n_eck"] = int(round(math.pi / math.acos(min(r_mid / R, 1 - 1e-12))))
    rng = np.random.default_rng(1)
    idx = rng.choice(len(m.faces), size=min(n_sample, len(m.faces)), replace=False)
    cents = m.triangles_center[idx]
    devs = []
    for c in cents:
        v = BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float, c))).Vertex()
        ext = BRepExtrema_DistShapeShape(v, brep_shape.wrapped)
        ext.Perform()
        devs.append(ext.Value())
    devs = np.array(devs)
    res["sehnenfehler_max"] = float(devs.max())
    res["sehnenfehler_p95"] = float(np.percentile(devs, 95))
    return res


def main(out_path=None):
    print("Aerodynamik ...", flush=True)
    aero = aero_review()
    print("Baugruppe ...", flush=True)
    _, info = asm_mod.main()
    print("Spitzenspiel ...", flush=True)
    clr = clearance_review(info)
    print("Schnittstellen ...", flush=True)
    itf = interface_review(info)
    print("Rundheit STEP/STL/GLB ...", flush=True)
    rnd = roundness_review(info)
    result = dict(aero=aero, clearance=clr, interfaces=itf, roundness=rnd)
    print_summary(result)
    if out_path:
        pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w") as f:
            json.dump(result, f, indent=1, ensure_ascii=False, default=float)
        print(f"\nErgebnis gespeichert: {out_path}")
    return result


def print_summary(r):
    a = r["aero"]
    print(f"\nDrehrichtung: {a['rotation_sign']:+d} ({a['rotation_source']})")
    print(f"Z_Rotor = {a['z_rotor']}, Z_Stator = {a['z_stator']}, ggT = {a['gcd']}")
    hdr = (" r   |  c    sigma  xi    theta  k1     k2    |  i     dev   D     dH    "
           "CLreq  dCu soll/ist")
    print("\nROTOR\n" + hdr)
    for s in a["stations"]:
        ro = s["rotor"]
        print(f"{s['r']:5.1f}|{ro['chord']:5.1f} {ro['sigma']:5.2f} {ro['stagger']:5.1f} "
              f"{ro['camber']:5.1f} {ro['kappa1']:6.1f} {ro['kappa2']:6.1f}| {ro['incidence']:5.1f} "
              f"{ro['deviation']:5.1f} {ro['lieblein_D']:5.3f} {ro['de_haller']:5.3f} "
              f"{ro['cl_required']:5.2f}  {s['dCu_soll']:5.2f}/{ro['dCu_ist']:5.2f}")
    print(f"Verwindung Rotor (Staffelung Nabe - Spitze): {a['twist_rotor']:.1f} Grad")
    print("\nSTATOR\n r   |  c    sigma  xi    theta  k1     k2    |  i     dev   D     dH   alpha3 Orient.")
    for s in a["stations"]:
        so = s["stator"]
        print(f"{s['r']:5.1f}|{so['chord']:5.1f} {so['sigma']:5.2f} {so['stagger']:5.1f} "
              f"{so['camber']:5.1f} {so['kappa1']:6.1f} {so['kappa2']:6.1f}| {so['incidence']:5.1f} "
              f"{so['deviation']:5.1f} {so['lieblein_D']:5.3f} {so['de_haller']:5.3f} "
              f"{so['alpha3']:6.1f} {'OK' if so['orientation_ok'] else 'FALSCH'}")
    pf = a["performance"]
    print(f"\nLEISTUNG bei Q = {pf['q']} m3/s, n = {pf['n']:.0f} 1/min:")
    print(f"  Eulerarbeit soll/ist: {pf['w_soll']:.1f} / {pf['w_ist']:.1f} J/kg")
    print(f"  rho*eta*w: {pf['dp_euler']:.1f} Pa, Inzidenzverlust Rotor {pf['dp_inc_rotor']:.1f} Pa, "
          f"Stator {pf['dp_inc_stator']:.1f} Pa, Restdrall {pf['dp_restdrall']:.1f} Pa")
    print(f"  => nutzbare Totaldruckerhoehung ca. {pf['dp_net']:.0f} Pa (Soll {pf['dp_soll']:.0f} Pa)")
    c = r["clearance"]
    print(f"\nSPITZENSPIEL (Soll {c['soll']} mm): je Schaufel " +
          ", ".join(f"{x['angle']:.0f}°: {x['min_clearance']:.3f}" for x in c["per_blade"]))
    print("  entlang Spitze: " + ", ".join(f"{x['pos']}: {x['clearance']:.3f}" for x in c["along_tip"]))
    print(f"  Spalt Schaufelwurzel/Nabe: VK {c['root_gap_le']:.2f} mm, HK {c['root_gap_te']:.2f} mm")
    print("\nSCHNITTSTELLEN:", {k: (round(v, 2) if isinstance(v, float) else v)
                               for k, v in r["interfaces"].items()})
    print("\nRUNDHEIT STEP (Flaechentypen, Facettenknicke):")
    for k, v in r["roundness"]["step"].items():
        print(f"  {k[:34]:34s} {v['faces']}  Knicke<30°: {v['max_kink_deg']['count']} "
              f"(max {v['max_kink_deg']['max_deg']:.1f}°)")
    for kind in ("stl", "glb"):
        print(f"\nRUNDHEIT {kind.upper()}:")
        for k, v in r["roundness"][kind].items():
            ring = (f"Kreis R{v['kreis_radius']:.1f}: {v['kreis_n_eck']}-Eck, "
                    f"Sehnenfehler {v['kreis_sehnenfehler']:.3f} mm") if "kreis_n_eck" in v else "-"
            print(f"  {k[:34]:34s} {v['triangles']:7d} Dreiecke, max. Abw. {v['sehnenfehler_max']:.3f} mm; {ring}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

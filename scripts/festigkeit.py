"""Fliehkraft-Nachweis Laufrad bei 1,2-facher Nenndrehzahl (Rev. 3).

Handrechnung (keine FEM) mit Masse und Schwerpunktradius der Schaufel aus
dem CAD-Modell und den tatsaechlichen Taschenmassen der erleichterten Nabe
bzw. des Rotoradapters. Gefordert: Sicherheitsfaktor >= 4 gegen R_m
(Zug) bzw. R_m/sqrt(3) (Schub, Gestaltaenderungshypothese) des SLS-PA12.

Aufruf: python scripts/festigkeit.py  (gibt die Tabelle aus)
"""
import sys
import math
import pathlib
import importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cadquery as cq                        # noqa: E402
from params import parameters as P           # noqa: E402

SF_MIN = 4.0


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def nachweis():
    mat = P.MATERIALS["PA12"]
    rho, rm = mat["density_kg_m3"], mat["rm_mpa"]
    tau_zul = rm / math.sqrt(3.0)
    om = 2.0 * math.pi * 1.2 * P.N_RPM_DESIGN / 60.0
    n = P.Z_ROTOR
    BR, NB, RA = P.BLADE_ROOT, P.NABE, P.ROTOR_ADAPTER
    L_slot = P.PLATFORM["length"]

    blade = _load("04_schaufel_rotor").build().val()
    m_b = blade.Volume() * 1e-9 * rho
    r_cg = cq.Shape.centerOfMass(blade).x * 1e-3          # Schaufel liegt auf +X
    F = m_b * om ** 2 * r_cg                               # N je Schaufel

    rows = []

    def row(name, sigma, limit, detail):
        sf = limit / sigma if sigma > 0 else float("inf")
        rows.append(dict(name=name, sigma_mpa=sigma, sf=sf, detail=detail))

    # 1) Schaufelhals (Schwalbenschwanz), Zug
    A_neck = BR["neck_width"] * L_slot
    row("Schaufelhals Zug", F / A_neck, rm, f"F = {F:.1f} N, A = {BR['neck_width']:.0f} x {L_slot:.1f} mm")
    # 1b) sehr konservativ wie Rev. 1/2: nur 6 x 3 mm tragend
    row("Schaufelhals Zug (konservativ 6 x 3 mm)", F / (BR["neck_width"] * BR["neck_height"]), rm,
        "Querschnitt wie Rev. 1/2 angesetzt")
    # 2) Nabenstege ueber den Flanken: Abscheren, 2 Flaechen je Nut
    A_sh = 2.0 * BR["neck_height"] * L_slot
    row("Nabensteg Abscheren", F / A_sh, tau_zul, f"A = 2 x {BR['neck_height']:.0f} x {L_slot:.1f} mm")
    # 3) Nabenring unter den Nuten (erleichtert): Ringzug + Ringbiegung (Roark,
    #    n gleiche radiale Einzellasten), nur Restwand zum Nutgrund + Bohrungswand tragend
    g = _load("03_nabe").pocket_geometry()
    L_p = g["z1"] - g["z0"]
    t_f, t_i = NB["pocket_floor"], NB["pocket_wall_bore"]
    R = g["r_slot_bottom"] - t_f / 2.0
    T = n * F / (2.0 * math.pi)                            # Ringzugkraft
    a = math.pi / n
    M_mid = F * R / 2.0 * (1.0 / math.sin(a) - 1.0 / a)    # N*mm, zwischen den Lastpunkten (unter der Nut)
    A_f = t_f * L_p
    W_f = L_p * t_f ** 2 / 6.0
    s_ring = T * t_f / (t_f + t_i) / A_f + M_mid / W_f
    # Eigenfliehkraft des Rings (duenner Ring)
    s_self = rho * om ** 2 * (R * 1e-3) ** 2 * 1e-6
    row("Nabenring unter der Nut (Zug + Biegung + Eigenfliehkraft)", s_ring + s_self, rm,
        f"Restwand {t_f:.1f} mm x {L_p:.0f} mm, T = {T:.0f} N, M = {M_mid:.0f} N mm")
    # 4) Rippe/Steg zwischen den Nuten (Lastpunkt): Zug im Stegfuss
    w_lip = 2.0 * math.pi * g["r_slot_bottom"] / n - (BR["base_width"] + 2 * BR["clearance_per_side"])
    row("Stegfuss zwischen den Nuten (Zug)", F / (w_lip * L_p), rm, f"Breite {w_lip:.1f} mm")
    # 5) Rotoradapter: Mantel (duenner Ring) und Deckplatte (volle Scheibe)
    r_m = (RA["skirt_id"] / 2.0 + P.D_HUB / 2.0) / 2.0 * 1e-3
    KU = P.KUEHLUNG
    row("Rotoradapter Rand an den Kuehlluft-Austritten (Kt = 3)", 3.0 * rho * om ** 2 * r_m ** 2 * 1e-6,
        rm, f"Wand {(P.D_HUB - RA['skirt_id']) / 2:.1f} mm, {KU['exit_count']} x {KU['exit_w']:.0f} x {KU['exit_h']:.0f} mm")
    nu = 0.4
    row("Rotoradapter Deckplatte (rotierende Scheibe)",
        (3 + nu) / 8.0 * rho * om ** 2 * (P.D_HUB / 2.0e3) ** 2 * 1e-6, rm,
        f"Restwand vorn {RA['pocket_skin']:.1f} mm")
    return dict(F_blade=F, m_blade_g=m_b * 1e3, r_cg_mm=r_cg * 1e3, omega=om, rows=rows,
                sf_min=min(r["sf"] for r in rows))


if __name__ == "__main__":
    res = nachweis()
    print(f"Schaufel: m = {res['m_blade_g']:.2f} g, r_cg = {res['r_cg_mm']:.1f} mm, "
          f"omega(1,2 n) = {res['omega']:.1f} 1/s, F = {res['F_blade']:.1f} N")
    for r in res["rows"]:
        print(f"  {r['name']:58s} sigma = {r['sigma_mpa']:6.2f} MPa  SF = {r['sf']:7.1f}   {r['detail']}")
    print(f"kleinster Sicherheitsfaktor: {res['sf_min']:.1f} (gefordert >= {SF_MIN:.0f})")

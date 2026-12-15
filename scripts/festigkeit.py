"""Fliehkraft-Nachweis Laufrad bei 1,2-facher Nenndrehzahl (Rev. 3, Rev. 11 einteiliges Laufrad).

Handrechnung (keine FEM) mit Masse und Schwerpunktradius der Schaufel aus
dem CAD-Modell (Rev. 11: scripts/_laufrad_rechnung.py: Schaufel ueber der
Wurzelkehle mit Gaskraft und Kerbfaktor, Nabenhaut, Rippen, Bohrung) und
dem Rotoradapter. Gefordert: Sicherheitsfaktor >= 4 gegen R_m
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
    """Rev. 11: einteiliges Laufrad 03 (scripts/_laufrad_rechnung.py, Zeilen bei 1,2 n) + Rotoradapter 05."""
    from scripts import _laufrad_rechnung as LRR
    mat = P.MATERIALS["PA12"]
    rho, rm = mat["density_kg_m3"], mat["rm_mpa"]
    om = 2.0 * math.pi * 1.2 * P.N_RPM_DESIGN / 60.0
    RA = P.ROTOR_ADAPTER
    cw = LRR.cad_werte()
    f12 = LRR.festigkeit(cw, P.N_OVERSPEED_FACTOR * P.N_RPM_DESIGN)
    F = f12["F0"]
    rows = [dict(name=r["name"], sigma_mpa=r["sigma"], sf=r["sf"], detail=r["detail"]) for r in f12["rows"]]

    def row(name, sigma, limit, detail):
        sf = limit / sigma if sigma > 0 else float("inf")
        rows.append(dict(name=name, sigma_mpa=sigma, sf=sf, detail=detail))

    r_m = (RA["skirt_id"] / 2.0 + P.D_HUB / 2.0) / 2.0 * 1e-3
    KU = P.KUEHLUNG
    row("Rotoradapter Rand an den Kuehlluft-Austritten (Kt = 3)", 3.0 * rho * om ** 2 * r_m ** 2 * 1e-6,
        rm, f"Wand {(P.D_HUB - RA['skirt_id']) / 2:.1f} mm, {KU['exit_count']} x {KU['exit_w']:.0f} x {KU['exit_h']:.0f} mm")
    nu = 0.4
    row("Rotoradapter Deckplatte (rotierende Scheibe)",
        (3 + nu) / 8.0 * rho * om ** 2 * (P.D_HUB / 2.0e3) ** 2 * 1e-6, rm,
        f"Restwand vorn {RA['pocket_skin']:.1f} mm")
    return dict(F_blade=F, m_blade_g=cw["m_b"] * 1e3, r_cg_mm=cw["r_b"], omega=om, rows=rows,
                sf_min=min(r["sf"] for r in rows))


if __name__ == "__main__":
    res = nachweis()
    print(f"Schaufel: m = {res['m_blade_g']:.2f} g, r_cg = {res['r_cg_mm']:.1f} mm, "
          f"omega(1,2 n) = {res['omega']:.1f} 1/s, F = {res['F_blade']:.1f} N")
    for r in res["rows"]:
        print(f"  {r['name']:58s} sigma = {r['sigma_mpa']:6.2f} MPa  SF = {r['sf']:7.1f}   {r['detail']}")
    print(f"kleinster Sicherheitsfaktor: {res['sf_min']:.1f} (gefordert >= {SF_MIN:.0f})")

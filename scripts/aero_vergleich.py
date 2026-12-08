"""Rev. 5: Vergleich der Drallverteilungen (Bericht Abschnitt 4a).

  A  Rev. 4: Potentialwirbel (F = 0), ausgelegt mit eta_aero = 0,816,
     nachgerechnet mit der Rev.-5-Wirkungsgradkette und dem alten Auslassgitter
  B  F = 0 neu ausgelegt auf 250 Pa bei 5500 1/min (gleiche Arbeit wie C)
  C  Rev. 5: F = VORTEX_SHARE

Ausgabe: Markdown-Tabellen (stdout). Aufruf: python scripts/aero_vergleich.py
"""
import sys
import math
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P

REV4_W = 255.3            # J/kg, Rev. 4 (eta_aero 0,816)
REV4_GITTER = dict(opening=6.0, slat_t=1.6, depth=4.0, spokes=6, spoke_t=1.6, profiled=False)
N_RAD = 9


def summary(label, ml, dp_ein):
    rho, eta = P.RHO_LUFT, P.ETA_STUFE
    dp_stufe = rho * eta * ml.w_specific
    dp_vent = dp_stufe - dp_ein
    n_req = P.N_RPM_DESIGN * math.sqrt(P.DP_T_DESIGN / dp_vent) if dp_vent > 0 else float("inf")
    k = n_req / P.N_RPM_DESIGN
    p_shaft = (rho * P.Q_DESIGN * ml.w_specific * k ** 3
               + P.kuehlstrom_leistung_w(omega=2 * math.pi * n_req / 60.0)
               + P.DRUCKBUDGET["p_radseite_w"] * k ** 3)
    p_fluid = P.DP_T_DESIGN * P.Q_DESIGN * k
    st = ml.stations
    return dict(label=label, w=ml.w_specific, dp_stufe=dp_stufe, dp_ein=dp_ein, dp_vent=dp_vent,
                n_req=n_req, p_shaft=p_shaft, p_dc=p_shaft / P.ETA_ANTRIEB,
                eta_vent=p_fluid / p_shaft,
                dh_r=min(s.de_haller for s in st), dh_s=min(s.de_haller_stator for s in st),
                d_r=max(s.diffusion_rotor for s in st), d_s=max(s.diffusion_stator for s in st),
                beta2_hub=st[0].beta2_deg, ca2_hub=st[0].ca2, ca3_hub=st[0].ca3,
                re_min=min(s.re_rotor for s in st), re_max=max(s.re_rotor for s in st),
                u=P.motor_spannung(n_req, p_shaft)["duty"] if n_req < 9000 else float("nan"))


def main():
    ein5 = P.einbau_verluste()
    ein4 = P.einbau_verluste(grille=REV4_GITTER)
    mlA = P.compute_meanline(share=0.0, w_euler=REV4_W, n_stations=N_RAD)
    mlB = P.compute_meanline(share=0.0, n_stations=N_RAD)
    mlC = P.compute_meanline(n_stations=N_RAD)
    rows = [summary("A: Rev. 4 (F = 0, altes Gitter)", mlA, ein4["summe"]),
            summary("A': Rev.-4-Schaufeln, neues Gitter", mlA, ein5["summe"]),
            summary("B: F = 0 an der Grenze β2 Nabe = 0", mlB, ein5["summe"]),
            summary(f"C: Rev. 5 (F = {P.VORTEX_SHARE:.1f})", mlC, ein5["summe"])]

    print(f"Einbauverluste Rev. 5 (Pa): Zulauf {ein5['zulauf']:.1f}, Strebe {ein5['strebe']:.1f}, "
          f"Heckkegel {ein5['heckkegel']:.1f}, Gitter {ein5['gitter']:.1f} (zeta {ein5['gitter_zeta']:.3f}, "
          f"phi {ein5['gitter_phi']:.3f}), Summe {ein5['summe']:.1f}")
    print(f"Rev.-4-Gitter: zeta {ein4['gitter_zeta']:.3f}, phi {ein4['gitter_phi']:.3f}, "
          f"{ein4['gitter']:.1f} Pa, Summe {ein4['summe']:.1f}\n")

    hdr = "| Groesse | " + " | ".join(r["label"] for r in rows) + " |"
    print(hdr)
    print("|---" * (len(rows) + 1) + "|")

    def line(name, key, fmt):
        print(f"| {name} | " + " | ".join(fmt.format(r[key]) for r in rows) + " |")
    line("Eulerarbeit w (J/kg)", "w", "{:.0f}")
    line("Δp_t Stufe bei 5500 1/min (Pa)", "dp_stufe", "{:.0f}")
    line("Einbauverluste (Pa)", "dp_ein", "{:.0f}")
    line("**Δp_t Ventilator bei 5500 1/min (Pa)**", "dp_vent", "**{:.0f}**")
    line("**Drehzahl fuer 250 Pa (1/min)**", "n_req", "**{:.0f}**")
    line("Wellenleistung dort (W)", "p_shaft", "{:.0f}")
    line("DC-Leistung dort (W)", "p_dc", "{:.0f}")
    line("η_Vent", "eta_vent", "{:.3f}")
    line("Aussteuerung Motor dort", "u", "{:.2f}")
    line("de Haller Rotor min", "dh_r", "{:.3f}")
    line("de Haller Leitrad min", "dh_s", "{:.3f}")
    line("Diffusionszahl Rotor max", "d_r", "{:.3f}")
    line("Diffusionszahl Leitrad max", "d_s", "{:.3f}")
    line("β2 an der Nabe (Grad)", "beta2_hub", "{:.1f}")
    line("C_a2 an der Nabe (m/s)", "ca2_hub", "{:.1f}")
    line("Re Rotor min", "re_min", "{:.0f}")
    line("Re Rotor max", "re_max", "{:.0f}")

    for lab, ml in (("B: F = 0, groesste Arbeit (β2 an der Nabe = 0)", mlB),
                    (f"C: Rev. 5, F = {P.VORTEX_SHARE:.1f}", mlC)):
        print(f"\n**{lab}** (w = {ml.w_specific:.0f} J/kg, Nabendrall {ml.cu_hub:.2f} m/s)\n")
        print("| r (mm) | C_a2 | C_u2 | β2 (°) | de Haller R | D Rotor | Re Rotor | C_a3 | de Haller L | D Leitrad | Re Leitrad |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for s in ml.stations:
            bad = lambda ok: "" if ok else " ✗"
            print(f"| {s.r_mm:.1f} | {s.ca2:.1f} | {s.dCu:.1f} | {s.beta2_deg:.1f} | "
                  f"{s.de_haller:.3f}{bad(s.de_haller >= 0.72)} | {s.diffusion_rotor:.3f}{bad(s.diffusion_rotor < 0.45)} | "
                  f"{s.re_rotor/1e3:.0f}·10³ | {s.ca3:.1f} | {s.de_haller_stator:.3f}{bad(s.de_haller_stator >= 0.72)} | "
                  f"{s.diffusion_stator:.3f}{bad(s.diffusion_stator < 0.45)} | {s.re_stator/1e3:.0f}·10³ |")

    # Empfindlichkeit
    print("\n| η_Stufe | Δp_t Vent bei 5500 (Pa) | Drehzahl fuer 250 Pa | P_DC dort (W) | Aussteuerung (R 0,05 / 0,15 Ω) |")
    print("|---|---|---|---|---|")
    for eta in (0.80, P.ETA_STUFE, 0.67, P.ETA_STUFE_PESSIMISTISCH):
        n = P.n_required(eta_stufe=eta)
        pb = P.power_balance(n, eta_stufe=eta)
        dp5500 = P.RHO_LUFT * eta * P.MEANLINE.w_specific - P.MEANLINE.dp_einbauten
        m1 = P.motor_spannung(n, pb["p_shaft_w"])
        m2 = P.motor_spannung(n, pb["p_shaft_w"], r_motor=P.MOTOR["widerstand_max_ohm"])
        print(f"| {eta:.3f} | {dp5500:.0f} | {n:.0f} | {pb['p_dc_w']:.0f} | {m1['duty']:.2f} / {m2['duty']:.2f} |")


if __name__ == "__main__":
    main()

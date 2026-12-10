"""Exportiert die Auslegungsrechnung fuer den Viewer-Tab "Simulation"
(web/assets/simulation.json). Auslegungsrechnung, KEINE CFD.

Inhalt:
- Ventilatorkennlinie Dp_t,Vent(Q) bei Nenndrehzahl aus dem Schnittmodell
  (5 Schnitte, params.MEANLINE) bei Lieferzahlen phi = Q/Q_Auslegung von
  0,40 bis 1,50 (Teillast und Ueberlast). Teillastmodell: Schaufel-
  Abstroemwinkel beta2 je Schnitt fest (Abweichung wie im Auslegungspunkt),
  Axialgeschwindigkeiten proportional zu Q, Eulerarbeit je Schnitt
  U * C_u2, massengemittelt und auf den Auslegungspunkt kalibriert.
  Stufenwirkungsgrad faellt quadratisch mit der Fehlanstroemung
  (INCIDENCE_LOSS, ANNAHME). Gueltigkeitsbereich: de Haller >= 0,65 und
  Diffusionszahl <= 0,6 an allen Schnitten (Abloesung), Fehlanstroemung
  -10..+8 Grad. Andere Drehzahlen ueber die Affinitaetsgesetze
  (Q ~ n, Dp ~ n^2, P ~ n^3) - im Viewer.
- Anlagenkennlinien: "mit Windkanal" Dp = 250 Pa (Q/0,3)^2 (Vorgabe),
  "ohne Kanal" = Einlaufschutz (Gitter 32 + Duese 31) + Austrittsverlust
  (freier Strahl, Staudruck im Kanalquerschnitt geht verloren).
- Wirkungsgradkette und Motorkennwerte wie Bericht Abschnitt 8 (KV 320,
  Innenwiderstand ANNAHME, 24 V).
- Geschwindigkeitsdreiecke an Nabe, Mitte, Spitze (Auslegungswerte je
  Schnitt; der Viewer skaliert mit phi und n).
- Grenzen: Nenndrehzahl, Spannungsgrenze unter Last (je Anlage), 1,2-fache
  Drehzahl.
"""
import sys
import json
import math
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P  # noqa: E402
from params import aero as AERO  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "web" / "assets" / "simulation.json"

INCIDENCE_LOSS = 0.0015      # 1/Grad^2: eta-Abschlag je Grad^2 Fehlanstroemung (ANNAHME, -0,1 bei 8 Grad)
PHI = [round(0.40 + 0.02 * i, 2) for i in range(56)]     # 0,40 .. 1,50
DE_HALLER_MIN = 0.65
DIFFUSION_MAX = 0.60
INC_MIN, INC_MAX = -10.0, 8.0
VIEW_SLOWDOWN = 100          # Darstellung im 3D-Modell 1:100 verlangsamt
SYSTEMS = {"kanal": "mit Windkanal", "frei": "ohne Kanal (Einlaufschutz)",
           "kanal_diffusor": "mit Windkanal + Austrittsdiffusor (Rev. 7)",
           "frei_diffusor": "ohne Kanal + Austrittsdiffusor (Rev. 7)"}

ML = P.MEANLINE
ST = ML.stations
N_D = P.N_RPM_DESIGN
Q_D = P.Q_DESIGN
RHO = P.RHO_LUFT
A_DUCT = math.pi * (P.DUCT_ID / 2000.0) ** 2


def _weights():
    """Massenstromgewichte der Schnitte (gleiche Ringflaechen, Trapez ueber
    die Flaechenkoordinate, mit ca1 gewichtet)."""
    n = len(ST)
    w = [0.5 if i in (0, n - 1) else 1.0 for i in range(n)]
    return [wi * s.ca1 for wi, s in zip(w, ST)]


W8 = _weights()


def off_design(phi):
    """Stufe bei Lieferzahl phi und Nenndrehzahl."""
    rows = []
    for s in ST:
        tan_b2 = (s.U - s.dCu) / s.ca2
        ca1, ca2 = phi * s.ca1, phi * s.ca2
        dcu = s.U - ca2 * tan_b2
        b1 = math.degrees(math.atan2(s.U, ca1))
        b2 = math.degrees(math.atan2(s.U - dcu, ca2))
        W1, W2 = math.hypot(ca1, s.U), math.hypot(ca2, s.U - dcu)
        dh = W2 / W1
        D = (1 - dh) + abs(dcu) / (2 * s.solidity_rotor * W1)
        rows.append(dict(w=s.U * dcu, inc=b1 - s.beta1_deg, dh=dh, D=D, dcu=dcu))
    tot = sum(W8)
    w_mean = sum(r["w"] * g for r, g in zip(rows, W8)) / tot
    inc = sum(r["inc"] * g for r, g in zip(rows, W8)) / tot
    return w_mean, inc, rows


W_CAL = ML.w_specific / off_design(1.0)[0]


def fan_point(phi):
    w_raw, inc, rows = off_design(phi)
    w = w_raw * W_CAL
    q = phi * Q_D
    eta = max(0.05, P.ETA_STUFE - INCIDENCE_LOSS * inc ** 2)
    dp_stufe = RHO * eta * w
    dp_ein = P.einbau_verluste(q)["summe"] if q > 0 else 0.0
    valid = (all(r["dh"] >= DE_HALLER_MIN and r["D"] <= DIFFUSION_MAX for r in rows)
             and INC_MIN <= inc <= INC_MAX and all(r["dcu"] > 0 for r in rows))
    return dict(phi=phi, q=q, w=w, eta_stufe=eta, dp_stufe=dp_stufe, dp_ein=dp_ein,
                dp=dp_stufe - dp_ein, inc=inc, dh_min=min(r["dh"] for r in rows),
                D_max=max(r["D"] for r in rows), valid=valid)


def system_dp(q, kind, eta=None):
    """Anlagenbedarf. Rev. 7: "..._diffusor" mit Austrittsdiffusor hinter dem
    Gitter: der Staudruck am Auslass wird zum Teil zurueckgewonnen
    (P.austritt_rueckgewinn, Rueckgewinnungsgrad eta ANNAHME)."""
    base = kind.replace("_diffusor", "")
    if base == "kanal":
        dp = P.DP_T_DESIGN * (q / Q_D) ** 2
    elif base == "wk":                         # Windkanal-Modell (Berechnungen Kap. 1-2)
        dp = P.windkanal_verluste(q)["gesamt"] if q > 0 else 0.0
    else:
        e = P.einlaufschutz_verlust(q)
        dp = e["gitter"] + e["duese"] + 0.5 * RHO * (q / A_DUCT) ** 2
    if kind.endswith("_diffusor") and q > 0:
        dp -= P.austritt_rueckgewinn(q, eta)["gewinn"]
    return dp


def operating_phi(curve, kind, eta=None):
    """Schnittpunkt Ventilator-/Anlagenkennlinie bei Nenndrehzahl (beide
    skalieren mit n^2, der Schnittpunkt-phi ist drehzahlunabhaengig)."""
    prev = None
    for c in curve:
        d = c["dp"] - system_dp(c["q"], kind, eta)
        if prev is not None and prev[1] > 0 >= d:
            f = prev[1] / (prev[1] - d)
            return prev[0]["phi"] + f * (c["phi"] - prev[0]["phi"])
        prev = (c, d)
    return None


def shaft_power(phi, n):
    k = n / N_D
    fp = fan_point(phi)
    p_euler = RHO * fp["q"] * k * fp["w"] * k ** 2
    return p_euler + P.kuehlstrom_leistung_w(omega=P._omega(n)) + P.DRUCKBUDGET["p_radseite_w"] * k ** 3


def voltage_limit(phi, r_motor):
    """Hoechste Drehzahl, bei der der Regler mit Aussteuerung <= max die
    Klemmenspannung unter Last noch liefert (24 V)."""
    lo, hi = 1000.0, 12000.0
    for _ in range(60):
        n = 0.5 * (lo + hi)
        ok = P.motor_spannung(n, shaft_power(phi, n), r_motor=r_motor)["ok"]
        lo, hi = (n, hi) if ok else (lo, n)
    return lo


def main():
    curve = [fan_point(p) for p in PHI]
    valid = [c["phi"] for c in curve if c["valid"]]
    phi_op = {k: operating_phi(curve, k) for k in SYSTEMS}
    M = P.MOTOR
    limits = dict(
        n_nominal=N_D, n_overspeed=N_D * P.N_OVERSPEED_FACTOR, n_slider_max=6600.0,
        n_voltage={k: voltage_limit(phi_op[k], None) for k in phi_op},
        n_voltage_rmax={k: voltage_limit(phi_op[k], M["widerstand_max_ohm"]) for k in phi_op},
    )
    stations = []
    for name, i in (("Nabe", 0), ("Mitte", len(ST) // 2), ("Spitze", len(ST) - 1)):
        s = ST[i]
        stations.append(dict(name=name, r_mm=s.r_mm, U=s.U, ca1=s.ca1, ca2=s.ca2, dCu=s.dCu,
                             beta1=s.beta1_deg, beta2=s.beta2_deg, chord_mm=s.chord_rotor,
                             kappa1=s.kappa1_rotor_deg, kappa2=s.kappa2_rotor_deg))
    A = P.AXIAL
    data = dict(
        generated_by="scripts/export_simulation.py",
        hinweis="Auslegungsrechnung (Mittelschnitt-/Schnittmodell, Affinitaetsgesetze), keine CFD",
        design=dict(n=N_D, q=Q_D, dp=P.DP_T_DESIGN, rho=RHO, nu=AERO.NU_LUFT,
                    duct_d_mm=P.DUCT_ID, hub_d_mm=P.D_HUB, tip_d_mm=P.D_TIP_BLADE,
                    z_rotor=P.Z_ROTOR, z_stator=P.Z_STATOR, test_section_m2=P.WINDKANAL["mess_b"] * P.WINDKANAL["mess_h"]),
        curve=[dict(phi=c["phi"], q=round(c["q"], 5), dp=round(c["dp"], 2), w=round(c["w"], 2),
                    eta_stufe=round(c["eta_stufe"], 4), dp_ein=round(c["dp_ein"], 2),
                    inc=round(c["inc"], 2), dh_min=round(c["dh_min"], 3), D_max=round(c["D_max"], 3),
                    valid=c["valid"]) for c in curve],
        valid_phi=[min(valid), max(valid)] if valid else None,
        validity=dict(de_haller_min=DE_HALLER_MIN, diffusion_max=DIFFUSION_MAX,
                      incidence_deg=[INC_MIN, INC_MAX], incidence_loss_per_deg2=INCIDENCE_LOSS),
        systems={k: dict(label=lbl, q=[c["q"] for c in curve],
                         dp=[round(system_dp(c["q"], k), 2) for c in curve], phi_op=phi_op[k])
                 for k, lbl in SYSTEMS.items()},
        austrittsdiffusor=dict(eta=P.AUSTRITTSDIFFUSOR["eta"],
                               annahme="Rueckgewinnungsgrad des Kegels ANNAHME (Messeinrichtung, ANNAHME 30)",
                               phi_eta={str(e): {k: operating_phi(curve, k, e) for k in ("kanal_diffusor", "frei_diffusor")}
                                        for e in P.AUSTRITTSDIFFUSOR["eta_range"]}),
        power=dict(p_kuehl_design_w=P.kuehlstrom_leistung_w(), p_radseite_design_w=P.DRUCKBUDGET["p_radseite_w"]),
        eta=dict(stufe_design=P.ETA_STUFE, gitter=P.ETA_GITTER, spalt=P.ETA_SPALT_ABSCHLAG,
                 motor=P.ETA_MOTOR, regler=P.ETA_REGLER, netzteil=P.ETA_NETZTEIL,
                 definitionen={
                     "eta_Stufe": "eta_Gitter - Spaltabschlag; Dp_t,Stufe = rho * eta_Stufe * w_Euler",
                     "eta_Vent": "Q * Dp_t,Vent / P_Welle (Welle -> Luft, mit Einbauten)",
                     "eta_DC": "eta_Vent * eta_Motor * eta_Regler (Luft / DC-Leistung)",
                     "eta_AC": "eta_DC * eta_Netzteil (Luft / Netzleistung)"}),
        motor=dict(kv=M["kv"], r_motor=M["widerstand_ohm"], r_motor_max=M["widerstand_max_ohm"],
                   r_regler=M["r_regler_ohm"], r_leitung=M["r_leitung_ohm"], i0=M["leerlaufstrom_a"],
                   duty_max=M["aussteuerung_max"], u_supply=24.0, i_cont=M["dauerstrom_a"],
                   annahme="Innenwiderstand, Leerlaufstrom, Aussteuerung: ANNAHME (Bericht 8.5)"),
        limits=limits,
        stations=stations,
        geometry=dict(z_inlet=-P.COUPLING_AX["length"], z_rotor=A["blade_stack_z"],
                      z_stator=A["vane_center"], z_outlet=A["grille_offset"] + 10.0,
                      r_hub_mm=P.D_HUB / 2.0, r_duct_mm=P.DUCT_ID / 2.0,
                      z_hub=(A["spinner_tip"], A["stator_hub_rear"] + 60.0)),
        view_slowdown=VIEW_SLOWDOWN,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=float))
    op = fan_point(phi_op["kanal"])
    print(f"Simulation: {len(curve)} Punkte, gueltig phi {data['valid_phi']}, "
          f"Betriebspunkt Kanal phi {phi_op['kanal']:.3f} ({op['dp']:.0f} Pa), frei phi {phi_op['frei']:.3f}, "
          f"mit Austrittsdiffusor {phi_op['kanal_diffusor']:.3f} / {phi_op['frei_diffusor']:.3f}; "
          f"Spannungsgrenze Kanal {limits['n_voltage']['kanal']:.0f} / frei {limits['n_voltage']['frei']:.0f} 1/min "
          f"(R_max: {limits['n_voltage_rmax']['kanal']:.0f} / {limits['n_voltage_rmax']['frei']:.0f})")
    print(f"  -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

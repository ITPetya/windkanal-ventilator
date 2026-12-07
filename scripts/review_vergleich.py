"""Erzeugt die Vorher/Nachher-Vergleichstabellen (Markdown) aus zwei
Ergebnisdateien von scripts/design_review.py.

Aufruf: python scripts/review_vergleich.py docs/review/review_vorher.json \
            docs/review/review_nachher.json > docs/review/vergleich.md
"""
import sys
import json


def f(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def load(p):
    with open(p) as fh:
        return json.load(fh)


def station_table(v, n, row, title, cols):
    out = [f"### {title}", "",
           "| Schnitt | " + " | ".join(c[0] for c in cols) + " |",
           "|---|" + "---|" * len(cols)]
    for i, (sv, sn) in enumerate(zip(v["aero"]["stations"], n["aero"]["stations"])):
        cells = []
        for _, key, nd in cols:
            a = key(sv[row]) if callable(key) else sv[row][key] if row else sv[key]
            b = key(sn[row]) if callable(key) else sn[row][key] if row else sn[key]
            if isinstance(a, bool):
                cells.append(f"{'ja' if a else '**nein**'} → {'ja' if b else '**nein**'}")
            else:
                cells.append(f"{f(a, nd)} → **{f(b, nd)}**")
        out.append(f"| {i+1} | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def main(p_v, p_n):
    v, n = load(p_v), load(p_n)
    av, an = v["aero"], n["aero"]
    md = ["# Vergleich vorher → nachher (automatisch erzeugt)", "",
          "Erzeugt mit `scripts/review_vergleich.py` aus den Messdateien "
          "`review_vorher.json` (Rev. 1, Commit 97842db) und `review_nachher.json` "
          "(Rev. 2). Alle Schaufelwerte sind an der erzeugten Geometrie gemessen "
          "(Zylinderschnitte), nicht aus den Parametern abgeschrieben.", ""]

    md.append("## Kennwerte gesamt\n")
    md.append("| Groesse | vorher | nachher | Richtwert |")
    md.append("|---|---|---|---|")
    pv, pn = av["performance"], an["performance"]
    rows = [
        ("Schaufelzahl Rotor / Stator", f"{av['z_rotor']} / {av['z_stator']}",
         f"{an['z_rotor']} / {an['z_stator']}", "teilerfremd"),
        ("Verwindung Rotor (Staffelung Nabe−Spitze)", f(av["twist_rotor"], 1) + "°",
         f(an["twist_rotor"], 1) + "°", "—"),
        ("Drehrichtung", av["rotation_source"], an["rotation_source"], "festgelegt"),
        ("Eulerarbeit Soll / aus Geometrie [J/kg]", f"{f(pv['w_soll'],1)} / {f(pv['w_ist'],1)}",
         f"{f(pn['w_soll'],1)} / {f(pn['w_ist'],1)}", "ist ≈ soll"),
        ("Inzidenzverlust Stator [Pa]", f(pv["dp_inc_stator"], 1), f(pn["dp_inc_stator"], 1), "≈ 0"),
        ("Restdrallverlust [Pa]", f(pv["dp_restdrall"], 1), f(pn["dp_restdrall"], 1), "≈ 0"),
        ("**Nutzbare Totaldruckerhoehung bei 0,30 m³/s [Pa]**", f"**{f(pv['dp_net'],0)}**",
         f"**{f(pn['dp_net'],0)}**", "≥ 250"),
    ]
    cv, cn = v["clearance"], n["clearance"]
    rows += [
        ("Spitzenspiel min / max ueber alle Schaufeln [mm]",
         f"{f(cv['min'],3)} / {f(cv['max'],3)}", f"{f(cn['min'],3)} / {f(cn['max'],3)}", "0,750"),
        ("Spitzenspiel Vorderkante / Mitte / Hinterkante [mm]",
         " / ".join(f(cv["along_tip"][i]["clearance"], 3) for i in (0, 2, 4)),
         " / ".join(f(cn["along_tip"][i]["clearance"], 3) for i in (0, 2, 4)), "0,750"),
        ("Spalt Schaufelwurzel/Nabe VK / HK [mm]",
         f"{f(cv['root_gap_le'],2)} / {f(cv['root_gap_te'],2)}",
         f"{f(cn['root_gap_le'],2)} / {f(cn['root_gap_te'],2)}", "0"),
    ]
    iv, inn = v["interfaces"], n["interfaces"]
    rows += [
        ("Abstand Rotoradapter–Nabe [mm]", f(iv.get("abstand_rotoradapter_nabe", float("nan")), 2),
         f(inn.get("abstand_rotoradapter_nabe", float("nan")), 2), "0 (Anlage)"),
        ("Freie Nabenkontur (kein Bauteil bei r_Nabe−0,5) [mm]",
         f(iv.get("freie_nabenkontur_laenge", float("nan")), 1),
         f(inn.get("freie_nabenkontur_laenge", float("nan")), 1), "nur Laufspalt"),
    ]
    for r in rows:
        md.append("| " + " | ".join(r) + " |")
    md.append("")

    md.append(station_table(v, n, "rotor", "Rotor je Schnitt (1 = Nabe, 5 = Spitze)", [
        ("Sehne c [mm]", "chord", 1), ("Solidity σ", "sigma", 2), ("Staffelung ξ [°]", "stagger", 1),
        ("Woelbung θ [°]", "camber", 1), ("Lieblein D", "lieblein_D", 3),
        ("de Haller", "de_haller", 3), ("C_L erforderlich", "cl_required", 2),
        ("ΔC_u aus Geometrie [m/s]", "dCu_ist", 2)]))
    md.append(station_table(v, n, None, "Soll-Drall je Schnitt", [
        ("r [mm]", "r", 1), ("ΔC_u Soll [m/s]", "dCu_soll", 2)]))
    md.append(station_table(v, n, "stator", "Stator je Schnitt", [
        ("Sehne c [mm]", "chord", 1), ("Solidity σ", "sigma", 2), ("Staffelung ξ [°]", "stagger", 1),
        ("Woelbung θ [°]", "camber", 1), ("Eintrittsmetallwinkel κ1 [°]", "kappa1", 1),
        ("Inzidenz i [°]", "incidence", 1), ("Lieblein D", "lieblein_D", 3),
        ("de Haller", "de_haller", 3), ("Abstroemwinkel α3 [°]", "alpha3", 1),
        ("richtig orientiert", "orientation_ok", 0)]))

    md.append("## Rundheit / Facettierung\n")
    md.append("| Datei | vorher | nachher |")
    md.append("|---|---|---|")

    def step_desc(d):
        fc = ", ".join(f"{k} {c}" for k, c in sorted(d["faces"].items()))
        return f"{fc}; Facettenknicke < 30°: {d['max_kink_deg']['count']}" + (
            f" (max {f(d['max_kink_deg']['max_deg'],1)}°)" if d['max_kink_deg']['count'] else "")

    def find(dct, frag):
        for k, x in dct.items():
            if frag.lower() in k.lower():
                return k, x
        return None, None

    for frag, label in [("Schaufel_Rotor", "Rotorschaufel"), ("Statormodul", "Statormodul (alt)"),
                        ("Stator_Heck", "Stator-Heckmodul (neu)"), ("Einlauf", "Einlaufmodul"),
                        ("Spinner", "Spinner"), ("Heckkegel", "Heckkegel")]:
        _, a = find(v["roundness"]["step"], frag)
        _, b = find(n["roundness"]["step"], frag)
        md.append(f"| STEP {label} | {step_desc(a) if a else '—'} | {step_desc(b) if b else '—'} |")

    def mesh_desc(d):
        if not d:
            return "—"
        s = f"{d['triangles']} Dreiecke, max. Sehnenfehler {f(d['sehnenfehler_max'],3)} mm"
        if "kreis_n_eck" in d:
            s += f"; Kreis R{f(d['kreis_radius'],1)}: ≈{d['kreis_n_eck']}-Eck"
        return s

    for kind in ("stl", "glb"):
        for frag, label in [("Einlauf", "Einlaufmodul"), ("Schaufel_Rotor", "Rotorschaufel"),
                            ("Stator", "Statormodul / Stator-Heckmodul"), ("Nabe", "Nabe"),
                            ("Spinner", "Spinner")]:
            _, a = find(v["roundness"][kind], frag)
            _, b = find(n["roundness"][kind], frag)
            md.append(f"| {kind.upper()} {label} | {mesh_desc(a)} | {mesh_desc(b)} |")
        mv = max(x["sehnenfehler_max"] for x in v["roundness"][kind].values())
        mn = max(x["sehnenfehler_max"] for x in n["roundness"][kind].values())
        md.append(f"| **{kind.upper()} alle Teile: groesster Sehnenfehler** | **{f(mv,3)} mm** | "
                  f"**{f(mn,3)} mm** |")
    md.append("")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

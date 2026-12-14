"""Adapter fuer gekaufte Antriebe (Rev. 9, Ordner adapter/).

Fuer jeden Parametersatz in adapter/windkanal_adapter.json:
  1. STL mit OpenSCAD aus adapter/windkanal_adapter.scad (Quelle der Geometrie;
     Programm ueber die Umgebungsvariable OPENSCAD, sonst "openscad"),
  2. STEP aus einem gleichwertigen CadQuery-Modell (OpenSCAD 2021 schreibt kein STEP);
     das Volumen beider Modelle muss auf 1 % uebereinstimmen,
  3. Abschaetzung der Geschwindigkeit in der Messstrecke (Kennlinie des Antriebs aus
     adapter/antriebe.json gegen die Anlagenkennlinie des Kanals, params.windkanal_verluste)
     und Grenze aus dem zulaessigen Unterdruck der Kanalbauteile (COUPLING p_design_pa).
Ergebnis: adapter/stl/, adapter/step/, adapter/ergebnis.json und die Tabelle in
adapter/README.md (zwischen den Markierungen).

Aufruf: OPENSCAD=/pfad/openscad python scripts/adapter_export.py [--ohne-stl]
"""
import os
import sys
import json
import math
import shutil
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cadquery as cq                                   # noqa: E402
import trimesh                                          # noqa: E402
from params import parameters as P                      # noqa: E402

AD = ROOT / "adapter"
SCAD = AD / "windkanal_adapter.scad"
PRESETS = AD / "windkanal_adapter.json"


def dateiname(name):
    return "adapter_" + "".join(c if c.isalnum() else "_" for c in name).strip("_").replace("__", "_")


# ---------------------------------------------------------------------------
# Geometrie (gleiche Rechnung wie in der .scad-Datei)
# ---------------------------------------------------------------------------

def kenngroessen(p):
    g = {k: (v == "true" if v in ("true", "false") else (float(v) if k not in ("kanal_anschluss", "antrieb_form") else v))
         for k, v in p.items()}
    flansch = g["kanal_anschluss"] == "flansch"
    g["FL_T"] = 8.0 if flansch else 6.0
    zg = g["bohrung_zugabe"] / 2
    g["r1"] = 75.0 + zg
    g["w_s"] = max(g["wand"], g["nut_t"] + 1.6 if g["dichtnut"] else g["wand"])
    f = g["antrieb_form"]
    g["r2"] = (g["antrieb_d"] / 2 - g["w_s"] if f == "rund_aussen" else
               g["anschlag_d"] / 2 if f == "rund_innen" else g["quadrat_oeffnung_d"] / 2)
    g["z_c0"] = 18.0 if not flansch else g["FL_T"]
    g["grenze"] = g["max_halbwinkel_erweiterung"] if g["r2"] > g["r1"] else g["max_halbwinkel_verengung"]
    g["l_min"] = abs(g["r1"] - g["r2"]) / math.tan(math.radians(g["grenze"]))
    g["l_t"] = max(g["uebergang_laenge"], g["l_min"], 1.0)
    g["alpha"] = math.degrees(math.atan(abs(g["r1"] - g["r2"]) / g["l_t"]))
    g["z_c1"] = g["z_c0"] + g["l_t"]
    g["wn"] = g["wand"] / math.cos(math.radians(g["alpha"]))
    g["r_ms"] = (g["antrieb_d"] + g["spiel"]) / 2
    g["z_s0"] = g["z_c1"] + max(g["r_ms"] + g["w_s"] - (g["r2"] + g["wand"]), 0)
    g["r_diag"] = g["quadrat_kante"] / math.sqrt(2)
    g["z_p0"] = g["z_c1"] + max(g["r_diag"] - (g["r2"] + g["wn"]), 0)
    g["z_top"] = (g["z_c1"] + g["stutzen_laenge"] if f == "rund_aussen" else
                  g["z_s0"] + g["stutzen_laenge"] if f == "rund_innen" else g["z_p0"] + g["quadrat_dicke"])
    g["zg"] = zg
    g["loch_d"] = 4.0 if flansch else 3.4
    g["nut_ro"] = 172 / 2 - g["loch_d"] / 2 - 1.0
    g["nut_ri"] = g["nut_ro"] - g["nut_b"]
    return g


def profil(g):
    f = g["antrieb_form"]
    rk = ([(75.65 + g["zg"], 0.0), (75.65 + g["zg"], 4.0)] if g["kanal_anschluss"] == "kupplung"
          else [(g["r1"], 0.0)])
    r1, r2, wn, zc0, zc1, zt = g["r1"], g["r2"], g["wn"], g["z_c0"], g["z_c1"], g["z_top"]
    if f == "rund_aussen":
        ei, ea = [(r2, zc1), (r2, zt)], [(g["antrieb_d"] / 2, zt), (g["antrieb_d"] / 2, zc1)]
    elif f == "rund_innen":
        ei = [(r2, zc1), (r2, g["z_s0"]), (g["r_ms"], g["z_s0"]), (g["r_ms"], zt)]
        ea = [(g["r_ms"] + g["w_s"], zt), (g["r_ms"] + g["w_s"], g["z_s0"]), (r2 + wn, zc1)]
    else:
        ei, ea = [(r2, zc1), (r2, zt)], [(r2 + wn, zt), (r2 + wn, zc1)]
    return rk + [(r1, zc0)] + ei + ea + [(r1 + wn, zc0), (r1 + wn, g["FL_T"]), (95.0, g["FL_T"]), (95.0, 0.0)]


def ring(ro, ri, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(h)


def cad_modell(p):
    g = kenngroessen(p)
    pts = []
    for q in profil(g):                       # doppelte Punkte entfernen (OpenSCAD toleriert sie)
        if not pts or abs(q[0] - pts[-1][0]) > 1e-9 or abs(q[1] - pts[-1][1]) > 1e-9:
            pts.append(q)
    m = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    f = g["antrieb_form"]
    if f == "quadrat":
        a, zc1, zp0, zt = g["quadrat_kante"], g["z_c1"], g["z_p0"], g["z_top"]
        r0 = g["r2"] + g["wn"]
        sup = cq.Workplane("XY").add(cq.Solid.makeCone(r0, r0 + (zp0 - zc1), zp0 - zc1 + 0.01,
                                                       cq.Vector(0, 0, zc1)))
        sup = sup.union(cq.Workplane("XY").workplane(offset=zp0).circle(g["r_diag"] + 1).extrude(g["quadrat_dicke"]))
        sup = sup.intersect(cq.Workplane("XY").workplane(offset=zc1).rect(a, a).extrude(zt - zc1))
        sup = sup.cut(cq.Workplane("XY").workplane(offset=zc1 - 1).circle(g["r2"]).extrude(zt - zc1 + 2))
        m = m.union(sup)
    # Kanalflansch: Einsaetze bzw. Durchgangsbohrungen + Stifte, Dichtnut
    lk = [(86.0 * math.cos(math.radians(360 * i / 8)), 86.0 * math.sin(math.radians(360 * i / 8))) for i in range(8)]
    if g["kanal_anschluss"] == "flansch":
        m = m.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(lk).circle(2.0).extrude(6.2 + 1))
    else:
        m = m.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(lk).circle(1.7).extrude(g["FL_T"] + 2))
        st = [(86.0 * math.cos(math.radians(a)), 86.0 * math.sin(math.radians(a))) for a in (22.5, 202.5)]
        m = m.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(st).circle(1.5).extrude(g["FL_T"] + 2))
    if g["dichtnut"]:
        m = m.cut(ring(g["nut_ro"], g["nut_ri"], -1, g["nut_t"] + 1))
        if f == "rund_aussen":
            m = m.cut(ring(g["antrieb_d"] / 2 + 1, g["antrieb_d"] / 2 - g["nut_t"], g["z_top"] - 5 - g["nut_b"], g["nut_b"]))
        elif f == "rund_innen":
            m = m.cut(ring(g["r_ms"] + g["nut_t"], g["r_ms"] - 1, g["z_s0"] + 3, g["nut_b"]))
        else:
            m = m.cut(ring(g["r2"] + 1 + g["nut_b"], g["r2"] + 1, g["z_top"] - g["nut_t"], g["nut_t"] + 1))
    if f == "rund_innen" and g["schlitze"] > 0:
        L = 0.6 * g["stutzen_laenge"]
        for i in range(int(g["schlitze"])):
            sl = (cq.Workplane("XY").box(g["w_s"] + 2, 2, L + 1, centered=False)
                  .translate((g["r_ms"] - 1, -1, g["z_top"] - L))
                  .rotate((0, 0, 0), (0, 0, 1), 360 * i / g["schlitze"] + 45))
            m = m.cut(sl)
    if f == "quadrat":
        h = g["quadrat_lochabstand"] / 2
        m = m.cut(cq.Workplane("XY").workplane(offset=g["z_top"] - g["quadrat_loch_tiefe"])
                  .pushPoints([(sx * h, sy * h) for sx in (-1, 1) for sy in (-1, 1)])
                  .circle(g["quadrat_loch_d"] / 2).extrude(g["quadrat_loch_tiefe"] + 1))
    return m, g


# ---------------------------------------------------------------------------
# Geschwindigkeit in der Messstrecke
# ---------------------------------------------------------------------------

def betriebspunkt(q0, p0, k):
    """p0 (1 - Q/Q0) = k Q^2  ->  Q."""
    a, b, c = k, p0 / q0, -p0
    return (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)


def abschaetzung(name, g, antrieb):
    w = P.windkanal_verluste(P.Q_DESIGN)
    k_kanal = w["kanal"] / P.Q_DESIGN ** 2              # Pa/(m3/s)^2, Kanal bis zum Diffusoraustritt
    a150 = math.pi * 0.075 ** 2
    a2 = math.pi * (g["r2"] / 1000) ** 2
    zeta = 0.05 if g["r2"] < g["r1"] else 0.15          # Duese bzw. Diffusor <= 6 Grad (ANNAHME, Idelchik)
    k_ad = zeta * P.RHO_LUFT / 2 / (min(a2, a150) ** 2)
    k = k_kanal + k_ad
    a_mess = w["a_mess"]
    res = []
    for q0, p0 in ((antrieb["q0"][0], antrieb["p0"][0]), (antrieb["q0"][1], antrieb["p0"][1])):
        q = betriebspunkt(q0, p0, k)
        res.append(dict(q=q, v=q / a_mess, p=k * q * q))
    # Unterdruck am Kanalende (statisch) = Kanalverluste + Staudruck im Ø150 <= p_design (Kupplung, Haut)
    k_unter = k_kanal + P.RHO_LUFT / 2 / a150 ** 2
    q_zul = math.sqrt(P.COUPLING["p_design_pa"] / k_unter)
    v_lo, v_hi = res[0]["v"], res[1]["v"]
    return dict(name=name, art=antrieb["art"], v=(v_lo, v_hi), q=(res[0]["q"], res[1]["q"]),
                unterdruck=(res[0]["q"] ** 2 * k_unter, res[1]["q"] ** 2 * k_unter),
                v_zul=q_zul / a_mess, begrenzen=v_hi > q_zul / a_mess, quelle=antrieb["quelle"],
                k_kanal=k_kanal, zeta=zeta)


def main():
    ohne_stl = "--ohne-stl" in sys.argv
    sets = json.loads(PRESETS.read_text())["parameterSets"]
    antriebe = json.loads((AD / "antriebe.json").read_text())
    (AD / "stl").mkdir(exist_ok=True)
    (AD / "step").mkdir(exist_ok=True)
    oscad = os.environ.get("OPENSCAD", "openscad")
    if not ohne_stl and shutil.which(oscad) is None and not pathlib.Path(oscad).exists():
        print(f"OpenSCAD nicht gefunden ({oscad}); STL nicht neu erzeugt (OPENSCAD=... setzen)")
        ohne_stl = True
    erg, ok_all = [], True
    for name, p in sets.items():
        fn = dateiname(name)
        stl = AD / "stl" / f"{fn}.stl"
        if not ohne_stl:
            r = subprocess.run([oscad, "-o", str(stl), "-p", str(PRESETS), "-P", name, str(SCAD)],
                               capture_output=True, text=True)
            if r.returncode != 0 or not stl.exists():
                print(r.stderr[-2000:])
                raise SystemExit(f"OpenSCAD-Fehler bei {name}")
        m, g = cad_modell(p)
        cq.exporters.export(m, str(AD / "step" / f"{fn}.step"))
        v_cad = m.val().Volume()
        mesh = trimesh.load(stl) if stl.exists() else None
        v_stl = abs(mesh.volume) if mesh is not None else float("nan")
        dv = abs(v_stl - v_cad) / v_cad
        bb = m.val().BoundingBox()
        ok = m.val().isValid() and dv <= 0.01 and (mesh is None or mesh.is_watertight) and max(bb.xlen, bb.ylen, bb.zlen) <= 240
        ok_all &= ok
        a = abschaetzung(name, g, antriebe[name])
        a.update(datei=fn, volumen_cm3=v_cad / 1000, masse_g=v_cad / 1000 * 1.27, dv=dv, ok=ok,
                 hoehe=g["z_top"], halbwinkel=g["alpha"], grenze=g["grenze"], uebergang=g["l_t"],
                 form=g["antrieb_form"], d=g["quadrat_kante"] if g["antrieb_form"] == "quadrat" else g["antrieb_d"], bbox=(bb.xlen, bb.ylen, bb.zlen))
        erg.append(a)
        print(f"  {name:42s} {'OK  ' if ok else 'FAIL'} V {v_cad/1000:6.1f} cm3 (STL {dv*100:.2f} %), "
              f"H {g['z_top']:5.1f} mm, alpha {g['alpha']:4.1f} Grad, v {a['v'][0]:4.1f}-{a['v'][1]:4.1f} m/s"
              f"{' -> drosseln auf <= %.0f m/s' % a['v_zul'] if a['begrenzen'] else ''}")
    (AD / "ergebnis.json").write_text(json.dumps(erg, indent=1, ensure_ascii=False, default=float))
    schreibe_tabelle(erg)
    print("Adapter:", "ALLE OK" if ok_all else "FEHLER")
    return ok_all


def _f(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


def schreibe_tabelle(erg):
    rd = AD / "README.md"
    if not rd.exists():
        return
    zeilen = ["| Preset | Anschluss | Höhe | Halbwinkel | Masse PETG | Messstrecke 100 x 100 (Spanne) | Unterdruck am Kanal | Hinweis |",
              "|---|---|---|---|---|---|---|---|"]
    form = dict(rund_aussen="Stutzen außen Ø", rund_innen="Muffe für Ø", quadrat="Quadratflansch")
    for e in erg:
        hinw = (f"**auf ≤ {_f(e['v_zul'], 0)} m/s drosseln** (Kanal 300 Pa)" if e["begrenzen"] else "Kanal nicht überlastet")
        anschluss = f"{form[e['form']]} {_f(e['d'])}" if e["form"] != "quadrat" else f"{form[e['form']]} {_f(e['d'], 0)}"
        name = e["name"].replace("Lueft", "Lüft")
        zeilen.append(f"| {name} | {anschluss} | {_f(e['hoehe'], 0)} mm | {_f(e['halbwinkel'])}° (≤ {_f(e['grenze'], 0)}°) | "
                      f"{_f(e['masse_g'], 0)} g | {_f(e['v'][0])}-{_f(e['v'][1])} m/s | {_f(e['unterdruck'][0], 0)}-{_f(e['unterdruck'][1], 0)} Pa | {hinw} |")
    tab = "\n".join(zeilen)
    t = rd.read_text()
    a, b = "<!-- TABELLE-ANFANG -->", "<!-- TABELLE-ENDE -->"
    if a in t and b in t:
        t = t[:t.index(a) + len(a)] + "\n" + tab + "\n" + t[t.index(b):]
        rd.write_text(t)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

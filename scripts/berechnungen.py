"""Berechnungsdokumentation als PDF (Typst).

Schreibt alle Nachweise mit den aktuellen Zahlen nach
docs/pdf/src/daten.json und setzt daraus mit der Typst-Vorlage
docs/pdf/src/berechnungen.typ das PDF:

    docs/pdf/Berechnungen_Rev<N>.pdf    (N = params.REVISION)
    docs/pdf/Berechnungen_aktuell.pdf   (Kopie der aktuellen Revision)

Aeltere Revisionen bleiben liegen. Alle Zahlen kommen aus params/, den
Auslegungsfunktionen (Kuehlstrom, Festigkeit, Kennlinie) und dem
Pruefskript (out/pruefergebnis.json: Massen, Schwingungen,
Standsicherheit, Pruefungen) - nichts ist von Hand abgeschrieben. Jede
Seite traegt Revision, Commit-Kennung, Datum und die Kennung der
Parameterdatei; scripts/pruefe_berechnungen.py vergleicht diese Kennung mit
der aktuellen Parameterdatei.

Jeder Nachweis: Aufgabe, gegeben, gesucht, Formel (mit Quelle), Einsetzen
mit Einheiten, Ergebnis, Bewertung gegen den Grenzwert; ANNAHMEN markiert.

Aufruf: python scripts/berechnungen.py   (laeuft in generate_all.py nach
dem Pruefskript)
"""
import re
import sys
import json
import math
import shutil
import datetime
import subprocess
import tempfile
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from params import parameters as P          # noqa: E402
from params import aero as AERO             # noqa: E402

PDF_DIR = ROOT / "docs" / "pdf"
SRC_DIR = PDF_DIR / "src"
RESULTS = ROOT / "out" / "pruefergebnis.json"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def params_hash():
    from scripts._params_hash import params_hash as _ph
    return _ph()


# ---------------------------------------------------------------------------
# Formatierung (deutsche Dezimalzahlen, Typst-Mathematik)
# ---------------------------------------------------------------------------

def f(x, nd=2):
    """Zahl als Text mit Dezimalkomma und echtem Minuszeichen."""
    if x is None:
        return "-"
    if isinstance(x, str):
        return x
    s = f"{x:,.{nd}f}".replace(",", " ").replace(".", ",").replace(" ", " ")
    if abs(x) < 10000:
        s = s.replace(" ", "")
    return s.replace("-", "−")


def v(x, nd=2, unit=""):
    """Zahl mit Einheit als Typst-Mathe-Ausdruck (fuer Einsetzen/Ergebnis)."""
    return f'"{f(x, nd)}{(" " + u(unit)) if unit else ""}"'


def u(unit):
    """Einheit allein (Spalte 'Einheit' in der Tabelle gegeben)."""
    return unit.replace("m3/s", "m³/s").replace("kg/m3", "kg/m³").replace("m2/s", "m²/s") \
        .replace("mm2", "mm²").replace("m2", "m²").replace("mm3", "mm³").replace("A2s", "A²s").replace("s-1", "1/s")


# ---------------------------------------------------------------------------
# Dokumentbausteine
# ---------------------------------------------------------------------------

ANNAHMEN = []          # (Kapitel, Text, Begruendung)
OFFEN = []             # (Kapitel, Was messen/bestaetigen, Wie)
QUELLEN = {}           # Kuerzel -> Eintrag
KAPITEL = []

QUELLEN_LISTE = {
    "Barlow": "Barlow, J. B.; Rae, W. H.; Pope, A.: Low-Speed Wind Tunnel Testing. 3. Aufl., Wiley, New York 1999, Kap. 3 (Verluste der Kanalabschnitte).",
    "Idelchik": "Idelchik, I. E.: Handbook of Hydraulic Resistance. 3. Aufl., Begell House 1994 (Einlauf, Gitter, Diffusor).",
    "Kirschmer": "Kirschmer, O.: Untersuchungen ueber den Gefaellsverlust an Rechen. Mitt. Hydraul. Inst. TH Muenchen 1 (1926); Beiwerte nach Idelchik.",
    "Schlichting": "Schlichting, H.; Gersten, K.: Grenzschicht-Theorie. 10. Aufl., Springer 2006 (Blasius-Gesetz, Rohrreibung).",
    "Dixon": "Dixon, S. L.; Hall, C. A.: Fluid Mechanics and Thermodynamics of Turbomachinery. 7. Aufl., Butterworth-Heinemann 2014 (Geschwindigkeitsdreiecke, radiales Gleichgewicht, de Haller, Carter-Regel).",
    "Lieblein": "Lieblein, S.; Schwenk, F. C.; Broderick, R. L.: Diffusion Factor for Estimating Losses and Limiting Blade Loadings in Axial-Flow-Compressor Blade Elements. NACA RM E53D01, 1953.",
    "Lakshminarayana": "Lakshminarayana, B.: Fluid Dynamics and Heat Transfer of Turbomachinery. Wiley 1996 (Spaltverlust).",
    "Eck": "Eck, B.: Ventilatoren. 5. Aufl., Springer 1972 (Axialventilatoren, Kennlinien).",
    "Bohl": "Bohl, W.; Elmendorf, W.: Stroemungsmaschinen 1. 11. Aufl., Vogel 2013 (Kennzahlen, Cordier-Diagramm, Affinitaetsgesetze).",
    "Roark": "Young, W. C.; Budynas, R. G.: Roark's Formulas for Stress and Strain. 7. Aufl., McGraw-Hill 2002 (Ring unter radialen Einzellasten, rotierende Scheibe).",
    "Gross": "Gross, D.; Hauger, W.; Schroeder, J.; Wall, W. A.: Technische Mechanik 2 - Elastostatik. Springer (Zug, Schub, Biegung, Gestaltaenderungshypothese).",
    "ISO21940": "ISO 21940-11:2016 Mechanische Schwingungen - Auswuchten von Rotoren - Teil 11: Rotoren mit starrem Verhalten (Auswuchtguete G).",
    "ISO14694": "ISO 14694:2003 Industrieventilatoren - Anforderungen an Auswuchtguete und Schwingungspegel (Kategorie BV-3: G 6.3).",
    "ISO13857": "DIN EN ISO 13857:2020 Sicherheit von Maschinen - Sicherheitsabstaende gegen das Erreichen von Gefaehrdungsbereichen (Tab. 4).",
    "ISO2768": "DIN ISO 2768-1 Allgemeintoleranzen (m: FDM, f: SLS/SLA).",
    "PA2200": "EOS GmbH: PA 2200 Materialdatenblatt (SLS-PA12): Zugfestigkeit 48 MPa, E 1650 MPa, Dichte gesintert, HDT.",
    "PETG": "Bambu Lab: PETG HF Technical Data Sheet (Dichte, HDT).",
    "TPU68D": "Bambu Lab: TPU for AMS Technical Data Sheet (68D, E-Modul, Festigkeit je Druckrichtung).",
    "MeanWell": "Mean Well: LRS-350-24 Datenblatt und Installationsanleitung (Wirkungsgrad, Eingangsstrom, Einschaltstrom, Leitungsquerschnitte).",
    "DPower": "D-Power / Derkum Modellbau: BULLET 4108-320 Motor & Regler System, Haendlerangaben (KV, Strom, Leistung, Masse).",
    "Gent": "Gent, A. N.: On the relation between indentation hardness and Young's modulus. Trans. IRI 34 (1958) 46-57 (Shore A -> E).",
    "Pruefring": "Eigene Messung am gedruckten Pruefring 10 (PETG, Rev. 5), 6 Durchmesser, Wand, Naht (params.PRUEFRING_MESSUNG).",
    "VDI2230": "VDI 2230 Blatt 1:2015 Systematische Berechnung hochbeanspruchter Schraubenverbindungen (Vorspannkraft aus Anzugsmoment, Reibschluss).",
    "Pruefskript": "scripts/pruefskript.py: Geometrie-, Kollisions- und Rechennachweise an den erzeugten Bauteilen (out/pruefergebnis.json).",
    "Bericht": "docs/Auslegungsbericht.md (Begruendungen, Variantenvergleiche).",
    "VDE": "DIN VDE 0100-430 / IEC 60364-4-43 (Schutz bei Ueberstrom), Herstellertabellen der Sicherungen.",
    "VDI": "VDI-Waermeatlas, 11. Aufl., Springer 2013 (Waermebilanz durchstroemter Gehaeuse, Auftriebslueftung).",
    "Konvention": "Konstruktionsregel des Projekts (params/parameters.py, Kommentar an der Stelle).",
    "SovranKlomp": "Sovran, G.; Klomp, E. D.: Experimentally determined optimum geometries for rectilinear diffusers with rectangular, conical or annular cross-section. In: Fluid Mechanics of Internal Flow, Elsevier, Amsterdam 1967, S. 270-319.",
    "MeanWellGST": "Mean Well: GST280A-SPEC (2026-04-03) und GST220A-SPEC (2024-10-30), Tischnetzteile 24 V (Nennstrom, Schutzschaltungen, Einschaltstrom, Stecker, Derating).",
    "Molex": "Molex: Mini-Fit Jr. 5557/5559, Gehaeuse 39-01-2060 und 39-01-2066 (Kontaktbelastbarkeit je Polzahl und Querschnitt, Kontaktwiderstand).",
    "EN1506": "DIN EN 1506:2007 Lueftung von Gebaeuden - Luftleitungen und Formstuecke aus Blech mit rundem Querschnitt - Masse (Einsteckenden d1).",
    "Timoshenko": "Timoshenko, S. P.; Gere, J. M.: Theory of Elastic Stability. 2. Aufl., McGraw-Hill, New York 1961, Kap. 7 (Knicken von Ringen und Boegen).",
}


def Q(*keys):
    for k in keys:
        QUELLEN[k] = QUELLEN_LISTE[k]
    return ", ".join(f"[{k}]" for k in keys)


class Kapitel:
    def __init__(self, nr, titel, einleitung=""):
        self.d = dict(nr=nr, titel=titel, einleitung=einleitung, bloecke=[])
        self.nr = nr
        self.n = 0
        KAPITEL.append(self.d)

    def text(self, t, titel=None):
        self.d["bloecke"].append(dict(typ="text", titel=titel, text=t))

    def tabelle(self, titel, kopf, zeilen, fuss=None, breiten=None):
        self.d["bloecke"].append(dict(typ="tabelle", titel=titel, kopf=kopf,
                                      zeilen=[[str(c) for c in z] for z in zeilen], fuss=fuss,
                                      breiten=breiten))

    def annahme(self, text, grund, offen=None):
        ANNAHMEN.append(dict(kap=self.nr, text=text, grund=grund))
        self.d["bloecke"].append(dict(typ="annahme", text=text, grund=grund))
        if offen and not any(o["text"] == offen for o in OFFEN):
            OFFEN.append(dict(kap=self.nr, text=offen))

    def nachweis(self, titel, aufgabe):
        self.n += 1
        nw = Nachweis(f"{self.nr}.{self.n}", titel, aufgabe, self)
        self.d["bloecke"].append(nw.d)
        return nw


_ZAHL = re.compile(r'(?<![\w".])(\d+)\.(\d+)(?![\w"])')


def _komma(m):
    """Dezimalpunkt in Formeln -> Dezimalkomma (als Text, sonst setzt Typst ein Komma mit Abstand)."""
    out, inq = [], False
    for teil in re.split(r'(")', m):
        if teil == '"':
            inq = not inq
            out.append(teil)
        else:
            out.append(teil if inq else _ZAHL.sub(r'"\1,\2"', teil))
    # f_"x"(r): Klammer nicht in den Index ziehen
    return re.sub(r'(_"[^"]*")\(', r'\1 (', "".join(out))


class Nachweis:
    def __init__(self, nr, titel, aufgabe, kap):
        self.kap = kap
        self.d = dict(typ="nachweis", nr=nr, titel=titel, aufgabe=aufgabe, gegeben=[], gesucht="",
                      formel=[], quelle="", einsetzen=[], ergebnis="", grenzwert="", ok=None,
                      bewertung="", annahmen=[])

    def g(self, sym, x, unit="", herkunft="", nd=2, annahme=None):
        """Gegeben: Formelzeichen (Typst-Mathe), Wert, Einheit, Herkunft."""
        self.d["gegeben"].append([sym, f(x, nd), u(unit), herkunft + (" - ANNAHME" if annahme else "")])
        if annahme:
            self.annahme(annahme[0], annahme[1], annahme[2] if len(annahme) > 2 else None)
        return self

    def annahme(self, text, grund, offen=None):
        self.d["annahmen"].append(dict(text=text, grund=grund))
        if not any(a["text"] == text for a in ANNAHMEN):
            ANNAHMEN.append(dict(kap=self.kap.nr, text=text, grund=grund))
        if offen and not any(o["text"] == offen for o in OFFEN):
            OFFEN.append(dict(kap=self.kap.nr, text=offen))
        return self

    def such(self, t):
        self.d["gesucht"] = t
        return self

    def formel(self, m, *quellen):
        self.d["formel"].append(_komma(m))
        if quellen:
            self.d["quelle"] = Q(*quellen)
        return self

    def ein(self, m):
        self.d["einsetzen"].append(_komma(m))
        return self

    def erg(self, m):
        self.d["ergebnis"] = _komma(m)
        return self

    def bew(self, grenzwert, ok, text=""):
        self.d["grenzwert"] = grenzwert
        self.d["ok"] = ok if ok is None else bool(ok)
        self.d["bewertung"] = text
        return self


# ---------------------------------------------------------------------------
# Revisionsvergleich: Parameterdatei alter Commits aus git
# ---------------------------------------------------------------------------

_REV_SNIPPET = r'''
import sys, json
sys.path.insert(0, sys.argv[1])
from params import parameters as P
ml = P.MEANLINE; st = ml.stations
g = lambda n, d=None: getattr(P, n, d)
ga = lambda o, n: getattr(o, n, None)
eta = g("ETA_STUFE", g("ETA_AERO", g("ETA_HYDRAULISCH")))
pw = g("POWER", {}) or {}
out = dict(n=P.N_RPM_DESIGN, d_hub=P.D_HUB, z_r=P.Z_ROTOR, z_s=P.Z_STATOR,
           sig_sh=st[0].solidity_stator, sig_rh=st[0].solidity_rotor,
           F=g("VORTEX_SHARE", 0.0), eta=eta, w=ga(ml, "w_specific"),
           dh_r=min(s.de_haller for s in st), dh_s=min(s.de_haller_stator for s in st),
           D_r=max(s.diffusion_rotor for s in st), D_s=max(s.diffusion_stator for s in st),
           twist=st[-1].stagger_rotor_deg - st[0].stagger_rotor_deg,
           t_blech=P.CONTAINMENT.get("sheet_thickness"),
           dp_ein=ga(ml, "dp_einbauten"),
           p_welle=pw.get("p_shaft_w", pw.get("p_welle_w")))
print(json.dumps(out))
'''


def rev_values(commit):
    if commit is None:
        return json.loads(subprocess.run([sys.executable, "-c", _REV_SNIPPET, str(ROOT)],
                                         capture_output=True, text=True, check=True).stdout)
    with tempfile.TemporaryDirectory() as td:
        pd = pathlib.Path(td) / "params"
        pd.mkdir()
        names = subprocess.run(["git", "ls-tree", "--name-only", commit, "params/"], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.split()
        for nm in names:
            if nm.endswith(".py"):
                (pathlib.Path(td) / nm).write_bytes(subprocess.run(
                    ["git", "show", f"{commit}:{nm}"], cwd=ROOT, capture_output=True, check=True).stdout)
        r = subprocess.run([sys.executable, "-c", _REV_SNIPPET, td], capture_output=True, text=True, cwd=td)
        if r.returncode != 0:
            return None
        return json.loads(r.stdout.strip().splitlines()[-1])


# ---------------------------------------------------------------------------
# Inhalt
# ---------------------------------------------------------------------------

def build(R):
    ML = P.MEANLINE
    ST = ML.stations
    PB = P.POWER
    rho, Qd, dpd, n0 = P.RHO_LUFT, P.Q_DESIGN, P.DP_T_DESIGN, P.N_RPM_DESIGN
    om = 2 * math.pi * n0 / 60.0
    nu = AERO.NU_LUFT
    W = P.WINDKANAL
    WK = P.windkanal_verluste()
    EV = P.einbau_verluste()
    SIM = _load("export_simulation")
    KS = _load("kuehlstrom")
    kn = KS.nachweis()
    FE = _load("festigkeit")
    fe = FE.nachweis()
    sw = R["schwingung"]
    swk = R["schwingung_konst"]
    masses = {(int(k) if k.isdigit() else k): x for k, x in R["masses"].items()}

    # ======================================================================
    k = Kapitel(1, "Anforderungen und Auslegungspunkt",
                "Der Ventilator saugt am Ende eines Eiffel-Windkanals (offener Kreislauf) die Luft "
                "durch Einlauf, Gleichrichter, Duese, Messstrecke und Diffusor und blaest sie ins Freie. "
                "Vorgaben aus dem Auftrag; die Messstrecke bestimmt den Volumenstrom.")
    k.tabelle("Vorgaben und Hauptgroessen", ["Groesse", "Zeichen", "Wert", "Herkunft"], [
        ["Volumenstrom", "Q", f"{f(Qd, 3)} m³/s", "Vorgabe (params.Q_DESIGN)"],
        ["Totaldruckerhoehung Ventilator", "Δp_t", f"{f(dpd, 0)} Pa", "Vorgabe (params.DP_T_DESIGN)"],
        ["Luftdichte (20 °C)", "ρ", f"{f(rho)} kg/m³", "Vorgabe"],
        ["kinematische Viskositaet (20 °C)", "ν", f"{f(nu * 1e6, 2)}·10⁻⁶ m²/s", "params/aero.py"],
        ["Kanal-Innendurchmesser", "D", f"{f(P.DUCT_ID, 0)} mm", "Vorgabe"],
        ["Messstrecke", "b x h", f"{f(W['mess_b'] * 1e3, 0)} x {f(W['mess_h'] * 1e3, 0)} mm", "Vorgabe"],
        ["Nenndrehzahl", "n", f"{f(n0, 0)} 1/min", "gewaehlt, Kap. 3.3"],
        ["Ueberdrehzahl (Probelauf, Containment)", "1,2·n", f"{f(n0 * P.N_OVERSPEED_FACTOR, 0)} 1/min", "Vorgabe"],
        ["Spitzenspiel radial", "δ", f"{f(P.TIP_CLEARANCE)} mm", "Vorgabe"],
        ["Nabendurchmesser", "D_N", f"{f(P.D_HUB, 0)} mm", "gewaehlt, Kap. 3.1"],
        ["Schaufelzahlen Rotor / Leitrad", "Z", f"{P.Z_ROTOR} / {P.Z_STATOR}", "gewaehlt (teilerfremd)"],
    ])
    a_m = WK["a_mess"]
    k.nachweis("Geschwindigkeit in der Messstrecke", "Welche Geschwindigkeit stellt sich beim Auslegungs-"
               "volumenstrom in der Messstrecke ein?") \
        .g("Q", Qd, "m3/s", "Vorgabe", 3).g("b", W["mess_b"], "m", "Vorgabe", 3).g("h", W["mess_h"], "m", "Vorgabe", 3) \
        .such("Geschwindigkeit c_M in der Messstrecke") \
        .formel('c_"M" = Q / A_"M" = Q / (b dot h)', "Bohl") \
        .ein(f'c_"M" = {v(Qd, 3, "m3/s")} / ({v(W["mess_b"], 3, "m")} dot {v(W["mess_h"], 3, "m")})') \
        .erg(f'c_"M" = {v(WK["v_mess"], 1, "m/s")}') \
        .bew("kleiner Windkanal: 20-30 m/s ueblich", 20 <= WK["v_mess"] <= 35,
             "Im ueblichen Bereich fuer Versuche mit kleinen Modellen (Tragfluegel, Fahrzeugmodelle).")
    c_k = WK["v_kanal"]
    k.nachweis("Geschwindigkeit und Staudruck im Kanal Ø150", "Wie schnell stroemt die Luft im Kanal am "
               "Ventilator, und welcher Staudruck geht am Austritt verloren?") \
        .g("Q", Qd, "m3/s", "Vorgabe", 3).g("D", P.DUCT_ID / 1000, "m", "Vorgabe", 3).g(r"rho", rho, "kg/m3", "Vorgabe") \
        .such("c_K, q_K") \
        .formel('c_"K" = (4 Q)/(pi D^2) , quad q_"K" = rho/2 c_"K"^2', "Bohl") \
        .ein(f'c_"K" = (4 dot {v(Qd, 3, "m3/s")})/(pi dot ({v(P.DUCT_ID / 1000, 3, "m")})^2)') \
        .ein(f'q_"K" = {v(rho, 2, "kg/m3")} / 2 dot ({v(c_k, 2, "m/s")})^2') \
        .erg(f'c_"K" = {v(c_k, 2, "m/s")} , quad q_"K" = {v(WK["q_kanal"], 1, "Pa")}') \
        .bew("-", None, "Der Staudruck am Austritt ist ein grosser Teil des Druckbudgets (Kap. 2).")
    k.nachweis("Reynoldszahl der Messstrecke", "Ist die Stroemung in der Messstrecke turbulent "
               "(Gueltigkeit des Reibungsgesetzes)?") \
        .g('c_"M"', WK["v_mess"], "m/s", "Nachweis 1.1", 1).g('d_"h"', WK["d_h"], "m", "2bh/(b+h)", 3) \
        .g("nu", nu * 1e6, "·10⁻⁶ m²/s", "params/aero.py") \
        .such("Re_M") \
        .formel('"Re"_"M" = (c_"M" d_"h")/nu', "Schlichting") \
        .ein(f'"Re"_"M" = ({v(WK["v_mess"], 1, "m/s")} dot {v(WK["d_h"], 3, "m")})/({v(nu * 1e6, 3, "")} dot 10^(-6) "m"^2"/s")') \
        .erg(f'"Re"_"M" = {v(WK["re_mess"] / 1e5, 2, "")} dot 10^5') \
        .bew("Re > 2300 (turbulent)", WK["re_mess"] > 2300, "Turbulent; Blasius-Gesetz gueltig bis ca. 10⁵-10⁶.")

    # ======================================================================
    k = Kapitel(2, "Druckbudget und Anlagenkennlinie",
                "Der Ventilator muss alle Totaldruckverluste des Kanals vor ihm und den Austrittsverlust "
                "hinter ihm decken. Die Verluste im Ventilator selbst (Kupplung, Strebe, Heckkegel, "
                "Auslassgitter) zieht die Stufe intern ab (Kap. 4). Jeder Verlust Δp = ζ·q mit dem "
                "Staudruck q am Bezugsquerschnitt.")
    for a_txt, g_txt in [
        ("Windkanal: Messstrecke 300 mm lang, Kontraktion 9 (Beruhigungskammer 300 x 300 mm), Duese 300 mm",
         "Kanal nicht vermessen; typische Proportionen kleiner Lehrkanaele (Barlow Kap. 3)"),
        ("Einlauf ζ 0,05, Waben ζ 0,5, 2 Siebe mit Porositaet 0,60, Modell c_D 1,0 bei 5 % Versperrung, Diffusorwirkungsgrad 0,85",
         "Literaturwerte Barlow/Idelchik; Modell konservativ als stumpfer Koerper"),
    ]:
        k.annahme(a_txt, g_txt, "Windkanal vermessen (Messstrecke, Duese, Siebe, Diffusor) und Druckabfall "
                  "Kammer -> Messstrecke -> Ventilator mit Prandtl-Sonde messen")
    qk, qm = WK["q_kammer"], WK["q_mess"]
    k.nachweis("Staudruecke an den Bezugsquerschnitten", "Wie gross sind die Staudruecke in "
               "Beruhigungskammer und Messstrecke?") \
        .g('A_"M"', a_m, "m2", "Kap. 1", 4).g("K", W["kontraktion"], "", "Kontraktionsverhaeltnis", 1,
                                            annahme=("Kontraktionsverhaeltnis 9", "typisch 6-10 (Barlow)")) \
        .such("q_Kammer, q_M") \
        .formel('q = rho/2 (Q/A)^2 , quad A_"Kammer" = K dot A_"M"', "Barlow") \
        .ein(f'q_"Kammer" = {v(rho, 2, "kg/m3")}/2 dot ({v(Qd, 3, "m3/s")} / {v(WK["a_kammer"], 3, "m2")})^2') \
        .ein(f'q_"M" = {v(rho, 2, "kg/m3")}/2 dot ({v(WK["v_mess"], 1, "m/s")})^2') \
        .erg(f'q_"Kammer" = {v(qk, 2, "Pa")} , quad q_"M" = {v(qm, 1, "Pa")}') \
        .bew("-", None, "Gleichrichter und Siebe stehen im langsamen Querschnitt: ihre Verluste sind klein.")
    k.nachweis("Siebe (Turbulenzsiebe)", "Welchen Druckverlust verursachen die Siebe?") \
        .g("beta", W["sieb_porositaet"], "", "offene Flaeche", 2,
           annahme=("Sieb-Porositaet 0,60", "typisch 0,57-0,64 (Barlow)")) \
        .g('K_"mesh"', W["sieb_k_mesh"], "", "Metalldraht, Re_Draht > 400 (Barlow)", 1) \
        .g('n_"S"', W["siebe"], "", "Anzahl", 0).g('q_"Kammer"', qk, "Pa", "Nachweis 2.1") \
        .such("Δp_Siebe") \
        .formel('K_"S" = K_"mesh" (1 - beta) + ((1 - beta)/beta)^2 , quad Delta p = n_"S" K_"S" q_"Kammer"', "Barlow") \
        .ein(f'K_"S" = {v(W["sieb_k_mesh"], 1)} dot (1 - {v(W["sieb_porositaet"], 2)}) + ((1 - {v(W["sieb_porositaet"], 2)})/{v(W["sieb_porositaet"], 2)})^2 = {v(WK["k_sieb"], 3)}') \
        .ein(f'Delta p = {W["siebe"]} dot {v(WK["k_sieb"], 3)} dot {v(qk, 2, "Pa")}') \
        .erg(f'Delta p_"Siebe" = {v(WK["teile"]["siebe"], 1, "Pa")}') \
        .bew("-", None, "")
    k.nachweis("Duese und Messstrecke (Wandreibung)", "Welche Reibungsverluste entstehen in Duese und "
               "Messstrecke?") \
        .g('"Re"_"M"', WK["re_mess"], "", "Nachweis 1.3", 0) \
        .g('L_"D"', W["duese_l"], "m", "Duesenlaenge", 3, annahme=("Duesenlaenge 300 mm", "ca. 1-1,5 x Eintrittshoehe")) \
        .g('L_"M"', W["mess_l"], "m", "Messstreckenlaenge", 3, annahme=("Messstreckenlaenge 300 mm", "3 x hydraulischer Durchmesser")) \
        .g('d_"h"', WK["d_h"], "m", "Kap. 1", 3).g('q_"M"', qm, "Pa", "Nachweis 2.1", 1) \
        .such("λ, Δp_Duese, Δp_M") \
        .formel('lambda = 0.3164 / "Re"^(1\\/4) , quad Delta p_"D" = 0.32 lambda L_"D"/d_"h" q_"M" , quad Delta p_"M" = lambda L_"M"/d_"h" q_"M"', "Schlichting", "Barlow") \
        .ein(f'lambda = "0,3164" / ({v(WK["re_mess"], 0)})^(1\\/4) = {v(WK["lam"], 4)}') \
        .ein(f'Delta p_"D" = "0,32" dot {v(WK["lam"], 4)} dot {v(W["duese_l"], 2)}/{v(WK["d_h"], 2)} dot {v(qm, 1, "Pa")}') \
        .ein(f'Delta p_"M" = {v(WK["lam"], 4)} dot {v(W["mess_l"], 2)}/{v(WK["d_h"], 2)} dot {v(qm, 1, "Pa")}') \
        .erg(f'Delta p_"D" = {v(WK["teile"]["duese"], 1, "Pa")} , quad Delta p_"M" = {v(WK["teile"]["messstrecke"], 1, "Pa")}') \
        .bew("-", None, "Glatte Wand angenommen (Holz lackiert / Acryl).")
    k.nachweis("Modell in der Messstrecke", "Welchen Druckverlust verursacht ein Modell?") \
        .g('c_"D"', W["modell_cd"], "", "Widerstandsbeiwert", 1,
           annahme=("Modell: c_D 1,0", "stumpfer Koerper, konservativ (Tragfluegel deutlich weniger)")) \
        .g('A_"Mod"/A_"M"', W["modell_blockage"], "", "Versperrung", 2,
           annahme=("Modell-Versperrung 5 %", "ueblich <= 5-7,5 % (Barlow)")) \
        .g('q_"M"', qm, "Pa", "Nachweis 2.1", 1) \
        .such("Δp_Modell (Impulssatz: Widerstand / Querschnitt)") \
        .formel('Delta p_"Mod" = F_"W" / A_"M" = c_"D" (A_"Mod")/(A_"M") q_"M"', "Barlow") \
        .ein(f'Delta p_"Mod" = {v(W["modell_cd"], 1)} dot {v(W["modell_blockage"], 2)} dot {v(qm, 1, "Pa")}') \
        .erg(f'Delta p_"Mod" = {v(WK["teile"]["modell"], 1, "Pa")}') \
        .bew("-", None, "Ohne Modell entfaellt dieser Anteil.")
    k.nachweis("Diffusor Messstrecke -> Ø150", "Wie viel Totaldruck verliert der Diffusor?") \
        .g('eta_"Diff"', W["diffusor_eta"], "", "Diffusorwirkungsgrad", 2,
           annahme=("Diffusorwirkungsgrad 0,85", "gut ausgefuehrter Diffusor 0,8-0,9 (Barlow)")) \
        .g('A_"M"/A_"K"', WK["ar"], "", "Flaechenverhaeltnis", 3).g('q_"M"', qm, "Pa", "Nachweis 2.1", 1) \
        .such("Δp_Diff") \
        .formel('Delta p_"Diff" = (1 - eta_"Diff") (1 - (A_"M"/A_"K")^2) q_"M"', "Barlow", "Idelchik") \
        .ein(f'Delta p_"Diff" = (1 - {v(W["diffusor_eta"], 2)}) dot (1 - {v(WK["ar"], 3)}^2) dot {v(qm, 1, "Pa")}') \
        .erg(f'Delta p_"Diff" = {v(WK["teile"]["diffusor"], 1, "Pa")}') \
        .bew("-", None, "")
    # Ventilator-interne Verluste
    B = P.DRUCKBUDGET
    gl, zg, phig = P.grille_loss_pa(EV["q_duct"])
    gap, kr = P.grille_gap()
    G = P.AUSLASSGITTER
    phi_g, a_sp = P.grille_phi()
    k.nachweis("Auslassgitter 09 (im Ventilator)", "Welchen Verlust verursacht das fingersichere "
               "Auslassgitter mit flach aufliegenden Ringlamellen?") \
        .g("t", G["slat_t"], "mm", "Lamellendicke", 1).g("b", gap, "mm", "lichte Weite (6 Ringe)", 2) \
        .g("beta_K", B["kirschmer_beta_stumpf"], "", "Formbeiwert stumpfe Vorderkante", 2,
           annahme=("Kirschmer β = 2,0 fuer stumpfe Vorderkante mit schlankem Ablauf",
                    "zwischen Rechteckstab 2,42 und Halbrundnase 1,83", "Kennlinie bei mehreren Drosselstellungen messen (CSV-Import im Viewer) und mit Kap. 5 vergleichen")) \
        .g('c_"D,Sp"', B["cd_speiche_stumpf"], "", "Speichen", 1, annahme=("Speichen c_D 1,2", "stumpfe Stege")) \
        .g('a_"Sp"', a_sp, "", "Speichen-Flaechenanteil", 4).g("phi_G", phi_g, "", "offene Flaeche", 3) \
        .g('q_"K"', EV["q_duct"], "Pa", "Nachweis 1.2", 1) \
        .such("ζ_G, Δp_G") \
        .formel('zeta_"G" = beta_K (t/b)^(4\\/3) + c_"D,Sp" a_"Sp"/phi_G^2 , quad Delta p_"G" = zeta_"G" q_"K"', "Kirschmer", "Idelchik") \
        .ein(f'zeta_"G" = {v(B["kirschmer_beta_stumpf"], 1)} dot ({v(G["slat_t"], 1)}/{v(gap, 2)})^(4\\/3) + {v(B["cd_speiche_stumpf"], 1)} dot {v(a_sp, 4)}/{v(phi_g, 3)}^2 = {v(zg, 3)}') \
        .erg(f'Delta p_"G" = {v(zg, 3)} dot {v(EV["q_duct"], 1, "Pa")} = {v(gl, 1, "Pa")}') \
        .bew(f"Fingerschutz {Q('ISO13857')}: Schlitz <= 12 mm bei >= 100 mm Abstand", gap <= 12.0,
             f"Lichte Weite {f(gap, 1)} mm. Duennere Lamellen oder weniger Speichen senkten den Verlust, "
             "schwaechten aber den Schutz.")
    k.tabelle("Druckverluste im Ventilator (zieht die Stufe ab, Kap. 4)", ["Stelle", "Modell", "Δp [Pa]"], [
        ["Kupplung + Einlauf bis Rotor", f"λ·L/D·q, λ = {f(B['lambda_wand'], 3)} (ANNAHME)", f(EV["zulauf"], 1)],
        ["Kabelstrebe", f"c_D = {f(B['cd_strebe'], 2)} (ANNAHME) · q_Ring", f(EV["strebe"], 1)],
        ["Heckkegel", f"{f(B['heck_faktor'], 1)} x Borda-Carnot (ANNAHME)", f(EV["heckkegel"], 1)],
        ["Auslassgitter 09", "Nachweis 2.6", f(EV["gitter"], 1)],
        ["Summe Δp_Einbauten", "", f(EV["summe"], 1)],
    ])
    T = WK["teile"]
    rows = [["Einlauf", "ζ·q_Kammer", f(T["einlauf"], 1)], ["Waben", "ζ·q_Kammer", f(T["wabe"], 1)],
            ["Siebe", "Nachweis 2.2", f(T["siebe"], 1)], ["Duese", "Nachweis 2.3", f(T["duese"], 1)],
            ["Messstrecke", "Nachweis 2.3", f(T["messstrecke"], 1)], ["Modell", "Nachweis 2.4", f(T["modell"], 1)],
            ["Diffusor", "Nachweis 2.5", f(T["diffusor"], 1)], ["Summe Kanal", "", f(WK["kanal"], 1)],
            ["Austritt (Staudruck im Kanal geht im Freistrahl verloren)", "q_K, Nachweis 1.2", f(WK["austritt"], 1)],
            ["Bedarf der Anlage bei Q", "", f(WK["gesamt"], 1)],
            ["Vorgabe Ventilator Δp_t", "", f(dpd, 0)]]
    k.tabelle(f"Druckbudget der Anlage bei Q = {f(Qd, 2)} m³/s (ANNAHMEN Kap. 2)", ["Abschnitt", "Herkunft", "Δp [Pa]"], rows)
    # Anlagenkennlinie und Betriebspunkt im geschaetzten Kanal
    k_an = WK["gesamt"] / Qd ** 2
    curve = [SIM.fan_point(p) for p in SIM.PHI]
    phi_w = None
    for a, b in zip(curve, curve[1:]):
        da = a["dp"] - k_an * a["q"] ** 2
        db = b["dp"] - k_an * b["q"] ** 2
        if da > 0 >= db:
            phi_w = a["phi"] + da / (da - db) * (b["phi"] - a["phi"])
            break
    q_w = phi_w * Qd
    n_w = n0 / phi_w
    v_w = q_w / a_m
    k.nachweis("Anlagenkennlinie und Betriebspunkt im abgeschaetzten Kanal", "Welcher Volumenstrom stellt "
               "sich bei Nenndrehzahl ein, wenn der Kanal so viel Druck verlangt wie abgeschaetzt, und welche "
               "Drehzahl braucht es fuer Q = 0,30 m³/s?") \
        .g('Delta p_"A"', WK["gesamt"], "Pa", "Druckbudget bei Q", 1).g("Q", Qd, "m3/s", "Vorgabe", 3) \
        .g("n", n0, "1/min", "Nenndrehzahl", 0) \
        .such("Kennlinienbeiwert k_A, Betriebspunkt Q_B, Drehzahl n_0,30") \
        .formel('Delta p_"A"(Q) = k_"A" Q^2 , quad Delta p_"Vent"(phi) = k_"A" (phi Q_"0")^2 , quad n_"0,30" = n / phi_"B"', "Bohl") \
        .ein(f'k_"A" = {v(WK["gesamt"], 1, "Pa")} / ({v(Qd, 2, "m3/s")})^2 = {v(k_an, 0, "Pa s²/m⁶")}') \
        .ein(f'"Schnittpunkt mit der Ventilatorkennlinie (Kap. 5):" quad phi_"B" = {v(phi_w, 3)}') \
        .erg(f'Q_"B" = {v(q_w, 3, "m3/s")} , quad c_"M" = {v(v_w, 1, "m/s")} , quad n_"0,30" = {v(n_w, 0, "1/min")}') \
        .bew(f"n_0,30 <= 1,2·n = {f(1.2 * n0, 0)} 1/min (Drehzahlreserve)", n_w <= 1.2 * n0,
             "Mit diesen ANNAHMEN verlangt der Kanal mehr als die Vorgabe 250 Pa; die Drehzahlreserve "
             "deckt das. Die Rechnung im Viewer verwendet weiter die Vorgabe-Kennlinie 250 Pa·(Q/0,3)².")

    # ======================================================================
    k = Kapitel(3, "Aerodynamische Auslegung",
                "Mittelschnitt- und Schnittauslegung mit radialem Gleichgewicht (params/aero.py, "
                "params.compute_meanline). Winkel von der Achse gemessen.")
    r_h, r_t = ML.r_hub_m, ML.r_tip_m
    A_ring = math.pi * (r_t ** 2 - r_h ** 2)
    k.nachweis("Hauptabmessungen und Axialgeschwindigkeit", "Wie gross ist der Ringquerschnitt am Rotor und "
               "die Axialgeschwindigkeit?") \
        .g('D_"Sp"', P.D_TIP_BLADE, "mm", "D - 2δ", 1).g('D_"N"', P.D_HUB, "mm", "gewaehlt", 0) \
        .g("Q", Qd, "m3/s", "Vorgabe", 3) \
        .such("ν = D_N/D_Sp, A_Ring, c_a1") \
        .formel('nu_"N" = D_"N"/D_"Sp" , quad A = pi/4 (D_"Sp"^2 - D_"N"^2) , quad c_"a1" = Q/A', "Bohl", "Eck") \
        .ein(f'nu_"N" = {v(P.D_HUB, 0, "mm")}/{v(P.D_TIP_BLADE, 1, "mm")} = {v(P.D_HUB / P.D_TIP_BLADE, 3)}') \
        .ein(f'A = pi/4 dot (({v(P.D_TIP_BLADE / 1000, 4, "m")})^2 - ({v(P.D_HUB / 1000, 3, "m")})^2) = {v(A_ring * 1e4, 2, "cm²")}') \
        .erg(f'c_"a1" = {v(Qd, 3, "m3/s")} / {v(A_ring, 5, "m2")} = {v(ML.ca, 2, "m/s")}') \
        .bew("Nabenverhaeltnis 0,35-0,5 fuer Axialventilatoren mit Leitrad (Eck)", 0.3 <= P.D_HUB / P.D_TIP_BLADE <= 0.55,
             "Groessere Nabe nimmt Motor und Regler auf (Ø47), kleinere entlastet den Nabenschnitt.")
    U_t = om * r_t
    phi_k = Qd / (math.pi / 4 * (P.D_TIP_BLADE / 1000) ** 2 * U_t)
    Y = dpd / rho
    psi = 2 * Y / U_t ** 2
    sig_c = phi_k ** 0.5 / psi ** 0.75
    del_c = psi ** 0.25 / phi_k ** 0.5
    k.nachweis("Kennzahlen: Lieferzahl, Druckzahl, Schnelllaufzahl", "Passt der Ventilator nach seinen "
               "Kennzahlen zur Bauart Axialventilator?") \
        .g("n", n0, "1/min", "Nenndrehzahl", 0).g('U_"Sp"', U_t, "m/s", "ω·r_Sp", 2) \
        .g("Y", Y, "J/kg", "Δp_t/ρ", 1) \
        .such("φ, ψ, σ (Schnelllaufzahl), δ (Durchmesserzahl)") \
        .formel('phi = Q/(pi/4 D_"Sp"^2 U_"Sp") , quad psi = (2 Y)/U_"Sp"^2 , quad sigma = phi^(1\\/2)/psi^(3\\/4) , quad delta = psi^(1\\/4)/phi^(1\\/2)', "Bohl") \
        .ein(f'phi = {v(Qd, 3, "m3/s")} / ({v(math.pi / 4 * (P.D_TIP_BLADE / 1000) ** 2, 5, "m2")} dot {v(U_t, 2, "m/s")}) = {v(phi_k, 3)}') \
        .ein(f'psi = (2 dot {v(Y, 1, "J/kg")})/({v(U_t, 2, "m/s")})^2 = {v(psi, 3)}') \
        .erg(f'sigma = {v(sig_c, 2)} , quad delta = {v(del_c, 2)}') \
        .bew("Cordier-Diagramm: Axialmaschinen bei σ ≳ 1", sig_c >= 1.0,
             "Hohe Schnelllaufzahl bei kleiner Druckzahl: einstufiger Axialventilator mit Leitrad.")
    rows = []
    for n_ in (4500.0, 5000.0, 5500.0, 6000.0, 6500.0):
        ml = P.compute_meanline(n_rpm=n_)
        p_w = (P.RHO_LUFT * Qd * ml.w_specific + P.kuehlstrom_leistung_w(omega=P._omega(n_))
               + P.DRUCKBUDGET["p_radseite_w"])
        mv = P.motor_spannung(n_, p_w)
        rows.append([f(n_, 0), f(om * r_t * n_ / n0, 1), f(min(s.de_haller for s in ml.stations), 3),
                     f(max(s.diffusion_rotor for s in ml.stations), 3), f(min(s.de_haller_stator for s in ml.stations), 3),
                     f(ml.stations[0].beta2_deg, 1), f(mv["duty"] * 100, 0)])
    k.tabelle("Drehzahlwahl: dieselbe Aufgabe bei anderen Drehzahlen (compute_meanline)",
              ["n [1/min]", "U_Sp [m/s]", "de Haller Rotor min", "D Rotor max", "C3/C2 Leitrad min",
               "β2 Nabe [°]", "Aussteuerung [%]"], rows,
              fuss="Unter ca. 5000 1/min wird die Diffusionszahl am Rotor zu gross (D > 0,45), der Nabendrall naehert sich U "
                   "(β2 Nabe -> 0). Darueber steigt die Aussteuerung des Motors (Spannungsreserve) und das Geraeusch. "
                   "5500 1/min: alle Grenzen eingehalten, Aussteuerung im Bereich 70-85 %.")
    s1 = ST[0]
    k.nachweis("Drallverteilung mit Starrkoerperanteil", "Welcher Drall C_u2(r) entsteht, und bleibt die "
               "Nabe entlastet (Drall kleiner als die Umfangsgeschwindigkeit)?") \
        .g("F", ML.vortex_share, "", "Starrkoerperanteil (params.VORTEX_SHARE)", 2) \
        .g('Delta p_"Ein"', ML.dp_einbauten, "Pa", "Kap. 2", 1).g('eta_"St"', P.ETA_STUFE, "", "Kap. 4", 3) \
        .g("omega", om, "1/s", "2πn/60", 1).g('r_"N"', r_h * 1000, "mm", "", 1) \
        .such("massengemittelte Arbeit w̄, Nabendrall C_uN, Nabenmarge") \
        .formel('overline(w) = (Delta p_t + Delta p_"Ein")/(rho eta_"St") , quad C_"u2"(r) = C_"uN" [F r/r_"N" + (1-F) r_"N"/r] , quad w(r) = omega r C_"u2"(r)', "Dixon") \
        .ein(f'overline(w) = ({v(dpd, 0, "Pa")} + {v(ML.dp_einbauten, 1, "Pa")})/({v(rho, 2, "kg/m3")} dot {v(P.ETA_STUFE, 3)}) = {v(ML.w_specific, 1, "J/kg")}') \
        .ein(f'"radiales Gleichgewicht + Kontinuitaet (iterativ, params/aero.py):" quad C_"uN" = {v(ML.cu_hub, 2, "m/s")}') \
        .erg(f'(U_"N" - C_"uN")/U_"N" = ({v(s1.U, 2, "m/s")} - {v(ML.cu_hub, 2, "m/s")})/{v(s1.U, 2, "m/s")} = {v(ML.hub_margin * 100, 1, "%")}') \
        .bew("Marge > 0 (β2 an der Nabe > 0)", ML.hub_margin > 0,
             f"F = {f(ML.vortex_share, 1)}: der Potentialwirbel (F = 0) belastete die Nabe so stark, dass de Haller dort "
             "nicht einzuhalten war; mit F > 0 steigt die Arbeit nach aussen, wo mehr Umfangsgeschwindigkeit zur Verfuegung steht.")
    rows = [[s.index, f(s.r_mm, 1), f(s.U, 2), f(s.ca1, 2), f(s.ca2, 2), f(s.dCu, 2), f(s.ca3, 2), f(s.w_euler, 0),
             f(s.beta1_deg, 1), f(s.beta2_deg, 1), f(s.W1, 2), f(s.W2, 2), f(s.de_haller, 3)] for s in ST]
    k.tabelle("Geschwindigkeitsdreiecke Rotor je Schnitt", ["Schnitt", "r [mm]", "U", "C_a1", "C_a2", "C_u2", "C_a3",
              "w [J/kg]", "β1 [°]", "β2 [°]", "W1", "W2", "W2/W1"], rows,
              fuss="Geschwindigkeiten in m/s. β = atan(U/C_a1) bzw. atan((U - C_u2)/C_a2), von der Achse gemessen.")
    k.nachweis("de Haller und Diffusionszahl am Rotor-Nabenschnitt", "Ist die Verzoegerung im kritischen "
               "Nabenschnitt zulaessig (keine Abloesung)?") \
        .g("U", s1.U, "m/s", "", 2).g('C_"a1"', s1.ca1, "m/s", "", 2).g('C_"a2"', s1.ca2, "m/s", "", 2) \
        .g('C_"u2"', s1.dCu, "m/s", "", 2).g("sigma", s1.solidity_rotor, "", "Solidity c/t", 3) \
        .such("W1, W2, de Haller W2/W1, Diffusionszahl D") \
        .formel('W_1 = sqrt(C_"a1"^2 + U^2) , quad W_2 = sqrt(C_"a2"^2 + (U - C_"u2")^2) , quad D = 1 - W_2/W_1 + C_"u2"/(2 sigma W_1)', "Dixon", "Lieblein") \
        .ein(f'W_1 = sqrt(({v(s1.ca1, 2)})^2 + ({v(s1.U, 2)})^2) = {v(s1.W1, 2, "m/s")} , quad W_2 = sqrt(({v(s1.ca2, 2)})^2 + ({v(s1.U - s1.dCu, 2)})^2) = {v(s1.W2, 2, "m/s")}') \
        .ein(f'D = 1 - {v(s1.de_haller, 3)} + {v(s1.dCu, 2)}/(2 dot {v(s1.solidity_rotor, 2)} dot {v(s1.W1, 2)})') \
        .erg(f'W_2/W_1 = {v(s1.de_haller, 3)} , quad D = {v(s1.diffusion_rotor, 3)}') \
        .bew(f"W2/W1 >= {f(P.DE_HALLER_ROTOR_MIN)}, D < {f(P.DIFFUSION_MAX)}",
             s1.de_haller >= P.DE_HALLER_ROTOR_MIN - 1e-4 and s1.diffusion_rotor < P.DIFFUSION_MAX,
             "Grenze eingehalten, an der Nabe ohne Marge (die druckbaren Gitter erhoehen die noetige Arbeit).")
    smid = ST[len(ST) // 2]
    k.nachweis("Reynoldszahl am Mittelschnitt", "In welchem Reynoldsbereich arbeiten die Profile?") \
        .g('W_1', smid.W1, "m/s", "Mittelschnitt", 2).g("c", smid.chord_rotor, "mm", "Sehne", 1) \
        .g("nu", nu * 1e6, "·10⁻⁶ m²/s", "", 3) \
        .such("Re") \
        .formel('"Re" = (W_1 c)/nu', "Dixon") \
        .ein(f'"Re" = ({v(smid.W1, 2, "m/s")} dot {v(smid.chord_rotor / 1000, 4, "m")})/({v(nu * 1e6, 3)} dot 10^(-6) "m"^2"/s")') \
        .erg(f'"Re" = {v(smid.re_rotor / 1e4, 1)} dot 10^4') \
        .bew("Re > 3·10⁴ (darunter steigen die Profilverluste stark)", smid.re_rotor > 3e4,
             "Niedriger Re-Bereich: η_Gitter deshalb nur 0,755 (ANNAHME, Kap. 4).")
    k.text("Profil: Kreisbogen-Skelettlinie mit NACA-4-Ziffern-Dickenverteilung (runde Nase, gutmuetig bei "
           f"Fehlanstroemung), t/c {f(P.ROTOR_T_OVER_C_HUB)} an der Nabe (Festigkeit Wurzel) bis {f(P.ROTOR_T_OVER_C_TIP)} "
           f"an der Spitze, Hinterkante {f(P.ROTOR_T_TE, 1)} mm (SLS-Mindestwand). Solidity linear {f(P.ROTOR_SIGMA_HUB)} -> "
           f"{f(P.ROTOR_SIGMA_TIP)}, Sehne c = σ·2πr/Z. Metallwinkel mit Minderumlenkung nach Carter "
           "δ = m·θ/√σ, m = 0,23 + κ2/500 (Dixon), Inzidenz 0.", titel="Profilwahl")
    k.annahme("Profilverluste: η_Gitter = 0,755 fuer Rotor + Leitrad", "Re 3-11·10⁴, gedruckte Oberflaechen (Rev. 2-4: 0,85)",
              "Kennlinie bei mehreren Drosselstellungen messen (CSV-Import im Viewer) und mit Kap. 5 vergleichen")
    rows = [[s.index, f(s.chord_rotor, 1), f(s.solidity_rotor, 3), f(s.kappa1_rotor_deg, 1), f(s.kappa2_rotor_deg, 1),
             f(s.deviation_rotor_deg, 1), f(s.stagger_rotor_deg, 1), f(s.camber_rotor_deg, 1),
             f(s.t_over_c_rotor, 3), f(s.diffusion_rotor, 3), f(s.re_rotor / 1e4, 1)] for s in ST]
    k.tabelle(f"Rotorschaufel: Sehne, Solidity, Winkel (Verwindung {f(ST[-1].stagger_rotor_deg - ST[0].stagger_rotor_deg, 1)}°)",
              ["Schnitt", "c [mm]", "σ", "κ1 [°]", "κ2 [°]", "δ [°]", "ξ [°]", "θ [°]", "t/c", "D", "Re/10⁴"], rows)
    rows = [[s.index, f(s.chord_stator, 1), f(s.solidity_stator, 3), f(s.kappa1_stator_deg, 1), f(s.kappa2_stator_deg, 1),
             f(s.stagger_stator_deg, 1), f(s.camber_stator_deg, 1), f(math.hypot(s.ca2, s.dCu), 2),
             f(s.de_haller_stator, 3), f(s.diffusion_stator, 3), f(s.re_stator / 1e4, 1)] for s in ST]
    k.tabelle(f"Leitrad (Z = {P.Z_STATOR}, Drall vollstaendig heraus, α3 = 0)",
              ["Schnitt", "c [mm]", "σ", "κ1 = α2 [°]", "κ2 [°]", "ξ [°]", "θ [°]", "C2 [m/s]", "C3/C2", "D", "Re/10⁴"], rows)
    c2 = math.hypot(s1.ca2, s1.dCu)
    k.nachweis("Leitrad-Nabenschnitt", "Ist die Verzoegerung im Leitrad an der Nabe zulaessig?") \
        .g('C_"a2"', s1.ca2, "m/s", "", 2).g('C_"u2"', s1.dCu, "m/s", "", 2).g('C_"a3"', s1.ca3, "m/s", "radiales Gleichgewicht", 2) \
        .g("sigma", s1.solidity_stator, "", "", 3) \
        .such("C3/C2, D") \
        .formel('C_2 = sqrt(C_"a2"^2 + C_"u2"^2) , quad D = 1 - C_3/C_2 + C_"u2"/(2 sigma C_2)', "Lieblein") \
        .ein(f'C_2 = {v(c2, 2, "m/s")} , quad C_3/C_2 = {v(s1.ca3, 2)}/{v(c2, 2)} = {v(s1.de_haller_stator, 3)}') \
        .erg(f'D = {v(s1.diffusion_stator, 3)}') \
        .bew(f"D < {f(P.DIFFUSION_MAX)} (massgebend), C3/C2 >= {f(P.DE_HALLER_STATOR_MIN)}",
             s1.diffusion_stator < P.DIFFUSION_MAX and s1.de_haller_stator >= P.DE_HALLER_STATOR_MIN,
             "C3/C2 liegt unter der Rotor-Faustregel 0,72; die Diffusionszahl (Verzoegerung und Umlenkung) ist eingehalten.")
    # Revisionsvergleich
    revs = {}
    for rn, c in sorted(P.REV_COMMITS.items()):
        try:
            revs[rn] = rev_values(c)
        except Exception:
            revs[rn] = None
    revs[P.REVISION] = rev_values(None)
    keys = [("Drehzahl [1/min]", "n", 0), ("Nabe Ø [mm]", "d_hub", 0), ("Starrkoerperanteil F", "F", 2),
            ("η fuer den Druck", "eta", 3), ("w̄ [J/kg]", "w", 0), ("Einbauverluste [Pa]", "dp_ein", 1),
            ("Solidity Rotor Nabe", "sig_rh", 2), ("Solidity Leitrad Nabe", "sig_sh", 2),
            ("de Haller Rotor min", "dh_r", 3), ("D Rotor max", "D_r", 3), ("C3/C2 Leitrad min", "dh_s", 3),
            ("D Leitrad max", "D_s", 3), ("Verwindung [°]", "twist", 1), ("Wellenleistung [W]", "p_welle", 1),
            ("Containment-Blech [mm]", "t_blech", 2)]
    rv = [r for r in sorted(revs) if revs[r]]
    k.tabelle("Vergleich der Revisionen (Parameterdatei der jeweiligen Revision aus git, gleiche Rechenfunktionen)",
              ["Groesse"] + [f"Rev. {r}" for r in rv],
              [[lbl] + [f(revs[r].get(key), nd) if revs[r].get(key) is not None else "-" for r in rv] for lbl, key, nd in keys],
              fuss="Rev. 1: erste Auslegung (Etappe 5, η_hydraulisch). Rev. 2-4 aerodynamisch gleich (Rev. 3/4 aenderten "
                   "Motor, Leichtbau, Entkopplung, Gestell). Rev. 2-4: Potentialwirbel, η_aero = 0,85 - Spalt fuer den Druck, Einbauverluste nicht bilanziert. "
                   "Rev. 5: η_Stufe 0,721 mit gerechneten Einbauverlusten.")

    # ======================================================================
    k = Kapitel(4, "Wirkungsgradkette, Leistung, Strom, Spannungsgrenze")
    k.tabelle("Definitionen (params/parameters.py, eindeutig)", ["Symbol", "Bedeutung", "Wert", "Herkunft"], [
        ["η_Gitter", "Profil- und Sekundaerverluste Rotor + Leitrad", f(P.ETA_GITTER, 3), "ANNAHME"],
        ["Δη_Spalt", "Spaltverlust 2δ/h", f(P.ETA_SPALT_ABSCHLAG, 3), "Lakshminarayana"],
        ["η_Stufe", "η_Gitter − Δη_Spalt; Δp_t,Stufe = ρ·η_Stufe·w̄", f(P.ETA_STUFE, 3), "wirkt auf den Druck"],
        ["η_Vent", "Q·Δp_t,Vent / P_Welle", f(PB["eta_vent"], 3), "Welle -> Luft"],
        ["η_Motor · η_Regler", "DC -> Welle", f"{f(P.ETA_MOTOR, 2)} · {f(P.ETA_REGLER, 2)} = {f(P.ETA_ANTRIEB, 3)}", "ANNAHME"],
        ["η_DC", "η_Vent·η_Antrieb (DC -> Luft)", f(PB["eta_dc"], 3), ""],
        ["η_Netzteil", "LRS-350-24 bei 230 V", f(P.ETA_NETZTEIL, 2), "Datenblatt"],
        ["η_AC", "η_DC·η_Netzteil (Netz -> Luft)", f(PB["eta_ac"], 3), ""],
    ])
    k.annahme("η_Motor 0,85, η_Regler 0,95", "Aussenlaeufer bei ca. 20-40 % Last; keine Herstellerangabe",
              "Elektrische Leistung (INA226, Stufe 2) und Drehzahl messen, Wirkungsgrad nachrechnen")
    hh = (P.D_TIP_BLADE - P.D_HUB) / 2
    k.nachweis("Spaltverlust und Stufenwirkungsgrad", "Wie viel Wirkungsgrad kostet das Spitzenspiel?") \
        .g("delta", P.TIP_CLEARANCE, "mm", "Vorgabe", 2).g("h", hh, "mm", "Schaufelhoehe", 2) \
        .g('eta_"Gitter"', P.ETA_GITTER, "", "", 3, annahme=None) \
        .such("Δη_Spalt, η_Stufe") \
        .formel('Delta eta_"Sp" = 2 delta/h , quad eta_"St" = eta_"Gitter" - Delta eta_"Sp"', "Lakshminarayana") \
        .ein(f'Delta eta_"Sp" = 2 dot {v(P.TIP_CLEARANCE, 2, "mm")}/{v(hh, 2, "mm")} = {v(P.ETA_SPALT_ABSCHLAG, 3)}') \
        .erg(f'eta_"St" = {v(P.ETA_GITTER, 3)} - {v(P.ETA_SPALT_ABSCHLAG, 3)} = {v(P.ETA_STUFE, 3)}') \
        .bew("-", None, "")
    k.nachweis("Druck und Wellenleistung im Auslegungspunkt", "Liefert die Stufe den geforderten Druck, und "
               "welche Wellenleistung braucht sie?") \
        .g("overline(w)", ML.w_specific, "J/kg", "Kap. 3", 1).g('P_"Kuehl"', PB["p_kuehl_w"], "W", "Kap. 8", 2) \
        .g('P_"Rad"', B["p_radseite_w"], "W", "Radseitenreibung", 1, annahme=("Radseitenreibung 0,5 W", "Abschaetzung Scheibenreibung")) \
        .such("Δp_t,Stufe, Δp_t,Vent, P_Welle, η_Vent") \
        .formel('Delta p_"St" = rho eta_"St" overline(w) , quad Delta p_"Vent" = Delta p_"St" - Delta p_"Ein" , quad P_"W" = rho Q overline(w) + P_"Kuehl" + P_"Rad"', "Dixon") \
        .ein(f'Delta p_"St" = {v(rho, 2)} dot {v(P.ETA_STUFE, 3)} dot {v(ML.w_specific, 1)} = {v(PB["dp_stufe"], 1, "Pa")}') \
        .ein(f'Delta p_"Vent" = {v(PB["dp_stufe"], 1)} - {v(PB["dp_einbauten"], 1)} = {v(PB["dp_vent"], 1, "Pa")}') \
        .ein(f'P_"W" = {v(PB["p_euler_w"], 1, "W")} + {v(PB["p_kuehl_w"], 2, "W")} + {v(B["p_radseite_w"], 1, "W")}') \
        .erg(f'P_"W" = {v(PB["p_shaft_w"], 1, "W")} , quad eta_"Vent" = (Q Delta p_"Vent")/P_"W" = {v(PB["eta_vent"], 3)}') \
        .bew(f"Δp_t,Vent = {f(dpd, 0)} Pa", abs(PB["dp_vent"] - dpd) < 0.5, "")
    MO = P.MOTOR
    mn = P.motor_spannung(n0, PB["p_shaft_w"])
    mx = P.motor_spannung(n0, PB["p_shaft_w"], r_motor=MO["widerstand_max_ohm"])
    r_ges = MO["widerstand_ohm"] + MO["r_regler_ohm"] + MO["r_leitung_ohm"]
    k.nachweis("Elektrische Leistung, Strom und Klemmenspannung", "Welche Leistung, welchen Strom und welche "
               "Spannung braucht der Motor bei Nenndrehzahl?") \
        .g('P_"W"', PB["p_shaft_w"], "W", "Nachweis 4.2", 1).g('K_"V"', MO["kv"], "1/(min V)", "Haendler", 0) \
        .g('I_0', MO["leerlaufstrom_a"], "A", "Leerlaufstrom", 1, annahme=("Leerlaufstrom 1,0 A", "typisch fuer 4108-Aussenlaeufer", "Leerlaufstrom ohne Laufrad messen")) \
        .g('R', r_ges, "Ω", "Motor 0,05 + Regler 0,010 + Leitung 0,012", 3,
           annahme=("Innenwiderstand Motor 0,05 Ω (obere Grenze 0,15 Ω)", "nicht angegeben", "Wicklungswiderstand messen (README Motor vermessen)")) \
        .such("P_DC, M, I, U, Aussteuerung") \
        .formel('P_"DC" = P_"W"/(eta_"M" eta_"R") , quad K_t = 60/(2 pi K_V) , quad I = M/K_t + I_0 , quad U = n/K_V + I R', "DPower", "Dixon") \
        .ein(f'P_"DC" = {v(PB["p_shaft_w"], 1, "W")}/{v(P.ETA_ANTRIEB, 3)} = {v(PB["p_dc_w"], 1, "W")} , quad M = {v(mn["torque"], 3, "N m")}') \
        .ein(f'I = {v(mn["torque"], 3)}/{v(mn["kt"], 4)} + {v(MO["leerlaufstrom_a"], 1)} = {v(mn["i"], 2, "A")}') \
        .ein(f'U = {v(n0, 0)}/{v(MO["kv"], 0)} + {v(mn["i"], 2)} dot {v(r_ges, 3)} = {v(mn["u"], 2, "V")}') \
        .erg(f'"Aussteuerung" = U/"24 V" = {v(mn["duty"] * 100, 1, "%")} quad (R_"max": {v(mx["duty"] * 100, 1, "%")})') \
        .bew(f"Aussteuerung <= {f(MO['aussteuerung_max'] * 100, 0)} %; I <= {f(MO['dauerstrom_a'], 0)} A", mx["ok"] and mn["i"] <= MO["dauerstrom_a"],
             f"Gasgrenze im Normalbetrieb {f(P.CONTROL['gas_max_normal'] * 100, 1)} %.")
    po = P.POWER_OVERSPEED
    mo1 = P.motor_spannung(po["n"], po["p_shaft_w"])
    mo2 = P.motor_spannung(po["n"], po["p_shaft_w"], r_motor=MO["widerstand_max_ohm"])
    k.nachweis("Spannungsgrenze bei 24 V unter Last", "Erreicht der Motor bei 24 V unter Last die 1,2-fache "
               "Drehzahl?") \
        .g("n", po["n"], "1/min", "1,2·n", 0).g('P_"W"', po["p_shaft_w"], "W", "P ~ n³", 1) \
        .g('a_"max"', MO["aussteuerung_max"], "", "groesste Aussteuerung", 2, annahme=("Reglerausssteuerung max. 97 %", "Totzeit der Endstufe")) \
        .such("U, Aussteuerung, n_max") \
        .formel('n_"max" = K_V (a_"max" U_"N" - I R)', "DPower") \
        .ein(f'I = {v(mo1["i"], 2, "A")} , quad U = {v(mo1["u"], 2, "V")} quad (R_"max": {v(mo2["u"], 2, "V")})') \
        .ein(f'n_"max" = {v(MO["kv"], 0)} dot ({v(MO["aussteuerung_max"], 2)} dot "24 V" - {v(mo2["i"], 2)} dot {v(MO["widerstand_max_ohm"] + MO["r_regler_ohm"] + MO["r_leitung_ohm"], 3)})') \
        .erg(f'"Aussteuerung" = {v(mo1["duty"] * 100, 0, "%")} \\/ {v(mo2["duty"] * 100, 0, "%")} , quad n_"max"(R_"max") = {v(mo2["n_max"], 0, "1/min")}') \
        .bew("Aussteuerung <= 97 % auch bei R_max", mo1["ok"] and mo2["ok"], "")
    rows = []
    for eta in (0.80, P.ETA_STUFE, 0.67, P.ETA_STUFE_PESSIMISTISCH):
        nr = P.n_required(eta_stufe=eta)
        pb = P.power_balance(nr, eta_stufe=eta)
        d = [P.motor_spannung(nr, pb["p_shaft_w"], r_motor=r)["duty"] for r in (MO["widerstand_ohm"], MO["widerstand_max_ohm"])]
        rows.append([f(eta, 3), f(rho * eta * ML.w_specific - ML.dp_einbauten, 0), f(nr, 0), f(pb["p_dc_w"], 0),
                     f"{f(d[0] * 100, 0)} / {f(d[1] * 100, 0)}"])
    k.tabelle("Empfindlichkeit fuer den Stufenwirkungsgrad", ["η_Stufe", "Δp_Vent bei 5500 [Pa]", "n fuer 250 Pa",
              "P_DC [W]", "Aussteuerung R 0,05/0,15 [%]"], rows)

    # ======================================================================
    k = Kapitel(5, "Kennlinie und Betriebspunkt",
                "Schnittmodell der Auslegung bei anderen Lieferzahlen φ = Q/Q_Auslegung (scripts/export_simulation.py): "
                "Abstroemwinkel β2 je Schnitt fest, C_a ~ φ, Arbeit U·ΔC_u massengemittelt, Wirkungsgradabschlag bei "
                "Fehlanstroemung. Keine CFD.")
    k.annahme(f"Kennlinie: Abschlag {f(SIM.INCIDENCE_LOSS, 4)}·i² auf η_Stufe (i in Grad)", "ohne Abloesungsmodell; nur Tendenz",
              "Kennlinie bei mehreren Drosselstellungen messen (CSV-Import im Viewer) und mit Kap. 5 vergleichen")
    valid = [c["phi"] for c in curve if c["valid"]]
    rows = [[f(c["phi"], 2), f(c["q"], 3), f(c["dp"], 0), f(c["eta_stufe"], 3), f(c["inc"], 1), f(c["dh_min"], 3),
             f(c["D_max"], 3), "ja" if c["valid"] else "nein"] for c in curve[::4]]
    k.tabelle(f"Ventilatorkennlinie bei {f(n0, 0)} 1/min (jede 4. Stuetzstelle)",
              ["φ", "Q [m³/s]", "Δp_t,Vent [Pa]", "η_Stufe", "i [°]", "de Haller min", "D max", "gueltig"], rows)
    k.d["bloecke"].append(dict(typ="diagramm"))
    k.nachweis("Gueltigkeitsbereich der Kennlinie", "In welchem Bereich ist das Schnittmodell aussagekraeftig?") \
        .g('"dH"_"min"', SIM.DE_HALLER_MIN, "", "Abloesegrenze Kennfeld", 2).g('D_"max"', SIM.DIFFUSION_MAX, "", "", 2) \
        .g("i", f"{f(SIM.INC_MIN, 0)} … +{f(SIM.INC_MAX, 0)}", "°", "Fehlanstroemung") \
        .such("φ-Bereich, in dem alle Schnitte die Grenzen einhalten") \
        .formel('W_2/W_1 >= "dH"_"min" , quad D <= D_"max" , quad i_"min" <= i <= i_"max" quad "an allen Schnitten"', "Dixon", "Lieblein") \
        .ein('"Auswertung je Stuetzstelle (Tabelle)"') \
        .erg(f'phi = {v(min(valid), 2)} … {v(max(valid), 2)}') \
        .bew("Auslegungspunkt φ = 1 im Bereich", min(valid) <= 1.0 <= max(valid), "")
    phik = SIM.operating_phi(curve, "kanal")
    phif = SIM.operating_phi(curve, "frei")
    fpf = SIM.fan_point(phif)
    k.nachweis("Betriebspunkte (Vorgabe-Kennlinie Kanal / ohne Kanal)", "Wo schneiden sich Ventilator- und "
               "Anlagenkennlinie?") \
        .g('Delta p_"Kanal"', dpd, "Pa", "Vorgabe·(Q/Q_0)²", 0) \
        .g('Delta p_"frei"', SIM.system_dp(Qd, "frei"), "Pa", "Einlaufschutz + Austritt bei Q_0", 1) \
        .such("φ_B, Q_B, Δp_B") \
        .formel('Delta p_"Vent"(phi) = Delta p_"A"(phi Q_0)', "Bohl") \
        .ein('"Nullstelle der Differenz, lineare Interpolation zwischen Stuetzstellen"') \
        .erg(f'"Kanal:" phi = {v(phik, 3)} quad "ohne Kanal:" phi = {v(phif, 3)} , Q = {v(fpf["q"], 3, "m3/s")} , Delta p = {v(fpf["dp"], 0, "Pa")}') \
        .bew("beide im Gueltigkeitsbereich", min(valid) <= phif <= max(valid) and min(valid) <= phik <= max(valid), "")
    nn = 4400.0
    k.nachweis("Affinitaetsgesetze (andere Drehzahl)", "Wie aendern sich Volumenstrom, Druck und Leistung "
               "mit der Drehzahl am selben Anlagenpunkt?") \
        .g("n_1", n0, "1/min", "", 0).g("n_2", nn, "1/min", "Beispiel", 0) \
        .such("Q_2, Δp_2, P_2") \
        .formel('Q_2/Q_1 = n_2/n_1 , quad (Delta p_2)/(Delta p_1) = (n_2/n_1)^2 , quad P_2/P_1 = (n_2/n_1)^3', "Bohl") \
        .ein(f'n_2/n_1 = {v(nn / n0, 2)}') \
        .erg(f'Q_2 = {v(Qd * nn / n0, 3, "m3/s")} , quad Delta p_2 = {v(dpd * (nn / n0) ** 2, 0, "Pa")} , quad P_"W,2" = {v(PB["p_shaft_w"] * (nn / n0) ** 3, 1, "W")}') \
        .bew("-", None, "Gilt fuer gleiche Reynolds-Bereiche; die Kuehlstromleistung skaliert ebenso.")

    # ======================================================================
    k = Kapitel(6, "Festigkeit des Laufrads",
                "Handrechnung (keine FEM) mit Masse und Schwerpunktradius der Schaufel aus dem CAD-Modell "
                "(scripts/festigkeit.py). Rev. 11: Laufrad einteilig (Nabe + Schaufeln ein SLS-Teil, Kap. 18); "
                "die Schwalbenschwanz-Nachweise entfallen, massgebend ist der Schaufelquerschnitt ueber der Wurzelkehle. Gefordert: Sicherheit >= 4 bei 1,2-facher Nenndrehzahl gegen R_m bzw. "
                "R_m/√3 (Schub, Gestaltaenderungshypothese).")
    mat = P.MATERIALS["PA12"]
    k.tabelle("Werkstoffkennwerte", ["Werkstoff", "Dichte [kg/m³]", "R_m [MPa]", "E [MPa]", "Quelle"], [
        ["SLS-PA12 (Laufrad, Rotoradapter)", f(mat["density_kg_m3"], 0), f(mat["rm_mpa"], 0), f(mat["e_mpa"], 0), Q("PA2200")],
        ["PETG (FDM)", f(P.MATERIALS["PETG"]["density_kg_m3"], 0), "-", f(P.MATERIALS["PETG"]["e_mpa"], 0) + " (ANNAHME)", Q("PETG")],
        ["TPU for AMS 68D", f(P.MATERIALS["TPU68D"]["density_kg_m3"], 0), "Z 11,2", f"E_Z {f(P.COUPLING['tpu68_e_z'], 0)} / E_XY {f(P.COUPLING['tpu68_e_xy'], 0)}", Q("TPU68D")],
        ["Stahlblech verzinkt (Containment)", f(P.MATERIALS["STAHLBLECH_VERZINKT"]["density_kg_m3"], 0), f(P.CONTAINMENT["rm_mpa"], 0), "-", "ANNAHME DX51D+Z"],
    ])
    k.annahme("SLS-PA12 in allen Richtungen mit R_m 48 MPa", "Datenblattwert XY; Z-Richtung etwas geringer -> durch SF 4 abgedeckt",
              "Probelauf bei 1,2 n hinter zusaetzlicher Abdeckung (Inbetriebnahme)")
    om12 = fe["omega"]
    k.nachweis("Fliehkraft einer Schaufel bei 1,2 n", "Welche Fliehkraft zieht an der Schaufelwurzel?") \
        .g('m_"S"', fe["m_blade_g"], "g", "CAD-Volumen x Dichte", 2).g('r_"S"', fe["r_cg_mm"], "mm", "Schwerpunktradius (CAD)", 1) \
        .g("omega", om12, "1/s", "2π·1,2·n/60", 1) \
        .such("F_S") \
        .formel('F_"S" = m_"S" omega^2 r_"S"', "Gross") \
        .ein(f'F_"S" = {v(fe["m_blade_g"] / 1000, 5, "kg")} dot ({v(om12, 1, "s-1")})^2 dot {v(fe["r_cg_mm"] / 1000, 4, "m")}') \
        .erg(f'F_"S" = {v(fe["F_blade"], 1, "N")} quad ("bei n:" {v(fe["F_blade"] / 1.44, 1, "N")})') \
        .bew("-", None, f"Das {f(fe['F_blade'] / (fe['m_blade_g'] / 1000 * 9.81), 0)}-fache des Schaufelgewichts.")
    BR = P.BLADE_ROOT
    rw = fe["rows"][0]
    LRK = _load("_laufrad_rechnung")
    LRR = LRK.rechnung()
    cwl = LRR["cw"]
    s1_ = LRK.section_props(LRK.R_HUB + P.LAUFRAD["fillet_r"])
    al_ = LRR["aero"]
    k.nachweis("Schaufel ueber der Wurzelkehle auf Zug und Biegung", "Haelt der kleinste Schaufelquerschnitt "
               "(oberer Rand der Kehle r 2 mm) Fliehkraft, Gaskraft und Stapelfehler?") \
        .g('F', LRR["fest"]["n12"]["F1"], "N", "Fliehkraft des Blatts ueber der Kehle, 1,2 n", 1) \
        .g("A", cwl["A_r1"], "mm²", "Querschnitt CAD", 1).g('W_"min"', s1_["w_min"], "mm³", "Profil, schwache Achse", 1) \
        .g('F_"Gas"', al_["f"], "N", "Umfangs- + Axialkraft je Schaufel bei n, ~ n²", 2) \
        .g("e", P.LAUFRAD["e_lean"], "mm", "", 1, annahme=("Schwerpunktversatz der Schaufel quer 0,2 mm", "Stapelung, SLS-Verzug")) \
        .g('K_t', P.LAUFRAD["kt_kehle"], "", "", 1, annahme=("Kerbfaktor Wurzelkehle 1,3", "Kehlenradius/Profildicke ca. 0,7, Absatz unter Biegung")) \
        .such("σ, Sicherheit S") \
        .formel('sigma = K_t (F/A + (F_"Gas" h + F e)/W_"min") , quad S = R_m/sigma', "Gross") \
        .ein(f'sigma = {v(P.LAUFRAD["kt_kehle"], 1)} dot ({v(LRR["fest"]["n12"]["F1"], 1, "N")}/{v(cwl["A_r1"], 1, "mm²")} + ...)') \
        .erg(f'sigma = {v(rw["sigma_mpa"], 2, "MPa")} , quad S = {v(rw["sf"], 1)}') \
        .bew(f">= {f(FE.SF_MIN, 0)}", rw["sf"] >= FE.SF_MIN, "Gasgrenze und Durchgehen des Reglers: Kap. 18.")
    gov = min(fe["rows"], key=lambda r: r["sf"])
    r_zul = gov["sf"] * gov["sigma_mpa"]
    k.nachweis(f"Massgebende Stelle: {gov['name']}", "Welche Stelle des Laufrads hat die kleinste Sicherheit, und "
               "reicht sie bei 1,2-facher Drehzahl?") \
        .g("sigma", gov["sigma_mpa"], "MPa", f"1,2 n; {gov['detail']}", 2) \
        .g('R_"zul"', r_zul, "MPa", "R_m bzw. R_m/√3 (Schub), mit Kerbfaktor", 1) \
        .such("S bei 1,2 n und bei n") \
        .formel('S = R_"zul"/sigma , quad S(n) = S(1","2 n) dot 1","2^2', "Gross") \
        .ein(f'S = {v(r_zul, 1, "MPa")}/{v(gov["sigma_mpa"], 2, "MPa")}') \
        .erg(f'S(1","2 n) = {v(gov["sf"], 1)} , quad S(n) = {v(gov["sf"] * 1.44, 1)}') \
        .bew(f">= {f(FE.SF_MIN, 0)} bei 1,2 n", gov["sf"] >= FE.SF_MIN, "Alle uebrigen Stellen in der Tabelle haben mehr Reserve.")
    rows = [[r["name"], f(r["sigma_mpa"] / 1.44, 2), f(r["sigma_mpa"], 2), f(r["sf"] * 1.44, 1), f(r["sf"], 1), r["detail"]]
            for r in fe["rows"]]
    k.tabelle("Alle Nachweisstellen (Spannungen ~ n²)", ["Stelle", "σ bei n [MPa]", "σ bei 1,2 n [MPa]", "S bei n",
              "S bei 1,2 n", "Ansatz"], rows,
              fuss=f"Formeln: Zug σ = F/A; Abscheren τ = F/A gegen R_m/√3; Nabenring unter radialen Einzellasten "
                   f"(Ringzug T = Z·F/2π, Biegemoment M = F·R/2·(1/sin(π/Z) − Z/π)) {Q('Roark')}; rotierende Scheibe "
                   f"σ = (3+ν)/8·ρω²r² {Q('Roark')}; Kerbfaktor 3 an den Kuehlluft-Austritten. Kleinste Sicherheit "
                   f"{f(fe['sf_min'], 1)} >= {f(FE.SF_MIN, 0)}.")

    RA = P.ROTOR_ADAPTER
    kt_ = 60.0 / (2 * math.pi * P.MOTOR["kv"])
    m_pk = kt_ * RA["i_peak_a"]
    fv = RA["bell_torque_nm"] / (RA["bell_k_nut"] * 0.003)
    m_r = P.MOTOR["bell_mount_count"] * fv * RA["bell_mu"] * P.MOTOR["bell_mount_pcd"] / 2000.0
    a_th = math.pi * 3.0 * RA["bell_screw_engage"] * 0.6
    f_strip = RA["bell_tau_alu"] * a_th
    k.nachweis("Glockenverschraubung 4 x M3 auf Lochkreis 12 (Rev. 8, Schrauben Rev. 10)", "Uebertraegt die Verschraubung des "
               "Rotoradapters mit der Glockenstirn das groesste Motormoment, und haelt das kurze Gewinde in der Glocke?") \
        .g("K_V", P.MOTOR["kv"], "1/(min V)", "Motor", 0).g('I_"max"', RA["i_peak_a"], "A", "Dauer-/Grenzstrom", 0) \
        .g('M_"A"', RA["bell_torque_nm"], "N m", "Anzugsmoment", 1, annahme=("Anzugsmoment 0,4 N·m, Loctite 243", "Gewindetiefe der Glocke gemessen 8 mm, Einschraubtiefe 7 mm")) \
        .g("mu", RA["bell_mu"], "", "PA12/Alu", 2, annahme=("Reibwert 0,2 PA12 auf Alu", "")) \
        .g("l_e", RA["bell_screw_engage"], "mm", "Einschraubtiefe", 1) \
        .g('tau_"Al"', RA["bell_tau_alu"], "MPa", "Glocke", 0, annahme=("Scherfestigkeit Glocke 100 MPa", "Alu, unterer Wert")) \
        .such("Spitzenmoment, Reibmoment, Ausreisskraft je Gewinde") \
        .formel('M_"max" = 60/(2 pi K_V) I_"max" , quad F_V = M_"A"/(0","2 d) , quad M_"R" = 4 F_V mu r , quad F_"aus" = tau_"Al" pi d l_e dot 0","6', "Gross") \
        .ein(f'M_"max" = {v(kt_, 4, "N m/A")} dot {v(RA["i_peak_a"], 0, "A")} = {v(m_pk, 2, "N m")} , quad F_V = {v(RA["bell_torque_nm"], 1, "N m")}/(0","2 dot {v(0.003, 3, "m")}) = {v(fv, 0, "N")}') \
        .ein(f'M_"R" = 4 dot {v(fv, 0, "N")} dot {v(RA["bell_mu"], 1)} dot {v(P.MOTOR["bell_mount_pcd"] / 2000, 3, "m")} = {v(m_r, 2, "N m")} , quad F_"aus" = {v(f_strip, 0, "N")}') \
        .erg(f'M_"R"/M_"max" = {v(m_r / m_pk, 1)} , quad F_"aus"/F_V = {v(f_strip / fv, 1)}') \
        .bew(">= 2", m_r / m_pk >= 2.0 and f_strip / fv >= 2.0,
             "Zusaetzlich zentriert und traegt die Welle Ø4 in der Sackbohrung. Anzugsmoment nicht ueberschreiten: "
             f"Rev. 10: {f(RA['bell_screw_engage'], 1)} mm eingeschraubt (ISO 4762 M3 x {f(RA['bell_screw_len'], 0)}), "
             f"Gewindetiefe gemessen {f(P.MOTOR['bell_screw_max_depth'], 0)} mm, Schraubenspitze >= 1 mm vor dem Grund (Wicklung).")

    # ======================================================================
    k = Kapitel(7, "Containment (Bruchstueck-Energie, Stahlblech 1,0 mm, 2 Halbschalen)",
                "Grobe Energieabschaetzung, kein Nachweis nach einer Containment-Norm. Rev. 8: Das Blech ist eine "
                "Handkonstruktion (konstruktion-hand/Containmentblech.stp): 2 Halbschalen innen Ø158, Laschen 20 mm "
                "mit je 3 x Ø3,5, verschraubt mit 6 x M3 x 8 ISO 4762 und Mutter, Spalt 3 mm, Laschen seitlich.")
    CT = P.CONTAINMENT
    m_b = fe["m_blade_g"] / 1000
    r_b = fe["r_cg_mm"] / 1000
    v_b = om12 * r_b
    E_b = 0.5 * m_b * v_b ** 2
    m_seg = cwl["m_seg"]
    r_seg = cwl["r_seg"] / 1000
    v_seg = om12 * r_seg
    E_seg = 0.5 * m_seg * v_seg ** 2
    k.nachweis("Energie einer abgerissenen Schaufel", "Welche Bewegungsenergie hat eine bei 1,2 n abreissende "
               "Schaufel?") \
        .g('m_"S"', fe["m_blade_g"], "g", "CAD", 2).g('r_"S"', fe["r_cg_mm"], "mm", "CAD", 1).g("omega", om12, "1/s", "1,2 n", 1) \
        .such("v, E") \
        .formel('v = omega r_"S" , quad E = 1/2 m_"S" v^2', "Gross") \
        .ein(f'v = {v(om12, 1, "s-1")} dot {v(r_b, 4, "m")} = {v(v_b, 1, "m/s")}') \
        .erg(f'E_"S" = 1/2 dot {v(m_b, 5, "kg")} dot ({v(v_b, 1, "m/s")})^2 = {v(E_b, 2, "J")}') \
        .bew("-", None, "Translationsenergie des Schwerpunkts; Rotation des Bruchstuecks vernachlaessigt.")
    k.nachweis("Energie einer Schaufel mit ausgerissener Nabenhaut (Rev. 11)", "Welche Energie hat das groesste "
               "plausible Bruchstueck des einteiligen Laufrads?") \
        .g('m', m_seg * 1000, "g", "Schaufel + Haut ueber der Tasche (1/Z, CAD)", 2).g("r", r_seg * 1000, "mm", "Schwerpunkt CAD", 1) \
        .such("E_Seg") \
        .formel('E = 1/2 m (omega r)^2', "Gross") \
        .ein(f'E = 1/2 dot {v(m_seg, 5, "kg")} dot ({v(om12, 1)} dot {v(r_seg, 4, "m")})^2') \
        .erg(f'E_"Seg" = {v(E_seg, 2, "J")} quad ("Durchgehen:" {v(LRR["cont"]["E"]["durch"]["E_seg"], 2, "J")})') \
        .bew("-", None, f"Ein groesseres Stueck (Drittel des Laufrads, {f(LRR['cont']['E']['n12']['E_3'], 1)} J) setzt "
                        f"Bersten der Nabe voraus; das liegt bei ca. {f(LRR['berst']['nabe'], 0)} 1/min, das "
                        f"{f(LRR['berst']['nabe'] / LRR['nn']['durch'], 1)}-fache der Durchgehdrehzahl (Kap. 18).")
    E_max = max(E_b, E_seg)
    d_i = CT["impact_d"]
    t = CT["sheet_thickness"]
    F_s = CT["tau_mpa"] * math.pi * d_i * t
    E_bl = F_s * 2 * t / 1000
    k.nachweis("Arbeitsvermoegen des Stahlblechs", "Haelt das 1,0-mm-Blech das energiereichste Bruchstueck auf?") \
        .g("t", t, "mm", "params.CONTAINMENT", 2).g("tau", CT["tau_mpa"], "MPa", "Scherfestigkeit", 0,
                                                    annahme=("Blech DX51D+Z-aehnlich, R_m 300, τ 180 MPa", "verzinktes Stahlband, typische Werte")) \
        .g("d", d_i, "mm", "Kontaktdurchmesser", 0, annahme=("Kontaktdurchmesser 10 mm", "Schaufel/Nabenhaut trifft mit Kante")) \
        .g('E_"max"', E_max, "J", "Nachweise 7.1/7.2", 2) \
        .such("Scherkraft F, aufnehmbare Arbeit E_Blech, Faktor") \
        .formel('F = tau pi d t , quad E_"Blech" approx F dot 2 t', "Gross") \
        .ein(f'F = {v(CT["tau_mpa"], 0, "N/mm²")} dot pi dot {v(d_i, 0, "mm")} dot {v(t, 2, "mm")} = {v(F_s, 0, "N")}') \
        .ein(f'E_"Blech" = {v(F_s, 0, "N")} dot 2 dot {v(t / 1000, 4, "m")} = {v(E_bl, 1, "J")}') \
        .erg(f'E_"Blech"/E_"max" = {v(E_bl / E_max, 1)}') \
        .bew(f">= {f(CT['sf_min'], 0)}", E_bl / E_max >= CT["sf_min"],
             "Membran-/Beuldehnung (guenstig) und Aufreissen am Ueberlapp (unguenstig) nicht erfasst. Betrieb nur mit Blech, "
             "Probelauf 1,2 n hinter zusaetzlicher Abdeckung.")
    from scripts import _containment_hand as CHM
    CH = P.CONTAINMENT_HAND
    fg = CHM.fuge(E_max)
    fl = CHM.fuge(E_max, re_mpa=CH["re_min_mpa"])
    k.nachweis("Teilfuge: Umfangskraft, Laschenbiegung, Schrauben", "Haelt die verschraubte Teilfuge die Kraft, "
               "mit der ein Bruchstueck das Blech hoechstens belastet, und was passiert, wenn die Laschen nachgeben?") \
        .g('F_"s"', fg["f_s"], "N", "Nachweis 7.3 (Durchstanzkraft)", 0) \
        .g("b", CH["width"], "mm", "Laschenlaenge = Blechbreite (STEP)", 0) \
        .g("e", fg["e"], "mm", "Blechmitte r 79,5 -> Schraubenachse r 88,96 (STEP)", 2) \
        .g('R_"e"', fg["re"], "MPa", "Streckgrenze", 0, annahme=("Blech S235JR, R_e 235 MPa (DX51D+Z: 140 MPa unterer Wert)", "Werkstoff der Handkonstruktion: S235JR oder verzinkt")) \
        .g('k_V, k_U', fg["k_v"], "", "Verfestigung / ungleiche Verteilung 1,5", 1, annahme=("Verfestigung 1,2; ungleiche Aufteilung auf die 3 Schrauben 1,5", "grobe Faktoren")) \
        .g('F_"0,2"', fg["f_y"], "N", "M3 8.8: 640 MPa · 5,03 mm²", 0) \
        .such("Fugenkraft T, Fliessgrenze der Laschen T_p, Schraubenkraft F_Schr, Sicherheit") \
        .formel('T = F_"s"/2 , quad M_"p" = R_"e" b t^2/4 , quad T_"p" = 2 M_"p"/e , quad F_"Schr" = k_U min(T, k_V T_"p")/3', "Gross") \
        .ein(f'T = {v(fg["f_s"], 0, "N")}/2 = {v(fg["t_max"], 0, "N")} , quad M_"p" = {v(fg["re"], 0, "N/mm²")} dot {v(CH["width"], 0, "mm")} dot ({v(CH["t"], 1, "mm")})^2/4 = {v(fg["m_p"], 0, "N mm")}') \
        .ein(f'T_"p" = 2 dot {v(fg["m_p"], 0)}/{v(fg["e"], 2)} = {v(fg["t_p"], 0, "N")} < T quad "-> die Laschen biegen auf, bevor das Blech durchstanzt"') \
        .ein(f'F_"Schr" = {v(fg["k_u"], 1)} dot {v(fg["f_joint"], 0, "N")}/3 = {v(fg["f_screw"], 0, "N")}') \
        .erg(f'S = min(F_"0,2", F_"Durchzug")/F_"Schr" = {v(fg["sf_screw"], 1)} quad (R_e 140: {v(fl["sf_screw"], 1)})') \
        .bew(">= 2", min(fg["sf_screw"], fl["sf_screw"]) >= 2.0,
             f"Kopf bzw. Mutter (Ø5,5) zieht erst bei τ·π·5,5·t = {f(fg['f_pull'], 0)} N durch die Lasche. Die Laschen "
             "begrenzen als Fliessgelenk die Schraubenkraft: die Fuge oeffnet sich, sie reisst nicht.")
    k.nachweis("Teilfuge: Oeffnung, wenn die ganze Energie dort ankommt", "Wie weit oeffnet sich eine Fuge, wenn die "
               "Bewegungsenergie des Bruchstuecks ganz in die Laschenbiegung geht?") \
        .g('E_"max"', E_max, "J", "Nachweise 7.1/7.2", 2).g('M_"p"', fg["m_p"], "N mm", "je Lasche", 0).g("e", fg["e"], "mm", "", 2) \
        .such("Biegewinkel phi, Oeffnung Delta s") \
        .formel('phi = E_"max"/(2 M_"p") , quad Delta s = 2 e sin phi', "Gross") \
        .ein(f'phi = {v(E_max * 1000, 0, "N mm")}/(2 dot {v(fg["m_p"], 0, "N mm")}) = {v(fg["phi_deg"], 1)}°') \
        .erg(f'Delta s = {v(fg["ds"], 1, "mm")} quad (R_e 140: {v(fl["ds"], 1, "mm")})') \
        .bew("<= 10 mm", max(fg["ds"], fl["ds"]) <= 10.0,
             "Obere Schranke: tatsaechlich verteilt sich die Energie auf Durchbeulen, Band und beide Fugen. Die Fuge "
             "bleibt geschlossen verschraubt, das Bruchstueck bleibt im Blech.")
    k.nachweis("Treffer auf den Spalt der Teilfuge", "Haelt die Gehaeusewand hinter dem 3-mm-Spalt ein Bruchstueck "
               "auf, das genau dort trifft?") \
        .g('tau_"PETG"', fg["tau_petg"], "MPa", "Scherfestigkeit gedruckt", 0, annahme=("PETG gedruckt τ 20 MPa", "Schichthaftung, konservativ")) \
        .g('t_"W"', fg["t_w"], "mm", "Wand Einlaufmodul", 1).g("d", P.CONTAINMENT["impact_d"], "mm", "Kontakt", 0) \
        .such("Arbeitsvermoegen der Wand") \
        .formel('E_"PETG" approx tau_"PETG" pi d t_"W" dot 2 t_"W"', "Gross") \
        .ein(f'E_"PETG" = {v(fg["tau_petg"], 0, "N/mm²")} dot pi dot {v(P.CONTAINMENT["impact_d"], 0, "mm")} dot {v(fg["t_w"], 0, "mm")} dot 2 dot {v(fg["t_w"] / 1000, 3, "m")} = {v(fg["e_petg"], 1, "J")}') \
        .erg(f'E_"PETG"/E_"max" = {v(fg["sf_petg"], 1)}') \
        .bew(">= 2", fg["sf_petg"] >= 2.0, "Der Kontakt Ø10 ist breiter als der Spalt (3 mm + 2 Biegeradien): das Bruchstueck "
             "stuetzt sich zusaetzlich auf beide Laschenwurzeln, die radial in ihrer Ebene sehr steif sind.")
    sc = CHM.schraube()
    k.tabelle("Containment-Geometrie (Handkonstruktion, Rev. 8)", ["Groesse", "Wert"], [
        ["Halbschalen", f"2 x innen Ø{f(CH['id'], 0)}, t = {f(CH['t'], 1)} mm, Breite {f(CH['width'], 0)} mm, Laschen {f(CH['lug_len'], 0)} mm, Biegung {f(CH['bend_deg'], 0)}°"],
        ["Zuschnitt je Halbschale", f"{f(CH['blank'][0], 1)} x {f(CH['blank'][1], 0)} mm; vorhandenes Blech {f(CT['order_size'][0], 0)} x {f(CT['order_size'][1], 0)} mm reicht fuer eine"],
        ["Verschraubung", f"{CH['screw_n']} x {CH['screw']} + {CH['nut']}; Klemmlaenge {f(sc['grip'], 0)} mm, Ueberstand {f(sc['over'], 1)} mm"],
        ["Lage", "Laschen seitlich (links/rechts), Koepfe oben; nach hinten gegen den Stuetzkegel geschoben"],
        ["Schulter", f"{f(CT['shoulder_height'], 1)} mm (>= t + 1 mm)"],
        ["Abdeckung Laufrad + je eine mittlere Sehne", "Pruefskript: OK" if any("mittlere Sehne ab" in c["name"] and c["ok"] for c in R["summary"]) else "Pruefskript: FEHLER"],
    ])

    # ======================================================================
    k = Kapitel(8, "Waerme: Kuehlung von Motor und Regler",
                "Motor und integrierter Regler sitzen im geschlossenen Nabenraum. Ein Nebenstrom wird hinter dem "
                "Leitrad aus der Nabengrenzschicht entnommen, stroemt ueber Regler und Wicklungen und tritt am Rotoradapter "
                "wieder aus (scripts/kuehlstrom.py). Druecke relativ zum statischen Druck an der Nabe zwischen Rotor und Leitrad.")
    th, res, d_ = kn["thermal"], kn["res"], kn["res"]["drive"]
    k.nachweis("Verluste in Motor und Regler", "Wie viel Waerme entsteht im Nabenraum?") \
        .g('P_"DC"', PB["p_dc_w"], "W", "Kap. 4", 1).g('P_"W"', PB["p_shaft_w"], "W", "Kap. 4", 1).g('eta_"R"', P.ETA_REGLER, "", "ANNAHME", 2) \
        .such("P_V,Regler, P_V,Motor") \
        .formel('P_"V,R" = P_"DC" (1 - eta_"R") , quad P_"V,M" = P_"DC" eta_"R" - P_"W"', "Dixon") \
        .ein(f'P_"V,R" = {v(PB["p_dc_w"], 1, "W")} dot (1 - {v(P.ETA_REGLER, 2)}) = {v(th["p_regler"], 1, "W")}') \
        .ein(f'P_"V,M" = {v(PB["p_dc_w"], 1)} dot {v(P.ETA_REGLER, 2)} - {v(PB["p_shaft_w"], 1)} = {v(th["p_motor"], 1, "W")}') \
        .erg(f'P_V = {v(th["p_loss"], 1, "W")}') \
        .bew("-", None, "")
    KU = P.KUEHLUNG
    k.nachweis("Treibende Druecke des Kuehlstroms", "Welche Druecke treiben den Kuehlstrom an?") \
        .g('C_2, C_"a3"', f"{f(math.hypot(s1.ca2, s1.dCu), 2)} / {f(s1.ca3, 2)}", "m/s", "Nabenschnitt") \
        .g('eta_"L"', KU["stator_diff_eta"], "", "Umsetzung im Leitrad", 2, annahme=("Leitrad setzt 85 % von (C2²−C3²)/2 in Druck um", "Nabenschnitt, Verluste")) \
        .g('k_"H"', KU["scoop_recovery"], "", "Staudruckanteil Hutze", 2, annahme=("Hutze nutzt 60 % des Staudrucks", "Grenzschicht an der Nabe")) \
        .g("s", KU["pump_slip"], "", "Mitdrehen in den Taschen", 2, annahme=("Mitdrehfaktor Pumpe 0,8", "Taschen mit Waenden")) \
        .such("Δp_Leitrad, Δp_Hutze, Δp_Pumpe") \
        .formel('Delta p_"L" = eta_"L" rho/2 (C_2^2 - C_"a3"^2) , quad Delta p_"H" = k_"H" rho/2 C_"a3"^2 , quad Delta p_"P" = s rho/2 omega^2 (r_2^2 - r_1^2)', "Dixon") \
        .ein(f'Delta p_"L" = {v(d_["stator"], 1, "Pa")} , quad Delta p_"H" = {v(d_["scoop"], 1, "Pa")} , quad Delta p_"P" = {v(d_["pump"], 1, "Pa")}') \
        .erg(f'Delta p_"Antrieb" = {v(d_["source"] + d_["pump"], 1, "Pa")}') \
        .bew("-", None, "Druckbilanz ueber die Kanalwiderstaende Δp = ζ·ρ/2·(Q/A)² je Abschnitt (iterativ).")
    A = res["areas"]
    k.tabelle("Kuehlweg: Querschnitte und Beiwerte (params.KUEHLUNG, ANNAHMEN)", ["Abschnitt", "A [mm²]", "ζ"], [
        ["Hutzen", f(A["scoop"], 0), f(KU["zeta"]["scoop"], 1)], ["Durchtritte Statornabe", f(A["port"], 0), f(KU["zeta"]["port"], 1)],
        ["Statornabe (ohne Kabel)", f(A["hub"], 0), f(KU["zeta"]["hub"], 1)], ["Fenster Motoradapter", f(A["window"], 0), f(KU["zeta"]["window"], 1)],
        ["Spalt unter dem Motor", f(A["gap"], 0), f(KU["zeta"]["gap"], 1)], ["durch die Glocke", f(A["bell"], 0), f(KU["bell_zeta"], 1)],
        ["Bypassring", f(A["bypass"], 0), f(KU["zeta"]["bypass"], 1)], ["Austritte", f(A["exit"], 0), f(KU["zeta"]["exit"], 1)],
        ["Leckage Mantelende", f(A["leak"], 0), f(KU["zeta"]["leak"], 1)]])
    k.annahme("Querschnitt und ζ des Wegs durch die Motorglocke (80 mm², ζ 3)", "Glocke nicht vermessen",
              "Temperatur am Motoradapter nach 10 min bei Nenndrehzahl messen (IR, Inbetriebnahme Schritt 5; > 60 °C: ASA/PA12)")
    tu = P.UMGEBUNG_C
    k.nachweis("Kuehlluftmenge und Erwaermung", "Reicht der Kuehlstrom, um die Verluste mit hoechstens 10 K "
               "Erwaermung abzufuehren?") \
        .g('Q_"K"', res["q_in"] * 1000, "l/s", "Druckbilanz, ueber den Regler", 2) \
        .g('Q_"G"', res["q_main"] * 1000, "l/s", "an der Glocke", 2).g('P_V', th["p_loss"], "W", "Nachweis 8.1", 1) \
        .g("c_p", KS.CP, "J/(kg K)", "Luft", 0) \
        .such("ΔT Kuehlluft") \
        .formel('Delta T = P_V/(rho c_p Q)', "Dixon") \
        .ein(f'Delta T_"R" = {v(th["p_regler"], 1, "W")}/({v(rho, 2)} dot {v(KS.CP, 0)} dot {v(res["q_in"], 5, "m3/s")}) = {v(th["dt_regler"], 1, "K")}') \
        .erg(f'Delta T_"Austritt" = {v(th["dt_out"], 1, "K")} quad ("bei 1,2 n:" {v(kn["thermal_os"]["dt_out"], 1, "K")})') \
        .bew(f"<= {f(KU['dt_max_k'], 0)} K; Ziel 2-3 l/s", th["dt_out"] <= KU["dt_max_k"] and KU["q_target_ls"][0] <= res["q_in"] * 1000 <= KU["q_target_ls"][1], "")
    TG = P.TEMP_GRENZEN
    t_air = tu + th["dt_out"]
    k.tabelle("Temperaturgrenzen der Werkstoffe", ["Werkstoff", "HDT [°C] (Datenblattwert, pruefen)", "Grenze im Betrieb [°C]",
              "Kuehlluft am Austritt [°C]", "OK", "Quelle"],
              [[kk, f(x["hdt_c"], 0) if x["hdt_c"] else "-", f(x["grenze_c"], 0), f(t_air, 1),
                "ja" if t_air <= x["grenze_c"] else "NEIN", x["quelle"]] for kk, x in TG.items()],
              fuss=f"Raumtemperatur {f(tu, 0)} °C (ANNAHME). Der Motoradapter (PETG) liegt an der Motorunterseite: Grenze 60 °C, "
                   "darueber ASA oder SLS-PA12 (Inbetriebnahme Schritt 5).")
    k.annahme(f"Raumtemperatur {f(tu, 0)} °C", "Raum im Sommer")
    k.annahme("Waermeformbestaendigkeit (HDT) aus den Datenblaettern, Betriebsgrenze ca. 10-15 K darunter",
              "HDT gilt fuer Kurzzeit unter Biegelast; Dauerbetrieb unbelasteter Teile",
              "HDT-Werte der tatsaechlich gekauften Filamentchargen im Datenblatt pruefen")

    # ======================================================================
    k = Kapitel(9, "Toleranzen und Spaltmasse")
    Bd = P.spitzenspiel_budget()
    PM = P.PRUEFRING_MESSUNG
    k.nachweis("Schrumpfvorhalt aus dem Pruefring", "Um wie viel muss die gedruckte Kanalbohrung im CAD groesser "
               "gezeichnet werden?") \
        .g("D_i", "; ".join(f(d) for d in PM["d"]), "mm", "Messung Pruefring 10") \
        .g('D_"soll"', 150.0, "mm", "", 2).g('Delta D_"CAD"', P.FDM_BORE_COMP, "mm", "params.FDM_BORE_COMP", 2) \
        .such("Mittelwert, Spanne, Restfehler") \
        .formel('overline(D) = 1/n sum D_i , quad Delta_"Rest" = (overline(D) + Delta D_"CAD" - D_"soll")/2', "Pruefring") \
        .ein(f'overline(D) = {v(Bd["mean"], 3, "mm")} , quad "Spanne" = {v(Bd["span"], 2, "mm")}') \
        .erg(f'Delta_"Rest" = ({v(Bd["mean"], 3)} + {v(P.FDM_BORE_COMP, 2)} - "150")/2 = {v(Bd["rest_comp"], 3, "mm")} "radial"') \
        .bew("|Restfehler| <= 0,025 mm radial", abs(Bd["rest_comp"]) <= 0.025, "")
    k.annahme("Vorhalt gilt fuer PETG mit denselben Druckeinstellungen; Aussendurchmesser nicht gemessen (FDM_SHAFT_COMP = 0)",
              "ein Pruefring, 6 Messungen", "Pruefring mit Vorhalt erneut drucken und messen; Aussendurchmesser gegen 158,0 mm")
    k.nachweis("Biegeweichheit des losen Pruefrings", "Ist die gemessene Spanne Unrundheit oder Messverformung?") \
        .g("R", Bd["R"], "mm", "mittlerer Radius", 2).g("t", Bd["wall"], "mm", "Wand", 3).g("h", PM["h"], "mm", "", 1) \
        .g("E", P.MATERIALS["PETG"]["e_mpa"], "MPa", "PETG", 0, annahme=("E-Modul PETG gedruckt 1800 MPa", "Datenblattbereich")) \
        .g("F", P.SPITZENSPIEL_TOL["probe_force_n"], "N", "Messkraft Messschieber", 1) \
        .such("δ/F, Verformung bei Messkraft") \
        .formel('delta/F = "0,149" R^3/(E I) , quad I = h t^3/12', "Roark") \
        .ein(f'delta/F = {v(Bd["flex_ring"], 3, "mm/N")} quad ("Modul 01:" {v(Bd["flex_module"], 3, "mm/N")})') \
        .erg(f'delta = {v(Bd["probe_ring"], 2, "mm")} quad "bei" {v(P.SPITZENSPIEL_TOL["probe_force_n"], 0, "N")}') \
        .bew("Verformung > Spanne -> Spanne ueberwiegend Messverformung", Bd["probe_ring"] > Bd["span"],
             "Ovalitaet deshalb als Spanne/4 angesetzt (Modul 01 ca. 10-mal steifer).")
    k.nachweis("Toleranzbudget Spitzenspiel", "Wie gross ist das Spitzenspiel im unguenstigsten Fall?") \
        .g('delta_0', P.TIP_CLEARANCE, "mm", "Vorgabe", 2).g('e_"oval"', Bd["ov"], "mm", "Spanne/4", 3) \
        .g('e_"Achse"', Bd["e_axis"], "mm", "Position ⌀0,30/2", 3).g('e_"Vorhalt"', Bd["sc"], "mm", "Streuung", 3) \
        .g('e_"Rest"', abs(Bd["rest_comp"]), "mm", "Nachweis 9.1", 3).g('e_"Naht"', Bd["seam"], "mm", "Nahtwulst (nicht abgeschabt)", 3) \
        .such("δ_min (arithmetisch), δ_RSS, δ mit Nahtwulst") \
        .formel('delta_"min" = delta_0 - sum e_i , quad delta_"RSS" = delta_0 - sqrt(sum e_i^2)', "ISO2768") \
        .ein(f'delta_"min" = {v(P.TIP_CLEARANCE, 2)} - ({v(Bd["ov"], 3)} + {v(Bd["e_axis"], 3)} + {v(Bd["sc"], 3)} + {v(abs(Bd["rest_comp"]), 3)})') \
        .erg(f'delta_"min" = {v(Bd["worst"], 2, "mm")} , quad delta_"RSS" = {v(Bd["rss"], 2, "mm")} , quad "mit Naht" {v(Bd["worst_seam"], 2, "mm")}') \
        .bew(">= 0,40 mm (ohne Naht), >= 0,20 mm (mit Naht)", Bd["worst"] >= 0.40 and Bd["worst_seam"] >= 0.20,
             "Inbetriebnahme: Fuehlerlehre 0,50 mm geht ueberall durch, 1,00 mm nicht.")
    gaps = [c for c in R["summary"] if any(w in c["name"] for w in ("Spitzenspiel", "Rotierend gegen", "Spalt", "Nachbarschaufel",
                                                                    "Glocke im Nabenmantel", "Schaufelspitze", "Nahtwulst"))]
    k.tabelle("Spalte rotierend gegen stehend (gemessen an der Geometrie, Pruefskript)", ["Pruefung", "Ergebnis", "OK"],
              [[c["name"], c["detail"], "ja" if c["ok"] else "NEIN"] for c in gaps])
    RA = P.ROTOR_ADAPTER
    MF = P.MODULE_FLANGE
    FM = P.FASTENER_M3
    k.tabelle("Passungen", ["Stelle", "Spiel / Mass", "Begruendung"], [
        ["Schaufel/Nabe (Rev. 11)", "keine Passung: Laufrad einteilig", "Pruefstueck 13: Nut trichterfoermig, Lippen geben nach (Kap. 18)"],
        ["Zentrierbund Einlauf -> Stator-Heckmodul (FDM)", f"{f(MF['spigot_clearance_dia'], 2)} mm im Ø, Bund {f(MF['spigot_depth'], 1)} in {f(MF['spigot_depth'] + MF['spigot_pocket_extra'], 1)} mm Tasche", "Flansche liegen satt an"],
        ["Rotoradapter-Zapfen in der Nabe", f"{f(RA['bore_clearance'], 2)} mm im Ø", "SLS-Toleranz ISO 2768-f"],
        ["Rotoradapter auf der Motorwelle Ø4", f"Bohrung Ø{f(RA['shaft_fit_d'], 2)}, aufreiben", "Zentrierung; Moment ueber 4 Schrauben"],
        ["Gewindeeinsatz M3 x 5,7", f"Bohrung Ø{f(FM['insert_hole_d'], 1)}, Sackloch {f(FM['insert_blind_depth'], 1)} mm", "Herstellerangabe Heatset-Einsatz"],
        ["Durchgangsbohrung M3", f"Ø{f(FM['clearance_hole_d'], 1)}", "mittel nach ISO 273"],
        ["Kanalbohrungen FDM", f"+{f(P.FDM_BORE_COMP, 2)} mm im Ø vorgehalten", "Nachweis 9.1"],
    ])

    # ======================================================================
    k = Kapitel(10, "Schwingungen und Standsicherheit")
    BAL = P.BALANCING
    m_rot = R["laufrad"]["m_g"] / 1000 + BAL["motor_rotor_kg"]
    U_per = 9549 * BAL["grade_mm_s"] * m_rot / n0          # g mm
    U_sch = LRR["unwucht"]["U"]                  # Rev. 11: einteiliges Laufrad, SLS-Streuung (Kap. 18)
    F_u = U_per * 1e-6 * om ** 2
    k.nachweis("Zulaessige Unwucht und Auswuchtbedarf", "Wie gross darf die Restunwucht sein, und genuegt die "
               "Fertigungsgenauigkeit der Schaufeln ohne Auswuchten?") \
        .g("G", BAL["grade_mm_s"], "mm/s", "Auswuchtguete", 1, annahme=("Auswuchtguete G 6.3 (Ventilator BV-3)", "ISO 14694 fuer kleine Ventilatoren")) \
        .g('m_"rot"', m_rot, "kg", "Laufrad (Pruefskript) + mitdrehender Motor", 3,
           annahme=("Mitdrehende Motormasse 90 g", "Glocke mit Magneten, ca. 46 % der Motormasse", "Glocke beim Ersatzmotor wiegen")) \
        .g('t_"SLS"', P.LAUFRAD["sls_tol"], "mm", "Prozessstreuung (Pruefstueck 13)", 2) \
        .such("U_zul, Unwucht aus Schaufelstreuung U_S, Fliehkraft der Restunwucht") \
        .formel('U_"zul" = 9549 G m_"rot"/n quad ["g mm"] , quad U_"S" "aus SLS-Streuung (Kap. 18)" , quad F = U omega^2', "ISO21940", "ISO14694") \
        .ein(f'U_"zul" = 9549 dot {v(BAL["grade_mm_s"], 1)} dot {v(m_rot, 3)}/{v(n0, 0)} = {v(U_per, 2, "g mm")}') \
        .ein(f'U_"S" = {v(U_sch, 1, "g mm")} quad ("Ausgleich" {v(LRR["unwucht"]["m_korr"], 2, "g")} "bei r" {v(LRR["unwucht"]["r_korr"], 1, "mm")})') \
        .erg(f'U_"S"/U_"zul" = {v(U_sch / U_per, 1)} , quad F(U_"zul") = {v(F_u, 2, "N")}') \
        .bew("U_zul (Restunwucht nach dem Auswuchten)", None if U_sch > U_per else True,
             (f"Ohne Auswuchten waere die Unwucht {f(U_sch / U_per, 1)}-mal zu gross: statisches Auswuchten vor "
              "jedem Erstlauf ist Pflicht (Montageanleitung Abschnitt 5). Danach Restunwucht <= U_zul, "
              f"Fliehkraft <= {f(F_u, 2)} N.") if U_sch > U_per else "Auswuchten nicht zwingend.")
    # Rev. 10 Nachtrag: Hall-Magnet im Rotoradapter 05 (Entscheidung vor der SLS-Bestellung, nicht umgesetzt)
    from scripts import _hallmagnet as HMm
    hm = HMm.rechnung()
    HMp = P.HALL_MAGNET
    k.nachweis("Hall-Magnet: Unwucht der Varianten (Rev. 10 Nachtrag)", "Welche Unwucht bringen 2 Magnete "
               "gegenueber oder 1 Magnet nahe der Achse, und welche Variante passt zum Sensor in der Statornabe?") \
        .g('m_"M"', hm["m_mag"] * 1000, "mg", f"Magnet Ø{f(HMp['d'], 0)} x {f(HMp['h'], 0)} NdFeB", 0) \
        .g('r_"R"', hm["r_ring"], "mm", "Magnetring 05", 1).g('r_"A"', HMp["r_achse"], "mm", "nahe der Achse", 1) \
        .g('Delta m', HMp["mass_tol"] * 100, "%", "Magnet; dazu Kleber 2 mg", 0, annahme=("Massenstreuung Magnet 3 %, Kleber 2 mg", "Toleranz Ø/Hoehe +-0,05 mm")) \
        .such("Unwucht je Variante, Anteil an U_zul (G 6.3)") \
        .formel('U_"B" = m_"M" r_"A" , quad U_"A" = sqrt(2 ((Delta m r_"R")^2 + (m_"M" Delta r)^2 + (m_"M" r_"R" Delta phi)^2))', "Bericht") \
        .ein(f'U_"B" = {v(hm["m_mag"], 4, "g")} dot {v(HMp["r_achse"], 0, "mm")} = {v(hm["var"]["B"]["u_nenn"], 2, "g mm")} , quad '
             f'U_"A" = {v(hm["var"]["A"]["u_ges"], 2, "g mm")}') \
        .erg(f'U_"A"/U_"zul" = {v(hm["var"]["A"]["anteil_g63"] * 100, 1)} "%" , quad U_"B"/U_"zul" = {v(hm["var"]["B"]["anteil_g63"] * 100, 1)} "%"') \
        .bew("Empfehlung: 2 Magnete gegenueber (<= 10 % U_zul)", hm["var"]["A"]["anteil_g63"] <= 0.10,
             f"Beide Varianten sind klein gegen U_zul = {f(hm['u_zul'][6.3], 2)} g·mm; 1 Magnet am Ring ohne Ausgleich waere "
             f"{f(hm['var']['0']['anteil_g63'] * 100, 0)} %. 1 Magnet nahe der Achse braucht einen Sensor auf r "
             f"{f(HMp['r_achse'], 0)} mm, der Sensor sitzt aber im Statorstueck 06A (stehend) bei r {f(hm['r_sensor'], 1)} mm. "
             f"Taschen Ø{f(hm['tasche'][0], 1)} x {f(hm['tasche'][1], 1)} mm (aufreiben 2,05), Wand {f(hm['wall'], 1)} mm, Feld am "
             f"Sensor ca. {f(hm['b_mt'], 0)} mT (Schaltpunkt <= {f(HMp['sensor_bop_mt'], 0)} mT). Magnete vor dem Auswuchten einkleben.")
    dmp = sw["damper"]
    skn = sw["skin"]
    k.tabelle(f"Steifigkeiten der Entkopplung (scripts/schwingung.py, Silikon-E-Modul nach {Q('Gent')})", ["Element", "Steifigkeit"], [
        ["Daempferelement (je), E_Z nominal", f"k_x {f(dmp['k_x'], 2)}, k_y {f(dmp['k_y'], 2)}, k_z {f(dmp['k_z'], 2)} N/mm"],
        ["Kupplung (Haut-FE)", f"axial {f(skn['k_ax'], 1)} N/mm, Umfang {f(skn['k_umf'], 1)} N/mm, Torsion {f(skn['k_tors'] / 1e3, 0)} N·m/rad, Kippen {f(skn['k_tilt'] / 1e3, 0)} N·m/rad"],
        ["Abgestuetzte Masse", f"{f(sw['m'], 2)} kg, Einfederung {f(sw['sag'], 2)} mm, Last vorn {f(sw['share_front'] * 100, 0)} %"],
    ])
    k.annahme("TPU 68D gedruckt: E_Z 600 MPa (nominal), E_XY x 1,2 dynamisch; Silikon 40 Shore A -> E nach Gent",
              "Datenblatt TPU for AMS; Gent-Formel", "Klopftest mit Handy-App/ADXL345: Eigenfrequenzen < 30 Hz bestaetigen")
    fr = swk["f_rot"]
    fn, fu = sw["nom"]["f"], sw["up"]["f"]
    names = sw["nom"].get("names", [f"Mode {i + 1}" for i in range(len(fn))])
    k.tabelle(f"Starrkoerper-Eigenfrequenzen auf Daempfern und Kupplung (Drehfrequenz {f(fr, 1)} Hz)",
              ["Mode", "f nominal [Hz]", "f obere Abschaetzung [Hz]", "Abstand f_rot/f"],
              [[nm, f(a, 1), f(b, 1), f(fr / a, 2)] for nm, a, b in zip(names, fn, fu)])
    k.nachweis("Schwingungsisolation", "Liegen alle Eigenfrequenzen weit genug unter der Drehfrequenz?") \
        .g('f_"rot"', fr, "Hz", "n/60", 1).g('f_"max"', max(fn), "Hz", "nominal", 1).g('f_"max,o"', max(fu), "Hz", "obere Abschaetzung", 1) \
        .such("Abstimmungsverhaeltnis η = f_rot/f_max") \
        .formel('eta = f_"rot"/f_"max" , quad "Isolation ab" eta > sqrt(2)', "Gross") \
        .ein(f'eta = {v(fr, 1)}/{v(max(fn), 1)} = {v(fr / max(fn), 2)} , quad eta_"o" = {v(fr / max(fu), 2)}') \
        .erg(f'eta = {v(fr / max(fn), 2)}') \
        .bew(">= 3 nominal, >= 2,5 obere Abschaetzung", fr / max(fn) >= 3 and fr / max(fu) >= 2.5,
             "Beim Hochlauf wird der Resonanzbereich unter ca. 1800 1/min schnell durchfahren.")
    sb = sw["stab"]
    SW_MU = swk["mu"]
    k.nachweis("Standsicherheit (Kippen, Rutschen)", "Kippt oder rutscht das Geraet durch Schub oder Anlaufmoment?") \
        .g("m", sb["m"], "kg", "Geraet mit Kasten (CAD + Kaufteile)", 2).g("h", sb["h"], "mm", "Schwerpunkthoehe", 0) \
        .g('a_"min"', sb["d_min"] * 1000, "mm", "kleinster Hebel zur Kippkante", 0) \
        .g('F_"S"', swk["thrust_n"], "N", "Schub", 1).g('M_"A"', sb["torque"], "N m", "Anlaufmoment (40 A)", 2) \
        .g("mu", swk["mu"], "", "Reibbeiwert Fuss/Tisch", 2, annahme=("Reibbeiwert TPU-Fuss/Tisch 0,3", "konservativ")) \
        .such("Sicherheiten S_Kipp, S_Rutsch") \
        .formel('S_"Kipp" = (m g a)/(F_"S" h_"Achse") , quad S_"Rutsch" = (mu m g)/F_"S"', "Gross") \
        .ein(f'"alle Kippkanten der Fussplatten-/Kastenkontur, Schub auf Achshoehe" {v(P.AXIS_HEIGHT, 0, "mm")}') \
        .erg(f'S_"Schub" = {v(sb["sf_thrust"], 1)} , quad S_"Moment" = {v(sb["sf_torque"], 1)} , quad S_"beides" = {v(sb["sf_both"], 1)} , quad S_"Rutsch" = {v(sb["sf_slide"], 1)}') \
        .bew(">= 3 / 3 / 2 / 2", sb["sf_thrust"] >= 3 and sb["sf_torque"] >= 3 and sb["sf_both"] >= 2 and sb["sf_slide"] >= 2,
             f"Ventilator allein (Kasten abgezogen): Moment-Sicherheit {f(sb['ohne_kasten']['sf_torque'], 1)} -> nur mit angestecktem Kasten betreiben.")
    # Rev. 6: Not-Aus-Platte
    NPd, NAd = P.NOTAUS_PLATTE, P.NOTAUS
    nst = sb.get("notaus")
    if nst:
        g_, pa_ = nst["geraet"], nst["platte"]
        k.nachweis("Not-Aus-Platte: Druck auf den Pilz (Kippen, Rutschen)",
                   "Kippt oder rutscht das Geraet, wenn jemand kraeftig auf den Not-Aus schlaegt?") \
            .g('F_v', NPd["load_v"], "N", "senkrecht auf den Pilz (Vorgabe)", 0) \
            .g('F_h', NPd["load_h"], "N", "waagerecht in Bedienrichtung -x (Vorgabe)", 0) \
            .g('h_"P"', g_["h_pilz"] * 1000, "mm", "Pilzoberkante ueber dem Tisch", 0,
               annahme=(f"Not-Aus {f(NAd['height'], 0)} mm hoch, Pilz Ø{f(NAd['pilz_d'], 0)} x {f(NAd['pilz_h'], 0)} mm, "
                        f"mittig, {f(NAd['kg'], 2)} kg", "nur Grundflaeche und Lochbild gemessen",
                        "Not-Aus: Hoehe, Pilzlage und -hoehe, Kabel-/Steckerabgaenge messen, wiegen")) \
            .g("m", g_["m"], "kg", "Geraet mit Kasten und Not-Aus-Platte", 2) \
            .g('m_"Pl"', pa_["m"], "kg", "Not-Aus-Platte mit Not-Aus", 3) \
            .g("mu", SW_MU, "", "Reibbeiwert Fuss/Tisch", 2) \
            .such("S_Kipp (alle Kanten der Aufstandsflaeche), S_Rutsch") \
            .formel('S_"Kipp" = (m g a_"S" + F_v a_"P")/(F_h h_"P") , quad S_"Rutsch" = (mu (m g + F_v))/F_h', "Gross") \
            .ein(f'S_"Kipp" = ({v(g_["W"], 1, "N")} dot {v(g_["d_cg"] * 1000, 0, "mm")} + {v(NPd["load_v"], 0, "N")} dot '
                 f'{v(g_["d_p"] * 1000, 0, "mm")})/({v(NPd["load_h"], 0, "N")} dot {v(g_["h_pilz"] * 1000, 0, "mm")})') \
            .ein(f'S_"Rutsch" = ({v(SW_MU, 2)} dot ({v(g_["W"], 1, "N")} + {v(NPd["load_v"], 0, "N")}))/{v(NPd["load_h"], 0, "N")}') \
            .erg(f'S_"Kipp" = {v(g_["sf_tip"], 1)} , quad S_"Rutsch" = {v(g_["sf_slide"], 2)} quad (mu_"noetig" = {v(g_["mu_req"], 2)})') \
            .bew("S_Kipp >= 1,5 (Pruefskript); Rutschen informativ", g_["sf_tip"] >= 1.5,
                 f"Platte allein (Schiene nicht verrastet) S_Kipp {f(pa_['sf_tip'], 2)}: sie kippt um die Kastenseite - "
                 "die Schiene haelt sie, getragen wird nichts (Fuesse unter der Platte). "
                 f"Rutschen: mit mu 0,3 S {f(g_['sf_slide'], 2)}; das Geraet rutscht erst ab mu < {f(g_['mu_req'], 2)} - "
                 "Haftreibung der Fuesse auf dem Tisch messen (Neigungsversuch).")
    so = sw["sockel"]
    k.tabelle("Eigenfrequenzen der Aufstellung (Plattenmodelle)", ["Bauteil", "f [Hz]", "Grenze"], [
        ["Fussplatte", f(so["fussplatte"]["f"], 0), f">= 1,5·f_rot = {f(1.5 * fr, 0)} Hz"],
        ["Kastendeckel", f(so["deckel"]["f"], 0), "dto."], ["Bodenfeld Kasten", f(so["boden"]["f"], 0), "dto."],
        ["Kasten auf den Fuessen", f(so["fuesse"]["f"], 0), "dto."]],
              fuss=f"Kleinste Plattenfrequenz {f(so['f_min'], 0)} Hz liegt ueber 1,5·f_rot: keine Resonanz der Aufstellung im Betrieb.")

    # ======================================================================
    k = Kapitel(11, "Elektrik")
    EL, PS = P.ELECTRICS, P.PSU
    p_dc_os = po["p_dc_w"]
    p_ges = p_dc_os + EL["p_steuerung_w"]
    p_ac = p_ges / P.ETA_NETZTEIL
    pf = PS["p_out"] / PS["eff"] / (EL["u_netz"] * PS["i_in_230"])
    i_ac = p_ac / (EL["u_netz"] * pf)
    k.nachweis("Leistungsbilanz Netzteil", "Reicht das Netzteil auch bei 1,2-facher Drehzahl?") \
        .g('P_"DC,1,2n"', p_dc_os, "W", "Kap. 4", 1).g('P_"St"', EL["p_steuerung_w"], "W", "ESP32 + DC/DC", 1,
                                                       annahme=("Steuerung 2 W", "ESP32 mit WLAN 0,5-1 W, Wandler-Verluste")) \
        .g('P_"N"', PS["p_out"], "W", "LRS-350-24", 0).g('eta_"NT"', P.ETA_NETZTEIL, "", "Datenblatt", 2) \
        .such("Auslastung, Netzleistung, Netzstrom") \
        .formel('P_"AC" = (P_"DC" + P_"St")/eta_"NT" , quad lambda = P_"N"/(eta U I_"in,N") , quad I_"AC" = P_"AC"/(U lambda)', "MeanWell") \
        .ein(f'P_"AC" = ({v(p_dc_os, 1)} + {v(EL["p_steuerung_w"], 1)})/{v(P.ETA_NETZTEIL, 2)} = {v(p_ac, 0, "W")} , quad lambda = {v(pf, 2)}') \
        .erg(f'P_"DC"/P_"N" = {v(p_ges / PS["p_out"] * 100, 0, "%")} , quad I_"AC" = {v(i_ac, 2, "A")}') \
        .bew("Auslastung <= 100 %", p_ges <= PS["p_out"], "Leistungsfaktor aus Datenblatt (Volllast 3,4 A bei 230 V, ohne PFC).")
    i_need = 1.25 * PS["i_in_230"]
    i2t = PS["inrush_230"] ** 2 * PS["inrush_ms"] * 1e-3 / 2.0
    k.nachweis("Geraetesicherung F1 (T 5 A H)", "Ist die Sicherung im Einbaustecker richtig bemessen?") \
        .g('I_"in"', PS["i_in_230"], "A", "Eingangsstrom Volllast", 1).g('I_"N"', EL["fuse_in_a"], "A", "Sicherung", 1) \
        .g('k_T', EL["fuse_temp_factor"], "", "Temperaturminderung", 2, annahme=("Temperaturminderung 0,9 bei 40 °C", "Herstellertabellen")) \
        .g('hat(I)', PS["inrush_230"], "A", "Einschaltstrom", 0).g("t", PS["inrush_ms"], "ms", "Dauer", 1, annahme=("Einschaltstoss 3 ms", "nicht im Datenblatt")) \
        .g('I^2 t_"S"', EL["fuse_in_i2t"], "A2s", "Schmelzintegral", 0, annahme=("Schmelzintegral T 5 A: 40 A²s, Pulsfaktor 0,3", "Herstellertabelle pruefen", "Datenblatt der gekauften Sicherung pruefen")) \
        .such("Nennstrombedingung, Einschaltstossbedingung") \
        .formel('k_T I_"N" >= "1,25" I_"in" , quad (hat(I)^2 t)/2 <= "0,3" I^2 t_"S"', "VDE", "MeanWell") \
        .ein(f'{v(EL["fuse_temp_factor"], 1)} dot {v(EL["fuse_in_a"], 0, "A")} = {v(EL["fuse_in_a"] * EL["fuse_temp_factor"], 2, "A")} >= {v(i_need, 2, "A")}') \
        .ein(f'({v(PS["inrush_230"], 0, "A")})^2 dot {v(PS["inrush_ms"] / 1000, 3, "s")}/2 = {v(i2t, 1, "A2s")} <= {v(EL["fuse_pulse_factor"] * EL["fuse_in_i2t"], 0, "A2s")}') \
        .erg('"beide Bedingungen erfuellt"' if (EL["fuse_in_a"] * EL["fuse_temp_factor"] >= i_need and i2t <= EL["fuse_pulse_factor"] * EL["fuse_in_i2t"]) else '"nicht erfuellt"') \
        .bew("beide Bedingungen", EL["fuse_in_a"] * EL["fuse_temp_factor"] >= i_need and i2t <= EL["fuse_pulse_factor"] * EL["fuse_in_i2t"], "")
    i_olp = PS["olp"][1] * PS["i_out"]
    du = mn["i"] * MO["r_leitung_ohm"]
    k.nachweis("Leitungsquerschnitt 24-V-Hauptleitung", "Traegt AWG 12 die Strombegrenzung des Netzteils, und "
               "wie gross ist der Spannungsfall?") \
        .g('I_"OLP"', i_olp, "A", "140 % Strombegrenzung", 1).g('I_"zul"', EL["dc_a"], "A", "AWG 12 (Mean Well)", 0) \
        .g("I", mn["i"], "A", "Nennpunkt", 2).g('R_"L"', MO["r_leitung_ohm"], "Ω", "2 x 1,2 m AWG 12", 3) \
        .such("Auslastung, Spannungsfall") \
        .formel('I_"OLP" <= I_"zul" , quad Delta U = I R_"L"', "MeanWell") \
        .ein(f'{v(i_olp, 1, "A")} <= {v(EL["dc_a"], 0, "A")} , quad Delta U = {v(mn["i"], 2, "A")} dot {v(MO["r_leitung_ohm"], 3, "Ω")}') \
        .erg(f'Delta U = {v(du, 2, "V")} = {v(du / 24 * 100, 1, "%")}') \
        .bew("I_OLP <= I_zul, ΔU <= 3 %", i_olp <= EL["dc_a"] and du / 24 <= 0.03, "XT60 30 A.")
    k.tabelle("Leitungen und Sicherungen (Elektroschema)", ["Strecke", "Strom", "Querschnitt", "Schutz"], [
        ["Netz -> Einbaustecker -> Netzteil", f"<= {f(PS['i_in_230'], 1)} A", f"{f(EL['mains_mm2'], 1)} mm²", f"T {f(EL['fuse_in_a'], 0)} A (F1)"],
        ["Netzteil -> XT60 -> Motor", f"{f(mn['i'], 1)} A (max. {f(i_olp, 1)} A)", f"AWG {EL['dc_awg']} ({f(EL['dc_mm2'], 1)} mm²)", "Strombegrenzung Netzteil"],
        ["Netzteil -> DC/DC", "< 0,25 A", f"{f(EL['dcdc_mm2'], 1)} mm²", f"{f(EL['fuse_dcdc_a'], 0)} A (F2)"],
        ["Signal ESP32 -> Regler", "mA", f"{f(EL['signal_mm2'], 2)} mm²", f"{f(EL['signal_r'], 0)} Ω in Reihe"]])
    # --- Rev. 8: Touchdisplay im Kastendeckel ---
    from scripts import _kasten_waerme as KWm
    from scripts import _sockel as SKm
    kwn, kwo = KWm.rechnung(P.POWER["p_dc_w"]), KWm.rechnung(P.POWER_OVERSPEED["p_dc_w"])
    KWp = P.KASTEN_WAERME
    k.nachweis("Lueftung Steuerkasten mit Touchdisplay (Rev. 8)", "Wie warm wird der Kasten mit dem Display im "
               "Deckel, und bleibt das Display unter seiner Betriebsgrenze?") \
        .g('P_"DC"', kwo["p_out"], "W", "Motor 1,2 n + Steuerung + Display", 0) \
        .g('eta_"NT"', P.PSU["eff"], "", "LRS-350-24", 2) \
        .g('P_"Disp"', kwo["p_d"], "W", "Display", 1, annahme=("Display 1 W (Beleuchtung + Logik)", "4-Zoll-TFT, 5 V")) \
        .g('dot V', KWp["q_fan_ls"], "l/s", "Netzteil-Luefter im Kasten", 1, annahme=("Luefterstrom 2 l/s im Kasten", "frei ca. 4 l/s, Haelfte wirksam", "Kastentemperatur im Dauerlauf messen")) \
        .g('T_"R"', KWp["t_amb_max"], "°C", "Raum", 0, annahme=("Raum hoechstens 30 °C", "")) \
        .g('T_"max"', kwo["t_max"], "°C", "Display", 0, annahme=("Display bis 60 °C", "guenstige TFT 60-70 °C", "Datenblatt des Displays")) \
        .such("Waerme im Kasten, Uebertemperatur, Displaytemperatur") \
        .formel('P = P_"DC" (1/eta_"NT" - 1) + P_"St" + P_"Disp" , quad Delta T = P/(rho c_p dot V) , quad T_"Disp" = T_"R" + Delta T + Delta T_"eigen"', "VDI") \
        .ein(f'P = {v(kwo["p_out"], 0, "W")} dot (1/{v(P.PSU["eff"], 2)} - 1) + {v(kwo["p_st"], 0)} + {v(kwo["p_d"], 0)} = {v(kwo["p_in_box"], 1, "W")} quad ("Nennpunkt" {v(kwn["p_in_box"], 1, "W")})') \
        .ein(f'Delta T = {v(kwo["p_in_box"], 1, "W")}/({v(1.16, 2, "kg/m³")} dot {v(1007, 0, "J/(kg K)")} dot {v(KWp["q_fan_ls"] / 1000, 3, "m³/s")}) = {v(kwo["dt_fan"], 1, "K")} quad ("Nennpunkt" {v(kwn["dt_fan"], 1, "K")})') \
        .erg(f'T_"Disp" = {v(KWp["t_amb_max"], 0)} + {v(kwo["dt_fan"], 1)} + {v(KWp["dt_self"], 0)} = {v(kwo["t_disp"], 1, "°C")}') \
        .bew(f"Delta T <= {f(KWp['dt_box_max'], 0)} K, T_Disp <= {f(kwo['t_max'], 0)} °C", kwo["ok"] and kwn["ok"],
             f"Das Display bringt {f(kwn['disp_share'] * 100, 0)} % der Waerme im Kasten. Ohne Luefter fuehren die Schlitze "
             f"(A_eff {f(kwn['a_eff'], 0)} mm², Kaminhoehe {f(kwn['h'], 0)} mm) bei 20 K nur {f(kwn['p_nat_max'], 1)} W ab: "
             "im Betrieb laeuft der thermisch gesteuerte Netzteil-Luefter; faellt er aus, schaltet der "
             "Uebertemperaturschutz des Netzteils ab.")
    ab = SKm.display_ablesung()
    B = P.BEDIENPLATZ
    D_ = P.DISPLAY
    rows = []
    for pos, lab in (("seated", f"sitzend (Auge {f(B['eye_seated'], 0)} mm ueber dem Tisch)"),
                     ("standing", f"stehend (Auge {f(B['eye_standing'], 0)} mm)")):
        for nm, lab2 in (("flach", "flach (Vergleich)"), ("geneigt", f"geneigt {f(D_['tilt_deg'], 0)}° (Ausfuehrung)")):
            x = ab[f"{pos}_{nm}"]
            rows.append([f"{lab}, {lab2}", f"{f(x['theta'], 0)}°", f"{f(x['arcmin'][0], 0)}'", f"{f(x['arcmin'][1], 0)}'"])
    rows.append(["Grenze", f"<= {f(B['view_max_tn_deg'], 0)}° (auch TN)", ">= 20'", ">= 16' (ISO 9241-303)"])
    k.tabelle("Touchdisplay: flach oder zum Bediener geneigt (Ablesbarkeit vom Bedienplatz, Rev. 10)",
              ["Fall", "Winkel zur Displaynormalen", "Kennwerte (40 px)", "kleinster Text (24 px)"], rows,
              fuss=f"Rev. 10: Paneltyp (IPS oder TN) unbekannt. Flach laege der Blick sitzend "
                   f"{f(ab['seated_flach']['theta'], 0)}° von der Normalen - fuer TN zu viel. Um {f(D_['tilt_deg'], 0)}° "
                   f"zum Bediener geneigt sind es hoechstens {f(ab['theta_max'], 0)}° (sitzend und stehend), gut fuer beide "
                   f"Paneltypen. Das Display liegt versenkt unter der Deckelplatte, vorn eine Rampe {f(D_['ramp_deg'], 0)}° "
                   f"(flacher als der Blick sitzend, {f(ab['elev_seated'], 0)}°), Druck ohne Stuetzen. Bedienplatz "
                   f"{f(B['dist_edge'], 0)} mm vor der Kastenkante (ANNAHME).")
    k.text("230-V-Verdrahtung nur durch oder unter Abnahme einer Elektrofachkraft; Pruefung nach DIN VDE 0701-0702 "
           "(docs/Elektroschema.md Abschnitt 6). Diese Rechnung ist eine Bemessung, keine Pruefung.")

    # --- Rev. 9: Variante Plug and Play (externes Tischnetzteil, Steuerkasten 40) ---
    from scripts import _plugplay as PPm
    PP = P.PLUGPLAY
    pr = PPm.rechnung()
    lf, Rw = pr["last"], pr["r"]
    k.text("Rev. 9, Variante Plug and Play: Statt Netzteil LRS-350-24, C14 und Haube 28 im Kasten speist ein "
           "fertiges Tischnetzteil (Schutzklasse I, CE) ueber einen Einbau-Stecker in der Rueckwand von Steuerkasten 40. "
           "Im Geraet gibt es keine 230 V mehr. Der Not-Aus-Zwischenstecker auf Platte 33 sitzt vor dem Tischnetzteil. "
           "Elektronik, Deckel 23 mit Display und Steckverbinder zum Ventilator sind gleich (Elektroschema Abschnitt 8).",
           titel="Variante Plug and Play (Rev. 9)")
    k.tabelle(f"Tischnetzteile im Vergleich {Q('MeanWellGST')}", ["", "GST220A24-R7B", "GST280A24-C6P"], [
        ["Nennstrom / Nennleistung", f"{f(P.PSU_VERGLEICH[0]['i'], 1)} A / {f(P.PSU_VERGLEICH[0]['p'], 0)} W",
         f"{f(P.PSU_VERGLEICH[1]['i'], 2)} A / {f(P.PSU_VERGLEICH[1]['p'], 0)} W"],
        ["Last Nennpunkt / pessimistisch / 1,2 n (Probelauf)"] +
        [" / ".join(f"{f(nt['ausl'][k_] * 100, 0)} %" for k_ in ("nenn", "pessimistisch", "ueberdrehzahl")) for nt in pr["netzteile"]],
        ["Ueberlast", "105-135 %, Hiccup", "105-135 %, Hiccup"],
        ["Ueberspannung / Uebertemperatur", "Abschalten / Abschalten, selbst zurueck", "Abschalten / Abschalten, neu einschalten"],
        ["Eingang / Ableitstrom", "C14, Schutzklasse I / 0,75 mA", "C14, Schutzklasse I / 1,5 mA"],
        ["Ausgangsstecker", "4-pol. Mini-DIN (KPPX-4P), 2 x 7,5 A je Pol", "Mini-Fit Jr. 6-pol. (3 Kontakte je Pol)"],
        ["Masse, Gewicht", "210 x 85 x 46 mm, 1,1 kg", "220 x 95 x 46 mm, 1,25 kg"],
        ["Preis (netto/brutto, 12/2026)", f"ca. {f(P.PSU_VERGLEICH[0]['price'][0], 0)} / {f(P.PSU_VERGLEICH[0]['price'][1], 0)} EUR",
         f"ca. {f(P.PSU_VERGLEICH[1]['price'][0], 0)} / {f(P.PSU_VERGLEICH[1]['price'][1], 0)} EUR"],
        ["Eignung", "nein: 1,2 n braucht 119 %", "**ja**"]],
        fuss="Lasten aus Kap. 4 (P_DC Motor) + Steuerung 2 W + Display 1 W. Waehlen: GST280A24-C6P. Bezug in Deutschland "
             "ueber Elektronik-Distributoren (Mean Well, CE, EN 62368-1); Preise schwanken.")
    g280 = pr["netzteile"][1]
    k.nachweis("Tischnetzteil GST280A24: Leistung mit Reserve", "Reicht das Tischnetzteil im Dauerbetrieb mit Reserve "
               "und kurzzeitig fuer den Probelauf mit 1,2 n?") \
        .g('P_"N"', lf["nenn"], "W", "Nennpunkt + Elektronik", 0).g('P_"1,2n"', lf["ueberdrehzahl"], "W", "Probelauf", 0) \
        .g('P_"NT"', PP["p_out"], "W", "GST280A24", 0) \
        .g('T_"voll"', PP["t_full_load_c"], "°C", "Volllast bis", 0, annahme=("Tischnetzteil Volllast bis 40 °C", "aus der Derating-Kurve abgelesen", "Datenblatt-Kurve pruefen, Netzteil frei auf den Tisch legen")) \
        .such("Auslastung") \
        .formel('P_"N"/P_"NT" <= "0,7" , quad P_"1,2n"/P_"NT" <= 1', "MeanWellGST") \
        .ein(f'{v(lf["nenn"], 0, "W")}/{v(PP["p_out"], 0, "W")} = {v(g280["ausl"]["nenn"], 2)} , quad {v(lf["ueberdrehzahl"], 0, "W")}/{v(PP["p_out"], 0, "W")} = {v(g280["ausl"]["ueberdrehzahl"], 2)}') \
        .erg(f'"Auslastung" {v(g280["ausl"]["nenn"] * 100, 0)} " %" ("Dauer") , {v(g280["ausl"]["ueberdrehzahl"] * 100, 0)} " %" ("Probelauf")') \
        .bew("Dauer <= 70 %, Probelauf <= 100 %", g280["ok"],
             "Der Motor laeuft mit Rampe an (Firmware); der Ladestrom der Reglerkondensatoren wird durch die "
             "Anstiegszeit des Netzteils (bis 2 s) begrenzt. Einschaltstrom netzseitig max. 95 A (Kaltstart), "
             "fuer Not-Aus-Zwischenstecker (16 A) und Leitungsschutzschalter B16 unkritisch.")
    fz = pr["fuse"]
    k.nachweis("Sicherung F3 im 24-V-Zweig (Plug and Play)", "Welche Sicherung schuetzt Einbau-Stecker und Leitungen "
               "im Kasten, und warum ueberhaupt eine Sicherung?") \
        .g('I_"max"', pr["i"]["ueberdrehzahl"], "A", "1,2 n bei 24 V - 3 %", 2) \
        .g('I_"Kontakt"', PP["contact_a"], "A", "Mini-Fit Jr. je Kontakt", 1, annahme=("Mini-Fit Jr. 8 A je Kontakt bei 6 Kontakten, 16 AWG", "Molex-Tabelle 9 A bei 2-3 Kontakten, abgemindert", "Datenblatt des gelieferten Stiftkontakts")) \
        .g('I_"OLP"', fz["i_olp"], "A", "135 % Netzteil", 2) \
        .such("Nennstrom I_F") \
        .formel('"1,25" I_"max" <= I_F <= min(3 I_"Kontakt", I_"Kabel", I_"Litze")', "VDE", "Molex") \
        .ein(f'{v(fz["i_min"], 1, "A")} <= I_F <= min({v(fz["i_kontakte"], 0)}, {v(fz["i_kabel"], 0)}, {v(fz["i_litze"], 0)}) "A"') \
        .erg(f'I_F = {v(PP["fuse_a"], 0, "A")} " (Kfz-Flachsicherung ATO, 32 V)"') \
        .bew("Bereich eingehalten", fz["ok"],
             "Begruendung: Das Tischnetzteil (280 W) ist keine leistungsbegrenzte Quelle; seine Ueberlastabschaltung "
             "(105-135 %, Hiccup) schuetzt das Netzteil, nicht die Leitungen im Geraet, und gilt nur fuer genau dieses "
             "Netzteil. F3 legt den hoechsten Strom im Kasten unabhaengig von der Quelle fest (anderes Netzteil, "
             "Labornetzgeraet, Akku), schuetzt Einbau-Stecker, Hebelklemmen und Litzen bei einem Fehler im Regler und "
             "trennt einen Kurzschluss dauerhaft statt im Hiccup weiterzuspeisen. F2 (2 A) bleibt fuer den DC/DC-Zweig.")
    k.nachweis("Spannungsfall und Drehzahlreserve (Plug and Play)", "Wie viel Spannung kommt am Regler an, und reicht "
               "sie fuer 1,2 n?") \
        .g('U_"min"', pr["u_min"], "V", "24 V - 3 % (Datenblatt)", 2) \
        .g('R_"ext"', Rw["extern"], "Ω", "Kabel 1 m 2 x 16 AWG je Pol, Stecker, F3, Litze, Klemmen", 4) \
        .g('I_"max"', pr["i"]["ueberdrehzahl"], "A", "1,2 n", 2) \
        .such("Spannungsfall, Spannung am XT60, groesste Drehzahl") \
        .formel('Delta U = I R_"ext" , quad n_"max" = K_V (a_"max" U_"XT60" - I R_"Motor+Regler+Leitung")', "Molex", "DPower") \
        .ein(f'Delta U = {v(pr["i"]["ueberdrehzahl"], 2, "A")} dot {v(Rw["extern"], 4, "Ω")} = {v(pr["du"]["ueberdrehzahl"], 2, "V")} = {v(pr["du_rel"]["ueberdrehzahl"] * 100, 1, "%")}') \
        .erg(f'U_"XT60" = {v(pr["drehzahl"]["u_xt60"], 2, "V")} , quad n_"max" = {v(pr["drehzahl"]["n_max"], 0, "1/min")} >= {v(pr["drehzahl"]["n_soll"], 0, "1/min")}') \
        .bew("ΔU <= 3 %, n_max >= 1,2 n", pr["du_rel"]["ueberdrehzahl"] <= 0.03 and pr["drehzahl"]["ok"],
             f"Budget-Variante zum Vergleich: AWG 12 vom LRS (24,0 V einstellbar) zur XT60, Spannungsfall "
             f"{f(mn['i'] * MO['r_leitung_ohm'], 2)} V im Nennpunkt.")
    wn_, wp_, wo_ = pr["waerme"]["nenn"], pr["waerme"]["pessimistisch"], pr["waerme"]["ueberdrehzahl"]
    k.nachweis("Erwaermung im Steuerkasten 40 ohne Netzteil und ohne Luefter", "Reicht die natuerliche Konvektion durch "
               "die Schlitze, wenn kein Netzteil-Luefter im Kasten ist?") \
        .g('P_"St"+P_"Disp"', P.ELECTRICS["p_steuerung_w"] + P.DISPLAY["power_w"], "W", "Steuerung + Display", 0) \
        .g('R_"Kasten"', Rw["im_kasten"], "Ω", "Stecker, F3, Litzen, Klemmen", 4) \
        .g('A_"eff"', wn_["a_eff"], "mm²", "Schlitze Boden/Rueckwand/Deckel", 0) \
        .such("Waerme im Kasten, Uebertemperatur, Displaytemperatur") \
        .formel('P = P_"St" + P_"Disp" + I^2 R_"Kasten" = rho c_p c_d A_"eff" sqrt(2 g H Delta T / T) Delta T', "VDI") \
        .ein(f'P = {v(wp_["p_in_box"], 1, "W")} ("pessimistisch") , quad {v(wn_["p_in_box"], 1, "W")} ("Nennpunkt")') \
        .erg(f'Delta T = {v(wp_["dt_nat"], 1, "K")} , quad T_"Disp" = {v(wp_["t_disp"], 1, "°C")}') \
        .bew("ΔT <= 20 K, T_Disp <= 60 °C (Dauerbetrieb)", wp_["ok"] and wn_["ok"],
             f"Probelauf 1,2 n (kurzzeitig): {f(wo_['p_in_box'], 1)} W, +{f(wo_['dt_nat'], 0)} K, Display {f(wo_['t_disp'], 0)} °C. "
             "Die Netzteilverluste (ca. 12 W bei Nennlast) entstehen ausserhalb des Kastens im Tischnetzteil.")
    k.tabelle("Beide Varianten im Vergleich (Elektrik)", ["", "Budget (22 + 28, LRS-350-24)", "Plug and Play (40, GST280A24)"], [
        ["230 V im Geraet", "ja (C14, Klemmen 1-3, Haube 28), Elektrofachkraft", "nein, nur im CE-Tischnetzteil"],
        ["Not-Aus", "Zwischenstecker vor dem Kaltgeraetekabel (Platte 33)", "Zwischenstecker vor dem Tischnetzteil (Platte 33)"],
        ["Sicherungen", f"F1 T 5 A (230 V), F2 2 A", f"F3 {f(PP['fuse_a'], 0)} A (24 V), F2 2 A"],
        ["Hauptleitung", f"AWG 12 ({f(EL['dc_mm2'], 1)} mm²), 2 x 0,25 m", f"Netzteilkabel 2 x 16 AWG je Pol, im Kasten AWG 14 ({f(PP['wire_main_mm2'], 2)} mm²)"],
        ["Spannungsfall bis XT60 (1,2 n)", f"{f(P.POWER_OVERSPEED['p_dc_w'] / 24 * 2 * 0.25 * 0.0052, 2)} V (Netzteil auf 24,0 V eingestellt)", f"{f(pr['du']['ueberdrehzahl'], 2)} V"],
        ["Waerme im Kasten (Nennpunkt)", f"{f(kwn['p_in_box'], 1)} W, Luefter des Netzteils", f"{f(wn_['p_in_box'], 1)} W, nur Schlitze"],
        ["Uebertemperatur Kasten / Display", f"+{f(kwn['dt_fan'], 0)} K / {f(kwn['t_disp'], 0)} °C", f"+{f(wn_['dt_nat'], 0)} K / {f(wn_['t_disp'], 0)} °C"],
        ["Kosten Stromversorgung", "LRS-350-24 + C14 + Haube: ca. 45 EUR", "GST280A24 + Einbau-Stecker + F3: ca. 125 EUR"]])

    # ======================================================================
    k = Kapitel(12, "Werkstoffe und Fertigung")
    why = {
        "SLS": "rotiert (Fliehkraft, Kap. 6): SLS-PA12 nahezu isotrop, keine Schichtgrenzen quer zur Fliehkraft, "
               "gleichmaessige Masse (Auswuchten Kap. 10), Toleranz ISO 2768-f",
        "FDM_PETG": "steht, gering belastet, bis ca. 60 °C (Kap. 8): PETG zaeh und masshaltig, auf dem P2S druckbar",
        "TPU68D": "soll federn (Entkopplung Kap. 10): TPU 68D formstabil und doch weich",
        "PLA": "alternativ PLA (keine Waerme, keine Dauerlast)",
        "PRUEF": "Pruefkoerper: gleiches Verfahren und gleicher Werkstoff wie das gepruefte Teil",
        "GROSS": "groesser als der SLS-Bauraum",
    }
    pruef = {10, 11, 12, 13, 30}
    pla = {9, 19, 25, 26, 31, 32}
    rows = []
    for p in P.PARTS:
        mg = masses.get(p["nr"], {}).get("m_g")
        key = "SLS" if p["process"] == "SLS" else ("TPU68D" if p["material"] == "TPU68D" else "FDM_PETG")
        dims = masses.get(p["nr"], {}).get("dims") or [0, 0, 0]
        grund = why[key]
        if p["nr"] in pruef:
            grund = why["PRUEF"]
        elif p["process"] != "SLS" and max(dims) > P.PRINT_SLS["bbox_max"][0]:
            grund = why["GROSS"] + f" ({f(max(dims), 0)} mm); " + grund
        if p["nr"] in pla:
            grund += "; " + why["PLA"]
        rows.append([P.nr_txt(p["nr"]), p["name"].replace("_", " "), p["process"], p["material"] + (" / PLA" if p["nr"] in pla else ""),
                     p["qty"], f(mg, 1) if mg else "-", grund])
    k.tabelle("Teile, Werkstoff, Verfahren, Begruendung (Massen aus dem Pruefskript)",
              ["Nr", "Teil", "Verf.", "Werkstoff", "Anz.", "m [g]", "Begruendung"], rows,
              fuss=f"FDM: {P.PRINT_FDM['printer']}, Bauraum <= {f(P.PRINT_FDM['part_envelope_max'][0], 0)} mm, Duese {f(P.PRINT_FDM['nozzle_d'], 1)} mm, "
                   f"erste Schicht >= {f(P.PRINT_FDM['min_bed_width'], 1)} mm breit; SLS <= {f(P.PRINT_SLS['bbox_max'][0], 0)} mm, "
                   f"Mindestwand {f(P.PRINT_SLS['min_wall'], 1)} mm. Allgemeintoleranzen {Q('ISO2768')}.",
              breiten="nr")
    # Rev. 10 Nachtrag: Dichtnut mit 45-Grad-Dach (Variante fuer die Veroeffentlichung, scripts/varianten_export.py)
    from scripts import varianten_export as VEm
    vr = VEm.rechnung()
    SD = P.SEAL_DACH
    v1 = vr[0]
    k.nachweis("Dichtnut stuetzfrei: 45-Grad-Dach statt flacher Decke (Variante, Rev. 10 Nachtrag)",
               "Dichtet das Band 5 x 3 auch in einer Nut mit Dach, die beim Drucken nach unten offen liegt?") \
        .g("b x h", 5.0, "mm", "Band 5 x 3 (Moosgummi)", 0).g('h_"W"', SD["wall_d"], "mm", "senkrechte Wand", 1) \
        .g('c_"min"', SD["c_min"] * 100, "%", "dichtet ab", 0, annahme=("Moosgummi dichtet ab 20 % Verpressung, bis 70 %", "Herstellerbereich, geschlossenzellig")) \
        .such("Verpressung ueber die Bandbreite, Breite der Dichtringe") \
        .formel('h(x) = min(h_"W" + (b_"N"/2 - abs(x)) tan 45 "°", t - s_"min") , quad c(x) = (3 - h(x))/3', "Bericht") \
        .ein(f'"01:" h_"max" = {v(v1["prof"]["top"], 2, "mm")} ("Spitzdach") , quad "16:" h_"max" = {v(vr[1]["prof"]["top"], 2, "mm")} ("gestutzt, Bruecke" {v(vr[1]["prof"]["bridge"], 1, "mm")})') \
        .erg(f'c_"Rand" = {v(v1["mitte"]["c_max"] * 100, 0)} "%" ("verrutscht" {v(v1["schief"]["c_max"] * 100, 0)} "%") , quad '
             f'"Ring je Seite" >= {v(min(min(x["schief"]["w_ring"]) for x in vr), 2, "mm")}') \
        .bew(f"c <= {f(SD['c_max'] * 100, 0)} %, Ring >= {f(SD['w_ring_min'], 2)} mm je Seite", all(x["ok"] for x in vr),
             "Nach unten offene Dichtnuten: Einlaufmodul 01 vorn (freigegeben, bleibt flach; Variante nur fuer den Nachbau) "
             "und Aderkrone 16. Die flache Nut verpresst das Band ueberall 50 %, die Dachnut an beiden Raendern bis 58 % "
             "und dichtet als zwei geschlossene Ringe. Dateien: varianten/dichtnut_dach/.")

    # ======================================================================
    # Rev. 7: Austrittsdiffusor
    au = R.get("austritt")
    if au:
        AD, AR, SA, MS, LA = P.AUSTRITTSDIFFUSOR, P.ANSCHLUSSRING, P.DIFFUSORSATTEL, P.MANSCHETTE, P.AUSTRITT
        k = Kapitel(13, "Austrittsdiffusor (Rev. 7)",
                    "Hinter dem unveraenderten Schutzgitter 09 gewinnt ein Diffusor Ø161 -> Ø220 (2θ = 12°) einen Teil "
                    "des Staudrucks am Auslass zurueck (A1 der Messeinrichtung). Der Anschlussring 34 sitzt mit den "
                    "Gitterschrauben auf dem Ventilator; der Diffusor (35/36) steht auf eigenen Saetteln (37/38) und "
                    "beruehrt den Ventilator nicht: den Spalt zwischen Stutzen und Muffe ueberbrueckt eine lose "
                    "Silikonmanschette.")
        rg = au["rg"]
        res = au["res"]
        r_k0, r_k7 = res["wk|None"], res[f"wk|{AD['eta']}"]
        q_op = r_k7["q"]
        k.nachweis("Rueckgewinn des Austrittsdiffusors",
                   "Wie viel Druck gewinnt der Diffusor zurueck, und wie tief ist der Unterdruck hinter dem Gitter?") \
            .g("Q", q_op, "m³/s", "Betriebspunkt Windkanal mit Diffusor (unten)", 3) \
            .g("q_1", rg["q1"], "Pa", "Staudruck am Gitteraustritt Ø150", 0) \
            .g('A_"aus"/A_"ein"', rg["ar"], "", f"Kegel Ø{f(AD['d_in'], 0)} -> Ø{f(AD['d_out'], 0)}, 2θ = {f(AD['two_theta'], 0)}°", 2) \
            .g('eta_D', AD["eta"], "", "Rueckgewinnungsgrad des Kegels", 2,
               annahme=("Rueckgewinnungsgrad des Austrittsdiffusors 0,70 (Nabennachlauf, Gitter davor)",
                        "Sovran/Klomp: sauberer Zulauf ca. 0,8; Messeinrichtung ANNAHME 30",
                        "Austrittsdiffusor: Geschwindigkeit in der Messstrecke mit und ohne Diffusor messen (Rueckgewinnungsgrad)")) \
            .such("statischer Anstieg (= Minderung des Anlagenbedarfs), Unterdruck am Gitter und am Diffusoreintritt") \
            .formel('Delta p_"Stufe" = 2 q sigma (1 - sigma) , quad Delta p_"Kegel" = eta_D (1 - (A_"ein"/A_"aus")^2) q_"ein" , quad p_"Gitter" = -(Delta p_"Stufen" + Delta p_"Kegel")',
                    "Idelchik", "SovranKlomp") \
            .ein(f'Delta p_"Stufen" = {v(rg["dp_stufen"], 1, "Pa")} , quad Delta p_"Kegel" = {v(rg["cp"], 3)} dot {v(rg["q3"], 1, "Pa")} = {v(rg["stat"] - rg["dp_stufen"], 1, "Pa")}') \
            .erg(f'Delta p_"Gewinn" = {v(rg["gewinn"], 0, "Pa")} , quad p_"Gitter" = {v(rg["p_gitter"], 0, "Pa")} , quad p_"ein" = {v(rg["p_ein"], 0, "Pa")}') \
            .bew("informativ", None,
                 f"Die Stufen Ø150 -> Ø155,2 -> Ø161 (Stutzen, Versatzreserve) gewinnen selbst {f(rg['dp_stufen'], 0)} Pa "
                 f"und kosten {f(rg['verlust_stufen'], 1)} Pa. Ohne Diffusor geht q_1 ganz verloren; mit Diffusor bleiben "
                 f"q_aus = {f(rg['q4'], 0)} Pa und {f(rg['verlust'], 0)} Pa Diffusorverlust.")
        rows = []
        lbl = dict(kanal="Vorgabe-Anlage 250 Pa", wk="Windkanal-Modell (Kap. 2)", frei="ohne Kanal (Einlaufschutz)")
        for kind in ("wk", "kanal", "frei"):
            for eta in ("None",) + tuple(str(e) for e in AD["eta_range"]):
                r = res[f"{kind}|{eta}"]
                rows.append([lbl[kind] if eta == "None" else "", "ohne" if eta == "None" else f"η_D {f(float(eta), 1)}",
                             f(r["phi"], 3), f(r["q"] * 1e3, 0), f(r["dp"], 0), f(r["inc"], 1), f(r["v_mess"], 1),
                             f(r["p_welle"], 0)])
        k.tabelle("Betriebspunkte bei Nenndrehzahl mit und ohne Austrittsdiffusor (Empfindlichkeit η_D)",
                  ["Anlage", "Diffusor", "φ", "Q [l/s]", "Δp_t [Pa]", "Fehlanstr. [°]", "v_Mess [m/s]", "P_Welle [W]"], rows,
                  fuss=f"Kennfeld Kap. 5, gueltig φ {f(au['valid'][0], 2)}-{f(au['valid'][1], 2)}: alle Punkte darin. "
                       f"η_D = 0: Kegel abgeloest, es bleiben nur die Stufen. Der Diffusor senkt den Anlagenbedarf, "
                       f"φ steigt; die Fehlanstroemung wird leicht negativ (weiter weg vom Abriss), Leistung und Strom sinken.")
        tol = au["tol"]
        k.nachweis("Spalt Stutzen / Muffe (beruehrungsfrei)",
                   "Reicht der Spalt von 3 mm, damit Ventilator und Diffusor sich nie beruehren?") \
            .g('s_r', AD["gap_r"], "mm", "Spalt radial (CAD)", 1) \
            .g('f_"Daempfer"', sw["sag"], "mm", "Einfederung Ventilator (Kap. 10)", 2) \
            .g('f_"1,2"', au["sag_thin"], "mm", "Einfederung bei Daempferwand 1,2 mm (Steifigkeit ~ t³)", 2) \
            .g('t_i', au["s_al"], "mm", "Unterlegplatte/2 " + f(tol["unterlegplatte"], 1) + ", Setzen " + f(tol["setzen"], 1)
               + ", Betrieb " + f(tol["betrieb"], 2) + ", Sattel " + f(tol["sattel"], 1) + ", Druck " + f(tol["druck"], 1), 2,
               annahme=("Toleranzen am Uebergang: Setzen 0,3 mm, Rundheit Druck 0,3 mm, Betrieb = Anlaufmoment + 0,1 mm",
                        "Pruefring 10 (Rundheit), Kap. 10 (Verschiebung unter Moment)")) \
            .such("Toleranzkette ausgerichtet (Summe) und nicht nachgestellt (RSS mit f_1,2)") \
            .formel('s_r >= sum t_i , quad s_r >= sqrt(f_"1,2"^2 + sum t_i^2)', "Konvention") \
            .ein(f'{v(AD["gap_r"], 1, "mm")} >= {v(au["s_al"], 2, "mm")} , quad {v(AD["gap_r"], 1, "mm")} >= {v(au["s_un"], 2, "mm")}') \
            .erg(f'"Reserve" {v(AD["gap_r"] - max(au["s_al"], au["s_un"]), 2, "mm")}') \
            .bew("s_r >= Kette", AD["gap_r"] >= max(au["s_al"], au["s_un"]),
                 f"Axial {f(AD['gap_ax'], 1)} mm >= {f(au['ax_need'], 1)} mm (Schub, Waermedehnung 361 mm x 20 K, Stellen). "
                 f"Diffusoreintritt Ø{f(AD['d_in'], 0)} gegen Stutzen Ø{f(2 * LA['r_st_i'], 1)}: {f(au['margin'], 2)} mm Reserve, "
                 "auch beim groessten Versatz keine Kante gegen den Strom. Nach dem Aufstellen mit Unterlegplatten "
                 "ausrichten (Spalt rundum gleich, Montageanleitung).")
        ms, mu_ = sw["manschette"], sw["manschette_up"]
        k.nachweis("Manschette: Steifigkeit und Unterdruck",
                   "Ueberbrueckt die Manschette die Daempfer, und zieht der Unterdruck sie in den Strom?") \
            .g("t", P.COUPLING["skin_t"], "mm", "Silikon 40 Shore A (Rest der Hautplatte)", 1) \
            .g("E", P.COUPLING["skin_e_mpa"], "MPa", "Gent, wie die Haut (Kap. 10)", 2) \
            .g("c", ms["c"], "mm", "Sehne zwischen Wulst und Muffe", 1) \
            .g("s", ms["s"], "mm", f"Bogen = Sehne + {f(MS['slack'], 0)} mm (lose Schlaufe)", 1) \
            .g("p", ms["p"], "Pa", "Unterdruck am Gitter bei 1,1·Q (Reserve)", 0) \
            .such("Steifigkeit axial/quer, Durchbiegung, Beuldruck der Schlaufe") \
            .formel('D = (E t^3)/(12(1-nu^2)) , quad k = (12 D)/s^3 dot 2 pi R , quad w = (p s^4)/(384 D) , quad p_"kr" = (3 D)/rho^3',
                    "Roark", "Timoshenko") \
            .ein(f'D = {v(ms["D"], 3, "N mm")} , quad R = {v(ms["R"], 1, "mm")} , quad rho = {v(ms["rho"], 1, "mm")}') \
            .erg(f'k_"ax" = {v(ms["k_ax"], 2, "N/mm")} , quad k_"quer" = {v(ms["k_rad"], 2, "N/mm")} , quad w = {v(ms["w"], 2, "mm")} , quad S_"Beul" = {v(ms["sf_beul"], 0)}') \
            .bew("k_ax <= 10, k_quer <= 1 N/mm (Antwort 3.5); S_Beul >= 3", mu_["k_ax"] <= 10 and mu_["k_rad"] <= 1 and ms["sf_beul"] >= 3,
                 f"Obere Schaetzung (dynamisch x {f(P.COUPLING['skin_dyn_factor'], 1)}) {f(mu_['k_ax'], 2)} / {f(mu_['k_rad'], 2)} N/mm, "
                 "weniger als 1 % der Kupplungshaut. Die Schlaufe liegt ausserhalb des Stutzens; selbst eingedrueckt laege "
                 f"sie auf dem Stutzen, nie im Strom ({f(AR['overlap'], 0)} mm Ueberdeckung). Rev. 10: zwei Bogenteile "
                 f"(Kegelmantel-Abwicklung, Breite {f(au['w_strip'], 1)} mm, Sehne aussen {f(au['l_strip'], 0)} mm) aus dem Rest der "
                 "Platte, Stoesse ueberlappt und mit Sil-Poxy verklebt; dicht, solange beide Kabelbinder sitzen.")
        from scripts import _manschette as MZ
        zs = MZ.zuschnitt()
        bl = MZ.belegung(zs)
        k.nachweis("Manschette: Zuschnitt als Kegelmantel-Abwicklung (Rev. 10)",
                   "Welcher Kreisbogenring passt auf Stutzen (34) und Muffe (35) ohne Falten unter den Kabelbindern?") \
            .g("a", zs["a"], "mm", "Mittelflaeche am Stutzen (r_st + t/2)", 1) \
            .g("b", zs["b"], "mm", "Mittelflaeche an der Muffe (r_mu + t/2)", 1) \
            .g("l", zs["l_tc"], "mm", "Abstand der Binderzonen entlang des Streifens (mit Schlaufe +5 mm)", 1) \
            .g("B", zs["w"], "mm", "Streifenbreite", 1) \
            .such("Oeffnungswinkel, Radien, Winkel je Haelfte") \
            .formel('theta = 2 pi (b - a)/l , quad R_a = a l/(b - a) , quad R_i = R_a - e , quad R_o = R_i + B , quad '
                    'phi = theta/2 + Delta s/R_i', "Bericht") \
            .ein(f'theta = 2 pi dot {v(zs["b"] - zs["a"], 1, "mm")}/{v(zs["l_tc"], 1, "mm")} = {v(zs["theta_deg"], 2)} "°" , '
                 f'quad R_a = {v(zs["R_a"], 1, "mm")}') \
            .erg(f'R_i = {v(zs["ri"], 1, "mm")} , quad R_o = {v(zs["ro"], 1, "mm")} , quad phi = {v(zs["phi_deg"], 2)} "°"') \
            .bew("Umfang passt in beiden Binderzonen", max(abs(zs["edge_st"]), abs(zs["edge_mu"])) <= 7.0 and bl["ok"],
                 f"e = {f(zs['e_st'], 1)} mm vom Rand bis zur Mitte der Binderzone. An den Raendern bleiben "
                 f"{f(abs(zs['edge_st']), 1)} mm (gedehnt bzw. ueberzaehlig), der gerade Streifen hatte {f(zs['straight_excess'], 0)} mm "
                 f"Falten am Stutzen. Der Scheitel der Schlaufe wird um {f(zs['strain_top'] * 100, 0)} % gedehnt (Silikon 40 Shore A, "
                 f"Umfangskraft ca. {f(P.COUPLING['skin_e_mpa'] * zs['strain_top'] * P.COUPLING['skin_t'], 2)} N/mm, vernachlaessigbar). "
                 f"Beide Teile verschachtelt {f(bl['w_arcs'], 0)} x {f(bl['h_arcs'], 0)} mm, daneben {bl['n_haut']} Hautstreifen "
                 "auf der Platte 500 x 500. Schablone: docs/pdf/Manschette_Schablone.pdf.")
        f_n, f_u = max(sw["nom"]["f"]), max(sw["up"]["f"])
        k.nachweis("Zusatzmasse auf den Daempfern",
                   "Was aendern Anschlussring und halbe Manschette an Eigenfrequenzen und Lastverteilung?") \
            .g('m_"R"', au["m_ring"], "g", "Anschlussring 34 (CAD)", 0) \
            .g('m_"M"', au["m_manschette_halb"], "g", "halbe Manschette", 0) \
            .g("m", sw["m"], "kg", "abgestuetzte Masse neu (Kap. 10)", 2) \
            .such("hoechste Eigenfrequenz, Schwerpunkt gegen Daempfermitte, Lastanteil vorn") \
            .formel('"Starrkoerpermodell wie Kap. 10, mit Manschettenfeder"', "Bericht") \
            .ein(f'z_S = {v(sw["cg"][2], 1, "mm")} , quad z_"Daempfer" = {v(P.STAND["damper_z_center"], 1, "mm")}') \
            .erg(f'f_"max" = {v(f_n, 1, "Hz")} ("obere Schaetzung" {v(f_u, 1, "Hz")}) , quad "vorn" {v(sw["share_front"] * 100, 0, "%")}') \
            .bew("f_max nominal < 30 Hz, |z_S - z_D| <= 5 mm, Lastanteil 40-60 %",
                 f_n < 30 and abs(sw["cg"][2] - P.STAND["damper_z_center"]) <= 5 and 0.4 <= sw["share_front"] <= 0.6,
                 "Kippen, Rutschen und Daempferspannung des Geraets sind in Kap. 10 mit der neuen Masse gerechnet "
                 f"(Gitterschrauben M3 x 12: Einschraubtiefe {f(au['eng'], 1)} mm statt {f(au['eng0'], 1)} mm).")
        k.text(f"Der Kuehlstrom (Kap. 8) wird hinter dem Leitrad entnommen und hinter der Schaufelwurzel zurueckgegeben; "
               f"beide Stellen liegen in der Stufe vor dem Gitter. Der Unterdruck hinter dem Gitter ({f(rg['p_gitter'], 0)} Pa) "
               f"senkt den Druck an Ein- und Austritt gleich und aendert den Kuehlstrom nicht. Mit dem hoeheren φ steigt "
               f"der Hutzenanteil (~ C_a²) um den Faktor {f(au['kf'], 2)}, die Fliehkraftpumpe bleibt; die Verlustleistung "
               f"sinkt mit der Wellenleistung ({f(r_k0['p_welle'], 0)} -> {f(r_k7['p_welle'], 0)} W im Windkanal). "
               "Ungedichtete gedruckte Fugen hinter dem Rotor (Gitterflansch, Anschlussring) lassen bei 0,05 mm Spalt "
               f"nur {f(au['q_leak'] * 1e3, 4)} l/s durch. Der Fingerschutz bleibt das unveraenderte Gitter 09 "
               f"(Schlitz 12 mm, Abstand zum Rotor >= 100 mm {Q('ISO13857')}); Ring und Diffusor liegen stromab.",
               "Kuehlstrom, Dichtheit, Fingerschutz")
        df = sw["diffusor"]
        k.nachweis("Diffusor auf den Saetteln: Kippen und Anstossen",
                   "Steht der Diffusor sicher, auch wenn jemand im Vorbeigehen dagegen stoesst?") \
            .g("m", df["m"], "kg", "Diffusor, Saettel, Fuesse, halbe Manschette", 2) \
            .g('a', df["d_min"] * 1000, "mm", "kleinster Hebel Schwerpunkt -> Kippkante", 0) \
            .g('h_S', df["h_cg"] * 1000, "mm", "Schwerpunkt ueber dem Tisch", 0) \
            .g("F", MS["bump_n"], "N", "Anstossen am hoechsten Punkt", 0,
               annahme=("Anstossen beim Vorbeigehen: 50 N waagerecht am hoechsten Punkt", "wie die waagerechte Last am Not-Aus (Rev. 6)")) \
            .g('h_F', df["h_top"] * 1000, "mm", "hoechster Punkt (Austritt)", 0) \
            .g('F_Z', MS["clamp_n"], "N", "Haltekraft je Zwinge", 0,
               annahme=("Haltekraft einer kleinen Schraubzwinge 100 N", "handfest; kleine Zwingen 300-1000 N")) \
            .such("Kippwinkel, Kipp- und Rutschkraft ohne Zwingen, Zwingenkraft fuer F") \
            .formel('tan alpha = a/h_S , quad F_"Kipp" = (m g a)/h_F , quad N_Z = (F h_F - m g a)/(2 b)', "Gross") \
            .ein(f'alpha = {v(df["tilt_deg"], 0, "°")} , quad F_"Kipp" = {v(df["f_tip"], 1, "N")} , quad F_"Rutsch" = {v(df["f_slide"], 1, "N")}') \
            .erg(f'N_Z = {v(df["n_clamp"], 0, "N")} , quad S_Z = {v(df["sf_clamp"], 1)} , quad S_"Rutsch" = {v(df["sf_slide_clamped"], 1)}') \
            .bew("alpha >= 10°; mit Zwingen S_Z >= 2, S_Rutsch >= 1,5", df["tilt_deg"] >= 10 and df["sf_clamp"] >= 2 and df["sf_slide_clamped"] >= 1.5,
                 f"Ohne Befestigung kippt der leichte Diffusor schon bei {f(df['f_tip'], 1)} N: jeder Sattel hat deshalb "
                 "zwei Laschen mit Langloch Ø4,5 an den Aussenecken hinten (Zwinge von der Tischkante, Klebepad oder "
                 f"Holzschrauben auf eine Grundplatte). Die Langloecher liegen ab x = {f(au['x_lug'], 1)} mm am Rand des "
                 f"Diffusorumrisses (r <= {f(au['r_lug'], 1)} mm): ueber der Zwingenbacke sind {f(au['h_free'], 0)} mm frei, "
                 f"auch wenn der Austritt bis {f(au['ueber'], 0)} mm ueber die Tischkante ragt. Der Tisch ist die feste Seite, "
                 "die Daempfer werden nicht ueberbrueckt. Kippt er trotzdem, reisst die Manschette am Stutzen ab; der "
                 "Ventilator bleibt stehen.")

    # ======================================================================
    k = Kapitel(14, "Adapter fuer gekaufte Antriebe und Warnschild (Rev. 9)",
                "Parametrischer Adapter (adapter/windkanal_adapter.scad) zwischen Kanal (Ø150) und gekauftem Antrieb; "
                "Abschaetzung der Geschwindigkeit in der Messstrecke je Preset. Warnschild Berstgefahr (Teil 41).")
    import json as _js
    erg_p = ROOT / "adapter" / "ergebnis.json"
    ad = _js.loads(erg_p.read_text()) if erg_p.exists() else []
    if ad:
        kk = ad[0]["k_kanal"]
        k_un = kk + P.RHO_LUFT / 2 / (math.pi * 0.075 ** 2) ** 2
        k.nachweis("Zulaessige Geschwindigkeit mit fremdem Antrieb", "Wie schnell darf ein staerkerer Antrieb die "
                   "Messstrecke durchstroemen, ohne Kanal und Kupplung ueber den Auslegungs-Unterdruck zu belasten?") \
            .g('k_"Kanal"', kk, "Pa s²/m⁶", "Kanalverluste / Q² (Kap. 2)", 0) \
            .g('p_"zul"', P.COUPLING["p_design_pa"], "Pa", "Unterdruck-Auslegung Kupplung/Haut", 0) \
            .g('A_"Mess"', 0.01, "m²", "100 x 100 mm", 3) \
            .such("groesster Volumenstrom und Geschwindigkeit") \
            .formel('p_"stat" = (k_"Kanal" + rho/(2 A_150^2)) Q^2 <= p_"zul" , quad v = Q/A_"Mess"', "Barlow", "Idelchik") \
            .ein(f'Q_"zul" = sqrt({v(P.COUPLING["p_design_pa"], 0, "Pa")}/{v(k_un, 0, "Pa s²/m⁶")}) = {v(math.sqrt(P.COUPLING["p_design_pa"] / k_un), 3, "m³/s")}') \
            .erg(f'v_"zul" = {v(ad[0]["v_zul"], 1, "m/s")}') \
            .bew("Antriebe darueber drosseln", True, "Gilt fuer alle Presets; EDF ab 80 mm erreichen mehr und muessen "
                 "gedrosselt werden (Tabelle).")
        k.tabelle("Presets: Geometrie und erreichbare Geschwindigkeit (Spanne der Kennlinien-Annahmen)",
                  ["Preset", "Halbwinkel", "Hoehe", "v Messstrecke", "Unterdruck", "Bewertung"],
                  [[e["name"].replace("Lueft", "Lüft"), f"{f(e['halbwinkel'], 1)}° (<= {f(e['grenze'], 0)}°)", f"{f(e['hoehe'], 0)} mm",
                    f"{f(e['v'][0], 1)}-{f(e['v'][1], 1)} m/s", f"{f(e['unterdruck'][0], 0)}-{f(e['unterdruck'][1], 0)} Pa",
                    "drosseln auf <= " + f(e['v_zul'], 0) + " m/s" if e["begrenzen"] else "ok"] for e in ad],
                  fuss="Antriebskennlinie als Gerade p0 (1 - Q/Q0), Werte adapter/antriebe.json (ANNAHME aus typischen "
                       "Datenblaettern, EDF aus Schub und Duesenflaeche). Rohrmasse nach " + Q("EN1506") + ". Halbwinkel "
                       "begrenzt: Erweiterung <= 6° (ablösefrei, " + Q("SovranKlomp") + "), Verengung <= 30° (Verlust "
                       "klein, FDM-Ueberhang < 45°).")
        k.annahme("Kennlinien gekaufter Antriebe als Gerade mit Spanne", "typische Datenblattwerte; eigenes Datenblatt eintragen")
    WS, CH = P.WARNSCHILD, P.CONTAINMENT_HAND
    r_b = CH["id"] / 2 + CH["t"] + WS["tape_t"]
    eps = (WS["t"] / 2) / (r_b + WS["t"] / 2)
    k.nachweis("Warnschild 41: Biegen auf das Containmentblech", "Kann das flach gedruckte Schild ohne bleibende "
               "Verformung auf das Blech geklebt werden?") \
        .g("t", WS["t"], "mm", "Grundplatte", 1).g("R", r_b, "mm", "Blech + Klebeband", 1) \
        .g('epsilon_"zul"', 0.02, "", "PETG elastisch (ANNAHME ca. 2 %)", 2) \
        .such("Randfaserdehnung") \
        .formel('epsilon = (t/2)/(R + t/2)', "Gross") \
        .ein(f'epsilon = {v(WS["t"] / 2, 2, "mm")}/{v(r_b + WS["t"] / 2, 1, "mm")}') \
        .erg(f'epsilon = {v(eps * 100, 2, "%")}') \
        .bew("ε <= 1 % (Reserve 2)", eps <= 0.01, "Schrift 0,6 mm erhaben liegt aussen und wird gedehnt, nicht gestaucht; "
             "das Schaumklebeband (VHB 1,1 mm) gleicht Restspannung und Unebenheit aus.")

    # ======================================================================
    k = Kapitel(15, "Pruefergebnisse",
                "Ergebnis von scripts/pruefskript.py an den erzeugten Bauteilen und der Baugruppe "
                "(out/pruefergebnis.json) und Messwerte am gedruckten Pruefkoerper.")
    ok_n = sum(1 for c in R["summary"] if c["ok"])
    k.tabelle(f"Pruefskript {Q('Pruefskript')}: {ok_n}/{len(R['summary'])} bestanden", ["Nr", "Pruefung", "Ergebnis", "OK"],
              [[i + 1, c["name"], c["detail"], "ja" if c["ok"] else "NEIN"] for i, c in enumerate(R["summary"])], breiten="pruef")
    k.tabelle("Messwerte Pruefring 10 (PETG, ohne Vorhalt gedruckt)", ["Groesse", "Messung", "Bewertung"], [
        ["Innendurchmesser (6 x, 30°-Raster)", " / ".join(f(d) for d in PM["d"]) + " mm",
         f"Mittel {f(Bd['mean'], 2)} mm (−{f(150 - Bd['mean'], 2)}), Spanne {f(Bd['span'], 2)} mm -> Vorhalt +{f(P.FDM_BORE_COMP, 2)} mm"],
        ["Hoehe", f"{f(PM['h'], 1)} mm", "Soll 15,0 mm"],
        ["Wand", f"{f(PM['wall'][0], 2)}-{f(PM['wall'][1], 2)} mm", "Soll 4,0 mm (4 Wandlinien)"],
        ["Wand an der Naht innen / aussen", f"{f(PM['seam_wall_in'], 2)} / {f(PM['seam_wall_out'], 2)} mm", "Nahtwulst ca. 0,18 mm -> abschaben"],
    ])
    k.tabelle("Explosionsansicht", ["Groesse", "Wert"], [
        ["Stellungen / Schnitttests", f"{R['explosion']['n_samples']} / {R['explosion']['n_bool']}"],
        ["Durchdringungen", str(R["explosion"]["collisions"])], ["kleinster Abstand bei 100 %", f"{f(R['explosion']['min_gap'], 1)} mm"]])

    # ======================================================================
    from scripts import _stator_heck as SHT
    TT = P.STATOR_TEILUNG
    rc = SHT.rechnung()
    k = Kapitel(17, "Teilung des Stator-Heckmoduls in 06A und 06B (Rev. 11)",
                "06 wird an der Hinterkante der Leitschaufeln geteilt, damit beide Teile ohne Stuetzen druckbar sind: "
                "06A (Statorstueck) und 06B (Heckstueck) liegen jeweils mit der Trennebene auf dem Bett. Weil dann beide "
                "Fuegeflaechen Bettflaechen sind, kann keine einen angeformten Bund tragen (der Rest der Flaeche finge "
                "in der Luft an). Zentriert wird deshalb ueber ein eingelegtes Teil: Zentrierhuelse 06D in Senkungen "
                "mit 45-Grad-Grund in beiden Naben. Sie legt auch den Mantel fest (Nabe und Mantel sind je Teil ein Druck); "
                "ein zweiter Zentrierring am Mantel wuerde nur ueberbestimmen. Am Mantel sitzen statt eines Flansches ein "
                "schmaler Dichtring und 6 Schraubenaugen, damit die Masse auf den Daempfern nicht steigt.")
    ins = R.get("insel", {})
    if ins:
        k.tabelle("Inselpruefung und Ueberhaenge flacher als 45 Grad (Pruefskript 1b, alle FDM-Teile)",
                  ["Nr", "Teil", "Inseln", "Ueberh. > 8 mm", "kurz (max)", "Stuetzen"],
                  [[n, d["name"].replace("_", " "), len(d["inseln"]), len(d["kritisch"]),
                    f"{d['n_kurz']} ({f(d['kurz_max'], 1)} mm)" if d["n_kurz"] else "-", d["erlaubt"] or "nein"]
                   for n, d in ins.items()],
                  fuss="Insel: Flaeche einer Schicht ohne Ueberdeckung mit der Schicht darunter (beginnt in der Luft). "
                       "Ueberhang: Unterseite flacher als 45 Grad, nicht auf dem Bett; Spannweite = groesster Inkreis "
                       "der Draufsicht. Kurz: Scheitel waagerechter Bohrungen, Bruecken ueber Senkungen/Nuten bis 8 mm.")
    sch = R.get("schichten", {})
    if sch:
        k.tabelle("Schichtschnitte alle 0,2 mm und geschlossene Hohlraeume (Pruefskript 1c, alle Druckteile)",
                  ["Nr", "Teil", "Status", "Zuwachs > 0,4 / kritisch", "groesste freie Weite", "Hohlraeume"],
                  [[n, d.get("png", "").split("_")[1] if d.get("png") else "", d["status"][:12],
                    f"{len(d['zuwachs'])} / {d['kritisch']}",
                    f(max((z['weite'] for z in d["zuwachs"]), default=0.0), 1) + " mm",
                    ", ".join(f"{f(h['volumen'] / 1000, 1)} cm³" for h in d["hohlraeume"]) or "-"] for n, d in sch.items()],
                  fuss="Neues Material ausserhalb der um 0,4 mm erweiterten Schicht darunter; freie Weite = groesster "
                       "Abstand zur tragenden Schicht, kritisch > 4 mm (Bruecke 8 mm). Hohlraum = Volumenkoerper mit mehr als "
                       "einer Huelle. Freigegebene und gedruckte Teile werden nur gemeldet. Schnittbilder: out/schnitte/.")
    rb_ = rc["rib"]
    k.nachweis("Kabelstrebe 06B auf dem Bett, Verblockung hinter dem Leitrad",
               "Platte 17 wurde zurueckgezogen: Die Strebenunterseite lag fast waagerecht 12-16 mm ueber dem Bett und war "
               "nur an Nabe und Mantel (46 mm auseinander) getragen. Wie viel kostet eine Rippe bis aufs Bett?") \
        .g('h_"R"', rb_["z_nase"], "mm", "Trennebene bis Strebennase (mit 45-Grad-Keil)", 1) \
        .g('t_"Bett"', rb_["t_bett"], "mm", "4 Bahnen", 1) \
        .g('c_a', rb_["ca"], "m/s", "Q / Ringflaeche hinter dem Leitrad", 1) \
        .g('c_w', 1.0, "", "stumpfe Vorderkante", 1, annahme=("Widerstandsbeiwert der stumpfen Rippenvorderkante 1,0, Reibung c_f 0,005",
                                                                "ebene Platte quer angestroemt; vorsichtig", None)) \
        .such("Druckverlust der Rippe") \
        .formel('Delta p = (c_w t_"Bett" h + c_f 2 h_"R" h) q / A_"Ring"', "Eck") \
        .erg(f'Delta p = {v(rb_["dp"], 1, "Pa")} = {v(rb_["dp_rel"] * 100, 1)} % "von" Delta p_t') \
        .bew("<= 1 % des Auslegungsdrucks", rb_["dp_rel"] <= 0.01,
             f"Die Rippe ist duenner als die Strebe ({f(rb_['blockage_rib'] * 100, 1)} % gegen {f(rb_['blockage_strut'] * 100, 1)} % "
             f"des Umfangs) und liegt mittig zwischen zwei Leitschaufeln: Die groesste Verblockung bleibt die der Strebe. "
             f"Flanken {f(rb_['flanke_min'], 0)} Grad (steiler als 45). Kabelkanal unveraendert. Der Stuetzkegel unter dem "
             f"Gitterflansch hat statt des Hohlraums eine nach hinten offene Tasche (kein geschlossener Hohlraum). Kanalbohrung 06B mit Vorhalt 0,25 (D13): Stufe "
             f"zu 06A +{f(rc['stufe_comp'], 2)} mm (nach aussen), zum Gitter 09 -{f(rc['stufe_comp'], 2)} mm, gegen "
             f"{f(rc['delta'], 1)} mm Grenzschicht vernachlaessigbar.")
    k.nachweis("Lage der Trennebene", "Wo endet die hinterste Schaufel, und wie lang wird die Verlaengerung?") \
        .g('z_"HK,max"', SHT.ZS - min(SHT.te_ext_len()), "mm", "Profilschnitte, ab Stator-Stirn", 2) \
        .g('z_"T"', SHT.ZS, "mm", "params.STATOR_TEILUNG", 1) \
        .such("Verlaengerung je Schnitt (Nabe ... Spitze)") \
        .formel('Delta z_i = z_"T" - z_"HK",i') \
        .erg('Delta z = ' + " ; ".join(v(e, 1) for e in SHT.te_ext_len()) + ' "mm"') \
        .bew("<= 5 mm, Streifen in Abstroemrichtung kappa_2 (Dicke = Hinterkante)", max(SHT.te_ext_len()) <= 5.0,
             "Der Streifen verlaengert die Skelettlinie gerade; Minderumlenkung eher kleiner, Verluste vernachlaessigbar.")
    k.nachweis("Rundlauf und Versatz an der Trennstelle", "Wie weit koennen 06B und 06A gegeneinander versetzt sein, und "
               "beruehrt das das Spitzenspiel?") \
        .g('s_"Huelse"', TT["sleeve_clear"], "mm", "radial je Senkung", 2) \
        .g('e_"Lage"', TT["pos_tol"], "mm", "Senkung zum Mantel im selben Druck (wie Kap. 9)", 2) \
        .g('delta_"GS"', rc["delta"], "mm", "turbulente Grenzschicht, x = " + f(rc["x"] * 1000, 0) + " mm", 1) \
        .such("Stufe in der Kanalwand, Mittenversatz Heckkegel") \
        .formel('e_"max" = 2 s + 2 e_"Lage" , quad e_"RSS" = sqrt(2 s^2 + 2 e_"Lage"^2) , quad '
                'delta = 0.37 x "Re"_x^(-0.2)', "Schlichting") \
        .ein(f'e_"Mantel" = 2 dot {v(TT["sleeve_clear"], 2)} + 2 dot {v(TT["pos_tol"], 2)} = {v(rc["e_shell"], 2, "mm")} , quad '
             f'"Re"_x = {v(rc["re_x"], 0)}') \
        .erg(f'e_"Mantel" = {v(rc["e_shell"], 2, "mm")} quad ("RSS" {v(rc["e_shell_rss"], 2, "mm")}) , quad '
             f'e_"Nabe" = {v(rc["e_hub"], 2, "mm")}') \
        .bew("Stufe <= δ/5 (nur eine Zentrierstelle, keine Ueberbestimmung)", rc["e_shell"] <= rc["delta"] / 5,
             "Motorsitz (Tasche Motoradapter) und Vorderflansch liegen beide in 06A wie bisher in 06: die Kette Motorachse - "
             "Einlaufmodul - Spitzenspiel (Kap. 9) ist von der Teilung nicht beruehrt. 06B traegt nur Heckkegel und Gitter.")
    k.nachweis("Lastpfad und Schrauben der Fuegestellen", "Halten Mantel- und Nabenstoss das Anfahrmoment des Motors "
               "und den Schub, auch wenn (unguenstig) alles ueber die Nabe ginge?") \
        .g('M_"Ausl"', rc["m_d"], "Nm", "Wellenleistung/ω", 3).g('M_"max"', rc["m_max"], "Nm", "k_t (I_Dauer - I_0)", 2) \
        .g('F_"ax"', rc["f_ax_max"], "N", "Schub bei Leerlaufdrehzahl", 1) \
        .g('M_A', TT["m_a_nm"], "Nm", "", 1, annahme=("Anzugsmoment M3 in Einsatz/Mutter 0,4 Nm", "Heatset-Hersteller 0,3-0,5 Nm")) \
        .g('mu', TT["mu"], "", "", 2, annahme=("Haftreibung PETG/PETG 0,25; Restvorspannung 50 % (Mantel) / 30 % (Gewindestange, 72 mm PETG)",
                                               "Setzen und Kriechen des Kunststoffs, vorsichtig")) \
        .such("Vorspannkraft, Reibmoment, Sicherheiten") \
        .formel('F_V = M_A/(0.2 d) , quad T_R = n mu F_"V,Rest" r , quad S = T_R / M_"max"', "VDI2230") \
        .ein(f'F_V = {v(rc["f_v0"], 0, "N")} ; quad "Mantel:" 6 dot {v(TT["mu"], 2)} dot {v(rc["f_v"], 0)} dot {v(TT["pcd"] / 2000, 3)} ; quad '
             f'"Nabe:" 3 dot {v(TT["mu"], 2)} dot {v(rc["f_vs"], 0)} dot {v(TT["rod_r"] / 1000, 3)}') \
        .erg(f'T_"R,Mantel" = {v(rc["t_shell"], 1, "Nm")} (S = {v(rc["s_shell"], 0)}) , quad T_"R,Nabe" = {v(rc["t_hub"], 2, "Nm")} '
             f'(S = {v(rc["s_hub"], 1)}) , quad F_V / F_"Auszug" = {v(rc["f_v0"], 0)}/{v(TT["f_aus_n"], 0)}') \
        .bew("S >= 2; Einsatz-Auszug >= 1,25-fach ueber F_V", rc["s_shell"] >= 2 and rc["s_hub"] >= 2 and rc["s_aus"] >= 1.25,
             f"Im Betrieb ist das Drehmoment am Stator fast null (Leitrad nimmt den Drall, Motor stuetzt ab - beides in 06A). "
             f"Gleitet der Nabenstoss doch, traegt jede Stange {f(rc['f_shear_rod'], 1)} N auf Abscherung (τ = {f(rc['tau_rod'], 1)} MPa) "
             f"und Lochleibung {f(rc['p_loch'], 2)} MPa; Druck in der Nabenwand {f(rc['sig_hub'], 1)} MPa. Schub {f(rc['f_ax_max'], 1)} N "
             f"und Dichtband {f(rc['f_seal'], 0)} N ({f(rc['f_seal_per'], 0)} N je Schraube) sind klein gegen F_V.")
    k.annahme("Auszugkraft Gewindeeinsatz M3 x 5,7 in PETG 1000 N", "Herstellerangaben 1-2 kN",
              "06A: einen Einsatz zur Probe setzen und Schraube mit 0,4 Nm anziehen (dreht nicht durch)")
    k.tabelle("Fuegeteile 06A/06B", ["Stelle", "Teil / Mass", "Begruendung"], [
        ["Mantelstoss", f"6 x M3x{TT['screw_len']:.0f} ISO 4762 (Kopf 06B), Einsaetze M3 x 5,7 in 06A, Lochkreis {f(TT['pcd'], 0)}",
         "Kopf von hinten zugaenglich; Einschraubtiefe 6 mm"],
        ["Dichtung", f"Band 5 x 3 in Dachnut 06A, r {f(SHT.seal_radii()[0], 2)}-{f(SHT.seal_radii()[1], 2)}",
         f"c_max {f(rc['seal']['c_max'] * 100, 0)} %, Ringe {f(rc['seal']['w_ring'][0], 2)}/{f(rc['seal']['w_ring'][1], 2)} mm"],
        ["Mantelstoss Form", f"Dichtring bis r {f(TT['land_r'], 0)} ({f(TT['t_land_a'], 0)} / {f(TT['t_land_b'], 0)} mm), "
         f"6 Augen {f(TT['boss_w'], 0)} mm breit ({f(TT['t_a'], 0)} / {f(TT['t_b'], 0)} mm)",
         "kein Vollflansch: Masse 06A+06B wie bisher 06 (Daempfer, Einfederung)"],
        ["Zentrierung", f"06D Huelse Ø{f(2 * SHT.sleeve_dims()[1], 1)}/Ø{f(2 * SHT.sleeve_dims()[0], 1)} x {f(SHT.sleeve_dims()[2], 1)}",
         f"Kabeldurchgang Ø{f(2 * SHT.sleeve_dims()[0], 0)} >= Fenster Motoradapter Ø{f(P.MOTOR_ADAPTER['window_d'], 0)}"],
        ["Nabenstoss", f"3 x Gewindestange M3 x {math.ceil(rc['rod_len']):.0f} DIN 976-1, Einsatz 06A, Scheibe + Mutter in Senkung 06B",
         "Mutter von hinten (vor dem Heckkegel) zugaenglich"],
    ])
    # ======================================================================
    LR_ = P.LAUFRAD
    nn_ = LRR["nn"]
    k = Kapitel(18, "Einteiliges Laufrad 03 (Rev. 11)",
                "Pruefstueck 13 (SLS PA12) zeigte am Schwalbenschwanz trichterfoermiges Spiel (gesamt 0,10-0,18 mm am "
                "geschlossenen, 0,33-0,40 mm am offenen Ende, Fuss kippelt) und Nutlippen, die sich schon unter Handkraft "
                "1,2-1,3 mm aufbiegen lassen - weniger als die Fliehkraft einer Schaufel. Das Laufrad ist deshalb ab Rev. 11 "
                "ein SLS-Teil: Nabe + 9 Schaufeln mit Wurzelkehle r " + f(LR_["fillet_r"], 1) + " mm, Nabe mit 9 Taschen "
                "nach hinten offen (Entpulvern), Anschluss Rotoradapter 05 und Spinner 02 unveraendert. 04 entfaellt; "
                "Pruefstuecke 12/13 bleiben als Lehre. Drehzahlen: n " + f(nn_["n"], 0) + ", Gasgrenze (Leerlauf bei "
                "groesster Gasstellung) " + f(nn_["gas"], 0) + ", 1,2 n " + f(nn_["n12"], 0) + ", Durchgehen des Reglers "
                "(voll ausgesteuert, ohne Last, Netzteil +10 %) " + f(nn_["durch"], 0) + " 1/min.")
    k.annahme("Durchgehen: Leerlaufdrehzahl k_V · U bei Netzteil am oberen Trimmende (LRS-350-24: 26,4 V)",
              "Datenblatt Mean Well LRS-350-24 (Einstellbereich ±10 %); GST280A24 fest 24 V -> 7680 1/min",
              "Trimmpoti am Netzteil auf 24,0 V pruefen und versiegeln")
    rows18 = []
    for key, lab in (("n", "n"), ("gas", "Gasgrenze"), ("n12", "1,2 n"), ("durch", "Durchgehen")):
        fz = LRR["fest"][key]
        for r in fz["rows"]:
            rows18.append([lab, f(fz["n"], 0), r["name"], f(r["sigma"], 2), f(r["sf"], 1)])
    k.tabelle("Festigkeit je Drehzahl (Fliehkraft + Gaskraft ~ n², Kerbfaktor an der Kehle)",
              ["Fall", "n [1/min]", "Stelle", "σ [MPa]", "S"], rows18,
              fuss=f"Gefordert S >= 4 bei 1,2 n und an der Gasgrenze, S >= 2 beim Durchgehen. Berstdrehzahl (S = 1, σ ~ n²): "
                   f"Schaufel ca. {f(LRR['berst']['schaufel'], 0)}, Nabe ca. {f(LRR['berst']['nabe'], 0)} 1/min.")
    fd = LRR["fest"]["durch"]
    k.nachweis("Festigkeit beim Durchgehen des Reglers", "Haelt das Laufrad die hoechste Drehzahl, die der Motor ohne "
               "Last erreichen kann?") \
        .g("n", nn_["durch"], "1/min", "k_V 320 · 26,4 V", 0).g('R_m', mat["rm_mpa"], "MPa", "PA 2200", 0) \
        .such("kleinste Sicherheit") \
        .formel('S = R_m / sigma_"max"', "Gross") \
        .ein(f'sigma_"max" = {v(max(r["sigma"] for r in fd["rows"]), 2, "MPa")}') \
        .erg(f'S = {v(fd["sf_min"], 1)} quad ("Gasgrenze:" {v(LRR["fest"]["gas"]["sf_min"], 1)}, "1,2 n:" {v(LRR["fest"]["n12"]["sf_min"], 1)})') \
        .bew(">= 2 (Durchgehen), >= 4 (Gasgrenze, 1,2 n)", fd["sf_min"] >= 2 and LRR["fest"]["gas"]["sf_min"] >= 4
             and LRR["fest"]["n12"]["sf_min"] >= 4, "")
    uw = LRR["unwucht"]
    k.nachweis("Unwucht aus der SLS-Streuung", "Wie gross ist die Unwucht des einteiligen Laufrads vor dem Auswuchten?") \
        .g('t', LR_["sls_tol"], "mm", "Prozessstreuung, gleichverteilt (σ = t/√3)", 2) \
        .g('A_"S"', cwl["A_surf"], "mm²", "Oberflaeche einer Schaufel (CAD)", 0) \
        .g('e', LR_["ecc_bore"], "mm", "", 2, annahme=("Lage Schaufelkranz zur Bohrung im selben SLS-Teil 0,05 mm", "ein Baujob")) \
        .such("U vor dem Auswuchten, Ausgleichsmasse") \
        .formel('U_"S" = sqrt(Z) sqrt((Delta m r_"S")^2 + (m_"S" sigma)^2) , quad Delta m = rho A_"S" sigma , quad '
                'U_"E" = m_"L" (e + sigma) , quad U = sqrt(U_"S"^2 + U_"E"^2)', "ISO21940") \
        .ein(f'Delta m = {v(uw["dm"], 3, "g")} , quad U_"S" = {v(uw["U_b"], 1, "g mm")} , quad U_"E" = {v(uw["U_e"], 1, "g mm")}') \
        .erg(f'U = {v(uw["U"], 1, "g mm")} = {v(uw["ratio"], 0)} U_"zul" , quad m_"Ausgl" = {v(uw["m_korr"], 2, "g")} "bei r" {v(uw["r_korr"], 1, "mm")}') \
        .bew(f"Ausgleich <= {f(LR_['m_korr_max_g'], 0)} g", uw["m_korr"] <= LR_["m_korr_max_g"],
             "Auswuchten bleibt Pflicht (Montageanleitung Abschnitt 5); das einteilige Teil streut nicht mehr als die 9 "
             "Einzelschaufeln, die Masse ist nur besser verteilt.")
    eg = LRR["eigen"]
    et = eg["tab"]
    k.tabelle("Eigenfrequenzen einer Schaufel (Balken eingespannt an der Nabe, Fliehkraftversteifung)",
              ["Drehzahl [1/min]", "1. Schlag [Hz]", "2. Schlag [Hz]", "1. Schwenk [Hz]"],
              [[f(et[kk]["n"], 0), f(et[kk]["schlag"][0], 0), f(et[kk]["schlag"][1], 0), f(et[kk]["schwenk"][0], 0)]
               for kk in ("0", "n", "n12", "durch")],
              fuss=f"E = {f(LR_['e_betrieb_mpa'], 0)} MPa (PA12 bei ca. 40 °C, ANNAHME; ±20 % E -> ±10 % f). Querschnitte aus "
                   f"den Auslegungsprofilen; Wurzelkehle und Nabe starr (Frequenzen eher etwas zu hoch).")
    k.annahme("E-Modul PA12 bei Betriebstemperatur 1400 MPa (23 °C: 1650)", "Abfall von E mit der Temperatur bei PA12",
              "Klopftest an einer Schaufel des gelieferten Laufrads (Handy-App), 1. Schlag gegen Tabelle")
    kr = ", ".join(f"{c['mode']} / {c['k']}. Ordnung bei {f(c['n'], 0)} 1/min" for c in eg["kreuz"])
    k.nachweis("Resonanzen (Campbell-Diagramm)", "Welche Erregerordnungen schneiden die Eigenformen im Drehzahlbereich, "
               "und sind sie kritisch?") \
        .g("Z_\"Leit\"", P.Z_STATOR, "", "Leitschaufeln hinter dem Laufrad", 0) \
        .such("Kreuzungen, Abstand 1. Schlag zur 2. Ordnung") \
        .formel('f_"Err" = k n/60 , quad f(n)^2 = f_0^2 + c n^2 quad "(Southwell)"', "Gross") \
        .ein(f'"Kreuzungen:" "{kr}"') \
        .erg(f'"Abstand 1. Schlag / 2. Ordnung bis Durchgehen" >= {v(eg["abstand_2"] * 100, 0)} %') \
        .bew(">= 10 %; Ordnung 13 nicht zwischen 0,5 n und Gasgrenze", eg["ok"],
             "Die 3. und 4. Ordnung (nur Ungleichfoermigkeit der Zustroemung aus dem glatten Einlauf) schneiden den 1. Schlag "
             "im Drehzahlbereich; sie sind schwach erregt und werden durchfahren. Inbetriebnahme: Hochlauf langsam, ADXL345 "
             "beobachten; bei Ausschlag die Drehzahl dort nicht stationaer fahren.")
    sp = LRR["spiel"]
    Bd_, bo_ = sp["Bd"], sp["bo"]
    k.tabelle("Spitzenspiel: Beitraege mit der gemessenen Bohrung 01 (radial)", ["Beitrag", "Seite", "radial [mm]"],
              [[t[0], t[2], f(t[1], 3)] for t in sp["terms"]]
              + [["Summe arithmetisch / quadratisch (RSS)", "", f"{f(sp['s_ar'], 3)} / {f(sp['s_q'], 3)}"],
                 ["Wachstum bei n kurz / Kriechen (Dauer) / Durchgehen", "Laufrad",
                  f"{f(sp['g_n'], 3)} / {f(sp['g_kr'], 3)} / {f(sp['g_d'], 3)}"],
                 ["Nahtwulst, falls nicht abgeschabt (Pruefring 10)", "Gehaeuse", f(Bd_["seam"], 3)]],
              fuss="Bohrung 01 auf Rotorhoehe gemessen: " + " / ".join(f(x, 2) for x in bo_["d"])
                   + " mm (je 60 Grad). Fit d(t) = D_0 + a cos 2t + b sin 2t: D_0 = " + f(bo_["D0"], 2) + ", Ovalitaet "
                   + f(bo_["oval"], 3) + " mm (kleinster Ø " + f(bo_["d_min"], 3) + "). Spitzenradius ±0,1 aus Pruefstueck 13.")
    k.tabelle("Spitzenspiel je Spitzendurchmesser (0,05-mm-Raster)",
              ["d_Spitze [mm]", "nominal", "RSS", "arithm.", "Durchgehen", "Naht: RSS / arithm.", "Ziele erfuellt"],
              [[f(t["d_tip"], 2), f(t["nom"], 3), f(t["rss"], 3), f(t["worst"], 3), f(t["worst_d"], 3),
                f"{f(t['rss_seam'], 2)} / {f(t['worst_d_seam'], 2)}", "ja" if t["ok"] else "nein"] for t in sp["tab"]],
              fuss="Ziele: kleinstes Spiel (RSS) >= " + f(LR_["spiel_min_ziel"], 2) + " mm, unguenstigster Fall beim Durchgehen "
                   "> 0 (Nahtwulst abgeschabt), nominal ca. " + f(LR_["spiel_nom_ziel"], 2) + " mm; gewaehlt der groesste "
                   "Durchmesser, der alle Ziele erfuellt (kleinster Spaltverlust).")
    k.nachweis("Spitzenspiel mit gemessener Bohrung 01, Festlegung des Spitzendurchmessers",
               "Welcher Spitzendurchmesser des einteiligen Laufrads ergibt mit der gemessenen Bohrung, der SLS-Toleranz, dem "
               "Rundlauf und dem Kriechen nominal ca. 0,7 mm und kleinstes Spiel >= 0,44 mm?") \
        .g('D_0', bo_["D0"], "mm", "Bohrung 01 gemessen, Mittel", 2) \
        .g('D_"min"', bo_["d_min"], "mm", "Ovalitaet aus 3 Durchmessern (Fit)", 3) \
        .g('t_"SLS"', LR_["sls_tol"], "mm", "Spitzenradius ±0,1 (Pruefstueck 13)", 2) \
        .g('s_"Zapfen"', (P.NABE["bore_d"] - LR_["sls_bohrung_schrumpf"] - (P.ROTOR_ADAPTER["hub_interface_d"]
                                                                         - P.ROTOR_ADAPTER["bore_clearance"])), "mm",
           "Spiel Zapfen 05 / Bohrung 03 im Ø", 2, annahme=("SLS-Bohrung 03 faellt 0,1 mm kleiner aus als gezeichnet (30,2 -> 30,1)",
                                                         "untere Grenze der ueblichen 0,1-0,2 mm: groesstes Spiel, ungunstig",
                                                         "Bohrung 03 und Zapfen 05 beim Wareneingang messen")) \
        .g('E_"Kriech"', LR_["e_kriech_mpa"], "MPa", "", 0, annahme=("Kriechmodul PA12 bei 40 °C, 1000 h, niedrige Spannung 500 MPa (ca. 30 % von E)", "kein Datenblattwert fuer SLS-PA12 gefunden; vorsichtig", "Spitzendurchmesser nach 10 h Betrieb nachmessen")) \
        .such("Spitzendurchmesser d_Sp, Spiel nominal, kleinstes Spiel (RSS, arithmetisch)") \
        .formel('delta_"nom" = (D_0 - d_"Sp")/2 , quad delta_"RSS" = delta_"nom" - Delta r_"Kriech" - sqrt(sum t_i^2) , quad '
                'delta_"min" = delta_"nom" - Delta r - sum t_i', "Gross") \
        .ein(f'd_"Sp" = {v(sp["d_tip"], 2, "mm")} , quad sum t_i = {v(sp["s_ar"], 3, "mm")} , quad sqrt(sum t_i^2) = {v(sp["s_q"], 3, "mm")}') \
        .erg(f'delta_"nom" = {v(sp["nom"], 3, "mm")} , quad delta_"RSS" = {v(sp["rss"], 3, "mm")} , quad delta_"min" = {v(sp["worst"], 2, "mm")} , quad "Durchgehen" {v(sp["worst_d"], 2, "mm")}') \
        .bew(f"RSS >= {f(LR_['spiel_min_ziel'], 2)} mm, unguenstigster Fall > 0, groesster Durchmesser im Raster",
             sp["ok"] and sp["d_wahl"] is not None and abs(sp["d_wahl"] - sp["d_tip"]) < 1e-6,
             f"Festgelegt d_Sp = {f(sp['d_tip'], 2)} mm (Auslegung bisher {f(P.D_TIP_BLADE, 2)}: RSS {f(sp['auslegung']['rss'], 3)} mm, "
             f"Ziel verfehlt). Nur die Gehaeusebeitraege (vergleichbar mit Kap. 9): {f(sp['geh'], 2)} mm. Mit stehen gebliebenem "
             f"Nahtwulst arithmetisch {f(sp['worst_d_seam'], 2)} mm: Wulst in 01 abschaben ist Pflicht, Fuehlerlehre 0,20 mm "
             f"muss bei der Inbetriebnahme ueberall durchgehen. Schrumpfvorhalt fuer kuenftige Drucke der Kanalbohrung: "
             f"{f(bo_['comp_neu'], 2)} mm statt {f(P.FDM_BORE_COMP, 2)} mm im Ø (Bericht 24.5).")
    ct = LRR["cont"]
    k.tabelle("Containment: Bruchstuecke des einteiligen Laufrads (Blech 1,0 mm, Durchstanzen d = 10 mm: "
              + f(ct["cap_b"], 1) + " J)", ["Bruchstueck", "m [g]", "E bei 1,2 n [J]", "E Durchgehen [J]", "Faktor 1,2 n / Durchgehen"], [
        ["Schaufel ueber der Kehle", f(cwl["m_b1"] * 1000, 2), f(ct["E"]["n12"]["E_b"], 2), f(ct["E"]["durch"]["E_b"], 2),
         f"{f(ct['cap_b'] / ct['E']['n12']['E_b'], 1)} / {f(ct['cap_b'] / ct['E']['durch']['E_b'], 1)}"],
        ["Schaufel mit Nabenhaut (massgebend)", f(ct["m_seg"] * 1000, 2), f(ct["E"]["n12"]["E_seg"], 2), f(ct["E"]["durch"]["E_seg"], 2),
         f"{f(ct['cap_b'] / ct['E']['n12']['E_seg'], 1)} / {f(ct['cap_b'] / ct['E']['durch']['E_seg'], 1)}"],
        ["Drittel (nur informativ, setzt Nabenbersten voraus)", f(ct["m3"] * 1000, 1), f(ct["E"]["n12"]["E_3"], 1), f(ct["E"]["durch"]["E_3"], 1),
         f"{f(ct['cap_b'] / ct['E']['n12']['E_3'], 1)} / {f(ct['cap_b'] / ct['E']['durch']['E_3'], 1)}"],
    ], fuss=f"Drittel: Translation des Schwerpunkts (r {f(ct['r3'], 1)} mm) + Eigendrehung. Die Nabe birst rechnerisch erst bei "
            f"ca. {f(LRR['berst']['nabe'], 0)} 1/min ({f(LRR['berst']['nabe'] / nn_['durch'], 1)}-fache Durchgehdrehzahl); "
            f"gefordert Faktor >= {f(ct['sf_min'], 0)} bei 1,2 n und >= {f(ct['sf_durch'], 0)} beim Durchgehen.")
    ko = LRR["kosten"]
    k.tabelle("Kosten grob (keine Anfrage, nichts bestellt)", ["Teil", "Volumen", "Huelle", "Schaetzung"], [
        ["03 Laufrad SLS PA12", f"{f(ko['v_cm3'], 1)} cm³", f"{f(ko['bbox'][0], 0)} x {f(ko['bbox'][1], 0)} x {f(ko['bbox'][2], 0)} mm",
         f"ca. {f(ko['lo'], 0)} bis {f(ko['hi'], 0)} EUR"]],
              fuss="ANNAHME 0,4 bis 1,5 EUR/cm³, mindestens 30 EUR je Teil (oeffentliche Preisbeispiele von SLS-Dienstleistern; "
                   "Xometry-Sofortangebot mit der STEP-Datei einholen). Entfallen: 9 Schaufeln 04 und die alte Nabe 03.")

    # ======================================================================
    k = Kapitel(16, "Offene Punkte und Annahmen",
                "Alle in diesem Dokument verwendeten ANNAHMEN (automatisch gesammelt) und was noch gemessen "
                "werden muss.")
    k.tabelle("Noch durch Messung zu bestaetigen", ["Kap.", "Was / wie"],
              [[o["kap"], o["text"]] for o in sorted(OFFEN + [
                  dict(kap=4, text="Motor: axiale Lage von Flash-Anschluss und Reverse-Schalter am Mantel des Reglerteils (Klaerungsliste A3)"),
                  dict(kap=11, text="Kaufteile: C14-Wand im Pruefteil 30 (B1), Lage ESP32-Modul auf der Platine (B5a), Hoehe DC/DC (B6a); Display: Querabstand der Loecher, Glas (C2)"),
                  dict(kap=11, text="Plug and Play: Ausschnitt und Wanddicke Einbau-Stecker Mini-Fit Jr. 39-01-2066, Stiftkontakt 16 AWG, "
                                    "Kastentemperatur ohne Luefter im Dauerlauf messen"),
                  dict(kap=14, text="Adapter: Gehaeuse-Ø des eigenen EDF bzw. Stutzen des Rohrventilators messen, Kennlinie eintragen")],
                  key=lambda o: o["kap"])])
    k.tabelle("Verzeichnis der Annahmen", ["Kap.", "Annahme", "Begruendung"],
              [[a["kap"], a["text"], a["grund"]] for a in sorted(ANNAHMEN, key=lambda a: a["kap"])])

    return dict(curve=[dict(q=c["q"], dp=c["dp"], valid=c["valid"]) for c in curve],
                anlage=dict(vorgabe=[[c["q"], dpd * (c["q"] / Qd) ** 2] for c in curve],
                            kanal=[[c["q"], k_an * c["q"] ** 2] for c in curve],
                            frei=[[c["q"], SIM.system_dp(c["q"], "frei")] for c in curve]),
                ok_n=ok_n, n_checks=len(R["summary"]))


SYMBOLE = [
    ("Q", "Volumenstrom", "m³/s"), ("Δp_t", "Totaldruckerhoehung", "Pa"), ("q", "Staudruck ρc²/2", "Pa"),
    ("ρ", "Luftdichte", "kg/m³"), ("ν", "kinematische Viskositaet", "m²/s"), ("ζ", "Verlustbeiwert", "-"),
    ("λ", "Rohrreibungszahl", "-"), ("Re", "Reynoldszahl", "-"), ("n", "Drehzahl", "1/min"),
    ("ω", "Winkelgeschwindigkeit", "1/s"), ("U", "Umfangsgeschwindigkeit", "m/s"), ("C_a, C_u", "Axial-, Umfangskomponente absolut", "m/s"),
    ("W", "Relativgeschwindigkeit", "m/s"), ("β, α", "Stroemungswinkel relativ / absolut (zur Achse)", "°"),
    ("κ1, κ2", "Metallwinkel Ein-/Austritt", "°"), ("ξ", "Staffelungswinkel", "°"), ("θ", "Woelbungswinkel", "°"),
    ("δ", "Minderumlenkung bzw. Spitzenspiel", "° / mm"), ("σ", "Solidity c/t bzw. Schnelllaufzahl", "-"),
    ("c", "Sehnenlaenge", "mm"), ("D", "Diffusionszahl nach Lieblein bzw. Durchmesser", "- / mm"),
    ("F", "Starrkoerperanteil des Dralls", "-"), ("w", "spezifische Stufenarbeit", "J/kg"),
    ("φ", "Lieferzahl", "-"), ("ψ", "Druckzahl", "-"), ("η", "Wirkungsgrad", "-"), ("P", "Leistung", "W"),
    ("M", "Drehmoment", "N·m"), ("K_V", "Drehzahlkonstante", "1/(min·V)"), ("K_t", "Momentkonstante", "N·m/A"),
    ("I, U, R", "Strom, Spannung, Widerstand", "A, V, Ω"), ("F", "Kraft", "N"), ("σ, τ", "Normal-, Schubspannung", "MPa"),
    ("R_m", "Zugfestigkeit", "MPa"), ("S", "Sicherheitsfaktor", "-"), ("E", "Elastizitaetsmodul bzw. Energie", "MPa / J"),
    ("G", "Auswuchtguete", "mm/s"), ("U_zul", "zulaessige Restunwucht", "g·mm"), ("f", "Frequenz", "Hz"),
    ("ΔT", "Erwaermung", "K"), ("c_p", "spez. Waermekapazitaet", "J/(kg·K)"),
]


def git_info():
    def run(*a):
        try:
            return subprocess.run(a, cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        except Exception:
            return ""
    commit = run("git", "rev-parse", "--short", "HEAD") or "unbekannt"
    dirty = bool(run("git", "status", "--porcelain", "--", "params", "scripts"))
    return commit, dirty


def main():
    import typst
    if not RESULTS.exists():
        raise SystemExit("out/pruefergebnis.json fehlt: zuerst scripts/pruefskript.py ausfuehren")
    R = json.loads(RESULTS.read_text())
    ph = params_hash()
    if R.get("params_hash") != ph:
        raise SystemExit(f"out/pruefergebnis.json gehoert zu einer anderen Parameterdatei "
                         f"({R.get('params_hash')} != {ph}): Pruefskript erneut ausfuehren")
    extra = build(R)
    commit, dirty = git_info()
    data = dict(
        revision=P.REVISION, revision_label=P.REVISION_LABEL, commit=commit,
        commit_text=commit + (" + Aenderungen" if dirty else ""),
        datum=datetime.date.today().strftime("%d.%m.%Y"), params_hash=ph,
        kapitel=sorted(KAPITEL, key=lambda kk: kk["nr"]), symbole=[list(s) for s in SYMBOLE],
        quellen=[[k_, QUELLEN_LISTE[k_]] for k_ in QUELLEN_LISTE if k_ in QUELLEN],
        diagramm=extra, ok_n=extra["ok_n"], n_checks=extra["n_checks"],
        auslegung=dict(q=P.Q_DESIGN, dp=P.DP_T_DESIGN, n=P.N_RPM_DESIGN),
    )
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    (SRC_DIR / "daten.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    out = PDF_DIR / f"Berechnungen_Rev{P.REVISION}.pdf"
    typst.compile(str(SRC_DIR / "berechnungen.typ"), output=str(out), root=str(SRC_DIR))
    shutil.copyfile(out, PDF_DIR / "Berechnungen_aktuell.pdf")
    n_nw = sum(1 for kk in KAPITEL for b in kk["bloecke"] if b["typ"] == "nachweis")
    n_fail = sum(1 for kk in KAPITEL for b in kk["bloecke"] if b["typ"] == "nachweis" and b["ok"] is False)
    print(f"Berechnungen: {n_nw} Nachweise ({n_fail} nicht erfuellt), {len(ANNAHMEN)} Annahmen -> "
          f"{out.relative_to(ROOT)}, Berechnungen_aktuell.pdf (Parameter {ph}, Commit {data['commit_text']})")
    return n_fail == 0


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

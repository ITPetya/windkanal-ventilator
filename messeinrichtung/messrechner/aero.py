# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Vergleichsrechnung: XFOIL, sonst eigenes Panelverfahren.

Reihenfolge nach `docs/Konzept.md` 10.6:

1. **XFOIL** (Drela/Youngren) als Unterprozess, wenn vorhanden. Es ist
   ein Panelverfahren mit gekoppelter integraler Grenzschicht und
   e^N-Umschlag und damit das einzige der beiden Verfahren, das bei
   Re 5e4 bis 1e5 einen brauchbaren Widerstand liefert.
2. **Rückfallebene**: ein eigenes Panelverfahren nach Hess und Smith
   (konstante Quellbelegung je Panel plus eine umlaufende Wirbelstärke,
   Kutta-Bedingung an der Hinterkante). Es liefert c_l und c_m ohne
   Reibung und **kein** c_d. Das ist deutlich gekennzeichnet
   (`quelle = "panel"`, `cd = None`).
3. Für den **Simulationsbetrieb** gibt es zusätzlich ein grobes
   Ersatzmodell für Abriss und Widerstand (`ersatzpolare`). Es ist
   ausdrücklich keine Vorhersage, sondern erzeugt plausible Zahlen,
   damit Ablauf, Auswertung und Oberfläche ohne Hardware prüfbar sind.
   Jeder damit erzeugte Datensatz trägt `simulation: true`.

Ehrlich dazu, wie im Konzept: XFOIL ist bei diesen Reynoldszahlen
bekannt optimistisch (zu kleines c_d, zu großes c_l,max) und rechnet
den Abriss nicht verlässlich. Die Rechnung ist Vergleich und
Plausibilitätsprüfung, nicht Wahrheit.
"""

import math
import os
import shutil
import subprocess
import tempfile


# ---------------------------------------------------------------- Geometrie

def naca4(bezeichnung="0012", n=120):
    """Koordinaten eines NACA-4-Ziffern-Profils, Hinterkante geschlossen.

    Rückgabe: Liste (x, y) im Uhrzeigersinn ab Hinterkante oben
    (Reihenfolge wie in einer .dat-Datei nach Selig).
    """
    m = int(bezeichnung[0]) / 100.0
    p = int(bezeichnung[1]) / 10.0
    t = int(bezeichnung[2:]) / 100.0

    def dicke(x):
        return 5 * t * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
                        + 0.2843 * x ** 3 - 0.1036 * x ** 4)

    def woelbung(x):
        if p <= 0.0 or m <= 0.0:
            return 0.0, 0.0
        if x < p:
            return m / p ** 2 * (2 * p * x - x ** 2), 2 * m / p ** 2 * (p - x)
        return (m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x ** 2),
                2 * m / (1 - p) ** 2 * (p - x))

    oben, unten = [], []
    for i in range(n // 2 + 1):
        beta = math.pi * i / (n // 2)
        x = 0.5 * (1 - math.cos(beta))
        yt = dicke(x)
        yc, dyc = woelbung(x)
        th = math.atan(dyc)
        oben.append((x - yt * math.sin(th), yc + yt * math.cos(th)))
        unten.append((x + yt * math.sin(th), yc - yt * math.cos(th)))
    return list(reversed(oben)) + unten[1:]


def lies_dat(pfad):
    """Profilkoordinaten aus einer .dat-Datei (Selig- oder Lednicer-Form)."""
    roh = []
    for zeile in open(pfad, encoding="utf-8", errors="ignore"):
        teile = zeile.replace(",", " ").split()
        if len(teile) < 2:
            continue
        try:
            x, y = float(teile[0]), float(teile[1])
        except ValueError:
            continue
        if abs(x) > 1.5 or abs(y) > 1.5:      # Lednicer-Kopfzeile
            continue
        roh.append((x, y))
    if len(roh) < 20:
        raise ValueError(f"{pfad}: zu wenige Koordinaten")
    return roh


def dicke_rel(punkte):
    """Größte relative Dicke eines Profils."""
    oben = [p for p in punkte if p[1] >= 0]
    unten = [p for p in punkte if p[1] < 0]
    if not oben or not unten:
        return 0.0
    d = 0.0
    for x, y in oben:
        nah = min(unten, key=lambda q: abs(q[0] - x))
        d = max(d, y - nah[1])
    return d


# --------------------------------------------------------------- Panelverfahren

def _loese(a, b):
    """Gauß-Elimination mit Spaltenpivot; a wird verändert."""
    n = len(b)
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        if abs(a[p][i]) < 1e-14:
            raise ValueError("Gleichungssystem singulär")
        a[i], a[p] = a[p], a[i]
        b[i], b[p] = b[p], b[i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            if f == 0.0:
                continue
            for c in range(i, n):
                a[r][c] -= f * a[i][c]
            b[r] -= f * b[i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = b[i] - sum(a[i][c] * x[c] for c in range(i + 1, n))
        x[i] = s / a[i][i]
    return x


def panel(punkte, alpha_grad):
    """Reibungsfreies Panelverfahren nach Hess und Smith.

    Rückgabe: (cl, cm_c4, cp_je_panel, x_mitte). Ohne Grenzschicht,
    also **kein** c_d und kein Abriss.
    """
    a = math.radians(alpha_grad)
    # Das Verfahren braucht die Punkte im Uhrzeigersinn (Hinterkante,
    # Unterseite, Nase, Oberseite, Hinterkante); dann zeigt die Normale
    # (-sin t, cos t) nach aussen. Eine Selig-Datei laeuft andersherum.
    flaeche = sum(punkte[i][0] * punkte[i + 1][1] - punkte[i + 1][0] * punkte[i][1]
                  for i in range(len(punkte) - 1))
    if flaeche > 0.0:
        punkte = list(reversed(punkte))
    xs = [p[0] for p in punkte]
    ys = [p[1] for p in punkte]
    n = len(punkte) - 1
    # Panelgeometrie
    mx, my, laenge, sin_t, cos_t = [], [], [], [], []
    for i in range(n):
        dx, dy = xs[i + 1] - xs[i], ys[i + 1] - ys[i]
        s = math.hypot(dx, dy)
        if s < 1e-12:
            raise ValueError("Panel mit Länge 0")
        mx.append(0.5 * (xs[i] + xs[i + 1]))
        my.append(0.5 * (ys[i] + ys[i + 1]))
        laenge.append(s)
        cos_t.append(dx / s)
        sin_t.append(dy / s)
    A = [[0.0] * (n + 1) for _ in range(n + 1)]
    b = [0.0] * (n + 1)
    for i in range(n):
        # Tangentialbedingung: Summe der Einfluesse = -(V_unendlich . n)
        b[i] = math.cos(a) * sin_t[i] - math.sin(a) * cos_t[i]
        for j in range(n):
            if i == j:
                A[i][j] = 0.5
                A[i][n] += 0.0
                continue
            # Koordinaten des Aufpunkts im System des Panels j
            dx = mx[i] - xs[j]
            dy = my[i] - ys[j]
            x = dx * cos_t[j] + dy * sin_t[j]
            y = -dx * sin_t[j] + dy * cos_t[j]
            r1 = math.hypot(x, y)
            r2 = math.hypot(x - laenge[j], y)
            th1 = math.atan2(y, x)
            th2 = math.atan2(y, x - laenge[j])
            # Geschwindigkeit einer konstanten Quellbelegung, lokal
            us = math.log(r1 / r2) / (2 * math.pi)
            vs = (th2 - th1) / (2 * math.pi)
            # gleiche Panelfunktionen, um 90 Grad gedreht, für den Wirbel
            uv = vs
            vv = -us
            # zurück ins globale System
            def glob(u, v, j=j):
                return (u * cos_t[j] - v * sin_t[j],
                        u * sin_t[j] + v * cos_t[j])
            gx, gy = glob(us, vs)
            A[i][j] = -gx * sin_t[i] + gy * cos_t[i]
            gx, gy = glob(uv, vv)
            A[i][n] += -gx * sin_t[i] + gy * cos_t[i]
    # Kutta-Bedingung: V_t am ersten Panel = -V_t am letzten Panel
    i1, i2 = 0, n - 1
    b[n] = -(math.cos(a) * cos_t[i1] + math.sin(a) * sin_t[i1]
             + math.cos(a) * cos_t[i2] + math.sin(a) * sin_t[i2])
    for j in range(n):
        s = 0.0
        for i in (i1, i2):
            if i == j:
                s += 0.0
                continue
            dx = mx[i] - xs[j]
            dy = my[i] - ys[j]
            x = dx * cos_t[j] + dy * sin_t[j]
            y = -dx * sin_t[j] + dy * cos_t[j]
            r1 = math.hypot(x, y)
            r2 = math.hypot(x - laenge[j], y)
            th1 = math.atan2(y, x)
            th2 = math.atan2(y, x - laenge[j])
            us = math.log(r1 / r2) / (2 * math.pi)
            vs = (th2 - th1) / (2 * math.pi)
            gx = us * cos_t[j] - vs * sin_t[j]
            gy = us * sin_t[j] + vs * cos_t[j]
            s += gx * cos_t[i] + gy * sin_t[i]
        A[n][j] = s
    sv = 0.0
    for i in (i1, i2):
        for j in range(n):
            if i == j:
                sv += 0.5
                continue
            dx = mx[i] - xs[j]
            dy = my[i] - ys[j]
            x = dx * cos_t[j] + dy * sin_t[j]
            y = -dx * sin_t[j] + dy * cos_t[j]
            r1 = math.hypot(x, y)
            r2 = math.hypot(x - laenge[j], y)
            th1 = math.atan2(y, x)
            th2 = math.atan2(y, x - laenge[j])
            us = math.log(r1 / r2) / (2 * math.pi)
            vs = (th2 - th1) / (2 * math.pi)
            uv, vv = vs, -us
            gx = uv * cos_t[j] - vv * sin_t[j]
            gy = uv * sin_t[j] + vv * cos_t[j]
            sv += gx * cos_t[i] + gy * sin_t[i]
    A[n][n] = sv
    loesung = _loese(A, b)
    quellen, gamma = loesung[:n], loesung[n]
    # Tangentialgeschwindigkeit und cp
    cp, vt = [], []
    for i in range(n):
        v = math.cos(a) * cos_t[i] + math.sin(a) * sin_t[i]
        for j in range(n):
            if i == j:
                v += gamma * 0.5
                continue
            dx = mx[i] - xs[j]
            dy = my[i] - ys[j]
            x = dx * cos_t[j] + dy * sin_t[j]
            y = -dx * sin_t[j] + dy * cos_t[j]
            r1 = math.hypot(x, y)
            r2 = math.hypot(x - laenge[j], y)
            th1 = math.atan2(y, x)
            th2 = math.atan2(y, x - laenge[j])
            us = math.log(r1 / r2) / (2 * math.pi)
            vs = (th2 - th1) / (2 * math.pi)
            gx = us * cos_t[j] - vs * sin_t[j]
            gy = us * sin_t[j] + vs * cos_t[j]
            v += quellen[j] * (gx * cos_t[i] + gy * sin_t[i])
            uv, vv = vs, -us
            gx = uv * cos_t[j] - vv * sin_t[j]
            gy = uv * sin_t[j] + vv * cos_t[j]
            v += gamma * (gx * cos_t[i] + gy * sin_t[i])
        vt.append(v)
        cp.append(1.0 - v * v)
    # Kräfte aus der Druckverteilung
    cx = cy = cm = 0.0
    for i in range(n):
        dx = xs[i + 1] - xs[i]
        dy = ys[i + 1] - ys[i]
        cx += cp[i] * dy
        cy += -cp[i] * dx
        # Nickmoment um c/4, aerodynamisches Vorzeichen (nase hoch = plus):
        # das ist das Negative des mathematischen Moments um z.
        cm += cp[i] * (dx * (mx[i] - 0.25) + dy * my[i])
    cl = cy * math.cos(a) - cx * math.sin(a)
    return cl, cm, cp, mx


# -------------------------------------------------------------------- XFOIL

def xfoil_vorhanden(befehl="xfoil"):
    return shutil.which(befehl) is not None


def polare_xfoil(punkte, re, alphas, befehl="xfoil", ncrit=9.0, iter_max=120,
                 zeitlimit_s=90.0):
    """XFOIL als Unterprozess. Gibt eine Liste von Punkten oder None."""
    if not xfoil_vorhanden(befehl):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        dat = os.path.join(tmp, "profil.dat")
        pol = os.path.join(tmp, "polare.txt")
        with open(dat, "w") as f:
            f.write("PROFIL\n")
            for x, y in punkte:
                f.write(f"{x:.6f} {y:.6f}\n")
        befehle = [f"LOAD {dat}", "PROFIL", "PANE", "OPER",
                   f"VISC {re:.0f}", f"VPAR", f"N {ncrit}", "", "",
                   "OPER", f"ITER {iter_max}", "PACC", pol, "", "ASEQ "
                   f"{min(alphas):.2f} {max(alphas):.2f} "
                   f"{(max(alphas) - min(alphas)) / max(1, len(alphas) - 1):.2f}",
                   "PACC", "", "QUIT", ""]
        try:
            subprocess.run([befehl], input="\n".join(befehle).encode(),
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=zeitlimit_s, check=False)
        except (subprocess.TimeoutExpired, OSError):
            return None
        if not os.path.exists(pol):
            return None
        return lies_xfoil_polare(open(pol, encoding="utf-8",
                                      errors="ignore").read())


def lies_xfoil_polare(text):
    """Polarendatei von XFOIL einlesen (Format der PACC-Ausgabe)."""
    punkte = []
    kopf_gesehen = False
    for zeile in text.splitlines():
        if zeile.strip().startswith("alpha") and "CL" in zeile:
            kopf_gesehen = True
            continue
        if not kopf_gesehen:
            continue
        t = zeile.split()
        if len(t) < 5 or set(zeile.strip()) <= set("- "):
            continue
        try:
            a, cl, cd, cdp, cm = (float(t[0]), float(t[1]), float(t[2]),
                                  float(t[3]), float(t[4]))
        except ValueError:
            continue
        punkte.append(dict(alpha=a, cl=cl, cd=cd, cm=cm))
    return punkte or None


# ------------------------------------------------------- Ersatzmodell (nur Sim)

def ersatzpolare(punkte, re, alphas, ncrit=9.0):
    """Grobes Modell für Auftrieb, Abriss und Widerstand.

    **Keine Vorhersage.** Das Modell liefert plausible Zahlen für den
    Simulationsbetrieb und als Rückfallebene der Oberfläche:

    - c_l aus dem Panelverfahren, mit einer Kirchhoff-Ablösefunktion
      begrenzt, damit es einen Abriss gibt.
    - c_d aus Plattenreibung mit Formfaktor plus einem quadratischen
      Zusatz über c_l und einem starken Anstieg im Abriss. Bei
      Re = 7,5e4 kommt für ein 12-Prozent-Profil etwa c_d = 0,02
      heraus, was der Größenordnung der UIUC-Messungen entspricht.
    """
    t = dicke_rel(punkte)
    cf = 1.328 / math.sqrt(max(re, 1e3))          # laminar, Blasius
    cf_t = 0.074 / max(re, 1e3) ** 0.2            # turbulent
    # Bei Re < 1e5 liegt der Umschlag spät; Mischung grob über ncrit
    anteil_turb = min(1.0, max(0.0, (math.log10(re) - 4.3) / 1.2))
    cf_m = (1 - anteil_turb) * cf + anteil_turb * cf_t
    cd0 = 2.0 * cf_m * (1.0 + 2.0 * t + 60.0 * t ** 4) * 1.35
    # c_l,max faellt mit der Reynoldszahl: bei Re 7,5e4 erreicht ein
    # 12-Prozent-Profil etwa 1,0 (UIUC-Messungen an NACA 0012 und SD7003).
    cl_max = 0.80 + 2.0 * t + 0.35 * math.log10(max(re, 1e4) / 1.0e5)
    erg = []
    for a in alphas:
        cl_i, cm_i, _, _ = panel(punkte, a)
        # Ablösefunktion: f = 1 anliegend, 0 voll abgelöst
        ue = max(0.0, abs(cl_i) - cl_max * 0.75) / (cl_max * 0.75)
        f = 1.0 / (1.0 + (2.2 * ue) ** 3)
        cl = cl_i * (0.25 + 0.75 * f) ** 1.0
        cd = cd0 + 0.012 * cl ** 2 + 0.45 * (1.0 - f) ** 2
        cm = cm_i * (0.4 + 0.6 * f) - 0.02 * (1.0 - f)
        erg.append(dict(alpha=a, cl=cl, cd=cd, cm=cm, f=f))
    return erg


# Hinweise zur Herkunft der Vergleichsrechnung, zweisprachig: Die
# Oberflaeche zeigt sie unter dem Diagramm, und gerade hier muss ein
# Nachbauer verstehen, wie belastbar die Kurve ist.
HINWEISE = dict(
    xfoil=dict(
        de="XFOIL ist bei Re unter 1e5 optimistisch (zu kleines cd, zu "
           "grosses cl_max) und rechnet den Abriss nicht verlaesslich.",
        en="Below Re = 1e5 XFOIL is optimistic (cd too low, cl_max too "
           "high) and does not predict stall reliably."),
    ersatz=dict(
        de="XFOIL nicht verfuegbar. cl und cm aus dem reibungsfreien "
           "Panelverfahren, Abriss und cd aus einem groben Ersatzmodell. "
           "Nicht als Vorhersage verwenden.",
        en="XFOIL not available. cl and cm from the inviscid panel method, "
           "stall and cd from a crude substitute model. Do not use as a "
           "prediction."),
    panel=dict(
        de="Reibungsfrei, ohne Grenzschicht: kein cd, kein Abriss.",
        en="Inviscid, no boundary layer: no cd, no stall."),
)


def polare(punkte, re, alphas, xfoil_befehl="xfoil", erlaube_ersatz=True):
    """Vergleichsrechnung mit Quellenangabe.

    Rückgabe: dict(quelle=..., punkte=[...], hinweis=...)
    quelle ist "xfoil", "panel+ersatzmodell" oder "panel".
    """
    p = polare_xfoil(punkte, re, alphas, xfoil_befehl)
    if p:
        return dict(quelle="xfoil", punkte=p,
                    hinweis=HINWEISE["xfoil"]["de"],
                    hinweis_texte=HINWEISE["xfoil"])
    if erlaube_ersatz:
        return dict(quelle="panel+ersatzmodell",
                    punkte=ersatzpolare(punkte, re, alphas),
                    hinweis=HINWEISE["ersatz"]["de"],
                    hinweis_texte=HINWEISE["ersatz"])
    roh = []
    for a in alphas:
        cl, cm, _, _ = panel(punkte, a)
        roh.append(dict(alpha=a, cl=cl, cd=None, cm=cm))
    return dict(quelle="panel", punkte=roh,
                hinweis=HINWEISE["panel"]["de"],
                hinweis_texte=HINWEISE["panel"])

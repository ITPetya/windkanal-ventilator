# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Kalibrierung der Dreikomponentenwaage mit Gewichten (Bauplan Stufe 1).

Ablauf (docs/Bauplan.md, Stufe 1, Prüfschritte P1-4 bis P1-8):

1. Am Kalibrierkreuz hängen Schnüre über Umlenkrollen mit Gewichten.
   `last_aus_schnueren` rechnet daraus die aufgebrachte Last in
   Waagenkoordinaten: Fy, Fx in N und das Moment Mz in N mm um die
   Modellachse.
2. Je Laststufe wird der Mittelwert der drei Zellen (F1, F2, F3 in N
   nach Werksempfindlichkeit, oder in Zählschritten) aufgeschrieben, mit
   der Richtung der Laständerung (auf oder ab).
3. `ausgleich` bestimmt die Matrix K und den Nullpunkt n nach der
   Methode der kleinsten Quadrate, so dass

       (L, D, M / arm) = K * (F - n)

   Das ist genau die Form, die `auswertung.kraefte` erwartet.
4. `kennzahlen` und `pruefe` vergleichen das Ergebnis mit den
   Abnahmegrenzen der Stufe 1 (GRENZEN).
5. `schreibe` legt die Kalibrierung als JSON ab; `lade` liest sie als
   `auswertung.Kalibrierung` zurück.

Vorzeichen: L ist die Kraft in +Y der Waage, D in +X (stromab), M das
Moment um +Z (von oben gesehen gegen den Uhrzeiger). Wie diese Achsen
auf Auftrieb, Widerstand und Nickmoment des Profils abgebildet werden
(bei alpha > 0 zeigt der Auftrieb nach -Y), legt `auswertung` fest; der
Bauplan führt das als Prüfpunkt P4-0.

Ohne numpy, damit es auch auf dem Messrechner ohne Zusatzpakete läuft.
"""

import csv
import datetime
import json
import math
import pathlib
import sys

try:
    from messrechner import auswertung
except ImportError:                                   # pragma: no cover
    auswertung = None

G = 9.80665                       # m/s2; am Messort mit 9,81 +- 0,01 rechnen
ARM_MM = 70.0

# Vollausschlag je Achse (Nennlast der Zellen): zwei 500-g-Zellen für L,
# eine 100-g-Zelle für D, das Moment aus dem Unterschied der beiden
# Auftriebszellen am halben Arm.
VOLLAUSSCHLAG = dict(L=2 * 0.5 * G, D=0.1 * G, M=0.5 * G * ARM_MM)

# Abnahmegrenzen Stufe 1 (docs/Bauplan.md, Tabelle K1)
GRENZEN = dict(
    rest_proz=0.10,           # K1-4: größter Rest nach Ausgleich, % Vollausschlag
    hysterese_proz=0.10,      # K1-5: auf gegen ab bei gleicher Last, % Vollausschlag
    uebersprechen_proz=2.0,   # K1-6: mechanisch, L -> D, vor dem Ausgleich, %
    wiederhol_proz=0.20,      # K1-7: Hauptdiagonale zweier Kalibrierungen, %
)


# ---------------------------------------------------------------------------
# Last aus Schnüren und Gewichten
# ---------------------------------------------------------------------------
_RICHTUNG = {"+x": (1.0, 0.0), "-x": (-1.0, 0.0), "+y": (0.0, 1.0), "-y": (0.0, -1.0)}


def last_aus_schnueren(schnuere, g=G):
    """schnuere: Liste von (masse_g, x_mm, y_mm, richtung). x, y ist der
    Angriffspunkt (Kerbe) relativ zur Modellachse, richtung eine von
    "+x", "-x", "+y", "-y". Rückgabe (L, D, M) = (Fy [N], Fx [N],
    Mz [N mm])."""
    fx = fy = mz = 0.0
    for masse_g, x, y, richtung in schnuere:
        ex, ey = _RICHTUNG[richtung]
        f = masse_g * 1e-3 * g
        fx += f * ex
        fy += f * ey
        mz += x * f * ey - y * f * ex
    return fy, fx, mz


# ---------------------------------------------------------------------------
# Kleinste Quadrate ohne numpy
# ---------------------------------------------------------------------------
def _loese(a, b):
    """Löst a x = b (n x n) mit Gauß und Spaltenpivot."""
    n = len(a)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(m[i][k]))
        if abs(m[p][k]) < 1e-12:
            raise ValueError("Laststufen bestimmen die Matrix nicht (zu wenig verschiedene Lasten)")
        m[k], m[p] = m[p], m[k]
        for i in range(k + 1, n):
            f = m[i][k] / m[k][k]
            for j in range(k, n + 1):
                m[i][j] -= f * m[k][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def _inv3(k):
    return [_loese(k, [1.0 if i == j else 0.0 for i in range(3)]) for j in range(3)]


def _transp(a):
    return [list(r) for r in zip(*a)]


def ausgleich(stufen, arm_mm=ARM_MM):
    """stufen: Liste von dict(last=(L, D, M), zellen=(F1, F2, F3), ...).
    Rückgabe dict(matrix, nullpunkt) mit matrix als 3 x 3 (Zeilen L, D,
    M / arm) und nullpunkt in Zelleneinheiten."""
    if len(stufen) < 4:
        raise ValueError("mindestens 4 Laststufen nötig")
    zeilen = []
    for s in stufen:
        f = list(s["zellen"])
        zeilen.append(f + [1.0])
    ata = [[sum(r[i] * r[j] for r in zeilen) for j in range(4)] for i in range(4)]
    matrix, c = [], []
    for k in range(3):
        ziel = [s["last"][k] / (arm_mm if k == 2 else 1.0) for s in stufen]
        atb = [sum(r[i] * z for r, z in zip(zeilen, ziel)) for i in range(4)]
        x = _loese(ata, atb)
        matrix.append(x[:3])
        c.append(x[3])
    # c = -K n  ->  n = -K^-1 c
    kinv = _transp(_inv3(matrix))
    null = [-sum(kinv[i][j] * c[j] for j in range(3)) for i in range(3)]
    return dict(matrix=matrix, nullpunkt=null)


def anwenden(kal, zellen, arm_mm=ARM_MM):
    f = [zellen[i] - kal["nullpunkt"][i] for i in range(3)]
    out = [sum(kal["matrix"][k][j] * f[j] for j in range(3)) for k in range(3)]
    out[2] *= arm_mm
    return out


# ---------------------------------------------------------------------------
# Kennzahlen und Abnahme
# ---------------------------------------------------------------------------
NAMEN = ("L", "D", "M")


def kennzahlen(stufen, kal, arm_mm=ARM_MM, vollausschlag=None):
    """Größter Rest, Hysterese und mechanisches Übersprechen."""
    fs = vollausschlag or VOLLAUSSCHLAG
    rest = {n: 0.0 for n in NAMEN}
    for s in stufen:
        r = anwenden(kal, s["zellen"], arm_mm)
        for k, n in enumerate(NAMEN):
            rest[n] = max(rest[n], abs(r[k] - s["last"][k]) / fs[n] * 100.0)
    # Hysterese: gleiche Last, einmal auf, einmal ab
    hyst = {n: 0.0 for n in NAMEN}
    for a in stufen:
        for b in stufen:
            if a.get("richtung") == "auf" and b.get("richtung") == "ab" and all(
                    abs(a["last"][k] - b["last"][k]) < 1e-9 for k in range(3)):
                ra, rb = anwenden(kal, a["zellen"], arm_mm), anwenden(kal, b["zellen"], arm_mm)
                for k, n in enumerate(NAMEN):
                    hyst[n] = max(hyst[n], abs(ra[k] - rb[k]) / fs[n] * 100.0)
    # Mechanisches Übersprechen: Zellenantwort je Lastachse (Inverse von K)
    # gegen die Antwort, die eine ideale Waage gäbe. L -> D heißt: wie viel
    # Widerstand zeigt die Nennmatrix bei reinem Auftrieb an.
    s_mat = _transp(_inv3(kal["matrix"]))        # Zellen je Einheitslast (L, D, M/arm)
    nenn = ((1.0, 1.0, 0.0), (0.0, 0.0, 1.0), (0.5, -0.5, 0.0))   # wie auswertung.Kalibrierung
    uebers = {}
    for quelle in range(3):
        antwort = [s_mat[i][quelle] for i in range(3)]
        schein = [sum(nenn[k][i] * antwort[i] for i in range(3)) for k in range(3)]
        for ziel in range(3):
            if ziel == quelle:
                continue
            haupt = abs(schein[quelle]) or 1e-12
            uebers[f"{NAMEN[quelle]}->{NAMEN[ziel]}"] = abs(schein[ziel]) / haupt * 100.0
    return dict(rest_proz=rest, hysterese_proz=hyst, uebersprechen_proz=uebers)


def wiederholung(kal_a, kal_b):
    """Größte Abweichung der Empfindlichkeit zweier Kalibrierungen, %:
    je Achse die Zellenantwort auf eine Einheitslast nach kal_a, durch
    kal_b ausgewertet. (Die Matrixglieder selbst taugen nicht: L hängt
    an F1 und F2 gemeinsam, ein einzelnes Glied ist schlecht bestimmt.)"""
    s_a = _transp(_inv3(kal_a["matrix"]))
    w = 0.0
    for q in range(3):
        zellen = [s_a[i][q] for i in range(3)]
        aus = [sum(kal_b["matrix"][k][j] * zellen[j] for j in range(3)) for k in range(3)]
        w = max(w, abs(aus[q] - 1.0) * 100.0)
    return w


def pruefe(kz, grenzen=None, wiederhol_proz=None):
    """Liste (Kriterium, Wert, Grenze, erfüllt)."""
    g = grenzen or GRENZEN
    out = []
    for n in NAMEN:
        out.append((f"K1-4 Rest {n}", kz["rest_proz"][n], g["rest_proz"],
                    kz["rest_proz"][n] <= g["rest_proz"]))
    for n in NAMEN:
        out.append((f"K1-5 Hysterese {n}", kz["hysterese_proz"][n], g["hysterese_proz"],
                    kz["hysterese_proz"][n] <= g["hysterese_proz"]))
    for name in ("L->D", "D->L"):
        v = kz["uebersprechen_proz"][name]
        out.append((f"K1-6 Übersprechen {name}", v, g["uebersprechen_proz"],
                    v <= g["uebersprechen_proz"]))
    if wiederhol_proz is not None:
        out.append(("K1-7 Wiederholung Diagonale", wiederhol_proz, g["wiederhol_proz"],
                    wiederhol_proz <= g["wiederhol_proz"]))
    return out


# ---------------------------------------------------------------------------
# Dateien
# ---------------------------------------------------------------------------
def lese_csv(pfad):
    """Spalten: stufe, richtung, L_N, D_N, M_Nmm, F1, F2, F3
    (Kommentarzeilen mit # werden übersprungen)."""
    stufen = []
    with open(pfad, newline="", encoding="utf-8") as fh:
        zeilen = [z for z in fh if z.strip() and not z.lstrip().startswith("#")]
    for r in csv.DictReader(zeilen):
        stufen.append(dict(stufe=r["stufe"], richtung=r["richtung"].strip(),
                           last=(float(r["L_N"]), float(r["D_N"]), float(r["M_Nmm"])),
                           zellen=(float(r["F1"]), float(r["F2"]), float(r["F3"]))))
    return stufen


def schreibe(pfad, kal, kz, kennung=None, arm_mm=ARM_MM, quelle=""):
    kennung = kennung or f"kal-{datetime.date.today():%Y%m%d}"
    daten = dict(kennung=kennung, datum=f"{datetime.datetime.now():%Y-%m-%dT%H:%M}",
                 arm_mm=arm_mm, matrix=kal["matrix"], nullpunkt=kal["nullpunkt"],
                 einheit_zellen="N nach Werksempfindlichkeit", quelle=quelle,
                 kennzahlen=kz, grenzen=GRENZEN,
                 form="(L, D, M/arm) = matrix * (F - nullpunkt)")
    pathlib.Path(pfad).write_text(json.dumps(daten, indent=2, ensure_ascii=False),
                                  encoding="utf-8")
    return kennung


def lade(pfad):
    """JSON -> auswertung.Kalibrierung."""
    d = json.loads(pathlib.Path(pfad).read_text(encoding="utf-8"))
    return auswertung.Kalibrierung(matrix=tuple(tuple(r) for r in d["matrix"]),
                                   kennung=d["kennung"], datei=str(pfad),
                                   nullpunkt=tuple(d["nullpunkt"]))


def main(argv):
    if len(argv) < 2:
        print("Aufruf: python -m messrechner.kalibrierung MESSUNG.csv [AUSGABE.json] [ALT.json]")
        return 2
    stufen = lese_csv(argv[1])
    kal = ausgleich(stufen)
    kz = kennzahlen(stufen, kal)
    wd = None
    if len(argv) > 3:
        alt = json.loads(pathlib.Path(argv[3]).read_text(encoding="utf-8"))
        wd = wiederholung(alt, kal)
    ergebnis = pruefe(kz, wiederhol_proz=wd)
    for name, wert, grenze, ok in ergebnis:
        print(f"  {'ok    ' if ok else 'NICHT '} {name:32s} {wert:8.3f} % (Grenze {grenze} %)")
    if len(argv) > 2:
        k = schreibe(argv[2], kal, kz, quelle=str(argv[1]))
        print(f"geschrieben: {argv[2]} (Kennung {k})")
    return 0 if all(e[3] for e in ergebnis) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

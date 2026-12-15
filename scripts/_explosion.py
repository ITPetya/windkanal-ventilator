"""Gestaffelte Explosionsansicht (Rev. 4).

Die Teile fahren in umgekehrter Montagereihenfolge NACHEINANDER heraus,
umschliessende/aeussere Teile zuerst. Der Schieberegler (0..1) steuert den
Gesamtablauf: Stufe k laeuft im Intervall [k/N, (k+1)/N].

Die Wege werden aus der Geometrie berechnet (Begrenzungsquader der Teile in
Einbaulage), nicht von Hand gesetzt:
- Fuer jedes Paar wird exakt berechnet, in welchem Wegintervall der bewegte
  Quader den anderen schneidet (Slab-Verfahren, auch fuer schraege
  Richtungen wie die radial fahrenden Schaufeln).
- Ueberlappen sich die Quader schon in Einbaulage (umschlossen), faehrt das
  Teil bis zum Ende des Intervalls + GAP.
- Liegt in der Spur ein schon herausgefahrenes Teil, darf das spaetere Teil
  davor stehen bleiben; reicht der Platz nicht, wird die fruehere Stufe
  (gleiche Richtung) verlaengert. Das wird iteriert, bis alles passt.
Ob sich dabei kein Teil durch ein anderes bewegt, prueft das Pruefskript
mit echter Netzkollision (Abschnitt 12).

Containment-Blech (Rev. 8): 2 verschraubte Halbschalen (Handkonstruktion),
Laschen seitlich. Es faehrt mit dem Einlaufmodul nach vorn, dann kommen
Schrauben (nach oben), Muttern (nach unten) und die Halbschalen (oben nach
oben, unten nach unten) heraus. Der Sonderfall "Aufweiten" (Stufe mit
open=True, Rev. 4-7 fuer das gerollte Blech) bleibt im Planer erhalten,
wird aber nicht mehr benutzt.
"""
import math
import numpy as np

GAP = 12.0          # mm, Abstand der herausgefahrenen Teile
S_MIN = 25.0        # mm, Mindestweg je Stufe (sichtbar)
GAP_R = 3.0         # mm, radiale Luft des aufgeweiteten Containment-Blechs

X, Y, Z = np.eye(3)


def stages(keys):
    """Ablauf (umgekehrte Montagereihenfolge). keys: alle Teileschluessel."""
    blades = sorted(k for k in keys if k.startswith("04_schaufel_rotor"))
    kasten = [k for k in keys if k.startswith(("22_", "23_", "25_", "26_", "28_", "29_fuss_k",
                                                "00_netzteil", "00_c14", "00_lochraster", "00_dcdc", "00_display"))]
    notaus = [k for k in keys if k.startswith(("33_", "00_notaus", "29_fuss_n"))]
    shims = [k for k in keys if k.startswith("39_")]
    diff = [k for k in keys if k.startswith(("35_", "36_", "37_", "38_", "29_fuss_d", "00_manschette"))] + shims
    cont = [k for k in keys if k.startswith("00_containment_")]
    sign = [k for k in keys if k.startswith("41_")]          # Rev. 9: Warnschild klebt auf der oberen Halbschale
    return [
        # Rev. 7: loesbaren Kabelbinder am Stutzen oeffnen, Zwingen loesen, Diffusor nach hinten
        dict(name="Austrittsdiffusor abziehen", keys=diff, dir=Z),
        dict(name="Manschette", keys=["00_manschette_austritt"], dir=-Z),
        dict(name="Austrittsdiffusor abheben", keys=["35_austrittsdiffusor_vorn", "36_austrittsdiffusor_hinten"], dir=Y),
        dict(name="Austrittsdiffusor hinten", keys=["36_austrittsdiffusor_hinten"], dir=Z),
        dict(name="Unterlegplatten", keys=shims, dir=-Y),
        dict(name="Fuesse Diffusorsaettel", keys=[k for k in keys if k.startswith("29_fuss_d")], dir=-Y),
        dict(name="Anschlussring", keys=["34_anschlussring"], dir=Z),
        dict(name="Aderkrone A", keys=["16_aderkrone_diffusor"], dir=-Z),
        dict(name="Klemmring A", keys=["14_klemmring_diffusor"], dir=-Z),
        dict(name="Silikonhaut", keys=["00_gummihaut"], dir=-Z),
        dict(name="Klemmring B", keys=["15_klemmring_ventilator"], dir=-Z),
        dict(name="Aderkrone B", keys=["17_aderkrone_ventilator"], dir=-Z),
        dict(name="Schutzgitter", keys=["09_schutzgitter"], dir=Z),
        dict(name="Heckkegel", keys=["08_heckkegel"], dir=Z),
        # Rev. 11: 06 geteilt; Muttern der Gewindestangen (Nabe) und 6 Schrauben M3 x 12 loesen, 06B nach hinten
        dict(name="Heckstueck 06B", keys=["06B_heckstueck"], dir=Z),
        dict(name="Einlaufmodul", keys=["01_einlaufmodul"] + cont + sign, dir=-Z),
        # Rev. 8: Containmentblech aus 2 Halbschalen (Handkonstruktion), Laschen seitlich verschraubt
        dict(name="Warnschild (geklebt)", keys=sign, dir=Y),
        dict(name="Containment: Schrauben", keys=["00_containment_schrauben"], dir=Y),
        dict(name="Containment: Muttern", keys=["00_containment_muttern"], dir=-Y),
        dict(name="Containment: Halbschale oben", keys=["00_containment_oben"], dir=Y),
        dict(name="Containment: Halbschale unten", keys=["00_containment_unten"], dir=-Y),
        dict(name="Spinner", keys=["02_spinner"], dir=-Z),
        dict(name="Nabe", keys=["03_nabe"], dir=-Z),
        dict(name="Rotorschaufeln abheben", keys=blades, dir=-Z),     # aus den Taschen des Rotoradapters
        dict(name="Rotorschaufeln auffaechern", keys=blades, dir="radial"),
        dict(name="Rotoradapter", keys=["05_rotoradapter"], dir=-Z),
        dict(name="Motor", keys=["00_motor_glocke", "00_motor_grundplatte"], dir=-Z),
        dict(name="Motoradapter", keys=["07_motoradapter"], dir=-Z),
        # Rev. 11: nach hinten (06B ist dann ab), nach vorn stuende 06A im Weg
        dict(name="Zugentlastungen Ventilator", keys=["27_zugentlastung_1", "27_zugentlastung_2"], dir=Z),
        dict(name="Zentrierhuelse 06D", keys=["06D_zentrierhuelse_nabe"], dir=Z),
        dict(name="Not-Aus-Platte abziehen", keys=notaus, dir=Z),   # Rastarm (Rueckwand) anheben, nach hinten
        dict(name="Not-Aus", keys=["00_notaus"], dir=Y),
        dict(name="Fuesse Not-Aus-Platte", keys=[k for k in keys if k.startswith("29_fuss_n")], dir=-Y),
        dict(name="Steuerkasten abziehen", keys=kasten, dir=Z),     # Rastarm anheben, nach hinten von der Schiene
        dict(name="Fussplatte", keys=["21_fussplatte"] + [k for k in keys if k.startswith("29_fuss_p")], dir=-Y),
        dict(name="Fuesse Fussplatte", keys=[k for k in keys if k.startswith("29_fuss_p")], dir=-Y),
        dict(name="Daempferelemente", keys=[k for k in keys if k.startswith("18_")], dir=-Y),
        dict(name="Ventilatortraeger", keys=["20_ventilatortraeger"], dir=-Y),
        dict(name="Kanaldeckel Kastendeckel", keys=["26_kabelkanal_deckel_3", "26_kabelkanal_deckel_4"], dir=Y),
        dict(name="Kabelkanaele Kastendeckel", keys=["25_kabelkanal_3", "25_kabelkanal_4"], dir=Y),
        dict(name="Kastendeckel mit Display", keys=["23_kastendeckel", "00_display", "25_kabelkanal_3", "25_kabelkanal_4",
                                                  "26_kabelkanal_deckel_3", "26_kabelkanal_deckel_4"], dir=Y),
        dict(name="Kanaldeckel Haube", keys=["26_kabelkanal_deckel_2"], dir=Y),
        dict(name="Kanal Haube", keys=["25_kabelkanal_2", "26_kabelkanal_deckel_2"], dir=Y),
        dict(name="Beruehrungsschutz 230 V", keys=["28_beruehrungsschutz_230v", "25_kabelkanal_2",
                                                   "26_kabelkanal_deckel_2"], dir=Y),
        dict(name="Kanaldeckel Boden", keys=["26_kabelkanal_deckel_1"], dir=Y),
        dict(name="ESP32-Platine mit Wannenstecker", keys=["00_lochraster_esp32", "00_display_stecker"], dir=Y),
        dict(name="DC/DC-Wandler", keys=["00_dcdc"], dir=Y),
        dict(name="Kabelkanal Boden", keys=["25_kabelkanal_1"], dir=Y),
        dict(name="Netzteil", keys=["00_netzteil"], dir=Y),
        dict(name="C14-Einbaustecker", keys=["00_c14_einbaustecker"], dir=Z),      # von aussen eingerastet
        dict(name="Fuesse Kasten", keys=[k for k in keys if k.startswith("29_fuss_k")], dir=-Y),
    ]


def _dir(st, key, centers):
    if isinstance(st["dir"], str):           # radial (Schaufeln)
        c = centers[key]
        v = np.array([c[0], c[1], 0.0])
        return v / np.linalg.norm(v)
    return np.asarray(st["dir"], float)


def _scaled(bb, f):
    lo, hi = bb
    lo = np.array([lo[0] * f, lo[1] * f, lo[2]])
    hi = np.array([hi[0] * f, hi[1] * f, hi[2]])
    return lo, hi


def _corners(bb):
    lo, hi = bb
    return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])


def _sweep(bm, bq, d, margin=-3.5):
    """Intervall [t_in, t_out] der Verschiebung t entlang d, in dem der
    Quader bm (verschoben um t*d) den Quader bq schneidet (exakt fuer
    Quader, Slab-Verfahren). None, wenn er ihn nie schneidet."""
    t_in, t_out = -np.inf, np.inf
    for i in range(3):
        lo_m, hi_m = bm[0][i] + margin, bm[1][i] - margin
        lo_q, hi_q = bq[0][i], bq[1][i]
        if abs(d[i]) < 1e-9:
            if hi_m <= lo_q or lo_m >= hi_q:
                return None
            continue
        t1, t2 = (lo_q - hi_m) / d[i], (hi_q - lo_m) / d[i]
        t_in, t_out = max(t_in, min(t1, t2)), min(t_out, max(t1, t2))
    if t_in >= t_out or t_out <= 0:
        return None
    return t_in, t_out


def open_factor(aabbs, key, sheet_t, around):
    """Radiusfaktor, mit dem das Blech 'key' ueber das Teil 'around' passt."""
    r_out = aabbs[key][1][0]
    lo, hi = aabbs[around]
    r_obst = max(abs(lo[0]), abs(lo[1]), hi[0], hi[1])
    return (r_obst + GAP_R) / (r_out - sheet_t)


def plan(aabbs, keys=None, sheet_t=1.0, stage_list=None):
    """aabbs: key -> (lo, hi) in Einbaulage. Rueckgabe: (stufen, s je Stufe,
    Segmente je Teil). stage_list: eigene Stufen (gleiches Format wie
    stages(), z. B. fuer die Messeinrichtung in export_viewer_systeme.py);
    ohne Angabe die Stufen des Ventilators."""
    keys = list(aabbs) if keys is None else keys
    src = stages(keys) if stage_list is None else stage_list
    st = [dict(s) for s in src if s["keys"] and all(k in aabbs for k in s["keys"])]
    for s_ in st:
        if s_.get("open"):
            s_["coil"] = open_factor(aabbs, s_["keys"][0], sheet_t, "01_einlaufmodul")
    N = len(st)
    centers = {k: (np.asarray(v[0]) + np.asarray(v[1])) / 2.0 for k, v in aabbs.items()}
    s = [0.0] * N
    # stumpf aneinanderstossende Teile einer Stufe (Kabelkanaele): jedes
    # zweite faehrt um seine Hoehe + GAP weiter, damit bei 100 % alle frei stehen
    extra = {}
    for s_ in st:
        if s_.get("stagger"):
            for i, m in enumerate(sorted(s_["keys"])):
                d = _dir(s_, m, centers)
                ext = float(np.ptp(_corners(aabbs[m]) @ d))
                extra[m] = (i % 2) * (ext + GAP)
    push = [0.0] * N        # Verlaengerung, weil eine spaetere Stufe Platz braucht

    def offset(key, k):
        o = np.zeros(3)
        for j in range(k):
            if key in st[j]["keys"]:
                o += (s[j] + (extra.get(key, 0.0) if st[j].get("stagger") else 0.0)) * _dir(st[j], key, centers)
        return o

    def box(key, k, coil=None):
        lo, hi = aabbs[key]
        if coil:
            lo, hi = _scaled((lo, hi), coil)
        o = offset(key, k)
        return (np.asarray(lo) + o, np.asarray(hi) + o)

    for _ in range(3000):
        changed = False
        for k in range(N):
            M = st[k]["keys"]
            req = 0.0                                 # zwingend (aus Umschliessung)
            limits = []
            for m in M:
                d = _dir(st[k], m, centers)
                bm = box(m, k, st[k].get("coil"))
                for q in aabbs:
                    if q in M:
                        continue
                    hit = _sweep(bm, box(q, k), d)
                    if hit is None:
                        continue
                    t_in, t_out = hit
                    if t_in <= 0:
                        req = max(req, t_out + GAP)     # umschlossen/ueberlappt: ganz heraus
                    else:
                        ex = extra.get(m, 0.0) if st[k].get("stagger") else 0.0
                        limits.append((t_in - GAP - ex, q, d, m))
            def pushable(q, d, m):
                # frueher in gleicher Richtung bewegtes Hindernis weiter schieben,
                # sonst die fruehere Gegenrichtungs-Stufe des Teils selbst verlaengern
                js = [j for j in range(k) if q in st[j]["keys"]
                      and np.allclose(_dir(st[j], q, centers), d)]
                if not js:
                    js = [j for j in range(k) if m in st[j]["keys"] and q not in st[j]["keys"]
                          and np.allclose(_dir(st[j], m, centers), -d)]
                if not js and isinstance(st[k]["dir"], str) and st[k]["dir"] == "radial":
                    # Rev. 5 Nachtrag: radial auffaechernde Schaufeln - eine fruehere Querstufe
                    # (Abheben in -Z) aendert den radialen Abstand nicht; sonst Endlosschleife.
                    return None
                if not js:      # fruehere Stufe des Teils quer dazu (z. B. Sockel seitlich heraus)
                    js = [j for j in range(k) if m in st[j]["keys"] and q not in st[j]["keys"]
                          and abs(float(np.dot(_dir(st[j], m, centers), d))) < 1e-6]
                return js[-1] if js else None

            fixed = [lim for lim, q, d, m in limits if pushable(q, d, m) is None]
            s_min = st[k].get("s_min", S_MIN)
            want = max(req, min(s_min, max(min(fixed, default=1e9), 0.0)), st[k].get("s_force", 0.0)) + push[k]
            if abs(want - s[k]) > 1e-6:
                s[k] = want
                changed = True
            for lim, q, d, m in limits:
                if s[k] > max(lim, 0.0) + 1e-6:
                    j = pushable(q, d, m)
                    if j is None:
                        raise RuntimeError(f"Explosion: Stufe '{st[k]['name']}' wird von {q} blockiert")
                    push[j] += s[k] - max(lim, 0.0)
                    changed = True
                    break
            if changed:
                break
        if not changed:
            break
    else:
        raise RuntimeError("Explosion: keine stabile Loesung")

    seg = {k: [] for k in aabbs}
    for k, stg in enumerate(st):
        t0, t1 = k / N, (k + 1) / N
        for m in stg["keys"]:
            ex = extra.get(m, 0.0) if stg.get("stagger") else 0.0
            v = ((s[k] + ex) * _dir(stg, m, centers)).round(3).tolist()
            if stg.get("coil"):
                q = (t1 - t0) / 4.0
                seg[m] += [dict(t0=t0, t1=t0 + q, sxy=[1.0, stg["coil"]]),
                           dict(t0=t0 + q, t1=t1 - q, v=v),
                           dict(t0=t1 - q, t1=t1, sxy=[stg["coil"], 1.0])]
            else:
                seg[m].append(dict(t0=t0, t1=t1, v=v))
    return st, s, seg


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


def state(segments, f):
    """Verschiebung und Radiusfaktor eines Teils bei Reglerstellung f (0..1)."""
    o = np.zeros(3)
    sc = 1.0
    for sg in segments:
        p = ease((f - sg["t0"]) / (sg["t1"] - sg["t0"]))
        if "v" in sg:
            o += np.asarray(sg["v"]) * p
        elif f >= sg["t0"]:
            a, b = sg["sxy"]
            if f <= sg["t1"]:
                sc = a + (b - a) * p
            else:
                sc = b
    return o, sc

"""Pruefskript: Kollisionspruefung, Spielkontrolle, Bauraumgrenzen je
Verfahren, Masse jedes Teils, Schwerpunkt des Laufrads.

Gibt eine Pass/Fail/NICHT GEPRUEFT-Tabelle aus (siehe Auslegungsbericht
Abschnitt 14, dort wird diese Ausgabe dokumentiert).
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import cadquery as cq
from params import parameters as P
from scripts._geom_utils import load_part_module
from scripts import assembly as asm_mod

SCRIPTS = pathlib.Path(__file__).resolve().parent

ENVELOPE = {"FDM": P.PRINT_FDM["part_envelope_max"], "SLS": P.PRINT_SLS["bbox_max"],
            "SLA": P.PRINT_SLA["bbox_max"]}
DENSITY = {"PA12": P.MATERIALS["PA12"]["density_kg_m3"],
           "PETG": P.MATERIALS["PETG"]["density_kg_m3"],
           "TOUGH_RESIN": P.MATERIALS["TOUGH_RESIN"]["density_kg_m3"]}

MODULE_FOR_PART = {
    "Einlaufmodul": "01_einlaufmodul", "Spinner": "02_spinner", "Nabe": "03_nabe",
    "Schaufel_Rotor": "04_schaufel_rotor", "Deckscheibe": "05_deckscheibe",
    "Rotoradapter": "06_rotoradapter", "Statormodul": "07_statormodul",
    "Motoradapter": "08_motoradapter", "Heckmodul_Aussenschale": "09_heckmodul_aussenschale",
    "Heckkegel": "10_heckkegel", "Schutzgitter": "11_schutzgitter",
    "Pruefring_Gehaeusebohrung": "12_pruefring_gehaeusebohrung",
    "Pruefstueck_Flansch": "13_pruefstueck_flansch",
    "Pruefstueck_Schaufelfuss": "14_pruefstueck_schaufelfuss",
    "Pruefstueck_Nabensegment": "15_pruefstueck_nabensegment",
}


def volume_mm3(shape):
    return shape.val().Volume()


def mass_kg(shape, material):
    return volume_mm3(shape) * 1e-9 * DENSITY[material]


def main():
    results = []
    solids = {}

    print("=" * 78)
    print("1) BAURAUMGRENZEN JE FERTIGUNGSVERFAHREN  (Istwert <= Grenzwert)")
    print("=" * 78)
    for part in P.PARTS:
        mod = load_part_module(SCRIPTS / f"{MODULE_FOR_PART[part['name']]}.py")
        solid = mod.build()
        solids[part["name"]] = solid
        bb = solid.val().BoundingBox()
        dims = sorted([bb.xlen, bb.ylen, bb.zlen], reverse=True)
        limit = ENVELOPE[part["process"]]
        ok = all(d <= limit[0] + 1e-6 for d in dims)
        m = mass_kg(solid, part["material"])
        results.append((part["nr"], part["name"], part["process"], dims, limit[0], ok, m))
        status = "OK" if ok else "FAIL"
        print(f"  {part['nr']:2d} {part['name']:28s} {part['process']:4s} "
              f"{dims[0]:6.1f} x {dims[1]:6.1f} x {dims[2]:6.1f} mm  "
              f"<= {limit[0]:.0f} mm  [{status}]   m = {m*1000:6.2f} g")

    all_bbox_ok = all(r[5] for r in results)

    print("\n" + "=" * 78)
    print("2) SPITZENSPIEL ROTOR/GEHAEUSE (analytisch aus den Parametern)")
    print("=" * 78)
    gap = (P.DUCT_ID - P.D_TIP_BLADE) / 2.0
    tip_station = P.rotor_station(P.N_STATIONS)
    gap_ok = abs(gap - P.TIP_CLEARANCE) < 1e-6 and abs(tip_station.r_mm - P.D_TIP_BLADE / 2.0) < 1e-6
    print(f"  Soll-Spitzenspiel:        {P.TIP_CLEARANCE:.3f} mm")
    print(f"  Aus D_TIP_BLADE/DUCT_ID:  {gap:.3f} mm")
    print(f"  Aus Schaufelspitzen-Radius (Station {P.N_STATIONS}): {tip_station.r_mm:.3f} mm "
          f"(Soll {P.D_TIP_BLADE/2:.3f} mm)")
    print(f"  [{'OK' if gap_ok else 'FAIL'}]")

    print("\n" + "=" * 78)
    print("3) KOLLISIONSPRUEFUNG (geometrische Volumenueberschneidung)")
    print("=" * 78)
    blade = solids["Schaufel_Rotor"]
    radii = [s.r_mm for s in P.MEANLINE.stations]
    z_center = 1000.0  # beliebiger Referenzpunkt, nur Relativpruefung benoetigt
    b0 = blade.translate((0, 0, z_center))
    b1 = blade.translate((0, 0, z_center)).rotate((0, 0, 0), (0, 0, 1), 360.0 / P.Z_ROTOR)
    overlap = b0.intersect(b1)
    v_overlap = volume_mm3(overlap) if overlap.val() is not None else 0.0
    blade_blade_ok = v_overlap < 1e-3
    print(f"  Schaufel i vs. Schaufel i+1 (gleicher Radius, {360.0/P.Z_ROTOR:.1f} Grad "
          f"versetzt): Ueberschneidungsvolumen = {v_overlap:.6f} mm^3  "
          f"[{'OK' if blade_blade_ok else 'FAIL'}]")

    _, info = asm_mod.main()
    einlauf = solids["Einlaufmodul"]
    blade_placed = blade.translate((0, 0, info["z_slot_center"]))
    overlap2 = einlauf.intersect(blade_placed)
    v_overlap2 = volume_mm3(overlap2) if overlap2.val() is not None else 0.0
    blade_casing_ok = v_overlap2 < 1e-3
    print(f"  Rotorschaufel (Einbaulage) vs. Einlaufmodul-Gehaeuse: "
          f"Ueberschneidungsvolumen = {v_overlap2:.6f} mm^3  "
          f"[{'OK' if blade_casing_ok else 'FAIL'}]")

    nabe_placed = solids["Nabe"].translate((0, 0, info["nabe_offset"]))
    overlap3 = einlauf.intersect(nabe_placed)
    v_overlap3 = volume_mm3(overlap3) if overlap3.val() is not None else 0.0
    nabe_casing_ok = v_overlap3 < 1e-3
    print(f"  Nabe (Einbaulage) vs. Einlaufmodul-Gehaeuse: "
          f"Ueberschneidungsvolumen = {v_overlap3:.6f} mm^3  "
          f"[{'OK' if nabe_casing_ok else 'FAIL'}]")

    collision_ok = blade_blade_ok and blade_casing_ok and nabe_casing_ok

    print("\n" + "=" * 78)
    print("4) SPIELPASSUNGEN (deklarativ aus den Parametern, nicht geometrisch simuliert)")
    print("=" * 78)
    fits_checks = [
        ("Schaufelfuss/-nut Spiel pro Seite",
         P.BLADE_ROOT["clearance_per_side"], 0.10, 0.15),
        ("Zentrierbund-Spiel im Durchmesser",
         P.MODULE_FLANGE["spigot_clearance_dia"], 0.10, 0.20),
    ]
    fits_ok = True
    for name, val, lo, hi in fits_checks:
        ok = lo <= val <= hi
        fits_ok = fits_ok and ok
        print(f"  {name}: {val:.3f} mm (Soll {lo:.2f}-{hi:.2f} mm)  [{'OK' if ok else 'FAIL'}]")
    print("  Rundheit/Koaxialitaet der Gehaeusebohrung zur Motorachse: "
          "NICHT GEPRUEFT (keine Fertigungstoleranzsimulation, nur Budget "
          f"in Bericht Abschnitt 11 definiert: <= {P.FITS['bore_runout_budget_radial']} mm)")

    print("\n" + "=" * 78)
    print("5) MASSE UND SCHWERPUNKT DES LAUFRADS (Nabe+7 Schaufeln+Deckscheibe+Rotoradapter)")
    print("=" * 78)
    rotor_group = cq.Workplane("XY")
    total_mass = 0.0
    moment = cq.Vector(0, 0, 0)
    group_parts = [
        (solids["Nabe"], info["nabe_offset"], 0.0, "PA12"),
        (solids["Deckscheibe"], info["nabe_rear"], 0.0, "PA12"),
    ]
    for i in range(P.Z_ROTOR):
        group_parts.append((blade, info["z_slot_center"], 360.0 * i / P.Z_ROTOR, "PA12"))
    roto = solids["Rotoradapter"].rotate((0, 0, 0), (1, 0, 0), 180)
    group_parts.append((roto, info["bell_forward_face"], 0.0, "PA12"))

    for shape, z, rot, material in group_parts:
        s = shape.rotate((0, 0, 0), (0, 0, 1), rot).translate((0, 0, z)) if rot else shape.translate((0, 0, z))
        m = mass_kg(s, material)
        c = s.val().Center()
        total_mass += m
        moment = moment + c * m

    cg = moment * (1.0 / total_mass)
    print(f"  Gesamtmasse Laufrad: {total_mass*1000:.2f} g")
    print(f"  Schwerpunkt (global, mm): x={cg.x:.3f}  y={cg.y:.3f}  z={cg.z:.3f}")
    print("  (x,y nahe 0/0 erwartet - Rotationssymmetrie; z innerhalb der Nabenlaenge)")
    cg_ok = abs(cg.x) < 1.0 and abs(cg.y) < 1.0

    print("\n" + "=" * 78)
    print("ZUSAMMENFASSUNG")
    print("=" * 78)
    summary = [
        ("Bauraumgrenzen je Verfahren (alle 15 Teile)", all_bbox_ok, True),
        ("Spitzenspiel (analytisch)", gap_ok, True),
        ("Kollision Schaufel/Schaufel", blade_blade_ok, True),
        ("Kollision Schaufel/Gehaeuse (Einbaulage)", blade_casing_ok, True),
        ("Kollision Nabe/Gehaeuse (Einbaulage)", nabe_casing_ok, True),
        ("Spielpassungen (deklarativ)", fits_ok, True),
        ("Rundheit/Koaxialitaet Bohrung", None, False),
        ("Schwerpunkt Laufrad auf Achse (|x|,|y| < 1 mm)", cg_ok, True),
    ]
    for name, ok, tested in summary:
        if not tested:
            print(f"  [NICHT GEPRUEFT]  {name}")
        else:
            print(f"  [{'OK  ' if ok else 'FAIL'}]  {name}")

    all_ok = all(ok for _, ok, tested in summary if tested)
    print(f"\nGesamtergebnis (nur tatsaechlich durchgefuehrte Pruefungen): "
          f"{'ALLE BESTANDEN' if all_ok else 'FEHLER VORHANDEN'}")
    return all_ok


if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)

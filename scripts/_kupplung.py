"""Gemeinsamer Aufbau der beiden Kupplungsringe (Teile 14 und 15).

Ring = Flansch (Stirnflaeche mit Moosgummi-Dichtnut und 8 Gewindeeinsaetzen
auf Lochkreis 172 wie der Diffusorflansch) + Zapfen Ø160, auf dem die
Manschette des TPU-Faltenbalgs mit einer Schlauchschelle geklemmt wird.
Am Zapfenende sitzt die Ansenkung fuer das Gummiband (Klebesitz), so dass
dessen Innenflaeche um r_band in der Kanalwand liegt.

Lokale Koordinaten: z = 0 Stirnflaeche (liegt am Diffusor bzw. am
Einlaufmodul an), Zapfen in +z. Gedruckt mit der Stirnflaeche auf dem Bett
(Flansch unten, Zapfen oben, stuetzfrei).
"""
import cadquery as cq
from params import parameters as P
from scripts._geom_utils import revolve_profile, bolt_circle_positions, add_base_chamfer

K = P.COUPLING
KA = P.COUPLING_AX
FL = P.FLANGE_DIFFUSOR
FAST = P.FASTENER_M3


def ring(r_bore, flange_t, vents=False, pins=False):
    S = KA["spigot_len"]
    r_fl = K["flange_od"] / 2.0
    r_sp = K["spigot_od"] / 2.0
    r_seat = K["r_band"] + K["band_t"]
    z_end = flange_t + S
    z_seat = z_end - K["band_seat_len"]
    pts = [(r_bore, 0.0), (r_fl, 0.0), (r_fl, flange_t), (r_sp, flange_t), (r_sp, z_end),
           (r_seat, z_end), (r_seat, z_seat), (r_bore, z_seat)]
    model = revolve_profile(pts)
    # Dichtnut (Moosgummi 3 mm) wie im Einlaufmodul
    r_g = (FL["inner_d"] / 2 + FL["pcd"] / 2) / 2.0
    model = model.cut(cq.Workplane("XY").circle(r_g + FL["seal_width"] / 2)
                      .circle(r_g - FL["seal_width"] / 2).extrude(FL["seal_groove_depth"]))
    # 8 Gewindeeinsaetze M3 von der Stirnflaeche
    model = model.cut(cq.Workplane("XY").pushPoints(bolt_circle_positions(FL["n_bolts"], FL["pcd"]))
                      .circle(FAST["insert_hole_d"] / 2.0).extrude(FAST["insert_blind_depth"]))
    if pins:      # Zylinderstifte Ø3 (Zentrierung zum Einlaufmodul)
        pp = [bolt_circle_positions(1, FL["pcd"], a)[0] for a in K["pin_deg"]]
        model = model.cut(cq.Workplane("XY").pushPoints(pp).circle(K["pin_d"] / 2.0)
                          .extrude(flange_t - 1.0))
    if vents:     # Belueftung des Bandraums: radial ab Bohrung, dann axial zur Zapfenstirn
        r_ax = (r_seat + r_sp) / 2.0
        z_v = z_seat - 3.0
        for ang in (90.0, 270.0):
            wp = cq.Workplane("XY").transformed(rotate=(0, 0, ang))
            rad = (cq.Workplane("YZ").workplane(offset=r_bore - 0.5).center(0, z_v)
                   .circle(K["vent_d"] / 2.0).extrude(r_ax - r_bore + 0.5))
            ax = (cq.Workplane("XY").workplane(offset=z_v).moveTo(r_ax, 0)
                  .circle(K["vent_d"] / 2.0).extrude(z_end - z_v + 1.0))
            model = model.cut(rad.union(ax).rotate((0, 0, 0), (0, 0, 1), ang))
            del wp
    return add_base_chamfer(model, P.PRINT_FDM["base_chamfer"])

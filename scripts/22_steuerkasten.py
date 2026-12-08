"""Steuerkasten (PETG, Rev. 5, ein Druckteil 236 x 238 x 80 mm): steht neben
dem Ventilator, ueber die Schiene der Fussplatte gesteckt und verrastet
(Rastarm vor der Vorderwand, werkzeuglos). Innen: Netzteil LRS-350-24 auf
4 Augen (Luft darunter, Bodenschlitze), 230-V-Bereich hinten mit C14 und
Haube (28), Steuerraum vorn an der Bedienseite (ESP32 auf Lochraster, USB in
der Vorderwand, Antenne am Rand), DC/DC-Mulde, Reserve Stufe 2 (INA226,
Shunt-Augen), Kabelkanal, Kabelbinder-Bruecken. Rueckwand: C14, XT60, GX12-8.
Koordinaten = Baugruppe. Gedruckt mit dem Boden auf dem Bett; die Nut hat
eine 45-Grad-Decke (stuetzfrei)."""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from params import parameters as P
from scripts import _sockel as SK
from scripts._geom_utils import export_part, find_part, part_filename_stem



def build():
    return SK.kasten()


if __name__ == "__main__":
    solid = build()
    bb = solid.val().BoundingBox()
    print(f"Steuerkasten BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
          f"gueltig {solid.val().isValid()}")
    export_part(solid, "out/parts", part_filename_stem(find_part(P.PARTS, "Steuerkasten")))

import cadquery as cq
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "out" / "test"
out.mkdir(parents=True, exist_ok=True)

cyl = cq.Workplane("XY").circle(10).extrude(20)

cq.exporters.export(cyl, str(out / "test_cylinder.step"))
cq.exporters.export(
    cyl, str(out / "test_cylinder.stl"),
    tolerance=0.01, angularTolerance=0.5,
)
print("OK: STEP und STL geschrieben nach", out)

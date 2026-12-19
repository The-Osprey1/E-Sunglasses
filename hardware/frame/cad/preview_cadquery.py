"""Build the frame from recipe.py with CadQuery (outside Fusion).

Makes print-ready STL files, STEP files that Fusion or SolidWorks can open, and preview
pictures. Run:  python preview_cadquery.py OUTPUT_FOLDER
Needs: pip install cadquery matplotlib
"""
import os
import sys

import cadquery as cq
from OCP.gp import gp_Trsf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recipe  # noqa: E402


def prism(shape, axis, a0, a1):
    kind, data = shape
    if axis == "z":
        wp = cq.Workplane(cq.Plane(origin=(0, 0, a0), xDir=(1, 0, 0), normal=(0, 0, 1)))
        conv = lambda u, v: (u, v)
    elif axis == "x":
        wp = cq.Workplane(cq.Plane(origin=(a0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)))
        conv = lambda u, v: (u, v)           # (y, z)
    else:
        wp = cq.Workplane(cq.Plane(origin=(0, a0, 0), xDir=(0, 0, 1), normal=(0, 1, 0)))
        conv = lambda u, v: (v, u)           # given (x, z) -> local (z, x)
    if kind == "poly":
        pts = [conv(u, v) for (u, v) in data]
        sk = wp.polyline(pts).close()
    else:
        cx, cy, r = data
        sk = wp.center(*conv(cx, cy)).circle(r)
    return sk.extrude(a1 - a0)


def build(ops):
    body = None
    for op, shape, axis, a0, a1 in ops:
        solid = prism(shape, axis, a0, a1)
        if op == "new":
            body = solid
        elif op == "join":
            body = body.union(solid)
        else:
            body = body.cut(solid)
    return body.val()


def placed(shape, placement):
    (ox, oy, oz), xa, ya, za = placement
    t = gp_Trsf()
    t.SetValues(xa[0], ya[0], za[0], ox,
                xa[1], ya[1], za[1], oy,
                xa[2], ya[2], za[2], oz)
    return cq.Shape.cast(shape.wrapped.Moved(cq.Location(t).wrapped))


def main(out):
    os.makedirs(out, exist_ok=True)
    asm = cq.Assembly(name="Glasses frame v0a")
    built = []
    for name, ops, _print_xy, placement in recipe.parts():
        shp = build(ops)
        assert shp.isValid(), name
        fn = name.lower().replace(" ", "-")
        cq.exporters.export(shp, os.path.join(out, f"{fn}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = shp.BoundingBox()
        print(f"{name:16s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f} mm  volume {shp.Volume()/1000:5.2f} cm3")
        p = placed(shp, placement)
        built.append((name, p))
        asm.add(p, name=name)
    asm.export(os.path.join(out, "glasses-frame-v0a-assembled.step"))
    return built


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")

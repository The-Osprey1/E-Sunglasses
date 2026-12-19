# ---------------------------------------------------------------------------------------
# Fusion builder. make_fusion_script.py pastes recipe.py above this part to make one
# self-contained script, GlassesFrame.py, that Fusion can run.
# ---------------------------------------------------------------------------------------
import traceback

import adsk.core
import adsk.fusion

# True: show the glasses put together. False: lay every part flat, ready for printing.
SHOW_ASSEMBLED = True

CM = 0.1  # Fusion's programming interface works in centimetres


def _pt3(axis, a, u, v):
    """Model point (cm) on the plane axis = a, from in-plane coordinates (mm)."""
    if axis == "z":
        x, y, z = u, v, a
    elif axis == "x":
        x, y, z = a, u, v
    else:
        x, y, z = u, a, v
    return adsk.core.Point3D.create(x * CM, y * CM, z * CM)


_PLANE_CACHE = {}


def _plane(comp, axis, a):
    """Construction plane where the coordinate `axis` equals `a` (mm)."""
    base = {"z": comp.xYConstructionPlane, "x": comp.yZConstructionPlane, "y": comp.xZConstructionPlane}[axis]
    if abs(a) < 1e-9:
        return base
    key = (comp.name, axis, round(a, 4))
    if key in _PLANE_CACHE:
        return _PLANE_CACHE[key]
    idx = {"x": 0, "y": 1, "z": 2}[axis]
    planes = comp.constructionPlanes
    for sign in (1.0, -1.0):
        inp = planes.createInput()
        inp.setByOffset(base, adsk.core.ValueInput.createByReal(sign * a * CM))
        pl = planes.add(inp)
        o = pl.geometry.origin
        if abs((o.x, o.y, o.z)[idx] / CM - a) < 1e-3:
            break
        pl.deleteMe()  # it went the other way: try again with the opposite sign
    pl.isLightBulbOn = False
    _PLANE_CACHE[key] = pl
    return pl


def _sketch_shape(comp, axis, shape, a0=0.0):
    sk = comp.sketches.add(_plane(comp, axis, a0))
    sk.isComputeDeferred = True
    kind, data = shape
    if kind == "poly":
        pts = [sk.modelToSketchSpace(_pt3(axis, a0, u, v)) for (u, v) in data]
        lines = sk.sketchCurves.sketchLines
        first = lines.addByTwoPoints(pts[0], pts[1])
        prev = first
        for q in pts[2:]:
            prev = lines.addByTwoPoints(prev.endSketchPoint, q)
        lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
    else:
        cu, cv, r = data
        c = sk.modelToSketchSpace(_pt3(axis, a0, cu, cv))
        sk.sketchCurves.sketchCircles.addByCenterRadius(c, r * CM)
    sk.isComputeDeferred = False
    # The sketch normal may point either way along the axis: find out which.
    n = sk.xDirection.crossProduct(sk.yDirection)
    want = {"z": (0, 0, 1), "x": (1, 0, 0), "y": (0, 1, 0)}[axis]
    sign = 1.0 if (n.x * want[0] + n.y * want[1] + n.z * want[2]) > 0 else -1.0
    return sk, sign


def _extrude(comp, sk, sign, a0, a1, op, target):
    ops = {"new": adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
           "join": adsk.fusion.FeatureOperations.JoinFeatureOperation,
           "cut": adsk.fusion.FeatureOperations.CutFeatureOperation}
    prof = sk.profiles.item(0)
    if sk.profiles.count > 1:
        # pick the biggest region (a single closed outline gives one profile)
        best = 0
        for i in range(sk.profiles.count):
            ar = sk.profiles.item(i).areaProperties().area
            if ar > best:
                best, prof = ar, sk.profiles.item(i)
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, ops[op])
    direction = (adsk.fusion.ExtentDirections.PositiveExtentDirection if sign > 0
                 else adsk.fusion.ExtentDirections.NegativeExtentDirection)
    dist = adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal((a1 - a0) * CM))
    inp.setOneSideExtent(dist, direction)
    if op != "new" and target is not None:
        inp.participantBodies = [target]
    feat = ext.add(inp)
    return feat


def _matrix(origin, xa, ya, za):
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(
        adsk.core.Point3D.create(origin[0] * CM, origin[1] * CM, origin[2] * CM),
        adsk.core.Vector3D.create(*xa), adsk.core.Vector3D.create(*ya), adsk.core.Vector3D.create(*za))
    return m


def _expected_box(ops):
    """Bounding box (mm) from the solid-adding steps, to check the result."""
    lo, hi = [1e9] * 3, [-1e9] * 3
    for op, shape, axis, a0, a1 in ops:
        if op == "cut":
            continue
        kind, data = shape
        if kind == "poly":
            us = [q[0] for q in data]; vs = [q[1] for q in data]
        else:
            cu, cv, r = data
            us = [cu - r, cu + r]; vs = [cv - r, cv + r]
        if axis == "z":
            rng = [(min(us), max(us)), (min(vs), max(vs)), (a0, a1)]
        elif axis == "x":
            rng = [(a0, a1), (min(us), max(us)), (min(vs), max(vs))]
        else:
            rng = [(min(us), max(us)), (a0, a1), (min(vs), max(vs))]
        for i in range(3):
            lo[i] = min(lo[i], rng[i][0]); hi[i] = max(hi[i], rng[i][1])
    return lo, hi


def build_part(root, name, ops, matrix, report):
    # Build in the part's own coordinates first, then move it into place.
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    _PLANE_CACHE.clear()  # planes belong to one component only
    body = None
    for i, (op, shape, axis, a0, a1) in enumerate(ops):
        try:
            sk, sign = _sketch_shape(comp, axis, shape, a0)
            feat = _extrude(comp, sk, sign, a0, a1, op, body)
            if op == "new":
                body = feat.bodies.item(0)
                body.name = name
            sk.isVisible = False
        except Exception:
            report.append(f"{name}: step {i + 1} ({op}) failed: {traceback.format_exc(limit=1).strip()}")
    # Check the size against the recipe.
    if body is not None:
        bb = body.boundingBox
        lo, hi = _expected_box(ops)
        got = [(bb.maxPoint.x - bb.minPoint.x) / CM, (bb.maxPoint.y - bb.minPoint.y) / CM,
               (bb.maxPoint.z - bb.minPoint.z) / CM]
        want = [hi[i] - lo[i] for i in range(3)]
        if any(abs(got[i] - want[i]) > 0.6 for i in range(3)):
            report.append(f"{name}: size {got[0]:.1f} x {got[1]:.1f} x {got[2]:.1f} mm, "
                          f"expected about {want[0]:.1f} x {want[1]:.1f} x {want[2]:.1f} mm")
        try:
            vol = body.physicalProperties.volume  # cm3
            report.append(f"{name}: OK, {vol:.1f} cm3 (about {vol * 1.24:.0f} g of solid PLA)")
        except Exception:
            report.append(f"{name}: OK")
    try:
        occ.transform2 = matrix
    except Exception:
        occ.transform = matrix
    return occ


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        report = []
        for name, ops, (dx, dy), placement in parts():
            if SHOW_ASSEMBLED:
                m = _matrix(*placement)
            else:
                m = _matrix((dx, dy, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
            build_part(root, name, ops, m, report)
        try:
            design.snapshots.add()  # keep the part positions
        except Exception:
            pass
        app.activeViewport.fit()
        ui.messageBox("Glasses frame v0a built.\n\n" + "\n".join(report), "Glasses frame")
    except Exception:
        if ui:
            ui.messageBox("Something went wrong:\n{}".format(traceback.format_exc()))

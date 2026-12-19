# GlassesFrame.py - builds the electronic sunglasses frame (v0a) in Autodesk Fusion.
# MADE BY make_fusion_script.py: edit recipe.py or fusion_backend.py, then run that again.
# You can also change the numbers in P below directly and run this script again in Fusion.

# Glasses frame v0a: the shared "recipe" for every part.
#
# This file only describes shapes. Two builders read it:
#   - the Fusion script (GlassesFrame.py, made by make_fusion_script.py), which builds
#     the parts inside Autodesk Fusion with a normal, editable timeline;
#   - preview_cadquery.py, which builds the same parts outside Fusion to check them,
#     export STEP and STL files, and draw preview pictures.
#
# All sizes are in millimetres. Change a number in P, then run the script again.
#
# Coordinates used while designing each part:
#   Front:  x across the face, y up, z from the world side (z = 0) to the eye side.
#           It prints exactly like this, world side down on the bed.
#   Temple: x along the arm from the hinge end, y up, z = thickness (z = top = inner face).
#   Box:    x along the arm, y up, z outward from the head.

import math

P = dict(
    # ---- Light valve (Adafruit small liquid crystal light valve) ----
    valve_w=36.0,          # valve glass width and height (square)
    valve_clear=0.3,       # gap around the valve on each side
    stack_t=2.2,           # thickness of the lens stack (valve with both films; add shield later)
    view_w=33.0,           # see-through opening on the eye side
    bezel_t=1.2,           # front retaining bezel thickness
    bezel_ledge=1.8,       # how far the bezel overlaps the frame around the valve
    lip_t=2.0,             # eye-side lip that the valve rests against

    # ---- Face ----
    pd=64.0,               # distance between lens centres (pupil distance). Measure yours!
    front_w=140.0,         # overall front width, end to end (measure across your temples)
    rim=2.5,               # frame material around the bezel step
    brow=4.0,              # extra height on top that carries the wire groove
    nose_bottom_w=24.0,    # nose opening width at the bottom
    nose_top_w=14.0,       # nose opening width at the top
    nose_h=18.0,           # nose opening height
    end_drop=24.0,         # how far the side end pieces reach down from the top

    # ---- Wires ----
    groove_w=2.6,          # wire groove width (eye side)
    groove_d=1.2,          # wire groove depth
    wire_slot_len=12.0,    # slot through the lip where the valve wires come out

    # ---- Light sensor (Adafruit VEML7700, 25.4 x 17.8 mm) sits in the bridge, facing forward ----
    sensor_w=18.2,         # board width + clearance (board stands upright)
    sensor_h=25.8,         # board height + clearance
    sensor_wall=0.9,       # plastic in front of the board
    sensor_window=6.0,     # square window for the sensor chip
    sensor_window_y=0.0,   # move the window up (+) or down (-) from the board centre
    plug_w=8.0,            # notch at the top for the STEMMA QT cable plug

    # ---- Hinge (15 mm stainless plate hinge) - MEASURE YOURS AND UPDATE ----
    lug_len=10.0,          # how far the hinge block sticks back from the front
    lug_t=4.0,             # hinge block thickness (same as temple thickness)
    lug_h=12.0,            # hinge block height
    leaf_len=6.0,          # flat leaf length (barrel edge to leaf end)
    leaf_w=4.0,            # leaf width
    leaf_t=0.9,            # leaf thickness (pocket depth)
    hole_d=1.1,            # pilot hole for the eyeglass screws (about M1.4)
    hole_1=1.9,            # first screw hole, from the barrel end of the leaf
    hole_2=4.4,            # second screw hole
    hinge_gap=0.4,         # gap between the hinge block and the temple end
    temple_bevel=3.5,      # bevel on the temple end so the arm can open a little past square

    # ---- Temples (arms) ----
    temple_t=4.0,          # thickness
    temple_h=8.0,          # height of the straight part
    temple_straight=100.0, # straight length from hinge to the ear bend
    ear_len=42.0,          # length of the part behind the ear
    ear_angle=28.0,        # how much the ear part bends down (degrees)
    ear_h=5.0,             # height of the ear part

    # ---- Electronics box (QT Py M0, 20.6 x 17.8 mm) clips onto the right temple ----
    box_in_l=26.0,         # inside length (along the arm)
    box_in_h=20.0,         # inside height
    box_in_d=7.5,          # inside depth (outward)
    box_wall=1.6,
    box_fit=0.25,          # clearance around the temple in the sleeve
    box_inner_skin=1.0,    # plastic between the temple and the head
    box_floor=1.2,         # plastic between the temple and the board
    box_offset=16.0,       # distance from the hinge to the front of the box
    usb_w=10.0, usb_h=4.5, # USB-C opening in the back wall
    pad_w=9.0, pad_d=0.4,  # touch pad recesses on the lid (for copper tape)
    lid_t=1.2, lid_tongue=1.5, lid_fit=0.15,
)

# Which temple carries the box and where the wires leave the front: +1 = the +x side.
ELECTRONICS_SIDE = 1


# ------------------------------------------------------------------ helpers
def rect(x0, y0, x1, y1):
    return ("poly", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def rrect(x0, y0, x1, y1, r_bl=0, r_br=0, r_tr=0, r_tl=0, seg=6):
    """Rectangle with chosen rounded corners (bottom-left, bottom-right, top-right, top-left)."""
    pts = []
    for (r, ox, oy, a0, cx, cy) in (
        (r_bl, x0 + r_bl, y0 + r_bl, 180, x0, y0),
        (r_br, x1 - r_br, y0 + r_br, 270, x1, y0),
        (r_tr, x1 - r_tr, y1 - r_tr, 0, x1, y1),
        (r_tl, x0 + r_tl, y1 - r_tl, 90, x0, y1),
    ):
        if r <= 0:
            pts.append((cx, cy))
            continue
        for i in range(seg + 1):
            a = math.radians(a0 + 90.0 * i / seg)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return ("poly", pts)


def circle(cx, cy, d):
    return ("circle", (cx, cy, d / 2.0))


def poly(pts):
    return ("poly", list(pts))


def mirror_x(shape):
    kind, data = shape
    if kind == "poly":
        return ("poly", [(-x, y) for (x, y) in reversed(data)])
    cx, cy, r = data
    return ("circle", (-cx, cy, r))


# An operation: (op, shape, axis, a0, a1)
#   op   "new" | "join" | "cut"
#   axis "z": shape points are (x, y), solid runs from z=a0 to z=a1
#        "x": shape points are (y, z), solid runs from x=a0 to x=a1
#        "y": shape points are (x, z), solid runs from y=a0 to y=a1


# ------------------------------------------------------------------ derived sizes
def sizes(p=P):
    s = dict(p)
    s["pocket"] = p["valve_w"] + 2 * p["valve_clear"]           # 36.6
    s["step"] = s["pocket"] + 2 * p["bezel_ledge"]               # 40.2
    s["rim_out"] = s["step"] + 2 * p["rim"]                      # 45.2
    s["T"] = p["bezel_t"] + p["stack_t"] + p["lip_t"]            # front thickness 5.4
    s["H"] = s["rim_out"] + p["brow"]                            # front height
    s["cy"] = s["rim_out"] / 2.0                                 # lens centre height
    s["cx"] = p["pd"] / 2.0                                      # lens centre x
    s["lug_y"] = s["H"] - p["brow"] - p["end_drop"] / 2.0 - 2.0  # hinge block centre height
    return s


# ------------------------------------------------------------------ front
def front(p=P):
    s = sizes(p)
    T, H, cx, cy = s["T"], s["H"], s["cx"], s["cy"]
    W2 = p["front_w"] / 2.0
    ro = s["rim_out"] / 2.0
    ops = []

    # Bridge block, brow, two rims and two end pieces.
    ops.append(("new", rect(-(cx - ro) - 1, 0, (cx - ro) + 1, H), "z", 0, T))
    for sx in (-1, 1):
        x0, x1 = sx * cx - ro, sx * cx + ro
        r = rrect(x0, 0, x1, H - p["brow"] + 1,
                  r_bl=6, r_br=6)
        ops.append(("join", r, "z", 0, T))
    ops.append(("join", rrect(-W2, H - p["brow"] - p["end_drop"], W2, H,
                              r_bl=4, r_br=4, r_tr=5, r_tl=5), "z", 0, T))

    # Nose opening.
    nb, nt, nh = p["nose_bottom_w"] / 2, p["nose_top_w"] / 2, p["nose_h"]
    ops.append(("cut", poly(_nose(nb, nt, nh)), "z", -1, T + 1))

    for sx in (-1, 1):
        lx = sx * cx
        # Bezel step (world side), valve pocket, eye-side view opening.
        st, pk, vw = s["step"] / 2, s["pocket"] / 2, p["view_w"] / 2
        ops.append(("cut", rect(lx - st, cy - st, lx + st, cy + st), "z", -1, p["bezel_t"]))
        ops.append(("cut", rect(lx - pk, cy - pk, lx + pk, cy + pk), "z", -1, p["bezel_t"] + p["stack_t"]))
        ops.append(("cut", rrect(lx - vw, cy - vw, lx + vw, cy + vw, 3, 3, 3, 3), "z", -1, T + 1))
        # Wire slot through the lip on the temple side of each valve.
        xa, xb = sx * (vw + 0.2), sx * (pk + 0.2)
        x0, x1 = min(lx + xa, lx + xb), max(lx + xa, lx + xb)
        hl = p["wire_slot_len"] / 2
        ops.append(("cut", rect(x0, cy - hl, x1, cy + hl), "z", -1, T + 1))
        # Groove from the slot up to the brow groove (eye side).
        g0 = sx * (pk - 0.8)
        g1 = sx * (pk - 0.8 + p["groove_w"])
        gx0, gx1 = min(lx + g0, lx + g1), max(lx + g0, lx + g1)
        ops.append(("cut", rect(gx0, cy - hl, gx1, H - p["brow"] / 2 + p["groove_w"] / 2),
                    "z", T - p["groove_d"], T + 1))

    # Brow groove: runs from the far valve groove to the electronics side end.
    es = ELECTRONICS_SIDE
    far = -es * (cx + s["pocket"] / 2 - 0.8 + p["groove_w"])
    gy0 = H - p["brow"] / 2 - p["groove_w"] / 2
    ops.append(("cut", rect(min(far, es * (W2 + 1)), gy0, max(far, es * (W2 + 1)), gy0 + p["groove_w"]),
                "z", T - p["groove_d"], T + 1))

    # Light sensor pocket in the bridge (open on the eye side), window, plug notch.
    sw, sh = p["sensor_w"] / 2, p["sensor_h"]
    top = H - 1.6
    ops.append(("cut", rect(-sw, top - sh, sw, top), "z", p["sensor_wall"], T + 1))
    wy = top - sh / 2 + p["sensor_window_y"]
    ww = p["sensor_window"] / 2
    ops.append(("cut", rrect(-ww, wy - ww, ww, wy + ww, 1, 1, 1, 1), "z", -1, T + 1))
    ops.append(("cut", rect(-p["plug_w"] / 2, top - 2, p["plug_w"] / 2, H + 1), "z", p["sensor_wall"], T + 1))

    # Hinge blocks behind the end pieces, with leaf pockets and screw holes on the inner face.
    ly = s["lug_y"]
    for sx in (-1, 1):
        xo = sx * W2
        xi = sx * (W2 - p["lug_t"])
        ops.append(("join", rect(ly - p["lug_h"] / 2, T - 0.5, ly + p["lug_h"] / 2, T + p["lug_len"]),
                    "x", min(xo, xi), max(xo, xi)))
        zend = T + p["lug_len"]
        lw = p["leaf_w"] / 2
        pk0, pk1 = xi, xi + sx * p["leaf_t"]
        ops.append(("cut", rect(ly - lw, zend - p["leaf_len"], ly + lw, zend + 1),
                    "x", min(pk0, pk1), max(pk0, pk1)))
        for h in (p["hole_1"], p["hole_2"]):
            ops.append(("cut", circle(ly, zend - h, p["hole_d"]), "x",
                        min(xo, xi) - 1, max(xo, xi) + 1))
    return ops


def _nose(nb, nt, nh):
    """Nose opening outline: straight-ish sides that curve into a round top."""
    out = [(-nb, -1), (nb, -1)]
    n = 10
    # right side, bottom to the start of the top arc
    for i in range(n + 1):
        t = i / n
        y = t * (nh - nt)
        x = nt + (nb - nt) * (1 - t) ** 1.6
        out.append((x, y))
    for i in range(1, 12):
        a = math.radians(180.0 * i / 12)
        out.append((nt * math.cos(a), nh - nt + nt * math.sin(a)))
    for i in range(n, -1, -1):
        t = i / n
        y = t * (nh - nt)
        x = nt + (nb - nt) * (1 - t) ** 1.6
        out.append((-x, y))
    return out


# ------------------------------------------------------------------ bezel
def bezel(p=P):
    s = sizes(p)
    a = s["step"] / 2 - 0.15
    v = p["view_w"] / 2
    return [
        ("new", rrect(-a, -a, a, a, 1, 1, 1, 1), "z", 0, p["bezel_t"]),
        ("cut", rrect(-v, -v, v, v, 3, 3, 3, 3), "z", -1, p["bezel_t"] + 1),
    ]


# ------------------------------------------------------------------ temple
def temple(p=P, mirrored=False):
    t, h = p["temple_t"], p["temple_h"]
    L = p["temple_straight"]
    ang = math.radians(p["ear_angle"])
    eh = p["ear_h"]
    # Straight part with a rounded hinge end.
    shapes = []
    shapes.append(("new", rrect(0, 0, L, h, 1, 0, 0, 1), "z", 0, t))
    # Ear part: a band going down and back from the end of the straight part.
    sx, sy = L - 4, h / 2 + 0.5
    dx, dy = math.cos(ang), -math.sin(ang)
    nx, ny = -dy, dx
    e = p["ear_len"]
    band = [(sx + nx * h / 2, sy + ny * h / 2),
            (sx - nx * h / 2, sy - ny * h / 2),
            (sx + dx * e - nx * eh / 2, sy + dy * e - ny * eh / 2),
            (sx + dx * e + nx * eh / 2, sy + dy * e + ny * eh / 2)]
    shapes.append(("join", poly(band), "z", 0, t))
    shapes.append(("join", circle(sx + dx * e, sy + dy * e, eh), "z", 0, t))
    # Hinge leaf pocket and screw holes on the inner face (top, z = t).
    lw = p["leaf_w"] / 2
    shapes.append(("cut", rect(-1, h / 2 - lw, p["leaf_len"], h / 2 + lw), "z", t - p["leaf_t"], t + 1))
    for hh in (p["hole_1"], p["hole_2"]):
        shapes.append(("cut", circle(hh, h / 2, p["hole_d"]), "z", -1, t + 1))
    # Bevel on the outer face (z = 0) at the hinge end: points are (x, z), cut along y.
    bv = p["temple_bevel"]
    sb = 0.6 / bv
    shapes.append(("cut", poly([(-1, -1), (bv, -1), (bv, 0), (-1, 0.6 + sb)]), "y", -1, h + 1))
    if mirrored:
        shapes = [(op, mirror_x(sh), ax, a0, a1) for (op, sh, ax, a0, a1) in shapes]
    return shapes


# ------------------------------------------------------------------ electronics box
def box_sizes(p=P):
    w = p["box_wall"]
    L = p["box_in_l"] + 2 * w
    Hh = p["box_in_h"] + 2 * w
    tun_t = p["temple_t"] + 2 * p["box_fit"]
    tun_h = p["temple_h"] + 2 * p["box_fit"]
    z_tun0 = p["box_inner_skin"]
    z_cav0 = z_tun0 + tun_t + p["box_floor"]
    D = z_cav0 + p["box_in_d"]
    return dict(L=L, H=Hh, D=D, tun_t=tun_t, tun_h=tun_h, z_tun0=z_tun0, z_cav0=z_cav0)


def box(p=P):
    b = box_sizes(p)
    w = p["box_wall"]
    L, Hh, D = b["L"], b["H"], b["D"]
    ops = [("new", rrect(0, 0, L, Hh, 2, 2, 2, 2), "z", 0, D)]
    # Cavity for the QT Py (open on top; the lid closes it).
    ops.append(("cut", rrect(w, w, L - w, Hh - w, 1, 1, 1, 1), "z", b["z_cav0"], D + 1))
    # Sleeve that slides over the temple.
    yc = Hh / 2
    ops.append(("cut", rect(-1, yc - b["tun_h"] / 2, L + 1, yc + b["tun_h"] / 2),
                "z", b["z_tun0"], b["z_tun0"] + b["tun_t"]))
    # USB-C opening in the back wall (x = 0 end), wire entry in the front wall (x = L end).
    ops.append(("cut", rect(yc - p["usb_w"] / 2, b["z_cav0"], yc + p["usb_w"] / 2,
                            b["z_cav0"] + p["usb_h"]), "x", -1, w + 1))
    ops.append(("cut", rect(Hh - w - 7, b["z_cav0"] + 0.5, Hh - w - 1, D + 1), "x", L - w - 1, L + 1))
    return ops


def lid(p=P):
    b = box_sizes(p)
    w = p["box_wall"]
    L, Hh = b["L"], b["H"]
    f = p["lid_fit"]
    ops = [("new", rrect(0, 0, L, Hh, 2, 2, 2, 2), "z", 0, p["lid_t"])]
    # Tongue that presses into the box opening.
    ops.append(("join", rect(w + f, w + f, L - w - f, Hh - w - f), "z", p["lid_t"] - 0.01,
                p["lid_t"] + p["lid_tongue"]))
    ops.append(("cut", rect(w + f + 1.2, w + f + 1.2, L - w - f - 1.2, Hh - w - f - 1.2), "z",
                p["lid_t"], p["lid_t"] + p["lid_tongue"] + 1))
    # Two touch pad recesses on the outside face (z = 0), each with a wire hole.
    pw = p["pad_w"] / 2
    for cxp in (L * 0.27, L * 0.73):
        cyp = Hh / 2
        ops.append(("cut", rrect(cxp - pw, cyp - pw, cxp + pw, cyp + pw, 1.5, 1.5, 1.5, 1.5), "z", -1, p["pad_d"]))
        ops.append(("cut", circle(cxp, cyp, 1.2), "z", -1, p["lid_t"] + 1))
    return ops


# ------------------------------------------------------------------ part list and placement
def parts(p=P):
    """Each part: name, ops, print position (dx, dy), assembled placement.

    Assembled placement is (origin, x_axis, y_axis, z_axis) in the front's coordinates.
    """
    s = sizes(p)
    b = box_sizes(p)
    W2 = p["front_w"] / 2
    T = s["T"]
    es = ELECTRONICS_SIDE
    zt = T + p["lug_len"] + p["hinge_gap"]                     # temple front end
    ty = s["lug_y"] - p["temple_h"] / 2                        # temple bottom
    out = []
    out.append(("Front", front(p), (0, 0), ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))))
    for sx, nm in ((-1, "Bezel L"), (1, "Bezel R")):
        out.append((nm, bezel(p), (sx * 25, -30),
                    ((sx * s["cx"], s["cy"], 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))))
    # +x temple: its x runs to the back (+z), its z (inner face) points to -x.
    out.append(("Temple R" if es > 0 else "Temple L", temple(p), (-70, 75),
                ((W2, ty, zt), (0, 0, 1), (0, 1, 0), (-1, 0, 0))))
    out.append(("Temple L" if es > 0 else "Temple R", temple(p, mirrored=True), (70, 115),
                ((-W2, ty, zt), (0, 0, -1), (0, 1, 0), (1, 0, 0))))
    # Box on the +x temple: box x runs toward the front (so -z), box z points outward (+x).
    bz0 = zt + p["box_offset"]
    out.append(("Electronics box", box(p), (-60, -80),
                ((W2 - p["temple_t"] - p["box_fit"] - b["z_tun0"], s["lug_y"] - b["H"] / 2, bz0 + b["L"]),
                 (0, 0, -1), (0, 1, 0), (1, 0, 0))))
    # Lid sits on the box opening, its outside face (z = 0) facing outward.
    out.append(("Box lid", lid(p), (-20, -80),
                ((W2 - p["temple_t"] - p["box_fit"] - b["z_tun0"] + b["D"] + p["lid_t"],
                  s["lug_y"] - b["H"] / 2, bz0),
                 (0, 0, 1), (0, 1, 0), (-1, 0, 0))))
    if es < 0:
        raise NotImplementedError("Only ELECTRONICS_SIDE = 1 is set up for the assembled view.")
    return out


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

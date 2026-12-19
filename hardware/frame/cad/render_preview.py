"""Draw preview pictures of the frame. Run: python render_preview.py OUTPUT_FOLDER"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recipe  # noqa: E402
from preview_cadquery import build, placed  # noqa: E402

COLORS = {"Front": "#3b4a5a", "Bezel L": "#56677a", "Bezel R": "#56677a",
          "Temple R": "#3b4a5a", "Temple L": "#3b4a5a",
          "Electronics box": "#c9772b", "Box lid": "#e0a050",
          "Light valve": "#1d2a33", "Light sensor": "#2e7d4f", "QT Py": "#2b5fa8"}


def dummies():
    """Stand-in blocks for the bought parts, in assembled position."""
    p = recipe.P
    s = recipe.sizes()
    out = []
    for sx in (-1, 1):
        v = p["valve_w"] / 2
        out.append(("Light valve", cq.Workplane().box(36, 36, p["stack_t"], centered=(True, True, False))
                    .translate((sx * s["cx"], s["cy"], p["bezel_t"])).val()))
    top = s["H"] - 1.6
    out.append(("Light sensor", cq.Workplane().box(17.8, 25.4, 1.6, centered=(True, True, False))
                .translate((0, top - p["sensor_h"] / 2, s["T"] - 1.6)).val()))
    return out


def tris(shape, tol=0.15):
    vs, ts = shape.tessellate(tol, 0.3)
    v = np.array([[q.x, q.y, q.z] for q in vs])
    return v[np.array(ts)]


def draw(ax, items, elev, azim, light=(0.3, 0.5, 0.8)):
    L = np.array(light) / np.linalg.norm(light)
    allv = []
    for name, shp in items:
        T = tris(shp)
        # map model (x, y, z) -> plot (x, -z, y) so "up" is up and the wearer looks along -plot_y
        T = T[:, :, [0, 2, 1]] * np.array([1, -1, 1])
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        shade = 0.45 + 0.55 * np.abs(n @ L)
        base = np.array(matplotlib.colors.to_rgb(COLORS.get(name, "#888888")))
        fc = np.clip(base[None, :] * shade[:, None] * 1.25, 0, 1)
        ax.add_collection3d(Poly3DCollection(T, facecolors=fc, edgecolors="none"))
        allv.append(T.reshape(-1, 3))
    V = np.vstack(allv)
    mn, mx = V.min(0), V.max(0)
    c = (mn + mx) / 2
    r = (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1), zoom=1.15)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()


def main(out):
    os.makedirs(out, exist_ok=True)
    parts = [(name, placed(build(ops), pl)) for name, ops, _, pl in recipe.parts()]
    items = parts + dummies()
    views = [("view-eye-side.png", 18, -62, "Eye side (what you see when wearing them)"),
             ("view-world-side.png", 22, 125, "World side (what other people see)"),
             ("view-top.png", 89, -90, "Top view"),
             ("view-front.png", 0, 90, "Straight-on, world side")]
    for fn, el, az, title in views:
        fig = plt.figure(figsize=(9, 7), dpi=130)
        ax = fig.add_subplot(111, projection="3d")
        draw(ax, items, el, az)
        ax.set_title(title)
        fig.tight_layout()
        fig.savefig(os.path.join(out, fn), bbox_inches="tight")
        plt.close(fig)
    # Print plate view: each part as it lies on the printer bed.
    fig = plt.figure(figsize=(11, 8), dpi=130)
    ax = fig.add_subplot(111, projection="3d")
    flat = []
    for name, ops, (dx, dy), _ in recipe.parts():
        shp = build(ops).translate(cq.Vector(dx, dy, 0))
        flat.append((name, shp))
    # plate is in XY; draw with z up
    L = np.array((0.3, -0.4, 0.85)); L /= np.linalg.norm(L)
    allv = []
    for name, shp in flat:
        T = tris(shp)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        shade = 0.45 + 0.55 * np.abs(n @ L)
        base = np.array(matplotlib.colors.to_rgb(COLORS.get(name, "#888")))
        ax.add_collection3d(Poly3DCollection(T, facecolors=np.clip(base * shade[:, None] * 1.25, 0, 1), edgecolors="none"))
        allv.append(T.reshape(-1, 3))
    V = np.vstack(allv); mn, mx = V.min(0), V.max(0); c = (mn + mx) / 2; r = (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1), zoom=1.35); ax.view_init(elev=55, azim=-90); ax.set_axis_off()
    ax.set_title("Parts laid out for printing")
    fig.tight_layout(); fig.savefig(os.path.join(out, "view-print-layout.png"), bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")

"""Barber shop. Run from the project root: python tools/barber_shop.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "barber_shop.svg")


def ell(cx, cz, rx, rz, y, fill, stroke=None, sw=1.5, n=32):
    """A flat ellipse on a horizontal plane at height y."""
    ring = [P(cx + rx * math.cos(2 * math.pi * i / n), y, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
    r.poly(ring, fill, stroke=stroke, sw=sw)


def cylinder(cx, cz, rad, y0, y1, color, top=None, n=24, sw=1.5):
    """Upright round object (silhouette = convex hull of its two rings)."""
    def ring(y):
        return [P(cx + rad * math.cos(2 * math.pi * i / n), y, cz + rad * math.sin(2 * math.pi * i / n)) for i in range(n)]
    pts_all = sorted(set(ring(y0) + ring(y1)))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts_all:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts_all):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    r.poly(hull, color, sw=sw)
    r.poly(ring(y1), top or shade(color, 0.22), sw=sw)


# ---------------- walls and floor: white-ish tiles, sage dado ----------------
shell(r, wall=C["linen"], wall_lt=C["paper"], wall_dk=shade(C["linen"], -0.3),
      floor=C["grey"], paper="tiles", floor_kind="tiles", dado_color=C["sage_dk"], dado=0.0)
# dado = 0 gives plain tiles up to the cornice; add a sage skirting strip
r.wall_rect(-5.0, 5.0, 0.0, 0.5, C["sage_dk"], sw=1.5)
r.wall_rect(-5.0, 5.0, 0.5, 0.56, C["brass"], sw=1.2)

# ---------------- back-wall mirror (big, over the basin) ----------------
r.wall_rect(0.8, 4.0, 1.5, 3.75, C["brass"], sw=2.5)                          # frame
r.wall_rect(0.95, 3.85, 1.65, 3.6, C["grey_lt"], sw=1.5)                      # glass
r.line3((1.4, 3.3, 0.002), (2.1, 2.5, 0.002), C["paper"], sw=5, op=0.45)
r.line3((2.3, 3.4, 0.002), (2.7, 2.9, 0.002), C["paper"], sw=3, op=0.35)
r.line3((3.1, 3.2, 0.002), (3.3, 2.7, 0.002), C["paper"], sw=2, op=0.3)
glow(r, 2.4, 2.6, 0.001, rx=340, ry=260)

# ---------------- shelf of bottles (back left) ----------------
r.box(-4.4, -1.4, 2.3, 2.38, 0, 0.35, C["wood"])                              # shelf
r.box(-4.4, -1.4, 0, 2.3, 0, 0.35, C["wood"])                                  # cabinet under the shelf
r.wall_rect(-4.3, -1.5, 0.12, 2.2, shade(C["wood"], 0.08), z=0.351, sw=1.5)  # cabinet doors
r.line3((-2.9, 0.15, 0.352), (-2.9, 2.18, 0.352), C["ink"], sw=1.2, op=0.5)
bottles = [(-4.1, 0.16, 0.45, C["navy_lt"]), (-3.7, 0.12, 0.6, C["wine_lt"]), (-3.3, 0.14, 0.5, C["sage_lt"]),
           (-2.8, 0.1, 0.7, C["brass"]), (-2.4, 0.13, 0.42, C["rose"]), (-2.0, 0.15, 0.55, C["paper"]),
           (-1.6, 0.11, 0.65, C["navy_lt"])]
for (bx, br, bh, col) in bottles:
    cylinder(bx, 0.18, br, 2.38, 2.38 + bh, col, top=C["paper"])
    r.box(bx - br * 0.5, bx + br * 0.5, 2.38 + bh, 2.38 + bh + 0.04, 0.16, 0.2, C["grey"], sw=1.0)   # cork

# ---------------- basin counter (back right) ----------------
r.floor_shadow(1.0, 3.8, 0, 0.7)
r.box(1.0, 3.8, 0, 0.9, 0, 0.7, C["wood"], top=C["wood_lt"])                  # cabinet and top
r.wall_rect(1.1, 3.7, 0.1, 0.8, shade(C["wood"], 0.08), z=0.701, sw=1.5)     # cupboard doors
r.line3((2.4, 0.1, 0.702), (2.4, 0.8, 0.702), C["ink"], sw=1.2, op=0.5)
ell(2.4, 0.4, 0.55, 0.28, 0.91, C["grey_lt"], stroke=C["ink"], sw=2)        # basin
ell(2.4, 0.4, 0.42, 0.2, 0.905, C["navy_lt"], stroke=None)                     # water
cylinder(2.4, 0.08, 0.04, 0.91, 1.3, C["brass_lt"], top=C["brass"])          # tap
r.box(2.37, 2.45, 1.3, 1.36, 0.02, 0.2, C["brass"], sw=1.2)

# ---------------- striped barber pole (front left) ----------------
px, pz = -3.9, 1.6
r.floor_shadow(-4.1, -3.7, 1.4, 1.8, grow=0.05, op=0.3)
r.box(-4.1, -3.7, 0, 0.12, 1.4, 1.8, C["grey"], sw=1.5)                       # base
bands = 7
band_h = 2.5 / bands
for i in range(bands):
    col = C["wine"] if i % 2 == 0 else C["linen"]
    cylinder(px, pz, 0.14, 0.12 + i * band_h, 0.12 + (i + 1) * band_h, col, top=col)
cylinder(px, pz, 0.17, 2.62, 2.72, C["brass"], top=C["brass_lt"])            # cap

# ---------------- barber chair (centre, facing the mirror) ----------------
cx, cz = -0.5, 2.5
r.floor_shadow(cx - 0.6, cx + 0.6, cz - 0.6, cz + 0.6, grow=0.2)
cylinder(cx, cz, 0.55, 0, 0.1, C["grey_lt"], top=C["grey_lt"])               # chrome foot
cylinder(cx, cz, 0.12, 0.1, 0.72, C["grey_lt"], top=C["linen"])             # column
r.box(cx - 0.4, cx + 0.4, 0.72, 0.82, cz - 0.42, cz + 0.42, C["wine"], top=C["wine_lt"])       # seat
r.box(cx - 0.42, cx + 0.42, 0.82, 1.9, cz - 0.5, cz - 0.36, C["wine"], top=C["wine_lt"])      # back rest
r.box(cx - 0.3, cx + 0.3, 1.9, 2.2, cz - 0.5, cz - 0.36, C["wine_lt"], top=C["rose"])         # head rest
r.box(cx - 0.44, cx - 0.36, 0.9, 1.0, cz - 0.3, cz + 0.36, C["grey_lt"], top=C["linen"])     # chrome arms
r.box(cx + 0.36, cx + 0.44, 0.9, 1.0, cz - 0.3, cz + 0.36, C["grey_lt"], top=C["linen"])
r.line3((cx - 0.4, 0.75, cz + 0.42), (cx + 0.4, 0.75, cz + 0.42), C["grey_lt"], sw=3)          # chrome trim
r.line3((cx - 0.42, 1.25, cz - 0.36), (cx + 0.42, 1.25, cz - 0.36), C["brass_lt"], sw=2, op=0.6)

# ---------------- tray of tools (beside the chair) ----------------
r.floor_shadow(0.6, 1.3, 2.0, 2.6, grow=0.05, op=0.3)
r.box(0.6, 1.3, 0, 0.85, 2.0, 2.6, C["wood_dk"], top=C["wood"])
r.box(0.7, 1.2, 0.85, 0.9, 2.1, 2.5, C["grey_lt"], top=C["linen"])
r.line3((0.8, 0.9, 2.3), (1.1, 0.9, 2.45), C["grey"], sw=2)                # scissors blade

# ---------------- wall lamps on the side walls ----------------
wall_lamp(r, -2.0, 3.4, 0.0)
wall_lamp(r, 4.5, 3.4, 0.0)

finish(r, OUT)

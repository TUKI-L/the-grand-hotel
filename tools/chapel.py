"""Small chapel. Run from the project root: python tools/chapel.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "chapel.svg")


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


def pew(x0, x1, z0, z1):
    """A wooden pew: seat on four legs, high backrest on the side nearest the camera."""
    r.floor_shadow(x0, x1, z0, z1)
    r.legs(x0 + 0.06, x1 - 0.06, 0.42, z0 + 0.04, z1 - 0.04, C["wood_dk"], t=0.08)
    r.box(x0, x1, 0.42, 0.52, z0, z1, C["wood"], top=C["wood_lt"])                         # seat
    r.box(x0, x1, 0.52, 1.15, z1 - 0.12, z1, C["wood"], top=C["wood_lt"])                   # backrest
    r.wall_rect(x0 + 0.1, x1 - 0.1, 0.62, 1.05, shade(C["wood"], 0.1), z=z1 + 0.001, sw=1.2)


# ---------------- walls and floor: grey stone, dark wood dado ----------------
shell(r, wall=C["grey"], wall_lt=C["grey_lt"], wall_dk=shade(C["grey"], -0.3),
      floor=C["linen_dk"], paper="brick", floor_kind="stone", dado_color=C["wood_dk"])

# ---------------- round stained-glass window (back wall) ----------------
WX, WY, WR = 0.0, 2.7, 0.8


def wedge(a0, a1, rad, color):
    steps = 10
    poly_pts = [P(WX, WY, 0)]
    for k in range(steps + 1):
        a = a0 + (a1 - a0) * k / steps
        poly_pts.append(P(WX + rad * math.cos(a), WY + rad * math.sin(a), 0))
    r.poly(poly_pts, color, sw=2.2)


panes = [C["wine"], C["navy_lt"], C["sage_lt"], C["brass_lt"], C["rose"], C["navy"], C["sage"], C["wine_lt"]]
for k in range(8):
    a0 = 2 * math.pi * k / 8
    a1 = 2 * math.pi * (k + 1) / 8
    wedge(a0, a1, WR, panes[k])
# inner ring and a centre medallion
for k in range(8):
    a0 = 2 * math.pi * k / 8 + 0.05
    a1 = 2 * math.pi * (k + 1) / 8 - 0.05
    wedge(a0, a1, WR * 0.52, C["paper"] if k % 2 else C["brass_lt"])
r.ellipse_on_wall(WX, WY, WR * 0.2, WR * 0.2, C["navy"], sw=2.2)
r.ellipse_on_wall(WX, WY, WR * 0.09, WR * 0.09, C["brass"], sw=1.5)
r.ellipse_on_wall(WX, WY, WR + 0.06, WR + 0.06, "none", stroke=C["wood_dk"], sw=5)   # stone frame
r.ellipse_on_wall(WX, WY, WR + 0.1, WR + 0.1, "none", stroke=C["brass"], sw=1.8, op=0.8)
glow(r, WX, WY, 0.002, rx=420, ry=330, cold=True)

# ---------------- wall lamps flanking the window ----------------
wall_lamp(r, -2.4, 3.0, 0.0)
wall_lamp(r, 2.4, 3.0, 0.0)

# ---------------- altar at the far end ----------------
ax0, ax1, az0, az1 = -0.95, 0.95, 0.5, 1.2
r.floor_shadow(ax0, ax1, az0, az1)
r.box(ax0, ax1, 0, 0.98, az0, az1, C["wood_dk"], top=C["wood"])               # altar block
r.wall_rect(ax0 + 0.1, ax1 - 0.1, 0.1, 0.9, C["wine"], z=az1 + 0.002, sw=1.5)  # front cloth
r.line3((ax0 + 0.12, 0.85, az1 + 0.004), (ax1 - 0.12, 0.85, az1 + 0.004), C["brass"], sw=2)
r.box(ax0 - 0.05, ax1 + 0.05, 0.98, 1.02, az0 - 0.05, az1 + 0.05, C["linen"], top=C["paper"])   # linen top
r.box(-0.02, 0.02, 1.02, 1.42, 0.8, 0.82, C["brass"], top=C["brass_lt"])     # cross
r.box(-0.12, 0.12, 1.22, 1.27, 0.8, 0.82, C["brass"], top=C["brass_lt"])
for cxp in (-0.55, 0.55):                                                     # candles
    cylinder(cxp, 0.85, 0.05, 1.02, 1.32, C["linen"], top=C["paper"])
    fx, fy = P(cxp, 1.36, 0.85)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="5" ry="9" fill="%s" stroke="#1e1b18" stroke-width="1"/>' % (fx, fy, C["brass_lt"]))
    glow(r, cxp, 1.36, 0.85, rx=120, ry=100)

# ---------------- aisle runner (drawn before the pews) ----------------
rug(r, -0.35, 0.35, 0.5, 3.4, color=C["wine"], border=C["brass"])

# ---------------- pews: two rows, each side of the aisle ----------------
for (x0, x1) in ((-3.9, -0.55), (0.55, 3.9)):
    pew(x0, x1, 1.6, 2.05)
    pew(x0, x1, 2.6, 3.05)

# ---------------- quiet prop: a small lectern ----------------
r.floor_shadow(-4.4, -4.05, 0.7, 1.05, grow=0.05, op=0.3)
cylinder(-4.23, 0.88, 0.07, 0, 0.9, C["wood_dk"])
r.box(-4.42, -4.04, 0.9, 1.0, 0.7, 1.06, C["wood"], top=C["wood_lt"])        # lectern top

finish(r, OUT)

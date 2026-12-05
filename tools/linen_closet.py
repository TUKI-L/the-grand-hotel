"""Linen closet (small and cramped). Run from the project root: python tools/linen_closet.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "linen_closet.svg")
CW = 2.5   # narrow: side walls at x = +/-2.5


def ring_pts(cx, cz, rad, y, n=28):
    return [P(cx + rad * math.cos(2 * math.pi * i / n), y, cz + rad * math.sin(2 * math.pi * i / n)) for i in range(n)]


def cylinder(cx, cz, rad, y0, y1, color, top=None, n=24, sw=1.5):
    """Upright round object (silhouette = convex hull of its two rings)."""
    pts_all = sorted(set(ring_pts(cx, cz, rad, y0, n) + ring_pts(cx, cz, rad, y1, n)))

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
    r.poly(lower[:-1] + upper[:-1], color, sw=sw)
    r.poly(ring_pts(cx, cz, rad, y1, n), top or shade(color, 0.22), sw=sw)


# ---------------- walls and floor ----------------
shell(r, wall=C["sage"], wall_lt=C["sage_lt"], wall_dk=shade(C["sage"], -0.35),
      floor=C["grey"], paper="plain", floor_kind="planks", dado_color=C["wood_dk"], width=CW)

# ---------------- shelving unit on the back wall ----------------
SX0, SX1 = -2.25, 2.25
SY0, SY1 = 0.4, 3.7
SZ = 0.5
shelves = [0.4, 1.3, 2.2, 3.1]
for x in (SX0, SX1 - 0.12):                                               # uprights
    r.box(x, x + 0.12, SY0, SY1, 0, SZ, C["wood"], sw=1.5)
r.box(SX0 - 0.05, SX1 + 0.05, SY1, SY1 + 0.1, 0, SZ + 0.05, C["wood_lt"])  # top board

# towel colours cycle through a quiet palette
towel_cols = [C["linen"], C["paper"], C["linen"], C["sage_lt"], C["linen_dk"], C["paper"], C["rose"]]
stacks = [-2.05, -1.25, -0.45, 0.35, 1.15, 1.95]
gap_on = {0: 2, 1: 4, 2: 1, 3: 0}          # a few empty places, the closet is half used

for bi, sy in enumerate(shelves):
    # the shelf board (its top is the floor of the bay above it)
    r.box(SX0 + 0.12, SX1 - 0.12, sy, sy + 0.06, 0, SZ, C["wood_lt"], sw=1.8)
    for si, sx in enumerate(stacks):
        if si == gap_on[bi]:
            continue
        n_towels = 3 + ((si + bi) % 3)            # 3 to 5 folded towels in a pile
        y = sy + 0.06
        for t in range(n_towels):
            col = towel_cols[(si * 3 + bi + t) % len(towel_cols)]
            w = 0.66 + 0.06 * ((t + si) % 2)
            h = 0.1
            xa = sx - w / 2 + 0.02 * ((t * 7 + bi) % 3 - 1)
            r.box(xa, xa + w, y, y + h, 0.08, 0.42, col, top=shade(col, 0.2), sw=1.8)
            r.line3((xa + 0.1, y + 0.055, 0.425), (xa + w - 0.1, y + 0.055, 0.425), shade(col, -0.25), sw=1.0, op=0.6)
            y += h

# ---------------- laundry basket (front right, nearest) ----------------
bx, bz = 1.0, 2.2
r.floor_shadow(bx - 0.5, bx + 0.5, bz - 0.5, bz + 0.5, grow=0.05, op=0.3)
cylinder(bx, bz, 0.5, 0, 0.8, C["wood_lt"], top=C["wood"])
for yy in (0.2, 0.4, 0.6):                                                # wicker bands
    r.poly(ring_pts(bx, bz, 0.5, yy), "none", stroke=C["wood_dk"], sw=2.0)
r.poly(ring_pts(bx, bz, 0.42, 0.8), shade(C["ink"], 0.1), stroke=None, op=0.6)   # dark inside
cylinder(bx - 0.08, bz + 0.05, 0.33, 0.78, 0.98, C["paper"], top=C["linen"])   # towels spilling over
cylinder(bx + 0.22, bz - 0.12, 0.2, 0.9, 1.04, C["sage_lt"], top=C["sage"])

# ---------------- folded blankets on the floor (front left) ----------------
r.floor_shadow(-1.9, -0.8, 1.5, 2.3, grow=0.05, op=0.3)
r.box(-1.9, -0.8, 0, 0.12, 1.5, 2.3, C["wine"], top=C["wine_lt"])
r.box(-1.85, -0.85, 0.12, 0.22, 1.55, 2.25, C["navy_lt"], top=C["navy"])

# ---------------- bare bulb on a flex, and the light it throws ----------------
r.line3((0, 4.5, 1.2), (0, 3.95, 1.2), C["ink"], sw=2)
bx_, by_ = P(0, 3.9, 1.2)
r.raw('<circle cx="%.1f" cy="%.1f" r="14" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (bx_, by_, C["paper"]))
glow(r, 0, 3.9, 1.2, rx=320, ry=260)

finish(r, OUT)

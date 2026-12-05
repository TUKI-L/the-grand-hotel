"""Basement laundry: washing tubs, a mangle, a drying line with sheets, baskets. Run: python tools/laundry.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "laundry.svg")
TILE = C["sage_lt"]

shell(r, wall=TILE, wall_lt=C["linen"], wall_dk=shade(C["sage"], -0.3), floor=C["grey"],
      paper="tiles", floor_kind="stone", dado=0)

# floor checker, kept inside the walls
TS = 0.8
for xi in range(int(10 / TS)):
    for zi in range(int(7 / TS) + 1):
        x0, z0 = -5 + xi * TS, zi * TS
        if (xi + zi) % 2 == 0 and z0 < 7:
            r.floor_rect(x0, x0 + TS, z0, min(z0 + TS, 7.0), shade(C["grey"], 0.14), stroke=None)
for xi in range(int(10 / TS) + 1):
    r.line3((-5 + xi * TS, 0, 0), (-5 + xi * TS, 0, 7), C["ink"], sw=1.2, op=0.5)
for zi in range(int(7 / TS) + 1):
    r.line3((-5, 0, zi * TS), (5, 0, zi * TS), C["ink"], sw=1.2, op=0.5)


def ellipse_y(cx, y, cz, rx, rz, fill, n=24, **kw):
    r.poly([P(cx + rx * math.cos(2 * math.pi * i / n), y, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)],
           fill, **kw)


def tub(cx, cz, R, H, body, rim, inside=None, steps=12):
    """A round tub standing on the floor: stacked rings make the body, then the rim and water."""
    for k in range(steps + 1):
        y = H * k / steps
        ellipse_y(cx, y, cz, R, R, shade(body, -0.2 + 0.18 * (k / steps)), stroke=None)
    ellipse_y(cx, 0.0, cz, R, R, "none", stroke=C["ink"], sw=2)             # bottom edge
    ellipse_y(cx, H, cz, R, R, rim, stroke=C["ink"], sw=2)                  # top rim
    ellipse_y(cx, H, cz, R * 0.82, R * 0.82, inside or C["ink"], stroke=None, op=0.85)
    for hy in (H * 0.3, H * 0.7):                                           # hoops
        ellipse_y(cx, hy, cz, R, R, "none", stroke=C["ink"], sw=1.5, op=0.6)


def ellipse_x(x, yc, zc, ry, rz, fill, **kw):
    r.poly([P(x, yc + ry * math.sin(2 * math.pi * i / 14), zc + rz * math.cos(2 * math.pi * i / 14)) for i in range(14)],
           fill, **kw)


# ---------------- back wall: a mangle ----------------
MX0, MX1, MZ0, MZ1 = 2.6, 4.5, 0.2, 0.9
r.legs(MX0 + 0.05, MX1 - 0.05, 0.28, MZ0 + 0.05, MZ1 - 0.05, C["wood_dk"], t=0.08)     # the frame legs
r.box(MX0, MX1, 0.2, 0.3, MZ0, MZ1, C["wood_dk"], sw=2)                                 # base board
r.box(MX0, MX0 + 0.14, 0.3, 1.6, MZ0 + 0.1, MZ0 + 0.24, C["wood"], sw=2)                   # uprights
r.box(MX1 - 0.14, MX1, 0.3, 1.6, MZ0 + 0.1, MZ0 + 0.24, C["wood"], sw=2)
r.box(MX0 + 0.14, MX1 - 0.14, 0.9, 1.2, MZ0 + 0.3, MZ0 + 0.4, C["wood_dk"], sw=1.5)   # back board
r.box(MX0 + 0.1, MX1 - 0.1, 1.05, 1.25, MZ0 + 0.1, MZ1 - 0.1, C["wood_lt"], sw=2)     # top roller
r.box(MX0 + 0.1, MX1 - 0.1, 0.45, 0.8, MZ0 + 0.1, MZ1 - 0.1, C["wood"], sw=2)         # bottom roller
ellipse_x(MX1 + 0.01, 1.1, 0.7, 0.2, 0.2, C["brass"], sw=2)                             # crank wheel
r.line3((MX1 + 0.03, 1.1, 0.7), (MX1 + 0.45, 1.1, 0.5), C["ink"], sw=3)                  # crank handle

# ---------------- drying line and sheets (back, above head height) ----------------
LZ = 1.0
r.line3((-4.95, 3.05, LZ), (4.95, 3.05, LZ), C["ink"], sw=2.5)
for (x0, x1, shade_k) in ((-3.9, -2.5, 0.0), (-2.1, -0.9, 0.05), (0.4, 1.9, 0.0), (2.6, 3.9, 0.04)):
    top, bot = 3.0, 1.55
    r.wall_rect(x0, x1, bot, top, shade(C["linen"], shade_k - 0.04), z=LZ + 0.01, sw=1.5)
    r.wall_rect(x0 + 0.1, x1 - 0.1, bot + 0.08, top - 0.12, C["linen"], z=LZ + 0.012, stroke=None)
    r.line3((x0 + 0.1, top - 0.35, LZ + 0.013), (x1 - 0.1, top - 0.35, LZ + 0.013), C["linen_dk"], sw=1.2, op=0.7)
    for px in (x0 + 0.2, x1 - 0.2):                                          # clothes pegs
        r.wall_rect(px - 0.05, px + 0.05, top - 0.08, top + 0.03, C["wood_lt"], z=LZ + 0.02, stroke=C["ink"], sw=1)
# a pillowcase and a towel on the line
r.wall_rect(-0.6, 0.0, 1.9, 2.5, C["paper"], z=LZ + 0.02, sw=1.5)
r.wall_rect(-0.5, -0.1, 2.25, 2.4, C["linen_dk"], z=LZ + 0.021, stroke=None)
r.wall_rect(0.9, 1.25, 2.1, 2.95, C["sage_lt"], z=LZ + 0.02, sw=1.5)            # a towel
r.line3((0.9, 2.5, LZ + 0.022), (1.25, 2.5, LZ + 0.022), C["sage_dk"], sw=3, op=0.6)

# ---------------- the tubs (front, near the middle) ----------------
tub(-1.9, 2.0, 0.6, 1.0, C["grey"], C["grey_lt"], inside=C["navy"])
tub(0.4, 2.4, 0.6, 1.0, C["grey"], C["grey_lt"], inside=C["navy"])
# suds in the second tub
ellipse_y(0.4, 0.96, 2.4, 0.5, 0.5, C["linen"], stroke=None, op=0.5)

# ---------------- baskets and bundles of linen ----------------
def basket(cx, cz, R, H):
    tub(cx, cz, R, H, C["wood_lt"], C["wood"], inside=C["wood_dk"], steps=6)
    for k in range(3):                                                    # weave
        ellipse_y(cx, H * (0.25 + 0.25 * k), cz, R + 0.01, R + 0.01, "none", stroke=C["wood_dk"], sw=1.2, op=0.6)


basket(-3.6, 2.6, 0.45, 0.45)
ellipse_y(-3.6, 0.45, 2.6, 0.38, 0.38, C["linen"], stroke=C["linen_dk"], sw=1.5)
ellipse_y(-3.45, 0.5, 2.5, 0.2, 0.2, C["paper"], stroke=None, op=0.8)

# folded sheets stacked on the floor
r.box(1.6, 2.4, 0, 0.12, 2.8, 3.25, C["linen"], top=C["paper"], side=C["linen_dk"], sw=1.5)
r.box(1.7, 2.3, 0.12, 0.22, 2.85, 3.2, C["linen_dk"], top=C["linen"], side=C["grey_lt"], sw=1.5)

# ---------------- light ----------------
glow(r, 0, 3.4, 1.2, rx=420, ry=260, cold=True)                          # cold light from the bulbs

finish(r, OUT)

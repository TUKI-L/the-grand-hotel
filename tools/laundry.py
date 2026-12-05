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


def ring(cx, y, cz, rx, rz, a0, a1, n=24):
    """Points on a horizontal ellipse from angle a0 to a1 (sin > 0 is the near side, z bigger)."""
    return [P(cx + rx * math.cos(a0 + (a1 - a0) * i / n), y, cz + rz * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def polyline(points, color, sw, op=1.0):
    r.raw('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" '
          'stroke-linejoin="round" opacity="%.2f"/>' % (pts(points), color, sw, op))


def body_grad(base):
    """Sideways gradient: lit on the left, shaded on the right."""
    gid = "tg_" + base.lstrip("#")
    if not any(('id="%s"' % gid) in d for d in r.defs):
        r.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="1" y2="0">'
                      '<stop offset="0" stop-color="%s"/><stop offset="0.55" stop-color="%s"/>'
                      '<stop offset="1" stop-color="%s"/></linearGradient>'
                      % (gid, shade(base, 0.12), base, shade(base, -0.42)))
    return "url(#%s)" % gid


_clip_n = [0]


def solid_tub(cx, cz, R, H, body, rim, inside, water=None, hoops=(0.3, 0.7), suds=()):
    """A solid round tub standing on the floor: back rim, filled body, water, front rim."""
    top_full = ring(cx, H, cz, R, R, 0, 2 * math.pi, n=40)
    r.poly(top_full, inside, stroke=None)                                       # inside of the tub
    polyline(ring(cx, H, cz, R, R, math.pi, 2 * math.pi), C["ink"], 2.2)        # back half of the rim
    band = ring(cx, H, cz, R, R, 0, math.pi) + ring(cx, 0, cz, R, R, math.pi, 0)
    r.poly(band, body_grad(body), stroke=C["ink"], sw=2)                        # solid side wall
    for hy in hoops:                                                           # metal hoops
        polyline(ring(cx, hy * H, cz, R, R, 0, math.pi), C["grey_lt"], 3.0, 0.85)
    if water:                                                                  # water, clipped to the opening
        _clip_n[0] += 1
        cid = "tubclip%d" % _clip_n[0]
        r.defs.append('<clipPath id="%s"><polygon points="%s"/></clipPath>' % (cid, pts(top_full)))
        r.raw('<g clip-path="url(#%s)">' % cid)
        r.poly(ring(cx, H - 0.15, cz, R * 0.9, R * 0.9, 0, 2 * math.pi, n=32), water, stroke=None)
        for dx, dz, rad in suds:
            ellipse_y(cx + dx, H - 0.12, cz + dz, rad, rad, C["linen"], stroke=None, op=0.7)
        r.raw('</g>')
    polyline(ring(cx, H, cz, R, R, 0, math.pi), C["ink"], 4.0)                  # front rim
    polyline(ring(cx, H, cz, R, R, 0, math.pi), rim, 2.4)


def cloth(x0, x1, top, bot, base, z, shade_k=0.0, amp=0.06, n=18):
    """A cloth hanging from a line at height `top`, with a slightly wavy bottom edge and pegs."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    outline = [(x, top, z) for x in xs] + [(xs[i], bot + amp * math.sin(3 * math.pi * i / n), z)
                                           for i in reversed(range(n + 1))]
    r.poly([P(*p) for p in outline], base, stroke=C["linen_dk"], sw=1.5)
    r.line3((x0 + 0.05, top - 0.1, z + 0.001), (x1 - 0.05, top - 0.1, z + 0.001), C["linen_dk"], sw=1.2, op=0.6)
    for f in (0.32, 0.66):                                                     # soft folds
        xf = x0 + (x1 - x0) * f
        r.line3((xf, top - 0.15, z + 0.001), (xf + 0.03, bot + 0.2, z + 0.001), C["linen_dk"], sw=1.2, op=0.45)
    for px in (x0 + 0.15, x1 - 0.15):                                          # pegs on the line
        r.ellipse_on_wall(px, top + 0.04, 0.05, 0.07, C["wood_lt"], z=z + 0.02, stroke=C["ink"], sw=1)


# ---------------- back wall: a mangle ----------------
MX0, MX1, MZ0, MZ1 = 2.6, 4.5, 0.2, 0.9
r.legs(MX0 + 0.05, MX1 - 0.05, 0.28, MZ0 + 0.05, MZ1 - 0.05, C["wood_dk"], t=0.08)     # the frame legs
r.box(MX0, MX1, 0.2, 0.3, MZ0, MZ1, C["wood_dk"], sw=2)                                 # base board
r.box(MX0, MX0 + 0.14, 0.3, 1.6, MZ0 + 0.1, MZ0 + 0.24, C["wood"], sw=2)                   # uprights
r.box(MX1 - 0.14, MX1, 0.3, 1.6, MZ0 + 0.1, MZ0 + 0.24, C["wood"], sw=2)
r.box(MX0 + 0.14, MX1 - 0.14, 0.9, 1.2, MZ0 + 0.3, MZ0 + 0.4, C["wood_dk"], sw=1.5)   # back board
r.box(MX0 + 0.1, MX1 - 0.1, 1.05, 1.25, MZ0 + 0.1, MZ1 - 0.1, C["wood_lt"], sw=2)     # top roller
r.box(MX0 + 0.1, MX1 - 0.1, 0.45, 0.8, MZ0 + 0.1, MZ1 - 0.1, C["wood"], sw=2)         # bottom roller
ellipse_x = lambda x, yc, zc, ry, rz, fill, **kw: r.poly(
    [P(x, yc + ry * math.sin(2 * math.pi * i / 14), zc + rz * math.cos(2 * math.pi * i / 14)) for i in range(14)],
    fill, **kw)
ellipse_x(MX1 + 0.01, 1.1, 0.7, 0.2, 0.2, C["brass"], sw=2)                             # crank wheel
r.line3((MX1 + 0.03, 1.1, 0.7), (MX1 + 0.45, 1.1, 0.5), C["ink"], sw=3)                  # crank handle

# ---------------- drying line and sheets (back, above head height) ----------------
LZ = 1.0
r.line3((-4.95, 3.05, LZ), (4.95, 3.05, LZ), C["ink"], sw=2.5)
for (x0, x1, shade_k) in ((-3.9, -2.5, 0.0), (-2.1, -0.9, 0.05), (0.4, 1.9, 0.0), (2.6, 3.9, 0.04)):
    cloth(x0, x1, 3.0, 1.55, shade(C["linen"], shade_k - 0.04), LZ + 0.01, shade_k)
# a pillowcase and a towel on the line
r.wall_rect(-0.6, 0.0, 1.9, 2.5, C["paper"], z=LZ + 0.02, sw=1.5)
r.wall_rect(-0.5, -0.1, 2.25, 2.4, C["linen_dk"], z=LZ + 0.021, stroke=None)
r.wall_rect(0.9, 1.25, 2.1, 2.95, C["sage_lt"], z=LZ + 0.02, sw=1.5)            # a towel
r.line3((0.9, 2.5, LZ + 0.022), (1.25, 2.5, LZ + 0.022), C["sage_dk"], sw=3, op=0.6)

# ---------------- the tubs (front, near the middle) ----------------
solid_tub(-1.9, 2.0, 0.6, 1.0, C["grey"], C["grey_lt"], C["shadow"], water=C["navy"])
solid_tub(0.4, 2.4, 0.6, 1.0, C["grey"], C["grey_lt"], C["shadow"], water=C["navy"],
          suds=[(-0.25, 0.1, 0.09), (0.1, -0.15, 0.12), (0.2, 0.2, 0.08),
                (-0.1, -0.3, 0.1), (0.3, -0.05, 0.07), (-0.05, 0.25, 0.06)])


# ---------------- baskets and bundles of linen ----------------
def basket(cx, cz, R, H):
    solid_tub(cx, cz, R, H, C["wood_lt"], C["wood"], C["wood_dk"], hoops=())
    for k in range(3):                                                    # weave
        polyline(ring(cx, H * (0.25 + 0.25 * k), cz, R + 0.01, R + 0.01, 0, math.pi), C["wood_dk"], 1.2, 0.6)


basket(-3.6, 2.6, 0.45, 0.45)
ellipse_y(-3.6, 0.45, 2.6, 0.38, 0.38, C["linen"], stroke=C["linen_dk"], sw=1.5)
ellipse_y(-3.45, 0.5, 2.5, 0.2, 0.2, C["paper"], stroke=None, op=0.8)

# folded sheets stacked on the floor
r.box(1.6, 2.4, 0, 0.12, 2.8, 3.25, C["linen"], top=C["paper"], side=C["linen_dk"], sw=1.5)
r.box(1.7, 2.3, 0.12, 0.22, 2.85, 3.2, C["linen_dk"], top=C["linen"], side=C["grey_lt"], sw=1.5)

# ---------------- light ----------------
glow(r, 0, 3.4, 1.2, rx=420, ry=260, cold=True)                          # cold light from the bulbs

finish(r, OUT)

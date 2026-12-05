"""Room 21: Miss Hare's guest room. Run from the project root: python tools/room_21.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "room_21.svg")


def floor_ellipse(cx, cz, rx, rz, fill, stroke=None, sw=1.5, op=1.0, n=32):
    ring = [P(cx + rx * math.cos(2 * math.pi * i / n), 0, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
    r.poly(ring, fill, stroke=stroke, sw=sw, op=op)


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
    return ring


def flower(x, y, z, petal, centre, s=0.09):
    """A small five-petal flower drawn flat on a wall plane."""
    for k in range(5):
        a = 2 * math.pi * k / 5
        r.ellipse_on_wall(x + s * 0.6 * math.cos(a), y + s * 0.6 * math.sin(a), s * 0.55, s * 0.45, petal, sw=1.2, z=z)
    r.ellipse_on_wall(x, y, s * 0.3, s * 0.3, centre, sw=1.0, z=z + 0.001)


# ---------------- walls and floor ----------------
shell(r, wall=C["rose"], wall_lt=shade(C["rose"], 0.35), wall_dk=shade(C["rose"], -0.35),
      floor=C["wood"], paper="damask", floor_kind="planks", dado_color=C["wood_dk"])

# ---------------- framed floral picture (back wall, above the bed) ----------------
r.wall_rect(0.6, 2.1, 2.4, 3.4, C["brass"], sw=2.5)
r.wall_rect(0.72, 1.98, 2.52, 3.28, C["paper"], sw=1.5)
flower(1.05, 3.0, 0.002, C["rose"], C["brass"], s=0.1)
flower(1.6, 2.85, 0.002, C["wine_lt"], C["brass_lt"], s=0.085)
flower(1.3, 2.6, 0.002, C["sage_lt"], C["brass"], s=0.07)
r.line3((0.9, 2.56, 0.002), (1.8, 2.56, 0.002), C["sage"], sw=1.5, op=0.7)

# ---------------- dressing table with mirror (left, back) ----------------
mx0, mx1 = -3.7, -2.15
r.wall_rect(mx0, mx1, 1.45, 3.25, C["brass"], sw=2.5)                        # mirror frame
r.wall_rect(mx0 + 0.13, mx1 - 0.13, 1.58, 3.12, C["navy_lt"], sw=1.5)        # glass
r.line3((mx0 + 0.3, 2.9, 0.002), (mx0 + 0.7, 2.35, 0.002), C["paper"], sw=3, op=0.45)
r.line3((mx0 + 0.45, 2.85, 0.002), (mx0 + 0.6, 2.6, 0.002), C["paper"], sw=2, op=0.35)

tx0, tx1, tz0, tz1 = -3.85, -2.05, 0.1, 0.9
r.floor_shadow(tx0, tx1, tz0, tz1)
r.legs(tx0 + 0.04, tx1 - 0.04, 0.8, tz0 + 0.04, tz1 - 0.04, C["wood_dk"], t=0.07)
r.box(tx0 + 0.05, tx1 - 0.05, 0.3, 0.8, tz0 + 0.05, tz1 - 0.05, C["wood"])
for (y0, y1) in ((0.36, 0.5), (0.56, 0.74)):                                 # drawer fronts
    r.wall_rect(tx0 + 0.12, tx1 - 0.12, y0, y1, shade(C["wood"], 0.08), z=tz1 - 0.05 + 0.002, sw=1.5)
    r.ellipse_on_wall((tx0 + tx1) / 2, (y0 + y1) / 2, 0.03, 0.03, C["brass_lt"], z=tz1 - 0.05 + 0.004)
r.box(tx0, tx1, 0.8, 0.86, tz0, tz1, C["wood_lt"])                           # top
r.box(-3.5, -3.12, 0.86, 0.98, 0.28, 0.58, C["wine"], top=C["wine_lt"])      # jewellery box
r.line3((-3.5, 0.98, 0.58), (-3.12, 0.98, 0.58), C["brass"], sw=2)
cylinder(-2.7, 0.5, 0.07, 0.86, 1.08, C["navy_lt"], top=C["paper"])          # perfume bottle
cylinder(-2.45, 0.32, 0.05, 0.86, 1.0, C["rose"], top=C["paper"])            # small bottle
r.box(-2.95, -2.6, 0.86, 0.9, 0.7, 0.8, C["brass"], top=C["brass_lt"])       # hairbrush

# ---------------- rug (floral oval, in front of the bed) ----------------
floor_ellipse(-0.4, 1.9, 1.7, 1.0, C["sage_dk"])
floor_ellipse(-0.4, 1.9, 1.5, 0.84, "none", stroke=C["rose"], sw=2.5)
floor_ellipse(-0.4, 1.9, 1.3, 0.66, "none", stroke=C["brass"], sw=1.5, op=0.7)

# ---------------- bed: headboard on the back wall, foot towards you ----------------
bx0, bx1, bz1 = 0.3, 2.9, 2.6
r.floor_shadow(bx0, bx1, 0.1, bz1, grow=0.2)
r.box(bx0, bx1, 0, 1.7, 0, 0.14, C["wood"])                                  # headboard
r.wall_rect(bx0 + 0.2, bx1 - 0.2, 0.9, 1.55, shade(C["wood"], 0.12), z=0.141, sw=1.5)
r.legs(bx0 + 0.04, bx1 - 0.04, 0.2, 0.18, bz1 - 0.04, C["wood_dk"], t=0.08)
r.box(bx0, bx1, 0.2, 0.42, 0.14, bz1 - 0.1, C["wood"])                       # frame
r.box(bx0 + 0.04, bx1 - 0.04, 0.42, 0.62, 0.16, bz1 - 0.12, C["linen"], top=C["paper"], side=C["linen_dk"])  # mattress
r.box(bx0 - 0.02, bx1 + 0.02, 0.44, 0.66, 0.85, bz1 + 0.02, C["sage"], top=C["sage_lt"])                    # bedspread
for fx in [bx0 + 0.3 + 0.4 * i for i in range(5)]:                           # floral print on the spread
    for fz in (1.1, 1.65, 2.2):
        sx, sy = P(fx, 0.66, fz)
        r.raw('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="#1e1b18" stroke-width="1"/>' % (sx, sy, C["rose"]))
        r.raw('<circle cx="%.1f" cy="%.1f" r="1.8" fill="%s"/>' % (sx, sy, C["brass_lt"]))
r.box(bx0 + 0.15, bx0 + 1.2, 0.62, 0.78, 0.22, 0.8, C["paper"], top="#f2ebdd", side=C["linen_dk"])   # pillows
r.box(bx0 + 1.3, bx0 + 2.35, 0.62, 0.78, 0.22, 0.8, C["paper"], top="#f2ebdd", side=C["linen_dk"])
r.box(bx0 - 0.05, bx0 + 0.07, 0, 0.72, bz1 - 0.1, bz1 + 0.02, C["wood"], sw=1.5)   # posts
r.box(bx1 - 0.07, bx1 + 0.05, 0, 0.72, bz1 - 0.1, bz1 + 0.02, C["wood"], sw=1.5)

# ---------------- hat boxes (front left) ----------------
cylinder(-1.5, 2.3, 0.5, 0, 0.55, C["sage"], top=C["sage_lt"])
r.poly([P(-1.5 + 0.5 * math.cos(2 * math.pi * i / 32), 0.3, 2.3 + 0.5 * math.sin(2 * math.pi * i / 32)) for i in range(32)],
       "none", stroke=C["brass"], sw=3)
cylinder(-1.5, 2.3, 0.4, 0.55, 0.95, C["wine_lt"], top=C["rose"])
r.box(-1.0, -0.3, 0, 0.6, 2.9, 3.5, C["navy_lt"], top=C["navy"])
r.line3((-1.0, 0.3, 3.5), (-0.3, 0.3, 3.5), C["brass"], sw=2.5)

# ---------------- stool at the dressing table ----------------
cylinder(-2.9, 1.4, 0.2, 0, 0.45, C["wood_dk"])
cylinder(-2.9, 1.4, 0.27, 0.45, 0.52, C["wine"], top=C["wine_lt"])

# ---------------- wall lamp by the bed, and the glow ----------------
wall_lamp(r, 3.5, 2.5, 0.0)
glow(r, 3.5, 2.1, 0.2, rx=260, ry=200)

finish(r, OUT)

"""Room 23: Mr Badger's guest room. Run from the project root: python tools/room_23.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "room_23.svg")


def floor_ellipse(cx, cz, rx, rz, fill, op=1.0, n=28):
    ring = [P(cx + rx * math.cos(2 * math.pi * i / n), 0, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
    r.poly(ring, fill, stroke=None, op=op)


def cylinder(cx, cz, rad, y0, y1, color, top=None, n=24):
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
    r.poly(hull, color, sw=1.5)
    r.poly(ring(y1), top or shade(color, 0.22), sw=1.5)


# ---------------- walls and floor ----------------
shell(r, wall=C["navy"], wall_lt=C["navy_lt"], wall_dk=shade(C["navy"], -0.3),
      floor=C["wood_dk"], paper="stripes", floor_kind="planks", dado_color=C["wood"])

# ---------------- wardrobe (back left, far) ----------------
wx0, wx1, wz1 = -4.9, -3.2, 1.1
r.floor_shadow(wx0, wx1, 0, wz1)
r.box(wx0, wx1, 0, 2.9, 0, wz1, C["wood"])
r.box(wx0 - 0.05, wx1 + 0.05, 2.9, 3.0, 0, wz1 + 0.05, C["wood_lt"])          # cornice
mid = (wx0 + wx1) / 2
for (a, b, kx) in ((wx0 + 0.12, mid - 0.05, mid - 0.12), (mid + 0.05, wx1 - 0.12, mid + 0.12)):
    r.wall_rect(a, b, 0.15, 2.75, C["wood_dk"], z=wz1 + 0.003)
    r.wall_rect(a + 0.12, b - 0.12, 1.5, 2.5, shade(C["wood_dk"], 0.1), z=wz1 + 0.004, sw=1.5)
    r.wall_rect(a + 0.12, b - 0.12, 0.4, 1.25, shade(C["wood_dk"], 0.1), z=wz1 + 0.004, sw=1.5)
    r.ellipse_on_wall(kx, 1.4, 0.035, 0.035, C["brass"], z=wz1 + 0.006)

# ---------------- wall lamp over the nightstand ----------------
wall_lamp(r, 1.9, 2.25, 0.0)

# ---------------- rug and the dark stain near the bed ----------------
rug(r, -3.6, -1.2, 1.6, 3.6, color=C["wine"], border=C["brass"])
r.spot("The rug", (-3.6, 0, 1.6), (-1.2, 0, 3.6))
floor_ellipse(-2.3, 2.5, 0.36, 0.22, C["ink"], op=0.55)
floor_ellipse(-2.25, 2.45, 0.16, 0.1, C["ink"], op=0.4)

# ---------------- nightstand (right of the bed) ----------------
ns0, ns1, nz0, nz1 = 1.55, 2.25, 0.1, 0.75
r.floor_shadow(ns0, ns1, nz0, nz1)
r.box(ns0, ns1, 0, 0.12, nz0, nz1, C["wood_dk"])                              # plinth
r.box(ns0 + 0.03, ns1 - 0.03, 0.12, 0.72, nz0 + 0.03, nz1 - 0.03, C["wood"])  # body
r.wall_rect(ns0 + 0.1, ns1 - 0.1, 0.3, 0.6, shade(C["wood"], 0.08), z=nz1 - 0.02, sw=1.5)
r.ellipse_on_wall(1.9, 0.45, 0.03, 0.03, C["brass"], z=nz1 - 0.01)
r.box(ns0, ns1, 0.72, 0.78, nz0, nz1, C["wood_lt"])                           # top
cylinder(1.9, 0.42, 0.07, 0.78, 0.98, C["brass"])                             # lamp foot
cylinder(1.9, 0.42, 0.2, 0.98, 1.25, C["linen"], top=C["paper"])              # lamp shade
r.spot("Nightstand", (ns0, 0, nz1), (ns1, 1.25, nz0))

# ---------------- bed: headboard on the back wall, foot towards you ----------------
bx0, bx1, bz1 = -1.2, 1.2, 2.4
r.floor_shadow(bx0, bx1, 0.1, bz1, grow=0.2)
r.box(bx0, bx1, 0, 1.5, 0, 0.14, C["wood_dk"])                                # headboard
r.wall_rect(bx0 + 0.2, bx1 - 0.2, 0.8, 1.35, shade(C["wood_dk"], 0.1), z=0.141, sw=1.5)
r.legs(bx0 + 0.04, bx1 - 0.04, 0.2, 0.14 + 0.04, bz1 - 0.04, C["wood_dk"], t=0.08)
r.box(bx0, bx1, 0.2, 0.42, 0.14, bz1 - 0.1, C["wood"])                        # frame
r.box(bx0 + 0.04, bx1 - 0.04, 0.42, 0.62, 0.16, bz1 - 0.12, C["linen"], top=C["paper"], side=C["linen_dk"])  # mattress
r.box(bx0 - 0.02, bx1 + 0.02, 0.44, 0.66, 0.8, bz1 + 0.02, C["wine"], top=C["wine_lt"])  # blanket
r.line3((bx0 + 0.2, 0.661, 1.3), (bx1 - 0.2, 0.661, 1.3), C["wine_lt"], sw=2, op=0.8)
r.box(-0.8, 0.2, 0.62, 0.8, 0.22, 0.8, C["paper"], top="#f2ebdd", side=C["linen_dk"])  # pillow
r.spot("Under the pillow", (-0.8, 0.62, 0.22), (0.2, 0.8, 0.8))
r.box(bx0 - 0.05, bx0 + 0.07, 0, 0.65, bz1 - 0.1, bz1 + 0.02, C["wood"], sw=1.5)   # posts
r.box(bx1 - 0.07, bx1 + 0.05, 0, 0.65, bz1 - 0.1, bz1 + 0.02, C["wood"], sw=1.5)

# ---------------- suitcase (front right, nearest) ----------------
sx0, sx1, sz0, sz1 = 2.7, 3.9, 1.5, 2.5
r.floor_shadow(sx0, sx1, sz0, sz1)
r.box(sx0, sx1, 0, 0.5, sz0, sz1, C["wine_lt"], top=C["wine"])
r.line3((sx0 + 0.2, 0.05, sz1 + 0.002), (sx0 + 0.2, 0.46, sz1 + 0.002), C["brass"], sw=3)
r.line3((sx1 - 0.2, 0.05, sz1 + 0.002), (sx1 - 0.2, 0.46, sz1 + 0.002), C["brass"], sw=3)
r.box(sx0 + 0.2, sx1 - 0.2, 0.5, 0.8, sz0 + 0.2, sz1 - 0.1, C["grey"], top=C["grey_lt"])  # hatbox-sized case on top
r.line3((sx0 + 0.3, 0.5, sz1 - 0.09), (sx1 - 0.3, 0.5, sz1 - 0.09), C["brass"], sw=2)

# soft light from the lamp
glow(r, 1.9, 1.1, 0.2, rx=260, ry=200)

finish(r, OUT)

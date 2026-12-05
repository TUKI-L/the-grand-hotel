"""Games room: billiard table, card table, cue rack, dartboard. Run: python tools/games_room.py"""
import math
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "games_room.svg")
GREY, GREY_LT = C["grey"], C["grey_lt"]
BAIZE = C["sage"]
WOOD, WOOD_LT, WOOD_DK = C["wood"], C["wood_lt"], C["wood_dk"]


def hull(points):
    p = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def circle_pts(cx, cy, rx, ry, n=24):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def cone(a, ra, b, rb, fill):
    (ax, ay), (bx, by) = P(*a), P(*b)
    ka, kb = F / (CAM_Z - a[2]), F / (CAM_Z - b[2])
    r.poly(hull(circle_pts(ax, ay, ra * ka, ra * ka) + circle_pts(bx, by, rb * kb, rb * kb)), fill, sw=1.5)


def disc(cx, y, cz, R, fill, stroke=C["ink"], sw=1.2):
    r.poly([P(cx + R * math.cos(2 * math.pi * i / 24), y, cz + R * math.sin(2 * math.pi * i / 24)) for i in range(24)],
           fill, stroke=stroke, sw=sw)


def ball(x, y, z, R, fill):
    sx, sy = P(x, y, z)
    k = F / (CAM_Z - z)
    r.raw('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#1e1b18" stroke-width="1.2"/>' % (sx, sy, R * k, fill))


def chair(x0, z0, s=0.7):
    x1, z1 = x0 + s, z0 + s
    r.floor_shadow(x0, x1, z0, z1, grow=0.08, op=0.3)
    r.wall_rect(x0 + 0.04, x1 - 0.04, 0.5, 1.4, WOOD_DK, z=z0 + 0.01, sw=1.5)            # back, far side
    r.wall_rect(x0 + 0.1, x1 - 0.1, 0.8, 1.2, shade(WOOD_DK, 0.12), z=z0 + 0.012, sw=1.2)
    r.legs(x0 + 0.05, x1 - 0.05, 0.46, z0 + 0.05, z1 - 0.05, WOOD_DK, t=0.07)
    r.box(x0, x1, 0.46, 0.54, z0, z1, WOOD, top=WOOD_LT)
    r.box(x0 + 0.06, x1 - 0.06, 0.54, 0.6, z0 + 0.06, z1 - 0.06, C["wine"], top=shade(C["wine"], 0.2))


shell(r, wall=GREY, wall_lt=GREY_LT, wall_dk=shade(GREY, -0.3), floor=WOOD_DK, paper="stripes",
      floor_kind="planks", dado_color=WOOD)

# ---- cue rack on the left wall ----
r.quad3((-RW + 0.01, 1.0, 0.7), (-RW + 0.01, 1.0, 2.5), (-RW + 0.01, 2.7, 2.5), (-RW + 0.01, 2.7, 0.7), WOOD_DK, sw=1.5)
for yy in (1.3, 1.6, 1.9, 2.2, 2.5):
    r.line3((-RW + 0.05, yy, 0.8), (-RW + 0.05, yy, 2.4), WOOD_LT, sw=3.5)

# ---- dartboard on the back wall ----
DX, DY = 3.5, 2.5
rings = [(0.75, C["ink"]), (0.69, C["linen"]), (0.6, C["ink"]), (0.52, C["linen"]),
         (0.46, C["sage_dk"]), (0.34, C["linen"]), (0.26, C["sage_dk"]), (0.1, C["wine"]), (0.05, C["brass"])]
for rr, col in rings:
    r.ellipse_on_wall(DX, DY, rr, rr, col, z=0.0, stroke=C["ink"], sw=1.0)
r.line3((DX + 0.05, DY + 0.02, 0.0), (DX + 0.05, DY + 0.02, 0.3), C["ink"], sw=4)          # dart shaft
r.poly([P(DX + 0.05, DY + 0.12, 0.3), P(DX + 0.14, DY + 0.02, 0.3), P(DX + 0.05, DY - 0.08, 0.3)], C["wine"], sw=1.0)

# ---- hanging green shade over the billiard table: cord, wide trapezoid, brass rim ----
def ring(cx, y, cz, R, n=24):
    return [P(cx + R * math.cos(2 * math.pi * i / n), y, cz + R * math.sin(2 * math.pi * i / n)) for i in range(n)]


r.line3((0, 4.5, 1.8), (0, 3.25, 1.8), C["ink"], sw=2)                                   # cord from the ceiling
r.poly(ring(0, 3.25, 1.8, 0.14), C["brass"], sw=1.5)                                     # neck cap
r.poly(hull(ring(0, 3.25, 1.8, 0.14) + ring(0, 2.75, 1.8, 0.95)), shade(BAIZE, -0.2), sw=2)
r.poly(ring(0, 2.75, 1.8, 0.95), "none", stroke=C["brass"], sw=3)                         # brass rim

# ---- billiard table ----
x0, x1, z0, z1 = -1.3, 1.3, 1.0, 2.6
r.floor_shadow(x0, x1, z0, z1, grow=0.2)
r.legs(x0 + 0.12, x1 - 0.12, 0.74, z0 + 0.12, z1 - 0.12, WOOD_DK, t=0.14)
r.box(x0 + 0.05, x1 - 0.05, 0.62, 0.74, z0 + 0.05, z1 - 0.05, WOOD_DK)                  # apron
r.box(x0, x1, 0.74, 0.86, z0, z1, WOOD, top=WOOD_LT)                                     # rail
r.box(x0 + 0.18, x1 - 0.18, 0.86, 0.88, z0 + 0.18, z1 - 0.18, BAIZE, top=shade(BAIZE, 0.12))   # felt
for (px, pz) in ((x0 + 0.18, z0 + 0.18), (x1 - 0.18, z0 + 0.18), (x0 + 0.18, z1 - 0.18),
                 (x1 - 0.18, z1 - 0.18), (0, z0 + 0.14), (0, z1 - 0.14)):
    disc(px, 0.885, pz, 0.07, C["ink"], stroke=None)
ball(-0.6, 0.94, 1.6, 0.1, C["linen"])
ball(0.3, 0.94, 2.0, 0.1, C["wine"])
ball(0.0, 0.94, 2.3, 0.1, C["brass_lt"])
ball(-0.45, 0.94, 2.25, 0.1, C["linen"])

# warm light pool on the felt
r.poly(ring(0, 0.9, 1.8, 0.85), C["brass_lt"], stroke=None, op=0.16)

# ---- card table, front right ----
chair(2.15, 1.35)
cx0, cx1, cz0, cz1 = 2.0, 3.0, 2.2, 3.0
r.floor_shadow(cx0, cx1, cz0, cz1, grow=0.1, op=0.3)
r.legs(cx0 + 0.05, cx1 - 0.05, 0.68, cz0 + 0.05, cz1 - 0.05, WOOD_DK, t=0.07)
r.box(cx0, cx1, 0.68, 0.76, cz0, cz1, WOOD)
r.box(cx0 + 0.06, cx1 - 0.06, 0.76, 0.78, cz0 + 0.06, cz1 - 0.06, BAIZE, top=shade(BAIZE, 0.12))
disc(2.5, 0.8, 2.6, 0.12, C["brass"])
for (ox, oz, col) in ((2.3, 2.5, C["paper"]), (2.6, 2.7, C["paper"])):    # playing cards
    r.quad3((ox - 0.1, 0.8, oz - 0.14), (ox + 0.1, 0.8, oz - 0.12), (ox + 0.12, 0.8, oz + 0.14), (ox - 0.08, 0.8, oz + 0.12), col, sw=1.2)
r.quad3((2.7, 0.8, 2.3), (2.86, 0.8, 2.32), (2.84, 0.8, 2.5), (2.68, 0.8, 2.48), C["wine"], sw=1.2)

glow(r, 0, 1.6, 1.8, rx=360, ry=260)

finish(r, OUT)

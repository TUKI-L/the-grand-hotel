"""Music room: gramophone, piano, music stands, record shelf. Run: python tools/music_room.py"""
import math
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "music_room.svg")
WOOD, WOOD_LT, WOOD_DK = C["wood"], C["wood_lt"], C["wood_dk"]


def hull(points):
    """Convex hull (monotone chain) so a cone between two discs fills in cleanly."""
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


def circle_pts(cx, cy, rx, ry, n=28):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def cone(a, ra, b, rb, fill):
    """Solid between two discs that face the camera: centres a, b (world xyz), radii ra, rb."""
    (ax, ay), (bx, by) = P(*a), P(*b)
    ka, kb = F / (CAM_Z - a[2]), F / (CAM_Z - b[2])
    r.poly(hull(circle_pts(ax, ay, ra * ka, ra * ka) + circle_pts(bx, by, rb * kb, rb * kb)), fill, sw=1.5)


def disc(cx, y, cz, R, fill, stroke=C["ink"], sw=1.5):
    """A flat disc lying on the horizontal plane at height y."""
    r.poly([P(cx + R * math.cos(2 * math.pi * i / 28), y, cz + R * math.sin(2 * math.pi * i / 28)) for i in range(28)],
           fill, stroke=stroke, sw=sw)


def music_stand(x, z):
    r.floor_shadow(x - 0.3, x + 0.3, z - 0.1, z + 0.15, grow=0.05, op=0.25)
    r.line3((x, 0, z), (x, 1.15, z), C["brass"], sw=4)
    r.line3((x - 0.28, 0.01, z), (x + 0.28, 0.01, z), C["brass"], sw=3)
    r.quad3((x - 0.3, 1.1, z + 0.02), (x + 0.3, 1.1, z + 0.02), (x + 0.3, 1.52, z - 0.1), (x - 0.3, 1.52, z - 0.1), C["paper"], sw=1.5)
    for k in range(4):                       # sheet music lines on the slanted desk
        yy = 1.2 + k * 0.08
        zl = z + 0.02 - (yy - 1.1) / 0.42 * 0.12
        r.line3((x - 0.22, yy, zl), (x + 0.22, yy, zl), C["grey_lt"], sw=1.2)


shell(r, wall=C["navy"], wall_lt=C["navy_lt"], wall_dk=shade(C["navy"], -0.3),
      floor=WOOD_DK, paper="stripes", floor_kind="planks")
rug(r, -1.8, 1.8, 1.0, 3.2, color=C["wine"], border=C["brass"])

# ---- wall pictures and lamps (back wall) ----
r.wall_rect(2.75, 3.3, 2.7, 3.3, C["brass"], sw=2.5)
r.wall_rect(2.85, 3.2, 2.8, 3.2, C["sage"], sw=1.5)
r.line3((2.85, 2.97, 0), (3.2, 2.97, 0), C["sage_lt"], sw=1.5)
wall_lamp(r, -1.9, 3.2)
wall_lamp(r, 1.0, 3.2)

# ---- record shelf, back left ----
sx0, sx1, sz0, sz1 = -4.7, -2.5, 0.1, 0.6
r.floor_shadow(sx0, sx1, sz0, sz1)
r.box(sx0, sx1, 0, 2.6, sz0, sz1, WOOD_DK)
sleeves = [C["wine"], C["navy_lt"], C["brass"], C["sage"], C["rose"], C["grey"], C["linen_dk"]]
for y in (0.35, 1.05, 1.75):
    r.box(sx0 + 0.04, sx1 - 0.04, y, y + 0.06, sz0 + 0.04, sz1 + 0.05, WOOD, sw=1.5)
    for i in range(12):
        x = sx0 + 0.12 + i * 0.16
        h = 0.26 + (i % 3) * 0.03
        r.box(x, x + 0.06, y + 0.06, y + 0.06 + h, sz0 + 0.12, sz1 + 0.02, sleeves[(i * 3 + int(y * 10)) % 7], sw=1.2)

# ---- piano, back right ----
px0, px1, pz0, pz1 = 2.0, 4.0, 0.05, 0.75
r.floor_shadow(px0, px1, pz0, pz1 + 0.1, grow=0.12)
r.box(px0, px1, 0, 2.25, pz0, pz1, WOOD_DK, top=shade(WOOD, 0.1))
r.wall_rect(px0 + 0.12, px1 - 0.12, 1.2, 2.1, shade(WOOD_DK, 0.1), z=pz1 + 0.002, sw=1.5)
for x in (px0 + 0.25, px1 - 0.25):          # candle sticks
    r.box(x - 0.04, x + 0.04, 2.25, 2.45, pz0 + 0.2, pz0 + 0.28, C["linen"], top=C["paper"])
    fx, fy = P(x, 2.5, pz0 + 0.24)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="5" ry="9" fill="#f3d9a0"/>' % (fx, fy))
r.box(px0 + 0.08, px1 - 0.08, 0.95, 1.03, pz1, pz1 + 0.24, C["linen"], top=C["paper"], side=C["linen_dk"])   # keys
for i in range(14):
    kx = px0 + 0.2 + i * 0.12
    r.line3((kx, 1.031, pz1 + 0.02), (kx, 1.031, pz1 + 0.24), C["grey"], sw=1.0, op=0.5)
    if i % 7 not in (2, 6):                  # black keys
        r.box(kx + 0.03, kx + 0.09, 1.03, 1.08, pz1 + 0.02, pz1 + 0.14, C["ink"], sw=1.0)

# ---- piano stool ----
stx0, stx1, stz0, stz1 = 2.7, 3.3, 1.3, 1.85
r.floor_shadow(stx0, stx1, stz0, stz1, grow=0.08, op=0.3)
r.legs(stx0 + 0.04, stx1 - 0.04, 0.55, stz0 + 0.04, stz1 - 0.04, WOOD_DK, t=0.06)
r.box(stx0, stx1, 0.55, 0.64, stz0, stz1, C["wine"], top=shade(C["wine"], 0.2))

# ---- music stand, middle left (behind the gramophone) ----
music_stand(-1.9, 1.2)

# ---- gramophone: cabinet, turntable, tone arm, horn ----
r.box(-0.6, 0.6, 0, 0.8, 1.7, 2.45, WOOD, top=WOOD_LT)
r.wall_rect(-0.45, 0.45, 0.15, 0.6, shade(WOOD, -0.15), z=2.452, sw=1.5)
r.ellipse_on_wall(0.42, 0.38, 0.05, 0.05, C["brass_lt"], z=2.46)
disc(0, 0.81, 2.05, 0.42, WOOD_DK)
disc(0, 0.83, 2.05, 0.36, C["ink"])
disc(0, 0.85, 2.05, 0.3, "none", stroke=shade(C["ink"], 0.25), sw=0.8)
disc(0, 0.86, 2.05, 0.1, C["wine"], sw=1)
r.line3((0.5, 0.81, 1.7), (0.5, 1.0, 1.7), C["brass"], sw=4)           # tone arm
r.line3((0.5, 1.0, 1.7), (0.18, 0.92, 2.1), C["brass"], sw=4)
cone((0, 0.85, 1.85), 0.1, (0, 1.55, 1.85), 0.14, C["brass"])           # horn neck
cone((0, 1.55, 1.85), 0.14, (0, 2.2, 2.0), 0.85, C["brass"])            # horn bell
r.ellipse_on_wall(0, 2.2, 0.85, 0.85, "none", z=2.0, stroke=C["brass_lt"], sw=3)
r.ellipse_on_wall(0, 2.2, 0.78, 0.78, shade(C["brass"], -0.55), z=2.0, stroke=None)

# ---- second music stand, front right ----
music_stand(1.5, 2.8)

# ---- light ----
glow(r, 0, 1.6, 2.0, rx=330, ry=240)

r.spot("Gramophone", (-0.6, 0, 1.7), (0.6, 3.1, 2.5))
finish(r, OUT)

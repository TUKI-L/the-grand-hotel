"""Sun terrace at night. Run: python tools/sun_terrace.py"""
import math, os, random
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "sun_terrace.svg")
random.seed(31)
SKY = C["navy"]

# the back wall, the ceiling and the sides are all open night sky
shell(r, wall=SKY, wall_lt=C["navy_lt"], wall_dk=shade(SKY, -0.25),
      floor=C["grey"], paper="plain", floor_kind="tiles", dado=0, ceiling=shade(SKY, -0.2))
# paint over the cornice band: the sky has no ceiling line
r.wall_rect(-5.0, 5.0, 3.6, 4.5, SKY, z=0.0, stroke=None)
for side in (-5.0, 5.0):
    r.quad3((side, 3.6, 0), (side, 3.6, RD), (side, 4.5, RD), (side, 4.5, 0), shade(SKY, -0.2), stroke=None)

# stars in the sky above the balustrade
for _ in range(70):
    x = random.uniform(-4.8, 4.8)
    y = random.uniform(2.2, 4.4)
    rr = random.choice((0.015, 0.02, 0.025, 0.035))
    r.ellipse_on_wall(x, y, rr, rr, C["paper"], z=0.001, stroke=None, op=random.uniform(0.35, 0.9))
# a moon low on the right
r.ellipse_on_wall(3.9, 3.7, 0.3, 0.3, C["paper"], z=0.002, stroke=None, op=0.9)
r.ellipse_on_wall(4.0, 3.78, 0.27, 0.27, SKY, z=0.003, stroke=None)

# ---------- the low balustrade across the back ----------
STONE, STONE_DK = C["linen_dk"], C["grey"]
r.wall_rect(-5.0, 5.0, 0.0, 1.0, STONE, z=0.004)
r.wall_rect(-5.0, 5.0, 1.0, 1.1, C["linen"], z=0.005, sw=1.5)          # coping
x = -4.9
while x < 4.9:
    r.wall_rect(x, x + 0.12, 0.12, 0.95, STONE_DK, z=0.006, sw=1.2)    # balusters
    x += 0.32
r.wall_rect(-5.0, 5.0, 0.0, 0.12, C["ink"], z=0.007, stroke=None, op=0.3)

# ---------- string lights strung across the terrace ----------
N = 16
pts3 = []
for i in range(N):
    t = -1.0 + 2.0 * i / (N - 1)                    # -1..1 across the room
    x = t * 4.8
    y = 3.35 - 0.55 * (1 - t * t)                   # sagging curve
    z = 1.9
    pts3.append((x, y, z))
for a, b in zip(pts3, pts3[1:]):
    r.line3(a, b, C["ink"], sw=1.6, op=0.8)
for (x, y, z) in pts3:
    sx, sy = P(x, y, z)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="46" ry="46" fill="url(#glow)" opacity="0.9"/>' % (sx, sy))
    r.raw('<circle cx="%.1f" cy="%.1f" r="4.5" fill="#f6e2a8" stroke="#1e1b18" stroke-width="1"/>' % (sx, sy))


def chair(x0, x1, z0, z1, fabric):
    """A canvas deck chair: low seat, raised back, slats."""
    r.floor_shadow(x0, x1, z0, z1, grow=0.12)
    for lx in (x0 + 0.05, x1 - 0.08):
        for lz in (z0 + 0.05, z1 - 0.12):
            r.box(lx, lx + 0.06, 0, 0.3, lz, lz + 0.06, C["wood_dk"], sw=1.2)
    r.box(x0, x1, 0.3, 0.36, z0 + 0.1, z1, fabric, sw=1.5, top=shade(fabric, 0.2))      # seat, towards the camera
    r.box(x0, x1, 0.36, 1.0, z0, z0 + 0.1, fabric, sw=1.5, top=shade(fabric, 0.2))      # raised back, far edge
    for k in range(3):
        xx = x0 + 0.12 + k * (x1 - x0 - 0.24) / 2
        r.line3((xx, 0.4, z0 + 0.1), (xx, 0.9, z0 + 0.1), shade(fabric, -0.3), sw=1.2, op=0.6)


def pot(x, z, plant):
    r.floor_shadow(x - 0.22, x + 0.22, z - 0.22, z + 0.22, grow=0.03, op=0.3)
    r.box(x - 0.2, x + 0.2, 0, 0.5, z - 0.2, z + 0.2, C["wine"], sw=2, top=C["wine_lt"])
    r.box(x - 0.22, x + 0.22, 0.5, 0.56, z - 0.22, z + 0.22, C["brass"], sw=1.5)
    base = P(x, 0.56, z)
    for (dx, dy, rot) in ((-0.22, 1.25, -0.7), (0.0, 1.45, 0.0), (0.22, 1.2, 0.7), (-0.12, 0.95, -0.3), (0.14, 0.95, 0.4)):
        top = P(x, 0.56 + dy, z)
        lx, ly = base[0] + dx * 220, base[1] - dy * 115
        r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" stroke="#1e1b18" stroke-width="1.5" stroke-linejoin="round"/>'
              % (base[0] + dx * 46, base[1], lx - 30, ly - 30, lx + 8, ly - 4, lx + 40, ly + 2, base[0] + dx * 46, base[1], C["sage"]))
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="10" ry="4" fill="%s" stroke="none" opacity="0.5"/>' % (base[0], base[1] - 6, C["sage_lt"]))


# ---------- deck chairs and plants, far to near ----------
pot(3.7, 0.8, True)
pot(-4.6, 0.5, True)
chair(-3.0, -1.6, 1.9, 2.9, C["paper"])
chair(1.0, 2.4, 1.9, 2.9, C["sage"])
pot(-1.0, 2.0, True)

# ---------- near front: a small wicker table and two glasses, in the bottom-left ----------
tx0, tx1, tz0, tz1 = -1.2, -0.2, 3.2, 4.0
r.floor_shadow(tx0, tx1, tz0, tz1)
r.legs(tx0 + 0.05, tx1 - 0.05, 0.6, tz0 + 0.05, tz1 - 0.05, C["wood_dk"], t=0.07)
r.box(tx0, tx1, 0.6, 0.66, tz0, tz1, C["wood_lt"], sw=2)
r.box(-0.85, -0.75, 0.66, 0.86, 3.5, 3.6, C["linen"], top=C["paper"], side=C["grey_lt"])   # glass
r.box(-0.6, -0.5, 0.66, 0.84, 3.7, 3.8, C["wine"], top=C["wine_lt"], side=C["wine"])      # wine glass

finish(r, OUT)

"""Basement boiler room: a huge iron boiler, pipes, a coal heap. Run: python tools/boiler_room.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "boiler_room.svg")
IRON = shade(C["grey"], -0.25)

shell(r, wall=C["grey"], wall_lt=C["grey_lt"], wall_dk=shade(C["grey"], -0.4), floor=shade(C["grey"], -0.25),
      paper="brick", floor_kind="stone", dado=0)


def floor_ellipse(cx, y, cz, rx, rz, fill, n=28, **kw):
    r.poly([P(cx + rx * math.cos(2 * math.pi * i / n), y, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)],
           fill, **kw)


# ---------------- back wall: dial board (right) and a pipe run ----------------
r.wall_rect(1.7, 4.1, 1.5, 3.3, C["navy"], z=0.02, sw=3)
r.wall_rect(1.8, 4.0, 1.6, 3.2, shade(C["navy"], 0.06), z=0.03, stroke=None)
for (dx, dy) in ((2.3, 2.9), (3.5, 2.9), (2.3, 2.0), (3.5, 2.0)):
    r.ellipse_on_wall(dx, dy, 0.3, 0.3, C["linen"], z=0.04, sw=2)
    r.line3((dx, dy, 0.045), (dx + 0.18, dy + 0.1, 0.045), C["ink"], sw=2)
    r.ellipse_on_wall(dx, dy, 0.04, 0.04, C["brass"], z=0.05, stroke=None)
r.line3((2.9, 2.5, 0.03), (2.9, 3.0, 0.03), C["grey_lt"], sw=2, op=0.5)   # board's wire
r.line3((1.9, 1.7, 0.03), (2.1, 1.7, 0.03), C["brass"], sw=3)             # lever

# ---------------- the boiler ----------------
BX0, BX1, BZ0, BZ1, BY = -2.2, 2.2, 0.5, 2.4, 3.0
r.box(-2.45, 2.45, 0, 0.35, 0.3, 2.65, C["ink"], sw=2)                  # plinth
r.box(BX0, BX1, 0.35, BY, BZ0, BZ1, IRON, sw=2.5, top=shade(IRON, 0.2))  # body
floor_ellipse(0, BY, (BZ0 + BZ1) / 2, BX1, (BZ1 - BZ0) / 2, shade(IRON, 0.25), stroke=C["ink"], sw=2.5)
for k, yb in enumerate((0.9, 1.5, 2.1, 2.7)):                             # cylinder bands
    r.line3((BX0 + 0.02, yb, BZ1 + 0.005), (BX1 - 0.02, yb, BZ1 + 0.005), shade(IRON, -0.3), sw=2, op=0.7)
for rx in (-1.9, -1.2, 1.2, 1.9):                                         # rivets along the front
    for ry in (0.7, 2.9):
        r.ellipse_on_wall(rx, ry, 0.04, 0.04, shade(IRON, 0.35), z=BZ1 + 0.01, stroke=None)

# furnace door, on the front, glowing inside
r.wall_rect(-0.8, 0.8, 0.55, 1.75, C["ink"], z=BZ1 + 0.01, sw=3)
r.wall_rect(-0.65, 0.65, 0.7, 1.6, C["brass"], z=BZ1 + 0.02, stroke=None)
r.wall_rect(-0.5, 0.5, 0.85, 1.45, C["brass_lt"], z=BZ1 + 0.03, stroke=None)
for hx in (-0.5, -0.25, 0.0, 0.25, 0.5):                                   # door bars
    r.line3((hx, 0.7, BZ1 + 0.035), (hx, 1.6, BZ1 + 0.035), C["ink"], sw=2)
r.wall_rect(-0.85, -0.7, 0.5, 1.8, C["wine"], z=BZ1 + 0.04, stroke=None)
r.wall_rect(0.7, 0.85, 0.5, 1.8, C["wine"], z=BZ1 + 0.04, stroke=None)
r.ellipse_on_wall(0.0, 1.95, 0.12, 0.05, C["brass"], z=BZ1 + 0.04)            # coal shovel rest
# two big pressure gauges above
for gx in (-1.6, 1.6):
    r.ellipse_on_wall(gx, 2.2, 0.38, 0.38, C["ink"], z=BZ1 + 0.01, stroke=None, op=0.5)
    r.ellipse_on_wall(gx, 2.2, 0.34, 0.34, C["brass"], z=BZ1 + 0.02, sw=2)
    r.ellipse_on_wall(gx, 2.2, 0.27, 0.27, C["linen"], z=BZ1 + 0.03, sw=1.5)
    r.line3((gx, 2.2, BZ1 + 0.04), (gx + 0.16, 2.36, BZ1 + 0.04), C["wine"], sw=3)
    r.ellipse_on_wall(gx, 2.2, 0.03, 0.03, C["ink"], z=BZ1 + 0.05, stroke=None)

# ---------------- pipes ----------------
r.line3((-1.5, BY + 0.05, 1.5), (-1.5, 4.2, 1.5), C["brass"], sw=10)     # riser from the boiler top
r.line3((-1.5, 4.2, 1.5), (-1.5, 4.2, 0.02), C["brass"], sw=10)           # up and back to the wall
r.line3((1.0, BY + 0.05, 1.0), (1.0, 4.2, 1.0), C["grey_lt"], sw=7)
r.line3((1.0, 4.2, 1.0), (4.9, 4.2, 1.0), C["grey_lt"], sw=7)            # ceiling pipe to the right wall
r.line3((-2.6, 0.2, 2.9), (4.9, 0.2, 2.9), C["grey"], sw=8)               # floor pipe, front
r.line3((-2.6, 0.22, 2.9), (4.9, 0.22, 2.9), C["grey_lt"], sw=2, op=0.5)
for vx in (-2.4, 3.2):                                                    # valve on the floor pipe
    r.ellipse_on_wall(vx, 0.55, 0.14, 0.14, C["brass"], z=2.92, sw=2)

# ---------------- coal heap (left, against the wall) ----------------
CX, CZ = -3.3, 1.9
floor_ellipse(CX, 0.0, CZ, 1.25, 0.95, C["ink"], stroke=None)
floor_ellipse(CX, 0.25, CZ, 1.0, 0.75, C["shadow"], stroke=None)
floor_ellipse(CX + 0.05, 0.5, CZ - 0.05, 0.7, 0.5, C["shadow"], stroke=None)
floor_ellipse(CX + 0.1, 0.72, CZ - 0.1, 0.35, 0.25, C["grey"], stroke=None, op=0.8)
for (lx, lz, lr) in ((-0.8, 0.5, 0.09), (-0.4, 1.0, 0.1), (0.3, 0.6, 0.08), (0.6, 1.2, 0.11), (-0.1, 1.4, 0.07)):
    floor_ellipse(CX + lx, 0.0, CZ + lz * 0.6, lr, lr * 0.75, C["ink"], stroke=None)
for (lx, lz) in ((-0.3, 0.3), (0.15, -0.05), (0.4, 0.05), (-0.1, 0.1)):   # lumps catching the light
    floor_ellipse(CX + lx, 0.78, CZ + lz, 0.05, 0.04, C["grey_lt"], stroke=None, op=0.6)

# ---------------- wall things and light ----------------
r.wall_rect(-4.6, -3.2, 1.2, 2.6, C["navy"], z=0.02)                       # a shelf board on the back wall
r.wall_rect(-4.6, -3.2, 1.2, 1.26, C["wood_dk"], z=0.03)
glow(r, 0, 1.2, BZ1 + 0.1, rx=420, ry=300)                                  # warm light from the furnace
glow(r, -1.6, 2.2, BZ1 + 0.2, rx=160, ry=140)                               # a little spill over one gauge

finish(r, OUT)

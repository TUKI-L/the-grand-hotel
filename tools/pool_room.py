"""Basement: the old indoor swimming pool. Run: python tools/pool_room.py"""
import os
import math
from roomkit import *

r = Room()
import sys
DRAINED = "--drained" in sys.argv   # python tools/pool_room.py --drained -> pool_room__pool_drained.svg
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms",
                   "pool_room__pool_drained.svg" if DRAINED else "pool_room.svg")

shell(r, wall=C["sage"], wall_lt=C["sage_lt"], wall_dk=C["sage_dk"], floor=C["grey"],
      paper="tiles", floor_kind="stone", dado=0)

PX0, PX1, PZ0, PZ1 = -2.0, 2.0, 1.1, 3.0   # pool, sunk below the floor
WATER = -0.45

# checker tiles on the floor, kept inside the room walls (roomkit's tile fill spills past the side walls)
TS = 0.8
for xi in range(int(10 / TS)):
    for zi in range(int(7 / TS) + 1):
        x0, z0 = -5 + xi * TS, zi * TS
        if (xi + zi) % 2 == 0 and z0 < 7:
            r.floor_rect(x0, x0 + TS, z0, min(z0 + TS, 7.0), shade(C["grey"], 0.12), stroke=None)
for xi in range(int(10 / TS) + 1):
    r.line3((-5 + xi * TS, 0, 0), (-5 + xi * TS, 0, 7), C["ink"], sw=1.2, op=0.5)
for zi in range(int(7 / TS) + 1):
    r.line3((-5, 0, zi * TS), (5, 0, zi * TS), C["ink"], sw=1.2, op=0.5)


def floor_ellipse(cx, cz, rx, rz, fill, y=0.0, n=28, **kw):
    ps = [P(cx + rx * math.cos(2 * math.pi * i / n), y, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
    r.poly(ps, fill, **kw)


# ---------------- back wall: pipes and valves (right side) ----------------
r.line3((2.2, 1.5, 0.05), (4.0, 1.5, 0.05), C["grey"], sw=9)              # manifold pipe
r.line3((2.2, 1.5, 0.05), (2.2, 0.0, 0.05), C["grey"], sw=9)              # drop pipe to the floor
for vx in (2.5, 2.9, 3.3, 3.7):
    r.line3((vx, 1.5, 0.07), (vx, 1.95, 0.07), C["grey_lt"], sw=6)         # stem
    r.ellipse_on_wall(vx, 2.1, 0.2, 0.2, C["brass"], z=0.08, sw=2.5)        # wheel
    r.line3((vx - 0.17, 2.1, 0.09), (vx + 0.17, 2.1, 0.09), C["brass_lt"], sw=2.5)
    r.line3((vx, 1.93, 0.09), (vx, 2.27, 0.09), C["brass_lt"], sw=2.5)
    r.ellipse_on_wall(vx, 2.1, 0.05, 0.05, C["brass_lt"], z=0.09, sw=1)

# lifebuoy on the back wall, left
r.ellipse_on_wall(-3.0, 2.4, 0.3, 0.3, C["wine"], z=0.02)
r.ellipse_on_wall(-3.0, 2.4, 0.22, 0.22, C["linen"], z=0.03, stroke=None)
r.ellipse_on_wall(-3.0, 2.4, 0.13, 0.13, C["sage_dk"], z=0.04)

# ---------------- pool ----------------
# the water (sunk below the floor): only what shows through the opening in the floor
r.defs.append('<clipPath id="pool_open"><polygon points="%s"/></clipPath>'
              % pts([P(PX0, 0, PZ0), P(PX1, 0, PZ0), P(PX1, 0, PZ1), P(PX0, 0, PZ1)]))
r.raw('<g clip-path="url(#pool_open)">')
if DRAINED:
    WATER = -0.7   # the real bottom, now visible
r.floor_rect(PX0, PX1, PZ0, PZ1, C["linen_dk"] if DRAINED else C["navy_lt"], y=WATER)
for x in (-1.2, -0.4, 0.4, 1.2):                                              # bottom tile joints
    r.line3((x, WATER + 0.001, PZ0), (x, WATER + 0.001, PZ1), shade(C["navy_lt"], -0.3), sw=1.2, op=0.7)
for z in (1.6, 2.1, 2.6):
    r.line3((PX0, WATER + 0.001, z), (PX1, WATER + 0.001, z), shade(C["navy_lt"], -0.3), sw=1.2, op=0.7)
if not DRAINED:
    for (x0, x1, z) in ((-1.4, -0.6, 1.9), (0.5, 1.6, 2.35), (-0.9, 0.2, 2.8)):   # light ripples
        r.line3((x0, WATER + 0.002, z), (x1, WATER + 0.002, z - 0.02), C["linen"], sw=2, op=0.3)
    glow(r, 0, WATER, 2.0, rx=460, ry=210, cold=True)
else:
    # puddles left on the wet tiles, and one white feather
    for (px, pz, rx, rz) in ((-0.9, 1.5, 0.45, 0.15), (1.0, 1.35, 0.3, 0.1)):
        r.floor_rect(px - rx, px + rx, pz - rz, pz + rz, C["navy_lt"], y=WATER + 0.002, stroke=None, op=0.55)
    fx, fy = P(0.2, WATER + 0.01, 1.45)
    r.raw('<path d="M%.1f %.1f q30 -18 58 -4 q-26 4 -58 4 Z" fill="#f2ebdd" stroke="#1e1b18" stroke-width="1.5"/>' % (fx, fy))
    r.raw('<path d="M%.1f %.1f q28 -9 56 -4" fill="none" stroke="#a99f8c" stroke-width="1"/>' % (fx, fy))

# inner walls of the pool (the far one and the two sides)
r.quad3((PX0, WATER, PZ0), (PX1, WATER, PZ0), (PX1, 0, PZ0), (PX0, 0, PZ0), shade(C["linen_dk"], -0.12))
r.quad3((PX0, WATER, PZ0), (PX0, WATER, PZ1), (PX0, 0, PZ1), (PX0, 0, PZ0), shade(C["linen_dk"], -0.05))
r.quad3((PX1, WATER, PZ0), (PX1, WATER, PZ1), (PX1, 0, PZ1), (PX1, 0, PZ0), shade(C["linen_dk"], -0.2))
for z in (1.5, 2.0, 2.5):                                                      # tile joints on the far wall
    r.line3((PX0, WATER, z), (PX1, WATER, z), C["linen"], sw=1, op=0.4)
r.raw('</g>')

# the coping (pale tile edge) around the pool
ce = C["linen_dk"]
r.box(PX0 - 0.25, PX1 + 0.25, 0, 0.14, PZ0 - 0.25, PZ0, ce)          # far edge
r.box(PX0 - 0.25, PX0, 0, 0.14, PZ0, PZ1, ce)                        # left edge
r.box(PX1, PX1 + 0.25, 0, 0.14, PZ0, PZ1, ce)                        # right edge
r.box(PX0 - 0.25, PX1 + 0.25, 0, 0.14, PZ1, PZ1 + 0.25, ce)          # near edge

# drain grate on the far edge, middle
r.floor_rect(-0.5, 0.5, 0.87, 1.08, C["ink"], y=0.141, stroke=C["grey_lt"], sw=1.5)
for x in (-0.3, -0.1, 0.1, 0.3):
    r.line3((x, 0.142, 0.87), (x, 0.142, 1.08), C["grey_lt"], sw=1.5)

# ---------------- floor: mosaic and wet footprints (left) ----------------
MX, MZ = -3.4, 2.2
floor_ellipse(MX, MZ, 0.85, 0.85, C["linen_dk"], stroke=C["ink"], sw=2)
floor_ellipse(MX, MZ, 0.76, 0.76, C["navy"], stroke=None)
floor_ellipse(MX, MZ, 0.66, 0.66, C["sage_dk"], stroke=None)
floor_ellipse(MX, MZ, 0.58, 0.58, C["navy_lt"], stroke=None)
for rr in (0.7, 0.62):
    floor_ellipse(MX, MZ, rr, rr, "none", stroke=C["linen"], sw=1.2, op=0.5)

# four small glyphs in the quadrants: shell, fish, wave, moon
sx, sz = MX - 0.22, MZ - 0.22                                                  # shell (back left)
fan = [P(sx + 0.16 * math.cos(math.radians(a)), 0.002, sz + 0.16 * math.sin(math.radians(a)))
       for a in range(200, 345, 15)]
r.poly([P(sx, 0.002, sz)] + fan, C["linen"], stroke=C["ink"], sw=1)
for a in (220, 260, 300):
    r.line3((sx, 0.003, sz), (sx + 0.16 * math.cos(math.radians(a)), 0.003, sz + 0.16 * math.sin(math.radians(a))),
            C["ink"], sw=1, op=0.6)

fx, fz = MX + 0.22, MZ - 0.22                                                  # fish (back right)
floor_ellipse(fx + 0.02, fz, 0.13, 0.07, C["brass"], stroke=C["ink"], sw=1.2)
r.poly([P(fx - 0.10, 0.003, fz), P(fx - 0.2, 0.003, fz - 0.08), P(fx - 0.2, 0.003, fz + 0.08)],
       C["brass"], stroke=C["ink"], sw=1.2)

wx, wz = MX - 0.22, MZ + 0.22                                                  # wave (front left)
r.line3((wx - 0.17, 0.003, wz), (wx - 0.09, 0.003, wz - 0.06), C["linen"], sw=2.5)
r.line3((wx - 0.09, 0.003, wz - 0.06), (wx, 0.003, wz), C["linen"], sw=2.5)
r.line3((wx, 0.003, wz), (wx + 0.09, 0.003, wz - 0.06), C["linen"], sw=2.5)
r.line3((wx + 0.09, 0.003, wz - 0.06), (wx + 0.17, 0.003, wz), C["linen"], sw=2.5)
r.line3((wx - 0.17, 0.003, wz + 0.08), (wx - 0.09, 0.003, wz + 0.02), C["linen"], sw=2, op=0.6)

mx2, mz2 = MX + 0.22, MZ + 0.22                                                # moon (front right)
floor_ellipse(mx2, mz2, 0.14, 0.14, C["brass_lt"], stroke=None)
floor_ellipse(mx2 + 0.07, mz2 - 0.05, 0.12, 0.12, C["navy_lt"], stroke=None)

# wet paw prints: 4 of them, from the far edge of the pool to the service door
# (pad + four toes pointing at the door, dark and wet with a light sheen so they don't read as a shadow)
for i, (px, pz) in enumerate(((-2.45, 1.8), (-2.85, 1.3), (-2.45, 0.85), (-2.15, 0.4))):
    floor_ellipse(px, pz, 0.15, 0.11, C["navy"], stroke=None, op=0.85)
    floor_ellipse(px - 0.02, pz + 0.015, 0.075, 0.045, C["navy_lt"], stroke=None, op=0.6)
    for tx in (-0.135, -0.045, 0.045, 0.135):
        floor_ellipse(px + tx, pz - 0.16 + abs(tx) * 0.4, 0.042, 0.045, C["navy"], stroke=None, op=0.85)

# ---------------- columns ----------------
r.box(-4.6, -4.0, 0, 4.5, 0.2, 0.9, C["grey_lt"], sw=2)
r.box(-4.7, -3.9, 4.15, 4.5, 0.1, 1.0, C["grey"], sw=2)
r.box(4.0, 4.6, 0, 4.5, 0.2, 0.9, C["grey_lt"], sw=2)
r.box(3.9, 4.7, 4.15, 4.5, 0.1, 1.0, C["grey"], sw=2)

# ---------------- door (service door on the back wall) ----------------
back_door(r, "basement_hall", -2.0, -1.0, h=2.3, color=C["grey"])

# ---------------- click spots ----------------
r.spot("Mosaic on the floor", (MX - 0.9, 0, MZ - 0.9), (MX + 0.9, 0, MZ + 0.9))
r.spot("Four valves", (2.3, 0.9, 0.05), (3.95, 2.3, 0.1))
r.spot("Bottom of the pool", (PX0 + 0.05, WATER, PZ0 + 0.05), (PX1 - 0.05, WATER, PZ1 - 0.3))
r.spot("Wet footprints", (-3.1, 0, 0.15), (-1.9, 0, 1.95))
r.spot("Drain grate", (-0.5, 0.14, 0.87), (0.5, 0.15, 1.08))

finish(r, OUT)

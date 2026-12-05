"""Writing and post room. Run from the project root: python tools/writing_room.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "writing_room.svg")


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


def desk(x0, x1, z0, z1):
    """A writing desk: top on four legs, a drawer band under the top."""
    r.floor_shadow(x0, x1, z0, z1)
    r.legs(x0 + 0.05, x1 - 0.05, 0.7, z0 + 0.05, z1 - 0.05, C["wood_dk"], t=0.08)
    r.box(x0 + 0.1, x1 - 0.1, 0.58, 0.7, z0 + 0.1, z1 - 0.1, C["wood"])          # drawer band
    r.wall_rect(x0 + 0.2, x1 - 0.2, 0.61, 0.67, shade(C["wood"], 0.08), z=z1 - 0.1 + 0.002, sw=1.2)
    r.box(x0, x1, 0.7, 0.76, z0, z1, C["wood_lt"])                               # writing top


# ---------------- walls and floor ----------------
shell(r, wall=C["wood"], wall_lt=C["wood_lt"], wall_dk=C["wood_dk"],
      floor=C["sage_dk"], paper="panels", floor_kind="planks", dado_color=C["wood_dk"])

# ---------------- pigeonhole mail rack (back left, on the wall) ----------------
rx0, rx1, ry0, ry1, rz = -4.6, -1.4, 1.0, 3.6, 0.35
r.box(rx0, rx1, ry0, ry1, 0, rz, C["wood"], top=C["wood_lt"])               # carcass
cols, rows = 6, 5
cw, ch = (rx1 - rx0 - 0.2) / cols, (ry1 - ry0 - 0.2) / rows
for j in range(rows):
    for i in range(cols):
        x = rx0 + 0.1 + i * cw
        y = ry0 + 0.1 + j * ch
        r.wall_rect(x + 0.05, x + cw - 0.05, y + 0.05, y + ch - 0.05, shade(C["wood_dk"], -0.4), z=rz + 0.002, sw=1.0)
        k = (i * 3 + j * 2) % 5
        if k == 0:
            continue                                                           # an empty pigeonhole
        env = [C["paper"], C["linen"], C["rose"], C["paper"]][k % 4]
        r.wall_rect(x + 0.12, x + cw - 0.12, y + 0.12, y + ch * 0.62, env, z=rz + 0.004, sw=1.2)
        r.line3((x + 0.2, y + 0.3, rz + 0.005), (x + cw - 0.22, y + 0.3, rz + 0.005), C["grey"], sw=1.0, op=0.7)
        r.line3((x + 0.2, y + 0.22, rz + 0.005), (x + cw * 0.6, y + 0.22, rz + 0.005), C["grey"], sw=1.0, op=0.6)
        if k == 3:                                                             # a stamp corner
            r.wall_rect(x + cw - 0.3, x + cw - 0.14, y + ch * 0.45, y + ch * 0.6, C["wine"], z=rz + 0.006, sw=1.0)

# ---------------- writing desk (back right) ----------------
desk(1.6, 3.4, 0.6, 1.4)
r.quad3((2.0, 0.761, 0.8), (2.7, 0.761, 0.75), (2.75, 0.761, 1.25), (2.05, 0.761, 1.3), C["sage_lt"], sw=1.5)   # blotter
r.quad3((2.25, 0.762, 0.95), (2.9, 0.762, 0.9), (2.95, 0.762, 1.15), (2.3, 0.762, 1.2), C["paper"], sw=1.2)   # letter
r.line3((2.35, 0.763, 1.02), (2.8, 0.763, 0.99), C["grey"], sw=1.0)
r.line3((2.37, 0.763, 1.1), (2.82, 0.763, 1.07), C["grey"], sw=1.0)
cylinder(3.0, 0.9, 0.12, 0.76, 0.84, C["brass"], top=C["brass_lt"])          # ink stand base
cylinder(2.85, 0.85, 0.07, 0.84, 0.95, C["navy"], top=C["navy_lt"])          # ink bottle
cylinder(3.15, 1.0, 0.06, 0.84, 0.92, C["wine"], top=C["wine_lt"])           # second bottle

# ---------------- postbox (front right, nearest) ----------------
cylinder(3.9, 2.8, 0.42, 0, 1.6, C["wine"], top=shade(C["wine"], 0.2))
cylinder(3.9, 2.8, 0.44, 1.6, 1.68, C["wine"], top=C["wine_lt"])             # rim
r.raw('<rect x="%.1f" y="%.1f" width="34" height="8" fill="%s" stroke="#1e1b18" stroke-width="2"/>'
      % (P(3.9, 1.3, 2.8)[0] - 17, P(3.9, 1.3, 2.8)[1] - 4, C["ink"]))          # letter slot
r.line3((3.9, 1.1, 2.82), (3.9, 1.0, 2.82), C["brass"], sw=3)                 # small brass plate

# ---------------- desk with the dark leather writing set (front left) ----------------
desk(-1.1, 0.7, 1.5, 2.4)
r.quad3((-0.8, 0.761, 1.7), (0.2, 0.761, 1.65), (0.25, 0.761, 2.2), (-0.75, 0.761, 2.25), C["sage"], sw=1.5)      # blotter
r.quad3((-0.45, 0.762, 1.95), (0.25, 0.762, 1.9), (0.3, 0.762, 2.3), (-0.4, 0.762, 2.35), C["paper"], sw=1.2)     # letter sheet
r.line3((-0.35, 0.763, 2.05), (0.15, 0.763, 2.02), C["grey"], sw=1.0)
r.line3((-0.35, 0.763, 2.15), (0.12, 0.763, 2.12), C["grey"], sw=1.0)
r.box(-0.9, -0.5, 0.76, 0.8, 1.6, 1.8, C["navy_lt"], top=C["navy"])          # blotting pad case
r.line3((-0.5, 0.8, 1.6), (-0.5, 0.8, 1.8), C["brass"], sw=2)
cylinder(0.45, 1.7, 0.14, 0.76, 0.8, C["brass"], top=C["brass_lt"])          # ink pot
cylinder(0.45, 1.7, 0.1, 0.8, 0.92, C["navy_lt"], top=C["navy"])
r.line3((0.2, 0.9, 2.2), (0.55, 0.78, 1.85), C["ink"], sw=3)                  # pen

# ---------------- wall lamp and light ----------------
wall_lamp(r, 2.6, 3.2, 0.0)
glow(r, 2.6, 2.7, 0.2, rx=260, ry=200)

finish(r, OUT)

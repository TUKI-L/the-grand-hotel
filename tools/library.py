"""Hotel library. No doors and no click spots: the way out is the back arrow.
Run from the project root: python tools/library.py"""
import os
import random
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "library.svg")
rng = random.Random(31)


def bookcase(x0, x1, z0=0.0, depth=0.5, h=4.1, shelves=5):
    """A tall case against the back wall, full of books on the front face (z = z0 + depth)."""
    zf = z0 + depth
    r.floor_shadow(x0, x1, z0, zf, grow=0.05)
    r.box(x0, x1, 0.06, h, z0, zf, C["wood_dk"], sw=2.5)                     # carcass
    r.box(x0 - 0.05, x1 + 0.05, h, h + 0.1, z0 - 0.02, zf + 0.05, C["wood"], sw=2)   # cornice
    r.box(x0, x1, 0, 0.06, z0, zf, C["ink"], sw=1)                           # plinth
    r.wall_rect(x0 + 0.06, x1 - 0.06, 0.06, h - 0.02, C["ink"], z=zf + 0.001, stroke=None, op=0.6)  # dark interior
    step = (h - 0.1) / shelves
    palette = [C["wine"], C["navy"], C["sage_dk"], C["brass"], C["rose"], C["wood_lt"],
               C["grey"], C["linen_dk"], C["navy_lt"], C["wine_lt"], C["sage"]]
    for s in range(shelves):
        base = 0.06 + s * step
        r.box(x0 + 0.06, x1 - 0.06, base, base + 0.05, z0, zf, C["wood"], sw=1.5)   # shelf board
        x = x0 + 0.12
        while x < x1 - 0.2:
            if rng.random() < 0.12:                                          # the odd gap
                x += 0.15
                continue
            w = rng.uniform(0.1, 0.16)
            hh = rng.uniform(0.42, 0.58) * step
            if x + w > x1 - 0.1:
                break
            col = rng.choice(palette)
            if rng.random() < 0.25:                                          # a book leaning out
                r.box(x, x + w, base + 0.05, base + 0.05 + hh, zf + 0.04, zf + 0.22, shade(col, -0.1), sw=1.2)
            else:
                r.box(x, x + w, base + 0.05, base + 0.05 + hh, zf - 0.02, zf + 0.2, col, sw=1.2)
            # a gold line near the top of the spine
            r.line3((x + 0.01, base + 0.05 + hh - 0.06, zf + 0.201), (x + w - 0.01, base + 0.05 + hh - 0.06, zf + 0.201), C["brass_lt"], sw=1.2, op=0.7)
            x += w + 0.01
    r.box(x0 - 0.02, x1 + 0.02, 0, 0.12, z0 - 0.02, zf + 0.04, C["wood_dk"], sw=1.5)      # foot board


shell(r, wall=C["wood"], wall_lt=C["wood_lt"], wall_dk=shade(C["wood"], -0.3),
      floor=C["sage_dk"], floor_lt=C["sage"], paper="panels", floor_kind="planks",
      dado_color=C["wood_dk"])

# ---------------- back wall: two tall bookcases, a window between them ----------------
bookcase(-4.7, -2.45, 0.0, depth=0.45)
bookcase(2.45, 4.7, 0.0, depth=0.45)
# arched window in the middle of the back wall, drawn on the wall
r.wall_rect(-1.2, 1.2, 1.2, 3.6, C["ink"], sw=2.5)
r.wall_rect(-1.1, 1.1, 1.3, 3.5, C["navy"], sw=1.5)
r.wall_rect(-1.1, 1.1, 2.4, 2.46, C["ink"], stroke=None, op=0.5)
r.line3((0, 1.3, 0.001), (0, 3.5, 0.001), C["ink"], sw=3)
r.ellipse_on_wall(0.4, 3.0, 0.12, 0.12, C["paper"], stroke=None)
r.ellipse_on_wall(0.46, 3.05, 0.1, 0.1, C["navy"], stroke=None)
for (x0, x1) in ((-1.3, -0.8), (0.8, 1.3)):
    r.raw('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round" opacity="0.95"/>'
          % (*P(x0, 3.7, 0.02), *P(x1, 3.7, 0.02), *P((x0 + x1) / 2, 3.2, 0.02), C["wine"], C["ink"]))
r.line3((-1.5, 3.7, 0.02), (1.5, 3.7, 0.02), C["brass"], sw=4)

# ---------------- a rolling ladder leaning on the left case ----------------
LX0, LX1 = -3.4, -2.9          # the two rails, at the bottom
TOP_Y, TOP_Z = 3.85, 0.62      # leaning against the case front
r.line3((LX0, 0.0, 1.5), (LX0 + 0.1, TOP_Y, TOP_Z), C["wood_lt"], sw=4)
r.line3((LX1, 0.0, 1.5), (LX1 + 0.1, TOP_Y, TOP_Z), C["wood_lt"], sw=4)
for i in range(1, 9):
    t = i / 9.0
    y = TOP_Y * t
    z = 1.5 + (TOP_Z - 1.5) * t
    xa = LX0 + 0.1 * t
    xb = LX1 + 0.1 * t
    r.line3((xa, y, z), (xb, y, z), C["wood_lt"], sw=2.5)

# ---------------- reading corner, front right: armchair, side table, green lamp ----------------
armchair_x0, armchair_x1, armchair_z0, armchair_z1 = 1.4, 3.0, 1.45, 2.55
r.floor_shadow(armchair_x0, armchair_x1, armchair_z0, armchair_z1, grow=0.1)
r.legs(armchair_x0 + 0.05, armchair_x1 - 0.05, 0.12, armchair_z0 + 0.05, armchair_z1 - 0.05, C["wood_dk"], t=0.06)
col = C["wine"]
r.box(armchair_x0, armchair_x1, 0.12, 1.3, armchair_z0, armchair_z0 + 0.4, shade(col, -0.1), sw=2)   # back
r.box(armchair_x0, armchair_x0 + 0.22, 0.12, 0.75, armchair_z0 + 0.4, armchair_z1, col, sw=2)      # left arm
r.box(armchair_x1 - 0.22, armchair_x1, 0.12, 0.75, armchair_z0 + 0.4, armchair_z1, col, sw=2)      # right arm
r.box(armchair_x0 + 0.2, armchair_x1 - 0.2, 0.12, 0.5, armchair_z0 + 0.4, armchair_z1, shade(col, 0.08), sw=2)  # seat
r.box(armchair_x0 + 0.2, armchair_x1 - 0.2, 0.5, 0.6, armchair_z0 + 0.45, armchair_z1 - 0.04, shade(col, 0.18), sw=1.5)  # cushion

# a book left open on the armrest
r.box(2.6, 2.95, 0.75, 0.8, 1.6, 1.9, C["paper"], top="#f2ebdd", sw=1.2)

st_x0, st_x1, st_z0, st_z1 = 3.3, 3.85, 1.65, 2.05
r.floor_shadow(st_x0, st_x1, st_z0, st_z1, grow=0.06)
r.legs(st_x0 + 0.03, st_x1 - 0.03, 0.62, st_z0 + 0.03, st_z1 - 0.03, C["wood_dk"], t=0.05)
r.box(st_x0, st_x1, 0.6, 0.66, st_z0, st_z1, C["wood_lt"], sw=2)
# green lamp: a base, a stem and a green shade
lx, ly = P(3.57, 0.66, 1.85)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="14" ry="5" fill="%s" stroke="%s" stroke-width="1.5"/>' % (lx, ly, C["brass"], C["ink"]))
r.raw('<rect x="%.1f" y="%.1f" width="4" height="44" fill="%s" stroke="%s" stroke-width="1.2"/>' % (lx - 2, ly - 44, C["brass"], C["ink"]))
r.raw('<path d="M%.1f %.1f h36 l-10 -30 h-16 Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (lx - 18, ly - 40, C["sage_dk"], C["ink"]))
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="150" ry="110" fill="url(#glow)" opacity="0.8"/>' % (lx, ly - 38))

# ---------------- rug ----------------
rug(r, -1.8, 1.4, 1.5, 3.2, color=C["sage"], border=C["brass"])

# ---------------- light: two green-glass wall lamps and the glow ----------------
wall_lamp(r, -2.0, 3.25)
wall_lamp(r, 2.0, 3.25)
glow(r, 0, 2.6, 1.0, rx=520, ry=360)

finish(r, OUT)

"""Grand staircase hall. The stairs go up into the dark arch on the back wall.
Run from the project root: python tools/grand_staircase.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "grand_staircase.svg")


def portrait(x0, x1, y0, y1, frame, face, bg):
    """A framed oval portrait on the back wall, hung from a hook."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r.line3((cx, y1 + 0.35, 0), (x0 + 0.15, y1 + 0.02, 0), C["ink"], sw=1.5)
    r.line3((cx, y1 + 0.35, 0), (x1 - 0.15, y1 + 0.02, 0), C["ink"], sw=1.5)
    r.wall_rect(x0 - 0.05, x1 + 0.05, y0 - 0.06, y1 + 0.02, C["ink"], stroke=None, op=0.3)
    r.wall_rect(x0, x1, y0, y1, frame, sw=3)
    r.wall_rect(x0 + 0.12, x1 - 0.12, y0 + 0.12, y1 - 0.12, bg, sw=2)
    # an abstract painted landscape: a pale moon over dark hills
    r.ellipse_on_wall(cx + 0.2, cy + 0.45, 0.14, 0.14, face, z=0.003, stroke=None)
    r.ellipse_on_wall(cx - 0.05, cy - 0.45, 0.6, 0.35, shade(bg, -0.35), z=0.003, stroke=None)
    r.ellipse_on_wall(cx + 0.25, cy - 0.7, 0.5, 0.25, shade(bg, -0.2), z=0.003, stroke=None)


shell(r, wall=C["linen_dk"], wall_lt=C["linen"], wall_dk=shade(C["linen_dk"], -0.3),
      floor=C["linen_dk"], floor_lt=C["linen"], paper="panels", floor_kind="stone",
      dado_color=C["wood_dk"])

# ---------------- back wall: the stairs arch, a stone surround and columns ----------------
# stone surround
r.wall_rect(-1.95, 1.95, 0, 3.2, C["linen"], sw=2.5)
r.wall_rect(-1.85, 1.85, 0, 3.1, shade(C["linen"], -0.08), sw=1.5, op=0.6)
# two fluted columns flanking the arch
for cx in (-2.15, 2.15):
    r.box(cx - 0.18, cx + 0.18, 0, 0.25, 0, 0.3, C["linen_dk"], sw=1.5)              # plinth
    r.box(cx - 0.14, cx + 0.14, 0.25, 3.3, 0, 0.22, C["linen"], sw=1.5)              # shaft
    for k in (-0.07, 0, 0.07):
        r.line3((cx + k, 0.3, 0.23), (cx + k, 3.25, 0.23), C["linen_dk"], sw=1.2, op=0.7)
    r.box(cx - 0.22, cx + 0.22, 3.3, 3.45, 0, 0.3, C["linen_dk"], sw=1.5)            # capital
# the arch with steps going up (corridor_1)
stairs(r, "corridor_1", -1.45, 1.45, up=True, n=11, h=2.6)
# brass lamp frames either side of the arch

# ---------------- portraits (back wall) ----------------
portrait(-4.45, -3.05, 1.5, 3.25, C["brass"], C["linen_dk"], C["navy"])
portrait(3.05, 4.45, 1.5, 3.25, C["brass"], C["wine_lt"], C["sage_dk"])

# ---------------- runner carpet from the front to the arch ----------------
r.floor_rect(-0.6, 0.6, 0.2, 3.5, C["wine"])
r.floor_rect(-0.48, 0.48, 0.3, 3.4, "none", stroke=C["brass"], sw=1.5, op=0.8)
for z in (0.8, 1.6, 2.4, 3.2):
    r.line3((-0.6, 0.0, z), (0.6, 0.0, z), C["brass"], sw=1.5, op=0.6)

# ---------------- front newel posts with a velvet rope ----------------
for x in (-1.3, 1.3):
    r.floor_shadow(x - 0.14, x + 0.14, 2.7, 2.9, grow=0.05)
    r.box(x - 0.14, x + 0.14, 0, 0.12, 2.7, 2.9, C["brass"], sw=1.5)                # base
    r.box(x - 0.06, x + 0.06, 0.12, 1.1, 2.76, 2.84, C["brass"], sw=1.5)            # post
    sx, sy = P(x, 1.15, 2.8)
    r.raw('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1.5"/>' % (sx, sy - 8, 0.09 * F / 6.2, C["brass_lt"], C["ink"]))
rope = []
for i in range(21):
    t = i / 20.0
    x = -1.3 + 2.6 * t
    y = 1.05 - 0.25 * (1 - (2 * t - 1) ** 2)                 # sags in the middle
    rope.append(P(x, y, 2.8))
r.raw('<polyline points="%s" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % (pts(rope), C["wine"]))

# ---------------- a long bench and a plant, left and right ----------------
r.floor_shadow(-4.3, -3.0, 0.4, 0.95, grow=0.1)
r.legs(-4.25, -3.05, 0.42, 0.45, 0.9, C["wood_dk"], t=0.07)
r.box(-4.3, -3.0, 0.42, 0.5, 0.4, 0.95, C["wine"], top=C["wine_lt"], sw=2)
r.box(-4.3, -3.0, 0.5, 0.95, 0.4, 0.45, shade(C["wine"], -0.1), sw=2)               # bench back

# potted plant on the right, between the portrait and the wall
def fern(x, z, s=1.0):
    k = F / (CAM_Z - z)
    r.box(x - 0.22 * s, x + 0.22 * s, 0, 0.5 * s, z - 0.22 * s, z + 0.22 * s, C["grey"], sw=1.5)
    bx, by = P(x, 0.5 * s, z)
    for dx, dy in ((-0.7, 0.4), (-0.35, 0.9), (0.0, 1.05), (0.35, 0.9), (0.7, 0.4), (-0.5, 0.0), (0.5, 0.0)):
        ex, ey = bx + dx * 0.55 * s * k, by - dy * 0.6 * s * k
        mx, my = (bx + ex) / 2, min(by, ey) - 0.08 * k * s
        r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>'
              % (bx, by, mx, my, ex, ey, C["sage"], 0.12 * k * s))


fern(3.9, 2.5, 1.1)

# ---------------- light ----------------
wall_lamp(r, -1.75, 3.3)
wall_lamp(r, 1.75, 3.3)
r.line3((0, RH, 2.0), (0, 3.75, 2.0), C["brass"], sw=2.2)
r.ellipse_on_wall(0, 3.7, 0.7, 0.2, C["brass"], z=2.0)
for i in range(5):
    x = -0.5 + i * 0.25
    r.ellipse_on_wall(x, 3.72, 0.035, 0.1, C["linen"], z=2.0, sw=1)
    r.ellipse_on_wall(x, 3.84, 0.022, 0.035, "#f3d9a0", z=2.0, stroke=None)
glow(r, 0, 3.0, 1.5, rx=560, ry=380)

finish(r, OUT)

"""Glass conservatory: glass walls, palms, wicker chairs, tiled floor. Run: python tools/conservatory.py"""
import math
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "conservatory.svg")
RW, RH, RD = 5.0, 4.5, 7.0
GLASS, GLASS_LT, FRAME = C["navy"], C["navy_lt"], C["linen"]
GL_BOT, GL_TOP = 0.95, 4.25
WICKER = C["linen_dk"]
TERRA, TERRA_LT = "#a65f43", "#c27b5c"   # terracotta pots


def circle_pts(cx, cy, rx, ry, n=20):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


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


def cone(a, ra, b, rb, fill):
    """Solid between two camera-facing discs: centres a, b (world xyz), radii ra, rb."""
    (ax, ay), (bx, by) = P(*a), P(*b)
    ka, kb = F / (CAM_Z - a[2]), F / (CAM_Z - b[2])
    r.poly(hull(circle_pts(ax, ay, ra * ka, ra * ka) + circle_pts(bx, by, rb * kb, rb * kb)), fill, sw=1.5)


def disc(cx, y, cz, R, fill, stroke=C["ink"], sw=1.5):
    r.poly([P(cx + R * math.cos(2 * math.pi * i / 24), y, cz + R * math.sin(2 * math.pi * i / 24)) for i in range(24)],
           fill, stroke=stroke, sw=sw)


def plant(x, z, s=1.0, n=9, pot_h=0.7, pot_w=0.24, base_y=None, a0=-20, a1=200, leaf=C["sage"]):
    """Palm or fern: leaves are curved fronds fanned out from one point. Pot unless base_y is given (hanging)."""
    if base_y is None:
        r.box(x - pot_w, x + pot_w, 0, pot_h - 0.12, z - pot_w, z + pot_w, TERRA, sw=2)          # terracotta body
        r.box(x - pot_w - 0.04, x + pot_w + 0.04, pot_h - 0.12, pot_h, z - pot_w - 0.04, z + pot_w + 0.04,
              TERRA_LT, sw=2)                                                                  # rim
        disc(x, pot_h, z, pot_w * 0.9, C["wood_dk"], stroke=None)                              # soil
        base_y = pot_h
    bx, by = P(x, base_y, z)
    k = F / (CAM_Z - z)
    L = 0.95 * s * k
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        dx, dy = math.cos(a), -math.sin(a)
        tx = bx + L * dx
        ty = by + L * dy * 0.85 + 0.3 * L * abs(dx)          # sideways fronds sag
        ex, ey = tx - bx, ty - by
        D = math.hypot(ex, ey) or 1
        nx, ny = -ey / D, ex / D
        # the spine bows sideways, so each frond curves like a soft leaf
        spx, spy = bx + ex * 0.5 + nx * 0.2 * D, by + ey * 0.5 + ny * 0.2 * D
        w = 0.13 * D
        c1 = (spx + nx * w, spy + ny * w)
        c2 = (spx - nx * w, spy - ny * w)
        fill = leaf if i % 2 else shade(leaf, -0.2)
        r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" stroke="%s" '
              'stroke-width="1.2" stroke-linejoin="round"/>'
              % (bx, by, c1[0], c1[1], tx, ty, c2[0], c2[1], bx, by, fill, C["ink"]))


def wicker_chair(x0, z0, s=0.8):
    x1, z1 = x0 + s, z0 + s
    r.floor_shadow(x0, x1, z0, z1, grow=0.1, op=0.3)
    r.wall_rect(x0 + 0.02, x1 - 0.02, 0.5, 1.3, WICKER, z=z0 + 0.01, sw=1.5)          # back, behind the seat
    for yy in (0.6, 0.75, 0.9, 1.05, 1.2):                                              # weave
        r.line3((x0 + 0.02, yy, z0 + 0.012), (x1 - 0.02, yy, z0 + 0.012), C["wood_dk"], sw=1.0, op=0.5)
    r.legs(x0 + 0.05, x1 - 0.05, 0.46, z0 + 0.05, z1 - 0.05, WICKER, t=0.07)
    r.box(x0, x1, 0.46, 0.54, z0, z1, WICKER, sw=1.5)
    r.box(x0 + 0.06, x1 - 0.06, 0.54, 0.6, z0 + 0.06, z1 - 0.06, shade(C["rose"], 0.1), sw=1.2)   # cushion


def wicker_table(x, z, R=0.36):
    r.floor_shadow(x - R, x + R, z - R, z + R, grow=0.05, op=0.3)
    disc(x, 0.01, z, R * 0.7, C["wood_dk"])
    r.box(x - 0.05, x + 0.05, 0, 0.66, z - 0.05, z + 0.05, C["wood_dk"], sw=1.5)
    disc(x, 0.7, z, R, C["wood_lt"])
    r.box(x - 0.08, x + 0.04, 0.7, 0.78, z - 0.05, z + 0.07, C["linen"], top=C["paper"])   # teacup


shell(r, wall=C["sage_dk"], wall_lt=C["sage_lt"], wall_dk=shade(C["sage_dk"], -0.3),
      floor=C["sage"], floor_lt=C["linen"], paper="plain", floor_kind="tiles",
      dado=GL_BOT, dado_color=C["wood_dk"], ceiling=shade(C["navy"], -0.25))

# ---- glass back wall: panes, frame, moon, stars ----
r.wall_rect(-RW, RW, GL_BOT, GL_TOP, GLASS)
for i in range(3):
    gx = -3.4 + i * 1.3
    r.wall_rect(gx, gx + 0.35, GL_BOT + 0.2, GL_TOP - 0.3, GLASS_LT, stroke=None, op=0.35)
for x in (-3.9, -2.6, -1.3, 0.0, 1.3, 2.6, 3.9):
    r.line3((x, GL_BOT, 0), (x, GL_TOP, 0), FRAME, sw=4)
r.line3((-RW, 2.7, 0), (RW, 2.7, 0), FRAME, sw=4)
r.ellipse_on_wall(2.3, 3.4, 0.22, 0.22, C["paper"], stroke=None)
r.ellipse_on_wall(2.38, 3.46, 0.2, 0.2, GLASS, stroke=None)
for (sx, sy) in ((-3.2, 3.6), (-0.7, 3.2), (0.6, 3.7), (4.2, 3.4), (-4.4, 3.2)):
    r.ellipse_on_wall(sx, sy, 0.03, 0.03, C["paper"], stroke=None)

# ---- glass side walls ----
for side in (-RW, RW):
    r.quad3((side, GL_BOT, 0), (side, GL_BOT, RD), (side, GL_TOP, RD), (side, GL_TOP, 0), GLASS)
    for z in (1.4, 2.8, 4.2, 5.6):
        r.line3((side, GL_BOT, z), (side, GL_TOP, z), FRAME, sw=3)
    r.line3((side, 2.7, 0), (side, 2.7, RD), FRAME, sw=3)

# ---- plants and furniture, back to front ----
plant(-3.9, 0.6, s=0.75)                     # back left palm
plant(3.9, 0.5, s=0.75)                      # back right palm
plant(-1.9, 0.55, s=0.4, n=7)               # small fern
plant(1.9, 0.5, s=0.4, n=7)
wicker_chair(-2.2, 1.2)
wicker_table(-0.9, 1.9)
wicker_chair(0.1, 2.2)
plant(-3.3, 2.7, s=0.95)                     # big palm, front left
# hanging fern from the glass roof
r.line3((1.4, RH, 2.8), (1.4, 2.95, 2.8), C["wood_dk"], sw=2)
cone((1.4, 2.95, 2.8), 0.22, (1.4, 2.8, 2.8), 0.3, C["wood_lt"])
plant(1.4, 2.8, s=0.45, n=8, base_y=2.85, a0=-165, a1=-15)
plant(3.5, 3.0, s=1.0)                      # big palm, front right

glow(r, 0, 2.4, 0, rx=420, ry=280, cold=True)

finish(r, OUT)

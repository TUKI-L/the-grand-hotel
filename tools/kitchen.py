"""Hotel kitchen (reached through the dining room swing door). Run: python tools/kitchen.py"""
import math
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "kitchen.svg")


def pot(x, ytop, z, rad=0.22, h=0.24, color=None):
    """A copper pot hanging from a rail: rim at height ytop, body h tall, seen from the camera."""
    color = color or C["brass"]
    top = P(x, ytop, z)
    k = F / (CAM_Z - z)
    rx, ry = rad * k, rad * 0.32 * k
    base = P(x, ytop - h, z)
    r.raw('<path d="M%.1f %.1f v%.1f a%.1f %.1f 0 0 0 %.1f 0 v%.1f" fill="%s" stroke="%s" stroke-width="2"/>'
          % (top[0] - rx, top[1], base[1] - top[1], rx, ry, 2 * rx, top[1] - base[1], color, C["ink"]))
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="2"/>'
          % (top[0], top[1], rx, ry, shade(color, 0.3), C["ink"]))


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


def ring(cx, y, cz, R, n=24):
    """A horizontal circle in world space, projected to the screen."""
    return [P(cx + R * math.cos(2 * math.pi * i / n), y, cz + R * math.sin(2 * math.pi * i / n)) for i in range(n)]


def hook_rail(x0, x1, y, z=0.0):
    r.line3((x0, y, z + 0.02), (x1, y, z + 0.02), C["grey_lt"], sw=4)
    x = x0 + 0.3
    while x < x1:
        r.line3((x, y, z + 0.02), (x, y - 0.15, z + 0.02), C["grey_lt"], sw=2)
        x += 0.55


shell(r, wall=C["linen_dk"], wall_lt=C["linen"], wall_dk=shade(C["linen_dk"], -0.3),
      floor=C["grey_lt"], floor_lt=C["linen"], paper="tiles", floor_kind="none", dado=0)
# checkered floor tiles, kept inside the walls (0.5 m squares, 20 across)
for i in range(20):
    for j in range(14):
        x0 = -5.0 + i * 0.5
        z0 = j * 0.5
        if (i + j) % 2 == 0:
            r.floor_rect(x0, x0 + 0.5, z0, z0 + 0.5, C["linen"], stroke=None)

# ---------------- back wall: copper hood and stove on the right ----------------
st_x0, st_x1, st_z0, st_z1 = 1.5, 3.9, 0.0, 0.95
# hood: a canopy directly above the stove, with a duct up to the cornice
r.box(st_x0, st_x1, 1.75, 1.95, 0.0, 0.55, C["brass"], sw=2)
r.box(st_x0 + 0.15, st_x1 - 0.15, 1.6, 1.75, 0.1, 0.42, C["brass_lt"], sw=1.5)
r.box(2.7 - 0.2, 2.7 + 0.2, 1.95, 4.25, 0.12, 0.32, C["brass_lt"], sw=1.5)
# stove body
r.floor_shadow(st_x0, st_x1, st_z0, st_z1)
r.legs(st_x0 + 0.05, st_x1 - 0.05, 0.12, st_z0 + 0.05, st_z1 - 0.05, C["ink"], t=0.08)
r.box(st_x0, st_x1, 0.12, 0.95, st_z0, st_z1, C["sage_dk"], top=C["grey"], sw=2.5)
r.box(st_x0 - 0.04, st_x1 + 0.04, 0.95, 0.99, st_z0 - 0.04, st_z1 + 0.04, C["grey_lt"], sw=2)
for bx in (st_x0 + 0.5, st_x0 + 1.3, st_x0 + 2.1):
    for bz in (0.35, 0.65):
        sx, sy = P(bx, 1.0, bz)
        k = F / (CAM_Z - bz)
        r.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="2"/>'
              % (sx, sy, 0.16 * k, 0.05 * k, C["ink"], C["ink"]))
# oven door with a window and brass handle
r.wall_rect(st_x0 + 0.2, st_x1 - 0.2, 0.25, 0.85, C["ink"], z=st_z1 + 0.002, sw=2)
r.wall_rect(st_x0 + 0.35, st_x1 - 0.35, 0.4, 0.7, C["navy"], z=st_z1 + 0.003, sw=1.5, op=0.85)
r.line3((st_x0 + 0.3, 0.8, st_z1 + 0.005), (st_x1 - 0.3, 0.8, st_z1 + 0.005), C["brass_lt"], sw=5)
r.box(st_x0 + 0.5, st_x1 - 0.5, 0.2, 0.25, st_z1 + 0.0, st_z1 + 0.01, C["grey"], sw=0.5)

# ---------------- back wall: copper pots on a rail, left ----------------
# brass rail on the wall; each pot hangs from a small hook on it
r.wall_rect(-4.3, -1.6, 2.66, 2.72, C["brass"], z=0.01, sw=1.2)
for (px, ph, rad, col) in ((-3.9, 0.42, 0.26, C["brass"]), (-3.45, 0.3, 0.2, C["wine_lt"]),
                           (-2.95, 0.38, 0.24, C["brass"]), (-2.35, 0.26, 0.18, C["grey_lt"]),
                           (-1.9, 0.36, 0.22, C["brass"])):
    r.line3((px, 2.66, 0.03), (px, 2.42, 0.03), C["ink"], sw=1.5)
    pot(px, 2.42, 0.05, rad=rad, h=ph, color=col)

# ---------------- sink and counter, left ----------------
sk_x0, sk_x1, sk_z0, sk_z1 = -4.3, -1.6, 0.25, 0.95
r.floor_shadow(sk_x0, sk_x1, sk_z0, sk_z1)
r.legs(sk_x0 + 0.05, sk_x1 - 0.05, 0.12, sk_z0 + 0.05, sk_z1 - 0.05, C["wood_dk"], t=0.07)
r.box(sk_x0, sk_x1, 0.12, 0.92, sk_z0, sk_z1, C["wood"], sw=2)
r.box(sk_x0 - 0.04, sk_x1 + 0.04, 0.92, 0.97, sk_z0 - 0.04, sk_z1 + 0.04, C["grey_lt"], top=C["linen"], sw=2)
r.box(-3.5, -2.5, 0.97, 0.98, 0.38, 0.8, C["ink"], sw=1)                            # sink basin
sbx, sby = P(-3.0, 0.97, 0.6)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="24" ry="8" fill="%s" opacity="0.45"/>' % (sbx, sby, C["ink"]))
r.line3((-2.85, 0.97, 0.3), (-2.85, 1.35, 0.3), C["brass"], sw=5)                    # tap
r.line3((-2.85, 1.35, 0.3), (-2.6, 1.35, 0.5), C["brass"], sw=5)
r.line3((-2.6, 1.35, 0.5), (-2.6, 1.2, 0.5), C["brass"], sw=4)
r.box(-4.0, -3.5, 0.97, 1.02, 0.5, 0.75, C["linen_dk"], top=C["paper"], sw=1.5)     # soap dish, bowl
r.box(-1.95, -1.7, 0.97, 1.12, 0.4, 0.6, C["paper"], top="#f2ebdd", sw=1.5)          # jug
r.box(-4.2, -3.9, 0.97, 1.1, 0.55, 0.8, C["brass"], sw=1.5)                         # tall tin

# ---------------- swing door to the dining room, centre of the back wall ----------------
back_door(r, "dining_room", -0.75, 0.75, h=2.1)

# ---------------- worktable, centre front ----------------
wt_x0, wt_x1, wt_z0, wt_z1 = -0.9, 0.9, 1.95, 2.75
r.floor_shadow(wt_x0, wt_x1, wt_z0, wt_z1)
r.legs(wt_x0 + 0.05, wt_x1 - 0.05, 0.82, wt_z0 + 0.05, wt_z1 - 0.05, C["wood_dk"], t=0.08)
r.box(wt_x0, wt_x1, 0.14, 0.2, wt_z0 + 0.05, wt_z1 - 0.05, C["wood_dk"], sw=1.5)     # shelf under the top
r.box(wt_x0, wt_x1, 0.82, 0.9, wt_z0, wt_z1, C["wood_lt"], sw=2)                      # butcher block top
for i in range(5):                                                                    # wood grain lines
    z = wt_z0 + 0.2 + i * 0.15
    r.line3((wt_x0 + 0.1, 0.9, z), (wt_x1 - 0.1, 0.9, z), C["wood_dk"], sw=1, op=0.35)
# cutting board, knife, bowl of eggs
r.box(-0.5, -0.05, 0.9, 0.93, 2.1, 2.45, C["paper"], top="#f2ebdd", sw=1.5)
r.box(0.1, 0.36, 0.9, 0.915, 2.3, 2.42, C["grey_lt"], top=C["linen"], sw=1)        # knife blade
r.box(0.36, 0.5, 0.9, 0.95, 2.3, 2.42, C["wood_dk"], sw=1)                          # knife handle
r.box(0.42, 0.7, 0.9, 1.0, 2.0, 2.18, C["linen"], top="#f2ebdd", sw=1.5)            # bowl
for (ex, ez) in ((0.5, 2.5), (0.58, 2.45), (0.45, 2.4)):
    sx, sy = P(ex, 1.0, ez)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="10" ry="7" fill="%s" stroke="%s" stroke-width="1.5"/>' % (sx, sy, C["paper"], C["ink"]))

# hanging ladle and whisk on a rail above the worktable
hook_rail(-0.9, 0.9, 2.9)
r.line3((-0.4, 2.8, 0.03), (-0.4, 2.55, 0.03), C["grey_lt"], sw=3)
r.ellipse_on_wall(-0.4, 2.48, 0.07, 0.07, C["grey_lt"], z=0.03, sw=2)
r.line3((0.1, 2.8, 0.03), (0.1, 2.55, 0.03), C["grey_lt"], sw=3)
r.ellipse_on_wall(0.1, 2.42, 0.05, 0.12, C["brass_lt"], z=0.03, sw=2)

# ---------------- stool and bin ----------------
r.floor_shadow(2.0, 2.5, 2.3, 2.75, grow=0.1)
r.legs(2.05, 2.45, 0.55, 2.35, 2.7, C["wood_dk"], t=0.06)
r.box(2.0, 2.5, 0.55, 0.62, 2.3, 2.75, C["wine"], sw=1.5)                            # stool seat
r.box(-2.9, -2.1, 0, 0.55, 2.05, 2.6, C["grey"], sw=2)                               # bin, front left
r.line3((-2.9, 0.55, 2.05), (-2.1, 0.55, 2.05), C["ink"], sw=1, op=0.3)

r.ellipse_on_wall(0, 1.5, 0.2, 0.2, C["brass"], z=0.004, sw=2)          # porthole frame
r.ellipse_on_wall(0, 1.5, 0.15, 0.15, C["navy"], z=0.005, sw=1.2, op=0.8)

# ---------------- light: a bowl lamp on a cord from the ceiling ----------------
r.line3((0, RH, 1.4), (0, 3.95, 1.4), C["grey_lt"], sw=3)
r.poly(hull(ring(0, 3.95, 1.4, 0.09) + ring(0, 3.7, 1.4, 0.5)), C["grey"], sw=2)
r.poly(ring(0, 3.7, 1.4, 0.5), "none", stroke=C["brass"], sw=2.5)
r.poly(ring(0, 3.95, 1.4, 0.09), C["brass"], sw=1.5)
glow(r, 0, 3.0, 1.4, rx=520, ry=380)

finish(r, OUT)

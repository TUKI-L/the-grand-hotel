"""Hotel lounge. Run from the project root: python tools/lounge.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "lounge.svg")


def palm(x, z, s=1.0):
    k = F / (CAM_Z - z)
    bx, by = P(x, 0.5 * s, z)
    tx, ty = P(x, 2.3 * s, z)
    r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>'
          % (bx, by, bx + 4 * s, (by + ty) / 2, tx, ty, C["wood_dk"], 0.09 * k))
    for dx, dy in ((-1.1, -0.1), (-0.8, 0.5), (-0.3, 0.75), (0.3, 0.75), (0.8, 0.5), (1.1, -0.1), (0.6, -0.5), (-0.6, -0.5)):
        ex, ey = tx + dx * 0.5 * s * k, ty - dy * 0.5 * s * k
        mx, my = (tx + ex) / 2, min(ty, ey) - 0.12 * k * s
        r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>'
              % (tx, ty, mx, my, ex, ey, C["sage"], 0.16 * k * s))
    r.box(x - 0.25 * s, x + 0.25 * s, 0, 0.5 * s, z - 0.25 * s, z + 0.25 * s, C["grey"], sw=1.5)


def side_table(x0, x1, z0, z1, h=0.62, color=None):
    color = color or C["wood"]
    r.floor_shadow(x0, x1, z0, z1, grow=0.08)
    r.legs(x0 + 0.04, x1 - 0.04, h - 0.06, z0 + 0.04, z1 - 0.04, C["wood_dk"], t=0.05)
    r.box(x0, x1, h - 0.06, h, z0, z1, color, sw=2)


def armchair(x0, x1, z0, z1, color=None, back_h=1.3):
    """Upholstered armchair. Backrest and arms on the far side and the sides."""
    color = color or C["wine"]
    seat = 0.5
    r.floor_shadow(x0, x1, z0, z1, grow=0.1)
    r.legs(x0 + 0.05, x1 - 0.05, 0.12, z0 + 0.05, z1 - 0.05, C["wood_dk"], t=0.06)
    r.box(x0, x1, 0.12, back_h, z0, z0 + 0.4, shade(color, -0.1), sw=2)          # backrest
    r.box(x0, x0 + 0.22, 0.12, 0.75, z0 + 0.4, z1, color, sw=2)                  # left arm
    r.box(x1 - 0.22, x1, 0.12, 0.75, z0 + 0.4, z1, color, sw=2)                  # right arm
    r.box(x0 + 0.2, x1 - 0.2, 0.12, seat, z0 + 0.4, z1, shade(color, 0.08), sw=2)  # seat
    r.box(x0 + 0.2, x1 - 0.2, seat, seat + 0.1, z0 + 0.45, z1 - 0.04, shade(color, 0.18), sw=1.5)  # cushion


shell(r, wall=C["sage_dk"], wall_lt=C["sage_lt"], wall_dk=shade(C["sage_dk"], -0.3),
      floor=C["wood_dk"], floor_lt=C["wood"], paper="damask", floor_kind="planks",
      dado_color=C["wood_dk"])

# ---------------- back wall ----------------
# fireplace, centre
r.wall_rect(-1.5, 1.5, 0, 2.3, C["linen_dk"], sw=2.5)
r.wall_rect(-1.3, 1.3, 0.12, 2.1, shade(C["linen_dk"], -0.1), sw=1.5)
r.wall_rect(-0.85, 0.85, 0, 1.25, C["ink"], z=0.003)
r.wall_rect(-0.85, 0.85, 0, 0.12, C["wood_dk"], z=0.004)
fx, fy = P(0, 0.45, 0.003)
r.raw('<path d="M%.1f %.1f q-22 -30 -6 -60 q8 26 14 -6 q8 22 22 6 q2 30 -30 60 Z" fill="%s" opacity="0.9"/>' % (fx, fy, C["rose"]))
r.raw('<path d="M%.1f %.1f q-10 -18 -3 -34 q6 14 9 -4 q6 12 12 4 q2 16 -18 34 Z" fill="#f3d9a0"/>' % (fx, fy))
r.box(-1.7, 1.7, 2.3, 2.42, 0, 0.35, C["wood_dk"], sw=2.5)                                 # mantel
r.box(-0.5, 0.5, 2.42, 2.9, 0.05, 0.25, C["brass"], sw=1.5)                                 # mantel clock
r.ellipse_on_wall(0, 2.65, 0.2, 0.2, C["paper"], z=0.12, sw=2)
r.line3((0, 2.65, 0.13), (0, 2.75, 0.13), C["ink"], sw=2)
for x in (-1.2, 1.2):
    r.box(x - 0.05, x + 0.05, 2.42, 2.7, 0.1, 0.2, C["brass_lt"], sw=1)                    # candles on mantel
    r.ellipse_on_wall(x, 2.74, 0.04, 0.04, "#f3d9a0", z=0.15, stroke=None)

# framed portrait, back-left
r.line3((-3.6, 3.8, 0), (-3.9, 2.9, 0), C["ink"], sw=1.5)
r.line3((-3.6, 3.8, 0), (-3.3, 2.9, 0), C["ink"], sw=1.5)
r.wall_rect(-4.25, -2.95, 1.9, 3.1, C["brass"], sw=3)
r.wall_rect(-4.12, -3.08, 2.03, 2.97, C["navy"], sw=2)
r.ellipse_on_wall(-3.6, 2.6, 0.18, 0.2, C["wine_lt"], z=0.003, stroke=None)
r.ellipse_on_wall(-3.6, 2.85, 0.1, 0.1, C["grey_lt"], z=0.003, stroke=None)

# narrow plain door (to the pool), back-right, half hidden behind the armchair
r.wall_rect(3.55, 4.55, 0, 2.2, C["wood"], sw=2)
r.wall_rect(3.62, 4.48, 0.05, 2.14, C["wood_dk"], sw=2)
r.ellipse_on_wall(3.98, 1.1, 0.04, 0.04, C["brass_lt"], z=0.004)
r.spot("pool_room", (3.55, 0, 0), (4.55, 2.2, 0))

# ---------------- back-left corner ----------------
palm(-4.2, 0.35, 1.0)

# ---------------- left: velvet sofa, side table and lamp ----------------
so_x0, so_x1, so_z0, so_z1 = -4.2, -1.6, 1.25, 2.2
r.floor_shadow(so_x0, so_x1, so_z0, so_z1, grow=0.1)
r.legs(so_x0 + 0.05, so_x1 - 0.05, 0.14, so_z0 + 0.05, so_z1 - 0.05, C["wood_dk"], t=0.07)
r.box(so_x0, so_x1, 0.14, 1.0, so_z0, so_z0 + 0.3, C["wine"], sw=2.5)           # back
r.box(so_x0 - 0.05, so_x0 + 0.25, 0.14, 0.7, so_z0 + 0.3, so_z1, C["wine"], sw=2.5)  # left arm
r.box(so_x1 - 0.25, so_x1 + 0.05, 0.14, 0.7, so_z0 + 0.3, so_z1, C["wine"], sw=2.5)  # right arm
r.box(so_x0 + 0.22, so_x1 - 0.22, 0.14, 0.4, so_z0 + 0.3, so_z1 - 0.02, shade(C["wine"], -0.1), sw=2)  # base
r.box(so_x0 + 0.22, so_x1 - 0.22, 0.4, 0.55, so_z0 + 0.32, so_z1 - 0.04, shade(C["wine"], 0.14), sw=2)  # cushion
for cx in (-3.5, -2.5):                                                           # two scatter cushions
    r.box(cx - 0.22, cx + 0.22, 0.55, 0.9, so_z0 + 0.36, so_z0 + 0.52, C["brass"], sw=1.5)
r.spot("Sofa cushions", (so_x0, 0, so_z0), (so_x1, 1.0, so_z1))

side_table(-4.8, -4.25, 1.3, 1.85, h=0.6, color=C["wood_lt"])
lx, ly = P(-4.52, 0.6, 1.57)
r.raw('<path d="M%.1f %.1f h30 l-8 -34 h-14 Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (lx - 15, ly, C["linen"], C["ink"]))
r.raw('<rect x="%.1f" y="%.1f" width="5" height="36" fill="%s" stroke="%s" stroke-width="1.5"/>' % (lx - 2.5, ly - 36, C["brass"], C["ink"]))

# ---------------- centre: rug, coffee table ----------------
rug(r, -1.6, 1.6, 1.8, 3.4, color=C["wine_lt"], border=C["brass"])
ct_x0, ct_x1, ct_z0, ct_z1 = -0.7, 0.7, 2.05, 2.7
r.floor_shadow(ct_x0, ct_x1, ct_z0, ct_z1)
r.legs(ct_x0 + 0.05, ct_x1 - 0.05, 0.42, ct_z0 + 0.05, ct_z1 - 0.05, C["brass"], t=0.06)
r.box(ct_x0, ct_x1, 0.42, 0.48, ct_z0, ct_z1, C["wood_dk"], sw=2)
r.box(-0.25, -0.1, 0.48, 0.84, 2.2, 2.35, C["navy"], top=C["navy_lt"], sw=1.5)   # decanter
r.box(-0.22, -0.13, 0.84, 0.92, 2.22, 2.33, C["brass_lt"], sw=1)
r.box(0.1, 0.22, 0.48, 0.6, 2.25, 2.38, C["paper"], top="#f2ebdd", sw=1.5)        # glass

# ---------------- right: armchair facing the fire, lamp table ----------------
armchair(3.4, 5.0, 0.8, 1.6, color=C["wine_lt"], back_h=1.3)

side_table(1.6, 2.2, 1.9, 2.5, h=0.62, color=C["wood"])
r.box(1.8, 2.0, 0.62, 0.7, 2.05, 2.35, C["linen"], top=C["paper"], sw=1.5)       # vase base
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="8" ry="5" fill="%s" stroke="%s" stroke-width="1"/>' % (*P(1.9, 0.72, 2.2), C["rose"], C["ink"]))

# ---------------- wall lamps and light ----------------
wall_lamp(r, -2.8, 3.1)
wall_lamp(r, 2.8, 3.1)
glow(r, 0, 1.2, 0.2, rx=520, ry=380)

finish(r, OUT)

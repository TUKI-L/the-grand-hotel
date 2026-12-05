"""Kids' playroom: rocking horse, blocks, small table, dollhouse, toy train. Run: python tools/kids_playroom.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "kids_playroom.svg")

PINK = shade(C["rose"], 0.22)       # faded pastel walls
PINK_LT = shade(C["rose"], 0.5)
MINT = shade(C["sage_lt"], 0.25)    # faded pastel sage
HORSE = shade(C["wine_lt"], 0.3)
DARK = C["wood_dk"]


def kid_chair(x0, z0, s=0.5):
    x1, z1 = x0 + s, z0 + s
    r.floor_shadow(x0, x1, z0, z1, grow=0.05, op=0.3)
    r.wall_rect(x0 + 0.03, x1 - 0.03, 0.55, 0.95, C["wood_lt"], z=z0 + 0.01, sw=1.5)     # back
    r.legs(x0 + 0.04, x1 - 0.04, 0.34, z0 + 0.04, z1 - 0.04, C["wood_lt"], t=0.05)
    r.box(x0, x1, 0.34, 0.4, z0, z1, C["wood_lt"], top=shade(C["wood_lt"], 0.2))


shell(r, wall=PINK, wall_lt=PINK_LT, wall_dk=shade(C["rose"], -0.1), floor=C["wood"],
      paper="stripes", floor_kind="planks", dado_color=MINT)

# ---- window, back wall ----
r.wall_rect(-0.8, 0.8, 1.9, 3.5, C["wood_lt"])
r.wall_rect(-0.68, 0.68, 2.0, 3.4, shade(C["navy_lt"], 0.45))
r.line3((0, 2.0, 0), (0, 3.4, 0), C["wood_lt"], sw=4)
r.line3((-0.68, 2.7, 0), (0.68, 2.7, 0), C["wood_lt"], sw=4)
r.box(-0.9, 0.9, 1.84, 1.9, 0, 0.16, C["linen_dk"])                                     # sill

# ---- toy train on its rails, front-left ----
for zz in (2.6, 2.9):
    r.line3((-2.7, 0.01, zz), (0.9, 0.01, zz), C["grey_lt"], sw=2.5)
for i in range(15):
    xx = -2.7 + i * 0.25
    r.line3((xx, 0.012, 2.52), (xx, 0.012, 2.98), DARK, sw=3)
r.box(-2.2, -1.4, 0.05, 0.55, 2.64, 2.86, shade(C["wine_lt"], 0.1), top=shade(C["wine_lt"], 0.3))   # engine
r.box(-2.0, -1.8, 0.55, 0.8, 2.7, 2.8, C["navy_lt"], top=C["grey_lt"])                              # chimney
r.box(-0.9, -0.1, 0.05, 0.5, 2.64, 2.86, MINT, top=shade(MINT, 0.2))                               # carriage
r.box(0.0, 0.9, 0.05, 0.5, 2.64, 2.86, shade(C["brass"], 0.4), top=shade(C["brass"], 0.6))           # carriage

# ---- blocks on the floor, left ----
r.floor_shadow(-4.3, -3.7, 0.9, 1.5, grow=0.05, op=0.3)
r.box(-4.3, -3.7, 0, 0.6, 0.9, 1.5, C["sage"], top=shade(C["sage"], 0.25))
r.box(-4.25, -3.75, 0.6, 1.2, 1.0, 1.45, C["brass"], top=shade(C["brass"], 0.25))
r.box(-3.3, -2.7, 0, 0.5, 2.1, 2.7, C["wine_lt"], top=shade(C["wine_lt"], 0.25))

# ---- rocking horse, faces the camera ----
cx = -2.0
for rx_ in (cx - 0.38, cx + 0.32):                                                      # rockers
    r.box(rx_, rx_ + 0.06, 0, 0.1, 0.6, 2.2, DARK, sw=1.5)
r.box(cx - 0.3, cx + 0.3, 0.8, 1.2, 0.95, 1.95, HORSE, top=shade(HORSE, 0.2))           # body
r.box(cx - 0.04, cx + 0.04, 0.9, 1.25, 0.72, 0.95, DARK)                                # tail
for lx in (cx - 0.27, cx + 0.21):                                                       # legs
    for lz in (1.0, 1.8):
        r.box(lx, lx + 0.06, 0.1, 0.8, lz, lz + 0.06, DARK, sw=1.2)
r.box(cx - 0.22, cx + 0.22, 1.2, 1.28, 1.05, 1.5, C["navy_lt"], top=shade(C["navy_lt"], 0.2))   # saddle
r.box(cx - 0.14, cx + 0.14, 1.1, 1.8, 1.8, 2.1, HORSE, top=shade(HORSE, 0.2))           # neck
r.box(cx - 0.17, cx - 0.12, 1.55, 1.85, 1.75, 2.05, C["wine"])                          # mane
r.box(cx - 0.13, cx + 0.13, 1.7, 2.0, 2.05, 2.4, HORSE, top=shade(HORSE, 0.2))          # head
r.box(cx - 0.1, cx + 0.1, 1.66, 1.8, 2.4, 2.5, shade(HORSE, 0.15))                      # muzzle
r.box(cx - 0.1, cx - 0.04, 2.0, 2.15, 2.1, 2.2, DARK)                                   # ears
r.box(cx + 0.04, cx + 0.1, 2.0, 2.15, 2.1, 2.2, DARK)
r.ellipse_on_wall(cx - 0.06, 1.92, 0.025, 0.025, C["ink"], z=2.41, stroke=None)        # eye

# ---- small table with a tea set, and a kid chair behind it ----
kid_chair(1.3, 0.15)
tx0, tx1, tz0, tz1 = 0.9, 2.3, 0.7, 1.4
r.floor_shadow(tx0, tx1, tz0, tz1, grow=0.1, op=0.3)
r.legs(tx0 + 0.05, tx1 - 0.05, 0.6, tz0 + 0.05, tz1 - 0.05, MINT, t=0.07)
r.box(tx0, tx1, 0.6, 0.66, tz0, tz1, MINT, top=shade(MINT, 0.25))
r.box(1.05, 1.2, 0.66, 0.74, 0.9, 1.02, C["linen"], top=C["paper"], side=C["linen_dk"])
r.box(1.6, 1.75, 0.66, 0.74, 1.0, 1.1, C["rose"], top=C["paper"], side=C["linen_dk"])
r.box(1.9, 2.1, 0.66, 0.8, 1.05, 1.2, C["brass"], top=shade(C["brass"], 0.25))

# ---- blocks on the table are sorted; dollhouse, front right ----
dx0, dx1, dz0, dz1, dh = 2.8, 4.2, 2.2, 3.2, 1.4
mid = (dx0 + dx1) / 2
r.floor_shadow(dx0, dx1, dz0, dz1, grow=0.1, op=0.3)
r.box(dx0, dx1, 0, dh, dz0, dz1, MINT, top=shade(MINT, 0.2))
r.poly([P(dx0 - 0.15, dh, dz1 + 0.1), P(dx1 + 0.15, dh, dz1 + 0.1), P(mid, dh + 0.7, dz1 + 0.1)], MINT, sw=2)  # gable
r.wall_rect(dx0 + 0.25, dx0 + 0.6, 0.85, 1.15, C["navy_lt"], z=dz1 + 0.003, sw=2)       # windows
r.wall_rect(dx1 - 0.6, dx1 - 0.25, 0.85, 1.15, C["navy_lt"], z=dz1 + 0.003, sw=2)
r.wall_rect(mid - 0.15, mid + 0.15, 0.0, 0.7, C["wood"], z=dz1 + 0.003, sw=2)            # door
r.quad3((dx0 - 0.15, dh, dz0 - 0.1), (dx0 - 0.15, dh, dz1 + 0.1), (mid, dh + 0.7, dz1 + 0.1), (mid, dh + 0.7, dz0 - 0.1),
        shade(C["wine_lt"], 0.2), sw=2)
r.quad3((dx1 + 0.15, dh, dz0 - 0.1), (dx1 + 0.15, dh, dz1 + 0.1), (mid, dh + 0.7, dz1 + 0.1), (mid, dh + 0.7, dz0 - 0.1),
        shade(C["wine_lt"], -0.1), sw=2)

# ---- glow from the window ----
glow(r, 0, 2.7, 0, rx=380, ry=260, cold=True)

finish(r, OUT)

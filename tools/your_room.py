"""Your room (the fox's bedroom). Run: python tools/your_room.py"""
import os
from roomkit import Room, P, C, F, CAM_Z, shade, finish

r = Room()
OUT = os.path.join(os.path.dirname(__file__), "..", "art", "rooms", "your_room.svg")

r.defs += [
    '<g id="fleur" stroke="#1e1b18" stroke-width="0.8" stroke-linejoin="round">'
    '<path d="M0 -9 L5 0 L0 9 L-5 0 Z" fill="%s"/>'
    '<path d="M-5 0 C-11 -6 -13 3 -8 5 M5 0 C11 -6 13 3 8 5" fill="none"/>'
    '<circle cy="-12" r="1.6" fill="%s" stroke="none"/></g>' % (C["sage_lt"], C["brass"]),
    '<radialGradient id="glow"><stop offset="0%" stop-color="#f3d9a0" stop-opacity="0.45"/>'
    '<stop offset="100%" stop-color="#f3d9a0" stop-opacity="0"/></radialGradient>',
    '<radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="55%" stop-color="#1e1b18" stop-opacity="0"/>'
    '<stop offset="100%" stop-color="#1e1b18" stop-opacity="0.65"/></radialGradient>',
]

RW, RH, RD = 5.0, 4.5, 7.0   # half width, height, depth
DADO = 1.1                   # height of the wood panelling

# ---------------- shell ----------------
r.quad3((-RW, RH, 0), (RW, RH, 0), (RW, RH, RD), (-RW, RH, RD), C["shadow"])            # ceiling
r.quad3((-RW, 0, 0), (-RW, 0, RD), (-RW, RH, RD), (-RW, RH, 0), C["sage_dk"])           # left wall
r.quad3((RW, 0, 0), (RW, 0, RD), (RW, RH, RD), (RW, RH, 0), C["sage_dk"])               # right wall
r.wall_rect(-RW, RW, 0, RH, C["sage"])                                                  # back wall

# wallpaper stripes, back wall
x = -RW + 0.1
while x < RW:
    r.wall_rect(x, x + 0.14, DADO, RH - 0.25, C["sage_lt"], stroke=None, op=0.28)
    x += 0.45
# damask motifs between the stripes (half drop)
row = 0
y = DADO + 0.35
while y < RH - 0.4:
    x = -RW + 0.32 + (0.225 if row % 2 else 0)
    while x < RW - 0.1:
        sx, sy = P(x, y, 0)
        r.raw('<use xlink:href="#fleur" x="%.1f" y="%.1f" opacity="0.8"/>' % (sx, sy))
        x += 0.45
    y += 0.38
    row += 1
# wallpaper stripes on the side walls (they run into the distance)
for side in (-RW, RW):
    z = 0.3
    while z < RD:
        r.line3((side, DADO, z), (side, RH - 0.25, z), C["sage"], sw=5, op=0.6)
        z += 0.45

# panelling (dado) on back and side walls
r.wall_rect(-RW, RW, 0, DADO, C["wood_dk"])
px = -RW + 0.15
while px < RW - 0.6:
    r.wall_rect(px, px + 0.95, 0.15, DADO - 0.18, shade(C["wood_dk"], 0.08), sw=1.5)
    r.line3((px, DADO - 0.18, 0), (px + 0.95, DADO - 0.18, 0), C["wood_lt"], sw=1.5, op=0.6)
    px += 1.1
for side in (-RW, RW):
    r.quad3((side, 0, 0), (side, 0, RD), (side, DADO, RD), (side, DADO, 0), shade(C["wood_dk"], -0.25))
    r.quad3((side, DADO, 0), (side, DADO, RD), (side, DADO + 0.06, RD), (side, DADO + 0.06, 0), C["wood"], sw=1.5)
r.wall_rect(-RW, RW, DADO, DADO + 0.06, C["wood"], sw=1.5)          # dado rail
# cornice and picture rail
r.wall_rect(-RW, RW, RH - 0.25, RH, C["linen_dk"])
r.wall_rect(-RW, RW, RH - 0.25, RH - 0.2, C["ink"], stroke=None, op=0.4)
r.wall_rect(-RW, RW, 3.75, 3.82, C["wood"], sw=1.5)
for side in (-RW, RW):
    r.quad3((side, RH - 0.25, 0), (side, RH - 0.25, RD), (side, RH, RD), (side, RH, 0), shade(C["linen_dk"], -0.3))
# corner shading
for side in (-RW, RW):
    r.quad3((side, 0, 0), (side, 0, 0.6), (side, RH, 0.6), (side, RH, 0), C["ink"], stroke=None, op=0.3)

# peeling wallpaper strip, top-left
a, b, c = P(-4.75, 4.25, 0), P(-4.35, 4.25, 0), P(-4.75, 3.35, 0)
r.raw('<polygon points="%s" fill="%s"/>' % (" ".join("%.1f,%.1f" % p for p in (a, b, P(-4.45, 3.6, 0), c)), C["shadow"]))
r.raw('<path d="M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f Z" fill="%s" stroke="#1e1b18" stroke-width="2" stroke-linejoin="round"/>'
      % (b[0], b[1], b[0] + 6, b[1] + 30, b[0] - 4, b[1] + 55, c[0], c[1], c[0] + 10, c[1] - 20, b[0] - 10, b[1] + 30, b[0] - 6, b[1] + 4, C["sage_lt"]))
# water stain
r.ellipse_on_wall(2.15, 3.05, 0.42, 0.24, C["sage_dk"], stroke=None, op=0.45)
r.ellipse_on_wall(2.15, 3.05, 0.4, 0.22, "none", stroke=C["wood_dk"], sw=1.5, op=0.6)
r.line3((2.15, 2.82, 0), (2.17, 2.35, 0), C["wood_dk"], sw=3, op=0.45)

# ---------------- floor ----------------
r.quad3((-RW, 0, 0), (RW, 0, 0), (RW, 0, RD), (-RW, 0, RD), C["wood"])
x = -RW
i = 0
while x <= RW:
    r.line3((x, 0, 0), (x, 0, RD), C["ink"], sw=1.5, op=0.55)
    z = 0.5 + (i * 0.7) % 1.6           # staggered plank joints
    while z < RD:
        r.line3((x, 0, z), (x + 0.38, 0, z), C["ink"], sw=1.2, op=0.45)
        z += 2.1
    x += 0.38
    i += 1
r.quad3((-RW, 0, 0), (RW, 0, 0), (RW, 0, 0.12), (-RW, 0, 0.12), C["ink"], stroke=None, op=0.35)   # skirting shadow

# rug
r.floor_rect(-2.0, 1.4, 1.5, 3.6, C["wine"])
r.floor_rect(-1.85, 1.25, 1.62, 3.48, "none", stroke=C["rose"], sw=2.5)
r.floor_rect(-1.65, 1.05, 1.78, 3.32, "none", stroke=C["brass"], sw=1.5, op=0.7)
cx, cz = -0.3, 2.55
r.quad3((cx, 0, cz - 0.35), (cx + 0.45, 0, cz), (cx, 0, cz + 0.35), (cx - 0.45, 0, cz), C["rose"], sw=1.5, op=0.8)
x = -1.95
while x < 1.4:                      # fringe, back edge
    r.line3((x, 0, 1.5), (x, 0, 1.38), C["linen_dk"], sw=1.5, op=0.8)
    x += 0.12

# ---------------- window (back wall, middle) ----------------
r.wall_rect(-0.95, 0.95, 1.75, 3.55, C["ink"])
r.wall_rect(-0.87, 0.87, 1.83, 3.47, C["navy"])
r.ellipse_on_wall(-0.45, 3.05, 0.22, 0.22, C["paper"], stroke=None)
r.ellipse_on_wall(-0.36, 3.11, 0.2, 0.2, C["navy"], stroke=None)
for (sx, sy) in ((0.5, 3.2), (-0.6, 2.2), (0.6, 2.4)):
    r.ellipse_on_wall(sx, sy, 0.025, 0.025, C["paper"], stroke=None)
r.line3((0, 1.83, 0), (0, 3.47, 0), C["ink"], sw=4)
r.line3((-0.87, 2.65, 0), (0.87, 2.65, 0), C["ink"], sw=4)
r.box(-1.1, 1.1, 1.67, 1.75, 0, 0.18, C["linen_dk"])              # sill
r.line3((-1.5, 3.65, 0.05), (1.5, 3.65, 0.05), C["brass"], sw=5)   # curtain rail
for (x0, x1, tie) in ((-1.45, -0.8, -1.05), (0.8, 1.45, 1.05)):
    a, b = P(x0, 3.65, 0.05), P(x1, 3.65, 0.05)
    t = P(tie, 2.3, 0.05)
    bl, br = P(x0 + 0.05, 1.55, 0.05), P(x1 - 0.05, 1.55, 0.05)
    r.raw('<path d="M%.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" stroke="#1e1b18" stroke-width="2.5" stroke-linejoin="round"/>'
          % (a[0], a[1], b[0], b[1], t[0] + (8 if x0 < 0 else -8), t[1], br[0], br[1], bl[0], bl[1], t[0] - (8 if x0 < 0 else -8), t[1], a[0], a[1], C["wine"]))
    r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="2" opacity="0.7"/>'
          % ((a[0] + b[0]) / 2, a[1] + 4, t[0], t[1], (bl[0] + br[0]) / 2, bl[1] - 4, C["wine_lt"]))
    r.ellipse_on_wall(tie, 2.3, 0.07, 0.05, C["brass"], z=0.06)

# ---------------- wall things ----------------
# photo hung from the picture rail
nail = P(-3.5, 3.78, 0)
r.ellipse_on_wall(-3.5, 3.78, 0.03, 0.03, C["brass"])
fx0, fx1, fy0, fy1 = -4.25, -2.75, 2.05, 3.1
r.line3((-3.5, 3.78, 0), (-4.1, 3.1, 0), C["ink"], sw=1.5)
r.line3((-3.5, 3.78, 0), (-2.9, 3.1, 0), C["ink"], sw=1.5)
r.wall_rect(fx0 - 0.08, fx1 - 0.08, fy0 - 0.1, fy1 - 0.1, C["ink"], stroke=None, op=0.35)   # shadow (lamp is to the right)
r.wall_rect(fx0, fx1, fy0, fy1, C["brass"], sw=3)
r.wall_rect(fx0 + 0.12, fx1 - 0.12, fy0 + 0.12, fy1 - 0.12, C["paper"], sw=2)
r.wall_rect(fx0 + 0.2, fx1 - 0.2, fy0 + 0.2, fy1 - 0.2, C["grey_lt"], stroke=None)
r.ellipse_on_wall(-3.85, 2.72, 0.12, 0.12, C["shadow"], stroke=None)                       # him
r.wall_rect(-4.02, -3.68, 2.25, 2.6, C["shadow"], stroke=None)
r.ellipse_on_wall(-3.2, 2.38, 0.3, 0.13, C["paper"], sw=1.5)                                # her: swan
r.line3((-3.05, 2.45, 0), (-3.12, 2.8, 0), C["paper"], sw=7)
r.ellipse_on_wall(-3.1, 2.82, 0.06, 0.06, C["paper"], sw=1.5)
r.spot("Photo on the wall", (fx0, fy0, 0), (fx1, fy1, 0))

# hook with hat
r.ellipse_on_wall(-1.85, 2.75, 0.03, 0.03, C["brass"])
hk = P(-1.85, 2.75, 0)
r.raw('<path d="M%.1f %.1f q8 6 2 16 q-6 5 -11 0" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % (hk[0], hk[1], C["brass"]))
r.raw('<g transform="translate(%.1f %.1f) rotate(-8)">'
      '<ellipse cx="0" cy="34" rx="24" ry="6" fill="%s" stroke="#1e1b18" stroke-width="2"/>'
      '<path d="M-15 32 L-12 8 Q0 0 12 8 L15 32 Z" fill="%s" stroke="#1e1b18" stroke-width="2" stroke-linejoin="round"/>'
      '<rect x="-14" y="23" width="28" height="5" fill="%s"/></g>' % (hk[0] - 2, hk[1] + 4, C["shadow"], C["grey"], C["wine"]))

# clock
r.ellipse_on_wall(3.45, 3.05, 0.4, 0.4, C["ink"], stroke=None, op=0.3, z=0)
r.ellipse_on_wall(3.4, 3.1, 0.4, 0.4, C["brass"], sw=3)
r.ellipse_on_wall(3.4, 3.1, 0.32, 0.32, C["paper"], sw=2)
cx, cy = P(3.4, 3.1, 0)
r.raw('<path d="M%.1f %.1f v-20 M%.1f %.1f l14 9" stroke="#1e1b18" stroke-width="3" stroke-linecap="round"/>' % (cx, cy, cx, cy))
r.ellipse_on_wall(3.4, 3.1, 0.03, 0.03, C["ink"])

# ---------------- furniture (back to front) ----------------
# side table under the photo
tx0, tx1, tz0, tz1, th = -4.35, -2.75, 0.08, 0.8, 0.72
r.floor_shadow(tx0, tx1, tz0, tz1)
r.legs(tx0 + 0.05, tx1 - 0.05, th, tz0 + 0.05, tz1 - 0.05, C["wood"])
r.box(tx0 + 0.1, tx1 - 0.1, 0.18, 0.22, tz0 + 0.1, tz1 - 0.1, C["wood"], sw=1.5)          # lower shelf
r.box(tx0, tx1, th, th + 0.06, tz0, tz1, C["wood_lt"])
r.box(-4.15, -3.95, th + 0.06, th + 0.3, 0.35, 0.5, C["linen"], top=C["paper"], side=C["grey_lt"])  # glass of water
r.box(-3.6, -3.05, th + 0.06, th + 0.13, 0.25, 0.6, C["navy_lt"], top=C["paper"])                    # book

# writing desk with the locked drawer
dx0, dx1, dz0, dz1 = -1.25, 1.25, 0.08, 1.15
r.floor_shadow(dx0, dx1, dz0, dz1)
# two drawer pedestals standing on the floor, the locked drawer between them
for px0, px1 in ((dx0 + 0.04, dx0 + 0.62), (dx1 - 0.62, dx1 - 0.04)):
    r.box(px0, px1, 0, 0.78, dz0 + 0.04, dz1 - 0.04, C["wood"])
    for (y0, y1) in ((0.1, 0.3), (0.34, 0.52)):
        r.wall_rect(px0 + 0.06, px1 - 0.06, y0, y1, shade(C["wood"], 0.1), z=dz1 - 0.03, sw=1.5)
        r.ellipse_on_wall((px0 + px1) / 2, (y0 + y1) / 2, 0.03, 0.03, C["brass_lt"], z=dz1 - 0.02, sw=1)
r.box(dx0 + 0.62, dx1 - 0.62, 0.52, 0.78, dz0 + 0.04, dz1 - 0.04, C["wood"])
r.wall_rect(-0.55, 0.55, 0.56, 0.74, C["wood_dk"], z=dz1 - 0.03, sw=2)                   # drawer front
r.wall_rect(-0.07, 0.07, 0.6, 0.7, C["brass"], z=dz1 - 0.02, sw=1.5)                     # lock plate
r.wall_rect(-0.015, 0.015, 0.62, 0.67, C["ink"], z=dz1 - 0.01, stroke=None)              # keyhole
for kx in (-0.35, 0.35):
    r.ellipse_on_wall(kx, 0.65, 0.04, 0.04, C["brass_lt"], z=dz1 - 0.02, sw=1.5)
r.box(dx0, dx1, 0.78, 0.84, dz0, dz1 + 0.04, C["wood_lt"])                                # desk top
r.quad3((0.25, 0.841, 0.4), (0.85, 0.841, 0.35), (0.9, 0.841, 0.85), (0.3, 0.841, 0.9), C["paper"], sw=1.5)   # letter
r.line3((0.38, 0.842, 0.55), (0.75, 0.842, 0.52), C["grey"], sw=1.2)
r.line3((0.4, 0.842, 0.68), (0.78, 0.842, 0.65), C["grey"], sw=1.2)
# lamp
lb = P(-0.75, 0.84, 0.5)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="20" ry="6" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (lb[0], lb[1], C["brass"]))
r.raw('<rect x="%.1f" y="%.1f" width="6" height="58" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (lb[0] - 3, lb[1] - 58, C["brass"]))
r.raw('<path d="M%.1f %.1f h56 l-11 -44 h-34 Z" fill="%s" stroke="#1e1b18" stroke-width="3" stroke-linejoin="round"/>' % (lb[0] - 28, lb[1] - 56, C["linen"]))
r.spot("Locked drawer", (-0.7, 0.52, dz1), (0.7, 0.84, dz0))

# bed: headboard on the wall, foot towards you
bx0, bx1, bz0, bz1 = 2.15, 4.65, 0.0, 2.75
r.floor_shadow(bx0, bx1, 0.1, bz1, grow=0.2)
r.box(bx0, bx1, 0, 1.35, 0, 0.12, C["wood_dk"])                                           # headboard
r.wall_rect(bx0 + 0.2, bx1 - 0.2, 0.75, 1.2, shade(C["wood_dk"], 0.1), z=0.121, sw=1.5)
r.box(bx0 + 0.05, bx0 + 0.15, 0, 0.2, bz1 - 0.2, bz1 - 0.1, C["wood_dk"], sw=1.5)         # front-left leg
r.box(bx0, bx1, 0.2, 0.4, 0.12, bz1 - 0.1, C["wood"])                                      # frame
r.box(bx0 + 0.03, bx1 - 0.03, 0.4, 0.62, 0.12, bz1 - 0.12, C["linen"], top=C["paper"], side=C["linen_dk"])   # mattress
r.box(bx0 + 0.3, bx1 - 0.3, 0.62, 0.74, 0.25, 0.7, C["paper"], top="#f2ebdd", side=C["linen_dk"])      # pillow
r.box(bx0 - 0.03, bx1 + 0.03, 0.6, 0.66, 1.0, bz1 - 0.1, C["wine"])                       # blanket
r.box(bx0 - 0.03, bx1 + 0.03, 0.62, 0.68, 0.92, 1.18, C["linen"], top=C["paper"], side=C["linen_dk"])     # sheet folded back
r.quad3((bx0 - 0.03, 0.6, 1.3), (bx0 - 0.03, 0.6, bz1 - 0.1), (bx0 - 0.03, 0.32, bz1 - 0.1), (bx0 - 0.03, 0.32, 1.3), C["wine"], sw=2)   # blanket hangs down the side
r.line3((bx0 + 0.6, 0.661, 1.6), (bx1 - 0.4, 0.661, 2.1), C["wine_lt"], sw=2, op=0.8)    # crease
r.box(bx0, bx1, 0, 0.55, bz1 - 0.1, bz1, C["wood_dk"])                                     # footboard
r.wall_rect(bx0 + 0.18, bx1 - 0.18, 0.18, 0.45, shade(C["wood_dk"], 0.1), z=bz1 + 0.001, sw=1.5)
r.box(bx0 - 0.05, bx0 + 0.08, 0, 0.68, bz1 - 0.12, bz1 + 0.01, C["wood"], sw=1.5)        # posts
r.box(bx1 - 0.08, bx1 + 0.05, 0, 0.68, bz1 - 0.12, bz1 + 0.01, C["wood"], sw=1.5)
r.spot("Bed", (bx0, 0, bz1), (bx1, 0, bz1), (bx0, 1.35, 0), (bx1, 1.35, 0))

# slippers
for (sx, sz, rot) in ((1.62, 2.95, 0), (1.86, 2.9, 0.08)):
    r.floor_shadow(sx, sx + 0.18, sz, sz + 0.32, grow=0.03, op=0.3)
    r.box(sx, sx + 0.18, 0, 0.05, sz, sz + 0.32, C["navy_lt"], sw=1.5)
    r.box(sx, sx + 0.18, 0.05, 0.09, sz + 0.18, sz + 0.32, C["navy"], sw=1.5)

# ---------------- your own touch ----------------
# TODO(human): add one personal object to the fox's room with r.box(...) (and r.floor_shadow(...) if it stands on the floor).
# Free spots: floor left of the rug (X -4.5..-2.5, Z 1.2..3.0) or the side table top (Y 0.78).

# ---------------- light ----------------
lg = P(-0.75, 1.4, 0.5)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="300" ry="230" fill="url(#glow)"/>' % lg)

finish(r, OUT)

"""One guest room, recoloured per room: python tools/guest_room.py <room_id>
Bed on the right, wardrobe on the left, free floor in the middle-left for the guest."""
import os, sys, math
from roomkit import *

SCHEMES = {
    # wall, paper, floor kind, bedspread, accent
    "room_9":  (C["wood"],    "panels", "planks", C["brass"],   C["sage"]),     # Old Owl: wood panels, books
    "room_12": (C["sage_lt"], "stripes", "carpet", C["wine_lt"], C["rose"]),    # Mrs Heron
    "room_14": (C["rose"],    "damask", "planks", C["navy_lt"], C["linen"]),    # Miss Mori
    "room_16": (C["grey"],    "damask",  "planks", C["sage"],    C["wine"]),     # Professor Pappas
}
rid = sys.argv[1]
wall, paper, fkind, spread, accent = SCHEMES[rid]
r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", rid + ".svg")
shell(r, wall=wall, wall_lt=shade(wall, 0.3), wall_dk=shade(wall, -0.35), floor=C["wood"],
      paper=paper, floor_kind=fkind, dado_color=C["wood_dk"])

# picture over the bed and a window on the back wall (left)
r.wall_rect(0.9, 2.3, 2.3, 3.2, C["brass"], sw=2.5)
r.wall_rect(1.0, 2.2, 2.4, 3.1, accent, sw=1.5)
r.poly([P(1.05, 2.45, 0.002), P(1.5, 2.95, 0.002), P(1.8, 2.65, 0.002), P(2.15, 2.9, 0.002), P(2.15, 2.45, 0.002)],
       shade(accent, -0.3), sw=1.2)
r.wall_rect(-1.6, -0.2, 1.4, 3.5, C["wood"], sw=2.5)
r.wall_rect(-1.48, -0.32, 1.52, 3.38, C["navy"], sw=1.5)
r.line3((-0.9, 1.52, 0.002), (-0.9, 3.38, 0.002), C["wood"], sw=3)
r.ellipse_on_wall(-1.2, 3.0, 0.12, 0.12, C["linen"], sw=1, z=0.003)
for x0, x1 in ((-1.95, -1.5), (-0.3, 0.15)):
    r.wall_rect(x0, x1, 0.6, 3.7, accent, sw=2, z=0.05)

# wardrobe (left, against the back wall)
r.floor_shadow(-4.3, -2.5, 0.05, 0.8)
r.box(-4.3, -2.5, 0, 2.9, 0.05, 0.8, C["wood_dk"])
for x0, x1 in ((-4.2, -3.43), (-3.37, -2.6)):
    r.wall_rect(x0, x1, 0.25, 2.7, C["wood"], z=0.802, sw=1.5)
    r.wall_rect(x0 + 0.1, x1 - 0.1, 1.5, 2.55, shade(C["wood"], 0.1), z=0.804, sw=1)
r.ellipse_on_wall(-3.48, 1.4, 0.04, 0.04, C["brass_lt"], z=0.806)
r.ellipse_on_wall(-3.32, 1.4, 0.04, 0.04, C["brass_lt"], z=0.806)
r.box(-4.1, -3.5, 2.9, 3.25, 0.2, 0.7, C["linen_dk"], top=C["linen"])          # a suitcase on top

# rug in the middle
n = 32
r.poly([P(-0.9 + 1.6 * math.cos(2 * math.pi * i / n), 0, 1.9 + 0.9 * math.sin(2 * math.pi * i / n)) for i in range(n)], shade(accent, -0.25))
r.poly([P(-0.9 + 1.4 * math.cos(2 * math.pi * i / n), 0.001, 1.9 + 0.75 * math.sin(2 * math.pi * i / n)) for i in range(n)], "none", stroke=C["brass"], sw=2)

# bed (right)
bx0, bx1, bz1 = 0.6, 3.2, 2.6
r.floor_shadow(bx0, bx1, 0.1, bz1, grow=0.2)
r.box(bx0, bx1, 0, 1.6, 0, 0.14, C["wood"])
r.wall_rect(bx0 + 0.2, bx1 - 0.2, 0.9, 1.45, shade(C["wood"], 0.12), z=0.141, sw=1.5)
r.legs(bx0 + 0.04, bx1 - 0.04, 0.2, 0.18, bz1 - 0.04, C["wood_dk"], t=0.08)
r.box(bx0, bx1, 0.2, 0.42, 0.14, bz1 - 0.1, C["wood"])
r.box(bx0 + 0.04, bx1 - 0.04, 0.42, 0.62, 0.16, bz1 - 0.12, C["linen"], top=C["paper"], side=C["linen_dk"])
r.box(bx0 - 0.02, bx1 + 0.02, 0.44, 0.66, 0.85, bz1 + 0.02, spread, top=shade(spread, 0.25))
for k in range(1, 6):
    zz = 0.85 + k * (bz1 - 0.85) / 6
    r.line3((bx0, 0.661, zz), (bx1, 0.661, zz), shade(spread, -0.2), sw=1.2)
r.box(bx0 + 0.15, bx0 + 1.2, 0.62, 0.78, 0.22, 0.8, C["paper"], top=C["linen"], side=C["linen_dk"])
r.box(bx0 + 1.4, bx0 + 2.45, 0.62, 0.78, 0.22, 0.8, C["paper"], top=C["linen"], side=C["linen_dk"])

# nightstand with lamp (far right)
r.floor_shadow(3.4, 4.2, 0.1, 0.8)
r.legs(3.42, 4.18, 0.5, 0.12, 0.78, C["wood_dk"], t=0.06)
r.box(3.4, 4.2, 0.5, 0.95, 0.1, 0.8, C["wood"])
r.wall_rect(3.5, 4.1, 0.6, 0.85, shade(C["wood"], 0.1), z=0.802, sw=1.2)
r.box(3.72, 3.88, 0.95, 1.35, 0.35, 0.5, C["brass"])
r.poly([P(3.55, 1.35, 0.42), P(4.05, 1.35, 0.42), P(3.95, 1.7, 0.42), P(3.65, 1.7, 0.42)], C["linen"])
glow(r, 3.8, 1.5, 0.4, rx=230, ry=170)

# armchair (front left) and a hat stand
r.floor_shadow(-3.9, -2.7, 2.0, 3.0)
r.legs(-3.85, -2.75, 0.2, 2.05, 2.95, C["wood_dk"], t=0.07)
r.box(-3.9, -2.7, 0.2, 0.55, 2.0, 3.0, accent if accent != C["linen"] else C["wine"])
r.box(-3.9, -2.7, 0.55, 1.4, 2.0, 2.2, shade(accent if accent != C["linen"] else C["wine"], -0.1))
r.front()   # the arms go over whoever sits in the chair
r.box(-3.9, -3.7, 0.55, 0.85, 2.2, 3.0, shade(accent if accent != C["linen"] else C["wine"], 0.05))
r.box(-2.9, -2.7, 0.55, 0.85, 2.2, 3.0, shade(accent if accent != C["linen"] else C["wine"], 0.05))
r.back()
finish(r, OUT)

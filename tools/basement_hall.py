"""Basement hall: a bare brick corridor under the hotel. Run: python tools/basement_hall.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "basement_hall.svg")
CW = 3.0   # narrow hall

shell(r, wall=C["wine"], wall_lt=C["wine_lt"], wall_dk=shade(C["wine"], -0.35), floor=C["grey"],
      paper="brick", floor_kind="stone", dado=0, width=CW)

# damp stain on the floor
r.poly([P(-0.9 + 0.7 * math.cos(t * 0.1), 0.002, 4.2 + 0.4 * math.sin(t * 0.1)) for t in range(63)],
       C["navy"], stroke=None, op=0.35)

# old dark pipes along the ceiling
for px in (-1.1, 1.1):
    r.line3((px, 4.22, 0.02), (px, 4.22, RD), C["grey"], sw=9)
    r.line3((px, 4.22, 0.02), (px, 4.22, RD), C["grey_lt"], sw=2.5, op=0.5)
    for z in (1.2, 3.4, 5.6):                                   # brackets
        r.line3((px, 4.22, z), (px, 4.45, z), C["grey"], sw=4)
# pipe drops down the left side wall
r.line3((-CW + 0.12, 3.6, 0.02), (-CW + 0.12, 3.6, RD), C["grey"], sw=7)
r.line3((-CW + 0.12, 3.6, 0.02), (-CW + 0.12, 3.6, RD), C["grey_lt"], sw=2, op=0.4)

# doors: back wall (pool room, lift, laundry), side walls (boiler room, wine cellar)
back_door(r, "pool_room", -1.45, -0.6, h=2.3, color=C["sage_dk"])
back_door(r, "laundry", 0.6, 1.45, h=2.3, color=C["sage_dk"])
back_door(r, "lift", -0.5, 0.5, h=2.5, color=C["grey_lt"], plate=True)
r.line3((0, 0.05, 0.003), (0, 2.45, 0.003), C["ink"], sw=2.5)    # lift doors split
r.ellipse_on_wall(0, 2.85, 0.2, 0.12, C["brass_lt"])            # lift call button
side_door(r, "boiler_room", -1, 0.9, 2.9, h=2.3, color=C["grey"], width=CW)
side_door(r, "wine_cellar", 1, 0.9, 2.9, h=2.3, color=C["wood_dk"], width=CW)

# a single bulb on a cord, mid hall
bx, by, bz = 0.0, 3.25, 3.4
r.line3((bx, 4.22, bz), (bx, by + 0.1, bz), C["ink"], sw=1.5)
sx, sy = P(bx, by, bz)
r.raw('<circle cx="%.1f" cy="%.1f" r="13" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (sx, sy, C["linen"]))
r.raw('<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (sx, sy + 2, C["brass_lt"]))
glow(r, bx, by, bz, rx=330, ry=260)

finish(r, OUT)

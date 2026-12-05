"""1st floor guest wing: rooms 9, 12, 14, 16. Run: python tools/guest_wing.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "guest_wing.svg")
CW = 3.0
shell(r, wall=C["navy_lt"], wall_lt=shade(C["navy_lt"], 0.3), wall_dk=shade(C["navy_lt"], -0.35),
      floor=C["wood_dk"], paper="stripes", dado_color=C["wood"], width=CW)
rug(r, -1.0, 1.0, 0.3, 7.0, color=C["sage_dk"], border=C["brass"])

# back wall: a tall window with heavy curtains, night outside
r.wall_rect(-1.1, 1.1, 1.2, 3.6, C["wood"], sw=2.5)
r.wall_rect(-0.95, 0.95, 1.35, 3.45, C["navy"], sw=1.5)
r.line3((0, 1.35, 0.002), (0, 3.45, 0.002), C["wood"], sw=4)
r.line3((-0.95, 2.4, 0.002), (0.95, 2.4, 0.002), C["wood"], sw=4)
for (x, y) in ((-0.55, 3.0), (0.4, 3.2), (0.7, 2.7), (-0.3, 1.9)):           # a few stars
    r.ellipse_on_wall(x, y, 0.025, 0.025, C["paper"], sw=0, z=0.003)
r.ellipse_on_wall(-0.5, 2.85, 0.16, 0.16, C["linen"], sw=1.2, z=0.003)        # moon
for sx in (-1, 1):
    x0, x1 = (-1.45, -0.75) if sx < 0 else (0.75, 1.45)
    r.wall_rect(x0, x1, 0.5, 3.8, C["wine"], sw=2, z=0.06)
    for k in range(4):
        xx = x0 + 0.12 + k * (x1 - x0 - 0.24) / 3
        r.line3((xx, 0.55, 0.062), (xx, 3.75, 0.062), shade(C["wine"], -0.3), sw=1.5)
r.box(-1.55, 1.55, 3.8, 3.9, 0, 0.12, C["brass"])                              # curtain rod
# console table under the window with a vase
r.floor_shadow(-0.6, 0.6, 0.1, 0.5)
r.legs(-0.6, 0.6, 0.85, 0.1, 0.5, C["wood_dk"], t=0.06)
r.box(-0.65, 0.65, 0.85, 0.92, 0.08, 0.52, C["wood_lt"])
r.box(-0.12, 0.12, 0.92, 1.3, 0.2, 0.4, C["sage"], top=C["sage_lt"])
for dx in (-0.12, 0.0, 0.12):
    r.line3((dx * 0.5, 1.3, 0.3), (dx * 2.5, 1.65, 0.3), C["sage_dk"], sw=2)
    r.ellipse_on_wall(dx * 2.5, 1.68, 0.05, 0.05, C["rose"], sw=1, z=0.3)

side_door(r, "room_9", -1, 0.6, 1.4, width=CW)
side_door(r, "room_12", 1, 0.6, 1.4, width=CW)
side_door(r, "room_14", -1, 2.2, 3.2, width=CW, color=C["wine"])
side_door(r, "room_16", 1, 2.2, 3.2, width=CW, color=C["wine"])
wall_lamp(r, -1.9, 3.2)
wall_lamp(r, 1.9, 3.2)
finish(r, OUT)

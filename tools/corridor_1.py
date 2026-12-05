"""1st floor corridor. Same layout as corridor_2, sage wallpaper. Run: python tools/corridor_1.py"""
import math
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "corridor_1.svg")
CW = 3.0  # narrow: a corridor

shell(r, wall=C["sage"], wall_lt=C["sage_lt"], wall_dk=shade(C["sage"], -0.3), floor=C["wood"], width=CW)
# long runner carpet
rug(r, -1.0, 1.0, 0.3, 7.0, color=C["wine"], border=C["brass"])

# back wall: stairs up (arch), the lift, stairs down (arch)
stairs(r, "corridor_2", -2.6, -1.4, up=True)
back_door(r, "lift", -0.7, 0.7, h=2.5, color=C["brass"])
r.line3((0, 0.05, 0.003), (0, 2.45, 0.003), C["ink"], sw=2.5)           # lift doors split
r.ellipse_on_wall(0, 2.85, 0.25, 0.12, C["brass_lt"])                    # floor dial
stairs(r, "grand_staircase", 1.4, 2.6, up=False)

# side doors, near to far
side_door(r, "games_room", -1, 0.6, 1.4, width=CW)
side_door(r, "barber_shop", 1, 0.6, 1.4, width=CW)
side_door(r, "chapel", -1, 2.2, 3.2, width=CW, color=C["navy"])
side_door(r, "writing_room", 1, 2.2, 3.2, width=CW)
side_door(r, "kids_playroom", -1, 3.8, 4.6, width=CW, color=C["wood"])

wall_lamp(r, -1.9, 3.2)
wall_lamp(r, 1.9, 3.2)

# a small glint on the runner carpet
gx, gz = 0.1, 2.6
r.poly([P(gx + 0.12 * math.cos(2 * math.pi * i / 20), 0.01, gz + 0.2 * math.sin(2 * math.pi * i / 20)) for i in range(20)],
       C["brass_lt"], stroke=C["ink"], sw=1.0)
r.line3((gx - 0.05, 0.012, gz - 0.08), (gx + 0.03, 0.012, gz - 0.02), C["paper"], sw=1.5)
r.spot("Something on the carpet", (gx - 0.15, 0, gz - 0.25), (gx + 0.15, 0.02, gz + 0.25))
finish(r, OUT)

"""2nd floor corridor. Reference example for roomkit rooms (doors on walls)."""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "corridor_2.svg")
CW = 3.0  # narrow: a corridor

shell(r, wall=C["wine"], wall_lt=C["rose"], wall_dk=shade(C["wine"], -0.3), floor=C["wood"], width=CW)
# long runner carpet
rug(r, -1.0, 1.0, 0.3, 7.0, color=C["navy"], border=C["brass"])

# back wall: stairs up (arch), the lift, stairs down (arch)
stairs(r, "top_landing", -2.6, -1.4, up=True)
back_door(r, "lift", -0.7, 0.7, h=2.5, color=C["brass"])
r.line3((0, 0.05, 0.003), (0, 2.45, 0.003), C["ink"], sw=2.5)           # lift doors split
r.ellipse_on_wall(0, 2.85, 0.25, 0.12, C["brass_lt"])                    # floor dial
stairs(r, "corridor_1", 1.4, 2.6, up=False)

# side doors, near to far
side_door(r, "your_room", -1, 2.2, 3.2, width=CW)
side_door(r, "room_21", -1, 0.6, 1.4, width=CW)
side_door(r, "room_23", 1, 2.2, 3.2, width=CW)
side_door(r, "linen_closet", 1, 0.6, 1.4, width=CW, color=C["grey"])

# a sun terrace glass door at the very front right, partly off screen
side_door(r, "sun_terrace", 1, 3.8, 4.6, width=CW, color=C["sage_lt"])

wall_lamp(r, -1.9, 3.2)
wall_lamp(r, 1.9, 3.2)
# the code lock on room 23 (night 2 puzzle)
kx, ky = P(CW, 1.3, 2.35)
r.raw('<rect x="%.1f" y="%.1f" width="16" height="26" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (kx - 22, ky - 13, C["brass"]))
r.spot("Code lock on Room 23", (CW, 1.0, 2.0), (CW, 1.6, 3.2))
finish(r, OUT)

"""Grand hotel lobby. Run from the project root: python tools/lobby.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "lobby.svg")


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
              % (tx, ty, mx, my, ex, ey, C["sage_dk"], 0.16 * k * s))
    r.box(x - 0.25 * s, x + 0.25 * s, 0, 0.5 * s, z - 0.25 * s, z + 0.25 * s, C["grey"], sw=1.5)


shell(r, wall=C["wine"], wall_lt=C["rose"], wall_dk=shade(C["wine"], -0.3),
      floor=C["grey"], floor_lt=C["linen_dk"], paper="damask", floor_kind="tiles",
      dado_color=C["wood_dk"])

# ---------------- back wall ----------------
# lift (far left, brass doors)
lift_door(r, "lift", -4.4, -3.1, h=2.4, needle=0.33)
r.wall_rect(-3.25, -3.15, 2.62, 2.73, C["brass_lt"], z=0.005, stroke=None)

# dining room (swing doors, left of centre)
back_door(r, "dining_room", -2.7, -1.3, h=2.3, color=C["wood_dk"])

# key board on the back wall, behind the desk
kb_x0, kb_x1, kb_y0, kb_y1 = -0.9, 0.9, 1.3, 3.1
r.wall_rect(kb_x0 - 0.08, kb_x1 + 0.08, kb_y0 - 0.08, kb_y1 + 0.08, C["wood_dk"], sw=2.5)
r.wall_rect(kb_x0, kb_x1, kb_y0, kb_y1, shade(C["wood"], -0.1), sw=1.5)
r.line3((kb_x0 + 0.15, kb_y1 - 0.12, 0), (kb_x1 - 0.15, kb_y1 - 0.12, 0), C["brass"], sw=2)
for row, y in enumerate((2.65, 2.25, 1.85, 1.45)):
    for col in range(5):
        x = -0.66 + col * 0.33
        r.ellipse_on_wall(x, y + 0.12, 0.035, 0.035, C["brass_lt"], z=0.002, sw=1.2)
        if (row + col) % 3 != 2:   # some hooks are empty
            r.line3((x, y, 0.003), (x, y - 0.28, 0.003), C["brass"], sw=3)
            r.ellipse_on_wall(x, y - 0.33, 0.045, 0.045, C["brass"], z=0.004, sw=1.2)
            r.wall_rect(x - 0.02, x + 0.02, y - 0.5, y - 0.36, C["brass_lt"], z=0.003, stroke=None)
r.spot("Key board", (kb_x0 - 0.08, kb_y0 - 0.08, 0), (kb_x1 + 0.08, kb_y1 + 0.08, 0))

# lounge (right of centre)
back_door(r, "lounge", 1.3, 2.7, h=2.3, color=C["sage_dk"])

# grandfather clock, far right, standing on the floor
cl_x0, cl_x1, cl_z0, cl_z1 = 3.2, 4.1, 0.25, 0.85
r.floor_shadow(cl_x0, cl_x1, cl_z0, cl_z1)
r.box(cl_x0, cl_x1, 0, 2.9, cl_z0, cl_z1, C["wood"], sw=2)
r.wall_rect(cl_x0 + 0.1, cl_x1 - 0.1, 0.25, 2.0, shade(C["wood"], -0.2), z=cl_z0 - 0.001, sw=1.5)
r.ellipse_on_wall(3.65, 2.35, 0.26, 0.26, C["paper"], z=cl_z0 - 0.002, sw=2.5)
cx, cy = P(3.65, 2.35, cl_z0 - 0.002)
r.raw('<path d="M%.1f %.1f v-14 M%.1f %.1f l9 6" stroke="%s" stroke-width="2.5" stroke-linecap="round"/>' % (cx, cy, cx, cy, C["ink"]))
r.spot("Grandfather clock", (cl_x0, 0, cl_z0), (cl_x1, 2.9, cl_z1))

# ---------------- wall things ----------------
wall_lamp(r, 3.3, 3.2)
wall_lamp(r, -1.85, 3.25)

# ---------------- side walls: left ----------------
side_door(r, "library", -1, 0.35, 1.35, h=2.3, color=C["wood_dk"])
side_door(r, "grand_staircase", -1, 1.75, 2.75, h=2.3, color=C["wood"])
# ---------------- side walls: right ----------------
side_door(r, "music_room", 1, 0.35, 1.35, h=2.3, color=C["navy"])
side_door(r, "conservatory", 1, 1.75, 2.75, h=2.3, color=C["sage"])

# ---------------- reception desk (centre, in front of the key board) ----------------
dk_x0, dk_x1, dk_z0, dk_z1, dk_h = -1.5, 1.5, 1.9, 2.7, 1.1
r.floor_shadow(dk_x0, dk_x1, dk_z0, dk_z1)
r.box(dk_x0, dk_x1, 0, dk_h, dk_z0, dk_z1, C["wood_dk"], sw=2.5)
r.wall_rect(dk_x0 + 0.1, dk_x1 - 0.1, 0.25, 0.9, shade(C["wood_dk"], 0.08), z=dk_z1 + 0.002, sw=1.5)
r.box(dk_x0 - 0.06, dk_x1 + 0.06, dk_h, dk_h + 0.07, dk_z0 - 0.06, dk_z1 + 0.06, C["linen"], top=C["paper"], side=C["linen_dk"])
r.box(dk_x0 + 0.2, dk_x1 - 0.2, dk_h + 0.07, dk_h + 0.1, dk_z1 + 0.05, dk_z1 + 0.09, C["brass"], sw=1.2)
# a pile of papers and the bell
r.box(-0.9, -0.4, dk_h + 0.07, dk_h + 0.1, 2.2, 2.45, C["paper"], sw=1.2)
bx, by = P(0.8, dk_h + 0.07, 2.25)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="18" ry="6" fill="%s" stroke="%s" stroke-width="2"/>' % (bx, by, C["brass"], C["ink"]))
r.raw('<path d="M%.1f %.1f q0 -18 -10 -22 q10 -4 10 -4 q10 0 10 4 q-10 4 -10 22 Z" fill="%s" stroke="%s" stroke-width="2"/>' % (bx - 10, by - 4, C["brass_lt"], C["ink"]))
# the night switchboard: a small upright board with jacks, on the left end of the desk
sw_y0 = dk_h + 0.07
r.box(-1.42, -0.98, sw_y0, sw_y0 + 0.55, 1.98, 2.2, C["wood"], sw=1.8)
r.wall_rect(-1.37, -1.03, sw_y0 + 0.1, sw_y0 + 0.5, C["ink"], z=2.202, sw=1.2)
for jx in (-1.3, -1.2, -1.1):
    for jy in (sw_y0 + 0.4, sw_y0 + 0.25):
        r.ellipse_on_wall(jx, jy, 0.025, 0.025, C["brass_lt"], z=2.204, sw=0.8)
r.line3((-1.3, sw_y0 + 0.25, 2.205), (-1.15, sw_y0 + 0.02, 2.35), C["wine"], sw=2)       # a cord hanging out
r.line3((-1.1, sw_y0 + 0.4, 2.205), (-0.95, sw_y0 + 0.02, 2.3), C["navy_lt"], sw=2)
r.spot("Switchboard", (-1.45, sw_y0, 1.98), (-0.95, sw_y0 + 0.58, 2.35))
r.spot("Note at reception", (dk_x0, 0, dk_z0), (dk_x1, dk_h + 0.1, dk_z1))
r.spot("Mr Badger", (dk_x0, 0, dk_z0), (dk_x1, dk_h + 0.1, dk_z1))

# ---------------- pile of luggage (floor, left) ----------------
lug = [
    # x0, x1, y1, z0, z1, colour
    (-3.9, -2.9, 0.42, 1.65, 2.25, C["wood_lt"]),
    (-3.7, -2.7, 0.55, 2.3, 2.95, C["grey"]),
    (-2.95, -2.2, 0.36, 2.0, 2.6, C["wine_lt"]),
]
for (x0, x1, y1, z0, z1, col) in lug:
    r.floor_shadow(x0, x1, z0, z1, grow=0.08)
for (x0, x1, y1, z0, z1, col) in lug:
    r.box(x0, x1, 0, y1, z0, z1, col, sw=2)
    r.wall_rect(x0 + 0.1, x0 + 0.22, 0.12, 0.28, C["paper"], z=z1 + 0.002, sw=1)   # tag
    r.line3((x0 + 0.16, 0.28, z1 + 0.003), (x0 + 0.16, y1 * 0.95, z1 + 0.003), C["brass"], sw=1.5)
    r.line3((x0 + 0.1, y1 * 0.5, z1 + 0.004), (x1 - 0.1, y1 * 0.5, z1 + 0.004), C["ink"], sw=1, op=0.35)
r.spot("Pile of luggage", (-3.9, 0, 1.65), (-2.2, 0.6, 2.95))

# ---------------- plants, rug ----------------
palm(3.6, 2.6, 1.0)
rug(r, -0.9, 0.9, 3.0, 3.6, color=C["wine_lt"], border=C["brass"])

# ---------------- chandelier ----------------
r.line3((0, RH, 2.5), (0, 3.75, 2.5), C["brass"], sw=2.5)
r.ellipse_on_wall(0, 3.7, 0.8, 0.22, C["brass"], z=2.5)
r.ellipse_on_wall(0, 3.72, 0.6, 0.15, C["linen_dk"], z=2.5, stroke=None)
for i in range(6):
    x = -0.6 + i * 0.24
    r.ellipse_on_wall(x, 3.7, 0.04, 0.12, C["linen"], z=2.5, sw=1)
    r.ellipse_on_wall(x, 3.84, 0.025, 0.04, "#f3d9a0", z=2.5, stroke=None)
glow(r, 0, 3.4, 2.5, rx=520, ry=380)

finish(r, OUT)

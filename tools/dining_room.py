"""Dining room. Run from the project root: python tools/dining_room.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "dining_room.svg")


def chair(x0, z0, color=None, back="far"):
    """A 0.5 x 0.5 chair. back='far' puts the backrest on the side away from the camera."""
    color = color or C["wood_dk"]
    x1, z1 = x0 + 0.5, z0 + 0.5
    bz = z0 if back == "far" else z1 - 0.06
    r.floor_shadow(x0, x1, z0, z1, grow=0.06, op=0.3)
    if back == "far":
        r.box(x0 + 0.02, x1 - 0.02, 0.48, 1.08, bz, bz + 0.06, color, sw=1.5)
    r.legs(x0 + 0.03, x1 - 0.03, 0.42, z0 + 0.03, z1 - 0.03, color, t=0.05)
    r.box(x0, x1, 0.42, 0.48, z0, z1, shade(color, 0.08), sw=1.5)
    r.wall_rect(x0 + 0.1, x1 - 0.1, 0.5, 0.95, shade(color, 0.12), z=bz + 0.003 if back == "far" else bz - 0.002, sw=1.2)
    if back == "near":
        r.box(x0 + 0.02, x1 - 0.02, 0.48, 1.08, bz, bz + 0.06, color, sw=1.5)


def table(x0, x1, z0, z1, cloth=None, h=0.76):
    """A table with a white cloth that drops to the floor."""
    cloth = cloth or C["linen"]
    r.floor_shadow(x0, x1, z0, z1, grow=0.12)
    r.legs(x0 + 0.08, x1 - 0.08, 0.1, z0 + 0.08, z1 - 0.08, C["wood_dk"], t=0.07)
    r.box(x0 + 0.04, x1 - 0.04, 0.1, 0.7, z0 + 0.04, z1 - 0.04, cloth, top=C["paper"], side=C["linen_dk"], sw=1.5)
    r.box(x0, x1, 0.7, h, z0, z1, C["paper"], top="#f2ebdd", side=C["linen_dk"], sw=2)


def candle(x, y, z):
    r.box(x - 0.025, x + 0.025, y, y + 0.1, z - 0.025, z + 0.025, C["linen"], sw=1)
    sx, sy = P(x, y + 0.14, z)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="4" ry="9" fill="#f3d9a0" stroke="%s" stroke-width="1"/>' % (sx, sy, C["ink"]))


shell(r, wall=C["navy"], wall_lt=C["navy_lt"], wall_dk=shade(C["navy"], -0.3),
      floor=C["wood"], floor_lt=C["wood_lt"], paper="stripes", floor_kind="planks",
      dado_color=C["wood_dk"])

# ---------------- back wall ----------------
# swing door to the kitchen (centre), with two round portholes
back_door(r, "kitchen", -0.9, 0.9, h=2.3, color=C["wood_lt"])
r.line3((0, 0.02, 0.003), (0, 2.25, 0.003), C["ink"], sw=2)
for x in (-0.45, 0.45):
    r.ellipse_on_wall(x, 1.7, 0.2, 0.22, C["ink"], z=0.004, sw=2)
    r.ellipse_on_wall(x, 1.7, 0.16, 0.18, "#c9b98a", z=0.005, sw=1)

# tall window, back-left, with drapes
r.wall_rect(-4.3, -2.6, 1.2, 3.5, C["ink"], sw=3)
r.wall_rect(-4.22, -2.68, 1.28, 3.42, C["navy_lt"], sw=1.5)
r.line3((-3.45, 1.28, 0), (-3.45, 3.42, 0), C["ink"], sw=3)
r.line3((-4.22, 2.35, 0), (-2.68, 2.35, 0), C["ink"], sw=3)
for (a, b) in ((-4.7, -4.12), (-2.8, -2.4)):
    a1, b1 = P(a, 3.75, 0.02), P(b, 3.75, 0.02)
    r.raw('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>'
          % (a1[0], a1[1], b1[0], b1[1], P(b, 0.9, 0.02)[0], P(b, 0.9, 0.02)[1], P((a+b)/2, 0.7, 0.02)[0], P((a+b)/2, 0.7, 0.02)[1],
             P(a, 0.9, 0.02)[0], P(a, 0.9, 0.02)[1], C["wine_lt"], C["ink"]))
r.line3((-4.75, 3.8, 0.02), (-2.35, 3.8, 0.02), C["brass"], sw=4)

# ---------------- back-row tables (far, not in the way) ----------------
# Guests sit on the far side, facing the room; the tables are on the front layer so they hide their legs.
chair(-2.75, 0.12, color=C["wine"])                # back-left: a table for two, side by side
chair(-1.95, 0.12, color=C["wine"])
chair(1.85, 0.12, color=C["wine"])                 # back-right
r.front()
table(-2.9, -1.3, 0.7, 1.3)
candle(-2.1, 0.76, 1.0)
table(1.6, 2.6, 0.7, 1.25)
candle(2.35, 0.76, 0.95)
r.back()

# ---------------- sideboard, back right corner ----------------
sb_x0, sb_x1, sb_z0, sb_z1 = 3.0, 4.5, 0.2, 0.8
r.floor_shadow(sb_x0, sb_x1, sb_z0, sb_z1)
r.legs(sb_x0 + 0.05, sb_x1 - 0.05, 0.14, sb_z0 + 0.05, sb_z1 - 0.05, C["wood_dk"], t=0.07)
r.box(sb_x0, sb_x1, 0.14, 0.95, sb_z0, sb_z1, C["wood"], sw=2)
r.box(sb_x0 - 0.03, sb_x1 + 0.03, 0.95, 0.99, sb_z0 - 0.03, sb_z1 + 0.03, C["wood_lt"], sw=1.5)
for x in (sb_x0 + 0.25, sb_x0 + 0.75):
    r.wall_rect(x - 0.18, x + 0.18, 0.25, 0.85, shade(C["wood"], 0.1), z=sb_z1 + 0.002, sw=1.5)
    r.ellipse_on_wall(x + 0.13, 0.55, 0.03, 0.03, C["brass"], z=sb_z1 + 0.004)
# a tall vase with lilies on the sideboard
vx, vz = 3.55, 0.5
r.box(vx - 0.12, vx + 0.12, 0.99, 1.3, vz - 0.12, vz + 0.12, C["wine"], sw=1.5)
r.box(vx - 0.02, vx + 0.02, 1.3, 1.5, vz - 0.02, vz + 0.02, C["linen_dk"], sw=1)
for (dx, dy) in ((-0.2, 0.35), (0.0, 0.42), (0.22, 0.3)):
    ex, ey = P(vx + dx, 1.5 + dy, vz)
    sx, sy = P(vx, 1.5, vz)
    r.raw('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % (sx, sy, sx, ey, ex, ey, C["sage"]))
    r.ellipse_on_wall(vx + dx, 1.5 + dy, 0.09, 0.09, C["paper"], z=vz)

# ---------------- your table: a small table for two, centre ----------------
chair(-1.2, 1.7, color=C["wood"], back="far")      # side chair, left of the table
table(-0.5, 0.5, 1.55, 2.25)
candle(-0.2, 0.76, 1.85)
candle(0.2, 0.76, 1.85)
# two cups and two plates
for x in (-0.25, 0.25):
    r.ellipse_on_wall(x, 0.79, 0.09, 0.05, C["paper"], z=2.0, sw=1.5)
    r.box(x - 0.08, x + 0.08, 0.76, 0.82, 1.9, 2.1, C["paper"], sw=1)
chair(-0.25, 2.45, color=C["wood"], back="near")   # near chair, back toward the camera
r.spot("Your table", (-0.5, 0, 1.55), (0.5, 1.0, 2.25))
r.spot("Your table, set for two", (-0.5, 0, 1.55), (0.5, 1.0, 2.25))

# ---------------- menu table (left) ----------------
table(-3.0, -1.95, 1.7, 2.3, cloth=C["linen_dk"])
r.box(-2.6, -2.35, 0.76, 0.92, 2.0, 2.02, C["paper"], sw=1.5)          # menu card, standing
r.line3((-2.55, 0.85, 2.02), (-2.4, 0.85, 2.02), C["grey"], sw=1.2, op=0.7)
r.line3((-2.55, 0.8, 2.02), (-2.4, 0.8, 2.02), C["grey"], sw=1.2, op=0.7)
r.spot("Menu card", (-2.8, 0.76, 1.85), (-2.2, 1.3, 2.35))

# ---------------- Mr Badger's table (right) with an empty chair ----------------
table(2.0, 3.1, 1.6, 2.3)
r.box(2.4, 2.65, 0.76, 0.8, 1.85, 1.95, C["brass"], sw=1.2)            # brass table number
r.box(2.1, 2.2, 0.76, 0.8, 1.7, 1.75, C["brass_lt"], sw=1)
chair(2.1, 2.55, color=C["wood"], back="near")                          # chair pulled out, empty
r.spot("Empty chair", (2.1, 0, 2.55), (2.6, 1.1, 3.05))
r.spot("Mr Badger's chair", (2.1, 0, 2.55), (2.6, 1.1, 3.05))

# ---------------- rug under the centre table ----------------
rug(r, -1.3, 1.3, 1.0, 2.9, color=C["wine"], border=C["brass"])

# ---------------- wall lamps and pendant ----------------
wall_lamp(r, -1.6, 3.2)
wall_lamp(r, 1.6, 3.2)
r.line3((0, RH, 2.0), (0, 3.55, 2.0), C["brass"], sw=2)
r.ellipse_on_wall(0, 3.5, 0.6, 0.22, C["brass"], z=2.0)
r.ellipse_on_wall(0, 3.46, 0.5, 0.14, C["linen_dk"], z=2.0, stroke=None)
glow(r, 0, 2.9, 2.0, rx=640, ry=460)
glow(r, 2.1, 1.0, 1.0, rx=180, ry=150)

finish(r, OUT)

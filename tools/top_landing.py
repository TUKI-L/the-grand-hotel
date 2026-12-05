"""Dusty landing under the roof. Run: python tools/top_landing.py"""
import os, random
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "top_landing.svg")
LW = 3.0  # narrow landing
random.seed(7)

shell(r, wall=C["navy"], wall_lt=C["navy_lt"], wall_dk=shade(C["navy"], -0.3),
      floor=C["wood_dk"], paper="plain", floor_kind="planks", width=LW, ceiling=C["shadow"])

# ---------- back wall: stairs down (left), clock attic door (centre-right) ----------
stairs(r, "corridor_2", -2.6, -1.3, up=False)
back_door(r, "clock_attic", -0.25, 0.95, h=2.3, color=C["wood_dk"], plate=True)

# a small round window high on the back wall, above the stairs
r.ellipse_on_wall(-1.95, 3.35, 0.42, 0.42, C["ink"], sw=3)
r.ellipse_on_wall(-1.95, 3.35, 0.36, 0.36, C["grey_lt"], stroke=None, op=0.55)
r.line3((-2.31, 3.35, 0.01), (-1.59, 3.35, 0.01), C["ink"], sw=3)
r.line3((-1.95, 2.99, 0.01), (-1.95, 3.71, 0.01), C["ink"], sw=3)
glow(r, -1.95, 3.35, 0.02, rx=220, ry=200, cold=True)

# ---------- cobwebs in the top corners ----------
def cobweb(x, y, z, dx, dy, n=5):
    for k in range(1, n + 1):
        r.line3((x, y, z), (x + dx * k / n, y + dy * (1 - k / n) * 0.6, z), C["paper"], sw=0.8, op=0.35)
    for k in range(1, n):
        r.line3((x + dx * k / n, y, z), (x + dx * k / n, y - 0.25, z), C["paper"], sw=0.7, op=0.3)
cobweb(-LW, 4.5, 0.0, 0.9, -0.9)
cobweb(LW, 4.5, 0.0, -0.9, -0.9)

# ---------- dust-sheeted armchair, back right ----------
ax0, ax1, az0, az1 = 1.1, 2.4, 0.35, 1.35
r.floor_shadow(ax0, ax1, az0, az1)
r.box(ax0, ax1, 0, 0.42, az0, az1, C["linen"], top=C["paper"], side=C["linen_dk"])   # sheet-covered seat
r.box(ax0, ax1, 0.42, 1.05, az0, az0 + 0.35, C["linen"], top=C["paper"], side=C["linen_dk"])  # sheet over back
r.box(ax0 - 0.12, ax0, 0.42, 0.6, az0, az1, C["linen_dk"], top=C["linen"], side=C["grey_lt"])  # arm, left
r.box(ax1, ax1 + 0.12, 0.42, 0.6, az0, az1, C["linen_dk"], top=C["linen"], side=C["grey_lt"])  # arm, right
for fx in (ax0 + 0.3, ax0 + 0.65, ax1 - 0.3):
    r.line3((fx, 0.42, az1), (fx + 0.05, 0.02, az1), C["linen_dk"], sw=1.2, op=0.7)       # sheet folds
r.line3((ax0 + 0.3, 0.72, az0 + 0.36), (ax1 - 0.3, 0.9, az0 + 0.36), C["grey_lt"], sw=1.2, op=0.6)

# ---------- old trunk, left front ----------
tx0, tx1, tz0, tz1 = -2.55, -1.15, 2.0, 3.25
r.floor_shadow(tx0, tx1, tz0, tz1)
r.legs(tx0 + 0.06, tx1 - 0.06, 0.12, tz0 + 0.06, tz1 - 0.06, C["wood_dk"], t=0.09)
r.box(tx0, tx1, 0.12, 0.8, tz0, tz1, C["wood"], sw=2.5, top=C["wood_lt"])                 # trunk body
r.box(tx0 - 0.04, tx1 + 0.04, 0.8, 0.9, tz0 - 0.04, tz1 + 0.04, C["wood_dk"], sw=2)         # lid
r.wall_rect(tx0 + 0.55, tx0 + 0.75, 0.3, 0.45, C["brass"], z=tz1 + 0.0, sw=1.5)   # clasp (front face)
for bz in (tz0 + 0.25, tz1 - 0.25):
    r.line3((tx0 - 0.04, 0.12, bz), (tx0 - 0.04, 0.9, bz), C["brass"], sw=3, op=0.6)
    r.line3((tx1 + 0.04, 0.12, bz), (tx1 + 0.04, 0.9, bz), C["brass"], sw=3, op=0.6)
r.line3((tx0, 0.9, tz0 + 0.05), (tx1, 0.9, tz0 + 0.05), C["brass"], sw=2, op=0.6)

# ---------- hanging bulb ----------
r.line3((0, 4.5, 3.0), (0, 3.55, 3.0), C["ink"], sw=2)
bxp, byp = P(0, 3.45, 3.0)
r.raw('<circle cx="%.1f" cy="%.1f" r="10" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (bxp, byp, C["paper"]))
glow(r, 0, 3.3, 3.0, rx=340, ry=280)

# ---------- dust on the floor and the furniture ----------
for _ in range(26):
    x = random.uniform(-LW + 0.2, LW - 0.2)
    z = random.uniform(0.5, 6.0)
    sx, sy = P(x, 0.0, z)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.18"/>' % (sx, sy, 6, 2.2, C["paper"]))
# a dust-free footprint leading to the clock attic door
for k, z in enumerate((1.6, 2.3, 3.0)):
    x = 0.35 + (0.12 if k % 2 else -0.12)
    r.floor_rect(x - 0.12, x + 0.12, z - 0.14, z + 0.14, C["wood"], stroke=None, op=0.35)

# ---------- floor cracks ----------
r.line3((-1.0, 0.0, 4.5), (-0.55, 0.0, 5.1), C["ink"], sw=1.2, op=0.6)
r.line3((-0.55, 0.0, 5.1), (-0.2, 0.0, 5.5), C["ink"], sw=1.2, op=0.6)
r.line3((1.4, 0.0, 5.0), (1.2, 0.0, 5.6), C["ink"], sw=1.2, op=0.5)

# ---------- doors (near last) ----------
side_door(r, "observatory", 1, 1.5, 2.9, h=2.3, color=C["wood_dk"], width=LW)

finish(r, OUT)

"""The old brass lift cabin. Run: python tools/lift.py"""
import os
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "lift.svg")
LW = 2.2  # narrow cabin

shell(r, wall=C["wood_dk"], wall_lt=C["wood_lt"], wall_dk=shade(C["wood_dk"], -0.3),
      floor=C["grey"], paper="panels", floor_kind="tiles", width=LW, ceiling=C["shadow"])

# ---------- back wall: the button panel ----------
r.wall_rect(-2.05, 2.05, 1.0, 2.5, shade(C["wood_dk"], -0.25), sw=2.5)          # panel plate
r.wall_rect(-1.98, 1.98, 1.07, 2.43, "none", stroke=C["brass"], sw=2, z=0.002)  # brass trim
r.ellipse_on_wall(0, 2.85, 0.24, 0.13, C["ink"], z=0.002)                       # floor indicator window
r.ellipse_on_wall(0, 2.85, 0.19, 0.09, C["paper"], z=0.003, stroke=None, op=0.9)

BUTTONS = [("B", -1.5), ("G", -0.5), ("1", 0.5), ("2", 1.5)]
BY, BR = 1.7, 0.45
for key, bx in BUTTONS:
    r.ellipse_on_wall(bx, BY - 0.03, BR, BR, C["ink"], z=0.002, stroke=None, op=0.5)   # shadow under the button
    r.ellipse_on_wall(bx, BY, BR, BR, C["brass"], z=0.003, sw=2.5)                      # brass disc
    r.ellipse_on_wall(bx, BY + 0.05, BR * 0.72, BR * 0.72, C["brass_lt"], z=0.004, stroke=None, op=0.75)
    r.ellipse_on_wall(bx, BY, BR * 0.45, BR * 0.45, C["brass"], z=0.005, sw=1.2)        # centre dimple
    r.spot(key, (bx - BR, BY - BR, 0), (bx + BR, BY + BR, 0))

# ---------- left wall: mirror ----------
MX = -LW + 0.06
r.quad3((MX, 1.2, 1.9), (MX, 1.2, 3.9), (MX, 3.2, 3.9), (MX, 3.2, 1.9), C["brass"], sw=3)   # frame
r.quad3((MX + 0.01, 1.3, 2.0), (MX + 0.01, 1.3, 3.8), (MX + 0.01, 3.1, 3.8), (MX + 0.01, 3.1, 2.0), C["navy_lt"], sw=1.5)
r.line3((MX + 0.02, 1.5, 2.3), (MX + 0.02, 2.4, 3.4), C["paper"], sw=9, op=0.25)        # glare
r.line3((MX + 0.02, 1.9, 2.1), (MX + 0.02, 2.5, 2.7), C["paper"], sw=4, op=0.2)

# ---------- right wall: folded brass gate, pushed back into the corner ----------
GX = LW - 0.08
gz0, gz1 = 2.4, 4.6
r.quad3((GX, 0.0, gz0), (GX, 0.0, gz1), (GX, 2.75, gz1), (GX, 2.75, gz0), shade(C["brass"], -0.2), sw=1.5, op=0.9)
for i in range(11):
    z = gz0 + i * (gz1 - gz0) / 10
    r.line3((GX, 0.0, z), (GX, 2.75, z), C["brass_lt"], sw=2.5)
r.line3((GX, 0.0, gz0), (GX, 0.0, gz1), C["brass"], sw=5)
r.line3((GX, 2.75, gz0), (GX, 2.75, gz1), C["brass"], sw=5)

# ---------- bench on the left, under the mirror ----------
bx0, bx1, bz0, bz1 = -2.1, -1.45, 1.9, 3.9
r.floor_shadow(bx0, bx1, bz0, bz1)
r.legs(bx0 + 0.03, bx1 - 0.03, 0.42, bz0 + 0.03, bz1 - 0.03, C["wood_dk"], t=0.07)
r.box(bx0, bx1, 0.42, 0.52, bz0, bz1, C["wood_lt"], sw=2)                 # slatted seat
for sz in (bz0 + 0.5, bz0 + 1.0, bz0 + 1.5, bz0 + 2.0):
    r.line3((bx0, 0.525, sz), (bx1, 0.525, sz), C["wood"], sw=1.5, op=0.6)   # slat seams

# ---------- ceiling lamp ----------
lx, ly = P(0, 4.5, 2.6)
r.raw('<line x1="%.1f" y1="0" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3"/>' % (lx, lx, ly, C["brass"]))
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="34" ry="11" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (lx, ly, C["brass"]))
glow(r, 0, 3.2, 2.6, rx=420, ry=330)

finish(r, OUT)

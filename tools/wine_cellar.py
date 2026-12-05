"""Basement wine cellar: brick barrel vault, wine racks, barrels, a candle. Run: python tools/wine_cellar.py"""
import os
import math
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "wine_cellar.svg")
BRICK = C["navy"]

shell(r, wall=BRICK, wall_lt=C["navy_lt"], wall_dk=shade(BRICK, -0.35), floor=C["grey"],
      paper="plain", floor_kind="stone", dado=0)

# sparse brick courses on the back wall only (keeps the file small)
for row, y in enumerate([i * 0.36 for i in range(1, 9)]):
    r.line3((-5, y, 0), (5, y, 0), shade(BRICK, -0.4), sw=1.2, op=0.6)
    for x in [-5 + 0.8 * k + (0.4 if row % 2 else 0) for k in range(13)]:
        if -5 < x < 5:
            r.line3((x, y, 0), (x, y + 0.36, 0), shade(BRICK, -0.4), sw=1.2, op=0.6)

# ---------------- barrel vault over the room (drawn over the flat ceiling) ----------------
def arch_y(x):
    return 2.8 + 1.7 * math.sqrt(max(0.0, 1 - (x / 5.0) ** 2))


XS = [-5 + i * 0.5 for i in range(21)]
ZS = [i * 0.7 for i in range(11)]
for j in range(10):
    for i in range(20):
        x0, x1 = XS[i], XS[i + 1]
        z0, z1 = ZS[j], ZS[j + 1]
        k = -0.1 + 0.16 * (1 - abs((x0 + x1) / 2) / 5.0)
        fill = shade(BRICK, k)
        r.poly([P(x0, arch_y(x0), z0), P(x1, arch_y(x1), z0), P(x1, arch_y(x1), z1), P(x0, arch_y(x0), z1)],
               fill, stroke=None)
for z in ZS[::2]:                                             # stone ribs across the vault
    for i in range(20):
        r.line3((XS[i], arch_y(XS[i]), z), (XS[i + 1], arch_y(XS[i + 1]), z), shade(BRICK, -0.5), sw=3)


def ellipse_x(x, yc, zc, ry, rz, fill, **kw):
    """A round thing in a plane x = const (e.g. a bottle end on a rack front)."""
    r.poly([P(x, yc + ry * math.sin(2 * math.pi * i / 12), zc + rz * math.cos(2 * math.pi * i / 12)) for i in range(12)],
           fill, **kw)


def ellipse_z(cx, cy, z, rad, fill, **kw):
    """A round thing in a plane z = const (a barrel end, a bottle on a back rack)."""
    r.poly([P(cx + rad * math.cos(2 * math.pi * i / 16), cy + rad * math.sin(2 * math.pi * i / 16), z) for i in range(16)],
           fill, **kw)


def rack_back(x0, x1, y0, y1, z0, z1, rows, cols):
    """A wine rack whose bottle ends face the camera (plane z = z1)."""
    r.box(x0, x1, y0, y1, z0, z1, C["wood_dk"], sw=2)
    for row in range(rows):
        for col in range(cols):
            bx = x0 + (col + 0.5) * (x1 - x0) / cols
            by = y0 + (row + 0.5) * (y1 - y0) / rows
            ellipse_z(bx, by, z1 + 0.01, 0.075, C["ink"], stroke=C["grey"], sw=1)
            ellipse_z(bx, by, z1 + 0.011, 0.03, C["wine"], stroke=None)


def rack_side(x, y0, y1, z0, z1, rows, cols):
    """A wine rack against the left wall, bottle ends facing +x (the camera sees them)."""
    r.box(x - 0.45, x, y0, y1, z0, z1, C["wood_dk"], sw=2)
    for row in range(rows):
        for col in range(cols):
            bz = z0 + (col + 0.5) * (z1 - z0) / cols
            by = y0 + (row + 0.5) * (y1 - y0) / rows
            ellipse_x(x + 0.01, by, bz, 0.075, 0.075, C["ink"], stroke=C["grey"], sw=1)
            ellipse_x(x + 0.011, by, bz, 0.03, 0.03, C["wine"], stroke=None)


def barrel(cx, cy, z0, z1, R):
    """A barrel lying on its side, axis along the depth (z0 = far end, z1 = near end)."""
    steps = 14
    for k in range(steps + 1):
        z = z0 + (z1 - z0) * k / steps
        t = k / steps
        ellipse_z(cx, cy, z, R, shade(C["wood"], -0.25 + 0.12 * t), stroke=None)
    ellipse_z(cx, cy, z1, R, shade(C["wood_lt"], 0.0), stroke=C["ink"], sw=2.5)   # near end
    for hz in (z0 + 0.6, z1 - 0.5):                                              # hoops
        ellipse_z(cx, cy, hz, R * 1.0, "none", stroke=C["grey_lt"], sw=3)
    ellipse_z(cx, cy + R * 0.55, z1 + 0.01, R * 0.13, C["ink"], stroke=None)  # bung
    r.line3((cx - R * 0.6, cy + R * 0.2, z1 + 0.01), (cx + R * 0.6, cy - R * 0.2, z1 + 0.01), C["wood_dk"], sw=2)


# ---------------- back wall: a rack on the right ----------------
rack_back(2.0, 4.6, 0.3, 2.3, 0.05, 0.45, rows=3, cols=6)

# ---------------- left wall: a tall rack ----------------
rack_side(-4.55, 0.35, 3.0, 0.6, 2.8, rows=4, cols=6)

# ---------------- candle table (centre left) ----------------
TX0, TX1, TZ0, TZ1, TH = -1.2, -0.2, 1.5, 2.3, 0.8
r.floor_rect(TX0 - 0.1, TX1 + 0.1, TZ0 - 0.1, TZ1 + 0.1, C["ink"], y=0.001, stroke=None, op=0.35)
r.legs(TX0 + 0.04, TX1 - 0.04, TH, TZ0 + 0.04, TZ1 - 0.04, C["wood_dk"], t=0.06)
r.box(TX0, TX1, TH, TH + 0.06, TZ0, TZ1, C["wood"], sw=2)
CNDX, CNDZ = (TX0 + TX1) / 2, (TZ0 + TZ1) / 2
r.box(CNDX - 0.05, CNDX + 0.05, TH + 0.06, TH + 0.4, CNDZ - 0.05, CNDZ + 0.05, C["linen"], top=C["paper"], side=C["linen_dk"], sw=1.5)
r.line3((CNDX, TH + 0.4, CNDZ), (CNDX, TH + 0.44, CNDZ), C["ink"], sw=2)         # wick
fx, fy = P(CNDX, TH + 0.5, CNDZ)
r.raw('<path d="M%.1f %.1f q-7 -12 0 -24 q7 12 0 24 Z" fill="%s" stroke="#1e1b18" stroke-width="1.2"/>'
      % (fx, fy, C["brass_lt"]))
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="5" ry="9" fill="%s"/>' % (fx, fy - 4, C["paper"]))

# ---------------- barrels lying on their sides (right) ----------------
barrel(2.6, 0.45, 1.6, 2.6, 0.45)
barrel(3.9, 0.45, 2.0, 2.95, 0.45)

# ---------------- light ----------------
glow(r, CNDX, TH + 0.5, CNDZ, rx=300, ry=260)            # candle light
glow(r, 0, 3.0, 1.0, rx=420, ry=200, cold=True)          # cold light from the vault

finish(r, OUT)

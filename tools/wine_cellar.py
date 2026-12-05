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
    """A round thing in a plane x = const (e.g. a bottle end on a rack side)."""
    r.poly([P(x, yc + ry * math.sin(2 * math.pi * i / 12), zc + rz * math.cos(2 * math.pi * i / 12)) for i in range(12)],
           fill, **kw)


def ellipse_z(cx, cy, z, rad, fill, **kw):
    """A round thing in a plane z = const (a barrel end, a bottle on a back rack)."""
    r.poly([P(cx + rad * math.cos(2 * math.pi * i / 16), cy + rad * math.sin(2 * math.pi * i / 16), z) for i in range(16)],
           fill, **kw)


def rect_x(x, ya, yb, za, zb, fill, **kw):
    """A flat rectangle in a plane x = const."""
    r.quad3((x, ya, za), (x, ya, zb), (x, yb, zb), (x, yb, za), fill, **kw)


def hull(points):
    """Convex hull (monotone chain) of 2D points: the silhouette of a round object."""
    pts_ = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts_:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts_):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


_defs_done = set()


def vert_grad(gid, base):
    """Top-lit wood gradient: lighter at the top, darker at the bottom."""
    if gid not in _defs_done:
        _defs_done.add(gid)
        r.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1">'
                      '<stop offset="0" stop-color="%s"/><stop offset="0.5" stop-color="%s"/>'
                      '<stop offset="1" stop-color="%s"/></linearGradient>'
                      % (gid, shade(base, 0.14), base, shade(base, -0.45)))
    return "url(#%s)" % gid


def rack_back(x0, x1, y0, y1, z0, z1, rows, cols):
    """A wooden wine rack whose bottle ends face the camera (front at z = z1)."""
    r.box(x0, x1, y0, y1, z0, z1, C["wood"], sw=2)                         # the frame
    cw, ch, ins = (x1 - x0) / cols, (y1 - y0) / rows, 0.09
    for row in range(rows):
        for col in range(cols):
            cx0, cx1 = x0 + col * cw + ins, x0 + (col + 1) * cw - ins
            cy0, cy1 = y0 + row * ch + ins, y0 + (row + 1) * ch - ins
            r.wall_rect(cx0, cx1, cy0, cy1, C["ink"], z=z1 + 0.004, stroke=None)     # dark cell
            bx, by = (cx0 + cx1) / 2, (cy0 + cy1) / 2
            rad = min(cw, ch) * 0.3
            col_b = C["wine"] if (row + col) % 2 == 0 else shade(C["sage_dk"], -0.1)
            ellipse_z(bx, by, z1 + 0.008, rad, col_b, stroke=C["ink"], sw=1)       # bottle end
            ellipse_z(bx + rad * 0.2, by + rad * 0.25, z1 + 0.009, rad * 0.3, shade(col_b, 0.25), stroke=None, op=0.6)


def rack_side(x, y0, y1, z0, z1, rows, cols):
    """A wooden wine rack against the left wall, bottle ends facing +x (the camera sees them)."""
    r.box(x - 0.45, x, y0, y1, z0, z1, C["wood"], sw=2)                    # the frame
    rect_x(x + 0.003, y0, y1, z0, z1, C["wood"])
    rh, cw, ins = (y1 - y0) / rows, (z1 - z0) / cols, 0.08
    for row in range(rows):
        for col in range(cols):
            za, zb = z0 + col * cw + ins, z0 + (col + 1) * cw - ins
            ya, yb = y0 + row * rh + ins, y0 + (row + 1) * rh - ins
            rect_x(x + 0.005, ya, yb, za, zb, C["ink"], stroke=None)               # dark cell
            by, bz = (ya + yb) / 2, (za + zb) / 2
            rad = min(cw, rh) * 0.3
            col_b = C["wine"] if (row + col) % 2 == 0 else shade(C["sage_dk"], -0.1)
            ellipse_x(x + 0.008, by, bz, rad, rad, col_b, stroke=C["ink"], sw=1)  # bottle end


def barrel(cx, cy, z0, z1, R):
    """A barrel lying on its side on a cradle, axis along depth (z0 = far end, z1 = near end)."""
    # small wooden cradle under it
    for zc in (z0 + 0.25, z1 - 0.45):
        r.box(cx - 0.4, cx + 0.4, 0, cy - R, zc, zc + 0.2, C["wood_dk"], sw=1.5)
    # the side: silhouette of the two end circles, shaded wood
    n = 24
    far = [P(cx + R * math.cos(2 * math.pi * i / n), cy + R * math.sin(2 * math.pi * i / n), z0) for i in range(n)]
    near = [P(cx + R * math.cos(2 * math.pi * i / n), cy + R * math.sin(2 * math.pi * i / n), z1) for i in range(n)]
    r.poly(hull(far + near), vert_grad("bg_barrel", C["wood"]), stroke=C["ink"], sw=2)
    # 3 metal hoops as curved bands (visible upper half of each ring)
    for t in (0.2, 0.5, 0.8):
        hz = z0 + (z1 - z0) * t
        pts_h = [P(cx + R * math.cos(math.pi * i / 16), cy + R * math.sin(math.pi * i / 16), hz) for i in range(17)]
        r.raw('<polyline points="%s" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round" opacity="0.5"/>'
              % (pts(pts_h), C["ink"]))
        r.raw('<polyline points="%s" fill="none" stroke="%s" stroke-width="3.2" stroke-linecap="round"/>'
              % (pts(pts_h), C["grey_lt"]))
    # the round near end: planks, a ring and a dark centre bung
    ends = [P(cx + R * math.cos(2 * math.pi * i / n), cy + R * math.sin(2 * math.pi * i / n), z1) for i in range(n)]
    r.poly(ends, C["wood_lt"], stroke=C["ink"], sw=2.5)
    for dx in (-0.6, -0.2, 0.2, 0.6):
        s = math.sqrt(max(0.0, R * R - (dx * R) ** 2)) * 0.95
        r.line3((cx + dx * R, cy - s, z1 + 0.004), (cx + dx * R, cy + s, z1 + 0.004), C["wood_dk"], sw=1.5, op=0.7)
    ellipse_z(cx, cy, z1 + 0.006, R * 0.84, "none", stroke=C["wood_dk"], sw=1.2)
    ellipse_z(cx, cy, z1 + 0.008, R * 0.14, C["ink"], stroke=None)           # bung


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
barrel(2.6, 0.57, 1.6, 2.6, 0.45)
barrel(3.9, 0.57, 2.0, 2.95, 0.45)

# ---------------- light ----------------
glow(r, CNDX, TH + 0.5, CNDZ, rx=300, ry=260)            # candle light
glow(r, 0, 3.0, 1.0, rx=420, ry=200, cold=True)          # cold light from the vault

finish(r, OUT)

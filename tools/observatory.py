"""Rooftop observatory. Run: python tools/observatory.py"""
import math, os, random
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "observatory.svg")
random.seed(23)

shell(r, wall=C["grey"], wall_lt=C["grey_lt"], wall_dk=shade(C["grey"], -0.35),
      floor=C["sage_dk"], paper="tiles", floor_kind="stone", dado=0, ceiling=C["navy"])


def circle_y(cx, cz, y, rad, n=28):
    """Points of a circle lying flat at height y (for seats, plates)."""
    return [P(cx + rad * math.cos(2 * math.pi * i / n), y, cz + rad * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------- back wall: the round dome window onto the night sky ----------
WX, WY, WR = 0.0, 2.45, 1.45
r.ellipse_on_wall(WX, WY, WR + 0.22, WR + 0.22, C["brass"], z=0.0, sw=3)                  # brass ring
r.ellipse_on_wall(WX, WY, WR + 0.08, WR + 0.08, C["ink"], z=0.005, stroke=None)
r.ellipse_on_wall(WX, WY, WR, WR, C["navy"], z=0.01, stroke=None)                        # the sky
r.ellipse_on_wall(WX, WY + 0.5, WR * 0.9, WR * 0.7, C["navy_lt"], z=0.011, stroke=None, op=0.4)
random.seed(5)
for _ in range(55):
    a = random.uniform(0, 2 * math.pi)
    d = WR * 0.92 * math.sqrt(random.random())
    sx, sy = WX + d * math.cos(a), WY + d * math.sin(a)
    rr = random.choice((0.012, 0.012, 0.02, 0.03))
    r.ellipse_on_wall(sx, sy, rr, rr, C["paper"], z=0.012, stroke=None, op=random.uniform(0.5, 1.0))
# crescent moon
r.ellipse_on_wall(-0.7, 3.25, 0.16, 0.16, C["paper"], z=0.013, stroke=None)
r.ellipse_on_wall(-0.63, 3.29, 0.14, 0.14, C["navy"], z=0.014, stroke=None)
# brass ribs of the dome
for ang in (0.0, math.pi / 2, math.pi / 4, 3 * math.pi / 4):
    dx, dy = WR * math.cos(ang), WR * math.sin(ang)
    r.line3((WX - dx, WY - dy, 0.02), (WX + dx, WY + dy, 0.02), C["brass"], sw=4)
r.ellipse_on_wall(WX, WY, 0.1, 0.1, C["brass_lt"], z=0.03, sw=2)
glow(r, WX, WY, 0.0, rx=520, ry=460, cold=True)

# ---------- back wall right: star charts ----------
CX0, CX1, CY0, CY1 = 2.1, 4.4, 1.25, 2.9
r.wall_rect(CX0 - 0.06, CX1 + 0.06, CY0 - 0.06, CY1 + 0.06, C["wood_dk"], z=0.0, sw=2)   # frame
r.wall_rect(CX0, CX1, CY0, CY1, C["paper"], z=0.002, sw=1.5)
random.seed(9)
stars = [(random.uniform(CX0 + 0.15, CX1 - 0.15), random.uniform(CY0 + 0.15, CY1 - 0.15)) for _ in range(14)]
for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (5, 6), (6, 7)):
    r.line3((stars[a][0], stars[a][1], 0.003), (stars[b][0], stars[b][1], 0.003), C["navy_lt"], sw=1.2, op=0.7)
for (sx, sy) in stars:
    r.ellipse_on_wall(sx, sy, 0.03, 0.03, C["navy"], z=0.004, stroke=None)
for i in range(4):   # ring marks of a chart
    r.ellipse_on_wall(3.25, 2.08, 0.1 + i * 0.18, 0.1 + i * 0.18, "none", z=0.003, stroke=C["wine_lt"], sw=1.0, op=0.6)

# ---------- brass telescope on a tripod, left of centre ----------
MX, MY, MZ = -1.6, 1.7, 2.8        # the mount, where the legs meet the tube
for (fx, fz) in ((-2.3, 3.5), (-0.9, 3.5), (-1.6, 2.3)):
    r.line3((MX, MY - 0.1, MZ), (fx, 0.0, fz), C["wood_dk"], sw=7)
    r.line3((MX, MY - 0.1, MZ), (fx, 0.0, fz), C["wood"], sw=3)
    r.floor_shadow(fx - 0.06, fx + 0.06, fz - 0.06, fz + 0.06, grow=0.05, op=0.3)
# tube: from the mount up and towards the window
TA = (MX - 0.1, MY + 0.05, MZ + 0.2)
TB = (MX + 0.25, MY + 1.35, 0.6)
r.line3(TA, TB, C["ink"], sw=34)
r.line3(TA, TB, C["brass"], sw=26)
r.line3((TA[0] - 0.05, TA[1] + 0.05, TA[2]), (TB[0] - 0.05, TB[1] + 0.05, TB[2]), C["brass_lt"], sw=6, op=0.8)
ex, ey = P(*TB)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="19" ry="19" fill="%s" stroke="#1e1b18" stroke-width="2.5"/>' % (ex, ey, C["brass_lt"]))
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="9" ry="9" fill="%s" stroke="#1e1b18" stroke-width="1.5"/>' % (ex, ey, C["navy"]))
# mount head and the focuser
mx_, my_ = P(MX, MY, MZ)
r.raw('<rect x="%.1f" y="%.1f" width="34" height="18" rx="4" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (mx_ - 17, my_ + 2, C["wood"]))

# ---------- round stool, right of the telescope ----------
SX, SZ = 1.5, 3.5
for (lx, lz) in ((SX - 0.2, SZ - 0.2), (SX + 0.2, SZ - 0.2), (SX, SZ + 0.25)):
    r.line3((lx, 0.0, lz), (SX, 0.55, SZ), C["wood_dk"], sw=5)
r.floor_shadow(SX - 0.45, SX + 0.45, SZ - 0.45, SZ + 0.45, grow=0.02, op=0.3)
r.raw('<polygon points="%s" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (pts(circle_y(SX, SZ, 0.55, 0.45)), C["wood_dk"]))
r.raw('<polygon points="%s" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (pts(circle_y(SX, SZ, 0.75, 0.45)), C["wine"]))
r.raw('<polygon points="%s" fill="none" stroke="%s" stroke-width="1.5" opacity="0.7"/>' % (pts(circle_y(SX, SZ, 0.75, 0.38)), C["wine_lt"]))
r.raw('<polygon points="%s" fill="%s" stroke="none" opacity="0.6"/>' % (pts(circle_y(SX, SZ, 0.75, 0.4, n=8)), C["wine"]))

# ---------- old chart table at the far left, against the side wall ----------
TX0, TX1, TZ0, TZ1, TH = -4.6, -3.5, 1.2, 2.6, 0.8
r.floor_shadow(TX0, TX1, TZ0, TZ1)
r.legs(TX0 + 0.05, TX1 - 0.05, TH, TZ0 + 0.05, TZ1 - 0.05, C["wood_dk"], t=0.07)
r.box(TX0, TX1, TH, TH + 0.06, TZ0, TZ1, C["wood_lt"], sw=2)          # table top
r.box(TX0 + 0.12, TX1 - 0.12, TH + 0.06, TH + 0.1, TZ0 + 0.3, TZ1 - 0.3, C["paper"], top=C["paper"], side=C["linen_dk"])  # chart sheet on the table
r.box(TX0 + 0.12, TX1 - 0.12, TH + 0.1, TH + 0.16, TZ0 + 0.12, TZ0 + 0.5, C["linen_dk"], top=C["linen"], side=C["grey_lt"])  # book

# ---------- ceiling lamp and light ----------
glow(r, 0, 3.9, 1.0, rx=380, ry=260)

finish(r, OUT)

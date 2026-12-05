"""Inside the clock tower: the back of the clock face. Run: python tools/clock_attic.py"""
import math, os, random
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "clock_attic.svg")
random.seed(11)

shell(r, wall=C["sage_dk"], wall_lt=C["sage"], wall_dk=shade(C["sage_dk"], -0.35),
      floor=C["wood"], paper="plain", floor_kind="planks", dado=0, ceiling=C["wood_dk"])


def gear(cx, cy, z, R, rin, teeth, color, hole=0.18, spokes=5, op=1.0):
    """A gear in the plane parallel to the back wall (x-y at depth z)."""
    pts_ = []
    n = teeth * 4
    for i in range(n):
        a = 2 * math.pi * i / n
        k = i % 4
        rad = R if k in (1, 2) else rin
        pts_.append(P(cx + rad * math.cos(a), cy + rad * math.sin(a), z))
    r.poly(pts_, color, stroke=C["ink"], sw=2, op=op)
    # spokes and hub
    for s in range(spokes):
        a = 2 * math.pi * s / spokes + 0.3
        r.line3((cx + hole * math.cos(a), cy + hole * math.sin(a), z),
                (cx + rin * 0.8 * math.cos(a), cy + rin * 0.8 * math.sin(a), z), shade(color, -0.3), sw=5, op=op)
    r.ellipse_on_wall(cx, cy, hole * 1.3, hole * 1.3, shade(color, 0.25), z=z, sw=1.5)
    r.ellipse_on_wall(cx, cy, hole * 0.5, hole * 0.5, C["ink"], z=z, stroke=None)


# ---------- back wall: the clock face (seen from behind) ----------
CX, CY, CR = 0.0, 2.45, 1.75
r.ellipse_on_wall(CX + 0.05, CY - 0.05, CR + 0.12, CR + 0.12, C["ink"], z=0.01, stroke=None, op=0.45)   # shadow of the rim
r.ellipse_on_wall(CX, CY, CR + 0.1, CR + 0.1, C["brass"], z=0.02, sw=3)                              # brass rim
r.ellipse_on_wall(CX, CY, CR, CR, C["paper"], z=0.03, sw=1.5, op=0.85)                                # translucent paper
r.ellipse_on_wall(CX, CY, CR * 0.82, CR * 0.82, C["linen"], z=0.031, stroke=None, op=0.35)
glow(r, CX, CY, 0.04, rx=520, ry=520)

# reversed hour marks (ticks, no text)
for h in range(12):
    a = 2 * math.pi * h / 12
    big = h % 3 == 0
    L0, L1 = CR * (0.72 if big else 0.8), CR * 0.92
    p0 = P(CX + L0 * math.sin(a), CY + L0 * math.cos(a), 0.04)
    p1 = P(CX + L1 * math.sin(a), CY + L1 * math.cos(a), 0.04)
    r.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round" opacity="0.8"/>'
          % (p0[0], p0[1], p1[0], p1[1], C["wine"], 7 if big else 3.5))

# hands, backwards (we see them from behind, through the glass)
for (ang, ln, wd) in ((-0.8, CR * 0.6, 7), (1.9, CR * 0.85, 4.5)):
    tip = P(CX + ln * math.sin(ang), CY + ln * math.cos(ang), 0.045)
    hub = P(CX, CY, 0.045)
    r.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>'
          % (hub[0], hub[1], tip[0], tip[1], C["ink"], wd))
r.ellipse_on_wall(CX, CY, 0.1, 0.1, C["brass"], z=0.05, sw=2)

# ---------- wooden beams across the ceiling ----------
for bx in (-3.1, 0.0, 3.1):
    r.box(bx - 0.14, bx + 0.14, 4.1, 4.5, 0.0, RD, C["wood_dk"], sw=2, top=C["wood"], front=C["wood_dk"])
r.box(-5.0, 5.0, 4.12, 4.36, 6.05, 6.35, C["wood_dk"], sw=2)

# ---------- big gears, in front of the clock and at the sides ----------
gear(-3.1, 1.5, 0.08, 1.1, 0.9, 14, C["brass"], hole=0.12, spokes=5)
gear(2.9, 3.4, 0.08, 0.75, 0.62, 11, shade(C["brass"], -0.12), hole=0.1, spokes=4)
gear(2.75, 0.95, 0.07, 0.5, 0.4, 9, C["grey_lt"], hole=0.07, spokes=3)
gear(-2.7, 3.7, 0.07, 0.5, 0.41, 9, C["brass_lt"], hole=0.06, spokes=3)

# ---------- a crate and a sack on the floor, right ----------
r.floor_shadow(2.4, 3.7, 1.7, 2.7)
r.box(2.4, 3.7, 0, 0.7, 1.7, 2.7, C["wood"], sw=2.5, top=C["wood_lt"])
r.line3((2.4, 0.35, 2.7), (3.7, 0.35, 2.7), C["wood_dk"], sw=2)
r.line3((3.05, 0.7, 1.7), (3.05, 0.0, 1.7), C["wood_dk"], sw=2)
r.floor_shadow(-2.3, -1.2, 1.3, 1.9)
r.box(-2.3, -1.2, 0, 0.42, 1.3, 1.9, C["sage_dk"], sw=2, top=C["sage"])
r.box(-2.1, -1.4, 0.42, 0.66, 1.45, 1.75, C["linen_dk"], top=C["linen"], side=C["grey_lt"])

# ---------- long pendulum on the left, hanging from a beam ----------
PX, PZ = -3.8, 2.6
r.line3((PX, 4.36, PZ), (PX, 1.45, PZ), C["ink"], sw=2.5)
r.ellipse_on_wall(PX, 1.35, 0.2, 0.2, C["brass"], z=PZ, sw=2)
r.ellipse_on_wall(PX, 1.35, 0.08, 0.08, C["brass_lt"], z=PZ, stroke=None)

# ---------- dust: specks in the air and on the boards ----------
for _ in range(60):
    x = random.uniform(-4.5, 4.5)
    y = random.uniform(0.5, 4.0)
    z = random.uniform(0.5, 6.5)
    sx, sy = P(x, y, z)
    r.raw('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (sx, sy, random.uniform(0.8, 2.0), C["paper"], random.uniform(0.15, 0.4)))
for _ in range(20):
    x = random.uniform(-4.6, 4.6)
    z = random.uniform(0.5, 6.5)
    sx, sy = P(x, 0.0, z)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.2"/>' % (sx, sy, 7, 2.4, C["paper"]))

# ---------- light: a weak bulb and the clock's glow ----------
glow(r, 0, 4.0, 0.5, rx=500, ry=340, cold=True)

finish(r, OUT)

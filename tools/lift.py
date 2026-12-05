"""The old lift, from inside. A small cabin: the camera is closer and lower
than in other rooms. The gate is in front of you, the floor buttons beside it."""
import os
import roomkit
# a small room: move the camera in and down, keep the back wall the same size on screen
roomkit.CAM_Z = 4.6
roomkit.F = 82.0 * roomkit.CAM_Z
roomkit.EYE = 2.0
roomkit.HORIZON = 470 - 2.0 * 82
from roomkit import *

r = Room()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "lift.svg")
HW, HH, D = 2.6, 3.0, 4.0          # half width, height, depth of the cabin
WOOD, WOOD_DK = C["wood"], C["wood_dk"]
r.defs += ['<radialGradient id="glow"><stop offset="0%" stop-color="#f3d9a0" stop-opacity="0.5"/>'
           '<stop offset="100%" stop-color="#f3d9a0" stop-opacity="0"/></radialGradient>',
           '<radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="50%" stop-color="#1e1b18" stop-opacity="0"/>'
           '<stop offset="100%" stop-color="#1e1b18" stop-opacity="0.7"/></radialGradient>']

# ---------- cabin box ----------
r.quad3((-HW, HH, 0), (HW, HH, 0), (HW, HH, D), (-HW, HH, D), shade(WOOD_DK, -0.3))      # ceiling
r.quad3((-HW, 0, 0), (HW, 0, 0), (HW, 0, D), (-HW, 0, D), C["wine"])                     # carpet
for z in (0.6, 1.2, 1.8, 2.4):
    r.line3((-HW, 0.001, z), (HW, 0.001, z), C["wine_lt"], sw=1.2, op=0.4)
r.quad3((-HW + 0.3, 0.002, 0.3), (HW - 0.3, 0.002, 0.3), (HW - 0.3, 0.002, D), (-HW + 0.3, 0.002, D), "none", stroke=C["brass"], sw=2)
for side in (-HW, HW):                                                                    # side walls, panelled
    r.quad3((side, 0, 0), (side, 0, D), (side, HH, D), (side, HH, 0), WOOD_DK)
    for (z0, z1) in ((0.15, 1.15), (1.35, 2.35), (2.55, 3.55)):
        r.quad3((side, 0.2, z0), (side, 0.2, z1), (side, 0.95, z1), (side, 0.95, z0), shade(WOOD_DK, 0.08), sw=1.5)
        r.quad3((side, 1.15, z0), (side, 1.15, z1), (side, HH - 0.2, z1), (side, HH - 0.2, z0), shade(WOOD_DK, 0.08), sw=1.5)
    r.quad3((side, 1.0, 0), (side, 1.0, D), (side, 1.08, D), (side, 1.08, 0), C["brass"], sw=1.5)   # handrail
r.wall_rect(-HW, HW, 0, HH, WOOD)                                                          # front wall

# ---------- the gate (in front of you): the dark shaft and a wall going by ----------
gx0, gx1, gh = -2.25, 0.25, 2.55
cid = "shaft"
r.defs.append('<clipPath id="%s"><polygon points="%s"/></clipPath>' % (cid, pts([P(gx0, 0, 0), P(gx1, 0, 0), P(gx1, gh, 0), P(gx0, gh, 0)])))
r.wall_rect(gx0 - 0.12, gx1 + 0.12, 0, gh + 0.12, C["brass"], z=0.0005, sw=2.5)
r.raw('<g clip-path="url(#%s)">' % cid)
r.wall_rect(gx0, gx1, 0, gh, C["ink"], z=0.001, stroke=None)
r.wall_rect(gx0, gx1, 0, gh, C["shadow"], z=-0.6, stroke=None)
for y in (0.4, 1.3, 2.2):            # bricks of the shaft wall sliding past
    r.line3((gx0, y, -0.6), (gx1, y, -0.6), C["wood_dk"], sw=2, op=0.6)
r.wall_rect(gx0, gx1, 1.65, 1.8, C["grey"], z=-0.6, stroke=None, op=0.5)                 # a floor edge passing by
r.raw('</g>')
r.wall_rect(gx0, gx1, 0, gh, "none", z=0.003, stroke=C["ink"], sw=2)
bars, w = 7, gx1 - gx0
for i in range(bars + 1):
    bx = gx0 + w * i / bars
    r.line3((bx, 0.02, 0.01), (bx, gh - 0.02, 0.01), C["brass_lt"], sw=3)
for j in range(5):
    y0, y1 = gh * j / 5, gh * (j + 1) / 5
    for i in range(bars):
        a, b = gx0 + w * i / bars, gx0 + w * (i + 1) / bars
        r.line3((a, y0, 0.01), (b, y1, 0.01), C["brass"], sw=2.2)
        r.line3((b, y0, 0.01), (a, y1, 0.01), C["brass"], sw=2.2)
r.line3((gx0, gh, 0.01), (gx1, gh, 0.01), C["brass_lt"], sw=5)
r.line3((gx0, 0.03, 0.01), (gx1, 0.03, 0.01), C["brass_lt"], sw=5)
r.box(gx1 - 0.1, gx1 + 0.02, 1.0, 1.4, 0.01, 0.12, C["brass_lt"], sw=1.5)                # gate handle

# floor dial above the gate
cx, cy = P((gx0 + gx1) / 2, gh + 0.22, 0.004)
rr = 0.36 * 82
r.raw('<path d="M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 Z" fill="%s" stroke="#1e1b18" stroke-width="2.5"/>' % (cx - rr, cy, rr, rr, 2 * rr, C["brass"]))
r.raw('<path d="M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 Z" fill="%s" stroke="#1e1b18" stroke-width="1.5"/>' % (cx - rr * 0.8, cy, rr * 0.8, rr * 0.8, 1.6 * rr, C["paper"]))
r.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % (cx, cy, cx + 6, cy - rr * 0.6, C["wine"]))

# ---------- button panel ----------
px0, px1, py0, py1 = 0.55, 2.5, 0.7, 2.75
r.wall_rect(px0 + 0.06, px1 + 0.06, py0 - 0.06, py1 - 0.06, C["ink"], z=0.002, stroke=None, op=0.4)  # shadow
r.wall_rect(px0, px1, py0, py1, C["brass"], z=0.003, sw=2.5)
r.wall_rect(px0 + 0.08, px1 - 0.08, py0 + 0.08, py1 - 0.08, shade(C["brass"], -0.25), z=0.004, sw=1.5)
GLYPH = {   # engraved letters, drawn in a 10 x 14 box
    "B": "M0 0 V14 H6 Q10 14 10 10.5 Q10 7 6 7 H0 M0 7 H5 Q9 7 9 3.5 Q9 0 5 0 H0",
    "G": "M10 3 Q8 0 5 0 Q0 0 0 7 Q0 14 5 14 Q10 14 10 9 V7 H6",
    "1": "M2 3 L6 0 V14 M2 14 H10",
    "2": "M0 3 Q1 0 5 0 Q10 0 10 4 Q10 7 0 14 H10",
}
for (label, bx, by) in (("1", 1.05, 2.25), ("2", 2.0, 2.25), ("B", 1.05, 1.2), ("G", 2.0, 1.2)):
    r.ellipse_on_wall(bx + 0.04, by - 0.04, 0.44, 0.44, C["ink"], z=0.005, stroke=None, op=0.4)
    r.ellipse_on_wall(bx, by, 0.44, 0.44, C["brass_lt"], z=0.006, sw=2.5)
    r.ellipse_on_wall(bx, by, 0.35, 0.35, C["paper"], z=0.007, sw=1.5)
    sx, sy = P(bx, by, 0.008)
    r.raw('<path d="%s" transform="translate(%.1f %.1f) scale(2.2)" fill="none" stroke="#1e1b18" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
          % (GLYPH[label], sx - 11, sy - 15.4))
    r.spot(label, (bx - 0.46, by - 0.46, 0), (bx + 0.46, by + 0.46, 0))

# ---------- inside details ----------
# mirror on the left wall
m = [(-HW, 1.25, 0.6), (-HW, 1.25, 2.2), (-HW, 2.6, 2.2), (-HW, 2.6, 0.6)]
r.quad3(*m, C["brass"], sw=2.5)
r.quad3((-HW, 1.35, 0.7), (-HW, 1.35, 2.1), (-HW, 2.5, 2.1), (-HW, 2.5, 0.7), C["navy_lt"], sw=1.5)
r.line3((-HW, 1.6, 1.0), (-HW, 2.3, 1.5), C["paper"], sw=3, op=0.35)
# a small fold-down seat on the right wall
r.box(HW - 0.45, HW, 0.75, 0.85, 1.4, 2.6, C["wine_lt"])
r.box(HW - 0.4, HW - 0.3, 0, 0.75, 2.4, 2.5, C["brass"], sw=1.5)
# ceiling lamp, flush, and its light
lx, ly = P(0, HH, 1.6)
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="46" ry="12" fill="%s" stroke="#1e1b18" stroke-width="2"/>' % (lx, ly + 4, C["linen"]))
r.raw('<ellipse cx="%.1f" cy="%.1f" rx="420" ry="300" fill="url(#glow)"/>' % (lx, ly + 160))
r.raw('<rect width="1280" height="720" fill="url(#vig)"/>')
r.save(OUT)
import json
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rects"), exist_ok=True)
json.dump(r.spots, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rects", "lift.json"), "w"), indent=1)

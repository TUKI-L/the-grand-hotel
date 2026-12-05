"""roomkit: draw hotel rooms as SVG with a real one-point perspective.

World units (roughly metres):
  X  left/right, 0 = middle of the room (camera X)
  Y  height, 0 = floor
  Z  depth, 0 = back wall, bigger = closer to the camera
The camera sits a bit above head height, so you look slightly down and
see the tops of beds, desks and tables.

Usage: write a scene script that imports roomkit, builds a Room, adds
things back to front, then calls room.save(path). See your_room.py.
"""
import math

W, H = 1280, 720
CAM_Z = 9.0       # camera distance from the back wall
EYE = 3.6         # camera height (high: you look down on furniture)
F = 738.0         # focal length in px
HORIZON = 175.0   # screen y of eye level

# ---------- palette (muted 1930s) ----------
C = {
    "ink": "#1e1b18", "shadow": "#2a2420",
    "wood_dk": "#4a3426", "wood": "#6e4c34", "wood_lt": "#9a7452",
    "sage_dk": "#3f4b40", "sage": "#5d6b59", "sage_lt": "#8a9580",
    "wine": "#6e2f35", "wine_lt": "#8f4a4c", "rose": "#b9908a",
    "navy": "#26304a", "navy_lt": "#3c4a6a",
    "brass": "#b08d57", "brass_lt": "#d2b47a",
    "linen": "#d9cfbc", "linen_dk": "#a99f8c", "paper": "#e8dfcc",
    "grey": "#6b6259", "grey_lt": "#a39a8e",
}


def P(x, y, z):
    """World point -> screen (sx, sy)."""
    d = CAM_Z - z
    return (W / 2 + F * x / d, HORIZON - F * (y - EYE) / d)


def shade(hex_color, k):
    """k > 0 lighter, k < 0 darker (-1..1)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if k >= 0:
        r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + k)) for c in (r, g, b))
    return "#%02x%02x%02x" % (r, g, b)


def pts(points):
    return " ".join("%.1f,%.1f" % p for p in points)


class Room:
    def __init__(self):
        self.defs = []
        self.parts = []
        self.spots = {}

    # ----- raw svg -----
    def raw(self, s):
        self.parts.append(s)

    def poly(self, points, fill, stroke=C["ink"], sw=2.0, op=1.0, extra=""):
        o = ' opacity="%.2f"' % op if op < 1 else ""
        st = ' stroke="%s" stroke-width="%.1f" stroke-linejoin="round"' % (stroke, sw) if stroke else ""
        self.parts.append('<polygon points="%s" fill="%s"%s%s %s/>' % (pts(points), fill, st, o, extra))

    def quad3(self, a, b, c, d, fill, **kw):
        self.poly([P(*a), P(*b), P(*c), P(*d)], fill, **kw)

    def line3(self, a, b, color=C["ink"], sw=2.0, op=1.0):
        (x1, y1), (x2, y2) = P(*a), P(*b)
        self.parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                          % (x1, y1, x2, y2, color, sw, op))

    # ----- planes -----
    def wall_rect(self, x0, x1, y0, y1, fill, z=0.0, **kw):
        """Rectangle flat on a wall parallel to the back wall (z fixed)."""
        self.quad3((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), fill, **kw)

    def floor_rect(self, x0, x1, z0, z1, fill, y=0.0, **kw):
        self.quad3((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), fill, **kw)

    def floor_shadow(self, x0, x1, z0, z1, grow=0.15, op=0.35):
        self.floor_rect(x0 - grow, x1 + grow, z0, z1 + grow * 1.5, C["ink"], y=0.001, stroke=None, op=op)

    # ----- solids -----
    def box(self, x0, x1, y0, y1, z0, z1, color, sw=2.5, top=None, front=None, side=None):
        """A lit box: top lighter, front base colour, visible side darker."""
        top = top or shade(color, 0.22)
        front = front or color
        side = side or shade(color, -0.35)
        if x0 > 0:   # box right of camera: its left face shows
            self.quad3((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), side, sw=sw)
        if x1 < 0:   # box left of camera: its right face shows
            self.quad3((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0), side, sw=sw)
        if y1 < EYE:
            self.quad3((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), top, sw=sw)
        self.quad3((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), front, sw=sw)

    def legs(self, x0, x1, y1, z0, z1, color, t=0.07):
        for lx in (x0, x1 - t):
            for lz in (z0, z1 - t):
                self.box(lx, lx + t, 0, y1, lz, lz + t, color, sw=1.5)

    def ellipse_on_wall(self, x, y, rx, ry, fill, z=0.0, stroke=C["ink"], sw=2.0, op=1.0):
        (sx, sy) = P(x, y, z)
        k = F / (CAM_Z - z)
        st = ' stroke="%s" stroke-width="%.1f"' % (stroke, sw) if stroke else ""
        self.parts.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"%s opacity="%.2f"/>'
                          % (sx, sy, rx * k, ry * k, fill, st, op))

    # ----- click areas -----
    def spot(self, name, *world_points):
        """Remember the screen bbox of these world points as a click rect."""
        s = [P(*p) for p in world_points]
        xs, ys = [p[0] for p in s], [p[1] for p in s]
        self.spots[name] = [int(min(xs)), int(min(ys)), int(max(xs) - min(xs)), int(max(ys) - min(ys))]

    def save(self, path):
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
               "<defs>", *self.defs, "</defs>", *self.parts, "</svg>"]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(svg))
        for k, v in self.spots.items():
            print("%-12s rect %s" % (k, v))

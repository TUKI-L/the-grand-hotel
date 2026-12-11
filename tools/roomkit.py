import os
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
        self.polys = {}    # outline of each spot on screen (convex hull), for the hover highlight
        self.front_parts = []
        self._back_parts = None
        self.tag = None    # depth given to raw svg parts (inherits the last solid drawn)
        self.ztags = []    # parallel to parts: depth per part

    # ----- front layer: furniture drawn OVER the guests (saved as <room>_front.svg) -----
    def front(self):
        """Everything drawn after this goes on the front layer, until back()."""
        pass   # replaced by per-guest occluders (tools/layers + guests.py); kept so old scripts still run

    def back(self):
        pass

    # ----- raw svg -----
    def raw(self, s, z="inherit"):
        self.parts.append(s)
        self.ztags.append(self.tag if z == "inherit" else z)

    def poly(self, points, fill, stroke=C["ink"], sw=2.0, op=1.0, extra="", z="inherit"):
        o = ' opacity="%.2f"' % op if op < 1 else ""
        st = ' stroke="%s" stroke-width="%.1f" stroke-linejoin="round"' % (stroke, sw) if stroke else ""
        self.raw('<polygon points="%s" fill="%s"%s%s %s/>' % (pts(points), fill, st, o, extra), z)

    def quad3(self, a, b, c, d, fill, **kw):
        q = (a, b, c, d)
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        if max(ys) < 0.01 or min(ys) > 4.4 or (max(xs) - min(xs) < 0.001 and abs(xs[0]) >= 2.9):
            z = None      # floor, ceiling, side walls: never in front of a guest
        else:
            z = sum(p[2] for p in q) / 4
            self.tag = z
        self.poly([P(*a), P(*b), P(*c), P(*d)], fill, z=z, **kw)

    def line3(self, a, b, color=C["ink"], sw=2.0, op=1.0):
        (x1, y1), (x2, y2) = P(*a), P(*b)
        self.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                          % (x1, y1, x2, y2, color, sw, op), (a[2] + b[2]) / 2 if max(a[1], b[1]) > 0.01 else None)

    # ----- planes -----
    def wall_rect(self, x0, x1, y0, y1, fill, z=0.0, **kw):
        """Rectangle flat on a wall parallel to the back wall (z fixed)."""
        self.quad3((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), fill, **kw)

    def floor_rect(self, x0, x1, z0, z1, fill, y=0.0, **kw):
        self.quad3((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), fill, **kw)

    def floor_shadow(self, x0, x1, z0, z1, grow=0.15, op=0.35):
        """Soft shadow right under an object: a faint wide halo + a darker core on its footprint,
        so the object looks like it sits ON the floor (not lit from behind / hovering)."""
        g = min(grow, 0.15)
        self.floor_rect(x0 - g, x1 + g, z0 - g * 0.3, z1 + g, C["ink"], y=0.001, stroke=None, op=op * 0.45)
        self.floor_rect(x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02, C["ink"], y=0.0015, stroke=None, op=op * 0.75)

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
                # contact shadow where the foot touches the floor
                self.floor_rect(lx - t * 0.6, lx + t * 1.6, lz - t * 0.3, lz + t * 1.6, C["ink"], y=0.002, stroke=None, op=0.55)
                self.box(lx, lx + t, 0, y1, lz, lz + t, color, sw=1.5)

    def ellipse_on_wall(self, x, y, rx, ry, fill, z=0.0, stroke=C["ink"], sw=2.0, op=1.0):
        (sx, sy) = P(x, y, z)
        k = F / (CAM_Z - z)
        st = ' stroke="%s" stroke-width="%.1f"' % (stroke, sw) if stroke else ""
        self.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"%s opacity="%.2f"/>'
                          % (sx, sy, rx * k, ry * k, fill, st, op), z if z > 0.01 else None)

    # ----- click areas -----
    def spot(self, name, *world_points):
        """Remember the screen bbox of these world points as a click rect."""
        xs3 = [p[0] for p in world_points]; ys3 = [p[1] for p in world_points]; zs3 = [p[2] for p in world_points]
        s = [P(x, y, z) for x in (min(xs3), max(xs3)) for y in (min(ys3), max(ys3)) for z in (min(zs3), max(zs3))]
        xs, ys = [p[0] for p in s], [p[1] for p in s]
        x0, y0 = max(0, min(xs)), max(0, min(ys))
        x1, y1 = min(W, max(xs)), min(645, max(ys))   # keep clear of the inventory bar
        self.spots[name] = [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]
        self.polys[name] = [[round(min(max(px, 0), W)), round(min(max(py, 0), 645))] for px, py in _hull(s)]

    def save(self, path):
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
               "<defs>", *self.defs, "</defs>", *self.parts, "</svg>"]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(svg))
        fpath = path.replace(".svg", "_front.svg")
        if self.front_parts:
            with open(fpath, "w", encoding="utf-8") as f:
                f.write("\n".join(svg[:2] + self.defs + ["</defs>"] + self.front_parts + ["</svg>"]))
        elif os.path.exists(fpath):
            os.remove(fpath)
        for k, v in self.spots.items():
            print("%-12s rect %s" % (k, v))


def _hull(points):
    """Convex hull (monotone chain) of 2D points, counter-clockwise."""
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in points))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


# =====================================================================
# Shared building blocks. Room scripts should use these so every room
# looks like the same hotel.
# =====================================================================
RW, RH, RD = 5.0, 4.5, 7.0   # room half width, height, depth (defaults)


def _fleur_def(color, dot):
    return ('<g id="fleur" stroke="#1e1b18" stroke-width="0.8" stroke-linejoin="round">'
            '<path d="M0 -9 L5 0 L0 9 L-5 0 Z" fill="%s"/>'
            '<path d="M-5 0 C-11 -6 -13 3 -8 5 M5 0 C11 -6 13 3 8 5" fill="none"/>'
            '<circle cy="-12" r="1.6" fill="%s" stroke="none"/></g>' % (color, dot))


def shell(r, wall, wall_lt, wall_dk, floor, floor_lt=None, paper="damask",
          floor_kind="planks", dado=1.1, dado_color=None, ceiling=None, width=RW, height=RH):
    """Back wall, side walls, ceiling, floor, wallpaper, panelling, cornice.
    paper: damask | stripes | plain | tiles | brick | panels
    floor_kind: planks | tiles | stone | carpet
    """
    rw, rh = width, height
    dado_color = dado_color or C["wood_dk"]
    r.defs += [
        _fleur_def(wall_lt, C["brass"]),
        '<radialGradient id="glow"><stop offset="0%" stop-color="#f3d9a0" stop-opacity="0.45"/>'
        '<stop offset="100%" stop-color="#f3d9a0" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="coldglow"><stop offset="0%" stop-color="#b8d0e0" stop-opacity="0.35"/>'
        '<stop offset="100%" stop-color="#b8d0e0" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="55%" stop-color="#1e1b18" stop-opacity="0"/>'
        '<stop offset="100%" stop-color="#1e1b18" stop-opacity="0.65"/></radialGradient>',
    ]
    r.quad3((-rw, rh, 0), (rw, rh, 0), (rw, rh, RD), (-rw, rh, RD), ceiling or C["shadow"])
    r.quad3((-rw, 0, 0), (-rw, 0, RD), (-rw, rh, RD), (-rw, rh, 0), wall_dk)
    r.quad3((rw, 0, 0), (rw, 0, RD), (rw, rh, RD), (rw, rh, 0), wall_dk)
    r.wall_rect(-rw, rw, 0, rh, wall)
    top = rh - 0.25
    low = dado if dado else 0
    if paper in ("damask", "stripes"):
        x = -rw + 0.1
        while x < rw:
            r.wall_rect(x, x + 0.14, low, top, wall_lt, stroke=None, op=0.28)
            x += 0.45
        if paper == "damask":
            row, y = 0, low + 0.35
            while y < top - 0.15:
                x = -rw + 0.32 + (0.225 if row % 2 else 0)
                while x < rw - 0.1:
                    sx, sy = P(x, y, 0)
                    r.raw('<use xlink:href="#fleur" x="%.1f" y="%.1f" opacity="0.8"/>' % (sx, sy))
                    x += 0.45
                y += 0.38
                row += 1
        for side in (-rw, rw):
            z = 0.3
            while z < RD:
                r.line3((side, low, z), (side, top, z), wall, sw=5, op=0.6)
                z += 0.45
    elif paper in ("tiles", "brick"):
        step_y = 0.3 if paper == "tiles" else 0.18
        step_x = 0.3 if paper == "tiles" else 0.4
        y, row = low, 0
        while y < top:
            r.line3((-rw, y, 0), (rw, y, 0), wall_dk, sw=1.2, op=0.7)
            for side in (-rw, rw):
                r.line3((side, y, 0), (side, y, RD), wall, sw=1.2, op=0.6)
            x = -rw + ((step_x / 2) if (paper == "brick" and row % 2) else 0)
            while x < rw:
                r.line3((x, y, 0), (x, min(y + step_y, top), 0), wall_dk, sw=1.2, op=0.7)
                x += step_x
            y += step_y
            row += 1
    elif paper == "panels":
        x = -rw + 0.15
        while x < rw - 0.5:
            r.wall_rect(x, x + 0.9, low + 0.2, top - 0.2, shade(wall, 0.06), sw=1.5)
            r.line3((x, top - 0.2, 0), (x + 0.9, top - 0.2, 0), wall_lt, sw=1.5, op=0.5)
            x += 1.05
    if dado:
        r.wall_rect(-rw, rw, 0, dado, dado_color)
        px = -rw + 0.15
        while px < rw - 0.6:
            r.wall_rect(px, px + 0.95, 0.15, dado - 0.18, shade(dado_color, 0.08), sw=1.5)
            r.line3((px, dado - 0.18, 0), (px + 0.95, dado - 0.18, 0), C["wood_lt"], sw=1.5, op=0.5)
            px += 1.1
        for side in (-rw, rw):
            r.quad3((side, 0, 0), (side, 0, RD), (side, dado, RD), (side, dado, 0), shade(dado_color, -0.25))
            r.quad3((side, dado, 0), (side, dado, RD), (side, dado + 0.06, RD), (side, dado + 0.06, 0), C["wood"], sw=1.5)
        r.wall_rect(-rw, rw, dado, dado + 0.06, C["wood"], sw=1.5)
    r.wall_rect(-rw, rw, top, rh, C["linen_dk"])
    r.wall_rect(-rw, rw, top, top + 0.05, C["ink"], stroke=None, op=0.4)
    for side in (-rw, rw):
        r.quad3((side, top, 0), (side, top, RD), (side, rh, RD), (side, rh, 0), shade(C["linen_dk"], -0.3))
        r.quad3((side, 0, 0), (side, 0, 0.6), (side, rh, 0.6), (side, rh, 0), C["ink"], stroke=None, op=0.3)
    # floor
    floor_lt = floor_lt or shade(floor, 0.15)
    r.quad3((-rw, 0, 0), (rw, 0, 0), (rw, 0, RD), (-rw, 0, RD), floor)
    if floor_kind == "planks":
        x, i = -rw, 0
        while x <= rw:
            r.line3((x, 0, 0), (x, 0, RD), C["ink"], sw=1.5, op=0.55)
            z = 0.5 + (i * 0.7) % 1.6
            while z < RD:
                r.line3((x, 0, z), (x + 0.38, 0, z), C["ink"], sw=1.2, op=0.45)
                z += 2.1
            x += 0.38
            i += 1
    elif floor_kind in ("tiles", "stone"):
        s = 0.6 if floor_kind == "tiles" else 0.8
        zi = 0
        z = 0.0
        while z < RD:
            xi = 0
            x = -rw
            while x < rw:
                if floor_kind == "tiles" and (xi + zi) % 2 == 0:
                    r.floor_rect(x, min(x + s, rw), z, z + s, floor_lt, stroke=None)
                xi += 1
                x += s
            z += s
            zi += 1
        x = -rw
        while x <= rw:
            r.line3((x, 0, 0), (x, 0, RD), C["ink"], sw=1.2, op=0.5)
            x += s
        z = 0.0
        while z < RD:
            r.line3((-rw, 0, z), (rw, 0, z), C["ink"], sw=1.2, op=0.5)
            z += s
    r.quad3((-rw, 0, 0), (rw, 0, 0), (rw, 0, 0.12), (-rw, 0, 0.12), C["ink"], stroke=None, op=0.35)


def back_door(r, name, x0, x1, h=2.3, color=None, plate=None, z=0.0):
    """A panelled door in the back wall. Remembers its click rect under `name`."""
    color = color or C["wood_dk"]
    r.wall_rect(x0 - 0.12, x1 + 0.12, 0, h + 0.12, C["wood"], z=z)               # frame
    r.wall_rect(x0, x1, 0, h, color, z=z + 0.001)
    w = x1 - x0
    r.wall_rect(x0 + w * 0.15, x1 - w * 0.15, h * 0.55, h * 0.9, shade(color, 0.1), z=z + 0.002, sw=1.5)
    r.wall_rect(x0 + w * 0.15, x1 - w * 0.15, h * 0.1, h * 0.45, shade(color, 0.1), z=z + 0.002, sw=1.5)
    r.ellipse_on_wall(x1 - w * 0.12, h * 0.48, 0.05, 0.05, C["brass"], z=z + 0.003)
    if plate:
        r.wall_rect(x0 + w * 0.35, x1 - w * 0.35, h * 0.92, h * 0.98, C["brass"], z=z + 0.003, sw=1.2)
    r.spot(name, (x0 - 0.12, 0, z), (x1 + 0.12, h + 0.12, z))


def arch(r, name, x0, x1, h=2.5, z=0.0, inside=None):
    """An open doorway/arch in the back wall (dark inside)."""
    r.wall_rect(x0 - 0.15, x1 + 0.15, 0, h + 0.15, C["wood"], z=z)
    r.wall_rect(x0, x1, 0, h, inside or C["ink"], z=z + 0.001)
    r.wall_rect(x0, x1, 0, h, C["shadow"], z=z + 0.002, stroke=None, op=0.4)
    r.spot(name, (x0 - 0.15, 0, z), (x1 + 0.15, h + 0.15, z))


def side_door(r, name, side, z0, z1, h=2.3, color=None, width=RW):
    """A door on the left (side=-1) or right (side=1) wall, between depths z0..z1."""
    color = color or C["wood_dk"]
    x = side * width
    r.quad3((x, 0, z0 - 0.12), (x, 0, z1 + 0.12), (x, h + 0.12, z1 + 0.12), (x, h + 0.12, z0 - 0.12), C["wood"])
    r.quad3((x, 0, z0), (x, 0, z1), (x, h, z1), (x, h, z0), color)
    d = z1 - z0
    r.quad3((x, h * 0.55, z0 + d * 0.15), (x, h * 0.55, z1 - d * 0.15), (x, h * 0.9, z1 - d * 0.15), (x, h * 0.9, z0 + d * 0.15), shade(color, 0.1), sw=1.5)
    r.quad3((x, h * 0.1, z0 + d * 0.15), (x, h * 0.1, z1 - d * 0.15), (x, h * 0.45, z1 - d * 0.15), (x, h * 0.45, z0 + d * 0.15), shade(color, 0.1), sw=1.5)
    kx, ky = P(x, h * 0.48, z1 - d * 0.12)
    r.raw('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="#1e1b18" stroke-width="1.5"/>' % (kx, ky, C["brass"]))
    r.spot(name, (x, 0, z0 - 0.12), (x, h + 0.12, z1 + 0.12))


def rug(r, x0, x1, z0, z1, color=None, border=None):
    color, border = color or C["wine"], border or C["rose"]
    r.floor_rect(x0, x1, z0, z1, color)
    r.floor_rect(x0 + 0.15, x1 - 0.15, z0 + 0.12, z1 - 0.12, "none", stroke=border, sw=2.5)
    r.floor_rect(x0 + 0.35, x1 - 0.35, z0 + 0.28, z1 - 0.28, "none", stroke=C["brass"], sw=1.5, op=0.7)


def wall_lamp(r, x, y, z=0.0):
    """A small brass wall sconce with a warm glow."""
    r.wall_rect(x - 0.05, x + 0.05, y - 0.25, y, C["brass"], z=z)
    sx, sy = P(x, y, z)
    r.raw('<path d="M%.1f %.1f h24 l-6 -22 h-12 Z" fill="%s" stroke="#1e1b18" stroke-width="2" stroke-linejoin="round"/>' % (sx - 12, sy, C["linen"]))
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="130" ry="110" fill="url(#glow)"/>' % (sx, sy - 10))


def glow(r, x, y, z, rx=300, ry=230, cold=False):
    sx, sy = P(x, y, z)
    r.tag = None
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="%d" ry="%d" fill="url(#%s)"/>' % (sx, sy, rx, ry, "coldglow" if cold else "glow"))


def finish(r, path):
    """Vignette, then save. Also writes the click rects next to the svg as .rects.json."""
    import json
    r.back()
    r.raw('<rect width="1280" height="720" fill="url(#vig)"/>', None)
    r.save(path)
    lay = os.path.join(os.path.dirname(os.path.abspath(__file__)), "layers")
    os.makedirs(lay, exist_ok=True)
    with open(os.path.join(lay, os.path.basename(path).replace(".svg", ".json")), "w", encoding="utf-8") as f:
        json.dump({"defs": r.defs, "parts": [[z, p] for z, p in zip(r.ztags, r.parts) if z is not None]}, f)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rects")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, os.path.basename(path).replace(".svg", ".json")), "w", encoding="utf-8") as f:
        json.dump(r.spots, f, indent=1)
    pdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "polys")
    os.makedirs(pdir, exist_ok=True)
    with open(os.path.join(pdir, os.path.basename(path).replace(".svg", ".json")), "w", encoding="utf-8") as f:
        json.dump(r.polys, f)


def stairs(r, name, x0, x1, up=True, n=9, h=2.4, z=0.0):
    """An arch in the back wall with steps going up (or down) into the dark."""
    r.wall_rect(x0 - 0.15, x1 + 0.15, 0, h + 0.15, C["wood"], z=z)
    r.wall_rect(x0, x1, 0, h, C["ink"], z=z + 0.001)
    cid = "clip_" + name
    r.defs.append('<clipPath id="%s"><polygon points="%s"/></clipPath>' % (cid, pts([P(x0, 0, z), P(x1, 0, z), P(x1, h, z), P(x0, h, z)])))
    r.raw('<g clip-path="url(#%s)">' % cid)
    step_h, step_d = 0.22, 0.32
    for i in range(n - 1, -1, -1):
        col = C["wood_lt"] if i % 2 else C["wood"]
        if up:
            r.box(x0, x1, 0, step_h * (i + 1), z - step_d * (i + 1), z - step_d * i, col, sw=1.2)
        else:
            r.box(x0, x1, -step_h * (i + 1) - 1, -step_h * i, z - step_d * (i + 1), z - step_d * i, col, sw=1.2)
    if not up:   # a banister sloping down into the dark, so it reads as "stairs down"
        for k in range(7):
            t = k / 6.0
            bx = x0 + 0.15 + t * (x1 - x0 - 0.3)
            r.line3((bx, 1.0 - t * 0.9, z - 0.05), (bx, 0.0 - t * 0.9, z - 0.05), C["wood_lt"], sw=3)
        r.line3((x0 + 0.1, 1.05, z - 0.05), (x1 - 0.1, 0.1, z - 0.05), C["wood_lt"], sw=7)
    r.raw('</g>')
    r.wall_rect(x0, x1, 0, h, C["ink"], z=z + 0.002, stroke=None, op=0.35)
    r.spot(name, (x0 - 0.15, 0, z), (x1 + 0.15, h + 0.15, z))


def lift_door(r, name, x0, x1, h=2.5, z=0.0, needle=0.3):
    """The old lift seen from outside: brass frame, warm cabin behind a folding
    scissor gate, a half-moon floor dial above and a call button beside it.
    needle: 0..1, where the dial's hand points (B..2)."""
    w = x1 - x0
    # frame and the dial above it
    r.wall_rect(x0 - 0.18, x1 + 0.18, 0, h + 0.18, C["brass"], z=z, sw=2.5)
    r.wall_rect(x0 - 0.1, x1 + 0.1, 0, h + 0.1, shade(C["brass"], -0.3), z=z + 0.001, sw=1.5)
    cx, cy = P((x0 + x1) / 2, h + 0.3, z + 0.002)
    k = F / (CAM_Z - z)
    rr = 0.42 * k
    r.raw('<path d="M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 Z" fill="%s" stroke="#1e1b18" stroke-width="2.5"/>' % (cx - rr, cy, rr, rr, 2 * rr, C["brass"]))
    r.raw('<path d="M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 Z" fill="%s" stroke="#1e1b18" stroke-width="1.5"/>' % (cx - rr * 0.8, cy, rr * 0.8, rr * 0.8, 1.6 * rr, C["paper"]))
    for i in range(4):   # four floor ticks
        a = math.pi * (1 - (i + 0.5) / 4)
        r.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1e1b18" stroke-width="2"/>'
              % (cx + math.cos(a) * rr * 0.6, cy - math.sin(a) * rr * 0.6, cx + math.cos(a) * rr * 0.75, cy - math.sin(a) * rr * 0.75))
    a = math.pi * (1 - (needle * 0.75 + 0.125))
    r.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3" stroke-linecap="round"/>'
          % (cx, cy, cx + math.cos(a) * rr * 0.65, cy - math.sin(a) * rr * 0.65, C["wine"]))
    r.raw('<circle cx="%.1f" cy="%.1f" r="3" fill="#1e1b18"/>' % (cx, cy))
    # the cabin behind: dark, warm light from above, its back wall and floor
    cid = "clip_lift_" + name
    r.defs.append('<clipPath id="%s"><polygon points="%s"/></clipPath>' % (cid, pts([P(x0, 0, z), P(x1, 0, z), P(x1, h, z), P(x0, h, z)])))
    r.raw('<g clip-path="url(#%s)">' % cid)
    r.wall_rect(x0, x1, 0, h, C["shadow"], z=z + 0.003, stroke=None)
    d = -1.3   # cabin depth, behind the wall
    r.quad3((x0, 0, z), (x1, 0, z), (x1, 0, z + d), (x0, 0, z + d), C["wood_dk"])
    r.wall_rect(x0 + 0.05, x1 - 0.05, 0, h, C["wood"], z=z + d, sw=1.5)
    r.wall_rect(x0 + 0.2, x1 - 0.2, 0.9, h - 0.4, shade(C["wood"], 0.1), z=z + d, sw=1.2)
    gx, gy = P((x0 + x1) / 2, h - 0.15, z + d / 2)
    r.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="url(#glow)"/>' % (gx, gy + 30, w * k * 0.8, h * k * 0.5))
    r.raw('</g>')
    # folding scissor gate across the opening
    bars = 6
    for i in range(bars + 1):
        bx = x0 + w * i / bars
        r.line3((bx, 0.02, z + 0.01), (bx, h - 0.02, z + 0.01), C["brass_lt"], sw=2.5)
    for j in range(5):
        y0, y1 = h * j / 5, h * (j + 1) / 5
        for i in range(bars):
            a, b = x0 + w * i / bars, x0 + w * (i + 1) / bars
            r.line3((a, y0, z + 0.01), (b, y1, z + 0.01), C["brass"], sw=1.8)
            r.line3((b, y0, z + 0.01), (a, y1, z + 0.01), C["brass"], sw=1.8)
    r.line3((x0, h - 0.02, z + 0.01), (x1, h - 0.02, z + 0.01), C["brass_lt"], sw=4)
    r.line3((x0, 0.03, z + 0.01), (x1, 0.03, z + 0.01), C["brass_lt"], sw=4)
    # call button plate
    r.wall_rect(x1 + 0.28, x1 + 0.42, 1.15, 1.5, C["brass"], z=z + 0.002, sw=1.5)
    r.ellipse_on_wall(x1 + 0.35, 1.32, 0.04, 0.04, C["wine"], z=z + 0.003, sw=1)
    r.spot(name, (x0 - 0.18, 0, z), (x1 + 0.18, h + 0.72, z))

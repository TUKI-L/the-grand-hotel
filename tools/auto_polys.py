"""Hover outlines for hand-placed spots (rects in scripts/rooms.gd, not made by r.spot in a room script).
Takes the drawn parts of the room (tools/layers/<room>.json) that sit inside the spot's rect, and wraps
them in a convex hull. Writes tools/polys_auto/<room>.json; build_rects.py merges it (room-script polys win).
Run: python tools/auto_polys.py   (after the room scripts, before build_rects.py)"""
import glob, json, math, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from roomkit import _hull

NUM = re.compile(r'(-?\d+\.?\d*)[ ,](-?\d+\.?\d*)')


def spots_by_room():
    src = open(os.path.join(here, "..", "scripts", "rooms.gd"), encoding="utf-8").read()
    src = src[src.index("const DATA"):]
    out, cur = {}, None
    for line in src.splitlines():
        m = re.match(r'^\t"([a-z_0-9]+)": \{', line)
        if m:
            cur = m.group(1)
            art = re.search(r'"art": "([a-z_0-9]+)"', line)
            out.setdefault(cur, {"art": art.group(1) if art else cur, "spots": {}})
            continue
        for lab, rc in re.findall(r'\{"label": "([^"]+)", "rect": \[([^\]]+)\]', line):
            if cur:
                out[cur]["spots"].setdefault(lab, [float(v) for v in rc.split(",")])
    return out


def parts(art):
    f = os.path.join(here, "layers", art + ".json")
    if not os.path.exists(f):
        return []
    res = []
    for z, p in json.load(open(f, encoding="utf-8"))["parts"]:
        if 'opacity="0.' in p:
            continue
        if p.startswith("<polygon"):
            pts = [(float(a), float(b)) for a, b in NUM.findall(re.search(r'points="([^"]+)"', p).group(1))]
        elif p.startswith("<ellipse") or p.startswith("<circle"):
            g = lambda k: float(re.search(r'\b%s="(-?[\d.]+)"' % k, p).group(1)) if re.search(r'\b%s="' % k, p) else None
            cx, cy = g("cx"), g("cy")
            rx = g("rx") if g("rx") is not None else g("r")
            ry = g("ry") if g("ry") is not None else rx
            if None in (cx, cy, rx, ry):
                continue
            pts = [(cx + rx * math.cos(a * math.pi / 8), cy + ry * math.sin(a * math.pi / 8)) for a in range(16)]
        else:
            continue
        if len(pts) >= 3:
            res.append((z, pts))
    return res


def inside_share(pts, x, y, w, h):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    ix = max(0, min(bx1, x + w) - max(bx0, x))
    iy = max(0, min(by1, y + h) - max(by0, y))
    area = max((bx1 - bx0) * (by1 - by0), 1)
    return ix * iy / area, area


def shape(rc, room_parts):
    x, y, w, h = rc
    near = []
    for z, pts in room_parts:
        share, area = inside_share(pts, x, y, w, h)
        if share >= 0.8 and area < 0.9 * w * h:
            near.append((z, pts))
    # things standing out from the back wall: prefer parts in front of it (drops wallpaper and panels)
    front = [n for n in near if n[0] > 0.02]
    use = front if len(front) >= 2 else near
    pts = [p for _, ps in use for p in ps]
    if len(pts) < 3:
        return None
    hull = _hull(pts)
    xs, ys = [p[0] for p in hull], [p[1] for p in hull]
    if (max(xs) - min(xs)) * (max(ys) - min(ys)) < 0.15 * w * h:
        return None   # found only a speck: the rect is probably about something else
    return [[round(px), round(py)] for px, py in hull]


os.makedirs(os.path.join(here, "polys_auto"), exist_ok=True)
for room, d in spots_by_room().items():
    ps = parts(d["art"])
    have = {}
    pf = os.path.join(here, "polys", d["art"] + ".json")
    if os.path.exists(pf) and d["art"] == room:
        have = json.load(open(pf, encoding="utf-8"))
    out = {}
    for lab, rc in d["spots"].items():
        if lab in have:
            continue
        s = shape(rc, ps)
        if s:
            out[lab] = s
    json.dump(out, open(os.path.join(here, "polys_auto", room + ".json"), "w", encoding="utf-8"))
    print("%-16s %d auto outlines" % (room, len(out)))

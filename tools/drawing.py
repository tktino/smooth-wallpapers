"""Draws the icons in icons/drawings.json, as the launcher does. The check and the sheets use it.

A drawing is made of layers on 108 by 108 units. A layer names its role (a body, b second, c accent, w light, d deep and so on), a look gives the roles their colors.
"""
import math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE, OVER = 108, 3                                     # units, and how much finer a shape is cut before it is made small
NIGHT, WHITE = (7, 12, 30), (255, 255, 255)             # the rim on a light and on a dark ground
PART = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
HEX = re.compile(r"#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
TILE = "M54 2C94 2 106 14 106 54S94 106 54 106 2 94 2 54 14 2 54 2Z"     # the tile on the sheets; the launcher cuts it to the outline that a person chose


def words(d):
    """The letters and numbers of a path. The two marks of an arc may stand together with what follows."""
    out, at, arc, n = [], 0, False, 0
    while at < len(d):
        ch = d[at]
        if ch in " ,\n":
            at += 1
        elif arc and n % 7 in (3, 4) and not ch.isalpha():
            if ch not in "01":
                raise ValueError(f"path at {at}")
            out.append(float(ch)); at += 1; n += 1
        else:
            m = PART.match(d, at)
            if not m:
                raise ValueError(f"path at {at}")
            if m[0].isalpha():
                out.append(m[0]); arc, n = m[0] in "Aa", 0
            else:
                out.append(float(m[0])); n += 1
            at = m.end()
    return out


def curve(p, n=14):
    t = np.linspace(0, 1, n + 1)[1:, None]
    p = [np.array(q, float) for q in p]
    if len(p) == 3:
        return ((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2]).tolist()
    return ((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]).tolist()


def bow(a, b, rx, ry, turn, big, way):
    """A piece of an ellipse from a to b."""
    rx, ry = abs(rx), abs(ry)
    if a == b:
        return []
    if not rx or not ry:
        return [b]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    dx, dy = (a[0] - b[0]) / 2, (a[1] - b[1]) / 2
    u, v = c * dx + s * dy, c * dy - s * dx
    g = (u / rx) ** 2 + (v / ry) ** 2
    if g > 1:
        rx, ry = rx * math.sqrt(g), ry * math.sqrt(g)
    q = math.sqrt(max(0, (rx * ry) ** 2 / ((rx * v) ** 2 + (ry * u) ** 2) - 1)) * (-1 if big == way else 1)
    e, f = q * rx * v / ry, -q * ry * u / rx
    start, end = math.atan2((v - f) / ry, (u - e) / rx), math.atan2((-v - f) / ry, (-u - e) / rx)
    by = (end - start) % (2 * math.pi) if way else -((start - end) % (2 * math.pi))
    n = max(2, round(abs(by) * 10))
    mx, my = c * e - s * f + (a[0] + b[0]) / 2, s * e + c * f + (a[1] + b[1]) / 2
    return [[mx + c * rx * math.cos(t) - s * ry * math.sin(t), my + s * rx * math.cos(t) + c * ry * math.sin(t)] for t in (start + by * i / n for i in range(1, n))] + [list(b)]


def trace(d):
    """A path as lists of points, each with whether it is closed. All letters, large and small."""
    w, i, out = words(d), 0, []
    x = y = sx = sy = 0.0
    cmd, last, near = None, "", None
    need = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
    while i < len(w):
        if isinstance(w[i], str):
            cmd = w[i]; i += 1
        elif cmd is None or cmd in "Zz":
            raise ValueError("a path begins with a letter")
        u = cmd.upper(); v = w[i:i + need[u]]; i += need[u]
        if len(v) < need[u] or any(isinstance(q, str) for q in v):
            raise ValueError(f"path: too few numbers after {cmd}")
        ox, oy = (x, y) if cmd.islower() else (0, 0)
        if u == "M":
            x, y = sx, sy = ox + v[0], oy + v[1]
            out.append([[[x, y]], False]); cmd = "l" if cmd == "m" else "L"
        elif not out:
            raise ValueError("a path begins with M")
        elif u == "Z":
            out[-1][1] = True; x, y = sx, sy
        else:
            if out[-1][1]:                              # goes on after a z
                out.append([[[x, y]], False])
            to = out[-1][0]
            if u in "LHV":
                x, y = (ox + v[0], oy + v[1]) if u == "L" else (ox + v[0], y) if u == "H" else (x, oy + v[0])
                to.append([x, y])
            elif u == "A":
                z = [ox + v[5], oy + v[6]]; to += bow([x, y], z, v[0], v[1], v[2], v[3] != 0, v[4] != 0); x, y = z
            else:
                p = [[ox + v[k], oy + v[k + 1]] for k in range(0, len(v), 2)]
                if u in "ST":
                    p = [[2 * x - near[0], 2 * y - near[1]] if last in ("CS" if u == "S" else "QT") else [x, y]] + p
                near = p[-2]; to += curve([[x, y]] + p); x, y = p[-1]
        last = u
    return out


def shape(o):
    if "circle" in o:
        x, y, r = o["circle"]
        return [[[[x + r * math.cos(t), y + r * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 73)[:-1]], True]]
    if "rect" in o:
        x, y, w, h, q = (o["rect"] + [0])[:5]; q = min(q, w / 2, h / 2)
        return trace(f"M{x+q} {y}h{w-2*q}a{q} {q} 0 0 1 {q} {q}v{h-2*q}a{q} {q} 0 0 1 {-q} {q}h{2*q-w}a{q} {q} 0 0 1 {-q} {-q}v{2*q-h}a{q} {q} 0 0 1 {q} {-q}z")
    return trace(o["path"])


def rgba(v):
    v = [v] if isinstance(v, str) else v
    if not 1 <= len(v) <= 2 or not all(HEX.match(c) for c in v):
        raise ValueError(f"no color: {v}")
    f = [[int(c[k:k + 2], 16) if k < len(c) else 255 for k in (1, 3, 5, 7)] for c in v]
    return np.array([f[0], f[-1]], np.float32) / 255


class Drawings:
    def __init__(self, o):
        if o["format"] != 1:
            raise ValueError("format has to be 1")
        self.o, self.jobs, self.looks = o, o["jobs"], o["looks"]

    def color(self, role, job, look):
        """The look for this job, then the job, then the look for all, then what is the same everywhere."""
        if role.startswith("#"):
            return rgba(role)
        for q in (self.looks[look].get("jobs", {}).get(job, {}), self.jobs[job], self.looks[look], self.o):
            if role in q.get("colors", {}):
                return rgba(q["colors"][role])
        raise ValueError(f"{job}: no color for {role} in {look}")

    def plate(self, job, look):
        own, all_ = self.looks[look].get("jobs", {}).get(job, {}).get("plate"), self.looks[look].get("plate")
        return rgba(own or (all_ if isinstance(all_, (list, str)) else None)) if own or isinstance(all_, (list, str)) else self.color("a", job, look)

    def icon(self, job, look, px, dark=False, shades=True, parts=False):
        """One icon with a clear ground. [dark] is the ground it will stand on. With [parts] the tile (or None) and the thing alone."""
        l = self.looks[look]; tiled = bool(l.get("plate")); k = px / SIZE
        z = k * .66 if tiled else k
        m = np.array([[z, 0, px / 2 - 54 * z], [0, z, px / 2 - 54 * z], [0, 0, 1]])
        thing = np.zeros((px, px, 4), np.float32)       # colors times how solid they are
        for x in self.jobs[job]["layers"]:
            thing = self._layer(thing, x, job, look, m, 1, shades)
        if l.get("rim"):
            flat = np.zeros_like(thing)
            for x in self.jobs[job]["layers"]:
                flat = self._layer(flat, x, job, look, m, 1, False)
            r = max(l["rim"] * k - .3, .3); a = flat[..., 3]; wide = a * 0
            for i in range(16):
                wide = 1 - (1 - wide) * (1 - moved(a, r * math.cos(i * math.pi / 8), r * math.sin(i * math.pi / 8)))
            c, s = (WHITE, .8) if dark else (NIGHT, .85)
            thing = over(solid(wide * s, np.array(c, np.float32) / 255), thing)
        tile = None
        if tiled:
            cut = np.array([[k, 0, 0], [0, k, 0], [0, 0, 1]]); p = trace(TILE); a = fill(p, cut, px)
            tile = paint(a, self.plate(job, look), p, cut)
            if l.get("shine"):
                y = (np.arange(px, dtype=np.float32) + .5)[:, None] / px
                s = np.where(y < .5, .07 * (1 - 2 * y), .1 * (2 * y - 1)); tile = over(tile, solid(a * s, (y < .5).astype(np.float32)[..., None] * np.ones(3, np.float32)))
        return (tile, thing) if parts else picture(thing if tile is None else over(tile, thing))

    def _layer(self, to, x, job, look, m, at, shades):
        px = to.shape[0]
        dx, dy = x.get("move", (0, 0)); m = m @ np.array([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
        if "turn" in x:
            t, cx, cy = x["turn"]; c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
            m = m @ np.array([[c, -s, cx - c * cx + s * cy], [s, c, cy - s * cx - c * cy], [0, 0, 1]])
        if "size" in x:
            m = m @ np.array([[x["size"], 0, 54 - 54 * x["size"]], [0, x["size"], 54 - 54 * x["size"]], [0, 0, 1]])
        new = np.zeros_like(to)
        if "group" in x:
            for i in x["group"]:
                new = self._layer(new, i, job, look, m, at, shades)
        else:
            p = shape(x)
            if "fill" in x:
                new = over(new, paint(fill(p, m, px), self.color(x["fill"], job, look), p, m))
            if "line" in x:
                new = over(new, paint(stroke(p, x["width"], m, px), self.color(x["line"], job, look), p, m))
            if "fill" not in x and "line" not in x:
                raise ValueError(f"{job}: a layer without a color")
        if "clip" in x:
            new = new * fill(trace(x["clip"]), m, px)[..., None]
        new = new * x.get("solid", 1)
        if x.get("shadow") and shades:
            k = math.hypot(m[0, 0], m[1, 0])
            soft = np.asarray(Image.fromarray((new[..., 3] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5 * k)), np.float32) / 255
            to = over(to, solid(moved(soft, 0, 2.5 * k) * .3, np.array(NIGHT, np.float32) / 255))
        return over(to, new)


def solid(a, c):
    return np.concatenate([a[..., None] * c, a[..., None]], -1).astype(np.float32)


def over(a, b):
    return b + a * (1 - b[..., 3:])


def moved(a, x, y):
    im = Image.fromarray(a.astype(np.float32))
    return np.asarray(im.transform(im.size, Image.AFFINE, (1, 0, -x, 0, 1, -y), Image.BILINEAR))


def spots(p, m, k):
    q = np.array(p, float) @ m[:2, :2].T + m[:2, 2]
    return [tuple(v) for v in (q * k).tolist()]


def small(im, px):
    return np.asarray(im.resize((px, px), Image.BOX), np.float32) / 255


def fill(p, m, px):
    """What lies inside, by the way the lines run around it, as the web does it."""
    n = px * OVER; turns = None
    for q, _ in p:
        if len(q) < 3:
            continue
        s = spots(q, m, OVER); x = np.array(s); way = np.sum(x[:, 0] * np.roll(x[:, 1], -1) - np.roll(x[:, 0], -1) * x[:, 1])
        im = Image.new("L", (n, n)); ImageDraw.Draw(im).polygon(s, fill=255)
        if len(p) == 1:
            return small(im, px)
        turns = (0 if turns is None else turns) + (np.asarray(im) > 0).astype(np.int8) * (1 if way > 0 else -1)
    return np.zeros((px, px), np.float32) if turns is None else small(Image.fromarray(((turns != 0) * 255).astype(np.uint8)), px)


def stroke(p, width, m, px):
    n = px * OVER; im = Image.new("L", (n, n)); d = ImageDraw.Draw(im); w = width * math.hypot(m[0, 0], m[1, 0]) * OVER; r = w / 2
    for q, closed in p:
        s = spots(q + q[:1] if closed else q, m, OVER)
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            l = math.hypot(x1 - x0, y1 - y0)
            if l:
                a, b = (y1 - y0) / l * r, (x0 - x1) / l * r
                d.polygon([(x0 + a, y0 + b), (x1 + a, y1 + b), (x1 - a, y1 - b), (x0 - a, y0 - b)], fill=255)
        for x, y in s:
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return small(im, px)


def paint(a, c, p, m):
    """A gradient over the box of the shape, from the upper left to the lower right."""
    px = a.shape[0]; q = np.array([v for s, _ in p for v in s]); lo, hi = q.min(0), q.max(0); w, h = np.maximum(hi - lo, .01)
    i = np.linalg.inv(m); y, x = np.mgrid[0:px, 0:px].astype(np.float32) + .5
    u, v = (i[0, 0] * x + i[0, 1] * y + i[0, 2] - lo[0]) / w, (i[1, 0] * x + i[1, 1] * y + i[1, 2] - lo[1]) / h
    t = np.clip(((u - .2) * .5 + v) / 1.25, 0, 1)[..., None].astype(np.float32)
    f = c[0] * (1 - t) + c[1] * t
    return np.concatenate([f[..., :3] * f[..., 3:], f[..., 3:]], -1) * a[..., None]


def picture(q):
    a = np.maximum(q[..., 3:], 1e-6)
    return Image.fromarray((np.concatenate([np.clip(q[..., :3] / a, 0, 1), q[..., 3:]], -1) * 255 + .5).astype(np.uint8))

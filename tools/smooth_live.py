"""Draws a Smooth live wallpaper at one moment. The reference for docs/FORMAT.md: same file, size and time, same picture."""
import functools, json, math, re
from PIL import Image, ImageDraw, ImageColor

BASE_W, BASE_H, PAD = 360.0, 780.0, 24.0


def i32(n):
    n &= 0xFFFFFFFF
    return n - (1 << 32) if n & 0x80000000 else n


def rnd(seed, i, k):
    """0 up to 1, the same on every device: 32 bit whole numbers that wrap around."""
    h = i32(seed * 374761393 + i * 668265263 + k * 1274126177)
    h = i32(i32(h ^ ((h & 0xFFFFFFFF) >> 13)) * 1274126177)
    h ^= (h & 0xFFFFFFFF) >> 16
    return (h & 0xFFFFFF) / 16777216.0


def near(v):
    """The nearest whole number, halves upward, the way Android rounds."""
    return math.floor(v + 0.5)


def frac(v):
    return v - math.floor(v)


def pick(pair, r):
    return pair[0] + (pair[1] - pair[0]) * r


def rgba(c, alpha=1.0):
    r, g, b, a = (ImageColor.getrgb(c) + (255,))[:4]
    return r, g, b, max(0, min(255, round(a * alpha)))


def moved(layer, t):
    """Where the layer's moves have taken it: x and y in units, scale, turn in degrees, alpha."""
    now = {"x": 0.0, "y": 0.0, "scale": 1.0, "turn": 0.0, "alpha": float(layer.get("alpha", 1))}
    for m in layer.get("moves", []):
        p = frac(t / m["every"] + m.get("phase", 0))
        keys = m["keys"]
        v = keys[-1][1]
        for (a, x), (b, y) in zip(keys, keys[1:]):
            if a <= p < b:
                f = (p - a) / (b - a)
                ease = m.get("ease", "smooth")
                f = 0 if ease == "step" else f if ease == "line" else f * f * (3 - 2 * f)
                v = x + (y - x) * f
                break
        if m["what"] in ("scale", "alpha"):
            now[m["what"]] *= v
        else:
            now[m["what"]] += v
    return now


def sprite(rows, colors):
    return decoded(tuple(rows), tuple(colors.items())).copy()


@functools.lru_cache(512)
def decoded(rows, colors):
    colors = dict(colors)
    im = Image.new("RGBA", (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in colors:
                im.putpixel((x, y), rgba(colors[c]))
    return im


@functools.lru_cache(4096)
def outline(d):
    """The shapes of a path as lists of points. M L H V C Q Z, capital letters only."""
    parts = re.findall(r"[MLHVCQZ]|-?\d*\.?\d+", d)
    shapes, pts, i, cmd = [], [], 0, None
    x = y = 0.0

    def num():
        nonlocal i
        i += 1
        return float(parts[i - 1])

    while i < len(parts):
        if parts[i].isalpha():
            cmd = parts[i]
            i += 1
        if cmd == "Z":
            if pts:
                shapes.append((pts, True))
                pts = []
        elif cmd == "M":
            if pts:
                shapes.append((pts, False))
            x, y = num(), num()
            pts, cmd = [(x, y)], "L"
        elif cmd in "LHV":
            x, y = (num(), num()) if cmd == "L" else (num(), y) if cmd == "H" else (x, num())
            pts.append((x, y))
        else:
            c = [(x, y)] + [(num(), num()) for _ in range(3 if cmd == "C" else 2)]
            for s in range(1, 25):
                f = s / 24
                q = c
                while len(q) > 1:
                    q = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(q, q[1:])]
                pts.append(q[0])
            x, y = c[-1]
    if pts:
        shapes.append((pts, False))
    return shapes


class Live:
    def __init__(self, source):
        self.o = json.load(open(source)) if not isinstance(source, dict) else source

    @property
    def still(self):
        return self.o.get("still", 0)

    @functools.cached_property
    def dot(self):
        """The dot of this picture, in units: the smallest `cell` that carries a twentieth or more of all its pixels. None: it has no pixels."""
        much = {}
        for n in self.o["layers"]:
            if n["kind"] == "pixels":
                much[n["cell"]] = much.get(n["cell"], 0) + sum(c in n["colors"] for r in n["rows"] for c in r)
        return min((c for c, k in much.items() if k * 20 >= sum(much.values()) and k), default=None)

    whole = False                                                # True for weather looks: they have no border to spare, so nothing may be left bare

    def size(self, side):
        """Screen pixels for one dot where the shorter side has `side` of them: rather a little nearer than wider than the picture was painted. 0: too small to be seen as dots."""
        k = (self.dot or 0) * side / BASE_W
        return 0 if k < 1.5 else math.ceil(k - (0.001 if self.whole else 0.25))

    def dots(self, w, h, t, front=None):
        """The picture the way pixel art has to look: drawn with one pixel for a dot, then enlarged by a whole number."""
        k = self.size(min(w, h))
        if not k:
            return self.draw(w, h, t, front)
        im = self.draw(math.ceil(w / k), math.ceil(h / k), t, front, 1 / self.dot)
        return im.resize((im.width * k, im.height * k), Image.NEAREST).crop((0, 0, w, h))

    def draw(self, w, h, t, front=None, u=None):
        """u: pixels for one unit, when it is not the window that decides. Shapes have hard edges then.
        front: None for everything, False for what lies behind the clock, True for what stands before it."""
        im = Image.new("RGBA", (w, h))
        self.hard = u is not None
        if front is not True:
            self._ground(im)
        for n in self.o["layers"]:
            if front is None or front == (n.get("depth", 0) > self.o.get("clock", 0.5)):
                getattr(self, "_" + n["kind"])(im, n, t, u or min(w, h) / BASE_W)
        return im

    def _ground(self, im):
        g = self.o["ground"]
        cols = [rgba(c) for c in g["colors"]]
        at = g.get("at") or [i / max(1, len(cols) - 1) for i in range(len(cols))]
        d = ImageDraw.Draw(im)
        for y in range(im.height):
            p = (y + 0.5) / im.height
            c = cols[0] if p <= at[0] else cols[-1]
            for i in range(len(cols) - 1):
                if at[i] < p <= at[i + 1]:
                    f = (p - at[i]) / (at[i + 1] - at[i])
                    c = tuple(round(a + (b - a) * f) for a, b in zip(cols[i], cols[i + 1]))
            d.line([(0, y), (im.width, y)], fill=c)

    def _put(self, im, s, cx, cy, cell, u, alpha, turn=0.0):
        """A small picture, every pixel of it cell units wide, with its middle at (cx, cy)."""
        w, h = max(1, near(s.width * cell * u)), max(1, near(s.height * cell * u))
        q = s.resize((w, h), Image.NEAREST)
        if turn:
            q = q.rotate(-turn, Image.NEAREST, expand=True)
        if alpha < 0.999:
            q.putalpha(q.getchannel("A").point(lambda a: round(a * max(0, alpha))))
        x, y = near(cx * u - q.width / 2), near(cy * u - q.height / 2)
        if -q.width < x < im.width and -q.height < y < im.height:
            box = (max(0, -x), max(0, -y), min(q.width, im.width - x), min(q.height, im.height - y))
            im.alpha_composite(q.crop(box), (max(0, x), max(0, y)))

    def _place(self, im, n, u, m):
        at, off = n.get("at", [0.5, 0.5]), n.get("off", [0, 0])
        return im.width / u * at[0] + off[0] + m["x"], im.height / u * at[1] + off[1] + m["y"]

    def _pixels(self, im, n, t, u):
        m = moved(n, t)
        if m["alpha"] <= 0.004:
            return
        s, cell = sprite(n["rows"], n["colors"]), n["cell"] * m["scale"]
        x, y = self._place(im, n, u, m)
        hold = n.get("hold", [0.5, 0.5])
        x += (0.5 - hold[0]) * s.width * cell
        y += (0.5 - hold[1]) * s.height * cell
        if n.get("tile"):
            step, wide = s.width * cell, im.width / u
            x -= math.ceil((x + step / 2) / step) * step
            while x - step / 2 < wide:
                self._put(im, s, x, y, cell, u, m["alpha"])
                x += step
        else:
            self._put(im, s, x, y, cell, u, m["alpha"], m["turn"])

    def _path(self, im, n, t, u):
        m = moved(n, t)
        if m["alpha"] <= 0.004:
            return
        x, y = self._place(im, n, u, m)
        spots = [x]
        if n.get("tile"):
            step, wide = n["tile"], im.width / u
            x -= math.ceil(x / step) * step + step
            spots = []
            while x - step < wide:
                spots.append(x)
                x += step
        z = 3
        c, s = math.cos(math.radians(m["turn"])) * m["scale"], math.sin(math.radians(m["turn"])) * m["scale"]
        shapes = [(p, shut) for pts, shut in outline(n["d"]) for p in [[((a * c - b * s) * u * z, (y + a * s + b * c) * u * z) for a, b in pts]]]
        pen = n.get("width", 1) * m["scale"] * u * z if n.get("stroke") else 0
        # Only the part of the window that the shape touches.
        big, all_ = pen / 2 + z, []
        for ox in spots:
            for p, shut in shapes:
                q = [(a + ox * u * z, b) for a, b in p]
                x0, y0, x1, y1 = min(a for a, _ in q) - big, min(b for _, b in q) - big, max(a for a, _ in q) + big, max(b for _, b in q) + big
                if x1 > 0 and y1 > 0 and x0 < im.width * z and y0 < im.height * z:
                    all_.append((q, shut, x0, y0, x1, y1))
        if not all_:
            return
        X0, Y0 = max(0, math.floor(min(e[2] for e in all_) / z)), max(0, math.floor(min(e[3] for e in all_) / z))
        X1, Y1 = min(im.width, math.ceil(max(e[4] for e in all_) / z)), min(im.height, math.ceil(max(e[5] for e in all_) / z))
        mask = Image.new("L", ((X1 - X0) * z, (Y1 - Y0) * z))
        line = Image.new("L", mask.size) if pen else None
        fill, d = ImageDraw.Draw(mask), ImageDraw.Draw(line) if line else None
        for q, shut, *_ in all_:
            p = [(a - X0 * z, b - Y0 * z) for a, b in q]
            if n.get("fill") and len(p) > 2:
                fill.polygon(p, fill=255)
            if line:
                d.line(p + p[:1] if shut else p, fill=255, width=max(1, round(pen)), joint="curve")
                for e in p:
                    d.ellipse([e[0] - pen / 2, e[1] - pen / 2, e[0] + pen / 2, e[1] + pen / 2], fill=255)
        size = (X1 - X0, Y1 - Y0)
        for k, a in (("fill", mask), ("stroke", line)):
            if a and n.get(k):
                col = rgba(n[k], m["alpha"])
                q = Image.new("RGBA", size, col[:3] + (0,))
                q.putalpha(a.resize(size, Image.BOX).point(lambda v, f=col[3] / 255: round((255 * (v > 127) if self.hard else v) * f)))
                im.alpha_composite(q, (X0, Y0))

    def _fall(self, im, n, t, u):
        m = moved(n, t)
        W, H = im.width / u, im.height / u
        kinds = [sprite(s["rows"], s["colors"]) for s in n["sprites"]]
        seed, cell = n.get("seed", 1), n["cell"]
        for i in range(round(n["count"] * W * H / (BASE_W * BASE_H))):
            r = [rnd(seed, i, k) for k in range(6)]
            y = (r[0] * (H + 2 * PAD) + pick(n["speed"], r[2]) * t) % (H + 2 * PAD) - PAD
            x = (r[1] * (W + 2 * PAD) + n.get("drift", 0) * t) % (W + 2 * PAD) - PAD
            x += pick(n.get("sway", [0, 0]), r[3]) * math.sin(2 * math.pi * (t / pick(n.get("swing", [6, 6]), r[4]) + r[5]))
            x, y = x + m["x"], y + m["y"]
            if n.get("snap"):
                x, y = math.floor(x / cell) * cell, math.floor(y / cell) * cell
            self._put(im, kinds[i % len(kinds)], x, y, cell, u, m["alpha"])

    def _scatter(self, im, n, t, u):
        m = moved(n, t)
        W, H = im.width / u, im.height / u
        lo, hi = n.get("between", [0, 1])
        seed, cell = n.get("seed", 1), n["cell"]
        for i in range(round(n["count"] * W * H / (BASE_W * BASE_H))):
            r = [rnd(seed, i, k) for k in range(5)]
            f = 0.5 + 0.5 * math.sin(2 * math.pi * (t / pick(n["every"], r[2]) + r[3]))
            a = m["alpha"] * pick(n.get("glow", [0.2, 1]), f)
            dot = sprite(["x"], {"x": n["colors"][int(r[4] * len(n["colors"]))]})
            self._put(im, dot, math.floor(r[0] * W / cell) * cell + m["x"], math.floor((lo + (hi - lo) * r[1]) * H / cell) * cell + m["y"], cell, u, a)

    def _burst(self, im, n, t, u):
        m = moved(n, t)
        turn = t / n["every"] + n.get("phase", 0)
        k, s, seed, cell = math.floor(turn), frac(turn) * n["every"], n.get("seed", 1), n["cell"]
        x, y = self._place(im, n, u, m)
        far = n.get("wander", 0)
        x += (rnd(seed, k, 90) * 2 - 1) * far
        y += (rnd(seed, k, 91) * 2 - 1) * far
        color = n["colors"][k % len(n["colors"])]
        snap = lambda v: math.floor(v / cell) * cell

        def dot(px, py, a, c=color):
            if a > 0.02:
                self._put(im, sprite(["x"], {"x": c}), snap(px), snap(py), cell, u, a * m["alpha"])

        rise = n["rise"]
        if s < rise:
            for j in range(4):
                p = s / rise - j * 0.035
                if p >= 0:
                    dot(x, y + n["from"] * (1 - p) ** 2, 0.9 - 0.22 * j)
            return
        q = (s - rise) / n["life"]
        if q >= 1:
            return
        for i in range(n["sparks"]):
            a = 2 * math.pi * (i + rnd(seed + k, i, 0) * 0.6) / n["sparks"]
            far = n["reach"] * (0.45 + 0.55 * rnd(seed + k, i, 1))
            for j in range(3):
                e = q - j * 0.05
                if e < 0:
                    continue
                d = far * (1 - (1 - e) ** 3)
                dot(x + math.cos(a) * d, y + math.sin(a) * d + n.get("fall", 0) * e * e, (1 - q * q) * (1 - 0.32 * j), n.get("tip", color) if j == 0 and q < 0.35 else color)

"""Small helpers for the make.py of a live wallpaper: shapes, moves, soft light, pixel pictures. Units are those of docs/FORMAT.md."""
import colorsys, os, json, math, pathlib, random, re


MOOD = os.environ.get("MOOD", "")                                # "day" or "night": the same picture in the other light, see tools/moods.py
PLAIN = set()                                                    # not empty: colors that are light, and never change (prism.py)
OWN = set()                                                      # colors that hue() has already changed
SKIES = {"night": ((0, (0.006, 0.010, 0.045)), (0.45, (0.012, 0.022, 0.100)), (0.75, (0.030, 0.052, 0.200)), (1, (0.060, 0.085, 0.260))),
         "day": ((0, (0.050, 0.270, 0.640)), (0.45, (0.200, 0.520, 0.830)), (0.75, (0.560, 0.780, 0.900)), (1, (0.720, 0.850, 0.900)))}


def shift(c, mood=None):
    """A linear color as it looks in the other light."""
    mood = mood or MOOD
    l = c[0] * 0.21 + c[1] * 0.72 + c[2] * 0.07
    if mood == "night":
        return tuple((v + (l - v) * 0.30) * k + a for v, k, a in zip(c, (0.10, 0.15, 0.36), (0.002, 0.004, 0.014)))
    return tuple(min(1.0, (v + (l - v) * 0.10) * k + a) for v, k, a in zip(c, (3.4, 3.1, 2.3), (0.05, 0.08, 0.10)))


def hue(h):
    """A plain color, #RRGGBB, for this light."""
    if not MOOD or h in OWN:
        return h
    c = shift([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
    if MOOD == "night":
        c = [v * k for v, k in zip(c, (2.0, 1.7, 1.35))]           # what is near gets more of the moon
    out = "#%02X%02X%02X" % tuple(round(255 * max(0, min(1, v)) ** (1 / 2.2)) for v in c)
    OWN.add(out)
    return out


def plaster(h):
    """The plain wall over a room, in this light."""
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    a, s, v = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb(a, s * 0.62, 0.52 + 0.15 * v) if MOOD == "day" else colorsys.hsv_to_rgb((a + (0.66 - a) * 0.5) if s > 0.05 else 0.66, max(s, 0.35), 0.10 + 0.16 * v)
    out = "#%02X%02X%02X" % tuple(round(255 * v) for v in (r, g, b))
    OWN.add(out)
    return out


def heaven(places, colors):
    """The sky behind everything for this light, with a little of what it was."""
    out = []
    for p, h in zip(places, colors):
        if h in OWN:
            out.append(h)
            continue
        q = min(1, p / 0.78)
        a, b = next((a, b) for a, b in zip(SKIES[MOOD], SKIES[MOOD][1:]) if q <= b[0])
        t = (q - a[0]) / (b[0] - a[0])
        was = shift([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
        c = [(x + (y - x) * t) * 0.72 + w * 0.28 for x, y, w in zip(a[1], b[1], was)]
        out.append("#%02X%02X%02X" % tuple(round(255 * max(0, min(1, v)) ** (1 / 2.2)) for v in c))
    return out


def relight(layers):
    """Everything that is not a lit picture (those come in the right light already) and does not shine by itself."""
    out = []
    for l in layers:
        l = dict(l)
        if not PLAIN and "_lit" not in l and "_glow" not in l:
            for k in ("fill", "stroke"):
                if k in l:
                    l[k] = hue(l[k])
            if isinstance(l.get("colors"), dict):
                l["colors"] = {a: hue(b) for a, b in l["colors"].items()}
        if MOOD == "day" and "_glow" in l:
            if l["_glow"] == "star":
                continue
            l["alpha"] = round(l.get("alpha", 1) * (0.30 if l["_glow"] == "halo" else 1), 3)
        out.append(l)
    return out


def shining(layers, what="lamp"):
    """Marks layers that make light: fire, stars, windows."""
    for l in layers:
        l.setdefault("_glow", what)
    return layers


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def clockwise(pts):
    """Every closed shape runs the same way. Two that overlap in one path would leave a hole if they did not."""
    return pts if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) >= 0 else pts[::-1]


def poly(pts, shut=True):
    pts = clockwise(list(pts)) if shut else pts
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if shut else "")


def dot(x, y, r):
    """A small circle of two curves: hundreds of them cost a phone half of what oval() does."""
    k = r * 4 / 3
    return f"M{x - r:.1f} {y:.1f}C{x - r:.1f} {y - k:.1f} {x + r:.1f} {y - k:.1f} {x + r:.1f} {y:.1f}C{x + r:.1f} {y + k:.1f} {x - r:.1f} {y + k:.1f} {x - r:.1f} {y:.1f}Z"


def oval(x, y, a, b=None):
    b = a if b is None else b
    k, l = a * 0.5523, b * 0.5523
    c = [(x + a, y), (x + a, y + l), (x + k, y + b), (x, y + b), (x - k, y + b), (x - a, y + l), (x - a, y), (x - a, y - l), (x - k, y - b), (x, y - b), (x + k, y - b), (x + a, y - l), (x + a, y)]
    return f"M{n(c[0][0])} {n(c[0][1])}" + "".join("C" + " ".join(f"{n(p)} {n(q)}" for p, q in c[i:i + 3]) for i in range(1, 13, 3)) + "Z"


def rect(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def curve(pts, shut=False):
    """A smooth line through all points."""
    pts = clockwise(list(pts)) if shut else pts
    m, d = len(pts), f"M{n(pts[0][0])} {n(pts[0][1])}"
    g = (lambda i: pts[i % m]) if shut else (lambda i: pts[max(0, min(m - 1, i))])
    for i in range(m if shut else m - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += "C" + " ".join(f"{n(p)} {n(q)}" for p, q in ((b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6), c))
    return d + ("Z" if shut else "")


def hills(wide, tops, deep=900):
    """A closed strip that repeats every `wide` units; tops are heights at even steps."""
    m = len(tops)
    pts = [(wide * i / m, -tops[i % m]) for i in range(-1, m + 2)]
    d = f"M0 {n(pts[1][1])}"
    for i in range(1, m + 1):
        a, b, c, e = pts[i - 1], pts[i], pts[i + 1], pts[i + 2] if i + 2 < len(pts) else (wide * (m + 1) / m, -tops[1 % m])
        d += "C" + " ".join(f"{n(p)} {n(q)}" for p, q in ((b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6), c))
    return d + f"L{n(wide)} {deep}L0 {deep}Z"


def oneway(d):
    """Turns shapes that run the other way around, see clockwise(). Only for M L C Z, which is all this kit writes."""
    out = ""
    for sub in re.findall(r"M[^M]*", d):
        seg = [(k, [float(v) for v in re.findall(r"-?\d*\.?\d+", a)]) for k, a in re.findall(r"([MLCZ])([^MLCZ]*)", sub)]
        seg = [(k, v) for k, v in seg if k != "Z"]
        ends = [tuple(v[-2:]) for _, v in seg]
        line = [q for (k, v), e in zip(seg, ends) for q in ([tuple(v[0:2]), tuple(v[2:4]), e] if k == "C" else [e])]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(line, line[1:] + line[:1])) >= 0:
            out += sub
            continue
        out += f"M{n(ends[-1][0])} {n(ends[-1][1])}"
        for i in range(len(seg) - 1, 0, -1):
            k, v = seg[i]
            out += (f"C{n(v[2])} {n(v[3])} {n(v[0])} {n(v[1])} " if k == "C" else "L") + f"{n(ends[i - 1][0])} {n(ends[i - 1][1])}"
        out += "Z"
    return out


def path(d, fill=None, depth=0.0, at=(0.5, 0.5), off=(0, 0), **more):
    o = {"kind": "path", "depth": depth, "d": d, "at": list(at), "off": [round(v, 2) for v in off], **more}
    if fill:
        o["fill"] = fill
        if not re.search("[HVQ]", d):
            o["d"] = oneway(d)
    return o


def pixels(rows, colors, cell, depth=0.0, at=(0.5, 0.5), off=(0, 0), hold=(0.5, 0.5), **more):
    return {"kind": "pixels", "depth": depth, "rows": rows, "colors": colors, "cell": cell, "at": list(at), "off": list(off), "hold": list(hold), **more}


def move(what, every, *keys, phase=0.0, ease="smooth"):
    """keys are values at even steps, or pairs of time and value."""
    if not isinstance(keys[0], (tuple, list)):
        keys = [(i / (len(keys) - 1), v) for i, v in enumerate(keys)]
    return {"what": what, "every": every, "phase": round(phase, 4), "ease": ease, "keys": [[round(a, 4), round(b, 3)] for a, b in keys]}


def about(sprite, steps=8):
    """Pixels turn around their own middle. This makes a sprite turn around its `hold` instead: something that hangs, or grows from the ground."""
    w, h = max(map(len, sprite["rows"])) * sprite["cell"], len(sprite["rows"]) * sprite["cell"]
    dx, dy = (0.5 - sprite["hold"][0]) * w, (0.5 - sprite["hold"][1]) * h
    out = []
    for m in sprite.get("moves", []):
        if m["what"] != "turn":
            out.append(m)
            continue
        keys = [tuple(m["keys"][0])]
        for (a, u), (b, v) in zip(m["keys"], m["keys"][1:]):
            some = steps if abs(u - v) > 0.01 else 1
            for i in range(1, some + 1):
                q = i / some
                keys.append((a + (b - a) * q, u + (v - u) * (q * q * (3 - 2 * q) if m.get("ease") == "smooth" else q)))
        s = [(math.sin(math.radians(k)), math.cos(math.radians(k))) for _, k in keys]
        more = dict(phase=m.get("phase", 0), ease="line")
        out += [move("turn", m["every"], *[(round(p, 4), round(k, 2)) for p, k in keys], **more),
                move("x", m["every"], *[(round(p, 4), round(dx * c - dy * n_ - dx, 2)) for (p, _), (n_, c) in zip(keys, s)], **more),
                move("y", m["every"], *[(round(p, 4), round(dx * n_ + dy * c - dy, 2)) for (p, _), (n_, c) in zip(keys, s)], **more)]
    return dict(sprite, moves=out)


def along(every, spot, steps=48, phase=0.0, turn=True):
    """Moves along any closed line. spot(0..1) gives x, y; turned to where it is going."""
    p = [spot(i / steps) for i in range(steps + 1)]
    if math.dist(p[0][:2], p[-1][:2]) < 0.01:                     # closed: the same number, not one that is rounded another way
        p[-1] = p[0]
    out = [move("x", every, *[q[0] for q in p], phase=phase, ease="line"), move("y", every, *[q[1] for q in p], phase=phase, ease="line")]
    if turn:
        out.append(move("turn", every, *headings(p), phase=phase, ease="line"))
    return out


def headings(p):
    a, last = [], None
    for i in range(len(p)):
        b, c = p[(i - 1) % (len(p) - 1)], p[(i + 1) % (len(p) - 1)]
        h = math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]))
        while last is not None and h - last > 180:
            h -= 360
        while last is not None and h - last < -180:
            h += 360
        a.append(h)
        last = h
    return a


def glow(color, far, alpha=0.1, rings=5, depth=0.0, at=(0.5, 0.5), off=(0, 0), moves=(), near=0.2):
    """Soft light: circles on top of each other."""
    return [path(oval(0, 0, far * (1 - (1 - near) * i / max(1, rings - 1))), color, depth, at, off, alpha=alpha, **({"moves": list(moves)} if moves else {})) for i in range(rings)]


class Grid:
    """A picture made of letters."""
    def __init__(self, w, h):
        self.w, self.h, self.a = w, h, [["."] * w for _ in range(h)]

    def dot(self, x, y, c):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y][x] = c

    def box(self, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.dot(i, j, c)

    def disc(self, x, y, a, b, c):
        for j in range(int(y - b) - 1, int(y + b) + 2):
            for i in range(int(x - a) - 1, int(x + a) + 2):
                if ((i - x) / (a + 0.3)) ** 2 + ((j - y) / (b + 0.3)) ** 2 <= 1:
                    self.dot(i, j, c)

    @property
    def rows(self):
        return ["".join(r) for r in self.a]


def frames(pics, colors, cell, every, depth=0.0, at=(0.5, 0.5), off=(0, 0), hold=(0.5, 0.5), moves=(), phase=0.0, **more):
    """Pictures that take turns, like in an old game."""
    k = len(pics)
    show = lambda i: [(0, 1), (1 / k, 0), (1, 0)] if i == 0 else [(0, 0), (i / k, 1), (1, 1)] if i == k - 1 else [(0, 0), (i / k, 1), ((i + 1) / k, 0), (1, 0)]
    return [pixels(q, colors, cell, depth, at, off, hold, moves=[*moves, move("alpha", every, *show(i), phase=phase, ease="step")], **more) for i, q in enumerate(pics)]


def flick(shapes, every, phase=0.0):
    """The same for shapes: gives the alpha moves, one for each of `shapes` pictures."""
    return [m["moves"][-1] for m in frames([["x"]] * shapes, {}, 1, every, phase=phase)]


def pines(w, h, lo, hi, step, seed):
    """Fir trees in a row that repeats: a is dark, b is lit."""
    q, g, x = random.Random(seed), Grid(w, h), 0
    while x < w:
        tall = q.randint(lo, hi)
        for j in range(tall):
            half = (j % 5 + j // 4 + 1) * 0.62
            for i in range(int(-half), int(half) + 1):
                g.dot((x + i) % w, h - tall - 4 + j, "a" if i > -half + 1.4 or j % 5 else "b")
        g.box(x, h - 5, 1, 5, "a")
        x += q.randint(*step)
    g.box(0, h - 4, w, 4, "a")
    return g.rows


def bank(cols, high, waves, deep=16):
    """Pixel hills that repeat, with a dithered edge: a light, b between, c shade. waves are (height, how many, shift)."""
    g = Grid(cols, high + deep)
    for x in range(cols):
        top = high - 1 - round(sum(a * (.5 + .5 * math.sin(2 * math.pi * (k * x / cols + p))) for a, k, p in waves))
        for y in range(top, high + deep):
            d = y - top
            g.dot(x, y, "a" if d < 2 or d < 5 and (x + y) % 2 == 0 else "b" if d < 9 or d < 13 and (x + y) % 2 == 0 else "c")
    return g.rows


def hollow(outer, inner):
    """A shape with a hole: one line that runs around both."""
    return poly(outer + outer[:1] + inner[::-1] + inner[-1:] + outer[:1])


def around(x, y, a, b=None, step=6, start=0, end=360):
    b = a if b is None else b
    return [(x + a * math.cos(math.radians(t)), y + b * math.sin(math.radians(t))) for t in range(start, end + (end - start < 360), step)]


def rounded(x, y, w, h, r):
    """Points of a box with round corners."""
    return around(x + w - r, y + h - r, r, r, 9, 0, 90) + around(x + r, y + h - r, r, r, 9, 90, 180) + around(x + r, y + r, r, r, 9, 180, 270) + around(x + w - r, y + r, r, r, 9, 270, 360)


def stream(items, tall, every, color, depth, at, off=(0, 0), way=1, high=1000, extra=(), **more):
    """Shapes (path, x, y) with y in 0..tall that run down (or up) in a band of its own, again and again."""
    c = math.ceil(high / tall)
    d = "".join(shifted(q, round(x, 1), round(y + j * tall, 1)) for j in range(-1, c + 1) for q, x, y in items)
    return path(d, color, depth, at, off, moves=[move("y", every, 0, way * tall, ease="line"), *extra], **more)


ALL = lambda y0=0: rect(-2000, y0, 4000, 1200)


# ---- Loops. Every wallpaper comes back to where it started after `loop` seconds, to the pixel.
def fit(every, loop):
    """The nearest time that goes into the loop a whole number of times."""
    return loop / max(1, round(loop / every))


def cells(rows, letter, cell):
    """The pixels of one letter as a shape around 0, 0. Neighbors become one block."""
    w, h, open_, d = max(map(len, rows)), len(rows), {}, ""
    for y in range(h + 1):
        now = {m.span() for m in re.finditer(re.escape(letter) + "+", rows[y])} if y < h else set()
        for a, b in [k for k in open_ if k not in now]:
            top = open_.pop((a, b))
            d += rect((a - w / 2) * cell, (top - h / 2) * cell, (b - a) * cell, (y - top) * cell)
        for k in now:
            open_.setdefault(k, y)
    return d


def shifted(d, x, y):
    """The same shape somewhere else. Knows what poly, oval, rect and curve write: M L C Z."""
    v = iter(range(10 ** 9))
    return re.sub(r"-?\d+\.?\d*", lambda m: n(float(m[0]) + (y if next(v) % 2 else x)), d)


def falling(count, speed, shapes, loop, seed=1, drift=0.0, sway=(0, 0), swing=(6, 6), depth=0.0, alpha=1.0, groups=3, wide=480, high=1000, pad=30):
    """
    Snow, rain, petals, bubbles: things that fall (or rise, with a speed below 0) forever and still repeat.
    shapes is a list of things; each is a list of (path, color). Each group has a speed of its own and moves by exactly one field in a whole share of the loop.
    """
    q, out, groups = random.Random(seed), [], max(groups, len(shapes))
    for g in range(groups):
        v = speed[0] + (speed[1] - speed[0]) * (g + 0.5) / groups
        times = max(1, round(abs(v) * loop / 430))
        time = loop / times
        tall = round(abs(v) * time, 1)                 # whole tenths, like every number in a path, or one could see the seam
        assert tall > 60, "too slow for so short a loop"
        way, slide = (1 if v > 0 else -1), round(drift * time, 1)
        copies = math.ceil((high + 2 * pad) / tall) + 1
        m = max(1, round(count / groups * wide * tall / (360 * 780)))
        spots = [(round((i + q.random()) / m * wide, 1), round(q.random() * tall, 1)) for i in range(m)]
        a, b = q.uniform(*sway), fit(q.uniform(*swing), loop)
        moves = [move("y", time, 0, way * tall, ease="line")]
        if slide:
            moves.append(move("x", time, 0, slide, ease="line"))
        if a:
            moves.append(move("x", b, -a, a, -a, phase=q.random()))
        for d, color in shapes[g % len(shapes)]:
            field = "".join(shifted(d, round((x + way * j * slide) % wide, 1), y + j * tall - pad) for j in range(-1, copies) for x, y in spots if -pad - tall <= y + j * tall - pad <= high + tall)
            out.append(path(field, color, depth, (0, 0), tile=wide, alpha=alpha, moves=moves))
    return out


def sprites(l, cell):
    """Pixel sprites as shapes for falling(). Letters of one color become one shape: every layer costs time on a phone."""
    out = []
    for s in l:
        inks = {}
        for c, ink in s["colors"].items():
            inks.setdefault(ink, set()).add(c)
        out.append([(cells(["".join("x" if v in cs else "." for v in r) for r in s["rows"]], "x", cell), ink) for ink, cs in inks.items() if any(v in cs for r in s["rows"] for v in r)])
    return out


def firework(at, when, loop, color, tip="#FFFFFF", seed=1, rise=1.1, up=330, life=2.4, sparks=34, reach=88, fall=26, cell=3, depth=0.3, off=(0, 0)):
    """One rocket that goes up once in a loop, `when` seconds after it began."""
    q, a, b, c = random.Random(seed), when / loop, (when + rise) / loop, (when + rise + life) / loop
    assert 0 < a and c < 1, "a rocket has to end before its loop does"
    e = [i / 10 for i in range(11)]
    keys = lambda f, first, last: [(0, first)] + [(b + (c - b) * k, f(k)) for k in e] + [(1, last)]
    size = [move("scale", loop, *keys(lambda k: 0.02 + 0.98 * (1 - (1 - k) ** 3), 0.02, 1), ease="line"), move("y", loop, *keys(lambda k: fall * k * k, 0, fall), ease="line")]
    far = [(2 * math.pi * (i + q.random() * 0.6) / sparks, reach * (0.45 + 0.55 * q.random())) for i in range(sparks)]
    ring = lambda k, s: "".join(rect(f * k * math.cos(t) - s / 2, f * k * math.sin(t) - s / 2, s, s) for t, f in far)
    on = lambda f: move("alpha", loop, (0, 0), (b - 0.0001, 0), *[(b + (c - b) * k, f(k)) for k in e], *([(1, 0)] if c < 1 else []), ease="line")
    trail = "".join(rect(-cell / 2, j * cell * 2.2, cell, cell * (1.6 - 0.3 * j)) for j in range(4))
    climb = [move("y", loop, (0, up), *[(a + (b - a) * k, up * (1 - k) ** 2) for k in e], (1, 0), ease="line"), move("alpha", loop, (0, 0), (a, 0), (a + 0.002, 0.9), (b - 0.002, 0.7), (b, 0), (1, 0), ease="line")]
    return [path(trail, color, depth, at, off, moves=climb), path(ring(0.86, cell * 0.8) + ring(0.74, cell * 0.55), color, depth, at, off, moves=size + [on(lambda k: (1 - k * k) * 0.6)]),
            path(ring(1, cell), color, depth, at, off, moves=size + [on(lambda k: 1 - k * k)]), path(ring(1, cell), tip, depth, at, off, moves=size + [on(lambda k: max(0, 1 - k / 0.4))])]


def looped(layers, loop, start=0.0):
    """Makes every part fit the loop: times are rounded to whole shares, and chance becomes something that repeats."""
    out = []
    for l in layers:
        l = dict(l)
        if "moves" in l:
            l["moves"] = [{**m, "every": round(fit(m["every"], loop), 9)} for m in l["moves"]]
        if l["kind"] == "scatter":
            lo, hi = l["every"]
            times = sorted({fit(lo + (hi - lo) * f, loop) for f in (0.12, 0.45, 0.85)})
            left = l["count"]
            for k, t in enumerate(times):
                c = left // (len(times) - k)
                left -= c
                out.append({**l, "seed": l.get("seed", 1) + 100 * k, "count": c, "every": [round(t, 9)] * 2})
        elif l["kind"] == "fall":
            assert "moves" not in l
            out += falling(l["count"], l["speed"], sprites(l["sprites"], l["cell"]), loop, l.get("seed", 1), l.get("drift", 0), l.get("sway", (0, 0)), l.get("swing", (6, 6)), l.get("depth", 0), l.get("alpha", 1), 3 if l["count"] > 24 else 2)
        else:
            out.append(l)
    return out


def hush(color, to=0.28, soft=0.14, much=0.96, bands=9):
    """A calm sky for the clock: the top of the picture fades into one color, all of it down to `to` - `soft`, nothing below `to` (shares of the height)."""
    c = [much * i / bands for i in range(bands + 1)]            # what is covered after each band: even steps, so none of them shows
    return [path(rect(-2000, -1500, 4000, 1500), color, 0.0, (0.5, round(to - soft * i / (bands - 1), 4)), alpha=round(1 - (1 - c[i + 1]) / (1 - c[i]), 3)) for i in range(bands)]


CHANCE = re.compile(r"A[A-Z0-9]{19}")


def spell(l):
    """Rows of dots can look like an access key by chance, and GitHub refuses those. Then the color A gets another letter; the picture stays the same."""
    if l.get("kind") != "pixels" or not any(CHANCE.search(r) for r in l["rows"]):
        return l
    used = set(l["colors"]) | set("".join(l["rows"]))
    new = next((chr(c) for c in [*range(97, 123), *range(33, 127), *range(161, 383)] if chr(c) not in used and chr(c) not in '"\\. '), None)
    return {**l, "rows": [r.replace("A", new) for r in l["rows"]], "colors": {new if k == "A" else k: v for k, v in l["colors"].items()}}


def write(file, layers, ground, places, loop, fps=30, clock=1.0, still=0.0, calm=None):
    """The clock stands before everything (1.0), so that nothing can cover the time. calm: the arguments of hush()."""
    if MOOD:
        file, layers, ground = pathlib.Path(file).with_name(f"live-{MOOD}.json"), relight(layers), heaven(places, ground)
        if MOOD == "night" and not any(l.get("_glow") == "star" for l in layers) and not OWN & set(ground):
            layers = stars(110, 8, 0.6) + layers
        calm = (hue(calm[0]), *calm[1:]) if calm else calm
    layers = [spell({k: v for k, v in l.items() if k[0] != "_"}) for l in looped(layers, loop)]
    if len(layers) > 64 - 2 * bool(calm):                        # the format allows 64
        from people import fit
        layers = fit(layers, 64 - 2 * bool(calm))
    layers += hush(*calm, bands=max(2, min(9, 64 - len(layers)))) if calm else []
    o = {"format": 1, "loop": loop, "fps": fps, "clock": clock, "still": still % loop, "ground": {"colors": ground, "at": places}, "layers": layers}
    from grid import ready
    text = json.dumps(ready(o), separators=(",", ":")) + "\n"
    print(f"{pathlib.Path(file).resolve().parent.name}{MOOD and ' ' + MOOD}: {len(layers)} layers, {len(text) // 1024} KB, {loop} s" + (" - TOO BIG, 256 KB at most" if len(text) > 256 * 1024 else ""))
    pathlib.Path(file).with_name(f"live-{MOOD}.json" if MOOD else "live.json").write_text(text)


# ---- Things many pictures need
def art(at, off, depth, parts, moves=(), **more):
    """Several (path, color) that belong together and move as one."""
    return [path(d, c, depth, at, off, **({"moves": list(moves)} if moves else {}), **more) for d, c in parts]


def sides(pts):
    """The right half of a shape, from top to bottom, becomes the whole of it."""
    return pts + [(-x, y) for x, y in pts[::-1]]


def star(k, r, s, x=0, y=0, turn=0):
    return poly([(x + (r if i % 2 == 0 else s) * math.sin(math.pi * i / k + turn), y - (r if i % 2 == 0 else s) * math.cos(math.pi * i / k + turn)) for i in range(2 * k)])


def bloom(x, y, s, k=5, far=0.62, fat=0.46, turn=0.0):
    """The petals of a small flower."""
    return "".join(oval(x + s * far * math.sin(turn + 6.28319 * i / k), y - s * far * math.cos(turn + 6.28319 * i / k), s * fat) for i in range(k))


def ring(k, r0, r1, wide, shift=0.0):
    """Petals side by side in a circle."""
    at = lambda r, a: (r * math.cos(a), r * math.sin(a))
    m, w = r0 + (r1 - r0) * 0.55, wide * math.pi / k
    return "".join(curve([at(r0, a), at(m, a - w), at(r1, a), at(m, a + w)], True) for a in (2 * math.pi * (i + shift) / k for i in range(k)))


def crescent(x, y, r, cut=0.82, away=0.36, turn=0.0):
    """A moon that is open to the right, or `turn` degrees further. The tips are where the two circles meet."""
    d, k = away * r, cut * r
    ex = (d * d + r * r - k * k) / (2 * d)
    ey = math.sqrt(r * r - ex * ex)
    a, b = math.atan2(ey, ex), math.atan2(ey, ex - d)
    pts = [(r * math.cos(a + (2 * math.pi - 2 * a) * i / 40), r * math.sin(a + (2 * math.pi - 2 * a) * i / 40)) for i in range(41)] + [(d + k * math.cos(b + (2 * math.pi - 2 * b) * i / 40), k * math.sin(b + (2 * math.pi - 2 * b) * i / 40)) for i in range(39, 0, -1)]
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return poly([(x + u * c - v * q, y + u * q + v * c) for u, v in pts])


# A white bird from above with its wings up and down; use it with flick(2, ...)
BIRD = [curve([(0, -7), (-4, 0), (-16, -5), (-8, 3), (-3, 5), (0, 12), (3, 5), (8, 3), (16, -5), (4, 0)], True), curve([(0, -7), (-3, 0), (-8, 5), (-5, 7), (-2, 5), (0, 12), (2, 5), (5, 7), (8, 5), (3, 0)], True)]


def ribbon(l):
    """A shape along a line that changes its width. l is a list of x, y and half the width."""
    out = [[], []]
    for i, (x, y, w) in enumerate(l):
        a, b = l[max(0, i - 1)], l[min(len(l) - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        u, v = -(b[1] - a[1]) / d * w, (b[0] - a[0]) / d * w
        out[0].append((x + u, y + v))
        out[1].append((x - u, y - v))
    return curve(out[0]) + "L" + curve(out[1][::-1])[1:] + "Z"


def egg(x, y, s=1.0):
    p = lambda a, b: f"{n(x + a * s)} {n(y + b * s)}"
    return f"M{p(0, -23)}C{p(9, -23)} {p(16, -6)} {p(16, 3)}C{p(16, 12)} {p(9, 18)} {p(0, 18)}C{p(-9, 18)} {p(-16, 12)} {p(-16, 3)}C{p(-16, -6)} {p(-9, -23)} {p(0, -23)}Z"


def leaf(x, y, long, wide, turn):
    """From x, y to where `turn` (0 is up) points."""
    s, c = math.sin(turn), -math.cos(turn)
    return curve([(x, y), (x + s * long * 0.5 - c * wide, y + c * long * 0.5 + s * wide), (x + s * long, y + c * long), (x + s * long * 0.5 + c * wide, y + c * long * 0.5 - s * wide)], True)


def stars(count=110, seed=1, until=0.7, colors=("#FFFFFF", "#C9D8FF", "#FFE9B8"), cell=1.5):
    return [{"kind": "scatter", "_glow": "star", "seed": seed, "count": count, "cell": cell, "colors": list(colors), "every": [3, 8], "glow": [0.1, 1], "between": [0, until]}]


def sun(at, r, c, light, far=3.0, depth=0.02, off=(0, 0)):
    return [*glow(light, r * far, 0.1, 5, depth, at, off, near=0.4), path(oval(0, 0, r), c, depth, at, off)]


def clouds(l, c, loop, alpha=0.8, depth=0.05, size=1.0):
    """l is a list of height, distance and way (1 or -1)."""
    s = size
    d = oval(0, 0, 60 * s, 16 * s) + oval(-42 * s, 6 * s, 34 * s, 12 * s) + oval(46 * s, 7 * s, 38 * s, 12 * s) + oval(8 * s, -9 * s, 32 * s, 15 * s)
    return [path(d, c, depth, (0, y), tile=t, alpha=alpha, moves=[move("x", loop, 0, way * t, ease="line")]) for y, t, way in l]


def flame(at, x, y, s=1.0, p=0.0, depth=0.55, light=44, moves=(), c="#FFB03F"):
    dance = [move("scale", 1.5, 1, 1.13, 0.93, 1.08, 1, phase=p), move("turn", 3, -4, 5, -4, phase=p)]
    m = list(moves)
    return ([path(oval(0, 0, light * s), "#FFC46B", round(depth - 0.01, 3), at, (x, y - 8 * s), alpha=0.15, moves=m + dance[:1])] if light else []) + [
        path(curve([(0, -22 * s), (7.5 * s, -6 * s), (0, 5 * s), (-7.5 * s, -6 * s)], True), c, depth, at, (x, y), moves=m + dance), path(curve([(0, -12 * s), (3.8 * s, -3 * s), (0, 3 * s), (-3.8 * s, -3 * s)], True), "#FFF6D0", depth, at, (x, y), moves=m + dance)]


def candles(at, l, depth=0.5, wide=10, light=44, y=0):
    """l is a list of x, height and color. They stand on y."""
    inks = {}
    for x, h, c in l:
        inks[c] = inks.get(c, "") + rect(x - wide / 2, y - h, wide, h)
    return [path(d, c, depth, at) for c, d in inks.items()] + [f for i, (x, h, c) in enumerate(l) for f in flame(at, x, y - h - 4, wide / 10, i * 0.37 % 1, round(depth + 0.02, 3), light)]


def diya(at, l, depth=0.5, bowl="#B8522F", rim="#E8874B", light=34):
    """Small clay lamps at x, y with size s."""
    return [path("".join(curve([(x - 15 * s, y - 2 * s), (x - 9 * s, y + 9 * s), (x, y + 11 * s), (x + 9 * s, y + 9 * s), (x + 15 * s, y - 2 * s)]) + "Z" for x, y, s in l), bowl, depth, at), path("".join(oval(x, y - 2 * s, 15 * s, 4 * s) for x, y, s in l), rim, depth, at)] + [f for i, (x, y, s) in enumerate(l) for f in flame(at, x, y - 3 * s, 0.8 * s, i * 0.37 % 1, round(depth + 0.02, 3), light)]


class Room:
    """A little room seen from a corner, built of blocks. x goes to the lower right, y to the lower left, z up.
    Floor cells are `u` wide. Everything stands still ends up in one layer for each color and `depth`, so a room
    full of things stays far below the 64 layers. Draw from the back to the front: what comes later covers."""

    def __init__(self, at=(0.5, 0.52), u=20, wide=8, deep=8, high=6.4, floor="#C99A6B", left="#8FB8C8", right="#A9CEDA", edge="#F7EFE2"):
        self.at, self.u, self.k, self.out, self.size = at, u, 0, [], (wide, deep, high)
        w, d, h, t = wide, deep, high, 0.35
        self.shade = lambda c, f: "#" + "".join(f"{max(0, min(255, round(int(c[i:i + 2], 16) * f if f <= 1 else 255 - (255 - int(c[i:i + 2], 16)) * (2 - f)))):02X}" for i in (1, 3, 5))
        self.box(-t, -t, -0.7, w + t, d + t, 0.7, self.shade(floor, 0.8))
        self.quad([(0, 0, 0), (w, 0, 0), (w, d, 0), (0, d, 0)], floor)
        self.quad([(0, 0, 0), (0, d, 0), (0, d, h), (0, 0, h)], left)
        self.quad([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], right)
        self.quad([(0, 0, h), (w, 0, h), (w, -t, h), (-t, -t, h), (-t, d, h), (0, d, h)], edge)
        self.quad([(0, d, 0), (0, d, h), (-t, d, h), (-t, d, 0)], self.shade(edge, 0.82))
        self.quad([(w, 0, 0), (w, 0, h), (w, -t, h), (w, -t, 0)], self.shade(edge, 0.9))
        self.quad([(0, 0.01, 0), (0, d, 0), (0, d, 0.25), (0, 0, 0.25)], self.shade(edge, 0.9))
        self.quad([(0, 0, 0), (w, 0, 0), (w, 0, 0.25), (0, 0, 0.25)], edge)

    def p(self, x, y, z=0):
        """Where a place in the room is on the screen, in units from the middle of the room."""
        w, d, h = self.size
        X, Y = (x - y) * self.u * 0.866, (x + y) * self.u * 0.5 - z * self.u
        return X - (w - d) * self.u * 0.433, Y - ((w + d) * 0.25 - h * 0.45) * self.u

    def add(self, d, c, moves=(), **more):
        """A piece of path, drawn over all that was added before it."""
        last = self.out[-1] if self.out else None
        if not moves and not more:
            # Joins an earlier layer of the same color when nothing in between touches it.
            box = self.bounds(d)
            for l in reversed(self.out):
                if l.get("fill") == c and "moves" not in l and "alpha" not in l and "stroke" not in l:
                    l["d"] += d
                    return
                if self.meet(box, self.bounds(l.get("d"), l)):
                    break
        self.k += 1
        self.out.append(path(d, c, 0.5, self.at, **({"moves": list(moves)} if moves else {}), **more))

    def bounds(self, d, l=None):
        """Boxes around the pieces of a path, or one around all a layer can touch while it moves."""
        o = []
        for part in (d or "").split("M")[1:]:
            v = [float(x) for x in re.findall(r"-?[\d.]+", part)]
            if v:
                o.append((min(v[0::2]), min(v[1::2]), max(v[0::2]), max(v[1::2])))
        if not l or not ("moves" in l or "stroke" in l or "off" in l or l["kind"] != "path"):
            return o
        if l["kind"] == "pixels":
            wide, high = len(l["rows"][0]) * l["cell"], len(l["rows"]) * l["cell"]
            o = [(-wide, -high, wide, high)]
        x0, y0, x1, y1 = min(v[0] for v in o), min(v[1] for v in o), max(v[2] for v in o), max(v[3] for v in o)
        far = {w: [k[1] for m in l.get("moves", []) if m["what"] == w for k in m["keys"]] or [1 if w == "scale" else 0] for w in ("x", "y", "scale", "turn")}
        if max(far["scale"]) != 1 or any(far["turn"]):
            r = max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1)) * max(1, *far["scale"], 1)
            x0, y0, x1, y1 = -r, -r, r, r
        (x, y), w = l.get("off", (0, 0)), l.get("width", 0)
        return [(x0 + x + min(far["x"]) - w, y0 + y + min(far["y"]) - w, x1 + x + max(far["x"]) + w, y1 + y + max(far["y"]) + w)]

    def meet(self, a, b):
        return any(p[0] < q[2] - 0.05 and q[0] < p[2] - 0.05 and p[1] < q[3] - 0.05 and q[1] < p[3] - 0.05 for p in a for q in b)

    def quad(self, pts, c, moves=(), **more):
        self.add(poly([self.p(*v) for v in pts]), c, moves, **more)

    def box(self, x, y, z, w, d, h, c, top=None, moves=(), **more):
        """A block that starts at x, y, z."""
        self.quad([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], self.shade(c, 0.88), moves, **more)
        self.quad([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], self.shade(c, 0.74), moves, **more)
        self.quad([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top or self.shade(c, 1.12), moves, **more)

    def rug(self, x, y, w, d, c, z=0, **more):
        self.quad([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], c, **more)

    def disc(self, x, y, r, c, z=0, **more):
        self.add(poly([self.p(x + r * math.cos(a * 0.349), y + r * math.sin(a * 0.349), z) for a in range(18)]), c, **more)

    def pole(self, x, y, z, r, h, c, top=None):
        """Something round that stands."""
        X, Y = self.p(x, y, z)
        a, b, up = r * self.u * 1.22, r * self.u * 0.71, h * self.u
        half = [(X + a * math.cos(t * 0.349), Y + b * math.sin(t * 0.349)) for t in range(10)]
        self.add(poly(half + [(X - a, Y - up), (X + a, Y - up)]), c)
        self.add(poly([half[0], half[1], half[2], half[3], (half[3][0], half[3][1] - up), (X + a, Y - up)]), self.shade(c, 0.8))
        self.add(oval(X, Y - up, a, b), top or self.shade(c, 1.2))

    def left(self, y, z, d, h, c, x=0.0, **more):
        """Flat on the left wall (or on anything that faces the same way): from y to y + d."""
        self.quad([(x, y, z), (x, y + d, z), (x, y + d, z + h), (x, y, z + h)], c, **more)

    def right(self, x, z, w, h, c, y=0.0, **more):
        self.quad([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], c, **more)

    def sprite(self, rows, colors, cell, x, y, z=0, moves=(), base=(0.5, 1), **more):
        """Pixels that stand at a place in the room."""
        self.k += 1
        self.out.append(pixels(rows, colors, cell, 0.5, self.at, self.p(x, y, z), base, **({"moves": list(moves)} if moves else {}), **more))

    def shine(self, x, y, z, r, c, alpha=0.16, moves=()):
        """A soft round light."""
        for k in (1, 0.6):
            self.k += 1
            self.out.append(path(oval(0, 0, r * k), c, 0.5, self.at, self.p(x, y, z), alpha=alpha, **({"moves": list(moves)} if moves else {})))

    def steam(self, x, y, z, every=4, m=3, size=5, high=34, c="#FFFFFF"):
        for i in range(m):
            self.k += 1
            self.out.append(path(oval(0, 0, size), c, 0.5, self.at, self.p(x, y, z), moves=[move("y", every, 0, -high, phase=i / m, ease="line"), move("x", every, 0, 4, -3, 5, phase=i / m), move("scale", every, 0.4, 1.4, phase=i / m), move("alpha", every, (0, 0), (0.2, 0.7), (1, 0), phase=i / m)]))

    def layers(self, cell=1.25):
        """What moves stays as it is. All still things between two moving ones become one sprite, in pixels."""
        out, still = [], []
        for l in self.out + [None]:
            if l and l["kind"] == "path" and "moves" not in l:
                still.append(l)
                continue
            out += self.flat(still, cell) if len(still) > 1 else still
            still = []
            out += [l] if l else []
        return out

    def flat(self, layers, cell):
        from collections import Counter
        from smooth_live import Live
        fine = 5                                                     # each pixel is the most common color of 5 by 5
        side = round(360 / cell)
        draw = lambda c: Live({"format": 1, "kind": "live", "clock": 0.5, "still": 0, "fps": 1, "ground": {"colors": [c]}, "layers": layers}).draw(side * fine, side * fine, 0).convert("RGB").load()
        black, white = draw("#000000"), draw("#FFFFFF")
        grid = []
        for y in range(side):
            row = []
            for x in range(side):
                seen = Counter(black[i, j] for j in range(y * fine, y * fine + fine) for i in range(x * fine, x * fine + fine) if black[i, j] == white[i, j])
                row.append(seen.most_common(1)[0][0] if sum(seen.values()) > fine * fine / 2 else None)
            grid.append(row)
        ys = [y for y in range(side) if any(grid[y])]
        xs = [x for x in range(side) if any(grid[y][x] for y in ys)]
        if not ys:
            return []
        y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
        signs = [chr(c) for c in range(33, 127) if chr(c) not in '."\\']
        many = Counter(c for row in grid for c in row if c)
        keep = [c for c, _ in many.most_common(len(signs))]
        name = {c: signs[keep.index(c if c in keep else min(keep, key=lambda k: sum((a - b) ** 2 for a, b in zip(k, c))))] for c in many}
        rows = ["".join(name[c] if c else "." for c in grid[y][x0:x1]) for y in range(y0, y1)]
        off = ((x0 + x1) / 2 * cell - self.at[0] * 360, (y0 + y1) / 2 * cell - self.at[1] * 360)
        return [pixels(rows, {signs[i]: "#%02X%02X%02X" % c for i, c in enumerate(keep)}, cell, 0.5, self.at, off)]


def folk(l, tall=9):
    """People from behind, as a crowd is seen. l is a list of x, y and the size of the head."""
    return "".join(oval(x, y, r, r * 1.12) + curve([(x - r * 2.1, y + r * tall), (x - r * 2.1, y + r * 4.6), (x - r * 1.95, y + r * 2.6), (x - r * 1.2, y + r * 1.55), (x, y + r * 1.1), (x + r * 1.2, y + r * 1.55), (x + r * 1.95, y + r * 2.6), (x + r * 2.1, y + r * 4.6), (x + r * 2.1, y + r * tall)]) + "Z" for x, y, r in l)

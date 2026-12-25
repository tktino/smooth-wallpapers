"""Small helpers for the make.py of a live wallpaper: shapes, moves, soft light, pixel pictures. Units are those of docs/FORMAT.md."""
import json, math, pathlib, random


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def poly(pts, shut=True):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if shut else "")


def oval(x, y, a, b=None):
    b = a if b is None else b
    k, l = a * 0.5523, b * 0.5523
    c = [(x + a, y), (x + a, y + l), (x + k, y + b), (x, y + b), (x - k, y + b), (x - a, y + l), (x - a, y), (x - a, y - l), (x - k, y - b), (x, y - b), (x + k, y - b), (x + a, y - l), (x + a, y)]
    return f"M{n(c[0][0])} {n(c[0][1])}" + "".join("C" + " ".join(f"{n(p)} {n(q)}" for p, q in c[i:i + 3]) for i in range(1, 13, 3)) + "Z"


def rect(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def curve(pts, shut=False):
    """A smooth line through all points."""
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


def path(d, fill=None, depth=0.0, at=(0.5, 0.5), off=(0, 0), **more):
    o = {"kind": "path", "depth": depth, "d": d, "at": list(at), "off": [round(v, 2) for v in off], **more}
    if fill:
        o["fill"] = fill
    return o


def pixels(rows, colors, cell, depth=0.0, at=(0.5, 0.5), off=(0, 0), hold=(0.5, 0.5), **more):
    return {"kind": "pixels", "depth": depth, "rows": rows, "colors": colors, "cell": cell, "at": list(at), "off": list(off), "hold": list(hold), **more}


def move(what, every, *keys, phase=0.0, ease="smooth"):
    """keys are values at even steps, or pairs of time and value."""
    if not isinstance(keys[0], (tuple, list)):
        keys = [(i / (len(keys) - 1), v) for i, v in enumerate(keys)]
    return {"what": what, "every": every, "phase": round(phase, 4), "ease": ease, "keys": [[round(a, 4), round(b, 3)] for a, b in keys]}


def along(every, spot, steps=48, phase=0.0, turn=True):
    """Moves along any closed line. spot(0..1) gives x, y; turned to where it is going."""
    p = [spot(i / steps) for i in range(steps + 1)]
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


def write(file, layers, ground, places, fps=30, clock=0.5, still=0.0):
    o = {"format": 1, "fps": fps, "clock": clock, "still": still, "ground": {"colors": ground, "at": places}, "layers": layers}
    pathlib.Path(file).with_name("live.json").write_text(json.dumps(o, separators=(",", ":")) + "\n")

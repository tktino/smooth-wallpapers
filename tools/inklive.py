"""Living pictures for a reading screen: every dot is ink or paper, gray is only how many are ink, and things move from dot to dot.
A picture is 256 x 165 dots of 3 units, repeated sideways, its middle at column 128. Phones show columns 68 to 188.
By day a value is the share of dark dots on warm paper, by night the share of pale dots on black."""
import json, math, pathlib
import numpy as np

W, H, CELL = 256, 165, 3
AT = [0.5, 0.68]
DAY = {"i": "#161617", "p": "#E9E7DF"}
NIGHT = {"i": "#CFCEC7", "p": "#0E0E0F"}
Y, X = np.mgrid[0:H, 0:W].astype(float)
_m = np.zeros((1, 1))
while len(_m) < 4:
    _m = np.block([[4 * _m, 4 * _m + 2], [4 * _m + 3, 4 * _m + 1]])
BAYER = (_m + .5) / _m.size


def dither(v):
    h, w = v.shape
    return v > np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def noise(seed, x, n=(2, 5, 11, 23)):
    """Smooth, and the same again after 256 columns, so the repeat has no seam."""
    r = np.random.default_rng(seed)
    return sum(np.sin(x * k * 2 * np.pi / W + r.uniform(0, 6.283)) * n[0] / k for k in n) / 1.8


def ellipse(cx, cy, rx, ry, y=Y, x=X):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def seg(x0, y0, x1, y1, r, y=Y, x=X):
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(x - x0 - t * dx, y - y0 - t * dy) <= r


def poly(pts, y=Y, x=X):
    inside = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if ay != by:
            inside ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return inside


def grow(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


class Picture:
    def __init__(self, night):
        self.night, self.colors, self.layers = night, NIGHT if night else DAY, []

    def _layer(self, chars, off, more):
        used = {c for row in chars for c in row} & set(self.colors)
        n = {"kind": "pixels", "cell": CELL, "at": AT, "off": off, "rows": ["".join(r) for r in chars], "colors": {k: self.colors[k] for k in sorted(used)}}
        n.update(more)
        self.layers.append(n)
        return n

    def ground(self, v):
        """The standing picture, every dot of it."""
        self._layer(np.where(dither(np.clip(v, 0, 1)), "i", "p"), [0, 0], {"tile": True, "depth": .2})

    def over(self, ink, paper=None, col=0, row=0, moves=None, tile=False, depth=.5, halo=0):
        """Something on top: `ink` and `paper` are masks of its own size, its upper left dot at (col, row) of the picture."""
        paper = np.zeros_like(ink) if paper is None else paper
        if halo:
            paper = paper | (grow(ink | paper, halo) & ~ink)
        chars = np.where(ink, "i", np.where(paper, "p", "."))
        h, w = ink.shape
        off = [0 if tile else int((col + w / 2 - W / 2) * CELL), int((row + h / 2 - H / 2) * CELL)]
        more = {"depth": depth}
        if w % 2:
            off[0] = off[0]
        if moves:
            more["moves"] = [moves] if isinstance(moves, dict) else moves
        if tile:
            more["tile"] = True
        return self._layer(chars, off, more)


def turns(every, n, q):
    """Picture q of n shows in its part of the time."""
    keys = [[0, 1], [1 / n, 0], [1, 0]] if q == 0 else [[0, 0], [q / n, 1], [1, 1]] if q == n - 1 else [[0, 0], [q / n, 1], [(q + 1) / n, 0], [1, 0]]
    return {"what": "alpha", "every": every, "keys": [[round(a, 5), b] for a, b in keys], "ease": "step"}


def steps(what, every, values):
    """Goes through the values (in dots), one after the other."""
    keys = [[round(i / len(values), 5), v * CELL] for i, v in enumerate(values)]
    return {"what": what, "every": every, "keys": keys + [[1, values[-1] * CELL]], "ease": "step"}


def glide(what, every, dots):
    return {"what": what, "every": every, "keys": [[0, 0], [1, dots * CELL]], "ease": "line"}


def grid(h, w):
    return np.mgrid[0:h, 0:w].astype(float)


def write(here, name, about, tags, paint, loop):
    here = pathlib.Path(here).resolve().parent
    for night in (False, True):
        p = Picture(night)
        paint(p)
        top, low = (DAY["i"], DAY["p"]) if not night else (NIGHT["p"], NIGHT["p"])
        live = {"format": 1, "loop": loop, "fps": 12, "clock": 1.0, "still": 2.0,
                "ground": {"colors": [top, top, low, low], "at": [0, .6, .601, 1]}, "layers": p.layers}
        (here / ("live-night.json" if night else "live.json")).write_text(json.dumps(live, separators=(",", ":")) + "\n")
        print(here.name, "night" if night else "day", len(p.layers), "layers", len(json.dumps(live)) // 1024, "KB")
    (here / "wallpaper.json").write_text(json.dumps({"id": here.name, "name": name, "kind": "live", "category": "live-pixels", "order": 130, "about": about,
                                                     "added": "2027-01-01", "tags": ["e-paper", "black and white", "dot matrix", "day and night", "calm"] + tags,
                                                     "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "light": "day"}, indent=2) + "\n")

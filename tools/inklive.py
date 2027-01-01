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
K = 1                                                            # fine dots to a coarse one


def fine():
    """Dots of 5/3 units in place of 3. Places and sizes are still said in coarse dots. Returns the new Y, X."""
    global K, CELL
    K, CELL = 1.8, 5 / 3
    return (np.mgrid[0:round(H * K), 0:round(W * K)] + .5) / K - .5


def strip(h):
    """For a fine thing that repeats: 256 dots wide, as wide as a picture may be. Returns y in coarse dots and x as the number of the dot."""
    j, i = np.mgrid[0:round(h * K), 0:256].astype(float)
    return (j + .5) / K - .5, i


def FULL():
    return (Y, X) if K == 1 else (np.mgrid[0:round(H * K), 0:round(W * K)] + .5) / K - .5


def dither(v):
    h, w = v.shape
    return v > np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def noise(seed, x, n=(2, 5, 11, 23)):
    """Smooth, and the same again after 256 columns, so the repeat has no seam."""
    r = np.random.default_rng(seed)
    return sum(np.sin(x * k * 2 * np.pi / W + r.uniform(0, 6.283)) * n[0] / k for k in n) / 1.8


def ellipse(cx, cy, rx, ry, y=None, x=None):
    y, x = (FULL() if y is None else (y, x))
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def seg(x0, y0, x1, y1, r, y=None, x=None):
    y, x = (FULL() if y is None else (y, x))
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(x - x0 - t * dx, y - y0 - t * dy) <= r


def poly(pts, y=None, x=None):
    y, x = (FULL() if y is None else (y, x))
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
        if K != 1:                                               # too large for one: four pieces, wide enough for a phone on its side
            on = dither(np.clip(v, 0, 1))
            h, w = on.shape
            for a in (0, h // 2):
                for b in (0, w // 2):
                    m = on[a:a + h - h // 2 if a else h // 2, b:b + w - w // 2 if b else w // 2]
                    self.over(m, ~m, b / K, a / K, depth=.2)
            return
        self._layer(np.where(dither(np.clip(v, 0, 1)), "i", "p"), [0, 0], {"tile": True, "depth": .2})

    def over(self, ink, paper=None, col=0, row=0, moves=None, tile=False, depth=.5, halo=0):
        """Something on top: `ink` and `paper` are masks of its own size, its upper left dot at (col, row) of the picture."""
        paper = np.zeros_like(ink) if paper is None else paper
        if halo:
            paper = paper | (grow(ink | paper, halo) & ~ink)
        chars = np.where(ink, "i", np.where(paper, "p", "."))
        if not tile:                                             # no bigger than what it shows
            ys, xs = np.nonzero(chars != ".")
            chars = chars[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            col, row = col + xs.min() / K, row + ys.min() / K
        h, w = chars.shape
        off = [0 if tile else round(col * 3 + (w * CELL - W * 3) / 2, 3), round(row * 3 + (h * CELL - H * 3) / 2, 3)]
        more = {"depth": depth}
        if moves:
            more["moves"] = [moves] if isinstance(moves, dict) else moves
        if tile:
            more["tile"] = True
        return self._layer(chars, off, more)


def turns(every, n, q):
    """Picture q of n shows in its part of the time."""
    keys = [[0, 1], [1 / n, 0], [1, 0]] if q == 0 else [[0, 0], [q / n, 1], [1, 1]] if q == n - 1 else [[0, 0], [q / n, 1], [(q + 1) / n, 0], [1, 0]]
    return {"what": "alpha", "every": every, "keys": [[round(a, 5), b] for a, b in keys], "ease": "step"}


def snap(v):
    """So many coarse dots, in units, as a whole number of the dots in use."""
    return v * 3 if K == 1 else round(v * 3 / CELL) * CELL


def steps(what, every, values):
    """Goes through the values (in dots), one after the other."""
    keys = [[round(i / len(values), 5), snap(v)] for i, v in enumerate(values)]
    return {"what": what, "every": every, "keys": keys + [[1, snap(values[-1])]], "ease": "step"}


def glide(what, every, dots):
    return {"what": what, "every": every, "keys": [[0, 0], [1, snap(dots)]], "ease": "line"}


def grid(h, w):
    return np.mgrid[0:h, 0:w].astype(float) if K == 1 else (np.mgrid[0:round(h * K), 0:round(w * K)] + .5) / K - .5


def best_second(layers, loop):
    """The second for the preview: when what crosses or rises through the picture is in view."""
    from smooth_live import moved
    movers = []
    for n in layers:
        far = [abs(k[1]) for m in n.get("moves", []) if m["what"] in "xy" and m.get("ease") == "line" for k in m["keys"]]
        if not n.get("tile") and far and max(far) > 120:
            movers.append((n, sum(c != "." for r in n["rows"] for c in r) * n["cell"] ** 2, len(n["rows"][0]) * n["cell"]))

    def seen(t):
        total = 0.0
        for n, area, wide in movers:
            m = moved(n, t)
            x = n["off"][0] + m["x"]
            inside = max(0.0, min(x + wide / 2, 170) - max(x - wide / 2, -170)) / min(wide, 340)
            total += area * inside * m["alpha"]
        return total

    if not movers:
        return 2.0
    return max((i / 2 for i in range(2, loop * 2 - 1)), key=lambda t: (round(seen(t)), -abs(t - 2)))


def write(here, name, about, tags, paint, loop):
    here = pathlib.Path(here).resolve().parent
    for night in (False, True):
        p = Picture(night)
        paint(p)
        top, low = (DAY["i"], DAY["p"]) if not night else (NIGHT["p"], NIGHT["p"])
        live = {"format": 1, "loop": loop, "fps": 12, "clock": 1.0, "still": best_second(p.layers, loop),
                "ground": {"colors": [top, top, low, low], "at": [0, .6, .601, 1]}, "layers": p.layers}
        (here / ("live-night.json" if night else "live.json")).write_text(json.dumps(live, separators=(",", ":")) + "\n")
        print(here.name, "night" if night else "day", len(p.layers), "layers", len(json.dumps(live)) // 1024, "KB")
    (here / "wallpaper.json").write_text(json.dumps({"id": here.name, "name": name, "kind": "live", "category": "live-pixels", "order": 130, "about": about,
                                                     "added": "2027-01-01", "tags": ["e-paper", "black and white", "dot matrix", "day and night", "calm"] + tags,
                                                     "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "light": "day"}, indent=2) + "\n")


# ---- parts that many pictures share (coarse dots only)

def sky(p, seed=1, stars=70, deep=34, low=.05):
    """By day ink overhead that thins to paper, by night black with stars."""
    if not p.night:
        return np.clip((deep - Y) / deep, 0, 1) + low
    v = 0 * Y
    r = np.random.default_rng(seed)
    for _ in range(stars):
        v[int(r.integers(3, 90)), int(r.integers(W))] = 1
    return v


def put(p, v, m, day, night, rim=True):
    """A shape on the standing picture with a clear line round it. `day` and `night` are its tones."""
    if rim:
        v = np.where(grow(m) & ~m, 0 if p.night == "never" else (1 if not p.night else .8), v)
    return np.where(m, night if p.night else day, v)


def land(p, v, top, day, night):
    """Ground from the line `top` down."""
    m = Y >= top
    v = np.where(m, night if p.night else day, v)
    return np.where(m & (Y < top + 1.5), .8 if p.night else 1, v)


def water(p, v, top):
    m = Y >= top
    d = np.clip((Y - top) / 60, 0, 1)
    v = np.where(m, (.06 + .14 * d) if p.night else (.16 + .36 * d), v)
    v = np.where(m & (Y.astype(int) % 5 == 0) & (np.sin(X * 2 * np.pi * 11 / W + Y * 1.7) > .6), .45 if p.night else .8, v)
    return np.where(m & (Y < top + 1), .6 if p.night else 1, v)


def orb(p, v, cx, cy, r):
    """The sun by day, a crescent by night."""
    m = ellipse(cx, cy, r, r)
    if p.night:
        m = m & ~ellipse(cx + r * .5, cy - r * .35, r * .95, r * .95)
        return np.where(m, 1, v)
    v = np.where(grow(m, 2), 1, v)
    return np.where(grow(m), 0, v)


def thing(p, m, col, row, fill=1.0, moves=None, tile=False, depth=.6, keep=None):
    """A moving shape: dark (pale by night), `fill` of its inside in dots, `keep` a mask of it left bare, and a halo that lifts it off the picture."""
    ink = m & dither(np.full(m.shape, fill))
    ink |= m & grow(~m)                                          # its own edge is always whole
    ink |= m & (fill >= 1)
    if keep is not None:
        ink &= ~keep
    p.over(ink, m & ~ink, col, row, moves, tile, depth, halo=1)


def frames(p, masks, col, row, every, fill=1.0, depth=.6):
    for q, m in enumerate(masks):
        thing(p, m, col, row, fill, turns(every, len(masks), q), depth=depth)


def travel(p, m, row, every, start, end, fill=1.0, keep=None, phase=0.0, bob=False):
    """Goes across from column `start` to `end`, both outside any screen, so the jump back is never seen."""
    moves = [{"what": "x", "every": every, "keys": [[0, 0], [1, snap(end - start)]], "ease": "line", "phase": phase}]
    if bob:
        moves.append(steps("y", 4, [0, -1, -1, 0, 0, 1, 1, 0]))
    thing(p, m, start, row, fill, moves, depth=.7, keep=keep)


def rise(p, m, col, y0, y1, every, phase, fill=1.0, sway=2):
    """Goes from row y0 to row y1, comes and goes unseen."""
    y = {"what": "y", "every": every, "keys": [[0, 0], [1, snap(y1 - y0)]], "ease": "line", "phase": phase}
    x = {"what": "x", "every": every, "keys": [[i / 8, snap((0, 1, 1, 0, -1, -1, 0, 1, 0)[i] * sway)] for i in range(9)], "ease": "step", "phase": phase}
    a = {"what": "alpha", "every": every, "keys": [[0, 0], [.04, 1], [.94, 0], [1, 0]], "ease": "step", "phase": phase}
    thing(p, m, col, y0, fill, [y, x, a])


def weather(p, kind, n=30, seed=6, top=0, h=120):
    """Snow, rain, leaves or petals: 16 pictures of a tile 64 wide that repeats every 48 rows."""
    r = np.random.default_rng(seed)
    bits = [(int(r.integers(64)), int(r.integers(48)), int(r.integers(2))) for _ in range(n)]
    for q in range(16):
        y, x = grid(h, 64)
        m = np.zeros(y.shape, bool)
        for fx, fy, big in bits:
            drift = {"snow": 1.6, "rain": 0, "leaf": 4, "petal": 3}[kind]
            dx = int(round(drift * np.sin(q / 16 * 2 * np.pi + fx)))
            for base in range(-48, h, 48):
                yy = base + fy + q * 3
                if kind == "rain":
                    m |= (x == (fx - (yy - base) // 8) % 64) & (y >= yy) & (y < yy + 5)
                elif kind == "snow":
                    m |= (np.abs(x - (fx + dx) % 64) <= big * .6) & (np.abs(y - yy) <= big * .6)
                else:
                    a = 1.9 if (q + fx) % 4 < 2 else .8
                    m |= ((x - (fx + dx) % 64) / a) ** 2 + ((y - yy) / (2.7 - a)) ** 2 <= 1
        p.over(m, grow(m) & ~m, 0, top, turns(4 if kind != "rain" else 1, 16, q), tile=True, depth=.9)


def drift(p, what, row, every=24, seed=4, sign=1):
    """Clouds or birds, once round the screen."""
    r = np.random.default_rng(seed)
    y, x = grid(30, 256)
    m = np.zeros(y.shape, bool)
    for cx in (34, 118, 208):
        cy = int(r.integers(10, 18))
        if what == "clouds":
            m |= (ellipse(cx, cy, 18, 5, y, x) | ellipse(cx - 6, cy - 4, 9, 7, y, x) | ellipse(cx + 8, cy - 2, 8, 6, y, x)) & (y < cy + 3)
        else:
            for dx, dy in ((0, 0), (13, 6)):
                bx, by = cx + dx, cy + dy
                m |= seg(bx, by, bx - 3, by - 2, .7, y, x) | seg(bx - 3, by - 2, bx - 5, by, .5, y, x) | seg(bx, by, bx + 3, by - 2, .7, y, x) | seg(bx + 3, by - 2, bx + 5, by, .5, y, x)
    if what == "clouds":
        edge = grow(m) & ~m
        p.over(edge, m, 0, row, [glide("x", every, 256 * sign)], True, .35)
    else:
        p.over(m, None, 0, row, [glide("x", every, 256 * sign)], True, .8, halo=1)


def waves(p, rows):
    for k, row in enumerate(rows):
        y, x = grid(9, 256)
        crest = (np.abs(y - 4 + 3 * np.abs(np.sin((x + k * 13) * np.pi / 32)) ** .6 - 1) < .8) & (np.sin((x + k * 29) * np.pi / 16) > -.2)
        every = (8, 6, 4, 3)[k % 4]
        shift = [(-1) ** k * round(64 * i / (every * 4)) for i in range(every * 4)]
        p.over(crest, grow(crest) & ~crest if not p.night else None, 0, row - 4, [steps("x", every, shift)], True, .7)


def steam(p, col, row, h=36, every=2):
    """Smoke or steam that climbs from (col, row) and thins."""
    for q in range(8):
        y, x = grid(h + 6, 30)
        m = np.zeros(y.shape, bool)
        for i in range(4):
            a = (i + q / 8) / 4
            m |= ellipse(14 + 5 * np.sin(a * 7), h - h * .85 * a, 1.5 + 5 * a, 1.5 + 4 * a, y, x) & dither(np.full(y.shape, .95 - .75 * a))
        p.over(m, grow(m) & ~m if not p.night else None, col - 14, row - h, turns(every, 8, q))


def blinks(p, spots, every=4, size=1.2):
    """Small lights that come and go: windows, stars, fireflies."""
    for i, (col, row) in enumerate(spots):
        y, x = grid(9, 9)
        m = (np.abs(x - 4) + np.abs(y - 4) <= size * 2)
        a = {"what": "alpha", "every": every, "keys": [[0, 1], [.5, 0], [1, 0]], "ease": "step", "phase": (i * .37) % 1}
        p.over(m, grow(m) & ~m, col - 4, row - 4, [a], depth=.8)


def local(h, w):
    """A canvas for one moving thing, w x h dots: ellipse, line, shape, and its x and y."""
    y, x = grid(h, w)
    return (lambda *a: ellipse(*a, y, x)), (lambda *a: seg(*a, y, x)), (lambda pts: poly(pts, y, x)), x, y


def orbit(p, m, cx, cy, rx, ry, every, phase=0.0, fill=1.0, n=48, keep=None):
    """A small thing going round the middle (cx, cy)."""
    h, w = m.shape
    mv = []
    phase = (int(phase * n) + .5) / n                            # half a step in, so rounding cannot tip a step at the seam
    for what, r, f in (("x", rx, np.cos), ("y", ry, np.sin)):
        k = [[i / n, snap(round(float(r * f(i / n * 6.283185))))] for i in range(n)]
        mv.append({"what": what, "every": every, "keys": k + [[1, k[-1][1]]], "ease": "step", "phase": phase})
    thing(p, m, int(cx - w / 2), int(cy - h / 2), fill, mv, keep=keep)


def grass(v, p, top, n=200, seed=2, tall=9):
    r = np.random.default_rng(seed)
    for _ in range(n):
        gx, gy = int(r.integers(W)), int(r.integers(top, 165))
        v = np.where(seg(gx, gy, gx + int(r.integers(-3, 4)), gy - int(r.integers(3, tall)), .5), .45 if p.night else .9, v)
    return v

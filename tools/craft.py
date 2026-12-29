"""Materials for themes and their wallpapers: cloth, seams, relief, soft light. Needs numpy.
Lengths are in units: a wallpaper is 360 of them along its shorter side, an icon plate 108, and a card has 3 pixels for one.
Colors inside are linear light, 0 to 1. show() turns them into a picture."""
import math
import numpy as np
from PIL import Image
from render import noise, fbm, step

F = np.float32


def lin(h):
    """#RRGGBB as linear light."""
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F) ** 2.2


def show(a):
    return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))


def film(a, white=1.0):
    """Bright light rolls off softly and keeps its color, as in a photo."""
    top = a.max(-1, keepdims=True)
    k = np.where(top > 0.6, 0.6 + 0.4 * (1 - np.exp(-(top - 0.6) / 0.4)), top) / np.maximum(top, 1e-5)
    out = a * k
    return np.clip(out + (top - top * k) * 0.22, 0, 1) * white


def grain(a, much=0.007, seed=1):
    """Fine grain over the finished picture, so that wide soft shades do not break into rings when the file is made small."""
    r = np.random.default_rng(seed).normal(0, much, a.shape[:2]).astype(F)
    return np.clip(np.clip(a, 0, 1) ** (1 / 2.2) + r[..., None], 0, 1) ** 2.2


def mix(a, b, t):
    t = np.clip(t, 0, 1)
    return a + (b - a) * (t[..., None] if np.ndim(t) and np.ndim(t) < max(np.ndim(a), np.ndim(b)) or np.ndim(a) == 1 and np.ndim(t) else t)


def grid(w, h, short=360.0, over=1.0):
    """x and y in units, from the middle. over: how many samples for a pixel."""
    n, m = round(w * over), round(h * over)
    k = short / min(w, h) / over
    return ((np.arange(n, dtype=F) + 0.5 - n / 2) * k)[None, :].repeat(m, 0), ((np.arange(m, dtype=F) + 0.5 - m / 2) * k)[:, None].repeat(n, 1)


def blur(a, r):
    """Three box blurs, r in samples. Edges go on as they are."""
    r = int(round(r))
    if r < 1:
        return a
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0)] * a.ndim
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, "edge"), axis=axis, dtype=np.float64)
            n = a.shape[axis]
            hi, lo = [slice(None)] * a.ndim, [slice(None)] * a.ndim
            hi[axis], lo[axis] = slice(2 * r + 1, 2 * r + 1 + n), slice(0, n)
            a = ((c[tuple(hi)] - c[tuple(lo)]) / (2 * r + 1)).astype(F)
    return a


def relief(h, per, sun=(-0.5, -0.7, 0.75), deep=1.0):
    """Light on a surface of height h (units), per samples for one unit. 1 is flat."""
    gy, gx = np.gradient(h * per * deep)
    s = np.array(sun, F) / np.linalg.norm(sun)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    return np.maximum((-gx * s[0] - gy * s[1] + s[2]) * n, 0) / s[2]


def gloss(h, per, sun=(-0.45, -0.6, 0.66), sharp=60, deep=1.0):
    """The shine of a smooth thing: glaze, enamel, chrome."""
    gy, gx = np.gradient(h * per * deep)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    s = np.array(sun, F) / np.linalg.norm(sun)
    half = s + np.array([0, 0, 1], F)
    half /= np.linalg.norm(half)
    return np.clip((-gx * half[0] - gy * half[1] + half[2]) * n, 0, 1) ** sharp


# ---- Shapes: distance in units, negative inside
def rounded(x, y, a, b, r):
    p, q = np.abs(x) - a + r, np.abs(y) - b + r
    return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r


def polygon(x, y, pts):
    d, s = np.full(x.shape, 1e9, F), np.ones(x.shape, F)
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i - 1]
        ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c = np.stack([y >= ay, y < by, ex * wy > ey * wx])
        s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s * np.sqrt(d)


def stroke(x, y, pts):
    """Distance to a line through points, and how far along it one is."""
    d, along, run = np.full(x.shape, 1e9, F), np.zeros(x.shape, F), 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        ex, ey = bx - ax, by - ay
        l = math.hypot(ex, ey) or 1e-6
        t = np.clip(((x - ax) * ex + (y - ay) * ey) / (l * l), 0, 1)
        e = np.hypot(x - ax - ex * t, y - ay - ey * t)
        along, d = np.where(e < d, run + t * l, along), np.minimum(d, e)
        run += l
    return d, along


def cover(d, soft):
    """How much of a sample a shape covers. soft: the size of a sample in units."""
    return np.clip(0.5 - d / soft, 0, 1)


# ---- Cloth
def weave(x, y, thread=1.2, seed=0, slub=0.5):
    """Plain weave, about 1. Threads have thick and thin places, as when they were made by hand."""
    warp = np.sin(math.pi * 2 * (x + 0.22 * noise(x * 0.12, y * 0.03, seed)) / thread)
    weft = np.sin(math.pi * 2 * (y + 0.22 * noise(x * 0.03, y * 0.12, seed + 1)) / thread)
    long = noise(x / thread * 0.9, y * 0.035, seed + 2) + noise(x * 0.035, y / thread * 0.9, seed + 3)
    return 1 + 0.10 * warp * weft + 0.05 * (warp + weft) + slub * 0.10 * long


class Patchwork:
    """Cloth sewn from pieces. cut() divides a place along seams; then piece, seam and along say for every sample
    which piece it is in, how far the next seam is, and where along that seam it stands."""

    def __init__(self, x, y, seed=1):
        self.x, self.y, self.r = x, y, np.random.RandomState(seed)
        self.piece, self.seam, self.along = np.zeros(x.shape, np.int32), np.full(x.shape, 1e3, F), np.zeros(x.shape, F)
        self.side = np.zeros(x.shape, F)                         # which side of its seam: the folded one is thicker
        self.pieces = []

    def cut(self, l, t, r, b, least, slant=0.05, uneven=0.3, stop=0.0):
        self._cut(np.ones(self.x.shape, bool), l, t, r, b, least, slant, uneven, stop)
        return self

    def _line(self, m, px, py, dx, dy):
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        d = (self.x[m] - px) * -dy + (self.y[m] - py) * dx
        near = np.abs(d) < np.abs(self.seam[m])
        s = self.seam[m]
        s[near] = np.abs(d)[near]
        self.seam[m] = s
        a = self.along[m]
        a[near] = ((self.x[m] - px) * dx + (self.y[m] - py) * dy)[near]
        self.along[m] = a
        q = self.side[m]
        q[near] = np.sign(d)[near]
        self.side[m] = q
        out = np.zeros(m.shape, bool)
        out[m] = d > 0
        return out

    def _cut(self, m, l, t, r, b, least, slant, uneven, stop):
        w, h, q = r - l, b - t, self.r
        small = max(w, h) < least * 1.75 or min(w, h) < least * 0.55 or q.rand() < stop and max(w, h) < least * 4
        if small or not m.any():
            self.piece[m] = len(self.pieces)
            self.pieces.append((l, t, r, b))
            return
        k = 0.5 + q.uniform(-uneven, uneven)
        lean = q.uniform(-slant, slant) if q.rand() < 0.6 else 0
        if w * q.uniform(0.75, 1.33) > h:
            c = l + w * k
            right = ~self._line(m, c, (t + b) / 2, lean, 1) & m
            self._cut(m & ~right, l, t, c, b, least, slant, uneven, stop)
            self._cut(right, c, t, r, b, least, slant, uneven, stop)
        else:
            c = t + h * k
            low = self._line(m, (l + r) / 2, c, 1, lean)
            self._cut(m & ~low, l, t, r, c, least, slant, uneven, stop)
            self._cut(low, l, c, r, b, least, slant, uneven, stop)


def stitches(d, along, at, every, long, thick, soft, lean=0.0):
    """Small stitches in a row beside a seam: at is how far from it. Gives how much thread covers a sample."""
    u = np.mod(along + lean * (d - at), every) - every / 2
    return cover(np.maximum(np.abs(d - at) - thick / 2, np.abs(u) - long / 2) , soft)


def leaves(x, y, twig, size, seed=0, count=9, thin=0.34):
    """The shadow of a twig with leaves: 0 outside, 1 inside. twig: points."""
    r = np.random.RandomState(seed)
    out = cover(stroke(x, y, twig)[0] - size * 0.045, size * 0.05)
    p = np.array(twig, float)
    for i in range(count):
        k = (i + 0.6) / count * (len(p) - 1)
        j = min(int(k), len(p) - 2)
        q = p[j] + (p[j + 1] - p[j]) * (k - j)
        way = math.atan2(*(p[j + 1] - p[j])[::-1]) + (1 if i % 2 else -1) * r.uniform(0.5, 1.15)
        s = size * r.uniform(0.7, 1.15)
        u = (x - q[0]) * math.cos(way) + (y - q[1]) * math.sin(way)
        v = -(x - q[0]) * math.sin(way) + (y - q[1]) * math.cos(way)
        t = np.clip(u / s, 0, 1)
        wide = thin * s * np.sin(math.pi * t ** 0.8) * 0.5
        out = np.maximum(out, np.where((u > 0) & (u < s), cover(np.abs(v) - wide, size * 0.05), 0))
    return out


# ---- What a theme is made of
PLATE, CARD = 432, 3                                              # pixels of a plate, and for one unit of a card


def seamless(make, n, over=96):
    """make(x, y) in pixels becomes a tile that repeats: its ends are blended into its beginnings."""
    m = n + over
    a = make(*(v.astype(F) for v in np.meshgrid(np.arange(m), np.arange(m))))
    k = np.linspace(0, 1, over, dtype=F)
    k = k * k * (3 - 2 * k)
    for axis in (0, 1):
        a = np.moveaxis(a, axis, 0)
        w = k.reshape((over,) + (1,) * (a.ndim - 1))
        a = np.concatenate([a[:over] * w + a[n:n + over] * (1 - w), a[over:n]])
        a = np.moveaxis(a, 0, axis)
    return a


def band(slice_, mid, corner, over=2):
    """Places for a border in nine parts: x, y from the middle, the distance to the outer edge (negative inside), and a
    name for each part of it: 0 to 3 the corners, 4 to 7 the sides (top, right, foot, left), with how far along one is."""
    n = round((2 * slice_ + mid) * CARD * over)
    half = (2 * slice_ + mid) / 2
    v = (np.arange(n, dtype=F) + 0.5) / CARD / over - half
    x, y = np.meshgrid(v, v)
    d = rounded(x, y, half, half, corner)
    e = mid / 2
    side = np.where((np.abs(x) <= e) & (y < 0) & (np.abs(y) > np.abs(x)), 4, np.where((np.abs(y) <= e) & (x > 0) & (np.abs(x) >= np.abs(y)), 5, np.where((np.abs(x) <= e) & (y > 0) & (np.abs(y) > np.abs(x)), 6, np.where(np.abs(y) <= e, 7, np.where(y < 0, np.where(x < 0, 0, 1), np.where(x > 0, 2, 3))))))
    along = np.where((side == 4) | (side == 6), x + e, y + e)
    return x, y, d, side, along, 1 / CARD / over


def keep(a, alpha, path, size=None, quality=92):
    """Linear color and how solid it is, as a small file."""
    im = show(a).convert("RGBA")
    im.putalpha(Image.fromarray((np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)))
    if size:
        im = im.resize(size, Image.LANCZOS)
    path.parent.mkdir(exist_ok=True)
    if np.min(alpha) >= 1:
        im = im.convert("RGB")
    im.save(path, "WEBP", quality=quality, method=6, alpha_quality=95)


# ---- A wallpaper in four lights: first light, day, evening, night
def finish(job):
    here, paint, name, i, peak, over, quality = job
    from render import SCENE, save, save_depth, save_front
    size = SCENE[name]
    a, before, depth = paint(name, i, over)
    a = np.asarray(show(a).resize(size, Image.LANCZOS), F) / 255
    m = np.asarray(Image.fromarray((np.clip(before, 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS), F) / 255
    save(a, here / f"{name}-{i}.webp", size, quality)
    save_front(a, m, here / f"front-{name}-{i}.webp", size, peak)
    if i == 1:
        save_depth(depth, here / f"depth-{name}.webp")


def scene(file, about, paint, peak, over=1.5, jobs=4, quality=88, lights=(0, 1, 2, 3)):
    """paint(name, light, over) gives the picture in linear light, what of it stands before the clock, and how near things
    are, 0 to 1. lights: day is 1 and night is 3, two are enough. peak: where the top of the subject is, for tall and wide. "quick <folder> [tall|wide] [0-3]" only looks."""
    import json, pathlib, sys
    from concurrent.futures import ProcessPoolExecutor
    here = pathlib.Path(file).parent
    if "quick" in sys.argv:
        out = pathlib.Path(sys.argv[2])
        name = "wide" if "wide" in sys.argv else "tall"
        for i in [int(v) for v in sys.argv[3:] if v.isdigit()] or [1, 3]:
            show(paint(name, i, 1.0)[0]).save(out / f"{here.name}-{name}-{i}.png")
        return
    o = {"id": here.name, "kind": "scene", "category": "made-by-hand", "added": "2026-12-27", **about}
    o["lights"] = [{"at": i, "tall": f"tall-{i}.webp", "wide": f"wide-{i}.webp", "frontTall": f"front-tall-{i}.webp", "frontWide": f"front-wide-{i}.webp"} for i in lights]
    o.update({"peak": {k: [0.5, round(v, 4)] for k, v in peak.items()}, "depthTall": "depth-tall.webp", "depthWide": "depth-wide.webp", "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers"})
    with ProcessPoolExecutor(jobs) as pool:                       # each needs about a gigabyte
        list(pool.map(finish, [(here, paint, n, i, peak[n], over, quality) for n in ("tall", "wide") for i in lights]))
    first = ("id", "name", "kind", "category", "order", "about", "added", "tags")
    (here / "wallpaper.json").write_text(json.dumps({k: o[k] for k in (*first, *(k for k in o if k not in first)) if k in o}, indent=2) + "\n")
    print(here.name, o["peak"])

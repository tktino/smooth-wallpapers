"""Wet paint on a large sheet, in the hand of the Watercolor icons: what the paint takes from the light is added up as a logarithm, so washes glaze over each other like glass.
Every wash pools at its edge, runs, settles in the grain; light is paper left bare."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
F = np.float32
PAPER = np.array([.985, .955, .885], F)
rgb = lambda c: np.array([int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], F) / 255
ink = lambda c: -np.log(np.clip(rgb(c), .02, .995))
step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def blur(a, r):
    r = int(round(r))
    if r < 1: return a
    n = 2 * r + 1
    for _ in range(2):
        for x in (0, 1): q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])).astype(F) / n
    return a


def curve(pts, n=14, closed=False):
    """A soft line through points."""
    p = np.array(pts, float); q = np.r_[p[-1:], p, p[:2]] if closed else np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; t = np.linspace(0, 1, n, False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + ([] if closed else [p[-1:]]))


class Sheet:
    """All places and sizes are those of the full picture; s: how large it is painted."""
    def __init__(s, W, H, k=1., seed=1):
        s.k, s.w, s.h, s.seed, s.i = k, round(W * k), round(H * k), seed, 0; s.t = np.zeros((s.h, s.w, 3), F); s.y, s.x = np.mgrid[0:s.h, 0:s.w].astype(F) / k; s.keep = {}
        s.grain = .45 * s.noise(3.2, 11) + .7 * s.noise(7, 12) + .5 * s.noise(13, 14); s.grain /= s.grain.std()

    def noise(s, r, seed, ry=None):
        """Soft clouds about r wide, around 0 and 1 strong."""
        key = (r, seed, ry)
        if key not in s.keep:
            rx, ry_ = max(r * s.k, 1), max((ry or r) * s.k, 1); g = np.random.default_rng(seed + 1000 * s.seed); n = (int(s.h / ry_) + 4, int(s.w / rx) + 4); a = Image.fromarray(g.normal(0, 1, n).astype(F), "F"); m = np.asarray(a.resize((s.w, s.h), Image.BICUBIC, box=(1.5, 1.5, 1.5 + s.w / rx, 1.5 + s.h / ry_)), F); s.keep[key] = m / m.std()
        return s.keep[key]

    def bend(s, a, much, seed=0):
        """The same field, pulled about as wet paint is."""
        yy, xx = np.mgrid[0:s.h, 0:s.w]; u, v = (much * s.k * (s.noise(170, 21 + seed + j) + .45 * s.noise(64, 25 + seed + j) + .2 * s.noise(26, 29 + seed + j)) for j in (0, 2)); return a[np.clip((yy + u).astype(int), 0, s.h - 1), np.clip((xx + v).astype(int), 0, s.w - 1)]

    def flow(s, i=0):
        key = ("flow", i)
        if key not in s.keep: s.keep[key] = s.bend(.7 * s.noise(260, 31 + i) + .4 * s.noise(110, 41 + i), 34, i % 3) + .12 * s.noise(38, 51 + i)
        return s.keep[key]

    def lap(s, line, c, much, fall, side=1, wob=1.6, stay=None, **q):
        """A second wash over a dry one, drawn out with water: its edge is lost nearly everywhere, and stands, dried hard, only where stay is 1. line: points from left to right."""
        l = curve(line, 16); y = np.interp(s.x[0], l[:, 0], l[:, 1]); d = (s.y - y[None]) * side + 26 * s.noise(130, 18) * (1 - (stay if stay is not None else 0)); m = s.rough((d > 0).astype(F), wob); lost = step(-75, 75, d)
        k = 0 if stay is None else stay; s.lay(m * k + lost * (1 - k), c, much, tone=np.exp(-np.maximum(d, 0) / (fall * (1 + .35 * s.noise(240, 17)).clip(.4, 2))), **{"pool": .6 * k, "wide": 9., **q})

    def bloom(s, x, y, r, a=1.):
        """Water that ran back into a drying wash: pale inside, with a frayed rim of pigment where it stopped."""
        t = np.arctan2(s.y - y, s.x - x); q = int(x + y); lobe = sum(v * np.sin(n * t + q * (n + 1.3)) for n, v in ((2, .10), (3, .10), (5, .07), (8, .045), (13, .03), (21, .02))); e = np.hypot(s.x - x, (s.y - y) * 1.2) - r * lobe + r * .06 * s.noise(24, 45) + 1.2 * s.noise(9, 46)
        s.t *= (1 - .34 * a * step(r, r * .35, e) + a * .20 * np.where(e > r, np.exp(-np.abs(e - r) / (r * .12)), np.exp(-((e - r) / 2.8) ** 2)) + .09 * a * np.exp(-((e - r * .66) / 2.2) ** 2))[..., None]

    def form(s, polys, wob=1., hard=1.):
        """What closed lines cover, with the unsteady edge of a wet brush. Lines inside others are holes."""
        polys = polys if isinstance(polys, list) else [polys]; m = np.zeros((s.h * 2, s.w * 2), bool)
        for p in polys: im = Image.new("L", (s.w * 2, s.h * 2)); ImageDraw.Draw(im).polygon([(x * s.k * 2, y * s.k * 2) for x, y in p], fill=255); m ^= np.asarray(im) > 0
        return s.rough(m.reshape(s.h, 2, s.w, 2).mean((1, 3)).astype(F), wob, hard)

    def rough(s, a, wob=1., hard=1.):
        if wob:
            s.i += 1; j = s.i % 7; u = (3.6 * s.noise(46, 61 + j) + 1.5 * s.noise(13, 71 + j)) * wob * s.k; v = (3.6 * s.noise(46, 81 + j) + 1.5 * s.noise(13, 91 + j)) * wob * s.k; yy, xx = np.mgrid[0:s.h, 0:s.w]; a = a[np.clip((yy + u).astype(int), 0, s.h - 1), np.clip((xx + v).astype(int), 0, s.w - 1)]
        return np.clip((blur(a, 1.6 * s.k) - .5) * 1.9 * hard + .5, 0, 1)

    def laps(s, g, c, much, n, y0, y1, w0, w1, l0, l1, where=1., slant=0.):
        """Long flat strokes of a wide brush, each with its dried edge."""
        for i in range(n):
            t = g.random(); y = y0 + (y1 - y0) * t; w = (w0 + (w1 - w0) * t) * g.uniform(.6, 1.3); l = (l0 + (l1 - l0) * t) * g.uniform(.6, 1.2); x = g.uniform(-.25 * l, s.w / s.k - .5 * l); q = [(x, y), (x + l * .3, y - w * .5), (x + l * .7, y - w * .38), (x + l, y + g.normal(0, 3)), (x + l * .75, y + w * .42), (x + l * .25, y + w * .5)]
            m = s.form(curve(q, 8, True), 2.2) * where; s.lay(m, c, much * g.uniform(.6, 1.2), pool=.8, wide=7., flow=.05, gran=.05)

    def strokes(s, lines, soft=0.):
        """Many lines: points, width at the start, width at the end."""
        im = Image.new("L", (s.w * 2, s.h * 2)); d = ImageDraw.Draw(im); z = 2 * s.k
        for p, a, b in lines:
            p = np.array(p, float) * z; n = len(p)
            for i in range(n - 1): w = (a + (b - a) * i / max(1, n - 2)) * z; d.line([tuple(p[i]), tuple(p[i + 1])], fill=255, width=max(1, round(w)))
            for i in range(0, n, 1): w = (a + (b - a) * i / max(1, n - 1)) * z / 2; x, y = p[i]; w > .8 and d.ellipse((x - w, y - w, x + w, y + w), fill=255)
        m = np.asarray(im, F).reshape(s.h, 2, s.w, 2).mean((1, 3)) / 255; return blur(m, soft * s.k) if soft else m

    def disc(s, x, y, a, b=None): return np.clip((1 - np.hypot((s.x - x) / a, (s.y - y) / (b or a))) * min(a, b or a) * s.k + .5, 0, 1)

    def dry(s, m, much=1.): s.t *= 1 - np.clip(m * much, 0, 1)[..., None]

    def lay(s, m, c, much=1., to=None, way=None, pool=1., flow=.17, gran=.15, bloom=(), back=1., tone=None, wide=16.):
        """Paint on m. to, way: a second color and where it is (0 to 1). tone: how much paint, place by place."""
        s.i += 1; near, far = (np.clip(1 - blur(m, r * s.k), 0, 1) * 2 for r in (2.6, wide)); d = .72 + flow * 1.15 * np.tanh(s.flow(s.i % 5) / 1.15) + pool * (.62 * np.clip(near, 0, 1) ** 1.6 + .24 * np.clip(far, 0, 1))
        for x, y, r in bloom:                                # water ran back: thin inside, a frayed dark rim where it stopped
            a = np.arctan2(s.y - y, s.x - x); q = int(x + y); lobe = sum(v * np.sin(n * a + q * (n + 1.3)) for n, v in ((2, .10), (3, .10), (5, .07), (8, .045), (13, .03), (21, .02))); e = np.hypot(s.x - x, (s.y - y) * 1.15) - r * lobe + r * .06 * s.noise(24, 45) + 1.2 * s.noise(9, 46)
            d = d - .30 * back * step(r, r * .3, e) + .26 * back * np.exp(-np.abs(e - r) / (r * .10)) * (e > r) + .26 * back * np.exp(-((e - r) / 2.6) ** 2) * (e <= r)
        if tone is not None: d = d * tone
        d = np.maximum(d * (1 - gran * s.grain), .03) * much * m; c0 = ink(c)
        if to is not None: k = np.clip(way + .10 * s.flow(s.i % 4), 0, 1)[..., None]; c0 = c0 * (1 - k) + ink(to) * k
        s.t += c0 * d[..., None]

    def drybrush(s, m, k=.2): return m * step(-.25, .35, s.grain * .8 + s.noise(20, 47, 5) * .5 + k)

    def picture(s):
        gy, gx = np.gradient(blur(s.grain, 1)); base = PAPER * (1 + .035 * (-gx - gy) * 1.4)[..., None]; return Image.fromarray((np.clip(base * np.exp(-s.t), 0, 1) * 255 + .5).astype(np.uint8))

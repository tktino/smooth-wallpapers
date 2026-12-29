"""Little Stones, laid anew: each thing is put together from beach finds. Whole rounded pebbles, few and large, fitted by size and turned along the form; sea glass, slate, shell and driftwood where the thing needs them. There is no ground: between the stones one sees what lies behind."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image

JASPER, BRICK, CORAL, AMBER, HONEY, SAND, MOSS, SAGE, SEA, DENIM, BLUE, SKY, PLUM, ROSE, QUARTZ, SMOKE, BASALT, WOOD, CREAM, GRAY, DOVE, TAUPE, RUST = "#C23B2B", "#96362B", "#E2704A", "#E08A26", "#EDB540", "#DDBF8C", "#4F8A48", "#93B07A", "#2D8F8A", "#3E6EA8", "#2A55A0", "#8FBFDC", "#7D5A93", "#E59A97", "#F3EDDF", "#A9ABA8", "#2E323D", "#A98660", "#E4D6BA", "#A4B8C6", "#B8BEBE", "#B68B66", "#AA5E38"
LAMP = np.array([-.50, -.62, .72]); LAMP = LAMP / np.linalg.norm(LAMP); HALF = LAMP + np.array([0, 0, 1.]); HALF = HALF / np.linalg.norm(HALF)
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
lin = lambda c: rgb(c) ** 2.2
P = lambda s: s if not isinstance(s, str) else [tuple(float(v) for v in q.split(",")) for q in s.split()]
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
at = lambda x, y, r, a: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
T = np.linspace(0, 2 * math.pi, 128, endpoint=False); M = 864


def disc(x, y, r, ry=None, n=48): return [(x + r * math.cos(t), y + (ry or r) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def turned(s, deg, x=54, y=54, k=1, X=0, Y=0):
    c, n = math.cos(math.radians(deg)) * k, math.sin(math.radians(deg)) * k; return [(x + (a - x) * c - (b - y) * n + X, y + (a - x) * n + (b - y) * c + Y) for a, b in P(s)]


def curve(pts, closed=False, n=10):
    """A smooth line through points."""
    p = [np.array(v, float) for v in P(pts)]; m = len(p); o = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2)); o += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return o if closed else o + [tuple(p[-1])]


def round_soft(r, w):
    """Smooth a ring of numbers."""
    f = np.fft.rfft(r); return np.fft.irfft(f * np.exp(-2 * (math.pi * w / 360) ** 2 * np.arange(len(f)) ** 2), len(r))


# ---- a stone: middle, two half widths, turn, an outline round it (1 is the plain oval), and what it is made of
def stone(c, x, y, rx, ry=None, a=0, kind=None, box=2.35, wild=.045, up=1., out=None, flat=2.8, **k):
    seed = int(abs(x * 731 + y * 397 + rx * 53) * 7) % 99991; g = np.random.default_rng(seed)
    if out is None: out = (np.abs(np.cos(T)) ** box + np.abs(np.sin(T)) ** box) ** (-1 / box) * (1 + sum(wild / n ** .5 * g.normal() * np.cos(n * T + g.uniform(0, 7)) for n in (1, 2, 3)))
    return dict(c=c, x=x, y=y, rx=rx, ry=ry or rx, a=math.radians(a), kind=kind or g.choice(["plain", "speck", "vein", "band", "mottle"], p=[.24, .26, .15, .17, .18]), up=up, out=out, flat=flat, seed=seed, **k)


def _whole(c, pts, kind=None, soft=13, gap=0., **k):
    """One stone from the points that belong to it."""
    p = np.asarray(pts, float); m = p.mean(0); v, e = np.linalg.eigh(np.cov((p - m).T)); ry, rx = 2 * np.sqrt(np.maximum(v, .05)); d = e[:, 1]; a = math.atan2(d[1], d[0]); q = p - m; u, w = (q @ d) / rx, (q @ np.array([-d[1], d[0]])) / ry
    t = np.arctan2(w, u) % (2 * math.pi); r = np.hypot(u, w); b = (t / (2 * math.pi) * 64).astype(int) % 64; o = np.zeros(64); np.maximum.at(o, b, r); n = np.nonzero(o)[0]; mid = (np.arange(64) + .5) / 64 * 2 * math.pi
    o = np.interp(T, mid[n], o[n], period=2 * math.pi); s = round_soft(o, soft); s = round_soft(np.minimum(s, o * 1.02), soft * .6); real = np.hypot(np.cos(T) * rx, np.sin(T) * ry); return stone(c, m[0], m[1], rx, ry, math.degrees(a), kind, out=np.maximum(s - gap / real, .25), **k)


def inside(q, X, Y):
    """Which points lie in a closed line."""
    q = P(q); r = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        if b != d: r ^= ((b > Y) != (d > Y)) & (X < (c - a) * (Y - b) / (d - b) + a)
    return r


def slab(c, poly, kind="slate", flat=16, soft=4, **k):
    """A flat piece with corners, only a little worn."""
    q = P(poly); d = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(q, q[1:] + q[:1]) for t in np.linspace(0, 1, 60, endpoint=False)]; X, Y = np.meshgrid(np.arange(min(v[0] for v in q), max(v[0] for v in q), .4), np.arange(min(v[1] for v in q), max(v[1] for v in q), .4)); m = inside(q, X, Y); p = np.stack([X[m], Y[m]], -1); s = _whole(c, p, kind, soft, flat=flat, **k)
    e = np.array(d) - (s["x"], s["y"]); u, w = (e[:, 0] * math.cos(s["a"]) + e[:, 1] * math.sin(s["a"])) / s["rx"], (e[:, 1] * math.cos(s["a"]) - e[:, 0] * math.sin(s["a"])) / s["ry"]; t = np.arctan2(w, u) % (2 * math.pi); o = np.argsort(t); s["out"] = round_soft(np.interp(T, t[o], np.hypot(u, w)[o], period=2 * math.pi), soft); return s


def fitted(colors, poly, n, holes=(), gap=.42, seed=1, uneven=.5, kind=None, soft=13, pull=(1, 1), **k):
    """Fill a form with n stones of unlike size that make room for each other. colors: a list, or what stone lies at x, y."""
    q = P(poly); x0, y0 = np.min(q, 0); x1, y1 = np.max(q, 0); h = max(.3, math.sqrt((x1 - x0) * (y1 - y0)) / 170); X, Y = np.meshgrid(np.arange(x0, x1, h), np.arange(y0, y1, h)); m = inside(q, X, Y)
    for o in holes: m &= ~inside(o, X, Y)
    p = np.stack([X[m], Y[m]], -1); g = np.random.default_rng(seed); c = p[g.choice(len(p), n, replace=False)]; r2 = len(p) * h * h / n / math.pi; w = g.uniform(-uneven, uneven, n) * r2; s = np.array(pull, float)
    for _ in range(40):
        d = (((p[:, None] - c[None]) * s) ** 2).sum(-1) - w; k_ = d.argmin(1); c = np.array([p[k_ == i].mean(0) if (k_ == i).sum() > 8 else p[g.integers(len(p))] for i in range(n)])
    k_ = ((((p[:, None] - c[None]) * s) ** 2).sum(-1) - w).argmin(1); out = []
    for i in range(n):
        v = p[k_ == i]
        if len(v) > 12: x, y = v.mean(0); out.append(_whole(colors(x, y) if callable(colors) else colors[int(g.integers(len(colors)))], v, kind, soft, gap, **k))
    return out


def laid(colors, poly, mids, holes=(), gap=.42, soft=13, kind=None, **k):
    """Fill a form with stones whose middles are told: each takes what is nearest to it."""
    q = P(poly); x0, y0 = np.min(q, 0); x1, y1 = np.max(q, 0); h = max(.3, math.sqrt((x1 - x0) * (y1 - y0)) / 170); X, Y = np.meshgrid(np.arange(x0, x1, h), np.arange(y0, y1, h)); m = inside(q, X, Y)
    for o in holes: m &= ~inside(o, X, Y)
    p = np.stack([X[m], Y[m]], -1); k_ = ((p[:, None] - np.array(mids, float)[None]) ** 2).sum(-1).argmin(1); return [_whole(colors[i % len(colors)], p[k_ == i], kind, soft, gap, **k) for i in range(len(mids)) if (k_ == i).sum() > 12]


def piece(c, poly, kind=None, soft=8, **k):
    """One stone of a form that is told, well rounded."""
    return slab(c, poly, kind, 2.8, soft, **k)


def row(colors, path, n, w, gap=.5, box=2.7, sizes=None, closed=False, kind=None, **k):
    """Stones one after the other along a line, each turned with it."""
    p = np.array(P(path) + (P(path)[:1] if closed else []), float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; z = np.array(sizes or [1] * n, float); e = np.r_[0, np.cumsum(z)] / z.sum() * l[-1]; f = lambda t: np.array([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])]); o = []
    for i in range(n):
        a, b = f(e[i]), f(e[i + 1]); m = f((e[i] + e[i + 1]) / 2); ww = w(i / max(1, n - 1)) if callable(w) else w; o.append(stone(colors[i % len(colors)], *((a + b) / 4 + m / 2), max(.6, math.dist(a, b) / 2 - gap / 2), ww / 2, math.degrees(math.atan2(*(b - a)[::-1])), kind, box=box, **k))
    return o


def stick(c, path, w, kind="wood", up=1., **k):
    """Driftwood or twine: goes along a line."""
    return dict(stick=P(path), w=w, c=c, kind=kind, up=up, seed=int(abs(P(path)[0][0] * 731 + P(path)[-1][1] * 397)) % 9973, **k)


# ---- light
def blur(a, r):
    r = max(1, int(round(r)))
    for _ in range(3):
        for x in (0, 1):
            q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); n = 2 * r + 1; a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])) / n
    return a.astype(np.float32)


@lru_cache(None)
def rough(r):
    """Even noise, r units coarse; the same for all."""
    a = np.random.default_rng(int(r * 100)).normal(0, 1, (M, M)).astype(np.float32); s = r * M / 108; f = np.fft.rfftfreq(M)[None] ** 2 + np.fft.fftfreq(M)[:, None] ** 2; a = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * s) ** 2 * f), (M, M)).astype(np.float32); return a / a.std()


class Sand:
    """Where the finds are laid down. K pixels to a unit."""
    def __init__(s): s.pic = np.full((M, M, 3), .4, np.float32); s.whole = np.zeros((M, M), np.float32); s.shade = np.zeros((M, M), np.float32)

    def lay(s, o, z, X, Y):
        K = z * M / 108; g = np.random.default_rng(o["seed"])
        if "stick" in o: p = np.array(o["stick"]); R = o["w"] / 2; b = (p.min(0) - R, p.max(0) + R)
        else: R = max(o["rx"], o["ry"]) * o["out"].max(); b = ((o["x"] - R, o["y"] - R), (o["x"] + R, o["y"] + R))
        u = o["up"]; pad = 3 + 5 * u; x0, y0 = (max(0, int((v * z + w) * M / 108 - pad * K)) for v, w in zip(b[0], (X, Y))); x1, y1 = (min(M, int((v * z + w) * M / 108 + pad * K)) for v, w in zip(b[1], (X, Y))); W = (slice(y0, y1), slice(x0, x1)); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); xx, yy = (xx + .5) * 108 / M / z - X / z, (yy + .5) * 108 / M / z - Y / z
        no = lambda r, k=0: np.roll(rough(r), (int(o["seed"] * 37 + k * 211) % M, int(o["seed"] * 91 + k * 97) % M), (0, 1))[W]
        kind = o["kind"]; wet = o.get("wet", bool(g.random() < .5)) and kind != "slate"
        if "stick" in o:
            d, along, side = np.full(xx.shape, 1e9, np.float32), np.zeros(xx.shape, np.float32), np.zeros(xx.shape, np.float32); L = 0
            for a, e in zip(p, p[1:]):
                l = math.dist(a, e); t = np.clip(((xx - a[0]) * (e - a)[0] + (yy - a[1]) * (e - a)[1]) / l ** 2, 0, 1); dx, dy = xx - a[0] - t * (e - a)[0], yy - a[1] - t * (e - a)[1]; h = np.hypot(dx, dy); n = h < d; d = np.where(n, h, d); along = np.where(n, L + t * l, along); side = np.where(n, ((e - a)[0] * dy - (e - a)[1] * dx) / l, side); L += l
            wide = R * (1 + (.10 * np.sin(along * .33 + g.uniform(0, 7)) + .05 * np.sin(along * .9) if o["kind"] == "wood" else 0)); m = np.clip((wide - d) * K + .5, 0, 1); q = np.clip(d / wide, 0, .995); high = R * .9 * np.sqrt(1 - q ** 2.2); u_, v_ = along, side
        else:
            c, n = math.cos(o["a"]), math.sin(o["a"]); dx, dy = xx - o["x"], yy - o["y"]; u_, v_ = dx * c + dy * n, dy * c - dx * n; e, f = u_ / o["rx"], v_ / o["ry"]; r = np.interp(np.arctan2(f, e) % (2 * math.pi), np.r_[T, 2 * math.pi], np.r_[o["out"], o["out"][0]]).astype(np.float32); h = np.hypot(e, f); q = h / r; l = np.hypot(dx, dy); lean = np.clip(1 / np.maximum(np.hypot(e / np.maximum(h, 1e-3) / o["rx"], f / np.maximum(h, 1e-3) / o["ry"]) * np.minimum(o["rx"], o["ry"]), 1e-3), 1, 1.5)
            m = np.clip((l / np.maximum(q, 1e-3) - l) * K / lean + .5, 0, 1); m[q < .3] = 1; q = np.clip(q, 0, .996); high = min(o["rx"], o["ry"]) * (.70 if o["flat"] < 6 else .16) * np.sqrt(1 - q ** o["flat"]); high = high + min(o["rx"], o["ry"]) * (.006 if kind == "slate" or 5 < o.get("flat", 0) < 12 else .016 if wet else .032) * no(2.6) * (1 - q ** 3)
        high = high + (.008 * no(.35) if wet or kind == "glass" else .026 * no(.35) + .02 * no(.16))
        if kind == "shell": high = high + .30 * np.cos(np.arctan2(v_ + o["ry"] * 0, u_ + o["rx"] * 1.05) * 26) * step(.02, .3, 1 - q)
        if kind == "twine": high = high + .22 * o["w"] * np.sin(u_ / o["w"] * 5.2 + v_ / o["w"] * 3.4)
        col = lin(o["c"]) * np.ones(xx.shape + (3,), np.float32); lum = float(col.max())
        tone = 1 + .055 * no(1.6) + g.normal() * .045
        if kind in ("speck",): t = no(.30, 1); w = no(.26, 2); col = col * (1 - .62 * step(1.15, 1.5, t))[..., None]; col = col + (.86 - col) * (.55 * step(1.45, 1.75, w))[..., None]
        if kind in ("vein", "slate"):
            for i in range(1 if kind == "slate" or g.random() < .5 else 2): a = g.uniform(-.5, .5) + i * 1.1 + math.pi / 3; size = min(o.get("rx", 9), o.get("ry", 9)); t = u_ * math.cos(a) + v_ * math.sin(a) - g.uniform(-.45, .45) * size + .28 * size * no(2.4, i) * .5; wide = size * g.uniform(.035, .09) * (.5 if kind == "slate" else 1) * (1 + .4 * no(1.2, i + 5)); w = step(wide + .22, wide - .12, np.abs(t)); far = np.array([.90, .86, .77]) if lum < .75 or kind == "slate" else lin("#B98F6C"); col = col + (far - col) * (w * (.20 if kind == "slate" else .80))[..., None]
        if kind == "band": a = g.uniform(-.35, .35); size = min(o["rx"], o["ry"]); t = np.sin((v_ * math.cos(a) + u_ * math.sin(a) + .30 * size * no(2.6, 3) * .35) / size * g.uniform(4.2, 6.5) + g.uniform(0, 7)); col = col * (1 - .30 * step(.1, .6, t))[..., None] + (.95 - col) * (.22 * step(-.45, -.85, t))[..., None]
        if kind == "mottle": t = step(.2, 1.0, no(1.0, 4)); col = col * (1 - .30 * t)[..., None] + (.9 - col) * (.16 * step(.5, 1.2, no(.8, 6)))[..., None]
        if kind == "slate": col = col * (1 + .07 * np.sin(v_ * .55 + 1.1 * no(5)) + .05 * no(.8))[..., None]; high = high + .16 * step(-.1, .1, np.sin(v_ * .23 + .9 * no(4) + 1))
        if kind == "wood": t = no(.22, 7); x = np.sin(v_ / max(o.get("w", 4), 1) * 13 + 1.4 * np.sin(u_ * .16 + o["seed"]) + .8 * no(1.4)); col = col * (1 - .24 * step(.2, .9, x) - .08 * t)[..., None] + (.8 - col) * (.12 * step(-.5, -.95, x))[..., None]
        gy, gx = np.gradient(high * K); N = np.stack([-gx, -gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
        e = N @ LAMP; sun = np.clip(e, 0, 1) * .72 + np.clip((e + .5) / 1.5, 0, 1) * .28; sky = .5 + .5 * (-N[..., 1] * .6 + N[..., 2] * .6); f = np.clip(N @ HALF, 0, 1); v = col * ((sun * 1.10 + sky * .26) * tone)[..., None]
        v = v + col * (np.clip(N[..., 0] * .6 + N[..., 1] * .7, 0, 1) ** 2 * .16)[..., None] * np.array([1.1, 1., .8])
        if kind == "glass": thick = 1 - q ** 3; glow = step(-.3, 1, (u_ * 0 + (xx - o["x"]) * .5 + (yy - o["y"]) * .62) / max(o["rx"], 1)); v = col * (.42 + .40 * thick + .75 * glow * thick ** .7 + .25 * sun)[..., None] + (.10 * thick)[..., None]; gloss = (.05 * f ** 6 + .50 * step(.972, .992, f))
        elif kind in ("wood", "twine"): gloss = .02 * f ** 5
        else: gloss = .05 * f ** 7 + (.62 * step(.966, .990, f + .003 * no(.8)) + .10 * f ** 26 if wet else .10 * f ** 14)
        v = v * (1 - .34 * q ** 9)[..., None] + gloss[..., None] * (1.02 - np.clip(v, 0, 1))
        def moved(dx, dy): dx, dy = int(round(dx * K)), int(round(dy * K)); w = np.zeros_like(m); w[max(0, dy):, max(0, dx):] = m[:m.shape[0] - max(0, dy), :m.shape[1] - max(0, dx)]; return w
        soft = np.maximum(blur(moved(1.05 * u, 1.35 * u), .8 * u * K) * .58, blur(moved(.25, .35), .45 * K) * .55); s.pic[W] *= (1 - soft * .90)[..., None]; s.shade[W] = np.maximum(s.shade[W], soft); s.pic[W] = s.pic[W] * (1 - m[..., None]) + np.clip(v, 0, 1.1) * m[..., None]; s.whole[W] = np.maximum(s.whole[W], m)


@lru_cache(4)
def made(job):
    S = THINGS[job]; p = np.array([v for s in S for v in ([(x + a * s["w"] / 2, y + a * s["w"] / 2) for x, y in s["stick"] for a in (-1, 1)] if "stick" in s else [(s["x"] + math.cos(t) * r * s["rx"] * math.cos(s["a"]) - math.sin(t) * r * s["ry"] * math.sin(s["a"]), s["y"] + math.cos(t) * r * s["rx"] * math.sin(s["a"]) + math.sin(t) * r * s["ry"] * math.cos(s["a"])) for t, r in zip(T, s["out"])])])
    lo, hi = p.min(0), p.max(0); z = 97 / max(hi - lo); m = (lo + hi) / 2; G = Sand()
    for s in S: G.lay(s, z, 53.2 - m[0] * z, 52.8 - m[1] * z)
    a = G.whole; f = G.shade * .85; alpha = a + f * (1 - a); out = np.clip(G.pic, 0, 1) ** (1 / 2.2) * (a / np.maximum(alpha, 1e-3))[..., None]; return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    return made(job).resize((px, px), Image.LANCZOS)


# ---- the things
_arc = lambda x, y, r, a, b, ry=None, n=24: [(x + r * math.cos(math.radians(t)), y + (ry or r) * math.sin(math.radians(t))) for t in np.linspace(a, b, n)]
_fig = curve("38,40 28,48 28,58 33,66 21,76 18,92 30,106 54,110 78,106 90,92 87,76 75,66 80,58 80,48 70,40 54,42", True)          # body of the guitar
_globe = disc(54, 46, 38); _land = [curve("30,28 42,14 57,12 60,22 50,32 42,40 34,46 27,38", True), curve("60,34 74,28 81,38 80,54 70,68 60,58 55,46", True), curve("30,58 42,54 50,64 46,76 34,72", True)]
_bottle = turned(curve("44,28 34,38 30,50 30,92 36,101 54,103 72,101 78,92 78,50 74,38 64,28 54,26", True), 34)
_cat = curve("40,50 30,66 26,90 32,104 54,106 76,104 82,90 78,66 68,50 54,46", True)
THINGS = dict(
    phone=[*fitted([JASPER, JASPER, BRICK, CORAL], curve("36,42 72,42 84,58 98,88 96,100 54,103 12,100 10,88 24,58", True), 13, [disc(54, 72, 19.5)], seed=4), stone(QUARTZ, 54, 72, 18.5, 18.5, kind="plain", wet=True, up=1.1, wild=.015), *[stone(BLUE, *at(54, 72, 12.6, a), 3.1, kind="glass", up=.5) for a in range(-60, 241, 43)], stone(HONEY, 54, 72, 5.4, kind="speck", up=.6),
           *row([JASPER, CORAL, JASPER], _arc(54, 44, 38, 212, 328, 28), 4, 15, up=1.4), stone(JASPER, 14, 34, 13.5, 11, 70, kind="vein", up=1.5, wet=True), stone(BRICK, 94, 34, 13.5, 11, 110, kind="speck", up=1.5, wet=True)],
    messages=[*fitted([MOSS, SEA, "#3BA37A", "#5DB88A"], _bottle, 13, [turned("44,46 64,46 64,92 44,92", 34)], seed=11, kind="glass", gap=.36), *[stone(c, *turned([(54, y)], 34)[0], w, h, 34, "glass", box=3.2) for c, y, w, h in ((SEA, 19, 11, 7.2), ("#3BA37A", 6, 10.5, 5.6), (MOSS, -4, 13, 4))], stick(WOOD, turned("54,-20 54,-12", 34), 11, up=.8),
              *[stone(c, *turned([(x, 69)], 34)[0], 24, 5.4, 124, "plain", box=3.6, up=u, wet=False) for c, x, u in (("#E8DAB8", 48.6, .8), ("#FFF6DF", 59.4, .8), (QUARTZ, 54, 1.3))], stone(JASPER, *turned([(54, 69)], 34)[0], 13, 4.6, 34, "plain", up=.8, wet=True, box=3)],
    mail=[*fitted([QUARTZ, "#EADFC8", "#FBF7EC", "#DCD3C2"], turned("4,24 104,24 104,90 4,90", -7), 10, [turned("2,20 106,20 54,64", -7)], seed=6, soft=9), *fitted([CORAL, ROSE, CORAL, "#D9584A"], turned("5,22 103,22 54,62", -7), 5, seed=8, soft=8), stone(JASPER, *turned([(54, 58)], -7)[0], 10, 9.5, kind="plain", wet=True, up=1.3)],
    camera=[*row([BASALT], "40,20 68,20", 2, 15, up=1), stone(JASPER, 86, 22, 8, 5.5, kind="plain", wet=True), *fitted(lambda x, y: [CREAM, SKY, DOVE][int(x) // 26 % 3] if y < 41 else [DENIM, GRAY, SEA, BLUE][int(x * 3 + y) % 4], curve("8,30 30,27 78,27 100,30 105,42 105,84 99,94 54,96 9,94 3,84 3,42", True), 12, [disc(54, 61, 25.5)], seed=7), *row([QUARTZ, SAND, SMOKE], disc(54, 61, 21.5), 12, 8.5, closed=True, up=1.1), stone(BASALT, 54, 61, 17, kind="plain", up=.8, wild=.01), stone("#2348C0", 54, 61, 13, kind="glass", up=.3, wild=.01), stone("#7FB9F2", 48.5, 55, 4.6, 3.6, -40, kind="glass", up=.2), stone(HONEY, 91, 39, 7.5, 6, kind="plain", wet=True, up=1.1)],
    browser=[stick(WOOD, _arc(54, 46, 46, 150, 30), 7), stick(WOOD, "54,90 54,104", 8), stick(WOOD, "32,106 76,106", 8), *fitted([DENIM, BLUE, DENIM, "#4F86C2"], _globe, 15, _land, seed=2, uneven=.3), *[v for q, n, e in zip(_land, (3, 4, 2), (3, 4, 5)) for v in fitted([MOSS, "#7DB13F", "#5E9C46"], q, n, seed=e, uneven=.3)]],
    photos=[*fitted([SKY, "#BFDCE8"], "14,17 95,17 95,62 14,62", 5, [disc(72, 36, 13)], seed=6), stone(HONEY, 72, 36, 12.5, kind="plain", wet=True), *fitted([DENIM, PLUM, BLUE], "14,78 14,62 36,30 54,56 70,46 95,68 95,78", 6, seed=9, up=1.2, soft=8), stone(QUARTZ, 36, 38, 8, 6.5, kind="plain", up=1.3), *row([SEA, MOSS, "#2F9F92"], "14,87 95,87", 4, 17, up=1.1), *[stick(WOOD, q, 7.5, up=1.5) for q in ("8,0 9,106", "100,2 99,108", "0,10 108,8", "2,98 107,99")]],
    calendar=[stick("#C9A877", curve("30,30 40,8 54,2 68,8 78,30"), 2.6, "twine"), slab("#35485F", "10,26 98,24 100,60 98,104 54,106 11,103 8,64", up=1.5), stick(WOOD, "0,24 108,22", 9, up=1.6), *row([QUARTZ, "#FBF6E8", SAND], "28,46 80,46", 4, 14, up=1.1, wet=True), *row(["#FBF6E8", QUARTZ], "74,58 50,98", 3, 14, up=1.1, wet=True), *[stone(JASPER, x, 24, 6.4, 5.6, kind="plain", wet=True, up=.7) for x in (30, 78)]],
    music=[*fitted([AMBER, SAND, RUST, HONEY, TAUPE], _fig, 13, [disc(54, 72, 10.5)], seed=5), stone(BASALT, 54, 72, 9.6, kind="plain", wet=True, up=.4), stick(WOOD, "54,60 54,12", 11.5, up=1.5), *row([BRICK], "42,92 66,92", 2, 6.5, kind="plain", up=.9), stick("#F4EBD6", "51.4,14 51.4,91", 1.1, "twine", up=.5), stick("#F4EBD6", "56.6,14 56.6,91", 1.1, "twine", up=.5), stone(BRICK, 54, 8, 11.5, 13, kind="vein", up=1.3), *[stone(QUARTZ, 54 + d * 14.5, y, 5, 4, kind="plain", wet=True) for d in (-1, 1) for y in (1.5, 12.5)]],
    weather=[stone(HONEY, 72, 34, 21, kind="plain", wet=True), *[stone([AMBER, CORAL][i % 2], *at(72, 34, 31.5, a), 7.4, 4.4, a) for i, a in enumerate(range(-140, 60, 33))], *[stone(c, x, y, r, s, a, k, up=1.3) for c, x, y, r, s, a, k in (("#A9C6DA", 74, 56, 16, 14, 0, "vein"), ("#A8CAE2", 34, 46, 17, 16, 0, "plain"), ("#9DBDD4", 90, 68, 13, 11, 10, "speck"), ("#B4D4EA", 55, 50, 18, 17, 20, "vein"), ("#A9C6DA", 14, 65, 13, 11.5, 0, "speck"), ("#8FB3CE", 37, 70, 17, 9.5, 0, "band"), ("#B7D3E6", 66, 71, 16, 9, 0, "plain"))], *[stone(c, x, y, 5.6, 8.4, 14, "glass", out=(1 - .26 * np.sin(-T) ** 3) * 1) for c, x, y in ((BLUE, 24, 92), (SEA, 50, 98), (BLUE, 76, 92))]],
    settings=[*[stick(WOOD, [at(54, 54, 8, a), at(54, 54, 46, a)], 6) for a in range(0, 180, 45)], *[stick(WOOD, [at(54, 54, 8, a), at(54, 54, 46, a)], 6) for a in range(180, 360, 45)], *[stone([JASPER, SEA][i % 2], *at(54, 54, 50, a), 9, 5.6, a, "plain" if i % 2 else None, wet=True, up=1.2) for i, a in enumerate(range(0, 360, 45))], *row([AMBER, HONEY, AMBER, SAND], disc(54, 54, 31), 12, 12.5, closed=True, up=1.4), stone(BRICK, 54, 54, 12, kind="vein", up=1.4), stone(HONEY, 54, 54, 5, kind="plain", wet=True, up=.6)],
    coffee=[*row([SEA, DENIM, SEA], _arc(80, 66, 21, -80, 84, 20), 4, 9.5), *fitted([DENIM, BLUE, DOVE, SKY, CREAM], curve("10,46 48,52 86,46 86,72 78,96 64,106 32,106 18,96 10,72", True), 11, seed=8), *row([QUARTZ, SKY, QUARTZ, SAND], _arc(48, 44, 37, 180, 540, 10, 40), 12, 8, closed=True, up=1), stone("#3B2A26", 48, 44, 31, 6.8, kind="band", wet=True, up=.5, wild=.0, box=2, flat=4), *[stone(QUARTZ, x, y, r, r * .8, a, "plain") for x, y, r, a in ((34, 27, 5.6, 60), (39, 16, 5, 110), (34, 6, 4.2, 60), (56, 26, 5.6, 60), (61, 14, 5, 110), (56, 3, 4.2, 60))]],
    pets=[*row([AMBER, BASALT, AMBER, BASALT, AMBER, QUARTZ], curve("72,99 92,101 102,86 97,70 101,54"), 5, 13), *fitted(lambda x, y: QUARTZ if abs(x - 54) < 11 and y > 56 else [AMBER, SAND, "#B9743A", TAUPE][int(x + y * 3) % 4], _cat, 10, seed=3), stone(QUARTZ, 43, 103, 10, 6.5, kind="plain", up=1.2), stone(QUARTZ, 65, 103, 10, 6.5, kind="plain", up=1.2),
          *[slab("#C27A38", q, "speck", 3, 7, up=1, wet=False) for q in ("30,24 32,-4 50,14", "78,24 76,-4 58,14")], stone("#CF8A45", 54, 30, 28, 22.5, kind="speck", up=1.5, wild=.035, wet=False), *[stone("#8C4F26", x, y, 7, 2.5, a, "plain", up=.3) for x, y, a in ((54, 14, 90), (44, 15, 75), (64, 15, 105), (31, 32, 10), (77, 32, -10))], stone(QUARTZ, 54, 41, 12.5, 8.5, kind="plain", up=.6), *[stone("#5DB24A", x, 28, 5.6, 5, kind="glass", up=.4) for x in (42, 66)], *[stone(BASALT, x, 28, 1.9, 3.8, kind="plain", wet=True, up=.1) for x in (42, 66)], stone(CORAL, 54, 37, 3.8, 2.7, kind="plain", wet=True, up=.4)])

_ring = lambda c, x, y, r, n, w, ry=None, **k: row(c, disc(x, y, r, ry), n, w, closed=True, **k)
_turn = lambda S, deg, x=54, y=54: [dict(s, stick=turned(s["stick"], deg, x, y)) if "stick" in s else dict(s, a=s["a"] + math.radians(deg), **dict(zip("xy", turned([(s["x"], s["y"])], deg, x, y)[0]))) for s in S]
_eye = lambda x, y, r=2.6: [stone(QUARTZ, x, y, r * 1.5, kind="plain", up=.3, wet=True, wild=.01), stone(BASALT, x, y, r * .8, kind="plain", up=.1, wet=True, wild=.01)]
_wheel = lambda x, y, r: [stone(BASALT, x, y, r, kind="speck", up=1.2, wild=.015), stone(DOVE, x, y, r * .45, kind="plain", up=.5)]
_heart = curve("54,30 64,14 82,8 100,18 105,40 94,64 74,86 54,104 34,86 14,64 3,40 8,18 26,8 44,14", True)


def _cuts(poly, xs, colors, tilt=0, **k):
    """A form cut across into stones that lie side by side."""
    o = []
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        q = P(poly)
        for x, sign in ((a, 1), (b, -1)):
            n = []
            for u, v in zip(q, q[1:] + q[:1]):
                du, dv = sign * (u[0] - x - tilt * (u[1] - 54)), sign * (v[0] - x - tilt * (v[1] - 54))
                if du >= 0: n.append(u)
                if du * dv < 0: t = du / (du - dv); n.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
            q = n
        o += fitted([colors[i % len(colors)]], q, 1, **k)
    return o


def _penguin(x, y, k, c):
    t = lambda a, b: (x + a * k, y + b * k); return [stone(HONEY, *t(-6, 41), 6.5 * k, 3.6 * k, kind="plain"), stone(HONEY, *t(6, 41), 6.5 * k, 3.6 * k, kind="plain"), stone(c, *t(-15, 12), 13 * k, 4.6 * k, 108, up=.8), stone(c, *t(15, 12), 13 * k, 4.6 * k, 72, up=.8), stone(c, *t(0, 14), 16 * k, 26 * k, kind="speck", wild=.02), stone(CREAM, *t(0, 19), 10.5 * k, 18 * k, kind="plain", up=.5, wild=.02), stone(c, *t(0, -21), 13 * k, 12.5 * k, kind="plain", up=1.2), *[v for d in (-5, 5) for v in _eye(*t(d, -23), 2.1 * k)], piece(AMBER, [t(-4.5, -18), t(4.5, -18), t(0, -9)], "plain", up=.5)]


THINGS.update(
    maps=[*row([SEA, "#5FA9A4", DOVE], _arc(54, 78, 50, 172, 8, 28), 7, 12), *fitted([SAND, CREAM, "#D2B27C", TAUPE], curve("8,72 20,56 44,50 70,50 94,58 102,74 90,90 60,98 26,94", True), 11, seed=4), stick(WOOD, curve("76,68 73,48 77,30 84,20"), 7.5, up=1.4), *[stone([MOSS, SAGE][i % 2], *at(84, 18, 14, a), 14.5, 5.4, a, up=1.4) for i, a in enumerate((172, 214, 262, 318, 8))], stone(RUST, 80, 23, 4.6, kind="plain", up=1.4), *[stone(BASALT, x, y, 4, 3.2, a, "plain", up=.8, wet=True) for x, y, a in ((62, 82, 10), (51, 78, 40), (42, 70, 60))], *[stone(JASPER, 28, 70, 12, 4, a, "plain", up=u, wet=True) for a, u in ((45, .8), (-45, 1.2))]],
    clock=[stick(WOOD, "32,90 24,106", 8), stick(WOOD, "76,90 84,106", 8), stone(BASALT, 54, 8, 7, 5, kind="plain"), *[stone(HONEY, 54 + d * 29, 20, 17, 11.5, d * 38, "band", up=1.1) for d in (-1, 1)], stone(CREAM, 54, 60, 32, kind="plain", flat=6, wild=.01, wet=False), *_ring([RUST, TAUPE, GRAY, SAND, RUST, DOVE], 54, 60, 36, 12, 13, up=1.2), stick("#5B4030", "54,60 54,38", 5.5), stick("#5B4030", "54,60 70,68", 5.5), stone(JASPER, 54, 60, 5, kind="plain", wet=True)],
    video=[*[stick(WOOD, q, 7.5) for q in ("42,88 20,116", "42,88 64,116", "42,88 42,118")], *[v for x, y, w, c in ((24, 30, 20, TAUPE), (64, 26, 23, RUST)) for v in (stone(c, x, y, w, kind="band", wild=.015, up=1.2), *[stone(CREAM, *at(x, y, w * .58, a), w * .20, kind="plain", up=.4) for a in range(18, 378, 72)])], slab(BASALT, "78,62 104,50 104,90 78,78", "speck", 3, 6), *fitted([DENIM, GRAY, DOVE, SEA, "#5D7FA0"], curve("8,54 40,51 76,54 79,70 76,88 42,91 8,88 5,70", True), 8, seed=5, up=1.2)],
    files=[*[slab(c, [(x, y), (x + 24, y - 3), (x + 33, 70), (x + 7, 70)], up=1.2) for c, x, y in (("#2B4A78", 6, 10), ("#8A3F2A", 24, 20), ("#4C6E34", 42, 8), ("#4A3768", 60, 24))], *[stone(c, x, y, 6.5, 5, 0, "plain", wet=True, up=.8) for c, x, y in ((HONEY, 18, 18), (CREAM, 37, 28), (JASPER, 55, 16), (SKY, 73, 32))], stick(WOOD, "12,48 14,106", 9), stick(WOOD, "96,48 94,106", 9), *[stick(c, f"2,{y} 106,{y + 1}", 12, up=1.3) for c, y in ((WOOD, 62), ("#BC9A72", 80), (WOOD, 98))]],
    store=[stick(WOOD, "14,40 14,106", 8), stick(WOOD, "94,40 94,106", 8), *[stone(c, x, 72, 9, 8.5, kind="plain", wet=True) for c, x in ((JASPER, 28), (HONEY, 45), (MOSS, 62), (PLUM, 79))], stick("#BC9A72", "2,84 106,83", 12, up=1.3), stick(WOOD, "10,100 98,101", 11, up=1.2), *[piece([BRICK, CREAM][i % 2], [(22 + 9.1 * i, 4), (31.1 + 9.1 * i, 4), (.5 + 15.3 * (i + 1), 44), (4 + 15.3 * (i + .5), 55), (.5 + 15.3 * i, 44)], soft=7, up=1.5, gap=.4) for i in range(7)]],
    notes=[*_turn([v for d in (-1, 1) for v in [stone([GRAY, SKY, "#6F98BC", DOVE, SKY][(i + (d > 0) * 2) % 5], 54 + d * w, y, l, 6.2, -d * 56 + (0 if d > 0 else 0), up=1) for i, (y, w, l) in enumerate(((-12, 6.5, 13), (2, 9.5, 14.5), (16, 11, 15), (30, 10.5, 14), (43, 8.5, 11)))]], 33, 54, 78), stick("#EADFC6", turned("54,-22 54,84", 33, 54, 78), 3.4, up=.9), *fitted([BASALT, PLUM, GRAY, "#5D5470"], curve("22,78 42,72 64,78 72,96 64,112 42,115 20,112 13,96", True), 7, seed=3, up=1.3), *row([RUST, SAND, RUST], "24,74 61,74", 3, 10, up=1.4)],
    calculator=[*[stick("#8C6C4C", f"4,{y} 104,{y}", 3) for y in (30, 54, 78)], *[stone(c, x, y, 7.6, 9.4, kind=None, up=1.2) for y, q in ((30, ((20, RUST), (36, SAND), (74, RUST), (90, CORAL))), (54, ((20, HONEY), (56, CREAM), (73, AMBER), (90, SAND))), (78, ((20, SEA), (37, DOVE), (54, DENIM), (90, SAGE)))) for x, c in q], *[stick(WOOD, q, 9, up=1.4) for q in ("7,2 6,106", "101,4 102,108", "0,9 108,8", "1,99 107,100")]],
    games=[*[stick(WOOD, q, 7) for q in ("37,2 36,106", "71,4 72,104", "2,37 106,36", "4,71 104,72")], *[stone(c, x, y, 13, 12, a, up=1.2) for c, x, y, a in ((CREAM, 17, 18, 10), (DOVE, 54, 54, 0), (SKY, 90, 54, 60), (SAND, 18, 91, 30))], *[stone(c, x, y, 16, 5.2, a, "plain", up=u) for x, y, c in ((54, 18, JASPER), (17, 54, CORAL), (90, 91, JASPER), (90, 18, RUST)) for a, u in ((45, 1), (-45, 1.5))]],
    health=fitted([ROSE, JASPER, "#D8887E", BRICK, CREAM, CORAL], _heart, 12, seed=7),
    contacts=[*[stone(c, 98, y, 9, 8, kind="plain", wet=True) for c, y in ((HONEY, 22), (CORAL, 41), (SAGE, 60), (SKY, 79))], slab(CREAM, "16,8 96,6 97,100 16,102", "plain", 14, up=1), slab("#5A3C7A", "10,4 88,3 89,104 11,105", up=1.5), stone(SAND, 52, 38, 13.5, kind="speck", up=1), piece(DOVE, curve("26,80 30,64 42,57 62,57 74,64 78,80 52,84", True), "band", up=1), *[stick("#D9BF92", _arc(10, y, 8, 40, 330, 5), 3.2, "twine", up=.8) for y in (20, 42, 64, 86)]],
    wallet=[*[stone(c, x, 14, 14, 7, a) for c, x, a in ((RUST, 30, 60), (TAUPE, 44, 78), (SAND, 58, 96), (RUST, 72, 118))], *fitted([RUST, TAUPE, "#B9743A", SAND, "#8B6A4F"], curve("32,34 52,31 72,34 90,54 98,80 88,100 52,107 16,100 6,80 14,54", True), 10, seed=2, up=1.1), stick("#EADFC6", "28,31 76,31", 6, "twine", up=1.2), stick("#EADFC6", curve("70,32 82,40 80,52"), 3.4, "twine"), *[stone(c, x, y, 12, kind=k, up=1.2, wild=.02, wet=True) for c, x, y, k in ((HONEY, 76, 100, "plain"), (AMBER, 96, 96, "vein"), (HONEY, 88, 82, "band"))]],
    bank=[*[stick(c, f"{x},46 {x},86", 12) for c, x in (("#D4C19D", 18), ("#C9B48C", 42), ("#D4C19D", 66), ("#C9B48C", 90))], *row([GRAY, DOVE, TAUPE, GRAY], "2,92 106,92", 4, 11), *row([DOVE, GRAY, "#9FA7A6", TAUPE, GRAY], "-4,104 112,104", 5, 12), *row([TAUPE, DOVE, SAND, GRAY], "4,42 104,42", 4, 11, up=1.2), *laid([DOVE, GRAY, TAUPE, SAND, GRAY], "54,-2 110,34 -2,34", ((14, 30), (34, 24), (54, 6), (74, 24), (94, 30)), [disc(54, 24, 8.5)], soft=8, up=1.2), stone(HONEY, 54, 25, 8, kind="plain", wet=True, up=1)],
    shopping=[stick(WOOD, _arc(54, 50, 38, 180, 360, 46), 8), *[stone(c, x, y, r, kind=k, wet=w) for c, x, y, r, k, w in ((MOSS, 26, 44, 13, "speck", False), (HONEY, 82, 44, 13.5, "plain", True), (JASPER, 45, 36, 14, "plain", True), (PLUM, 65, 38, 12.5, "mottle", True))], *fitted([TAUPE, SAND, "#8B6A4F", "#C2A077", CREAM], curve("10,60 54,63 98,60 92,84 84,104 54,107 24,104 16,84", True), 9, seed=4, up=1.3), *row([RUST, SAND, TAUPE], "4,56 104,56", 6, 11, up=1.5)],
    food=[stone("#D9D6CC", 54, 60, 47, 33, kind="plain", flat=7, wild=.01, up=1.4, wet=False), *_ring([SKY, GRAY, DOVE, "#7FA3BD", TAUPE], 54, 60, 48, 15, 10.5, 34, up=1.1), piece(CORAL, "78,60 97,44 92,62 97,78", "band", up=1), *_cuts(curve("16,62 28,48 48,43 68,50 82,61 68,72 48,78 28,75", True), [10, 33, 50, 66, 84], [TAUPE, CORAL, SAND, CORAL], up=1.2), *_eye(25, 58, 2.6), stone(MOSS, 48, 87, 10, 4, 8, "plain"), stone(HONEY, 74, 34, 7, kind="plain", wet=True)],
    flights=_turn([stick(WOOD, "34,-9 74,-9", 5.5), *laid([CORAL, SAND, "#D8887E", CORAL], "2,54 4,40 44,26 64,26 104,40 106,54 64,54 44,54", ((14, 48), (38, 40), (70, 40), (94, 48)), soft=9), *laid([RUST, SAND], "32,104 34,92 54,84 74,92 76,104 54,100", ((42, 96), (66, 96)), soft=9), *row([HONEY, SKY, DENIM, SKY], "54,-6 54,106", 4, lambda t: 21 - 9 * t, sizes=[.65, 1, 1, 1], up=1.3)], 45),
    travel=[stick(WOOD, "56,0 55,84", 6), *laid([CREAM, SAND, "#D8DDD8", CREAM, DOVE], "61,6 100,70 61,72", ((66, 24), (68, 44), (81, 56), (68, 64), (92, 68)), soft=8), *laid([RUST, SAND, CORAL], "51,18 50,72 14,70", ((46, 38), (42, 62), (24, 66)), soft=8), *fitted([RUST, BRICK, TAUPE, "#8B6A4F"], curve("4,78 54,81 104,78 94,94 80,101 54,103 28,101 14,94", True), 6, seed=3, up=1.3), *row([SEA, "#5FA9A4", SKY, SEA, DENIM], "-2,106 110,106", 6, 11, up=1.5)],
    car=[*laid([SKY, "#7FB9D8"], curve("26,46 36,24 54,20 74,25 86,46", True), ((40, 36), (68, 36)), kind="glass"), *row([SAGE, CREAM, SAGE], curve("20,46 32,18 54,11 78,18 92,46"), 5, 9.5, up=1.2), *fitted([SAGE, "#6F9A6A", DOVE, CREAM, SEA], curve("0,58 14,47 54,45 96,47 110,60 109,80 98,88 54,90 8,88 -2,78", True), 9, seed=6, up=1.2), stone(HONEY, 104, 62, 5.6, kind="plain", wet=True), *_wheel(24, 88, 15.5), *_wheel(84, 88, 15.5)],
    train=[*[stone(c, x, y, a, b, r) for c, x, y, a, b, r in (("#9DBDD4", 38, 4, 11, 8, -10), ("#B4D4EA", 58, -4, 13, 9.5, 0), (DOVE, 80, -8, 9, 7, 10))], piece(BASALT, "14,14 34,14 29,42 19,42", "speck"), stone(HONEY, 46, 36, 8, 9, kind="plain", wet=True), *row([MOSS, SAGE, MOSS, "#6F9A6A"], "4,56 72,56", 4, 32, up=1.1), *fitted([BRICK, RUST, TAUPE, BRICK], "70,24 104,24 104,78 70,78", 6, [curve("78,32 96,32 96,48 78,48", True)], seed=2, up=1.2), stone(SKY, 87, 40, 8.4, 7.4, kind="glass", box=4), stone(RUST, 88, 17, 25, 6.5, 0, "band", up=1.4), stick(WOOD, "-4,78 108,79", 8), piece(GRAY, "-14,94 6,76 10,96"), *_wheel(26, 91, 12.5), *_wheel(54, 91, 12.5), *_wheel(87, 88, 16.5)],
    fitness=_turn([stick(WOOD, "-4,54 112,54", 9), stone(SAND, 4, 54, 9, 19, kind="band"), stone(SAND, 104, 54, 9, 19, kind="vein"), stone(SAGE, 22, 54, 12.5, 32, kind="speck", up=1.3), stone(DENIM, 86, 54, 12.5, 32, kind="speck", up=1.3), stone(CORAL, 40, 54, 5, 8, kind="plain"), stone(CORAL, 68, 54, 5, 8, kind="plain")], -24),
    news=_turn([stick(WOOD, "40,62 32,94", 10), *_cuts("20,42 82,14 82,90 20,64", [16, 34, 50, 66, 82], [GRAY, CREAM, CORAL, SAND], soft=10, up=1.2), stone(HONEY, 86, 52, 13, 43, kind="band", wild=.01, up=1.3), stone(BASALT, 88, 52, 6.6, 32, kind="plain", wild=.01, up=.4, wet=False), stone(BRICK, 12, 53, 8, 13, kind="plain", wet=True), *[stone(c, *at(84, 52, 32, a), 10, 5.4, a) for c, a in ((JASPER, -34), (HONEY, 0), (JASPER, 34))]], -16),
    books=[*row([RUST, BRICK, RUST], curve("-3,92 26,88 53,101"), 3, 13), *row([BRICK, RUST, BRICK], curve("55,101 82,88 111,92"), 3, 13), *[slab(c, [(54 + d * a, b) for a, b in curve("1,24 18,12 36,11 55,17 57,50 57,84 36,79 18,81 1,92", True)], "plain", 3, 5, up=1.2, wet=False) for d, c in ((-1, "#F6DC9E"), (1, "#F5D690"))], *[stone(c, 54 + d * 30, y, w, 4.6, d * 3, k, up=.9) for d, q in ((-1, ((GRAY, 28, 19, "speck"), (DENIM, 42, 20, "band"), (GRAY, 56, 19, "plain"), (TAUPE, 70, 14, "plain"))), (1, ((RUST, 28, 14, "plain"), (GRAY, 42, 20, "band"), (DENIM, 56, 19, "speck"), (GRAY, 70, 17, "plain")))) for c, y, w, k in q], piece(JASPER, "50,22 58,22 58,106 54,99 50,106", "plain", 4, up=1.2, wet=True)],
    recorder=[stick(WOOD, _arc(54, 40, 40, 165, 15, 44), 6.5), stick(WOOD, "54,84 54,98", 8), stone(GRAY, 54, 103, 30, 8, 0, "speck", up=1.2), *fitted([DOVE, GRAY, TAUPE, "#5F88AA", CREAM], curve("54,-4 74,2 82,20 82,34 54,37 26,34 26,20 34,2", True), 8, seed=4, up=1.2), *row([HONEY, RUST, HONEY], "24,43 84,43", 3, 11, up=1.4), *laid([BRICK, RUST, CORAL], curve("30,51 78,51 72,68 54,77 36,68", True), ((40, 58), (56, 68), (68, 57)))],
    podcasts=[*row([DOVE, PLUM, GRAY, PLUM], _arc(54, 58, 43, 188, 352, 50), 8, 13), stone(SAND, 25, 76, 9, 22, 6, "plain", up=.9), stone(SAND, 83, 76, 9, 22, -6, "plain", up=.9), stone(PLUM, 12, 76, 13, 25, 6, "vein", up=1.3), stone(PLUM, 96, 76, 13, 25, -6, "speck", up=1.3)],
    radio=[stick(WOOD, "82,30 100,-6", 4.6), stone(JASPER, 101, -8, 4.6, kind="plain", wet=True), stick(WOOD, curve("20,34 28,14 68,14 76,34"), 7), *fitted([AMBER, SAND, TAUPE, RUST, CREAM], curve("4,36 54,33 104,36 107,68 104,100 54,103 4,100 1,68", True), 12, [disc(34, 68, 22)], seed=8), stone(BASALT, 34, 68, 21, kind="plain", wild=.01, wet=False), *[stone(DOVE, *at(34, 68, q, a), 4, kind="plain", up=.5) for q, a in ((0, 0), *((12.5, v) for v in range(0, 360, 60)))], stone(SKY, 82, 52, 16, 7.5, 0, "glass", box=3.4, up=1.2), stone(JASPER, 74, 82, 8, kind="plain", up=1.2, wet=True), stone(SEA, 94, 82, 8, kind="speck", up=1.2)],
    tv=[stick(WOOD, "54,26 32,-4", 5), stick(WOOD, "54,26 78,-6", 5), stick(WOOD, "26,92 18,112", 8), stick(WOOD, "82,92 90,112", 8), stone("#3A9CBA", 54, 58, 42, 28, kind="glass", box=5, wild=.01, up=.8), *row([SAGE, MOSS, SAGE], "26,78 50,78", 2, 9, up=.6), piece(AMBER, "66,56 80,44 77,56 80,68", "plain", up=.8), stone(CORAL, 53, 56, 17, 11.5, 0, "band", up=1, wet=True), *_eye(44, 53, 2.2), *row([TAUPE, RUST, SAND, "#8B6A4F", TAUPE], curve("6,30 30,26 78,26 102,30 106,58 102,88 78,92 30,92 6,88 2,58", True), 14, 13, closed=True, up=1.3)],
    translate=[*row([CORAL, RUST], "17,36 41,36", 2, 9), *row([RUST, CORAL, SAND, BRICK], "-3,56 23,-6", 4, 12.5), *row([CORAL, RUST, SAND, CORAL], "31,-4 55,54", 4, 12.5, up=1.2), stone(DENIM, 84, 48, 5.6, 8.4, -18, "plain", up=1), *row([DENIM, GRAY, "#6F98BC", DENIM], "54,64 114,64", 4, 11.5, up=1.2), *row([DENIM, SKY, GRAY, DENIM], "100,72 54,114", 4, 12), *row(["#6F98BC", DENIM, GRAY, DENIM], "68,72 114,114", 4, 12, up=1.4)],
    school=[*fitted([DENIM, GRAY, "#5D7FA0", DOVE], curve("24,48 84,48 86,78 72,90 54,94 36,90 22,78", True), 7, seed=3), slab("#2B4A78", "54,6 110,33 54,60 -2,33", soft=3, up=1.8), stick("#E3B95B", curve("54,33 80,34 95,44 95,68"), 4, "twine", up=1), *[stone(c, 95 + d, 82, 11, 4.4, a, "plain") for c, d, a in ((AMBER, -6, 100), (AMBER, 6, 80), (HONEY, 0, 90))], stone(RUST, 95, 68, 6.6, 5, kind="plain", up=1), stone(HONEY, 54, 32, 6, 4.4, kind="plain", wet=True)],
    drawing=[*fitted([SAND, CREAM, TAUPE, "#C9A877", DOVE], curve("52,12 84,16 104,38 104,64 92,78 78,76 70,84 72,100 52,106 24,100 4,78 2,46 20,20", True), 11, [disc(80, 60, 8)], seed=5), *[stone(c, x, y, 10, 9, kind="plain", wet=True, up=1.1) for c, x, y in ((JASPER, 24, 52), (HONEY, 40, 31), (BLUE, 66, 28), (MOSS, 26, 77), (PLUM, 48, 90))], stick(WOOD, "52,64 98,8", 6, up=1.6), stone(DOVE, 49.5, 67, 6, 5, -50, "plain", up=1.6), stone(CORAL, 43, 75, 8.5, 5, -50, "plain", up=1.5, wet=True)],
    recipes=[stick(WOOD, "72,44 94,0", 7), stone(WOOD, 97, -4, 13, 8.5, -64, "band"), stone(GRAY, 2, 60, 10, 7.5), stone(GRAY, 106, 60, 10, 7.5), *fitted([BRICK, GRAY, RUST, TAUPE, DOVE], curve("10,48 54,51 98,48 98,76 88,98 54,104 20,98 10,76", True), 9, seed=6, up=1.1), *row([GRAY, TAUPE, RUST, TAUPE, DOVE], "4,47 104,47", 5, 9.5, up=1.5), *laid([DOVE, RUST, GRAY], curve("6,43 14,28 34,19 54,17 74,19 94,28 102,43 54,46", True), ((20, 36), (54, 32), (88, 36)), up=1.4), stone(HONEY, 54, 12, 9, 7, kind="plain", up=1.3, wet=True)],
    tickets=[stick(WOOD, "54,-14 54,8", 4.4), piece(HONEY, "57,-14 78,-7 57,0", "plain", 5), *[piece([RUST, CREAM][i % 2], [(8 + 18.4 * i, 50), (26.4 + 18.4 * i, 50), (25.6 + 18.4 * i, 104), (8.8 + 18.4 * i, 104)], soft=6, gap=.4) for i in (0, 1, 3, 4)], piece(BASALT, curve("46,104 45,72 54,56 63,72 62,104"), "plain", 5, wet=False), *[piece([BRICK, CREAM, SEA, CREAM, BRICK][i], [(50 + 2 * i, 2), (52 + 2 * i, 2), (0 + 21.6 * (i + 1), 44), (10.8 + 21.6 * i, 56), (0 + 21.6 * i, 44)], soft=6, gap=.4, up=1.5) for i in range(5)]],
    flashlight=[*[stone(c, x, y, a, b) for c, x, y, a, b in ((GRAY, 26, 104, 17, 9), (TAUPE, 82, 104, 17, 9), (DOVE, 54, 107, 15, 9))], *[stone(c, 54, y, w, 9.4, 0, k, box=3.4, up=1.1) for c, y, w, k in ((RUST, 92, 23, "band"), (CREAM, 74, 20.5, "speck"), (BRICK, 56, 18, "vein"), (CREAM, 39, 15.5, "plain"))], stone(HONEY, 54, 17, 10.5, 9.5, kind="glass", up=.8), stone(BASALT, 54, 28, 19, 4.4, 0, "plain", up=1.2), piece(JASPER, "54,-12 71,8 37,8", "plain", 7, up=1.2, wet=True), *[stone(c, 54 + d * x, 17 - y, 8.5, 4.6, -d * v) for d in (-1, 1) for c, x, y, v in ((HONEY, 27, 0, 0), (SAND, 25, 12, 26), (SAND, 25, -11, -26))]],
    compass=[*[piece(c, turned("54,14 63,46 54,54 45,46", a), k, 5) for a, c, k in ((45, HONEY, "plain"), (135, SAND, "speck"), (225, HONEY, "band"), (315, SAND, "plain"))], *[piece(c, turned("54,-2 65,43 54,56 43,43", a), k, 5, up=1.3) for a, c, k in ((90, GRAY, "speck"), (180, DENIM, "vein"), (270, GRAY, "band"), (0, JASPER, "plain"))], stone(CREAM, 54, 54, 10, kind="plain", up=1.2, wild=.01)],
    scanner=[piece(GRAY, "82,56 110,32 102,56 110,82", "band"), piece(RUST, curve("36,32 48,12 72,18 74,32"), "plain"), *_cuts(curve("-2,56 10,38 30,28 54,26 76,40 88,56 76,72 54,86 30,84 10,74", True), [-4, 24, 32.5, 41, 47.5, 58, 65, 73, 90], [HONEY, BASALT, SAND, BASALT, DOVE, BASALT, CREAM, BASALT], kind="plain", soft=8, gap=.3, up=1.1), *_eye(12, 52, 3.2)],
    passwords=_turn([*row([SAND, TAUPE, AMBER, HONEY], "54,48 54,116", 4, 14), stone(RUST, 70, 90, 10, 6.4), stone(AMBER, 69, 108, 9, 6.4), *_ring([HONEY, AMBER, SAND, RUST, HONEY, TAUPE], 54, 22, 22, 9, 15, up=1.2)], -42),
    security=[stick(WOOD, "54,6 54,-18", 4.4), piece(CORAL, "57,-18 80,-11 57,-3", "plain", 5), *laid([GRAY, DOVE, "#5F88AA", TAUPE, GRAY, DOVE, SAND], "22,34 86,34 90,106 18,106", ((30, 44), (54, 46), (78, 44), (28, 69), (80, 69), (28, 95), (80, 95)), [curve("42,108 42,80 54,68 66,80 66,108", True)], soft=10), piece("#6B4A33", curve("44,107 44,82 54,71 64,82 64,107"), "band", 5), *[stone(c, x, 14, 8.6, 9, box=3.4) for c, x in ((GRAY, 18), (SAND, 42), (DOVE, 66), (TAUPE, 90))], *row([DOVE, TAUPE, GRAY], "8,28 100,28", 4, 12, up=1.2), stone(SKY, 54, 50, 6, 8, kind="glass", up=1)],
    assistant=[*[stone(c, 54 + d * x, y, 13, 4.8, d * a) for d in (-1, 1) for c, x, y, a in ((RUST, 42, 72, 12), (TAUPE, 41, 86, 32), (RUST, 34, 97, 52))], *[v for d in (-1, 1) for v in row([RUST, SAND], [(54 + d * 32, 60), (54 + d * 46, 48), (54 + d * 44, 34)], 2, 10)], *[piece(c, [(54 + d * a, b) for a, b in q], k, 7, up=1.3) for d in (-1, 1) for c, q, k in ((CORAL, ((36, 34), (30, 18), (34, 2), (42, 14), (44, 34)), "plain"), (JASPER, ((44, 36), (47, 16), (56, -2), (62, 16), (56, 34)), "speck"))], *[stick(WOOD, [(54 + d * 11, 56), (54 + d * 12, 40)], 5) for d in (-1, 1)], *laid([CORAL, RUST, "#D8887E", CORAL, SAND], curve("16,70 28,54 54,49 80,54 92,70 80,90 54,96 28,90", True), ((30, 66), (54, 62), (78, 66), (40, 86), (68, 86)), up=1.3), *[v for d in (-1, 1) for v in _eye(54 + d * 12, 37, 4.4)]],
    search=[stick(WOOD, "72,72 106,106", 15), stone("#A9D6E4", 42, 42, 29, kind="glass", wild=.01, up=.6), *_ring([TAUPE, RUST, SAND, GRAY, RUST, CREAM], 42, 42, 34, 12, 14, up=1.3), stone(HONEY, 74, 74, 8.5, kind="plain", wet=True, up=1.3)],
    downloads=[*_ring([DOVE, GRAY, TAUPE], 54, 8, 9.5, 6, 7.5), *row([DENIM, GRAY, "#5D7FA0", DENIM], "54,20 54,98", 4, 13), stick(WOOD, "28,30 80,30", 9, up=1.3), *row([GRAY, DENIM, DOVE, "#5D7FA0", DOVE, DENIM, GRAY], _arc(54, 60, 40, 168, 12), 7, 13, up=1.2), piece(BASALT, "14,42 32,64 2,72", "speck", 6, up=1.3), piece(BASALT, "94,42 76,64 106,72", "speck", 6, up=1.3)],
    cloud=[*[stone(c, x, y, a, b) for c, x, y, a, b in (("#A9C6DA", 18, 13, 11, 9), ("#B4D4EA", 52, 14, 11, 8.5), ("#9DBDD4", 35, 5, 14, 11), (DOVE, 35, 17, 14, 6.5))], *[stone(SKY, 35, y, 4, 5, kind="glass") for y in (30, 41)], piece(DENIM, "90,62 78,34 94,38 98,54"), piece(GRAY, "92,62 96,40 112,36 104,58"), *row([CREAM, SAND, CREAM, DOVE], curve("4,86 24,99 52,102 78,94"), 4, 13), *fitted([DENIM, GRAY, "#5D7FA0", "#6F98BC", DOVE], curve("0,72 6,56 26,48 50,50 72,64 90,54 102,58 94,78 76,92 50,95 20,92 4,84", True), 9, seed=2, up=1.2), *_eye(18, 72, 2.8)],
    home=[piece(GRAY, "76,2 90,2 90,30 76,24", "speck", 5), *fitted([CREAM, SAND, DOVE, TAUPE, "#D9D6CC"], "18,52 54,18 90,52 90,106 18,106", 9, ["42,108 42,72 64,72 64,108", disc(54, 50, 9)], seed=3, soft=10), piece("#7A4E34", "43,106 43,74 63,74 63,106", "band", 5), stone(HONEY, 59, 92, 2.6, kind="plain", up=.4), stone(SKY, 54, 50, 8.6, kind="glass"), *row([RUST, BRICK, TAUPE, RUST], "50,8 0,58", 4, 15, up=1.5), *row([BRICK, RUST, TAUPE, BRICK], "58,8 108,58", 4, 15, up=1.5), stone(RUST, 54, 6, 8, 7, kind="plain", up=1.6)],
    people=[*_penguin(18, 50, .82, "#394A68"), *_penguin(92, 50, .82, "#593C6C"), *_penguin(55, 46, 1.02, BASALT)],
    plants=[stick("#7E8F52", curve("54,46 52,64 54,84"), 6.5), stone(MOSS, 36, 68, 15, 6.5, 24), stone(SAGE, 73, 66, 15, 6.5, -24), *[stone([HONEY, AMBER, SAND][i % 3], *at(54, 28, 23, a), 12, 7, a) for i, a in enumerate(range(0, 360, 33)[:11])], stone("#6B4430", 54, 28, 15, kind="speck", up=1.2, wild=.02), *fitted([TAUPE, RUST, GRAY, SAND], "28,88 80,88 73,114 35,114", 5, seed=5, soft=9), *row([RUST, TAUPE, RUST], "22,84 86,84", 3, 10, up=1.3)],
    sleep=[*laid([HONEY, SAND, CREAM, HONEY, AMBER, SAND, HONEY], _arc(48, 54, 52, 28, 283) + _arc(71, 43.6, 41.6, 255, 56), [at(48, 54, 43, a) for a in (44, 80, 115, 150, 187, 224, 262)], soft=10, up=1.3), *[stone(c, x, y, r, r * .9, t, "glass", up=1.1) for c, x, y, r, t in ((SKY, 74, 40, 9, 20), (SEA, 93, 56, 6.6, -15), ("#8FC3E0", 76, 66, 5.4, 40))]],
    calm=[stone("#2B4A78", 54, 96, 44, 13, 0, "vein", up=1.2, wet=False), stone(RUST, 52, 73, 34, 11.5, -2, "band", up=1.3), stone(DOVE, 57, 52, 27, 11, 3, "speck", up=1.3, wet=False), stone(SAGE, 53, 33, 19, 9.5, -4, "mottle", up=1.3), stone(SAND, 55, 16, 13, 8.5, 5, "band", up=1.3), stone(CORAL, 54, 2, 8, 6.6, 0, "plain", up=1.2, wet=True), stone(MOSS, 92, 74, 14, 5.6, -52, "plain"), stone("#7DB13F", 101, 82, 11, 5, -20, "plain")],
    sports=laid([BASALT] + [CREAM, DOVE, "#D9D6CC", SAND, CREAM] + ["#30343F"] * 5 + [DOVE, CREAM] * 2 + ["#D9D6CC"], disc(54, 54, 52), [(54, 54)] + [at(54, 54, 28, a) for a in range(-54, 306, 72)] + [at(54, 54, 46, a) for a in range(-90, 270, 72)] + [at(54, 54, 53, a) for a in range(-54, 306, 72)], soft=10),
    work=[stick(WOOD, curve("34,30 38,10 70,10 74,30"), 8), *fitted([RUST, TAUPE, "#8B6A4F", SAND, "#B9743A"], curve("4,32 54,29 104,32 107,64 104,98 54,101 4,98 1,64", True), 9, seed=4), *row([TAUPE, "#6B4A33", TAUPE, "#6B4A33"], "0,58 108,58", 6, 11, up=1.3), stone(HONEY, 54, 62, 10, 11, kind="plain", wet=True, up=1.4, box=3)],
    gifts=[*laid([DOVE, SAGE, "#5FA9A4", CREAM], "8,46 100,46 96,106 12,106", ((24, 59), (26, 92), (84, 62), (84, 95)), ["45,40 63,40 63,110 45,110"], soft=9), *row([BRICK, CORAL, BRICK], "54,46 54,108", 3, 15, up=1.2), *row([SAND, SAGE, DOVE, SAND], "2,44 106,44", 5, 13, up=1.3), *[stone(c, 54 + d * x, y, a, b, d * v, up=1.6) for d in (-1, 1) for c, x, y, a, b, v in ((CORAL, 15, 50, 13, 6, 52), (JASPER, 25, 20, 21, 11.5, -24))], stone(HONEY, 54, 28, 10, 9, kind="plain", up=1.8, wet=True)],
    tasks=_turn([*[stone(c, x, y, 23, 12.5, a, "glass", up=.8) for c, x, y, a in (("#A9D6E4", 40, 22, 62), ("#C3E0E6", 66, 20, 108))], piece(BASALT, "100,52 114,60 100,68", "plain", 6), *_cuts(curve("22,60 30,42 54,34 82,42 104,60 82,78 54,86 30,78", True), [20, 40, 54, 69, 84, 106], [HONEY, BASALT, AMBER, "#30343F", HONEY], gap=.3, up=1.2), *[stick("#5B4030", curve(q), 3) for q in ("8,46 0,32 -6,30", "16,42 14,26 8,20")], stone("#6B4A33", 13, 59, 15.5, 15, kind="speck", up=1.3), *_eye(7, 56, 3.2)], -10),
    meetings=[*[stick(c, q, 13) for c, q in ((WOOD, "24,4 84,5"), ("#8C6C4C", "24,104 84,103"), ("#8C6C4C", "3,26 4,84"), (WOOD, "105,26 104,84"))], stone(BASALT, 54, 56, 26, 24, kind="plain", flat=6, wet=False), *_ring([GRAY, DOVE, TAUPE, "#5F88AA"], 54, 55, 30, 10, 14.5, 28, up=1.1), stick(WOOD, "39,71 70,59", 7), stick(WOOD, "38,59 69,71", 7), *[piece(c, [(x + a * k, y + b * k) for a, b in curve("0,-26 9,-10 13,4 7,14 -7,14 -13,4 -7,-9", True)], "glass", 6, up=u) for c, x, y, k, u in ((JASPER, 43, 45, 1.1, 1), (AMBER, 65, 47, 1.05, 1), (HONEY, 54, 50, 1.15, 1.3))]])
STYLE = dict(name="Little Stones", has=tuple(THINGS), draw=draw, halo=.95)

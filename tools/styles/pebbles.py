"""Little Stones, laid anew: each thing is put together from beach finds. Whole rounded pebbles, few and large, fitted by size and turned along the form; sea glass, slate, shell and driftwood where the thing needs them. There is no ground: between the stones one sees what lies behind."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image

JASPER, BRICK, CORAL, AMBER, HONEY, SAND, MOSS, SAGE, SEA, DENIM, BLUE, SKY, PLUM, ROSE, QUARTZ, SMOKE, BASALT, WOOD = "#C23B2B", "#96362B", "#E2704A", "#E08A26", "#EDB540", "#DDBF8C", "#4F8A48", "#93B07A", "#2D8F8A", "#3E6EA8", "#2A55A0", "#8FBFDC", "#7D5A93", "#E59A97", "#F3EDDF", "#A9ABA8", "#474B55", "#A98660"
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
            m = np.clip((l / np.maximum(q, 1e-3) - l) * K / lean + .5, 0, 1); m[q < .3] = 1; q = np.clip(q, 0, .996); high = min(o["rx"], o["ry"]) * (.70 if o["flat"] < 6 else .16) * np.sqrt(1 - q ** o["flat"]); high = high + min(o["rx"], o["ry"]) * (.006 if kind == "slate" else .016 if wet else .032) * no(2.6) * (1 - q ** 3)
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
    camera=[*row([BASALT], "40,20 68,20", 2, 15, up=1), stone(JASPER, 86, 22, 8, 5.5, kind="plain", wet=True), *fitted([DENIM, BLUE, SEA, DENIM], curve("8,30 30,27 78,27 100,30 105,42 105,84 99,94 54,96 9,94 3,84 3,42", True), 12, [disc(54, 61, 25.5)], seed=7), *row([QUARTZ, SAND, SMOKE], disc(54, 61, 21.5), 12, 8.5, closed=True, up=1.1), stone(BASALT, 54, 61, 17, kind="plain", up=.8, wild=.01), stone("#2348C0", 54, 61, 13, kind="glass", up=.3, wild=.01), stone("#7FB9F2", 48.5, 55, 4.6, 3.6, -40, kind="glass", up=.2), stone(HONEY, 91, 39, 7.5, 6, kind="plain", wet=True, up=1.1)],
    browser=[stick(WOOD, _arc(54, 46, 46, 150, 30), 7), stick(WOOD, "54,90 54,104", 8), stick(WOOD, "32,106 76,106", 8), *fitted([DENIM, BLUE, DENIM, "#4F86C2"], _globe, 15, _land, seed=2, uneven=.3), *[v for q, n, e in zip(_land, (3, 4, 2), (3, 4, 5)) for v in fitted([MOSS, "#7DB13F", "#5E9C46"], q, n, seed=e, uneven=.3)]],
    photos=[*fitted([SKY, "#BFDCE8"], "14,17 95,17 95,62 14,62", 5, [disc(72, 36, 13)], seed=6), stone(HONEY, 72, 36, 12.5, kind="plain", wet=True), *fitted([DENIM, PLUM, BLUE], "14,78 14,62 36,30 54,56 70,46 95,68 95,78", 6, seed=9, up=1.2, soft=8), stone(QUARTZ, 36, 38, 8, 6.5, kind="plain", up=1.3), *row([SEA, MOSS, "#2F9F92"], "14,87 95,87", 4, 17, up=1.1), *[stick(WOOD, q, 7.5, up=1.5) for q in ("8,0 9,106", "100,2 99,108", "0,10 108,8", "2,98 107,99")]],
    calendar=[stick("#C9A877", curve("30,30 40,8 54,2 68,8 78,30"), 2.6, "twine"), slab("#35485F", "10,26 98,24 100,60 98,104 54,106 11,103 8,64", up=1.5), stick(WOOD, "0,24 108,22", 9, up=1.6), *row([QUARTZ, "#FBF6E8", SAND], "28,46 80,46", 4, 14, up=1.1, wet=True), *row(["#FBF6E8", QUARTZ], "74,58 50,98", 3, 14, up=1.1, wet=True), *[stone(JASPER, x, 24, 6.4, 5.6, kind="plain", wet=True, up=.7) for x in (30, 78)]],
    music=[*fitted([AMBER, HONEY, CORAL, AMBER], _fig, 13, [disc(54, 72, 10.5)], seed=5), stone(BASALT, 54, 72, 9.6, kind="plain", wet=True, up=.4), stick(WOOD, "54,60 54,12", 11.5, up=1.5), *row([BRICK], "42,92 66,92", 2, 6.5, kind="plain", up=.9), stick("#F4EBD6", "51.4,14 51.4,91", 1.1, "twine", up=.5), stick("#F4EBD6", "56.6,14 56.6,91", 1.1, "twine", up=.5), stone(BRICK, 54, 8, 11.5, 13, kind="vein", up=1.3), *[stone(QUARTZ, 54 + d * 14.5, y, 5, 4, kind="plain", wet=True) for d in (-1, 1) for y in (1.5, 12.5)]],
    weather=[stone(HONEY, 72, 34, 21, kind="plain", wet=True), *[stone([AMBER, CORAL][i % 2], *at(72, 34, 31.5, a), 7.4, 4.4, a) for i, a in enumerate(range(-140, 60, 33))], *[stone(c, x, y, r, s, a, k, up=1.3) for c, x, y, r, s, a, k in (("#A9C6DA", 74, 56, 16, 14, 0, "vein"), ("#A8CAE2", 34, 46, 17, 16, 0, "plain"), ("#9DBDD4", 90, 68, 13, 11, 10, "speck"), ("#B4D4EA", 55, 50, 18, 17, 20, "vein"), ("#A9C6DA", 14, 65, 13, 11.5, 0, "speck"), ("#8FB3CE", 37, 70, 17, 9.5, 0, "band"), ("#B7D3E6", 66, 71, 16, 9, 0, "plain"))], *[stone(c, x, y, 5.6, 8.4, 14, "glass", out=(1 - .26 * np.sin(-T) ** 3) * 1) for c, x, y in ((BLUE, 24, 92), (SEA, 50, 98), (BLUE, 76, 92))]],
    settings=[*[stick(WOOD, [at(54, 54, 8, a), at(54, 54, 46, a)], 6) for a in range(0, 180, 45)], *[stick(WOOD, [at(54, 54, 8, a), at(54, 54, 46, a)], 6) for a in range(180, 360, 45)], *[stone([JASPER, SEA][i % 2], *at(54, 54, 50, a), 9, 5.6, a, "plain" if i % 2 else None, wet=True, up=1.2) for i, a in enumerate(range(0, 360, 45))], *row([AMBER, HONEY, AMBER, SAND], disc(54, 54, 31), 12, 12.5, closed=True, up=1.4), stone(BRICK, 54, 54, 12, kind="vein", up=1.4), stone(HONEY, 54, 54, 5, kind="plain", wet=True, up=.6)],
    coffee=[*row([SEA, DENIM, SEA], _arc(80, 66, 21, -80, 84, 20), 4, 9.5), *fitted([DENIM, BLUE, SEA, SKY], curve("10,46 48,52 86,46 86,72 78,96 64,106 32,106 18,96 10,72", True), 11, seed=8), *row([QUARTZ, SKY, QUARTZ, SAND], _arc(48, 44, 37, 180, 540, 10, 40), 12, 8, closed=True, up=1), stone("#5A3423", 48, 44, 31, 6.8, kind="plain", wet=True, up=.5, wild=.0, box=2, flat=9), *[stone(QUARTZ, x, y, r, r * .8, a, "plain") for x, y, r, a in ((34, 27, 5.6, 60), (39, 16, 5, 110), (34, 6, 4.2, 60), (56, 26, 5.6, 60), (61, 14, 5, 110), (56, 3, 4.2, 60))]],
    pets=[*row([AMBER, BASALT, AMBER, BASALT, AMBER, QUARTZ], curve("72,99 92,101 102,86 97,70 101,54"), 5, 13), *fitted(lambda x, y: QUARTZ if abs(x - 54) < 11 and y > 56 else [AMBER, SAND, "#B9743A", AMBER][int(x + y * 3) % 4], _cat, 10, seed=3), stone(QUARTZ, 43, 103, 10, 6.5, kind="plain", up=1.2), stone(QUARTZ, 65, 103, 10, 6.5, kind="plain", up=1.2),
          *[slab(AMBER, q, "band", 3, 7, up=1) for q in ("30,24 32,-4 50,14", "78,24 76,-4 58,14")], stone(AMBER, 54, 30, 28, 22.5, kind="plain", up=1.5, wild=.02), *[stone("#8C4F26", x, y, 7, 2.5, a, "plain", up=.3) for x, y, a in ((54, 14, 90), (44, 15, 75), (64, 15, 105), (31, 32, 10), (77, 32, -10))], stone(QUARTZ, 54, 41, 12.5, 8.5, kind="plain", up=.6), *[stone("#5DB24A", x, 28, 5.6, 5, kind="glass", up=.4) for x in (42, 66)], *[stone(BASALT, x, 28, 1.9, 3.8, kind="plain", wet=True, up=.1) for x in (42, 66)], stone(CORAL, 54, 37, 3.8, 2.7, kind="plain", wet=True, up=.4)])
STYLE = dict(name="Little Stones", has=tuple(THINGS), draw=draw, halo=.95)

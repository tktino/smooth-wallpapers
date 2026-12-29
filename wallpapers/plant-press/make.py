"""A page of a plant collection: one large fern, a daisy and a cosmos, pressed flat on deep green card, held by narrow strips of paper. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE
from two import both, fine

DAY = dict(card=("#33493B", "#41594A"), pressed=.20, light=1.0, tint=(1, 1, 1), pool=0.)
NIGHT = dict(card=("#101B16", "#1B2B23"), pressed=.26, light=.40, tint=(.90, 1.0, 1.12), pool=.55)
FERN, FERN2, FERN3, STEM = "#8B9A4E", "#C2A957", "#8A5A2C", "#7A6A35"


def ease(a, b, x): return step(a, b, x).astype(F)


class Page:
    def __init__(s, x, y, k): s.x, s.y, s.k, s.front, s.near = x, y, k, np.zeros(x.shape, F), np.full(x.shape, .12, F); s.a = np.zeros(x.shape + (3,), F)

    def part(s, l, t, r, b):
        h, w = s.x.shape; q = [int(np.clip(v * s.k + m / 2, 0, m)) for v, m in ((l, w), (t, h), (r, w), (b, h))]; return np.s_[q[1]:q[3], q[0]:q[2]] if q[2] - q[0] > 2 and q[3] - q[1] > 2 else None

    def lay(s, at, m, col, thin=0., near=.6, lift=1.):
        """A flat thing on the page: a short shade around it, then the thing. thin: how much of what lies below shows through."""
        d = max(1, round(1.1 * s.k * lift)); z = blur(np.pad(m, d * 3), 1.5 * s.k * lift); z = np.roll(z, (d, round(d * .6)), (0, 1))[d * 3:-d * 3, d * 3:-d * 3]; s.a[at] *= (1 - .50 * z * (1 - m))[..., None]
        if thin: under = s.a[at]; col = mix(col, col * np.clip(under * 2.2 + .10, 0, 1), thin * s.front[at])
        s.a[at] = mix(s.a[at], col, m); s.front[at] = np.maximum(s.front[at], m); s.near[at] = mix(s.near[at], np.full(m.shape, near, F), m)

    def local(s, x0, y0, a, long, wide):
        """Places along and beside a line that starts at x0, y0 and runs in direction a (degrees, 0 is up)."""
        r = max(long, wide) * 1.15 + 2; at = s.part(x0 - r, y0 - r, x0 + r, y0 + r)
        if at is None: return None, None, None
        q = math.radians(a); X, Y = s.x[at] - x0, s.y[at] - y0; return at, X * math.sin(q) - Y * math.cos(q), X * math.cos(q) + Y * math.sin(q)

    def pinna(s, x0, y0, a, long, wide, seed, old):
        """One feather of the fern: small round lobes on both sides of a thin rib, each with a vein of its own."""
        at, u, v = s.local(x0, y0, a, long, wide)
        if at is None: return
        e = np.random.RandomState(seed); bend = e.normal(0, .10) + .10; v = v + bend * u * u / long; n = 1.1 * noise(u * .12, v * .12, seed) ; t = np.clip(u / long, 0, 1.2); W = wide * np.clip(t * 9, 0, 1) ** .6 * np.clip(1 - t, 0, 1) ** .72; side = np.where(v > 0, .5, 0.); av = np.abs(v); gap = np.clip(wide * .40, 1.6, 5.2); f = ((u - .42 * av) / gap + side) % 1; hump = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); out = np.minimum(av - W * (.16 + .88 * hump ** .75) - .10 * n, 99); m = cover(np.maximum(np.maximum(out, -u), u - long), 1.2 / s.k); r = av / np.maximum(W, .5)
        big, small = noise(u * .035 + e.uniform(0, 50), v * .05, 3), noise(u * .30, v * .30, seed + 1); c = mix(lin(FERN), lin(FERN2), np.clip(.30 + .45 * big + .9 * old + .30 * t, 0, 1)); c = mix(c, lin(FERN3), np.clip((r - .72) * 1.6 + .55 * (t - .75) + .9 * big - .30 + old * .8, 0, .85)); c = c * (.92 + .16 * small)[..., None]
        vein = np.exp(-((f - .5) * gap / .22) ** 2) * ease(.05, .2, r) * (r < .9); fork = np.exp(-(((np.abs(f - .5) - .22 * r) * gap) / .16) ** 2) * .5; c = c * (1 - .26 * np.maximum(vein, fork))[..., None]; c = c * (1 - .42 * np.clip(1 - (W * (.16 + .88 * hump ** .75) - av) / .9, 0, 1) * .6)[..., None]
        spots = (np.exp(-(((f - .5) * gap) ** 2 + (((av * 1.0) % 2.4) - 1.2) ** 2) / .20) * (r < .75) * (r > .15)) * (wide > 7); c = mix(c, lin("#5A3518"), spots * .55); rib = cover(av - .55 * (1 - .6 * t), 1 / s.k); c = mix(c, lin(STEM) * (1.15 - .35 * np.sign(v))[..., None], rib); s.lay(at, m, c, near=.55)

    def petal(s, x0, y0, a, long, wide, seed, color, base, kind, thin=.30):
        at, u, v = s.local(x0, y0, a, long, wide)
        if at is None: return
        e = np.random.RandomState(seed); w = noise(u * .06, v * .06, seed) * 1.0; v = v + e.normal(0, .06) * u * u / long; t = u / long; q = v / wide
        if kind == "daisy": W = wide * np.clip(.42 + t * 1.5, 0, 1) ** .9; end = 1 - .16 * np.abs(q) ** 2.4 - .035 * np.cos(q * 7 + e.uniform(-1, 1)); veins = np.abs(np.sin(q * 5.2 + w * .3)); lines = np.exp(-(np.cos(q * 5.2 + w * .3) * 3.6) ** 2)
        else: W = wide * np.sin(np.clip(.10 + t * .80, 0, 1) * math.pi * .62) ** 1.15; end = 1 - .10 * np.abs(q) ** 2 - .075 * (1 - np.abs(np.cos(q * math.pi * 1.5 + e.uniform(-.2, .2)))) ** 1.0 * 1.3; z = np.arctan2(v, u + long * .10); lines = np.exp(-(np.sin(z * 26 + w * .8) * 3.2) ** 2)
        m = cover(np.maximum(np.maximum(np.abs(v) - W + .5 * w, (t - end) * long), -u), 1.2 / s.k); big = noise(u * .05 + seed, v * .05, 5); small = noise(u * .5, v * .12, seed + 2); c = mix(lin(base), lin(color), ease(.05, .55, t)); c = c * (1 + .14 * big + .06 * small)[..., None]; c = c * (1 - lines * (.22 if kind == "daisy" else .26))[..., None]; crease = np.gradient(blur(noise(u * .10, v * .25, seed + 4), 1), axis=1) * s.k; c = c * (1 + np.clip(crease * 1.1, -.14, .14))[..., None]
        rim = np.clip(1 - np.minimum(W - np.abs(v), (end - t) * long) / (2.0 if kind == "daisy" else 3.2), 0, 1); c = mix(c, c * lin("#C99A66") * 1.25, np.clip(rim * (.45 + .6 * big + .2), 0, .85)); s.lay(at, m, c, thin=thin, near=.72, lift=.8)

    def stem(s, pts, wide, color=STEM, thin=.75, near=.5):
        q = np.array(pts, F); at = s.part(q[:, 0].min() - 5, q[:, 1].min() - 5, q[:, 0].max() + 5, q[:, 1].max() + 5)
        if at is None: return
        d, al = stroke(s.x[at], s.y[at], [tuple(v) for v in q]); L = float(np.hypot(*np.diff(q, axis=0).T).sum()); w = wide / 2 * (1 - (1 - thin) * al / L) * (1 + .12 * noise(al * .08, al * 0, 9)); m = cover(d - w, 1.2 / s.k); z = np.clip(d / np.maximum(w, .1), 0, 1); c = lin(color) * (1.12 - .55 * z ** 2 + .16 * noise(al * .05, d * 1.8, 10) + .10 * np.sin(d * 9))[..., None]; s.lay(at, m, np.clip(c, 0, 1), near=near)

    def blade(s, x0, y0, a, long):
        """A small leaf at the stem of the daisy, with blunt teeth."""
        at, u, v = s.local(x0, y0, a, long, long * .3)
        if at is None: return
        v = v + .006 * u * u; t = np.clip(u / long, 0, 1); W = long * .17 * np.clip(np.sin(math.pi * t ** .75), 0, 1) ** .8 * (.80 + .20 * np.cos(u * 1.15)) + .5; m = cover(np.maximum(np.maximum(np.abs(v) - W, -u), u - long), 1.2 / s.k); f = ((u - .9 * np.abs(v)) / 4.2 + (v > 0) * .5) % 1; c = mix(lin("#7E8B46"), lin("#A8924E"), np.clip(.35 + .6 * noise(u * .12, v * .2, 31), 0, 1)) * (1 + .22 * np.exp(-((f - .5) * 4.2 / .4) ** 2) + .30 * np.exp(-(v / .5) ** 2) - .25 * np.clip(1 - (W - np.abs(v)) / 1.2, 0, 1))[..., None]; s.lay(at, m, c, near=.5)

    def dots(s, x0, y0, r, n, colors, size, seed):
        """The heart of a flower: small florets, each set at the golden angle."""
        at = s.part(x0 - r * 1.2, y0 - r * 1.2, x0 + r * 1.2, y0 + r * 1.2)
        if at is None: return
        d = np.hypot(s.x[at] - x0, s.y[at] - y0) + .5 * noise(s.x[at] * .5, s.y[at] * .5, seed); s.lay(at, cover(d - r, .8), lin(colors[0]) * (1.0 - .35 * ease(.4, 1, d / r))[..., None], near=.8, lift=1.2); e = np.random.RandomState(seed)
        for i in range(n):
            q = r * .97 * math.sqrt((i + .5) / n); z = i * 2.39996; u, v = x0 + q * math.sin(z), y0 + q * math.cos(z); c = s.part(u - 3, v - 3, u + 3, v + 3); z_ = size * e.uniform(.8, 1.15)
            if c is None: continue
            p = np.hypot(s.x[c] - u, s.y[c] - v); m = cover(p - z_, 1 / s.k); g = np.clip(1.15 - .5 * p / z_ - .28 * ((s.x[c] - u) + (s.y[c] - v)) / z_, .3, 1.7); s.a[c] *= (1 - .30 * np.exp(-(np.maximum(p - z_, 0) / .5) ** 2) * (1 - m))[..., None]; s.a[c] = mix(s.a[c], lin(colors[1 + (e.rand() < .3 + .5 * (q / r > .7))]) * g[..., None], m)

    def strip(s, x0, y0, a, long, wide):
        at, u, v = s.local(x0, y0, a, long, wide)
        if at is None: return
        u = np.abs(u); d = np.maximum(np.abs(v) - wide / 2 - .15 * noise(u * .3, v * .3, 12), u - long / 2 - .5 * noise(v * .9, v * 0 + x0, 13)); m = cover(d, 1.2 / s.k); fib = noise(u * .9, v * 3, 14); c = lin("#E9DFC2") * (.90 + .05 * fib - .10 * ease(long * .30, long * .5, u))[..., None]; s.lay(at, m, c, near=.9, lift=1.3)


def path(p0, p1, p2, n=60): return [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)) for t in np.linspace(0, 1, n)]


def fern(s, way, long, wide, pairs, seed=1):
    q = np.array(way, F); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; e = np.random.RandomState(seed); todo = []
    for i in range(pairs):
        t = .14 + .84 * (i / (pairs - 1)) ** .92; L = long * (1 - t) ** .80 * float(np.clip((t - .02) / .22, 0, 1)) ** .5 + 2.5
        for side in (-1, 1):
            z = min(.995, t + (.5 * .84 / pairs if side > 0 else 0)) * (len(q) - 1); j = min(int(z), len(q) - 2); p = q[j] + (q[j + 1] - q[j]) * (z - j); a = math.degrees(math.atan2(d[j, 0], -d[j, 1])); todo.append((p[0], p[1], a + side * (68 - 26 * t + e.normal(0, 2.2)), L * e.uniform(.93, 1.05), max(1.5, wide * (L / long) ** .62), seed * 100 + 2 * i + (side > 0), float(np.clip(e.normal(.02, .10) + (.35 if e.rand() < .07 else 0), 0, .6))))
    for v in todo: s.pinna(*v)
    s.stem(way, 4.2, "#8C6A35", .22, near=.6)


def daisy(s, x0, y0, r, seed):
    e = np.random.RandomState(seed)
    for ring in (0, 1):
        for i in range(11): a = 360 / 11 * (i + .5 * ring) + e.normal(0, 3.4); s.petal(x0 + r * .16 * math.sin(math.radians(a)), y0 - r * .16 * math.cos(math.radians(a)), a, r * .84 * e.uniform(.90, 1.04), r * .150 * e.uniform(.9, 1.1), seed * 50 + ring * 20 + i, "#EFE9D6", "#D8CDA0", "daisy", .20)
    s.dots(x0, y0, r * .27, 170, ("#7A4E12", "#D79A2B", "#A56A1C"), r * .021, seed)


def cosmos(s, x0, y0, r, seed):
    e = np.random.RandomState(seed)
    for i in (0, 2, 4, 6, 1, 3, 5, 7): a = 45 * i + 14 + e.normal(0, 3); s.petal(x0 + r * .08 * math.sin(math.radians(a)), y0 - r * .08 * math.cos(math.radians(a)), a, r * .92 * e.uniform(.94, 1.04), r * .36, seed * 50 + i, "#B9587F", "#74264C", "cosmos", .34)
    s.dots(x0, y0, r * .15, 60, ("#5E3410", "#E0A32E", "#8A4A18"), r * .020, seed)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); s = Page(x, y, k)
    # ---- The card: dyed fibers, a little uneven, and pale traces of leaves that lay here before
    g = np.random.RandomState(3).normal(0, 1, x.shape).astype(F); f1 = blur(g, .5 * k); f1 /= f1.std(); fib = noise(x * .16 + 2 * noise(x * .05, y * .05, 20), y * 1.5, 21) + noise(x * 1.5, y * .16 + 2 * noise(x * .05, y * .05, 22), 23); soft = fbm(x * .008, y * .008, 4, 24); card = mix(lin(c["card"][0]), lin(c["card"][1]), np.clip(.5 + .40 * soft + .10 * fib, 0, 1)) * (1 + .028 * f1)[..., None]; few = np.clip(noise(x * .35, y * 2.6, 25) - .72, 0, 1) + np.clip(noise(x * 2.6, y * .35, 26) - .72, 0, 1); card = card * (1 + .8 * few)[..., None]; s.a[:] = card
    ghost = Page(x, y, k); fern(ghost, path((-150, 392), (-60, 250), (112, 118)) if tall else path((-270, 172), (-150, 130), (-10, 70)), 74 if tall else 52, 11, 24, 5); z = blur(ghost.front, 1.4 * k); gy, gx = np.gradient(z); s.a = s.a * (1 + np.clip((gx * .6 + gy * .8) * k * .55, -.12, .12) - .045 * z)[..., None];
    # ---- The plants
    if tall:
        co, da = (108, -118, 46), (-114, -66, 44); s.stem(path((104, -114), (122, -56), (98, 17)), 3.4, "#7C7A3C", .8)
        for u, v, a, l in ((112.5, -56, 62, 44), (112, -48, -58, 32), (106.5, -18, 74, 44), (105, -13, -66, 32)):
            for j, q in enumerate((0, 24, -22, 40)): b = math.radians(a + q); s.stem(path((u, v), (u + l * .5 * math.sin(b), v - l * .4 * math.cos(b)), (u + l * (1 - .13 * j) * math.sin(b * 1.0), v - l * (1 - .13 * j) * math.cos(b * .92))), 1.5, "#7E8444", .4)
        s.stem(path((-114, -64), (-124, -24), (-101, 17)), 3.2, "#7C7A3C", .85)
        for v in ((-116.5, -20, -58, 30), (-114, -11, 74, 26)): s.blade(*v)
        way = path((57, 17), (34, -82), (-42, -184)); fern(s, way, 100, 12.0, 21); cosmos(s, *co, 7); daisy(s, *da, 5)
        for v in ((55, 7, 84, 30, 7), (101.5, 4, 74, 25, 6.5), (-106, 5, 116, 25, 6.5)): s.strip(*v)
    else:
        co, da = (196, -28, 42), (-170, 2, 42); s.stem(path((196, -26), (214, 30), (190, 92)), 3.2, "#7C7A3C", .8)
        for u, v, a, l in ((206, 26, 62, 42), (206, 32, -58, 32)):
            for j, q in enumerate((0, 24, -22, 40)): b = math.radians(a + q); s.stem(path((u, v), (u + l * .5 * math.sin(b), v - l * .4 * math.cos(b)), (u + l * (1 - .13 * j) * math.sin(b), v - l * (1 - .13 * j) * math.cos(b * .92))), 1.5, "#7E8444", .4)
        s.stem(path((-170, 4), (-182, 44), (-152, 92)), 3.0, "#7C7A3C", .85)
        for v in ((-175, 48, -58, 28), (-172, 58, 70, 24)): s.blade(*v)
        way = path((112, 78), (40, 10), (-74, -82)); fern(s, way, 78, 9.6, 23); cosmos(s, *co, 7); daisy(s, *da, 5)
        for v in ((100, 66, 40, 26, 6.5), (197, 78, 74, 23, 6), (-160, 74, 118, 23, 6)): s.strip(*v)
    # ---- Light: by day from a window at the upper left, by night a small lamp near the flowers
    a = s.a; far = np.hypot(x / W * .85, y / H); plants = s.front[..., None]
    if i == 3: a = mix(a, a.mean(-1, keepdims=True) * np.ones(3, F), .16 * s.front); pool = np.exp(-(((x + 10) / (190 if tall else 230)) ** 2 + ((y + (70 if tall else 0)) / (150 if tall else 120)) ** 2)); a = np.where(plants > 0, a * (1 - plants) + plants * a * (c["light"] * np.array(c["tint"], F)) * (.72 + c["pool"] * pool * 1.2)[..., None], a); a = a * (1 + .30 * pool[..., None] * (1 - plants) * ease(-H * .52, -H * .25, y)[..., None])
    a = a * (1 - (.18 if i == 1 else .28) * ease(.55, 1.25, far))[..., None]
    return np.clip(fine(a, .005), 0, 1), np.clip(s.front, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Plant Press", "added": "2026-12-28", "about": "A large fern, a daisy and a cosmos, pressed flat on deep green card and held by strips of paper.", "tags": ["pressed flowers", "fern", "daisy", "botanical", "garden", "green", "vintage", "calm", "day and night"]}, paint, {"tall": 0.232, "wide": 0.235}, over=1.5, jobs=2, quality=92)

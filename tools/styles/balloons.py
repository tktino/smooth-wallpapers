"""Foil Balloons, blown up anew: each thing is one or two large chambers of shiny foil with its picture printed on, a thin flat weld around it, a neck and a ribbon. Folds run from the weld inward, close together in the bends; the belly mirrors an evening sky, a dark horizon and a pale floor. Nothing is a tube that could not be blown up. Needs numpy and Pillow."""
import math, pathlib, sys
from functools import lru_cache
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
import numpy as np
from PIL import Image, ImageDraw
from drawing import trace

N = 864; K = N / 108; F = np.float32
YS, XS = np.mgrid[0:N, 0:N].astype(F) / K
GOLD, ROSE, RED, ORANGE, GREEN, TEAL, SKY, BLUE, VIOLET, SILVER, PEARL, INK, WHITE = "#F2B632", "#F07FA6", "#E0344A", "#EE8240", "#5DB558", "#2AAFA6", "#5DB4EC", "#3A66D6", "#9159CF", "#BFCBDD", "#DCE4F0", "#2B2C4C", "#F4F6FB"
rgb = lambda h: np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], F) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


# ---- shapes ----
def smooth(*p, n=12, closed=True):
    """A soft line through the points; a point given as (x, y, 1) is a corner."""
    m = len(p); out = []
    for i in range(m if closed else m - 1):
        b, c = p[i], p[(i + 1) % m]; a = p[i - 1] if closed or i else b; d = p[(i + 2) % m] if closed or i + 2 < m else c
        if len(b) > 2: a = b
        if len(c) > 2: d = c
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out if closed else out + [tuple(p[-1][:2])]


def disc(x, y, a, b=None, turn=0.):
    b = b or a; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in np.linspace(0, math.tau, 72, endpoint=False)]


def star(x, y, r, s, n=5, turn=0.): return [(x + (s if i % 2 else r) * math.sin(i * math.pi / n + math.radians(turn)), y - (s if i % 2 else r) * math.cos(i * math.pi / n + math.radians(turn))) for i in range(2 * n)]
def path(d): return [list(map(tuple, q)) for q, _ in trace(d)]
def moved(p, dx=0., dy=0., size=1., turn=0., flip=False):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); g = lambda q: [((-x if flip else x) * size * c - y * size * s + dx, (-x if flip else x) * size * s + y * size * c + dy, *r) for x, y, *r in q]; return g(p) if isinstance(p[0], tuple) else [g(q) for q in p]


def curl(x, y, long=20, wide=5, turns=1.5, lean=0.):
    """A ribbon end that has been drawn over a blade: it winds, each turn a little wider."""
    return [(x + lean * t * long + math.sin(t * turns * math.tau) * wide * min(1, .35 + t * 1.1), y + t * long) for t in np.linspace(0, 1, 13)]


def many(p): return [p] if isinstance(p[0], tuple) else p


# ---- one balloon ----
class Balloon:
    def __init__(s, color, *shapes, lines=(), cut=(), prints=(), welds=(), neck=None, folds=1., puff=1.):
        """shapes: outlines joined to one chamber. lines: (points, width), thick arms of the same chamber. cut: holes. prints: (color, shape) or (color, points, width). welds: lines pressed flat inside. neck: (x, y, angle it points to, size)."""
        s.color, s.shapes, s.lines, s.cut, s.prints, s.welds, s.neck, s.folds, s.puff = color, [q for p in shapes for q in many(p)], lines, [q for p in cut for q in many(p)], prints, welds, neck, folds, puff

    def reach(s):
        p = [np.array([v[:2] for v in q]) for q in s.shapes]; p += [np.array([v[:2] for v in q]) + d for q, w in s.lines for d in (-w / 2, w / 2)]
        if s.neck: x, y, a, z = s.neck; p.append(np.array([[x + math.sin(math.radians(a)) * z * 8, y - math.cos(math.radians(a)) * z * 8]]))
        return np.concatenate(p)


class Ribbon:
    def __init__(s, color, *points, width=3.4): s.color, s.p, s.w = color, smooth(*points, closed=False), width
    def reach(s): p = np.array(s.p); return np.concatenate([p - s.w / 2, p + s.w / 2])


class Film(Balloon):
    """Clear film, tight in a frame: one sees through it."""
    def __init__(s, color, shape): super().__init__(color, shape)


def soft(a, r):
    """Blur by r units."""
    r = max(1, round(r * K)); n = 2 * r + 1
    for _ in range(2):
        for x in (0, 1): q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])) / n
    return a.astype(F)


def ink(shapes=(), lines=(), cut=(), ends=True):
    """A mask of polygons and thick lines, 0 to 1."""
    z = 2; im = Image.new("L", (N * z, N * z)); d = ImageDraw.Draw(im); q = lambda p: [(v[0] * K * z, v[1] * K * z) for v in p]
    for p in shapes: d.polygon(q(p), fill=255)
    for p, w in lines:
        e = q(p); d.line(e, fill=255, width=max(1, round(w * K * z)), joint="curve"); r = w * K * z / 2
        for u, v in e if ends else (): d.ellipse((u - r, v - r, u + r, v + r), fill=255)
    for p in cut: d.polygon(q(p), fill=0)
    return np.asarray(im.resize((N, N), Image.BOX), F) / 255


def edt(m):
    """How far each point inside is from the outside, in units; found at half size."""
    m = m[::2, ::2]; g = np.where(m, 1e4, 0).astype(F)
    for i in range(1, len(g)): g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(len(g) - 2, -1, -1): g[i] = np.minimum(g[i], g[i + 1] + 1)
    g = g ** 2; out = g.copy()
    for k in range(1, g.shape[1]):
        if k * k > out.max(): break
        out[:, k:] = np.minimum(out[:, k:], g[:, :-k] + k * k); out[:, :-k] = np.minimum(out[:, :-k], g[:, k:] + k * k)
    return np.asarray(Image.fromarray(np.sqrt(out)).resize((N, N), Image.BILINEAR), F) * 2 / K


def slope(a): return np.stack(np.gradient(a)[::-1], -1) * K


def blown(on):
    """How high the air lifts the sheets: a skin held at its outline, found on a coarse net first."""
    u = None
    for c, times in ((32, 300), (16, 160), (8, 120), (4, 260)):
        n = N // c; m = np.asarray(Image.fromarray((on * 255).astype(np.uint8)).resize((n, n), Image.BOX)) > 128; q = (c / K) ** 2; u = np.zeros((n, n)) if u is None else np.asarray(Image.fromarray(u.astype(F)).resize((n, n), Image.BILINEAR), np.float64)
        for _ in range(times): u = np.where(m, (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1) + q) / 4, 0)
    return soft(np.asarray(Image.fromarray(np.sqrt(np.maximum(u, 0)).astype(F)).resize((N, N), Image.BICUBIC)), .9)


def folds(on, d, g, every=5.6):
    """Folds: each starts at the weld and runs inward as a sharp ridge that dies out. As high as they are long."""
    n = slope(soft(on.astype(F), 1.2)); ys, xs = np.nonzero(on & (d < .4)); out = np.zeros((N, N), F)
    if not len(ys): return out
    p = np.c_[xs, ys] / K; p = p[g.permutation(len(p))[:2200]]; got = [p[0]]; far = np.hypot(*(p - p[0]).T); top = d.max()
    while far.max() > every * .6 and len(got) < 130: i = np.where(far > every * .6, far * g.uniform(.6, 1, len(far)), 0).argmax(); got.append(p[i]); far = np.minimum(far, np.hypot(*(p - p[i]).T))
    for x, y in got:
        v = n[min(N - 1, int(y * K)), min(N - 1, int(x * K))]; l = np.hypot(*v)
        if l < .16: continue                                # a corner or a pocket: no fold starts there
        v = v / l; run = min(top * .95, 15) * g.uniform(.5, 1.1); r = run + 2; q = np.s_[max(0, int((y - r) * K)):int((y + r) * K), max(0, int((x - r) * K)):int((x + r) * K)]; X, Y = XS[q] - x, YS[q] - y
        a = X * v[0] + Y * v[1]; b = -X * v[1] + Y * v[0] + g.normal(0, .014) * a * a; w = np.maximum(1.0 + .055 * run - .05 * a, .45); k = np.clip(1 - a / run, 0, 1) ** 1.3 * (a > -1)
        out[q] += k * (np.exp(-np.abs(b / w) ** 1.5) - .5 * np.exp(-((b - 1.9 * w) / w) ** 2)) * g.uniform(.45, 1.1) * np.clip(top / 15, .35, 1)
    return out


def room(up, side, wave, calm=1):
    """What the mirror sees: evening sky, brightest low down, a dark horizon, then a pale floor; at the left a window."""
    edge = .04 + .05 * np.sin(side * 5 + 1) + .05 * wave; band = step(edge + .07, edge, up) * step(-.42, -.16, up); sky = .57 + .43 * np.exp(-((up - .27) / .17) ** 2) - .24 * step(.5, .95, up); floor = .56 + .22 * step(-.22, -.7, up) - .16 * step(-.72, -.98, up)
    return np.where(up > edge, sky, floor) * (1 - .76 * band * calm)


def foil(s, g, z, M):
    """Colors and mask of one balloon, already laid on the picture."""
    at = lambda q: [(v[0] * z + M[0], v[1] * z + M[1]) for v in q]
    m = ink([at(q) for q in s.shapes], [(at(q), w * z) for q, w in s.lines], [at(q) for q in s.cut]); m = np.clip((soft(m, .75) - .5) * 5 + .5, 0, 1)      # a weld turns no sharp corner
    on = m > .5; d = edt(on); top = d.max(); seam = 1.9 * min(1, top / 9); body = d > seam; w = np.zeros((N, N), F)
    if s.welds: w = ink(lines=[(at(q), v * z) for q, v in s.welds]); body &= w < .5
    e = edt(body); wave = np.interp(XS + .35 * YS, np.linspace(-10, 160, 34), g.normal(0, 1, 34)).astype(F); f = folds(body, e, g) * s.folds
    h = blown(body) * 1.18 * s.puff + soft(f, .12) * 1.05 * body; deep = step(4, 9, e); h = soft(h, .2) * (1 - deep) + soft(h, 1.8) * deep + .30 * soft(soft(g.normal(0, 1, (N, N)).astype(F), 2.4), 1.2) * 12 * np.clip(e / 6, 0, 1)
    q = slope(h); c = 1 / np.sqrt(1 + (q ** 2).sum(-1)); nx, ny = -q[..., 0] * c, -q[..., 1] * c; up, side = -2 * c * ny + .08, 2 * c * nx; v = room(up, side, soft(wave, 1), .5 + .5 * step(.5, 6, e)); glint = np.exp(-((nx + .40) ** 2 + (ny + .52) ** 2) / .016) + .35 * np.exp(-((nx - .55) ** 2 + (ny - .35) ** 2) / .010)
    tint = np.ones((N, N, 3), F) * rgb(s.color); p = np.zeros((N, N), F)
    for r in s.prints:
        k = ink([at(u) for u in many(r[1])]) if len(r) < 3 else ink(lines=[(at(u), r[2] * z) for u in many(r[1])]); tint = tint * (1 - k[..., None]) + rgb(r[0]) * k[..., None]; p = np.maximum(p, k * (1.7 if r[0] == INK else 1))
    v = v + ((.62 - v) * .50 * (v < .62) + (.74 - v) * .45 * (v > .74)) * p      # print mirrors less than bare foil
    pinch = soft(f, .35); flat = .66 + .20 * np.clip(pinch, -1, 1) - .30 * np.exp(-((soft(d, .12) - seam) / .35) ** 2) + .20 * np.exp(-((soft(d, .12) - seam * .45) / .35) ** 2); a = soft(body.astype(F), .1); v = v * a + flat * (1 - a)
    v = v[..., None]; dark = tint ** 1.5 * .28 + np.array([.03, .025, .075], F); b = np.where(v < .55, dark + (tint - dark) * v / .55, tint + (1 - tint) * np.clip((v - .55) / .45, 0, 1) ** 1.25 * .84)
    cool = (step(.05, .6, up) * a)[..., None]; b = b * (1 - .10 * cool * np.array([1, .45, 0], F)); b = b + (1 - b) * (np.clip(glint, 0, 1) * a * .88)[..., None]; return np.clip(b, 0, 1), m


def tail(s, g, z, M):
    """The neck: a flat tab of foil, gathered where the ribbon is tied."""
    x, y, a, t = s.neck; x, y = x * z + M[0], y * z + M[1]; t = t * z; c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); X, Y = XS - x, YS - y; u = X * n - Y * c; v = X * c + Y * n      # u runs outward
    wide = np.interp(u / t, (-3, 0, 2.2, 7.2, 8), (4.6, 3.4, 1.9, 4.2, 4.2)) * t; m = np.clip((wide - np.abs(v)) * K * .7 + .5, 0, 1) * np.clip((u / t + 3) * K, 0, 1) * np.clip((8 * t - u) * K * .7 + .5, 0, 1)
    k = v / np.maximum(wide, .01); q = .58 + .34 * np.sin(k * 9 + 1.2) * np.clip(1.3 - np.abs(u / t - 2.2) * .13, .4, 1) - .25 * np.abs(k) ** 3; tint = rgb(s.color); q = q[..., None]; dark = tint ** 1.5 * .28 + .03; b = np.where(q < .55, dark + (tint - dark) * q / .55, tint + (1 - tint) * np.clip((q - .55) / .45, 0, 1) * .8)
    r = np.clip((.9 * t - np.abs(u - 2.2 * t)) * K + .5, 0, 1) * np.clip((2.5 * t - np.abs(v)) * K + .5, 0, 1); return np.clip(b, 0, 1).astype(F), m.astype(F), r.astype(F)


def tape(s, z, M):
    """A flat ribbon that turns over in its curls: light on one side, darker on the other."""
    p = np.array(s.p, F) * z + np.array(M, F); w = s.w * z; m = ink(lines=[([tuple(v) for v in p], w)]); t = np.gradient(p, axis=0); t = t / np.maximum(np.hypot(*t.T), 1e-5)[:, None]; near = np.full((N, N), 1e9, F); q = np.zeros((N, N), F); o = np.zeros((N, N), F)
    for (x, y), (a, b) in zip(p, t):
        h = np.s_[max(0, int((y - w - 2) * K)):int((y + w + 2) * K), max(0, int((x - w - 2) * K)):int((x + w + 2) * K)]; X, Y = XS[h] - x, YS[h] - y; e = X * X + Y * Y; k = e < near[h]; near[h] = np.where(k, e, near[h]); q[h] = np.where(k, .5 + .5 * a, q[h]); o[h] = np.where(k, -X * b + Y * a, o[h])
    c = rgb(s.color); v = soft(.70 + .42 * q - .30 * np.clip(o / w * 2, -1, 1), .55)[..., None]; v = v / np.maximum(soft((near < 1e8).astype(F), .55), .3)[..., None]; return np.clip(c * np.minimum(v, 1) + (1 - c) * np.clip(v - .92, 0, 1) * 1.6, 0, 1), m


@lru_cache(4)
def made(job):
    rows = THINGS[job](); g = np.random.default_rng(sum(map(ord, job))); p = np.concatenate([r.reach() for r in rows]); lo, hi = p.min(0), p.max(0); z = 100 / max(hi - lo); M = 54 - (lo + hi) / 2 * z; a, whole = np.zeros((N, N, 3), F), np.zeros((N, N), F)
    def over(c, m, lift=1.3):
        nonlocal a, whole
        if whole.max() > 0: i = round(lift * K); v = np.zeros((N, N), F); v[i:, i * 3 // 4:] = m[:-i, :-(i * 3 // 4)]; a = a * (1 - .5 * soft(v, .8) * (1 - m))[..., None]
        a = a * (1 - m[..., None]) + c * m[..., None]; whole = whole + m * (1 - whole)
    for r in rows:
        if isinstance(r, Ribbon): over(*tape(r, z, M), .7); continue
        if isinstance(r, Film): m = ink([[(v[0] * z + M[0], v[1] * z + M[1]) for v in q] for q in r.shapes]); b = np.exp(-((((XS - M[0]) + (YS - M[1])) / z - 62) / 5) ** 2) + .7 * np.exp(-((((XS - M[0]) + (YS - M[1])) / z - 77) / 2) ** 2); over(rgb(r.color) + (1 - rgb(r.color)) * b[..., None], (m * (.42 + .4 * np.clip(b, 0, 1))).astype(F), 0); continue
        if r.neck: c, m, k = tail(r, g, z, M); over(c, m, .6); over(np.ones((N, N, 3), F) * rgb(WHITE) * (.72 + .28 * np.cos(YS * 9))[..., None], k, .3)
        over(*foil(r, g, z, M))
    q = np.where(whole > .02, 1 / np.maximum(whole, .02), 0)[..., None]; a = np.where(whole[..., None] > .02, np.clip(a * q, 0, 1), 0); im = Image.fromarray((np.dstack([a * whole[..., None], whole]) * 255 + .5).astype(np.uint8), "RGBa")
    return im.resize((432, 432), Image.LANCZOS).convert("RGBA")


def draw(job, px, dark=False): im = made(job); return im.copy() if px == 432 else im.convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")


# ---- the things ----
def messages():
    """Two birds that chatter, tied to one knot."""
    bird = smooth((-25, 0, 1), (-19, -9), (-14, -21), (0, -27), (14, -21), (20, -8), (25, -6), (34, -20, 1), (39, -5), (35, 12), (22, 25), (3, 28), (-13, 21), (-19, 9))
    def one(c, wing, x, y, flip, t): f = lambda q: moved(q, x, y, 1, t, flip); return Balloon(c, f(bird), prints=[(ORANGE, f([(-30, 0), (-17, -9), (-17, 8)])), (wing, f(smooth((3, 1), (17, -1), (31, 3, 1), (20, 18), (6, 15)))), (WHITE, f(disc(-4, -11, 6.4))), (INK, f(disc(-5.6, -11, 4)))], neck=(x + (-3 if flip else 3), y + 26, 172 if flip else 188, .9))
    return [Ribbon(ROSE, (28, 60), (31, 74), (43, 86), (56, 92)), Ribbon(ROSE, (81, 82), (78, 88), (68, 92), (56, 92)), Ribbon(ROSE, *curl(55, 92, 21, 4.5, 1.4, -.35)), Ribbon(ROSE, *curl(57, 92, 17, -4.5, 1.2, .45)), one(TEAL, SKY, 80, 48, False, 4), one(GOLD, ORANGE, 27, 28, True, -6), Balloon(ROSE, disc(56, 92, 4.6, 3.8), folds=0)]


def photos():
    """The frame one holds up at a party; its middle is open."""
    o = [(54 + (abs(math.cos(u)) ** .62 * 50) * (1 if math.cos(u) > 0 else -1) * (1 + .035 * math.cos(12 * u)), 48 + (abs(math.sin(u)) ** .62 * 44) * (1 if math.sin(u) > 0 else -1) * (1 + .035 * math.cos(12 * u))) for u in np.linspace(0, math.tau, 240, endpoint=False)]; i = smooth((27, 25), (54, 21), (81, 25), (85, 48), (81, 71), (54, 75), (27, 71), (23, 48))
    return [Ribbon(ROSE, *curl(54, 99, 19)), Balloon(GOLD, o, cut=[i], folds=.7, neck=(54, 93, 180, .9)), Balloon(ROSE, smooth(*[(*v, 1) for v in star(91, 78, 23, 11.5, turn=12)], n=2)), Balloon(VIOLET, smooth(*[(*v, 1) for v in star(15, 14, 16, 8, turn=-14)], n=2))]


def calendar():
    three = smooth((5, 24), (12, 11), (28, 7), (43, 14), (45, 28), (30, 43, 1), (46, 55), (47, 73), (34, 87), (17, 88), (4, 77), closed=False)
    return [Ribbon(SILVER, *curl(28, 101, 18)), Ribbon(SILVER, *curl(88, 101, 18, -5)), Balloon(ROSE, lines=[(three, 21)], folds=.75, neck=(28, 98, 180, .8)), Balloon(GOLD, lines=[([(74, 23), (88, 9), (88, 89)], 21)], folds=.4, neck=(88, 98, 180, .8))]


def files():
    """A chest with its lid open."""
    lid = smooth((12, 44, 1), (8, 24), (18, 6), (54, 1), (90, 6), (100, 24), (96, 44, 1), n=10); low = [(9, 50), (99, 50), (94, 98), (14, 98)]; coins = [(GOLD, disc(x, y, 10, 8)) for x, y in ((24, 46), (42, 42), (62, 41), (82, 45), (33, 50), (53, 49), (73, 49))]
    return [Ribbon(ROSE, *curl(54, 102, 19)), Balloon("#D0703A", lid, neck=(54, 98, 180, .9), prints=[("#A03A30", smooth((21, 42), (20, 24), (30, 14), (54, 11), (78, 14), (88, 24), (87, 42))), (GOLD, smooth((12, 44), (8, 24), (18, 6), (54, 1), (90, 6), (100, 24), (96, 44), closed=False), 7)]), Balloon(GOLD, *[disc(x, y, 12, 10) for x, y in ((22, 47), (38, 41), (55, 38), (72, 41), (87, 47))], [(12, 46), (96, 46), (96, 58), (12, 58)], welds=[(disc(38, 43, 7), 1.0), (disc(71, 43, 7), 1.0), (disc(55, 40, 7), 1.0)], folds=.6), Balloon("#D97A3C", low, prints=[(GOLD, [(9, 50), (99, 50)], 9), (GOLD, [(26, 50), (29, 98)], 8), (GOLD, [(82, 50), (79, 98)], 8), (GOLD, smooth((44, 50, 1), (64, 50, 1), (64, 68), (54, 75), (44, 68))), (INK, disc(54, 60, 3.6)), (INK, [(54, 60), (54, 68)], 3)])]


def settings():
    """A wrench."""
    f = lambda q: moved(q, 0, 0, 1, 45); jaw = smooth((-11, -30), (-24, -40), (-27, -57), (-16, -73, 1), (-10, -71, 1), (-9, -53, 1), (0, -48, 1), (9, -53, 1), (10, -71, 1), (16, -73, 1), (27, -57), (24, -40), (11, -30), (10, 0), (11, 30), (21, 42), (20, 60), (0, 70), (-20, 60), (-21, 42), (-11, 30), (-10, 0))
    return [Ribbon(ROSE, *curl(-50, 51, 20, 4, 1.4, -.3)), Balloon(SILVER, f(jaw), cut=[f(disc(0, 50, 8.5))], prints=[(RED, f([(-13, -20), (13, -20), (13, 22), (-13, 22)])), (WHITE, f([(-14, -20), (14, -20)]), 3), (WHITE, f([(-14, 22), (14, 22)]), 3)], neck=(-48, 48, 225, .8))]


def translate():
    """Two letters, each a balloon."""
    a = [([(8, 58), (29, 8), (50, 58)], 14), ([(16, 44), (42, 44)], 11)]; f = lambda *q: [(x + 44, y + 32) for x, y in q]
    w = [(f((32, 2), (32, 17)), 11), (f((3, 19), (61, 19)), 10.5), (f(*smooth((47, 21), (41, 40), (26, 58), (4, 70), closed=False)), 10.5), (f(*smooth((17, 21), (23, 40), (38, 58), (60, 70), closed=False)), 10.5)]
    return [Ribbon(SILVER, *curl(9, 67, 22)), Balloon(BLUE, lines=a, neck=(9, 64, 180, .75), folds=.7), Ribbon(SILVER, *curl(104, 110, 12, -4, 1.2)), Balloon(ROSE, lines=w, neck=(103, 106, 175, .7), folds=.45)]


def pets():
    """The dog that walks on its ribbon."""
    dog = smooth((3, 41), (6, 32), (17, 29), (24, 18), (37, 15), (47, 23), (51, 38), (62, 44), (80, 43), (90, 38), (94, 22), (102, 17), (106, 25), (103, 42), (102, 56), (104, 76), (103, 91), (91, 93), (86, 78), (80, 70), (62, 70), (57, 78), (56, 91), (43, 93), (36, 86), (35, 68), (32, 57), (16, 55), (6, 50))
    return [Ribbon(RED, (46, 48), (58, 28), (72, 14), (84, 4), (96, -2)), Balloon("#D98B4A", dog, folds=.6, prints=[(WHITE, smooth((0, 44), (14, 41), (26, 48), (32, 60), (14, 60), (2, 52))), (INK, disc(6, 37, 5.6, 4.6)), (INK, disc(24, 33, 3.0)), ("#7B3F2A", smooth((36, 14, 1), (48, 20), (53, 36), (48, 48), (40, 42), (37, 28))), ("#7B3F2A", smooth((68, 40), (84, 40), (88, 52), (76, 59), (66, 52))), (WHITE, [(34, 87), (60, 87), (60, 96), (34, 96)]), (WHITE, [(86, 87), (108, 87), (108, 96), (86, 96)]), (RED, smooth((30, 58), (42, 57), (52, 49), closed=False), 5), (GOLD, disc(41, 62, 4))])]


def calm():
    """A swan."""
    swan = smooth((6, 28), (16, 19), (22, 8), (36, 2), (49, 9), (53, 23), (46, 37), (38, 49), (40, 58), (52, 53), (70, 46), (88, 42), (106, 30, 1), (106, 52), (99, 72), (82, 88), (56, 94), (30, 90), (15, 77), (15, 60), (25, 44), (33, 30), (31, 22), (24, 27), (15, 31))
    return [Ribbon(SKY, *curl(54, 96, 19, -5)), Balloon("#AFC8F0", swan, neck=(54, 92, 180, .9), prints=[(ORANGE, smooth((3, 26), (18, 17), (22, 25), (12, 33))), (INK, smooth((18, 17), (23, 12), (25, 18), (21, 23))), (INK, disc(33, 12, 2.8)), *[(SKY, smooth(*q, closed=False), 3) for q in (((44, 66), (62, 72), (84, 62), (98, 48)), ((48, 76), (64, 80), (82, 74), (95, 62)))]])]


def tasks():
    """A cup for the winner."""
    cup = smooth((24, 4, 1), (84, 4, 1), (82, 30), (73, 50), (61, 60), (61, 72), (76, 80), (80, 92, 1), (28, 92, 1), (32, 80), (47, 72), (47, 60), (35, 50), (26, 30))
    ears = [(smooth((28, 15), (12, 11), (6, 24), (15, 40), (36, 46), closed=False), 11), (smooth((80, 15), (96, 11), (102, 24), (93, 40), (72, 46), closed=False), 11)]
    return [Ribbon(ROSE, *curl(54, 95, 19)), Balloon(GOLD, cup, lines=ears, neck=(54, 91, 180, .9), prints=[(RED, star(54, 29, 17, 7.8)), (RED, [(31, 83), (77, 83)], 5)])]


def security():
    """A castle tower."""
    t = [(8, 2), (30, 2), (30, 14), (43, 14), (43, 2), (65, 2), (65, 14), (78, 14), (78, 2), (100, 2), (100, 34), (88, 42), (92, 98), (16, 98), (20, 42), (8, 34)]
    return [Ribbon(GOLD, *curl(54, 101, 19, -5)), Balloon(SKY, t, neck=(54, 97, 180, .9), prints=[("#BFE2FF", [(10, 34), (98, 34)], 4), (INK, smooth((39, 100, 1), (39, 78), (54, 62), (69, 78), (69, 100, 1))), (GOLD, smooth((39, 100), (39, 78), (54, 62), (69, 78), (69, 100), closed=False), 4), (GOLD, [(54, 45), (54, 53)], 5.5), *[("#BFE2FF", [(x, y), (x + 9, y)], 3) for x, y in ((26, 48), (71, 53), (24, 69), (76, 74), (23, 89), (78, 92))]])]


def food():
    """A slice of pizza in one chamber, its crust behind a weld."""
    s = smooth((3, 22), (8, 9), (30, 3), (54, 1), (78, 3), (100, 9), (105, 22), (97, 32), (88, 50), (76, 72), (64, 92), (54, 99), (44, 92), (32, 72), (20, 50), (11, 32)); crust = smooth((6, 28), (30, 23), (54, 21), (78, 23), (102, 28), closed=False)
    return [Ribbon(GREEN, *curl(54, 101, 19, -5)), Balloon(GOLD, s, welds=[(crust, 1.3)], neck=(54, 97, 180, .9), prints=[("#C4722F", [(0, 0), (108, 0), *[(x, y) for x, y in crust[::-1]]]), *[(RED, disc(*q)) for q in ((29, 37, 8.5), (55, 47, 10.5), (82, 36, 8), (45, 73, 7.5), (64, 71, 6.5))], *[(GREEN, disc(x, y, 5, 2.6, a)) for x, y, a in ((43, 31, 20), (68, 32, -30), (37, 54, 60), (73, 54, -50), (54, 86, 80))]])]


def downloads():
    """A stork that brings something."""
    st = smooth((3, 40, 1), (27, 24), (33, 11), (46, 5), (57, 12), (58, 26), (53, 38), (56, 46), (72, 44), (90, 50), (107, 66, 1), (92, 72), (77, 75), (74, 85), (74, 94), (81, 106, 1), (66, 103), (48, 107, 1), (54, 98), (64, 93), (64, 85), (60, 75), (46, 68), (39, 54), (42, 38), (42, 30), (32, 33))
    b = smooth((20, 46), (25, 56), (38, 70), (39, 86), (28, 97), (12, 97), (1, 87), (2, 71), (14, 56))
    return [Balloon(PEARL, st, prints=[(RED, smooth((0, 42, 1), (28, 22), (35, 31))), (INK, disc(45, 16, 3)), (INK, smooth((82, 46), (100, 54), (110, 66, 1), (94, 74), (80, 72), (90, 62))), (RED, [(46, 80), (86, 80), (86, 110), (46, 110)]), *[(SKY, smooth(*q, closed=False), 2.8) for q in (((58, 56), (70, 64), (84, 62)),)]]), Balloon(SKY, b, prints=[(WHITE, star(20, 78, 10, 4.8)), (WHITE, [(10, 57), (31, 57)], 3.4)]), Balloon(SKY, smooth((20, 50), (10, 53), (3, 45), (9, 38), (19, 43), (29, 37), (36, 43), (31, 52)), folds=.5)]


def tied(color, *shapes, at=(54, 98), way=180, size=.9, tape=ROSE, wind=5, long=19, **more):
    """A balloon with its neck at a point of the outline and a curled ribbon on it."""
    x, y = at; u, v = math.sin(math.radians(way)), -math.cos(math.radians(way)); return [Ribbon(tape, *curl(x + u * 4, y + v * 4, long, wind, 1.5, u * .5)), Balloon(color, *shapes, neck=(x, y, way, size), **more)]


BEIGE, BROWN, CREAM = "#F2D2A4", "#B4622F", "#FBE3A6"
def smile(x, y, w, h): return [(x + w * k / 8, y + h * (1 - (k / 8) ** 2)) for k in range(-8, 9)]
def rounded(l, t, r, b, c): return [(x + c * math.cos(math.radians(v)), y + c * math.sin(math.radians(v))) for x, y, s in ((r - c, b - c, 0), (l + c, b - c, 90), (l + c, t + c, 180), (r - c, t + c, 270)) for v in range(s, s + 91, 9)]


def phone():
    q = path("M20 4C30 -2 40 2 45 12L51 25C54 33 52 39 45 43L41 46C46 55 53 62 62 67L65 63C69 56 75 54 83 57L96 63C106 68 110 78 104 88C95 102 82 108 66 102C36 91 14 66 6 40C1 22 8 11 20 4Z")
    return tied(TEAL, *q, at=(52, 95), way=205, tape=ORANGE, prints=[(WHITE, disc(x, y, 2.7)) for x, y in ((24, 18), (33, 14), (28, 27), (37, 23), (81, 72), (91, 76), (77, 81), (87, 85))])


def mail():
    """A love letter, its flap pressed in as a weld."""
    return tied(SKY, rounded(2, 14, 106, 90, 9), at=(54, 89), tape=RED, welds=[([(6, 20), (50, 54)], 1.4), ([(102, 20), (58, 54)], 1.4)], prints=[(RED, moved(smooth((0, -9, 1), (9, -17), (19, -9), (14, 6), (0, 20, 1), (-14, 6), (-19, -9), (-9, -17)), 54, 56))])


def camera():
    b = smooth((5, 32), (12, 23), (28, 21), (37, 9), (54, 7), (71, 9), (80, 21), (96, 23), (103, 32), (105, 58), (102, 84), (92, 91), (54, 93), (16, 91), (6, 84), (3, 58))
    return tied(RED, b, at=(54, 92), tape=SKY, welds=[(disc(54, 56, 26), 1.3)], prints=[(PEARL, disc(54, 56, 25)), (INK, disc(54, 56, 17)), (SKY, disc(54, 56, 10)), (WHITE, disc(49, 50, 4)), (GOLD, disc(90, 36, 5.5))])


def maps():
    """A hot-air balloon: for once a balloon of a balloon."""
    ys = np.linspace(2, 84, 40); w = lambda y: 44 * math.sqrt(max(0, 1 - ((y - 42) / 40) ** 2)) if y < 48 else np.interp(y, (48, 60, 74, 84), (43.5, 36, 20, 12)); gore = lambda a, b: [(54 + a * w(y), y) for y in ys] + [(54 + b * w(y), y) for y in ys[::-1]]
    e = gore(-1, 1); bask = smooth((41, 95, 1), (67, 95, 1), (64, 111), (54, 113), (44, 111))
    return [Ribbon(BROWN, (43, 80), (42, 90), (43, 98), width=2.4), Ribbon(BROWN, (65, 80), (66, 90), (65, 98), width=2.4), Balloon(RED, e, prints=[(GOLD, gore(-.80, -.45)), (SKY, gore(-.12, .22)), (GOLD, gore(.54, .84))]), Balloon("#D08A4E", bask, prints=[(BROWN, [(40, 97), (68, 97)], 3)], folds=.5)]


def clock():
    return tied(VIOLET, disc(54, 48, 48), at=(54, 96), tape=GOLD, prints=[(WHITE, disc(54, 48, 36)), *[(VIOLET, disc(54 + 29 * math.sin(a), 48 - 29 * math.cos(a), 2.6 if i % 3 else 4.2)) for i, a in enumerate(np.linspace(0, math.tau, 12, endpoint=False))], (INK, [(54, 48), (54, 27)], 5.5), (INK, [(54, 48), (69, 57)], 5.5), (RED, disc(54, 48, 4.5))])


def music():
    n = smooth((44, 6), (54, 1), (63, 8), (72, 24), (90, 38), (95, 58), (90, 76, 1), (80, 60), (64, 53), (64, 80), (56, 96), (36, 103), (16, 98), (7, 82), (14, 66), (32, 59), (43, 61))
    return tied(BLUE, n, at=(32, 102), way=185, tape=GOLD, long=16, folds=.8, prints=[(SKY, smooth((14, 80), (22, 68), (34, 67), (24, 75)))])


def video():
    """A tub of popcorn."""
    top = [disc(x, y, a) for x, y, a in ((22, 30, 15), (38, 18, 15), (57, 13, 14), (76, 19, 15), (88, 32, 14), (54, 30, 20), (72, 34, 10), (36, 34, 10))]; tub = [(12, 38), (98, 38), (86, 98), (24, 98)]; q = lambda a, b: [(12 + 86 * a, 38), (12 + 86 * b, 38), (24 + 62 * b, 100), (24 + 62 * a, 100)]
    return tied(CREAM, *top, tub, at=(55, 97), tape=RED, welds=[([(11, 40), (99, 40)], 1.3), (smooth((24, 33), (31, 25), (41, 29), closed=False), 1.0), (smooth((47, 24), (56, 16), (66, 22), closed=False), 1.0), (smooth((70, 34), (80, 29), (88, 34), closed=False), 1.0)], prints=[(WHITE, tub), *[(RED, q(i / 5, (i + 1) / 5)) for i in (0, 2, 4)]])


def browser():
    a = smooth((14, 24), (28, 10), (46, 8), (50, 18), (40, 28), (42, 38), (30, 46), (26, 58), (16, 50), (10, 38)); b = smooth((60, 34), (72, 26), (90, 32), (99, 46), (92, 64), (80, 80), (72, 82), (70, 66), (60, 58), (56, 46)); c = smooth((28, 76), (40, 72), (48, 80), (42, 90), (32, 86))
    return tied(SKY, disc(54, 48, 48), at=(54, 96), tape=GREEN, prints=[(GREEN, a), (GREEN, b), (GREEN, c), (WHITE, smooth((54, 0), (74, 2), (82, 10), (68, 12), (56, 8)))])


def weather():
    c = smooth((14, 62), (3, 48), (8, 32), (22, 26), (30, 10), (50, 2), (70, 10), (78, 24), (95, 27), (105, 42), (100, 58), (84, 65), (50, 66)); z = [(56, 44), (82, 44), (70, 64), (88, 64), (44, 108), (54, 78), (38, 78)]
    return [Balloon("#A9BEDD", c), Balloon(GOLD, z, folds=.7)]


def store():
    """A wrapped sweet."""
    f = lambda q: moved(q, 0, 0, 1, -24); wing = smooth((22, -9, 1), (36, -15), (54, -25, 1), (50, -9), (57, 0), (50, 9), (54, 25, 1), (36, 15), (22, 9, 1)); swirl = [smooth((0, 0), (12 * math.cos(a), 12 * math.sin(a)), (30 * math.cos(a + .7), 30 * math.sin(a + .7)), (30 * math.cos(a + 1.15), 30 * math.sin(a + 1.15)), (14 * math.cos(a + .75), 14 * math.sin(a + .75))) for a in np.linspace(0, math.tau, 6, endpoint=False)]
    return tied(ROSE, f(disc(0, 0, 28)), f(wing), f(moved(wing, flip=True)), at=(0, 28), tape=TEAL, long=22, welds=[(f([(27, -9), (25, 0), (27, 9)]), 1.4), (f([(-27, -9), (-25, 0), (-27, 9)]), 1.4)], prints=[(WHITE, f(s)) for s in swirl] + [(TEAL, f([(37, -22), (37, 22)]), 4), (TEAL, f([(-37, -22), (-37, 22)]), 4)])


def notes():
    """A fat pencil."""
    f = lambda q: moved(q, 0, 0, 1, 42); s = smooth((-15, -44), (-13, -56), (0, -60), (13, -56), (15, -44), (15, 0), (15, 26), (8, 44), (0, 60, 1), (-8, 44), (-15, 26), (-15, 0))
    return tied(GREEN, f(s), at=f([(15, 4)])[0], way=140, tape=GOLD, prints=[(ROSE, f([(-20, -64), (20, -64), (20, -44), (-20, -44)])), (SILVER, f([(-20, -45), (20, -45), (20, -34), (-20, -34)])), (BEIGE, f([(-20, 28), (-10, 24), (0, 29), (10, 24), (20, 28), (20, 64), (-20, 64)])), (INK, f([(-20, 47), (20, 47), (20, 64), (-20, 64)])), ("#8FD487", f([(-4, -32), (-4, 24)]), 4)])


def calculator():
    """A large die."""
    c = [(54, 2), (98, 25), (98, 75), (54, 98), (10, 75), (10, 25)]; left = lambda u, v: (10 + 44 * u, 25 + 23 * u + 50 * v); right = lambda u, v: (54 + 44 * u, 48 - 23 * u + 50 * v)
    dot = lambda p, k: disc(*p, 6.2, 5, k); return tied(BLUE, c, at=(54, 97), tape=RED, welds=[([(10, 25), (54, 48), (98, 25)], 1.4), ([(54, 48), (54, 98)], 1.4)], prints=[("#7FA0F2", [(54, 0), (100, 24), (54, 48), (8, 24)]), (WHITE, disc(54, 25, 9, 5.4)), *[(WHITE, dot(left(u, v), 55)) for u, v in ((.27, .25), (.73, .75))], *[(WHITE, dot(right(u, v), -55)) for u, v in ((.24, .24), (.5, .5), (.76, .76))]])


def games():
    b = smooth((22, 22), (40, 22), (54, 26), (68, 22), (86, 22), (99, 34), (106, 58), (104, 78), (92, 85), (80, 74), (68, 64), (54, 62), (40, 64), (28, 74), (16, 85), (4, 78), (2, 58), (9, 34))
    return tied(VIOLET, b, at=(54, 63), tape=GOLD, long=22, prints=[(INK, disc(29, 43, 12)), (SKY, disc(29, 43, 7)), (GOLD, disc(73, 50, 6.6)), (GREEN, disc(86, 40, 6.6)), (WHITE, [(48, 38), (60, 38)], 4)])


HEART = smooth((54, 24, 1), (66, 7), (86, 5), (103, 18), (105, 40), (92, 62), (72, 80), (54, 96, 1), (36, 80), (16, 62), (3, 40), (5, 18), (22, 5), (42, 7))
def health():
    """Get well soon."""
    f = lambda q: moved(q, 54, 46, 1, -28); return tied(RED, HEART, at=(54, 95), tape=SILVER, prints=[(BEIGE, f(rounded(-33, -11, 33, 11, 10))), (WHITE, f(rounded(-11, -11, 11, 11, 2))), *[(BROWN, f(disc(x, y, 1.8))) for x in (-27, -19, 19, 27) for y in (-4, 4)]])


def contacts():
    """A round head with curly hair and a friendly face."""
    hair = [disc(54 + 34 * math.cos(math.radians(a)), 46 + 33 * math.sin(math.radians(a)), 13.5) for a in range(150, 391, 30)]
    face = smooth((25, 50), (28, 38), (40, 34), (52, 27), (66, 35), (80, 38), (83, 50), (79, 70), (67, 83), (54, 87), (41, 83), (29, 70))
    return tied("#B4552E", disc(54, 50, 36, 37), *hair, at=(54, 86), tape=TEAL, long=18, folds=.7, prints=[("#FFD3AE", face), *[(INK, disc(x, 55, 3.6, 4.6)) for x in (42, 66)], *[(WHITE, disc(x, 53.4, 1.2)) for x in (43, 67)], *[("#F58F86", disc(x, 66, 5.4, 4)) for x in (35, 73)], (INK, smile(54, 67, 10, 6.5), 3), *[("#8E3E1E", smile(x, 46, 5, -2.6), 2.4) for x in (42, 66)]])


def wallet():
    """A bag of money, tied where the neck is."""
    b = smooth((42, 27, 1), (30, 12), (33, 3), (44, 7), (54, 2), (64, 7), (75, 3), (78, 12), (66, 27, 1), (84, 42), (98, 66), (98, 88), (82, 99), (54, 102), (26, 99), (10, 88), (10, 66), (24, 42)); coin = disc(54, 68, 18)
    return tied(GREEN, b, at=(54, 101), tape=GOLD, long=14, prints=[(GOLD, [(36, 27), (72, 27)], 7), (GOLD, coin), ("#C98A1C", disc(54, 68, 12.5)), (GOLD, disc(54, 68, 9.6))])


def bank():
    """A bar of gold."""
    top = [(16, 32), (70, 8), (98, 21), (46, 47)]; o = [(16, 32), (70, 8), (98, 21), (107, 52), (50, 84), (2, 60)]
    return tied(GOLD, o, at=(50, 83), tape=VIOLET, long=17, welds=[([(16, 32), (46, 47), (98, 21)], 1.4), ([(46, 47), (50, 84)], 1.4)], prints=[("#FFDC82", top), ("#D9951F", [(32, 32), (69, 15.5), (83, 21.5), (47, 39)])])


def shopping():
    """A plump handbag with a ring for a handle."""
    b = smooth((22, 46), (54, 42), (86, 46), (96, 60), (103, 84), (94, 98), (54, 102), (14, 98), (5, 84), (12, 60))
    return tied(TEAL, b, lines=[(disc(54, 27, 21) + [(75, 27)], 11)], at=(54, 101), long=13, tape=ROSE, welds=[(smooth((13, 58), (30, 74), (54, 79), (78, 74), (95, 58), closed=False), 1.4)], prints=[(GOLD, disc(54, 79, 8)), (WHITE, disc(54, 79, 3.4))])


def flights():
    """A fat airliner in one piece."""
    b = smooth((2, 16, 1), (16, 15), (30, 38), (56, 37), (84, 37), (101, 45), (107, 55), (100, 65), (82, 69), (72, 70), (62, 84), (48, 98, 1), (38, 97, 1), (44, 72), (26, 67), (12, 52), (6, 34))
    return tied("#B9CBE6", b, at=(84, 68), tape=SKY, prints=[(RED, [(0, 10), (18, 10), (28, 36), (8, 46)]), (BLUE, smooth((90, 41), (103, 45), (106, 52), (90, 53))), *[(BLUE, disc(x, 49, 3.6)) for x in (42, 54, 66, 78)], (RED, [(40, 70), (74, 70), (60, 104), (28, 104)]), (RED, smooth((14, 57), (50, 61), (106, 58), closed=False), 3)])


def travel():
    """A palm on its island."""
    l = [smooth(*q) for q in (((56, 34), (42, 16), (20, 12), (3, 26), (4, 38), (24, 30), (40, 38)), ((52, 34), (66, 14), (90, 12), (106, 28), (103, 40), (84, 30), (68, 38)), ((58, 32), (40, 36), (24, 48), (22, 66), (32, 66), (42, 52), (58, 44)), ((50, 32), (70, 36), (86, 48), (88, 66), (78, 66), (68, 52), (50, 44)))]; tr = smooth((48, 38), (60, 38), (59, 62), (64, 86), (48, 86), (47, 62)); isl = smooth((8, 97), (22, 84), (54, 78), (86, 84), (100, 97), (86, 102), (54, 103), (22, 102))
    return tied(GREEN, *l, tr, isl, at=(54, 102), tape=SKY, long=14, folds=.7, prints=[(BROWN, [(44, 45), (64, 45), (70, 90), (40, 90)]), (GOLD, [(0, 79), (108, 79), (108, 110), (0, 110)]), *[(ORANGE, disc(x, y, 4.6)) for x, y in ((49, 45), (59, 46))]])


def car():
    b = smooth((4, 66), (6, 50), (20, 43), (29, 25), (42, 17), (66, 17), (78, 27), (87, 43), (102, 49), (105, 66), (100, 76), (54, 78), (8, 76))
    return tied(ORANGE, b, disc(27, 76, 14), disc(82, 76, 14), at=(54, 77), tape=SKY, long=24, prints=[(SKY, smooth((30, 43, 1), (37, 28), (50, 25, 1), (50, 43, 1))), (SKY, smooth((56, 43, 1), (56, 25, 1), (68, 27), (77, 43, 1))), (INK, disc(27, 76, 15)), (INK, disc(82, 76, 15)), (SILVER, disc(27, 76, 7)), (SILVER, disc(82, 76, 7)), (CREAM, disc(99, 56, 5)), (WHITE, [(48, 58), (62, 58)], 3)])


def train():
    """A steam locomotive with a fat chimney."""
    b = [(4, 40), (12, 36), (14, 26), (9, 10), (38, 10), (33, 26), (34, 36), (60, 36), (60, 8), (102, 8), (102, 22), (98, 24), (98, 82), (14, 82), (4, 68)]
    return tied(BLUE, b, disc(24, 84, 13), disc(50, 84, 13), disc(80, 80, 18), at=(64, 90), tape=GOLD, long=17, folds=.8, prints=[(RED, [(0, 67), (108, 67), (108, 100), (0, 100)]), (GOLD, [(0, 13), (46, 13)], 7), (RED, [(56, 5), (108, 5), (108, 17), (56, 17)]), (CREAM, rounded(68, 25, 90, 47, 4)), (GOLD, [(46, 34), (46, 68)], 4.5), *[(q, disc(x, y, r * k)) for x, y, r in ((24, 84, 14), (50, 84, 14), (80, 80, 19)) for q, k in ((INK, 1), (RED, .66), (GOLD, .26))]])


def fitness():
    """A dumbbell with a ball at each end."""
    f = lambda q: moved(q, 0, 0, 1, -30); return tied(TEAL, f(disc(-37, 0, 25)), f(disc(37, 0, 25)), lines=[(f([(-30, 0), (30, 0)]), 17)], at=f([(-37, 25)])[0], way=185, tape=GOLD, long=16, welds=[(f([(-14.5, -10), (-14.5, 10)]), 1.3), (f([(14.5, -10), (14.5, 10)]), 1.3)], prints=[(WHITE, f([(-13, -10), (13, -10), (13, 10), (-13, 10)])), *[(ORANGE, f([(x, -30), (x, 30)]), 6) for x in (-37, 37)]])


def news():
    b = smooth((4, 40, 1), (24, 38, 1), (52, 30), (76, 14), (88, 4, 1), (98, 16), (103, 48), (98, 80), (88, 92, 1), (76, 82), (52, 68), (43, 67, 1), (50, 92), (44, 99), (32, 97), (24, 66, 1), (4, 62, 1), (1, 51))
    return tied(RED, b, at=(39, 97), way=185, tape=SKY, long=14, welds=[([(24, 38), (24, 66)], 1.4)], prints=[(WHITE, [(0, 30), (23, 30), (23, 70), (0, 70)]), (GOLD, smooth((87, 0), (100, 14), (106, 48), (100, 82), (87, 96), (83, 72), (81, 48), (83, 24))), (WHITE, [(52, 24), (52, 74)], 5)])


def books():
    """An open book: two bulging halves and the weld between them."""
    o = smooth((3, 20), (16, 11), (38, 13), (54, 25, 1), (70, 13), (92, 11), (105, 20), (106, 54), (103, 86), (84, 87), (66, 89), (54, 97, 1), (42, 89), (24, 87), (5, 86), (2, 54)); pg = smooth((12, 23), (30, 19), (46, 26), (51, 34, 1), (51, 84, 1), (36, 78), (12, 77)); ln = lambda y, a, b: smooth((a, y), ((a + b) / 2, y - .5), (b, y + 3), closed=False)
    return tied(BLUE, o, at=(54, 96), tape=RED, welds=[([(54, 22), (54, 100)], 1.5)], prints=[(CREAM, pg), (CREAM, moved(pg, 108, 0, 1, 0, True)), *[("#C9A96A", q, 3) for y in (36, 48, 60) for q in (ln(y, 18, 43), moved(ln(y, 18, 43 - (y > 50) * 9), 108, 0, 1, 0, True))]])


def recorder():
    """A microphone for singing."""
    f = lambda q: moved(q, 0, 0, 1, 38); s = smooth((-15, -20), (15, -20), (12, 20), (9, 50), (0, 55), (-9, 50), (-12, 20)); net = [([(-40, y + 14), (40, y - 14)], 1.8) for y in (-62, -50, -38, -26, -14)] + [([(-40, y - 14), (40, y + 14)], 1.8) for y in (-62, -50, -38, -26, -14)]
    return tied("#A8C8F5", f(s), f(disc(0, -34, 27)), at=f([(0, 54)])[0], way=218, tape=ROSE, welds=[(f([(-18, -11), (18, -11)]), 1.4)], prints=[*[("#5F7FC0", f(q), w) for q, w in net], (VIOLET, f([(-22, -11), (22, -11), (22, 62), (-22, 62)])), (GOLD, f([(-22, -7), (22, -7)]), 7), (WHITE, f(disc(0, 12, 4)))])


def podcasts():
    band = [(17, 64)] + [(54 - 38 * math.cos(math.radians(a)), 46 - 38 * math.sin(math.radians(a))) for a in range(0, 181, 5)] + [(91, 64)]
    return tied(SKY, disc(18, 72, 16, 24, 6), disc(90, 72, 16, 24, -6), lines=[(band, 15)], at=(18, 95), tape=ORANGE, long=17, folds=.75, welds=[(disc(18, 72, 10, 17, 6), 1.3), (disc(90, 72, 10, 17, -6), 1.3)], prints=[(CREAM, disc(18, 72, 9.6, 16.6, 6)), (CREAM, disc(90, 72, 9.6, 16.6, -6))])


def radio():
    """A table radio: one large speaker, dial and buttons beside it."""
    b = rounded(3, 24, 105, 90, 11); sp = disc(36, 57, 24)
    return tied(VIOLET, b, lines=[([(84, 28), (97, 4)], 5.5)], cut=(), at=(54, 89), tape=GOLD, long=16, welds=[(sp, 1.4)], prints=[(INK, disc(36, 57, 23.6)), (SILVER, disc(36, 57, 17)), (INK, disc(36, 57, 6.5)), (CREAM, rounded(66, 33, 98, 52, 4)), *[(INK, [(x, 38), (x, 43)], 1.8) for x in (72, 78, 90)], (RED, [(84, 35.5), (84, 49.5)], 2.4), (GOLD, disc(74, 66, 7)), (INK, [(74, 66), (77.5, 61.5)], 2.2), *[(c, [(88, y), (96, y)], 5) for c, y in ((RED, 62), (TEAL, 71))], (CREAM, [(69, 81), (96, 81)], 3)])


def tv():
    """An old set with two antennas."""
    return tied(ORANGE, rounded(4, 28, 104, 92, 12), disc(27, 5, 7), disc(81, 5, 7), lines=[([(27, 5), (54, 34), (81, 5)], 8), ([(24, 88), (18, 101)], 10), ([(84, 88), (90, 101)], 10)], at=(54, 91), tape=SKY, long=17, welds=[(rounded(13, 38, 77, 82, 12), 1.3)], prints=[(TEAL, rounded(13, 38, 77, 82, 12)), ("#9BE3DB", smooth((22, 58), (28, 46), (42, 45), (32, 52))), (RED, disc(27, 5, 9)), (RED, disc(81, 5, 9)), (CREAM, disc(90, 48, 5.4)), (CREAM, disc(90, 63, 5.4)), (CREAM, [(86, 76), (94, 76)], 3)])


def school():
    """A satchel for the back."""
    b = smooth((14, 90), (11, 60), (16, 32), (32, 17), (54, 13), (76, 17), (92, 32), (97, 60), (94, 90), (84, 98), (54, 100), (24, 98))
    return tied(GREEN, b, disc(10, 78, 9, 17), disc(98, 78, 9, 17), lines=[(smooth((38, 20), (39, 6), (54, 0), (69, 6), (70, 20), closed=False), 7)], at=(54, 99), tape=RED, long=15, welds=[(smooth((25, 92, 1), (25, 62, 1), (54, 58), (83, 62, 1), (83, 92, 1), closed=False), 1.4)], prints=[(RED, smooth((26, 92, 1), (26, 63, 1), (54, 59), (82, 63, 1), (82, 92, 1), (54, 94))), (GOLD, smooth((26, 73), (54, 70), (82, 73), closed=False), 4), (GOLD, disc(54, 76, 5)), (GOLD, smooth((24, 42), (54, 36), (84, 42), closed=False), 4.5)])


def drawing():
    """A fat paint brush."""
    f = lambda q: moved(q, 0, 0, 1, 40); s = smooth((0, -64, 1), (12, -48), (18, -32), (13, -16), (12, -2), (13, 20), (9, 50), (0, 58), (-9, 50), (-13, 20), (-12, -2), (-13, -16), (-18, -32), (-9, -48))
    return tied(ORANGE, f(s), at=f([(0, 57)])[0], way=220, tape=VIOLET, welds=[(f([(-16, -16), (16, -16)]), 1.3), (f([(-16, 0), (16, 0)]), 1.3)], prints=[(VIOLET, f([(-24, -70), (24, -70), (24, -16), (-24, -16)])), ("#C9A2F0", f(smooth((-6, -26), (-4, -42), (2, -52), (0, -36))), ), (SILVER, f([(-24, -16), (24, -16), (24, 0), (-24, 0)])), (WHITE, f([(-24, 34), (24, 34)]), 4)])


def recipes():
    b = smooth((25, 72, 1), (22, 56), (6, 48), (3, 30), (14, 15), (30, 15), (40, 4), (54, 0), (68, 4), (78, 15), (94, 15), (105, 30), (102, 48), (86, 56), (83, 72, 1), (85, 94), (54, 98), (23, 94))
    return tied("#BCCDE8", b, at=(54, 97), tape=RED, welds=[([(24, 74), (84, 74)], 1.4), (smooth((40, 62), (37, 46), (30, 34), closed=False), 1.0), (smooth((68, 62), (71, 46), (78, 34), closed=False), 1.0)], prints=[(RED, [(18, 74), (90, 74), (90, 100), (18, 100)])])


def coffee():
    c = smooth((6, 28), (14, 20), (42, 17), (70, 20), (78, 28), (77, 56), (68, 80), (54, 92), (30, 92), (16, 80), (7, 56)); ear = smooth((74, 38), (92, 34), (101, 48), (92, 64), (70, 70), closed=False)
    return tied(RED, c, lines=[(ear, 11)], at=(42, 91), tape=CREAM, prints=[("#7A4526", disc(42, 27, 31, 6.5)), (WHITE, smooth((4, 52), (24, 57), (42, 58), (60, 57), (79, 52), closed=False), 9)], welds=[(disc(42, 27, 33, 8), 1.2)])


def tickets():
    f = lambda q: moved(q, 0, 0, 1, -18); a = [(-54, -28), (54, -28), (54, -9), (46, -4), (46, 4), (54, 9), (54, 28), (-54, 28), (-54, 9), (-46, 4), (-46, -4), (-54, -9)]
    return tied(ROSE, f(a), at=f([(-8, 28)])[0], tape=BLUE, long=22, welds=[(f([(26, -28), (26, 28)]), 1.4)], prints=[(CREAM, f(rounded(-40, -19, 18, 19, 4))), *[(ROSE, f([(-32, y), (x, y)]), 4) for y, x in ((-9, 10), (1, 4), (11, 10))], (CREAM, f([(37, -13), (37, 13)]), 5)])


def flashlight():
    """A light bulb."""
    b = smooth((38, 74), (32, 62), (17, 48), (13, 28), (25, 9), (54, 1), (83, 9), (95, 28), (91, 48), (76, 62), (70, 74), (70, 94), (54, 101), (38, 94))
    return tied("#FFD24A", b, at=(54, 99), tape=SKY, long=15, welds=[([(34, 74), (74, 74)], 1.4), ([(34, 83), (74, 83)], 1.2), ([(34, 92), (74, 92)], 1.2)], prints=[(SILVER, [(28, 74), (80, 74), (80, 104), (28, 104)]), (ORANGE, smooth((47, 73), (46, 56), (42, 44), (47, 38), (51, 46), (54, 53), (57, 46), (61, 38), (66, 44), (62, 56), (61, 73), closed=False), 3.4)])


def compass():
    """A ship's wheel."""
    at = lambda r, a: (54 + r * math.sin(a), 48 - r * math.cos(a)); A = [math.tau * i / 6 for i in range(6)]; cut = []
    for a in A: cut.append(smooth(*[at(r, a + d) for r, d in ((25, .21), (25, .52), (25, .84), (15, .72), (12.5, .52), (15, .33))]))
    return tied("#D9823F", disc(54, 48, 36), cut=cut, lines=[([at(30, a), at(47, a)], 9.5) for a in A], at=at(36, math.radians(211)), way=211, tape=SKY, folds=.55, prints=[(GOLD, disc(54, 48, 9)), *[(GOLD, disc(*at(30.5, a), 2.6)) for a in A]])


def scanner():
    """A zebra whose stripes run into a bar code."""
    z = smooth((3, 38), (6, 28), (18, 22), (24, 12), (29, 2, 1), (34, 11), (46, 18), (54, 34), (66, 41), (88, 40), (101, 46), (105, 62), (102, 78), (102, 100), (89, 101), (86, 80), (62, 78), (58, 84), (57, 100), (44, 101), (41, 80), (37, 58), (30, 44), (17, 46), (6, 46)); bars = [(x, w) for x, w in ((54, 2.6), (58.6, 1.4), (62.6, 3.6), (68, 1.4), (72, 2.4), (76.6, 1.4), (81.4, 4.0), (87, 1.6), (91, 2.6))]
    return [Ribbon(INK, (102, 52), (108, 62), (106, 76), width=4), *tied("#D5DEEC", z, at=(74, 78), tape=RED, long=20, folds=.45, prints=[(INK, smooth((0, 36), (8, 28), (13, 40), (6, 48))), (INK, disc(24, 26, 2.8)), *[(INK, smooth(*q, closed=False), 3.4) for q in (((32, 10), (28, 20)), ((42, 14), (34, 24), (31, 36)), ((50, 24), (41, 33), (36, 46)), ((54, 36), (46, 44), (39, 57)))], *[(INK, [(x - w / 2, 47), (x + w / 2, 47), (x + w / 2, 71), (x - w / 2, 71)]) for x, w in bars], *[(INK, [(a, y), (a + 18, y)], 3.2) for a in (41, 85) for y in (84, 91)], (INK, [(40, 97), (108, 97), (108, 106), (40, 106)])])]


def passwords():
    """A key with a hole one can see through."""
    f = lambda q: moved(q, 0, 0, 1, 40); return tied(GOLD, f(disc(0, -34, 26)), f([(8, 24), (25, 24), (25, 38), (8, 38)]), f([(8, 44), (21, 44), (21, 58), (8, 58)]), lines=[(f([(0, -12), (0, 54)]), 17)], cut=[f(disc(0, -36, 11))], at=f([(0, 62)])[0], way=220, tape=RED, folds=.7, prints=[(RED, f([(-12, -4), (12, -4)]), 5)])


def assistant():
    """The lamp that grants wishes."""
    b = smooth((2, 36, 1), (18, 40), (34, 50), (42, 44), (46, 34), (54, 30), (62, 34), (66, 44), (84, 50), (86, 66), (74, 80), (66, 86), (70, 98, 1), (38, 98, 1), (42, 86), (28, 78), (18, 60)); ear = smooth((82, 54), (94, 44), (103, 54), (97, 68), (80, 74), closed=False)
    return tied(VIOLET, b, disc(54, 25, 7), lines=[(ear, 9)], at=(54, 97), tape=GOLD, folds=.8, welds=[(smooth((36, 49), (54, 46), (74, 48), closed=False), 1.3)], prints=[(GOLD, disc(54, 24, 8)), (GOLD, [(30, 95), (78, 95)], 8), (GOLD, smooth((24, 62), (42, 70), (60, 70), (84, 60), closed=False), 4), (GOLD, [(0, 30), (12, 34), (10, 44), (0, 40)])])


def search():
    """A magnifier; the middle is clear film."""
    f = lambda q: moved(q, 40, 40, 1, -45); return [Film(SKY, disc(40, 40, 27)), *tied(TEAL, disc(40, 40, 39), cut=[disc(40, 40, 25)], lines=[(f([(0, 36), (0, 80)]), 18)], at=f([(0, 88)])[0], way=140, tape=GOLD, long=12, folds=.75, welds=[(f([(-11, 43), (11, 43)]), 1.4)], prints=[(ORANGE, f([(-14, 43), (14, 43), (14, 96), (-14, 96)])), (WHITE, f([(-14, 50), (14, 50)]), 4)])]


def cloud():
    """A rainbow with a cloud at each end."""
    arc = lambda r: [(54 - r * math.cos(t), 60 - r * math.sin(t)) for t in np.linspace(-.2, math.pi + .2, 40)]; puff = smooth((-22, 10), (-25, 0), (-15, -8), (-4, -15), (10, -11), (20, -4), (24, 6), (18, 14), (-14, 15))
    return [Balloon(RED, arc(52) + arc(20)[::-1], folds=.8, prints=[(c, arc(r), 7) for c, r in ((GOLD, 41), (GREEN, 34.5), (BLUE, 28), (VIOLET, 21))]), *tied("#C3D3EC", moved(puff, 22, 72), at=(20, 86), tape=ROSE, long=15), *tied("#C3D3EC", moved(puff, 86, 72, 1, 0, True), at=(88, 86), tape=ROSE, long=15, wind=-5)]


def home():
    h = [(2, 50), (24, 29), (54, 3), (72, 18), (72, 7), (88, 7), (88, 32), (106, 50), (94, 53), (94, 98), (14, 98), (14, 53)]
    return tied(GOLD, h, at=(54, 97), tape=GREEN, welds=[([(8, 51), (100, 51)], 1.4)], prints=[(RED, [(0, 0), (108, 0), (108, 51), (0, 51)]), (BROWN, [(68, 0), (92, 0), (92, 15), (68, 15)]), (GREEN, smooth((24, 101, 1), (24, 72), (35, 64), (46, 72), (46, 101, 1))), (WHITE, disc(41, 84, 2.6)), (SKY, rounded(60, 64, 82, 82, 3)), (WHITE, [(71, 64), (71, 82)], 2.6), (WHITE, disc(54, 32, 7))])


def people():
    """A tall one in blue and a short one in a red dress, hand in hand."""
    tall = tied(BLUE, disc(29, 18, 16, 17), smooth((17, 36), (41, 36), (44, 52), (42, 70), (16, 70), (14, 52)), lines=[([(20, 42), (7, 62)], 12), ([(38, 42), (54, 62)], 12), ([(22, 68), (20, 91)], 13), ([(36, 68), (38, 91)], 13)], at=(20, 95), tape=GOLD, long=11, wind=4, folds=.6, prints=[("#C98A5E", disc(29, 20, 19, 17)), (INK, smooth((10, 22), (15, 14), (24, 12), (36, 13), (43, 22), (50, 8), (29, -6), (8, 8))), *[(INK, disc(x, 20, 1.9)) for x in (23, 35)], (INK, smile(29, 26, 5, 3), 2), ("#C98A5E", disc(5, 65, 6.5)), ("#C98A5E", disc(55, 64, 6.5)), (GREEN, [(8, 67), (50, 67), (50, 100), (8, 100)]), (GOLD, [(10, 50), (48, 50)], 5), (WHITE, [(10, 97), (48, 97)], 8)])
    small = tied(RED, disc(79, 38, 15, 15), disc(62, 30, 7.5), disc(96, 30, 7.5), smooth((71, 52), (87, 52), (99, 82, 1), (59, 82, 1)), lines=[([(72, 56), (56, 63)], 11), ([(86, 56), (101, 68)], 11), ([(72, 80), (72, 93)], 11), ([(86, 80), (86, 93)], 11)], at=(86, 97), tape=TEAL, long=10, wind=4, folds=.6, prints=[(GOLD, disc(79, 34, 28, 19)), ("#FFD3AE", smooth((66, 38), (71, 33), (79, 31), (87, 33), (92, 38), (91, 48), (79, 54), (67, 48))), *[(INK, disc(x, 40, 1.9)) for x in (74, 84)], (INK, smile(79, 45.5, 4.2, 2.6), 2), ("#FFD3AE", disc(103, 70, 6.5)), ("#FFD3AE", disc(55, 63, 6)), (WHITE, [(57, 77), (101, 77)], 4), ("#FFD3AE", [(60, 83), (98, 83), (98, 91), (60, 91)]), (VIOLET, [(60, 91), (98, 91), (98, 102), (60, 102)])])
    return [*tall, *small]


def plants():
    """A cactus in its pot."""
    a = [([(54, 20), (54, 78)], 31), (smooth((50, 60), (24, 58), (17, 50), (17, 36), closed=False), 15), (smooth((58, 52), (84, 50), (91, 42), (91, 26), closed=False), 15)]; pot = [(26, 70), (82, 70), (82, 80), (77, 82), (73, 104), (35, 104), (31, 82), (26, 80)]
    return [Balloon(GREEN, lines=a, folds=.7, prints=[*[("#A9E09F", [(x, 16), (x, 76)], 2) for x in (47, 61)], ]), Balloon(ROSE, *[disc(54 + 7.5 * math.sin(i * math.tau / 5), 5 - 7.5 * math.cos(i * math.tau / 5), 6) for i in range(5)], folds=.5, prints=[(GOLD, disc(54, 5, 4))]), *tied(ORANGE, pot, at=(54, 103), tape=SKY, long=13, prints=[(CREAM, smooth(*[(28 + i * 8.6, 90 + (4 if i % 2 else -3), 1) for i in range(7)], n=2, closed=False), 3.4)])]


def sleep():
    m = smooth((66, 3, 1), (46, 6), (24, 18), (10, 42), (14, 72), (34, 94), (62, 99), (88, 88), (102, 68, 1), (82, 73), (60, 66), (47, 47), (50, 22))
    return [Ribbon(SILVER, (62, 6), (76, 9), (82, 20), (81, 30), width=2.8), *tied("#F6CF62", m, at=(52, 98), tape=BLUE, long=15), Balloon(VIOLET, smooth(*[(*v, 1) for v in star(81, 42, 20, 10, turn=8)], n=2))]


def sports():
    q = lambda s: [(54 + s * (17 + 25 * (abs(t) ** 1.7)), 48 + 50 * t) for t in np.linspace(-1, 1, 15)]; return tied(ORANGE, disc(54, 48, 48), at=(54, 96), tape=BLUE, prints=[(INK, [(54, -4), (54, 100)], 4), (INK, [(2, 48), (106, 48)], 4), (INK, q(1), 4), (INK, q(-1), 4)])


def work():
    """A tie, as for fathers."""
    t = smooth((35, 4, 1), (54, 1), (73, 4, 1), (69, 18), (64, 28), (72, 48), (80, 78), (54, 104, 1), (28, 78), (36, 48), (44, 28), (39, 18))
    return tied(BLUE, t, at=(54, 101), tape=GOLD, long=14, welds=[([(38, 27), (70, 27)], 1.5)], prints=[(q, [(18, y + 20), (90, y - 20)], w) for y, q, w in ((48, GOLD, 6), (57, WHITE, 3), (76, GOLD, 6), (85, WHITE, 3))])


def gifts():
    b = [(4, 34), (104, 34), (104, 52), (97, 54), (95, 98), (13, 98), (11, 54), (4, 52)]; bow = smooth((54, 28), (40, 7), (20, 3), (12, 16), (22, 31), (46, 35), (54, 37), (62, 35), (86, 31), (96, 16), (88, 3), (68, 7))
    return [*tied(VIOLET, b, at=(54, 97), tape=GOLD, welds=[([(6, 53), (102, 53)], 1.4)], prints=[(GOLD, [(54, 30), (54, 100)], 15), *[("#C9A2F0", disc(x, y, 4)) for x, y in ((26, 66), (36, 82), (22, 88), (82, 66), (72, 82), (86, 88))]]), Balloon(GOLD, bow, folds=.8), Balloon("#FFD45E", rounded(46, 23, 62, 40, 5), folds=.4)]


def meetings():
    """A birthday cake: the reason to meet."""
    c = [([(x, 12), (x, 40)], 10) for x in (32, 54, 76)]; fl = [smooth((x, -4, 1), (x + 7, 7), (x, 14), (x - 7, 7)) for x in (32, 54, 76)]; drip = lambda l, r, y, n, d: smooth((l, y - 12, 1), (r, y - 12, 1), *[(r - (r - l) * (i + .5) / (2 * n), y + (d if i % 2 else 0)) for i in range(2 * n)])
    return tied(ROSE, rounded(18, 32, 90, 66, 6), rounded(4, 60, 104, 98, 6), *fl, lines=c, at=(54, 97), tape=TEAL, folds=.75, welds=[([(18, 62), (90, 62)], 1.4)], prints=[*[(SKY, [(x, 14), (x, 33)], 14) for x in (32, 54, 76)], *[(GOLD, disc(x, 5, 9)) for x in (32, 54, 76)], (WHITE, drip(16, 92, 39, 5, 9)), (WHITE, drip(2, 106, 69, 7, 9)), (TEAL, [(0, 95), (108, 95)], 7)])


THINGS = {f.__name__: f for f in (messages, photos, calendar, files, settings, translate, pets, calm, tasks, security, food, downloads, phone, mail, camera, maps, clock, music, video, browser, weather, store, notes, calculator, games, health, contacts, wallet, bank, shopping, flights, travel, car, train, fitness, news, books, recorder, podcasts, radio, tv, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner, passwords, assistant, search, cloud, home, people, plants, sleep, sports, work, gifts, meetings)}
JOBS = tuple(THINGS)
STYLE = dict(name="Foil Balloons", has=JOBS, draw=draw, halo=.95)

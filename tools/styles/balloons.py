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
        if l < 1e-4: continue
        v = v / l; run = min(top * .95, 15) * g.uniform(.5, 1.1); r = run + 2; q = np.s_[max(0, int((y - r) * K)):int((y + r) * K), max(0, int((x - r) * K)):int((x + r) * K)]; X, Y = XS[q] - x, YS[q] - y
        a = X * v[0] + Y * v[1]; b = -X * v[1] + Y * v[0] + g.normal(0, .014) * a * a; w = np.maximum(1.0 + .055 * run - .05 * a, .45); k = np.clip(1 - a / run, 0, 1) ** 1.3 * (a > -1)
        out[q] += k * (np.exp(-np.abs(b / w) ** 1.5) - .5 * np.exp(-((b - 1.9 * w) / w) ** 2)) * g.uniform(.45, 1.1) * np.clip(top / 15, .35, 1)
    return out


def room(up, side, wave):
    """What the mirror sees: evening sky, brightest low down, a dark horizon, then a pale floor; at the left a window."""
    edge = .04 + .05 * np.sin(side * 5 + 1) + .05 * wave; band = step(edge + .07, edge, up) * step(-.42, -.16, up); sky = .57 + .43 * np.exp(-((up - .27) / .17) ** 2) - .24 * step(.5, .95, up); floor = .56 + .22 * step(-.22, -.7, up) - .16 * step(-.72, -.98, up)
    return np.where(up > edge, sky, floor) * (1 - .76 * band)


def foil(s, g, z, M):
    """Colors and mask of one balloon, already laid on the picture."""
    at = lambda q: [(v[0] * z + M[0], v[1] * z + M[1]) for v in q]
    m = ink([at(q) for q in s.shapes], [(at(q), w * z) for q, w in s.lines], [at(q) for q in s.cut]); m = np.clip((soft(m, .75) - .5) * 5 + .5, 0, 1)      # a weld turns no sharp corner
    on = m > .5; d = edt(on); top = d.max(); seam = 1.9 * min(1, top / 9); body = d > seam; w = np.zeros((N, N), F)
    if s.welds: w = ink(lines=[(at(q), v * z) for q, v in s.welds]); body &= w < .5
    e = edt(body); wave = np.interp(XS + .35 * YS, np.linspace(-10, 160, 34), g.normal(0, 1, 34)).astype(F); f = folds(body, e, g) * s.folds
    h = blown(body) * 1.18 * s.puff + soft(f, .12) * 1.05 * body; deep = step(4, 9, e); h = soft(h, .2) * (1 - deep) + soft(h, 1.8) * deep + .30 * soft(soft(g.normal(0, 1, (N, N)).astype(F), 2.4), 1.2) * 12 * np.clip(e / 6, 0, 1)
    q = slope(h); c = 1 / np.sqrt(1 + (q ** 2).sum(-1)); nx, ny = -q[..., 0] * c, -q[..., 1] * c; up, side = -2 * c * ny + .08, 2 * c * nx; v = room(up, side, soft(wave, 1)); glint = np.exp(-((nx + .40) ** 2 + (ny + .52) ** 2) / .016) + .35 * np.exp(-((nx - .55) ** 2 + (ny - .35) ** 2) / .010)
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
    return [Ribbon(ROSE, *curl(54, 102, 19)), Balloon("#B4562E", lid, neck=(54, 98, 180, .9), prints=[("#7A2F2A", smooth((21, 42), (20, 24), (30, 14), (54, 11), (78, 14), (88, 24), (87, 42))), (GOLD, smooth((12, 44), (8, 24), (18, 6), (54, 1), (90, 6), (100, 24), (96, 44), closed=False), 7)]), Balloon(GOLD, *[disc(x, y, 12, 10) for x, y in ((22, 47), (38, 41), (55, 38), (72, 41), (87, 47))], [(12, 46), (96, 46), (96, 58), (12, 58)], welds=[(disc(38, 43, 7), 1.0), (disc(71, 43, 7), 1.0), (disc(55, 40, 7), 1.0)], folds=.6), Balloon("#C4622F", low, prints=[(GOLD, [(9, 50), (99, 50)], 9), (GOLD, [(26, 50), (29, 98)], 8), (GOLD, [(82, 50), (79, 98)], 8), (GOLD, smooth((44, 50, 1), (64, 50, 1), (64, 68), (54, 75), (44, 68))), (INK, disc(54, 60, 3.6)), (INK, [(54, 60), (54, 68)], 3)])]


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
    return [Ribbon(GOLD, *curl(54, 101, 19, -5)), Balloon(VIOLET, t, neck=(54, 97, 180, .9), prints=[("#B98AE6", [(10, 34), (98, 34)], 4), (INK, smooth((39, 100, 1), (39, 78), (54, 62), (69, 78), (69, 100, 1))), (GOLD, smooth((39, 100), (39, 78), (54, 62), (69, 78), (69, 100), closed=False), 4), (GOLD, [(54, 45), (54, 53)], 5.5), *[("#B98AE6", [(x, y), (x + 9, y)], 3) for x, y in ((26, 48), (71, 53), (24, 69), (76, 74), (23, 89), (78, 92))]])]


def food():
    """A slice of pizza in one chamber, its crust behind a weld."""
    s = smooth((3, 22), (8, 9), (30, 3), (54, 1), (78, 3), (100, 9), (105, 22), (97, 32), (88, 50), (76, 72), (64, 92), (54, 99), (44, 92), (32, 72), (20, 50), (11, 32)); crust = smooth((6, 28), (30, 23), (54, 21), (78, 23), (102, 28), closed=False)
    return [Ribbon(GREEN, *curl(54, 101, 19, -5)), Balloon(GOLD, s, welds=[(crust, 1.3)], neck=(54, 97, 180, .9), prints=[("#C4722F", [(0, 0), (108, 0), *[(x, y) for x, y in crust[::-1]]]), *[(RED, disc(*q)) for q in ((29, 37, 8.5), (55, 47, 10.5), (82, 36, 8), (45, 73, 7.5), (64, 71, 6.5))], *[(GREEN, disc(x, y, 5, 2.6, a)) for x, y, a in ((43, 31, 20), (68, 32, -30), (37, 54, 60), (73, 54, -50), (54, 86, 80))]])]


def downloads():
    """A stork that brings something."""
    st = smooth((3, 40, 1), (27, 24), (33, 11), (46, 5), (57, 12), (58, 26), (53, 38), (56, 46), (72, 44), (90, 50), (107, 66, 1), (92, 72), (77, 75), (74, 85), (74, 94), (81, 106, 1), (66, 103), (48, 107, 1), (54, 98), (64, 93), (64, 85), (60, 75), (46, 68), (39, 54), (42, 38), (42, 30), (32, 33))
    b = smooth((20, 46), (25, 56), (38, 70), (39, 86), (28, 97), (12, 97), (1, 87), (2, 71), (14, 56))
    return [Balloon(PEARL, st, prints=[(RED, smooth((0, 42, 1), (28, 22), (35, 31))), (INK, disc(45, 16, 3)), (INK, smooth((82, 46), (100, 54), (110, 66, 1), (94, 74), (80, 72), (90, 62))), (RED, [(46, 80), (86, 80), (86, 110), (46, 110)]), *[(SKY, smooth(*q, closed=False), 2.8) for q in (((58, 56), (70, 64), (84, 62)),)]]), Balloon(SKY, b, prints=[(WHITE, star(20, 78, 10, 4.8)), (WHITE, [(10, 57), (31, 57)], 3.4)]), Balloon(SKY, smooth((20, 50), (10, 53), (3, 45), (9, 38), (19, 43), (29, 37), (36, 43), (31, 52)), folds=.5)]


THINGS = {f.__name__: f for f in (messages, photos, calendar, files, settings, translate, pets, calm, tasks, security, food, downloads)}
JOBS = tuple(THINGS)
STYLE = dict(name="Foil Balloons", has=JOBS, draw=draw, halo=.95)

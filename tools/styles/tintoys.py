"""Tin Toys: wind-up and pull toys of printed sheet tin. Two pressed halves meet in a seam or a flat rim, flat parts hang on bent tabs, colors sit a little beside their dark line, lacquer shines softly, and corners are rubbed down to the gray tin. Needs numpy and Pillow."""
import math, pathlib, sys
from functools import lru_cache
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image, ImageDraw
from balloons import disc, many, moved, rounded, smile, smooth, star

N = 864; K = N / 108; F = np.float32
RED, ORANGE, SUN, CREAM, LEAF, TEAL, SKY, NAVY, ROSE, SKIN, TAN, BROWN, KEY, TIN, WHITE = "#D43A2C", "#E7772F", "#F2B533", "#F5E7C4", "#3F8F50", "#2C8C8C", "#74B4D6", "#2A4C92", "#E98F8C", "#F3C39B", "#C98647", "#7C4327", "#2B2530", "#B4B8BC", "#FBF6E8"
rgb = lambda h: np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], F) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
LIGHT = np.array([-.46, -.62, .636], F)


def slip(color):
    """Each color was its own pass through the press, and no pass sat quite true."""
    g = np.random.default_rng(int(color[1:], 16) % 9973); a = g.uniform(0, math.tau); return 1.0 * math.cos(a), .8 * math.sin(a)


def box(p, times=2):
    """Blur by p units, along both sides."""
    def run(a):
        r = max(1, round(p * K)); n = 2 * r + 1
        for _ in range(times):
            for x in (0, 1): q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])) / n
        return a.astype(F)
    return run


soft = lambda a, r: box(r)(a)


def far(m):
    """How far each point inside is from the outside, in units; found at half size."""
    H, W = m.shape; m = np.pad(m, 2)[::2, ::2]; g = np.where(m, 1e4, 0).astype(F)
    for i in range(1, len(g)): g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(len(g) - 2, -1, -1): g[i] = np.minimum(g[i], g[i + 1] + 1)
    g = g ** 2; out = g.copy()
    for k in range(1, g.shape[1]):
        if k * k > out.max(): break
        out[:, k:] = np.minimum(out[:, k:], g[:, :-k] + k * k); out[:, :-k] = np.minimum(out[:, :-k], g[:, k:] + k * k)
    return np.asarray(Image.fromarray(np.sqrt(out)).resize((out.shape[1] * 2, out.shape[0] * 2), Image.BILINEAR), F)[2:2 + H, 2:2 + W] * 2 / K


class Tin:
    def __init__(s, color, *shapes, lines=(), cut=(), prints=(), blush=(), seam=(), tabs=(), rivets=(), rim=0., press=6., dome=1., wear=1., cast=1.3, dull=0.):
        """shapes, lines, cut: the outline, as in balloons. prints: (color, shape) or (color, points, width); a dark KEY line sits true, the colors slip. blush: (color, x, y, r), sprayed on. seam: lines where one sheet laps over the other. tabs: (x, y, angle). rim: a flat flange around a pressed half. press: how round the edge is, 0 for flat sheet. cast: how far its shadow falls."""
        s.color, s.shapes, s.lines, s.cut, s.prints, s.blush, s.seam, s.tabs, s.rivets, s.rim, s.press, s.dome, s.wear, s.cast, s.dull = color, [q for p in shapes for q in many(p)], lines, [q for p in cut for q in many(p)], prints, blush, seam, tabs, rivets, rim, press, dome, wear, cast, dull

    def reach(s): return np.concatenate([np.array([v[:2] for v in q]) for q in s.shapes] + [np.array([v[:2] for v in q]) + d for q, w in s.lines for d in (-w / 2, w / 2)])


class Glass(Tin):
    """Clear glass: a pale tone and a window in it."""
    def __init__(s, color, shape): super().__init__(color, shape, cast=0)


def pic(color, shape, w=1.): return [(color, shape), *[(KEY, q + q[:1], w) for q in many(shape)]]
def noise(g, shape, r): a = soft(g.normal(0, 1, shape).astype(F), r); return a / max(a.std(), 1e-6)


def tile(s, at, z, g):
    """Colors, mask and place of one part."""
    p = s.reach(); q = np.array([at(tuple(v)) for v in p]); lo = np.maximum(np.floor((q.min(0) - 4) * K), 0).astype(int); hi = np.minimum(np.ceil((q.max(0) + 4) * K), N).astype(int); W, H = hi - lo; ox, oy = lo / K
    ys, xs = np.mgrid[0:H, 0:W].astype(F) / K; xs += ox; ys += oy
    def mask(shapes=(), lines=(), cut=(), dx=0., dy=0.):
        u = 2; im = Image.new("L", (W * u, H * u)); d = ImageDraw.Draw(im); f = lambda q: [((v[0] + dx - ox) * K * u, (v[1] + dy - oy) * K * u) for v in map(at, q)]
        for q in shapes: d.polygon(f(q), fill=255)
        for q, w in lines:
            e = f(q); r = w * z * K * u / 2; d.line(e, fill=255, width=max(1, round(2 * r)), joint="curve")
            for a, b in e: d.ellipse((a - r, b - r, a + r, b + r), fill=255)
        for q in cut: d.polygon(f(q), fill=0)
        return np.asarray(im.resize((W, H), Image.BOX), F) / 255
    m = mask(s.shapes, s.lines, s.cut); m = np.clip((soft(m, .35) - .5) * 4 + .5, 0, 1)
    if isinstance(s, Glass): b = np.exp(-((xs + ys - xs.mean() - ys.mean() + 7 * z) / (3.2 * z)) ** 2) + .6 * np.exp(-((xs + ys - xs.mean() - ys.mean() - 2 * z) / (1.3 * z)) ** 2); c = rgb(s.color); return c + (1 - c) * np.clip(b, 0, 1)[..., None], m * (.45 + .4 * np.clip(b, 0, 1)), lo
    on = m > .5; d = far(on); e = np.maximum(d - s.rim * z, 0); R = max(s.press * z, .1); top = min(R, float(e.max()) + .01); r = np.clip(e / top, 0, 1)
    h = np.zeros((H, W), F) if s.press <= 0 else top * .8 * np.sqrt(np.maximum(1 - (1 - r) ** 2, 0)) * s.dome
    if s.press > 0 and s.dome: h = h + soft(np.minimum(e, 22 * z), 2.2) * .16 * s.dome
    lap = np.zeros((H, W), F); gap = np.zeros((H, W), F)
    for q in s.seam: k = mask(lines=[(q, 1.0)]); gap = np.maximum(gap, k); lap = np.maximum(lap, mask(lines=[(q, .9)], dx=.9 * z, dy=.5 * z))
    if s.rim: gap = np.maximum(gap, np.exp(-((d - s.rim * z) / .32) ** 2) * .8)
    h = soft(h, .35) + soft(noise(g, (H, W), 5.) * .035, 1); gy, gx = np.gradient(h); gx *= K; gy *= K; c = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx * c, -gy * c
    # the printing: one flat color after the other, each a little beside its line
    tint = np.ones((H, W, 3), F) * rgb(s.color)
    for col, x, y, a in s.blush: x, y = at((x, y)); k = np.exp(-(((xs - x) ** 2 + (ys - y) ** 2) / (a * z) ** 2)) * .8; tint = tint + (rgb(col) - tint) * k[..., None]
    for r_ in s.prints:
        dx, dy = (0, 0) if r_[0] == KEY else slip(r_[0]); k = mask(many(r_[1]), dx=dx, dy=dy) if len(r_) < 3 else mask(lines=[(u, r_[2]) for u in many(r_[1])], dx=dx, dy=dy); tint = tint + (rgb(r_[0]) - tint) * (k * (.93 if r_[0] == KEY else 1))[..., None]
    tint = tint * (1 + .007 * noise(g, (H, W), .3))[..., None]
    # rubbed corners: where an edge turns outward and hands take hold
    bare = np.zeros((H, W), F)
    if s.wear:
        turn = np.clip(.52 - soft(m, 3.0), 0, 1) * 2.2; a = .62 * noise(g, (H, W), .55) + .55 * noise(g, (H, W), 1.7) + .25 * noise(g, (H, W), .2); want = a + turn * 4.2 - d * (.70 / z) - .60 + (s.wear - 1) * 1.2
        bare = step(-.05, .12, want); bare = np.maximum(bare, step(2.35, 2.5, a - .02 * d) * step(1, 4, d) * .9)
    ring = np.clip(soft(bare, .3) * 2, 0, 1) * (1 - bare); steel = rgb(TIN) * (1 + .07 * noise(g, (H, W), .8))[..., None]; rust = step(.7, 1.9, noise(g, (H, W), 1.1))[..., None] * .55; steel = steel + (rgb("#8B5B3E") - steel) * rust
    tint = tint * (1 - .35 * ring)[..., None]; tint = tint + (steel - tint) * bare[..., None]
    lit = np.maximum(nx * LIGHT[0] + ny * LIGHT[1] + c * LIGHT[2], 0); v = .40 + .88 * lit ** 1.25 + .10 * np.clip(ny, 0, 1) ** 2
    v = v * (1 - .16 * np.clip(1 - d / (1.8 * z), 0, 1) * (ny > .1)); up = -2 * c * ny; side = -2 * c * nx * -1
    gloss = .50 * step(.46, .54, up) * step(.93, .84, up) * step(.75, .62, np.abs(side - .12)) + .92 * np.exp(-((nx + .38) ** 2 + (ny + .50) ** 2) / .007) + .20 * step(-.62, -.72, up) * step(-.98, -.88, up); gloss = gloss * (1 - .6 * bare) * (1 - s.dull)
    b = tint * v[..., None]; b = b + (rgb("#3A2340") * tint - b) * (np.clip(.78 - v, 0, 1) * .45)[..., None]; b = b + (np.array([1, .98, .93], F) - b) * np.clip(gloss, 0, 1)[..., None]
    b = b * (1 - .62 * gap)[..., None]; b = b + (1 - b) * (.42 * lap * (1 - gap))[..., None]
    # the cut edge of the sheet: bright where it meets the light, dark below
    ey, ex = np.gradient(soft(m, .7)); l = np.maximum(np.hypot(ex, ey), 1e-5); f = (ex * -LIGHT[0] + ey * -LIGHT[1]) / l; edge = np.clip(1.15 - d / .55, 0, 1); b = b + (np.where(f[..., None] > 0, rgb("#EEF0EE"), rgb("#3B343C")) - b) * (edge * np.where(f > 0, .30 + .35 * f, .62 * -f + .15))[..., None]
    for x, y, a in s.tabs:
        x, y = at((x, y)); t = math.radians(a); X, Y = xs - x, ys - y; u = X * math.sin(t) - Y * math.cos(t); w = X * math.cos(t) + Y * math.sin(t); inside = np.minimum(np.minimum(u + .2 * z, 4.6 * z - u), 1.9 * z - np.abs(w)); k = np.clip(inside * K + .5, 0, 1)
        sh = np.clip(np.minimum(np.minimum(np.roll(u, (round(.7 * K), round(.4 * K)), (0, 1)) + .2, 4.6 * z - u + .8), 2.5 * z - np.abs(w)) / .8, 0, 1) * (1 - k); b = b * (1 - .5 * sh)[..., None]; tone = .80 + .16 * np.clip(u / (4.6 * z), 0, 1) - .10 * w / (1.9 * z); q = rgb(TIN) * tone[..., None]; q = q + (1 - q) * (.5 * np.exp(-((inside - .3) / .22) ** 2) * (w < 0))[..., None]; b = b + (q - b) * k[..., None]
        k = np.clip((.55 * z - np.abs(u + .5 * z)) * K + .5, 0, 1) * np.clip((2.4 * z - np.abs(w)) * K + .5, 0, 1); b = b * (1 - .8 * k)[..., None]
    for x, y, a in s.rivets:
        x, y = at((x, y)); a *= z; X, Y = xs - x, ys - y; l = np.hypot(X, Y); k = np.clip((a - l) * K + .5, 0, 1); b = b * (1 - .5 * np.clip((a + .8 - np.hypot(X - .35, Y - .5)) / .8, 0, 1) * (1 - k))[..., None]; q = rgb(TIN) * np.clip(.86 - .34 * (X + Y * 1.3) / a / 1.6, .3, 1.15)[..., None]; q = q + (1 - q) * np.exp(-(((X + a * .35) ** 2 + (Y + a * .4) ** 2) / (a * .28) ** 2))[..., None] * .8; b = b + (q - b) * k[..., None]
    return np.clip(b, 0, 1), m, lo


def paint(rows, seed, size=100.):
    """The parts from back to front, fitted to the picture."""
    p = np.concatenate([r.reach() for r in rows]); lo, hi = p.min(0), p.max(0); z = size / max(hi - lo); M = 54 - (lo + hi) / 2 * z; at = lambda v: (v[0] * z + M[0], v[1] * z + M[1]); g = np.random.default_rng(seed); a, whole = np.zeros((N, N, 3), F), np.zeros((N, N), F)
    for r in rows:
        c, m, (x, y) = tile(r, at, z, g); H, W = m.shape; q = np.s_[y:y + H, x:x + W]
        if r.cast and whole[q].max() > 0: i, j = round(r.cast * z * K), round(r.cast * z * K * .55); v = np.zeros((H, W), F); v[i:, j:] = m[:H - i, :W - j]; a[q] = a[q] * (1 - .55 * soft(v, .55) * (1 - m))[..., None]
        a[q] = a[q] * (1 - m[..., None]) + c * m[..., None]; whole[q] = whole[q] + m * (1 - whole[q])
    return Image.fromarray((np.dstack([np.clip(a, 0, 1), whole]) * 255 + .5).astype(np.uint8), "RGBa")


@lru_cache(4)
def made(job): return paint(THINGS[job](), sum(map(ord, job))).resize((432, 432), Image.LANCZOS).convert("RGBA")


def draw(job, px, dark=False): im = made(job); return im.copy() if px == 432 else im.convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")


# ---- parts that come back ----
def wheel(x, y, r, color, spokes=0, tire=KEY):
    """A pressed wheel: a rolled tread, a printed disc, and an axle whose end is beaten flat."""
    k = [(KEY, [(x + math.cos(a) * r * .22, y + math.sin(a) * r * .22), (x + math.cos(a) * r * .6, y + math.sin(a) * r * .6)], r * .09) for a in np.arange(spokes) * math.tau / max(spokes, 1) + .3]
    return [Tin(tire, disc(x, y, r), press=r * .3, wear=.75), Tin(color, disc(x, y, r * .70), press=r * .2, dome=.7, cast=0, wear=.5, prints=[(KEY, disc(x, y, r * .62) + disc(x, y, r * .62)[:1], .8), *k], rivets=[(x, y, r * .19)])]


def winder(x, y, turn, size=1.):
    """The key that winds it: a shaft and two wings with an eye in each."""
    f = lambda q: moved(q, x, y, size, turn); return [Tin(TIN, lines=[(f([(0, 0), (0, -12)]), 4 * size)], press=2, wear=0), Tin(TIN, f(smooth((-3, -10), (-10, -11), (-15, -18), (-12, -26), (-4, -25), (0, -21), (4, -25), (12, -26), (15, -18), (10, -11), (3, -10))), cut=[f(disc(-8, -18.5, 3.4)), f(disc(8, -18.5, 3.4))], press=2.2, wear=0)]


def eye(x, y, r, look=(0, 0)): return [(WHITE, disc(x, y, r)), (KEY, disc(x, y, r) + disc(x, y, r)[:1], .9), (KEY, disc(x + look[0], y + look[1], r * .52)), (WHITE, disc(x + look[0] - r * .16, y + look[1] - r * .2, r * .17))]


# ---- the toys ----
def messages():
    """A pigeon on wheels with a letter in its beak."""
    b = smooth((21, 30), (23, 18), (34, 11), (46, 16), (51, 30), (64, 41), (84, 46), (107, 42, 1), (106, 57, 1), (88, 66), (70, 78), (48, 80), (32, 70), (25, 54), (27, 41)); wing = smooth((42, 48), (54, 40), (72, 46), (94, 58, 1), (84, 64), (86, 69, 1), (70, 70), (54, 67), (44, 59)); f = lambda q: moved(q, 15, 45, 1, 14)
    return [Tin(TIN, lines=[([(48, 74), (46, 90)], 4), ([(72, 72), (74, 90)], 4)], press=1.5, wear=0), Tin(SUN, smooth((27, 24, 1), (8, 32), (10, 36), (28, 35, 1)), press=2.5),
            Tin("#86AEC9", b, rim=1.5, press=13, prints=[(TEAL, smooth((26, 36), (38, 40), (52, 34), (57, 42), (44, 52), (30, 52), (24, 46))), (ROSE, smooth((24, 50), (32, 53), (44, 52), (48, 60), (40, 70), (28, 66))), *[(KEY, smooth(*q, closed=False), 1) for q in (((28, 43), (40, 47), (54, 41)), ((26, 52), (40, 55), (50, 50)))], *[(NAVY, [(x, 47 + (x - 90) * .1), (x + 2, 60 - (x - 90) * .25)], 2.6) for x in (94, 100)], *eye(34, 24, 4.6, (-.8, .3))]),
            Tin("#6E97B8", wing, press=2.4, wear=1.2, prints=[(NAVY, smooth((66, 50), (94, 58), (84, 64), (68, 60))), (CREAM, smooth((60, 45), (66, 52), (63, 62), (57, 66), closed=False), 3), *[(KEY, smooth(*q, closed=False), 1) for q in (((68, 53), (80, 56), (90, 59)), ((66, 59), (76, 62), (84, 64)), ((64, 65), (74, 67), (83, 68)))]], tabs=[(49, 55, 90)]),
            Tin(CREAM, f(rounded(-15, -10, 15, 10, 1.2)), press=1.2, dome=.6, prints=[(KEY, f([(-14, -9), (0, 2), (14, -9)]), 1.1), (RED, f(disc(0, 2.6, 3.6)))]), *wheel(46, 92, 13, RED, 6), *wheel(76, 92, 13, RED, 6)]


def weather():
    """The weather house: with the sunshade for fair days, with the umbrella for rain."""
    def figure(x, coat, hat, top, rain): return [Tin(TIN, lines=[([(x + (6 if rain else -6), 52), (x + (6 if rain else -6), 72)], 1.6)], press=.8, wear=0), Tin(SKIN, disc(x, 66, 5.4), press=3, wear=.3, prints=[(hat, smooth((x - 7, 65), (x - 5, 59), (x + 5, 59), (x + 7, 65))), (KEY, disc(x - 1.9, 67.2, .8)), (KEY, disc(x + 1.9, 67.2, .8))]), Tin(coat, smooth((x - 4, 71), (x + 4, 71), (x + 8, 76), (x + (6 if rain else 10), 95, 1), (x - (6 if rain else 10), 95, 1), (x - 8, 76)), press=4, wear=.7, prints=[(SUN if rain else WHITE, [(x, 73), (x, 93)], 1.6)]), Tin(top, smooth((x - 15 + (6 if rain else -6), 55, 1), (x - 9 + (6 if rain else -6), 45), (x + (6 if rain else -6), 41.5), (x + 9 + (6 if rain else -6), 45), (x + 15 + (6 if rain else -6), 55, 1)), press=4, wear=.8, prints=[(KEY if rain else CREAM, [(x + k + (6 if rain else -6), 55), (x + (6 if rain else -6), 42)], 1.4) for k in (-7, 0, 7)])]
    arch = lambda x: smooth((x - 12, 92, 1), (x - 12, 62), (x, 50), (x + 12, 62), (x + 12, 92, 1))
    return [Tin(CREAM, [(18, 36), (54, 8), (90, 36), (90, 94), (18, 94)], press=2.5, dome=.4, prints=[*[q for x in (34, 74) for q in pic("#5A3A34", arch(x), 1.4)], (SUN, star(54, 28, 9, 5.6, 12)), (KEY, star(54, 28, 9, 5.6, 12) + star(54, 28, 9, 5.6, 12)[:1], .8), (WHITE, [(54, 46), (54, 76)], 5), (RED, [(54, 58), (54, 76)], 2), (RED, disc(54, 79, 3.8)), *[(KEY, [(57.5, y), (60, y)], .8) for y in (48, 54, 60, 66)]], tabs=[(20, 74, 90), (88, 74, 270)]),
            Tin(RED, [(54, -4), (108, 36), (102, 46), (54, 11), (6, 46), (0, 36)], press=2.6, wear=1.3, prints=[(CREAM, [(6, 40), (54, 5), (102, 40)], 1.6)]), Tin(LEAF, rounded(2, 92, 106, 104, 3), press=3, prints=[(CREAM, [(6, 100), (102, 100)], 1.6)], tabs=[(54, 97, 0)]), *figure(30, ROSE, SUN, SUN, False), *figure(78, NAVY, KEY, SKY, True)]


def contacts():
    """A gentleman who lifts his hat."""
    f = lambda q: moved(q, 90, 17, 1, 24); body = smooth((8, 106, 1), (10, 84), (22, 73), (38, 68), (58, 68), (74, 73), (86, 84), (88, 106, 1))
    return [Tin(SKIN, disc(48, 42, 21, 24), smooth((38, 60), (58, 60), (60, 74), (36, 74)), disc(27, 44, 4, 6), disc(69, 44, 4, 6), press=14, prints=[(BROWN, smooth((24, 44), (24, 22), (38, 12), (52, 12), (66, 18), (73, 44), (68, 44), (66, 33), (56, 28), (42, 27), (33, 31), (29, 44))), *eye(40, 42, 4, (.8, 0)), *eye(56, 42, 4, (.8, 0)), *[(BROWN, smile(x, 36, 4, -2), 1.6) for x in (40, 56)], (KEY, smooth((48, 42), (51, 48), (47.6, 49.6), closed=False), 1.1), (BROWN, smooth((48, 53), (55, 51), (65, 50), (60, 57), (52, 57), (48, 55), (44, 57), (36, 57), (31, 50), (41, 51))), (RED, smile(48, 59, 4, 2), 1.8)], blush=[(ROSE, 34, 51, 5), (ROSE, 63, 51, 5)]),
            Tin(NAVY, body, press=9, rim=0, prints=[(WHITE, [(35, 66), (61, 66), (48, 98)]), (KEY, [(35, 66), (48, 98), (61, 66)], 1.2), *[(KEY, [(48 + s * 20, 70), (48 + s * 25, 84), (48 + s * 17, 87), (48, 104)], 1.2) for s in (-1, 1)], (SUN, disc(48, 101, 2.4)), (CREAM, [(20, 90), (25.5, 82), (31, 90)]), (KEY, [(19, 90), (32, 90)], 1.3)], seam=[[(13, 80), (14, 106)]]),
            Tin(RED, smooth((48, 73), (35, 66), (33, 71), (35, 80), (48, 75), (61, 80), (63, 71), (61, 66)), press=3, rivets=[(48, 74.5, 2.6)]),
            Tin(NAVY, lines=[(smooth((78, 86), (92, 74), (96, 56), (94, 42), closed=False), 13)], press=6, rivets=[(80, 85, 2.6)], prints=[(WHITE, [(87, 47), (102, 45)], 4)]), Tin(SKIN, disc(93, 36, 7, 6.4), press=4, wear=.4), Tin(KEY, f(smooth((-14, 6), (-14, -8), (-6, -17), (6, -17), (14, -8), (14, 6))), press=8, wear=1.2, prints=[(RED, f([(-16, 1), (16, 1)]), 5)]), Tin(KEY, f(smooth((-24, 3), (-18, 8), (0, 10), (18, 8), (24, 3), (16, 4), (0, 5.4), (-16, 4))), press=2, wear=1.2)]


def wallet():
    """A savings frog, the coin already on its tongue."""
    body = smooth((54, 30), (74, 32), (86, 46), (92, 68), (90, 90), (74, 101), (54, 103), (34, 101), (18, 90), (16, 68), (22, 46), (34, 32))
    return [*winder(90, 66, 78, 1.0), *[Tin("#4C9A4A", smooth(*[(54 + s * x, y) for x, y in ((30, 74), (44, 70), (50, 84), (46, 98), (56, 104), (30, 106), (22, 96))]), press=6, prints=[(KEY, smooth((54 + s * 34, 80), (54 + s * 42, 84), (54 + s * 38, 98), closed=False), 1.1)]) for s in (-1, 1)],
            Tin("#5BAA4E", body, disc(34, 26, 13), disc(74, 26, 13), press=15, prints=[("#D9E08A", smooth((54, 68), (74, 72), (76, 92), (54, 100), (32, 92), (34, 72))), (KEY, smooth((34, 72), (32, 92), (54, 100), (76, 92), (74, 72), closed=False), 1.1), *[("#2F7440", disc(x, y, r)) for x, y, r in ((22, 58, 3.6), (27, 66, 2.6), (86, 58, 3.6), (81, 66, 2.6), (54, 35, 3.4), (46, 31, 2.2))], *[q for x in (34, 74) for q in eye(x, 24, 8.4, (54 - x) and ((54 - x) * .06, 2.6))], *pic("#7E1F2A", smooth((22, 48), (38, 47), (54, 48), (70, 47), (86, 48), (78, 62), (54, 69), (30, 62)), 1.5)], seam=[smooth((54, 86), (54, 104), closed=False)]),
            Tin("#E2606A", smooth((36, 58), (54, 56), (72, 58), (72, 72), (69, 84), (54, 91), (39, 84), (36, 72)), press=4, wear=.4, blush=[("#7E1F2A", 54, 53, 15)]), Tin(SUN, disc(54, 74, 11.5, 11), press=2.6, dome=.7, prints=[(KEY, disc(54, 74, 8.4, 8) + disc(54, 74, 8.4, 8)[:1], 1), (KEY, [(54, 70), (54, 78)], 1.8)])]


def car():
    """A racing car with a pointed tail."""
    b = smooth((2, 58), (5, 48), (18, 43), (42, 41), (50, 40), (54, 46), (66, 46), (70, 38), (80, 41), (98, 53), (109, 62, 1), (98, 72), (70, 76), (30, 76), (8, 74))
    return [Tin(SKIN, disc(61, 30, 8.6), press=6, wear=.3, prints=[(BROWN, smooth((51, 30), (53, 20), (62, 18), (71, 23), (71, 38), (66, 38), (64, 29))), (WHITE, disc(55.4, 29.6, 3.8, 3.2)), (KEY, disc(55.4, 29.6, 3.8, 3.2) + disc(55.4, 29.6, 3.8, 3.2)[:1], 1.1), (KEY, [(59, 29), (70, 28)], 1.4)]), Tin(LEAF, smooth((52, 48), (54, 39), (64, 38), (70, 48)), press=4, wear=.4), Tin(TIN, lines=[([(46, 43), (50, 33)], 2)], press=1, wear=0),
            Tin(RED, b, rim=1.4, press=15, wear=1.15, prints=[*pic(CREAM, smooth((3, 61), (30, 57), (66, 57), (108, 62), (66, 67), (30, 67), (4, 67)), 1.1), *[(KEY, [(x, 45.5), (x - 2, 54)], 1.5) for x in (22, 27, 32, 37)], *[(KEY, smooth((x, 47), (x + 1.4, 60), (x, 74), closed=False), 1) for x in (13,)], (SUN, disc(52, 60, 9.4)), (KEY, disc(52, 60, 9.4) + disc(52, 60, 9.4)[:1], 1.1), (NAVY, star(52, 60.4, 7.2, 3))], tabs=[(97, 58, 100)]),
            Tin(TIN, lines=[([(20, 70), (52, 71), (58, 74)], 3.6)], press=1.8, wear=0), *wheel(24, 76, 16, SUN, 8), *wheel(80, 76, 16, SUN, 8)]


def fitness():
    """An acrobat in a handstand on the bar."""
    leg = lambda s: smooth((54 + s * 3, 26), (54 + s * 12, 12), (54 + s * 22, -2), closed=False)
    return [Tin(TIN, lines=[([(12, 58), (96, 58)], 3.6)], press=1.8, wear=0),
            Tin(CREAM, lines=[([(47, 37), (40, 47), (43, 57)], 6.4), ([(61, 37), (68, 47), (65, 57)], 6.4)], press=3, wear=.5), Tin(SKIN, disc(54, 50, 8.6), press=6, wear=.3, prints=[(BROWN, smooth((45, 52), (47, 60), (54, 62), (61, 60), (63, 52), (54, 55))), *[(KEY, disc(x, 49, 1.2)) for x in (51, 57)], (RED, smile(54, 45, 2.6, -1.4), 1.3)]),
            Tin(RED, smooth((45, 40), (54, 42), (63, 40), (61, 30), (62, 20), (54, 18), (46, 20), (47, 30)), press=5, wear=.7, prints=[(SUN, [(44, 27), (64, 27)], 3.4), (KEY, [(44, 25), (64, 25)], .9), (KEY, [(44, 29), (64, 29)], .9)]), *[Tin(NAVY, lines=[(leg(s), 9)], press=4.5, wear=.7, rivets=[(54 + s * 4, 23, 2.4)], prints=[(CREAM, [(54 + s * 18, -6), (54 + s * 27, 2)], 4)]) for s in (-1, 1)], *[Tin(KEY, disc(54 + s * 24, -4, 6, 4.4, s * -50), press=3, wear=.6) for s in (-1, 1)],
            *[Tin(SKIN, disc(x, 58, 4.6), press=3, wear=0) for x in (43, 65)], *[Tin(TEAL, [(x - 4, 54), (x + 4, 54), (x + 9, 100), (x - 9, 100)], press=2.4, wear=1.2, prints=[(SUN, [(x, 62), (x, 94)], 3), (KEY, [(x - 2.4, 62), (x - 2.8, 94)], .8), (KEY, [(x + 2.4, 62), (x + 2.8, 94)], .8)], rivets=[(x, 58, 2.6)]) for x in (12, 96)], Tin(ORANGE, [(-1, 98), (109, 98), (105, 108), (3, 108)], press=3, prints=[(CREAM, [(3, 104), (105, 104)], 2)], tabs=[(12, 103, 0), (96, 103, 0)])]


def scanner():
    """A steamroller: where it has rolled, the sheet can be read."""
    bars = [66, 70.5, 73, 78, 80.5, 85, 90, 92.6, 97, 101]
    return [Tin(WHITE, [(4, 88), (106, 88), (112, 108), (-4, 108)], press=.8, dome=.4, wear=.4, prints=[(KEY, [(54 + (x - 54) * 1.0, 86), (54 + (x - 54) * 1.10, 104)], w) for x, w in zip(bars, (2.6, 1.2, 3, 1.2, 2.2, 3.2, 1.2, 2.2, 1.2, 2.8))]), Tin(TIN, lines=[([(50, 12), (52, 52)], 2.6), ([(96, 12), (96, 56)], 2.6)], press=1.2, wear=0),
            Tin(KEY, [(24, 44), (22, 22), (19, 16), (35, 16), (32, 22), (32, 44)], press=4, prints=[(RED, [(16, 19), (38, 19)], 4)]), Tin(LEAF, smooth((12, 58), (14, 44), (24, 40), (52, 40, 1), (54, 48, 1), (100, 48, 1), (102, 74, 1), (52, 76, 1), (46, 66), (20, 66)), press=9, rim=1.2, wear=1.15, prints=[*[(SUN, [(x, 38), (x, 68)], 2.4) for x in (28, 44)], (SUN, [(57, 53), (97, 53)], 1.8)], rivets=[(20, 47, 1.7), (36, 45, 1.7)], tabs=[(57, 70, 90)]),
            Tin(RED, [(42, 6), (104, 6), (108, 15), (38, 15)], press=3, wear=1.3, prints=[(CREAM, [(40, 12), (106, 12)], 1.8)]), Tin(TIN, lines=[([(20, 60), (22, 76)], 4)], press=2, wear=0), Tin("#4F7596", disc(21, 78, 18.5), press=4, dome=.7, wear=.3, prints=[(SUN, disc(21, 78, 11)), (KEY, disc(21, 78, 11) + disc(21, 78, 11)[:1], 1.1), *[(KEY, [(21 + math.cos(a) * 3, 78 + math.sin(a) * 3), (21 + math.cos(a) * 10, 78 + math.sin(a) * 10)], 1.6) for a in np.arange(6) * math.tau / 6]], rivets=[(21, 78, 3.2)]), *wheel(76, 76, 22, SUN, 8)]


def assistant():
    """A robot, wound up and ready."""
    arm = lambda s: [Tin(SKY, lines=[([(54 + s * 27, 50), (54 + s * 38, 60), (54 + s * 38, 72)], 9)], press=4.5, rivets=[(54 + s * 28, 51, 2.8)]), Tin(RED, smooth(*[(54 + s * x, y, *c) for x, y, *c in ((33, 72), (43, 72), (47, 80), (45, 88, 1), (41, 88, 1), (41, 81), (38, 79), (35, 81), (35, 88, 1), (31, 88, 1), (29, 80))]), press=2.4)]
    return [*winder(80, 64, 90, .95), Tin(TIN, lines=[([(54, 12), (54, -2)], 2.4)], press=1.2, wear=0), Tin(RED, disc(54, -4, 4.6), press=4, wear=.4), Tin(TIN, rounded(46, 34, 62, 44, 1), press=2, wear=0, prints=[(KEY, [(46, y), (62, y)], .9) for y in (37, 40)]),
            Tin(SKY, rounded(34, 10, 74, 36, 4), press=5, wear=1.2, prints=[*[q for x in (44, 64) for q in (*pic(SUN, disc(x, 20, 5.6), 1.3), (KEY, disc(x, 20, 2)))], *pic(CREAM, rounded(43, 28, 65, 33.6, 1), 1), *[(KEY, [(x, 28), (x, 33.6)], 1) for x in (47.4, 51.8, 56.2, 60.6)]]), Tin(RED, disc(32, 22, 3.4, 5.4), press=2.6), Tin(RED, disc(76, 22, 3.4, 5.4), press=2.6),
            *[Tin(SKY, rounded(x - 8, 78, x + 8, 100, 2), press=4, prints=[(KEY, [(x - 8, y), (x + 8, y)], 1) for y in (86, 91)]) for x in (42, 66)], *[Tin(RED, smooth((x - 10, 107, 1), (x - 10, 100), (x - 5, 96), (x + 5, 96), (x + 10, 100), (x + 10, 107, 1)), press=4, wear=1.2) for x in (42, 66)], *arm(-1), *arm(1),
            Tin(SKY, rounded(27, 42, 81, 84, 5), press=6, wear=1.25, prints=[*pic(CREAM, disc(46, 59, 11), 1.3), *[(KEY, [(46 + math.cos(a) * 7.4, 59 + math.sin(a) * 7.4), (46 + math.cos(a) * 9.4, 59 + math.sin(a) * 9.4)], 1) for a in np.linspace(math.pi, math.tau, 6)], (RED, [(46, 60), (51, 53)], 1.8), *pic(RED, disc(67, 53, 4), 1), *pic(SUN, disc(67, 63, 4), 1), (NAVY, [(32, 76), (76, 76)], 4)], seam=[[(77, 44), (77, 83)]], tabs=[(35, 78, 0), (71, 78, 0)])]


def search():
    """A bloodhound with its nose at the glass."""
    dog = smooth((38, 47), (42, 36), (52, 24), (66, 20), (76, 28), (80, 40), (92, 44), (104, 46), (108, 60), (106, 82), (92, 90), (72, 88), (60, 78), (54, 66), (44, 62), (36, 56))
    return [Tin(BROWN, lines=[(smooth((103, 52), (112, 40), (110, 26), closed=False), 5)], press=2.4), Tin(TIN, lines=[([(66, 82), (66, 96)], 4), ([(98, 82), (98, 96)], 4)], press=2, wear=0), Tin("#D9A05B", dog, press=13, rim=1.3, prints=[(BROWN, smooth((82, 42), (98, 42), (110, 54), (104, 68), (90, 66), (82, 54))), (KEY, smooth((82, 46), (82, 54), (90, 66), (104, 68), closed=False), 1), (CREAM, smooth((36, 50), (48, 50), (58, 62), (62, 78), (52, 68), (38, 60))), *eye(56, 35, 4.8, (-1.6, 1)), (BROWN, smooth((49, 29), (54, 26), (60, 28), closed=False), 1.8), (KEY, smooth((38, 56), (48, 58), (54, 54), closed=False), 1.2), (RED, [(58, 76), (68, 64), (80, 52)], 5), *[(KEY, disc(x, y, .8)) for x, y in ((44, 53), (47, 55), (48, 51.6))]], tabs=[(84, 80, 0)]),
            Tin(BROWN, smooth((66, 22), (76, 26), (82, 42), (80, 60), (72, 66), (65, 58), (64, 40)), press=5, wear=1.2, rivets=[(70, 30, 2.4)]), Tin(KEY, disc(37, 49, 5.6, 5), press=4, wear=.4), *wheel(66, 97, 11.5, NAVY, 5), *wheel(98, 97, 11.5, NAVY, 5),
            Tin(NAVY, lines=[([(22, 78), (31, 104)], 8)], press=4), Tin(TIN, lines=[([(20, 73), (22, 79)], 5)], press=2, wear=0), Glass("#BFE3F0", disc(15, 56, 17)), Tin(RED, disc(15, 56, 20.5), cut=[disc(15, 56, 15.5)], press=2.6, wear=1.1)]


def people():
    """A couple that waltzes on its little stand."""
    skirt = smooth((62, 50), (76, 50), (84, 66), (98, 84), (103, 96, 1), (90, 99), (72, 100), (54, 99), (44, 95, 1), (54, 78), (60, 64))
    return [Tin(TEAL, disc(56, 104, 50, 6), press=3, wear=1.1, prints=[(SUN, [(12, 105), (100, 105)], 1.6)]), *[Tin(KEY, lines=[(q, 9)], press=4.4) for q in ([(32, 66), (30, 97)], [(42, 66), (44, 97)])], *[Tin(KEY, disc(x, 100, 7, 3.6), press=2.4) for x in (27, 42)],
            Tin(ORANGE, skirt, press=9, wear=.9, prints=[*[(CREAM, smooth((69 + k * 3, 54), (70 + k * 8, 74), (72 + k * 14, 97), closed=False), 2.6) for k in (-1.4, -.45, .5, 1.4)], (KEY, smooth((46, 91), (72, 96), (101, 92), closed=False), 1)]), Tin(ORANGE, smooth((62, 54), (60, 40), (64, 34), (74, 34), (78, 40), (76, 54)), press=5, wear=.5, prints=[(CREAM, [(60, 52), (78, 52)], 3)]), Tin(NAVY, smooth((26, 74), (24, 44), (28, 34), (38, 31), (48, 35), (50, 50), (47, 72), (38, 70)), press=8, prints=[(WHITE, smooth((44, 33), (50, 40), (50, 52), (45, 44))), (KEY, smooth((42, 33), (45, 46), (49, 54), closed=False), 1), (KEY, [(38, 58), (38, 72)], 1)], seam=[[(31, 36), (30, 72)]]),
            Tin(SKIN, lines=[([(74, 40), (62, 44), (48, 40)], 5.4)], press=2.6, wear=.3), Tin(NAVY, lines=[([(33, 40), (46, 50), (62, 50)], 7)], press=3.4, rivets=[(33, 40, 2.2)]), Tin(SKIN, disc(65, 50, 3.8), press=2.4, wear=0),
            Tin("#B97848", disc(38, 18, 12.4, 13), press=9, wear=.3, prints=[(KEY, smooth((24, 20), (24, 8), (38, 2), (50, 6), (50, 11), (40, 11), (34, 16), (31, 24))), (KEY, disc(44.6, 17.4, 1.5)), (KEY, smooth((41, 25), (45, 26), (48, 23.6), closed=False), 1.3)]), Tin("#A9562B", disc(78, 12, 7.4), press=5, wear=.4), Tin(SKIN, disc(69, 23, 11.4, 12), press=8, wear=.3, prints=[("#A9562B", smooth((57, 17), (62, 9), (74, 8), (84, 18), (82, 34), (76, 34), (75, 22), (68, 15))), (KEY, disc(63, 22.4, 1.5)), (RED, smile(62.6, 28, 2.8, 1.4), 1.5)], blush=[(ROSE, 67, 27, 3)])]


def pets():
    """A dachshund on wheels, its body in three rings."""
    ring = lambda l, r: smooth((l, 47), ((l + r) / 2, 44), (r, 47), (r + 3, 62), (r, 78), ((l + r) / 2, 80), (l, 78), (l + 3, 62))
    return [*winder(76, 47, 8, 1.0), Tin(TIN, lines=[([(40, 74), (38, 90)], 4), ([(94, 74), (94, 90)], 4)], press=2, wear=0), Tin(BROWN, lines=[(smooth((103, 54), (112, 48), (114, 34), closed=False), 5.4)], press=2.6),
            *[Tin(BROWN, ring(l, l + 27), press=9, wear=1.1, prints=[(TAN, smooth((l - 2, 71), (l + 14, 73), (l + 31, 71), (l + 31, 84), (l - 2, 84))), (KEY, [(l - 2, 71), (l + 31, 71)], .9)], rivets=[(l + 24.5, 60, 1.8)]) for l in (76, 52, 28)],
            Tin(BROWN, smooth((-2, 46), (2, 38), (14, 35), (21, 22), (34, 16), (47, 22), (52, 38), (50, 58), (38, 64), (28, 56), (18, 54), (4, 54)), press=11, rim=1.2, prints=[(TAN, smooth((-3, 45), (12, 44), (24, 48), (32, 58), (18, 58), (0, 56))), (KEY, smooth((1, 50), (12, 50), (20, 47), closed=False), 1.1), *eye(26, 30, 4.6, (-1.4, .8)), (TAN, smooth((21, 24), (26, 21), (31, 23), closed=False), 2.4)], tabs=[(46, 58, 60)]),
            Tin(KEY, disc(0, 42, 5, 4.4), press=3.4, wear=.4), Tin("#5A2E1D", smooth((36, 20), (46, 22), (53, 38), (54, 56), (46, 66), (37, 58), (34, 40)), press=5, wear=1.2, rivets=[(41, 27, 2.2)]), Tin(RED, lines=[(smooth((27, 57), (36, 68), (48, 72), closed=False), 5)], press=2.4), Tin(SUN, disc(34, 74, 4.6), press=3, wear=.4), *wheel(38, 91, 14, RED, 6), *wheel(94, 91, 14, RED, 6)]


def sleep():
    """A bear asleep in a moon that rocks."""
    out = [(54 + 57 * math.cos(a), 46 + 56 * math.sin(a)) for a in np.linspace(math.radians(-36), math.radians(200), 70)]; (x, y), (u, v) = out[0], out[-1]
    moon = out + [(u + (x - u) * k + 5 * math.sin(math.pi * k), v + (y - v) * k + 52 * math.sin(math.pi * k) ** .72) for k in np.linspace(.004, .996, 70)]
    return [Tin(TEAL, smooth((36, 58), (46, 42), (62, 36), (80, 38), (94, 46), (98, 62), (76, 78), (44, 78)), press=10, wear=.8, prints=[*[(CREAM, smooth((x, 32), (x + 5, 50), (x + 2, 76), closed=False), 3.4) for x in (58, 70, 82)], (KEY, smooth((47, 42), (52, 56), (50, 76), closed=False), 1)]),
            Tin(BROWN, disc(20, 34, 6.6), disc(41, 24, 6.6), press=4, wear=.6), Tin(NAVY, smooth((17, 32), (22, 14), (36, 2), (56, 4), (68, 16), (56, 14), (48, 20), (45, 27), (32, 24)), press=6, prints=[(SUN, smooth((38, 1), (44, 10), (47, 23), closed=False), 3), (SUN, smooth((26, 8), (32, 16), (34, 28), closed=False), 3)]), Tin(CREAM, disc(69, 18, 5), press=4, wear=.4),
            Tin("#A8683A", disc(34, 42, 19, 18), press=12, wear=.6, prints=[(CREAM, disc(33, 50, 9.4, 7.4)), (KEY, disc(33, 46, 3.6, 2.6)), (KEY, [(33, 47), (33, 51)], 1.1), (KEY, smile(33, 51, 3.4, 1.6), 1.2), *[(KEY, smile(x, 40, 4, 2.4), 1.7) for x in (24, 42)]], blush=[(ROSE, 21, 47, 3.6), (ROSE, 46, 46, 3.6)]), Tin(CREAM, lines=[(smooth((17, 29), (30, 24), (46, 26), closed=False), 6)], press=3, wear=.6),
            Tin("#F7DE86", moon, press=12, wear=1.15, blush=[(SUN, 54, 108, 26)], prints=[q for x, y, k in ((42, 86, 6), (62, 92, 4), (84, 76, 5.4), (22, 74, 4)) for q in (("#E3B650", disc(x, y, k, k * .8)), (KEY, smooth((x - k, y + k * .1), (x - k * .6, y - k * .6), (x + k * .2, y - k * .8), closed=False), .9))], tabs=[(100, 58, 290)])]


THINGS = {f.__name__: f for f in (messages, weather, contacts, wallet, car, fitness, scanner, assistant, search, people, pets, sleep)}
JOBS = tuple(THINGS)
STYLE = dict(name="Tin Toys", has=JOBS, draw=draw, halo=.95)

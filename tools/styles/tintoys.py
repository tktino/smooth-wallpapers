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
    def __init__(s, color, *shapes, lines=(), cut=(), prints=(), blush=(), seam=(), tabs=(), rivets=(), rim=0., press=6., dome=1., wear=1., cast=1.3, dull=0., roll=None):
        """shapes, lines, cut: the outline, as in balloons. prints: (color, shape) or (color, points, width); a dark KEY line sits true, the colors slip. blush: (color, x, y, r), sprayed on. seam: lines where one sheet laps over the other. tabs: (x, y, angle). rim: a flat flange around a pressed half. press: how round the edge is, 0 for flat sheet. cast: how far its shadow falls. roll: (x, y, angle of the axis, half its width), sheet bent to a tube."""
        s.color, s.shapes, s.lines, s.cut, s.prints, s.blush, s.seam, s.tabs, s.rivets, s.rim, s.press, s.dome, s.wear, s.cast, s.dull, s.roll = color, [q for p in shapes for q in many(p)], lines, [q for p in cut for q in many(p)], prints, blush, seam, tabs, rivets, rim, press, dome, wear, cast, dull, roll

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
    if s.roll: (x, y), a, w = at(s.roll[:2]), math.radians(s.roll[2]), s.roll[3] * z; q = np.clip(np.abs((xs - x) * math.cos(a) + (ys - y) * math.sin(a)) / w, 0, .97); h = h * .35 + w * .85 * np.sqrt(1 - q ** 2)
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
    """A hand roller: where it has gone over the sheet, the code can be read."""
    bars = ((14, 5), (22, 2.4), (28, 6), (38, 2.4), (43.5, 3.4), (52, 7), (61, 2.4), (67, 5), (75.5, 2.4), (81.5, 5.6), (92, 5))
    return [Tin(WHITE, [(3, 56), (105, 56), (108, 107), (0, 107)], press=1, dome=.5, wear=.4, prints=[(KEY, [(54 + (x - 54) * .98, 62), (54 + (x - 54) * 1.02, 101)], w) for x, w in bars]), Tin(TIN, lines=[([(54, 14), (6, 14), (3, 26), (3, 48)], 4), ([(54, 14), (102, 14), (105, 26), (105, 48)], 4)], press=2, wear=0), Tin(RED, smooth((47, 14), (47, 0), (45, -20), (50, -27), (58, -27), (63, -20), (61, 0), (61, 14)), press=7, prints=[(SUN, [(44, 6), (64, 6)], 3)]),
            Tin(TEAL, rounded(6, 28, 102, 62, 3), press=1.5, roll=(54, 45, 90, 17.5), wear=1.1, prints=[(SUN, [(x, 28), (x, 62)], w) for x, w in ((11, 3), (97, 3))] + [(KEY, [(x, 31), (x, 59)], w * .8) for x, w in bars[1:-1]]), Tin(SUN, disc(3, 45, 4.6), press=3, rivets=[(3, 45, 2)]), Tin(SUN, disc(105, 45, 4.6), press=3, rivets=[(105, 45, 2)])]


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


def phone():
    """A toy telephone."""
    f = [(KEY, disc(54 + 12.6 * math.cos(a), 78 + 12.6 * math.sin(a), 2.5)) for a in np.linspace(math.radians(-215), math.radians(55), 10)]
    return [Tin(TIN, lines=[([(36, 60), (34, 42)], 5), ([(72, 60), (74, 42)], 5)], press=2.4, wear=0), Tin(RED, smooth((8, 106, 1), (13, 84), (28, 64), (40, 54), (68, 54), (80, 64), (95, 84), (100, 106, 1)), press=10, prints=[(SUN, [(12, 101), (96, 101)], 2.4)], tabs=[(88, 96, 0)]), Tin(CREAM, disc(54, 78, 19), press=3, dome=.7, prints=[*f, *pic(SUN, disc(54, 78, 7), 1.2)], rivets=[(54, 78, 2.4)]),
            Tin(NAVY, smooth((-1, 40), (0, 26), (12, 15), (34, 11), (54, 10), (74, 11), (96, 15), (108, 26), (109, 40), (104, 46), (88, 46), (84, 38), (84, 28), (70, 23), (54, 22), (38, 23), (24, 28), (24, 38), (20, 46), (4, 46)), press=6, wear=1.2, prints=[(SUN, [(0, 39), (23, 39)], 2.4), (SUN, [(85, 39), (108, 39)], 2.4)])]


def mail():
    """A letter box on its foot, the letter half in."""
    f = lambda q: moved(q, 54, 30, 1, -9)
    return [Tin(TIN, lines=[([(54, 76), (54, 102)], 9)], press=4, wear=0), Tin(LEAF, disc(54, 102, 30, 6), press=3), Tin(RED, smooth((18, 88, 1), (18, 34), (24, 18), (40, 9), (54, 7), (68, 9), (84, 18), (90, 34), (90, 88, 1)), press=9, rim=1.4, wear=1.15, prints=[*pic("#4A2632", rounded(27, 34, 81, 44, 3), 1.2), *pic(CREAM, rounded(36, 58, 72, 78, 2), 1.2), *[(NAVY, [(41, y), (x, y)], 1.8) for y, x in ((64, 67), (68.5, 67), (73, 58))]], tabs=[(25, 80, 0), (83, 80, 0)]),
            Tin(CREAM, [*f([(-23, -26), (23, -26)]), (77, 42), (31, 42)], press=1, dome=.5, wear=.4, prints=[(KEY, f([(-22, -25), (0, -4), (22, -25)]), 1.2), (RED, f(disc(0, -5, 4)))]), Tin(SUN, rounded(24, 40, 84, 49, 2.5), press=3, rivets=[(29, 44.5, 1.7), (79, 44.5, 1.7)])]


def camera():
    """A folding camera, its bellows drawn out."""
    sq = lambda r: rounded(54 - r, 60 - r, 54 + r, 60 + r, 4)
    return [Tin(TIN, rounded(38, 12, 70, 30, 2), press=3, wear=0, prints=[*pic(SKY, rounded(45, 16, 63, 25, 1.5), 1.2)]), Tin(RED, disc(90, 24, 7, 4.4), press=3), Tin(BROWN, rounded(1, 26, 107, 96, 8), press=5, wear=1.25, prints=[(SUN, rounded(5, 30, 103, 92, 5) + rounded(5, 30, 103, 92, 5)[:1], 1.6)], tabs=[(12, 84, 0), (96, 84, 0)]),
            *[Tin(c, sq(r), press=2.2, wear=.5, cast=1.6) for r, c in ((30, KEY), (27, "#A63A33"), (24, KEY), (21, "#A63A33"))], Tin(TIN, sq(18), press=2, wear=0, rivets=[(54 + a * 14, 60 + b * 14, 1.7) for a in (-1, 1) for b in (-1, 1)]), Tin(KEY, disc(54, 60, 14), press=4, wear=.3), Glass(SKY, disc(54, 60, 9.4)), Tin(SUN, disc(54, 60, 11.6), cut=[disc(54, 60, 8.4)], press=1.6, wear=.3, cast=0)]


def photos():
    """A kaleidoscope: turn it, and a new picture falls together."""
    X, Y, R = 37, 71, 30; f = lambda q: moved(q, X, Y, 1, 45); at = lambda r, a: (X + r * math.cos(a), Y + r * math.sin(a)); tau = math.tau; p = []
    for k in range(6): a = k * tau / 6 + .26; p += [(RED, [at(5, a - .5), at(23, a - .34), at(26, a), at(23, a + .34), at(5, a + .5)]), (SUN, [at(8, a), at(17, a - .2), at(22, a), at(17, a + .2)]), (TEAL, [at(26, a + .24), at(12, a + tau / 12), at(26, a + tau / 6 - .24)]), (KEY, [at(3, a + tau / 12), at(25, a + tau / 12)], .9)]
    return [Tin(KEY, disc(98, 10, 9, 9), press=4), Tin(NAVY, f([(-23, -4), (-13, -82), (13, -82), (23, -4)]), press=1.2, roll=(37, 71, 45, 21), prints=[(q, f([(-30, y), (30, y)]), w) for q, y, w in ((SUN, -76, 4), (RED, -58, 9), (CREAM, -52, 1.6), (CREAM, -64, 1.6), (SUN, -36, 4))]), Tin(SUN, disc(X, Y, R + 5), press=4, wear=1.2), Tin(CREAM, disc(X, Y, R), press=1, wear=0, cast=0, dome=.4, prints=[*p, *pic(WHITE, disc(X, Y, 5), 1), (KEY, disc(X, Y, R - .6) + disc(X, Y, R - .6)[:1], 1.4)])]


def maps():
    """A country of tin, with a road that loops through it."""
    road = smooth((14, 78), (24, 62), (44, 66), (54, 80), (72, 88), (92, 78), (90, 62), (72, 60), (58, 72), (44, 90), (24, 92)); hill = lambda x, y, w, h, c: Tin(c, smooth((x - w, y, 1), (x - w * .8, y - h * .55), (x, y - h), (x + w * .8, y - h * .55), (x + w, y, 1)), press=12, wear=.9)
    return [Tin(NAVY, smooth((2, 78), (10, 54), (34, 44), (54, 42), (78, 44), (100, 54), (107, 78), (98, 98), (74, 107), (54, 108), (32, 107), (10, 99)), press=3), Tin("#63A85A", smooth((4, 74), (12, 52), (34, 42), (54, 40), (78, 42), (98, 52), (105, 74), (96, 94), (74, 102), (54, 103), (32, 102), (12, 94)), press=4, wear=1.1, prints=[(KEY, road + road[:1], 13), (CREAM, road + road[:1], 11), *pic(SKY, smooth((24, 78), (32, 74), (39, 79), (32, 84)), 1.1)]), hill(30, 54, 24, 36, LEAF), hill(73, 52, 28, 48, "#2F7A4C"), Tin(KEY, smooth((66, 56, 1), (66, 48), (73, 42), (80, 48), (80, 56, 1)), press=0, wear=0, cast=0), Tin(SUN, lines=[(smooth((65, 55), (65.4, 47), (73, 40.4), (80.6, 47), (81, 55), closed=False), 3)], press=1.4, wear=.4),
            Tin(RED, smooth((44, 78), (47, 74), (51, 73), (53, 68), (62, 68), (65, 74), (70, 76), (70, 82), (44, 82)), press=3, wear=.3, prints=[(SKY, [(54, 70), (61, 70), (62, 74), (52.6, 74)])]), Tin(KEY, disc(50, 83, 3.6), press=1.6, wear=0), Tin(KEY, disc(65, 83, 3.6), press=1.6, wear=0)]


def calendar():
    """Two number drums in a stand."""
    three = smooth((21, 38), (27, 30), (36, 29), (44, 35), (42, 45), (32, 50, 1), (43, 55), (46, 65), (39, 74), (27, 74), (20, 66), closed=False); drum = lambda l, r, q: Tin(CREAM, rounded(l, 18, r, 86, 2), press=1.2, roll=((l + r) / 2, 50, 90, 50), wear=.8, prints=[*q, (SUN, [(l + 2.4, 18), (l + 2.4, 86)], 2.6), (SUN, [(r - 2.4, 18), (r - 2.4, 86)], 2.6)])
    return [Tin(TIN, lines=[([(-2, 52), (110, 52)], 4)], press=2, wear=0), drum(11, 53, [(RED, three, 8.4)]), drum(55, 97, [(RED, [(68, 38), (78, 30), (78, 75)], 8.4)]), *[Tin(NAVY, [(x - 5, 28), (x + 5, 28), (x + 8, 102), (x - 8, 102)], press=2.6, wear=1.2, rivets=[(x, 52, 2.8)]) for x in (6, 102)], *[Tin(SUN, disc(x, 52, 5, 8), press=3) for x in (-4, 112)], Tin(NAVY, rounded(-6, 94, 114, 108, 4), press=4, prints=[(SUN, [(0, 103), (108, 103)], 2)], tabs=[(28, 99, 0), (80, 99, 0)])]


def clock():
    """An alarm clock with two bells."""
    X, Y = 54, 62; at = lambda r, a: (X + r * math.sin(math.radians(a)), Y - r * math.cos(math.radians(a)))
    return [*[Tin(KEY, lines=[(q, 7)], press=3) for q in ([(32, 90), (22, 106)], [(76, 90), (86, 106)])], Tin(TIN, lines=[(smooth((34, 16), (42, 2), (54, -2), (66, 2), (74, 16), closed=False), 4)], press=2, wear=0), Tin(TIN, lines=[([(54, 26), (54, 10)], 3)], press=1.4, wear=0), Tin(KEY, disc(54, 9, 5, 4), press=2.6, wear=.3), *[Tin(SUN, moved(smooth((-19, 3, 1), (-16, -9), (0, -16), (16, -9), (19, 3, 1)), 54 + s * 27, 25, 1, s * 32), press=9, rivets=[(54 + s * 34, 13, 2)]) for s in (-1, 1)],
            Tin(TEAL, disc(X, Y, 40), press=6, wear=1.15), Tin(CREAM, disc(X, Y, 31.5), press=1, dome=.4, wear=.3, prints=[(KEY, disc(X, Y, 31) + disc(X, Y, 31)[:1], 1.4), *[(KEY, [at(24 if i % 3 else 21, i * 30), at(27.6, i * 30)], 2 if i % 3 else 3.6) for i in range(12)], (RED, [at(0, 0), at(15, 130)], 2.2)]), Tin(KEY, lines=[([(X, Y), at(14, 305)], 4.4)], press=1.4, wear=0, cast=.8), Tin(KEY, lines=[([(X, Y), at(22, 50)], 3.4)], press=1.2, wear=0, cast=.8, rivets=[(X, Y, 2.6)])]


def music():
    """A tin drum with two sticks."""
    arc = lambda y, a=45, b=13: [(54 + a * math.cos(q), y + b * math.sin(q)) for q in np.linspace(0, math.pi, 30)]; low, top = arc(88), arc(48); cord = [(54 - 43 * math.cos(math.pi * i / 8), (52 if i % 2 else 85) + 13 * math.sin(math.pi * i / 8)) for i in range(9)]
    return [Tin(RED, [(9, 48), *top[::-1], (99, 48), *low], press=.8, roll=(54, 70, 0, 46), prints=[(CREAM, cord, 2.6)]), Tin(NAVY, lines=[(low, 7.5)], press=3.6, wear=1.2, prints=[(SUN, low, 1.8)]), Tin(NAVY, disc(54, 47, 49, 16.6), press=4, wear=1.2), Tin(CREAM, disc(54, 45.6, 44, 13), press=.8, dome=.4, wear=.4, prints=[(KEY, disc(54, 45.6, 43.6, 12.6) + disc(54, 45.6, 43.6, 12.6)[:1], 1)]),
            *[Tin(TAN, lines=[([(a, b), (c, d)], 4.6)], press=2.3, wear=.4) for a, b, c, d in ((40, 44, 88, 4), (66, 47, 14, 10))], *[Tin(SUN, disc(x, y, 6, 5), press=4, wear=.3) for x, y in ((39, 44), (68, 48))]]


def video():
    """A film projector with two reels."""
    def reel(x, y, r, c): hole = [disc(x + r * .56 * math.cos(a), y + r * .56 * math.sin(a), r * .23) for a in np.arange(5) * math.tau / 5 - .3]; return [Tin(KEY, disc(x, y, r * .84), press=1, wear=0), Tin(c, disc(x, y, r), cut=hole, press=2.4, wear=1.1, rivets=[(x, y, r * .13)])]
    return [Tin(KEY, lines=[([(26, 50), (40, 60)], 4), ([(92, 42), (80, 62)], 4)], press=1, wear=0), *reel(30, 28, 24, RED), *reel(80, 24, 24, RED), *[Tin(KEY, lines=[(q, 6)], press=3) for q in ([(40, 90), (30, 106)], [(82, 90), (92, 106)])], Tin(TIN, [(4, 58), (24, 62), (24, 80), (4, 84)], press=1, roll=(14, 71, 90, 13), wear=0), Glass(SUN, disc(3.4, 71, 3.6, 13)), Tin(LEAF, rounded(22, 48, 92, 96, 6), press=6, wear=1.15, prints=[*[(KEY, [(56, y), (78, y)], 2) for y in (62, 68, 74)], *pic(SUN, disc(40, 72, 9), 1.2), (CREAM, [(27, 90), (87, 90)], 2)], tabs=[(84, 84, 0)]), Tin(TIN, lines=[([(92, 74), (104, 74), (104, 88)], 3.4)], press=1.6, wear=0), Tin(RED, disc(104, 91, 4.6, 5.4), press=3)]


def browser():
    """A globe on its foot."""
    f = lambda q: moved(q, 54, 46, 1, 18); X, Y, R = 0, 0, 36
    land = [smooth((-20, -26), (-6, -31), (2, -24), (-3, -17), (-10, -15), (-12, -6), (-4, 0), (4, 8), (0, 20), (-6, 29), (-11, 18), (-16, 6), (-24, -6), (-28, -16)), smooth((14, -28), (24, -24), (32, -12), (34, 4), (28, 8), (24, -2), (17, -4), (12, -12), (10, -20)), smooth((18, 14), (27, 13), (25, 23), (17, 25))]
    return [Tin(TIN, lines=[([(54, 86), (54, 98)], 7)], press=3.4, wear=0), Tin(RED, smooth((28, 107, 1), (34, 99), (46, 94), (62, 94), (74, 99), (80, 107, 1)), press=5, wear=1.2, prints=[(SUN, [(32, 103), (76, 103)], 2)]), Tin(SUN, lines=[([(54 + 44 * math.cos(a), 46 + 44 * math.sin(a)) for a in np.linspace(math.radians(-72), math.radians(108), 50)], 5)], press=2.4, wear=1.1), Tin(TIN, lines=[(f([(0, -45), (0, 45)]), 3.4)], press=1.6, wear=0),
            Tin("#5AA9D6", disc(54, 46, 36), press=36, dome=.8, prints=[*[(WHITE, f([(-36 * math.cos(math.radians(a)), 36 * math.sin(math.radians(a))), (0, 36 * math.sin(math.radians(a)) + 3), (36 * math.cos(math.radians(a)), 36 * math.sin(math.radians(a)))]), .9) for a in (-35, 0, 35)], *[k for q in land for k in pic("#5FAE55", f(q), 1)]], seam=[f([(-36, 1), (-18, 3.4), (0, 4.4), (18, 3.4), (36, 1)])])]


def files():
    """A cabinet with one drawer out."""
    face = lambda y, l=18, r=90, h=26, c=TEAL, k=1.: Tin(c, rounded(l, y, r, y + h, 2), press=2.6, wear=1.1, prints=[*pic(CREAM, rounded(54 - 11 * k, y + 4, 54 + 11 * k, y + 11, 1), 1)], cast=1)
    return [*[Tin(KEY, rounded(x - 6, 98, x + 6, 108, 2), press=2.4) for x in (24, 84)], Tin(TEAL, rounded(12, 0, 96, 102, 4), press=3, wear=1.3), face(6), Tin(TIN, lines=[([(45, 25), (63, 25)], 3)], press=1.4, wear=0), face(69), Tin(TIN, lines=[([(45, 88), (63, 88)], 3)], press=1.4, wear=0), Tin(KEY, [(18, 34), (90, 34), (90, 60), (18, 60)], press=0, wear=0, cast=0),
            *[Tin(c, [(a, 60), (a, y), (b, y), (b + 4, y + 5), (96, y + 5), (96, 60)] if a < 40 else [(12, 60), (12, y + 5), (a - 4, y + 5), (a, y), (b, y), (b + 4, y + 5), (96, y + 5), (96, 60)], press=.6, wear=.5, cast=.8) for c, a, b, y in ((ROSE, 62, 82, 30), (SUN, 38, 58, 35), (CREAM, 12, 32, 40))], face(49, 5, 103, 34, RED, 1.35), Tin(TIN, lines=[([(42, 74), (66, 74)], 4)], press=1.8, wear=0)]


def gear(x, y, r, n, color, turn=0., hub=.18, arms=4):
    """A stamped wheel with teeth and open arms."""
    o = [(x + q * math.cos(math.tau * (i + d) / n + turn), y + q * math.sin(math.tau * (i + d) / n + turn)) for i in range(n) for d, q in ((-.30, r * .88), (-.18, r * 1.04), (.18, r * 1.04), (.30, r * .88))]; cut = []
    for k in range(arms): a, b = math.tau * k / arms + turn + .22, math.tau * (k + 1) / arms + turn - .22; w = np.linspace(a, b, 12); cut.append([(x + r * .68 * math.cos(v), y + r * .68 * math.sin(v)) for v in w] + [(x + r * .32 * math.cos(v), y + r * .32 * math.sin(v)) for v in w[::-1][2:-2]])
    return Tin(color, o, cut=cut, press=1.6, wear=.4, rivets=[(x, y, r * hub)])


def settings():
    """The clockwork, taken out of its toy."""
    coil = [(38 + (4 + 19 * k) * math.cos(k * 26), 66 + (4 + 19 * k) * math.sin(k * 26)) for k in np.linspace(0, 1, 170)]
    return [*winder(38, 38, 0, 1.2), Tin(TEAL, smooth((6, 42), (14, 32), (62, 32), (70, 42), (70, 60), (84, 70), (84, 98), (74, 106), (16, 106), (6, 96)), press=3, wear=1.2, rivets=[(13, 41, 2.6), (13, 98, 2.6), (63, 40, 2.6)]), Tin(RED, disc(38, 66, 27), press=2.4), Tin(KEY, disc(38, 66, 23.6), press=0, wear=0, cast=0), Tin(TIN, lines=[(coil, 1.7)], press=.8, wear=0, cast=.6, rivets=[(38, 66, 4)]), gear(84, 48, 27, 18, SUN, .1), gear(74, 91, 17, 12, ORANGE, .2, .2, 3), gear(84, 48, 9, 8, TIN, 0, .3, 0)]


def store():
    """A toy cash register: a price has come up in the window."""
    keys = [Tin(KEY if (i + j) % 4 else RED, disc(30 + i * 12 + j * 1.2 * (i - 2), 60 + j * 10, 4.4, 3.8), press=2.4, wear=.3, cast=1) for j in range(2) for i in range(5)]
    return [Tin(TIN, lines=[([(92, 66), (106, 66), (106, 48)], 4)], press=2, wear=0), Tin(SUN, disc(106, 44, 4.6, 6), press=3.4, wear=.4), Tin(LEAF, rounded(21, 0, 87, 34, 5), press=4, wear=1.25), Tin(KEY, rounded(27, 6, 81, 28, 2), press=0, wear=0, cast=0), *[Tin(CREAM, rounded(x, 8, x + 20, 30, 1), press=.8, wear=.3, prints=[(RED, q, 3)]) for x, q in ((32, smooth((37, 15), (41, 11.4), (46, 14), (45, 19), (37, 26, 1), (48, 26), closed=False)), (56, smooth((71, 11.6, 1), (63, 11.6, 1), (62, 18, 1), (68, 17), (71, 21), (68, 26), (61, 25), closed=False)))], Tin(TIN, [(22, 29), (86, 29), (86, 34), (22, 34)], press=1.2, wear=0),
            Tin(LEAF, smooth((8, 84, 1), (12, 66), (22, 44), (28, 32), (80, 32), (86, 44), (96, 66), (100, 84, 1)), press=8, wear=1.15, prints=[(SUN, smooth((14, 78), (18, 64), (27, 48), (81, 48), (90, 64), (94, 78), closed=False), 1.8)]), *keys, Tin(BROWN, rounded(3, 80, 105, 104, 3), press=4, wear=1.3, prints=[(SUN, rounded(8, 84, 100, 100, 2) + rounded(8, 84, 100, 100, 2)[:1], 1.5)], rivets=[(54, 92, 4)])]


def notes():
    """A pencil box, its lid pushed open."""
    f = lambda q: moved(q, 54, 54, 1, -24)
    def pencil(y, c): return [Tin(c, f([(-52, y - 6), (18, y - 6), (18, y + 6), (-52, y + 6)]), press=1, roll=(*f([(0, y)])[0], 66, 6.4), wear=.5), Tin(TAN, f([(-51, y - 6), (-51, y + 6), (-65, y)]), press=1.4, wear=0, cast=0, prints=[(KEY, f([(-59, y - 4), (-59, y + 4), (-68, y)]))])]
    return [Tin(NAVY, f(rounded(-58, -27, 60, 27, 5)), press=4, wear=1.2), Tin(KEY, f(rounded(-53, -22, 56, 22, 3)), press=0, wear=0, cast=0), *[k for y, c in ((-14.4, SUN), (0, RED), (14.4, LEAF)) for k in pencil(y, c)], Tin(RED, f(rounded(4, -29, 78, 29, 4)), press=3, wear=1.3, cast=2, prints=[(SUN, f(rounded(9, -24, 73, 24, 3) + rounded(9, -24, 73, 24, 3)[:1]), 1.6), *pic(CREAM, f(rounded(22, -12, 60, 12, 2)), 1.2), *[(NAVY, f([(28, y), (x, y)]), 1.8) for y, x in ((-5, 54), (1, 54), (7, 44))]])]


def calculator():
    """A counting frame."""
    rows = ((RED, 2, 5), (SUN, 4, 3), (TEAL, 1, 6), (ORANGE, 5, 2), (NAVY, 3, 4)); o = []
    for i, (c, a, b) in enumerate(rows): y = 21 + i * 14.5; o += [Tin(TIN, lines=[([(12, y), (96, y)], 1.8)], press=.9, wear=0)] + [Tin(c, disc(x, y, 4.5, 6.4), press=4.2, wear=.3, cast=1) for x in [19 + k * 8.6 for k in range(a)] + [89 - k * 8.6 for k in range(b)]]
    return [*o, Tin(LEAF, rounded(2, 2, 106, 96, 7), cut=[rounded(13, 13, 95, 87, 3)], press=4, wear=1.3, prints=[(SUN, rounded(7, 7, 101, 91, 5) + rounded(7, 7, 101, 91, 5)[:1], 1.5)]), *[Tin(RED, smooth((x - 12, 106, 1), (x - 8, 96), (x, 92), (x + 8, 96), (x + 12, 106, 1)), press=3) for x in (18, 90)]]


def games():
    """A humming top."""
    f = lambda q: moved(q, 54, 58, 1, 13); b = smooth((-52, 2), (-44, -10), (-24, -20), (0, -23), (24, -20), (44, -10), (52, 2), (44, 13), (26, 26), (8, 37), (0, 40), (-8, 37), (-26, 26), (-44, 13)); band = lambda y, w, k: f([(w * math.sin(q), y + k * math.cos(q)) for q in np.linspace(-1.5, 1.5, 24)])
    return [Tin(TIN, f([(-4, 34), (4, 34), (1.4, 50), (-1.4, 50)]), press=2, wear=0), Tin(TIN, lines=[(f([(0, -20), (0, -50)]), 5)], press=2.5, wear=0), Tin(RED, f(smooth((-10, -48), (-9, -56), (0, -60), (9, -56), (10, -48), (4, -44), (-4, -44))), press=6, wear=.8), Tin(SUN, f(smooth((-15, -19), (-8, -28), (0, -30), (8, -28), (15, -19))), press=4),
            Tin(RED, f(b), press=26, wear=1.1, prints=[(NAVY, band(-3, 52, 9), 11), (CREAM, band(-10.4, 50, 9), 2.2), (CREAM, band(4.6, 53, 9), 2.2), *[(SUN, f(disc(48 * math.sin(q), -3 + 9 * math.cos(q), 4.2 * math.cos(q) + .8, 4.2))) for q in np.linspace(-1.25, 1.25, 7)], (SUN, band(17, 34, 7), 5), (TEAL, band(-19, 25, 6), 4)], seam=[band(1, 53, 9)])]


def health():
    """A doctor's bag."""
    heart = smooth((54, 92, 1), (38, 79), (34, 68), (40, 60), (48, 60), (54, 67, 1), (60, 60), (68, 60), (74, 68), (70, 79))
    return [Tin(BROWN, lines=[(smooth((36, 30), (36, 10), (44, 3), (64, 3), (72, 10), (72, 30), closed=False), 7)], press=3.4, wear=1.2), Tin(TAN, smooth((22, 32, 1), (86, 32, 1), (94, 48), (104, 72), (105, 94), (98, 104), (54, 106), (10, 104), (3, 94), (4, 72), (14, 48)), press=11, wear=1.15, prints=[(BROWN, smooth((14, 48), (4, 72), (3, 94), (10, 104), (20, 104), (16, 76), (24, 48))), (BROWN, smooth((94, 48), (104, 72), (105, 94), (98, 104), (88, 104), (92, 76), (84, 48))), *pic(CREAM, disc(54, 75, 25), 1.4), *pic(RED, heart, 1.4)]),
            Tin(SUN, rounded(18, 26, 90, 38, 4), press=4, wear=1.2, rivets=[(24, 32, 2), (84, 32, 2)]), Tin(TIN, rounded(46, 24, 62, 46, 3), press=3, wear=0, prints=[(KEY, disc(54, 36, 2.6)), (KEY, [(54, 36), (54, 41)], 2)])]


def bank():
    """A money box: the house with columns takes the coin through its roof."""
    return [Tin(SUN, disc(54, 12, 14), press=2.6, dome=.7, wear=.6, prints=[(KEY, disc(54, 12, 10.4) + disc(54, 12, 10.4)[:1], 1.1)]), Tin(CREAM, [(12, 42), (96, 42), (96, 92), (12, 92)], press=2, wear=.6, prints=[*pic(LEAF, [(45, 92), (45, 60), (63, 60), (63, 92)], 1.3), (KEY, [(54, 60), (54, 92)], 1), *[k for x in (31, 77) for k in pic(NAVY, [(x - 5, 58), (x + 5, 58), (x + 5, 74), (x - 5, 74)], 1.1)]]),
            Tin(NAVY, [(54, 16), (104, 40), (104, 48), (4, 48), (4, 40)], press=3.4, wear=1.3, prints=[(SUN, [(54, 22), (95, 42), (13, 42), (54, 22)], 1.8)]), Tin(KEY, lines=[([(38, 23.4), (70, 23.4)], 3.2)], press=0, wear=0, cast=0), *[Tin(WHITE, [(x - 5, 48), (x + 5, 48), (x + 5, 92), (x - 5, 92)], press=.8, roll=(x, 70, 0, 5.4), wear=.5) for x in (16, 39, 69, 92)], Tin(RED, [(6, 90), (102, 90), (102, 98), (6, 98)], press=2.4, wear=1.2), Tin(RED, [(-1, 97), (109, 97), (109, 106), (-1, 106)], press=2.6, wear=1.3, tabs=[(20, 104, 0), (88, 104, 0)])]


def shopping():
    """A tin basket, printed as if woven, full to the brim."""
    b = smooth((4, 56, 1), (104, 56, 1), (97, 82), (90, 104, 1), (18, 104, 1), (11, 82)); weave = [(BROWN, rounded(8 + i * 12 + (j % 2) * 6, 66 + j * 9, 14 + i * 12 + (j % 2) * 6, 71 + j * 9, 1.4)) for j in range(4) for i in range(8)]
    return [Tin(RED, lines=[(smooth((12, 58), (16, 24), (34, 4), (54, 0), (74, 4), (92, 24), (96, 58), closed=False), 6.4)], press=3.2, wear=1.2), Tin(WHITE, smooth((62, 60, 1), (62, 36), (67, 30), (67, 14, 1), (76, 14, 1), (76, 30), (81, 36), (81, 60, 1)), press=6, wear=.6, prints=[*pic(SKY, [(60, 40), (84, 40), (84, 49), (60, 49)], 1)]), Tin(TEAL, rounded(66.4, 10, 76.6, 17, 1.4), press=2, wear=.4), Tin("#D99A4E", moved(smooth((-8, -28), (-3, -33), (4, -32), (9, -26), (10, 24), (-9, 24)), 24, 48, 1, -14), press=7, wear=.5, prints=[(CREAM, moved([(-6, y + 4), (7, y - 3)], 24, 48, 1, -14), 2) for y in (-20, -11, -2)]), Tin(RED, disc(46, 46, 14), press=12, wear=.6), Tin(LEAF, smooth((46, 33, 1), (50, 24), (59, 23), (55, 31)), press=1.6, wear=.3),
            Tin(TAN, b, press=5, wear=1.15, prints=weave), Tin(SUN, rounded(1, 52, 107, 63, 4), press=4, wear=1.2, rivets=[(12, 57.5, 2.4), (96, 57.5, 2.4)])]


def food():
    """An ice cream cart with a sunshade."""
    shade = smooth((4, 30, 1), (14, 13), (34, 3), (54, 0), (74, 3), (94, 13), (104, 30, 1)); cone = lambda x: [Tin(TAN, [(x - 8, 60), (x + 8, 60), (x, 84)], press=2.4, wear=.4, cast=1), Tin(ROSE if x < 54 else CREAM, disc(x, 55, 10, 9), press=7, wear=.3, cast=1)]
    return [Tin(TIN, lines=[([(54, 20), (54, 62)], 3.4)], press=1.7, wear=0), Tin(TIN, lines=[([(94, 62), (108, 54)], 3.4)], press=1.7, wear=0), Tin(CREAM, shade, press=8, wear=1.1, prints=[(RED, smooth((54, 0, 1), (54 + a * .7, 12), (54 + a, 32, 1), (54 + b, 32, 1), (54 + b * .7, 12))) for a, b in ((-51, -31), (-10, 10), (31, 51))]), *[Tin((RED, CREAM)[i % 2], smooth((4 + i * 20, 28, 1), (24 + i * 20, 28, 1), (22 + i * 20, 35), (14 + i * 20, 38), (6 + i * 20, 35)), press=2.4, wear=.8, cast=.8) for i in range(5)],
            Tin(TEAL, rounded(8, 58, 98, 90, 4), press=4, wear=1.2, prints=[(CREAM, [(12, 85), (94, 85)], 2)]), *cone(38), *cone(66), *wheel(24, 93, 13, RED, 6), *wheel(82, 93, 13, RED, 6)]


def flights():
    """A biplane."""
    b = smooth((6, 58), (10, 46), (24, 42), (42, 42), (62, 45), (86, 48), (106, 50), (107, 58), (84, 66), (56, 74), (26, 76), (10, 70))
    return [Tin(TIN, lines=[([(34, 72), (30, 92)], 3.4), ([(48, 72), (40, 92)], 3.4)], press=1.7, wear=0), Tin(SUN, smooth((86, 52, 1), (94, 30), (102, 24), (108, 27), (107, 54, 1)), press=2.4, wear=1.2, prints=[(RED, [(96, 26), (110, 46)], 4)]), Tin(SKIN, disc(55, 38, 7), press=5, wear=.3, prints=[(BROWN, smooth((47, 40), (47, 31), (55, 29), (63, 32), (63, 45), (58, 43), (57, 35)))]), Tin(TIN, lines=[([(26, 24), (30, 60)], 2.4), ([(44, 24), (48, 60)], 2.4)], press=1.2, wear=0),
            Tin("#4C9CCB", b, press=12, rim=1.3, wear=1.1, prints=[*pic(CREAM, smooth((4, 58), (30, 56), (70, 56), (108, 54), (70, 62), (30, 64), (6, 63)), 1)], tabs=[(76, 60, 90)]), Tin(RED, smooth((8, 24), (12, 18), (62, 14), (68, 18), (64, 24), (12, 29)), press=3, wear=1.3, prints=[(SUN, [(12, 23), (64, 18.6)], 1.8)]), Tin(RED, smooth((10, 72), (14, 65), (64, 60), (70, 64), (66, 71), (14, 77)), press=3, wear=1.3, prints=[(SUN, [(14, 70.5), (66, 65)], 1.8)]), Tin(TIN, disc(5, 58, 4.4, 9), press=4, wear=0), Tin(SUN, smooth((2, 58), (5, 48), (3, 34), (-1, 30), (-5, 35), (-3, 48), (0, 58), (-3, 68), (-5, 81), (-1, 86), (3, 82), (5, 68)), press=2.4, wear=.8, rivets=[(1, 58, 2.6)]), *wheel(35, 95, 11, NAVY, 0)]


def travel():
    """A steamship with two funnels."""
    hull = smooth((-2, 62, 1), (110, 56, 1), (104, 74), (98, 96, 1), (14, 98, 1), (4, 80)); fun = lambda x: Tin(RED, [(x - 8, 40), (x - 6, 8), (x + 9, 7), (x + 9, 40)], press=1, roll=(x + 1, 24, 3, 9), wear=.9, prints=[(KEY, [(x - 10, 9), (x + 12, 8)], 9), (CREAM, [(x - 10, 20), (x + 12, 19)], 5)])
    return [Tin(TIN, lines=[([(12, 62), (14, 14)], 2.6), ([(98, 60), (95, 16)], 2.6)], press=1.3, wear=0), Tin(SUN, [(13, 13), (0, 18), (13, 24)], press=.8, wear=.4), fun(42), fun(68), Tin(CREAM, rounded(24, 36, 90, 52, 3), press=3, wear=.9, prints=[*[k for i in range(6) for k in pic(NAVY, rounded(29 + i * 10, 40, 35 + i * 10, 46, 1), .8)]]), Tin(CREAM, rounded(14, 48, 98, 66, 3), press=3, wear=.9, prints=[(TAN, [(14, 51), (98, 51)], 2.4)]),
            Tin(NAVY, hull, press=8, rim=1.2, wear=1.15, prints=[(RED, [(0, 86), (108, 84), (108, 104), (0, 104)]), (WHITE, [(0, 85.4), (108, 83.4)], 2.2), *[k for i in range(7) for k in ((SUN, disc(20 + i * 12, 72.6 - i * .4, 3.2)), (KEY, disc(20 + i * 12, 72.6 - i * .4, 3.2) + disc(20 + i * 12, 72.6 - i * .4, 3.2)[:1], .9))]], tabs=[(97, 78, 100)])]


def train():
    """A steam engine, wound up from the side."""
    return [*winder(98, 62, 90, .8), Tin(KEY, [(18, 42), (15, 20), (10, 10), (32, 10), (27, 20), (26, 42)], press=4, wear=1.1, prints=[(RED, [(6, 13), (36, 13)], 4)]), Tin(SUN, smooth((44, 42, 1), (44, 30), (51, 24), (58, 30), (58, 42, 1)), press=6, wear=.6), Tin(LEAF, rounded(6, 36, 74, 74, 5), press=1.6, roll=(40, 55, 90, 20), wear=1.15, prints=[(SUN, [(x, 34), (x, 76)], 2.4) for x in (22, 42, 60)]), Tin(KEY, rounded(1, 38, 10, 72, 3), press=3, wear=.6),
            Tin(RED, [(66, 22), (102, 22), (102, 82), (66, 82)], press=3, wear=1.2, prints=[*pic("#4A2632", rounded(73, 30, 95, 50, 2), 1.2), (SUN, rounded(72, 57, 96, 76, 2) + rounded(72, 57, 96, 76, 2)[:1], 1.4)]), Tin(KEY, smooth((60, 24, 1), (62, 16), (84, 12), (106, 16), (108, 24, 1)), press=4, wear=1.2), Tin(RED, [(8, 74), (104, 74), (104, 83), (8, 83)], press=2.4, wear=1.2), Tin(KEY, [(8, 78), (14, 78), (10, 100), (-5, 100)], press=2, wear=.8), *wheel(30, 90, 13, SUN, 6), *wheel(56, 90, 13, SUN, 6), *wheel(86, 86, 18, SUN, 8), Tin(TIN, lines=[([(30, 95), (56, 95), (86, 94)], 3.4)], press=1.7, wear=0, rivets=[(30, 95, 2), (56, 95, 2), (86, 94, 2)])]


def news():
    """A herald's trumpet with its banner."""
    f = lambda q: moved(q, 54, 40, 1, -16); brass = "#E9AE36"
    return [Tin(RED, f([(-12, 2), (40, 2), (40, 62), (14, 50), (-12, 62)]), press=2, dome=.6, wear=1.2, prints=[(CREAM, f([(-7, 2), (-7, 53), (14, 43.4), (35, 53), (35, 2)]), 2), (SUN, f(star(14, 23, 13, 7.6, 12))), (KEY, f(star(14, 23, 13, 7.6, 12) + star(14, 23, 13, 7.6, 12)[:1]), 1), *pic(CREAM, f(disc(14, 23, 4.6)), .9)]),
            Tin(brass, f(smooth((-60, -22), (-54, -20), (-44, -9), (-26, -4), (0, -3, 1), (52, -3, 1), (52, 3, 1), (0, 3, 1), (-26, 4), (-44, 9), (-54, 20), (-60, 22))), press=9, wear=.8), Tin("#8C5A1E", f(disc(-59, 0, 5, 22)), press=0, wear=0, cast=0), Tin(brass, f(disc(-59, 0, 6.6, 24)), cut=[f(disc(-59.4, 0, 3.8, 20))], press=1.6, wear=.6), *[Tin(NAVY, f([(x - 3, -5.4), (x + 3, -5.4), (x + 3, 5.4), (x - 3, 5.4)]), press=2.4, wear=.6) for x in (-10, 38)], Tin(TIN, f(smooth((50, -2.6), (56, -5), (60, -7), (62, 0), (60, 7), (56, 5), (50, 2.6))), press=3, wear=0)]


def books():
    """An owl that reads."""
    body = smooth((54, 6), (72, 6), (90, -1, 1), (90, 24), (95, 54), (90, 84), (74, 100), (54, 103), (34, 100), (18, 84), (13, 54), (18, 24), (18, -1, 1), (36, 6))
    return [*[Tin(SUN, smooth((x - 9, 106), (x - 7, 98), (x, 95), (x + 7, 98), (x + 9, 106)), press=3) for x in (40, 68)], Tin(BROWN, body, press=14, wear=1.1, prints=[*pic(TAN, disc(54, 72, 29, 30), 1.1), *pic(TAN, smooth((54, 20), (70, 13), (86, 20), (86, 38), (72, 48), (54, 40), (36, 48), (22, 38), (22, 20), (38, 13)), 1.2), *eye(38, 30, 11.4, (1.4, 2.6)), *eye(70, 30, 11.4, (-1.4, 2.6))]), Tin(SUN, smooth((48, 36), (54, 33), (60, 36), (54, 50, 1)), press=3, wear=.4),
            Tin(RED, smooth((6, 62, 1), (30, 58), (54, 66, 1), (78, 58), (102, 62, 1), (102, 95, 1), (78, 91), (54, 99, 1), (30, 91), (6, 95, 1)), press=2.6, wear=1.3, cast=2, prints=[(SUN, smooth((10, 66, 1), (30, 63), (50, 69.6, 1), (50, 93, 1), (30, 87), (10, 90, 1), (10, 66, 1), closed=False), 1.4), (SUN, smooth((98, 66, 1), (78, 63), (58, 69.6, 1), (58, 93, 1), (78, 87), (98, 90, 1), (98, 66, 1), closed=False), 1.4)], seam=[[(54, 65), (54, 99)]]), *[Tin("#5F2F1B", moved(smooth((-8, -22), (3, -20), (9, 0), (6, 18), (-2, 24), (-9, 12)), x, 70, 1, a, x > 54), press=5, wear=1.1) for x, a in ((10, -8), (98, 8))]]


def recorder():
    """A stage microphone."""
    slots = [(KEY, [(37 + k * 6.8, 13 if 0 < k < 5 else 19), (37 + k * 6.8, 31)], 3) for k in range(6)] + [(KEY, [(37 + k * 6.8, 47), (37 + k * 6.8, 62 if 0 < k < 5 else 57)], 3) for k in range(6)]
    return [Tin(TIN, lines=[([(54, 72), (54, 98)], 6)], press=3, wear=0), Tin(RED, smooth((22, 107, 1), (28, 99), (44, 93), (64, 93), (80, 99), (86, 107, 1)), press=6, wear=1.2, prints=[(SUN, [(27, 103.4), (81, 103.4)], 1.8)]), Tin(TIN, lines=[([(23, 34), (23, 56), (34, 74), (54, 78), (74, 74), (85, 56), (85, 34)], 5)], press=2.5, wear=0), Tin(SKY, smooth((30, 38), (30, 18), (40, 5), (54, 1), (68, 5), (78, 18), (78, 38), (78, 54), (69, 68), (54, 72), (39, 68), (30, 54)), press=14, wear=1.1, prints=slots),
            Tin(NAVY, rounded(27, 33, 81, 45, 3), press=3.4, wear=1.1, prints=[(SUN, [(30, 39), (78, 39)], 2.4)]), *[Tin(SUN, disc(x, 39, 5, 6), press=3.4, wear=.4) for x in (22, 86)]]


def podcasts():
    """Two tin cans and a string: one talks, the other listens."""
    def can(x, y, a, c, band):
        f = lambda q: moved(q, x, y, 1, a); e = lambda cy, ry: f([(20 * math.cos(q), cy + ry * math.sin(q)) for q in np.linspace(0, math.tau, 60, endpoint=False)]); return [Tin(c, f([(20 * math.cos(q), 22 + 6.4 * math.sin(q)) for q in np.linspace(0, math.pi, 30)] + [(-20, -22), (20, -22)]), press=.8, roll=(x, y, a, 27), wear=1.1, prints=[(CREAM, f([(-21, 0), (-10, 5.4), (0, 6.4), (10, 5.4), (21, 0)]), 17), (band, f([(-21, -10.4), (-10, -5), (0, -4), (10, -5), (21, -10.4)]), 1.4), (band, f([(-21, 10.4), (-10, 15.8), (0, 16.8), (10, 15.8), (21, 10.4)]), 1.4), (band, f(disc(0, 6.4, 5.4)))]), Tin(TIN, e(-22, 7.4), press=2, wear=0), Tin(KEY, e(-22, 5.2), press=0, wear=0, cast=0)]
    return [Tin(CREAM, lines=[(smooth((13, 50), (10, 74), (28, 92), (50, 84), (58, 62), (76, 44), (98, 58), (95, 80), closed=False), 2.8)], press=1.4, wear=0), *can(26, 32, 28, RED, NAVY), *can(82, 84, -24, TEAL, RED)]


def radio():
    """An arched table radio."""
    o = smooth((14, 100, 1), (14, 46), (22, 20), (40, 5), (54, 2), (68, 5), (86, 20), (94, 46), (94, 100, 1)); cloth = smooth((28, 58, 1), (28, 42), (36, 24), (54, 15), (72, 24), (80, 42), (80, 58, 1))
    return [*[Tin(KEY, rounded(x - 8, 98, x + 8, 107, 2), press=3) for x in (26, 82)], Tin(ORANGE, o, press=7, rim=1.4, wear=1.2, prints=[*pic(CREAM, cloth, 1.4), *[(BROWN, smooth(*q, closed=False), 3.4) for q in (((54, 16), (54, 58)), ((41, 21), (41, 58)), ((67, 21), (67, 58)))], (BROWN, [(28, 42), (80, 42)], 3), *pic(SUN, smooth((34, 82, 1), (38, 70), (54, 64), (70, 70), (74, 82, 1)), 1.3), *[(KEY, [(54 + 12 * math.cos(a), 81 + 12 * math.sin(a)), (54 + 15 * math.cos(a), 81 + 14.6 * math.sin(a))], 1) for a in np.linspace(math.radians(195), math.radians(345), 6)], (RED, [(54, 80), (61, 70)], 1.8)]), *[Tin(KEY, disc(x, 89, 6), press=3, wear=.3, rivets=[(x, 89, 1.8)]) for x in (27, 81)]]


def tv():
    """A television on four legs: two fish swim on its tin screen."""
    fish = lambda x, y, s, c, flip: [k for q in (moved(smooth((-13, 0), (-6, -7), (4, -6.4), (11, -1), (19, -7, 1), (17, 0), (19, 7, 1), (11, 1), (4, 6.4), (-6, 7)), x, y, s, 0, flip),) for k in pic(c, q, 1.1)] + [(KEY, disc(x + (7 if flip else -7) * s, y - 1, 1.3))]
    return [*[Tin(BROWN, [(54 + s * 26, 78), (54 + s * 34, 78), (54 + s * 41, 107), (54 + s * 37, 107)], press=2.4, wear=1.1) for s in (-1, 1)], *[Tin(TIN, lines=[([(54, 14), (54 + s * 22, -8)], 2.8)], press=1.4, wear=0) for s in (-1, 1)], *[Tin(RED, disc(54 + s * 22, -8, 3.8), press=3, wear=.3) for s in (-1, 1)], Tin(KEY, smooth((42, 16, 1), (46, 9), (62, 9), (66, 16, 1)), press=3),
            Tin(RED, rounded(1, 13, 107, 84, 8), press=6, wear=1.25), Tin(CREAM, smooth((9, 24), (14, 20), (42, 18), (70, 20), (75, 24), (77, 48), (75, 72), (70, 76), (42, 78), (14, 76), (9, 72), (7, 48)), press=2.6, wear=.6), Tin("#3F9CC4", smooth((14, 27), (42, 24), (70, 27), (72, 48), (70, 69), (42, 72), (14, 69), (12, 48)), press=4, dome=.6, wear=.4, prints=[*fish(32, 41, 1.1, ORANGE, False), *fish(54, 58, .95, SUN, True), *[(LEAF, smooth((x, 74), (x - 3, 66), (x + 2, 60), (x, h), closed=False), 2.8) for x, h in ((20, 52), (27, 60))], *[(WHITE, disc(x, y, 1.7)) for x, y in ((62, 38), (65, 32), (61, 46))]]), *[Tin(SUN, disc(91, y, 7), press=3.4, wear=.4, prints=[(KEY, [(91, y - 5), (91, y)], 1.8)]) for y in (31, 50)], *[Tin(KEY, rounded(84, y, 98, y + 3, 1), press=1, wear=0, cast=.4) for y in (64, 70)]]


def translate():
    """Two letter blocks of tin."""
    A, W = [([(-10, 13), (0, -14), (10, 13)], 6), ([(-6, 5), (6, 5)], 5)], [([(0, -16), (0, -9)], 4.4), ([(-14, -8), (14, -8)], 4.4), (smooth((8, -7), (4, 2), (-4, 10), (-14, 16), closed=False), 4.4), (smooth((-8, -7), (-4, 2), (4, 10), (14, 16), closed=False), 4.4)]
    def cube(x, y, c, top, side, sign, ink): h = 24; f = lambda q: [(u + x, v + y) for u, v in q]; return [Tin(top, f([(-h, -h), (-h + 13, -h - 11), (h + 13, -h - 11), (h, -h)]), press=1.4, wear=1.2), Tin(side, f([(h, -h), (h + 13, -h - 11), (h + 13, h - 11), (h, h)]), press=1.4, wear=1.2, cast=0), Tin(c, f(rounded(-h, -h, h, h, 1.6)), press=2, wear=1.2, cast=0, prints=[*pic(CREAM, f(rounded(-h + 4, -h + 4, h - 4, h - 4, 2)), 1.2), *[(ink, f(q), w) for q, w in sign]])]
    return [*cube(29, 81, RED, "#E8685A", "#9E2A20", A, NAVY), *cube(69, 31, NAVY, "#5B7FC0", "#1B3266", W, RED)]


def school():
    """A school bus."""
    b = smooth((2, 74), (3, 58), (10, 53), (24, 51), (28, 28), (34, 20), (48, 18), (96, 18), (105, 23), (107, 36), (107, 78), (102, 84), (8, 84), (3, 80)); win = lambda l, r: pic("#A9DBEE", rounded(l, 28, r, 48, 3), 1.3)
    return [Tin("#F5B82E", b, press=8, rim=1.3, wear=1.15, prints=[*pic("#A9DBEE", [(32, 48), (35, 29), (43, 28), (43, 48)], 1.3), *[k for i in range(4) for k in win(48 + i * 14, 59 + i * 14)], (KEY, [(26, 57), (108, 57)], 2.6), (KEY, [(26, 65), (108, 65)], 2.6), *pic(CREAM, disc(7, 62, 4), 1.1), (KEY, [(16, 60), (16, 72)], 1.2), (KEY, [(20, 60), (20, 72)], 1.2)], tabs=[(56, 75, 0)]), Tin(TIN, rounded(-3, 77, 12, 84, 2), press=2.4, wear=0), Tin(TIN, rounded(100, 77, 111, 84, 2), press=2.4, wear=0), Tin(RED, disc(42, 15.4, 4.4, 4), press=3, wear=.3), Tin(RED, disc(92, 15.4, 4.4, 4), press=3, wear=.3), *wheel(26, 84, 14, RED, 0), *wheel(84, 84, 14, RED, 0)]


def drawing():
    """A paint box with its lid up, and a brush."""
    pans = (RED, SUN, LEAF, NAVY, ORANGE, "#7A4A9C", TEAL, BROWN); f = lambda q: moved(q, 82, 60, 1, 28)
    return [Tin(NAVY, [(12, 4), (96, 4), (102, 54), (6, 54)], press=3, wear=1.3, prints=[*pic(CREAM, [(18, 10), (90, 10), (95, 49), (13, 49)], 1.2), *[(c, disc(x, y, a, b)) for c, x, y, a, b in ((SKY, 32, 26, 9, 7), (ROSE, 53, 36, 8, 6), (SUN, 68, 22, 7, 5))]]), *[Tin(TIN, rounded(x - 6, 50, x + 6, 58, 1.5), press=2, wear=0) for x in (26, 82)], Tin(KEY, [(4, 56), (104, 56), (110, 98), (-2, 98)], press=3, wear=1.4), *[Tin(c, [(54 + (x - 54) * (.94 + .06 * j), 61 + 17 * j), (54 + (x + 19 - 54) * (.94 + .06 * j), 61 + 17 * j), (54 + (x + 19 - 54) * (1 + .06 * j), 75 + 17 * j), (54 + (x - 54) * (1 + .06 * j), 75 + 17 * j)], press=3.2, wear=.3, cast=.6) for k, c in enumerate(pans) for j, x in ((k // 4, 8 + k % 4 * 24.4),)],
            Tin(SUN, f([(-3.6, -2), (3.6, -2), (2, 46), (-2, 46)]), press=2, roll=(*f([(0, 0)])[0], 28, 4), wear=.6, cast=2), Tin(TIN, f([(-4, -14), (4, -14), (3.8, -1), (-3.8, -1)]), press=1.6, wear=0, cast=2), Tin(BROWN, f(smooth((-4, -13, 1), (-6, -24), (-3, -33), (1, -43, 1), (5, -32), (6, -24), (4, -13, 1))), press=4, wear=0, cast=2, prints=[(RED, f(smooth((-9, -28), (0, -25), (9, -28), (4, -48), (-4, -48))))])]


def recipes():
    """A toy stove with its pots."""
    return [*[Tin(TIN, lines=[(smooth((x, 26), (x + s * 6, 24), (x + s * 6, 34), (x, 34), closed=False), 3)], press=1.5, wear=0) for x, s in ((14, -1), (48, 1))], Tin(RED, smooth((14, 18, 1), (48, 18, 1), (48, 38), (44, 44, 1), (18, 44, 1), (14, 38)), press=6, wear=1.1, prints=[(CREAM, [(12, 25), (50, 25)], 2.4)]), Tin(RED, smooth((11, 18, 1), (18, 11), (31, 8), (44, 11), (51, 18, 1)), press=4, wear=1.1), Tin(SUN, disc(31, 7, 4), press=3, wear=.3), Tin(NAVY, smooth((60, 30, 1), (100, 30, 1), (98, 40), (92, 44, 1), (68, 44, 1), (62, 40)), press=5, wear=1.1), Tin(NAVY, lines=[([(98, 34), (114, 30)], 5)], press=2.5, wear=1),
            *[Tin(KEY, rounded(x - 5, 98, x + 5, 108, 2), press=2.4) for x in (16, 92)], Tin(CREAM, rounded(6, 48, 102, 102, 4), press=4, wear=1.2), Tin(KEY, rounded(1, 42, 107, 50, 2.5), press=2.6, wear=1.2), *[Tin(RED, disc(x, 57, 4), press=2.4, wear=.3, prints=[(CREAM, [(x, 54), (x, 57)], 1.4)]) for x in (20, 37, 54, 71, 88)], Tin(TEAL, rounded(16, 64, 92, 97, 3), press=3, wear=1.1, prints=[*pic("#4A2632", rounded(26, 74, 82, 92, 3), 1.3), (ORANGE, smooth((34, 92, 1), (38, 82), (44, 87), (50, 79), (55, 87), (62, 80), (68, 87), (72, 82), (75, 92, 1)))]), Tin(TIN, lines=[([(30, 69), (78, 69)], 3)], press=1.5, wear=0)]


def coffee():
    """A coffee pot, and a cup before it."""
    flower = lambda x, y, k: [(RED, disc(x + k * math.sin(a), y - k * math.cos(a), k * .62)) for a in np.arange(5) * math.tau / 5] + [(SUN, disc(x, y, k * .5))]
    return [Tin(SKY, lines=[(smooth((62, 30), (82, 28), (90, 42), (84, 62), (70, 74), closed=False), 7)], press=3.4, wear=1.2), Tin(SKY, smooth((28, 40, 1), (18, 34), (10, 18), (2, 17, 1), (8, 40), (18, 62), (28, 68, 1)), press=5, wear=1.2), Tin(SKY, smooth((30, 20, 1), (66, 20, 1), (70, 50), (78, 96, 1), (18, 96, 1), (26, 50)), press=3, roll=(48, 60, 0, 30), wear=1.1, prints=[(NAVY, [(20, 88), (78, 88)], 4), (NAVY, [(24, 27), (72, 27)], 2.4), *flower(46, 57, 9), (LEAF, smooth((46, 68), (44, 74), (48, 80), closed=False), 2)]), Tin(NAVY, rounded(15, 93, 81, 101, 2.5), press=3, wear=1.2), Tin(NAVY, smooth((27, 21, 1), (34, 11), (48, 7), (62, 11), (69, 21, 1)), press=5, wear=1.1), Tin(RED, disc(48, 4, 5), press=4, wear=.4),
            Tin(RED, lines=[(smooth((94, 78), (105, 78), (104, 90), (92, 92), closed=False), 4.4)], press=2.2, wear=1), Tin(CREAM, disc(80, 102, 27, 5), press=2.4, wear=1), Tin(RED, smooth((60, 72, 1), (98, 72, 1), (96, 88), (88, 100, 1), (70, 100, 1), (62, 88)), press=6, wear=1.1, cast=2, prints=[(CREAM, [(58, 79), (100, 79)], 2.4)]), Tin(CREAM, disc(79, 72, 19.6, 5), press=1.4, wear=.6), Tin("#4A2A1A", disc(79, 72.4, 16.6, 3.4), press=0, wear=0, cast=0)]


def tickets():
    """A circus tent."""
    w = lambda x: [(54 + (x - 54) * 1.0, 52), (54 + (x - 54) * 1.05, 104)]
    return [Tin(TIN, lines=[([(54, 16), (54, -4)], 2.4)], press=1.2, wear=0), Tin(SUN, [(55, -5), (74, 1), (55, 7)], press=1, wear=.6), Tin(CREAM, [(12, 52), (96, 52), (99, 104), (9, 104)], press=1, roll=(54, 78, 0, 47), wear=.9, prints=[*[(RED, [w(x)[0], w(x + 9.3)[0], w(x + 9.3)[1], w(x)[1]]) for x in (12, 30.7, 68, 86.7)], *pic("#4A2632", smooth((54, 58, 1), (62, 82), (70, 104, 1), (38, 104, 1), (46, 82)), 1.4)]), *[Tin(SUN, smooth((54 + s * 1, 57, 1), (54 + s * 19, 57, 1), (54 + s * 20, 82), (54 + s * 21, 104, 1), (54 + s * 16, 104, 1), (54 + s * 13, 82)), press=2.6, wear=.8) for s in (-1, 1)],
            Tin(CREAM, smooth((54, 10, 1), (65, 32), (105, 50, 1), (3, 50, 1), (43, 32)), press=7, wear=1.1, prints=[(RED, smooth((54, 10, 1), (54 + a * .22, 30), (54 + a, 52, 1), (54 + b, 52, 1), (54 + b * .22, 30))) for a, b in ((-52, -34), (-10, 10), (34, 52))]), *[Tin((NAVY, SUN)[i % 2], smooth((2 + i * 11.56, 48, 1), (13.56 + i * 11.56, 48, 1), (12 + i * 11.56, 56), (7.8 + i * 11.56, 60), (3.6 + i * 11.56, 56)), press=2.2, wear=.8, cast=.9) for i in range(9)], Tin(LEAF, rounded(2, 102, 106, 109, 2), press=2.6, wear=1.2)]


def flashlight():
    """A hand lamp as on the railway."""
    return [Tin(TIN, lines=[(smooth((22, 52), (16, 22), (34, -2), (54, -8), (74, -2), (92, 22), (86, 52), closed=False), 3.6)], press=1.8, wear=0), Tin(RED, lines=[([(44, -7), (64, -7)], 7)], press=3.4, wear=1), Tin(NAVY, rounded(44, 6, 64, 18, 3), press=3, wear=1.2, prints=[(KEY, [(x, 8), (x, 16)], 1.6) for x in (49, 54, 59)]), Tin(NAVY, smooth((26, 32, 1), (34, 20), (46, 15), (62, 15), (74, 20), (82, 32, 1)), press=6, wear=1.2), Tin(NAVY, rounded(22, 30, 86, 98, 4), press=2, roll=(54, 60, 0, 33), wear=1.15), Tin(NAVY, rounded(16, 94, 92, 106, 3), press=4, wear=1.2, prints=[(SUN, [(20, 100), (88, 100)], 2)]), Tin(TIN, disc(54, 62, 30), press=4, wear=0),
            Tin("#FFB52E", disc(54, 62, 24), press=22, dome=.45, wear=0, cast=0, blush=[("#FFF7D0", 54, 62, 15)], prints=[(ORANGE, disc(54, 62, 23) + disc(54, 62, 23)[:1], 2)]), Tin(SUN, rounded(82, 54, 92, 70, 2), press=2.6, wear=.6, rivets=[(87, 62, 2)])]


def compass():
    """A pocket compass, its lid open."""
    X, Y = 46, 66; at = lambda r, a: (X + r * math.sin(math.radians(a)), Y - r * math.cos(math.radians(a)))
    return [Tin(RED, disc(74, 32, 34), press=4, wear=1.2, prints=[(CREAM, disc(74, 32, 26) + disc(74, 32, 26)[:1], 1.8), (CREAM, star(74, 32, 20, 6, 4))]), Tin(TIN, moved(rounded(-9, -5, 9, 5, 1.5), 72, 46, 1, 42), press=2.4, wear=0), Tin(SUN, disc(X, Y, 41), press=5, wear=1.25), Tin(CREAM, disc(X, Y, 33), press=1, dome=.4, wear=.3, prints=[(KEY, disc(X, Y, 32) + disc(X, Y, 32)[:1], 1.4), *[(KEY, [at(25 if i % 2 == 0 else 27, i * 45), at(29.6, i * 45)], 3.4 if i % 2 == 0 else 1.6) for i in range(8)], (SKY, disc(X, Y, 18) + disc(X, Y, 18)[:1], 1.6)]),
            Tin(RED, [at(27, 28), at(5, 118), at(5, -62)], press=1.6, wear=.3), Tin(NAVY, [at(27, 208), at(5, 118), at(5, -62)], press=1.6, wear=.3), Tin(SUN, disc(X, Y, 4.6), press=3, wear=0, rivets=[(X, Y, 1.8)])]


def passwords():
    """A treasure chest; only its key opens it."""
    f = lambda q: moved(q, 88, 74, 1, 24)
    return [Tin(BROWN, smooth((4, 50, 1), (6, 28), (18, 12), (40, 7), (62, 7), (84, 12), (96, 28), (98, 50, 1)), press=9, wear=1.1, prints=[(TAN, [(4, y), (98, y)], 1.3) for y in (22, 36)]), Tin(BROWN, [(6, 50), (96, 50), (93, 100), (9, 100)], press=4, wear=1.2, prints=[(TAN, [(6, y), (96, y)], 1.3) for y in (68, 84)]), *[Tin(SUN, [(x - 6, 10 + (3 if x != 51 else 0)), (x + 6, 10 + (3 if x != 51 else 0)), (x + 6, 100), (x - 6, 100)], press=2, wear=1.2, rivets=[(x, 24, 1.8), (x, 62, 1.8), (x, 92, 1.8)]) for x in (20, 82)], Tin(SUN, [(3, 46), (99, 46), (99, 54), (3, 54)], press=2.4, wear=1.2), Tin(TIN, smooth((34, 36, 1), (68, 36, 1), (69, 60), (62, 74), (51, 80), (40, 74), (33, 60)), press=4, wear=0, prints=[(KEY, disc(51, 53, 5.4)), (KEY, [(51, 53), (51, 66)], 4.4)], rivets=[(39, 41, 1.8), (63, 41, 1.8)]),
            Tin(RED, [*f(disc(0, 0, 12))], cut=[f(disc(0, 0, 6))], press=3, wear=1, cast=2.2), Tin(RED, f([(-3, 11), (3, 11), (3, 26), (12, 26), (12, 31), (3, 31), (3, 34), (10, 34), (10, 39), (-3, 39)]), press=2, wear=1, cast=2.2)]


def security():
    """A knight's helmet, the visor shut."""
    steel = "#3F74B4"
    return [Tin(RED, smooth((52, 14), (50, 2), (62, -8), (82, -6), (98, 8), (106, 30), (104, 54), (98, 62, 1), (96, 44), (86, 28), (72, 20)), press=5, wear=1.1, prints=[(KEY, smooth(*q, closed=False), 1.1) for q in (((60, 6), (80, 8), (94, 26), (99, 46)), ((64, -2), (84, 2), (99, 22), (103, 42)))]), Tin(steel, smooth((14, 104, 1), (20, 88), (22, 74), (18, 52), (24, 26), (40, 12), (58, 10), (76, 16), (88, 34), (90, 58), (86, 78), (90, 92), (96, 104, 1)), press=14, wear=1.15, seam=[smooth((60, 11), (72, 30), (76, 56), (72, 78), closed=False)]),
            Tin("#7DB0DC", smooth((4, 58, 1), (12, 42), (24, 34), (48, 32), (66, 40), (70, 54), (62, 72), (44, 84), (24, 84), (10, 74)), press=8, wear=1.2, prints=[(KEY, smooth((9, 53), (28, 48), (56, 48), closed=False), 5), *[(KEY, [(20 + i * 10, 64 - i * .4), (19 + i * 9, 75 - i * .6)], 2.6) for i in range(4)]]), Tin(SUN, disc(68, 50, 8.6), press=4, wear=.8, rivets=[(68, 50, 3)]), Tin(SUN, smooth((8, 107, 1), (12, 96), (34, 92), (76, 92), (98, 96), (102, 107, 1)), press=4, wear=1.2, rivets=[(x, 100, 2) for x in (22, 43, 65, 87)])]


def downloads():
    """A crane that lets a crate down."""
    cross = [(KEY, [(20, 96 - i * 14), (36, 82 - i * 14)], 1.6) for i in range(5)] + [(KEY, [(36, 96 - i * 14), (20, 82 - i * 14)], 1.6) for i in range(5)]
    return [Tin(TIN, lines=[([(28, 0), (98, 20)], 2)], press=1, wear=0), Tin(TIN, lines=[([(28, 0), (4, 20)], 2)], press=1, wear=0), Tin(TIN, lines=[([(82, 26), (82, 62)], 2)], press=1, wear=0), Tin(SUN, [(19, 14), (37, 14), (37, 98), (19, 98)], press=2, wear=1.2, prints=cross), Tin(SUN, [(24, 4), (32, 4), (37, 16), (19, 16)], press=2, wear=1), Tin(SUN, rounded(-2, 17, 108, 28, 2), press=3, wear=1.3, prints=[(KEY, [(46 + i * 9, 20 if i % 2 else 25.4) for i in range(7)], 1.6)]), Tin(NAVY, rounded(-4, 16, 14, 36, 2), press=3.4, wear=1.1), Tin(RED, rounded(14, 28, 44, 50, 3), press=4, wear=1.1, prints=pic("#A9DBEE", rounded(26, 32, 40, 43, 1.5), 1.2)),
            Tin(TIN, lines=[([(82, 58), (66, 70)], 1.8), ([(82, 58), (98, 70)], 1.8)], press=.9, wear=0), Tin(RED, disc(82, 57, 5), press=3.4, wear=.4), Tin(TAN, rounded(60, 69, 104, 101, 1.5), press=2.6, wear=1.1, prints=[(BROWN, rounded(63, 72, 101, 98, 1) + rounded(63, 72, 101, 98, 1)[:1], 3), (BROWN, [(64, 73), (100, 97)], 4.4), (BROWN, [(64, 97), (100, 73)], 4.4)]), Tin(LEAF, rounded(2, 96, 54, 107, 3), press=4, wear=1.2, tabs=[(12, 102, 0), (44, 102, 0)])]


def cloud():
    """A cloud from which three small airplanes hang and circle."""
    def plane(x, y, s, c, w): f = lambda q: moved(q, x, y, s, 0); return [Tin(c, f(smooth((-17, 0), (-13, -5), (4, -5), (12, -2), (17, -10, 1), (20, -9, 1), (19, 3), (4, 5), (-12, 5))), press=5, wear=.8), Tin(w, f(smooth((-9, 0), (4, 0), (11, 11), (4, 13), (-4, 6))), press=2, wear=1), Tin(KEY, f(smooth((-19, -9), (-17, -8), (-17, 8), (-19, 9), (-20.4, 0))), press=1, wear=0)]
    return [Tin(TIN, lines=[([(x, 40), (x, y)], 1.8) for x, y in ((18, 80), (54, 96), (90, 74))], press=.9, wear=0), Tin("#5DB4F0", smooth((16, 50), (3, 42), (3, 28), (15, 20), (24, 20), (30, 6), (46, -2), (62, 3), (70, 13), (84, 10), (98, 17), (99, 25), (107, 34), (102, 47), (90, 51)), press=15, wear=1.1, prints=[(WHITE, smooth(*q, closed=False), 3.4) for q in (((20, 37), (24, 29), (34, 28)), ((46, 26), (52, 16), (63, 19)), ((74, 34), (80, 26), (90, 29)))]), *plane(20, 80, 1.0, RED, SUN), *plane(54, 97, 1.0, SUN, RED), *plane(88, 74, 1.0, NAVY, ORANGE)]


def home():
    """A cottage, its door on a real hinge."""
    tiles = [(KEY, smooth((x, y), (x + 5.5, y + 4), (x + 11, y), closed=False), 1) for j, y in enumerate((22, 32)) for x in range(6 + (j % 2) * 5, 96, 11)]
    return [Tin(RED, [(76, -4), (91, -4), (91, 30), (76, 30)], press=2.4, wear=1.2), Tin(KEY, rounded(73, -9, 94, -1, 1.5), press=2.4, wear=1), Tin(ROSE, [(12, 40), (96, 40), (96, 98), (12, 98)], press=3, wear=1.1, prints=[*pic("#A9DBEE", rounded(62, 54, 86, 76, 1.5), 1.4), (WHITE, [(74, 54), (74, 76)], 2), (WHITE, [(62, 65), (86, 65)], 2), (LEAF, smooth((58, 97, 1), (60, 86), (67, 88), (74, 83), (81, 88), (89, 86), (92, 97, 1))), *[(RED, disc(x, y, 2.2)) for x, y in ((64, 90), (74, 87), (84, 90))]]), Tin("#4A2632", smooth((22, 98, 1), (22, 66), (33, 56), (44, 66), (44, 98, 1)), press=0, wear=0, cast=0), Tin(LEAF, smooth((16, 101, 1), (16, 62), (24, 55), (36, 66), (36, 98, 1)), press=2.4, wear=1.2, cast=2, rivets=[(31, 82, 2)]), *[Tin(TIN, rounded(13, y, 20, y + 5, 1), press=1.4, wear=0) for y in (68, 88)],
            Tin(NAVY, smooth((18, 10, 1), (90, 10, 1), (110, 46, 1), (-2, 46, 1)), press=4, wear=1.3, prints=tiles), Tin(SUN, rounded(-4, 42, 112, 49, 2), press=2.6, wear=1.2), Tin(SUN, rounded(4, 97, 104, 106, 2), press=3, wear=1.2, tabs=[(54, 102, 0)])]


def plants():
    """A watering can."""
    def flower(x, y, c): return [(LEAF, smooth((x, y), (x + 1, y + 12), (x - 1, 92), closed=False), 2.2), (LEAF, moved(smooth((0, 0), (5, -6), (12, -7), (7, 0)), x, 86))] + [(c, disc(x + 5.4 * math.sin(a), y - 5.4 * math.cos(a), 3.8)) for a in np.arange(5) * math.tau / 5] + [(BROWN, disc(x, y, 2.8))]
    return [Tin(RED, lines=[(smooth((84, 80), (103, 74), (106, 50), (92, 34), (78, 36), closed=False), 6)], press=3, wear=1.2), Tin(RED, lines=[(smooth((44, 38), (50, 16), (66, 10), (80, 18), (84, 38), closed=False), 5.4)], press=2.7, wear=1.2), Tin(TEAL, smooth((46, 88, 1), (34, 74), (22, 48), (14, 32, 1), (20, 29, 1), (32, 46), (46, 62, 1)), press=4, wear=1.1), Tin(SUN, moved(smooth((-13, -10, 1), (13, -10, 1), (4, 6, 1), (-4, 6, 1)), 14, 28, 1, -28), press=2.4, wear=1), Tin(SUN, moved(disc(0, -10, 13.4, 4.4), 14, 28, 1, -28), press=1.8, wear=.6, prints=[(KEY, moved(disc(x, -10 + y, 1), 14, 28, 1, -28)) for x, y in ((-8, 0), (-3, -1.6), (3, -1.6), (8, 0), (0, 1.6), (-5, 1.4), (5, 1.4))]),
            Tin(TEAL, [(42, 38), (88, 38), (92, 100), (38, 100)], press=2.4, roll=(65, 70, 0, 28), wear=1.1, prints=[*flower(52, 60, RED), *flower(66, 54, SUN), *flower(79, 61, ROSE)]), Tin(TEAL, disc(65, 38, 24, 5), press=2, wear=1), Tin(KEY, disc(68, 38.4, 17, 2.8), press=0, wear=0, cast=0), Tin(RED, rounded(34, 97, 96, 106, 2.5), press=3, wear=1.2)]


def calm():
    """A sand bucket: a day at the sea with nothing to do."""
    f = lambda q: moved(q, 78, 12, 1, 20)
    return [Tin(RED, lines=[(f([(0, 34), (0, -8)]), 5)], press=2.5, wear=1), Tin(RED, lines=[(f([(-8, -12), (8, -12)]), 6)], press=3, wear=1), Tin(TIN, lines=[(smooth((13, 48), (6, 22), (26, 4), (48, 6), (66, 22), closed=False), 2.8)], press=1.4, wear=0), Tin("#E8C27A", smooth((14, 48, 1), (24, 34), (40, 25), (54, 27), (72, 33), (94, 48, 1)), press=9, wear=0), Tin("#58A9CF", [(10, 46), (98, 46), (86, 104), (22, 104)], press=2, roll=(54, 74, 0, 46), wear=1.1, prints=[(SUN, disc(78, 61, 6)), *pic(WHITE, [(50, 56), (50, 80), (32, 80)], 1.2), *pic(RED, [(54, 52), (54, 80), (71, 80)], 1.2), *pic(BROWN, smooth((30, 83, 1), (76, 83, 1), (69, 92), (38, 92)), 1.2), (NAVY, [(8, 92), (100, 92), (100, 106), (8, 106)]), (WHITE, smooth(*[(12 + i * 7, 91.6 + (2.6 if i % 2 else -1.6)) for i in range(13)], closed=False), 2)]),
            Tin(SUN, rounded(5, 42, 103, 52, 4), press=4, wear=1.2, rivets=[(12, 47, 2.6), (96, 47, 2.6)]), Tin(SUN, rounded(19, 101, 89, 108, 2.4), press=2.6, wear=1.2)]


def sports():
    """Three skittles and their ball."""
    def pin(x, y, c, k=1.): f = lambda q: moved(q, x, y, k, 0); return Tin(CREAM, f(smooth((-8, 44), (-15, 24), (-15, 8), (-7, -14), (-9, -30), (0, -42), (9, -30), (7, -14), (15, 8), (15, 24), (8, 44))), press=12, wear=1.1, prints=[(c, f([(-20, -12), (20, -12)]), 4), (c, f([(-20, -5), (20, -5)]), 2.4), (c, f([(-20, 28), (20, 28)]), 9)])
    return [pin(28, 48, LEAF, .98), pin(82, 48, SUN, .98), pin(55, 54, RED, 1.1), Tin(NAVY, disc(80, 84, 22), press=22, dome=.85, wear=1, prints=[(RED, smooth((56, 88), (72, 78), (90, 76), (104, 80), closed=False), 7), (WHITE, smooth((56, 82.6), (72, 73), (90, 71), (104, 75), closed=False), 1.6), (WHITE, smooth((58, 94), (72, 83), (90, 81), (104, 85), closed=False), 1.6)])]


def work():
    """A workbench with vise, hammer and saw."""
    f = lambda q: moved(q, 80, 34, 1, 50); g = lambda q: moved(q, 56, 80, 1, 0); teeth = [q for i in range(12) for q in ((-26 + i * 4, 7), (-24 + i * 4, 10.6))]
    return [*[Tin(BROWN, [(x - 6, 56), (x + 6, 56), (x + 7, 107), (x - 7, 107)], press=3, wear=1.2) for x in (12, 96)], Tin(BROWN, [(12, 94), (96, 94), (96, 101), (12, 101)], press=2.6, wear=1.1), Tin(SKY, g([(-30, -4), (22, -9), (22, 7), *teeth[::-1], (-30, 7)]), press=1, wear=.9, cast=2), Tin(RED, g(smooth((20, -11, 1), (36, -13), (39, -2), (34, 9), (20, 9, 1))), cut=[g(rounded(25, -6, 32, 3, 2.6))], press=3, wear=1.1, cast=2), Tin(TAN, rounded(-2, 48, 110, 62, 2.5), press=4, wear=1.2, tabs=[(12, 56, 0), (96, 56, 0)]),
            Tin(TIN, lines=[([(-4, 33), (40, 33)], 4)], press=2, wear=0), Tin(TIN, lines=[([(-4, 23), (-4, 43)], 3.4)], press=1.7, wear=0), Tin(TEAL, [(8, 42), (50, 42), (50, 50), (8, 50)], press=2.4, wear=1.1), Tin(TEAL, [(9, 22), (22, 22), (22, 44), (9, 44)], press=3, wear=1.1), Tin(TEAL, [(36, 22), (49, 22), (49, 44), (36, 44)], press=3, wear=1.1), Tin(TAN, [(22, 14), (36, 14), (36, 40), (22, 40)], press=1.4, wear=.4, prints=[(BROWN, [(26, 16), (26, 38)], 1), (BROWN, [(31, 16), (31, 38)], 1)]), Tin(SUN, lines=[(f([(0, 24), (0, -26)]), 6)], press=3, wear=.8, cast=1.8), Tin(NAVY, f(smooth((-15, -37, 1), (6, -37), (18, -33), (20, -24, 1), (8, -27), (4, -23, 1), (-15, -23, 1))), press=4, wear=1.2, cast=1.8)]


def gifts():
    """A tin egg in two halves, tied with a bow."""
    egg = smooth((54, 14), (74, 24), (88, 48), (90, 72), (76, 92), (54, 98), (32, 92), (18, 72), (20, 48), (34, 24)); zig = lambda y, d: [(12 + i * 7, y + (d if i % 2 else 0)) for i in range(13)]
    return [Tin(NAVY, smooth((26, 107, 1), (32, 96), (38, 88), (70, 88), (76, 96), (82, 107, 1)), press=4, wear=1.2, prints=[(SUN, [(29, 102.6), (79, 102.6)], 2)]), Tin(TEAL, egg, press=30, wear=1, prints=[(CREAM, [(10, 40), (100, 40)], 1.8), (SUN, zig(33, 4), 2.6), (CREAM, [(10, 74), (100, 74)], 1.8), (SUN, zig(79, 4), 2.6), (RED, [(10, 57), (100, 57)], 13), (RED, [(54, 10), (54, 100)], 13)], seam=[smooth((14, 50), (54, 50.8), (94, 50), closed=False)]),
            *[Tin(RED, [(54 + s * x, y) for x, y in ((2, 16), (12, 14), (27, 38), (20, 38), (17, 45))], press=2.4, wear=1.1) for s in (-1, 1)], *[Tin(RED, smooth(*[(54 + s * x, y) for x, y in ((2, 14), (16, -4), (32, -6), (36, 8), (28, 20), (12, 18))]), press=5, wear=1.1, prints=[("#8E1F1C", smooth(*[(54 + s * x, y) for x, y in ((12, 10), (20, 1), (29, 1), (30, 9), (24, 14))]))]) for s in (-1, 1)], Tin(RED, rounded(46, 6, 62, 22, 4), press=5, wear=.8)]


def tasks():
    """The high striker of a fair: past all marks, up to the bell."""
    return [Tin(BROWN, lines=[([(98, 98), (80, 46)], 5)], press=2.5, wear=.8), Tin(TAN, moved(rounded(-9, -15, 9, 15, 3), 78, 42, 1, 71), press=5, wear=1.1, prints=[(BROWN, moved([(-10, y), (10, y)], 78, 42, 1, 71), 2) for y in (-9, 9)]), Tin(NAVY, [(22, 14), (62, 14), (66, 100), (18, 100)], press=3.4, wear=1.2), Tin(CREAM, rounded(29, 18, 55, 94, 2), press=1, wear=.5, prints=[*[(c, [(29, y), (55, y), (55, y + 15), (29, y + 15)]) for c, y in ((LEAF, 79), ("#A8C64A", 64), (SUN, 49), (ORANGE, 34), (RED, 19))], *[(KEY, [(29, y), (36, y)], 1.6) for y in (34, 41.5, 49, 56.5, 64, 71.5, 79)], *[(KEY, [(48, y), (55, y)], 1.6) for y in (34, 41.5, 49, 56.5, 64, 71.5, 79)]]), Tin(TIN, lines=[([(42, 24), (42, 92)], 3)], press=1.5, wear=0), Tin(RED, rounded(33, 20, 51, 29, 3), press=3.6, wear=.6),
            Tin(SUN, smooth((22, 14, 1), (26, 0), (36, -10), (48, -10), (58, 0), (62, 14, 1)), press=9, wear=1, rivets=[(42, -8, 3)]), Tin(RED, rounded(4, 97, 80, 107, 3), press=4, wear=1.2, tabs=[(14, 103, 0), (70, 103, 0)]), Tin(KEY, disc(70, 97, 9, 4), press=2.6, wear=.6)]


def meetings():
    """A merry-go-round."""
    horse = smooth((-15, 0), (-19, -7), (-15, -15), (-8, -17), (-6, -20, 1), (-3, -15), (0, -8), (8, -6), (14, -7), (18, -1, 1), (15, 3), (18, 14, 1), (13, 15, 1), (9, 5), (-1, 5), (-6, 15, 1), (-11, 14, 1), (-6, 3), (-7, -6), (-11, -4))
    def ride(x, y, c, k): f = lambda q: moved(q, x, y, k, 0); return [Tin(SUN, lines=[([(x + 2, 32), (x + 2, 92)], 2.6)], press=1.3, wear=0), Tin(c, f(horse), press=4, wear=.8, prints=[(RED if c != RED else SUN, f(smooth((0, -9), (8, -8), (9, 1), (1, 1)))), (KEY, f(disc(-11, -11, 1.1))), (BROWN, f(smooth((-7, -19), (-3, -14), (1, -7), closed=False)), 2.8)])]
    top = smooth((54, 0, 1), (62, 14), (107, 32, 1), (1, 32, 1), (46, 14))
    return [Tin(TIN, lines=[([(54, 4), (54, -8)], 2.4)], press=1.2, wear=0), Tin(RED, [(55, -9), (72, -4), (55, 1)], press=1, wear=.5), Tin(NAVY, [(44, 32), (64, 32), (64, 94), (44, 94)], press=1, roll=(54, 60, 0, 10.4), wear=.9, prints=[(SUN, [(42, y), (66, y)], 2) for y in (42, 88)]), *ride(23, 62, CREAM, 1.02), *ride(85, 66, SKY, 1.02), *ride(54, 74, ORANGE, 1.1),
            Tin(CREAM, top, press=7, wear=1.1, prints=[(TEAL, smooth((54, 0, 1), (54 + a * .2, 14), (54 + a, 34, 1), (54 + b, 34, 1), (54 + b * .2, 14))) for a, b in ((-54, -36), (-12, 12), (36, 54))]), *[Tin((RED, SUN)[i % 2], smooth((1 + i * 11.8, 30, 1), (12.8 + i * 11.8, 30, 1), (11 + i * 11.8, 38), (6.9 + i * 11.8, 41), (2.8 + i * 11.8, 38)), press=2.2, wear=.8, cast=.9) for i in range(9)], Tin(RED, smooth((2, 92, 1), (106, 92, 1), (104, 104, 1), (4, 104, 1)), press=4, wear=1.2, prints=[(SUN, [(6, 98), (102, 98)], 2.4)], tabs=[(20, 100, 0), (88, 100, 0)]), Tin(NAVY, rounded(14, 102, 94, 108, 2), press=2, wear=1.1)]


THINGS = {f.__name__: f for f in (phone, messages, mail, camera, photos, maps, calendar, clock, music, video, browser, files, weather, settings, store, notes, calculator, games, health, contacts, wallet, bank, shopping, food, flights, travel, car, train, fitness, news, books, recorder, podcasts, radio, tv, translate, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner, passwords, security, assistant, search, downloads, cloud, home, people, pets, plants, sleep, calm, sports, work, gifts, tasks, meetings)}
JOBS = tuple(THINGS)
STYLE = dict(name="Tin Toys", has=JOBS, draw=draw, halo=.95)

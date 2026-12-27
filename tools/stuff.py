"""What icon sets and widget sets are made of: some forty materials with their own light. Needs numpy.
Every material is a function (x, y, k, g, a): places in units (72 across an icon, 3 pixels for one on a widget), k another piece of it,
g its color and a more colors, all in linear light. It gives color, height in units, how much it shines and how sharp that is.
PERIOD says after how many units a material repeats exactly. Where there is none, the ends are blended."""
import math
import numpy as np
from craft import F, blur, cover, fbm, gloss, lin, mix, noise, relief, step

PERIOD, ALL = {}, {}
_r = np.random.RandomState(5).rand(256, 256, 4).astype(F)
TAU = math.tau


def material(period=None):
    def add(f):
        ALL[f.__name__] = f
        PERIOD[f.__name__] = period
        return f
    return add


def c3(v):
    return np.asarray(v, F)[..., None]


def cells(x, y, size, seed=0, wrap=None, loose=.85):
    """Points thrown on a grid: distance to the nearest and the next, the way to the nearest, and four chances that belong to it."""
    x, y = x / size, y / size
    i, j = np.floor(x), np.floor(y)
    d1 = np.full(x.shape, 9, F); d2 = d1.copy(); dx = d1 * 0; dy = d1 * 0; own = np.zeros(x.shape + (4,), F)
    n = round(wrap / size) if wrap else 256
    for p in (-1, 0, 1):
        for q in (-1, 0, 1):
            a, b = (np.mod(i + p, n) + seed * 7).astype(int) & 255, (np.mod(j + q, n) + seed * 13).astype(int) & 255
            c = _r[b, a]
            ex, ey = i + p + .5 + (c[..., 0] - .5) * loose - x, j + q + .5 + (c[..., 1] - .5) * loose - y
            d = np.hypot(ex, ey)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            d1, dx, dy = np.where(near, d, d1), np.where(near, ex, dx), np.where(near, ey, dy)
            own[near] = _r[(b + 91) & 255, (a + 37) & 255][near]
    return d1 * size, d2 * size, dx * size, dy * size, own


def hue(t):
    """All colors of light, soft."""
    return .5 + .5 * np.cos(TAU * (np.asarray(t, F)[..., None] + np.array([0, .33, .67], F)))


def turn(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return x * c + y * s, y * c - x * s


grain = lambda x, y, s=0, f=2.2: noise(x * f, y * f, s) * .6 + noise(x * f * 2.1, y * f * 2.1, s + 1) * .4


# ---- Cloth
@material(12)
def knit(x, y, k, g, a):
    u = np.mod(x / 6, 1) - .5
    s = np.abs(u) * 2
    v = np.mod(y / 5 * 1.0 + s * .85, 1) - .5
    h = np.sqrt(np.maximum(1 - (2 * v) ** 2, 0)) * np.sqrt(np.maximum(np.sin(np.pi * np.clip(s * .94 + .03, 0, 1)), 0))
    ply = .5 + .5 * np.sin(TAU * (v * 2.0 + u * np.sign(u) * 3.0))
    row = np.floor(y / 5 + s * .85)
    col = g
    if len(a):
        col = mix(np.broadcast_to(g, x.shape + (3,)), a[0], (np.mod(row, 12) < 2) * 1.0) if k % 2 else np.broadcast_to(g, x.shape + (3,))
    return col * c3(.42 + .62 * h + .07 * ply + .05 * grain(x, y, k, 3)), h * 1.6, 0, 9


@material(12)
def denim(x, y, k, g, a):
    t = np.sin(TAU * (x + y) / 1.5) * .5 + .5
    w = noise(x * .06, y * 1.6, k) * .5 + noise(x * 1.6, y * .05, k + 4) * .5
    worn = np.clip(.02 + .26 * t + .20 * w + .16 * fbm(x * .035, y * .035, 3, k + 9), 0, 1)
    return mix(np.broadcast_to(g, x.shape + (3,)), lin("#DDE4EE"), worn * .55), t * .25 + w * .15, 0, 9


@material(3)
def corduroy(x, y, k, g, a):
    r = np.abs(np.sin(np.pi * x / 3))
    return g * c3(.36 + .74 * r ** .7 + .07 * grain(x, y * .5, k, 3)), r ** .6 * 1.5, 0, 9


@material()
def felt(x, y, k, g, a):
    s = 0
    for i in range(5):
        p, q = turn(x, y, i * .63 + k)
        s = s + noise(p * .35, q * 3.4, i + k * 5)
    return g * c3(1 + .13 * s / 2 + .05 * fbm(x * .05, y * .05, 2, k)), s * .10, 0, 9


@material(24)
def flannel(x, y, k, g, a):
    band_ = lambda v: step(-.5, .5, np.abs(np.mod(v, 24) - 12) - 6)
    line = lambda v: cover(np.abs(np.mod(v + 6, 24) - 12) - .7, .5) * .8
    tw = .5 + .5 * np.sin(TAU * (x + y) / 1.2)
    base = mix(np.broadcast_to(g, x.shape + (3,)), a[0], band_(x) * (.45 + .2 * tw) + band_(y) * (.45 - .2 * tw))
    if len(a) > 1:
        base = mix(base, a[1], np.maximum(line(x) * tw, line(y) * (1 - tw)))
    return base * c3(1 + .10 * grain(x, y, k, 1.6)), tw * .16, 0, 9


@material(12)
def gingham(x, y, k, g, a):
    p, q = (np.mod(x, 12) < 6) * 1.0, (np.mod(y, 12) < 6) * 1.0
    th = .06 * np.sin(TAU * x / .75) * np.sin(TAU * y / .75)
    return mix(np.broadcast_to(a[0], x.shape + (3,)), g, (p + q) / 2) * c3(1 + th), th * 2, 0, 9


@material(24)
def quilt(x, y, k, g, a):
    u, v = np.mod((x + y) / 24, 1) - .5, np.mod((x - y) / 24, 1) - .5
    d = np.minimum(.5 - np.abs(u), .5 - np.abs(v)) * 24 / math.sqrt(2)
    h = 4.2 * (1 - np.exp(-d / 3.2))
    along = np.where(np.abs(u) > np.abs(v), v, u) * 24
    th = cover(np.abs(d - .1) - .35, .4) * (np.mod(along, 2) < 1.3)
    col = mix(np.broadcast_to(g, x.shape + (3,)), a[0], th) if len(a) else np.broadcast_to(g, x.shape + (3,))
    return col * c3(.96 + .06 * grain(x, y, k, 1.3)), h, .16, 18


@material(16)
def basket(x, y, k, g, a):
    i, j = np.floor(x / 8), np.floor(y / 8)
    flat = np.mod(i + j, 2) < 1
    u, v = np.where(flat, np.mod(x, 8), np.mod(y, 8)), np.where(flat, np.mod(y, 8), np.mod(x, 8))
    h = np.sin(np.pi * u / 8) ** .6 * 1.5 + np.abs(np.sin(np.pi * v / 2)) ** .5 * .5
    return g * c3(.42 + .30 * h + .08 * noise(u * .3 + i * 3, v * 2 + j * 5, k)), h, .10, 14


# ---- Leather, fur, scales
@material(48)
def leather(x, y, k, g, a):
    d1, d2, *_ = cells(x, y, 2.0, k, 48)
    h = np.minimum(d2 - d1, .8)
    f1, f2, *_ = cells(x, y, 6, k + 3, 48)
    crease = np.minimum(f2 - f1, .5)
    return g * c3(.72 + .30 * h + .16 * crease + .08 * fbm(x * .04, y * .04, 3, k)), h * .8 + crease * .5, .16, 16


def hair(x, y, k, lean):
    p, q = turn(x + 2.2 * noise(x * .05, y * .05, k), y, lean)
    return noise(p * 1.7, q * .16, k) * .5 + noise(p * 3.4, q * .3, k + 2) * .35 + noise(p * 6, q * .5, k + 5) * .15


@material()
def tabby(x, y, k, g, a):
    """Short fur. Two or three wide stripes on an icon, that fray where the hairs of one lie over the other."""
    h = hair(x, y, k, .25)
    way = y + 5 * noise(x * .022, y * .02, k) + .10 * x + k * 9
    s = np.sin(TAU * way / 27) + .55 * noise(x * .045, y * .05, k + 5)
    dark = step(.10, .62, s + .75 * h)
    pale = step(.35, 1.0, -s + .5 * h)
    tick = step(.4, .9, hair(x, y, k + 9, .25))
    col = mix(np.broadcast_to(g, x.shape + (3,)), a[1], np.clip(pale * .40 + tick * .16, 0, 1))
    return mix(col, a[0], dark * .88) * c3(1 + .30 * h), h * .5, .04, 12


@material()
def tuxedo(x, y, k, g, a):
    h = hair(x, y, k, .15 + k * .2)
    bib = step(-3, 3, np.hypot(x * .8, (y - 58 - 4 * (k % 3)) * .9) - 26 + 5 * h)       # white fur comes in from below
    return mix(np.broadcast_to(a[0], x.shape + (3,)), g * c3(1 + 1.5 * np.maximum(h, 0)), bib) * c3(1 + .30 * h), h * .8, .06, 12


@material(24)
def scales(x, y, k, g, a):
    near, tone, best = np.zeros(x.shape, F), np.zeros(x.shape, F), np.full(x.shape, -1e9, F)
    for r in (-2, -1, 0, 1):                                      # rows lie over each other, each half a scale aside
        j = np.floor(y / 6) + r
        m = np.mod(j, 2) * 6
        u, v = np.mod(x + m, 12) - 6, y - j * 6
        d = np.minimum(6.9 - np.hypot(u, np.maximum(v, 0) * .72), v + 3)
        on = (d > 0) & (-j > best)                                # the upper row covers the one below
        best, near = np.where(on, -j, best), np.where(on, d, near)
        tone = np.where(on, _r[np.mod(j, 4).astype(int), np.mod(np.floor((x + m) / 12), 2).astype(int), 0], tone)
    h = 2.2 * (1 - np.exp(-near / 1.5))
    col = mix(np.broadcast_to(g, x.shape + (3,)), a[0], tone * .6)
    return col * c3(.34 + .75 * (1 - np.exp(-near / 1.5))), h, .40, 22


# ---- Stone and earth
@material()
def marble(x, y, k, g, a):
    wx, wy = x + 13 * fbm(x * .025, y * .025, 4, k), y + 13 * fbm(x * .025, y * .025, 4, k + 20)
    v = np.abs(fbm(wx * .022 + k, wy * .032, 4, k + 7))
    thin = np.exp(-v * 34) + .45 * np.exp(-np.abs(fbm(wx * .05, wy * .05, 3, k + 11)) * 40)
    cloud = .5 + .5 * fbm(x * .02, y * .02, 4, k + 3)
    return mix(g * c3(.90 + .14 * cloud), a[0], np.clip(thin * .8 + np.exp(-v * 6) * .16, 0, 1)), thin * 0, .22, 40


@material(48)
def terrazzo(x, y, k, g, a):
    col = np.broadcast_to(g * c3(1 + .03 * grain(x, y, k)), x.shape + (3,)).copy()
    for n, (size, much) in enumerate(((8, .72), (4, .42))):
        d1, d2, dx, dy, own = cells(x + n * 3, y, size, k * 3 + n, 48)
        on = cover(.13 * size - (d2 - d1) + .25 * noise(x * .8, y * .8, n), .35) * (own[..., 0] < much)
        pick = np.stack(a)[np.minimum((own[..., 1] * len(a)).astype(int), len(a) - 1)]
        col = mix(col, pick * c3(.9 + .2 * own[..., 2] + .05 * grain(x, y, n)), on)
    return col, 0 * x, .20, 40


@material()
def wood(x, y, k, g, a):
    s = y + 9 * fbm(x * .010, y * .03, 3, k) + 2 * noise(x * .03, y * .09, k + 2)
    ring = .5 + .5 * np.sin(TAU * s / 7.5 + 2 * noise(s * .1, 0 * s, k))
    fibre = noise(x * .10, y * 3.2, k + 5) * .6 + noise(x * .25, y * 7, k + 6) * .4
    pore = step(.55, .75, noise(x * .16, y * 4.5, k + 8))
    return mix(np.broadcast_to(g, x.shape + (3,)), a[0], ring ** 2.2 * .62 + pore * .30) * c3(1 + .11 * fibre), fibre * .16 - pore * .2, .07, 14


@material()
def concrete(x, y, k, g, a):
    f = fbm(x * .03, y * .03, 5, k)
    d1, *_, own = cells(x, y, 7, k + 2)
    hole = cover(d1 - .75 * own[..., 0] ** 2 - .15, .4) * (own[..., 1] < .6)
    return g * c3(1 + .16 * f + .06 * grain(x, y, k, 1.8) - .5 * hole), .3 * f - hole * .9 + .05 * grain(x, y, k + 2), 0, 9


@material()
def sand(x, y, k, g, a):
    s = y + x * .22 + 5.5 * fbm(x * .022, y * .03, 3, k)
    t = np.mod(s / 7.5, 1)
    h = np.where(t < .68, t / .68, (1 - t) / .32)
    h = h * h * (3 - 2 * h) * 1.9
    return g * c3(.84 + .12 * h + .10 * grain(x, y, k, 3.2)), h + .08 * grain(x, y, k + 3, 2.6), 0, 9


def _clay(x, y, k, g):
    d1, d2, dx, dy, own = cells(x, y, 44, k + 2)
    touch = np.exp(-(np.hypot(dx * 1.25, dy) / 12) ** 2) * (own[..., 0] < .7) * step(0, 9, d2 - d1)
    ridge = np.sin(TAU * np.hypot(dx * 1.2, dy + 5) / 1.5) * touch  # a finger was here
    soft = fbm(x * .03, y * .03, 3, k)
    return g * c3(1 + .09 * soft - .07 * touch + .025 * ridge + .03 * grain(x, y, k, 2)), 1.5 * soft - .9 * touch + .035 * ridge


@material()
def clay(x, y, k, g, a):
    """Thrown on a wheel, still a little wet."""
    col, h = _clay(x, y, k, g)
    r = np.hypot(x, y) + .8 * noise(x * .05, y * .05, k + 4)
    turns = np.sin(TAU * r / 8) * step(20, 30, r)
    return col * c3(1 + .02 * turns), h + .20 * turns, .24, 14


@material()
def slab(x, y, k, g, a):
    """The same clay, rolled out."""
    col, h = _clay(x, y, k, g)
    return col, h, .12, 12


@material(48)
def cork(x, y, k, g, a):
    d1, d2, _, _, own = cells(x, y, 3, k, 48)
    p1, p2, _, _, o2 = cells(x, y, 6, k + 5, 48)
    col = mix(np.broadcast_to(g, x.shape + (3,)), a[0], np.clip(own[..., 0] * .65 + (o2[..., 1] < .22) * step(.4, 1.4, p2 - p1) * .6, 0, 1))
    return col * c3(.80 + .16 * np.minimum(d2 - d1, 1) + .07 * grain(x, y, k)), np.minimum(d2 - d1, .8) * .5, 0, 9


@material(48)
def moss(x, y, k, g, a):
    h, col = np.zeros(x.shape, F), np.broadcast_to(g * .35, x.shape + (3,)).copy()
    for n, size in enumerate((6, 4, 2)):
        d1, _, _, _, own = cells(x + n * 2, y + n * 5, size, k + n * 4, 48)
        b = np.maximum(1 - (d1 / size / .62) ** 2, 0) ** .5
        z = b * size * .30 + own[..., 0] * 1.1
        on = (z > h) & (b > 0)
        h = np.where(on, z, h)
        col = np.where(on[..., None], mix(np.broadcast_to(g, x.shape + (3,)), a[0], own[..., 1]) * c3(.45 + .62 * b + .22 * grain(x, y, n, 1.8)), col)
    return col, h, 0, 9


@material(48)
def ice(x, y, k, g, a):
    col = np.broadcast_to(g * c3(.92 + .16 * fbm(x * .03, y * .03, 4, k)), x.shape + (3,))
    h = 0 * x
    for n, (size, much) in enumerate(((24, .75), (12, .4))):      # cracks, some near and some deep
        px, py = x + 2.4 * noise(x * .12, y * .12, k + n), y + 2.4 * noise(x * .12, y * .12, k + n + 5)
        d1, d2, *_ = cells(px, py, size, k + n * 3, None)
        e = d2 - d1
        col = mix(col, a[0], much * (np.exp(-(e / .35) ** 2) + .30 * np.exp(-e / 2.2)))
        h = h - much * .5 * np.exp(-(e / .5) ** 2)
    b, _, _, _, own = cells(x, y, 4, k + 9)
    col = mix(col, a[0], cover(np.abs(b - .7 * own[..., 0]) - .10, .3) * (own[..., 1] < .4) * .6)
    return col, h, .35, 44


@material(48)
def lava(x, y, k, g, a):
    px, py = x + 1.6 * noise(x * .2, y * .2, k), y + 1.6 * noise(x * .2, y * .2, k + 3)
    d1, d2, _, _, own = cells(px, py, 12, k)
    e = d2 - d1
    hot = np.exp(-(e / .9) ** 2) * (.6 + .4 * noise(x * .06, y * .06, k)) + .28 * np.exp(-e / 2.4)
    rock = g * c3(.7 + .5 * own[..., 0] + .30 * fbm(x * .2, y * .2, 3, k))
    return rock * c3(1 - .5 * np.clip(hot, 0, 1)) + a[0] * c3(hot * 1.0) + lin("#FFE08A") * c3(np.clip(hot - .55, 0, 1) * 1.6), 2.2 * (1 - np.exp(-e / 1.6)) + .3 * fbm(x * .3, y * .3, 3, k), .06, 14


# ---- Metal, glass, glaze
def sky(x, y, bend=0.0):
    """A window and a dark floor that something smooth mirrors."""
    v = y / 36 + bend
    return .42 * step(.15, -.75, v) + .22 * np.exp(-((v + .62 + .10 * (x / 36) ** 2) / .16) ** 2) - .20 * step(.0, .9, v)


@material()
def lacquer(x, y, k, g, a):
    col = np.broadcast_to(g, x.shape + (3,)) * c3(1.04 - .22 * step(-40, 44, y))
    arc = cover(np.hypot(x * .62, y + 62) - 50, 5.0)              # the edge of a window in the shine
    return mix(col, np.ones(3, F), arc * (.20 - .10 * step(-36, 0, y))), 0 * x, .35, 50


@material()
def chrome(x, y, k, g, a):
    w = 5 * fbm(x * .020, y * .020, 3, k) + .020 * x
    t = .5 + .5 * np.sin(w * 3.4 + y * .045)
    b = step(.15, .85, t)
    col = mix(np.broadcast_to(g * .28, x.shape + (3,)), g, b)
    return mix(col, np.ones(3, F), np.clip(np.exp(-((t - .93) / .06) ** 2), 0, 1) * .8), 1.6 * t, .35, 30


@material()
def brushed(x, y, k, g, a):
    n = noise(x * .02, y * 5, k) * .5 + noise(x * .05, y * 11, k + 2) * .5
    band_ = np.exp(-((x + y * .5 + 14 - 6 * k) / 24) ** 2)
    return g * c3(.66 + .10 * n + .52 * band_), n * .10, .10, 9


@material(48)
def hammered(x, y, k, g, a):
    d1, d2, dx, dy, own = cells(x, y, 6, k, 48)
    h = d1 * d1 * .10
    s = np.clip(.5 + (-dx * .5 - dy * .8) * .16, 0, 1)
    return g * c3(.42 + .62 * s + .10 * own[..., 0]), h, .75, 26


@material(48)
def leaf_metal(x, y, k, g, a):
    p, q = turn(x + 41, y + 23, .7)
    f = fbm(p * .052 + 1.6 * noise(q * .06, p * .05, k), q * .043, 5, k, True)
    d1, d2, _, _, own = cells(x, y, 24, k, 48)
    seam = np.exp(-((d2 - d1) / .7) ** 2)
    return g * c3(.50 + .34 * f + .20 * own[..., 0] + .12 * seam), f * 1.9 + seam * .5, .85, 18


@material()
def holo(x, y, k, g, a):
    p, q = turn(x, y, .5 + k * .4)
    t = p * .017 + .30 * np.sin(q * .06 + k) + .10 * fbm(x * .05, y * .05, 3, k)
    fine = .5 + .5 * np.sin(TAU * (p + .3 * q) / 1.3)
    col = mix(np.broadcast_to(g, x.shape + (3,)), hue(t) ** 1.2, .62)
    return col * c3(.88 + .16 * fine), fine * .05, .30, 14


@material()
def pearl(x, y, k, g, a):
    f = fbm(x * .022, y * .034, 4, k)
    t = f * 1.5 + .012 * y
    lines = .5 + .5 * np.sin(TAU * f * 9)
    return mix(g * c3(.94 + .06 * lines), hue(t + .1) * .55 + .45, .40), f * 2.4, .32, 22


@material()
def jelly(x, y, k, g, a):
    deep = step(-40, 40, y)
    col = np.broadcast_to(g, x.shape + (3,)) * c3(.62 + .62 * deep ** 1.6)
    d1, _, dx, dy, own = cells(x, y, 9, k + 2)
    r = .5 + 1.5 * own[..., 0] ** 3
    rim = cover(np.abs(d1 - r) - .10, .4) * (own[..., 1] < .5)
    spot = cover(np.hypot(dx + r * .35, dy + r * .4) - r * .28, .4) * (own[..., 1] < .5)
    arc = cover(np.hypot(x * .62, y + 62) - 48, 16.0)
    return mix(col, np.ones(3, F), np.clip(rim * .30 + spot * .6 + arc * .26, 0, 1)), 0 * x, .5, 60


@material()
def amber(x, y, k, g, a):
    p, q = turn(x + 37, y + 61, .8)
    f = fbm(p * .042 + .7 * noise(q * .05, p * .04, k), q * .055, 4, k)
    dark = step(-.02, .26, f)
    glow = np.exp(-(((x + 10) / 34) ** 2 + ((y + 14) / 30) ** 2))
    return mix(g * c3(.85 + .5 * glow), a[0], dark * .92), 0 * x, .5, 50


@material(24)
def glaze(x, y, k, g, a):
    d1, *_, own = cells(x, y, 3, k, 24)
    dot = cover(d1 - .15 - .65 * own[..., 0] ** 4, .35) * (own[..., 1] < .55)
    w = fbm(x * .05, y * .05, 3, k + 4)
    return mix(g * c3(1 + .07 * w), a[0], dot * .85), .5 * w - .12 * dot, .26, 36


@material(48)
def raindrops(x, y, k, g, a):
    base = mix(np.broadcast_to(g, x.shape + (3,)), a[0], .5 + .5 * fbm(x * .018, y * .018, 3, k))
    h = 0 * x
    for n, size in enumerate((12, 6, 3)):
        d1, _, dx, dy, own = cells(x + n * 4, y + n * 7, size, k + n * 3, 48)
        r = size * (.16 + .20 * own[..., 0])
        on = cover(d1 - r, .35) * (own[..., 1] < .62)
        q = np.clip(d1 / r, 0, 1)
        lens = .62 + .75 * np.clip(.5 - dy / r * .5, 0, 1) * q    # light collects on the far side of a drop
        base = base * c3(1 - on * (1 - lens))
        base = mix(base, np.ones(3, F), on * np.exp(-(np.hypot(dx - r * .35, dy - r * .42) / (r * .24)) ** 2) * .85)
        h = np.maximum(h, on * np.sqrt(np.maximum(1 - q * q, 0)) * r * .35)
    return base, h, .10, 40


@material()
def pool(x, y, k, g, a):
    px, py = x + 7 * noise(x * .045, y * .045, k), y + 7 * noise(x * .045, y * .045, k + 6)
    d1, d2, *_ = cells(px, py, 15, k)
    e1, e2, *_ = cells(px * .9 + 4, py * 1.1, 11, k + 4)
    net = np.exp(-(d2 - d1) / 1.5) * .8 + np.exp(-(e2 - e1) / 1.2) * .45
    return mix(g * c3(.92 + .12 * fbm(x * .03, y * .03, 3, k)), a[0], np.clip(net * .8, 0, 1)), net * .2, .10, 30


# ---- Paper, ink, chalk
@material()
def watercolor(x, y, k, g, a):
    f = fbm(x * .022, y * .022, 5, k)
    e = np.exp(-(np.abs(f - .12) / .03) ** 2) * .30 + np.exp(-(np.abs(f + .22) / .03) ** 2) * .22
    wash = np.clip(.52 + .85 * f, .12, 1)
    paper = grain(x, y, 3, 1.1)
    col = mix(np.broadcast_to(a[0], x.shape + (3,)), g, np.clip(wash + e + .10 * paper, 0, 1))
    if len(a) > 1:
        col = mix(col, a[1], np.clip(fbm(x * .018, y * .018, 3, k + 30) * 1.2, 0, .6))
    return col, paper * .16, 0, 9


@material(12)
def halftone(x, y, k, g, a):
    p, q = np.mod(x + y, 6) - 3, np.mod(x - y, 6) - 3
    r = np.clip(.45 + 2.5 * step(-30, 46, y * 1.0 + 8 * math.sin(k * 1.7)), 0, 2.9)
    return mix(np.broadcast_to(g, x.shape + (3,)), a[0], cover(np.hypot(p, q) - r, .5)) * c3(1 + .03 * grain(x, y, k)), 0 * x, 0, 9


@material()
def slate(x, y, k, g, a):
    """A board after the sponge: broad soft smears and nothing that looks drawn."""
    p, q = turn(x, y, .35)
    wipe = .5 + .5 * noise(p * .018, q * .075 + .4 * noise(p * .02, q * .02, k + 3), k)
    cloud = .5 + .5 * fbm(x * .022, y * .022, 3, k + 6)
    return mix(g * c3(1 + .07 * grain(x, y, k)), a[0], np.clip(wipe * cloud, 0, 1) * .15), .06 * grain(x, y, k), 0, 9


@material(24)
def folded(x, y, k, g, a):
    q = y / 12
    p = x / 12 - .5 * np.mod(np.floor(q), 2)
    i, j, u, v = np.floor(p), np.floor(q), np.mod(p, 1), np.mod(q, 1)
    up = np.abs(u - .5) * 2 < v
    n = np.where(up, 0, np.where(u < .5, 1, 2)).astype(int)
    t = _r[np.mod(j, 2).astype(int) + 4 * k, (np.mod(i, 2).astype(int) + 7 * n), 0]
    ramp = .10 * (v - .5)
    return g * c3(.62 + .52 * t + ramp + .02 * grain(x, y, k)), 0 * x, 0, 9


@material(18)
def carbon(x, y, k, g, a):
    """Two over, two under. Every square lies a little differently in the light."""
    z = 4.5
    i, j = np.floor(x / z), np.floor(y / z)
    over = np.mod(i + j, 4) < 2
    u, v = np.where(over, np.mod(x, z), np.mod(y, z)) / z, np.where(over, y, x)
    f = np.where(over, np.sin(TAU * x / .75), np.sin(TAU * y / .75))
    own = _r[np.mod(j, 4).astype(int) + 3, np.mod(i, 4).astype(int) + 8, 0]
    s = np.where(over, 1.18, .52) * (.80 + .34 * np.sin(np.pi * u)) * (.80 + .42 * own)
    return g * c3(s + .05 * f), np.sin(np.pi * u) ** .7 * .32, .30, 26


# ---- Light and night
@material()
def stars(x, y, k, g, a):
    p, q = turn(x, y, .6 + k * .3)
    band_ = np.exp(-((q + 6 * noise(p * .03, 0 * p, k)) / 17) ** 2) * (.6 + .55 * fbm(x * .05, y * .05, 5, k))
    col = mix(np.broadcast_to(g, x.shape + (3,)), a[0], np.clip(band_ * .75, 0, 1))
    for n, (size, r) in enumerate(((3, .20), (6, .34), (14, .60))):
        d1, _, dx, dy, own = cells(x + n, y, size, k * 4 + n)
        s = own[..., 0] ** 3
        c_ = mix(np.broadcast_to(lin("#FFFFFF"), x.shape + (3,)), a[-1], own[..., 1])
        glow = np.exp(-(d1 / (r * (.5 + s))) ** 2) * (own[..., 2] < .6) * (.35 + .65 * s)
        if n == 2:
            glow = glow + .5 * np.exp(-np.abs(dx) / .16 - np.abs(dy) / 1.5) * (own[..., 2] < .5) + .5 * np.exp(-np.abs(dy) / .16 - np.abs(dx) / 1.5) * (own[..., 2] < .5)
        col = col + c_ * c3(np.clip(glow, 0, 1))
    return col, 0 * x, .12, 40


@material()
def aurora(x, y, k, g, a):
    col = np.broadcast_to(g, x.shape + (3,)) * c3(1.1 - .3 * step(-40, 40, y))
    for n, c in enumerate(a):
        low = 14 - 15 * n + 9 * np.sin(x * .05 + n * 2 + k) + 7 * noise(x * .06, 0 * x, k + n)
        ray = .55 + .45 * noise(x * .45, 0 * x + n, k + n * 3)
        v = low - y
        col = col + c * c3(np.where(v > 0, np.exp(-v / 17) * ray, np.exp(v / 1.8)) * .75)
    return col, 0 * x, .14, 40


_TRACES = (((4, 6), (16, 6), (24, 14), (24, 26)), ((10, 15), (14, 19), (14, 34), (20, 40), (31, 40)), ((32, 4), (32, 16), (40, 24), (40, 35)),
           ((4, 22), (4, 38), (9, 43)), ((40, 6), (46, 12), (46, 16)), ((31, 25), (31, 32)))


@material(48)
def circuit(x, y, k, g, a):
    """Straight traces that turn by 45 degrees, with a solder point at each end."""
    if k % 2:
        x, y = y, x
    x, y = x + 19 * k, y + 11 * k
    line, pad = np.full(x.shape, 9, F), np.full(x.shape, 9, F)
    near = lambda v, m: np.mod(v - m + 24, 48) - 24               # the board goes on after 48
    for t in _TRACES:
        for (x0, y0), (x1, y1) in zip(t, t[1:]):
            mx, my, ux, uy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
            p, q = near(x, mx), near(y, my)
            w = np.clip((p * ux + q * uy) / (ux * ux + uy * uy), -1, 1)
            line = np.minimum(line, np.hypot(p - w * ux, q - w * uy))
        for ex, ey in (t[0], t[-1]):
            pad = np.minimum(pad, np.hypot(near(x, ex), near(y, ey)))
    hole = cover(pad - .85, .4)
    on = np.maximum(cover(line - .62, .4), cover(pad - 2.1, .4)) * (1 - hole)
    lip = np.exp(-((line - 1.5) / .5) ** 2) * (1 - on) * .10      # where the green lies beside the metal
    return mix(g * c3(1 + .04 * grain(x, y, k) + lip - .5 * hole), a[0], on * .92), on * .5 - hole * .4, .25, 26


@material(3)
def dots(x, y, k, g, a):
    """Pixels, all of one size: 24 of them across an icon."""
    i, j = np.floor(x / 3), np.floor(y / 3)
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], F)[np.mod(j, 4).astype(int), np.mod(i, 4).astype(int)] / 16
    t = np.clip((j + 13) / 26, 0, 1)
    steps = [g, *a]
    v = t * (len(steps) - 1) + b - .5
    n = np.clip(np.round(v), 0, len(steps) - 1).astype(int)
    col = np.stack(steps)[n]
    e = np.minimum(np.mod(x, 3), np.mod(y, 3))
    return col * c3(np.where(e < .22, .94, 1)), 0 * x, 0, 9


@material()
def sheet(x, y, k, g, a):
    """Plain paper, with a tooth that shows only from near."""
    f = fbm(x * .5, y * .5, 3, k)
    return g * c3(1 + .035 * f + .03 * grain(x, y, k, 2.4)), .10 * f + .05 * grain(x, y, k + 1, 2.0), 0, 9


@material(4.5)
def ruled(x, y, k, g, a):
    """Paper for drawing with a ruler."""
    e = np.minimum(np.abs(np.mod(x, 4.5) - 2.25), np.abs(np.mod(y, 4.5) - 2.25))
    l = cover(e - .10, .22) * .22
    return mix(np.broadcast_to(g, x.shape + (3,)), a[0], l), 0 * x, 0, 9


# ---- Sweet things
@material(24)
def sprinkles(x, y, k, g, a):
    col, h = np.broadcast_to(g * c3(1 + .05 * fbm(x * .05, y * .05, 3, k)), x.shape + (3,)), .5 * fbm(x * .05, y * .05, 3, k)
    _, _, dx, dy, own = cells(x, y, 6, k, 72, .75)
    t = own[..., 2] * np.pi
    p, q = dx * np.cos(t) + dy * np.sin(t), dy * np.cos(t) - dx * np.sin(t)
    d = np.hypot(np.maximum(np.abs(p) - 1.25, 0), q) - .72
    pick = np.stack(a)[np.minimum((own[..., 1] * len(a)).astype(int), len(a) - 1)]
    on = cover(d, .3) * (own[..., 0] < .82)
    shade = np.exp(-np.maximum(np.hypot(np.maximum(np.abs(p - .3) - 1.25, 0), q + .4) - .7, 0) / .5) * (own[..., 0] < .82) * .35
    return mix(col * c3(1 - shade), pick, on), h + on * np.sqrt(np.maximum(.52 - np.minimum(q * q, .52), 0)) * 1.3, .32, 30


@material(18)
def waffle(x, y, k, g, a):
    u, v = np.abs(np.mod(x, 18) - 9), np.abs(np.mod(y, 18) - 9)
    d = np.maximum(u, v)
    h = 3.4 * step(4.6, 7.2, d)
    crust = fbm(x * .12, y * .12, 4, k)
    col = mix(np.broadcast_to(g, x.shape + (3,)), a[0], np.clip(step(6.5, 8.4, d) * .8 + .28 * crust, 0, 1))
    if k % 2:
        col = mix(col, a[1], cover(d - 5.2 + 1.2 * noise(x * .12, y * .12, k), .8) * .75)
    return col * c3(.94 + .08 * grain(x, y, k)), h + .25 * crust, .10, 12


@material(18)
def chocolate(x, y, k, g, a):
    u, v = np.abs(np.mod(x, 18) - 9), np.abs(np.mod(y, 18) - 9)
    d = 9 - np.maximum(u, v)
    return g * c3(.88 + .10 * fbm(x * .05, y * .05, 3, k)), 2.6 * step(.2, 3.2, d) + .25 * fbm(x * .06, y * .06, 3, k), .30, 22


@material(24)
def lantern(x, y, k, g, a):
    """Curved glass between bright lines, as in an old lamp."""
    best, own, second = np.full(x.shape, 99, F), np.zeros(x.shape, F), np.full(x.shape, 99, F)
    for ox, oy in ((0, 0), (6, 6)):
        u, v = np.mod(x + ox, 12) - 6, np.mod(y + oy, 12) - 6
        d = np.maximum(np.abs(u), np.abs(u) * .5 + np.abs(v) * .8660254)
        id_ = _r[np.mod(np.floor((y + oy) / 12), 2).astype(int) + 3 * k, np.mod(np.floor((x + ox) / 12), 2).astype(int) + (ox > 0) * 5, 0]
        own = np.where(d < best, id_, own)
        second, best = np.minimum(np.maximum(best, d), second), np.minimum(best, d)
    e = second - best
    wall = np.exp(-(e / 1.0) ** 2)
    return mix(g * c3(.62 + .55 * own), a[0], wall * .9), wall * 1.6, .45, 34


@material()
def honey(x, y, k, g, a):
    w, t = 11.0, 11.0 * math.sqrt(3)
    q = []
    for n, (ox, oy) in enumerate(((0, 0), (w / 2, t / 2))):
        i, j = np.floor((x + ox) / w), np.floor((y + oy) / t)
        u, v = x + ox - (i + .5) * w, y + oy - (j + .5) * t
        q.append((np.maximum(np.abs(u), np.abs(u) * .5 + np.abs(v) * .8660254), _r[np.mod(j * 2 + n + k * 5, 256).astype(int), np.mod(i, 256).astype(int), 0], u, v))
    f = q[0][0] < q[1][0]
    d, own, u, v = (np.where(f, p, r) for p, r in zip(*q))
    e = w / 2 - d
    wall = cover(e - .75, .5)
    full = own > .22                                              # some cells are still empty
    drop = np.exp(-(np.hypot(u + 1.6, v + 2.0) / 1.3) ** 2) * full
    col = mix(g * c3(np.where(full, .72 + .55 * own + .20 * v / w, .34)), a[0], wall)
    return mix(col, np.ones(3, F), drop * .6), np.where(full, 1.0, -.8) * (1 - np.exp(-np.maximum(e - .75, 0) / 1.0)) + wall * 1.1, .38, 30


@material(24)
def foam(x, y, k, g, a):
    d1, d2, dx, dy, own = cells(x, y, 6, k, 24, .7)
    e = d2 - d1
    rim = np.exp(-(e / .55) ** 2)
    col = mix(np.broadcast_to(g, x.shape + (3,)), hue(own[..., 0] + d1 * .10) * .5 + .5, .26 * step(.5, 3, d1))
    spot = np.exp(-(np.hypot(dx + 1.1, dy + 1.2) / .55) ** 2)
    return mix(col, a[0], np.clip(rim * .55 + spot * .8, 0, 1)), 1.3 * (1 - np.exp(-e / 1.1)), .25, 34


def lit(name, x, y, k, g, more, px, rise=None, night=False):
    """A material under one lamp, up left. rise: more height, such as the round edge of an icon."""
    col, h, shine, sharp = ALL[name](x, y, k, g, more)
    col = np.array(np.broadcast_to(col, x.shape + (3,)), F)
    soft = blur(np.asarray(h, F) * np.ones(x.shape, F), .18 / px)
    all_ = soft if rise is None else soft + rise
    s = (-.5, -.75, .85)
    lightness = np.clip(relief(all_, 1 / px, s, .62), .30, 1.55)
    col = col * lightness[..., None]
    if shine:
        col = col + (gloss(all_, 1 / px, s, sharp, .62) * shine * (.55 if night else .75))[..., None]
    return col

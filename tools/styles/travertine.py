"""Travertine, the pale banded stone: each thing is carved from one block, rounded at its edges and honed until it is matte. The bands are not painted on. They are layers that run level through the whole block and lean a little toward us, so every dome, edge and hollow cuts them open in its own curve. A few fine pores follow them, and a line that has to be sharp is inlaid in dark bronze. The light is high and soft.
  python3 -W ignore tools/styles/try.py travertine <picture.png>"""
import math, zlib
from functools import lru_cache
import numpy as np
from PIL import Image
from pebbles import P, disc, lin, turned
from patchwork import soft as _soft

F = np.float32
K, O = 8, 12                                                                     # dots to a unit; the empty border
W = 108 + 2 * O; G = W * K
LEAN = .30                                                                       # how far the layers lean toward us
SUN = np.array([-.42, -.60, .68]); SUN = SUN / np.linalg.norm(SUN)
BANDS = ((0, .10), (8, .16), (12, .58), (19, .52), (24, .06), (35, .0), (40, .30), (44, .92), (53, 1.), (57, .40), (62, .10), (74, .04), (79, .50), (88, .62), (93, .14), (104, .10))     # one course of the quarry: 0 ivory, 1 taupe; it repeats
DAY = dict(stone=("#E3CFAF", "#C6A783", "#8B6C5E"), light="#FFF5E6", sky="#B2A8AC", bounce="#8A6A54", bronze="#33231A", sheen="#A87C4C", edge="#3A2012")
NIGHT = dict(stone=("#EAD8BC", "#C4A586", "#8C6C62"), light="#FFE9CC", sky="#8C8096", bounce="#A87850", bronze="#241812", sheen="#B87E48", edge="#1C100C")


def soft(x, y, w, h, r=10): return _soft(x, y, w, h, r, 24)


# ---- what a thing is carved of; z is how far it stands out toward us

def block(*s, z=20., r=5., dome=0., deep=20., melt=0., lean=None, tone=0.): return ("block", s, z, r, dome, deep, melt, lean, tone)    # dome: how much the face swells over its first `deep` units
def cut(*s, z=10., r=2.): return ("cut", s, z, r, 0, 1, 0, None, 0)                 # a hollow with a rounded lip
def hole(*s, r=2.5): return ("cut", s, -99, r, 0, 1, 0, None, 0)
def bronze(*s, up=.3, dome=0.): return ("bronze", s, up, .7, dome, 6, 0, None, 0)   # laid flush into whatever is there


Y_, X_ = np.mgrid[0:G, 0:G].astype(F); X_, Y_ = (X_ + .5) / K - O, (Y_ + .5) / K - O


def _inside(s):
    """How deep each dot lies inside a shape (a closed line, or a path and its width); below 0 outside."""
    x, y = X_[::2, ::2], Y_[::2, ::2]; rod = isinstance(s, tuple) and len(s) == 2 and not isinstance(s[1], (tuple, list)); q = P(s[0]) if rod else P(s); d = np.full(x.shape, 1e9, F); on = np.zeros(x.shape, bool)
    for (a, b), (c, e) in zip(q, q[1:] if rod else q[1:] + q[:1]):
        u, v = c - a, e - b; n = u * u + v * v
        if n < 1e-9: continue
        t = np.clip(((x - a) * u + (y - b) * v) / n, 0, 1); d = np.minimum(d, (x - a - t * u) ** 2 + (y - b - t * v) ** 2)
        if not rod and b != e: on ^= ((b > y) != (e > y)) & (x < u * (y - b) / v + a)
    d = np.sqrt(d); d = s[1] / 2 - d if rod else np.where(on, d, -d); g = (np.arange(G) - .5) / 2; i = np.clip(g.astype(int), 0, len(d) - 2); f = (g - i).astype(F); d = d[i] * (1 - f)[:, None] + d[i + 1] * f[:, None]; return d[:, i] * (1 - f) + d[:, i + 1] * f


def _all(shapes, melt=0.):
    d = _inside(shapes[0])
    for s in shapes[1:]: e = _inside(s); h = np.maximum(melt - np.abs(d - e), 0) / max(melt, 1e-6); d = np.maximum(d, e) + h * h * melt / 4
    return d


def _round(d, r): t = np.clip(r - d, 0, r); q = 1.03 * r; return q - np.sqrt(q * q - t * t)
def _swell(d, w): t = np.clip(d / w, 0, 1); return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))


def relief(parts):
    H = np.full((G, G), -99, F); M = np.zeros((G, G), F); T = np.zeros((G, G), F)
    for kind, s, z, r, dome, deep, melt, lean, tone in parts:
        d = _all(s, melt)
        if kind == "block":
            h = np.where(d > 0, (z if lean is None else lean(X_, Y_)) - _round(d, r) + dome * _swell(d, deep), -99)
            if dome: w = d > 0; h = np.where(w, _blur(np.where(w, h, 0), 1.3) / np.maximum(_blur(w.astype(F), 1.3), .05), -99)          # honed: no ridge where two slopes meet
            on = h > H; H = np.where(on, h, H); M[on] = 0; T[on] = tone
        elif kind == "cut": H = np.where(d > 0, np.minimum(H, z), np.where((H > z) & (H > -50), np.maximum(H - _round(-d, r), z), H)); M[d > 0] = 0
        else: a = np.clip(d * K + .5, 0, 1); M = np.maximum(M, a); H = np.where(d > 0, H + z - _round(d, r) + dome * _swell(d, deep), H)
    return H, M, T


def _blur(a, s):
    f = np.fft.rfftfreq(a.shape[1]), np.fft.fftfreq(a.shape[0]); g = lambda v: np.exp(-2 * (math.pi * s * K * v) ** 2); return np.fft.irfft2(np.fft.rfft2(a) * g(f[0])[None] * g(f[1])[:, None], a.shape).astype(F)


def _cloud(rng, U, long, high):
    """Drifts in the stone, stretched along the layers; they are fixed to the layers, not to the picture."""
    n = G // 2; f = np.fft.rfftfreq(n), np.fft.fftfreq(n); g = lambda s, v: np.exp(-2 * (math.pi * s * K / 2 * v) ** 2); a = np.fft.irfft2(np.fft.rfft2(rng.normal(0, 1, (n, n))) * g(long, f[0])[None] * g(high, f[1])[:, None], (n, n)); a = (a / a.std()).astype(F)
    u = (U + O) * K / 2; i = np.floor(u).astype(int); t = u - i; j = np.arange(G)[None] // 2; return a[i % n, j] * (1 - t) + a[(i + 1) % n, j] * t


def _pores(rng, H, U, on, M):
    """Few and small, lens-shaped, lying in rows along the layers, only where there is room."""
    q = np.zeros((G, G), F); a, b = np.gradient(_blur(H, .3), 1 / K); room = (_blur((on & (np.hypot(a, b) < .8)).astype(F), 1.4) > .985) & (_blur(M, 2.6) < .004); n = 0; fray = _cloud(rng, U, .35, .16)
    for _ in range(600):
        i, j = rng.integers(0, G, 2)
        if not room[i, j]: continue
        x, u = X_[i, j], U[i, j]
        for k in range(rng.integers(1, 5)):
            a = .45 + 2.4 * rng.random() ** 2; b = .24 + .15 * a ** .5; q = np.maximum(q, np.clip((1.15 - ((X_ - x) / a) ** 2 - ((U - u) / b) ** 2 + .22 * fray) * 1.6, 0, 1)); x += a + rng.uniform(.6, 8); u += rng.normal(0, 1.1)
        n += 1
        if n == 6: break
    return q * room


@lru_cache(4)
def carve(job, night=False):
    H, M, T = relief(THINGS[job]); on = H > -50; rng = np.random.default_rng(zlib.crc32(job.encode())); c = {k: lin(v) if isinstance(v, str) else [lin(e) for e in v] for k, v in (NIGHT if night else DAY).items()}
    z = np.where(on, H, 0); U = Y_ + LEAN * (z - 20) + SHIFT.get(job, 0); fray = 1.5 * _cloud(rng, U, 11, 2.2) + .75 * _cloud(rng, U, 3.2, .7) + .3 * _cloud(rng, U, .9, .3); v = np.interp((U + fray) % BANDS[-1][0], *zip(*BANDS)).astype(F)
    v = np.clip(v + T + .06 * _cloud(rng, U, 5, .9) + .025 * _cloud(rng, U, 1.6, .5), 0, 1); a, b, d = c["stone"]; t = v[..., None]; stone = np.where(t < .5, a + (b - a) * t * 2, b + (d - b) * (t * 2 - 1))
    stone = stone * (1 + .022 * _cloud(rng, U, .8, .7) + .02 * _cloud(rng, U, .16, .12))[..., None]; pit = _pores(rng, z, U, on, M); h = np.where(on, H, H[on].min() - 6) - .55 * pit
    gy, gx = np.gradient(_blur(h, .10), 1 / K); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); face = np.clip(n @ SUN.astype(F), 0, 1)
    shade = np.zeros((G, G), F); flat = math.hypot(SUN[0], SUN[1])                    # a broad light: the further off what stands in its way, the softer
    for s in (.6, 1, 1.6, 2.4, 3.5, 5, 7, 9.5, 12.5, 16): e = np.roll(h, (int(-SUN[1] / flat * s * K), int(-SUN[0] / flat * s * K)), (0, 1)); shade = np.maximum(shade, np.clip((e - h - s * SUN[2] / flat) / (.55 * s + .5) + .12, 0, 1))
    shade = _blur(shade, .45); sky = np.ones((G, G), F)
    for s, w in ((1, .22), (2.5, .28), (6, .30)): sky -= w * np.clip((_blur(h, s) - h) / (s * 1.1), 0, 1)
    up = (.62 - .38 * n[..., 1]) * sky; light = c["light"] * (1.02 * face * (1 - .86 * shade))[..., None] + c["sky"] * (.62 * up)[..., None] + c["bounce"] * (.30 * np.clip(.5 + n[..., 1] * .8, 0, 1) * (1.3 - sky))[..., None]
    hv = SUN + (0, 0, 1); hv = hv / np.linalg.norm(hv); gl = np.clip(n @ hv.astype(F), 0, 1); out = stone * light * (1 - .66 * pit)[..., None] + c["light"] * (.035 * gl ** 14 * (1 - shade))[..., None]
    br = c["bronze"] * (.35 + 1.0 * light) + c["sheen"] * (.55 * gl ** 22 * (1 - shade) + .10 * np.clip(-n[..., 1], 0, 1))[..., None]; out = out * (1 - M[..., None]) + br * M[..., None]
    A = np.clip((_blur(on.astype(F), .07) - .5) * 2.2 + .5, 0, 1); out = np.where(on[..., None], out, c["edge"]); w = _blur(on.astype(F), .12)[..., None]; fill = np.stack([_blur(out[..., i] * on, .12) for i in range(3)], -1) / np.maximum(w, 1e-3); out = np.where(on[..., None], out, fill)
    s = np.clip(out, 0, 1); s = np.where(s <= .0031308, 12.92 * s, 1.055 * s ** (1 / 2.4) - .055); return Image.fromarray((np.concatenate([s, A[..., None]], -1) * 255 + .5).astype(np.uint8), "RGBA")


def draw(job, px, night=False):
    q = np.asarray(carve(job, night)).astype(F) / 255; q[..., :3] *= q[..., 3:]; b = Image.fromarray((q[..., 3] * 255).astype(np.uint8)).getbbox(); s = max(b[2] - b[0], b[3] - b[1]) * 1.055; x, y = (b[0] + b[2] - s) / 2, (b[1] + b[3] - s) / 2
    q = np.stack([np.asarray(Image.fromarray(q[..., i]).resize((px, px), Image.LANCZOS, (max(x, 0), max(y, 0), min(x + s, G), min(y + s, G)))) for i in range(4)], -1); q = np.clip(q, 0, 1); q[..., :3] /= np.maximum(q[..., 3:], 1e-3); return Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things

def _arc(x, y, r, a, b, ry=None): return [(x + r * math.cos(math.radians(t)), y + (ry or r) * math.sin(math.radians(t))) for t in np.linspace(a, b, 50)]
def _oval(x, y, a, b): return disc(x, y, a, b, n=160)
def _pot(X, Y): t = np.clip(np.abs(X - 46) / 37, 0, 1); return 22 + 16 * np.sqrt(1 - t * t)


THINGS = dict(
    phone=[block((turned(_arc(54, 92, 50, 214, 326), -45), 19), z=17, r=9.4), block(turned(soft(1, 58, 32, 27, 13.3), -45), z=18, r=2, dome=13, deep=13.4), block(turned(soft(75, 58, 32, 27, 13.3), -45), z=18, r=2, dome=13, deep=13.4)],
    messages=[block(soft(4, 10, 68, 50, 20), [(16, 48), (38, 54), (14, 74)], z=14, r=6, melt=5, dome=2), block(soft(32, 40, 72, 48, 20), [(70, 78), (94, 74), (95, 101)], z=28, r=7, melt=5, dome=3), *[bronze(disc(x, 64, 5.4, n=60), up=.2, dome=2) for x in (50, 68, 86)]],
    camera=[block(soft(34, 14, 40, 26, 9), z=18, r=5), block(soft(4, 25, 100, 68, 18), z=24, r=8, dome=2), block(disc(54, 60, 28, n=140), z=33, r=5), cut(disc(54, 60, 19.5, n=120), z=23, r=3), bronze(disc(54, 60, 17, n=120), up=.3, dome=6), bronze(disc(88, 39, 4, n=50), up=.2, dome=1.5)],
    calendar=[block(soft(7, 14, 94, 88, 17), z=22, r=7, dome=2), cut(soft(15, 41, 78, 53, 9), z=17, r=2.4), *[block(soft(x - 5.5, 4, 11, 25, 5.5), z=31, r=5) for x in (33, 75)], *[cut(disc(x, y, 5.2, n=50), z=11, r=1.4) for y in (55, 70 + 10) for x in (27, 45, 63, 81) if (x, y) != (63, 80)], bronze(disc(63, 80, 6.6, n=60), up=.6, dome=2.5)],
    music=[block([(37, 16), (39, 13.6), (93.4, 3.5), (96, 5.6), (96, 25), (37, 36)], z=23, r=5, dome=1.5, deep=8), block(([(42, 26), (42, 84)], 10), z=20, r=4.6), block(([(91, 16), (91, 73)], 10), z=20, r=4.6), block(turned(_oval(29, 87, 19, 14.5), -18, 29, 87), z=15, r=1, dome=13, deep=14), block(turned(_oval(78, 76, 19, 14.5), -18, 78, 76), z=15, r=1, dome=13, deep=14)],
    clock=[block(soft(12, 88, 84, 16, 7), z=26, r=5), block(disc(54, 50, 46, n=160), z=24, r=8, dome=1), cut(disc(54, 50, 33, n=140), z=17, r=3), *[bronze(disc(54 + 26 * x, 50 + 26 * y, 2.6, n=40), up=.4, dome=1) for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))], bronze(([(54, 50), (54, 31)], 5.4), ([(54, 50), (69, 58)], 5.4), up=1.2, dome=1)],
    weather=[block(disc(74, 32, 25, n=120), z=2, r=.6, dome=17, deep=25, tone=-.5), block(disc(30, 56, 21, n=100), disc(55, 45, 25, n=120), disc(80, 59, 18, n=100), soft(10, 54, 88, 24, 12), z=26, r=9, melt=7, dome=5, deep=22, tone=.14), *[block(([(x + 3, 88), (x - 2, 101)], 8), z=16, r=3.8) for x in (30, 54, 78)]],
    bank=[block([(54, 5), (103, 33), (103, 42), (5, 42), (5, 33)], z=28, r=4), *[block(soft(x - 7.5, 32, 15, 64, 2), z=22, r=7.2) for x in (19, 42.3, 65.7, 89)], block(soft(6, 85, 96, 17, 5), z=28, r=4.5), bronze(disc(54, 27, 6.4, n=60), up=.4, dome=2)],
    coffee=[block(_oval(47, 93, 43, 11), z=25, r=5, dome=2, tone=-.2), block((_arc(83, 49, 15, -100, 110, 17), 9.5), z=18, r=4.7), block([(9, 25)] + _arc(46, 25, 37, 180, 360, 12) + [(83, 25)] + [(46 + 37 * math.cos(t) ** .75 if t < math.pi / 2 else 46 - 37 * abs(math.cos(t)) ** .75, 25 + 66 * math.sin(t) ** 1.1) for t in np.linspace(.02, math.pi - .02, 60)], z=30, r=3, lean=_pot), block(_oval(46, 25, 37, 12.5), z=38, r=3), cut(_oval(46, 26, 30.5, 8.8), z=33, r=2), bronze(_oval(46, 27, 28.5, 7.2), up=.2)],
    pets=[block((_arc(56, 78, 40, 20, 100, 20), 13), z=30, r=6.4), block(_oval(62, 71, 42, 30), z=18, r=7, dome=10, deep=26), block(_oval(34, 44, 27, 23), [(9, 40), (10, 9), (32, 25)], [(59, 40), (58, 9), (36, 25)], z=30, r=6, melt=5, dome=6, deep=20), bronze((_arc(23, 42, 5.2, 20, 160), 3), (_arc(45, 42, 5.2, 20, 160), 3), up=.2), bronze([(30.4, 51), (37.6, 51), (34, 55.6)], up=.3)],
)
SHIFT = dict(weather=13)                                                                       # which part of the course a block is cut from, where that matters
STYLE = dict(name="Travertine", has=tuple(THINGS), draw=draw, halo=.95, edge=.8)

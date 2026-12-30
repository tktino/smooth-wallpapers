"""Alabaster, lit from within: milky stone that lets the light through. A lamp stands behind each thing at the upper left. The side toward it stays creamy to its edge; the further the light has to come through the stone, and the thinner the stone is there, the more it turns to honey. In a hollow it glows, most at the bottom. Three long, soft veins drift through each block, two of milk and one of honey. By day there is daylight on the honed face; at night the stone is lit from its core.
  python3 -W ignore tools/styles/try.py alabaster <picture.png>"""
import math, zlib
from functools import lru_cache
import numpy as np
from PIL import Image
from pebbles import P, disc, lin, turned
from patchwork import soft as _soft

F = np.float32
K, O = 8, 12                                                                     # dots to a unit; the empty border
W = 108 + 2 * O; G = W * K
SUN = np.array([-.42, -.60, .68]); SUN = SUN / np.linalg.norm(SUN)
LAMP = (.62, .78)                                                                 # the way the light takes through the stone: the lamp stands behind it, at the upper left
DAY = dict(stone=((0, .3, .62, 1), "#E4DACA #EFD8AF #EDB662 #DB8C2A"), hollow=((-1, -.35, .35, 1), "#B66C1E #DC9034 #F2B24E #FFD488"), milk="#FFFDF9", honey="#C8975A", edge="#A2621A", dark="#6A380C", polish=.10)      # how much warm light comes through, and the color it gives
NIGHT = dict(stone=((0, .3, .62, 1), "#FFF1D4 #FFDFA2 #FBB454 #E48826"), hollow=((-1, -.35, .35, 1), "#C06A1A #EE9430 #FFB850 #FFDC92"), milk="#FFFDF4", honey="#EDB05C", edge="#A8661C", dark="#6A380C", polish=.05)


def soft(x, y, w, h, r=10): return _soft(x, y, w, h, r, 24)


# ---- what a thing is carved of; everything is measured in how thick the stone is there

def stone(*s, thick=24., r=11., base=0., melt=0., lean=None, seam=0.): return ("stone", s, thick, r, base, melt, lean, seam)      # r: how far in from the rim it reaches its full thickness; base: how far forward it stands; seam: how dark the groove is where it sits on another part
def carved(*s, left=9.5, r=2.2): return ("carved", s, left, r, 0, 0, None, 0)         # left: how thick the stone still is at the ground of the carving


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


def _blur(a, s):
    f = np.fft.rfftfreq(a.shape[1]), np.fft.fftfreq(a.shape[0]); g = lambda v: np.exp(-2 * (math.pi * s * K * v) ** 2); return np.fft.irfft2(np.fft.rfft2(a) * g(f[0])[None] * g(f[1])[:, None], a.shape).astype(F)




def relief(parts):
    """How thick the stone is at every dot, how far its face stands out toward us, where it is hollowed out, how far down in the hollow we are, seen from the lamp, which way the face leans, and the grooves between parts."""
    T = np.zeros((G, G), F); H = np.full((G, G), -99, F); C = np.zeros((G, G), F); V = np.zeros((G, G), F); N = np.zeros((2, G, G), F); S = np.zeros((G, G), F)
    for kind, s, t, r, base, melt, lean, seam in parts:
        d = _all(s, melt)
        if kind == "stone":
            q = np.clip(1 - d / r, 0, 1); w = d > 0; h = np.where(w, (t if lean is None else lean(X_, Y_)) * np.sqrt(np.clip(1 - q ** 2.2, 0, 1)), 0); h = np.where(w, _blur(h, .7) / np.maximum(_blur(w.astype(F), .7), .3), 0); on = w & (h + base > H); below = H > -50; T = np.where(on, h, T); H = np.where(on, h + base, H); C[on] = 0; S[on] = 0; S = np.maximum(S, seam * below * np.exp(-((d - .15) / .75) ** 2)) if seam else S; b = np.where(w, _blur(h, 1.3) / np.maximum(_blur(w.astype(F), 1.3), .2), 0); N[:, on] = np.stack(np.gradient(b, 1 / K))[:, on]
        else:
            q = np.clip(d / r + .5, 0, 1); q = q * q * (3 - 2 * q); n = np.minimum(T, T + (t - T) * q); H = np.where(H > -50, H + n - T, H); T = n; C = np.maximum(C, q)
            on = q > 0; x, y = X_[on], Y_[on]; u = np.stack([(2 * x - x.min() - x.max()) / (x.max() - x.min()), (2 * y - y.min() - y.max()) / (y.max() - y.min())]); V[on] = np.clip(u[0] * LAMP[0] + u[1] * LAMP[1], -1, 1)
    return T, H, C, V, N, S


def _smooth(a, b, v): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
def _pick(v, r): xs, cs = r; cs = [lin(c) for c in cs.split()]; return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(F)


def _veins(rng):
    """Three long clouds that drift through the block side by side, from one part into the next: milk, honey, milk."""
    a = rng.uniform(.28, .5) * rng.choice((-1, 1)); u = (Y_ - 54) - a * (X_ - 54); v = X_ + a * Y_; u = u + sum(k * np.sin(v / l + rng.uniform(0, 7)) for l, k in ((34, 7), (15, 2.2))); m = rng.uniform(-7, 7); out = []
    for at, wide in ((m - 27, 5), (m, 3.6), (m + 25, 6)):
        w = wide * (1 + .45 * np.sin(v / 21 + rng.uniform(0, 7))); e = (u - at - 2.4 * np.sin(v / 11 + rng.uniform(0, 7))) / w; out.append(np.where(e < 0, np.exp(-(e * 1.7) ** 2), np.exp(-(e * .62) ** 2)) * (.72 + .28 * np.sin(v / 17 + rng.uniform(0, 7))))      # one side sharper than the other, as where stone was laid on stone
    return np.maximum(out[0], out[2]), out[1]


@lru_cache(4)
def carve(job, night=False):
    c = NIGHT if night else DAY; T, H, C, V, N, S = relief(THINGS[job]); on = H > -50; rng = np.random.default_rng(zlib.crc32(job.encode()) + 5); near = lambda a, r: _blur(a * on, r) / np.maximum(_blur(on.astype(F), r), .05)
    t = np.where(on, near(T, .5), 0); gy, gx = N; g = np.hypot(gx, gy); away = -(gx * LAMP[0] + gy * LAMP[1]) / (g + .35)      # 1 where the edge turns away from the lamp, -1 where it faces it
    way = np.zeros((G, G), F)
    for q in range(2, 46, 3): way += np.roll(np.where(on, 1, 0), (int(LAMP[1] * q * K), int(LAMP[0] * q * K)), (0, 1)) / 15                          # how far the light has come through the stone
    way = _blur(way.astype(F), 2.5); thin = np.clip((21 - t) / 21, 0, 1); far = _smooth(-.35, .75, away); warm = thin ** .75 * (.05 + 1.02 * far) + .34 * _smooth(.35, .95, way) * (.25 + .75 * far) + .5 * _smooth(19, 13, near(T, 2.5)) * (.45 + .55 * far); warm = np.clip(_blur(warm.astype(F), .35), 0, 1)
    col = _pick(warm, c["stone"]); milk, honey = _veins(rng); body = _smooth(5, 15, t); col = col + (lin(c["milk"]) - col) * (.97 * milk * body * (1 - warm) ** 1.3)[..., None]; col = col + (lin(c["honey"]) - col) * (.74 * honey * body * (1 - .7 * warm))[..., None]
    h = np.where(on, H, H[on].min() - 3); gy, gx = np.gradient(_blur(h, .5), 1 / K); n = np.stack([-gx, -gy, np.full_like(gx, 2.2)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); face = np.clip(n @ SUN.astype(F), 0, 1) / SUN[2]
    shade = np.zeros((G, G), F); flat = math.hypot(SUN[0], SUN[1])
    for s in (.8, 1.4, 2.2, 3.4, 5, 7, 9.5): e = np.roll(h, (int(-SUN[1] / flat * s * K), int(-SUN[0] / flat * s * K)), (0, 1)); shade = np.maximum(shade, np.clip((e - h - s * SUN[2] / flat) / (.9 * s + 1.4), 0, 1))
    shade = _blur(shade, .9) * (1 - C); gy, gx = N; m = np.stack([-gx, -gy, np.full_like(gx, 1.5)], -1); m /= np.linalg.norm(m, axis=-1, keepdims=True); hv = np.array([-.40, -.52, .76]); gl = np.clip(m @ (hv / np.linalg.norm(hv)).astype(F), 0, 1) ** 9 * _smooth(3, 12, t)
    if night: core = near(T, 7); k = .84 + .17 * np.clip(core / 21, 0, 1.1) + .05 * (face - 1) - .13 * shade
    else: k = np.clip(.80 + .20 * face, 0, 1.03) * (1 - .22 * shade)
    out = col * k[..., None] * (lin("#FFFFFF") * (1 - .5 * shade[..., None]) + lin("#F2CC98") * (.5 * shade[..., None])) + (c["polish"] * gl)[..., None]
    pit = _pick(V, c["hollow"]); out = out * (1 - C[..., None]) + pit * C[..., None]
    out = out + (lin(c["edge"]) - out) * (S * (1 - C))[..., None]
    far = _blur(_smooth(-1, .05, away), 1.0)[..., None]; line = _smooth(.975, .93, _blur(on.astype(F), .8))[..., None] * (.5 + .5 * far); out = out * (1 - line) + (lin(c["edge"]) * (1 - far) + lin(c["dark"]) * far) * line      # a thin line, so that cream can stand on cream: faint honey toward the lamp, dark on the far side. Even all around it would read as an outline. It has to be in the picture: the rim that the launcher lays outside is dark blue or white, and on cream it turns gray
    A = np.clip((_blur(on.astype(F), .07) - .5) * 2.2 + .5, 0, 1); w = _blur(on.astype(F), .12)[..., None]; fill = np.stack([_blur(out[..., i] * on, .12) for i in range(3)], -1) / np.maximum(w, 1e-3); out = np.where(on[..., None], out, fill)
    s = np.clip(out, 0, 1); s = np.where(s <= .0031308, 12.92 * s, 1.055 * s ** (1 / 2.4) - .055); return Image.fromarray((np.concatenate([s, A[..., None]], -1) * 255 + .5).astype(np.uint8), "RGBA")


def draw(job, px, night=False):
    q = np.asarray(carve(job, night)).astype(F) / 255; q[..., :3] *= q[..., 3:]; b = Image.fromarray((q[..., 3] * 255).astype(np.uint8)).getbbox(); s = max(b[2] - b[0], b[3] - b[1]) * 1.055; x, y = (b[0] + b[2] - s) / 2, (b[1] + b[3] - s) / 2
    q = np.stack([np.asarray(Image.fromarray(q[..., i]).resize((px, px), Image.LANCZOS, (max(x, 0), max(y, 0), min(x + s, G), min(y + s, G)))) for i in range(4)], -1); q = np.clip(q, 0, 1); q[..., :3] /= np.maximum(q[..., 3:], 1e-3); return Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things

def _arc(x, y, r, a, b, ry=None): return [(x + r * math.cos(math.radians(t)), y + (ry or r) * math.sin(math.radians(t))) for t in np.linspace(a, b, 50)]
def _oval(x, y, a, b): return disc(x, y, a, b, n=160)
def _across(q): return turned(q, -45)
def _cap(e, q): return [(54 + e * (x - 54), y) for x, y in q]
def _oval(x, y, a, b): return disc(x, y, a, b, n=160)
def _bow(a, b, y=30, k=.0083): return [(x, y + k * (x - 54) ** 2) for x in np.linspace(a, b, 60)]


THINGS = dict(
    phone=[stone((_across(_bow(9, 99)), 25), thick=26, r=12), *[stone(_across(_cap(e, soft(1, 42, 35, 20, 5))), thick=25, r=10, base=22, seam=.62) for e in (1, -1)], *[stone(_across(_cap(e, soft(-4, 57, 45, 15, 5.5))), thick=19, r=7.4, base=37, seam=.45) for e in (1, -1)]],
    messages=[stone(soft(4, 8, 70, 52, 21), [(16, 48), (38, 54), (13, 75)], thick=25, r=14, melt=6), stone(soft(30, 38, 74, 50, 21), [(70, 78), (94, 74), (96, 102)], thick=26, r=14, base=21, melt=6), *[carved(disc(x, 63, 6.2, n=60)) for x in (48.5, 67, 85.5)]],
    camera=[stone(soft(33, 12, 42, 30, 10), thick=22, r=10), stone(soft(3, 25, 102, 70, 20), thick=26, r=13, base=2), stone(disc(54, 60, 29, n=140), thick=25, r=8, base=12), carved(disc(54, 60, 19.5, n=120), left=9, r=2.6), stone(disc(54, 60, 12.5, n=100), thick=22, r=9, base=6), carved(disc(89, 40, 4.6, n=50))],
    calendar=[stone(soft(5, 14, 98, 90, 19), thick=26, r=13), *[stone(soft(x - 6.5, 3, 13, 28, 6.5), thick=24, r=7, base=23) for x in (32, 76)], *[carved(disc(x, y, 5, n=50), left=11.5) for y in (54, 78) for x in (25, 44.3, 63.7, 83) if (x, y) != (63.7, 78)], carved(disc(63.7, 78, 8.6, n=70), left=7)],
    music=[stone([(34.5, 19), (35.3, 16), (38, 14), (93, 3.6), (96.2, 4), (97.5, 7), (97.5, 29), (34.5, 40)], ([(41, 28), (41, 84)], 13), ([(91, 18), (91, 73)], 13), thick=25, r=9, melt=.6), stone(turned(_oval(28, 87, 20.5, 15.5), -18, 28, 87), thick=26, r=12, base=4), stone(turned(_oval(78, 76, 20.5, 15.5), -18, 78, 76), thick=26, r=12, base=4)],
    clock=[stone(soft(10, 86, 88, 18, 8), thick=24, r=8.5, base=21), stone(disc(54, 50, 47, n=160), thick=25, r=11), carved((disc(54, 50, 35.5, n=140) + disc(54, 50, 35.5, n=140)[:1], 4.4), left=12.5, r=2), carved(([(54, 50), (54, 28.5)], 7), ([(54, 50), (71, 59.5)], 7), left=7, r=1.6)],
    weather=[stone(disc(75, 31, 26, n=120), thick=14.6, r=9), stone(disc(29, 56, 22, n=100), disc(53, 44, 26, n=120), disc(80, 59, 20, n=100), soft(9, 54, 91, 26, 13), thick=26, r=15, base=14, melt=7), *[stone(([(x + 4, 89), (x - 2, 102)], 9), thick=16, r=5.5) for x in (28, 54, 80)]],
    bank=[*[stone(soft(x - 8.5, 34, 17, 60, 2), thick=18.5, r=8) for x in (17.5, 41.8, 66.2, 90.5)], stone([(54, 3), (57, 4), (105, 32), (106, 35), (106, 43), (104, 45), (4, 45), (2, 43), (2, 35), (3, 32), (51, 4)], thick=26, r=11, base=19), stone(soft(4, 85, 100, 19, 6), thick=24, r=8.5, base=19), carved(disc(54, 28, 6.8, n=60))],
    coffee=[stone(_oval(47, 92, 45, 12.5), thick=20, r=9), stone((_arc(83, 49, 16, -105, 115, 18), 11), thick=16, r=5.5), stone([(7, 25)] + _arc(46, 25, 39, 180, 360, 13) + [(85, 25)] + [(46 + 39 * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), 25 + 66 * math.sin(t) ** 1.1) for t in np.linspace(.02, math.pi - .02, 60)], thick=27, r=13, base=18), stone(_oval(46, 25, 39, 13.5), thick=19, r=6, base=27), carved(_oval(46, 25.5, 30, 8.2), left=8.5, r=2)],
    pets=[stone(_oval(63, 71, 43, 31), thick=26, r=15), stone((_arc(56, 78, 41, 18, 104, 21), 15), thick=24, r=8, base=21), stone(_oval(34, 45, 29, 25), [(7, 42), (7, 7), (33, 25)], [(61, 42), (61, 7), (35, 25)], thick=27, r=14, base=22, melt=5), carved((_arc(22.5, 43, 6, 15, 165), 4.4), (_arc(45.5, 43, 6, 15, 165), 4.4), r=1.2), carved([(29.6, 53), (38.4, 53), (34, 58.6)], r=1.2)],
)
STYLE = dict(name="Alabaster", has=tuple(THINGS), draw=draw, halo=.3, edge=.8)

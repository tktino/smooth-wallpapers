"""Alabaster, lit from within: milky stone that lets the light through. A lamp stands behind each thing at the upper left. The side toward it stays creamy to its edge; the further the light has to come through the stone, and the thinner the stone is there, the more it turns to honey. In a hollow it glows, most at the bottom. Three long, soft veins drift through each block, two of milk and one of honey. By day there is daylight on the honed face; at night the stone is lit from its core.
  python3 -W ignore tools/styles/try.py alabaster <picture.png>"""
import math, zlib
from functools import lru_cache
import numpy as np
from PIL import Image
from pebbles import P, curve, disc, lin, turned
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

def stone(*s, thick=24., r=11., base=0., melt=0., lean=None, seam=0., holes=()): return ("stone", s, thick, r, base, melt, lean, seam, holes)      # r: how far in from the rim it reaches its full thickness; base: how far forward it stands; seam: how dark the groove is where it sits on another part
def carved(*s, left=9.5, r=2.2): return ("carved", s, left, r, 0, 0, None, 0, ())         # left: how thick the stone still is at the ground of the carving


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
    for kind, s, t, r, base, melt, lean, seam, holes in parts:
        d = _all(s, melt)
        for o in holes: d = np.minimum(d, -_inside(o))                               # a hole through the block, its rim as round as the outer one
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


def _cog(x, y, r, n, d=.2): return [(x + r * q * math.cos(2 * math.pi / n * (i + a)), y + r * q * math.sin(2 * math.pi / n * (i + a))) for i in range(n) for a, q in ((-.30, 1 - d), (-.20, 1), (.20, 1), (.30, 1 - d))]
def _leaf(x, y, deg, l, w): return turned([(x + s * w / 2 * math.sin(math.pi * t) ** .8, y - l * t) for s, r in ((1, np.linspace(0, 1, 30)), (-1, np.linspace(1, 0, 30))) for t in r], deg, x, y)
def _heart(x, y, k): return [(x + k * 16 * math.sin(t) ** 3, y - k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
def _ring(x, y, a, b=None, w=4): q = disc(x, y, a, b, n=140); return (q + q[:1], w)
def _stub(x, y, w, h, p, r): return [(x, y), (x + p - r, y)] + _arc(x + p, y, r, 180, 0)[1:-1] + [(x + p + r, y), (x + w, y), (x + w, y + h), (x + p + r, y + h)] + _arc(x + p, y + h, r, 0, -180)[1:-1] + [(x + p - r, y + h), (x, y + h)]
def _moon(x, y, R, a, b, q):
    d = math.hypot(a - x, b - y); w = math.degrees(math.atan2(b - y, a - x)); o = math.degrees(math.acos((R * R + d * d - q * q) / (2 * R * d))); i = math.degrees(math.acos((q * q + d * d - R * R) / (2 * q * d)))
    return _arc(x, y, R, w + o, w + 360 - o) + _arc(a, b, q, w + 180 + i, w + 180 - i)[1:-1]
def _puffs(x, y, k): return [disc(x - 24 * k, y - 4 * k, 17 * k, n=100), disc(x, y - 17 * k, 23 * k, n=120), disc(x + 26 * k, y - 3 * k, 16 * k, n=100), soft(x - 41 * k, y - 10 * k, 83 * k, 23 * k, 11 * k)]
def _bust(x, y, k, base): return [stone([(x - 39 * k, y + 68 * k)] + _arc(x, y + 52 * k, 39 * k, 180, 360, 27 * k) + [(x + 39 * k, y + 68 * k)], thick=22, r=11 * k + 3, base=base, seam=.55), stone(disc(x, y, 20 * k, 22 * k, n=100), thick=23, r=16 * k, base=base + 9, seam=.55)]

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
# things to send and keep
THINGS.update(
    mail=[stone(soft(3, 18, 102, 74, 10), thick=21, r=10), carved(("9,86 43,57", 3.6), ("99,86 65,57", 3.6), left=10, r=1.6),
          stone("5,22 8,19 14,18 94,18 100,19 103,22 100,28 62,59 57,62 51,62 46,59 8,28", thick=20, r=8, base=17, seam=.6),
          stone(disc(54, 62, 12, n=90), thick=19, r=9, base=32, seam=.55), carved(disc(54, 62, 5, n=60), left=10, r=2)],
    photos=[stone(turned(soft(14, 8, 78, 68, 9), -11, 53, 42), thick=20, r=9), stone(turned(soft(10, 25, 90, 74, 9), 4, 55, 62), thick=26, r=10, base=12, seam=.65),
            carved(turned(soft(19, 34, 72, 56, 4), 4, 55, 62), left=8, r=2), stone(turned("19,90 19,84 41,57 55,73 70,53 91,79 91,90", 4, 55, 62), thick=17, r=6, base=18), stone(disc(35, 48, 8, n=70), thick=15, r=6, base=18)],
    maps=[stone("4,24 37,12 37,89 4,101", thick=23, r=6), stone("37,12 71,24 71,101 37,89", thick=17, r=6), stone("71,24 104,12 104,89 71,101", thick=23, r=6),
          carved((curve("14,88 24,72 38,79 50,70 48,54 60,46 70,58", n=14), 4.6), disc(14, 88, 5, n=50), left=8, r=1.6),
          stone((turned("84,40 84,66", 35, 84, 40), 4.6), thick=11, r=2.4, base=24, seam=.6), stone(turned("76,16 92,16 89,34 79,34", 35, 84, 40), thick=19, r=7, base=30, seam=.5),
          stone(turned(soft(68, 32, 32, 10, 5), 35, 84, 40), thick=20, r=5, base=34, seam=.65), stone(turned(soft(72, 6, 24, 14, 6.5), 35, 84, 40), thick=22, r=7, base=34, seam=.65)],
    video=[stone(soft(5, 40, 98, 62, 10), thick=24, r=11), stone(soft(5, 39, 98, 17, 4), thick=21, r=6, base=15, seam=.55),
           stone(turned("5,21 103,21 103,37 5,37", -13, 8, 37), thick=22, r=6, base=14, seam=.6),
           *[carved(turned(f"{x + 10},21 {x + 21},21 {x + 10},37 {x - 1},37", -13, 8, 37), left=10, r=1.4) for x in (17, 41, 65)],
           *[carved(f"{x + 10},40 {x + 21},40 {x + 10},55 {x - 1},55", left=13, r=1.4) for x in (20, 44, 68)],
           stone(disc(12, 39, 7, n=60), thick=17, r=6, base=30, seam=.6), carved("43,64 45,62 48,63 73,77 73,79 48,93 45,94 43,92", left=8, r=2)],
    browser=[stone((_arc(54, 45, 47, 52, 308), 8), thick=20, r=4), stone(soft(47, 84, 14, 14, 2), thick=18, r=6), stone(disc(54, 45, 35, n=160), thick=30, r=30, base=9),
             carved(curve("31,27 44,17 56,20 52,31 59,37 47,48 41,63 35,51 25,42", True), curve("64,41 75,35 84,43 81,56 71,66 65,55", True), curve("62,16 72,19 74,27 65,28", True), left=13, r=1.6),
             stone(soft(27, 94, 54, 14, 7), thick=22, r=7, base=6, seam=.5)],
    files=[stone(soft(5, 14, 96, 76, 8), soft(5, 5, 43, 22, 8), thick=19, r=8), stone(soft(13, 20, 80, 46, 3), thick=16, r=4, base=17, seam=.55),
           stone(soft(3, 37, 102, 62, 11), thick=24, r=10, base=22, seam=.65), carved(soft(35, 53, 38, 14, 7), left=12, r=2)],
    settings=[stone(_cog(83, 25, 25, 8, .24), thick=16, r=7, holes=(disc(83, 25, 8.5, n=80),)),
              stone(_cog(42, 65, 43, 10, .2), thick=22, r=10, base=4, seam=.5, holes=(disc(42, 65, 11, n=100),)), carved(_ring(42, 65, 22.5, w=7), left=11, r=2)],
    store=[stone(soft(11, 30, 86, 69, 4), thick=20, r=7), carved(soft(20, 62, 33, 25, 4), left=9, r=2), carved([(64, 99), (64, 71)] + _arc(75, 71, 11, 180, 360) + [(86, 99)], left=8, r=2),
           stone("15,8 93,8 98,11 106,36 2,36 10,11", *[disc(x, 36, 10.4, 9.5, n=70) for x in (12.4, 33.2, 54, 74.8, 95.6)], thick=22, r=7, base=19, seam=.65),
           carved(*[(f"{a},12 {b},43", 5) for a, b in ((27, 22.8), (45, 43.6), (63, 64.4), (81, 85.2))], left=11, r=2),
           stone(soft(3, 95, 102, 11, 4), thick=19, r=5, base=15, seam=.5)],
    notes=[stone(soft(10, 12, 74, 94, 9), thick=22, r=9), *[carved(disc(x, 21, 4.4, n=40), left=8, r=1.4) for x in (22, 34.5, 47, 59.5, 72)],
           *[stone((f"{x},6 {x},19", 6.4), thick=15, r=3.2, base=22, seam=.6) for x in (22, 34.5, 47, 59.5, 72)],
           carved(*[(f"23,{y} {x},{y}", 4.8) for y, x in ((43, 66), (60, 56), (77, 46), (92, 40))], left=11, r=1.8),
           stone(turned(soft(78, 24, 17, 58, 3), 36, 86, 62), thick=24, r=8, base=25, seam=.75),
           stone(turned("78,80 95,80 88,97 86.5,99 85,97", 36, 86, 62), thick=19, r=7, base=25, seam=.6), stone(turned(soft(78, 16, 17, 13, 6), 36, 86, 62), thick=24, r=7, base=27, seam=.75),
           carved(turned("82,92 91,92 87,100 86,100", 36, 86, 62), left=6, r=1.2)],
    calculator=[stone(soft(13, 2, 82, 104, 14), thick=23, r=11), carved(soft(23, 12, 62, 23, 5), left=9, r=2),
                *[stone(soft(x, y, 17, 15, 5), thick=17, r=6, base=17, seam=.5) for y in (43, 63, 83) for x in (22, 45.5)], stone(soft(69, 43, 17, 15, 5), thick=17, r=6, base=17, seam=.5), stone(soft(69, 63, 17, 35, 5), thick=17, r=6, base=17, seam=.5)],
)
# things to play, pay, eat and go with
THINGS.update(
    games=[stone(soft(8, 28, 92, 46, 22), ("24,52 15,84", 28), ("84,52 93,84", 28), thick=25, r=13, melt=8),
           stone(soft(17, 44.5, 28, 10, 3), soft(26, 35.5, 10, 28, 3), thick=17, r=4, base=20, seam=.6),
           *[stone(disc(x, y, 6.2, n=60), thick=17, r=5, base=21, seam=.6) for x, y in ((78, 38), (68, 49.5), (89, 49.5), (78, 61))],
           *[p for x in (43, 65) for p in (stone(disc(x, 72, 9, n=80), thick=18, r=6, base=18, seam=.65), carved(disc(x, 72, 4.6, n=60), left=9, r=1.8))]],
    health=[stone(_heart(54, 48, 3.1), thick=28, r=20), carved(("6,50 33,50 43,34 55,70 65,39 72,50 102,50", 6.6), left=8, r=1.6)],
    contacts=[*[stone(soft(80, y, 17, 19, 5), thick=15, r=5) for y in (16, 43, 70)], stone(soft(13, 4, 76, 100, 10), thick=22, r=9, base=3, seam=.6),
              carved(("26,9 26,99", 3.6), left=10, r=1.6),
              stone([(35, 82)] + _arc(57.5, 72, 22.5, 180, 360, 18) + [(80, 82)], thick=18, r=7, base=19, seam=.6), stone(disc(57.5, 37, 13.5, 15, n=90), thick=19, r=10, base=20, seam=.6)],
    wallet=[stone(soft(12, 12, 74, 34, 6), thick=15, r=5), stone(turned(soft(20, 9, 70, 34, 6), 6, 55, 26), thick=15, r=5, base=6, seam=.6),
            stone(soft(4, 26, 98, 74, 13), thick=24, r=11, base=16, seam=.65),
            carved(*[(f"{x},35 {x + 6},35", 2.4) for x in range(14, 90, 12)], *[(f"{x},91 {x + 6},91", 2.4) for x in range(14, 90, 12)], left=12, r=1.2),
            stone(soft(62, 49, 45, 27, 12), thick=21, r=8, base=28, seam=.7), stone(disc(77, 62.5, 7.5, n=60), thick=16, r=7, base=40, seam=.65)],
    shopping=[stone("17,38 91,38 99,101 97,104 11,104 9,101", thick=24, r=9), stone(soft(14, 37, 80, 12, 2), thick=17, r=4, base=17, seam=.55),
              stone(([(35, 62)] + _arc(54, 26, 19, 180, 360) + [(73, 62)], 8.6), thick=17, r=4.4, base=24, seam=.65),
              *[stone(disc(x, 63, 6.6, n=60), thick=15, r=5, base=30, seam=.65) for x in (35, 73)]],
    food=[stone(("12,48 12,99", 10), thick=17, r=5), stone(soft(1, 27, 22, 25, 10), *[(f"{x},8 {x},34", 5.8) for x in (3.9, 12, 20.1)], thick=17, r=4.5),
          stone("94,7 99,6 102,10 104,26 104,50 101,57 91,58 89,50 89,28 91,14", ("96,50 96,99", 10), thick=17, r=5, melt=1),
          stone(disc(54, 55, 31, n=160), thick=23, r=9), carved(_ring(54, 55, 21, w=4.5), left=12, r=3), carved(disc(54, 55, 17, n=120), left=17, r=6)],
    flights=[stone(turned("54,30 105,62 107,65 107,73 104,75 54,61 4,75 1,73 1,65 3,62", 45), thick=19, r=5.5),
             stone(turned("54,79 77,95 78,97 78,104 75,105 54,98 33,105 30,104 30,97 31,95", 45), thick=19, r=5),
             *[stone(turned(soft(x, 41, 11, 23, 5.5), 45), thick=18, r=5.5, base=12, seam=.55) for x in (22, 75)],
             stone(turned(soft(44.5, 0, 19, 105, 9.5), 45), thick=25, r=9, base=14, seam=.65), carved(turned([(x, y) for x, y in curve("48,13 54,9.5 60,13 58,17 54,16 50,17", True)], 45), left=11, r=1.4),
             carved(*[turned(disc(54, y, 2.6, n=30), 45) for y in (29, 39, 49, 59, 69)], left=12, r=1)],
    travel=[stone(("37,34 37,17 40,14 68,14 71,17 71,34", 9), thick=18, r=4.6), stone(soft(4, 28, 100, 72, 14), thick=24, r=11, base=2),
            *[stone(soft(x, 27, 12, 74, 3), thick=15, r=4, base=23, seam=.6) for x in (19, 77)],
            *[carved(soft(x + 1.5, 46, 9, 12, 2.5), left=8, r=1.4) for x in (19, 77)],
            stone(turned("52,45 63,45 69,54 69,77 66,80 49,80 46,77 46,54", -14, 57, 48), thick=18, r=5, base=27, seam=.65), carved(disc(55, 52.5, 3.4, n=30), left=6, r=1),
            stone((curve("55,52 49,42 52,28 54,16", n=12), 3), thick=8, r=1.6, base=38, seam=.45)],
    car=[stone("9,52 15,27 21,20 54,20 62,24 84,52", thick=17, r=8), stone(soft(2, 43, 62, 36, 8), soft(38, 49, 68, 30, 11), thick=20, r=10, base=2),
         carved("18,46 22,29 26,27 37,27 37,46", "43,27 55,27 59,29 73,46 43,46", left=9, r=1.8),
         *[p for x in (27, 81) for p in (stone(disc(x, 80, 17.5, n=100), thick=20, r=7, base=23, seam=.8), carved(_ring(x, 80, 9.6, w=4.6), left=9, r=1.6), stone(disc(x, 80, 4.8, n=50), thick=15, r=4, base=34, seam=.3))],
         stone(disc(100, 59, 5.6, n=50), thick=16, r=5, base=22, seam=.6), carved(("47,53 55,53", 3.4), left=10, r=1.4)],
    train=[stone(soft(30, 37, 68, 37, 11), thick=23, r=11), stone("69,13 85,13 81,23 81,40 73,40 73,23", thick=19, r=6, base=2, seam=.4), stone([(47, 40)] + _arc(55, 33, 8, 180, 360) + [(63, 40)], thick=18, r=6, base=4, seam=.4),
           stone(soft(5, 18, 38, 60, 4), thick=24, r=7, base=12, seam=.55), stone(soft(0, 10, 48, 11, 4), thick=20, r=5, base=22, seam=.6), carved(_arc(24, 38, 11, 180, 360) + [(35, 53), (13, 53)], left=9, r=1.8),
           *[carved((f"{x},39 {x},66", 3), left=14, r=1.2) for x in (57, 76)],
           stone(soft(3, 69, 96, 13, 3), thick=18, r=5, base=22, seam=.6), stone("93,72 100,72 109,94 108,97 89,97 88,94", thick=19, r=6, base=18, seam=.6),
           *[p for x, y, a in ((23, 87, 16.5), (54, 90, 13), (80, 90, 13)) for p in (stone(disc(x, y, a, n=90), thick=19, r=6, base=30, seam=.8), carved(_ring(x, y, a * .52, w=3.4), left=9, r=1.4))]],
)
# things to read, hear, watch and make
THINGS.update(
    fitness=[stone((turned("20,54 88,54", -35), 13), thick=18, r=6.5),
             *[stone(turned(_cap(d, soft(*q)), -35), thick=t, r=r, base=b, seam=.65) for d in (1, -1) for q, t, r, b in (((-6, 44, 11, 20, 4), 14, 4.5, 6), ((2, 32, 14, 44, 5), 18, 6, 10), ((14, 19, 16, 70, 6), 22, 7, 14))]],
    news=[stone(soft(4, 12, 90, 93, 7), thick=21, r=9), carved(soft(13, 21, 72, 14, 4), left=8, r=1.8), carved(soft(13, 43, 36, 33, 3), left=9, r=1.8),
          stone("15,76 15,70 27,56 33,64 39,59 47,70 47,76", thick=13, r=4, base=13),
          carved(*[(f"58,{y} 83,{y}", 4.6) for y in (46, 59, 72)], *[(f"15,{y} 83,{y}", 4.6) for y in (86, 96)], left=12, r=1.6),
          stone(soft(86, 4, 19, 100, 9.5), thick=20, r=9, base=8, seam=.65), carved(_ring(95.5, 12.5, 4.6, 3, w=2.4), left=8, r=1)],
    books=[*[p for x, y, w, h in ((15, 13, 80, 25), (22, 41, 84, 25), (5, 69, 96, 27)) for p in (
              stone(soft(x, y, w, h, 7), thick=22, r=7, seam=.7), carved([(x + 14, y + 6), (x + w + 2, y + 6), (x + w + 2, y + h - 6), (x + 14, y + h - 6)], left=13, r=1.6),
              carved(*[(f"{x + 22},{y + q} {x + w},{y + q}", 1.5) for q in (h / 2 - 2.6, h / 2 + 2.6)], left=8, r=.8))],
           stone("71,63 84,63 84,101 77.5,95 71,101", thick=13, r=4, base=30, seam=.7)],
    recorder=[stone(soft(27, 36, 54, 70, 13), thick=24, r=11, base=2), stone(soft(32, 3, 44, 40, 19), thick=24, r=15, base=4, seam=.65),
              carved(*[(f"38,{y} 70,{y}", 3.6) for y in (13, 21.5, 30)], left=9, r=1.4), carved(soft(34, 49, 40, 25, 6), left=8, r=2),
              *[stone((f"{x},{61.5 - h} {x},{61.5 + h}", 4), thick=12, r=2, base=20) for x, h in ((40, 2.6), (47, 6.6), (54, 4), (61, 8), (68, 2.8))],
              carved(_ring(54, 90, 10, w=4), left=9, r=1.6), stone(disc(54, 90, 6, n=50), thick=16, r=5, base=22)],
    podcasts=[stone((_arc(54, 43, 31, 8, 172), 8.6), thick=17, r=4.3), stone(soft(48.5, 72, 11, 24, 3), thick=17, r=5), stone(soft(34.5, 2, 39, 64, 19.5), thick=26, r=15, base=9, seam=.65),
              carved(*[(f"41,{y} 67,{y}", 4) for y in (19, 30, 41)], left=11, r=1.6), stone(soft(28, 92, 52, 14, 7), thick=21, r=7, base=6, seam=.55)],
    radio=[stone(("80,38 97,5", 4.8), disc(97.5, 5, 4.6, n=50), thick=13, r=3, melt=1), stone(soft(3, 33, 102, 68, 12), thick=23, r=10, base=2),
           carved(disc(35, 67, 25, n=140), left=9, r=2), stone(disc(35, 67, 17.5, n=120), thick=18, r=11, base=9), carved(_ring(35, 67, 9, w=3.2), left=9, r=1.4),
           carved(soft(66, 43, 30, 15, 4), left=9, r=1.8), stone((("86,44 86,57"), 3.4), thick=12, r=2, base=20),
           stone(disc(81, 79, 11.5, n=70), thick=18, r=8, base=20, seam=.65), carved(("81,70 81,79", 3.4), left=9, r=1),
           *[stone(soft(x, 98, 12, 9, 3), thick=15, r=4) for x in (15, 81)]],
    tv=[stone(("40,24 24,4", 5), thick=14, r=2.5), stone(("62,24 82,3", 5), thick=14, r=2.5), stone(disc(24, 4, 4, n=40), thick=15, r=4), stone(disc(82, 3, 4, n=40), thick=15, r=4),
        stone(("26,86 17,104", 9), thick=16, r=4.5), stone(("82,86 91,104", 9), thick=16, r=4.5), stone(soft(2, 21, 104, 72, 17), thick=24, r=11, base=6, seam=.5),
        carved(soft(12, 31, 66, 52, 15), left=8, r=2.4), *[stone(disc(91.5, y, 6.4, n=50), thick=17, r=5.5, base=20, seam=.6) for y in (41, 59)],
        carved(("86,73 97,73", 2.6), ("86,80 97,80", 2.6), left=12, r=1)],
    translate=[stone(turned(soft(5, 6, 58, 58, 11), -9, 34, 35), thick=23, r=9),
               carved(turned([(17, 17), (51, 17), (51, 53), (17, 53)], -9, 34, 35), left=13, r=1.6),
               stone((turned("23.5,49 34,21 44.5,49", -9, 34, 35), 5.8), thick=14, r=2.9, base=16), stone((turned("28,39.5 40,39.5", -9, 34, 35), 5), thick=14, r=2.5, base=16),
               stone(turned(soft(45, 43, 60, 60, 11), 8, 75, 73), thick=24, r=9, base=17, seam=.75), carved(turned([(56, 54), (94, 54), (94, 92), (56, 92)], 8, 75, 73), left=13, r=1.6),
               *[stone((turned(q, 8, 75, 73), 5), thick=14, r=2.5, base=32) for q in ("75,57 75,63", "61,65 89,65", "83,65 78,76 71,83 62,88.5", "68,70 73,77 80,84 89,88.5")]],
    school=[stone([(26, 40)] + [(82, 40), (82, 70)] + _arc(54, 70, 28, 0, 180, 12) + [(26, 70)], thick=20, r=8), stone("54,8 57,9 105,30 108,33 105,36 57,54 54,55 51,54 3,36 0,33 3,30 51,9", thick=22, r=7, base=15, seam=.65),
            carved(("55,32 92,43", 3), left=10, r=1), stone(("90,42 92,45 92,76", 4.6), thick=12, r=2.3, base=30, seam=.6), stone(disc(54, 31, 6, n=50), thick=15, r=5, base=34, seam=.5),
            stone("89,74 95,74 100,95 97,98 87,98 84,95", thick=17, r=5, base=22, seam=.6), carved(("89,86 89,96", 2), ("95,86 95,96", 2), left=8, r=.7)],
    drawing=[stone(curve("52,16 82,22 100,44 98,64 82,72 72,80 76,94 60,102 32,98 10,80 4,56 16,30", True, 14), thick=23, r=9, holes=(disc(64, 86.5, 8, n=80),)),
             carved(disc(48, 34, 11, n=80), left=8, r=2), *[carved(disc(x, y, 8, n=70), left=9, r=2) for x, y in ((25, 47), (25, 70), (72, 40))],
             stone(("60,64 99,17", 8), thick=17, r=4, base=23, seam=.7), stone(("56,69 62,61.5", 10.6), thick=18, r=4, base=26, seam=.6),
             stone(_leaf(58, 66.5, 219, 23, 14), thick=18, r=6, base=25, seam=.6)],
)
# things to cook by, find with and keep safe
THINGS.update(
    recipes=[stone("2,20 6,18 54,26 102,18 106,20 106,95 102,98 54,105 6,98 2,95", thick=17, r=6), stone("8,15 30,14 50,20 54,25 54,95 48,91 30,88 8,89", thick=21, r=6, base=8, seam=.55),
             stone("100,15 78,14 58,20 54,25 54,95 60,91 78,88 100,89", thick=21, r=6, base=8, seam=.55), carved(("54,26 54,95", 2.6), left=12, r=1.4),
             carved(*[(f"16,{y} {x},{y + .09 * (x - 16)}", 4.4) for y, x in ((31, 45), (44, 45), (57, 39), (70, 45))], left=10, r=1.6),
             stone(("79,52 79,97", 7), thick=16, r=3.5, base=28, seam=.75), stone(disc(79, 37, 14, 18, n=100), thick=20, r=11, base=29, seam=.75), carved(disc(79, 36.5, 8.5, 12, n=80), left=12, r=4)],
    tickets=[stone(turned(_stub(4, 14, 92, 56, 64, 6.5), -14, 50, 37), thick=20, r=7), carved((turned("15,30 56,30", -14, 50, 37), 5), (turned("15,41 44,41", -14, 50, 37), 4), left=10, r=1.6),
             stone(turned(_stub(10, 46, 94, 50, 66, 7), 8, 57, 70), thick=24, r=8, base=18, seam=.75), *[carved((turned(f"76,{y} 76,{y + 3}", 8, 57, 70), 2.8), left=10, r=1.1) for y in (55, 64, 73, 82)],
             carved(turned(soft(19, 55, 46, 16, 4), 8, 57, 70), left=9, r=1.6), carved((turned("21,81 58,81", 8, 57, 70), 4.6), left=12, r=1.4)],
    flashlight=[*[stone((turned(turned("54,0 54,-10", d, 54, 24), 35), 7.4), thick=14, r=3.6) for d in (-46, 0, 46)],
                stone(turned(soft(40.5, 46, 27, 62, 8), 35), thick=20, r=11), stone(turned("29,24 79,24 80,29 67,52 41,52 28,29", 35), thick=19, r=9, base=5, seam=.6),
                stone(turned(soft(25, 12, 58, 14, 5), 35), thick=21, r=6, base=14, seam=.65), carved((turned("33,19 75,19", 35), 4), left=12, r=1.6),
                carved(turned(soft(49, 61, 10, 22, 5), 35), left=10, r=2), stone(turned(disc(54, 66, 3.6, n=30), 35), thick=14, r=3, base=20),
                *[carved((turned(f"45,{y} 63,{y}", 35), 2.6), left=14, r=1) for y in (90, 97)]],
    compass=[stone(_ring(54, 9, 8.5, w=6.4), thick=15, r=3.2), stone(soft(46, 11, 16, 12, 3), thick=17, r=5, base=4, seam=.5), stone(disc(54, 62, 46, n=160), thick=24, r=10, base=6, seam=.5),
             carved(disc(54, 62, 35, n=140), left=8, r=2.6), *[stone((turned("54,31 54,36", d, 54, 62), 4.6), thick=11, r=2.3, base=18) for d in (0, 90, 180, 270)],
             stone(turned("54,31 64,62 54,93 44,62", 42, 54, 62), thick=18, r=5.5, base=20), carved(turned("54,36 59.5,60 48.5,60", 42, 54, 62), left=9, r=1.4), stone(disc(54, 62, 6, n=50), thick=16, r=5, base=34, seam=.5)],
    scanner=[stone("6,13 10,9 70,9 86,20 88,24 88,45 84,49 68,53 16,53 6,44", thick=23, r=9), stone([(46, 50), (74, 49), (90, 98), (89, 102), (68, 107), (65, 105), (51, 58)], thick=22, r=9, base=2, seam=.6),
             stone("38,50 47,52 52,70 47,73 44,62 37,58", thick=14, r=3, base=4, seam=.4), carved(soft(10, 17, 13, 28, 4), left=9, r=1.8), carved(*[(f"{x},19 {x + 12},19", 3.4) for x in (38, 56)], left=13, r=1.4),
             carved(("32,31 78,31", 4.6), left=12, r=1.6), carved((curve("59,64 63,74 69,90", n=10), 4), left=11, r=1.4),
             stone(("4,63 24,59", 5), thick=13, r=2.5), stone(("4,79 26,70", 5), thick=13, r=2.5), stone(("13,93 31,81", 5), thick=13, r=2.5)],
    passwords=[stone(turned([(48, 47), (104, 47), (108, 51), (108, 57), (104, 61), (48, 61)], 45), thick=19, r=6.5),
               stone(turned("78,58 87,58 87,73 78,73", 45), thick=17, r=4, base=1), stone(turned("93,58 105,58 105,80 93,80", 45), thick=17, r=4.5, base=1),
               stone(turned(disc(28, 54, 29, n=140), 45), thick=25, r=10, base=5, seam=.6, holes=(turned(disc(21, 54, 11, n=80), 45),)),
               carved((turned(disc(28, 54, 21, n=100) + disc(28, 54, 21, n=100)[:1], 45), 3.6), left=13, r=1.6), carved((turned("62,54 96,54", 45), 3), left=10, r=1.2)],
    security=[stone(([(28, 58), (28, 30)] + _arc(54, 30, 26, 180, 360) + [(80, 30), (80, 58)], 13.5), thick=19, r=6.5), stone(soft(11, 45, 86, 60, 11), thick=25, r=11, base=5, seam=.65),
              carved(("19,56 89,56", 3), left=13, r=1.4), carved(disc(54, 74, 9, n=70), [(50, 77), (58, 77), (62, 93), (46, 93)], left=7, r=1.8)],
    assistant=[stone(soft(4, 84, 100, 18, 8), thick=21, r=8), stone(soft(9, 72, 90, 16, 6), thick=20, r=7, base=8, seam=.65),
               stone(_arc(54, 75, 43, 180, 360, 46), thick=27, r=22, base=10, seam=.65), carved((_arc(54, 75, 30, 198, 252, 33), 4.6), left=12, r=2),
               stone(("54,30 54,20", 9), thick=17, r=4.5, base=20), stone(soft(40, 8, 28, 14, 7), thick=20, r=7, base=28, seam=.65)],
    search=[stone(("70,70 100,100", 17), thick=22, r=8.5), stone(("68,68 80,80", 22), thick=22, r=7, base=7, seam=.65),
            stone(disc(43, 43, 41, n=160), thick=26, r=9, base=9, seam=.65), carved(disc(43, 43, 30, n=140), left=8, r=2.6), carved((_arc(43, 43, 20, 195, 255), 5.6), left=18, r=2.4)],
    downloads=[stone(curve("7,48 12,27 30,9 54,3 78,9 96,27 101,48", n=14) + [p for x in (89.25, 65.75, 42.25, 18.75) for p in _arc(x, 49, 11.75, 0, -180, 6)], thick=24, r=16),
               carved(curve("54,7 42,20 36,44", n=12), curve("54,7 66,20 72,44", n=12), left=12, r=1.6),
               *[stone((f"{a},47 {b},76", 3.8), thick=11, r=1.9) for a, b in ((11, 39), (37, 47), (71, 61), (97, 69))],
               stone(soft(31, 71, 46, 36, 6), thick=23, r=9, base=4, seam=.6), stone(soft(29, 69, 50, 11, 4), thick=18, r=4, base=17, seam=.55), carved(("54,71 54,104", 8), left=12, r=1.6)],
)
# things of home, rest and work
THINGS.update(
    cloud=[stone(*_puffs(69, 45, .88), thick=19, r=12, melt=4), stone(*_puffs(46, 76, 1.12), thick=27, r=17, base=10, seam=.65, melt=5)],
    home=[stone(soft(74, 10, 16, 40, 4), thick=20, r=6), stone("13,50 54,17 95,50 95,98 92,101 16,101 13,98", thick=21, r=7, base=2, seam=.4),
          stone(([(5, 52), (54, 11), (103, 52)], 14), thick=23, r=7, base=17, seam=.7),
          carved([(41, 101), (41, 72)] + _arc(54, 72, 13, 180, 360) + [(67, 101)], left=8, r=2), stone(disc(61, 82, 2.8, n=30), thick=13, r=2.6, base=14),
          carved(disc(54, 45, 8.5, n=60), left=9, r=2), stone(("54,37 54,53", 2.4), ("46,45 62,45", 2.4), thick=9, r=1.2, base=14),
          stone(soft(8, 98, 92, 10, 4), thick=20, r=5, base=12, seam=.5)],
    people=[*_bust(75, 28, .86, 4), *_bust(39, 40, 1.0, 24)],
    plants=[stone((_arc(42, 47, 17, 90, 180, 17) + [(25, 27)], 14), thick=18, r=7),
            stone((_arc(66, 58, 18, 90, 0, 16) + [(84, 36)], 14), thick=18, r=7),
            stone([(39, 76)] + _arc(54, 20, 15, 180, 360, 17) + [(69, 76)], thick=25, r=13, base=7, seam=.6),
            carved(("48,15 48,66", 2.6), ("60,15 60,66", 2.6), left=12, r=1.6),
            stone("28,76 80,76 74,103 70,106 38,106 34,103", thick=24, r=9, base=17, seam=.65), stone(soft(22, 66, 64, 15, 5), thick=21, r=6, base=26, seam=.65)],
    sleep=[stone(curve("3,73 16,76 34,73 54,71 74,73 92,76 105,73 100,84 99,91 101,99 106,108 90,104 72,106 54,108 36,106 18,104 2,108 7,99 9,91 8,84", True, 8), thick=25, r=17),
           carved((curve("12,81 17,86 24,89", n=8), 2.4), (curve("96,81 91,86 84,89", n=8), 2.4), (curve("12,101 17,97 24,95", n=8), 2.4), (curve("96,101 91,97 84,95", n=8), 2.4), left=17, r=1.6),
           stone(_moon(47, 40, 39, 68, 26, 33), thick=26, r=11, base=16, seam=.8)],
    calm=[stone(disc(54, 88, 40, 13, n=140), thick=17, r=6), stone(disc(54, 80, 53, 16, n=160), thick=22, r=7, base=4, seam=.55), carved(disc(54, 80, 45, 10.5, n=140), left=9, r=2.4),
          *[stone(_leaf(54, 80, d, l, w), thick=20, r=8, base=b, seam=.65) for d, l, w, b in ((-63, 50, 24, 10), (63, 50, 24, 11), (-33, 62, 27, 17), (33, 62, 27, 19), (0, 69, 31, 27))],
          carved(("54,66 54,24", 2.6), left=13, r=1.6)],
    sports=[*[stone(([(54 + d * (x - 54), y) for x, y in curve("80,19 99,17 104,31 94,46 75,53", n=12)], 8.6), thick=17, r=4.3) for d in (1, -1)],
            stone(soft(47, 58, 14, 28, 2), thick=19, r=6, base=2), stone([(22, 13), (86, 13)] + curve("84,32 77,49 65,62 54,67 43,62 31,49 24,32", n=12), thick=27, r=16, base=8, seam=.55),
            stone(soft(17, 6, 74, 12, 5), thick=21, r=6, base=18, seam=.65), stone(soft(33, 80, 42, 11, 3), thick=19, r=5, base=9, seam=.55), stone(soft(23, 89, 62, 17, 5), thick=23, r=7, base=9, seam=.6),
            carved([(54 + 15 * q * math.cos(math.radians(a)), 38 + 15 * q * math.sin(math.radians(a))) for a, q in ((-90 + 36 * i, 1 if i % 2 == 0 else .45) for i in range(10))], left=10, r=1.6)],
    work=[stone(("37,34 37,19 40,16 68,16 71,19 71,34", 9), thick=18, r=4.5), stone(soft(2, 30, 104, 70, 9), thick=22, r=9, base=2),
          stone("2,39 4,32 9,30 99,30 104,32 106,39 106,55 66,68 42,68 2,55", thick=23, r=8, base=15, seam=.7), stone(soft(44, 57, 20, 20, 5), thick=19, r=6, base=30, seam=.7),
          carved(("54,63 54,70", 4.4), left=9, r=1.2), *[carved((f"{x},86 {x + 8},86", 3.4), left=13, r=1.2) for x in (14, 86)]],
    gifts=[stone(soft(11, 50, 86, 55, 5), thick=21, r=8), stone(soft(4, 33, 100, 23, 5), thick=23, r=7, base=8, seam=.65),
           *[stone(turned(disc(x, 20, 23, 14, n=120), d, x, 20), thick=21, r=8, base=6, seam=.5, holes=(turned(disc(x, 20, 10, 4.6, n=80), d, x, 20),)) for d, x in ((24, 33), (-24, 75))],
           stone(soft(45, 33, 18, 24, 2), thick=14, r=4, base=23, seam=.6), stone(soft(45, 53, 18, 52, 2), thick=14, r=4, base=14, seam=.6), stone(soft(43, 17, 22, 18, 8), thick=19, r=8, base=30, seam=.65),
           carved(("54,61 54,99", 3), left=11, r=1.2)],
    tasks=[stone(soft(12, 10, 84, 96, 10), thick=21, r=8), carved(soft(21, 24, 66, 73, 4), left=12, r=2), stone(soft(24, 27, 60, 67, 3), thick=14, r=3, base=6),
           stone(soft(44, 0, 20, 15, 7), thick=18, r=5, base=16, seam=.5), stone(soft(31, 7, 46, 18, 5), thick=21, r=6, base=20, seam=.65),
           *[carved((f"30,{y} 35.5,{y + 5.5} 45,{y - 6}", 4.8), (f"53,{y} 76,{y}", 4.6), left=7, r=1.6) for y in (41, 61, 81)]],
    meetings=[*[p for x in (20, 88) for p in _bust(x, 24, .66, 2)], *_bust(54, 17, .86, 12),
              *[stone(soft(x, 76, 9, 28, 3), thick=18, r=4, base=28) for x in (15, 84)], stone(soft(1, 68, 106, 17, 7), thick=23, r=7, base=40, seam=.75)],
)
STYLE = dict(name="Alabaster", has=tuple(THINGS), draw=draw, halo=.3, edge=.8)

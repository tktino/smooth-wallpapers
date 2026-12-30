"""Pink plaster in low, hard sun: each thing is a small piece of architecture, made of walls, steps, niches and round openings. Nothing is shaded by hand. A thing is a relief: how far every dot stands out toward us. From that come the view (from the front, a little from above, the same for every part), the way each face leans, the long shadow of every edge, how much sky a corner still sees, and the pink that lit walls throw back into the shade. Still water lies where a thing has glass, a screen or an opening; at most one yellow ball.
  python3 -W ignore tools/styles/try.py plaster <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from pebbles import P, curve, disc, lin, step, turned
from patchwork import soft as _soft

F = np.float32
K, O = 9, 16                                                                     # dots to a unit; the empty border
W = 108 + 2 * O; G = W * K
ABOVE = .30                                                                      # how far from above we look
SUN = np.array([-.62, -.58, .47]); SUN = SUN / np.linalg.norm(SUN)               # from the upper left, low over the wall
DAY = dict(sun=((0, .24, .48, .72, .93, 1), "#B04E5C #EB917F #F9B7A5 #FFCDBB #FFD3C2 #FFF1E8"), shade=((0, .35, .7, 1), "#5C1A34 #8E3148 #B34F5E #CB7478"), back="#FF7455", water="#0B7C99 #22B4C4 #7BE3DF", mirror="#FF9A8E", gleam="#F2FFFB", ball="#B0600A #F4B20C #FFE534 #FFF9B0", glow=0.)
NIGHT = dict(sun=((0, .24, .48, .78, 1), "#3A2A56 #5E4A7C #866A97 #BC9FCB #DFCBE8"), shade=((0, .35, .7, 1), "#120C28 #21173C #31234F #43335F"), back="#7A4A88", water="#061A38 #0D3858 #2A6A8A", mirror="#5E4A7C", gleam="#C6DCF0", ball="#B86A1C #F0AC48 #FFD27C #FFEDB8", glow=1.)


def soft(x, y, w, h, r=8): return _soft(x, y, w, h, r, 24)


# ---- what a thing is made of; z is how far it stands out toward us

def wall(*shapes, z=20., r=2., melt=0., lean=None): return ("wall", shapes, z, r, melt, lean)
def niche(*shapes, z=6., r=.9, water=False): return ("niche", shapes, z, r, water, None)
def ball(x, y, r, z): return ("ball", (x, y, r), z, 0, 0, None)


Y_, X_ = np.mgrid[0:G, 0:G].astype(F); X_, Y_ = (X_ + .5) / K - O, (Y_ + .5) / K - O


def _inside(s):
    """How deep each dot lies inside a shape (a closed line, or a path and its width); below 0 outside."""
    x, y = X_[::3, ::3], Y_[::3, ::3]; rod = isinstance(s, tuple) and len(s) == 2 and not isinstance(s[1], (tuple, list)); q = P(s[0]) if rod else P(s); d = np.full(x.shape, 1e9, F); on = np.zeros(x.shape, bool)
    for (a, b), (c, e) in zip(q, q[1:] if rod else q[1:] + q[:1]):
        u, v = c - a, e - b; n = u * u + v * v
        if n < 1e-9: continue
        t = np.clip(((x - a) * u + (y - b) * v) / n, 0, 1); d = np.minimum(d, (x - a - t * u) ** 2 + (y - b - t * v) ** 2)
        if not rod and b != e: on ^= ((b > y) != (e > y)) & (x < u * (y - b) / v + a)
    d = np.sqrt(d); d = s[1] / 2 - d if rod else np.where(on, d, -d); g = (np.arange(G) - 1) / 3; i = np.clip(g.astype(int), 0, len(d) - 2); f = (g - i).astype(F); d = d[i] * (1 - f)[:, None] + d[i + 1] * f[:, None]; return d[:, i] * (1 - f) + d[:, i + 1] * f


def _all(shapes, melt=0.):
    d = _inside(shapes[0])
    for s in shapes[1:]: e = _inside(s); h = np.maximum(melt - np.abs(d - e), 0) / max(melt, 1e-6); d = np.maximum(d, e) + h * h * melt / 4
    return d


def _round(d, r): t = np.clip(r - d, 0, r); q = 1.06 * r; return q - np.sqrt(q * q - t * t)     # not quite a quarter of a circle: at the very edge that would be a cliff


def relief(parts):
    H = np.full((G, G), -99, F); M = np.zeros((G, G), np.uint8); B = []
    for kind, s, z, r, more, lean in parts:
        if kind == "ball":
            B.append((*s, z)); continue
        d = _all(s, more if kind == "wall" else 0.)
        if kind == "wall":
            h = np.where(d > 0, (z if lean is None else lean(X_, Y_)) - _round(d, r), -99); on = h > H; H = np.where(on, h, H); M[on] = 0
        else: H = np.where(d > 0, np.minimum(H, z), np.where(H > z, np.maximum(H - _round(-d, r), z), H)); M[d > 0] = 1 if more else 0
    return H, M, B


def _blur(a, s):
    f = np.fft.rfftfreq(a.shape[1]), np.fft.fftfreq(a.shape[0]); g = lambda v: np.exp(-2 * (math.pi * s * v) ** 2); return np.fft.irfft2(np.fft.rfft2(a) * g(f[0])[None] * g(f[1])[:, None], a.shape).astype(F)
def _ramp(v, r): xs, cs = r; cs = [lin(c) for c in cs.split()]; return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(F)


def see(parts):
    """What meets the eye at every dot: where it is, how it leans, whether the sun reaches it, how much sky it has."""
    H, M, B = relief(parts); top = int(H.max() * ABOVE * K) + 1; dz = 1 / (ABOVE * K); at = np.full((G, G), -1, np.int32); Z = np.zeros((G, G), F); side = np.zeros((G, G), bool); rows = np.arange(G * G, dtype=np.int32).reshape(G, G)
    for n in range(top, -1, -1):                                                 # from the nearest layer back to the wall behind
        z = n * dz; h = np.full((G, G), -99, F); h[n:] = H[:G - n]; steep = h > z + dz * 2.2; new = (at < 0) & (h >= max(z, .01)); at[new] = rows[new] - n * G; Z[new] = np.where(steep, z, h)[new]; side[new] = steep[new]
    hit = at >= 0; i = np.where(hit, at, 0); solid = np.maximum(H, -1.5); g = _blur(solid, .9); gy, gx = np.gradient(g); gy, gx = gy * K, gx * K
    b = _blur(solid, .8 * K); by, bx = np.gradient(b); l = np.maximum(np.hypot(bx, by), 1e-5)
    N = np.stack([-gx, -gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); E = np.stack([-bx / l, -by / l, np.zeros_like(l)], -1); f = step(.8, .35, N[..., 2:]) * np.hypot(N[..., :1], N[..., 1:2]); w = step(.8, .35, N[..., 2:]); N = np.concatenate([N[..., :2] * (1 - w) + E[..., :2] * f, N[..., 2:]], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); n = np.where(side[..., None], E.reshape(-1, 3)[i], N.reshape(-1, 3)[i]); q = np.where(side, np.clip(1 - Z / 4.5, 0, 1), 0) * .98; n = np.where(side[..., None], np.stack([n[..., 0] * np.sqrt(1 - q * q), n[..., 1] * np.sqrt(1 - q * q), -q], -1), n)   # the edge at the back is worn round too, and turns away from the sun
    m = np.where((M.ravel()[i] == 1) & ~side, 1, 0).astype(np.uint8); full = H.copy()
    start = i + np.where(side, np.round(n[..., 1] * .5 * K).astype(int) * G + np.round(n[..., 0] * .5 * K).astype(int), 0)                       # a wall seen from above asks from a little before it
    for x, y, R, mid in B:                                                       # a ball is seen as round as it is
        u, v = (X_ - x) / R, (Y_ - y - mid * ABOVE) / R; w = np.sqrt(np.maximum(1 - u * u - v * v, 0)); on = (w > 0) & (mid + R * w * .9 > Z); hit |= on; Z = np.where(on, mid + R * w, Z); m[on] = 2; n = np.where(on[..., None], np.stack([u, v, w], -1), n)
        c = np.clip(((v * R + y + O) * K).astype(int), 0, G - 1) * G + np.clip(((X_ + O) * K).astype(int), 0, G - 1); i = np.where(on, c, i); start = np.where(on, c, start); w = 1 - ((X_ - x) ** 2 + (Y_ - y) ** 2) / (R * R); full = np.maximum(full, np.where(w > 0, mid + R * np.sqrt(np.maximum(w, 0)), -99))
    flat, bare = full.ravel(), H.ravel(); j, start = i[hit], start[hit]; z = Z[hit]; m = m[hit]; own = m == 2; hi = float(full.max()); sun = np.zeros(len(j), F)
    for a, w in ((-1.6, .25), (0, .5), (1.6, .25)):                              # the sun is a small disk: its shadows are hard, but not cut
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = SUN[0] * c - SUN[1] * s, SUN[0] * s + SUN[1] * c; free = np.ones(len(j), bool); reach = hi / SUN[2]; t = .9
        while t < reach: o = int(round(v * t * K)) * G + int(round(u * t * K)); q = np.clip(start + o, 0, G * G - 1); free &= np.where(own, bare[q], flat[q]) < z + SUN[2] * t + .12; t += .22 + t * .006
        sun += w * free
    sky = np.zeros(len(j), F)
    for a in np.arange(12) * math.pi / 6:
        up = np.zeros(len(j), F)
        for t in (.7, 1.4, 2.4, 3.8, 5.6, 8, 11, 15, 20, 27): o = int(round(math.sin(a) * t * K)) * G + int(round(math.cos(a) * t * K)); up = np.maximum(up, (bare[np.clip(start + o, 0, G * G - 1)] - z) / t)
        sky += 1 - up / np.sqrt(1 + up * up)
    return hit, j, n[hit], z, m, sun, sky / 12, M


def paint(parts, night=False):
    c = NIGHT if night else DAY; hit, j, n, z, m, sun, sky, M = see(parts); face = n @ SUN; low = np.clip(face, 0, 1); lit = sun * step(-.02, .10, face); y, x = np.divmod(j, G)
    full = lambda v: (lambda a: (a.__setitem__(hit, v), a)[1])(np.zeros((G, G) + v.shape[1:], F)); g = np.random.default_rng(7); fine = _blur(g.normal(size=(G, G)).astype(F), 1.6); wide = _blur(g.normal(size=(G // 6 + 1,) * 2).astype(F), 5); wide = np.asarray(Image.fromarray(wide).resize((G, G), Image.BICUBIC), F)
    grain = 1 + .020 * np.clip(fine / fine.std(), -2.5, 2.5) + .018 * wide / wide.std(); grain = grain[hit][:, None]
    inside = np.maximum(_blur(hit.astype(F), 5 * K), .02); back = (_blur(full(lit * low), 5 * K) / inside)[hit]                            # light thrown back by the lit walls around
    shade = _ramp(sky * (.80 + .20 * np.clip(-n[:, 1] + .3, 0, 1)) - .10 * np.clip(n[:, 0] + n[:, 1], 0, 1), c["shade"]) + lin(c["back"]) * (np.clip(1.15 - sky, 0, 1) * back * .62)[:, None]
    C = (shade * (1 - lit)[:, None] + _ramp(low, c["sun"]) * (.90 + .10 * sky)[:, None] * lit[:, None]) * grain
    w = m == 1
    if w.any():                                                                  # still water: the wall above it hangs in it upside down
        on = M == 1; run = np.zeros((G, G), F)
        for r in range(1, G): run[r] = (run[r - 1] + 1) * on[r]
        tall = run.copy()
        for r in range(G - 2, -1, -1): tall[r] = np.where(on[r] & on[r + 1], tall[r + 1], tall[r])
        d = run.ravel()[j[w]] / K; h = np.maximum(tall.ravel()[j[w]] / K, 1); X, Y = x[w] / K, y[w] / K; v = d / h; edge = h * .30 + np.sin(X * .30 + 1) * .4 + np.sin(X * .11 + 2) * .4; hang = step(.5, -.5, d - edge)
        q = _ramp(v, ((0, .55, 1), c["water"])); s = sun[w]; q = q * (.52 + .48 * s)[:, None]; k = np.clip(hang, 0, 1) * .92; q = q * (1 - k)[:, None] + lin(c["mirror"]) * (k * (.42 + .58 * s))[:, None]
        near = np.abs(d - h * np.where(X % 23 > 11.5, .62, .76) + .25 * np.sin(X * .5)); a = step(.34, .10, near) * step(.15, .8, np.sin(X * .546)) * (.15 + .6 * s); C[w] = q * (1 - a)[:, None] + lin(c["gleam"]) * a[:, None]     # a few still, level streaks, none of them bent
    b = m == 2
    if b.any():
        v = np.clip(low[b] * (.25 + .75 * lit[b]) + .16 * sky[b], 0, 1); C[b] = _ramp(v if not night else .45 + .5 * np.clip(n[b][:, 2], 0, 1), ((0, .38, .72, 1), c["ball"])) + (lin("#F0705A") * (np.clip(.25 - low[b], 0, 1) * .7)[:, None] if not night else 0)
        if night: near = _blur(full(b.astype(F)), 4.5 * K)[hit] + .5 * _blur(full(b.astype(F)), 11 * K)[hit]; C += lin("#FF9A5C") * (np.clip(near, 0, .8) * .75 * ~b * (.5 + .5 * sky))[:, None]
    return full(np.clip(C, 0, 1)), hit.astype(F)


@lru_cache(4)
def whole(job, night=False):
    """Seen, cut out, and made to fill 101 of 108 units."""
    c, a = paint(THINGS[job], night); r, s = np.nonzero(a); x0, x1, y0, y1 = s.min(), s.max() + 1, r.min(), r.max() + 1; e = max(x1 - x0, y1 - y0); k = int(round(e * 108 / 101)); o = np.zeros((k, k, 4), F); y, x = (k - y1 + y0) // 2, (k - x1 + x0) // 2
    o[y:y + y1 - y0, x:x + x1 - x0, :3] = c[y0:y1, x0:x1]; o[y:y + y1 - y0, x:x + x1 - x0, 3] = a[y0:y1, x0:x1]; return o


def draw(job, px, night=False):
    im = whole(job, bool(night)); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.BICUBIC)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al)
    return Image.fromarray((np.concatenate([np.clip(q[..., :3] / np.maximum(al, 1e-3), 0, 1) ** (1 / 2.2), al], -1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things

def _across(q): return turned(q, -45)
def _cap(d, q): return [(54 + d * (x - 54), y) for x, y in P(q)]


THINGS = dict(
    phone=[wall((_across([(x, 28 + .0083 * (x - 54) ** 2) for x in range(13, 96)]), 25), z=20, r=2.6), niche((_across([(x, 28 + .0083 * (x - 54) ** 2) for x in range(39, 70)]), 9.5), z=6), *[p for d in (1, -1) for p in (wall(_across(_cap(d, soft(0, 28, 36, 38, 17.5))), z=29, r=3), niche(_across(disc(54 - d * 36, 47, 10, n=140)), z=11))]],
    messages=[wall(soft(2, 6, 68, 50, 16), "14,46 34,50 12,69", z=17, r=2.6, melt=2), niche(soft(10.5, 14.5, 51, 33, 9), z=6), wall(soft(32, 39, 74, 50, 16), "74,82 94,78 97,104", z=28, r=3, melt=2), *[niche(disc(x, 64, 7.4, n=100), z=16) for x in (50, 69, 88)], ball(88, 64, 6.8, 27)],
    camera=[wall(soft(30, 12, 48, 30, 4), z=13), wall(soft(38, 6, 32, 30, 3), z=19), wall(soft(4, 26, 100, 70, 8), z=22, r=3), wall(disc(54, 62, 32, n=160), z=31, r=2.6), niche(disc(54, 62, 24, n=160), z=20), niche(disc(54, 62, 17.5, n=160), z=11, water=True), ball(18, 18, 9, 9)],
    calendar=[wall(soft(5, 16, 98, 88, 7), z=20, r=3), wall(soft(5, 16, 98, 23, 7), z=30, r=2.8), *[wall(soft(x - 5.5, 4, 11, 27, 5.5), z=37, r=3.4) for x in (31, 77)], *[niche(soft(x - 7.5, y - 6.5, 15, 13, 1.5), z=8) for y in (53, 71, 89) for x in (20, 42.7, 65.3, 88)], ball(65.3, 71, 7, 19)],
    music=[wall(("41,28 41,86", 12), ("93,16 93,74", 12), z=11, r=2.6), wall("35,15 99,2 99,26 35,39", z=27, r=2.6), *[p for x, y in ((25, 87), (77, 75)) for p in (wall(turned(disc(x, y, 22, 17, n=140), -18, x, y), z=18, r=3.4), wall(turned(disc(x - 3, y - 2.4, 13.5, 9.5, n=140), -18, x, y), z=27, r=3))]],
    home=[wall(soft(75, 8, 15, 40, 2), z=14), wall("14,50 54,16 94,50 94,98 14,98", z=16), wall("54,5 107,49 98,59 54,23 10,59 1,49", z=27, r=2.4), niche([(38, 98), (38, 72)] + [(54 + 16 * math.cos(t), 72 + 16 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 24)] + [(70, 98)], z=4, water=True), wall(soft(28, 90, 52, 13, 1.5), z=22), wall(soft(20, 97, 68, 9, 1.5), z=29)],
)
STYLE = dict(name="Pink Plaster", has=tuple(THINGS), draw=draw, halo=.9, edge=.35)

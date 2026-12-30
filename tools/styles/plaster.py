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
CRISP = .55                                                                      # edges as on a wall, not as on soap
ABOVE = .30                                                                      # how far from above we look
SUN = np.array([-.62, -.58, .47]); SUN = SUN / np.linalg.norm(SUN)               # from the upper left, low over the wall
DAY = dict(sun=((0, .24, .48, .72, .93, 1), "#8E3A52 #CB6358 #EC917C #F8B29D #FCC7B3 #FFECDD"), shade=((0, .35, .7, 1), "#3A1136 #5F1F49 #83345C #A24E69"), back="#F0607A", water="#0A6F8E #1FB2C2 #9CF0E4", mirror="#C85A5E", gleam="#F6FFFC", ball="#B0600A #F4B20C #FFE534 #FFF9B0", glow=0.)
NIGHT = dict(sun=((0, .24, .48, .72, .93, 1), "#643852 #AC6A6C #ECA795 #FCC5AB #FFD6BC #FFF1DF"), shade=((0, .35, .7, 1), "#150C2E #251843 #3A285C #523E6C"), back="#A0507A", water="#061A38 #11486A #4A9CB0", mirror="#5E3A5C", gleam="#FFE3C0", ball="#B86A1C #F0AC48 #FFD27C #FFEDB8", glow=1.)


def soft(x, y, w, h, r=8): return _soft(x, y, w, h, r, 24)


# ---- what a thing is made of; z is how far it stands out toward us

def wall(*shapes, z=20., r=2., melt=0., lean=None): return ("wall", shapes, z, r * CRISP, melt, lean)
def niche(*shapes, z=6., r=.9, water=None): return ("niche", shapes, z, r, water, None)     # water: how far down its level line lies, 0 at the top of the opening, 1 at the foot
def ball(x, y, r, z): return ("ball", (x, y, r), z, 2, 0, None)
def knob(x, y, r, z): return ("ball", (x, y, r), z, 3, 0, None)                    # a ball of plaster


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
    H = np.full((G, G), -99, F); M = np.zeros((G, G), np.uint8); B = []; V = np.zeros((G, G, 2), F)
    for kind, s, z, r, more, lean in parts:
        if kind == "ball":
            B.append((*s, z, r)); continue
        d = _all(s, more if kind == "wall" else 0.)
        if kind == "wall":
            h = np.where(d > 0, (z if lean is None else lean(X_, Y_)) - _round(d, r), -99); on = h > H; H = np.where(on, h, H); M[on] = 0
        else:
            H = np.where(d > 0, np.minimum(H, z), np.where(H > z, np.maximum(H - _round(-d, r), z), H)); on = d > 0; M[on] = 0
            if more is not None:
                x, y = X_[on], Y_[on]; a, b = y.min() + more * (y.max() - y.min()), y.max(); V[on] = np.stack([(x - x.min()) / (x.max() - x.min()), (y - a) / (b - a)], -1); M[on & (V[..., 1] > -.06)] = 1
    return H, M, B, V


def _blur(a, s):
    f = np.fft.rfftfreq(a.shape[1]), np.fft.fftfreq(a.shape[0]); g = lambda v: np.exp(-2 * (math.pi * s * v) ** 2); return np.fft.irfft2(np.fft.rfft2(a) * g(f[0])[None] * g(f[1])[:, None], a.shape).astype(F)
def _ramp(v, r): xs, cs = r; cs = [lin(c) for c in cs.split()]; return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(F)


def see(parts):
    """What meets the eye at every dot: where it is, how it leans, whether the sun reaches it, how much sky it has."""
    H, M, B, V = relief(parts); top = int(H.max() * ABOVE * K) + 1; dz = 1 / (ABOVE * K); at = np.full((G, G), -1, np.int32); Z = np.zeros((G, G), F); side = np.zeros((G, G), bool); rows = np.arange(G * G, dtype=np.int32).reshape(G, G)
    for n in range(top, -1, -1):                                                 # from the nearest layer back to the wall behind
        z = n * dz; h = np.full((G, G), -99, F); h[n:] = H[:G - n]; steep = h > z + dz * 2.2; new = (at < 0) & (h >= max(z, .01)); at[new] = rows[new] - n * G; Z[new] = np.where(steep, z, h)[new]; side[new] = steep[new]
    hit = at >= 0; i = np.where(hit, at, 0); solid = np.maximum(H, -1.5); g = _blur(solid, .9); gy, gx = np.gradient(g); gy, gx = gy * K, gx * K
    b = _blur(solid, .8 * K); by, bx = np.gradient(b); l = np.maximum(np.hypot(bx, by), 1e-5)
    N = np.stack([-gx, -gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); E = np.stack([-bx / l, -by / l, np.zeros_like(l)], -1); f = step(.8, .35, N[..., 2:]) * np.hypot(N[..., :1], N[..., 1:2]); w = step(.8, .35, N[..., 2:]); N = np.concatenate([N[..., :2] * (1 - w) + E[..., :2] * f, N[..., 2:]], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); n = np.where(side[..., None], E.reshape(-1, 3)[i], N.reshape(-1, 3)[i]); q = np.where(side, np.clip(1 - Z / 4.5, 0, 1), 0) * .98; n = np.where(side[..., None], np.stack([n[..., 0] * np.sqrt(1 - q * q), n[..., 1] * np.sqrt(1 - q * q), -q], -1), n)   # the edge at the back is worn round too, and turns away from the sun
    m = np.where((M.ravel()[i] == 1) & ~side, 1, 0).astype(np.uint8); full = H.copy()
    start = i + np.where(side, np.round(n[..., 1] * .5 * K).astype(int) * G + np.round(n[..., 0] * .5 * K).astype(int), 0)                       # a wall seen from above asks from a little before it
    for x, y, R, mid, of in B:                                                       # a ball is seen as round as it is
        u, v = (X_ - x) / R, (Y_ - y - mid * ABOVE) / R; w = np.sqrt(np.maximum(1 - u * u - v * v, 0)); on = (w > 0) & (mid + R * w * .9 > Z); hit |= on; Z = np.where(on, mid + R * w, Z); m[on] = of; n = np.where(on[..., None], np.stack([u, v, w], -1), n)
        c = np.clip(((v * R + y + O) * K).astype(int), 0, G - 1) * G + np.clip(((X_ + O) * K).astype(int), 0, G - 1); i = np.where(on, c, i); start = np.where(on, c, start); w = 1 - ((X_ - x) ** 2 + (Y_ - y) ** 2) / (R * R); full = np.maximum(full, np.where(w > 0, mid + R * np.sqrt(np.maximum(w, 0)), -99))
    flat, bare = full.ravel(), H.ravel(); j, start = i[hit], start[hit]; z = Z[hit]; m = m[hit]; own = m >= 2; hi = float(full.max()); sun = np.zeros(len(j), F)
    for a, w in ((-1.6, .25), (0, .5), (1.6, .25)):                              # the sun is a small disk: its shadows are hard, but not cut
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = SUN[0] * c - SUN[1] * s, SUN[0] * s + SUN[1] * c; free = np.ones(len(j), bool); reach = hi / SUN[2]; t = .9
        while t < reach: o = int(round(v * t * K)) * G + int(round(u * t * K)); q = np.clip(start + o, 0, G * G - 1); free &= np.where(own, bare[q], flat[q]) < z + SUN[2] * t + .12; t += .22 + t * .006
        sun += w * free
    sky = np.zeros(len(j), F)
    for a in np.arange(12) * math.pi / 6:
        up = np.zeros(len(j), F)
        for t in (.7, 1.1, 1.6, 2.2, 3, 3.9, 5, 6.2, 7.6, 9.2, 11, 13, 15.3, 18, 21, 24.5): o = int(round(math.sin(a) * t * K)) * G + int(round(math.cos(a) * t * K)); up = np.maximum(up, (bare[np.clip(start + o, 0, G * G - 1)] - z) / t)
        sky += 1 - up / np.sqrt(1 + up * up)
    return hit, j, n[hit], z, m, sun, sky / 12, V


def paint(parts, night=False):
    c = NIGHT if night else DAY; hit, j, n, z, m, sun, sky, V = see(parts); face = n @ SUN; low = np.clip(face, 0, 1) * (1 - .20 * step(.35, .9, -n[:, 0])) * np.where(m == 3, .82, 1); lit = sun * step(-.02, .10, face); y, x = np.divmod(j, G)
    full = lambda v: (lambda a: (a.__setitem__(hit, v), a)[1])(np.zeros((G, G) + v.shape[1:], F)); g = np.random.default_rng(7); fine = _blur(g.normal(size=(G, G)).astype(F), 1.6); wide = _blur(g.normal(size=(G // 6 + 1,) * 2).astype(F), 5); wide = np.asarray(Image.fromarray(wide).resize((G, G), Image.BICUBIC), F)
    grain = 1 + .020 * np.clip(fine / fine.std(), -2.5, 2.5) + .018 * wide / wide.std(); grain = grain[hit][:, None]
    inside = np.maximum(_blur(hit.astype(F), 5 * K), .02); back = (_blur(full(lit * low), 5 * K) / inside)[hit]                            # light thrown back by the lit walls around
    shade = _ramp(sky * (.80 + .20 * np.clip(-n[:, 1] + .3, 0, 1)) - .10 * np.clip(n[:, 0] + n[:, 1], 0, 1), c["shade"]) + lin(c["back"]) * (np.clip(1.15 - sky, 0, 1) * back * .62)[:, None]
    C = (shade * (1 - lit)[:, None] + _ramp(low, c["sun"]) * (.90 + .10 * sky)[:, None] * lit[:, None]) * grain
    w = m == 1
    if w.any():                                                                  # one level surface: deep under the wall at the back, clear and light in front
        u, v = V.reshape(-1, 2)[j[w]].T; sh = sun[w]; q = _ramp(v, ((0, .45, 1), c["water"])); k = step(.20, .02, v) * .35; q = q * (1 - k)[:, None] + lin(c["mirror"]) * k[:, None]; q = q * (.52 + .48 * sh)[:, None]; tall = np.maximum(1 / np.maximum(np.abs(np.gradient(V[..., 1], axis=0)).ravel()[j[w]] * K, 1e-3), 4); a = np.zeros(len(v), F)
        for at, l, r in ((.30, .14, .46), (.52, .50, .90), (.76, .28, .62)): a += step(.42, .14, np.abs(v - at) * tall) * step(l, l + .10, u) * step(r, r - .10, u)
        a = np.clip(a, 0, 1) * (.22 + .63 * sh); q = q * (1 - a)[:, None] + lin(c["gleam"]) * a[:, None]; t = step(-.03, .03, v)[:, None]; C[w] = C[w] * (1 - t) + q * t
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


def _arch(x, top, w, foot): return [(x - w / 2, foot)] + [(x + w / 2 * math.cos(t), top + w / 2 + w / 2 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 40)] + [(x + w / 2, foot)]
def _bow(a, b, y=30, k=.0083): return [(x, y + k * (x - 54) ** 2) for x in np.linspace(a, b, 60)]


def _arc(x, y, r, a, b, ry=None): return [(x + r * math.cos(math.radians(t)), y + (ry or r) * math.sin(math.radians(t))) for t in np.linspace(a, b, 60)]
def _cog(x, y, r, n, d=.2): return [(x + r * q * math.cos(2 * math.pi / n * (i + a)), y + r * q * math.sin(2 * math.pi / n * (i + a))) for i in range(n) for a, q in ((-.30, 1 - d), (-.20, 1), (.20, 1), (.30, 1 - d))]
def _leaf(x, y, deg, l, w): return turned([(x + s * w / 2 * math.sin(math.pi * t) ** .8, y - l * t) for s, r in ((1, np.linspace(0, 1, 30)), (-1, np.linspace(1, 0, 30))) for t in r], deg, x, y)
def _heart(x, y, k): return [(x + k * 16 * math.sin(t) ** 3, y - k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
def _pipe(x, r, z, h): return lambda X, Y: z + h * np.sqrt(np.clip(1 - ((X - x) / r) ** 2, 0, 1))
def _fold(X, Y): return np.interp(X, (4, 37, 71, 104), (8, 19, 8, 19))
def _puffs(x, y, k): return [disc(x - 24 * k, y - 4 * k, 17 * k, n=100), disc(x, y - 17 * k, 23 * k, n=120), disc(x + 26 * k, y - 3 * k, 16 * k, n=100), soft(x - 41 * k, y - 10 * k, 83 * k, 23 * k, 11 * k)]
def _bust(x, y, k, z): return [wall(soft(x - 6 * k, y + 14 * k, 12 * k, 22 * k, 1), z=z), wall(_arch(x, y + 28 * k, 78 * k, y + 72 * k), z=z), wall(_arch(x, y + 38 * k, 50 * k, y + 72 * k), z=z + 7), knob(x, y + 1, 19 * k, z + 4)]
def _stub(x, y, w, h, p, r): return [(x, y), (x + p - r, y)] + _arc(x + p, y, r, 180, 0)[1:-1] + [(x + p + r, y), (x + w, y), (x + w, y + h), (x + p + r, y + h)] + _arc(x + p, y + h, r, 0, -180)[1:-1] + [(x + p - r, y + h), (x, y + h)]
def _moon(x, y, R, a, b, q):
    """What a circle leaves of another one."""
    d = math.hypot(a - x, b - y); w = math.degrees(math.atan2(b - y, a - x)); o = math.degrees(math.acos((R * R + d * d - q * q) / (2 * R * d))); i = math.degrees(math.acos((q * q + d * d - R * R) / (2 * q * d)))
    return _arc(x, y, R, w + o, w + 360 - o) + _arc(a, b, q, w + 180 + i, w + 180 - i)[1:-1]
def _book(x, y, w, h, z): return [wall(soft(x, y, w, h, 1), z=z), niche([(x + 13, y + 4.5), (x + w + 2, y + 4.5), (x + w + 2, y + h - 4.5), (x + 13, y + h - 4.5)], z=z - 3.5)]
def _ribbon(X, Y): t = np.clip((Y - 59.5) / 8, 0, 1); return 24 + 10.6 * np.sin(t * math.pi / 2)          # comes out of the pages, rolls once over the edge, then hangs
def _tip(q, deg): return turned([q], deg)[0]
def _wheel(x, y, r, z): return [wall(disc(x, y, r, n=120), z=z), niche(disc(x, y, r * .70, n=100), z=z - 7), wall(disc(x, y, r * .34, n=80), z=z + 3)]


# each has at least one of the three things the house by the pool is made of: an arch, steps, a long hard shadow; and at most one accent, water or the ball
THINGS = dict(
    phone=[*[wall(_across(_cap(d, q)), z=z, r=2.) for d in (1, -1) for q, z in (("2,46 34,46 34,58 2,58", 27), ("-4,57 40,57 40,69 -4,69", 33))], wall((_across(_bow(8, 100)), 25), z=22, r=2.4), niche((_across(_bow(20, 88)), 8.5), z=12, water=-.10)],
    messages=[wall(soft(2, 6, 68, 50, 13), "14,46 34,50 12,69", z=15, melt=2), wall(soft(32, 39, 74, 50, 13), "74,82 94,78 97,104", z=28, r=2.4, melt=2), *[niche(_arch(x, 53, 14, 76), z=15) for x in (50, 69, 88)], ball(88, 66, 6.6, 23)],
    mail=[wall(soft(3, 18, 102, 74, 4), z=16, r=2.4), niche(("8,88 40,58", 2.4), ("100,88 68,58", 2.4), z=11), wall([(3, 20), (105, 20), (58, 62), (50, 62)], z=25), ball(54, 58, 9, 24)],
    camera=[wall(soft(28, 14, 52, 30, 2), z=12), wall(soft(36, 7, 36, 30, 2), z=18), wall(soft(9, 18, 17, 20, 2), z=14), wall(soft(4, 26, 100, 70, 5), z=22, r=2.4), wall(disc(54, 62, 32, n=160), z=31), niche(disc(54, 62, 25, n=160), z=23), niche(disc(54, 62, 19.5, n=160), z=14, water=.42)],
    photos=[wall(soft(3, 12, 102, 84, 3), z=18, r=2.4), niche(soft(13, 22, 82, 64, 1), z=7), wall("13,74 13,66 36,40 64,74", z=11), wall("40,74 68,50 95,70 95,74", z=15), wall(disc(78, 36, 6.5, n=80), z=12, r=6), niche(soft(13, 72, 82, 14, 1), z=8, water=-.10)],
    maps=[wall("4,34 37,24 71,34 104,24 104,92 71,102 37,92 4,102", z=20, lean=_fold), niche((curve("14,88 26,70 44,80 58,84", n=12), 4), z=7), wall(disc(68, 24, 22, n=140), "47,32 89,32 68,72", z=34, r=2.4), niche(disc(68, 24, 12, n=100), z=25), ball(68, 24, 9.5, 27)],
    calendar=[wall(soft(5, 16, 98, 88, 4), z=20, r=2.4), wall(soft(5, 16, 98, 22, 4), z=30), *[wall(soft(x - 5.5, 4, 11, 27, 5.5), z=37, r=3) for x in (31, 77)], *[niche(_arch(x, y - 8, 14, y + 7), z=7) for y in (52, 71, 90) for x in (20, 42.7, 65.3, 88)], ball(65.3, 71.5, 6.4, 17)],
    clock=[wall(("27,88 17,103", 9), ("81,88 91,103", 9), z=12), *[wall(turned(_arch(54, -6, 28, 10), d, 54, 56), z=13) for d in (-40, 40)], wall(soft(50, 4, 8, 14, 2), z=12), wall(disc(54, 56, 43, n=160), z=20, r=2.4), niche(disc(54, 56, 35, n=160), z=12), *[wall(soft(x - 2.5, y - 2.5, 5, 5, .5), z=14) for x, y in ((54, 28), (82, 56), (54, 84), (26, 56))], wall(("54,56 54,33", 6), z=20), wall(("54,56 71,66", 6), z=20), wall(disc(54, 56, 5.5, n=80), z=24)],
    music=[wall(("41,28 41,84", 12), ("93,16 93,74", 12), z=11), wall("35,15 99,2 99,26 35,39", z=27), *[wall(turned(disc(77 - k, 75 - .8 * k, a, b, n=140), -18, 77, 75), z=z, r=2.2) for k, a, b, z in ((0, 22, 17, 17), (2.4, 13.5, 9.5, 25))], ball(27, 82, 19, 12)],
    video=[wall(soft(5, 40, 98, 60, 3), z=17, r=2.4), wall(soft(5, 40, 98, 14, 1), z=22), niche("44,61 44,93 73,77", z=5), wall(turned("5,24 103,24 103,38 5,38", -13, 8, 38), z=29), *[niche(turned(f"{x + 9},24 {x + 19},24 {x + 10},38 {x},38", -13, 8, 38), z=20) for x in (14, 37, 60, 81)]],
    browser=[wall((_arc(54, 42, 43, 58, 304), 6), z=12), wall(soft(48, 82, 12, 14, 1), z=14), wall(disc(54, 42, 35, n=160), z=21, r=2.4), niche(disc(54, 42, 31, n=160), z=15, water=-.10), wall(curve("30,24 44,16 54,20 50,30 56,36 46,46 40,60 34,48 26,40", True), z=21), wall(curve("64,40 74,34 82,42 80,54 70,64 64,54", True), z=21), wall(curve("62,18 70,20 72,26 64,27", True), z=21), wall(soft(31, 92, 46, 8, 1), z=21), wall(soft(22, 99, 64, 8, 1), z=28)],
    files=[wall(soft(5, 14, 96, 76, 3), soft(5, 6, 42, 20, 3), z=9), wall(soft(13, 22, 80, 50, 1), z=15), wall(soft(3, 38, 102, 60, 4), z=27, r=2.4), niche(soft(38, 54, 32, 10, 5), z=17)],
    weather=[ball(79, 29, 22, 20), *[wall((f"{x + 4},72 {x - 5},100", 5.6), z=11) for x in (30, 54, 78)], wall(disc(26, 58, 21, n=120), disc(52, 41, 26, n=140), disc(83, 58, 20, n=120), soft(5, 52, 98, 27, 12), z=17), wall(disc(31, 63, 12, n=100), disc(51, 52, 17, n=100), disc(71, 64, 10.5, n=100), soft(19, 59, 62.5, 16, 8), z=25)],
    settings=[wall(_cog(83, 25, 24, 8, .24), z=11), niche(disc(83, 25, 8, n=80), z=-99), wall(_cog(42, 64, 42, 10, .2), z=24, r=2.4), niche(disc(42, 64, 25, n=140), z=17), wall(disc(42, 64, 18, n=120), z=27), niche(disc(42, 64, 9.5, n=100), z=-99)],
    store=[wall(soft(12, 34, 84, 64, 1), z=12), niche(soft(20, 62, 32, 26, 1), z=6, water=-.10), niche(_arch(75, 60, 21, 98), z=2), wall("12,8 96,8 105,36 3,36", *[(f"{x},34 {x},39", 20.2) for x in (13.2, 33.6, 54, 74.4, 94.8)], z=28), *[niche((f"{a},8 {b},46", 2), z=22) for a, b in ((29, 23.4), (45.5, 43.8), (62.5, 64.2), (79, 84.6))], wall(soft(5, 95, 98, 10, 1), z=22)],
    notes=[wall(soft(14, 6, 76, 98, 4), z=16, r=2.4), niche(soft(27, 13, 56, 84, 1), z=11), *[niche((f"36,{y} {x},{y}", 3.6), z=5) for y, x in ((30, 74), (45, 74), (60, 66))], *[wall((f"8,{y} 24,{y}", 6), z=23) for y in (20, 40, 60, 80)], wall(turned(soft(73, 26, 13, 52, 1), 34, 79, 60), z=33), wall(turned("73,78 86,78 79.5,94", 34, 79, 60), z=30)],
    calculator=[wall(soft(13, 2, 82, 104, 5), z=15, r=2.4), niche(soft(22, 11, 64, 22, 2), z=8, water=-.10), *[wall(soft(x, y, 17, 14, 2), z=22) for y in (41, 61, 81) for x in (22, 45.5)], wall(soft(69, 41, 17, 14, 2), z=22), wall(soft(69, 61, 17, 34, 2), z=22)],
    games=[wall(soft(8, 28, 92, 46, 21), ("24,52 15,84", 27), ("84,52 93,84", 27), z=20, r=3, melt=8), niche(soft(18, 45, 26, 9, 1), soft(26.5, 36.5, 9, 26, 1), z=9), wall(disc(68, 50, 5.6, n=60), z=26), wall(disc(88, 50, 5.6, n=60), z=26), wall(disc(78, 60, 5.6, n=60), z=26), ball(78, 39.5, 6.4, 22), *[p for x in (43, 65) for p in (wall(disc(x, 72, 8.5, n=80), z=26), niche(disc(x, 72, 5, n=80), z=22))]],
    health=[wall(_heart(54, 48, 3.1), z=20, r=2.6), niche(_heart(54, 48, 2.45), z=9, water=-.10), wall(("6,52 34,52 43,36 55,72 65,44 71,52 102,52", 6), z=22)],
    contacts=[wall(soft(45, 36, 18, 26, 2), z=14), wall(_arch(54, 53, 92, 105), z=14), wall(_arch(54, 67, 58, 105), z=23), knob(54, 23, 22, 17)],
    wallet=[wall(soft(10, 14, 80, 30, 3), z=8), wall(soft(4, 24, 98, 74, 7), z=17, r=2.6), niche(("12,36 94,36", 2.4), ("12,86 94,86", 2.4), z=13), wall(soft(62, 48, 45, 26, 9), z=27), ball(79, 61, 7.5, 27)],
    bank=[wall(soft(12, 38, 84, 50, 1), z=15), *[niche(_arch(x, 45, 15.5, 88), z=10, water=.26) for x in (29.3, 54, 78.7)], *[wall((f"{x},44 {x},84", 9), z=19) for x in (17, 41.7, 66.3, 91)], wall("54,1 107,32 107,41 1,41 1,32", z=25), niche("54,11 84,29 24,29", z=15), wall(soft(7, 84, 94, 10, 1), z=27), wall(soft(1, 93, 106, 11, 1), z=35)],
    shopping=[wall("16,38 92,38 99,104 9,104", z=18, r=2.4), wall("16,38 92,38 93,48 15,48", z=23), wall(([(34, 58)] + _arc(54, 24, 20, 180, 360) + [(74, 58)], 7), z=31)],
    food=[wall(("13,40 13,101", 9), z=14), wall(soft(2, 27, 22, 19, 9), *[(f"{x},8 {x},34", 5.6) for x in (4.8, 13, 21.2)], z=14), wall(curve("90,6 99,10 104,24 104,44 100,56 90,58", n=12), ("94.5,50 94.5,101", 9.5), z=14), wall(disc(55, 55, 30, n=160), z=17), niche(disc(55, 55, 24.5, n=160), z=12.5), niche(disc(55, 55, 18.5, n=160), z=8), ball(55, 55, 9.5, 8)],
    flights=[wall(turned("54,30 106,64 106,75 54,60 2,75 2,64", 45), z=13), wall(turned("54,80 78,97 78,105 54,97 30,105 30,97", 45), z=13), *[wall(turned(soft(x, 40, 9, 20, 4), 45), z=20) for x in (22, 77)], wall(turned(soft(45.5, 0, 17, 104, 8.5), 45), z=26, r=5)],
    travel=[wall(("36,34 36,16 72,16 72,34", 8), z=13), wall(soft(4, 28, 100, 70, 8), z=18, r=2.6), *[wall(soft(x, 28, 12, 70, 1), z=25) for x in (18, 78)], wall(soft(42, 40, 24, 22, 3), z=23), ball(54, 52, 7.5, 24)],
    car=[wall("8,52 14,22 58,22 82,52", z=16, r=2.4), wall(soft(3, 42, 60, 38, 6), soft(40, 48, 66, 32, 9), z=22, r=2.4), *[niche(_arch(x, 27, w, 47), z=11, water=.12) for x, w in ((28, 20), (54, 20))], *[p for x in (27, 81) for p in (niche(_arch(x, 61, 38, 84), z=8), *_wheel(x, 82, 16, 23))], wall(disc(99, 58, 6, n=80), z=28), wall(soft(-1, 66, 10, 9, 2), z=27), wall(soft(99, 68, 9, 8, 2), z=27)],
    train=[wall(soft(30, 36, 66, 38, 8), z=20, r=8), wall(soft(70, 14, 13, 28, 1), z=17), wall(soft(65, 6, 23, 12, 1), z=23), wall(_arch(54, 24, 15, 42), z=17), wall(soft(5, 18, 36, 66, 1), z=23), wall(soft(0, 10, 46, 10, 2), z=30), niche(_arch(23, 28, 21, 54), z=17, water=.12), wall(soft(3, 70, 96, 13, 1), z=26), wall("92,72 100,72 109,96 88,96", z=22), *_wheel(23, 88, 16, 31), *_wheel(54, 91, 12.5, 31), *_wheel(80, 91, 12.5, 31)],
    fitness=[wall((turned("20,54 88,54", -35), 12), z=13, r=5), *[wall(turned(_cap(d, soft(*q)), -35), z=z, r=2.2) for d in (1, -1) for q, z in (((-6, 44, 10, 20, 2), 15), ((1, 32, 13, 44, 3), 23), ((13, 20, 15, 68, 3), 31))]],
    news=[wall(soft(17, 4, 86, 90, 2), z=8), wall(soft(4, 13, 88, 92, 2), z=18), niche(soft(13, 22, 70, 13, 1), z=8), niche(soft(13, 43, 34, 32, 1), z=6), wall("13,75 13,66 26,52 47,75", z=12), *[niche((f"55,{y} 81,{y}", 4), z=11) for y in (46, 59, 72)], *[niche((f"15,{y} 81,{y}", 4), z=11) for y in (85, 97)]],
    books=[*_book(12, 14, 80, 25, 17), *_book(20, 40, 84, 25, 25), *_book(3, 66, 98, 27, 33), wall(soft(73, 59.5, 10, 26, .5), z=35, r=1, lean=_ribbon), ball(78, 85, 7.5, 34)],
    recorder=[wall(soft(27, 34, 54, 72, 7), z=20, r=2.6), wall(soft(31, 2, 46, 38, 17), z=27, r=3), *[niche((f"36,{y} 72,{y}", 3), z=21) for y in (13, 21, 29)], niche(soft(34, 48, 40, 22, 2), z=8), *[wall((f"{x},{59 - h} {x},{59 + h}", 3.8), z=14) for x, h in ((40, 3), (47, 6.5), (54, 4.5), (61, 7.5), (68, 3))], niche(disc(54, 87, 11, n=100), z=12), ball(54, 87, 8.5, 15)],
    podcasts=[wall((_arc(54, 42, 31, 0, 180), 7.5), z=13), wall(soft(49, 70, 10, 24, 1), z=13), wall(soft(35, 2, 38, 62, 19), z=27, r=4), *[niche((f"44,{y} 64,{y}", 4), z=17) for y in (20, 31, 42)], wall(soft(31, 89, 46, 8, 1), z=20), wall(soft(21, 97, 66, 9, 1), z=28)],
    radio=[wall(("80,38 98,2", 4.4), disc(98, 2, 4.4, n=60), z=9), wall(soft(3, 34, 102, 66, 7), z=20, r=2.6), niche(disc(34, 67, 24, n=140), z=15), niche(disc(34, 67, 17.5, n=140), z=10), niche(disc(34, 67, 11, n=120), z=5), niche(soft(65, 43, 32, 13, 2), z=11), wall(soft(84, 43, 4, 13, 0.5), z=17), ball(81, 78, 11, 20)],
    tv=[wall(("32,82 21,103", 8), ("76,82 87,103", 8), z=12), wall(soft(2, 12, 104, 74, 8), z=22, r=2.6), niche(soft(12, 22, 84, 54, 7), z=9, water=.30)],
    translate=[wall(soft(2, 4, 64, 54, 11), "12,50 32,54 11,72", z=15, melt=2), niche(("19,46 33,14 47,46", 5.4), ("25,35 41,35", 5), z=6), wall(soft(40, 40, 66, 54, 11), "76,88 95,84 99,106", z=28, r=2.4, melt=2), niche(("73,44.5 75,50", 5), ("51,56 95,56", 5), (curve("86,56 81,68 70,78 53,85", n=12), 5), (curve("60,56 65,68 76,78 94,85", n=12), 5), z=17)],
    school=[wall(soft(25, 34, 58, 42, 12), z=17, r=3), wall("54,6 107,31 54,56 1,31", z=33), wall(("54,28 91,42 91,76", 4), z=38), wall(disc(54, 28, 5, n=60), z=39), ball(91, 80, 9, 34)],
    drawing=[wall(curve("52,16 82,22 100,44 98,64 82,72 72,80 76,94 60,102 32,98 10,80 4,56 16,30", True, 14), z=17, r=2.6), niche(disc(54, 82, 8.5, n=90), z=-99), niche(disc(48, 35, 11.5, n=100), z=9, water=-.10), *[niche(disc(x, y, 8, n=90), z=9) for x, y in ((25, 47), (25, 70), (72, 38))], wall(("60,64 97,19", 7.5), z=32), wall(_leaf(63, 60, 219, 21, 13), z=34)],
    recipes=[wall("1,20 54,27 107,20 107,96 54,103 1,96", z=9), wall("6,16 50,22 54,26 54,94 50,92 6,88", z=17), wall("102,16 58,22 54,26 54,94 58,92 102,88", z=17), niche(("54,26 54,96", 2.6), z=8), *[niche((f"15,{y} {x},{y + 3 * (x - 15) / 30}", 4), z=11) for y, x in ((32, 45), (46, 45), (60, 38))], wall(disc(79, 35, 14, 17, n=120), z=28, r=3), niche(disc(79, 35, 10, 12.5, n=120), z=21), wall(("79,50 79,98", 6.5), z=28), ball(79, 35, 9.5, 24)],
    coffee=[wall(disc(48, 94, 47, 11, n=140), z=12), wall(disc(48, 90, 33, 8, n=140), z=18), wall((_arc(84, 48, 15, -100, 118), 8), z=16, r=3), wall([(13, 24), (83, 24)] + curve("81,46 75,66 62,82 48,85 34,82 21,66 15,46", n=12), z=30, lean=_pipe(48, 40, 14, 16)), wall(disc(48, 20, 36, 11, n=140), z=30), niche(disc(48, 20, 31, 8, n=140), z=26, water=-.10)],
    tickets=[wall(turned(_stub(4, 14, 92, 58, 64, 6), -14, 50, 37), z=9), wall(turned(_stub(10, 46, 94, 48, 66, 6.5), 8, 57, 70), z=23), *[niche((turned(f"76,{y} 76,{y + 3}", 8, 57, 70), 3), z=15) for y in (58, 67, 76)], niche(turned(soft(20, 56, 44, 11, 1), 8, 57, 70), z=14), niche((turned("22,79 60,79", 8, 57, 70), 4), z=17)],
    flashlight=[*[wall((turned(turned("54,-8 54,-19", d, 54, 22), 35), 6.5), z=11) for d in (-48, 0, 48)], wall(turned(soft(42, 48, 24, 58, 3), 35), z=18, r=3), wall(turned("33,26 75,26 66,50 42,50", 35), z=24), wall(turned(soft(30, 18, 48, 10, 2), 35), z=31), niche(turned(soft(49, 62, 10, 20, 5), 35), z=11), ball(*_tip((54, 16), 35), 17, 8)],
    compass=[wall((_arc(54, 8, 9, 0, 360), 5), z=11), wall(soft(47, 8, 14, 12, 1), z=16), wall(disc(54, 60, 46, n=160), z=22, r=2.4), niche(disc(54, 60, 37, n=160), z=12, water=-.10), *[wall(turned(soft(51, 24, 6, 9, .5), d, 54, 60), z=18) for d in (0, 90, 180, 270)], wall(turned("54,28 63,60 54,92 45,60", 38, 54, 60), z=24), wall(disc(54, 60, 6, n=80), z=29)],
    scanner=[wall(soft(12, 12, 84, 84, 3), z=10), niche(soft(16, 16, 76, 76, 2), z=5, water=-.10), wall(soft(29, 21, 50, 66, 1), z=14), *[niche((f"37,{y} 71,{y}", 4), z=8) for y in (32, 43, 70)], *[wall((turned("4,28 4,4 28,4", d), 8), z=20) for d in (0, 90, 180, 270)], wall(("3,55 105,55", 8), z=27)],
    passwords=[wall(turned(soft(50, 47, 60, 14, 1), 45), z=17), wall(turned(soft(82, 58, 9, 15, 1), 45), z=17), wall(turned(soft(98, 58, 12, 24, 1), 45), z=17), wall(turned(disc(26, 54, 29, n=140), 45), z=19, r=2.4), wall(turned(disc(26, 54, 22, n=140), 45), z=26), niche(turned(disc(26, 54, 12, n=120), 45), z=-99)],
    security=[wall(([(28, 56), (28, 30)] + _arc(54, 30, 26, 180, 360) + [(80, 30), (80, 56)], 13), z=14, r=3), wall(soft(11, 44, 86, 58, 6), z=25, r=2.6), wall(soft(11, 44, 86, 11, 4), z=30), niche(disc(54, 72, 8, n=90), "50.5,74 57.5,74 61,91 47,91", z=9)],
    assistant=[wall(soft(48, -2, 12, 20, 5), z=15, r=3), wall(curve("54,12 72,16 81,34 84,56 92,72 16,72 24,56 27,34 36,16", True, 12), z=22, lean=_pipe(54, 42, 9, 13)), wall(soft(16, 66, 76, 9, 2), z=22), wall(soft(9, 74, 90, 11, 2), z=28), ball(54, 91, 12, 22)],
    search=[wall(("70,70 100,100", 17), z=18, r=3), wall(("72,72 80,80", 21), z=23), wall(disc(42, 42, 41, n=160), z=27, r=2.6), niche(disc(42, 42, 30, n=160), z=16, water=-.10)],
    downloads=[wall(soft(3, 62, 102, 42, 3), z=20), niche(soft(16, 58, 76, 32, 1), z=8, water=.26), niche(soft(16, 50, 76, 13, 0.5), z=-99), wall(soft(42, 0, 24, 38, 1), "22,33 86,33 54,66", z=30)],
    cloud=[wall(*_puffs(70, 42, .86), z=9), wall(*_puffs(45, 72, 1.05), z=22, r=2.4), wall(*_puffs(43, 78, .62), z=30)],
    home=[wall(soft(75, 8, 15, 40, 1), z=14), wall("14,50 54,16 94,50 94,98 14,98", z=16), wall("54,5 107,49 98,59 54,23 10,59 1,49", z=27), niche(_arch(54, 55, 32, 98), z=6, water=.46), wall(soft(28, 90, 52, 13, 1), z=22), wall(soft(20, 97, 68, 9, 1), z=29)],
    people=[*_bust(74, 28, .92, 6), *_bust(38, 40, .92, 22)],
    pets=[wall((curve("74,92 92,84 96,66 88,52 92,42", n=14), 10), z=12, r=4), wall(curve("44,44 62,50 76,74 78,102 22,102 26,72 32,50", True, 14), z=19, r=4), *[wall((f"{x},70 {x},97", 12), z=25, r=4) for x in (40, 56)], wall(disc(46, 34, 24, 21, n=140), "23,30 28,5 44,17", "69,30 64,5 48,17", z=29, r=5, melt=3), niche(disc(37, 33, 2.8, 3.6, n=50), disc(55, 33, 2.8, 3.6, n=50), z=21), niche("43,40 49,40 46,43.5", z=23), ball(90, 95, 11, 17)],
    plants=[wall(_leaf(50, 62, -44, 60, 27), z=10), wall(_leaf(58, 62, 44, 60, 27), z=13), wall(_leaf(54, 62, 0, 66, 30), z=20), *[niche((turned(f"{x},{y} {x},14", d, x, 62), 2.2), z=z) for x, y, d, z in ((50, 50, -44, 6), (58, 50, 44, 9), (54, 52, 0, 15))], wall("29,66 79,66 73,104 35,104", z=22, r=2.4), wall(soft(23, 58, 62, 13, 2), z=30)],
    sleep=[wall(_moon(46, 50, 45, 65, 38, 37), z=11, r=3), wall(*_puffs(70, 82, .82), z=27, r=2.4), wall(*_puffs(68, 87, .48), z=34)],
    calm=[wall(disc(54, 88, 42, 13, n=140), z=12), wall(disc(54, 80, 53, 15, n=160), z=19), niche(disc(54, 80, 47, 11, n=160), z=14, water=-.10), *[wall(_leaf(54, 78, d, l, w), z=z, r=2.4) for d, l, w, z in ((-62, 48, 22, 16), (62, 48, 22, 17), (-34, 60, 25, 21), (34, 60, 25, 22), (0, 68, 29, 28))]],
    sports=[*[wall(([(54 + d * (x - 54), y) for x, y in curve("80,18 100,16 104,30 94,46 74,52", n=12)], 7.5), z=13, r=3) for d in (1, -1)], wall(soft(47, 58, 14, 28, 1), z=16), wall([(22, 14), (86, 14)] + curve("84,32 77,48 65,61 54,66 43,61 31,48 24,32", n=12), z=30, lean=_pipe(54, 36, 12, 15)), wall(soft(18, 8, 72, 10, 2), z=31), wall(soft(33, 80, 42, 9, 1), z=22), wall(soft(23, 89, 62, 13, 1), z=30), ball(54, 10, 19, 6)],
    work=[wall(("37,36 37,16 71,16 71,36", 8), z=12), wall(soft(2, 30, 104, 68, 6), z=17, r=2.6), wall("2,36 2,32 4,30 104,30 106,32 106,56 64,68 44,68 2,56", z=25), wall(soft(44, 56, 20, 17, 3), z=33)],
    gifts=[wall(soft(11, 48, 86, 56, 2), z=17, r=2.4), wall(soft(4, 34, 100, 22, 2), z=26), wall(soft(45, 34, 18, 23, 0.5), z=31), wall(soft(45, 50, 18, 54, 0.5), z=23), *[p for d, x in ((24, 33), (-24, 75)) for p in (wall(turned(disc(x, 18, 22, 13, n=120), d, x, 18), z=22, r=3), niche(turned(disc(x, 18, 11, 5, n=100), d, x, 18), z=12))], ball(54, 24, 10, 24)],
    tasks=[wall(soft(12, 9, 84, 96, 5), z=16, r=2.4), niche(soft(20, 24, 68, 74, 1), z=11), wall(soft(44, -1, 20, 14, 6), z=20), wall(soft(32, 6, 44, 15, 3), z=27), *[niche((f"28,{y} 33,{y + 5.5} 42,{y - 6}", 4.6), (f"52,{y} 80,{y}", 4.6), z=3) for y in (40, 60, 80)]],
    meetings=[*_bust(24, 58, .60, 14), *_bust(84, 58, .60, 14), wall(soft(17, 0, 74, 38, 10), "44,32 64,32 54,53", z=27, r=2.4, melt=2), *[niche(_arch(x, 9, 12, 28), z=15) for x in (36, 54, 72)]],
)
STYLE = dict(name="Pink Plaster", has=tuple(THINGS), draw=draw, halo=.95, edge=.8)

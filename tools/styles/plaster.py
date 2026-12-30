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
DAY = dict(sun=((0, .24, .48, .72, .93, 1), "#8F3846 #C2584F #E07A68 #EF9983 #F6AE98 #FFE2D0"), shade=((0, .35, .7, 1), "#4A1230 #7A2741 #9E4052 #B85A60"), back="#FF6A4A", water="#0A6F8E #1FB2C2 #9CF0E4", mirror="#C85A5E", gleam="#F6FFFC", ball="#B0600A #F4B20C #FFE534 #FFF9B0", glow=0.)
NIGHT = dict(sun=((0, .24, .48, .72, .93, 1), "#643852 #AC6A6C #ECA795 #FCC5AB #FFD6BC #FFF1DF"), shade=((0, .35, .7, 1), "#150C2E #251843 #3A285C #523E6C"), back="#A0507A", water="#061A38 #11486A #4A9CB0", mirror="#5E3A5C", gleam="#FFE3C0", ball="#B86A1C #F0AC48 #FFD27C #FFEDB8", glow=1.)


def soft(x, y, w, h, r=8): return _soft(x, y, w, h, r, 24)


# ---- what a thing is made of; z is how far it stands out toward us

def wall(*shapes, z=20., r=2., melt=0., lean=None): return ("wall", shapes, z, r * CRISP, melt, lean)
def niche(*shapes, z=6., r=.9, water=None): return ("niche", shapes, z, r, water, None)     # water: how far down its level line lies, 0 at the top of the opening, 1 at the foot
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
    H = np.full((G, G), -99, F); M = np.zeros((G, G), np.uint8); B = []; V = np.zeros((G, G, 2), F)
    for kind, s, z, r, more, lean in parts:
        if kind == "ball":
            B.append((*s, z)); continue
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
    return hit, j, n[hit], z, m, sun, sky / 12, V


def paint(parts, night=False):
    c = NIGHT if night else DAY; hit, j, n, z, m, sun, sky, V = see(parts); face = n @ SUN; low = np.clip(face, 0, 1) * (1 - .20 * step(.35, .9, -n[:, 0])); lit = sun * step(-.02, .10, face); y, x = np.divmod(j, G)
    full = lambda v: (lambda a: (a.__setitem__(hit, v), a)[1])(np.zeros((G, G) + v.shape[1:], F)); g = np.random.default_rng(7); fine = _blur(g.normal(size=(G, G)).astype(F), 1.6); wide = _blur(g.normal(size=(G // 6 + 1,) * 2).astype(F), 5); wide = np.asarray(Image.fromarray(wide).resize((G, G), Image.BICUBIC), F)
    grain = 1 + .020 * np.clip(fine / fine.std(), -2.5, 2.5) + .018 * wide / wide.std(); grain = grain[hit][:, None]
    inside = np.maximum(_blur(hit.astype(F), 5 * K), .02); back = (_blur(full(lit * low), 5 * K) / inside)[hit]                            # light thrown back by the lit walls around
    shade = _ramp(sky * (.80 + .20 * np.clip(-n[:, 1] + .3, 0, 1)) - .10 * np.clip(n[:, 0] + n[:, 1], 0, 1), c["shade"]) + lin(c["back"]) * (np.clip(1.15 - sky, 0, 1) * back * .62)[:, None]
    C = (shade * (1 - lit)[:, None] + _ramp(low, c["sun"]) * (.90 + .10 * sky)[:, None] * lit[:, None]) * grain
    w = m == 1
    if w.any():                                                                  # one level surface: deep under the wall at the back, clear and light in front
        u, v = V.reshape(-1, 2)[j[w]].T; sh = sun[w]; q = _ramp(v, ((0, .45, 1), c["water"])); k = step(.20, .02, v) * .35; q = q * (1 - k)[:, None] + lin(c["mirror"]) * k[:, None]; q = q * (.40 + .60 * sh)[:, None]; tall = np.maximum(1 / np.maximum(np.abs(np.gradient(V[..., 1], axis=0)).ravel()[j[w]] * K, 1e-3), 4); a = np.zeros(len(v), F)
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


# each has at least one of the three things the house by the pool is made of: an arch, steps, a long hard shadow
THINGS = dict(
    phone=[*[wall(_across(_cap(d, q)), z=z, r=2.) for d in (1, -1) for q, z in (("2,46 34,46 34,58 2,58", 27), ("-4,57 40,57 40,69 -4,69", 33))], wall((_across(_bow(8, 100)), 25), z=22, r=2.4), niche((_across(_bow(20, 88)), 8.5), z=12, water=-.10)],
    messages=[wall(soft(2, 6, 68, 50, 13), "14,46 34,50 12,69", z=17, melt=2), niche(soft(10.5, 14.5, 51, 33, 6), z=6), wall(soft(32, 39, 74, 50, 13), "74,82 94,78 97,104", z=28, r=2.4, melt=2), *[niche(_arch(x, 53, 14, 76), z=15) for x in (50, 69, 88)], ball(88, 66, 6.6, 23)],
    camera=[wall(soft(28, 14, 52, 30, 2), z=12), wall(soft(36, 7, 36, 30, 2), z=18), wall(soft(9, 18, 17, 20, 2), z=14), wall(soft(4, 26, 100, 70, 5), z=22, r=2.4), wall(disc(54, 62, 32, n=160), z=31), niche(disc(54, 62, 25, n=160), z=23), niche(disc(54, 62, 19.5, n=160), z=14, water=.42)],
    calendar=[wall(soft(5, 16, 98, 88, 4), z=20, r=2.4), wall(soft(5, 16, 98, 22, 4), z=30), *[wall(soft(x - 5.5, 4, 11, 27, 5.5), z=37, r=3) for x in (31, 77)], *[niche(_arch(x, y - 8, 14, y + 7), z=7) for y in (52, 71, 90) for x in (20, 42.7, 65.3, 88)], ball(65.3, 71.5, 6.4, 17)],
    music=[wall(("41,28 41,84", 12), ("93,16 93,74", 12), z=11), wall("35,15 99,2 99,26 35,39", z=27), *[wall(turned(disc(77 - k, 75 - .8 * k, a, b, n=140), -18, 77, 75), z=z, r=2.2) for k, a, b, z in ((0, 22, 17, 17), (2.4, 13.5, 9.5, 25))], ball(27, 82, 19, 12)],
    home=[wall(soft(75, 8, 15, 40, 1), z=14), wall("14,50 54,16 94,50 94,98 14,98", z=16), wall("54,5 107,49 98,59 54,23 10,59 1,49", z=27), niche(_arch(54, 55, 32, 98), z=6, water=.46), wall(soft(28, 90, 52, 13, 1), z=22), wall(soft(20, 97, 68, 9, 1), z=29)],
    weather=[ball(79, 29, 22, 20), *[wall((f"{x + 4},72 {x - 6},101", 9), z=11) for x in (31, 55, 79)], wall(disc(26, 58, 21, n=120), disc(52, 41, 26, n=140), disc(83, 58, 20, n=120), soft(5, 52, 98, 27, 12), z=17), wall(disc(29, 60, 14, n=100), disc(51, 48, 19, n=100), disc(73, 61, 12, n=100), soft(15, 56, 70, 18, 9), z=24), wall(disc(35, 62, 7.5, n=100), disc(49, 55, 12, n=100), soft(27.5, 57, 36, 12.5, 6), z=31)],
    food=[wall(("13,40 13,101", 9), z=14), wall(soft(2, 27, 22, 19, 9), *[(f"{x},8 {x},34", 5.6) for x in (4.8, 13, 21.2)], z=14), wall(curve("90,6 99,10 104,24 104,44 100,56 90,58", n=12), ("94.5,50 94.5,101", 9.5), z=14), wall(disc(55, 55, 30, n=160), z=17), niche(disc(55, 55, 24.5, n=160), z=12.5), niche(disc(55, 55, 18.5, n=160), z=8), ball(55, 55, 9.5, 8)],
    car=[wall("17,52 29,20 80,20 95,52", z=16, r=2.4), wall(soft(2, 46, 104, 34, 9), z=22, r=2.4), *[niche(_arch(x, 27, w, 47), z=6, water=.45) for x, w in ((42, 19), (67, 21))], *[p for x in (28, 80) for p in (niche(_arch(x, 61, 40, 84), z=8), wall(disc(x, 82, 16, n=140), z=20), wall(disc(x, 82, 8.5, n=100), z=28))], wall(soft(95, 53, 12, 9, 2), z=28)],
    bank=[wall(soft(12, 38, 84, 50, 1), z=17), *[niche(_arch(x, 45, 15.5, 88), z=4, water=.58) for x in (29.3, 54, 78.7)], *[wall((f"{x},44 {x},84", 9), z=25) for x in (17, 41.7, 66.3, 91)], wall("54,1 107,32 107,41 1,41 1,32", z=29), niche("54,11 84,29 24,29", z=17), wall(soft(7, 84, 94, 10, 1), z=30), wall(soft(1, 93, 106, 11, 1), z=38)],
)
STYLE = dict(name="Pink Plaster", has=tuple(THINGS), draw=draw, halo=.95, edge=.8)

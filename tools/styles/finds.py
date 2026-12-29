"""Forest Finds: every app is a thing put together on a tree stump from what one picks up in the woods: bark, birch bark, twigs, acorns and their caps, chestnuts, cones, berries, leaves, moss, feathers, a snail shell. Three to five large finds make one thing, and one can tell the find and the thing.
Each find is a surface bent in space (x right, y up, z toward us), seen from one place. What it is made of is worked out afterward for each dot: a color, and a height that catches the light."""
import math, zlib
from functools import lru_cache
import numpy as np
from PIL import Image
import icons
from knife import blurred, cloudy, ease, rot, unit, A3

VIEW = rot(x=16) @ rot(y=24)
LIGHT = unit((-.33, .60, .73))
F4 = np.float32
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], F4)
mix = lambda a, b, t: a + (b - a) * t[..., None]


# ---- noise that repeats without a seam, read at any place
@lru_cache(None)
def soft(seed, n=64):
    g = np.random.default_rng(seed).normal(0, 1, (n, n)); g = np.pad(g, 4, mode="wrap"); a = np.asarray(Image.fromarray(g.astype(F4)).resize(((n + 8) * 16,) * 2, 3)); return a[64:-64, 64:-64].astype(F4) / .75
@lru_cache(None)
def cells(seed, n=22, m=1024):
    """How far it is to the nearest of many points, and which one it is."""
    g = np.random.default_rng(seed); w = m / n; J = g.uniform(.1, .9, (n, n, 2)); V = g.uniform(0, 1, (n, n)); y, x = np.mgrid[:m, :m] / w; i, j = y.astype(int), x.astype(int); D, E, I = np.full((m, m), 9.), np.full((m, m), 9.), np.zeros((m, m))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): q, p = (i + a) % n, (j + b) % n; d = np.hypot(i + a + J[q, p, 0] - y, j + b + J[q, p, 1] - x); near = d < D; E = np.where(near, D, np.minimum(E, d)); I = np.where(near, V[q, p], I); D = np.where(near, d, D)
    return D.astype(F4), E.astype(F4), I.astype(F4)
def read(t, x, y):
    n = t.shape[0]; x, y = np.asarray(x, F4) % n, np.asarray(y, F4) % n; i, j = y.astype(np.int32) % n, x.astype(np.int32) % n; a, b = y - np.floor(y), x - np.floor(x); k, l = (i + 1) % n, (j + 1) % n; return (t[i, j] * (1 - a) + t[k, j] * a) * (1 - b) + (t[i, l] * (1 - a) + t[k, l] * a) * b
def nz(p, q, size, seed=1, long=1.): return read(soft(seed), p * 16 / size, q * 16 / (size * long))
def cell(p, q, size, seed=1): k = 1024 / 22 / size; x, y = p * k, q * k; D, E, I = cells(seed); return read(D, x, y), read(E, x, y), I[(y % 1024).astype(int) % 1024, (x % 1024).astype(int) % 1024]


# ---- what the finds are made of. Each takes surface places p (across), q (along the grain), u, v from 0 to 1, and gives color, height, gloss, how much light goes through
def bark(c="#8A5B3C", deep="#3B2519", size=1.):
    def m(p, q, u, v):
        w = nz(p, q, 9 * size, 3, 2) * 1.6; r = np.abs(nz(p + w, q, 5.2 * size, 5, 3.4)); f = 1 - np.clip(r * 2.3, 0, 1); f = f ** 1.5; cr = np.abs(nz(p, q, 5 * size, 8, .55)); f = np.maximum(f, .7 * (1 - np.clip(cr * 5, 0, 1)))
        n = nz(p, q, 1.3 * size, 7, 2.2); h = -1.9 * size * f + .22 * n; a = mix(hx(c) * np.ones(p.shape + (1,), F4), hx(deep), np.clip(f * 1.05, 0, 1)) * (1 + .10 * n + .10 * nz(p, q, 14, 9))[..., None]; return a, h, .04, 0
    m.rough = 1; return m
def birch(c="#FFEDCB", ink="#3A2C28", many=1.):
    def m(p, q, u, v):
        k = 7.6; row = np.floor(q / k * 1.6); d = (q / k * 1.6) % 1 - .5; s = nz(p + row * 37.3, row * 11.7 + q * .02, 9, 4); line = np.clip((s - .62 / many) * 4, 0, 1) * np.clip(1 - np.abs(d + .10 * nz(p, q, 4, 6)) / (.10 + .13 * np.clip(s - .4, 0, 1)), 0, 1) ** .6
        n = nz(p, q, 3.2, 7, .22); b = nz(p, q, 20, 2); a = hx(c) * (1 + .022 * n + .025 * b)[..., None]; a = mix(a, hx("#E9B98C"), np.clip(b * .5 - .25, 0, .45)); a = mix(a, hx(ink), np.clip(line * 1.3, 0, .94)); return a, .03 * n - .45 * line, .10, 0
    return m
def cutwood(c="#FFDDA6", ring="#D0924E", edge=None):
    """The end of a branch: rings round its heart, a thin crack or two."""
    def m(p, q, u, v):
        r = np.hypot(p, q); t = np.arctan2(q, p); w = r + .7 * nz(t * 6 + 40, r * .3, 5, 3) + .25 * nz(p, q, 2, 5); g = .5 + .5 * np.sin(w * 1.75 + 1.1 * np.sin(w * .43)); g = g ** 2.2; a = mix(hx(c) * (1 + .05 * nz(p, q, 9, 4) + .03 * nz(r * .5, t * 60, 1.2, 8))[..., None], hx(ring), g * .55); cr = np.clip(1 - np.abs(t - .9 - .03 * nz(r, r, 4, 6)) * r / .5, 0, 1) * np.clip(r / 6 - .3, 0, 1) * np.clip(2.6 - r / 9, 0, 1); a = mix(a, hx("#6B4327"), cr * .8); return a, -.07 * g - .6 * cr, .06, 0
    return m
def smooth(c, c2=None, gloss=.5, thin=0., spot=0., streak=0.):
    """Berries, nuts, acorns: smooth skin, a shade that changes slowly."""
    def m(p, q, u, v):
        b = nz(p, q, 17, 3); a = hx(c) * (1 + .05 * b + .02 * nz(p, q, 2.4, 6))[..., None]
        if c2: a = mix(a, hx(c2), np.clip(ease((v - .35) / .6) + .10 * b, 0, 1))
        if streak: a = a * (1 - streak * np.clip(nz(p, q, 2.6, 11, 14), -.6, 1))[..., None]
        if spot: D, E, I = cell(p, q, 3.4, 4); a = a * (1 + spot * np.clip(1 - D * 5, 0, 1) * (I > .4))[..., None]
        return a, .05 * nz(p, q, 3, 5), gloss, thin
    return m
def sloe(c="#3E568F"):
    """A dark skin under a pale bloom that is rubbed off here and there."""
    def m(p, q, u, v): b = ease(.62 + .42 * nz(p, q, 11, 3) + .12 * nz(p, q, 3, 5)); a = mix(hx("#26315E") * np.ones(p.shape + (1,), F4), hx(c) * 1.32, b); return a * (1 + .03 * nz(p, q, 1.5, 8))[..., None], .04 * nz(p, q, 3, 5), .30, 0
    return m
def scales(c="#C08A4E", deep="#5A3520", n=22, rows=9):
    """An acorn cap: small scales that lie over each other like tiles."""
    def m(p, q, u, v):
        y = v * rows; best = None
        for k in (0, 1): j = np.floor(y) + k; o = .5 * (j % 2); x = (u * n + o) % 1 - .5; d = y - j + 1; w = np.clip(1.25 - np.abs(x) * 1.7 - np.abs(d - .8) * .62, 0, 1); z = np.where((d > 0) & (d < 2), w * (1.05 - .30 * d) + .25 * (2 - d) * (w > 0), 0); best = (z, d, x) if best is None else tuple(np.where(z > best[0], a, b) for a, b in zip((z, d, x), best))
        z, d, x = best; s = np.clip(z / 1.1, 0, 1); a = mix(hx(deep) * np.ones(p.shape + (1,), F4), hx(c), ease((s - .16) / .5)) * (1 + .09 * nz(p, q, 1.4, 5) + .10 * np.clip(d - .9, -1, 1))[..., None]; return a, 1.6 * s, .05, 0
    m.rough = .8; return m
def moss(c="#7FA23A", deep="#2C4A1D", tip="#C3CF5E", size=1.):
    """Many small cushions, each of short tufts."""
    def m(p, q, u, v):
        D, E, I = cell(p, q, 8.5 * size, 2); d, e, i = cell(p + 1.2 * nz(p, q, 5, 3), q, 2.3 * size, 5); f, _, w = cell(p, q, 1.05, 7); big = np.sqrt(np.clip(1 - D * D * 1.15, 0, 1)); t = np.clip(1 - d * 1.25, 0, 1); s = np.clip(1 - f * 1.3, 0, 1); h = 2.5 * size * big + 1.15 * t * size + .5 * s
        l = np.clip(.10 + .34 * big + .34 * t + .34 * s + .16 * (i - .5) + .12 * nz(p, q, 13, 9), 0, 1.2); a = mix(hx(deep) * np.ones(p.shape + (1,), F4), hx(c), np.clip(l * 1.5, 0, 1)); return mix(a, hx(tip), np.clip(l * 1.9 - .95, 0, .85)), h, .02, .12
    m.rough = 1.; return m
def leaf_(c="#6FA03A", vein="#C6D77A", edge=None, pairs=7, spots=0.):
    """p from -1 to 1 across, q from 0 to 1 along: a main vein, side veins that run forward, the skin between them slightly raised."""
    def m(p, q, u, v):
        x, y = v * 2 - 1, u; ax = np.abs(x); main = np.clip(1 - np.abs(p) / (1.15 * (1.15 - y)), 0, 1); s = (y - ax * .30 + .03 * ax * ax) * pairs * 1.15 + (x > 0) * .22; f = np.abs(s % 1 - .5); f = .5 - f; side = np.clip(1 - f / .075, 0, 1) * (1 - ax ** 3) * (y > .03); vv = np.maximum(main, side * .75); net = cell(p, q, 2.2, 6); n = nz(p, q, 10, 4)
        a = hx(c) * (1 + .10 * n + .05 * (net[2] - .5))[..., None]
        if edge: a = mix(a, hx(edge), np.clip(ease((ax - .45) / .6) * .8 + .35 * n * ax, 0, 1))
        if spots: a = mix(a, hx("#7A4A22"), np.clip((nz(p, q, 3.4, 12) - 1.25) * 3, 0, .8) * spots)
        a = mix(a, hx(vein), vv * .62); h = 1.0 * np.sin(np.clip(f * 2, 0, 1) * math.pi / 2) ** .7 * (1 - ax ** 4) - .35 * main + .12 * net[0]; return a, h, .16, .30
    return m
def feather(c="#F7F3EA", bars=None):
    def m(p, q, u, v):
        x, y = v * 2 - 1, u; ax = np.abs(x); s = q - np.abs(p) * .9; b = nz(s, p * .05, .55, 4); shaft = np.clip(1 - np.abs(p) / .75, 0, 1); a = hx(c) * (1 + .03 * b - .12 * ax * (nz(s, 0 * p, 2.5, 7) > .4))[..., None]
        if bars: w = np.sin(s * 1.5) + .3 * b; a = mix(a, hx(bars), np.clip(w * 2.4 - .5, 0, 1) * (ax > .10))
        return mix(a, hx("#C9A877"), shaft * .8), .09 * b + .8 * np.sqrt(shaft), .10, .2
    return m
def walnut(c="#C48A52", deep="#6E4526"):
    def m(p, q, u, v): w = 2.4 * nz(p, q, 11, 3); r = np.abs(nz(p + w, q + w, 5.6, 6, 2.2)); g = np.clip(1 - r * 1.8, 0, 1) ** 1.2; a = mix(hx(c) * (1 + .08 * nz(p, q, 2, 5) + .06 * nz(p, q, 16, 9))[..., None], hx(deep), g * .8); return a, -1.7 * g, .10, 0
    m.rough = 1; return m
def shell(c="#F1DDB0", band="#8A5530"):
    def m(p, q, u, v): b = np.clip(1 - np.abs(v - .30) / .055, 0, 1) + np.clip(1 - np.abs(v - .52) / .09, 0, 1); g = nz(q, p * .2, 1.6, 5); return mix(hx(c) * (1 + .05 * g)[..., None], hx(band), np.clip(b * 1.6, 0, .9)), .12 * g, .35, .1
    return m
def twigskin(c="#9A6A42", deep="#4E3220"):
    def m(p, q, u, v): n = nz(p, q, 1.6, 3, 5); k = np.clip(nz(p, q, 5, 8, .8) - .9, 0, 1); a = mix(hx(c) * (1 + .10 * n + .10 * nz(p, q, 12, 5))[..., None], hx(deep), np.clip(np.clip(n - .35, 0, 1) * .6 + k, 0, .8)); return a, .30 * n + .8 * k, .08, 0
    m.rough = .5; return m
def plain(c, gloss=.05):
    return lambda p, q, u, v: (hx(c) * (1 + .06 * nz(p, q, 6, 3) + .05 * nz(p, q, 1.4, 5))[..., None], .08 * nz(p, q, 2, 5), gloss, 0)

BARK, BIRCH, WOOD, CAP, MOSS, TWIG, NUT, WHITE_TWIG = bark(), birch(), cutwood(), scales(), moss(), twigskin(), walnut(), birch(many=.9)
BERRY, SLOE, CHESTNUT, ACORN = smooth("#C5261F", "#E04A2A", .75, .15), sloe(), smooth("#8E3B1B", "#6B2814", .8, streak=.12), smooth("#C98A35", "#DDB054", .6, streak=.10)
GREEN, YELLOW, RED = leaf_(), leaf_("#FFC633", "#D8942A", "#E8922A", spots=.7), leaf_("#CE3B26", "#F0A04A", "#A92A20", spots=.5)


class Stump:
    def __init__(s, name="", k=16, w=108, h=108, pad=14, view=None, scale=.9):
        s.k, s.scale, s.R, s.pad = k, scale, VIEW if view is None else view, pad; s.W, s.H = round((w + 2 * pad) * k), round((h + 2 * pad) * k); s.g = np.random.default_rng(zlib.crc32(name.encode())); q = (s.H, s.W)
        s.Z = np.full(q, -1e6, F4); s.N = np.zeros(q + (3,), F4); s.P = np.zeros(q + (4,), F4); s.ID = np.zeros(q, np.int32); s.mats = [None]; s.at()
    def at(s, M=None, o=(0, 0, 0)): s.M, s.o = np.eye(3) if M is None else M, A3(o); return s
    def sheet(s, P, pq, mat, two=False, keep=None, bend=1., flip=False):
        """One surface: a net of places (m, n, 3), with its surface places (m, n, 2). two: it is seen from both sides. keep: a value for each place, seen only where it is over 0."""
        m, n = P.shape[:2]; P = np.asarray(P, float); u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n), indexing="ij"); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1)
        for e, f, w in ((0, 1, a), (-1, -2, a)): w[e] = np.where(np.abs(w[e]).sum(-1, keepdims=True) < 1e-7, w[f], w[e])
        for d in (a, b): z = np.linalg.norm(d, axis=-1) < 1e-7; d[z] = np.nan
        nor = np.cross(a, b); bad = ~np.isfinite(nor).all(-1) | (np.linalg.norm(np.nan_to_num(nor), axis=-1) < 1e-10)
        if bad.any():
            for ax in (0, 1):
                for sh in (1, -1): q = np.roll(nor, sh, ax); bq = np.roll(bad, sh, ax); t = bad & ~bq; nor[t] = q[t]; bad = bad & ~t
            nor[bad] = (0, 0, 1)
        nor /= np.linalg.norm(nor, axis=-1, keepdims=True); nor = -nor if flip else nor; r = getattr(mat, "rough", 0) * bend
        if r: P = P + nor * (mat(pq[..., 0].astype(F4), pq[..., 1].astype(F4), u.astype(F4), v.astype(F4))[1] * r)[..., None]
        T = s.R @ s.M; V = (P @ s.M.T + s.o) @ s.R.T * s.scale; W = nor @ T.T; k = s.k; X = np.dstack([(V[..., 0] + s.W / k / 2) * k, (s.H / k / 2 - V[..., 1]) * k, V[..., 2], W, pq, u, v] + ([keep] if keep is not None else [])).astype(F4); no = len(s.mats); s.mats.append(mat)
        nb = lambda i0, i1, j0, j1: X[i0:i1 + 1, j0:j1 + 1]; step = 12
        for i in range(0, m - 1, step):
            for j in range(0, n - 1, step):
                q = nb(i, min(i + step, m - 1), j, min(j + step, n - 1)); xy = q[..., :2]
                if not two and (q[..., 5] < -.02).all(): continue
                if xy[..., 0].max() < 0 or xy[..., 1].max() < 0 or xy[..., 0].min() > s.W or xy[..., 1].min() > s.H: continue
                du = np.abs(np.diff(xy, axis=0)); dv = np.abs(np.diff(xy, axis=1)); fu, fv = (min(400, max(1, int(np.ceil(np.hypot(d[..., 0], d[..., 1]).max() * 1.5)))) for d in (du, dv)); a, b = q.shape[0] - 1, q.shape[1] - 1
                U, S = np.arange(a * fu + 1) / fu, np.arange(b * fv + 1) / fv; ui = np.minimum(U.astype(int), a - 1); si = np.minimum(S.astype(int), b - 1); fa, fb = (U - ui).astype(F4)[:, None, None], (S - si).astype(F4)[None, :, None]
                r0 = q[ui] * (1 - fa) + q[ui + 1] * fa; r = (r0[:, si] * (1 - fb) + r0[:, si + 1] * fb).reshape(-1, X.shape[2]); x, y = r[:, 0].astype(np.int32), r[:, 1].astype(np.int32); ok = (x >= 0) & (y >= 0) & (x < s.W) & (y < s.H)
                if keep is not None: ok &= r[:, 10] > 0
                r, x, y = r[ok], x[ok], y[ok]; ix = y * s.W + x; ok = r[:, 2] > s.Z.ravel()[ix]; r, ix = r[ok], ix[ok]
                if not len(ix): continue
                o = np.argsort(r[:, 2]); r, ix = r[o], ix[o]; s.Z.ravel()[ix] = r[:, 2]; w = r[:, 3:6]; w = np.where(w[:, 2:] < 0, -w, w) if two else w; s.N.reshape(-1, 3)[ix] = w; s.P.reshape(-1, 4)[ix] = r[:, 6:10]; s.ID.ravel()[ix] = no
    # ---- the finds as shapes
    def turned(s, o, axis, prof, mat, n=132, flat=1., wob=0., keep=None, flip=False, m=110, turn=0.):
        """A round body; prof: how far along, how thick, joined by a soft curve."""
        a = unit(axis); e = unit(np.cross((0, 1, 0) if abs(a[1]) < .9 else (0, 0, 1), a)); f = np.cross(a, e); away = -(s.R @ s.M).T[:, 2]; away = away - a * (a @ away)
        if np.linalg.norm(away) > .15: e = unit(away); f = np.cross(a, e)          # its seam is on the far side
        q = curve(prof, m); h, r = q[:, 0], np.maximum(q[:, 1], 0); t = np.linspace(0, 2 * math.pi, n + 1) + math.radians(turn); w = 1 + wob * (np.sin(2 * t + s.g.uniform(0, 6)) + .6 * np.sin(3 * t + s.g.uniform(0, 6))); c, d = np.cos(t) * w * flat, np.sin(t) * w
        P = A3(o) + h[:, None, None] * a + r[:, None, None] * (c[:, None] * e + d[:, None] * f); L = np.r_[0, np.cumsum(np.hypot(np.diff(h), np.diff(r)))]; pq = np.dstack([np.broadcast_to(t / (2 * math.pi), (m, n + 1)) * max(r.max(), 1) * 6.283, np.broadcast_to(L[:, None], (m, n + 1))]); P, pq = P.transpose(1, 0, 2), pq.transpose(1, 0, 2); s.sheet(P, pq, mat, flip=(np.sum((r[1:] + r[:-1]) * np.diff(h)) < 0) != flip, keep=keep(P) if keep else None)
    def ball(s, o, r, mat, axis=(0, 1, 0), **k): r = A3(r) * np.ones(2); t = np.linspace(-90, 90, 19); s.turned(o, axis, [(r[1] * math.sin(math.radians(v)), r[0] * math.cos(math.radians(v))) for v in t], mat, **k)
    def disc(s, o, axis, r, mat, wob=0., up=0.):
        a = unit(axis); e = unit(np.cross((0, 1, 0) if abs(a[1]) < .9 else (0, 0, -1), a)); f = np.cross(a, e); t = np.linspace(0, 2 * math.pi, 121); q = np.linspace(0, 1, 30); w = 1 + wob * (np.sin(2 * t + 1) + .6 * np.sin(3 * t + 4)); x, y = r * q[:, None] * np.cos(t) * w, r * q[:, None] * np.sin(t) * w; s.sheet(A3(o) + x[..., None] * e + y[..., None] * f + (up * (1 - q ** 2))[:, None, None] * a, np.dstack([x, y]), mat, two=True)
    def slice_(s, o, axis, r, h, skin=None, face=None, wob=.02): a = unit(axis); s.turned(A3(o), a, [(0, r * .9), (h * .12, r), (h * .88, r), (h, r * .955)], skin or BARK, wob=0, m=30); s.disc(A3(o) + a * h, a, r * .955, face or WOOD); s.disc(A3(o), a, r * .9, face or WOOD)
    def twig(s, P, r, mat=None, ends=True, n=40, m=None, face=None):
        """A grown stick through a few places; r: how thick, for all or for each."""
        P = A3(P); r = np.broadcast_to(A3(r), (len(P),)); m = m or 36 * len(P); q = curve(np.c_[P, r], m); C, r = q[:, :3], q[:, 3]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e = unit(np.cross(T[0], (.13, .21, 1) if abs(T[0][2]) < .9 else (0, 1, 0))); E = []
        for t in T: e = unit(e - t * (e @ t)); E.append(e)
        E = A3(E); G = np.cross(T, E); t = np.linspace(0, 2 * math.pi, n + 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; R = r[:, None] * (1 + .045 * np.sin(L[:, None] / 4.1 + 2 * t) + .03 * np.sin(L[:, None] / 2.3 - t)); S = C[:, None] + R[..., None] * (np.cos(t)[None, :, None] * E[:, None] + np.sin(t)[None, :, None] * G[:, None])
        s.sheet(S, np.dstack([np.broadcast_to(t * r.mean(), R.shape), np.broadcast_to(L[:, None], R.shape)]), mat or TWIG, two=True)
        if ends:
            for i, z in ((0, -1), (-1, 1)):
                if r[i] > .8: s.disc(C[i], T[i] * z, r[i] * 1.0, face or WOOD, up=.12 * r[i])
    def slab(s, O, z0, z1, mat, r=3., side=None, bulge=0., holes=(), step=.8, wave=0.):
        """A piece of any outline: a face that rounds off toward its rim, and the rim. holes: outlines cut through it."""
        O = A3(O); lo, hi = O.min(0) - .01, O.max(0) + .01; a, b = (max(24, int(v / step)) for v in hi - lo); X, Y = np.meshgrid(np.linspace(lo[0], hi[0], a), np.linspace(lo[1], hi[1], b), indexing="ij"); D = inside(O, X, Y)
        for h in holes: D = np.minimum(D, -inside(A3(h), X, Y))
        d = np.clip(D, 0, r); Z = z1 - r + np.sqrt(np.clip(r * r - (r - d) ** 2, 0, None)) + bulge * np.clip(D / max(D.max(), 1), 0, 1) ** .7 + wave * np.sin(X / 13 + 1) * np.cos(Y / 17); s.sheet(np.dstack([X, Y, Z]), np.dstack([X, Y]), mat, keep=D); s.sheet(np.dstack([X, Y, 0 * X + z1 - r - .4]), np.dstack([X, Y]), side or mat, keep=D, bend=0)
        for Q in (O, *map(A3, holes)):
            Q = np.vstack([Q, Q[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, L[-1], max(60, int(L[-1] / 1.2))); C = np.c_[np.interp(t, L, Q[:, 0]), np.interp(t, L, Q[:, 1])]; z = np.linspace(z0, z1 - r, 12); s.sheet(np.dstack([np.broadcast_to(C[:, None, 0], (len(t), 12)), np.broadcast_to(C[:, None, 1], (len(t), 12)), np.broadcast_to(z, (len(t), 12))]), np.dstack([np.broadcast_to(t[:, None], (len(t), 12)), np.broadcast_to(z, (len(t), 12))]), side or mat, two=True, bend=0)
    def leaf(s, L, w, mat, fold=.25, curl=.0, twist=0., shape="oval", stem=0., teeth=0., sway=0.):
        """A leaf that grows from 0, 0, 0 along y and faces z. w: half its width. fold: how far its halves stand up; curl: how far it bends back along its length."""
        m, n = 150, 81; u = np.linspace(0, 1, m); v = np.linspace(-1, 1, n)
        W = dict(oval=lambda: np.sin(np.pi * u ** .80) ** .72, round=lambda: np.sqrt(np.clip(1 - (2 * u ** .92 - 1) ** 2, 0, 1)), long=lambda: np.sin(np.pi * u ** .72) ** .95, strip=lambda: np.minimum(1, np.minimum(u, 1 - u) * 30) ** .5, oak=lambda: np.sin(np.pi * u ** 1.25) ** .6 * (.80 + .22 * np.cos(u * 2 * math.pi * 4.0)))[shape](); W = np.maximum(W, 0) * w * (1 + teeth * (np.abs((u * 17) % 1 - .5) * 2 - .5))
        a = u * curl; y = np.cumsum(np.cos(a)) / m * L; z = -np.cumsum(np.sin(a)) / m * L; x = W[:, None] * v; bend = sway * np.sin(u * 5.6)[:, None]; f = fold * w * (np.abs(v) ** 1.5) * (W / w)[:, None] ** 1.2 + .035 * w * np.sin(u[:, None] * 11 + v * 2.5) * np.abs(v); t = twist * (u - .5)[:, None]; X, Z = x * np.cos(t) - f * np.sin(t), x * np.sin(t) + f * np.cos(t); P = np.dstack([X + bend, y[:, None] + 0 * x, z[:, None] + Z]); s.sheet(P, np.dstack([x, np.broadcast_to((u * L)[:, None], x.shape)]), mat, two=True)
        if stem: s.twig([(0, -stem, -stem * .12), (0, -stem * .4, -.4), (0, L * .10, -.5)], (1.5, 1.2, .9), twigskin("#B98A4A", "#6E4A2A"), n=20)
    def acorn(s, o, axis, r, mat=None, cap=None, bare=False):
        """An acorn of thickness r, its point along axis; its cap sits behind. bare: without its cap."""
        a = unit(axis); s.turned(o, a, [(-r * .9, r * .55), (-r * .3, r * .95), (r * .5, r), (r * 1.3, r * .82), (r * 1.85, r * .42), (r * 2.02, r * .13), (r * 2.22, r * .07), (r * 2.25, 0)], mat or ACORN)
        if not bare: s.cap(A3(o) - a * r * .1, -a, r * 1.14, cap)
    def cap(s, o, axis, r, mat=None, deep=.78, stem=.45, inside_=None):
        """An acorn cap, a small bowl that opens against axis; its stem points along axis."""
        a = unit(axis); o = A3(o); s.turned(o, a, [(-.04 * r, r * .93), (.02 * r, r), (.30 * r, r * .97), (.55 * r, r * .78), (deep * r, r * .40), (deep * r * 1.05, 0)][::-1], mat or CAP, n=160)
        s.turned(o, a, [(-.04 * r, r * .94), (.0, r * .86), (.32 * r, r * .80), (.52 * r, r * .45), (.58 * r, 0)], inside_ or plain("#C99A62"), n=90, m=40, flip=True)
        if stem: e = o + a * deep * r * 1.0; b = unit(np.cross(a, (.3, .2, 1))); s.twig([e - a * r * .1, e + a * r * stem * .5, e + a * r * stem + b * r * .10], (r * .13, r * .095, r * .11), n=20)
    # ---- light
    def picture(s, sun=LIGHT, sky=.57, strong=.80, close=1., raw=False, long=1.):
        k = s.k; on = s.ID > 0; a = on.astype(F4); C = np.zeros(s.N.shape, F4); H = np.zeros(a.shape, F4); G = np.zeros(a.shape, F4); S = np.zeros(a.shape, F4); N = s.N / np.maximum(np.linalg.norm(s.N, axis=-1, keepdims=True), 1e-6)
        for i, m in enumerate(s.mats):
            if m is None: continue
            w = s.ID == i
            if w.any(): p = s.P[w]; C[w], H[w], G[w], S[w] = m(p[:, 0], p[:, 1], p[:, 2], p[:, 3])
        g = np.zeros(a.shape + (2,), F4)                         # the slope of the small heights, only within one find
        for ax, sg in ((1, 1), (0, -1)):
            f = np.roll(H, -1, ax) - H; b = H - np.roll(H, 1, ax); fo, bo = np.roll(s.ID, -1, ax) == s.ID, np.roll(s.ID, 1, ax) == s.ID; g[..., 0 if ax else 1] = sg * np.where(fo & bo, (f + b) / 2, np.where(fo, f, np.where(bo, b, 0))) * k / s.scale
        g = np.clip(g, -2.2, 2.2) * np.clip(N[..., 2:] * 3, 0, 1); d = N[..., 0] * g[..., 0] + N[..., 1] * g[..., 1]; M = N.copy(); M[..., 0] -= g[..., 0] - N[..., 0] * d; M[..., 1] -= g[..., 1] - N[..., 1] * d; M[..., 2] += N[..., 2] * d; M /= np.maximum(np.linalg.norm(M, axis=-1, keepdims=True), 1e-6)
        L = sun.astype(F4); lit = M @ L; lo = s.Z[on].min() if on.any() else 0; z = np.where(on, s.Z, lo - 30).astype(F4)
        # ---- shadows: walk from each dot toward the light and see whether something stands in the way
        sh = np.zeros(a.shape, F4)
        for t in (1.2, 2.2, 3.6, 5.2, 7.2, 9.6, 12.5, 16, 20, 25): t *= long; dx, dy = round(L[0] * t * k), round(-L[1] * t * k); q = np.roll(z, (-dy, -dx), (0, 1)); sh = np.maximum(sh, ease((q - z - L[2] * t) / (.5 + .16 * t)) * ease(1.6 - (q - z - L[2] * t) / 26))
        sh = blurred(sh, .55 * k) * on; key = np.clip(lit * .88 + .12, 0, 1) * (1 - sh * .86); under = np.clip(S, 0, 1) * np.clip(.5 - lit * .5, 0, 1) * (1 - .7 * sh); fill = .60 + .40 * M[..., 1] * .5 + .20 * M[..., 2]
        ao = np.ones(a.shape, F4); zf = np.where(on, s.Z, lo).astype(F4)
        for r, amt in ((1.3, .30), (3.2, .34), (7., .30)): zz = blurred(zf * a, r * k) / np.maximum(blurred(a, r * k), .02); ao *= 1 - amt * close * np.clip((zz - zf) / (r * 1.5), 0, 1)
        light = (key * strong)[..., None] * A3((1.10, 1.0, .84)).astype(F4) + (fill * sky * ao)[..., None] * A3((.96, 1.02, 1.02)).astype(F4) + (under * .55)[..., None]; col = C * light
        h = unit(L + A3((0, 0, 1))).astype(F4); sp = np.clip(M @ h, 0, 1); col = col + (G * (sp ** 46 * 1.0 + sp ** 9 * .16) * (1 - .8 * sh) * 235)[..., None] * A3((1, .98, .92)).astype(F4); edge = (1 - np.clip(M[..., 2], 0, 1)) ** 3; col = col + (edge * np.clip(M[..., 1] * .6 + .4, 0, 1) * 20 * (.4 + G))[..., None]
        col = np.where(col > 205, 205 + 50 * (1 - np.exp((205 - col) / 50)), col)
        if raw: return col, a, M, sh
        im = Image.fromarray(np.dstack([col.clip(0, 255), a * 255]).round().astype(np.uint8), "RGBA"); return im.resize((s.W // 2, s.H // 2), Image.BOX)


def curve(P, m):
    """A soft line through places (each a row), evenly walked; it does not swing out past them."""
    P = A3(P); n = len(P); t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-6))]; d = np.diff(P, axis=0) / np.diff(t)[:, None]
    if n == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, m)[:, None]
    S = np.zeros_like(P); S[0], S[-1] = d[0], d[-1]; w = np.diff(t)[:, None]; S[1:-1] = (d[:-1] * w[1:] + d[1:] * w[:-1]) / (w[1:] + w[:-1]); x = np.linspace(0, t[-1], m); i = np.clip(np.searchsorted(t, x, "right") - 1, 0, n - 2); h = (t[i + 1] - t[i])[:, None]; f = ((x - t[i])[:, None]) / h; a, b = P[i], P[i + 1]
    return a * (1 + 2 * f) * (1 - f) ** 2 + S[i] * h * f * (1 - f) ** 2 + b * f * f * (3 - 2 * f) + S[i + 1] * h * f * f * (f - 1)
def inside(O, X, Y):
    """How far a place is inside an outline; less than 0 outside."""
    D = np.full(X.shape, 1e9); w = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(O, np.roll(O, -1, 0)):
        ex, ey = x1 - x0, y1 - y0; q = ex * ex + ey * ey
        if q < 1e-12: continue
        t = np.clip(((X - x0) * ex + (Y - y0) * ey) / q, 0, 1); D = np.minimum(D, np.hypot(X - x0 - t * ex, Y - y0 - t * ey))
        if y0 != y1: w ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
    return np.where(w, D, -D)
def ov(x, y, rx, ry=None, a=0, b=360, n=60): t = np.radians(np.linspace(a, b, n, endpoint=b - a < 360)); return np.c_[x + rx * np.cos(t), y + (ry or rx) * np.sin(t)]
def bx(x0, y0, x1, y1, r=3, n=8): return np.vstack([ov(x, y, r, r, a, a + 90, n) for x, y, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270))])
def soften(P, m=160): P = A3(P); return curve(np.vstack([P, P[:1]]), m)[:-1]
def cloudline(C, n=300):
    """The outline of several circles laid over each other, seen from their middle."""
    C = A3(C); o = C[:, :2].mean(0); out = []
    for t in np.linspace(0, 2 * math.pi, n, endpoint=False): d = np.array([math.cos(t), math.sin(t)]); q = C[:, :2] - o; b = q @ d; e = b * b - (q ** 2).sum(1) + C[:, 2] ** 2; out.append(o + d * max(b[i] + math.sqrt(e[i]) for i in range(len(C)) if e[i] > 0))
    return A3(out)
flat_ = VIEW.T                                                 # turns a thing so that it faces us


# ---- the things
def phone(s):                                                # a receiver from a bent birch branch, an acorn cap on each end
    M = flat_ @ rot(z=42) @ rot(x=-14); s.at(M); s.twig([(-37, 4, 0), (-28, 18, 0), (-10, 25, 0), (10, 25, 0), (28, 18, 0), (37, 4, 0)], (9.6, 10, 9.4, 9.4, 10, 9.6), WHITE_TWIG, n=80, m=200)
    for x in (-1, 1): s.cap((x * 40.5, -8.5, 0), (-x * .16, 1, 0), 17.5, stem=0); s.turned((x * 37.4, 3.5, 0), (-x * .16, 1, 0), [(-2, 11), (1.5, 13), (5, 11), (6, 9)], MOSS)
    s.at()


def messages(s):                                             # one broad leaf is the bubble, its stem the tail, three red berries
    s.at(flat_ @ rot(z=-66) @ rot(x=8) @ rot(y=-6), (-47, -22, 0)); s.leaf(100, 41, GREEN, fold=.10, curl=.25, shape="round", stem=0); s.at(flat_); s.twig([(-44, -21, -2), (-41, -33, 0), (-46, -46, 3)], (2.6, 2.2, 2.8))
    for x, y in ((-22, -4), (1.5, 1), (25, 6)): s.ball((x, y, 12), 9.6, BERRY)
    s.at()


def camera(s):                                               # a block of bark in a band of birch, an acorn cap with a sloe in it as the lens
    s.slab(bx(-46, -30, 46, 26, 7), -16, 13, BARK, r=4, step=.55); s.slab(bx(-47, -19, 47, 14, 3), -17, 15, BIRCH, r=2); s.slab(bx(-15, 24, 21, 37, 5), -11, 9, BARK, r=3); s.ball((-33, 29, 0), (7, 5.5), BERRY)
    s.at(None, (3, -3, 24)); s.cap((0, 0, 0), (0, 0, -1), 25, stem=0, deep=.55, inside_=plain("#7A4B2A")); s.ball((0, 0, -3), 15.5, SLOE); s.at()


def maps(s):                                                 # a big rose hip stands in moss, a round of birch on it
    s.turned((0, -46, 0), (0, 1, 0), [(0, 0), (.2, 33), (3, 40), (9, 36), (15, 22), (17, 0)], MOSS, flat=.86, n=260, m=160); s.turned((0, -39, 0), (0, 1, 0), [(0, 2), (12, 5), (28, 14), (46, 25), (62, 28.5), (77, 22), (84, 11), (86, 0)], BERRY); s.at(rot(y=-6) @ rot(x=-10), (-3, 20, 27)); s.slice_((0, 0, -3), (0, 0, 1), 12.5, 5, skin=BIRCH, face=WOOD); s.at()


def clock(s):                                                # a slice of a branch, twig hands, two acorn caps as bells
    [s.twig([(x * 18, -26, -2), (x * 26, -38, 0), (x * 29, -47, 3)], (5.4, 4.4, 4)) for x in (-1, 1)]; [s.cap((x * 21, 31, -4), (x * .55, .84, 0), 15.5, stem=.3) for x in (-1, 1)]; s.slice_((0, 0, -12), (0, 0, 1), 38, 22, skin=MOSS); s.disc((0, 0, 10.6), (0, 0, 1), 32, cutwood("#F6DDA8", "#CE9A5A")); s.turned((0, 0, 6), (0, 0, 1), [(0, 36), (3, 38), (6, 36), (6.5, 32)], BARK, n=200)
    s.twig([(0, -5, 14), (.6, 12, 14.4), (0, 25, 14)], (2.9, 2.5, 2), n=24); s.twig([(-4, 2.6, 13), (8, -5, 13.4), (17, -11, 13)], (3.1, 2.7, 2.2), n=24); s.ball((0, 0, 15.5), 4.6, BERRY)


def music(s):                                                # two sloes on twigs, a yellow leaf as the beam
    for x, y in ((-27, -33), (24, -24)): s.at(rot(z=16), (x, y, 0)); s.ball((0, 0, 0), (17.5, 14), SLOE); s.at()
    s.twig([(-13, -33, 0), (-12, 0, 1), (-14, 34, 0)], (4, 3.4, 3.6)); s.twig([(38, -24, 0), (39, 10, 1), (37, 43, 0)], (4, 3.4, 3.6)); s.at(flat_ @ rot(z=-76) @ rot(x=-6), (-27, 27, 8)); s.leaf(80, 13.5, YELLOW, fold=.12, curl=-.15, shape="oval", stem=6); s.at()


def weather(s):                                              # a sun of yellow leaves behind a cloud of birch bark
    c = A3((-14, 15, -12))
    for i in range(9): s.at(rot(z=-40 * i - 8) , c + A3((0, 0, (i % 2) * 2.2))); s.leaf(43, 10.5, YELLOW, fold=.16, curl=.15, shape="oval")
    s.at(); s.slice_(c + A3((0, 0, 1)), (0, 0, 1), 19, 7, skin=BARK, face=cutwood("#FFCB45", "#E09A2A")); s.slab(cloudline([(-17, -25, 14), (0, -13, 17), (22, -12, 19), (37, -25, 13), (12, -27, 14)]), 2, 19, birch(many=1.0), r=6, bulge=3, side=birch(many=.6))


def settings(s):                                             # a cushion of moss with eight pieces of birch as teeth, a slice of a branch round the hole
    hole = ov(0, 0, 12.5)
    for i in range(8): s.at(rot(z=45 * i + 22)); s.twig([(0, 26, 0), (0, 36, 0), (0, 49, 0)], (9, 9, 8.6), WHITE_TWIG, n=60)
    s.at(); s.slab(ov(0, 0, 36, n=90), -13, 13, MOSS, r=7, holes=[hole], step=.5); s.slab(ov(0, 0, 21, n=90), 5, 17.5, WOOD, r=1.2, side=BARK, holes=[hole], step=.5)


def home(s):                                                 # a birch bark house with a roof of moss and a round door
    s.slab(np.array([(-29, -42), (29, -42), (29, 4), (0, 28), (-29, 4)]), -24, 23, BIRCH, r=2); s.slab(np.vstack([ov(-6, -24, 11.5, 12, 0, 180, 24), [(-17.5, -42), (5.5, -42)]]), 20, 27, bark("#9C5A34", "#4A2817", .6), r=1.6, step=.4); s.ball((1.5, -27, 28), 2.3, BERRY); s.slice_((17, -13, 21), (0, 0, 1), 7.5, 4, face=cutwood("#FFCB45", "#E09A2A")); s.twig([(17, 12, -10), (18, 30, -10), (17, 45, -10)], (6, 5.4, 6), WHITE_TWIG)
    for a in (1, -1): s.at(rot(z=-a * 40), (0, 35, 0)); s.slab(bx(-3, -12, 50, 0, 5) * (a, 1), -31, 31, MOSS, r=5.5, step=.5); s.sheet(*lid(a, -1, 46, -31, 31, 0), MOSS, two=True)
    s.at()
def lid(a, x0, x1, z0, z1, y): u, v = np.meshgrid(np.linspace(x0, x1, 150) * a, np.linspace(z0, z1 - 3, 150), indexing="ij"); return np.dstack([u, y + 0 * u, v]), np.dstack([u, v])


def pets(s):                                                 # a sitting cat from a dark cone and a chestnut, a birch bib, beech nuts as ears
    dark, skin = scales("#8B6A54", "#40291F", 22, 12), smooth("#8A4527", "#6A301C", .7, streak=.08)
    s.twig([(18, -40, -6), (36, -40, 2), (38, -38, 18), (22, -39, 30), (6, -40, 32)], (5, 5.4, 5.4, 4.8, 4.2), twigskin("#7A5442", "#3A241C"), ends=False); s.ball((4.5, -40, 32), (4.6, 5), smooth("#F4EAD8", None, .2), axis=(1, 0, 0)); s.turned((0, -46, 0), (0, 1, 0), [(0, 0), (1, 20), (8, 28), (24, 25), (42, 18), (54, 14)], dark, n=200); [s.ball((x, -41, 21), (8.5, 6), smooth("#F4EAD8", None, .2)) for x in (-9.5, 9.5)]; s.turned((0, -27, 15.5), (0, 1, -.22), [(0, 0), (3, 6), (13, 10.5), (24, 11), (31, 8), (34, 0)], birch(many=.7), flat=.95)
    for x in (-1, 1): s.at(rot(z=-x * 24), (x * 13, 30, 2)); s.turned((0, 0, 0), (0, 1, 0), [(0, 11), (8, 8.5), (16, 4), (20, 0)], smooth("#A4592F", "#6A301C", .5), flat=.6)
    s.at(); s.ball((0, 19, 5), (23.5, 19), skin); s.ball((0, 11, 22), (8.6, 6), smooth("#F4EAD8", None, .2)); s.ball((0, 14.6, 28), (2.6, 1.8), BERRY)
    for x in (-10, 10): s.ball((x, 22.5, 24), (4.3, 4.1), smooth("#F0BE3A", None, .8)); s.ball((x * 1.0 - .4, 22.5, 27.2), (1.5, 3.2), smooth("#17120F", None, .9))


def coffee(s):                                               # a cup from half a walnut with a twig handle, on a leaf, two feathers as steam
    s.at(rot(x=-82) @ rot(z=74), (52, -41, 6)); s.leaf(104, 34, GREEN, fold=.14, curl=-.12, shape="oval", stem=5); s.at(); s.twig([(24, 4, 0), (40, 6, 0), (45, -7, 0), (37, -21, 0), (20, -26, 0)], (4.4, 4.2, 4.2, 4, 3.8)); s.turned((-3, -40, 2), (0, 1, 0), [(0, 0), (.5, 12), (8, 24), (22, 31), (38, 32.5), (41, 31), (39, 28.5)], NUT, n=240, m=150); s.disc((-3, -3.4, 2), (0, 1, 0), 29.6, plain("#4A2A1A", .25)); s.turned((-3, -4, 2), (0, 1, 0), [(0, 29), (4, 30), (5.5, 31.4)], plain("#E2B377"), flip=True, m=20)
    for x, t, l in ((-13, 0, 40), (8, 0, 47)): s.at(flat_ @ rot(z=t), (x, -2, 2)); s.leaf(l, 5.6, feather(), fold=.2, twist=.5, shape="long", sway=5)
    s.at()


def flights(s):                                              # an acorn with two green leaves as wings and a red leaf as its tail
    M = flat_ @ rot(z=-42) @ rot(x=-14); s.at(M); s.twig([(0, 8, 0), (0, -20, 0), (0, -47, 1)], (10, 8, 4.4)); s.acorn((0, 21, 0), (0, 1, 0), 12.5); s.ball((0, 47, 0), 3.6, BERRY)
    for x in (-1, 1): s.at(M @ rot(z=-x * 90) @ rot(y=x * 5), M @ A3((x * 3, 5, 10.5))); s.leaf(56, 14.5, GREEN, fold=.08, curl=.08, shape="oval"); s.at(M @ rot(z=-x * 90), M @ A3((x * 1.5, -41, 5))); s.leaf(26, 8, RED, fold=.08, shape="oval"); s.at(M @ rot(z=-x * 74), M @ A3((0, 47, 1))); s.leaf(19, 4.2, YELLOW, fold=.08, shape="oval")
    s.at()


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job, k=16):
    """Built with room around it, then moved into the middle of its picture."""
    s = Stump(job, k=k); THINGS[job](s); im = s.picture(); a = np.asarray(im)[..., 3]; y, x = np.nonzero(a > 10); b = (x.min(), y.min(), x.max(), y.max()); assert min(b[:2]) > 0 and b[2] < im.width - 1 and b[3] < im.height - 1, f"{job}: runs off the stump"
    r = max(b[2] - b[0], b[3] - b[1]) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((b[0] + b[2]) / 2 - r, (b[1] + b[3]) / 2 - r, (b[0] + b[2]) / 2 + r, (b[1] + b[3]) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Forest Finds", halo=dict(width=1.1, solid=.8), has=tuple(THINGS), draw=draw)

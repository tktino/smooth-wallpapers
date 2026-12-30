"""After You: a white duck and her three ducklings cross a wide wet street, in no hurry at all. The last one has stopped to look at itself.
By day the sun comes in low from the far left; by night a warm light waits outside the picture, on the near left. Sketch, tall only.
  python3 -W ignore make.py <folder> [day|night] [dots per dot of the finished size, 1 = 1082 x 2342]"""
import os, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw
F = np.float32
SX = float(os.environ.get('SX', 1.7))                                          # how far her shadow leans to the right at night; 1.5 and 2.1 are still to be compared
W, H = 1082, 2342
ELEV, DIST, PX, AIM = np.radians(31.), 380., 8.05, (541., .352 * H)            # height of the eye, its distance in cm, dots to a cm where the ducks walk
FW, UP, RT = np.array([0, np.cos(ELEV), -np.sin(ELEV)], F), np.array([0, np.sin(ELEV), np.cos(ELEV)], F), np.array([1, 0, 0], F)
EYE = np.array([0, 0, 9], F) - FW * DIST
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-6, None) ** (1 / 2.4) - .055)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
dot = lambda a, b: (a * b).sum(-1)
film = lambda c: np.where(c < .6, c, .6 + .4 * np.tanh((c - .6) / .4))

def ray(x, y): d = FW * DIST + RT * ((x - AIM[0]) / PX)[..., None] - UP * ((y - AIM[1]) / PX)[..., None]; return nrm(d.astype(F))
def spot(P): v = P - EYE; z = dot(v, FW); return AIM[0] + dot(v, RT) / z * DIST * PX, AIM[1] - dot(v, UP) / z * DIST * PX
def rot(ax, deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]; m = np.eye(3, dtype=F); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m

_g = np.random.default_rng(4).random((256, 256)).astype(F)
def noise(x, y, r, no=0):
    """Smooth unevenness, -1 to 1, spots about r wide."""
    x, y = x / r + 37.3 * no + 1000, y / r + 91.7 * no + 1000; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: _g[a & 255, b & 255]
    return 2 * ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v) - 1

# ---- shapes ----
def egg(p, c, r): q = (p - np.array(c, F)); r = np.array(r, F); a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1); return a * (a - 1) / np.maximum(b, 1e-6)
def limb(p, a, b, ra, rb, flat=(1, 1, 1)):
    a, b, f = np.array(a, F), np.array(b, F), np.array(flat, F); q = p - a; d = b - a; t = np.clip(q @ d / (d @ d), 0, 1); return np.linalg.norm((q - t[..., None] * d) / f, axis=-1) * min(flat) - (ra + (rb - ra) * t) * min(flat)
def join(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def plate(p, poly, z0, z1):
    """A thin plate with the outline poly: the web of a foot."""
    x, y = p[..., 0], p[..., 1]; d = np.full(x.shape, 1e9, F); s = np.ones(x.shape, F); n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[i - 1]; ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = y >= ay, y < by, ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    a, b = s * np.sqrt(d), np.abs(p[..., 2] - (z0 + z1) / 2) - (z1 - z0) / 2; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - .10

WEB = [(-.5, .35), (1.6, 1.35), (3.35, 2.35), (3.5, 1.9), (3.35, 1.1), (4.0, .30), (4.3, 0), (4.0, -.3), (3.35, -1.1), (3.5, -1.9), (3.35, -2.35), (1.6, -1.35), (-.5, -.35)]

class Duck:
    """x forward, y to its left, z up, in cm. foot: which one carries (+1 left, -1 right); swing: where the other is, forward or back; look: head to the side, down."""
    def __init__(s, at, yaw, size, kid, foot=1, swing=5., lift=2.5, roll=7., look=(0, 0), stoop=0., seed=1):
        s.at, s.size, s.kid, s.foot, s.swing, s.lift, s.stoop, s.seed = np.array([*at, 0], F), size, kid, foot, swing, lift, stoop, seed; s.M = rot("z", yaw); s.T = rot("y", stoop) @ rot("x", 0) ; s.R = rot("x", -roll * foot) ; s.K = rot("z", look[0]) @ rot("y", look[1]); s.tall = (17 if kid else 40) * size
        s.mid = s.at + np.array([0, 0, s.tall * .45], F); s.reach = (13 if kid else 31) * size
    def local(s, P): return ((P - s.at) @ s.M) / s.size
    def feet(s, p):
        out = []; w, hip, f = (2.0, 5.2, .66) if s.kid else (3.7, 10.5, 1.18)
        for side in (1, -1):
            on = side == s.foot; x = (.6 if on else s.swing) + (0 if s.kid else .5); z = .12 if on else s.lift; y = side * w * (.62 if on else .95); tip = 0 if on else (28 if s.swing < 0 else -12)
            q = ((p - np.array([x, y, z], F)) @ rot("z", -side * 8)) @ rot("y", tip); a = plate(q / f, WEB, 0, .16) * f
            for t in ((3.35, 2.3), (4.2, 0), (3.35, -2.3)): a = join(a, limb(q / f, (-.2, 0, .32), (t[0], t[1], .18), .30, .20) * f, .25 * f)
            heel = np.array([x - .1 * f, y, z + .35 * f]); knee = np.array([x * .45 - (.9 if s.kid else 2.), side * w * .9, hip * .62]); a = join(a, limb(p, heel, knee, .30 * f, .36 * f), .5 * f); a = join(a, limb(p, knee, (0 if s.kid else -.6, side * w * .85, hip), .36 * f, .75 * f), .5 * f); out.append(a)
        return np.minimum(*out)
    def head(s, p):
        c = np.array((4.6, 0, 11.6) if s.kid else (15.2, 0, 32.2), F); return ((p - c) @ s.K) + c
    def body(s, p):
        """All that carries down or feathers."""
        piv = np.array([0, 0, 6 if s.kid else 14], F); p = (p - np.array([0, s.foot * (.35 if s.kid else .9), 0], F) - piv) @ s.R @ s.T + piv; h = s.head(p)
        if s.kid:
            q = (p - np.array([-.2, 0, 6.4], F)) @ rot("y", -16); d = egg(q, (0, 0, 0), (5.5, 3.55, 3.5)); d = join(d, egg(p, (2.6, 0, 6.5), (3.3, 3.1, 3.3)), 2.); d = join(d, limb(p, (-4.4, 0, 6.4), (-7.0, 0, 7.6), 1.5, .45), 2.2); d = join(d, limb(p, (3., 0, 8.), (4.3, 0, 11.), 2.3, 1.9), 2.2)
            d = join(d, egg(h, (4.7, 0, 11.9), (2.85, 2.4, 2.45)), 1.1); d = join(d, egg(h, (5.6, 0, 11.3), (2.3, 2.15, 1.75)), .9)
            for y in (1, -1): d = join(d, egg((p - np.array([-.9, y * 3.35, 6.7], F)) @ rot("y", -8), (0, 0, 0), (2.5, .62, 1.15)), .35)
            return d, p, h
        q = (p - np.array([-1, 0, 15.6], F)) @ rot("y", -13); d = egg(q, (0, 0, 0), (15.2, 7.4, 7.2)); d = join(d, egg(p, (8.2, 0, 16.0), (7.0, 6.5, 7.2)), 4.); d = join(d, limb(q, (-11, 0, 1.4), (-20.5, 0, 4.0), 4.2, .7, (1, 1, .62)), 4.); d = join(d, limb(p, (10.2, 0, 19.), (13.6, 0, 26), 4.6, 2.7), 5.); d = join(d, limb(p, (13.6, 0, 26), (14.8, 0, 32), 2.7, 2.45), 1.)
        d = join(d, egg(h, (15.4, 0, 32.6), (3.9, 2.85, 3.05)), 1.6); d = join(d, egg(h, (17.3, 0, 31.7), (2.6, 2.2, 2.0)), 1.3)
        for y in (1, -1): w = (p - np.array([-3.2, y * 5.4, 16.9], F)) @ rot("z", y * 12) @ rot("y", -9); d = join(d, egg(w, (0, 0, 0), (12.2, 1.55, 4.7)), .9); d = join(d, limb(w, (-8, 0, .5), (-13.6, 0, 1.0), 1.7, .5, (1, .6, 1)), 1.6)
        return d, p, h
    def bill(s, h):
        if s.kid: return join(limb(h, (6.8, 0, 11.35), (9.5, 0, 10.75), .95, .80, (1, 1, .55)), egg(h, (7.3, 0, 11.7), (1.1, .75, .7)), .6)
        q = (h - np.array([19., 0, 31.7], F)) @ rot("y", 15); q[..., 2] = q[..., 2] - .035 * np.clip(q[..., 0], 0, 9) ** 2       # broad and flat, hollow on top, a little up at the tip
        a = join(limb(q, (0, 0, .35), (4.3, 0, -.15), 1.35, 1.75, (1, 1, .36)), egg(q, (-.2, 0, .55), (2.6, 1.35, 1.25)), 1.3); return join(a, limb(q, (0, 0, -.75), (3.9, 0, -.75), 1.15, 1.35, (1, 1, .25)), .12)
    def eye(s, h): c, r = ((6.05, 1.95, 12.4), .52) if s.kid else ((17.1, 2.28, 33.4), .66); q = h.copy(); q[..., 1] = np.abs(q[..., 1]); return np.linalg.norm(q - np.array(c, F), axis=-1) - r
    def dist(s, P, what=False):
        p = s.local(P); d, b, h = s.body(p); parts = [d, s.bill(h), s.feet(p), s.eye(h)]
        if what: return np.argmin(parts, 0), p, h
        return np.minimum(np.minimum(parts[0], parts[1]), np.minimum(parts[2], parts[3])) * s.size
    def normal(s, P, e=.05): return nrm(np.stack([s.dist(P + e * np.eye(3, dtype=F)[i]) - s.dist(P - e * np.eye(3, dtype=F)[i]) for i in range(3)], -1))
    def meet(s, O, D, n=72):
        """Where rays from O along D meet the duck; far away where they do not."""
        b = dot(s.mid - O, D); m = np.linalg.norm(O + b[..., None] * D - s.mid, axis=-1) < s.reach; t = np.full(b.shape, 1e9, F); k = np.flatnonzero(m & (b > 0)); o, d = O[k] if O.ndim > 1 else np.broadcast_to(O, (len(k), 3)), D[k]; u = np.maximum(b[k] - s.reach, .02); on = np.arange(len(k)); hit = np.zeros(len(k), bool)
        for _ in range(n):
            if not len(on): break
            g = s.dist(o[on] + u[on, None] * d[on]); u[on] += g * .85; done = g < .015; hit[on[done]] = True; on = on[~done & (u[on] < b[k][on] + s.reach)]
        t[k[hit]] = u[hit]; return t
    def veil(s, P, light, soft):
        """How much of the light reaches P past this duck, 0 to 1; the edge gets softer with the way."""
        L, far = light(P); b = dot(s.mid - P, L); m = (np.linalg.norm(P + b[..., None] * L - s.mid, axis=-1) < s.reach * 1.25) & (b > -s.reach) & (P[..., 2] < s.tall + 1); out = np.ones(b.shape, F); k = np.flatnonzero(m)
        for part in np.array_split(k, max(1, len(k) // 60000)):
            u = np.maximum(b[part] - s.reach, .5); end = b[part] + s.reach; r = np.ones(len(part), F)
            for _ in range(72): g = s.dist(P[part] + u[:, None] * L[part]); r = np.minimum(r, np.clip(.5 + .5 * g / (soft * np.maximum(u, .5)), 0, 1)); u = np.minimum(u + np.clip(np.abs(g), .7, 4.), end)
            out[part] = r * r * (3 - 2 * r)
        return out

def profile(d, G, throw, grow, soft):
    """Her side view thrown on the street, as if cut from card: throw = where a cm of height lands. So the shadow has a head and a bill."""
    if not hasattr(d, "card"):
        x, z = np.meshgrid(np.arange(-26, 30, .25, dtype=F), np.arange(0, 40, .25, dtype=F)); m = np.full(x.shape, 9., F)
        for y in np.arange(-8, 8.1, .5): p = np.stack([x, np.full_like(x, y), z], -1).reshape(-1, 3); m = np.minimum(m, d.dist((p * d.size) @ d.M.T + d.at).reshape(x.shape))
        d.card = m
    u = d.M[:, 0]; q = G - d.at; k = u[0] * throw[1] - u[1] * throw[0]; a = (q[:, 0] * throw[1] - q[:, 1] * throw[0]) / k; z = (u[0] * q[:, 1] - u[1] * q[:, 0]) / k; a = a / (1 + grow * np.clip(z, 0, 40)); i, j = (a + 26) * 4, z * 4; ok = (i > 0) & (i < d.card.shape[1] - 2) & (j > -3) & (j < d.card.shape[0] - 2); i, j = np.clip(i, 0, d.card.shape[1] - 2), np.clip(j, 0, d.card.shape[0] - 2)
    i0, j0 = i.astype(int), j.astype(int); fx, fz = i - i0, j - j0; c = d.card; m = (c[j0, i0] * (1 - fx) + c[j0, i0 + 1] * fx) * (1 - fz) + (c[j0 + 1, i0] * (1 - fx) + c[j0 + 1, i0 + 1] * fx) * fz; return np.where(ok, step(-.5, .5, m / (.25 + soft * np.clip(z, 0, 40))), 1.)

FAMILY = [Duck((-25.5, 0), 192, 1.0, False, foot=1, swing=-6.5, lift=2.2, roll=7, look=(0, 3), seed=1),
          Duck((8.9, 4), 190, .98, True, foot=-1, swing=3.2, lift=.9, roll=9, look=(-6, -6), seed=2),
          Duck((25.6, 7), 197, .95, True, foot=1, swing=-2.6, lift=1.0, roll=9, look=(24, -2), seed=3),
          Duck((47.6, 9), 206, .98, True, foot=1, swing=-.3, lift=.12, roll=0, look=(10, 40), stoop=13, seed=4)]

away = nrm(np.array([-.92, .30, .37], F)); lamp = np.array([-130, -80, 82], F)
LOOK = {"day": dict(light=lambda P: (np.broadcast_to(away, P.shape), np.ones(P.shape[:-1], F)), sun=np.array([4.5, 2.95, 1.55], F) * 1.0, sky=np.array([.45, .65, .90], F), shade=.62, back=np.array([.16, .11, .07], F), soft=.045, road="#5B6672", paint="#D8D6CE", mirror=np.array([.22, .33, .44], F)),
        "night": dict(light=lambda P: (nrm(lamp - P), 1 / (np.linalg.norm(lamp - P, axis=-1) / 150) ** 1.1), sun=np.array([1.72, 1.0, .41], F), sky=np.array([.018, .034, .080], F), shade=1., back=np.array([.10, .055, .02], F), soft=.012, card=((SX, 1.5), .007, .035), road="#525C6A", paint="#CFCDC6", mirror=np.array([.006, .014, .034], F))}

def coat(d, P, L_):
    """The light on a duck at the points P."""
    N = d.normal(P); what, p, h = d.dist(P, True); L, far = L_["light"](P); V = nrm(EYE - P); nl = dot(N, L); veil = np.ones(len(P), F)
    for o in FAMILY: veil = veil * o.veil(P + N * .7, L_["light"], .10 if o is d else L_["soft"])
    fur = what == 0; yellow = lin(hexa("#FFC838")); deep = lin(hexa("#F7A51E")); white = lin(hexa("#F3EFE6")); orange = lin(hexa("#F08A1C")); base = np.empty((len(P), 3), F)
    if d.kid: t = np.clip(.5 + .16 * noise(p[:, 0] * 1.4 + p[:, 1], p[:, 2] * 1.4, 1.3, d.seed) + .05 * (p[:, 2] - 8), 0, 1)[:, None]; base[:] = deep * (1 - t) + yellow * t; orange = lin(hexa("#E8912A"))
    else: base[:] = white
    if not d.kid:
        a = -p[:, 0]; z = p[:, 2] - 16.6 - .10 * a; row = np.clip((a + 1.2 * np.abs(z) - 1) / 3.6, 0, 5); on = step(5.2, 6.6, np.abs(p[:, 1]) + .25 * np.clip(a, 0, 12)) * step(-6, -1, a) * step(4.8, 3.6, np.abs(z)); base *= (1 - .36 * on * (row % 1) ** 5 * step(0, .4, row))[:, None]
        long = np.sin(z * 4.4); base *= (1 - .24 * on * step(6, 11, a) * np.clip(long, 0, 1) ** 4)[:, None]
    base[(what == 1) | (what == 2)] = orange; base[what == 3] = lin(hexa("#14100E")); w = np.where(fur, .32, .05); diff = np.clip((nl + w) / (1 + w), 0, None); up = .5 + .5 * N[:, 2]; near_ = np.clip(P[:, 2] / (4 if d.kid else 9), 0, 1)
    L_ = dict(L_, sky=L_["sky"] * L_["shade"], sun=L_["sun"] * (.86 if L_["shade"] < 1 else 1))
    if d.kid: near_ = near_ * .9 + .1
    air = L_["sky"] * np.array([1.75, 1.0, .8], F) if d.kid else L_["sky"]                               # the yellow stays warm in the shade: down lets light through
    c = base * (L_["sun"] * (diff * veil * far)[:, None] + air * (.35 + .9 * up)[:, None] * (.35 + .65 * near_)[:, None] + L_["back"] * ((1 - up) * (1 - .4 * near_))[:, None])
    edge = 1 - np.clip(dot(N, V), 0, 1); thru = np.clip(-dot(V, L) * .5 + .62, 0, 1); glow = np.where(fur, edge ** 2.2 * thru * np.clip(nl + .55, 0, 1) * (.45 + .55 * veil), 0) * far; c += (base ** (.8 if d.kid else 1)) * L_["sun"] * (glow * (.75 if d.kid else .55))[:, None]
    Hh = nrm(L + V); sp = np.clip(dot(N, Hh), 0, 1); hard = np.where(what == 3, 40, 26); c += L_["sun"] * (np.where(fur, 0, np.where(what == 3, 5., .10)) * sp ** hard * np.maximum(veil, what == 3) * far)[:, None]
    return c, N, what, p, h

def flow(d, p, h, N):
    """Which way the down lies: from the bill to the tail, and a little to the ground."""
    v = np.zeros_like(p); v[:, 0] = -1; hi = (9.6 if d.kid else 22); up = step(hi - (1.5 if d.kid else 3), hi + (1.5 if d.kid else 5), p[:, 2]); v[:, 2] = -.25 - .75 * up; v[:, 0] = -1 + .45 * up; v = v @ d.M.T; v = v - dot(v, N)[:, None] * N; return nrm(v)

def ducks(L_, k):
    """Every duck with its down, far ones first: a list of (left, top, picture with alpha in linear light)."""
    out = []
    for d in sorted(FAMILY, key=lambda d: -d.at[1]):
        rng = np.random.default_rng(d.seed); cx, cy = spot(d.mid[None]); r = d.reach * PX * 1.12; x0, y0, x1, y1 = [int(v) for v in (cx[0] - r, cy[0] - r, cx[0] + r, cy[0] + r)]; q = 2 * k; w, h_ = int((x1 - x0) * q), int((y1 - y0) * q)
        yy, xx = np.mgrid[0:h_, 0:w].astype(F); D = ray(x0 + (xx.ravel() + .5) / q, y0 + (yy.ravel() + .5) / q); t = d.meet(EYE, D); hit = np.flatnonzero(t < 1e8); P = EYE + t[hit, None] * D[hit]; c, N, what, p, h = coat(d, P, L_)
        img = np.zeros((h_ * w, 4), np.uint8); img[hit, :3] = np.clip(srgb(film(c)) * 255, 0, 255); img[hit, 3] = 255; im = Image.fromarray(img.reshape(h_, w, 4)); draw = ImageDraw.Draw(im); fur = np.flatnonzero(what == 0); T = flow(d, p, h, N)
        clear = np.minimum(d.eye(h), d.bill(h) + .12) > (.10 if d.kid else .2); fur = fur[clear[fur]]
        # down: thousands of short soft hairs; feathers: longer and flatter, lying close
        n = int(len(fur) * (.42 if d.kid else .16)); pick = rng.choice(fur, n); pick = pick[np.argsort(-t[hit][pick], kind="stable")]; face = step(9.5, 11.5, p[pick, 2]) if d.kid else step(24, 31, p[pick, 2])
        ln = (rng.uniform(.40, 1.05, n) * (1 - .45 * face) if d.kid else rng.uniform(.6, 1.5, n) * (1 - .55 * face)) * d.size; way = nrm(T[pick] + N[pick] * (rng.uniform(.15, .75, n) if d.kid else rng.uniform(.01, .07, n))[:, None] + rng.normal(0, .20 if d.kid else .07, (n, 3)).astype(F)); way[:, 2] -= .12
        ends = P[pick] + way * ln[:, None]; _, _, hq = d.dist(ends, True); _, _, hm = d.dist(P[pick] + way * (ln * .5)[:, None], True); ln = np.where(np.minimum(d.eye(hq), d.eye(hm)) < (.16 if d.kid else .24), .02, ln)      # none across the eye
        a = P[pick]; m, e = a + way * (ln * .55)[:, None], a + way * ln[:, None] + np.array([0, 0, -.10], F) * ln[:, None]; tone = rng.normal(1, .10 if d.kid else .05, n).clip(.6, 1.4)[:, None]; col = c[pick] * tone; cr = np.clip(srgb(film(col)) * 255, 0, 255).astype(int); ct = np.clip(srgb(film(col * (1.14 if d.kid else 1.05))) * 255, 0, 255).astype(int)
        xy = [np.stack([(u - x0) * q, (v - y0) * q], -1) for u, v in (spot(a), spot(m), spot(e))]; wd = 1 if d.kid else max(1, round(1.5 * k))
        for i in range(n): draw.line([tuple(xy[0][i]), tuple(xy[1][i])], fill=(*cr[i], 255), width=wd); draw.line([tuple(xy[1][i]), tuple(xy[2][i])], fill=(*ct[i], 255), width=1)
        a = np.asarray(im).astype(F) / 255; a = np.dstack([lin(a[..., :3]) * a[..., 3:], a[..., 3]]); out.append((x0, y0, np.stack([np.asarray(Image.fromarray(a[..., i]).resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.BOX)) for i in range(4)], -1)))
    return out

def blur(a, sx, sy):
    for ax, r in ((1, sx), (0, sy)):
        if r < .3: continue
        i = np.arange(-int(3 * r) - 1, int(3 * r) + 2); g = np.exp(-(i / r) ** 2 / 2).astype(F); g /= g.sum(); m = len(i) // 2; b = np.moveaxis(a, ax, 0); p = np.pad(b, [(m, m)] + [(0, 0)] * (b.ndim - 1), mode="edge"); a = np.moveaxis(sum(g[j] * p[j:j + b.shape[0]] for j in range(len(g))), 0, ax)
    return a

def road(name, L_, k):
    w, h = int(W * k), int(H * k); yy, xx = np.mgrid[0:h, 0:w].astype(F); X, Y = (xx + .5) / k, (yy + .5) / k; D = ray(X, Y); t = -EYE[2] / D[..., 2]; G = EYE + t[..., None] * D; G[..., 2] = 0; gx, gy = G[..., 0], G[..., 1]; night = name == "night"; v = Y / H
    # stones of the asphalt, the paint over them, the water between them
    fade = np.clip(1.5 - t / 700, .25, 1); rx, ry = gx * .8 + gy * .6, gy * .8 - gx * .6; tall = .42 * noise(gx, gy, .42, 1) + .42 * noise(rx, ry, .71, 2) + .22 * noise(gx + ry * .3, gy, 1.7, 3) + .14 * noise(rx, ry, 6, 15); a = np.radians(66); s = gx * np.sin(a) - gy * np.cos(a) + .5 * noise(gx, gy, 9, 4); per, wide = 54., 27.; u = (s - PHASE) % per; end = 64 + 1.2 * noise(gx, gy, 5, 5) - gy
    paint = step(-.35, .35, np.minimum(np.minimum(u, wide - u), end) + .5 * noise(gx, gy, 1.0, 6)); worn = step(.30, .85, .75 * tall + .60 * noise(rx, ry, 19, 7) + .35 * noise(gx, gy, 4, 8)); paint = paint * (1 - .60 * worn) * (1 - step(.455, .585, v + .015 * noise(gx, gy, 20, 14))); pud = step(-.10, .55, noise(gx, gy, 34, 9) + .35 * noise(gx, gy, 11, 10) + 1.5 * np.exp(-(((gx - 37) / 13) ** 2 + ((gy - 4) / 9) ** 2)) - .25) * step(.262, .30, v) * (1 - step(.50, .60, v))
    bump = tall * (1 - .55 * paint) * (1 - .9 * pud); by, bx = np.gradient(bump); sc = k * PX * DIST / t; nx, ny = -bx * sc * .16, by * sc * .16 / np.sin(ELEV) * .6; N = nrm(np.stack([nx, ny, np.ones_like(nx)], -1))
    L, far = L_["light"](G); nl = np.clip(dot(N, L), 0, None); wet = .62 - .22 * pud; stone = lin(hexa(L_["road"])) * (1 + .38 * tall * (1 - .5 * pud) + .10 * noise(gx, gy, 60, 11))[..., None]; alb = stone * (wet * (1 - paint) )[..., None] + lin(hexa(L_["paint"])) * (paint * (.80 + .10 * tall - .18 * pud))[..., None]
    # where the light falls
    q = 3; g2 = G[::q, ::q].reshape(-1, 3); band = (v[::q, ::q] > .20) & (v[::q, ::q] < .62); veil = np.ones(len(g2), F); idx = np.flatnonzero(band.ravel())
    for d in FAMILY: veil[idx] *= profile(d, g2[idx], *L_["card"]) if "card" in L_ and not d.kid else d.veil(g2[idx], L_["light"], L_["soft"])
    veil = np.asarray(Image.fromarray(veil.reshape(band.shape)).resize((w, h), Image.BICUBIC)).clip(0, 1)
    if night: r = np.hypot((gx + 14) / 125, (gy - 14) / 78); beam = np.exp(-r ** 2.4 * .8) * step(.238, .272, v + .006 * noise(gx, gy, 70, 12)); near = step(.62, .42, v); lit = beam * near
    else: edge_ = .012 * noise(gx, gy, 45, 13) + .02 * (X / W - .5); lit = step(.246, .325, v + edge_) * step(.62, .43, v - edge_)
    sun = L_["sun"] * (nl * far * veil * lit)[..., None]; hush = np.interp(v, (0, .12, .24, .40, .60, 1), (.80, .88, .90, .80, .50, .40)).astype(F); sky = L_["sky"] * (hush * (.92 + .25 * N[..., 1]))[..., None]; c = alb * (sun + sky)
    # what the water mirrors: the sky, the light, the ducks
    V = -D; gloss = (.035 + .965 * (1 - np.clip(V[..., 2], 0, 1)) ** 5) * (.55 + 1.6 * pud) * (1 - .45 * paint); Hh = nrm(L + V); lobe = np.exp(-((1 - np.clip(dot(N, Hh), 0, 1)) / np.where(pud > .5, .020, .034))); c = c + L_["mirror"] * (hush * gloss * 3.)[..., None] + L_["sun"] * (lobe * lit * veil * far * (.22 + .45 * pud))[..., None]
    q = 2; ys, xs = slice(int(.30 * h), int(min(.585, 1) * h), q), slice(0, w, q); g3 = G[ys, xs]; shp = g3.shape[:2]; g3 = g3.reshape(-1, 3); wob = N[ys, xs].reshape(-1, 3) * np.array([.10, .10, 1], F); R = D[ys, xs].reshape(-1, 3); R = nrm(R - 2 * dot(R, nrm(wob))[:, None] * nrm(wob)); m = np.zeros((len(g3), 4), F); best = np.full(len(g3), 1e8, F)
    for d in FAMILY:
        tt = d.meet(g3 + np.array([0, 0, .02], F), R, 56); on = np.flatnonzero(tt < best)
        if len(on): m[on, :3] = coat(d, g3[on] + tt[on, None] * R[on], L_)[0]; m[on, 3] = np.exp(-(g3[on] + tt[on, None] * R[on])[:, 2] / 13); m[on, :3] *= m[on, 3:]; best[on] = tt[on]
    m = blur(m.reshape(*shp, 4), 1.2 * k, 2.4 * k); hh, ww = h * 0 + len(range(*slice(int(.30 * h), int(min(.585, 1) * h)).indices(h))), w; m = np.stack([np.asarray(Image.fromarray(m[..., i]).resize((ww, hh), Image.BICUBIC)) for i in range(4)], -1); y0 = int(.30 * h); amt = ((.10 + .42 * pud[y0:y0 + hh]) * (1 - step(.41, .52, v[y0:y0 + hh])))[..., None] * (1 - .35 * paint[y0:y0 + hh])[..., None]; c[y0:y0 + hh] = c[y0:y0 + hh] * (1 - amt * .75 * m[..., 3:]) + m[..., :3] * amt
    # where the feet touch
    dark = np.ones((h, w), F)
    for d in FAMILY: q_ = (G - d.at) @ d.M / d.size; r = (4.2, 3.) if d.kid else (10, 6); dark *= 1 - .42 * np.exp(-((q_[..., 0] / r[0]) ** 2 + (q_[..., 1] / r[1]) ** 2))
    return c * dark[..., None]

PHASE = 3.4
def paint(name, k=1.):
    L_ = LOOK[name]; c = road(name, L_, k); h, w = c.shape[:2]
    for x0, y0, a in ducks(L_, k):
        x, y = int(x0 * k), int(y0 * k); u0, v0 = max(0, -x), max(0, -y); a = a[v0:h - y, u0:w - x]; x, y = x + u0, y + v0; s = c[y:y + a.shape[0], x:x + a.shape[1]]; s[:] = s * (1 - a[..., 3:]) + a[..., :3]
    g = blur(np.clip(c - .55, 0, 2), 9 * k, 9 * k); c = film(c + .10 * g); r = np.random.default_rng(9).normal(0, .0045, (h, w, 1)); return Image.fromarray((np.clip(srgb(c) + r, 0, 1) * 255 + .5).astype(np.uint8))

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
    for n in ([sys.argv[2]] if len(sys.argv) > 2 and sys.argv[2] in LOOK else LOOK): paint(n, k).save(out / f"tall-{n}.png")

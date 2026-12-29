"""Balsa Glider: every app is a frame of pale balsa strips, as light as a model airplane, with colored tissue doped tight over some of its bays. The light comes from behind: a field is bright in the middle and deep near the wood, ribs show through as soft shadows, and through the open bays one sees the far side of the frame. All parts stand in space and are looked at from one place."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import icons

C_ = dict(red="#E03420", orange="#F28A1C", yellow="#F8C52E", sky="#5DB4E6", blue="#2F78CF", cream="#F6DFA8", balsa="#F1D8A6", spruce="#6E4526", rubber="#A8432F", glue="#D9922E", dark="#33241C")
rgb = lambda c: np.array([int(C_.get(c, c)[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
A3 = lambda P: np.asarray(P, float)
LIGHT = A3((-.46, .70, .55)); LIGHT /= np.linalg.norm(LIGHT)


def blurred(m, r):
    """Three running means one after the other, close to a bell curve of width r."""
    n = max(1, round((math.sqrt(4 * r * r + 1) - 1) / 2)); m = m.astype(np.float32)
    for ax in (0, 1):
        m = np.moveaxis(m, ax, 0)
        for _ in range(3): c = np.cumsum(np.pad(m, ((n + 1, n), (0, 0)), mode="edge"), 0, dtype=np.float64); m = ((c[2 * n + 1:] - c[:-2 * n - 1]) / (2 * n + 1)).astype(np.float32)
        m = np.moveaxis(m, 0, ax)
    return m
@lru_cache(4)
def fibers(h, w, seed):
    """Tissue against the light: short fibers in every direction, and thin and thick places."""
    g = np.random.default_rng(seed); im = Image.new("L", (w, h), 128); d = ImageDraw.Draw(im)
    for _ in range(h * w // 520): x, y, a, l = g.uniform(0, w), g.uniform(0, h), g.uniform(0, math.pi), g.uniform(8, 30); b = a + g.uniform(-.6, .6); m = (x + math.cos(a) * l / 2, y + math.sin(a) * l / 2); d.line([(x, y), m, (m[0] + math.cos(b) * l / 2, m[1] + math.sin(b) * l / 2)], fill=int(g.choice([96, 110, 146, 160])))
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 128 - 1; n = np.asarray(Image.fromarray(g.normal(0, 1, (h // 50 + 2, w // 50 + 2)).astype(np.float32)).resize((w, h), 3)); return f * .30 + n * .05
@lru_cache(4)
def grain(seed): g = np.random.default_rng(seed); return np.asarray(Image.fromarray(g.normal(0, 1, (90, 48)).astype(np.float32)).resize((48, 1024), 3)) * .6 + g.normal(0, .5, (1, 48))
def ring(c, r, n, k=40, a=0, b=360):
    """A circle in space round c, its axis n."""
    n = A3(n) / np.linalg.norm(n); u = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); t = np.radians(np.linspace(a, b, k, endpoint=b - a < 360))[:, None]; return A3(c) + r * (np.cos(t) * u + np.sin(t) * v)


class Kit:
    """The bench. Parts are given in space (x right, y up, z toward us), turned by yaw, pitch and roll, and laid from far to near: by layer first, then by how near they are."""
    def __init__(s, yaw=0, pitch=0, roll=0, scale=1., w=108, h=108, k=8, seed=1, pad=16, sun=None, wood=1.):
        a, b, c = map(math.radians, (yaw, pitch, roll)); Ry = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
        s.R, s.scale, s.k, s.pad, s.seed, s.sun, s.wood, s.mid = Rz @ Rx @ Ry, scale, k, pad, seed, sun, wood, A3((w / 2, h / 2)); s.H, s.W = round((h + 2 * pad) * k), round((w + 2 * pad) * k); s.A = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.parts = []; s.n = 0
    def turn(s, P): return A3(P) @ s.R.T
    def px(s, P): q = s.turn(P); return (q[:, :2] * (1, -1) * s.scale + s.mid + s.pad) * s.k
    def add(s, layer, P, f): s.parts.append((layer, float(s.turn(P)[:, 2].mean()), len(s.parts), f))
    def build(s): [p[3]() for p in sorted(s.parts, key=lambda p: p[:3])]; s.parts = []; return s
    # ---- pixels
    def window(s, *Q, room=16): q = np.vstack(Q); x0, y0 = np.maximum(np.floor(q.min(0)) - room, 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)) + room, (s.W, s.H)).astype(int); return x0, y0, x1, y1
    def fill(s, w, *polys, holes=(), lines=(), width=0):
        x0, y0, x1, y1 = w; im = Image.new("L", ((x1 - x0) * 3, (y1 - y0) * 3)); d = ImageDraw.Draw(im); f = lambda P: [tuple(v) for v in (P - (x0, y0)) * 3]; [d.polygon(f(P), fill=255) for P in polys]; [d.polygon(f(P), fill=0) for P in holes]; [d.line(f(P), fill=255, width=max(1, round(width * 3)), joint="curve") for P in lines]; return np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    def lay(s, w, m, col, shade=.30, high=1.1):
        x0, y0, x1, y1 = w; sl = (slice(y0, y1), slice(x0, x1)); A, a = s.A[sl], s.a[sl]; q = round(high * s.k * .6 * s.scale)
        if shade: A = A * (1 - shade * np.roll(blurred(m, high * .7 * s.k * s.scale), (q, q), (0, 1)) * (1 - m))[..., None]
        o = m + a * (1 - m); s.A[sl] = np.where(o[..., None] > 1e-4, (col * m[..., None] + A * (a * (1 - m))[..., None]) / np.maximum(o, 1e-4)[..., None], 0); s.a[sl] = o
    def shine(s, w):
        """How much light comes through from behind at every point: the sun stands at a place of the picture."""
        if s.sun is None: return None
        x, y, r, base, top, tint = s.sun; Y, X = np.mgrid[w[1]:w[3], w[0]:w[2]]; d = np.hypot(X - x, Y - y) / r; return (base + (top - base) * (.55 * np.exp(-d * d) + .45 * np.exp(-d * .9)))[..., None] * np.array(tint, np.float32)

    # ---- wood
    def strip(s, P, w=2.6, h=None, n=None, c="balsa", closed=False, layer=3, bias=0):
        """A strip with four faces and two cut ends. n: which way its upper face looks; w: across, h: along n."""
        P = A3(P); P = np.vstack([P, P[:1]]) if closed else P; T = np.gradient(P, axis=0)
        if closed: T[0] = T[-1] = P[1] - P[-2]
        T /= np.linalg.norm(T, axis=1)[:, None]; n = A3(n if n is not None else ((0, 1, 0) if abs(T[0, 1]) < .8 else (0, 0, 1))); b = np.cross(T, n * np.ones_like(T)); b /= np.linalg.norm(b, axis=1)[:, None]; n = np.cross(b, T); h = h or w; s.n += 1; no = s.n
        q = lambda i, j: P + b * w / 2 * i + n * h / 2 * j; faces = [(q(1, 1), q(-1, 1), n), (q(1, -1), q(-1, -1), -n), (q(1, 1), q(1, -1), b), (q(-1, 1), q(-1, -1), -b)]
        def draw():
            win = s.window(*[s.px(f[i]) for f in faces for i in (0, 1)]); x0, y0, x1, y1 = win; M = np.zeros((y1 - y0, x1 - x0), np.float32); F = np.zeros(M.shape + (3,), np.float32); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); base = rgb(c); g = grain(s.seed); sh = s.shine(win)
            def put(m, col): nonlocal F; F[:] = F * (1 - m[..., None]) + col * m[..., None]; M[:] = np.maximum(M, m)
            for i, (U, V, N) in enumerate(faces):
                N = s.turn(N); see = N[:, 2] > .015; lit = .66 + .46 * np.clip(N @ LIGHT, 0, 1) + .05 * N[:, 2]; U, V = s.px(U), s.px(V); k = 0
                while k < len(P) - 1:
                    if not (see[k] or see[k + 1]): k += 1; continue
                    e = k + 1
                    while e < len(P) - 1 and see[e + 1]: e += 1
                    u, v = U[k:e + 1], V[k:e + 1]; m = s.fill(win, np.vstack([u, v[::-1]])); mid = (u + v) / 2; S, D, G = near(mid, X, Y); wide = max(1.5, np.linalg.norm(u - v, axis=1).max()); t = g[(S / s.k * 4.5 / s.scale + no * 97 + i * 31).astype(int) % 1024, np.clip((D / wide + .5) * 30 + no * 7 % 17, 0, 47).astype(int)]
                    l = np.interp(G, np.arange(e - k + 1), lit[k:e + 1]); rim = m * (1 - blurred(m, .12 * s.k * s.scale + .5)); put(m, tone(base, l + .075 * t - .30 * rim)); k = e
            if not closed:
                for i, z in ((0, -1), (-1, 1)):
                    N = s.turn(T[i:i + 1] * z if i == 0 else T[-1:] * z)[0]
                    if N[2] > .02: put(s.fill(win, np.array([s.px(q(1, 1))[i], s.px(q(1, -1))[i], s.px(q(-1, -1))[i], s.px(q(-1, 1))[i]])), tone(base, np.full(M.shape, .80 + .2 * max(0, N @ LIGHT))))
            if sh is not None: F *= s.wood * (.55 + .45 * sh) * np.array([1.04, .90, .74], np.float32)
            s.lay(win, M, F.clip(0, 255))
        s.add(layer, P + (0, 0, bias), draw)
    # ---- tissue
    def tissue(s, P, c, ribs=(), holes=(), layer=2, w=1.8, thin=.93, clear=.46, bias=0, wrinkle=1., deep=1.):
        """Paper over a bay. It lets the light through: more in the middle, less near the wood and where another layer lies behind it."""
        P = A3(P)
        def draw():
            q = s.px(P); win = s.window(q); x0, y0, x1, y1 = win; u = s.k * s.scale; m = s.fill(win, q, holes=[s.px(h) for h in holes]); R = s.fill(win, lines=[s.px(r) for r in ribs], width=w * u) if len(ribs) else m * 0; Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); T = rgb(c) / 255
            wide = math.sqrt(max(m.sum(), 1)) / u; far = blurred(np.maximum(R * .75, 1 - m), np.clip(.13 * wide, .9, 3.4) * u); mid = np.clip(1.12 - 1.35 * far, 0, 1); f = fibers(s.H, s.W, s.seed)[y0:y1, x0:x1]; wr = np.zeros(m.shape, np.float32); n = len(q)
            for i in range(n):                               # fine wrinkles pull toward the corners
                a, b, d = q[i - 1] - q[i], q[(i + 1) % n] - q[i], q[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b)
                if min(la, lb) > 4 * u and a @ b / la / lb > -.8: r = np.hypot(X - d[0], Y - d[1]) / u; t = np.arctan2(Y - d[1], X - d[0]); wr += np.sin(t * 26 + 1.6 * np.sin(t * 7 + i) + i * 2) * np.exp(-r / (.20 * wide + 2)) * np.clip(r / 2.2, 0, 1)
            N = np.cross(P[1] - P[0], P[len(P) // 2] - P[0]); N = s.turn(N / (np.linalg.norm(N) + 1e-9)); face = abs(N @ LIGHT); den = (1.55 - .85 * mid) * deep - f * .55 + .13 * wrinkle * wr; lit = (.84 + .15 * face) + .20 * mid + .05 * wrinkle * wr; col = 255 * T ** np.clip(den, .35, 3)[..., None] * lit[..., None]
            sh = s.shine(win)
            if sh is not None: col = col * sh * 1.08; col = np.where(col > 190, 190 + 65 * (1 - np.exp((190 - col) / 65)), col)
            col = col * (1 - blurred(R, .30 * u)[..., None] * np.array([.30, .40, .46], np.float32)); sl = (slice(y0, y1), slice(x0, x1)); U, ua = np.dstack([blurred(s.A[sl][..., i], .30 * u) for i in range(3)]), (s.a[sl] * clear)[..., None]; col = col * (1 - ua) + U * T ** .75 * ua; s.lay(win, m * thin, col.clip(0, 255), .12)
        s.add(layer, P + (0, 0, bias), draw)
    # ---- small things
    def ball(s, p, r, c, layer=4, a=1.):
        def draw():
            x, y = s.px(A3([p]))[0]; r_ = r * s.k * s.scale; win = s.window(A3([(x - r_, y - r_), (x + r_, y + r_)])); Y, X = np.mgrid[win[1]:win[3], win[0]:win[2]]; dx, dy = (X - x) / r_, (Y - y) / r_; d = np.hypot(dx, dy); m = np.clip((1 - d) * r_ + .5, 0, 1); z = np.sqrt(np.clip(1 - d * d, 0, 1)); l = np.clip(-.46 * dx - .56 * dy + .69 * z, 0, 1); col = rgb(c) * (.52 + .60 * l)[..., None]; col = col + (255 - col) * (.8 * np.exp(-((dx + .36) ** 2 + (dy + .42) ** 2) / .035))[..., None]; sh = s.shine(win); s.lay(win, m * a, (col * (s.wood * (.55 + .45 * sh)) if sh is not None else col).clip(0, 255))
        s.add(layer, A3([p]), draw)
    def glue(s, *P, r=1.15, layer=4): [s.ball(p, r, "glue", layer, .9) for p in P]
    def picture(s):
        """At last a narrow shade along the outer edge, so that pale wood holds on a pale ground."""
        s.build(); e = np.clip(s.a - blurred(s.a, .55 * s.k), 0, 1); A = s.A * (1 - .62 * e)[..., None]; return Image.fromarray(np.dstack([A.clip(0, 255), s.a * 255]).round().astype(np.uint8), "RGBA")


def tone(c, l):
    """Wood in light and shadow: the shadow is brown, never gray."""
    t = np.clip((l - .55) / .55, 0, 1.15)[..., None]; low = c * np.array([.70, .54, .36], np.float32); return low + (c * 1.03 - low) * t


def near(P, X, Y):
    """How far along a line, how far beside it, and between which of its points."""
    best = np.full(X.shape, 1e9, np.float32); S, D, G = (np.zeros(X.shape, np.float32) for _ in range(3)); L = 0
    for i, (a, b) in enumerate(zip(P, P[1:])):
        l = max(np.linalg.norm(b - a), 1e-3); d = (b - a) / l; u = (X - a[0]) * d[0] + (Y - a[1]) * d[1]; v = (Y - a[1]) * d[0] - (X - a[0]) * d[1]; c = np.clip(u, 0, l); e = np.hypot(u - c, v); t = e < best; best[t] = e[t]; S[t] = (L + c)[t]; D[t] = v[t]; G[t] = (i + c / l)[t]; L += l
    return S, D, G


# ---- the things
def phone():                                                 # a receiver, seen a little from below: one looks into both cups
    s = Kit(yaw=-16, pitch=-27, roll=46, scale=1., seed=3); t = np.linspace(-1, 1, 13); X = 30 * t; mid = 25 - 14.5 * t ** 2; q = lambda i, u, z: (X[i], mid[i] + 9.5 * u, 9 * z)
    for z, l in ((-1, 0), (1, 3)):
        for u in (-1, 1): s.strip([q(i, u, z) for i in range(13)], 2.8, n=(0, 0, 1), layer=l)
        for i in range(2, 12, 2): s.strip([q(i, -1, z), q(i, 1, z)], 2.1, layer=l)
    for i in range(2, 12, 2): s.strip([q(i, 1, -1), q(i, 1, 1)], 2.1, layer=1); s.strip([q(i, -1, -1), q(i, -1, 1)], 2.1, layer=2)
    for i in range(12):
        c = "cream" if 4 <= i < 8 else "red"; s.tissue([q(i, 1, -1), q(i + 1, 1, -1), q(i + 1, 1, 1), q(i, 1, 1)], c, layer=.5); s.tissue([q(i, -1, 1), q(i + 1, -1, 1), q(i + 1, 1, 1), q(i, 1, 1)], c, layer=2.5)
    for x in (-34, 34):
        a, b = (x, 16, 0), (x * 1.03, -13, 0); A, B = ring(a, 12.5, (0, 1, 0), 9), ring(b, 20, (0, 1, 0), 9); Z = s.turn(ring((0, 0, 0), 1, (0, 1, 0), 9))[:, 2]
        s.tissue(ring(a, 12.5, (0, 1, 0), 36), "red", layer=5)
        for i in range(9): j = (i + 1) % 9; f = Z[i] + Z[j] > 0; s.tissue([A[i], A[j], B[j], B[i]], "red", layer=7 if f else 5.5, wrinkle=.6); s.strip([A[i], B[i]], 1.9, n=A[i] - a, layer=8 if Z[i] > 0 else 6)
        s.strip(ring(a, 12.5, (0, 1, 0), 36), 2, n=(0, 1, 0), closed=True, layer=6.5); s.strip(ring(b, 20, (0, 1, 0), 48), 3.2, 4, n=(0, 1, 0), closed=True, layer=9)
    return s


def camera():                                                # a box of strips from the right and above; its lens is a bare tube of rings
    s = Kit(yaw=-27, pitch=21, scale=.92, seed=5); x, y, z = 45, 28, 15; V = lambda a, b, c: (a * x, b * y, c * z)
    for b in (-1, 1): s.strip([V(-1, b, -1), V(1, b, -1)], 2.8, layer=0); s.strip([V(-1, b, 1), V(1, b, 1)], 3, layer=4)
    for a in (-1, 1): s.strip([V(a, -1, -1), V(a, 1, -1)], 2.8, layer=0 if a > 0 else 4); s.strip([V(a, -1, 1), V(a, 1, 1)], 3, layer=4); [s.strip([V(a, b, -1), V(a, b, 1)], 2.8, layer=4 if a < 0 or b > 0 else 0) for b in (-1, 1)]
    for a in (-.62, -.25, .12, .5): s.strip([V(a, -1, -1), V(a, -1, 1)], 1.8, layer=1); s.strip([V(a, -1, -1), V(a, 1, -1)], 1.8, layer=1)
    for a in (-.62, .62): s.strip([V(a, 1, -1), V(a, 1, 1)], 2, layer=4)
    s.tissue([V(-1, -1, -1), V(1, -1, -1), V(1, 1, -1), V(-1, 1, -1)], "orange", [[V(a, -1, -1), V(a, 1, -1)] for a in (-.62, -.25, .12, .5)], layer=.5); hole = ring((2, -2, z), 20, (0, 0, 1), 48)
    s.tissue([V(-1, -1, 1), V(1, -1, 1), V(1, 1, 1), V(-1, 1, 1)], "orange", [[V(a, -1, 1), V(a, 1, 1)] for a in (-.75, -.5, .54, .78)], [hole], layer=2); s.tissue([V(-1, -1, -1), V(-1, -1, 1), V(-1, 1, 1), V(-1, 1, -1)], "orange", [[V(-1, -1, 0), V(-1, 1, 0)]], layer=2)
    # ---- the lens
    c = (2, -2); s.strip(ring((*c, z), 20, (0, 0, 1), 48), 2.8, n=(0, 0, 1), closed=True, layer=4.2); s.tissue(ring((*c, z + 4), 18, (0, 0, 1), 48), "blue", clear=.10, ribs=[[(c[0] - 18, c[1], z + 4), (c[0] + 18, c[1], z + 4)], [(c[0], c[1] - 18, z + 4), (c[0], c[1] + 18, z + 4)]], layer=4.3)
    for p, r in zip(ring((*c, z), 20, (0, 0, 1), 8, 22, 382), ring((*c, z + 17), 18, (0, 0, 1), 8, 22, 382)): s.strip([p, r], 1.8, layer=5)
    s.strip(ring((*c, z + 17), 18, (0, 0, 1), 48), 3.2, n=(0, 0, 1), closed=True, layer=6)
    # ---- finder and release
    h = lambda a, b, d: (2 + a * (13 if b else 18), y + b * 13, d * 9)
    for d, l in ((-1, 3), (1, 7)): s.strip([h(-1, 0, d), h(-1, 1, d), h(1, 1, d), h(1, 0, d)][:2], 2.2, layer=l); s.strip([h(1, 1, d), h(1, 0, d)], 2.2, layer=l); s.strip([h(-1, 1, d), h(1, 1, d)], 2.2, layer=l + .1)
    for a in (-1, 1): s.strip([h(a, 1, -1), h(a, 1, 1)], 2.2, layer=6.8)
    s.tissue([h(-1, 0, 1), h(-1, 1, 1), h(1, 1, 1), h(1, 0, 1)], "blue", clear=.12, layer=6); s.strip([(-32, y + 1, 2), (-32, y + 8, 2)], 9, c="blue", layer=7); s.glue(V(-1, 1, 1), V(1, 1, 1), V(1, -1, 1), V(-1, -1, 1), layer=7); return s


def home():                                                  # a house from the right and a little above; the gable and the door are open
    s = Kit(yaw=-33, pitch=17, scale=.98, seed=7); x, z, f, e, r = 29, 25, -34, 6, 38; W = lambda a, y, c: (a * x, y, c * z)
    slope = lambda a, u, c: (a * 37 * u, r + 1 - (r - e + 9) * u, c)
    for a, l in ((1, 0), (-1, 3)):                           # far things first; the side at -x looks toward us
        for c in (-1, 1): s.strip([W(a, f, c), W(a, e, c)], 2.8, layer=0 if c < 0 and a > 0 else 4)
        s.strip([W(a, f, -1), W(a, f, 1)], 2.6, layer=l); s.strip([W(a, e, -1), W(a, e, 1)], 2.6, layer=l)
    for c, l in ((-1, 0), (1, 4)): s.strip([W(-1, f, c), W(1, f, c)], 2.6, layer=l); s.strip([W(-1, e, c), W(1, e, c)], 2.4, layer=l); s.strip([W(0, e, c), (0, r, c * z)], 2., layer=l)
    s.tissue([W(1, f, -1), W(1, f, 1), W(1, e, 1), W(1, e, -1)], "sky", [[W(1, f, c), W(1, e, c)] for c in (-.33, .33)], layer=.5); door = [(-9, f, z), (9, f, z), (9, -4, z), (-9, -4, z)]
    s.tissue([W(-1, f, 1), W(1, f, 1), W(1, e, 1), W(-1, e, 1)], "sky", [[(q, f, z), (q, e, z)] for q in (-19, 19)], [door], layer=2); [s.strip([(q, f, z), (q, -4, z)], 2.2, layer=4) for q in (-9, 9)]; s.strip([(-10, -4, z), (10, -4, z)], 2.2, layer=4)
    win = [(-x, -20, -9), (-x, -20, 9), (-x, -4, 9), (-x, -4, -9)]; s.tissue([W(-1, f, -1), W(-1, f, 1), W(-1, e, 1), W(-1, e, -1)], "sky", [[(-x, f, q), (-x, e, q)] for q in (-17, 17)], [win], layer=2); s.strip(win, 2., n=(1, 0, 0), closed=True, layer=4); s.strip([(-x, -20, 0), (-x, -4, 0)], 1.4, layer=4)
    # ---- the roof: both slopes, rafters under the paper, and we see the far one from inside
    for a, l in ((1, 1), (-1, 5)):
        Z = np.linspace(-31, 31, 6); s.tissue([slope(a, 0, -31), slope(a, 0, 31), slope(a, 1, 31), slope(a, 1, -31)], "red", [[slope(a, 0, c), slope(a, 1, c)] for c in Z[1:-1]], layer=l + .5)
        for c in Z: s.strip([slope(a, 0, c), slope(a, 1, c)], 2.6 if abs(c) > 30 else 1.8, layer=l + (.8 if abs(c) > 30 or a > 0 else 0))
        s.strip([slope(a, 1, -32), slope(a, 1, 32)], 2.6, layer=l + .9)
    s.strip([(0, r + 1, -32), (0, r + 1, 32)], 3, layer=6.5); s.glue((0, r + 1, 32), slope(1, 1, 31), slope(-1, 1, 31), W(-1, f, 1), layer=7); return s


def glider(s, open_=True):
    """A small glider: a wing with ribs and thickness, a hull of four long strips, bare toward the tail."""
    X = [0, 6, 15, 25, 35, 45, 54, 62]; ch = lambda x: 30 - 3 * abs(x) / 62 - 13 * max(0, (abs(x) - 45) / 17) ** 2; lead = lambda x: 14 - 5 * max(0, (abs(x) - 45) / 17) ** 2; up = lambda x: 7 + .06 * abs(x) + .17 * max(0, abs(x) - 35); U = np.linspace(0, 1, 9)
    top = lambda x, u: (x, up(x) + 5.4 * math.sin(math.pi * u ** .62) * ch(x) / 30, lead(x) - ch(x) * u); low = lambda x, u: (x, up(x) - .4, lead(x) - ch(x) * u)
    # ---- hull
    Z = [36, 24, 12, 0, -12, -24, -36, -50]; hw = [2.4, 4, 4.6, 4.6, 4, 3.2, 2.4, 1.4]; hi = [3, 5.4, 6, 6, 5.4, 4.6, 4, 3.4]; lo = [-3, -6, -7, -7, -5.4, -3.6, -1.8, 0]; q = lambda i, a, b: (a * hw[i], hi[i] if b > 0 else lo[i], Z[i])
    for a in (-1, 1):
        for b in (-1, 1): s.strip([q(i, a, b) for i in range(8)], 1.7, n=(1, 0, 0), layer=1 + (b > 0) * .4)
    for i in range(8): s.strip([q(i, 1, 1), q(i, -1, 1)], 1.3, layer=1.4); [s.strip([q(i, a, -1), q(i, a, 1)], 1.3, layer=1.2) for a in (-1, 1)]; s.strip([q(i, 1, -1), q(i, -1, -1)], 1.3, layer=1)
    for i in range(3): s.tissue([q(i, -1, 1), q(i, 1, 1), q(i + 1, 1, 1), q(i + 1, -1, 1)], "red", layer=1.5); [s.tissue([q(i, a, -1), q(i, a, 1), q(i + 1, a, 1), q(i + 1, a, -1)], "red", layer=1.3, wrinkle=.5) for a in (-1, 1)]
    # ---- tail
    T = [(0, 4, -40), (17, 4, -43), (20, 4, -47), (18, 4, -53), (0, 4, -54), (-18, 4, -53), (-20, 4, -47), (-17, 4, -43)]; s.tissue(T, "red", [[(x, 4, -40), (x, 4, -54)] for x in (-9, 0, 9)], layer=1.6); s.strip(T, 1.7, n=(0, 1, 0), closed=True, layer=1.8); F = [(0, 4, -40), (0, 19, -50), (0, 20, -55), (0, 4, -55)]; s.tissue(F, "red", [[(0, 11, -45), (0, 11, -55)]], layer=5); s.strip(F, 1.7, n=(1, 0, 0), closed=True, layer=5.2)
    # ---- wing
    for z in (-1, 1):
        for x0, x1 in zip(X, X[1:]):
            c = "red" if x0 >= 45 else "cream"
            if open_ and x0 < 6: continue
            s.tissue([low(z * x0, 0), low(z * x1, 0), low(z * x1, 1), low(z * x0, 1)], c, layer=2, wrinkle=.5); s.tissue([top(z * x0, u) for u in U] + [top(z * x1, u) for u in U[::-1]], c, layer=3 + .001 * x0, w=1.4)
    for x in sorted({z * x for z in (-1, 1) for x in X}): s.strip([top(x, u) for u in U], 1.4, 1.8, n=(1, 0, 0), layer=2.8 if 6 < abs(x) < 62 else 3.4); s.strip([low(x, 0), low(x, 1)], 1.3, layer=2.4)
    full = [z for z in [-x for x in X[:0:-1]] + X]; s.strip([low(x, 0) for x in full], 2.2, n=(0, 1, 0), layer=3.6); s.strip([low(x, 1) for x in full], 1.8, n=(0, 1, 0), layer=3.6); s.strip([top(x, .33) for x in full], 1.6, n=(0, 1, 0), layer=2.9); [s.strip([top(z * 62, 0), low(z * 62, 1)], 1.8, layer=3.6) for z in (-1, 1)]
    for a in (-1, 1): s.strip([(a * 4, 9, 18), (0, 13.6, 4), (-a * 4, 8, -20)], 1.2, c="rubber", layer=4)
    s.ball((0, 0, 38), 3.6, "yellow", layer=1.9); return s
def flights(): return glider(Kit(yaw=-38, pitch=52, roll=6, scale=.86, seed=9))


THINGS = dict(phone=phone, camera=camera, home=home, flights=flights)


@lru_cache(8)
def big(job):
    """Built with room around it, then moved into the middle of its picture."""
    s = THINGS[job](); im = s.picture(); y, x = np.nonzero(s.a > .04); a, b, c, d = x.min(), y.min(), x.max(), y.max(); assert min(a, b) > 0 and c < s.W - 1 and d < s.H - 1, f"{job}: runs off the bench"
    r = max(c - a, d - b) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Balsa Glider", halo=dict(width=.9, solid=.62), has=tuple(THINGS), draw=draw)

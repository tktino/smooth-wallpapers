"""Balsa Glider: every app is a frame of pale balsa strips, as light as a model airplane, with colored tissue doped tight over some of its bays. The light comes from behind: a field is bright in the middle and deep near the wood, ribs show through as soft shadows, and through the open bays one sees the far side of the frame. All parts stand in space and are looked at from one place: from the front, a little from above and from the left."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import icons

C_ = dict(red="#E03420", orange="#F28A1C", yellow="#F8C52E", lime="#A9CC34", green="#3FA04A", teal="#17A196", sky="#5DB4E6", blue="#2F78CF", navy="#34509E", violet="#8458C4", pink="#EE6F9F", cream="#F6DFA8", balsa="#F1D8A6", spruce="#6E4526", rubber="#A8432F", glue="#D9922E", dark="#33241C")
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
    def __init__(s, yaw=-30, pitch=18, roll=0, scale=.92, w=108, h=108, k=8, seed=1, pad=16, sun=None, wood=1.):
        a, b, c = map(math.radians, (yaw, pitch, roll)); Ry = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
        s.R, s.scale, s.k, s.pad, s.seed, s.sun, s.wood, s.mid = Rz @ Rx @ Ry, scale, k, pad, seed, sun, wood, A3((w / 2, h / 2)); s.H, s.W = round((h + 2 * pad) * k), round((w + 2 * pad) * k); s.A = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.parts = []; s.n = 0; s.ID = np.zeros((s.H, s.W), np.int32); s.at()
    def turn(s, P): return A3(P) @ s.R.T
    def px(s, P): q = s.turn(P); return (q[:, :2] * (1, -1) * s.scale + s.mid + s.pad) * s.k
    def at(s, M=None, o=(0, 0, 0)): s.M, s.o = np.eye(3) if M is None else M, A3(o); return s
    def put(s, P): return A3(P) @ s.M.T + s.o
    def add(s, kind, P, f, w=0., holes=()):
        """Keeps a part and a small picture of how near each of its points is."""
        q = s.turn(P); k = 2.; xy = (q[:, :2] * (1, -1) * s.scale + s.mid + s.pad) * k; r = max(w / 2 * k * s.scale, .7) if kind != "tissue" else 0; x0, y0 = np.floor(xy.min(0) - r - 1).astype(int); x1, y1 = np.ceil(xy.max(0) + r + 2).astype(int); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); z = q[:, 2]
        if kind == "tissue":
            im = Image.new("L", (x1 - x0, y1 - y0)); d = ImageDraw.Draw(im); d.polygon([tuple(v) for v in xy - (x0, y0)], fill=1); [d.polygon([tuple(v) for v in (s.turn(h)[:, :2] * (1, -1) * s.scale + s.mid + s.pad) * k - (x0, y0)], fill=0) for h in holes]; m = np.asarray(im) > 0; Z = plane_(xy, z, X, Y); n = len(xy)
            if n > 4 and n % 2 == 0:                         # a bent paper: one plane for every pair of its points
                best = np.full(X.shape, 1e9, np.float32)
                for i in range(n // 2 - 1): I = [i, i + 1, n - 2 - i, n - 1 - i]; c = xy[I].mean(0); d = np.hypot(X - c[0], Y - c[1]); v = d < best; Z = np.where(v, plane_(xy[I], z[I], X, Y), Z); best = np.where(v, d, best)
        elif len(P) == 1: d = np.hypot(X - xy[0, 0], Y - xy[0, 1]); m = d < r; Z = X * 0 + z[0] + w / 2
        else: _, D, G = near(xy, X, Y); d = nearest(xy, X, Y); m = d < r; Z = np.interp(G, np.arange(len(z)), z) + w / 2
        s.parts.append(dict(kind=kind, f=f, z=float(z.mean()), box=(x0, y0, x1, y1), m=m, Z=Z))
    def build(s):
        """From far to near. Two parts are compared where one covers the other; paper goes under the wood it is glued to."""
        p = s.parts; n = len(p); after = [[] for _ in p]; wait = [0] * n
        for i in range(n):
            for j in range(i):
                a, b = p[i]["box"], p[j]["box"]; x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
                if x0 >= x1 or y0 >= y1: continue
                sa, sb = (slice(y0 - a[1], y1 - a[1]), slice(x0 - a[0], x1 - a[0])), (slice(y0 - b[1], y1 - b[1]), slice(x0 - b[0], x1 - b[0])); m = p[i]["m"][sa] & p[j]["m"][sb]
                if m.sum() < 2: continue
                d = float(np.median((p[i]["Z"][sa] - p[j]["Z"][sb])[m])); ti, tj = p[i]["kind"] == "tissue", p[j]["kind"] == "tissue"
                if abs(d) < .5: d = (tj - ti) or (.01 if d >= 0 else -.01)
                u, v = (j, i) if d > 0 else (i, j); g_ = min(abs(d), 40.); after[u].append((v, g_)); wait[v] += g_
        left = set(range(n))
        while left:
            i = min((q for q in left if wait[q] <= 1e-6), key=lambda q: p[q]["z"], default=None)
            if i is None: i = min(left, key=lambda q: (wait[q], p[q]["z"]))
            left.discard(i); p[i]["f"]()
            for v, g_ in after[i]: wait[v] -= g_
        s.parts = []; return s
    # ---- pixels
    def window(s, *Q, room=16): q = np.vstack(Q); x0, y0 = np.maximum(np.floor(q.min(0)) - room, 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)) + room, (s.W, s.H)).astype(int); return x0, y0, x1, y1
    def fill(s, w, *polys, holes=(), lines=(), width=0):
        x0, y0, x1, y1 = w; im = Image.new("L", ((x1 - x0) * 3, (y1 - y0) * 3)); d = ImageDraw.Draw(im); f = lambda P: [tuple(v) for v in (P - (x0, y0)) * 3]; [d.polygon(f(P), fill=255) for P in polys]; [d.polygon(f(P), fill=0) for P in holes]; [d.line(f(P), fill=255, width=max(1, round(width * 3)), joint="curve") for P in lines]; return np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    def lay(s, w, m, col, shade=.30, high=1.1, no=0):
        x0, y0, x1, y1 = w; sl = (slice(y0, y1), slice(x0, x1)); A, a = s.A[sl], s.a[sl]; q = round(high * s.k * .6 * s.scale)
        if shade: A = A * (1 - shade * np.roll(blurred(m, high * .7 * s.k * s.scale), (q, q), (0, 1)) * (1 - m) * ((s.ID[sl] != no) | (no == 0)))[..., None]
        o = m + a * (1 - m); s.A[sl] = np.where(o[..., None] > 1e-4, (col * m[..., None] + A * (a * (1 - m))[..., None]) / np.maximum(o, 1e-4)[..., None], 0); s.a[sl] = o; s.ID[sl] = np.where(m > .5, no, s.ID[sl])
    def shine(s, w):
        """How much light comes through from behind at every point: the sun stands at a place of the picture; near it the light may have another color than far away."""
        if s.sun is None: return None
        x, y, r, base, top, tint, *far = s.sun; Y, X = np.mgrid[w[1]:w[3], w[0]:w[2]]; d = np.hypot(X - x, Y - y) / r; q = (.55 * np.exp(-d * d) + .45 * np.exp(-d * .9))[..., None]; t = np.array(tint, np.float32); t = t * q + np.array(far[0], np.float32) * (1 - q) if far else t; return (base + (top - base) * q) * t

    # ---- wood
    def strip(s, P, w=2.6, h=None, n=None, c="balsa", closed=False):
        """A strip with four faces and two cut ends. n: which way its upper face looks; w: across, h: along n."""
        P = s.put(P); P = np.vstack([P, P[:1]]) if closed else P; T = np.gradient(P, axis=0)
        if closed: T[0] = T[-1] = P[1] - P[-2]
        T /= np.linalg.norm(T, axis=1)[:, None]; n = A3(n) @ s.M.T if n is not None else A3((0, 1, 0) if abs(T[0, 1]) < .8 else (0, 0, 1)); b = np.cross(T, n * np.ones_like(T)); l_ = np.linalg.norm(b, axis=1); ok = np.nonzero(l_ > .05)[0]; b = b[ok[np.abs(np.arange(len(T))[:, None] - ok).argmin(1)]] if len(ok) else np.cross(T, (1., .01, 0)); b /= np.linalg.norm(b, axis=1)[:, None]; n = np.cross(b, T); h = h or w; s.n += 1; no = s.n; N_ = len(P)
        q = lambda i, j: P + b * w / 2 * i + n * h / 2 * j; faces = [(q(1, 1), q(-1, 1), n), (q(1, -1), q(-1, -1), -n), (q(1, 1), q(1, -1), b), (q(-1, 1), q(-1, -1), -b)]
        def draw(o, e_):
            sl_ = slice(o, e_); FA = [(U[sl_], V[sl_], N[sl_]) for U, V, N in faces]; win = s.window(*[s.px(f[i]) for f in FA for i in (0, 1)]); x0, y0, x1, y1 = win; M = np.zeros((y1 - y0, x1 - x0), np.float32); F = np.zeros(M.shape + (3,), np.float32); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); base = rgb(c); g = grain(s.seed); sh = s.shine(win)
            def put(m, col): F[:] = F * (1 - m[..., None]) + col * m[..., None]; M[:] = np.maximum(M, m)
            for i, (U, V, N) in enumerate(FA):
                N = s.turn(N); see = N[:, 2] > .015; lit = .66 + .46 * np.clip(N @ LIGHT, 0, 1) + .05 * N[:, 2]; U, V = s.px(U), s.px(V); k = 0
                while k < len(U) - 1:
                    if not (see[k] or see[k + 1]): k += 1; continue
                    e = k + 1
                    while e < len(U) - 1 and see[e + 1]: e += 1
                    u, v = U[k:e + 1], V[k:e + 1]; m = s.fill(win, np.vstack([u, v[::-1]])); mid = (u + v) / 2; L, D, G = near(mid, X, Y); wide = max(1.5, np.linalg.norm(u - v, axis=1).max()); t = g[((L / s.k + o * 3) * 4.5 / s.scale + no * 97 + i * 31).astype(int) % 1024, np.clip((D / wide + .5) * 30 + no * 7 % 17, 0, 47).astype(int)]
                    l = np.interp(G, np.arange(e - k + 1), lit[k:e + 1]); rim = np.clip(np.abs(D) / wide * 2 - .72, 0, .28) / .28; put(m, tone(base, l + .075 * t - .16 * rim)); k = e
            for i, z in ((0, -1), (N_ - 1, 1)):
                if closed or not o <= i < e_: continue
                N = s.turn(T[i:i + 1] * z)[0]
                if N[2] > .02: put(s.fill(win, np.array([s.px(q(1, 1))[i], s.px(q(1, -1))[i], s.px(q(-1, -1))[i], s.px(q(-1, 1))[i]])), tone(base, np.full(M.shape, .80 + .2 * max(0, N @ LIGHT))))
            if sh is not None: F *= s.wood * (.55 + .45 * sh) * np.array([1.04, .90, .74], np.float32)
            s.lay(win, M, F.clip(0, 255), no=no)
        step = 5 if N_ > 9 else N_
        for o in range(0, N_ - 1, step): e = min(N_, o + step + 1); s.add("wood", P[o:e], lambda o=o, e=e: draw(o, e), (w + h) / 2)
    # ---- tissue
    def tissue(s, P, c, ribs=(), holes=(), w=1.8, thin=.93, clear=.46, wrinkle=1., deep=1.):
        """Paper over a bay. It lets the light through: more in the middle, less near the wood and where another layer lies behind it."""
        P = s.put(P); ribs = [s.put(r) for r in ribs]; holes = [s.put(h) for h in holes]
        def draw():
            q = s.px(P); win = s.window(q); x0, y0, x1, y1 = win; u = s.k * s.scale; m = s.fill(win, q, holes=[s.px(h) for h in holes]); R = s.fill(win, lines=[s.px(r) for r in ribs], width=w * u) if len(ribs) else m * 0; Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); T = rgb(c) / 255
            wide = math.sqrt(max(m.sum(), 1)) / u; far = blurred(np.maximum(R * .75, 1 - m), np.clip(.13 * wide, .9, 3.4) * u); mid = np.clip(1.12 - 1.35 * far, 0, 1); f = fibers(s.H, s.W, s.seed)[y0:y1, x0:x1]; wr = np.zeros(m.shape, np.float32); n = len(q)
            for i in range(n):                               # fine wrinkles pull toward the corners
                a, b, d = q[i - 1] - q[i], q[(i + 1) % n] - q[i], q[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b)
                if min(la, lb) > 4 * u and a @ b / la / lb > -.8: r = np.hypot(X - d[0], Y - d[1]) / u; t = np.arctan2(Y - d[1], X - d[0]); wr += np.sin(t * 26 + 1.6 * np.sin(t * 7 + i) + i * 2) * np.exp(-r / (.20 * wide + 2)) * np.clip(r / 2.2, 0, 1)
            N = np.cross(P[1] - P[0], P[len(P) // 2] - P[0]); N = s.turn(N / (np.linalg.norm(N) + 1e-9)); face = abs(N @ LIGHT); den = (1.55 - .85 * mid) * deep - f * .55 + .13 * wrinkle * wr; lit = (.84 + .15 * face) + .20 * mid + .05 * wrinkle * wr; col = 255 * T ** np.clip(den, .35, 3)[..., None] * lit[..., None]
            sh = s.shine(win)
            if sh is None: L_ = col.max(2, keepdims=True); col = col * np.minimum(1, 250 / np.maximum(L_, 1)); col = col + (255 - col) * np.clip((L_ - 250) / 250, 0, .5) * .5  # brighter, but the same hue
            if sh is not None: col = col * sh * 1.08; L_ = col.max(2, keepdims=True); o_ = np.where(L_ > 200, 200 + 52 * (1 - np.exp((200 - L_) / 52)), L_); col = col * o_ / np.maximum(L_, 1); col = col + (np.array([255, 249, 226], np.float32) - col) * (.88 * (1 - np.exp(-np.maximum(L_ - 235, 0) / 210)) * np.clip((col.min(2, keepdims=True) / np.maximum(o_, 1) - .22) / .25, 0, 1))  # too much light turns pale paper white-gold, never green; red paper stays red
            col = col * (1 - blurred(R, .30 * u)[..., None] * np.array([.30, .40, .46], np.float32)); sl = (slice(y0, y1), slice(x0, x1)); U, ua = np.dstack([blurred(s.A[sl][..., i], .30 * u) for i in range(3)]), (s.a[sl] * clear)[..., None]; col = col * (1 - ua) + U * T ** .75 * ua; s.lay(win, m * thin, col.clip(0, 255), .12)
        s.add("tissue", P, draw, holes=holes)
    # ---- small things
    def ball(s, p, r, c="balsa", a=1.):
        p = s.put([p])[0]
        def draw():
            x, y = s.px(A3([p]))[0]; r_ = r * s.k * s.scale; win = s.window(A3([(x - r_, y - r_), (x + r_, y + r_)])); Y, X = np.mgrid[win[1]:win[3], win[0]:win[2]]; dx, dy = (X - x) / r_, (Y - y) / r_; d = np.hypot(dx, dy); m = np.clip((1 - d) * r_ + .5, 0, 1); z = np.sqrt(np.clip(1 - d * d, 0, 1)); l = np.clip(-.46 * dx - .56 * dy + .69 * z, 0, 1); col = rgb(c) * (.52 + .60 * l)[..., None]; col = col + (255 - col) * (.8 * np.exp(-((dx + .36) ** 2 + (dy + .42) ** 2) / .035))[..., None]; sh = s.shine(win); s.lay(win, m * a, (col * (s.wood * (.55 + .45 * sh)) if sh is not None else col).clip(0, 255))
        s.add("ball", A3([p]), draw, 2 * r)
    def glue(s, *P, r=1.15): [s.ball(p, r, "glue", .9) for p in P]
    # ---- frames
    def box(s, a, b, c=None, faces="FLT", w=2.8, ribs=0, **own):
        """Twelve strips and paper on some faces: Front, bacK, Left, Right, Top, Bottom. ribs: how many show through the front; own: another color for a face."""
        (x0, y0, z0), (x1, y1, z1) = a, b; V = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); Q = dict(F=[(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], K=[(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], L=[(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], R=[(1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)], T=[(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], B=[(0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 0, 0)])
        for j in (0, 1):
            for k in (0, 1): s.strip([V(0, j, k), V(1, j, k)], w); s.strip([V(j, 0, k), V(j, 1, k)], w); s.strip([V(j, k, 0), V(j, k, 1)], w)
        X = np.linspace(x0, x1, ribs + 2)[1:-1]
        for f in faces if c or own else (): s.tissue([V(*q) for q in Q[f]], own.get(f, c), [[(x, y0, (z0, z1)[f == "F"]), (x, y1, (z0, z1)[f == "F"])] for x in X] if f in "FK" else ())
    def slab(s, P, d, c, z=0, holes=(), ribs=(), w=2.6, spars=None, side=None, back=None, clear=.46):
        """A flat shape with thickness: one frame in front, one behind, short spars between them."""
        P = A3(P); n = len(P); f = lambda q, k: np.c_[A3(q), np.full(len(q), z + d / 2 * k)]; e1, e2 = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P; ang = np.abs(np.degrees(np.arctan2(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0], (e1 * e2).sum(1)))); I = list(spars) if spars is not None else [i for i in range(n) if ang[i] > 24]
        if spars is None and len(I) < 3: I = sorted(set(I) | {int(v) for v in np.linspace(0, n, 8, endpoint=False)})
        for k in (-1, 1): s.strip(f(P, k), w, n=(0, 0, 1), closed=True); [s.strip(f(h, k), w * .85, n=(0, 0, 1), closed=True) for h in holes]
        for i in I: s.strip([(*P[i], z - d / 2), (*P[i], z + d / 2)], w * .8)
        if side:
            for i, j in zip(I, I[1:] + I[:1]): q = P[[v % n for v in range(i, j + 1 if j > i else j + n + 1)]]; s.tissue(np.vstack([f(q, -1), f(q, 1)[::-1]]), side)
        if c: s.tissue(f(P, 1), c, [f(r, 1) for r in ribs], [f(h, 1) for h in holes], clear=clear)
        if back: s.tissue(f(P, -1), back, (), [f(h, -1) for h in holes])
    def drum(s, o, axis, prof, c=(), n=9, caps=(None, None), w=2., rw=2.6, phase=0, ribs=()):
        """A round body: rings on an axis, joined by staves, paper between them. prof: (how far along, radius); c: a color for each part."""
        a = A3(axis) / np.linalg.norm(axis); u = np.cross(a, (0, 0, 1) if abs(a[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(a, u); p = lambda h, r, t: A3(o) + a * h + r * (np.cos(np.atleast_1d(t))[:, None] * u + np.sin(np.atleast_1d(t))[:, None] * v); t = np.arange(n + 1) * 2 * math.pi / n + math.radians(phase); round_ = np.linspace(0, 2 * math.pi, 41)[:-1]; c = list(c) if isinstance(c, (tuple, list)) else [c] * (len(prof) - 1)
        for h, r in prof:
            if r > 2: s.strip(p(h, r, round_), rw, n=a, closed=True)
        for i in range(n):
            s.strip([p(h, r, t[i])[0] for h, r in prof], w, n=p(0, 1, t[i])[0] - A3(o))
            for (h0, r0), (h1, r1), k in zip(prof, prof[1:], c):
                if k: q = np.linspace(t[i], t[i + 1], 5); s.tissue(np.vstack([p(h0, r0, q), p(h1, r1, q[::-1])]), k, wrinkle=.6)
        for (h, r), k in zip((prof[0], prof[-1]), caps):
            if k: s.tissue(p(h, r, round_), k, [[p(h, 0, 0)[0], p(h, r, x)[0]] for x in np.radians(ribs)])
    def picture(s):
        """At last a narrow shade along the outer edge, so that pale wood holds on a pale ground."""
        s.build(); e = np.clip(s.a - blurred(s.a, .75 * s.k), 0, 1); A = s.A * (1 - .85 * e)[..., None]; return Image.fromarray(np.dstack([A.clip(0, 255), s.a * 255]).round().astype(np.uint8), "RGBA")


def tone(c, l):
    """Wood in light and shadow: the shadow is brown, never gray."""
    t = np.clip((l - .55) / .55, 0, 1.15)[..., None]; low = c * np.array([.70, .54, .36], np.float32); return low + (c * 1.03 - low) * t


def plane_(xy, z, X, Y):
    """How near a flat paper is at every point."""
    c = xy.mean(0); g = np.linalg.lstsq(xy - c, z - z.mean(), rcond=.02)[0]; return np.clip((X - c[0]) * g[0] + (Y - c[1]) * g[1] + z.mean(), z.min(), z.max())
def near(P, X, Y):
    """How far along a line, how far beside it, and between which of its points."""
    best = np.full(X.shape, 1e9, np.float32); S, D, G = (np.zeros(X.shape, np.float32) for _ in range(3)); L = 0
    for i, (a, b) in enumerate(zip(P, P[1:])):
        l = max(np.linalg.norm(b - a), 1e-3); d = (b - a) / l; u = (X - a[0]) * d[0] + (Y - a[1]) * d[1]; v = (Y - a[1]) * d[0] - (X - a[0]) * d[1]; c = np.clip(u, 0, l); e = np.hypot(u - c, v); t = e < best; best[t] = e[t]; S[t] = (L + c)[t]; D[t] = v[t]; G[t] = (i + c / l)[t]; L += l
    return S, D, G
def nearest(P, X, Y):
    best = np.full(X.shape, 1e9, np.float32)
    for a, b in zip(P, P[1:]): d = b - a; u = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / max(d @ d, 1e-6), 0, 1); best = np.minimum(best, np.hypot(X - a[0] - u * d[0], Y - a[1] - u * d[1]))
    return best


# ---- shapes, y up
def ov(x, y, rx, ry=None, a=0, b=360, n=36): t = np.radians(np.linspace(a, b, n, endpoint=b - a < 360)); return np.c_[x + rx * np.cos(t), y + (ry or rx) * np.sin(t)]
def rr(x0, y0, x1, y1, r=0): return A3([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]) if not r else np.vstack([ov(x, y, r, r, a, a + 90, 5) for x, y, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270))])
def crv(P, n=6, closed=False):
    P = A3(P); Q = np.vstack([P[-1:], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])]; return np.vstack(o + ([] if closed else [P[-1:]]))
def up(P, z): return np.c_[A3(P), np.full(len(P), float(z))]
def rot(x=0, y=0, z=0):
    a, b, c = map(math.radians, (x, y, z)); return np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]) @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def cloud_(x, y, k): return np.vstack([ov(x - 25 * k, y - 4 * k, 15 * k, 15 * k, 100, 270, 9), ov(x + 27 * k, y - 3 * k, 16 * k, 16 * k, -90, 75, 9), ov(x + 1 * k, y + 8 * k, 22 * k, 22 * k, 22, 158, 11)])
def heart_(x, y, r, n=44): a = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.c_[x + r * np.sin(a) ** 3, y + r * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16]


# ---- the things
VIEW = rot(x=18) @ np.array([[math.cos(math.radians(-30)), 0, -math.sin(math.radians(-30))], [0, 1, 0], [math.sin(math.radians(-30)), 0, math.cos(math.radians(-30))]])
def wheel(s, x, y, z, r, c, d=7, hub="yellow"): s.drum((x, y, z - d / 2), (0, 0, 1), [(0, r), (d, r)], None, n=6, caps=(None, c), rw=3); s.ball((x, y, z + d / 2 + 1), 2.6, hub)
def steam(s, x, y, z, h=24, c="cream", w=2.4): s.strip(up(crv([(x, y), (x + 4, y + h * .3), (x - 3, y + h * .65), (x + 2, y + h)]), z), w, c=c)


def phone(s):                                                # a receiver in the air, turned so that one looks into both cups
    s.at(VIEW.T @ rot(z=46) @ rot(x=-27) @ rot(y=16)); t = np.linspace(-1, 1, 13); X = 30 * t; mid = 25 - 14.5 * t ** 2; q = lambda i, u, z: (X[i], mid[i] + (9.5 - 3.5 * t[i] ** 2) * u, (10 - 2 * t[i] ** 2) * z)
    for z in (-1, 1):
        for u in (-1, 1): s.strip([q(i, u, z) for i in range(13)], 2.8, n=(0, 0, 1))
        for i in (4, 8): s.strip([q(i, -1, z), q(i, 1, z)], 2.2)
    for i in (4, 8): s.strip([q(i, 1, -1), q(i, 1, 1)], 2.2)
    for i in range(0, 12, 2): c = "cream" if i in (4, 6) else "red"; s.tissue([q(i, 1, -1), q(i + 1, 1, -1), q(i + 2, 1, -1), q(i + 2, 1, 1), q(i + 1, 1, 1), q(i, 1, 1)], c); s.tissue([q(i, -1, 1), q(i + 1, -1, 1), q(i + 2, -1, 1), q(i + 2, 1, 1), q(i + 1, 1, 1), q(i, 1, 1)], c)
    for x in (-32, 32):
        s.drum((x, 17, 0), (0, -1, 0), [(0, 12), (9, 18.5), (23, 20.5)], "red", n=6, w=2.2, rw=3.4); s.tissue(ring((x, 2.5, 0), 18.6, (0, 1, 0)), "red", clear=0, deep=1.25)


def messages(s):                                             # a speech bubble with three beads
    a = np.radians(np.linspace(-118, 218, 34)); P = np.vstack([np.c_[46 * np.cos(a), 8 + 33 * np.sin(a)], [(-34, -45)]]); s.slab(P, 22, "teal", side="teal", spars=[0, 4, 8, 12, 16, 20, 24, 28, 33, 34]); [s.ball((x, 8, 14), 6.4, "cream") for x in (-22, 0, 22)]


def mail(s):                                                 # an envelope, its flap closed with a bead
    s.box((-46, -31, -8), (46, 31, 8), "cream"); z = 9.5; s.tissue([(-46, 31, z), (46, 31, z), (0, -6, z)], "blue", clear=.04); [s.strip([(x, 31, z), (0, -6, z)], 2.6) for x in (-46, 46)]; [s.strip([(x, -31, 8.5), (x * .35, 0, 8.5)], 2) for x in (-46, 46)]; s.ball((0, -5, 12), 5, "blue")


def camera(s):                                               # a box of strips; the lens is a bare tube of rings
    s.box((-46, -30, -15), (46, 28, 15), "orange", "FLK", ribs=3); s.drum((4, -2, 15), (0, 0, 1), [(0, 21), (18, 19)], None, n=8, w=2.2, rw=3.2); s.tissue(up(ov(4, -2, 19), 19), "blue", [[(-16, -2, 19), (24, -2, 19)], [(4, -22, 19), (4, 18, 19)]], clear=.1)
    s.slab([(-16, 28), (24, 28), (18, 41), (-10, 41)], 18, "blue", w=2.4, clear=.15); s.strip([(-32, 29, 2), (-32, 36, 2)], 10, c="blue")


def photos(s):                                               # a picture as a little stage: sky, sun and two hills one behind the other
    s.box((-46, -36, -13), (46, 36, 13), None, w=4.4); s.tissue([(-46, -36, -12), (46, -36, -12), (46, 36, -12), (-46, 36, -12)], "sky"); s.slab(ov(18, 14, 10, n=20), 3, "cream", z=-7, w=2, spars=[0, 10], clear=.05); hill = lambda a, b, h, z, c: (s.tissue(up(np.vstack([[(a, -35)], crv([(a, -20), ((a + b) / 2, h), (b, -24)]), [(b, -35)]]), z), c, clear=.1), s.strip(up(crv([(a, -20), ((a + b) / 2, h), (b, -24)]), z + .5), 2)); hill(-20, 45, 8, -2, "green"); hill(-45, 24, -2, 6, "lime")


def maps(s):                                                 # a pin with a real hole over a round meadow
    a = np.radians(np.linspace(-32, 212, 27)); P = np.vstack([np.c_[27 * np.cos(a), 20 + 27 * np.sin(a)], [(0, -40)]]); s.slab(P, 17, "red", holes=[ov(0, 20, 11, n=20)], side="red", w=2.8, spars=[0, 6, 13, 20, 26, 27]); s.drum((0, -46, 0), (0, 1, 0), [(0, 36), (4, 36)], None, n=8, caps=(None, "lime"), rw=2.8)


def calendar(s):                                             # a block on two rings, the twelfth
    s.box((-39, -40, -9), (39, 34, 9), "cream"); s.tissue([(-39, 16, 10), (39, 16, 10), (39, 34, 10), (-39, 34, 10)], "pink", clear=.1); s.strip([(-39, 16, 10), (39, 16, 10)], 2.4); [s.strip(ring((x, 35, 3), 8, (1, 0, 0), 24), 2.6, n=(1, 0, 0), closed=True, c="spruce") for x in (-20, 20)]; z = 11.5
    s.strip([(-21, 1, z), (-12, 8, z), (-12, -29, z)], 5, 3, n=(0, 0, 1), c="spruce"); s.strip(up(crv([(2, 0), (7, 7), (15, 7), (19, 1), (15, -9), (2, -27)]), z), 5, 3, n=(0, 0, 1), c="spruce"); s.strip([(1, -28, z), (22, -28, z)], 5, 3, n=(0, 0, 1), c="spruce")


def clock(s):                                                # an alarm clock: a drum with a skin of paper
    for x in (-1, 1): s.strip([(x * 22, -28, 0), (x * 32, -46, 2)], 5); s.drum((x * 23, 30, 0), (x * .62, .78, 0), [(0, 15), (9, 11), (14, 2.4)], "teal", n=7, w=1.8, rw=2.4)
    s.drum((0, 0, -11), (0, 0, 1), [(0, 36), (22, 36)], "teal", n=12, caps=(None, "cream"), rw=3.6, ribs=range(0, 360, 90)); s.strip([(0, -3, 13), (0, 24, 13)], 4.4, 2.4, n=(0, 0, 1), c="spruce"); s.strip([(-3, 2, 13), (17, -11, 13)], 4.4, 2.4, n=(0, 0, 1), c="spruce"); s.ball((0, 0, 14.5), 4, "teal")


def music(s):                                                # two notes, their beam a short wing
    for x, y in ((-24, -34), (30, -27)): s.slab(rot(z=20)[:2, :2].dot(ov(0, 0, 17, 12, n=28).T).T + (x - 10, y), 14, "violet", side="violet", w=2.6); s.strip([(x + 5, y, 0), (x + 5, y + 66, 0)], 4.6, c="balsa")
    s.box((-20, 24, -7), (36, 44, 7), "pink", "FLTB", ribs=2)


def video(s):                                                # a clapper board, the bar with every second bay papered
    s.box((-44, -40, -8), (44, 14, 8), "navy", "FLK"); s.slab([(-11, -29), (18, -13), (-11, 3)], 4, "yellow", z=11, w=2.6, clear=.1)
    for k, M, o in ((0, None, (0, 0, 0)), (1, rot(z=17), (-44, 28, 0))):
        s.at(M, o); x0, y0 = (0, 0) if k else (-44, 15); X = np.linspace(x0, x0 + 88, 7); s.box((x0, y0, -7), (x0 + 88, y0 + 12, 7), None, w=2.4)
        for i in range(6): s.strip([(X[i + 1], y0, 7), (X[i + 1], y0 + 12, 7)], 1.8) if i < 5 else 0; (s.tissue([(X[i], y0, 7), (X[i + 1], y0, 7), (X[i + 1], y0 + 12, 7), (X[i], y0 + 12, 7)], "yellow") if i % 2 == k else 0)
    s.at(); s.ball((-43, 28, 9), 4, "yellow")


def globe(s, o, R, n, lat, land, sea, c="balsa", w=2.1):
    P = lambda a, b: A3(o) + R * np.stack([np.cos(np.radians(a)) * np.sin(np.radians(b)), np.sin(np.radians(a)) * np.ones_like(b), np.cos(np.radians(a)) * np.cos(np.radians(b))], -1); L = [-90, *lat, 90]; B_ = np.arange(n + 1) * 360 / n
    for b in B_[:-1]: q = P(np.linspace(-90, 90, 21), np.full(21, b)); s.strip(q, w, n=np.cross((0, 1, 0), q[10] - o), c=c)
    for a in lat: s.strip(P(np.full(40, a), np.arange(40) * 9.), w, n=(0, 1, 0), closed=True, c=c)
    for i, (a0, a1) in enumerate(zip(L, L[1:])):
        for j in range(n): t = np.linspace(B_[j], B_[j + 1], 5); u = np.linspace(a0, a1, 4); s.tissue(np.vstack([P(np.full(5, float(a0)), t), P(u[1:-1], np.full(2, t[-1])), P(np.full(5, float(a1)), t[::-1]), P(u[::-1][1:-1], np.full(2, t[0]))]), land if (i, j) in (sea or ()) else ("sky" if sea else land), wrinkle=.4)
def browser(s):                                              # a globe on its stand
    M = rot(z=-20); s.drum((0, -46, 0), (0, 1, 0), [(0, 21), (5, 17)], None, n=6, caps=(None, "green"), rw=3); s.strip([(0, -41, 0), (0, -34, 0)], 4); s.at(M, (0, 6, 0)); globe(s, (0, 0, 0), 33, 8, (-32, 32), "green", {(1, 0), (2, 0), (1, 7), (0, 1), (1, 3), (2, 4), (0, 5), (2, 7)}); s.strip(up(ov(0, 0, 40, 40, -92, 92, 26), 0), 3.4, 3.4, n=(0, 0, 1)); [s.ball((0, y, 0), 3, "green") for y in (-40, 40)]


def files(s):                                                # an open box with two sheets in it
    s.box((-44, -36, -17), (44, 16, 17), "yellow", "FLK", ribs=0); s.slab([(-44, 16), (44, 16), (44, 27), (-8, 27), (-15, 35), (-44, 35)], 2, "yellow", z=-16, w=2.4)
    for x, z, h, c in ((-28, -7, 40, "sky"), (-8, 4, 31, "cream")): s.tissue([(x, -20, z), (x + 40, -20, z), (x + 40, h, z), (x, h, z)], c, clear=.15); s.strip([(x, -20, z), (x, h, z), (x + 40, h, z), (x + 40, -20, z)][:2], 2); s.strip([(x, h, z), (x + 40, h, z)], 2); s.strip([(x + 40, h, z), (x + 40, -20, z)], 2)
    s.slab(rr(-13, -17, 13, -5, 2), 2, "sky", z=18.5, w=2, spars=[0, 10], clear=.1)


def weather(s):                                              # the sun behind a cloud
    for a in range(0, 360, 45): v = math.radians(a + 10); s.strip([(-10 + 30 * math.cos(v), 14 + 30 * math.sin(v), -9), (-10 + 40 * math.cos(v), 14 + 40 * math.sin(v), -9)], 4)
    s.slab(ov(-10, 14, 24, n=32), 9, "yellow", z=-9, side="yellow"); s.slab(cloud_(8, -17, .98), 20, "sky", z=9, side="sky", w=2.8, clear=.3)


def settings(s):                                             # a cog with an open hub
    P = [((r_ * math.cos(math.radians(i * 45 + d)), r_ * math.sin(math.radians(i * 45 + d)))) for i in range(8) for d, r_ in ((-14, 33), (-9.5, 45), (9.5, 45), (14, 33))]; s.slab(P, 17, "blue", holes=[ov(0, 0, 14, n=24)], w=2.6, side="blue"); s.drum((0, 0, 8), (0, 0, 1), [(0, 14), (4, 14)], None, n=6, rw=3.4)


def store(s):                                                # a market stall, every second stripe of its awning papered
    s.box((-42, -44, -15), (42, -10, 17), "lime", "FL", ribs=1); [s.strip([(x, -10, z), (x, 40 if z < 0 else 16, z)], 3) for x in (-42, 42) for z in (-15, 17)]; X = np.linspace(-46, 46, 8); f = lambda x, u: (x, 42 - 26 * u, -17 + 42 * u)
    for i in range(7): s.tissue([f(X[i], 0), f(X[i + 1], 0), f(X[i + 1], 1), f(X[i], 1)], ("lime", "cream")[i % 2]); e = up(ov((X[i] + X[i + 1]) / 2, 15, 6.5, 8, 180, 360, 9), 25.5); s.tissue(e, ("lime", "cream")[i % 2])
    [s.strip([f(x, 0), f(x, 1)], 1.8) for x in X]; [s.strip([f(-47, u), f(47, u)], 3) for u in (0, 1)]; [s.ball((x, -6, 8), 5.4, "lime") for x in (-28, -14, 0, 14, 28)]


def notes(s):                                                # a pencil, a long hull with six sides
    s.at(rot(z=-38) @ rot(x=0), (3, 3, 0)); s.drum((0, -56, 0), (0, 1, 0), [(9, 3), (27, 11.5)], "cream", n=6, w=2, phase=30); s.drum((0, -29, 0), (0, 1, 0), [(0, 11.5), (62, 11.5)], "yellow", n=6, w=2.4, phase=30); s.drum((0, 33, 0), (0, 1, 0), [(0, 12), (6, 12), (17, 11)], ("cream", "pink"), n=6, caps=(None, "pink"), phase=30); s.ball((0, -46, 0), 3.6, "dark"); s.at(); s.strip(up(crv([(-34, -46), (-22, -40), (-12, -48), (0, -41), (12, -47)]), 6), 2.6, c="spruce")


def calculator(s):                                           # an abacus, an open frame
    s.box((-42, -40, -8), (42, 40, 8), "teal", "K", w=4)
    for y, X in ((23, (-28, -14, 18, 32)), (0, (-28, 4, 18, 32)), (-23, (-28, -14, 0, 32))): s.strip([(-42, y, 2), (42, y, 2)], 1.8); [s.ball((x, y, 4), 7.4, "orange") for x in X]


def games(s):                                                # a gamepad
    P = crv([(-20, 20), (20, 20), (38, 16), (47, -8), (42, -30), (30, -28), (17, -10), (-17, -10), (-30, -28), (-42, -30), (-47, -8), (-38, 16)], 4, True); s.slab(P, 20, "navy", side="navy", w=2.8, spars=range(0, 48, 6)); z = 12; s.strip([(-35, 4, z), (-15, 4, z)], 6, 4, n=(0, 0, 1), c="yellow"); s.strip([(-25, -6, z), (-25, 14, z)], 6, 4.2, n=(0, 0, 1), c="yellow"); [s.ball((x, y, z + 1), 4.2, "yellow") for x, y in ((25, 13), (33, 4), (17, 4), (25, -5))]


def health(s):                                               # a heart and its beat
    s.slab(heart_(0, 3, 44), 19, "pink", side="pink", w=2.8, spars=[0, 5, 11, 17, 22, 27, 33, 39]); s.strip([(-36, 6, 12), (-17, 6, 12), (-9, 21, 12), (3, -14, 12), (12, 6, 12), (36, 6, 12)], 4, 3, n=(0, 0, 1), c="cream")


def contacts(s):                                             # an address book with tabs, one figure on it
    s.box((-34, -43, -11), (36, 43, 11), "violet", "FLK"); s.tissue(up(np.vstack([ov(2, -26, 22, 25, 0, 180, 18)]), 12.4), "cream", clear=.05); s.strip(up(ov(2, -26, 22, 25, 0, 180, 18), 12.4), 2.2); s.strip([(-20, -26, 12.4), (24, -26, 12.4)], 2.2); s.slab(ov(2, 17, 12, n=24), 2, "cream", z=13, w=2.2, spars=[0, 12], clear=.05); [s.box((36, y, -5), (44, y + 14, 5), "cream", "FT", w=1.8) for y in (20, -2, -24)]


def wallet(s):                                               # a wallet with two notes
    for x, h, z in ((-30, 34, -5), (-20, 27, 0)): s.tissue([(x, -10, z), (x + 52, -10, z), (x + 52, h, z), (x, h, z)], "lime", clear=.2); s.strip([(x, 0, z), (x, h, z)], 2); s.strip([(x, h, z), (x + 52, h, z)], 2); s.strip([(x + 52, h, z), (x + 52, 0, z)], 2)
    s.box((-44, -36, -10), (44, 16, 10), "violet", "FLK"); s.slab([(12, -19), (47, -19), (47, 3), (12, 3), (4, -8)], 6, "violet", z=14, w=2.6, side="violet"); s.ball((16, -8, 19), 4.6, "lime")


def bank(s):                                                 # a small temple with four columns
    s.box((-46, -44, -20), (46, -36, 20), "teal", "FLT", w=2.6); s.box((-42, 10, -17), (42, 18, 17), "teal", "FL", w=2.6); s.slab([(-46, 18), (46, 18), (0, 43)], 34, "teal", side="teal", w=3, back="teal"); s.tissue([(-38, -36, -16), (38, -36, -16), (38, 10, -16), (-38, 10, -16)], "cream")
    for x in (-33, -11, 11, 33): s.drum((x, -36, 11), (0, 1, 0), [(0, 6), (46, 5.4)], "cream", n=6, w=1.6, rw=2.4)
    s.slab(ov(0, 27, 6, n=18), 2, "cream", z=19, w=2, spars=[0, 9], clear=.1)


def shopping(s):                                             # an open bag with two handles
    V = lambda x, y, z: (x * (1 + .10 * (-y) / 40), y, z)
    for z in (-14, 14): P = [V(-34, 18, z), V(34, 18, z), V(38, -44, z), V(-38, -44, z)]; s.tissue(P, "green"); [s.strip([a, b], 2.8) for a, b in zip(P, P[1:] + P[:1])]; s.strip(up(crv([(-15, 18), (-13, 37), (0, 44), (13, 37), (15, 18)]), z), 3, n=(0, 0, 1))
    for x in (-1, 1): [s.strip([V(x * q, y, -14), V(x * q, y, 14)], 2.6) for q, y in ((34, 18), (38, -44))]
    s.tissue([V(-34, 18, -14), V(-34, 18, 14), V(-38, -44, 14), V(-38, -44, -14)], "green"); s.slab(heart_(0, -14, 14, 28), 3, "yellow", z=17, w=2.2, spars=[0, 14], clear=.05)


def food(s):                                                 # a bowl of noodles with chopsticks
    s.drum((0, -40, 0), (0, 1, 0), [(0, 17), (6, 17), (20, 36), (40, 44)], ("red", "red", "red"), n=10, rw=3.2, caps=(None, None)); s.tissue(ring((0, -3, 0), 41, (0, 1, 0)), "cream", clear=.1)
    for k, r in enumerate((32, 23, 14)): s.strip(ring((2 * k, -1 + k, 0), r, (.1 * k, 1, .08), 36), 3, n=(0, 1, 0), c="yellow", closed=True)
    [s.strip([(-2 + a, 2, 6), (32 + a, 46, -14)], 3.4, c="spruce") for a in (0, 9)]; s.slab(ov(-16, 6, 9, 11, n=20), 5, "red", z=2, w=1.8, spars=[0, 10])


def glider(s):
    """A wing with ribs and thickness, a hull of four long strips, bare toward the tail."""
    X = [0, 7, 21, 35, 49, 62]; ch = lambda x: 30 - 3 * abs(x) / 62 - 13 * max(0, (abs(x) - 45) / 17) ** 2; lead = lambda x: 14 - 5 * max(0, (abs(x) - 45) / 17) ** 2; hi_ = lambda x: 7 + .06 * abs(x) + .17 * max(0, abs(x) - 35); U = np.linspace(0, 1, 9)
    top = lambda x, u: (x, hi_(x) + 5.4 * math.sin(math.pi * u ** .62) * ch(x) / 30, lead(x) - ch(x) * u); low = lambda x, u: (x, hi_(x) - .4, lead(x) - ch(x) * u)
    Z = [36, 24, 6, -14, -32, -50]; hw = [2.4, 4.4, 5, 4, 2.6, 1.4]; hi = [3, 5.4, 6, 5.4, 4.2, 3.4]; lo = [-3, -6.5, -7.5, -5.4, -2.4, 0]; q = lambda i, a, b: (a * hw[i], hi[i] if b > 0 else lo[i], Z[i])
    for a in (-1, 1): [s.strip([q(i, a, b) for i in range(6)], 1.9, n=(1, 0, 0)) for b in (-1, 1)]; [s.strip([q(i, a, -1), q(i, a, 1)], 1.6) for i in range(6)]
    for i in range(6): s.strip([q(i, 1, 1), q(i, -1, 1)], 1.6)
    for i in range(2): s.tissue([q(i, -1, 1), q(i, 1, 1), q(i + 1, 1, 1), q(i + 1, -1, 1)], "red"); [s.tissue([q(i, a, -1), q(i, a, 1), q(i + 1, a, 1), q(i + 1, a, -1)], "red") for a in (-1, 1)]
    T = [(0, 4, -40), (17, 4, -43), (20, 4, -47), (18, 4, -53), (0, 4, -54), (-18, 4, -53), (-20, 4, -47), (-17, 4, -43)]; s.tissue(T, "red"); s.strip(T, 2.1, n=(0, 1, 0), closed=True); F = [(0, 4, -40), (0, 19, -50), (0, 20, -55), (0, 4, -55)]; s.tissue(F, "red"); s.strip(F, 2.1, n=(1, 0, 0), closed=True)
    for z in (-1, 1):
        for x0, x1 in zip(X[1:], X[2:]): s.tissue([top(z * x0, u) for u in U] + [top(z * x1, u) for u in U[::-1]], "red" if x0 >= 49 else "cream", [[top(z * x0, .33), top(z * x1, .33)]], clear=.3)
    for x in sorted({z * x for z in (-1, 1) for x in X}): s.strip([top(x, u) for u in U], 1.9, 2.2, n=(1, 0, 0))
    full = [-x for x in X[:0:-1]] + X; s.strip([low(x, 0) for x in full], 2.8, n=(0, 1, 0)); s.strip([low(x, 1) for x in full], 2.4, n=(0, 1, 0)); s.ball((0, 0, 38), 4.4, "red")
def flights(s): s.at(VIEW.T @ rot(z=6) @ rot(x=52) @ rot(y=38)); glider(s)


def travel(s):                                               # a suitcase with two straps
    s.box((-45, -32, -13), (45, 27, 13), "blue", "FLT"); [(s.tissue([(x, -32, 14.4), (x + 11, -32, 14.4), (x + 11, 27, 14.4), (x, 27, 14.4)], "orange", clear=.05), [s.strip([(x + d, -32, 14.4), (x + d, 27, 14.4)], 2) for d in (0, 11)], s.tissue([(x, 28, -13), (x + 11, 28, -13), (x + 11, 28, 14), (x, 28, 14)], "orange", clear=.05), s.ball((x + 5.5, 4, 17), 4, "cream")) for x in (-33, 22)]; s.strip(up(crv([(-13, 28), (-12, 40), (0, 43), (12, 40), (13, 28)]), 0), 4.4, n=(0, 0, 1)); [s.ball((x, -36, 8), 3.6, "spruce") for x in (-34, 34)]


def car(s):                                                  # a small car from its side
    P = [(-47, -20), (47, -20), (47, -2), (42, 5), (25, 8), (14, 29), (-19, 29), (-31, 8), (-45, 5), (-47, 0)]; win = [[(-22, 9), (-4, 9), (-4, 24), (-15, 24)], [(1, 9), (18, 9), (11, 24), (1, 24)]]; s.slab(P, 34, "lime", holes=win, w=2.8, side="lime"); [s.tissue(up(w_, 16.5), "sky", clear=.1) for w_ in win]; [wheel(s, x, -22, z, 13, "navy", hub="cream") for x in (-26, 26) for z in (-14, 18)]


def train(s):                                                # a steam engine
    s.box((-48, -26, -13), (44, -19, 13), "red", "FL", w=2.6); s.drum((-42, -4, 0), (1, 0, 0), [(0, 14), (24, 14), (50, 14)], "green", n=9, caps=("green", None), rw=2.8); s.box((10, -19, -15), (42, 26, 15), "red", "LK", w=2.8); s.tissue([(10, -19, 15), (42, -19, 15), (42, 26, 15), (10, 26, 15)], "red", holes=[[(17, 5, 15), (35, 5, 15), (35, 19, 15), (17, 19, 15)]]); s.strip([(17, 5, 15), (35, 5, 15), (35, 19, 15), (17, 19, 15)], 2, n=(0, 0, 1), closed=True); s.box((6, 26, -19), (46, 32, 19), "green", "FLT", w=2.4); s.drum((-30, 10, 0), (0, 1, 0), [(0, 5), (12, 5), (22, 10)], "red", n=7, w=1.6, rw=2.4); s.ball((-10, 13, 0), 5.4, "yellow")
    [wheel(s, x, -30, z, r, "green", 5) for x, r in ((-35, 10), (-12, 10), (24, 14)) for z in (16,)]


def fitness(s):                                              # a dumbbell
    s.at(rot(z=14)); s.strip([(-46, 0, 0), (46, 0, 0)], 6)
    for z in (-1, 1): s.drum((z * 17, 0, 0), (z, 0, 0), [(0, 29), (11, 29)], "pink", n=10, caps=("pink", "pink"), rw=3.2); s.drum((z * 31, 0, 0), (z, 0, 0), [(0, 19), (9, 19)], "blue", n=8, caps=(None, "blue"), rw=3)


def news(s):                                                 # a front page, a second sheet behind it
    s.at(rot(z=-7), (8, 3, -9)); s.box((-38, -40, -3), (38, 42, 3), "cream", "FLT", w=2.4); s.at(); s.box((-42, -44, 0), (34, 38, 8), "cream", "FL", w=2.8); z = 10; bar = lambda x0, x1, y, w=3: s.strip([(x0, y, z), (x1, y, z)], w, 2, n=(0, 0, 1), c="navy"); bar(-35, 27, 28, 9); bar(-35, 10, 16, 4); s.slab(rr(-35, -20, -5, 7), 2, "sky", z=z, w=2, clear=.05); [bar(2, 27, y) for y in (4, -6, -16)]; [bar(-35, 27, y) for y in (-28, -37)]


def books(s):                                                # three books on a board
    s.box((-46, -44, -15), (46, -39, 15), None, w=3); [(s.box((x, -38, -13), (x + d, h, 13), c, "FLT", w=2.6), [s.strip([(x, y, 14.4), (x + d, y, 14.4)], 3, 1.6, n=(0, 0, 1), c="cream") for y in (h - 13, -26)]) for x, d, h, c in ((-42, 19, 28, "blue"), (-20, 16, 38, "red"))]; s.at(rot(z=17), (33, -38, 0)); s.box((-14, 0, -13), (4, 66, 13), "blue", "FLT", w=2.6); [s.strip([(-14, y, 14.4), (4, y, 14.4)], 3, 1.6, n=(0, 0, 1), c="cream") for y in (12, 53)]


def recorder(s):                                             # a microphone
    s.at(rot(z=-34) @ rot(x=14), (0, 0, 0)); s.drum((0, -50, 0), (0, 1, 0), [(0, 11), (52, 13)], "violet", n=6, w=2.4, rw=3, caps=("violet", None)); globe(s, (0, 22, 0), 23, 8, (-30, 25), "cream", None, w=2.2); s.drum((0, 0, 0), (0, 1, 0), [(0, 17), (6, 17)], None, n=8, rw=3.4); s.box((-4, -26, 12), (4, -11, 16), "yellow", "FLT", w=2)


def podcasts(s):                                             # headphones
    for z in (-6, 6): s.strip(up(ov(0, 2, 36, 38, 0, 180, 26), z), 3, 3, n=(0, 0, 1))
    A = np.radians(np.linspace(0, 180, 7)); f = lambda t, z: np.c_[36 * np.cos(t), 2 + 38 * np.sin(t), np.full(len(t), float(z))]
    for a, b in zip(A, A[1:]): t = np.linspace(a, b, 5); s.tissue(np.vstack([f(t, -6), f(t[::-1], 6)]), "pink"); s.strip(np.vstack([f(np.array([a]), -6), f(np.array([a]), 6)]), 2.2)
    for z in (-1, 1): s.drum((z * 20, -17, 0), (z, 0, 0), [(0, 22), (8, 22), (20, 15)], (None, "navy"), n=9, caps=("cream", "navy"), rw=3)


def radio(s):                                                # a portable set
    s.box((-46, -34, -13), (46, 22, 13), "orange", "FLT"); s.drum((-19, -6, 13), (0, 0, 1), [(0, 21), (5, 19)], None, n=8, caps=(None, "teal"), rw=3.2, ribs=range(0, 360, 60)); s.slab(rr(9, 2, 39, 14), 2, "cream", z=14.5, w=2.2, clear=.05); s.strip([(29, 2, 17), (29, 14, 17)], 2, c="red"); [s.drum((x, -16, 13), (0, 0, 1), [(0, 6.4), (6, 6)], "teal", n=6, caps=(None, "teal"), w=1.4, rw=2.2) for x in (15, 33)]; s.strip([(34, 22, -8), (17, 48, -8)], 2.4); s.ball((17, 48, -8), 3.6, "teal"); s.strip(up(crv([(-38, 23), (-37, 32), (-24, 34), (-6, 34), (7, 32), (8, 23)], 4), 0), 3.2, n=(0, 0, 1))


def tv(s):                                                   # a set on splayed legs
    s.box((-44, -26, -15), (44, 30, 15), "sky", "LTK"); scr = rr(-37, -19, 21, 23, 7); s.tissue([(-44, -26, 15), (44, -26, 15), (44, 30, 15), (-44, 30, 15)], "sky", holes=[up(scr, 15)]); s.strip(up(scr, 15.5), 3, n=(0, 0, 1), closed=True); s.tissue(up(scr, 11), "violet", clear=.05); [s.ball((32, y, 18), 4.2, "violet") for y in (17, 4)]; [s.strip([(x, -27, z), (x * 1.18, -44, z * 1.2)], 3.4) for x in (-32, 32) for z in (-10, 11)]; [s.strip([(x * .1, 31, 0), (x, 49, 0)], 2.4) for x in (-20, 20)]; [s.ball((x, 49, 0), 3.2, "violet") for x in (-20, 20)]


def translate(s):                                            # two panels, A and wen
    k = lambda P, z, w=4.6: s.strip(up(P, z), w, 3, n=(0, 0, 1), c="cream"); s.box((-6, -44, -18), (46, 10, -4), "pink", "FLT"); s.box((-46, -8, 0), (6, 44, 14), "blue", "FLT"); k([(-34, 1), (-20, 35), (-6, 1)], 16.5); k([(-29, 12), (-11, 12)], 16.5, 4); k([(20, 5), (21, -3)], -1); k([(7, -8), (39, -8)], -1); k(crv([(31, -8), (25, -22), (9, -37)], 4), -1); k(crv([(13, -9), (22, -24), (38, -37)], 4), -1)


def school(s):                                               # a mortarboard
    s.drum((0, -34, 0), (0, 1, 0), [(0, 27), (26, 25)], "violet", n=9, rw=3); s.at(rot(y=45), (0, 0, 0)); s.box((-37, -6, -37), (37, -1, 37), "violet", "TFLR", w=3); s.at(); s.ball((0, 1, 0), 4.6, "yellow"); s.strip([(0, 1, 0), (-26, 1, 25), (-31, -3, 29), (-31, -26, 29)], 2.4, n=(0, 1, 0), c="yellow"); s.drum((-31, -25, 29), (0, -1, 0), [(0, 3), (17, 7)], "yellow", n=6, w=1.6, rw=2.2)


def drawing(s):                                              # a palette, a brush across it
    P = crv([(-38, 20), (-12, 38), (24, 34), (44, 10), (38, -20), (20, -26), (12, -14), (0, -14), (-4, -30), (-24, -34), (-42, -10)], 4, True); s.slab(P, 9, "cream", side="cream", w=2.8, spars=range(0, 44, 6)); [s.drum((x, y, 4.5), (0, 0, 1), [(0, 8.4), (4, 8.4)], None, n=6, caps=(None, c), w=1.6, rw=2.4) for x, y, c in ((-24, 13, "red"), (-3, 24, "yellow"), (20, 20, "green"), (-25, -12, "blue"))]
    s.at(rot(z=43), (17, -12, 13)); s.drum((0, -40, 0), (0, 1, 0), [(0, 2.6), (44, 4.6)], "violet", n=5, w=1.8, rw=2); s.drum((0, 4, 0), (0, 1, 0), [(0, 5), (8, 5), (24, 1.2)], (None, "red"), n=5, w=1.8, rw=2.2)


def recipes(s):                                              # a pot with a lid and a spoon
    s.strip([(20, -4, -6), (36, 44, -14)], 3.6, c="spruce"); s.drum((0, -40, 0), (0, 1, 0), [(0, 32), (36, 34)], "green", n=10, rw=3.4); s.drum((0, -2, 0), (0, 1, 0), [(0, 36), (11, 24), (17, 7)], "yellow", n=9, rw=3); s.drum((0, 15, 0), (0, 1, 0), [(0, 4), (7, 6.5)], "yellow", n=6, w=1.6, rw=2.2, caps=(None, "yellow")); [s.strip([(z * 33, -10, 6), (z * 46, -10, 6), (z * 46, -10, -8), (z * 33, -10, -8)], 3.4, n=(0, 1, 0)) for z in (-1, 1)]


def coffee(s):                                               # a cup of staves
    s.drum((-4, -44, 0), (0, 1, 0), [(0, 24), (4, 41)], None, n=9, rw=2.8, caps=(None, "cream")); s.drum((-4, -38, 0), (0, 1, 0), [(0, 20), (22, 28), (46, 30)], ("green", "green"), n=10, rw=3.2); s.tissue(ring((-4, 3, 0), 28, (0, 1, 0)), "#8A4B22", clear=.1); s.strip(up(crv([(24, 1), (42, 3), (46, -12), (38, -24), (22, -23)]), 0), 4.4, 5, n=(0, 0, 1)); [steam(s, x, 12, 0, 30) for x in (-14, 4)]


def tickets(s):                                              # two tickets
    P = lambda: np.vstack([ov(46, 0, 7, 7, 260, 100, 8), [(46, 24), (-46, 24)], ov(-46, 0, 7, 7, 80, -80, 8), [(-46, -24), (46, -24)]]); s.at(rot(z=-14), (5, 8, -9)); s.slab(P(), 5, "yellow", w=2.4, spars=[8, 9, 18, 19]); s.at(rot(z=12), (-3, -8, 6)); s.slab(P(), 7, "pink", w=2.8, spars=[8, 9, 18, 19], side="pink", clear=.25); s.at(rot(z=12), (-3, -8, 10.5)); [s.strip([(22, y, 0), (22, y + 6, 0)], 2.4, c="cream") for y in (-18, -8, 2, 12)]; a = lambda i: math.radians(90 + 36 * i); s.slab([((13 if i % 2 == 0 else 6) * math.cos(a(i)) - 12, (13 if i % 2 == 0 else 6) * math.sin(a(i))) for i in range(10)], 2, "yellow", z=1, w=2, spars=[0, 2], clear=.05)


def flashlight(s):                                           # a torch, its light three strips
    s.at(rot(z=-52), (-6, -6, 0)); s.drum((0, -46, 0), (0, 1, 0), [(0, 12), (46, 12)], "blue", n=8, rw=3, caps=("blue", None)); s.drum((0, 0, 0), (0, 1, 0), [(0, 13), (17, 23), (24, 23)], ("blue", "yellow"), n=9, rw=3, caps=(None, "cream")); s.ball((0, -18, 13), 4.4, "yellow"); [s.strip([(x, 32, 0), (x * 1.55, 52, 0)], 4.4, c="yellow") for x in (-17, 0, 17)]


def compass(s):                                              # a compass with an open needle
    s.drum((0, -4, -9), (0, 0, 1), [(0, 39), (18, 39)], "green", n=12, caps=(None, "cream"), rw=3.8); s.strip(ring((0, 44, 0), 7, (0, 0, 1), 24), 3, n=(0, 0, 1), closed=True); s.at(rot(z=-38), (0, -4, 12)); [(s.tissue([(-8, 0, 0), (0, 29 * z, 0), (8, 0, 0)], c, clear=0, wrinkle=.3), s.strip([(-8, 0, 0), (0, 29 * z, 0)], 1.8), s.strip([(8, 0, 0), (0, 29 * z, 0)], 1.8)) for z, c in ((1, "red"), (-1, "green"))]; s.ball((0, 0, 2), 4.2, "cream"); s.at(); [s.strip([(35 * x, -4 + 35 * y, 10), (30 * x, -4 + 30 * y, 10)], 3, c="spruce") for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]


def scanner(s):                                              # a code of boxes, one thread of light across it
    for x in (-1, 1):
        for y in (-1, 1): s.strip([(x * 46, y * 24, 0), (x * 46, y * 42, 0), (x * 28, y * 42, 0)], 4.6, n=(0, 0, 1))
    [s.box((x, -28, -7), (x + w_, 28, 7), "navy", "FLT", w=2) for x, w_ in ((-34, 12), (-17, 6), (-6, 14), (13, 6), (24, 11))]; s.strip([(-47, 0, 12), (47, 0, 12)], 4, c="red")


def passwords(s):                                            # a key
    s.at(rot(z=-45), (0, 0, 0)); s.slab(ov(0, 28, 24, n=36), 13, "yellow", holes=[ov(0, 30, 10, n=20)], w=3, side="yellow"); s.box((-5.5, -54, -6), (5.5, 5, 6), "yellow", "FL", w=2.6); [s.box((5.5, y, -6), (21, y + 9, 6), "teal", "FLTR", w=2.4) for y in (-53, -34)]


def security(s):                                             # a padlock
    for z in (-5, 5): s.strip(up(np.vstack([[(24, 2)], ov(0, 18, 24, 24, 0, 180, 20), [(-24, 2)]]), z), 4, 4, n=(0, 0, 1))
    [s.strip([(x, y, -5), (x, y, 5)], 2.4) for x, y in ((24, 18), (17, 35), (0, 42), (-17, 35), (-24, 18))]; s.box((-37, -44, -15), (37, 6, 15), "blue", "FLT", w=3.2); s.drum((0, -16, 15), (0, 0, 1), [(0, 11), (4, 11)], None, n=6, caps=(None, "yellow"), rw=2.6); s.strip([(0, -13, 20.5), (0, -29, 20.5)], 5, 2, n=(0, 0, 1), c="spruce"); s.ball((0, -13, 20.5), 4.4, "spruce")


def assistant(s):                                            # a bell
    s.ball((0, -38, 0), 7, "violet"); s.drum((0, -32, 0), (0, 1, 0), [(0, 38), (13, 28), (42, 22), (60, 9)], ("violet", "yellow", "yellow"), n=10, rw=3.2); s.strip(ring((0, 36, 0), 8, (0, 0, 1), 24), 3.4, n=(0, 0, 1), closed=True)


def search(s):                                               # a magnifier, clear paper for its lens
    s.drum((-9, 11, -5), (0, 0, 1), [(0, 30), (10, 30)], None, n=10, w=2.4, rw=4.2); s.tissue(up(ov(-9, 11, 29), 0), "sky", clear=.5); s.strip(up(ov(-9, 11, 20, 20, 105, 165, 8), 5), 3, c="cream", n=(0, 0, 1)); s.at(rot(z=45), (13, -11, 0)); s.drum((0, -2, 0), (0, -1, 0), [(0, 5), (8, 8), (42, 8)], (None, "violet"), n=6, rw=2.8, caps=(None, "violet"))


def downloads(s):                                            # an arrow into an open tray
    s.box((-43, -44, -20), (43, -18, 20), "orange", "FLKR"); s.slab([(-9, 46), (9, 46), (9, 12), (25, 12), (0, -16), (-25, 12), (-9, 12)], 14, "sky", side="sky", w=2.8)


def cloud(s):                                                # a cloud that takes something up
    s.slab(cloud_(0, 0, 1.14), 24, "cream", side="sky", w=3, clear=.12); s.slab([(-6, -13), (6, -13), (6, 4), (16, 4), (0, 20), (-16, 4), (-6, 4)], 4, "blue", z=15, w=2.4, clear=.05)


def home(s):                                                 # a house; the gable and the door are open
    x, z, f, e, r = 29, 25, -40, -3, 33; W = lambda a, y, c: (a * x, y, c * z); slope = lambda a, u, c: (a * 37 * u, r + 1 - (r + 9) * u, c)
    for a in (-1, 1): [s.strip([W(a, f, c), W(a, e, c)], 2.8) for c in (-1, 1)]; [s.strip([W(a, y, -1), W(a, y, 1)], 2.6) for y in (f, e)]
    for c in (-1, 1): [s.strip([W(-1, y, c), W(1, y, c)], 2.6) for y in (f, e)]; s.strip([W(0, e, c), (0, r, c * z)], 2)
    door = [(-9, f, z), (9, f, z), (9, -10, z), (-9, -10, z)]; s.tissue([W(1, f, -1), W(1, f, 1), W(1, e, 1), W(1, e, -1)], "sky"); s.tissue([W(-1, f, 1), W(1, f, 1), W(1, e, 1), W(-1, e, 1)], "sky", (), [door]); [s.strip([(q, f, z), (q, -10, z)], 2.2) for q in (-9, 9)]; s.strip([(-10, -10, z), (10, -10, z)], 2.2)
    win = [(-x, -26, -9), (-x, -26, 9), (-x, -10, 9), (-x, -10, -9)]; s.tissue([W(-1, f, -1), W(-1, f, 1), W(-1, e, 1), W(-1, e, -1)], "sky", (), [win]); s.strip(win, 2.2, n=(1, 0, 0), closed=True)
    for a in (-1, 1): s.tissue([slope(a, 0, -31), slope(a, 0, 31), slope(a, 1, 31), slope(a, 1, -31)], "red", [[slope(a, 0, c), slope(a, 1, c)] for c in (-10, 10)], clear=.3); [s.strip([slope(a, 0, c), slope(a, 1, c)], 2.8) for c in (-31, 31)]; s.strip([slope(a, 1, -32), slope(a, 1, 32)], 2.8)
    s.strip([(0, r + 1, -32), (0, r + 1, 32)], 3.2)


def people(s):                                               # two figures side by side
    for x, z, k, c in ((15, -10, .94, "orange"), (-15, 8, 1., "teal")): s.drum((x, -44, z), (0, 1, 0), [(0, 23 * k), (32 * k, 17 * k), (50 * k, 6)], c, n=6, rw=3); s.ball((x, -44 + 64 * k, z), 14 * k, c)


def pets(s):                                                 # a long dog
    for x in (-25, 24):
        for z in (-8, 8): s.strip([(x, -12, z), (x, -42, z)], 6)
    s.drum((-32, -3, 0), (1, 0, 0), [(0, 12), (12, 16), (34, 14), (52, 17), (62, 11)], ("orange", "orange", "cream", "orange"), n=8, caps=("orange", "orange"), rw=2.6); s.strip(up(crv([(31, 2), (42, 10), (43, 24)], 5), 0), 3.4)
    P = [(-52, 14), (-50, 24), (-36, 29), (-28, 37), (-14, 35), (-9, 22), (-14, 4), (-28, 4), (-36, 13)]; s.slab(P, 17, "orange", side="orange", w=2.6); s.ball((-52, 21, 5), 5, "dark"); s.ball((-31, 27, 10), 2.8, "dark"); s.slab(crv([(-20, 34), (-9, 27), (-6, 8), (-14, 2), (-20, 12)], 4, True), 4, "red", z=12, w=2.2, spars=[0, 10], clear=.1)


def plants(s):                                               # a tulip in a pot
    s.drum((0, -45, 0), (0, 1, 0), [(0, 16), (20, 22), (27, 25)], ("cream", "cream"), n=8, rw=3); s.strip([(0, -20, 0), (0, 14, 0)], 3.4, c="green")
    for z in (-1, 1): s.slab(crv([(0, -20), (z * 12, -8), (z * 30, 12), (z * 31, -4), (z * 18, -18)], 4, True), 4, "green", z=2 * z, w=2.2, spars=[0, 10])
    s.drum((0, 10, 0), (0, 1, 0), [(0, 5), (10, 17), (25, 17)], "pink", n=6, w=2, rw=2.4); B_ = np.arange(6) * 60 + 30
    for b in B_: a, c = np.radians(b - 28), np.radians(b + 28); t = np.radians(b); P = [(17 * math.cos(a), 35, 17 * math.sin(a)), (15 * math.cos(t), 47, 15 * math.sin(t)), (17 * math.cos(c), 35, 17 * math.sin(c))]; s.tissue(P, "pink", wrinkle=.3); s.strip(P[:2], 1.9); s.strip(P[1:], 1.9)


def sleep(s):                                                # a moon, a star on a thread
    a, b = ov(-4, 0, 43, 43, 55, 305, 30), ov(12, 0, 32, 34, 292, 68, 22); s.slab(np.vstack([a, b]), 17, "violet", side="violet", w=2.8, spars=[0, 5, 10, 15, 20, 25, 29, 36, 41, 46]); s.strip([(17, 36, 0), (17, 17, 0)], 1.4, c="spruce"); q = lambda i: math.radians(90 + 36 * i); s.slab([((17 if i % 2 == 0 else 8) * math.cos(q(i)) + 17, (17 if i % 2 == 0 else 8) * math.sin(q(i))) for i in range(10)], 8, "yellow", w=2.2, side="yellow")


def calm(s):                                                 # a water lily on its leaf
    s.drum((0, -34, 0), (0, 1, 0), [(0, 44), (4, 44)], None, n=9, caps=(None, "green"), rw=3)
    for n, r, l, tip, o in ((8, 13, 36, 24, 0), (6, 7, 38, 60, 30)):
        for i in range(n):
            t = math.radians(i * 360 / n + o); e = A3((math.cos(t), 0, math.sin(t))); f = A3((-math.sin(t), 0, math.cos(t))); g_ = e * math.cos(math.radians(tip)) + A3((0, math.sin(math.radians(tip)), 0)); u = np.linspace(0, 1, 9); w_ = 11 * np.sin(np.pi * u ** .8) ** .8; mid = A3((0, -28, 0)) + e * r * .5 + u[:, None] * g_ * l + (u ** 2)[:, None] * A3((0, 7, 0)); s.tissue(np.vstack([mid + f * w_[:, None], (mid - f * w_[:, None])[::-1]]), "pink", clear=.3); [s.strip(mid + z * f * w_[:, None], 1.9, n=np.cross(g_, f)) for z in (-1, 1)]
    s.ball((0, -12, 0), 6, "yellow")


def sports(s):                                               # a basketball
    s.at(rot(z=-24)); globe(s, (0, 0, 0), 40, 8, (-30, 30), "orange", None, c="#DE8A34", w=1.2); R = 40.9; a = np.linspace(0, 2 * math.pi, 48, endpoint=False); o = a * 0; k = dict(c="spruce", closed=True, h=1.4); s.strip(np.c_[o, R * np.sin(a), R * np.cos(a)], 1.6, n=(1, 0, 0), **k); s.strip(np.c_[R * np.sin(a), o, R * np.cos(a)], 1.6, n=(0, 1, 0), **k)
    for z in (-1, 1): P = np.c_[z * (.64 + .28 * np.cos(2 * a)), .74 * np.sin(a), .74 * np.cos(a)]; s.strip(P / np.linalg.norm(P, axis=1)[:, None] * R, 1.6, n=(1, 0, 0), **k)


def work(s):                                                 # a briefcase
    s.box((-46, -36, -12), (46, 24, 12), "teal", "LTK"); s.tissue([(-46, -36, 12), (46, -36, 12), (46, 24, 12), (-46, 24, 12)], "teal"); s.tissue([(-46, 24, 13.6), (46, 24, 13.6), (46, 0, 13.6), (0, -11, 13.6), (-46, 0, 13.6)], "yellow", clear=.03); s.strip([(-46, 0, 14), (0, -11, 14), (46, 0, 14)], 2.8, n=(0, 0, 1)); s.box((-7, -17, 13), (7, -4, 18), "teal", "FLT", w=2); s.strip([(-15, 25, 0), (-15, 38, 0), (15, 38, 0), (15, 25, 0)], 4.2, n=(0, 0, 1))


def gifts(s):                                                # a present with a ribbon and a bow
    s.box((-32, -44, -27), (32, 6, 27), "pink", "FLT"); s.box((-36, 6, -31), (36, 17, 31), "pink", "FLT", w=2.6)
    for q in ([(-6, -44, 28.4), (6, -44, 28.4), (6, 6, 28.4), (-6, 6, 28.4)], [(-33.4, -44, -6), (-33.4, -44, 6), (-33.4, 6, 6), (-33.4, 6, -6)], [(-6, 6, 32.4), (6, 6, 32.4), (6, 17, 32.4), (-6, 17, 32.4)], [(-37.4, 6, -6), (-37.4, 6, 6), (-37.4, 17, 6), (-37.4, 17, -6)], [(-6, 18.4, -31), (6, 18.4, -31), (6, 18.4, 31), (-6, 18.4, 31)], [(-36, 18.6, -6), (-36, 18.6, 6), (36, 18.6, 6), (36, 18.6, -6)]): s.tissue(q, "lime", clear=.03, wrinkle=.3)
    for z in (-1, 1): s.slab(crv([(0, 20), (z * 14, 40), (z * 31, 43), (z * 33, 27), (z * 16, 20)], 4, True), 9, "lime", side="lime", w=2.2, spars=[0, 5, 10, 15], clear=.2)
    s.ball((0, 22, 6), 5.4, "pink")


def tasks(s):                                                # a clipboard with three ticks
    s.box((-35, -45, -5), (35, 37, 5), "cream", "FLT", w=3.2); s.box((-15, 31, 4), (15, 43, 11), "green", "FLT", w=2.4)
    for y in (17, -6, -29): s.strip([(-26, y, 8), (-20, y - 7, 8), (-8, y + 9, 8)], 4.6, 3, n=(0, 0, 1), c="green"); s.strip([(0, y, 7), (27, y, 7)], 5, 2, n=(0, 0, 1), c="spruce")


def meetings(s):                                             # a round table and four chairs
    s.drum((0, -40, 0), (0, 1, 0), [(0, 13), (4, 4), (28, 4)], None, n=6, w=2, rw=2.8); s.drum((0, -12, 0), (0, 1, 0), [(0, 34), (5, 34)], "sky", n=10, caps=(None, "sky"), rw=3)
    for i in range(4): s.at(rot(y=45 + 90 * i + 8)); s.box((-13, -27, 26), (13, -23, 47), "orange", "TFL", w=2.8); s.box((-13, -23, 44), (13, 12, 47), "orange", "FK", w=2.8); [s.strip([(x, -27, z), (x, -44, z)], 3.4) for x in (-12, 12) for z in (28, 46)]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job):
    """Built with room around it, then moved into the middle of its picture."""
    s = Kit(seed=1 + sum(map(ord, job)) % 9, pad=24); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.a > .04); a, b, c, d = x.min(), y.min(), x.max(), y.max(); assert min(a, b) > 0 and c < s.W - 1 and d < s.H - 1, f"{job}: runs off the bench"
    r = max(c - a, d - b) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Balsa Glider", halo=dict(width=1., solid=.75), has=tuple(THINGS), draw=draw)

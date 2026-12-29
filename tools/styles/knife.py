"""Whittled Wood: every app is a thing carved from soft pale wood with a pocket knife and painted by hand. Few, large, flat cuts follow the form, and each one catches the light in its own way; the paint is matte, two colors for each thing, and worn off along the edges, so that the wood shows there with its grain.
A body is a block that planes were cut from: what is left is what lies behind all of them. Bodies stand in space (x right, y up, z toward us) and are seen from one place: from the front, a little from above and from the left."""
import math, zlib
from functools import lru_cache
import numpy as np
from PIL import Image, ImageFilter
import icons

C_ = dict(red="#C93A2B", brick="#A32A20", rust="#C2602A", orange="#E58A2B", yellow="#EDB72F", lime="#8FA83A", green="#3E7F4C", teal="#1F8583", sky="#6FAFCF", blue="#2F68A8", navy="#2A3F6B", violet="#74529B", pink="#DD7F8E", white="#FBF4E6", cream="#FFE9B8", black="#2E2A2B", wood="#E8C48C", dark="#8A5A33")
GAIN = dict(cream=1.17, white=1.06)                         # pale paint keeps its light in the shade
rgb = lambda c: np.array([int(C_.get(c, c)[i:i + 2], 16) for i in (1, 3, 5)], np.float32) * GAIN.get(c, 1)
A3 = lambda P: np.asarray(P, float)
unit = lambda v: A3(v) / np.linalg.norm(v)
LIGHT = unit((-.34, .62, .71))
def rot(x=0, y=0, z=0):
    a, b, c = map(math.radians, (x, y, z)); return np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]) @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
VIEW = rot(x=18) @ rot(y=30)
def blurred(m, r):
    """Three running means one after the other, close to a bell curve of width r."""
    n = max(1, round((math.sqrt(4 * r * r + 1) - 1) / 2)); m = m.astype(np.float32)
    for ax in (0, 1):
        m = np.moveaxis(m, ax, 0)
        for _ in range(3): c = np.cumsum(np.pad(m, ((n + 1, n), (0, 0)), mode="edge"), 0, dtype=np.float64); m = ((c[2 * n + 1:] - c[:-2 * n - 1]) / (2 * n + 1)).astype(np.float32)
        m = np.moveaxis(m, 0, ax)
    return m
ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
@lru_cache(4)
def table(seed, n=4096): g = np.random.default_rng(seed); return np.asarray(Image.fromarray(g.normal(0, 1, (1, n // 6)).astype(np.float32)).resize((n, 1), 3))[0] * .8 + g.normal(0, .35, n)
@lru_cache(8)
def cloudy(h, w, size, seed, o=3):
    g = np.random.default_rng(seed); a = 0
    for i in range(o): n = max(2., size / 2 ** i); a = a + np.asarray(Image.fromarray(g.normal(0, 1, (int(h / n) + 3, int(w / n) + 3)).astype(np.float32)).resize((w, h), 3)) * .55 ** i
    return a


class Bench:
    def __init__(s, name="", k=8, w=108, h=108, pad=26, view=None, scale=.9):
        s.k, s.pad, s.scale, s.R = k, pad, scale, VIEW if view is None else view; s.W, s.H = round((w + 2 * pad) * k), round((h + 2 * pad) * k); s.mid = (w / 2 + pad, h / 2 + pad); z = (s.H, s.W); s.Z = np.full(z, -1e6, np.float32); s.N = np.zeros(z + (3,), np.float32); s.C = np.zeros(z + (3,), np.float32); s.ID = np.zeros(z, np.int32); s.BODY = np.zeros(z, np.int32); s.G = np.zeros(z, np.float32); s.T = np.zeros(z, np.float32); s.S = np.zeros(z, np.float32); s.Q = np.ones(z, np.float32); s.n = s.body = 0; s.worn = 1.; s.g = np.random.default_rng(zlib.crc32(name.encode())); s.at()
    def at(s, M=None, o=(0, 0, 0)): s.M, s.o = np.eye(3) if M is None else M, A3(o); return s

    # ---- one body: what lies behind all its planes
    def body_(s, N, d, c, minus=(), grain=(0, 1, 0), paint=None, bare=0., box=None, stain=0., knot=None, hollow=.3, rubs=1., fine=1.):
        """N, d: planes n·p <= d in the place where the hand is. minus: bodies taken out of it, each a pair of N and d. paint(P): another color, by place; wear and grain come by themselves."""
        def seen(N, d): N = A3(N); q = N @ s.M.T; d = A3(d) + q @ s.o; return q @ s.R.T, d
        V, d = seen(N, d); lo, hi = box or extent(V, d); k = s.k * s.scale; x0, x1 = (int(np.clip(v, 0, s.W)) for v in (lo[0] * k + s.mid[0] * s.k - 3, hi[0] * k + s.mid[0] * s.k + 4)); y0, y1 = (int(np.clip(v, 0, s.H)) for v in (-hi[1] * k + s.mid[1] * s.k - 3, -lo[1] * k + s.mid[1] * s.k + 4))
        if x0 >= x1 or y0 >= y1: return
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); X = (X + .5 - s.mid[0] * s.k) / k; Y = -(Y + .5 - s.mid[1] * s.k) / k; s.body += 1
        def span(V, d):
            f, b, F, B, ok = np.full(X.shape, 1e5, np.float32), np.full(X.shape, -1e5, np.float32), np.zeros(X.shape, np.int32), np.zeros(X.shape, np.int32), np.ones(X.shape, bool)
            for i, (n, e) in enumerate(zip(V, d)):
                r = e - n[0] * X - n[1] * Y
                if n[2] > 1e-4: z = r / n[2]; m = z < f; f[m] = z[m]; F[m] = i
                elif n[2] < -1e-4: z = r / n[2]; m = z > b; b[m] = z[m]; B[m] = i
                else: ok &= r >= 0
            return f, b, F, B, ok & (f > b)
        f, b, F, _, ok = span(V, d); nor = V[F].astype(np.float32); no = F + 1
        for j, (N2, d2) in enumerate(minus):
            V2, d2 = seen(N2, d2); f2, b2, _, B2, k2 = span(V2, d2); hit = ok & k2 & (f2 >= f) & (b2 < f); gone = hit & (b2 <= b); f = np.where(hit, b2, f); nor = np.where(hit[..., None], -V2[B2].astype(np.float32), nor); no = np.where(hit, 200 + 40 * j + B2, no); ok &= ~gone
        sl = (slice(y0, y1), slice(x0, x1)); m = ok & (f > s.Z[sl]); p = np.stack([X, Y, f], -1)[m] @ s.R - s.o; p = (p @ s.M).astype(np.float32); s.Z[sl][m] = f[m]; s.N[sl][m] = nor[m]; s.ID[sl][m] = no[m] + 1000 * s.body; s.BODY[sl][m] = s.body
        col = np.broadcast_to(rgb(c), p.shape).copy()
        if paint is not None: paint(p, col)
        s.C[sl][m] = col; s.T[sl][m] = bare; s.S[sl][m] = stain; s.Q[sl][m] = rubs
        faces = no[m]; nn = nor[m].copy(); px = np.stack([X, Y, f], -1)[m]
        for i in np.unique(faces):                            # a few cuts are hollow, as a turned blade leaves them
            w = faces == i
            if w.sum() < (5 * s.k) ** 2 or s.g.random() > hollow: continue
            q = px[w][::max(1, w.sum() // 800)]; e, U = np.linalg.eigh(np.cov(q.T)); t = U[:, 1].astype(np.float32); c0 = q.mean(0); half = max(1., 2 * math.sqrt(max(e[1], 0))); nn[w] -= t * (np.clip((px[w] - c0) @ t / half, -1.2, 1.2) * .20)[:, None]
        s.N[sl][m] = nn / np.linalg.norm(nn, axis=1)[:, None]
        # ---- grain: years round a heart that lies beside the body, drawn out along it
        g = unit(grain); u = unit(np.cross(g, (0, 0, 1) if abs(g[2]) < .9 else (1, 0, 0))); v = np.cross(g, u); l = p @ g; a, q = p @ u + 9 + 1.6 * np.sin(l / 17 + s.body), p @ v - 13 + 1.2 * np.sin(l / 11); r = np.hypot(a, q); t = table(s.body % 7)
        if knot is not None: dk = np.linalg.norm((p - A3(knot).astype(np.float32)) * np.where(np.abs(g) > .7, .62, 1.).astype(np.float32), axis=1); r = r + 5.5 * np.exp(-(dk / 3.4) ** 2); s.T[sl][m] = np.where(dk < 1.5, -1, s.T[sl][m]) if bare else s.T[sl][m]; col = np.where((dk < 1.5)[:, None], rgb('#8E5A30'), col); s.C[sl][m] = col
        s.G[sl][m] = t[(r * 34 * fine + 3 * np.sin(l / 23)).astype(int) % 4096] * .65 + t[(r * 9 * fine + 500).astype(int) % 4096] * .6
        s.n += 1

    # ---- shapes: each gives its planes, not quite even, as a hand cuts them
    def jit(s, a): return s.g.uniform(-a, a)
    def block(s, P, z0, z1, c, bevel=5., front=2, minus=(), back=True, round_=False, **k):
        """A board of any outline that bulges outward; its rim is cut slantwise and its face is two or three broad cuts."""
        P = A3(P); n = len(P); e = np.roll(P, -1, 0) - P; turn = np.sign((e[:, 0] * np.roll(e[:, 1], -1) - e[:, 1] * np.roll(e[:, 0], -1)).sum()); N, D = [(0, 0, 1), (0, 0, -1)], [z1, -z0]; size = np.ptp(P, 0).min(); bevel = min(bevel, size * .3, (z1 - z0) * .8)
        for i in range(n):
            o = unit((e[i][1] * turn, -e[i][0] * turn)); q = P[i]; N.append((*o, 0)); D.append(o @ q)
            if bevel:
                for z, sg in ((z1, 1), (z0, -1)) if back else ((z1, 1),): b = bevel * (1 + s.jit(.38)); T = ((24, 1.5), (62, .62)) if round_ else ((42, 1),); [(N.append(v), D.append(v @ A3((*(q - o * b * f), z)))) for t, f in T for v in [A3((*o * math.sin(math.radians(t + s.jit(6))), 0)) + A3((0, 0, math.cos(math.radians(t)) * sg))]]
        c0 = P.mean(0); a = s.g.uniform(0, 2 * math.pi)
        for i in range(front): b = a + i * 2 * math.pi / front + s.jit(.35); t = math.radians(8 + s.jit(3)); w = A3((math.cos(b), math.sin(b))); v = A3((*w * math.sin(t), math.cos(t))); N.append(v); D.append(v @ A3((*(c0 + w * size * (.10 + s.jit(.05))), z1)))
        s.body_(N, D, c, minus, **k)
    def turned(s, o, axis, prof, c, n=7, uneven=1., phase=None, flat=1., **k):
        """A round body, cut lengthwise with n strokes; prof: how far along, and how thick; it only bulges. flat: how thick it is across."""
        a = unit(axis); u = unit(np.cross(a, (0, 0, 1) if abs(a[2]) < .9 else (0, 1, 0))); v = np.cross(a, u); ph = s.g.uniform(0, 6) if phase is None else math.radians(phase); o = A3(o); N, D = [a, -a], [a @ (o + a * prof[-1][0]), -a @ (o + a * prof[0][0])]
        for j, ((h0, r0), (h1, r1)) in enumerate(zip(prof, prof[1:])):
            for i in range(n):
                t = ph + (i + s.jit(.17) * uneven + .5 * (j % 2)) * 2 * math.pi / n; w = math.cos(t) * u + math.sin(t) * v / flat; w /= np.linalg.norm(w); q = lambda r: math.hypot(r * (w @ u), r * flat * (w @ v)); sl = math.atan2(q(r0) - q(r1), h1 - h0) if h1 - h0 > 1e-6 else math.pi / 2 * np.sign(r0 - r1); m = w * math.cos(sl) + a * math.sin(sl); N.append(m); D.append(m @ (o + a * (h0 + h1) / 2 + w * (q(r0) + q(r1)) / 2) - abs(s.jit(.35)) * uneven)
        s.body_(N, D, c, grain=k.pop("grain", a), **k)
    def egg(s, o, r, c, n=30, uneven=1., **k):
        """A round form: flat strokes all round it, few and of many sizes."""
        i = np.arange(n) + .5; y = 1 - 2 * i / n; t = i * 2.39996 + s.g.uniform(0, 6); q = np.sqrt(1 - y * y); U = np.c_[q * np.cos(t), y, q * np.sin(t)] + s.g.normal(0, .09 * uneven, (n, 3)); U /= np.linalg.norm(U, axis=1)[:, None]; r = A3(r) * np.ones(3); N = U / r; N /= np.linalg.norm(N, axis=1)[:, None]; h = np.sqrt(((N * r) ** 2).sum(1)) * (1 - s.g.uniform(0, .045 * uneven, n)); s.body_(N, h + N @ A3(o), c, **k)
    def limb(s, P, r, c, n=6, closed=False, flat=1., up=(0, 0, 1), cap=.35, **k):
        """A bent stick: one straight piece after the other, cut from the same branch. r: how thick, for all or for each point."""
        P = A3(P); m = len(P); r = np.broadcast_to(A3(r), (m,)).copy(); segs = [(i, (i + 1) % m) for i in range(m if closed else m - 1)]; T = [unit(P[j] - P[i]) for i, j in segs]; ang = np.arange(n) * 2 * math.pi / n + np.array([s.jit(.16) for _ in range(n)]); dent = np.array([abs(s.jit(.05)) for _ in range(n)]); first = s.body + 1
        for q, (i, j) in enumerate(segs):
            t = T[q]; u = unit(np.cross(up, t)); v = np.cross(t, u); L = np.linalg.norm(P[j] - P[i]); N, D = [], []
            for a, e in zip(ang, dent):
                w = math.cos(a) * u + math.sin(a) * v / flat; w /= np.linalg.norm(w); f = lambda z: math.hypot(z * (w @ u), z * flat * (w @ v)) * (1 - e); sl = math.atan2(f(r[i]) - f(r[j]), L); x = w * math.cos(sl) + t * math.sin(sl); N.append(x); D.append(x @ (P[i] + w * f(r[i])))
            for end, sg, other in ((i, -1, q - 1), (j, 1, q + 1)):
                if closed or 0 <= other < len(segs): x = unit(t + T[other % len(segs)]) * sg; N.append(x); D.append(x @ P[end] + .02)
                else:
                    N.append(t * sg); D.append(t * sg @ P[end])
                    if cap:
                        for a in ang: w = math.cos(a) * u + math.sin(a) * v * flat; x = unit(unit(w) + t * sg * 1.1); N.append(x); D.append(x @ (P[end] + w * r[end] * (1 - cap)))
            s.body_(N, D, c, grain=t, **k)
        for b in range(first + 1, s.body + 1): s.ID[s.BODY == b] += 0; s.BODY[s.BODY == b] = first

    # ---- light, wear, wood
    def picture(s, sun=LIGHT, sky=.64, strong=.50, tint=None, worn=1., hem=1., close=1.):
        k = s.k; on = s.ID > 0; a = on.astype(np.float32); N = np.stack([blurred(s.N[..., i], .32 * k) for i in range(3)], -1); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6); lit = N @ sun.astype(np.float32); Zf = np.where(on, s.Z, np.nan)
        # ---- edges between cuts, and how sharp they are
        def step(ax): b = np.roll(s.ID, 1, ax) != s.ID; d = 1 - (np.roll(s.N, 1, ax) * s.N).sum(-1); z = np.abs(np.roll(s.Z, 1, ax) - s.Z); return b & on & np.roll(on, 1, ax), d, z, (np.roll(s.Z, 1, ax) - s.Z)
        E = np.zeros(a.shape, np.float32); H = np.zeros(a.shape, np.float32)
        for ax in (0, 1):
            b, d, z, _ = step(ax); jump = z > 1.2; E = np.maximum(E, np.where(b & ~jump, np.clip((d - .035) * 3.6, 0, 1), 0)); up = b & jump & (s.Z > np.roll(s.Z, 1, ax)); H = np.maximum(H, up.astype(np.float32)); dn = b & jump & (s.Z < np.roll(s.Z, 1, ax)); H = np.maximum(H, np.roll(dn, -1, ax).astype(np.float32))
        rim = np.clip(a - blurred(a, .9 * k * hem), 0, 1) * 2; w1 = blurred(E, .42 * k) * .42 * k * 2.5; hh = blurred(H, .5 * k) * .5 * k * 2.5; far = blurred(E, 1.7 * k) * 1.7 * k * .62  # far: where several edges meet a corner sticks out
        n0, n1, n2 = cloudy(s.H, s.W, 15 * k, 9, 2), cloudy(s.H, s.W, 6 * k, 3), cloudy(s.H, s.W, 1.3 * k, 5, 2); hand = ease(.5 + .55 * n0); near_ = np.clip((w1 + hh + rim * 2) * 3, 0, 1)
        rub = ease((cloudy(s.H, s.W, 11 * k, 21, 2) - .42) / .5); inner = (w1 * (.45 + .75 * rub) + .35 * np.clip(far - .8, 0, 1) * np.clip(w1 * 1.6, 0, 1)) * rub * s.Q  # only where a hand or a table would rub
        wear = np.maximum(np.maximum(inner, hh * (.25 + .85 * rub)), rim * (1.10 + .55 * hand + .55 * rub)) * worn * s.worn + (.17 * n1 + .10 * n2 + .05 * s.G) * near_; wear = np.where(s.T < 0, 0, np.maximum(ease((wear - .50) / .20), s.T)) * on
        wood = rgb("wood") * (1 + .125 * s.G)[..., None] * np.array([1, .985, .95], np.float32) ** (1 + s.G)[..., None]; strokes = .022 * n1 + (.022 + .10 * s.S) * s.G; paint = s.C * (1 + strokes)[..., None]; col = paint * (1 - wear[..., None]) + wood * wear[..., None]
        light = sky + strong * np.clip(lit, 0, 1) ** 1.1 + .10 * N[..., 2]; per = (np.sin(s.ID * 12.9898) * 43758.5) % 1 - .5; light = light * (1 + .075 * blurred(per.astype(np.float32), .3 * k))
        # ---- where things come close to each other it is darker, and a soft shadow falls to the right and down
        zf = np.where(on, s.Z, s.Z[on].min() if on.any() else 0).astype(np.float32); q = round(2.6 * k)
        for r, amt, sh in ((2.2, .34, 0), (5., .24, 1)): zz = blurred(zf * a, r * k) / np.maximum(blurred(a, r * k), .02); zz = np.roll(zz, (q, q), (0, 1)) if sh else zz; light = light * (1 - amt * close * np.clip((zz - zf) / (r * 1.7), 0, 1))
        light = light * (1 - .10 * np.clip(blurred(E, .3 * k) * .3 * k * 2.5, 0, 1) * (lit < .25)); warm = np.array([1.03, 1., .95], np.float32) ** np.clip((light - .8) * 3, -2, 2)[..., None]; col = col * light[..., None] * warm; col = np.where(col > 215, 215 + 40 * (1 - np.exp((215 - col) / 40)), col)
        if tint is not None: col = col * tint(s, N)
        A = np.dstack([col.clip(0, 255), blurred(a, .45) * 255 * 0 + a * 255]); im = Image.fromarray(A.round().astype(np.uint8), "RGBA"); im = im.resize((s.W // 2, s.H // 2), Image.BOX); return im


def extent(V, d):
    """The box that holds a body, found by pushing against it from 26 sides (a few steps of cutting off corners)."""
    P = []; n = len(V)
    I = np.array([(i, j, k) for i in range(n) for j in range(i + 1, n) for k in range(j + 1, n)]) if n < 26 else None
    if I is None: g = np.random.default_rng(0); I = np.array([g.choice(n, 3, replace=False) for _ in range(9000)])
    M = V[I]; det = np.linalg.det(M); ok = np.abs(det) > 1e-3; Q = np.linalg.solve(M[ok], A3(d)[I[ok]][..., None])[..., 0]; good = (Q @ V.T <= A3(d) + 1e-2).all(1); Q = Q[good]
    if not len(Q): return A3((-60, -60, -60)), A3((60, 60, 60))
    m = 0 if n < 26 else 6; return Q.min(0) - m, Q.max(0) + m


# ---- outlines, y up
def ov(x, y, rx, ry=None, a=0, b=360, n=9): t = np.radians(np.linspace(a, b, n, endpoint=b - a < 360)); return np.c_[x + rx * np.cos(t), y + (ry or rx) * np.sin(t)]
def bx(x0, y0, x1, y1, r=0): return A3([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r), (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)]) if r else A3([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def planes(P, z0, z1):
    """A straight hole of an outline, to be taken out of a body."""
    P = A3(P); e = np.roll(P, -1, 0) - P; t = np.sign((e[:, 0] * np.roll(e[:, 1], -1) - e[:, 1] * np.roll(e[:, 0], -1)).sum()); N = [(0, 0, 1), (0, 0, -1)] + [(*unit((a[1] * t, -a[0] * t)), 0) for a in e]; return N, [z1, -z0] + [A3(n[:2]) @ p for n, p in zip(N[2:], P)]


# ---- the things
def phone(s):                                                # a receiver from one bent branch, its two ends solid knobs
    s.worn = 1.3; s.at(VIEW.T @ rot(z=44) @ rot(x=-20) @ rot(y=12)); s.limb([(-43, 2, 0), (-31, 17, 0), (-12, 23, 0), (12, 23, 0), (31, 17, 0), (43, 2, 0)], (9.5, 9.5, 8.6, 8.6, 9.5, 9.5), "red", n=6)
    for z in (-1, 1): s.turned((z * 40, 7, 0), (z * .16, -1, 0), [(0, 11), (5, 14.5), (15, 15.5), (18, 13)], "red", n=8, rubs=.3); s.turned((z * 42.8, -10.5, 0), (z * .16, -1, 0), [(0, 13.6), (4.5, 12.4)], "cream", n=8)


def messages(s):                                             # a bubble with three pegs
    s.block(ov(0, 8, 47, 34, 8, 368, 14), -11, 11, "teal", bevel=8, front=2, round_=True); s.block([(-32, -8), (-8, -18), (-31, -45)], -8, 7, "teal", bevel=4, front=1); [s.turned((x, 8, 8), (0, 0, 1), [(0, 7.6), (4, 7.4), (6.6, 4.6)], "white", n=13, uneven=.4, hollow=0) for x in (-22, 0, 22)]


def camera(s):                                               # a block with a turned lens
    s.block(bx(-46, -31, 46, 25, 6), -15, 14, "yellow", bevel=6, front=2); s.block([(-19, 24), (23, 24), (15, 40), (-11, 40)], -11, 9, "yellow", bevel=4, front=1); s.block(bx(-39, 24, -25, 33), -5, 6, "navy", bevel=2.4, front=1); s.turned((3, -4, 11), (0, 0, 1), [(0, 25), (12, 23)], "navy", n=9); s.turned((3, -4, 21), (0, 0, 1), [(0, 15), (3, 14.4), (5.6, 9)], "black", n=11); s.egg((-2.6, 2.6, 27), (3.6, 3, 1.6), "white", 12, bare=-1.)


def maps(s):                                                 # a pin with a real hole, standing in a hill
    s.block(np.vstack([ov(0, 18, 29, 29, -24, 204, 11), [(-3.5, -42), (3.5, -42)]]), -13, 13, "red", bevel=8, front=2, round_=True, minus=[planes(ov(0, 18, 10.5, n=11), -40, 40)]); s.turned((0, -48, 0), (0, 1, 0), [(0, 38), (5, 37), (13, 17)], "green", n=8)


def clock(s):                                                # an alarm clock, its bells two buttons
    [s.limb([(x * 20, -26, 0), (x * 31, -46, 2)], (6, 4.6), "wood", n=5, bare=1.) for x in (-1, 1)]; [s.turned((x * 21, 28, 0), (x * .60, .80, 0), [(0, 14), (6, 13), (13, 5)], "wood", n=7, bare=1.) for x in (-1, 1)]; s.turned((0, 0, -12), (0, 0, 1), [(0, 37), (20, 38), (25, 34)], "blue", n=9); s.turned((0, 0, 12), (0, 0, 1), [(0, 30), (2.6, 29)], "white", n=9)
    s.limb([(0, -4, 15.5), (0, 21, 15.5)], (3.3, 2.6), "blue", n=4); s.limb([(-3, 2, 15.5), (15, -10, 15.5)], (3.3, 2.6), "blue", n=4)


def music(s):                                                # two notes on one beam
    [s.egg((x, y, 0), (17, 12.5, 10), "violet", 14) for x, y in ((-26, -32), (24, -24))]; [s.limb([(x, y, 0), (x, y + 64, 0)], 4.6, "violet", n=5) for x, y in ((-13, -32), (37, -24))]; s.block([(-18, 25), (42, 34), (42, 49), (-18, 40)], -7, 7, "yellow", bevel=3.5, front=1)


def weather(s):                                              # the sun behind a cloud
    s.turned((-12, 14, -15), (0, 0, 1), [(0, 24), (4, 25), (11, 21)], "yellow", n=9)
    for i in range(8): a = math.radians(45 * i + 8); s.limb([(-12 + 29 * math.cos(a), 14 + 29 * math.sin(a), -9), (-12 + 41 * math.cos(a), 14 + 41 * math.sin(a), -9)], (4.4, 2.6), "yellow", n=5)
    for x, y, r in ((-20, -24, 12.5), (-6, -14, 15), (17, -9, 20), (37, -23, 13)): s.block(ov(x, y, r, r, 10, 370, 9), 0, 18 + r / 5, "white", bevel=r * .34, front=1)
    s.block(bx(-24, -36.5, 41, -20, 5), 0, 23, "white", bevel=5, front=1)


def settings(s):                                             # a cog with a real hole
    hole = planes(ov(0, 0, 12.5, n=11), -40, 40)
    for i in range(8): s.at(rot(z=45 * i + s.jit(2.5))); s.block([(-10, 26), (10, 26), (7.4, 46), (-7.4, 46)], -9, 9, "sky", bevel=3.5, front=1)
    s.at(); s.turned((0, 0, -11), (0, 0, 1), [(0, 34), (18, 35), (22, 31)], "sky", n=9, minus=[hole]); s.turned((0, 0, 9), (0, 0, 1), [(0, 21), (5, 19)], "red", n=7, minus=[hole])


def home(s):                                                 # a small house from one block, its roof laid on
    s.worn = 1.2; s.block([(-29, -41), (29, -41), (29, 2), (0, 27), (-29, 2)], -23, 23, "cream", bevel=2.6, front=1); s.block([(-9, -41), (9, -41), (9, -14), (5, -9), (-5, -9), (-9, -14)], 21, 26, "brick", bevel=1.6, front=1); s.block(bx(13, 10, 24, 46), -15, -4, "cream", bevel=2, front=1)
    for a in (1, -1): s.at(rot(z=-a * 41), (0, 33, 0)); s.block([(0, -10), (a * 53, -10), (a * 53, 0), (0, 0)] if a > 0 else [(-53, -10), (8.7, -10), (0, 0), (-53, 0)], -31, 31, "brick", bevel=3.2, front=1)
    s.at()


def pets(s):                                                 # a sitting cat, its tail round its feet
    s.limb([(20, -39, -8), (36, -39, 2), (36, -39, 17), (22, -40, 28), (5, -40, 31)], (5.4, 5.6, 5.4, 5, 3.6), "black", n=5); s.turned((0, -45, 0), (0, 1, 0), [(0, 27), (14, 27), (54, 15)], "black", n=8); [s.egg((x, -41, 19), (8, 5.5, 9), "white", 12) for x in (-9, 9)]; s.block([(-9, 4), (9, 4), (6, -22), (0, -28), (-6, -22)], 8, 22.5, "white", bevel=4, front=1)
    for x in (-1, 1): s.block([(x * 22.5, 24), (x * 5, 33), (x * 18.5, 50)], -3, 6, "black", bevel=2.6, front=1)
    s.egg((0, 18, 4), (24.5, 20, 18), "black", 34, uneven=.6, rubs=.25); s.egg((0, 9.5, 18), (9, 6, 6), "white", 20, uneven=.5); s.block([(-3.2, 14.6), (3.2, 14.6), (0, 10.6)], 20, 25.4, "pink", bevel=1, front=1, bare=-1.)
    for x in (-10.5, 10.5): s.at(rot(y=x * 1.6), (x, 20.5, 19)); s.block([(-5, 0), (-2, -3.6), (2, -3.6), (5, 0), (2, 3.6), (-2, 3.6)], -4, 3, "yellow", bevel=1, front=1, bare=-1.); s.block([(-1.3, -3.4), (1.3, -3.4), (1.3, 3.4), (-1.3, 3.4)], 0, 3.6, "black", bevel=0, front=0, bare=-1.)
    s.at()


def coffee(s):                                               # a cup on a saucer, two shavings for steam
    s.turned((0, -47, 0), (0, 1, 0), [(0, 27), (5, 43), (7, 43)], "wood", n=9, bare=1., knot=(16, -40, 33)); s.limb([(25, 6, 0), (41, 5, 0), (45, -9, 0), (36, -22, 0), (20, -24, 0)], 5.4, "green", n=5); s.turned((-3, -41, 0), (0, 1, 0), [(0, 20), (14, 28), (53, 31)], "green", n=8, minus=[cyl((-3, 5, 0), 25, 30)]); s.turned((-3, -2, 0), (0, 1, 0), [(0, 25.5), (7.5, 25.5)], "dark", n=9, bare=-1.)
    for x in (-13, 5): t = np.linspace(0, 1, 7); s.limb(np.c_[x + 4 * np.sin(t * 5.6), 16 + 32 * t, t * 0], 1.5 + 1.9 * np.sin(np.pi * (.12 + .8 * t)), "wood", n=4, bare=1.)
def cyl(o, r, h, n=9): t = np.arange(n) * 2 * math.pi / n + .2; N = [(math.cos(a), 0, math.sin(a)) for a in t] + [(0, 1, 0), (0, -1, 0)]; o = A3(o); return N, [A3(v) @ o + r for v in N[:n]] + [o[1] + h, -o[1]]


def flights(s):                                              # an airplane as a grandfather carves it
    M = VIEW.T @ rot(z=8) @ rot(x=50) @ rot(y=36); F = M @ rot(x=90); s.at(M); s.turned((0, 0, -46), (0, 0, 1), [(0, 3.4), (30, 8.5), (70, 10), (86, 8)], "blue", n=7); s.at(F); s.block([(-54, -4), (-50, -12), (50, -12), (54, -4), (51, 9), (0, 13), (-51, 9)], -11, -5, "yellow", bevel=2.6, front=1); s.block([(-20, -45), (20, -45), (17, -32), (-17, -32)], -4.4, -.6, "yellow", bevel=1.6, front=1)
    s.at(M @ rot(y=90)); s.block([(29, 3), (45, 3), (47, 22), (39, 22)], -2.2, 2.2, "yellow", bevel=1.4, front=1); s.at(M @ rot(z=34)); s.block([(-19, -3), (19, -3), (19, 3), (-19, 3)], 41, 45, "wood", bevel=1.4, front=1, bare=1.); s.at(M); s.turned((0, 0, 40), (0, 0, 1), [(0, 5), (8, 3)], "yellow", n=6)


def hull(*parts):
    """The bulging outline round all these points."""
    P = sorted({(round(float(x), 4), round(float(y), 4)) for q in parts for x, y in np.atleast_2d(q)}); out = []
    for seq in (P, P[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-6: h.pop()
            h.append(p)
        out += h[:-1]
    return A3(out)
def rod(s, P, r, c, **k): s.limb([(*p, k.get("z", 0)) if len(p) == 2 else p for p in P], r, c, **{"n": 5, **{a: b for a, b in k.items() if a != "z"}})
def peg(s, x, y, z, r, h, c, n=11, **k): s.turned((x, y, z), (0, 0, 1), [(0, r), (h * .55, r * .97), (h, r * .66)], c, n=n, uneven=.4, **{"hollow": 0, **k})
def star(s, x, y, z, r, h, c, turn=90):
    for i in range(5): a, b = math.radians(turn + 72 * i), math.radians(36); q = lambda t, k: (x + k * math.cos(t), y + k * math.sin(t)); s.block([(x, y), q(a - b, r * .46), q(a, r), q(a + b, r * .46)], z, z + h, c, bevel=0, front=1, rubs=0, hollow=0)
def patch(s, r, c, P, n=30):
    """Land on a globe: the same ball a little larger, only inside one outline. Looks along z from where the hand is."""
    i = np.arange(n) + .5; y = 1 - 2 * i / n; t = i * 2.39996 + 1; q = np.sqrt(1 - y * y); N = np.c_[q * np.cos(t), y, q * np.sin(t)]; M, d = planes(P, 0, 99); s.body_(list(N) + [A3(m) for m in M], [r * .985] * n + list(d), c, rubs=.5)


def mail(s):                                                 # an envelope, its flap a piece of its own
    s.block(bx(-47, -31, 47, 31, 3), -8, 7, "cream", bevel=4, front=2); s.block([(-45, 31), (45, 31), (4, -6), (-4, -6)], 5, 11.5, "red", bevel=2.6, front=1); peg(s, 0, -3, 10, 8.5, 6, "yellow")


def photos(s):                                               # a deep frame with two hills and a sun in it
    s.block(bx(-40, -30, 40, 30), -8, -3, "sky", bevel=0, front=1); peg(s, 17, 13, -4, 8.5, 5, "yellow"); s.block([(-40, -30), (16, -30), (-12, 9), (-20, 9)], -5, 1, "green", bevel=2.5, front=1); s.block([(-16, -30), (40, -30), (40, -10), (24, -1), (16, -1)], -4, 4, "lime", bevel=2.5, front=1)
    for q in (bx(-49, 27, 49, 39), bx(-49, -39, 49, -27), bx(-49, -28, -37, 28), bx(37, -28, 49, 28)): s.block(q, -10, 9, "orange", bevel=3.4, front=1)


def calendar(s):                                             # a block with two pegs and a 12
    [s.limb([(x, 28, 0), (x, 47, 0)], 4, "wood", n=6, bare=1.) for x in (-21, 21)]; s.block(bx(-42, -45, 42, 24, 3), -10, 9, "cream", bevel=4, front=2); s.block(bx(-43, 17, 43, 39, 3), -11, 12, "violet", bevel=4, front=1)
    for P in ([(-22, 2), (-13, 9), (-13, -34)], [(3, 1), (9, 9), (19, 8), (22, -2), (4, -32), (24, -32)]): rod(s, P, 3.8, "violet", z=10, n=4, hollow=0)


def video(s):                                                # a film camera with two reels
    for x, y, r in ((-22, 25, 17), (13, 24, 15)): s.turned((x, y, -6), (0, 0, 1), [(0, r), (9, r), (12, r - 3)], "orange", n=11); peg(s, x, y, 5, 5.4, 4, "cream")
    s.block(bx(-42, -38, 24, 10, 4), -12, 12, "navy", bevel=5, front=2); s.block([(22, -18), (22, -4), (47, 8), (47, -31)], -10, 10, "orange", bevel=3, front=1); s.block(bx(-32, -27, -10, -9, 2), 10, 14.5, "cream", bevel=1.6, front=1)


def browser(s):                                              # a globe on a turned foot
    s.turned((0, -48, 0), (0, 1, 0), [(0, 23), (5, 22), (11, 9)], "orange", n=9); s.turned((0, -40, 0), (0, 1, 0), [(0, 6), (12, 4)], "orange", n=6)
    A = rot(z=-20); t = np.radians(np.linspace(78, 282, 10)); rod(s, [A @ A3((40 * math.cos(a), 40 * math.sin(a), 0)) + A3((0, 8, 0)) for a in t], 3.6, "orange", n=5); [s.egg(A @ A3((0, y, 0)) + A3((0, 8, 0)), 4.6, "orange", 12) for y in (38, -38)]
    s.egg((0, 8, 0), 33, "sky", 44, uneven=.5); o = (0, 8, 0)
    for y, x, P in ((-34, -10, ov(0, 0, 11, 14, n=8)), (2, -24, ov(0, 0, 15, 9, 20, 380, 8)), (4, 18, hull(ov(0, 4, 13, 8, n=7), [(3, -17)])), (52, -4, ov(0, 0, 10, 15, n=8)), (-58, 18, ov(0, 0, 9, 9, n=7))): s.at(rot(y=y) @ rot(x=x), o); patch(s, 35.4, "green", P)
    s.at()


def files(s):                                                # a box with two boards standing in it
    [s.block(q, a, b, "rust", bevel=2, front=1) for q, a, b in ((bx(-45, -42, 45, 4), -27, -22), (bx(-45, -42, -39, 5), -26, 2), (bx(39, -42, 45, 5), -26, 2))]
    s.block(np.vstack([[(-36, -30), (34, -30), (34, 32), (2, 32)], [(-2, 40), (-32, 40), (-36, 34)]]), -20, -14, "yellow", bevel=2, front=1); s.block([(-32, -30), (36, -30), (36, 24), (-32, 24)], -10, -4, "cream", bevel=2, front=1); s.block(bx(-45, -42, 45, 8, 3), -2, 19, "rust", bevel=4, front=2); s.block(bx(-16, -14, 16, 0, 2), 17, 21.5, "cream", bevel=1.5, front=1); peg(s, 0, -26, 18, 5.4, 6, "yellow")


def store(s):                                                # a stall, its awning cut in broad steps
    s.block(bx(-37, -44, 37, 14), -16, 10, "cream", bevel=3, front=1); s.block(bx(-28, -30, 6, -4, 2), 8, 12, "navy", bevel=1.4, front=1); s.block(bx(13, -44, 30, -6, 2), 8, 13, "green", bevel=1.8, front=1); s.block(bx(-42, -48, 42, -40), -19, 16, "wood", bevel=2, front=1, bare=1.); s.at(rot(x=-48), (0, 0, 24))
    for i in range(5): x = -47.5 + 19 * i; s.block([(x, 6), (x + 4, 0), (x + 15, 0), (x + 19, 6), (x * .86 + 16.4, 46), (x * .86, 46)], -4, 4.5, ("green", "cream")[i % 2], bevel=2.2, front=1)
    s.at()


def notes(s):                                                # a short thick pencil, its point bare wood
    a = unit((.60, .80, 0)); o = A3((-29, -40, 0)); s.turned(o + a * 5, a, [(0, 3.4), (17, 13)], "wood", n=7, bare=1.); s.turned(o, a, [(0, 1.2), (9, 5.4)], "black", n=7, rubs=0); s.turned(o + a * 21, a, [(0, 13.2), (56, 13.2)], "yellow", n=6, uneven=.5); s.turned(o + a * 76, a, [(0, 13.6), (8, 13.6)], "cream", n=9); s.turned(o + a * 83, a, [(0, 12.6), (9, 12), (14, 8)], "pink", n=8)


def calculator(s):                                           # a counting frame with three rods
    for y, n in ((22, (-24, -10, 18)), (0, (-24, 4, 18)), (-22, (-24, -10, 4))): rod(s, [(-40, y), (40, y)], 2.3, "wood", bare=1.); [s.turned((x - 6, y, 0), (1, 0, 0), [(0, 5.5), (4, 9.6), (8, 9.6), (12, 5.5)], c, n=9, rubs=.3) for x, c in zip(n, ("orange",) * 3)]
    for q in (bx(-47, -44, -36, 44, 2), bx(36, -44, 47, 44, 2), bx(-47, 34, 47, 44, 2), bx(-47, -44, 47, -34, 2)): s.block(q, -9, 9, "navy", bevel=3, front=1)


def games(s):                                                # a gamepad with a cross and four pegs
    [rod(s, [(x * 30, 6), (x * 39, -27)], (17, 11.5), "violet", n=8, flat=.72) for x in (-1, 1)]; s.block(bx(-38, -12, 38, 26, 9), -11, 12, "violet", bevel=6, front=2, round_=True); s.block(bx(-33, 3.4, -11, 11.6), 10, 16, "cream", bevel=1.5, front=0, rubs=.3); s.block(bx(-26, -3.6, -18, 18.6), 10, 16.2, "cream", bevel=1.5, front=0, rubs=.3)
    for x, y in ((22, 16), (22, -1), (13.4, 7.5), (30.6, 7.5)): peg(s, x, y, 10, 4.7, 5.4, "yellow")


def health(s):                                               # a heart with a pulse line
    for x in (-1, 1): s.block(hull(ov(x * 19.5, 15, 25, 25, n=12), [(-x * 4, -40), (x * 4, -43)]), -11, 11 + x * .2, "pink", bevel=8, front=1, round_=True)
    rod(s, [(-33, 4), (-14, 4), (-6, 19), (6, -15), (13, 4), (33, 4)], 3.4, "cream", z=12.4, n=4, hollow=0)


def contacts(s):                                             # a book with three tabs and a figure on it
    [s.block(bx(30, y - 9, 45, y + 9, 2), -6, 4, c, bevel=2, front=1) for y, c in ((26, "red"), (2, "yellow"), (-22, "sky"))]; s.block(bx(-33, -43, 35, 43), -9, 5, "cream", bevel=1, front=0); s.block(bx(-38, -46, 36, 46, 3), 3, 11, "teal", bevel=3.4, front=2); s.block(bx(-38, -46, -27, 46, 3), -12, 13, "teal", bevel=3.4, front=1)
    s.block(hull(ov(4, -23, 21, 21, 0, 180, 9), [(-17, -27), (25, -27)]), 9, 15, "cream", bevel=2.4, front=1); s.egg((4, 13, 12), (11, 12, 6), "cream", 18, uneven=.5)


def wallet(s):                                               # a purse with a strap and a peg
    s.block(bx(-36, 0, 30, 38, 2), -7, -2, "green", bevel=2, front=1); s.block(bx(-46, -34, 44, 26, 8), -12, 11, "rust", bevel=6, front=2); s.block(bx(-46, 14, 44, 27, 3), -13, 13, "rust", bevel=3, front=1); s.block(hull(ov(22, -4, 12, 12, 90, 270, 7), [(49, 8), (49, -16)]), 8, 16, "yellow", bevel=2.6, front=1); peg(s, 25, -4, 14, 5, 5, "wood", bare=1.)


def bank(s):                                                 # a gable on four columns
    s.block(bx(-34, -34, 34, 12), -16, -8, "navy", bevel=0, front=0); s.block(bx(-46, -46, 46, -36, 1), -20, 20, "cream", bevel=2.6, front=1); s.block(bx(-40, -38, 40, -30, 1), -16, 15, "cream", bevel=2, front=1); [s.turned((x, -31, 4), (0, 1, 0), [(0, 6.6), (42, 5.8)], "cream", n=7) for x in (-29, -9.7, 9.7, 29)]
    s.block(bx(-42, 9, 42, 18, 1), -18, 17, "cream", bevel=2.2, front=1); s.block([(-47, 17), (47, 17), (0, 46)], -19, 19, "blue", bevel=4, front=1); peg(s, 0, 27, 17, 6.4, 5, "yellow")


def shopping(s):                                             # a bag with a handle bent from a twig
    H = [(-17, 12), (-16, 30), (-7, 42), (7, 42), (16, 30), (17, 12)]; rod(s, H, 3.4, "blue", z=-9); s.block([(-38, -46), (38, -46), (33, 18), (-33, 18)], -15, 14, "orange", bevel=4.5, front=2); rod(s, [(x, y - 7) for x, y in H], 3.8, "blue", z=16.5); [peg(s, x, 4, 13, 5.2, 7, "blue") for x in (-17, 17)]


def food(s):                                                 # a bowl of soup with a spoon in it
    s.turned((0, -41, 0), (0, 1, 0), [(0, 19), (7, 17)], "red", n=9); s.turned((0, -35, 0), (0, 1, 0), [(0, 22), (15, 39), (32, 45)], "red", n=10, minus=[cyl((0, -13, 0), 37, 30, 12)]); s.turned((0, -13.5, 0), (0, 1, 0), [(0, 35), (5.5, 37)], "yellow", n=12, rubs=0); s.limb([(6, -9, 4), (20, 24, -4), (27, 45, -8)], (4, 4, 6.4), "wood", n=5, bare=1., flat=.6)
    for x, z in ((-16, 8), (-4, -8), (-20, -8)): s.egg((x, -7, z), (6, 3, 6), "green", 12)


def travel(s):                                               # a suitcase with two straps
    rod(s, [(-14, 24), (-13, 41), (13, 41), (14, 24)], 4, "wood", bare=1.); s.block(bx(-47, -38, 47, 28, 6), -14, 13, "green", bevel=5, front=2); [s.block(bx(x - 6, -39.5, x + 6, 29.5, 1), -15, 16, "yellow", bevel=2, front=1) for x in (-25, 25)]; [s.block(bx(x - 8.5, 0, x + 8.5, 13, 2), 14, 19, "wood", bevel=1.6, front=1, bare=1.) for x in (-25, 25)]


def car(s):                                                  # a small car with thick wheels
    for z in (-19, 13): [(s.turned((x, -20, z), (0, 0, 1), [(0, 14), (6, 14.4), (9, 11)], "navy", n=11), peg(s, x, -20, z + 8, 5.4, 3.4, "cream")) for x in (-27, 27)]
    s.block([(-49, -19), (49, -19), (50, -4), (44, 5), (-47, 5), (-50, 0)], -16, 16, "orange", bevel=5, front=1); s.block([(-31, 3), (30, 3), (15, 29), (-20, 29)], -14, 14, "orange", bevel=4, front=1)
    s.block([(-24, 6), (-3, 6), (-3, 23), (-17, 23)], 12, 15.6, "sky", bevel=1.4, front=0, hollow=0); s.block([(2, 6), (22, 6), (12, 23), (2, 23)], 12, 15.6, "sky", bevel=1.4, front=0, hollow=0); s.egg((-49, -6, 9), (3, 4.4, 4.4), "yellow", 12)


def train(s):                                                # an engine with a boiler and a tall funnel
    s.block(bx(-44, -28, 46, -17, 2), -14, 14, "navy", bevel=2.4, front=1); s.turned((-42, -2, 0), (1, 0, 0), [(0, 15), (4, 17.5), (56, 17.5)], "green", n=9); s.turned((-45, -2, 0), (1, 0, 0), [(0, 10), (4, 11)], "yellow", n=9); s.block(bx(12, -20, 42, 28, 1), -17, 17, "green", bevel=3, front=1); s.block(bx(7, 26, 47, 34, 2), -21, 21, "red", bevel=2.6, front=1); s.block(bx(18, 4, 35, 20, 2), 15, 19, "cream", bevel=1.5, front=0)
    s.turned((-28, 12, 0), (0, 1, 0), [(0, 6), (18, 7)], "red", n=8); s.turned((-28, 29, 0), (0, 1, 0), [(0, 8), (9, 12), (13, 11)], "red", n=8); s.egg((-6, 16, 0), (7, 7, 7), "yellow", 16)
    for x, r in ((-32, 10), (-9, 10), (24, 14)): s.turned((x, -44 + r, 12), (0, 0, 1), [(0, r), (6, r), (9, r - 2.4)], "red", n=11); peg(s, x, -44 + r, 19, r * .36, 3.4, "cream")


def fitness(s):                                              # a dumbbell
    s.at(rot(z=24)); s.turned((-50, 0, 0), (1, 0, 0), [(0, 4.6), (100, 4.6)], "wood", n=6, bare=1.)
    for x in (-1, 1):
        for d, r, w, c in ((17, 24, 11, "red"), (29, 18, 9, "black")): s.turned((x * (d + w / 2) - w / 2, 0, 0), (1, 0, 0), [(0, r - 2.6), (2.6, r), (w - 2.6, r), (w, r - 2.6)], c, n=10)
    s.at()


def news(s):                                                 # a thick front page, the headline carved into it
    s.at(rot(z=5), (4, 2, -7)); s.block(bx(-36, -44, 36, 44, 1), -4, 3, "cream", bevel=1.6, front=1); s.at(); s.block(bx(-39, -46, 35, 43, 1), -4, 7, "cream", bevel=3, front=2); s.block(bx(-31, 25, 27, 36, 1), 5, 10, "black", bevel=1.2, front=0, rubs=.4); s.block(bx(-31, -10, -3, 18, 1), 5, 10.5, "red", bevel=1.8, front=1)
    for x0, x1, y in ((5, 27, 14), (5, 27, 4), (5, 27, -6), (-31, 27, -20), (-31, 27, -31)): s.block(bx(x0, y - 2.5, x1, y + 2.5), 5, 9, "black", bevel=1, front=0, rubs=0, hollow=0)


def books(s):                                                # three books, one of them leans
    s.block(bx(-48, -46, 48, -38, 1), -18, 18, "wood", bevel=2.4, front=1, bare=1., knot=(20, -42, 17))
    for x, w, h, c, d, a in ((-46, 21, 72, "red", "cream", 0), (-24, 18, 60, "blue", "yellow", 0), (0, 20, 68, "green", "cream", -17)):
        s.at(rot(z=-a if a else 0), (x + (17 if a else 0), -38, 0)); s.block(bx(1.6, 1, w - 1.6, h - 1), -13, 10, "cream", bevel=0, front=0, rubs=0); s.block(bx(0, 0, w, h, 1), 7, 15, c, bevel=3.4, front=1); s.block(bx(0, 0, 3, h), -15, 10, c, bevel=0, front=0); s.block(bx(w - 3, 0, w, h), -15, 10, c, bevel=0, front=0); s.block(bx(-.5, h * .66, w + .5, h * .78), 9, 16.4, d, bevel=1, front=0, rubs=.3)
    s.at()


def recorder(s):                                             # a standing microphone
    s.turned((0, -48, 0), (0, 1, 0), [(0, 25), (5, 24), (10, 13)], "black", n=9); s.turned((0, -40, 0), (0, 1, 0), [(0, 4.6), (16, 4.6)], "wood", n=6, bare=1.); rod(s, [(-25, 8), (-24, -10), (-13, -23), (13, -23), (24, -10), (25, 8)], 3.8, "black", rubs=.4); s.turned((0, -16, 0), (0, 1, 0), [(0, 12), (7, 17.5), (50, 17.5), (60, 11)], "orange", n=11)
    s.turned((0, 3, 0), (0, 1, 0), [(0, 20), (9, 20)], "black", n=11, rubs=.4); [s.turned((0, y, 0), (0, 1, 0), [(0, q), (3.4, q)], "cream", n=11, rubs=0, hollow=0) for y, q in ((18, 18.8), (25.5, 18.8), (33, 18.2))]; [s.egg((x * 25, 7.6, 0), 5.4, "black", 12, rubs=0) for x in (-1, 1)]


def podcasts(s):                                             # headphones, the bow one bent stick
    t = np.radians(np.linspace(188, -8, 9)); rod(s, [(37 * math.cos(a), 2 + 41 * math.sin(a)) for a in t], 5.6, "pink", n=6, flat=1.3)
    for x in (-1, 1): s.at(rot(z=-x * 7), (x * 36, -15, 0)); s.turned((-7 if x < 0 else -5, 0, 0), (1, 0, 0), [(0, 16), (3, 19.5), (9, 19.5), (12, 16)], "navy", n=11, rubs=.3); s.turned((4 if x < 0 else -11, 0, 0), (1, 0, 0), [(0, 13), (7, 15)] if x > 0 else [(0, 15), (7, 13)], "cream", n=10)
    s.at()


def radio(s):                                                # a set with a round loudspeaker and a dial
    s.limb([(30, 24, -6), (44, 49, -8)], (2.4, 2), "wood", n=5, bare=1.); [s.block(bx(x - 6, -42, x + 6, -32), -9, 9, "wood", bevel=1.6, front=1, bare=1.) for x in (-30, 30)]; s.block(bx(-48, -36, 48, 28, 8), -13, 12, "teal", bevel=6, front=2); s.turned((-20, -4, 10), (0, 0, 1), [(0, 22), (4, 22), (7, 19)], "yellow", n=11); s.turned((-20, -4, 15), (0, 0, 1), [(0, 13), (4, 11)], "navy", n=10)
    s.block(bx(11, 5, 40, 18, 2), 10, 15, "cream", bevel=1.6, front=1); s.block(bx(22, 6, 25, 17), 14, 17, "red", bevel=0, front=0, rubs=0); [peg(s, x, -14, 10, 6.6, 7, "yellow") for x in (17, 34)]


def tv(s):                                                   # a set on splayed legs
    [rod(s, [(x * 5, 26), (x * 22, 48)], 2.7, "wood", bare=1., z=-4) for x in (-1, 1)]; [rod(s, [(x * 26, -28), (x * 34, -48)], (4.6, 3), "wood", bare=1., z=2) for x in (-1, 1)]; s.block(bx(-47, -33, 47, 29, 6), -13, 12, "orange", bevel=5, front=2); s.block(bx(-39, -25, 21, 21, 6), 10, 16, "sky", bevel=4, front=2, round_=True); [peg(s, 34, y, 10, 5.4, 6, "cream") for y in (13, -3)]; [s.block(bx(28, y - 1.6, 40, y + 1.6), 11, 14, "navy", bevel=.6, front=0, rubs=0) for y in (-14, -20)]


def translate(s):                                            # two blocks, A and 文
    s.at(rot(z=-5), (18, 16, -10)); s.block(bx(-29, -29, 29, 29, 3), -12, 10, "blue", bevel=4, front=1)
    for P in ([(1, 21), (1, 14)], [(-18, 12), (20, 12)], [(11, 11), (3, -7), (-17, -20)], [(-9, 11), (0, -7), (19, -20)]): rod(s, P, 2.9, "cream", z=11, n=4, hollow=0, rubs=.3)
    s.at(rot(z=6), (-19, -18, 14)); s.block(bx(-28, -28, 28, 28, 3), -12, 10, "red", bevel=4, front=1)
    for P in ([(-15, -18), (0, 18), (15, -18)], [(-10, -7), (10, -7)]): rod(s, P, 3.6, "cream", z=11, n=4, hollow=0, rubs=.3)
    s.at()


def school(s):                                               # a mortarboard with a tassel
    M = rot(x=16); s.at(M, (0, -8, 0)); s.turned((0, -24, 0), (0, 1, 0), [(0, 25), (26, 27)], "navy", n=9); s.at(M @ rot(x=-90) @ rot(z=45), (0, -4, 0)); s.block(bx(-37, -37, 37, 37, 1), 0, 7, "navy", bevel=2.4, front=1); s.at(M, (0, -4, 0)); s.turned((0, 6, 0), (0, 1, 0), [(0, 5.4), (5, 4)], "yellow", n=8); s.limb([(0, 9.4, 0), (22, 9, 14), (37, 8, 19), (38, -14, 20)], 2.3, "yellow", n=4); s.turned((38, -34, 20), (0, 1, 0), [(0, 6.6), (18, 4.4), (22, 2.6)], "yellow", n=7); s.at()


def drawing(s):                                              # a palette with four dabs, and a brush
    s.at(rot(z=-8)); s.block(ov(-3, -2, 45, 34, 12, 372, 13), -6, 6, "cream", bevel=4, front=2, minus=[planes(ov(19, -16, 8, 7, n=9), -20, 20)])
    for x, y, c in ((-30, -5, "red"), (-18, 14, "yellow"), (4, 20, "green"), (-14, -20, "blue")): s.egg((x, y, 6), (8.6, 7.6, 4.4), c, 14, rubs=0)
    s.at(); a = unit((.62, .74, .1)); o = A3((-8, -26, 12)); s.turned(o + a * 16, a, [(0, 4.6), (52, 3.2)], "violet", n=6); s.turned(o + a * 9, a, [(0, 5.4), (9, 5)], "wood", n=7, bare=1.); s.turned(o - a * 6, a, [(0, 1), (8, 6), (16, 5)], "violet", n=7)


def recipes(s):                                              # a rolling pin over a round of dough
    s.turned((0, -3, -14), (0, 0, 1), [(0, 36), (4, 37), (8, 33)], "cream", n=12); a = unit((.76, .65, 0)); s.turned(-a * 33 + A3((0, 0, 8)), a, [(0, 10), (3, 12.6), (63, 12.6), (66, 10)], "wood", n=9, bare=1., knot=(-6, -4, 20))
    for z in (-1, 1): s.turned(a * z * 33 + A3((0, 0, 8)), a * z, [(0, 4), (5, 4)], "wood", n=6, bare=1.); s.turned(a * z * 37 + A3((0, 0, 8)), a * z, [(0, 4.6), (7, 7), (17, 6.4), (21, 3.6)], "red", n=8)


def tickets(s):                                              # a thick ticket with two bites and a star
    s.at(rot(z=18)); s.block(bx(-49, -27, 49, 27, 2), -7, 7, "yellow", bevel=3, front=2, minus=[planes(ov(x, 0, 9.5, 9.5, 15, 375, 9), -20, 20) for x in (-49, 49)]); star(s, -8, 0, 5, 17, 6, "red"); [peg(s, 27, y, 5, 2.7, 4, "red", n=8, rubs=0) for y in (-18, -6, 6, 18)]; s.at()


def flashlight(s):                                           # a torch with three pegs of light
    a = unit((-.72, .69, .1)); o = A3((40, -42, 0)); s.turned(o + a * 6, a, [(0, 9), (3, 11), (42, 11)], "red", n=8); s.turned(o + a * 47, a, [(0, 12), (15, 19), (22, 19)], "red", n=9); s.turned(o + a * 68, a, [(0, 17.6), (3.4, 16)], "yellow", n=10); s.egg(o + a * 32 + A3((2, 3, 10)), (6, 6, 4), "cream", 12)
    b = unit(np.cross(a, (0, 0, 1)))
    for w, l in ((-.42, 10), (0, 12), (.42, 10)): d = unit(a + b * w); q = o + a * 66 + b * w * 30; s.limb([q + d * 19, q + d * (22 + l)], (4.2, 3), "yellow", n=5)


def compass(s):                                              # a case with a ring, a needle in two colors
    t = np.radians(np.arange(8) * 45.); s.limb([(9 * math.cos(a), 41 + 8 * math.sin(a), 0) for a in t], 2.7, "wood", n=5, closed=True, bare=1.); s.turned((0, -6, -9), (0, 0, 1), [(0, 38), (4, 41), (13, 41), (18, 37)], "green", n=13); s.turned((0, -6, 8), (0, 0, 1), [(0, 31), (3, 30)], "cream", n=13, uneven=.6)
    s.at(rot(z=-34), (0, -6, 0)); s.block([(-7, 0), (7, 0), (0, 27)], 11, 15.6, "red", bevel=1.8, front=0, rubs=.3); s.block([(-7, 0), (7, 0), (0, -27)], 11, 15.6, "navy", bevel=1.8, front=0, rubs=.3); s.at(); peg(s, 0, -6, 14, 4.4, 4, "yellow")


def scanner(s):                                              # a bar code, a red stick across it
    s.block(bx(-47, -37, 47, 37, 4), -8, 6, "cream", bevel=4, front=1)
    for x, w in ((-33, 7), (-20, 4), (-8, 9), (7, 4), (19, 8), (33, 5)): s.block(bx(x - w / 2, -27, x + w / 2, 27), 4, 9.6, "black", bevel=1, front=0, rubs=.3, hollow=0)
    rod(s, [(-50, 0), (50, 0)], 4.4, "red", z=13)


def passwords(s):                                            # a key with a round bow
    s.at(rot(z=-42)); t = np.radians(np.arange(9) * 40.); s.limb([(-27 + 17 * math.cos(a), 17 * math.sin(a), 0) for a in t], 7.2, "yellow", n=6, closed=True); rod(s, [(-9, 0), (52, 0)], 6.2, "yellow", n=6); [s.block(bx(x - 5, -l, x + 5, -2), -5, 5, "yellow", bevel=2.2, front=1) for x, l in ((30, 17), (45, 21))]; s.turned((-10, 0, 0), (1, 0, 0), [(0, 8.6), (7, 8.6)], "red", n=8); s.at()


def security(s):                                             # a padlock
    rod(s, [(-19, 0), (-19, 22), (-11, 38), (11, 38), (19, 22), (19, 0)], 5.6, "yellow", n=6, z=-1); s.block(bx(-36, -46, 36, 8, 6), -14, 13, "blue", bevel=6, front=2, round_=True); s.turned((0, -13, 11), (0, 0, 1), [(0, 9), (4, 8)], "yellow", n=10, rubs=0); s.block([(-4.6, -13), (4.6, -13), (7, -33), (-7, -33)], 11, 15, "yellow", bevel=1.4, front=0, rubs=0)


def assistant(s):                                            # the bell on a front desk, that calls for help
    s.turned((0, -42, 0), (0, 1, 0), [(0, 44), (4, 46), (10, 45), (13, 40)], "violet", n=11); s.turned((0, -28, 0), (0, 1, 0), [(0, 36), (14, 35), (32, 25), (42, 11)], "orange", n=10); s.turned((0, 13, 0), (0, 1, 0), [(0, 5), (12, 5)], "wood", n=7, bare=1.); s.egg((0, 27, 0), (11, 7, 11), "violet", 18)


def search(s):                                               # a magnifier
    t = np.radians(np.arange(11) * 360 / 11); s.turned((-10, 11, -3), (0, 0, 1), [(0, 28), (4, 26), (7, 15)], "sky", n=12, uneven=.6); s.limb([(-10 + 30 * math.cos(a), 11 + 30 * math.sin(a), 0) for a in t], 6.2, "violet", n=6, closed=True); a = unit((.72, -.69, 0)); o = A3((-10, 11, 0)); s.turned(o + a * 34, a, [(0, 5), (8, 5)], "violet", n=6); s.turned(o + a * 40, a, [(0, 6.4), (6, 8.6), (28, 8), (32, 5)], "wood", n=7, bare=1.)


def downloads(s):                                            # an arrow in an open tray
    s.block(bx(-46, -45, 46, -32, 2), -14, 14, "orange", bevel=3, front=1); [s.block(bx(x - 7, -44, x + 7, -10, 2), -14, 14, "orange", bevel=3, front=1) for x in (-39, 39)]; s.block(bx(-11, 0, 11, 46, 1), -9, 9, "green", bevel=3.4, front=1); s.block([(-30, 4), (30, 4), (3, -27), (-3, -27)], -10, 10, "green", bevel=3.6, front=1)


def cloud(s):                                                # a cloud with an arrow up
    for x, y, r in ((-28, -14, 16), (-9, 5, 23), (17, 2, 20), (34, -15, 14)): s.block(ov(x, y, r, r, 10, 370, 9), -4, 12 + r / 5, "sky", bevel=r * .34, front=1, rubs=.4)
    s.block(bx(-40, -31, 44, -12, 6), -4, 17, "sky", bevel=5, front=1); s.block(bx(-5.4, -23, 7.4, -2, 1), 15, 21, "cream", bevel=1.8, front=0); s.block([(-15, -4), (17, -4), (3, 14), (-1, 14)], 15, 21.4, "cream", bevel=2, front=0)


def people(s):                                               # two figures with heads of bare wood
    for x, y, z, k, c in ((25, 4, -12, .94, "teal"), (-19, -2, 6, 1.04, "red")): s.turned((x, y - 44 * k, z), (0, 1, 0), [(0, 21 * k), (8 * k, 23 * k), (36 * k, 15 * k), (44 * k, 8 * k)], c, n=8); s.egg((x, y + 16 * k, z), 15.4 * k, "wood", 24, bare=1., uneven=.6)


def plants(s):                                               # a sprout with two leaves in a pot
    s.limb([(0, -14, 0), (-1, 8, 0), (3, 22, 0)], (3.8, 3.2, 2.6), "green", n=5); s.turned((0, -47, 0), (0, 1, 0), [(0, 17), (27, 24)], "rust", n=8); s.turned((0, -22, 0), (0, 1, 0), [(0, 28), (9, 28.6)], "rust", n=9, minus=[cyl((0, -18, 0), 23, 20)]); s.turned((0, -20, 0), (0, 1, 0), [(0, 24), (3, 23)], "dark", n=9, rubs=0)
    for x, a, l, o in ((-1, 46, 42, (-1, 4, 2)), (1, -40, 42, (2, 15, 2))): s.at(rot(z=a), o); s.block(hull([(0, 0), (-8, 8), (-12.5, l * .42), (-9, l * .70), (0, l), (9, l * .70), (12.5, l * .42), (8, 8)]), -3, 4, "green", bevel=3, front=2)
    s.at()


def sleep(s):                                                # a crescent moon with a star
    s.block(ov(-6, -2, 44, 44, 10, 370, 15), -10, 10, "yellow", bevel=6, front=2, minus=[planes(ov(16, 11, 34, 34, 10, 370, 14), -30, 30)]); star(s, 24, 20, -5, 20, 9, "sky", 82)


def calm(s):                                                 # a water lily on its leaf
    s.turned((0, -40, 0), (0, 1, 0), [(0, 42), (5, 43), (8, 38)], "green", n=12); P = hull([(-4, 0), (4, 0), (12, 17), (9, 33), (0, 45), (-9, 33), (-12, 17)])
    for y, x, k, c in ((180, -22, 1., "pink"), (128, -26, 1., "pink"), (232, -26, 1., "pink"), (80, 34, .95, "pink"), (-80, 34, .95, "pink"), (0, -4, .1, "pink"), (44, 42, .92, "pink"), (-44, 42, .92, "pink"), (0, 50, .86, "pink")):
        if k > .2: s.at(rot(y=y) @ rot(x=abs(x)), (0, -30, 0)); s.block(P * k * 1.16, -3, 4, c, bevel=2.6, front=1)
    s.at(); s.egg((0, -10, 4), (12, 13, 12), "yellow", 20, uneven=.6)


def sports(s):                                               # a skittle and a ball
    s.turned((-14, -47, -6), (0, 1, 0), [(0, 11), (20, 18), (36, 17), (56, 9)], "cream", n=9); s.turned((-14, 4, -6), (0, 1, 0), [(0, 12), (8, 12)], "red", n=9, rubs=0); s.egg((-14, 28, -6), (12.6, 17, 12.6), "cream", 24, uneven=.6); s.egg((20, -25, 12), 22, "blue", 36, uneven=.6, rubs=.2); [peg(s, 20 + x, -25 + y, 11 + math.sqrt(484 - x * x - y * y) - 1.6, 3.5, 3, "navy", n=10, rubs=0) for x, y in ((-10, 9), (0, 12), (-3, 2))]


def work(s):                                                 # a briefcase
    rod(s, [(-17, 20), (-15, 37), (15, 37), (17, 20)], 4.4, "black"); s.block(bx(-47, -40, 47, 24, 4), -13, 12, "rust", bevel=5, front=2); s.block([(-48, 25), (48, 25), (48, 0), (8, -10), (-8, -10), (-48, 0)], 9, 15, "rust", bevel=2.6, front=1); s.block(bx(-9, -18, 9, 1, 2), 13, 19, "black", bevel=2, front=1); peg(s, 0, -8.5, 18, 4, 4, "yellow")


def gifts(s):                                                # a present with a carved bow
    s.block(bx(-36, -46, 36, 12, 1), -30, 30, "violet", bevel=3, front=1); s.block(bx(-41, 6, 41, 21, 1), -35, 35, "violet", bevel=3, front=1); s.block(bx(-7, -46.5, 7, 7), 24, 32, "yellow", bevel=1.6, front=0); s.block(bx(-7, 6, 7, 21.6), 29, 37, "yellow", bevel=1.6, front=0); s.at(rot(y=-90)); s.block(bx(-7, -46.5, 7, 7), 30, 38, "yellow", bevel=1.6, front=0); s.block(bx(-7, 6, 7, 21.6), 35, 43, "yellow", bevel=1.6, front=0); s.at()
    s.block(bx(-7, 20, 7, 23), -34, 34, "yellow", bevel=1, front=0); [rod(s, [(x * 3, 25), (x * 13, 39), (x * 27, 41), (x * 27, 28), (x * 10, 23)], 4.6, "yellow", n=5, flat=1.5) for x in (-1, 1)]; s.egg((0, 27, 2), (7.4, 7, 8), "yellow", 14)


def tasks(s):                                                # a big tick on a round board
    s.turned((0, 0, -9), (0, 0, 1), [(0, 42), (4, 45), (13, 45), (18, 41)], "cream", n=13); rod(s, [(-24, 0), (-6, -20), (26, 19)], (6.6, 7, 6.6), "green", z=12, n=5, hollow=0)


def meetings(s):                                             # a round table with four stools
    P = [(-34, -14), (30, -20), (-22, 28), (33, 22)]
    for x, z in P: s.turned((x * .88, -40, z), (0, 1, 0), [(0, 10), (15, 8.6)], "orange", n=7); s.turned((x * .88, -26, z), (0, 1, 0), [(0, 12.6), (6, 12.6)], "orange", n=9)
    s.turned((0, -40, 0), (0, 1, 0), [(0, 15), (6, 6)], "blue", n=8); s.turned((0, -36, 0), (0, 1, 0), [(0, 5.4), (42, 5.4)], "blue", n=6); s.turned((0, 4, 0), (0, 1, 0), [(0, 35), (4, 38), (10, 37)], "blue", n=12); s.turned((-12, 14, 6), (0, 1, 0), [(0, 5), (9, 6.4)], "cream", n=8); s.block(bx(6, 13, 26, 17, 1), -4, 12, "cream", bevel=1, front=0)


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job):
    """Built with room around it, then moved into the middle of its picture."""
    s = Bench(job, k=14); THINGS[job](s); im = s.picture(); a = np.asarray(im)[..., 3]; y, x = np.nonzero(a > 10); b = (x.min(), y.min(), x.max(), y.max()); assert min(b[:2]) > 0 and b[2] < im.width - 1 and b[3] < im.height - 1, f"{job}: runs off the bench"
    r = max(b[2] - b[0], b[3] - b[1]) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((b[0] + b[2]) / 2 - r, (b[1] + b[3]) / 2 - r, (b[0] + b[2]) / 2 + r, (b[1] + b[3]) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Whittled Wood", halo=dict(width=1.1, solid=.8), has=tuple(THINGS), draw=draw)

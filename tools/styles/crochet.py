"""Crochet: small stuffed things, worked in rounds from thick cotton yarn. Nothing here is a pattern laid over a shape: every stitch is a V of two twisted strands, set on the round form where it would sit,
so the bumps of the outline and the shadow between the rows come from the yarn itself.
  python3 -W ignore tools/styles/try.py crochet <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from mosaic import edt, soft, step

K = 8                                                        # points for one unit
C_ = dict(red="#CF4436", gold="#E8A534", cream="#F4E7CD", teal="#2C8A86", sky="#79B3CC", rose="#E78F8A", leaf="#75994A", brown="#7A4A33", navy="#38425F", gray="#CFC8BB", dark="#3A2A28", tan="#C98F55")
hue = lambda c: np.array([int(C_.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) ** 2.2
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
SUN = unit(np.array([-.52, -.60, .72])); W, H = 6.3, 5.0          # how wide a stitch is, and how high its row


def smooth(p, n=10, closed=False):
    """A soft line through points of any number of dimensions."""
    p = np.array(p, float); q = np.r_[p[-1:], p, p[:2]] if closed else np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(1, len(q) - 2): a, b, c, d = q[i - 1:i + 3]; t = np.linspace(0, 1, n, False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + ([] if closed else [p[-1:]]))


def even(p, gap, closed=False):
    """Points at even distances along a line, and the way it runs there."""
    p = np.r_[p, p[:1]] if closed else np.array(p, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, round(d[-1] / gap)); s = np.arange(n) * d[-1] / n if closed else np.linspace(0, d[-1], n + 1)
    at = lambda v: np.stack([np.interp(v % d[-1] if closed else np.clip(v, 0, d[-1]), d, p[:, i]) for i in range(p.shape[1])], -1); return at(s), unit(at(s + .4) - at(s - .4)), d[-1] / n


line = lambda d: np.array(max(trace(d), key=lambda q: len(q[0]))[0], float) if isinstance(d, str) else np.array(d, float)


class Work:
    """The piece on the table, seen from above: how high the yarn lies, which way it faces, its color. Places in units, W of them across."""
    def __init__(s, w=108, h=108, k=K, seed=1, pad=0):
        s.o = pad; w, h = w + 2 * pad, h + 2 * pad; s.k, s.w, s.h = k, round(w * k), round(h * k); s.z = np.full((s.h, s.w), -99., np.float32); s.n = np.zeros((s.h, s.w, 3), np.float32); s.c = np.zeros((s.h, s.w, 3), np.float32); s.wet = np.zeros((s.h, s.w), np.float32); s.g = np.random.default_rng(seed)

    # ---- yarn
    def strand(s, p, q, r, c, face=None, lift=0., ph=0., thin=.35, ply=2.1, wet=0.):
        k = s.k; x0, y0, x1, y1 = ((v + s.o) * k for v in (p[0], p[1], q[0], q[1])); R = r * k; a, b = max(0, int(min(y0, y1) - R)), min(s.h, int(max(y0, y1) + R) + 2); e, f_ = max(0, int(min(x0, x1) - R)), min(s.w, int(max(x0, x1) + R) + 2)
        if a >= b or e >= f_: return
        X = np.arange(e, f_, dtype=np.float32)[None]; Y = np.arange(a, b, dtype=np.float32)[:, None]; dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy + 1e-3; L = math.sqrt(L2); t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1); ox, oy = X - x0 - t * dx, Y - y0 - t * dy
        rad = r * (1 - thin * (2 * t - 1) ** 2); dd = (ox * ox + oy * oy) / (k * k); h = np.sqrt(np.maximum(rad * rad - dd, 0)); z = p[2] + t * (q[2] - p[2]) + h + lift * 4 * t * (1 - t); sl = (slice(a, b), slice(e, f_)); m = (dd < rad * rad) & (z > s.z[sl])
        if not m.any(): return
        t, h, rad, ox, oy = t[m], h[m], rad[m], np.broadcast_to(ox, m.shape)[m] / k, np.broadcast_to(oy, m.shape)[m] / k; ux, uy = dx / L, dy / L; side = (ux * oy - uy * ox) / rad; n = np.stack([ox / rad, oy / rad, h / rad], -1)
        if ply: long = math.dist(p, q); w = 2 * math.pi * t * long / ply + ph + 2.4 * side; g = np.sin(w); n += (.42 * np.cos(w))[:, None] * np.array([ux, uy, 0], np.float32); c = c * (.90 + .13 * g)[:, None]
        if face is not None: n = .62 * unit(n) + .60 * face
        s.z[sl][m] = z[m]; s.n[sl][m] = unit(n); s.c[sl][m] = c; s.wet[sl][m] = wet

    def stitch(s, p, a, b, n, w, h, c, deep=.42):
        """One V: across a, up b, out of the piece n. Below it lies the dark inside of the row."""
        if n[2] < -.22: return
        c = c * s.g.uniform(.93, 1.07); n = n.astype(np.float32); r = .285 * w; j = s.g.normal(0, .035 * w, 3); foot = p - b * .62 * h + n * r * .25 + j; s.strand(p - b * h * .3 - n * r, p + b * h * .3 - n * r, w * .60, c * deep, n, ply=0)
        for z in (-1, 1): s.strand(foot + a * z * .10 * w, p + a * z * .33 * w + b * .58 * h + n * r * .1 + j, r, c, n, lift=.32 * r, ph=z * 1.2 + p[0])

    # ---- pieces worked in rounds
    def rev(s, prof, c, at=(54, 54, 0), turn=0, tilt=0, deep=1., wide=1., size=1., w=W, h=H, spin=0., curve=True):
        """Turned round an axis. prof: (radius, height) from the top down; tilt: the top comes toward us; c: a color, or what gives one for a round and the angle in it (0 to 1)."""
        q = smooth(prof, 14) if curve else np.array(prof, float); q[:, 0] = np.maximum(q[:, 0], 0); p, d, g = even(q * size, h); ct, st, cz, sz = (f(math.radians(v)) for v in (tilt, turn) for f in (math.cos, math.sin)); M = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ct, st], [0, -st, ct]])
        for j, ((r, y), (dr, dy)) in enumerate(zip(p, d)):
            if r < .22 * w: r = .22 * w if j in (0, len(p) - 1) else r
            m = max(3, round(2 * math.pi * r * (1 + deep) / 2 / w)); 
            for i in range(m):
                t = 2 * math.pi * ((i + .5 * (j % 2)) / m + spin); cc, ss = math.cos(t), math.sin(t); P = M @ np.array([r * cc * wide, y, r * ss * deep]) + at; A = unit(M @ np.array([-ss * wide, 0, cc * deep])); B = -unit(M @ np.array([dr * cc * wide, dy, dr * ss * deep])); N = unit(M @ np.array([dy * cc / wide, -dr, dy * ss / deep])); u = 2 * math.pi * r * math.hypot(ss * wide, cc * deep) / m
                s.stitch(P, A, B, N, min(max(u, .72 * w), 1.25 * w), g, hue(c(j, (t / 2 / math.pi) % 1)) if callable(c) else hue(c))

    def ball(s, x, y, r, c, z=0, tall=1., **k): s.rev([(r * math.sin(t), -r * tall * math.cos(t)) for t in np.linspace(0, math.pi, 13)], c, (x, y, z), curve=False, **k)

    def disc(s, x, y, r, c, z=0, up=3., turn=0, tilt=90, **k): s.rev([(r * t, -up * math.sqrt(max(0, 1 - t ** 4))) for t in np.linspace(0, 1, 12)], c, (x, y, z), turn, tilt, curve=False, **k)

    def cord(s, d, r, c, z=0, w=W, h=H, ends=(1, 1)):
        """A stuffed tube along a line. r: how thick, or a list of it from start to end; z: a height, or a list."""
        q = smooth(d, 12) if not isinstance(d, str) else line(d); p, t, g = even(q, h); n = len(p); f_ = np.linspace(0, 1, n); lie = lambda v: np.interp(f_, np.linspace(0, 1, len(v)), v) if isinstance(v, (list, tuple)) else np.full(n, float(v)); R, Z = lie(r), lie(z); rr = R.copy(); far = np.arange(n) * g
        for e, u in zip(ends, (far, far[::-1])): R = R * np.sqrt(1 - np.clip(1 - (u + .5) / np.maximum(R, .1), 0, .97) ** 2) if e else R
        for j in range(n):
            m = max(4, round(2 * math.pi * R[j] / w)); T = np.array([t[j, 0], t[j, 1], 0]); O = np.array([-T[1], T[0], 0])
            if (j == 0 and ends[0]) or (j == n - 1 and ends[1]):                                 # the last round, drawn together
                k_ = 1 if j == 0 else -1; q0 = min(n - 1, max(0, j + k_ * max(1, round(rr[j] / g * .75)))); s.strand(np.array([*p[j], Z[j]]) + T * k_ * rr[j] * .55, np.array([*p[q0], Z[q0]]), rr[j] * .86, hue(c(j, 0)) if callable(c) else hue(c), None, thin=.1, ply=1.9); continue
            for i in range(m): a = 2 * math.pi * (i + .5 * (j % 2)) / m; N = O * math.cos(a) + np.array([0, 0, 1]) * math.sin(a); s.stitch(np.array([*p[j], Z[j]]) + N * R[j], np.cross(T, N), T, N, max(2 * math.pi * R[j] / m, .6 * w), g, hue(c(j, i / m)) if callable(c) else hue(c))

    # ---- pieces worked to and fro, with an edge
    def slab(s, d, c, up=7., z=0, lean=0., edge=None, w=W, h=H, r=None, rim=True):
        """A cushion of any outline. c: a color or what gives one at x, y; edge: the color of the round along its rim."""
        q = line(d); k = 3; o = q.min(0) - 3; e_ = np.ceil((q.max(0) - o + 3) * k).astype(int); im = Image.new("L", tuple(e_)); ImageDraw.Draw(im).polygon([tuple(v) for v in (q - o) * k], fill=255); far = edt(np.asarray(im) > 0) / k; r = r or min(1.7 * up, far.max()); hi = up * np.sqrt(1 - (1 - np.clip(far / r, 0, 1)) ** 2); hi = soft(hi, 2); gy, gx = np.gradient(hi, 1 / k)
        cs, sn = math.cos(math.radians(lean)), math.sin(math.radians(lean)); mid = (q.min(0) + q.max(0)) / 2; ro = np.linalg.norm(q.max(0) - q.min(0)) / 2; N_ = int(ro / h) + 2; M_ = int(ro / w) + 2
        for j in range(-N_, N_ + 1):
            for i in range(-M_, M_ + 1):
                u, v = (i + .5 * (j % 2)) * w, j * h; x, y = mid[0] + u * cs - v * sn, mid[1] + u * sn + v * cs; a, b = int((x - o[0]) * k), int((y - o[1]) * k)
                if not (0 <= a < e_[0] and 0 <= b < e_[1]) or far[b, a] < (.30 * w if rim else .05 * w): continue
                n = unit(np.array([-gx[b, a], -gy[b, a], 1.])); A = np.array([cs, sn, 0]); A = unit(A - n * (A @ n)); s.stitch(np.array([x, y, z + hi[b, a]]), A, np.cross(A, n) * (1 if np.cross(A, n) @ [sn, -cs, 0] > 0 else -1), n, w, h, hue(c(x, y)) if callable(c) else hue(c))
        ys, xs = np.nonzero(np.asarray(im.resize((round(e_[0] * s.k / k), round(e_[1] * s.k / k)))) > 0); Y, X = ys + round((o[1] + s.o) * s.k), xs + round((o[0] + s.o) * s.k); ok = (Y >= 0) & (X >= 0) & (Y < s.h) & (X < s.w); Y, X, ys, xs = Y[ok], X[ok], ys[ok], xs[ok]; zz = z + hi[np.minimum((ys * k / s.k).astype(int), e_[1] - 1), np.minimum((xs * k / s.k).astype(int), e_[0] - 1)] - .32 * w; low = s.z[Y, X] < zz
        s.z[Y[low], X[low]] = zz[low]; s.n[Y[low], X[low]] = (0, 0, 1); s.c[Y[low], X[low]] = .42 * (hue(c(*mid)) if callable(c) else hue(c))
        if rim: s.chain(np.r_[q, q[:1]], edge or (c if not callable(c) else "cream"), z=z + .8, w=w * .95, closed=True)

    def chain(s, d, c, z=None, w=W, closed=False, on=.25):
        """Chain stitches along a line; without z they lie on what is there."""
        q = line(d); q = q[:-1] if closed and np.allclose(q[0], q[-1]) else q; p, t, g = even(q, w * .82, closed)
        for (x, y), (a, b) in zip(p, t): n = np.array([0, 0, 1.]); s.stitch(np.array([x, y, z if z is not None else s.top(x, y) + on * w]), np.array([-b, a, 0]), np.array([a, b, 0]), n, w, g, hue(c))

    def shells(s, d, c, r=5., z=0, gap=None, out=1, closed=True):
        """A scalloped edge: fans of five strands, each with its rounded rim."""
        p, t, g = even(line(d), gap or 1.75 * r, closed)
        for (x, y), (a, b) in zip(p, t):
            o = np.array([b, -a]) * out; v = np.array([a, b]); tip = [np.array([x, y]) + r * (o * math.cos(q) * 1.05 + v * math.sin(q) * .92) for q in np.linspace(-1.35, 1.35, 6)]
            for q in tip: s.strand(np.array([x, y, z]), np.array([*q, z + .6]), .20 * r, hue(c), np.array([0, 0, 1.], np.float32), ph=x)
            for q, u in zip(tip, tip[1:]): s.strand(np.array([*q, z + .8]), np.array([*u, z + .8]), .24 * r, hue(c) * 1.04, np.array([0, 0, 1.], np.float32), ph=y)

    def top(s, x, y): v = s.z[min(max(int((y + s.o) * s.k), 0), s.h - 1), min(max(int((x + s.o) * s.k), 0), s.w - 1)]; return float(v) if v > -90 else 0.

    def yarn(s, d, c, r=.95, z=None, on=.35):
        """One loose strand, or a line of embroidery."""
        q = smooth(d, 9) if not isinstance(d, str) else line(d); p, _, g = even(q, 1.3); zz = np.array([z if z is not None else s.top(*v) for v in p], float); zz = zz if z is not None else np.convolve(np.pad(zz, 2, "edge"), np.ones(5) / 5, "valid") + on * r
        for i in range(len(p) - 1): s.strand(np.array([*p[i], zz[i]]), np.array([*p[i + 1], zz[i + 1]]), r, hue(c), None, thin=0, ph=2 * math.pi * i * g / 2.1)

    def bead(s, x, y, r, c="dark", wet=1., z=None): z = z if z is not None else s.top(x, y); s.strand(np.array([x, y, z]), np.array([x + .01, y, z]), r, hue(c), thin=0, ply=0, wet=wet)

    # ---- light
    def light(s, night=0., back=None):
        k, on = s.k, s.z > -90; z = np.where(on, s.z, -3.); bl = lambda a, r: soft(a, max(1, round(r * k)))
        dent = np.clip(bl(z, .9) - z, 0, 2) * .34 + np.clip(np.where(on, bl(z, 3.4) - z, 0), 0, 6) * .075; shut = np.zeros_like(z); f_ = np.hypot(SUN[0], SUN[1])
        for v in (1.2, 2, 3, 4.2, 5.6, 7.2, 9, 11, 13.5, 16):
            dx, dy = round(-SUN[0] / f_ * v * k), round(-SUN[1] / f_ * v * k); t = np.full_like(z, -99.); t[dy:, dx:] = s.z[:s.h - dy, :s.w - dx]; shut = np.maximum(shut, np.clip((t - z - v * SUN[2] / f_) / (.6 + .22 * v), 0, 1))
        shut = bl(shut, .5); n = s.n; d = np.clip((n @ SUN.astype(np.float32) + .28) / 1.28, 0, 1); sky = .5 - .5 * n[..., 1]; lit = (.98 * d * (1 - .72 * shut) + .26 + .16 * sky) * np.exp(-1.5 * dent); warm = np.array([1.05, 1.0, .93]) * lit[..., None] + np.array([-.02, 0, .03]) * (1 - lit[..., None])
        c = s.c * np.maximum(warm, .03) + (.055 * (1 - n[..., 2]) ** 2 * lit)[..., None] * (.35 + s.c); hw = unit(SUN + np.array([0, 0, 1.])); c += (s.wet * np.clip(n @ hw.astype(np.float32), 0, 1) ** 60 * .9)[..., None]
        g = s.g.normal(0, 1, z.shape).astype(np.float32); c = c * (1 + .07 * soft(g, 1) * (1 - s.wet))[..., None]; return np.clip(c, 0, 1) ** (1 / 2.2), on

    def picture(s):
        """With the fine fibers that stand off from cotton."""
        c, on = s.light(); a = on.astype(np.float32); z = 2; im = Image.new("RGBA", (s.w, s.h)); im = Image.fromarray(np.dstack([np.uint8(c * 255 + .5), np.uint8(a * 255)])); e = np.argwhere(on & (soft(a, 2) < .93)); hair = Image.new("RGBA", (s.w, s.h)); pen = ImageDraw.Draw(hair); gy, gx = np.gradient(soft(a, 5))
        for y, x in e[s.g.permutation(len(e))[:len(e) // 4]]:
            v = -np.array([gx[y, x], gy[y, x]]); v = v / (np.linalg.norm(v) + 1e-6); v = v + s.g.normal(0, .7, 2); l = s.k * s.g.uniform(.25, .95); b = s.g.normal(0, .5, 2); pen.line([(x - v[0] * 2, y - v[1] * 2), (x + v[0] * l * .5, y + v[1] * l * .5), (x + (v[0] + b[0]) * l, y + (v[1] + b[1]) * l)], fill=(*(int(min(255, q * 255 * 1.08 + 6)) for q in c[y, x]), 105), width=1)
        out = Image.new("RGBA", (s.w, s.h)); out.alpha_composite(hair); out.alpha_composite(im); a = np.asarray(out).copy(); q = np.asarray(hair)[..., :3]; bare = (a[..., 3] > 0) & ~on; a[bare, :3] = q[bare]; return Image.fromarray(a)


# ---- The things. s: the table; every one is worked from the back to the front.
turns = lambda *c, n=1: lambda j, t: c[j // n % len(c)]
oval = lambda x, y, a, b, n=40: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)]
def tilted(q, deg, at): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); q = np.array(q, float) - at; return np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c] + at
def cushion(x, y, X, Y, r=5): return line(f"M{x + r} {y}H{X - r}Q{X} {y} {X} {y + r}V{Y - r}Q{X} {Y} {X - r} {Y}H{x + r}Q{x} {Y} {x} {Y - r}V{y + r}Q{x} {y} {x + r} {y}Z")


def phone(s):                                                # a candlestick telephone, its receiver on the hook
    s.yarn([(26, 66), (20, 80), (28, 92), (42, 88), (50, 94)], "dark", 1.3, z=-6)
    s.rev([(4, -9), (15, -7), (24, -1), (27, 6), (25.4, 9.6), (19, 11.4), (0, 11.4)], lambda j, t: "gold" if j == 4 else "teal", (62, 89, 0), tilt=22); s.rev([(8.5, 0), (6.6, 6), (6, 24), (6.2, 48)], "teal", (62, 36, 2), tilt=6)
    s.cord([(60, 48), (46, 47), (33, 44)], 3.2, "gold", z=4, w=5); s.cord([(33, 44), (27, 38)], 3, "gold", z=3, w=5)
    s.rev([(0, -19), (6, -18), (6.4, -8), (5.8, 4), (8, 10), (12.5, 16), (13, 20), (0, 21)], lambda j, t: "gold" if 7 <= j <= 8 else "teal", (26, 45, 10), turn=6)
    s.rev([(6, 14), (8, 9), (13, 2), (18.5, -4), (18, -6), (14, -5)][::-1], lambda j, t: "gold" if j == 3 else "teal", (61, 24, 8), tilt=62, turn=-8, w=5.6, h=4.4); s.disc(60.7, 20.6, 11.6, "dark", z=11.5, up=1, turn=-8, tilt=62, w=5, h=4)


def messages(s):                                             # two cups and a string: what one says, the other hears
    cup = [(17.5, -15), (16, -4), (14.5, 8), (13.5, 14), (9, 17), (0, 17)]
    s.yarn([(37, 48), (44, 70), (30, 86), (36, 98), (56, 98), (66, 88), (71, 84)], "cream", 1.7, z=-2)
    for x, y, t, a, b in ((29, 32, -24, "red", "cream"), (78, 68, 24, "gold", "teal")):
        s.rev(cup, lambda j, t, a=a, b=b: b if j in (0, 3) else a, (x, y, 4), turn=t, tilt=34); dx, dy = tilted([(0, -8.6)], t, (0, 0))[0]; s.disc(x + dx, y + dy, 12.6, "dark", z=8, up=-.5, turn=t, tilt=34)


def camera(s):
    s.chain(smooth([(16, 42), (13, 24), (28, 11), (54, 7), (80, 11), (95, 24), (92, 42)], 10), "red", z=-3, w=5.4)
    s.slab(cushion(37, 22, 71, 46, 6), "brown", 8, z=-1); s.ball(24, 32, 6, "red", z=2, tall=.8)
    s.slab(cushion(9, 34, 99, 92, 11), lambda x, y: "cream" if y < 47.5 else "brown", 11, edge="brown"); s.disc(54, 65, 24, lambda j, t: ("navy", "navy", "sky", "cream", "gold", "gold")[min(j, 5)], z=9, up=8); s.bead(47, 57, 2.6, "cream", .4); s.ball(86, 42, 4.6, "gold", z=10)


def browser(s):                                              # a doily for a web, and she who made it
    at = lambda r, t: (54 + r * math.cos(t), 54 + r * math.sin(t)); A = [math.pi / 8 + i * math.pi / 4 for i in range(8)]
    for t in A: s.chain([at(6, t), at(45, t)], "sky", z=0, w=4.6)
    for r in (19, 32): s.chain(np.concatenate([smooth([at(r, t), at(r * .84, t + math.pi / 8), at(r, t + math.pi / 4)], 6)[:-1] for t in A]), "sky", z=.6, w=4.6, closed=True)
    ring = np.concatenate([smooth([at(47, t), at(44, t + math.pi / 8), at(47, t + math.pi / 4)], 6)[:-1] for t in A]); s.cord(np.r_[ring, ring[:2]], 3.4, "sky", z=1, w=5.4, ends=(0, 0))
    for z in (-1, 1):
        for (a, b), (c, d) in (((14, -15), (22, -7)), ((18, -5), (27, 4)), ((18, 6), (26, 17)), ((13, 14), (18, 27))): s.yarn([(54 + z * 6, 56 + b * .2), (54 + z * a, 56 + b - 4), (54 + z * c, 56 + d)], "dark", 1.9, z=6)
    s.ball(54, 61, 13.5, lambda j, t: "gold" if j in (3, 4) else "red", z=4, w=5.6, h=4.5); s.ball(54, 44, 8.6, "red", z=7, w=5.2, h=4.2)
    for x in (50.2, 57.8): s.bead(x, 43, 2.1)


def mail(s):                                                 # snail mail
    e = tilted(cushion(35, 9, 87, 45, 3), -9, (61, 27)); s.slab(e, "cream", 4, z=-4, lean=-9, edge="sky"); s.yarn(tilted([(38, 13), (50, 24), (61, 32), (72, 24), (84, 13)], -9, (61, 27)), "sky", 1.5); s.ball(61.5, 31.5, 5, "red", z=2)
    s.cord([(101, 92), (84, 89), (60, 90), (36, 89), (23, 78), (20, 62), (18, 53)], [2.5, 8, 9.5, 9.5, 9, 8.6, 8.8], "gold", z=0)
    for a, b in (((13, 50), (7, 35)), ((21, 49), (25, 34))): s.yarn([a, ((a[0] + b[0]) / 2, 42), b], "gold", 1.6, z=3); s.ball(*b, 3.7, "gold", z=3, w=4.4, h=3.6)
    s.disc(64, 65, 26, lambda j, t: "rose" if (j + t) % 2 < 1 else "red", z=2, up=13); s.bead(14.5, 56, 1.9); s.yarn([(11.5, 61), (14, 63.5), (18, 63)], "dark", .8)


def photos(s):                                               # a round picture in a scalloped frame, on its loop
    s.yarn([(49, 18), (45, 6), (54, 3), (63, 6), (59, 18)], "red", 1.7, z=0); s.shells(oval(54, 58, 41, 41), "gold", 6.2, z=-1); pic = lambda x, y: "teal" if y > 68 + 1.5 * math.sin(x / 4) else "sky"
    s.slab(oval(54, 58, 36, 36), pic, 2.5, z=0, edge="gold"); s.cord(oval(54, 58, 38, 38), 4.2, "gold", z=2, ends=(0, 0)); s.ball(74, 42, 6, "red", z=3, w=5, h=4)
    s.slab("M50 34L50 66L28 66Q42 54 50 34Z", "cream", 3, z=4, w=5.2, h=4.2); s.slab("M55 42L55 66L70 66Q64 52 55 42Z", "cream", 3, z=4, w=5.2, h=4.2); s.cord([(32, 74), (42, 78), (56, 78), (68, 73)], [3.5, 5, 5, 3.5], "brown", z=5, w=5.4, h=4.4)


def calendar(s):                                             # a leaf on a rod, a scalloped hem
    s.yarn([(18, 20), (36, 11), (54, 5), (72, 11), (90, 20)], "red", 1.6, z=0); s.shells([(88, 92), (20, 92)], "red", 6.2, z=0, gap=11.3, closed=False, out=1)
    s.slab(cushion(18, 24, 90, 93, 4), lambda x, y: "red" if y < 42 else "cream", 5, z=0, edge="red"); s.cord([(9, 21), (99, 21)], 4, "brown", z=5); s.ball(9, 21, 6.4, "gold", z=5, w=5, h=4); s.ball(99, 21, 6.4, "gold", z=5, w=5, h=4)
    s.chain([(39, 51), (69, 51), (60, 64), (53, 83)], "navy", w=7.4)


def music(s):                                                # a pair of rattles
    for x, y, t, a, b, z in ((74, 33, 33, "teal", "gold", -6), (34, 33, -33, "red", "cream", 4)):
        q = tilted([(x, y + 20), (x, y + 72)], t, (x, y)); s.cord(q, [4.6, 4, 4.2, 5.4], a, z=z); s.rev([(0, -24), (11, -21), (18.5, -9), (18.5, 5), (11, 17), (5, 22), (5, 25)], lambda j, t, a=a, b=b: b if j in (3, 4, 7) else a, (x, y, z), turn=t)


def weather(s):                                              # a mobile for a cradle: a cloud, and what it brings
    s.yarn([(50, 14), (47, 4), (55, 2), (60, 6), (56, 14)], "gold", 1.6, z=0)
    for x, y in ((25, 78), (54, 66), (83, 78)): s.yarn([(x, 50), (x + .6, 60), (x, y)], "cream" if 0 else "brown", 1.1, z=-2)
    for x, y, r in ((24, 41, 15.5), (84, 41, 15.5), (41, 29, 17.5), (66, 27, 17.5), (54, 43, 17)): s.ball(x, y, r, "sky", z=r - 15)
    for x in (25, 83): s.rev([(0, -13), (3, -9), (7.5, 0), (8.6, 6), (5.5, 12), (0, 14)], "teal", (x, 86, 2), w=5.4, h=4.4)
    for i in range(8): t = 2 * math.pi * (i + .5) / 8; s.cord([(54 + a * math.cos(t), 86 + a * math.sin(t)) for a in (9, 14, 20.5)], [4.4, 3.2, 1.5], "red", z=0, w=4.2, h=3.2, ends=(0, 1))
    s.disc(54, 86, 13, "gold", z=1, up=7, w=5.4, h=4.4)


def settings(s):                                             # a screwdriver and its screw
    q = lambda l, t, at: tilted(l, t, at); at = (31, 77); t = 33
    s.cord(q([(31, 62), (31, 14)], t, at), 4, "gray", z=0, w=5.4, ends=(0, 0)); s.slab(q([(27, 24), (25.4, 14), (26, 2), (36, 2), (36.6, 14), (35, 24)], t, at), "gray", 3.5, z=0, lean=t, w=5, h=4)
    s.rev([(0, -23), (7, -22), (7.4, -19), (6.8, -16), (11, -11), (11.6, -1), (9.6, 8), (11.4, 16), (7.5, 23), (0, 24)], lambda j, t: "gold" if j in (2, 3) else "red", (*at, 5), turn=t)
    m, t = (80, 78), 10; s.rev([(7.4, -20), (7, -14), (9.6, -11), (6.2, -7.5), (9.2, -4), (5.6, -.5), (8.2, 3), (4.8, 6.5), (6.6, 10), (3.4, 13), (0, 20)], "gray", (*m, 5), turn=t, w=5, h=3.7); c = tilted([(80, 54)], t, m)[0]; s.rev([(0, -8), (9, -6.4), (15.5, 0), (15.6, 4), (0, 5)], "gray", (*c, 7), turn=t, tilt=32); s.yarn(tilted([(70, 47.6), (80, 45), (90, 47.6)], t, m), "dark", 2.2)


def coffee(s):                                               # a cup with its croissant
    s.rev([(0, -3), (24, -2), (40, 0), (47, -3), (47, -1), (40, 4), (0, 6)], lambda j, t: "red" if 8 <= j <= 10 else "cream", (54, 84, 0), tilt=26); s.cord([(63, 48), (76, 42), (83, 52), (77, 64), (62, 69)], 4.4, "red", z=4)
    s.rev([(25.5, -19), (25, -8), (22, 6), (15, 16), (10, 18)], lambda j, t: "cream" if j == 1 else "red", (42, 58, 6), tilt=30); s.disc(42, 42.4, 21.5, lambda j, t: "cream" if (j + t) % 2 < .8 and j < 4 else "brown", z=15, up=1., tilt=30); s.yarn([(38, 30), (33, 22), (42, 15), (37, 6)], "sky", 1.8, z=8); s.yarn([(50, 28), (46, 20), (54, 13), (50, 5)], "sky", 1.8, z=8)
    q = smooth([(64, 93), (69, 83), (81, 78), (93, 82), (99, 92)], 12); n = len(q); s.cord(q, [(3 + 6.6 * math.sin(math.pi * i / (n - 1)) ** .8) * (1 + .2 * math.cos(5 * 2 * math.pi * i / (n - 1))) for i in range(n)], "tan", z=17, w=5, h=3)


def pets(s):                                                 # a dachshund in a striped sweater
    s.cord([(95, 60), (103, 52), (107, 41)], [3.8, 3.2, 2.6], "brown", z=-2, w=5)
    for x, z in ((41, -7), (90, -7), (33, 5), (83, 5)): s.cord([(x, 68), (x, 77), (x - 1, 82), (x - 5, 83.5)], [6, 5.4, 5.4, 5], "brown", z=z, w=5.4, h=4.4)
    s.cord([(27, 56), (40, 62), (62, 63.5), (84, 62), (96, 60)], [11, 12.5, 12.5, 12.8, 11], lambda j, t: ("red", "red", "cream")[j % 3] if 3 <= j <= 11 else "brown", z=0); s.cord([(34, 59), (28, 48), (25, 38)], [9.5, 8.6, 8.4], "brown", z=3, ends=(0, 1))
    s.ball(26, 35, 12, "brown", z=6); s.cord([(21, 37), (10, 40), (2, 41)], [8, 6, 5], "tan", z=8, ends=(0, 1)); s.ball(-.5, 38, 3.8, "dark", z=10, w=4, h=3.2)
    s.slab("M31 26Q41 26 42 40Q43 55 36 57Q28 56 29 43Q30 35 27 30Z", "dark", 4, z=14, w=5.4, h=4.4); s.bead(19.5, 31.5, 2.2)


THINGS = dict(phone=phone, messages=messages, camera=camera, browser=browser, mail=mail, photos=photos, calendar=calendar, music=music, weather=weather, settings=settings, coffee=coffee, pets=pets)


@lru_cache(8)
def big(job):
    """Worked on a table with room, then laid into the middle of its picture."""
    s = Work(seed=len(job), pad=14); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.z > -90); a, b, c, d = x.min(), y.min(), x.max(), y.max(); r = max(c - a, d - b) / 2 * 108 / 98; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Crochet", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)

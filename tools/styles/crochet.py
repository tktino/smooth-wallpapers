"""Crochet: small stuffed things, worked in rounds from thick cotton yarn. Nothing here is a pattern laid over a shape: every stitch is a V of two twisted strands, set on the round form where it would sit,
so the bumps of the outline and the shadow between the rows come from the yarn itself.
  python3 -W ignore tools/styles/try.py crochet <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from mosaic import edt, soft, step
import icons

K = 8                                                        # points for one unit
C_ = dict(red="#CF4436", gold="#E8A534", cream="#F4E7CD", teal="#2C8A86", sky="#79B3CC", rose="#E78F8A", leaf="#75994A", brown="#7A4A33", navy="#38425F", gray="#CFC8BB", steel="#8FB0CB", orange="#E27A3A", pea="#A9C25F", dark="#3A2A28", tan="#C98F55")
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

    def under(s, x0, y0, x1, y1):
        """How high the piece is there: what is sewn on lies on top of its stitches."""
        q = s.z[max(0, round((y0 + s.o) * s.k)):round((y1 + s.o) * s.k), max(0, round((x0 + s.o) * s.k)):round((x1 + s.o) * s.k)]; return float(np.percentile(q[q > -90], 93)) - .2

    def disc(s, x, y, r, c, z=0, up=3., turn=0, tilt=90, **k): z = s.under(x - .8 * r, y - .8 * r, x + .8 * r, y + .8 * r) if z == "on" else z; s.rev([(r * t, -up * math.sqrt(max(0, 1 - t ** 4))) for t in np.linspace(0, 1, 12)], c, (x, y, z), turn, tilt, curve=False, **k)

    def cord(s, d, r, c, z=0, w=W, h=H, ends=(1, 1)):
        """A stuffed tube along a line. r: how thick, or a list of it from start to end; z: a height, or a list."""
        q = smooth(d, 12) if not isinstance(d, str) else line(d); p, t, g = even(q, h); n = len(p); f_ = np.linspace(0, 1, n); lie = lambda v: np.interp(f_, np.linspace(0, 1, len(v)), v) if isinstance(v, (list, tuple)) else np.full(n, float(v)); R, Z = lie(r), lie(z); rr = R.copy(); far = np.arange(n) * g
        for e, u in zip(ends, (far, far[::-1])): R = R * np.sqrt(1 - np.clip(1 - (u + .5) / np.maximum(R, .1), 0, .97) ** 2) if e else R
        for j in range(n):
            m = max(4, round(2 * math.pi * R[j] / w)); T = np.array([t[j, 0], t[j, 1], 0]); O = np.array([-T[1], T[0], 0])
            if (j == 0 and ends[0]) or (j == n - 1 and ends[1]):                                 # the last round, drawn together
                if rr[j] > 6.4: s.ball(*(p[j] + t[j] * rr[j] * (.5 if j == 0 else -.5)), rr[j] * .93, c(j, 0) if callable(c) else c, z=Z[j], w=w, h=h); continue
                k_ = 1 if j == 0 else -1; q0 = min(n - 1, max(0, j + k_ * max(1, round(rr[j] / g * .75)))); s.strand(np.array([*p[j], Z[j]]) + T * k_ * rr[j] * .55, np.array([*p[q0], Z[q0]]), rr[j] * .86, hue(c(j, 0)) if callable(c) else hue(c), None, thin=.1, ply=1.9); continue
            for i in range(m): a = 2 * math.pi * (i + .5 * (j % 2)) / m; N = O * math.cos(a) + np.array([0, 0, 1]) * math.sin(a); s.stitch(np.array([*p[j], Z[j]]) + N * R[j], np.cross(T, N), T, N, max(2 * math.pi * R[j] / m, .6 * w), g, hue(c(j, i / m)) if callable(c) else hue(c))

    # ---- pieces worked to and fro, with an edge
    def slab(s, d, c, up=7., z=0, lean=0., edge=None, w=W, h=H, r=None, rim=True):
        """A cushion of any outline. c: a color or what gives one at x, y; edge: the color of the round along its rim."""
        q = line(d); z = s.under(*(.93 * q.min(0) + .07 * q.max(0)), *(.07 * q.min(0) + .93 * q.max(0))) if z == "on" else z; k = 3; o = q.min(0) - 3; e_ = np.ceil((q.max(0) - o + 3) * k).astype(int); im = Image.new("L", tuple(e_)); ImageDraw.Draw(im).polygon([tuple(v) for v in (q - o) * k], fill=255); far = edt(np.asarray(im) > 0) / k; r = r or min(1.7 * up, far.max()); hi = up * np.sqrt(1 - (1 - np.clip(far / r, 0, 1)) ** 2); hi = soft(hi, 2); gy, gx = np.gradient(hi, 1 / k)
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
    cup = [(17.5, -15), (16, -4), (14.5, 8), (13.5, 14), (9, 17), (0, 17)]; k = 1.36
    s.yarn([(39, 52), (43, 72), (30, 86), (34, 99), (54, 100), (64, 92), (70, 88)], "cream", 2.5, z=-3)
    for x, y, t, a, b in ((30, 33, -22, "red", "cream"), (79, 66, 22, "gold", "teal")):
        s.rev(cup, lambda j, t, a=a, b=b: b if j in (0, 4) else a, (x, y, 4), turn=t, tilt=34, size=k); dx, dy = tilted([(0, -8.6 * k)], t, (0, 0))[0]; s.disc(x + dx, y + dy, 12.6 * k, "dark", z=9, up=-.5, turn=t, tilt=34)


def camera(s):
    s.chain(smooth([(16, 42), (13, 24), (28, 11), (54, 7), (80, 11), (95, 24), (92, 42)], 10), "teal", z=-3, w=5.4)
    s.slab(cushion(37, 22, 71, 46, 6), "rose", 8, z=-1); s.ball(24, 32, 6, "red", z=2, tall=.8)
    s.slab(cushion(9, 34, 99, 92, 11), lambda x, y: "cream" if y < 47.5 else "rose", 11, edge="rose"); s.disc(54, 65, 24, lambda j, t: ("navy", "navy", "sky", "cream", "teal", "teal")[min(j, 5)], z=9, up=8); s.bead(47, 57, 2.6, "cream", .4); s.ball(86, 42, 4.6, "gold", z=10)


def browser(s):                                              # a doily for a web, a ladybird on it
    at = lambda r, t: (54 + r * math.cos(t), 54 + r * math.sin(t)); A = [math.pi / 8 + i * math.pi / 4 for i in range(8)]
    for t in A: s.chain([at(6, t), at(45, t)], "sky", z=0, w=4.6)
    for r in (19, 32): s.chain(np.concatenate([smooth([at(r, t), at(r * .84, t + math.pi / 8), at(r, t + math.pi / 4)], 6)[:-1] for t in A]), "sky", z=.6, w=4.6, closed=True)
    ring = np.concatenate([smooth([at(47, t), at(44, t + math.pi / 8), at(47, t + math.pi / 4)], 6)[:-1] for t in A]); s.cord(np.r_[ring, ring[:2]], 3.4, "sky", z=1, w=5.4, ends=(0, 0))
    s.ball(54, 36.5, 9, "dark", z=4, w=5.2, h=4.2); s.yarn([(50, 30), (46, 24), (42, 23)], "dark", 1.3, z=6); s.yarn([(58, 30), (62, 24), (66, 23)], "dark", 1.3, z=6)
    s.rev([(19 * math.sin(t), -13 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 10)], "red", (54, 58, 0), tilt=90, curve=False, w=5.8, h=4.6); s.yarn([(54, 40), (54, 58), (54, 76)], "dark", 1.4)
    for x, y in ((44.5, 50), (63.5, 50), (43.5, 63), (64.5, 63)): s.bead(x, y, 3.6, "dark", .15, z=s.top(x, y) - 1.4)
    for x in (50.4, 57.6): s.bead(x, 33.6, 1.7, "cream", .3)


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
    for x, y in ((25, 78), (54, 73), (83, 78)): s.yarn([(x, 50), (x + .6, 60), (x, y)], "cream" if 0 else "brown", 1.1, z=-2)
    for x, y, r in ((24, 41, 15.5), (84, 41, 15.5), (41, 29, 17.5), (66, 27, 17.5), (54, 43, 17)): s.ball(x, y, r, "sky", z=r - 15)
    for x in (25, 83): s.rev([(0, -13), (3, -9), (7.5, 0), (8.6, 6), (5.5, 12), (0, 14)], "teal", (x, 86, 2), w=5.4, h=4.4)
    for i in range(8): t = 2 * math.pi * (i + .5) / 8; s.cord([(54 + a * math.cos(t), 86 + a * math.sin(t)) for a in (9, 14, 20.5)], [4.4, 3.2, 1.5], "red", z=0, w=4.2, h=3.2, ends=(0, 1))
    s.disc(54, 86, 13, "gold", z=1, up=7, w=5.4, h=4.4)


def settings(s):                                             # a screwdriver and its screw
    q = lambda l, t, at: tilted(l, t, at); at = (31, 77); t = 33
    s.cord(q([(31, 62), (31, 14)], t, at), 4, "steel", z=0, w=5.4, ends=(0, 0)); s.slab(q([(27, 24), (25.4, 14), (26, 2), (36, 2), (36.6, 14), (35, 24)], t, at), "steel", 3.5, z=0, lean=t, w=5, h=4)
    s.rev([(0, -23), (7, -22), (7.4, -19), (6.8, -16), (11, -11), (11.6, -1), (9.6, 8), (11.4, 16), (7.5, 23), (0, 24)], lambda j, t: "gold" if j in (2, 3) else "red", (*at, 5), turn=t)
    m, t = (80, 78), 10; s.rev([(7.4, -20), (7, -14), (9.6, -11), (6.2, -7.5), (9.2, -4), (5.6, -.5), (8.2, 3), (4.8, 6.5), (6.6, 10), (3.4, 13), (0, 20)], "steel", (*m, 5), turn=t, w=5, h=3.7); c = tilted([(80, 54)], t, m)[0]; s.rev([(0, -8), (9, -6.4), (15.5, 0), (15.6, 4), (0, 5)], "steel", (*c, 7), turn=t, tilt=32); s.yarn(tilted([(70, 47.6), (80, 45), (90, 47.6)], t, m), "dark", 2.2)


def coffee(s):                                               # a cup with its croissant
    s.rev([(0, -3), (24, -2), (40, 0), (47, -3), (47, -1), (40, 4), (0, 6)], lambda j, t: "red" if 8 <= j <= 10 else "cream", (54, 84, 0), tilt=26); s.cord([(63, 48), (76, 42), (83, 52), (77, 64), (62, 69)], 4.4, "red", z=4)
    s.rev([(25.5, -19), (25, -8), (22, 6), (15, 16), (10, 18)], lambda j, t: "cream" if j == 1 else "red", (42, 58, 6), tilt=30); s.disc(42, 42.4, 21.5, lambda j, t: "cream" if (j + t) % 2 < .8 and j < 4 else "brown", z=15, up=1., tilt=30); s.yarn([(38, 30), (33, 22), (42, 15), (37, 6)], "sky", 1.8, z=8); s.yarn([(50, 28), (46, 20), (54, 13), (50, 5)], "sky", 1.8, z=8)
    for a, b, q, t in ((63, 94, 4.5, 24), (66.5, 87.5, 7, 34), (73, 82, 9.4, 58), (82, 79.6, 10.8, 90), (91, 82, 9.4, 122), (97, 87.5, 7, 146), (98, 93.5, 4.5, 170)): s.rev([(q * math.sin(v), -.62 * q * math.cos(v)) for v in np.linspace(0, math.pi, 9)], "tan" if q in (7, 10.8) else "gold", (a, b, 17), turn=t, curve=False, w=4.6, h=3.2)


def pets(s):                                                 # a dachshund in a striped sweater, head and tail up
    s.cord([(88, 60), (96, 50), (97, 38), (93, 28)], [4.6, 4, 3.4, 2.8], "brown", z=-2, w=5)
    for x, z in ((40, -8), (83, -8), (32, 5), (76, 5)): s.cord([(x, 72), (x, 84), (x - 1, 91), (x - 6, 93)], [7, 6.2, 6.2, 5.8], "brown", z=z, w=5.6, h=4.6)
    s.cord([(27, 60), (38, 67), (58, 69), (78, 67), (90, 63)], [12, 15, 15, 15.4, 12.5], lambda j, t: ("red", "red", "cream")[j % 3] if 3 <= j <= 10 else "brown", z=0); s.cord([(35, 64), (30, 50), (30, 34)], [12, 10.5, 10], lambda j, t: "red" if j == 3 else "brown", z=3, ends=(0, 1))
    s.ball(31, 27, 14.5, "brown", z=6); s.cord([(25, 28), (12, 27), (2, 24)], [9.6, 7.2, 6], "tan", z=9, ends=(0, 1)); s.ball(-1.5, 20.5, 4.6, "dark", z=11, w=4, h=3.2)
    s.slab("M37 16Q49 17 50 34Q51 51 43 53Q34 52 35 38Q36 28 32 21Z", "dark", 4.5, z=16, w=5.6, h=4.6); s.bead(23.5, 21.5, 2.7)


heart = lambda x, y, k: [(x + k * 16 * math.sin(t) ** 3 / 16, y - k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 2 * math.pi, 49)]
SMALL = dict(w=5.2, h=4.2); TINY = dict(w=4.4, h=3.5)
gores = lambda n, *c: lambda j, t: c[int(t * n + .001) % len(c)]


def maps(s):                                                 # up the winding path to the pennant
    s.cord([(56, 56), (56, 8)], 2.9, "brown", z=0, **TINY); s.slab("M58 10L96 22L58 36Z", "red", 4.5, z=1, **SMALL); s.ball(56, 6, 4.4, "gold", z=1, **TINY)
    s.rev([(0, -28), (12, -26), (28, -15), (42, 4), (47, 17), (46, 21), (0, 22)], "leaf", (54, 78, 0), tilt=12); s.chain(smooth([(24, 96), (46, 91), (74, 88), (80, 80), (60, 75), (40, 71), (40, 63), (54, 59), (56, 54)], 10), "cream", w=5.8)


def clock(s):                                                # a long case, a pendulum
    s.slab(cushion(24, 88, 84, 104, 4), "teal", 7, z=1); s.slab(cushion(31, 44, 77, 94, 3), "teal", 6, z=-1); s.slab(cushion(41, 54, 67, 88, 3), "cream", 1.5, z="on", **SMALL); s.slab("M23 48V22Q26 12 40 11Q48 10 54 1Q60 10 68 11Q82 12 85 22V48Z", "teal", 9, z=1)
    s.disc(54, 29, 17.5, lambda j, t: "gold" if j >= 3 else "cream", z="on", up=4); s.yarn([(54, 19), (54, 29), (62, 33)], "dark", 1.5); s.yarn([(54, 54), (56, 66), (57, 73)], "brown", 1.3, z=11); s.disc(57.5, 76, 8.6, "gold", z=10, up=4, **SMALL); s.ball(54, 1, 4.4, "gold", z=4, **TINY)


def video(s):                                                # a tub of popcorn
    s.rev([(29, -27), (28, -22), (25, 0), (21, 25), (0, 26)], gores(10, "red", "cream"), (54, 76, 0), tilt=10, spin=.03)
    for x, y, q, c in ((34, 44, 9.5, "cream"), (74, 44, 9.5, "cream"), (28, 33, 8.5, "gold"), (80, 33, 8.5, "cream"), (42, 32, 10, "cream"), (66, 31, 10, "gold"), (54, 41, 10.5, "cream"), (54, 24, 10, "cream"), (41, 18, 8.4, "gold"), (67, 17, 8.4, "cream"), (54, 10, 8, "cream")): s.ball(x, y, q, c, z=6 - abs(x - 54) * .2, **SMALL)


def files(s):                                                # a chest of drawers, one open
    for x in (22, 86): s.ball(x, 99, 5.6, "brown", z=0, **SMALL)
    s.slab(cushion(12, 14, 96, 97, 5), "teal", 8, z=-4)
    for x, y, t in ((38, 36, -7), (60, 33, 6)): s.slab(tilted(cushion(x - 14, y - 12, x + 14, y + 22, 2), t, (x, y)), "cream", 2, z=6, lean=t, **SMALL); s.yarn(tilted([(x - 8, y - 4), (x + 8, y - 4)], t, (x, y)), "sky", 1.2); s.yarn(tilted([(x - 8, y + 3), (x + 5, y + 3)], t, (x, y)), "sky", 1.2)
    for y, z, g in ((19, 5, 0), (45, 14, 5), (73, 5, 0)):
        if y != 19: s.slab(cushion(20 - g, y, 88 + g, y + 20 + g, 4), "gold", 5, z=z); s.ball(54, y + 10 + g / 2, 4.8, "red", z=z + 6, **TINY)


def store(s):                                                # a cart with a parasol
    s.cord([(86, 62), (98, 56), (107, 55)], 3, "brown", z=0, **TINY); s.cord([(48, 66), (48, 20)], 2.8, "brown", z=-2, **TINY)
    for x, y, c in ((24, 55, "red"), (37, 54, "gold"), (60, 54, "leaf"), (73, 55, "red"), (30, 47, "gold"), (67, 47, "gold")): s.ball(x, y, 7.4, c, z=2, **SMALL)
    s.slab(cushion(12, 58, 88, 82, 4), "teal", 8, z=2); s.chain([(16, 70), (84, 70)], "cream", w=5.6)
    for x in (30, 70): s.disc(x, 90, 14, lambda j, t: "red" if j < 1 else "gold" if j < 3 else "brown", z=8, up=5, **SMALL)
    s.rev([(0, -24), (14, -21), (30, -10), (43, 8)], gores(12, "red", "cream"), (48, 27, 6), deep=.6, spin=.02); s.ball(48, 2, 4, "gold", z=6, **TINY)
    for i in range(7): x = 9 + 13 * i; s.disc(x, 36 + 2.4 * math.cos((i - 3) / 3 * 1.4), 6.8, "cream" if i % 2 else "red", z=8 + 9 * math.cos((i - 3) / 3 * 1.3), up=2.5, **TINY)


def notes(s):                                                # ink and a feather
    s.slab(smooth([(43, 66), (40, 44), (54, 20), (88, -2), (96, 0), (93, 22), (78, 46), (54, 64)], 9), lambda x, y: "sky" if x + y > 56 else "cream", 4, z=-2, lean=38); s.yarn([(38, 78), (46, 62), (64, 34), (90, 4)], "cream", 1.8)
    s.rev([(11, -20), (12.5, -17), (11, -13), (12, -9), (24, -2), (29, 10), (27, 19), (0, 21)], lambda j, t: "gold" if j == 0 else "red", (38, 86, 4), tilt=24); s.disc(38, 68.6, 9.4, "dark", z=12, up=.5, tilt=24, **SMALL); s.slab(cushion(24, 84, 52, 98, 3), "cream", 1.5, z=30, **SMALL)


def calculator(s):                                           # counting with balls of yarn
    for x in (16, 92): s.cord([(x, 100), (x, 14)], 5, "red", z=0, ends=(1, 1)); s.ball(x, 9, 7, "gold", z=1, **SMALL)
    s.cord([(12, 18), (96, 18)], 4.6, "red", z=2); s.cord([(8, 98), (100, 98)], 5.4, "red", z=2)
    for y, n, m, c in ((35, 1, 3, "gold"), (56, 3, 1, "teal"), (77, 2, 2, "sky")):
        s.yarn([(18, y), (54, y), (90, y)], "brown", 1.4, z=0)
        for i in range(n): s.ball(29 + 16 * i, y, 8.8, c, z=2, **SMALL)
        for i in range(m): s.ball(80 - 16 * i, y, 8.8, c, z=2, **SMALL)


def games(s):                                                # a skittle and its ball
    s.rev([(0, -50), (8, -48), (12, -39), (9.5, -28), (9, -20), (14, -4), (20, 16), (20, 32), (14, 46), (0, 47)], lambda j, t: "red" if j in (6, 7, 9) else "cream", (35, 54, 0), turn=-6); s.ball(77, 73, 27, "teal", z=6)
    for x, y in ((63, 57), (72, 51), (74, 62)): s.bead(x, y, 3.3, "dark", .1, z=s.top(x, y) - 1.6)


def health(s):                                               # the doctor's bag
    s.cord([(36, 34), (38, 16), (54, 11), (70, 16), (72, 34)], 4, "gold", z=0, **SMALL); s.slab("M22 34Q54 24 86 34Q100 60 100 86Q100 96 90 96H18Q8 96 8 86Q8 60 22 34Z", "teal", 12, z=0); s.cord([(17, 38), (54, 31), (91, 38)], 4.6, "gold", z=8, **SMALL)
    s.disc(54, 67, 21, "cream", z="on", up=4); s.slab(heart(54, 67, 15), "red", 6, z="on", **SMALL)


def contacts(s):                                             # everybody on one hand
    F_ = ((19, 34, -14, "red", "cream"), (37, 20, -5, "gold", "tan"), (56, 15, 2, "sky", "cream"), (75, 23, 9, "rose", "brown"), (97, 55, 38, "leaf", "tan"))
    for x, y, t, c, f_ in F_:
        a = tilted([(x, y), (x, y + (34 if x in (19, 97) else 46))], t, (x, y)); s.cord(a, 8.4, c, z=0, ends=(1, 0), **SMALL); s.ball(x, y - 1, 9.6, lambda j, t, c=c, f_=f_: c if j < 2 else f_, z=3, turn=t, **TINY)
        for z in (-1, 1): q = tilted([(x + z * 3.2, y + .5)], t, (x, y))[0]; s.bead(*q, 1.5)
    s.slab("M20 60Q48 48 80 58L84 66Q88 74 78 84L74 94H30L26 84Q20 74 20 60Z", "teal", 9, z=6); s.slab(cushion(27, 88, 77, 105, 5), "gold", 8, z=9)


def wallet(s):                                               # a purse that snaps shut
    s.slab("M20 42Q54 32 88 42Q106 66 97 86Q90 100 54 100Q18 100 11 86Q2 66 20 42Z", lambda x, y: "cream" if 70 < y < 77 else "red", 14, z=0, edge="red"); s.cord([(15, 48), (22, 38), (54, 31), (86, 38), (93, 48)], 4.6, "gold", z=8, **SMALL); s.ball(47, 21, 7.6, "gold", z=8, **SMALL); s.ball(61, 21, 7.6, "gold", z=8, **SMALL)


def bank(s):                                                 # savings in a sock
    s.disc(50, 12, 15, lambda j, t: "gold" if j != 2 else "orange", z=-4, up=5, **SMALL)
    s.slab("M30 20H70V58Q72 66 88 70Q104 76 101 90Q98 102 80 102Q58 102 42 94Q28 86 30 66Z", lambda x, y: "gold" if x > 85 or (x < 45 and y > 74) else "red" if int((y - 34 + max(0, x - 66) * .3) // 9.6) % 2 == 0 else "cream", 11, z=0, edge="red"); s.slab(cushion(25, 18, 75, 35, 6), "teal", 9, z=3)


def shopping(s):                                             # a basket from the market
    s.cord([(18, 64), (22, 30), (54, 10), (86, 30), (90, 64)], 4, "gold", z=-4, **SMALL); s.cord([(66, 62), (76, 40), (84, 26)], [9.5, 9.5, 8.5], lambda j, t: "tan" if j % 3 else "gold", z=0)
    for x, y, t in ((32, 42, -16), (47, 38, 0)):
        s.rev([(3, -16), (7, -13), (6.6, 0), (4, 22), (0, 24)], "orange", (x, y + 8, 5), turn=t, **SMALL)
        for q in (-1, 0, 1): a = tilted([(x, y - 5), (x + q * 6, y - 20)], t, (x, y + 8)); s.cord(a, [2.4, 3.4], "leaf", z=4, **TINY)
    s.rev([(40, -18), (40, -13), (37, 0), (30, 19), (0, 21)], lambda j, t: "red" if j == 1 else "gold", (54, 80, 0), tilt=16)


def food(s):                                                 # a doughnut, one bite gone
    a = np.linspace(-.12, 2 * math.pi - 1.02, 30); s.cord([(54 + 30 * math.cos(t), 54 + 30 * math.sin(t)) for t in a], 19, lambda j, t: "rose" if .10 + .035 * math.sin(j * 1.9) < t < .42 + .03 * math.cos(j * 2.3) else "tan", z=0)
    for i, (t, q, v) in enumerate(((.5, 28, 0), (1.0, 34, 2), (1.5, 25, 1), (2.0, 33, .4), (2.5, 26, 2.4), (3.0, 34, 1.4), (3.5, 27, .2), (4.0, 33, 1.9), (4.5, 27, .9), (5.0, 32, 2.6))): x, y = 54 + q * math.cos(t), 54 + q * math.sin(t); s.yarn([(x - 3.4 * math.cos(v), y - 3.4 * math.sin(v)), (x, y), (x + 3.4 * math.cos(v), y + 3.4 * math.sin(v))], ("cream", "teal", "gold", "red")[i % 4], 1.7)


def flights(s):                                              # an airship
    for a in ("M82 38Q92 12 106 12L102 40Z", "M82 46Q92 72 106 72L102 44Z"): s.slab(a, "red", 4, z=-4, **SMALL)
    s.rev([(24.5 * math.sin(t) ** .85, -49 * math.cos(t)) for t in np.linspace(0, math.pi, 15)], gores(10, "sky", "cream"), (52, 42, 0), turn=-90, spin=.04, curve=False); s.slab("M86 38Q100 34 106 42Q100 50 86 46Z", "red", 3, z=14, **SMALL)
    for a, b in ((36, 38), (68, 66)): s.yarn([(a, 60), (b, 76)], "brown", 1.4, z=0)
    s.slab("M30 74H74Q74 92 62 92H42Q30 92 30 74Z", "gold", 7, z=2, **SMALL)
    for x in (42, 52, 62): s.disc(x, 80, 3.6, "navy", z="on", up=1, **TINY)


def travel(s):                                               # a small round caravan
    s.cord([(14, 80), (4, 82), (-2, 80)], 2.8, "brown", z=0, **TINY); s.slab("M10 74V48Q10 18 42 18H72Q102 18 102 52V74Q102 84 92 84H20Q10 84 10 74Z", lambda x, y: "cream" if y < 56 else "red", 11, z=0, edge="red")
    s.slab(cushion(22, 32, 54, 52, 6), "sky", 2, z="on", edge="gold", **SMALL); s.slab("M68 80V42Q68 32 78 32Q88 32 88 42V80Z", "teal", 2.5, z="on", edge="gold", **SMALL); s.bead(83, 60, 2, "gold", .5); s.disc(44, 86, 15, lambda j, t: "cream" if j < 2 else "navy", z=9, up=5, **SMALL)


def car(s):                                                  # home with a tree
    s.rev([(0, -31), (6, -24), (11, -12), (9, -11), (16, 1), (13, 2), (21, 15), (0, 17)], "leaf", (82, 35, -2)); s.ball(82, 3, 4.4, "gold", z=0, **TINY)
    s.slab("M4 70V58Q4 49 13 48L26 46L34 26Q36 20 44 20H56Q63 20 63 28V48H98Q104 48 104 55V74Q104 80 98 80H10Q4 80 4 74Z", "red", 10, z=2); s.slab("M36 44L41 30Q42 27 46 27H53Q56 27 56 30V44Z", "sky", 2, z="on", **SMALL); s.ball(8, 60, 4.6, "gold", z=8, **TINY)
    for x in (28, 82): s.disc(x, 83, 14.5, lambda j, t: "cream" if j < 2 else "navy", z=10, up=5, **SMALL)


def train(s):                                                # out of the tunnel
    s.slab("M2 98V66Q4 8 54 6Q104 8 106 66V98Z", "leaf", 13, z=-6); s.slab("M22 98V56Q22 26 54 26Q86 26 86 56V98Z", "dark", 1.5, z=8.4); s.chain(smooth([(20, 96), (20, 58), (28, 36), (54, 25), (80, 36), (88, 58), (88, 96)], 9), "cream", z=10, w=7.6)
    s.slab("M32 90V54Q32 36 54 36Q76 36 76 54V90Q76 96 70 96H38Q32 96 32 90Z", "red", 11, z=12); s.slab(cushion(39, 46, 69, 62, 5), "sky", 2, z="on", edge="cream", **SMALL)
    for x in (41, 67): s.ball(x, 79, 5.4, "gold", z=22, **TINY)
    s.cord([(12, 101), (96, 101)], 4, "brown", z=8, **SMALL)


def fitness(s):                                              # a dumbbell
    s.cord([(28, 76), (80, 32)], 5.6, "steel", z=0)
    for q, z in ((-1, 0), (1, 0)):
        x, y = 54 + q * 28.5, 54 - q * 24; s.rev([(0, -9), (22, -9), (25.5, -6), (25.5, 6), (22, 9), (0, 9)], "red", (x, y, z), turn=50, tilt=-14 * q); x, y = 54 + q * 41, 54 - q * 34.5; s.rev([(0, -7), (14, -7), (17, -4), (17, 4), (14, 7), (0, 7)], "gold", (x, y, z), turn=50, tilt=-14 * q)


def news(s):                                                 # hear, hear
    s.cord([(40, 64), (34, 84), (44, 92), (54, 84), (56, 68)], 4.4, "gold", z=-3, **SMALL)
    s.rev([(33, -40), (31, -36), (24, -20), (16, 2), (11, 22), (10, 31), (13, 34), (12, 40), (0, 41)], lambda j, t: "cream" if j in (0, 1) else "gold" if j >= 14 else "red", (56, 50, 0), turn=66, tilt=24); a = tilted([(56, 17)], 66, (56, 50))[0]; s.disc(*a, 25, "dark", z=8, up=-2, turn=66, tilt=24)
    for a, b in (((95, 16), (104, 6)), ((101, 34), (114, 32)), ((98, 53), (108, 61))): s.cord([a, b], [2.6, 3.2], "sky", z=0, **TINY)


def books(s):                                                # spectacles on a closed book
    t = -10; at = (54, 56); f_ = lambda q: tilted(q, t, at); s.cord(f_([(74, 96), (75, 106), (72, 113)]), [3, 4], "gold", z=-2, **TINY); s.slab(f_(cushion(16, 16, 94, 102, 4)), "teal", 6, z=-8, lean=t); s.slab(f_(cushion(18, 13, 91, 98, 3)), "cream", 5, z=-3, lean=t); s.slab(f_(cushion(14, 8, 88, 94, 5)), "teal", 6, z=2, lean=t); s.chain(f_([(24, 12), (24, 90)]), "gold", w=5.6)
    for x in (42, 70): s.disc(*f_([(x, 50)])[0], 11, "sky", z="on", up=1.4, **SMALL); s.chain(f_(oval(x, 50, 12, 12)), "red", w=5.4, closed=True, on=.5)
    s.yarn(f_([(53, 48), (56, 45), (59, 48)]), "red", 2)


def recorder(s):                                             # it says again what it heard
    s.yarn([(54, 6), (54, -4)], "gold", 2, z=0); s.cord(oval(54, 52, 42, 45)[:-1] + oval(54, 52, 42, 45)[:1], 4, "gold", z=-6, ends=(0, 0), **SMALL); s.cord([(58, 74), (64, 94), (68, 112)], [8, 6.5, 4.5], "sky", z=-1); s.cord([(54, 74), (56, 92), (57, 106)], [7, 6, 4.5], "gold", z=2)
    s.rev([(0, -30), (12, -26), (18, -10), (17, 8), (10, 24), (0, 29)], "red", (54, 58, 4), turn=-10); s.ball(48, 27, 15.5, "red", z=8); s.disc(42, 28, 8.4, "cream", z="on", up=3, **SMALL); s.bead(42, 26.5, 2.5); s.cord([(35, 27), (27, 29), (26, 38)], [6.4, 5.6, 2.6], "dark", z=12, ends=(0, 1), **TINY)
    s.slab("M56 40Q74 44 74 64Q74 80 66 92Q54 78 52 62Q51 48 56 40Z", lambda x, y: "gold" if y < 56 else "teal", 6, z=20, lean=-12, **SMALL)
    for x in (47, 60): s.cord([(x, 86), (x, 97)], 3, "brown", z=8, **TINY)


def podcasts(s):                                             # a chair that listens
    for x in (22, 86): s.ball(x, 100, 5.4, "brown", z=4, **SMALL)
    s.slab("M24 78V34Q24 14 54 14Q84 14 84 34V78Z", "rose", 11, z=-6); s.slab(cushion(24, 62, 84, 82, 8), "gold", 9, z=6); s.slab(cushion(22, 78, 86, 98, 5), "rose", 8, z=3)
    for a, b in ((4, 27), (81, 104)): s.slab(cushion(a, 52, b, 99, 11), "rose", 10, z=8)
    s.cord([(22, 38), (24, 14), (54, 2), (84, 14), (86, 38)], 4, "teal", z=2, ends=(0, 0), **SMALL)
    for x in (23, 85): s.ball(x, 38, 11, "teal", z=6, tall=1.15, wide=.8, **SMALL)


def radio(s):
    for x in (26, 82): s.ball(x, 100, 5.4, "brown", z=0, **SMALL)
    s.slab("M16 98V50Q16 6 54 6Q92 6 92 50V98Z", "orange", 11, z=0); s.disc(54, 41, 23, "cream", z="on", up=4)
    for x, q in ((42, 14), (54, 20), (66, 14)): s.cord([(x, 41 - q), (x, 41 + q)], 2.6, "orange", z=18, **TINY)
    s.slab(cushion(28, 70, 80, 81, 3), "cream", 1.5, z="on", **SMALL); s.yarn([(62, 69), (62, 82)], "red", 1.6); s.ball(34, 90, 5.4, "teal", z=11, **TINY); s.ball(74, 90, 5.4, "teal", z=11, **TINY)


def tv(s):                                                   # an old set, its test picture
    for a, b in (((50, 24), (30, 2)), ((58, 24), (80, 0))): s.cord([a, b], 2.4, "brown", z=-3, **TINY); s.ball(*b, 4.6, "gold", z=-2, **TINY)
    for a, b in (((26, 84), (18, 105)), ((82, 84), (90, 105))): s.cord([a, b], [4.4, 3.4], "brown", z=0, **SMALL)
    s.slab(cushion(4, 22, 104, 88, 12), "teal", 11, z=0); s.slab(cushion(14, 32, 76, 78, 10), lambda x, y: ("cream", "gold", "sky", "leaf", "rose", "red", "navy")[int(np.clip((x - 15) / 8.7, 0, 6))], 4, z="on", edge="cream")
    for y in (42, 58): s.ball(90, y, 6, "red", z=10, **SMALL)


def translate(s):                                            # the same shirt in two languages
    s.yarn([(-2, 12), (26, 20), (54, 22), (82, 20), (110, 12)], "brown", 1.7, z=-1)
    for x, y, c, e in ((26, 58, "red", "cream"), (82, 58, "sky", "navy")):
        s.slab([(x - 9, y - 38), (x - 5, y - 32), (x + 5, y - 32), (x + 9, y - 38), (x + 27, y - 26), (x + 21, y - 10), (x + 16, y - 13), (x + 16, y + 34), (x - 16, y + 34), (x - 16, y - 13), (x - 21, y - 10), (x - 27, y - 26)], c, 6, z=0, w=5.8, h=4.6)
        for z in (-1, 1): s.cord([(x + z * 12, y - 45), (x + z * 12, y - 33)], 2.6, "gold", z=8, **TINY)
        for l in (([(-9, 18), (0, -12), (9, 18)], [(-6, 8), (6, 8)]) if x < 54 else ([(0, -15), (1, -9)], [(-11, -6), (11, -6)], [(7, -5), (2, 8), (-10, 20)], [(-7, -5), (-1, 8), (11, 20)])): s.yarn(np.concatenate([np.linspace(a, b, 8)[:-1] for a, b in zip(l, l[1:])] + [np.array([l[-1]])]) + (x, y + 4), e, 2.1, on=.5)


def school(s):                                               # the lesson begins
    t = 16; at = (54, 54); f_ = lambda *q: tilted(q, t, at); s.cord(f_((54, 40), (54, 6)), [4.6, 5.6, 6.6, 5.4], "red", z=0); s.ball(*f_((54, 2))[0], 6.6, "teal", z=0, **SMALL); s.ball(*f_((54, 101))[0], 8.6, "teal", z=-4, **SMALL)
    s.rev([(0, -30), (12, -28), (19, -18), (22, 2), (28, 18), (37, 27), (38, 32), (34, 34)], lambda j, t: "orange" if j in (2, 10) else "gold", (*f_((54, 66))[0], 0), turn=t)
    for q, l in ((-1, ((8, 58), (2, 66), (6, 76))), (1, ((98, 72), (105, 78), (104, 88)))): s.cord(f_(*l), 2.6, "sky", z=0, **TINY)


def drawing(s):                                              # crayons in a cup
    for x, y, t, c, z in ((36, 40, -15, "sky", -4), (49, 32, -5, "gold", 2), (62, 34, 5, "leaf", -2), (74, 42, 15, "orange", 3)): s.rev([(0, -30), (3, -29), (4.4, -24), (8.6, -14), (8.6, 0), (8.6, 34)], lambda j, t, c=c: "cream" if j == 4 else c, (x, y, z), turn=t, **SMALL)
    s.rev([(27, -22), (26.6, -16), (25.6, 0), (24, 20), (20, 24), (0, 25)], lambda j, t: "cream" if j in (3, 5) else "red", (54, 82, 6), tilt=8)


def recipes(s):                                              # the cook's hat, the spoon
    s.cord([(94, 102), (84, 76), (76, 54)], [4.4, 3.8, 3.8], "tan", z=16, **SMALL); s.rev([(9 * math.sin(t), -13 * math.cos(t)) for t in np.linspace(0, math.pi, 9)], "tan", (71, 42, 20), turn=-20, deep=.5, curve=False, **SMALL)
    for x, y, q in ((26, 40, 18), (80, 40, 18), (42, 26, 19), (64, 25, 19), (53, 42, 19)): s.ball(x, y, q, "cream", z=q - 22)
    s.rev([(27, -20), (28, 0), (29, 19), (0, 20)], lambda j, t: "red" if j in (5, 6) else "cream", (53, 78, -4))


def tickets(s):                                              # one ride, please
    s.cord([(54, 84), (54, 30)], 3.8, "gold", z=-3, **SMALL)
    for x in (18, 90): s.cord([(x, 86), (x, 36)], 3, "gold", z=-2, **TINY)
    s.rev([(42, -6), (45, -2), (45, 6), (40, 9), (0, 10)], lambda j, t: "gold" if j == 1 else "teal", (54, 92, 0), tilt=14, deep=.7); s.rev([(0, -8), (42, -6)], "teal", (54, 92, 0), tilt=14, deep=.7)
    s.cord([(38, 66), (52, 68), (66, 66)], [8.4, 8, 8.4], "cream", z=8, **SMALL); s.cord([(66, 64), (72, 54), (75, 47)], [7, 5.6, 5], "cream", z=9, **SMALL); s.cord([(74, 47), (82, 51), (87, 56)], [5.4, 4.6, 4], "cream", z=10, **TINY)
    for a, b, c in (((40, 70), (32, 78), (34, 87)), ((44, 72), (45, 80), (40, 88)), ((64, 70), (74, 76), (72, 86)), ((61, 72), (62, 80), (66, 88))): s.cord([a, b, c], [4, 3.2, 3], "cream", z=9, **TINY)
    s.cord([(32, 64), (25, 70), (25, 80)], [3, 3.6, 2], "red", z=8, **TINY); s.yarn([(65, 60), (68, 50), (73, 42)], "red", 2.4, z=17); s.bead(78, 47.5, 1.6); s.slab(cushion(45, 57, 59, 68, 4), "red", 2.5, z=15, **TINY)
    s.rev([(0, -24), (10, -20), (28, -9), (48, 5)], gores(14, "red", "cream"), (54, 26, 4), deep=.6, spin=.02); s.ball(54, -1, 5, "gold", z=4, **TINY)
    for i in range(8): s.disc(8.5 + 13 * i, 33 + 2.6 * math.cos((i - 3.5) / 3.5 * 1.4), 6.8, "gold", z=8 + 10 * math.cos((i - 3.5) / 3.5 * 1.3), up=2.5, **TINY)


def flashlight(s):                                           # light in the dark
    for q in (-1, 1): s.slab([(54 + q * 10, 21), (54 + q * 48, 8), (54 + q * 48, 36), (54 + q * 10, 25)], "gold", 3, z=-6, **SMALL)
    s.rev([(0, -8), (22, -7), (34, 2), (38, 10), (0, 11)], "leaf", (54, 95, 0)); s.rev([(13, -32), (15, -10), (19, 14), (22, 30), (0, 31)], lambda j, t: ("red", "cream")[j // 3 % 2], (54, 66, 6)); s.rev([(0, -3), (17, -3), (18.5, 0), (17, 3), (0, 3)], "navy", (54, 34, 6))
    s.rev([(9.6, -9), (9.6, 9)], "gold", (54, 23, 6), **SMALL); s.rev([(0, -10), (6, -7), (15, 3), (0, 5)], "red", (54, 10, 6), **SMALL); s.ball(54, -1, 3.8, "gold", z=6, **TINY)


def compass(s):                                              # a compass in its case, the lid up
    s.slab(oval(54, 22, 37, 20), "gold", 7, z=-8); s.slab(oval(54, 24, 29, 13), "teal", 1.5, z="on", **SMALL); s.cord([(38, 41), (70, 41)], 4.4, "brown", z=4, **SMALL); s.disc(54, 72, 36, lambda j, t: "gold" if j >= 6 else "red" if j == 5 else "cream", z=0, up=7)
    s.slab(tilted([(54, 48), (62, 72), (46, 72)], 32, (54, 72)), "red", 3.5, z=11, lean=32, **TINY); s.slab(tilted([(54, 96), (46, 72), (62, 72)], 32, (54, 72)), "navy", 3.5, z=11, lean=32, **TINY); s.ball(54, 72, 4, "gold", z=15, **TINY)


def scanner(s):                                              # milk, and its bars
    s.slab("M70 44L88 32V88L78 102Z", "sky", 4, z=-6); s.slab("M22 42L34 20H76L84 42Z", "sky", 6, z=0); s.slab(cushion(32, 6, 78, 21, 3), "red", 5, z=2, **SMALL); s.slab(cushion(20, 40, 80, 104, 4), lambda x, y: "sky" if y < 55 else "cream", 8, z=1, edge="sky")
    for x, q in ((30, 1.6), (36.5, 2.7), (43.5, 1.4), (49.5, 2.7), (56.5, 1.6), (62.5, 1.4), (69.5, 2.7)): s.yarn([(x, 66), (x, 80), (x, 94)], "navy", q, z=12.6)


def passwords(s):                                            # a little chest, three knots over its lock
    s.slab(cushion(8, 50, 100, 98, 5), "red", 11, z=0); s.slab("M6 54V42Q8 12 54 12Q100 12 102 42V54Z", "red", 14, z=3); s.cord([(7, 54), (101, 54)], 4, "gold", z=17, **SMALL)
    for x in (22, 86): s.cord([(x, 22 if x == 22 else 22), (x, 96)], 3.8, "gold", z=[13, 18, 17, 13, 12], ends=(1, 1), **SMALL)
    s.slab("M42 52H66V66Q66 78 54 80Q42 78 42 66Z", "gold", 5, z=20, **SMALL); s.bead(54, 62, 3.8, "dark", .1, z=25.5); s.cord([(54, 63), (54, 72)], 1.9, "dark", z=26, **TINY)
    for x in (39, 54, 69): s.ball(x, 34, 5.8, "cream", z=19, **TINY)


def security(s):                                             # a safe
    for x in (22, 86): s.ball(x, 100, 6.4, "navy", z=0, **SMALL)
    s.slab(cushion(6, 8, 102, 98, 9), "steel", 11, z=0); s.slab(cushion(18, 19, 91, 87, 5), "steel", 5, z="on", edge="navy")
    for y in (34, 72): s.cord([(14, y - 6), (14, y + 6)], 4, "navy", z=12, **SMALL)
    s.disc(37, 38, 10.5, lambda j, t: "navy" if j < 1 else "cream", z="on", up=4, **SMALL)
    for t in (20, 110): c, d = 21 * math.cos(math.radians(t)), 21 * math.sin(math.radians(t)); s.cord([(62 - c, 60 - d), (62 + c, 60 + d)], 3.8, "gold", z=22, **TINY); s.ball(62 - c, 60 - d, 5.6, "red", z=22, **TINY); s.ball(62 + c, 60 + d, 5.6, "red", z=22, **TINY)
    s.ball(62, 60, 7.6, "gold", z=23, **SMALL)


def assistant(s):                                            # rub it, and somebody helps
    s.cord([(76, 74), (94, 66), (102, 76), (92, 86), (76, 86)], 3.6, "gold", z=-2, **SMALL); s.cord([(34, 84), (18, 78), (8, 62)], [9, 6, 4.4], "gold", z=2, **SMALL)
    s.rev([(0, -17), (7, -15), (10, -11), (24, -5), (29, 3), (20, 12), (9, 16), (9, 18), (19, 23), (0, 24)], lambda j, t: "red" if j in (5, 6) else "gold", (54, 80, 4), wide=1.05); s.ball(54, 60, 5.4, "red", z=4, **TINY)
    for x, y, q in ((8, 51, 6), (14, 40, 8.5), (27, 29, 12), (45, 22, 15), (66, 22, 16), (84, 26, 12), (55, 9, 12), (74, 9, 10)): s.ball(x, y, q, "sky", z=q - 12, **(SMALL if q < 11 else {}))


def search(s):                                               # looking far
    for a in ((22, 104), (54, 106), (86, 104)): s.cord([(54, 50), a], [3.6, 3], "tan", z=-4 if a[0] != 54 else 3, **TINY)
    s.rev([(0, -52), (15, -52), (17, -49), (15, -45), (14.6, -16), (12, -15), (11.6, 14), (9.4, 15), (9, 38), (11, 41), (0, 42)], lambda j, t: "gold" if j in (3, 4, 10, 16, 22) else "red" if j < 11 else "teal", (52, 38, 6), turn=62, tilt=10); a = tilted([(52, -14)], 62, (52, 38))[0]; s.disc(a[0] + .5, a[1] - .5, 12, "sky", z=15, up=2, turn=62, tilt=12, **SMALL); s.ball(54, 52, 7, "gold", z=4, **SMALL)


def downloads(s):                                            # it falls, and is kept
    s.cord([(40, 100), (40, 78), (42, 58)], [8.5, 6, 6], "brown", z=-6)
    for x, y, q in ((22, 42, 18), (62, 40, 18), (42, 22, 22), (42, 50, 17)): s.ball(x, y, q, "leaf", z=q - 20)
    for x, y in ((26, 32), (48, 20), (40, 46), (64, 38)): s.ball(x, y, 6, "red", z=s.top(x, y) - 1.5, **TINY)
    s.ball(86, 60, 8, "red", z=4, **SMALL); s.yarn([(86, 53), (88, 48)], "brown", 1.4, z=5)
    s.ball(80, 83, 7.4, "red", z=-2, **SMALL); s.ball(94, 84, 7.4, "red", z=-2, **SMALL); s.rev([(20, -11), (19.6, -6), (16, 10), (0, 12)], lambda j, t: "gold" if j else "orange", (86, 95, 3), tilt=12, **SMALL)


def cloud(s):                                                # an open boll of cotton
    s.cord([(54, 72), (52, 90), (44, 108)], [4.6, 3.8, 4.2], "brown", z=-8, **SMALL); s.slab(smooth([(50, 92), (66, 80), (90, 80), (102, 90), (84, 101), (64, 101), (50, 92)], 8), "leaf", 4, z=-3, **SMALL); s.yarn([(52, 93), (74, 91), (96, 90)], "cream", 1.1)
    for a in ([(54, 78), (30, 74), (14, 58)], [(54, 78), (78, 74), (94, 58)], [(54, 78), (44, 78), (36, 68)], [(54, 78), (64, 78), (72, 68)]): s.cord(a, [6.5, 6, 2.4], "brown", z=8, **SMALL)
    for x, y, q in ((26, 45, 20), (82, 45, 20), (42, 24, 20), (67, 24, 20), (54, 50, 22)): s.ball(x, y, q, "cream", z=q - 21)


def home(s):                                                 # a box to nest in
    s.cord([(0, 98), (40, 101), (110, 92)], [4, 5, 3.6], "brown", z=-2, **SMALL); s.slab(smooth([(84, 94), (92, 80), (106, 76), (104, 90), (92, 97), (84, 94)], 7), "leaf", 3, z=2, **SMALL)
    s.slab("M24 44L54 14L84 44V96H24Z", "gold", 10, z=0); s.disc(54, 56, 16, lambda j, t: "dark" if j < 3 else "cream", z="on", up=2.5, **SMALL); s.cord([(54, 82), (54, 84)], 3.4, "red", z=17, **TINY); s.ball(54, 81, 4.6, "red", z=15, **TINY)
    s.cord([(12, 49), (54, 9)], 6.8, "red", z=8); s.cord([(96, 49), (54, 9)], 6.8, "red", z=8)


def people(s):                                               # three in a pod
    t = -30; at = (54, 56); f_ = lambda *q: tilted(smooth(q, 9), t, at); s.slab(f_((0, 52), (20, 34), (54, 27), (88, 34), (108, 52), (90, 76), (54, 86), (18, 76), (0, 52)), "leaf", 6, z=-8, lean=t)
    for x, y, q in ((25, 53, 15.5), (54, 50, 18), (83, 53, 15.5)):
        a = tilted([(x, y)], t, at)[0]; s.ball(*a, q, "pea", z=2)
        for z in (-1, 1): s.bead(*tilted([(x + z * q * .32, y - 1)], t, at)[0], 1.9)
        s.yarn(tilted([(x - 3, y + 5), (x, y + 7), (x + 3, y + 5)], t, at), "dark", .9)
    s.cord(f_((-1, 52), (14, 70), (34, 79), (54, 82), (74, 79), (94, 70), (109, 52)), [2.6, 7, 9.5, 10, 9.5, 7, 2.6], "leaf", z=12); s.cord(f_((108, 52), (118, 46), (117, 36), (110, 38)), [2.6, 2], "leaf", z=0, **TINY)


def plants(s):                                               # a sunflower
    s.cord([(54, 84), (55, 60), (54, 40)], 3.8, "leaf", z=-6, **SMALL)
    for q in ([(54, 76), (66, 60), (86, 58), (82, 72), (66, 80), (54, 76)], [(54, 72), (42, 58), (24, 56), (27, 70), (42, 77), (54, 72)]): s.slab(smooth(q, 7), "leaf", 4, z=-2, **SMALL)
    for i in range(13): t = 2 * math.pi * i / 13; s.cord([(54 + a * math.cos(t), 30 + a * math.sin(t)) for a in (13, 22, 31)], [4.6, 6.4, 3], "gold", z=-1 + (i % 2) * 2, **SMALL)
    s.disc(54, 30, 16.5, lambda j, t: "brown" if j < 3 else "orange", z=3, up=7, **SMALL); s.rev([(25, -14), (26, -11), (25, -6), (21, -4), (17, 14), (0, 15)], lambda j, t: "cream" if j == 1 else "red", (54, 92, 6), tilt=10)


def sleep(s):                                                # a blanket of granny squares
    for x in (12, 96): s.cord([(x, 100), (x, 14)], 5, "teal", z=-4); s.ball(x, 9, 7.4, "gold", z=-3, **SMALL)
    s.slab("M14 70V28Q30 10 54 10Q78 10 94 28V70Z", "teal", 6, z=-9); s.slab(cushion(24, 26, 84, 54, 9), "cream", 9, z=-1)
    def q(x, y): i, j = int((x - 9) // 18), int((y - 48) // 17); a = max(abs((x - 9) % 18 - 9), abs((y - 48) % 17 - 8.5)); return ("red", "gold", "sky", "rose")[(i + 2 * j) % 4] if a > 4.2 else ("cream", "teal", "red", "cream")[(i + 2 * j) % 4]
    s.slab(cushion(9, 47, 99, 97, 6), q, 9, z=6, edge="cream", w=4.5, h=4.2); s.shells([(98, 98), (10, 98)], "cream", 5.4, z=6, gap=11, closed=False)


def calm(s):                                                 # nothing to do
    for x, t in ((10, -4), (98, 4)): s.cord(tilted([(x, 100), (x, 12)], t, (x, 100)), 5, "teal", z=0); s.ball(*tilted([(x, 8)], t, (x, 100))[0], 7, "gold", z=1, **SMALL)
    for y in (0, 7, 14): s.yarn([(8, 34), (24, 42 + y)], "brown", 1.3, z=4); s.yarn([(100, 34), (84, 42 + y)], "brown", 1.3, z=4)
    s.slab(smooth([(20, 40), (36, 52), (54, 56), (72, 52), (88, 40), (86, 62), (72, 80), (54, 85), (36, 80), (22, 62), (20, 40)], 6), lambda x, y: ("red", "cream", "gold")[int((x + 200) // 9.4) % 3], 9, z=0, edge="red"); s.slab(tilted(cushion(23, 34, 45, 52, 6), 24, (34, 43)), "sky", 7, z=2, lean=24, **SMALL); s.rev([(0, -3), (42, -2), (50, 3), (0, 6)], "leaf", (54, 101, -2), deep=.4)


def sports(s):                                               # the match
    R_ = 48; s.ball(54, 54, R_, "cream", z=-30); f_ = lambda az, po: np.array([math.sin(po) * math.sin(az), -math.sin(po) * math.cos(az), math.cos(po)]); at = lambda v, q=1.: np.array([54, 54, -30]) + v * R_ * q
    s.disc(54, 54, 14.5, "navy", z=16, up=3.4)
    for i in range(5):
        a = 2 * math.pi * i / 5; v = f_(a, 1.12); p = at(v); s.disc(p[0], p[1], 14.5, "navy", z=p[2] - 1.5, up=3.4, turn=math.degrees(a), tilt=90 - math.degrees(1.12)); s.chain([at(f_(a, u))[:2] for u in np.linspace(.32, .80, 6)], "navy", w=4.6)
        for z in (-1, 1): b = a + math.pi / 5; s.chain([at(f_(a + z * .22 + (b - a - .22) * z * u, .88 + .02 * u))[:2] for u in np.linspace(0, 1, 5)], "navy", w=4.6)


def work(s):                                                 # off to work
    s.cord([(38, 34), (38, 20), (46, 14), (62, 14), (70, 20), (70, 34)], 4.2, "red", z=-2, **SMALL); s.slab(cushion(4, 30, 104, 94, 9), "gold", 11, z=0); s.slab("M8 32H100V50Q80 66 54 66Q28 66 8 50Z", "orange", 6, z=9)
    for x in (30, 78): s.slab(cushion(x - 6, 50, x + 6, 70, 3), "cream", 4, z="on", **TINY); s.ball(x, 64, 3.2, "red", z=24, **TINY)


def gifts(s):                                                # tulips with a bow
    for x, y, c, z in ((28, 26, "red", 0), (80, 26, "rose", 0), (54, 16, "gold", 4)):
        s.cord([(x, y + 12), (54 + (x - 54) * .3, 72)], 3, "leaf", z=-6, **TINY); s.rev([(0, -15), (4, -13), (10, -7), (13.5, 3), (10, 13), (0, 16)], c, (x, y, z), **SMALL)
        for q in (-1, 0, 1): s.cord([(x + q * 8, y - 2), (x + q * 9.5, y - 17 - (q == 0) * 1)], [6, 2.8], c, z=z + 6 + (q == 0) * 3, **TINY)
    for q in ([(46, 74), (30, 62), (18, 46), (34, 48), (48, 62)], [(62, 74), (78, 62), (90, 46), (74, 48), (60, 62)]): s.slab(smooth(q + q[:1], 7), "leaf", 4, z=-3, **SMALL)
    s.slab("M26 56Q40 62 54 56Q68 62 82 56L66 104H42Z", "sky", 9, z=2, edge="cream")
    for q in (-1, 1): s.slab(smooth([(54, 78), (54 + q * 10, 68), (54 + q * 24, 67), (54 + q * 25, 84), (54 + q * 11, 86), (54, 78)], 7), "red", 5, z=11, **SMALL); s.cord([(54, 80), (54 + q * 10, 92), (54 + q * 14, 102)], [3.4, 4], "red", z=11, **TINY)
    s.ball(54, 78, 5.6, "red", z=14, **TINY)


def tasks(s):                                                # still to finish
    x, y, R_ = 40, 40, 34; s.bead(x, y, R_ - 1.2, "#C06A68", 0, z=0); g = np.random.default_rng(3)
    for a, n in ((-35, 9), (40, 9), (5, 8), (75, 6)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); lift = R_ + {-35: -1.4, 40: -.6, 5: .2, 75: 1}[a]
        for i in range(n):
            u = (i - (n - 1) / 2) * 4.1 + {-35: 0, 40: 6, 5: -12, 75: 12}[a]; ro = math.sqrt(max(R_ * R_ - u * u, 1)); T = np.linspace(-.02, math.pi + .02, 22); P = [(ro * math.cos(t), u + 3 * math.sin(t), ro * math.sin(t)) for t in T]
            for q, (b, c) in enumerate(zip(P, P[1:])): f_ = lambda v: np.array([x + (v[0] * ca - v[1] * sa) * lift / R_, y + (v[0] * sa + v[1] * ca) * lift / R_, v[2] * lift / R_]); s.strand(f_(b), f_(c), 2.15, hue("rose") * g.uniform(.95, 1.04), None, thin=0, ph=q * 2.6)
    s.yarn([(66, 62), (80, 58), (92, 54), (98, 64), (92, 72)], "rose", 2.1, z=4); s.cord([(8, 94), (62, 20), (84, -8)], [4.6, 3.4, 3], "teal", z=36, **SMALL); s.cord([(84, -8), (91, -12), (94, -5), (89, 0)], [3, 2.4], "teal", z=36, **TINY)
    t = 10; at = (76, 86); s.slab(tilted(cushion(52, 62, 100, 110, 3), t, at), lambda a, b: (lambda q: ("gold", "red", "cream", "teal")[min(3, int(max(abs(q[0] - at[0]), abs(q[1] - at[1])) // 6))])(tilted([(a, b)], -t, at)[0]), 4, z=6, lean=t, edge="teal", w=5.2, h=4.4)


def meetings(s):                                             # room for everybody at the fire
    for a, b in (((4, 60), (22, 82)), ((104, 60), (86, 82))): s.cord([a, b], 8.4, "tan", z=0); s.disc(*b, 8, lambda j, t: "cream" if j % 2 == 0 else "orange", z=8, up=1.5, **SMALL)
    for a, b in (((34, 84), (72, 70)), ((74, 84), (36, 70))): s.cord([a, b], 5.4, "brown", z=2, **SMALL)
    s.slab(smooth([(54, 0), (66, 20), (72, 34), (78, 30), (82, 50), (76, 70), (54, 78), (32, 70), (26, 50), (32, 34), (38, 40), (42, 20), (54, 0)], 6), "red", 8, z=4); s.slab(smooth([(55, 26), (64, 42), (68, 56), (62, 70), (54, 73), (45, 70), (40, 56), (46, 44), (55, 26)], 6), "gold", 6, z=14, **SMALL)
    s.cord([(18, 98), (90, 98)], 9.6, "tan", z=10); s.disc(90, 98, 9, lambda j, t: "cream" if j % 2 == 0 else "orange", z=19, up=1.5, **SMALL)


THINGS = {j: globals()[j] for j in icons.JOBS}


@lru_cache(8)
def big(job):
    """Worked on a table with room, then laid into the middle of its picture."""
    s = Work(seed=len(job), pad=14); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.z > -90); a, b, c, d = x.min(), y.min(), x.max(), y.max(); r = max(c - a, d - b) / 2 * 108 / 98; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Crochet", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)

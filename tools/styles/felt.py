"""Felt: things sewn by hand from thick wool felt. Every piece has a height at each point (the cut edge, the seam, the swelling of what it is stuffed with), and one soft light falls on all of them.
A thing is a list of pieces, from the back to the front:
  felt(path, color, up=, st=, ...)   a piece of felt; up says how far it is stuffed, 0 is a flat sheet; st is the color of its blanket stitch
  yarn(path, color, w=)              a twisted thread that lies free; run= and back= sew it as single stitches
  button(x, y, r, color, thread)     bead(x, y, r, color)
  put(pieces, turn=, at=, move=, size=)  moves them together
Paths are written on 108 by 108 units."""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from drawing import fill

K = 8                                                        # points for one unit
LIGHT = np.array([-.46, -.60, .655]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
W = dict(red="#C5383A", coral="#E0705A", orange="#E3833B", mustard="#E2A52F", cream="#F3E6CD", leaf="#8FAE4C", green="#54854A", pine="#2F5F4C", teal="#2E8F8A", petrol="#245F74", blue="#4C84B9", sky="#9FC8D8",
         plum="#7C4069", pink="#E59CAA", brown="#77492F", tan="#CB9C6C", wood="#D3A46A", gray="#8E929C", dark="#3B3745", skin="#EBB593", white="#FBF6EA", brass="#D9A441", steel="#C9CED6")
rgb = lambda c: np.array([int(W.get(c, c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def soft(a, r):
    """Blur: the mean of 2 r + 1 points, twice, both ways."""
    r = int(round(r))
    if r < 1: return a.astype(np.float32)
    for _ in range(2):
        for x in (0, 1):
            q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); n = 2 * r + 1
            a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])).astype(np.float32) / n
    return a


def far(m, most):
    """How far each point inside m is from the outside, in points, up to most."""
    g = np.where(m, 1e4, 0).astype(np.float32)
    for i in range(1, len(g)): g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(len(g) - 2, -1, -1): g[i] = np.minimum(g[i], g[i + 1] + 1)
    g = np.minimum(g, most) ** 2; out = g.copy()
    for k in range(1, min(int(most) + 1, m.shape[1])): out[:, k:] = np.minimum(out[:, k:], g[:, :-k] + k * k); out[:, :-k] = np.minimum(out[:, :-k], g[:, k:] + k * k)
    return np.sqrt(out)


@lru_cache(None)
def wool(n=1400):
    """Pressed wool: many short bent fibers over each other, and larger soft clouds. Around 0, about 1 wide."""
    g = np.random.default_rng(7); im = Image.new("L", (n, n), 128); d = ImageDraw.Draw(im)
    for x, y, t, l, b, v in zip(*(g.random((6, 110000)) * np.array([[n], [n], [6.283], [1], [1], [1]]))):
        l = 7 + 17 * l; b = (b - .5) * 2.2; p = [(x + l * s * math.cos(t + b * s), y + l * s * math.sin(t + b * s)) for s in (0, .33, .66, 1)]; d.line(p, fill=int(62 + 132 * v), width=1)
    a = np.asarray(im, np.float32) / 255; a = np.pad(a, 60, "wrap"); fine, wide = soft(a, 1) - soft(a, 6), soft(a, 7) - soft(a, 28); out = .85 * fine / fine.std() + .75 * wide / wide.std()
    return out[60:-60, 60:-60]


@lru_cache(None)
def clouds(n=1400):
    g = np.random.default_rng(3); a = np.pad(g.random((n, n)).astype(np.float32), 200, "wrap"); a = soft(a, 46); return ((a - a.mean()) / a.std())[200:-200, 200:-200]


def tile(t, y0, x0, h, w, shift):
    n = len(t); return t[np.ix_((np.arange(y0, y0 + h) + shift * 311) % n, (np.arange(x0, x0 + w) + shift * 173) % n)]


# ---- pieces -------------------------------------------------------------------------------------------------------------
ONE = np.eye(3)
felt = lambda d, c, up=9, st=None, **k: dict(of="felt", d=d, c=c, up=up, st=st, **k)
yarn = lambda d, c, w=1.8, **k: dict(of="yarn", d=d, c=c, w=w, **k)
button = lambda x, y, r, c, th="cream", holes=4, **k: dict(of="button", x=x, y=y, r=r, c=c, th=th, holes=holes, **k)
bead = lambda x, y, r, c, **k: dict(of="bead", x=x, y=y, r=r, c=c, **k)
disc = lambda x, y, r: f"M{x - r} {y}A{r} {r} 0 1 1 {x + r} {y}A{r} {r} 0 1 1 {x - r} {y}Z"
egg = lambda x, y, a, b: f"M{x - a} {y}A{a} {b} 0 1 1 {x + a} {y}A{a} {b} 0 1 1 {x - a} {y}Z"
box = lambda x, y, X, Y, r=2: f"M{x + r} {y}H{X - r}A{r} {r} 0 0 1 {X} {y + r}V{Y - r}A{r} {r} 0 0 1 {X - r} {Y}H{x + r}A{r} {r} 0 0 1 {x} {Y - r}V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z"


def put(l, turn=0, at=(0, 0), move=(0, 0), size=1, flip=False, by=None):
    """Turned and sized around at, then moved; or by any matrix."""
    t = math.radians(turn); c, s = math.cos(t) * size, math.sin(t) * size; f_ = -1 if flip else 1; M = np.array([[c * f_, -s, at[0] + move[0]], [s * f_, c, at[1] + move[1]], [0, 0, 1]]) @ np.array([[1, 0, -at[0]], [0, 1, -at[1]], [0, 0, 1]])
    if by is not None: M = np.array(by, float)
    return [{**p, "A": M @ p.get("A", ONE)} for p in l]


class Cloth:
    """What is sewn lies on this: a picture with its cover, k points to a unit."""
    def __init__(s, w, h, k=K, ground=None):
        s.w, s.h, s.k = int(w), int(h), k; s.c = np.zeros((s.h, s.w, 3), np.float32); s.a = np.zeros((s.h, s.w), np.float32); s.n = 0
        if ground is not None: s.c[:] = ground; s.a[:] = 1

    def room(s, x0, y0, x1, y1, more):
        return max(0, int(x0 - more)), max(0, int(y0 - more)), min(s.w, int(x1 + more) + 1), min(s.h, int(y1 + more) + 1)

    def shade(s, h, base, shine=0., deep=1.):
        """Light on a height, given in units. Wool drinks light: no gloss, but a pale bloom where the surface turns away."""
        gy, gx = np.gradient(h, 1 / s.k); l = np.sqrt(gx * gx + gy * gy + 1); nx, ny, nz = -gx / l, -gy / l, 1 / l; v = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
        t = (np.maximum(v, -.35) + .35) / 1.35; t = t / ((LIGHT[2] + .35) / 1.35); q = (1 - deep) + deep * (.34 + .66 * t); warm = np.stack([q ** .94, q, q ** 1.07], -1) if base.ndim > 1 else q[..., None] ** np.array([.92, 1, 1.09])
        c = base * warm; bloom = (1 - nz) ** 1.6 * np.clip(v + .25, 0, 1); c = c + (1 - c) * (.26 * bloom)[..., None] * (1 if not shine else .3)
        if shine: hv = LIGHT + np.array([0, 0, 1]); hv = hv / np.linalg.norm(hv); g = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 42; c = c + (1 - c) * (shine * g)[..., None]
        return c

    def fall(s, m, box_, high, dark=.46):
        """The shadow of a piece on what already lies there."""
        x0, y0, x1, y1 = box_; k = s.k; dx, dy, r = high * .42 * k, high * .56 * k, max(1, high * .30 * k); q = Image.fromarray((m * 255).astype(np.uint8)).transform((m.shape[1], m.shape[0]), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BILINEAR)
        q = soft(np.asarray(q, np.float32) / 255, r); near = soft(m, max(1, .55 * k)); d = np.maximum(q * dark, near * .42)[..., None]; s.c[y0:y1, x0:x1] *= 1 - d * np.array([.92, 1, .96])

    def over(s, box_, c, a):
        x0, y0, x1, y1 = box_; a = np.clip(a, 0, 1); old = s.a[y0:y1, x0:x1]; new = a + old * (1 - a); q = a[..., None]
        s.c[y0:y1, x0:x1] = np.where(new[..., None] > 1e-4, (np.clip(c, 0, 1) * q + s.c[y0:y1, x0:x1] * (old * (1 - a))[..., None]) / np.maximum(new, 1e-4)[..., None], 0); s.a[y0:y1, x0:x1] = new

    # ---- felt
    def felt(s, p):
        k, A = s.k, p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2]))); ways = [(np.c_[np.array(q, float), np.ones(len(q))] @ A[:2].T * k, cl) for q, cl in trace(p["d"])]; al = np.concatenate([q for q, _ in ways]); s.n += 1; g = np.random.default_rng(s.n * 7 + 1)
        b = s.room(*al.min(0), *al.max(0), 5 * k + 16 * k * (s.a.max() > 0)); x0, y0, x1, y1 = b; w, h = x1 - x0, y1 - y0
        if w < 3 or h < 3: return
        im = Image.new("L", (w * 2, h * 2)); dr = ImageDraw.Draw(im); ways.sort(key=lambda q: -np.ptp(q[0][:, 0]) * np.ptp(q[0][:, 1]))
        for i, (q, _) in enumerate(ways): dr.polygon([((x - x0) * 2, (y - y0) * 2) for x, y in q], fill=0 if i and p.get("hole") else 255)
        m = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255; smooth = p.get("smooth")
        if not smooth: m = np.clip((soft(m, p.get("melt", .5) * k * z) - .5) * 2.2 + .5, 0, 1)
        tex = tile(wool(), y0, x0, h, w, s.n); cl = tile(clouds(), y0, x0, h, w, s.n)
        rag = m if smooth else np.clip((soft(m, .28 * k) - .5 + .13 * tex) * 2.4 + .5, 0, 1) * step(0, .06, soft(m, .28 * k)); rag = np.where(soft(m, .6 * k) > .985, 1, rag)
        v = 3; ms = m[::v, ::v] > .5; most = 60 * z * k / v; ds = far(ms, min(most, max(ms.shape))) * v / k
        d = np.asarray(Image.fromarray(ds).resize((ms.shape[1] * v, ms.shape[0] * v), Image.BICUBIC), np.float32)[:h, :w]; d = np.maximum(soft(d, .5 * k), 0); d = d * (soft(m, 1) > .02)
        up, rim, thick = p["up"] * z, p.get("rim", 3.6 if p["up"] else 0) * z, p.get("thick", 1.5); top = max(float(d.max()) - rim, .1); R = min(top, p.get("round", 17) * z)
        H = thick * np.sqrt(np.clip(1 - (1 - np.clip(d / 1.1, 0, 1)) ** 2, 0, 1))
        if up:
            u = np.clip((d - rim) / R, 0, 1); sw = up * min(1, (top / (9 * z)) ** .5) * np.sqrt(np.clip(1 - (1 - u) ** 2.2, 0, 1)); sw = soft(soft(sw, .7 * k * z), min(1.5, top * .14) * k); H = H + sw - .75 * np.exp(-((d - rim) / (.95 * z)) ** 2) * (1 if p.get("st") or p.get("seam") else .4)
            H = H + .20 * cl * np.clip(u * 1.5, 0, 1)
        else: H = H + .10 * cl
        for q in p.get("cuts", ()):                         # quilted lines: path, how deep, how wide
            c_ = Image.new("L", (w, h)); e = ImageDraw.Draw(c_)
            for r, closed in trace(q[0]): r = np.c_[np.array(r, float), np.ones(len(r))] @ A[:2].T * k; e.line([(x - x0, y - y0) for x, y in r], fill=255, width=max(1, int(q[2] * z * k)), joint="curve")
            t = np.asarray(c_, np.float32) / 255; H = H - q[1] * z * (soft(t, .9 * q[2] * z * k) * 1.4 + .5 * soft(t, 2.6 * z * k))
        base = rgb(p["c"])
        if smooth: c = s.shade(H + .02 * tex, base * (1 + .05 * cl[..., None]), shine=p.get("shine", .16)); a = m
        else: c = s.shade(H + .030 * tex, np.clip(base * (1 + (.058 * tex + .034 * cl)[..., None]) + .012 * tex[..., None], 0, 1)); a = rag
        c = c * (1 - .30 * np.exp(-(d / .55) ** 2) * (1 - .0))[..., None] if not smooth else c
        s.fall(m, b, p.get("high", 1.6 + .32 * up)); s.over(b, c, a)
        if not smooth and p.get("fuzz", 1):                 # single hairs that stand off the cut edge
            hair = Image.new("L", (w, h)); e = ImageDraw.Draw(hair)
            for q, closed in ways:
                q = even(q, .55 * k); t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t = t / np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.c_[t[:, 1], -t[:, 0]] * turnway(q)
                for (x, y), (nx, ny), r in zip(q, n, g.random((len(q), 4))):
                    if r[0] < .62: l = (.5 + 1.5 * r[1] ** 2) * k; b_ = (r[2] - .5) * 2.4; X, Y = nx - ny * b_, ny + nx * b_; e.line([(x - x0 - nx * k * .3, y - y0 - ny * k * .3), (x - x0 + X * l * .6, y - y0 + Y * l * .6), (x - x0 + (X - ny * .5) * l, y - y0 + (Y + nx * .5) * l)], fill=int(70 + 80 * r[3]), width=1)
            s.over(b, np.broadcast_to(np.clip(base * .92 + .06, 0, 1), (h, w, 3)), np.asarray(hair, np.float32) / 255)
        if p.get("st"):
            for q, closed in ways[:1] if p.get("hole") else ways: s.blanket(q, p["st"], p.get("pitch", 6.6) * max(z, .62), p.get("leg", 4.4) * max(z, .7), p.get("tw", 1.55) * max(z, .72), g, (d, x0, y0))

    def blanket(s, q, c, pitch, leg, w, g, felt_):
        k = s.k; q = even(q, .5 * k); n_ = np.exp(-(np.arange(-5, 6) / 3.) ** 2); n_ /= n_.sum(); q = np.stack([np.convolve(np.r_[q[-5:, i], q[:, i], q[:5, i]], n_, "valid") for i in (0, 1)], -1)
        t = np.roll(q, -3, 0) - np.roll(q, 3, 0); t = t / np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = -np.c_[t[:, 1], -t[:, 0]] * turnway(q); long = len(q) * .5; m = max(4, round(long / pitch)); e = q + n * .55 * k
        s.strand(np.r_[e, e[:1]], w * .92, c)
        for i in range(m):
            j = int((i + .5 + .16 * (g.random() - .5)) * len(q) / m) % len(q); l = leg * (1 + .16 * (g.random() - .5)) * k; b = (g.random() - .5) * .16; v = n[j] + t[j] * b; p0, p1 = q[j] + n[j] * .3 * k, q[j] + v * l
            D, x0, y0 = felt_; x, y = int(p1[0] - x0), int(p1[1] - y0)
            if not (0 <= y < D.shape[0] and 0 <= x < D.shape[1]) or D[y, x] < leg * .42: continue
            s.dent(p1, w * .8); s.strand(np.linspace(p0, p1, 6), w, c)

    def dent(s, p, r):
        """Where a thread goes into the felt."""
        k = s.k; x0, y0, x1, y1 = b = s.room(p[0], p[1], p[0], p[1], 2.2 * r * k)
        if x1 <= x0 or y1 <= y0: return
        ys, xs = np.mgrid[y0:y1, x0:x1]; e = np.exp(-((xs - p[0]) ** 2 + (ys - p[1]) ** 2) / (r * k * .95) ** 2); s.c[y0:y1, x0:x1] *= (1 - .42 * e)[..., None]

    # ---- thread
    def strand(s, q, w, c, twist=1.):
        """A twisted thread along points."""
        k = s.k; q = np.asarray(q, float); r = w * k / 2; x0, y0, x1, y1 = b = s.room(*q.min(0), *q.max(0), r + 2.2 * k)
        if x1 - x0 < 2 or y1 - y0 < 2: return
        D = np.full((y1 - y0, x1 - x0), 1e6, np.float32); O = np.zeros_like(D); L_ = np.zeros_like(D); NX, NY = np.zeros_like(D), np.zeros_like(D); at = 0.
        for a, e in zip(q, q[1:]):
            v = e - a; l = math.hypot(*v)
            if l < 1e-6: continue
            X0, Y0, X1, Y1 = max(x0, int(min(a[0], e[0]) - r - 2)), max(y0, int(min(a[1], e[1]) - r - 2)), min(x1, int(max(a[0], e[0]) + r + 3)), min(y1, int(max(a[1], e[1]) + r + 3))
            if X1 > X0 and Y1 > Y0:
                ys, xs = np.mgrid[Y0:Y1, X0:X1]; px, py = xs - a[0], ys - a[1]; t = np.clip((px * v[0] + py * v[1]) / l / l, 0, 1); dx, dy = px - t * v[0], py - t * v[1]; d = np.hypot(dx, dy); i = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); n = d < D[i]
                o = (v[0] * dy - v[1] * dx) / l
                for G_, val in ((D, d), (O, o), (L_, at + t * l), (NX, dx), (NY, dy)): G_[i][n] = val[n] if val.shape else val
            at += l
        u = np.clip(D / r, 0, 1); a = np.clip(r - D + .5, 0, 1); z = np.sqrt(np.clip(1.02 - u * u, .02, 1)); nx, ny = NX / r, NY / r; v = nx * LIGHT[0] + ny * LIGHT[1] + z * LIGHT[2]; t = .40 + .74 * np.clip(v + .12, 0, 1)
        t = t * (1 - .20 * twist * (.5 - .5 * np.cos(L_ / (r * 1.25) * math.pi + O / r * 1.9))); s.fall(a, b, .55 * w, .5); s.over(b, np.clip(rgb(c) * t[..., None] ** np.array([.93, 1, 1.06]) * 1.06, 0, 1), a)

    def yarn(s, p):
        k, A = s.k, p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2])))
        for q, closed in trace(p["d"]):
            q = np.array(q + q[:1] if closed else q, float); q = np.c_[q, np.ones(len(q))] @ A[:2].T * k; sew = p.get("run") or p.get("back")
            if p.get("into"): s.dent(q[0], p["w"] * z * .9); s.dent(q[-1], p["w"] * z * .9)
            if not sew: s.strand(even(q, .6 * k, False), p["w"] * z, p["c"], p.get("twist", 1)); continue
            q = even(q, .25 * k, False); n = max(1, round(len(q) * .25 / (sew * z))); gap = .36 if p.get("run") else .07
            for i in range(n):
                u, v = int((i + gap / 2) / n * (len(q) - 1)), int((i + 1 - gap / 2) / n * (len(q) - 1)); s.dent(q[u], p["w"] * z * .8); s.dent(q[v], p["w"] * z * .8); s.strand(q[u:v + 1:2] if v - u > 3 else q[u:v + 1], p["w"] * z, p["c"])

    # ---- button and bead
    def round_(s, p, more):
        k, A = s.k, p.get("A", ONE); B = A @ np.array([[p["r"], 0, p["x"]], [0, p["r"], p["y"]], [0, 0, 1]]); c = B[:2, 2] * k; e = np.sqrt((B[:2, :2] ** 2).sum(1)) * k; b = s.room(*(c - e), *(c + e), more * k); ys, xs = np.mgrid[b[1]:b[3], b[0]:b[2]]; I = np.linalg.inv(B)
        X = I[0, 0] * xs / k + I[0, 1] * ys / k + I[0, 2]; Y = I[1, 0] * xs / k + I[1, 1] * ys / k + I[1, 2]; r = np.hypot(X, Y); R = math.sqrt(abs(np.linalg.det(B[:2, :2]))); return b, X, Y, r, R, B

    def button(s, p):
        b, X, Y, r, R, B = s.round_(p, 6); k = s.k; a = np.clip((1 - r) * R * k + .5, 0, 1); high = 1.5 + .10 * R; H = high * np.sqrt(np.clip(1 - np.clip((r - .80) / .20, 0, 1) ** 2, 0, 1)) - .55 * high * (1 - step(.58, .76, r)) * .7
        c = s.shade(soft(H, 1), np.broadcast_to(rgb(p["c"]), (*H.shape, 3)), shine=.34, deep=.8); o = .27 if p["holes"] == 4 else .25; at = [(-o, -o), (o, -o), (o, o), (-o, o)] if p["holes"] == 4 else [(-o, 0), (o, 0)]
        for x, y in at: q = np.clip((np.hypot(X - x, Y - y) - .125) * R * k + .5, 0, 1); c = c * (.30 + .70 * q)[..., None]
        s.fall(a, b, high * 1.15); s.over(b, c, a); to = lambda x, y: B[:2] @ np.array([x, y, 1]) * k
        for u, v in (((0, 2), (1, 3)) if p["holes"] == 4 else ((0, 1),)): s.strand(np.linspace(to(*at[u]), to(*at[v]), 5), max(.8, R * .17), p["th"])

    def bead(s, p):
        b, X, Y, r, R, B = s.round_(p, 5); a = np.clip((1 - r) * R * s.k + .5, 0, 1); H = R * np.sqrt(np.clip(1 - np.minimum(r, .97) ** 2, 0, 1)); s.fall(a, b, R * 1.1); s.over(b, s.shade(H, np.broadcast_to(rgb(p["c"]), (*H.shape, 3)), shine=p.get("shine", .6), deep=.86), a)

    def sew(s, l):
        for p in l: getattr(s, {"bead": "bead", "button": "button", "felt": "felt", "yarn": "yarn"}[p["of"]])(p)
        return s

    def picture(s, px=None):
        im = Image.fromarray((np.dstack([np.clip(s.c, 0, 1), s.a]) * 255 + .5).astype(np.uint8), "RGBA"); return im if px is None else im.resize((px, px), Image.LANCZOS)


def even(q, gap, closed=True):
    """The same line, its points at even distance."""
    q = np.r_[q, q[:1]] if closed else q; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(4, int(l[-1] / gap)); t = np.linspace(0, l[-1], n, endpoint=not closed); return np.c_[np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1])]


turnway = lambda q: 1 if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) > 0 else -1


def round_gores(lon, mid=54, top=3, foot=76, wide=45, neck=11):
    """Panels of a balloon, seen from the side: lon are their borders, -1 to 1."""
    y = np.linspace(0, 1, 40); w = np.interp(y, [0, .015, .05, .11, .20, .32, .46, .60, .74, .87, 1], np.array([0, .20, .37, .56, .77, .94, 1, .94, .76, .50, neck / wide])) * wide; w = np.convolve(np.r_[[w[0]] * 2, w, [w[-1]] * 2], [.1, .2, .4, .2, .1], "valid"); Y = top + y * (foot - top); out = []
    for a, b in zip(lon, lon[1:]):
        A, B = math.sin(a * math.pi / 2), math.sin(b * math.pi / 2); out.append("M" + "L".join([f"{mid + A * u:.2f} {v:.2f}" for u, v in zip(w, Y)] + [f"{mid + B * u:.2f} {v:.2f}" for u, v in zip(w[::-1], Y[::-1])]) + "Z")
    return out


# ---- the things ---------------------------------------------------------------------------------------------------------
gore = lambda a, b, X0, X1, top, y, belly=.55, sag=0: f"M{X0} {top}C{X0 + (a - X0) * belly} {top} {a} {top + (y - top) * .42} {a} {y}C{a + (b - a) * .3} {y + sag} {a + (b - a) * .7} {y + sag} {b} {y}C{b} {top + (y - top) * .42} {X1 + (b - X1) * belly} {top} {X1} {top}Z"
gnome = lambda c, hat, st, plait=False: [felt("M-19 45C-21 22 -13 6 0 6S21 22 19 45C19 48 17 49 14 49H-14C-17 49 -19 48 -19 45Z", c, 9, st), *([yarn("M-12 14C-17 24 -15 30 -13 36", "mustard", 6), yarn("M12 14C17 24 15 30 13 36", "mustard", 6), yarn("M-16 33L-10 34M10 34L16 33", st, 2.2)] if plait else [felt("M-14 8C-16 24 -8 36 0 43C8 36 16 24 14 8Z", "cream", 5, rim=.8, cuts=(("M-6 18C-6 26 -4 32 -1 37M6 18C6 26 4 32 1 37", .8, .8),))]),
    felt("M-21 13C-17 -6 -11 -28 3 -43C7 -47 12 -44 11 -38C9 -20 16 -2 21 13C10 20 -10 20 -21 13Z", hat, 9, st), felt(disc(0, 17, 5.6), "skin", 6, rim=.3, high=3)]
pin = lambda x, y, X, Y, c: [yarn(f"M{x} {y}L{X} {Y}", "steel", 1.1, twist=0), bead(X, Y, 3.1, c)]
mitten = lambda c, st, cuff: [felt("M-10 14C-25 10 -35 -6 -30 -16C-25 -24 -15 -17 -8 -6Z", c, 7, st), felt("M-15 26C-15 14 -18 4 -18 -12C-18 -32 -10 -42 1 -42S19 -32 19 -12C19 4 15 14 15 26Z", c, 10, st), felt(box(-18, 22, 18, 40, 5), cuff, 7, rim=.8, cuts=tuple((f"M{x} 24V38", 1., 1.) for x in (-11, -4, 4, 11)))]
FACE = lambda o, u, v: [[(u[0] - o[0]) / 40, (v[0] - o[0]) / 40, o[0]], [(u[1] - o[1]) / 40, (v[1] - o[1]) / 40, o[1]], [0, 0, 1]]
SQ = "M3 0H37C39 0 40 1 40 3V37C40 39 39 40 37 40H3C1 40 0 39 0 37V3C0 1 1 0 3 0Z"

THINGS = dict(
    phone=[yarn("M14 38C4 44 20 48 10 54C0 60 18 63 9 69C2 74 12 78 14 82", "cream", 2.4), felt(box(30, 32, 40, 56, 3), "dark", 4), felt(box(68, 32, 78, 56, 3), "dark", 4), felt("M31 48H77C87 48 91 56 94 66L101 88C103 97 99 102 91 102H17C9 102 5 97 7 88L14 66C17 56 21 48 31 48Z", "red", 11, "cream"), felt(disc(54, 76, 20.5), "cream", 0), button(54, 76, 15.5, "mustard", "red"),
           felt("M4 24C4 10 24 5 54 5S104 10 104 24V31C104 38 99 41 92 41H85C78 41 76 36 76 31C75 26 66 24 54 24S33 26 32 31C32 36 30 41 23 41H16C9 41 4 38 4 31Z", "red", 8, "cream")],
    messages=[yarn("M46 80L44 97M44 97L36 100M44 97L49 101M58 80L60 95M60 95L52 99M60 95L66 99", "orange", 2.6), felt("M70 52C82 50 94 52 104 60L98 66L103 73L93 75C84 76 74 72 68 66Z", "#4B5478", 5, "cream"), felt("M5 32L18 26L19 36Z", "orange", 3, rim=.6), felt("M16 34C14 18 32 10 43 20C49 28 56 36 70 42C86 50 86 68 72 77C56 87 34 84 25 70C19 60 24 48 18 41C16 39 16 37 16 34Z", "#B4B7C2", 11, "plum"), felt("M17 40C24 45 36 42 45 26C50 32 55 36 60 39C54 50 34 58 22 53C24 49 21 44 17 40Z", "teal", 2, rim=.4), felt("M40 56C42 34 60 12 90 6C95 6 96 9 95 14C92 38 80 58 60 67C48 71 39 67 40 56Z", "#4B5478", 9, "cream"), yarn("M52 58C60 48 70 36 80 22M60 60C70 52 78 42 85 30", "cream", 1.8, back=5), bead(28, 28, 2.7, "dark"), *put([felt(box(-15, -6, 15, 6, 4.5), "cream", 6, rim=.4), yarn("M0 -6V6M0 -6C-9 -14 -11 -4 0 -5C11 -4 9 -14 0 -6", "red", 1.9)], -12, move=(44, 93))],
    photos=[felt(disc(54, 58, 44), "cream", 0, fuzz=0), felt(disc(54, 58, 42), "sky", 3, rim=.4), button(74, 40, 9, "mustard", "red"), felt("M22 36C22 30 30 29 32 33C36 28 45 31 44 37C49 38 48 43 44 43H24C18 43 17 37 22 36Z", "white", 3, rim=.4), felt("M12.500 66C22 50 34 46 44 56C54 44 72 48 95.500 66C94 90 76 100 54 100S14 90 12.500 66Z", "green", 4, "leaf", rim=2.6, leg=3.4, pitch=5.6, tw=1.3), felt("M13 74C32 62 58 70 94 78C90 92 74 100.500 54 100.500S18 92 13 74Z", "leaf", 4, "pine", rim=2.6, leg=3.4, pitch=5.6, tw=1.3), yarn("M50 99C46 92 62 88 58 82C54 77 44 78 42 73", "cream", 2.2, run=5), felt("M72 74L80 52L88 74Z", "pine", 5, rim=.6), yarn("M80 74V80", "brown", 3),
            dict(of="felt", d=disc(54, 58, 48) + disc(54, 58, 42.5), c="wood", up=0, st=None, hole=1, smooth=1, thick=2.8, shine=.18, high=2.6), felt(box(47, 3, 61, 12, 2), "brass", 0, smooth=1, thick=2.4, shine=.5), felt(box(50, 6, 70, 9.500, 1.6), "brass", 0, smooth=1, thick=1.6, shine=.5)],
    games=[*put([felt(SQ, "plum", 6, "cream", pitch=6, leg=3.8, tw=1.4), *[button(x, y, 4.6, "cream", "dark") for x, y in ((12, 12), (28, 12), (20, 20), (12, 28), (28, 28))]], by=FACE((54, 4), (101, 27), (7, 27))), *put([felt(SQ, "#6A3459", 6, "cream", pitch=6, leg=3.8, tw=1.4), *[button(x, y, 4.8, "cream", "dark") for x, y in ((12, 12), (20, 20), (28, 28))]], by=FACE((7, 28), (54, 51), (9, 80))), *put([felt(SQ, "#59294B", 6, "cream", pitch=6, leg=3.8, tw=1.4), *[button(x, y, 4.8, "cream", "dark") for x, y in ((12, 28), (28, 12))]], by=FACE((54, 51), (101, 28), (54, 104)))],
    health=put([felt("M35 6C34 3 37 2 41 3C49 5 59 5 67 3C71 2 74 3 73 6C71 13 66 17 66 26H42C42 17 37 13 35 6Z", "#B4473A", 6, rim=.8, cuts=(("M45 12V24M54 13V24M63 12V24", .9, 1.1),)), felt(box(46, 0, 62, 7, 2.5), "cream", 4, rim=.4), felt("M36 33C40 32 42 30 43 27H65C66 30 68 32 72 33C84 36 90 42 90 52V91C90 100 84 106 75 106H33C24 106 18 100 18 91V52C18 42 24 36 36 33Z", "teal", 13, "cream"), felt(box(37, 21, 71, 34, 6), "mustard", 7, rim=.8, cuts=((" ".join(f"M{x} 23V32" for x in range(42, 69, 5)), 1., 1.),)), felt("M54 95C39 85 31 76 31 66C31 56 46 52 54 63C62 52 77 56 77 66C77 76 69 85 54 95Z", "coral", 7, "cream", pitch=6, leg=3.6, tw=1.5)], at=(54, 106), size=.95),
    travel=[*[yarn(f"M{x} 74L{X} 90", "brown", 1.6) for x, X in ((43, 44), (50, 51), (58, 57), (65, 64))], *[felt(d, c, 8, st, pitch=6.2, leg=3.8, melt=.3) for i in (0, 4, 1, 3, 2) for d, c, st in [(round_gores((-1, -.62, -.21, .21, .62, 1))[i], ("teal", "mustard", "teal", "mustard", "teal")[i], ("cream", "red", "cream", "red", "cream")[i])]], felt(disc(54, 5, 4), "red", 4, rim=.3), felt(box(39, 72, 69, 80, 3), "red", 3, rim=.6), felt("M41 88H67L64 102C64 104 63 105 61 105H47C45 105 44 104 44 102Z", "brown", 6, "mustard", pitch=5.6, leg=3.6, tw=1.4)],
    fitness=[felt("M34 73H86L89 98C89 102 87 104 84 104H36C32 104 30 102 31 98Z", "cream", 7, "red"), felt("M32 9C54 0 86 5 95 28C101 46 95 62 87 72C86 77 82 80 76 80H42C36 80 33 77 32 72C18 62 12 44 17 27C19 18 25 12 32 9Z", "red", 14, "cream"), felt("M17 43C8 41 4 51 8 60C13 71 28 77 41 72C51 68 55 57 49 51C43 46 36 51 29 50C24 49 22 44 17 43Z", "red", 9, "cream"), *[q for y in (55, 65, 82, 91) for q in (yarn(f"M60 {y}L76 {y + 8}", "white", 2.4, into=1), yarn(f"M76 {y}L60 {y + 8}", "white", 2.4, into=1))]],
    translate=[*put([felt("M-23 0H23V52L0 70L-23 52Z", "mustard", 7, "red"), yarn("M-13 45L0 13L13 45M-8 34H8", "petrol", 5, into=1)], 5, move=(28, 21)), *put([felt("M-23 0H23V52L0 70L-23 52Z", "teal", 7, "cream"), yarn("M0 8V16M-15 19H15M9 19C6 32 -3 42 -15 48M-9 19C-6 32 3 42 15 48", "cream", 4.4, into=1)], -5, move=(80, 21)), yarn("M3 12C24 26 84 26 105 12", "red", 3.4), felt(disc(6, 13, 5.500), "coral", 6, rim=.3), felt(disc(102, 13, 5.5), "coral", 6, rim=.3), felt(disc(54, 22, 5.5), "coral", 6, rim=.3)],
    downloads=[*[yarn(f"M{x} 46L{X} 78", "cream", 1.7) for x, X in ((7, 48), (26, 50), (44, 52), (64, 56), (82, 58), (101, 60))], *[felt(gore(a, b, X0, X1, 5, 46, .6, -7), c, 7, st, pitch=6.4, leg=3.8) for a, b, X0, X1, c, st in ((5, 27, 50, 53, "orange", "cream"), (81, 103, 55, 58, "orange", "cream"), (23, 46, 51, 54, "cream", "orange"), (62, 85, 54, 57, "cream", "orange"), (42, 66, 52, 56, "orange", "cream"))], felt(disc(54, 6.500, 4), "blue", 5, rim=.3), felt(box(36, 76, 72, 104, 3), "blue", 7, "cream", pitch=6, leg=3.6), felt(box(50, 76, 58, 104, 1), "mustard", 0), yarn("M54 78C40 66 36 82 54 79C72 82 68 66 54 78", "mustard", 3)],
    people=[*put(gnome("petrol", "red", "cream"), -3, move=(33, 52), size=1.08), *put(gnome("plum", "leaf", "cream", True), 4, move=(77, 63), size=.86)],
    plants=[*pin(34, 30, 22, 13, "mustard"), *pin(74, 28, 90, 14, "red"), *pin(76, 60, 97, 66, "sky"), felt("M34 58C22 60 14 52 15 40C16 32 26 32 27 40C27 45 30 47 36 46Z", "green", 7, "cream", pitch=6, leg=3.6), felt("M72 50C80 50 82 46 82 40C83 32 93 32 94 41C94 54 86 62 72 62Z", "green", 7, "cream", pitch=6, leg=3.6), felt("M54 12C70 12 77 26 77 46C77 66 72 82 54 82S31 66 31 46C31 26 38 12 54 12Z", "green", 13, "cream", cuts=(("M54 14V80", 1.6, 1.2), ("M45 16C39 34 39 60 46 80", 1.4, 1.2), ("M63 16C69 34 69 60 62 80", 1.4, 1.2))), *[yarn(f"M{x - 2.4} {y - 2.4}L{x + 2.4} {y + 2.4}M{x + 2.4} {y - 2.4}L{x - 2.4} {y + 2.4}", "cream", 1.3) for x, y in ((49, 30), (59, 40), (49, 50), (59, 60), (68, 48), (40, 42))], *[felt(put_, "pink", 4, rim=.5) for put_ in ("M54 13C46 14 40 8 42 4C48 1 54 6 54 13Z", "M54 13C62 14 68 8 66 4C60 1 54 6 54 13Z", "M54 14C48 10 49 1 54 0C59 1 60 10 54 14Z")], felt("M30 78H78L73 101C72 103 71 104 69 104H39C37 104 36 103 35 101Z", "coral", 8, "cream"), felt(box(25, 70, 83, 82, 4), "coral", 5, rim=.8)],
    meetings=[yarn("M30 92C32 112 76 112 78 92", "mustard", 3), *put(mitten("blue", "cream", "mustard"), 9, move=(35, 53), size=.98), *put(mitten("coral", "cream", "mustard"), -9, move=(73, 53), size=.98, flip=True)],
)


@lru_cache(8)
def big(job): return Cloth(108 * K, 108 * K).sew(put(THINGS[job], at=(54, 54), size=.94)).picture()


def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Felt", halo=.95, has=tuple(THINGS), draw=draw)

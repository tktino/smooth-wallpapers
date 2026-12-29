"""Felt: things sewn by hand from thick wool felt. Every piece has a height at each point (the cut edge, the seam, the swelling of what it is stuffed with), and one soft light falls on all of them.
A thing is a list of pieces, from the back to the front:
  felt(path, color, up=, st=, ...)   a piece of felt; up says how far it is stuffed, 0 is a flat sheet; st is the color of its blanket stitch, "+" and "-" are lighter and darker than the piece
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
        if p.get("st") in ("+", "-"):                       # thread in the color of the piece, lighter or darker
            v = rgb(p["c"]); v = v * .58 if p["st"] == "-" else v + (1 - v) * .48; p = {**p, "st": "#" + "".join(f"{int(x * 255 + .5):02X}" for x in v)}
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
gnome = lambda c, hat, st, plait=False: [felt("M-19 45C-21 22 -13 6 0 6S21 22 19 45C19 48 17 49 14 49H-14C-17 49 -19 48 -19 45Z", c, 9, st), *([yarn("M-12 14C-17 24 -15 30 -13 36", "mustard", 6), yarn("M12 14C17 24 15 30 13 36", "mustard", 6), yarn("M-16 33L-10 34M10 34L16 33", "cream", 2.2)] if plait else [felt("M-14 8C-16 24 -8 36 0 43C8 36 16 24 14 8Z", "cream", 5, rim=.8, cuts=(("M-6 18C-6 26 -4 32 -1 37M6 18C6 26 4 32 1 37", .8, .8),))]),
    felt("M-21 13C-17 -6 -11 -28 3 -43C7 -47 12 -44 11 -38C9 -20 16 -2 21 13C10 20 -10 20 -21 13Z", hat, 9, st), felt(disc(0, 17, 5.6), "skin", 6, rim=.3, high=3)]
pin = lambda x, y, X, Y, c: [yarn(f"M{x} {y}L{X} {Y}", "steel", 1.1, twist=0), bead(X, Y, 3.1, c)]
mitten = lambda c, st, cuff: [felt("M-10 14C-25 10 -35 -6 -30 -16C-25 -24 -15 -17 -8 -6Z", c, 7, st), felt("M-15 26C-15 14 -18 4 -18 -12C-18 -32 -10 -42 1 -42S19 -32 19 -12C19 4 15 14 15 26Z", c, 10, st), felt(box(-18, 22, 18, 40, 5), cuff, 7, rim=.8, cuts=tuple((f"M{x} 24V38", 1., 1.) for x in (-11, -4, 4, 11)))]
DIGIT = ["M-2 -3L1 -5V5", "M-3 -3C-3 -6 3 -6 3 -2C3 1 -3 3 -3 5H3", "M-3 -5H3L0 -1C4 -1 4 5 0 5C-2 5 -3 4 -3 3", "M1 5V-5L-4 2H4", "M3 -5H-2L-3 0C4 -2 4 5 0 5H-3", "M2 -5C-4 -3 -4 5 0 5S4 -1 0 -1S-3 1 -3 2", "M-3 -5H3L-1 5", "M0 -.5C-4 -1 -4 -5 0 -5S4 -1 0 -.5C-5 0 -4 5 0 5S5 0 0 -.5", "M-2 5C4 3 4 -5 0 -5S-4 1 0 1S3 -1 3 -2"]
FACE = lambda o, u, v: [[(u[0] - o[0]) / 40, (v[0] - o[0]) / 40, o[0]], [(u[1] - o[1]) / 40, (v[1] - o[1]) / 40, o[1]], [0, 0, 1]]
SQ = "M3 0H37C39 0 40 1 40 3V37C40 39 39 40 37 40H3C1 40 0 39 0 37V3C0 1 1 0 3 0Z"

THINGS = dict(
    phone=[yarn("M14 38C4 44 20 48 10 54C0 60 18 63 9 69C2 74 12 78 14 82", "cream", 2.4), felt(box(30, 32, 40, 56, 3), "dark", 4), felt(box(68, 32, 78, 56, 3), "dark", 4), felt("M31 48H77C87 48 91 56 94 66L101 88C103 97 99 102 91 102H17C9 102 5 97 7 88L14 66C17 56 21 48 31 48Z", "red", 11, "cream"), felt(disc(54, 76, 20.5), "cream", 0), button(54, 76, 15.5, "mustard", "red"),
           felt("M4 24C4 10 24 5 54 5S104 10 104 24V31C104 38 99 41 92 41H85C78 41 76 36 76 31C75 26 66 24 54 24S33 26 32 31C32 36 30 41 23 41H16C9 41 4 38 4 31Z", "red", 8, "cream")],
    messages=[*put([felt("M-24 -30H24V24L16 30H-24Z", "teal", 7, "-", rim=3), *[yarn(d, "cream", 3.4, into=1) for d in ("M-15 -10C-11 -14 -9 -6 -5 -10S1 -6 5 -10S11 -6 15 -10", "M-15 3C-11 -1 -9 7 -5 3S1 7 5 3S9 5 11 3", "M-15 16C-11 12 -9 20 -5 16")]], 8, move=(77, 71)), *put([felt("M-31 -34H31V26L20 36H-31Z", "cream", 8, "-", rim=3), *[yarn(d, "petrol", 4, into=1) for d in ("M-21 -13C-16 -19 -14 -7 -9 -13S-1 -7 4 -13S12 -7 19 -13", "M-21 3C-16 -3 -14 9 -9 3S-1 9 4 3S9 7 13 3")], felt("M-9 29C-19 22 -23 17 -21 12C-19 8 -12 8 -9 14C-6 8 1 8 3 12C5 17 1 22 -9 29Z", "red", 5, rim=.4)], -8, move=(38, 47)), *[q for x, y, a, c in ((37, 10, -8, "mustard"), (84, 43, 8, "coral")) for q in put([felt("M-6 -9H6L5 5C5 9 3 13 1 14V4H-1V14C-3 13 -5 9 -5 5Z", "wood", 3, rim=.4, smooth=1, thick=2.4, shine=.2, high=2.4), yarn("M-6 -1H6", "steel", 1.8, twist=0)], a, move=(x, y), size=1.05)]],
    photos=[felt(disc(54, 58, 44), "cream", 0, fuzz=0), felt(disc(54, 58, 42), "sky", 3, rim=.4), button(74, 40, 9, "mustard", "red"), felt("M22 36C22 30 30 29 32 33C36 28 45 31 44 37C49 38 48 43 44 43H24C18 43 17 37 22 36Z", "white", 3, rim=.4), felt("M12.500 66C22 50 34 46 44 56C54 44 72 48 95.500 66C94 90 76 100 54 100S14 90 12.500 66Z", "green", 4, "leaf", rim=2.6, leg=3.4, pitch=5.6, tw=1.3), felt("M13 74C32 62 58 70 94 78C90 92 74 100.500 54 100.500S18 92 13 74Z", "leaf", 4, "pine", rim=2.6, leg=3.4, pitch=5.6, tw=1.3), yarn("M50 99C46 92 62 88 58 82C54 77 44 78 42 73", "cream", 2.2, run=5), felt("M72 74L80 52L88 74Z", "pine", 5, rim=.6), yarn("M80 74V80", "brown", 3),
            dict(of="felt", d=disc(54, 58, 48) + disc(54, 58, 42.5), c="wood", up=0, st=None, hole=1, smooth=1, thick=2.8, shine=.18, high=2.6), felt(box(47, 3, 61, 12, 2), "brass", 0, smooth=1, thick=2.4, shine=.5), felt(box(50, 6, 70, 9.500, 1.6), "brass", 0, smooth=1, thick=1.6, shine=.5)],
    games=[*put([felt(SQ, "plum", 6, "+", pitch=6, leg=3.8, tw=1.4), *[button(x, y, 4.6, "cream", "dark") for x, y in ((12, 12), (28, 12), (20, 20), (12, 28), (28, 28))]], by=FACE((54, 4), (101, 27), (7, 27))), *put([felt(SQ, "#6A3459", 6, "+", pitch=6, leg=3.8, tw=1.4), *[button(x, y, 4.8, "cream", "dark") for x, y in ((12, 12), (20, 20), (28, 28))]], by=FACE((7, 28), (54, 51), (9, 80))), *put([felt(SQ, "#59294B", 6, "+", pitch=6, leg=3.8, tw=1.4), *[button(x, y, 4.8, "cream", "dark") for x, y in ((12, 28), (28, 12))]], by=FACE((54, 51), (101, 28), (54, 104)))],
    health=put([felt("M35 6C34 3 37 2 41 3C49 5 59 5 67 3C71 2 74 3 73 6C71 13 66 17 66 26H42C42 17 37 13 35 6Z", "#B4473A", 6, rim=.8, cuts=(("M45 12V24M54 13V24M63 12V24", .9, 1.1),)), felt(box(46, 0, 62, 7, 2.5), "cream", 4, rim=.4), felt("M36 33C40 32 42 30 43 27H65C66 30 68 32 72 33C84 36 90 42 90 52V91C90 100 84 106 75 106H33C24 106 18 100 18 91V52C18 42 24 36 36 33Z", "teal", 13, "+"), felt(box(37, 21, 71, 34, 6), "mustard", 7, rim=.8, cuts=((" ".join(f"M{x} 23V32" for x in range(42, 69, 5)), 1., 1.),)), felt("M54 95C39 85 31 76 31 66C31 56 46 52 54 63C62 52 77 56 77 66C77 76 69 85 54 95Z", "coral", 7, "cream", pitch=6, leg=3.6, tw=1.5)], at=(54, 106), size=.95),
    travel=[*[yarn(f"M{x} 74L{X} 90", "brown", 1.6) for x, X in ((43, 44), (50, 51), (58, 57), (65, 64))], *[felt(d, c, 8, st, pitch=6.2, leg=3.8, melt=.3) for i in (0, 4, 1, 3, 2) for d, c, st in [(round_gores((-1, -.62, -.21, .21, .62, 1))[i], ("teal", "mustard", "teal", "mustard", "teal")[i], ("cream", "red", "cream", "red", "cream")[i])]], felt(disc(54, 5, 4), "red", 4, rim=.3), felt(box(39, 72, 69, 80, 3), "red", 3, rim=.6), felt("M41 88H67L64 102C64 104 63 105 61 105H47C45 105 44 104 44 102Z", "brown", 6, "mustard", pitch=5.6, leg=3.6, tw=1.4)],
    fitness=[felt("M34 73H86L89 98C89 102 87 104 84 104H36C32 104 30 102 31 98Z", "cream", 7, "red"), felt("M32 9C54 0 86 5 95 28C101 46 95 62 87 72C86 77 82 80 76 80H42C36 80 33 77 32 72C18 62 12 44 17 27C19 18 25 12 32 9Z", "red", 14, "-"), felt("M17 43C8 41 4 51 8 60C13 71 28 77 41 72C51 68 55 57 49 51C43 46 36 51 29 50C24 49 22 44 17 43Z", "red", 9, "-"), *[q for y in (55, 65, 82, 91) for q in (yarn(f"M60 {y}L76 {y + 8}", "white", 2.4, into=1), yarn(f"M76 {y}L60 {y + 8}", "white", 2.4, into=1))]],
    translate=[*put([felt("M-23 0H23V52L0 70L-23 52Z", "mustard", 7, "red"), yarn("M-13 45L0 13L13 45M-8 34H8", "petrol", 5, into=1)], 5, move=(28, 21)), *put([felt("M-23 0H23V52L0 70L-23 52Z", "teal", 7, "cream"), yarn("M0 8V16M-15 19H15M9 19C6 32 -3 42 -15 48M-9 19C-6 32 3 42 15 48", "cream", 4.4, into=1)], -5, move=(80, 21)), yarn("M3 12C24 26 84 26 105 12", "red", 3.4), felt(disc(6, 13, 5.500), "coral", 6, rim=.3), felt(disc(102, 13, 5.5), "coral", 6, rim=.3), felt(disc(54, 22, 5.5), "coral", 6, rim=.3)],
    downloads=[*[yarn(f"M{x} 46L{X} 78", "cream", 1.7) for x, X in ((7, 48), (26, 50), (44, 52), (64, 56), (82, 58), (101, 60))], *[felt(gore(a, b, X0, X1, 5, 46, .6, -7), c, 7, st, pitch=6.4, leg=3.8) for a, b, X0, X1, c, st in ((5, 27, 50, 53, "orange", "cream"), (81, 103, 55, 58, "orange", "cream"), (23, 46, 51, 54, "cream", "orange"), (62, 85, 54, 57, "cream", "orange"), (42, 66, 52, 56, "orange", "cream"))], felt(disc(54, 6.500, 4), "blue", 5, rim=.3), felt(box(36, 76, 72, 104, 3), "blue", 7, "cream", pitch=6, leg=3.6), felt(box(50, 76, 58, 104, 1), "mustard", 0), yarn("M54 78C40 66 36 82 54 79C72 82 68 66 54 78", "mustard", 3)],
    people=[*put(gnome("petrol", "red", "-"), -3, move=(33, 52), size=1.08), *put(gnome("plum", "leaf", "-", True), 4, move=(77, 63), size=.86)],
    plants=[*pin(34, 30, 22, 13, "mustard"), *pin(74, 28, 90, 14, "red"), *pin(76, 60, 97, 66, "sky"), felt("M34 58C22 60 14 52 15 40C16 32 26 32 27 40C27 45 30 47 36 46Z", "green", 7, "+", pitch=6, leg=3.6), felt("M72 50C80 50 82 46 82 40C83 32 93 32 94 41C94 54 86 62 72 62Z", "green", 7, "+", pitch=6, leg=3.6), felt("M54 12C70 12 77 26 77 46C77 66 72 82 54 82S31 66 31 46C31 26 38 12 54 12Z", "green", 13, "+", cuts=(("M54 14V80", 1.6, 1.2), ("M45 16C39 34 39 60 46 80", 1.4, 1.2), ("M63 16C69 34 69 60 62 80", 1.4, 1.2))), *[yarn(f"M{x - 2.4} {y - 2.4}L{x + 2.4} {y + 2.4}M{x + 2.4} {y - 2.4}L{x - 2.4} {y + 2.4}", "cream", 1.3) for x, y in ((49, 30), (59, 40), (49, 50), (59, 60), (68, 48), (40, 42))], *[felt(put_, "pink", 4, rim=.5) for put_ in ("M54 13C46 14 40 8 42 4C48 1 54 6 54 13Z", "M54 13C62 14 68 8 66 4C60 1 54 6 54 13Z", "M54 14C48 10 49 1 54 0C59 1 60 10 54 14Z")], felt("M30 78H78L73 101C72 103 71 104 69 104H39C37 104 36 103 35 101Z", "coral", 8, "-"), felt(box(25, 70, 83, 82, 4), "coral", 5, rim=.8)],
    meetings=[yarn("M30 92C32 112 76 112 78 92", "mustard", 3), *put(mitten("blue", "-", "mustard"), 9, move=(35, 53), size=.98), *put(mitten("coral", "-", "mustard"), -9, move=(73, 53), size=.98, flip=True)],
    mail=[felt(box(5, 24, 103, 92, 5), "sky", 9, "petrol"), yarn("M12 86L42 60M96 86L66 60", "petrol", 1.6, back=6), felt("M5 29C5 25 7 24 10 24H98C101 24 103 25 103 29C96 42 72 62 60 68C56 70 52 70 48 68C36 62 12 42 5 29Z", "blue", 8, "petrol"), button(54, 60, 10.5, "red", "cream")],
    camera=[yarn("M12 40C2 6 106 6 96 40", "brown", 4.4), felt("M36 34L41 20H67L72 34Z", "dark", 5, rim=.8), felt(box(15, 27, 30, 36, 3), "red", 5, rim=.4), felt(box(5, 31, 103, 93, 9), "mustard", 9, "-"), felt("M7 47H101V80H7Z", "brown", 2, rim=.5), felt(disc(54, 63, 27), "cream", 5, "brown", pitch=6, leg=3.4), felt(disc(54, 63, 19), "petrol", 5, rim=.6), felt(disc(54, 63, 11.5), "dark", 5, rim=.4), bead(50, 59, 3.4, "white"), button(88, 40, 5.4, "red", "cream")],
    maps=[felt("M15 24C36 18 72 30 93 24V84C72 90 36 78 15 84Z", "#EBCF9C", 4, "brown", rim=2.4), felt("M20 30C32 28 44 30 50 36C46 44 32 42 26 50C20 48 18 36 20 30Z", "leaf", 3, "-", rim=1.4, pitch=5, leg=2.6, tw=1.1), felt("M66 80C62 70 74 64 88 66V80C80 83 72 82 66 80Z", "sky", 3, "-", rim=1.4, pitch=5, leg=2.6, tw=1.1), yarn("M30 74C40 70 34 60 46 58C60 56 54 50 62 44", "red", 3.4, run=8), yarn("M66 31L82 47M82 31L66 47", "red", 4.6, into=1), felt(box(5, 14, 20, 94, 7), "tan", 9, "-", rim=1.6, pitch=8), felt(box(88, 14, 103, 94, 7), "tan", 9, "-", rim=1.6, pitch=8)],
    calendar=[yarn("M16 18L54 3L92 18", "cream", 2.6), felt(box(12, 20, 96, 102, 3), "petrol", 6, "+", rim=2.6), felt(box(3, 14, 105, 23, 4), "wood", 0, smooth=1, thick=4, shine=.2, high=3), *[q for i in range(9) for q in (felt(box(15.500 + i % 3 * 27, 29 + i // 3 * 24.5, 38.5 + i % 3 * 27, 50 + i // 3 * 24.5, 3), ("coral", "mustard", "sky", "leaf", "cream", "coral", "sky", "red", "mustard")[i], 5, "-", rim=1.4, pitch=5.4, leg=2.4, tw=1.1), *put([yarn(DIGIT[i], "white" if i in (0, 5, 7) else "dark", 2, into=1)], size=1.12, move=(27 + i % 3 * 27, 39.8 + i // 3 * 24.5)))]],
    clock=[felt("M26 82L16 102C15 105 24 106 26 104L42 92Z", "brown", 6, rim=.6), felt("M82 82L92 102C93 105 84 106 82 104L66 92Z", "brown", 6, rim=.6), felt(disc(54, 52, 47), "coral", 9, "-", rim=3.4), felt(disc(54, 52, 36), "cream", 5, rim=1), *[button(54 + 29 * math.sin(i * math.pi / 6), 52 - 29 * math.cos(i * math.pi / 6), 4.2 if i % 3 else 5.4, "petrol" if i % 3 else "mustard", "cream", 2) for i in range(12)], *put([felt("M-3 5L-2 -20L0 -23L2 -20L3 5Z", "dark", 4, rim=.4)], 125, move=(54, 52)), *put([felt("M-3.500 5L-2.6 -13L0 -17L2.6 -13L3.5 5Z", "dark", 4, rim=.4)], 5, move=(54, 52)), bead(54, 52, 4, "red")],
    music=put([felt("M-5 -30H5V16H-5Z", "brown", 5, rim=.6), felt("M-9 -48C-9 -51 9 -51 9 -48L7 -29H-7Z", "brown", 6, "+", rim=1.8, pitch=6, leg=3), *[bead(x, y, 3, "cream") for x, y in ((-11, -44), (11, -44), (-10, -35), (10, -35))], felt("M0 -8C14 -8 20 0 17 9C16 13 17 16 20 20C28 32 24 52 0 52S-28 32 -20 20C-17 16 -16 13 -17 9C-20 0 -14 -8 0 -8Z", "orange", 11, "-"), felt(disc(0, 15, 7.5), "dark", 2, rim=.4), felt(box(-10, 34, 10, 40, 2), "brown", 4, rim=.4), *[yarn(f"M{x} -40L{x * 1.25} 37", "cream", 1.2) for x in (-4.5, -1.5, 1.5, 4.5)]], 35, move=(50, 53), size=1.0),
    video=[felt("M10 34H98V92H10Z", "petrol", 5), felt("M54 44L60 58L75 59L64 69L68 84L54 76L40 84L44 69L33 59L48 58Z", "mustard", 8, "-", pitch=6, leg=3, tw=1.2), felt("M8 24H48C48 48 38 62 26 68C28 76 26 86 24 93H8Z", "red", 10, "-", cuts=(("M20 28C20 50 16 60 15 90M34 28C32 46 26 56 20 64", 1.4, 1.6),)), felt("M100 24H60C60 48 70 62 82 68C80 76 82 86 84 93H100Z", "red", 10, "-", cuts=(("M88 28C88 50 92 60 93 90M74 28C76 46 82 56 88 64", 1.4, 1.6),)), yarn("M9 69H27M81 69H99", "mustard", 4), felt(box(3, 89, 105, 104, 3), "brown", 6, "+"), felt("M3 12C3 5 105 5 105 12V26C105 40 81 40 79 28C78 40 55 40 54 28C53 40 30 40 29 28C27 40 3 40 3 26Z", "mustard", 8, "brown")],
    browser=[felt("M34 96C34 90 74 90 74 96L78 104H30Z", "brown", 7, "+", pitch=6), felt(box(50, 86, 58, 98, 2), "brown", 4, rim=.4), felt(disc(54, 48, 41), "blue", 14, "-", cuts=(("M54 8V88M54 8C28 24 28 72 54 88M54 8C80 24 80 72 54 88", 1., 1.),)), felt("M24 32C32 18 46 14 54 18C58 24 50 28 52 34C48 40 42 38 40 44C44 50 36 54 30 48C26 44 20 40 24 32Z", "leaf", 5, "-", rim=1.6, pitch=5.4, leg=2.8, tw=1.2), felt("M50 54C58 48 66 54 66 60C64 68 58 72 56 80C50 78 46 64 50 54Z", "leaf", 5, "-", rim=1.6, pitch=5.4, leg=2.8, tw=1.2), felt("M68 24C78 26 88 36 90 46C88 54 80 50 76 44C68 42 64 30 68 24Z", "leaf", 5, "-", rim=1.6, pitch=5.4, leg=2.8, tw=1.2), yarn("M66 3C104 10 114 70 72 90", "mustard", 4.6), bead(66, 4, 4.4, "red"), bead(72, 90, 4.4, "red")],
    files=[*[felt(f"M{x} {y + 6}C{x} {y + 2} {x + 2} {y} {x + 5} {y}H{x + 20}C{x + 23} {y} {x + 25} {y + 2} {x + 25} {y + 6}V80H{x}Z", c, 5, "-", rim=2, pitch=6, leg=3) for x, y, c in ((75, 9, "teal"), (53, 15, "coral"), (31, 21, "leaf"), (9, 27, "sky"))], felt("M5 44C5 40 7 38 11 38H97C101 38 103 40 103 44L99 96C99 100 97 102 93 102H15C11 102 9 100 9 96Z", "mustard", 9, "brown"), yarn("M6 70H102", "red", 3), yarn("M54 70C38 54 28 74 54 70C80 74 70 54 54 70C50 78 46 82 42 88M54 70C58 78 64 82 67 87", "red", 3)],
    weather=[yarn("M54 40V88C54 104 74 104 74 91", "brown", 5.4), yarn("M54 12V2", "brown", 4), *[bead(x, y, r_, "blue") for x, y, r_ in ((18, 72, 4), (32, 88, 4.6), (90, 72, 4.4), (16, 97, 3.4))], *[felt(gore(a, b, X0, X1, 9, 58, .6, -9), c, 8, "-", pitch=6.4, leg=3.6) for a, b, X0, X1, c in ((3, 26, 50, 53, "red"), (82, 105, 55, 58, "red"), (22, 45, 51, 54, "cream"), (63, 86, 54, 57, "cream"), (41, 67, 52, 56, "red"))]],
    settings=[*put([felt("M-5 0V-32C-13 -36 -13 -50 -5 -53V-42H5V-53C13 -50 13 -36 5 -32V0Z", "gray", 5, "-", rim=1.4, pitch=6, leg=2.6, tw=1.1)], 0, move=(27, 62), size=1.05), felt(box(51, 34, 57, 60, 1), "steel", 4, rim=.4), felt("M46 12C46 4 62 4 62 12V32C62 36 58 37 57 40H51C50 37 46 36 46 32Z", "red", 7, "-", rim=1, pitch=6.4, leg=2.6, tw=1.1, cuts=(("M51 11V32M57 11V32", .9, .9),)), *put([felt("M-3 0V-34H3V0Z", "wood", 4, rim=.5), felt("M-14 -34H8C13 -34 15 -38 15 -43H-10C-14 -43 -15 -38 -14 -34Z", "dark", 6, "+", rim=1.2, pitch=6, leg=2.4, tw=1.1)], 0, move=(82, 60), size=1.12), felt("M6 52C6 49 8 48 11 48H97C100 48 102 49 102 52V98C102 101 100 103 97 103H11C8 103 6 101 6 98Z", "#A9713F", 9, "+", cuts=(("M38 50V101M70 50V101", 2, 1.4),)), yarn("M6 78H102", "red", 3.4), yarn("M54 78C44 66 36 82 54 78C72 82 64 66 54 78", "red", 3)],
    store=[felt(box(12, 40, 19, 100, 1), "wood", 3, rim=.4), felt(box(89, 40, 96, 100, 1), "wood", 3, rim=.4), felt("M14 40H94V70H14Z", "petrol", 0), *[felt(disc(x, y, 6.4), c, 6, rim=.3) for x, y, c in ((27, 63, "red"), (39, 64, "red"), (33, 55, "red"), (56, 64, "orange"), (68, 64, "orange"), (81, 63, "leaf"), (62, 55, "orange"))], felt(box(7, 68, 101, 103, 3), "brown", 8, "+", cuts=(("M10 85H98", 1.4, 1.2),)), *[felt(f"M{16 + i * 15.2} 8H{31.2 + i * 15.2}L{23 + i * 20.6 - 0} 42C{23 + i * 20.6} 54 {2.4 + i * 20.6} 54 {2.4 + i * 20.6} 42Z", ("red", "cream")[i % 2], 7, "-", pitch=6.2, leg=3.2, tw=1.3) for i in range(5)]],
    notes=[yarn("M8 98C18 84 24 104 34 94S50 88 58 98S76 98 82 92", "petrol", 4), *put([felt("M-12 32H12V40C12 48 -12 48 -12 40Z", "coral", 8, "-", rim=1.8), felt("M-13 24H13V33H-13Z", "steel", 5, rim=.6, cuts=(("M-13 28.5H13", .8, 1),)), felt("M-13 -26H13V25H-13Z", "mustard", 11, "-", rim=2.6, cuts=(("M-4.500 -24V24M4.5 -24V24", 1.6, 1.2),)), felt("M-13 -26L-3.5 -48H3.5L13 -26C9 -22 6 -28 4 -24C2 -22 -2 -22 -4 -24C-6 -28 -9 -22 -13 -26Z", "#F0CFA0", 7, rim=1), felt("M-5 -45L0 -58L5 -45C2 -43 -2 -43 -5 -45Z", "petrol", 5, rim=.4)], 218, move=(62, 44), size=.98)],
    calculator=[*[yarn(f"M12 {y}H96", "steel", 2.4, twist=0) for y in (28, 54, 80)], *[felt(disc(x, y, 8.8), c, 8, rim=.3, high=3) for y, l in ((28, ((22, "red"), (39.5, "red"), (57, "red"), (86, "mustard"))), (54, ((22, "teal"), (51, "teal"), (68.5, "teal"), (86, "teal"))), (80, ((22, "mustard"), (39.5, "mustard"), (68.5, "coral"), (86, "coral")))) for x, c in l], felt(box(3, 6, 105, 102, 6) + box(14, 17, 94, 91, 2), "brown", 5, hole=1, rim=2, st="+")],
    contacts=[felt("M30 104C24 78 34 56 54 54C74 56 84 78 78 104C78 106 30 106 30 104Z", "teal", 10, "-"), button(54, 80, 4, "cream", "teal", 2), button(54, 93, 4, "cream", "teal", 2), felt(disc(54, 33, 23), "skin", 10, rim=.8), felt("M30 36C26 14 38 4 54 4S82 14 78 36C74 34 72 26 70 21C62 27 44 28 38 21C36 27 34 34 30 36Z", "brown", 8, "+", pitch=6, leg=3), bead(46, 36, 2.4, "dark"), bead(62, 36, 2.4, "dark"), yarn("M48 44C51 48 57 48 60 44", "red", 1.8), felt("M66 60L78 64L74 90L62 88Z", "red", 6, "-", rim=1.4, pitch=6, leg=2.8), felt(box(31, 52, 77, 66, 7), "red", 7, "-", rim=1.4, pitch=7, leg=3)],

    wallet=[button(37, 24, 16, "mustard", "brown", 2), button(66, 21, 13, "steel", "dark", 2), felt("M8 38C8 34 12 32 18 32H90C96 32 100 34 100 38C106 66 92 102 54 102S2 66 8 38Z", "coral", 13, "-"), felt("M8 43C6 34 12 28 20 28H88C96 28 102 34 100 43Z", "petrol", 4, rim=.6), *[yarn(f"M{x} 33V39", "brass", 3, twist=0) for x in range(16, 90, 6)], felt("M88 33H96L99 52C99 57 89 57 89 52Z", "mustard", 4, rim=.5)],
    bank=[felt("M42 26C36 18 30 14 32 9C36 4 42 9 46 6S50 3 54 6S62 3 66 6S74 4 77 9C78 14 72 18 66 26Z", "leaf", 6, "-", rim=1.6, pitch=6, leg=3), felt("M42 28H66C84 42 98 62 94 84C92 98 82 103 54 103S16 98 14 84C10 62 24 42 42 28Z", "green", 14, "+"), felt(box(37, 23, 71, 32, 4), "mustard", 5, "-", rim=1, pitch=6, leg=2.4, tw=1), yarn("M54 30C40 40 38 46 40 52M54 30C64 38 66 42 66 48", "mustard", 3), button(84, 72, 11, "steel", "dark", 2), button(68, 90, 14, "mustard", "brown", 2), button(92, 91, 13, "mustard", "brown", 2)],
    shopping=[felt("M24 46C18 34 16 18 26 12C36 8 40 22 40 46Z", "tan", 9, "-", rim=1.6, cuts=(("M21 24L31 18M22 33L34 27M24 42L36 36", 1.2, 1.2),)), felt("M66 48L66 26C60 18 58 10 62 4C66 8 68 12 69 18C70 10 74 4 80 3C82 10 80 16 77 22C82 16 88 14 93 16C91 24 86 28 80 32L79 48Z", "green", 6, "+", rim=1.8, pitch=6.4, leg=3), yarn("M34 52C34 24 74 24 74 52", "brown", 5), felt("M12 44H96L101 98C101 102 99 104 95 104H13C9 104 7 102 7 98Z", "cream", 9, "red"), felt("M54 94C38 90 34 78 36 68C44 66 52 72 54 82C56 72 64 66 72 68C74 78 70 90 54 94Z", "leaf", 5, "-", rim=1.8, pitch=6, leg=3), felt("M54 76C46 70 46 62 54 56C62 62 62 70 54 76Z", "red", 6, "-", rim=1.4, pitch=6, leg=3)],
    food=put([felt("M12 27C30 14 78 14 96 27C94 40 88 46 84 52L58 101C56 105 52 105 50 101L24 52C20 46 14 40 12 27Z", "red", 7, "-"), felt("M20 30H88C88 38 84 42 80 48L68 70C64 72 65 78 60 84C58 92 51 93 49 85C47 76 42 74 40 68L28 48C24 42 20 38 20 30Z", "mustard", 5, rim=.8), felt("M6 24C4 14 14 10 24 9C42 3 66 3 84 9C94 10 104 14 102 24C100 34 92 34 86 31C66 24 42 24 22 31C16 34 8 34 6 24Z", "tan", 10, "-"), *[button(x, y, q, "#B5302F", "cream") for x, y, q in ((38, 44, 9), (68, 46, 9.5), (54, 70, 8.500))], *[felt(f"M{x} {y}C{x + 2} {y - 6} {x + 9} {y - 5} {x + 9} {y}C{x + 6} {y + 4} {x + 2} {y + 4} {x} {y}Z", "green", 4, rim=.4) for x, y in ((50, 38), (48, 56), (57, 84))]], 8, at=(54, 54)),
    flights=put([felt("M14 24C12 18 18 16 22 20L38 46H22Z", "mustard", 7, "-"), felt("M12 44C24 36 66 32 84 40C96 44 98 58 90 64C70 74 36 68 16 54C10 50 8 48 12 44Z", "red", 11, "-"), felt("M12 48C2 44 2 38 12 38L28 44L26 52Z", "mustard", 5, "-", rim=1.8, pitch=6, leg=3), felt("M52 38C54 28 66 28 72 38Z", "sky", 5, "-", rim=1.4, pitch=6, leg=2.6), felt("M42 54C52 50 66 52 70 56L56 90C52 96 40 94 38 88Z", "mustard", 9, "-"), *[button(x, y, 3.8, "cream", "petrol", 2) for x, y in ((32, 50), (44, 47))], felt("M92 52C86 40 88 22 94 20S102 38 98 52C102 66 100 84 94 86S86 66 92 52Z", "wood", 4, "-", rim=1.4, pitch=8, leg=2.4, tw=1.1), bead(95, 53, 5, "petrol")], -12, at=(54, 54)),
    car=[felt("M24 48C28 30 34 22 46 22H66C78 22 84 34 90 48Z", "teal", 9, "-"), felt("M34 46C36 36 40 31 47 31H52V46Z", "cream", 3, rim=.6), felt("M58 31H66C73 31 77 38 80 46H58Z", "cream", 3, rim=.6), felt("M6 60C6 50 14 47 24 46H88C100 48 104 56 104 66V76C104 80 102 82 98 82H12C8 82 5 80 5 76Z", "teal", 11, "-"), felt("M100 58C94 58 94 68 100 68Z", "mustard", 4, rim=.4), felt(disc(28, 82, 18), "dark", 7, "+", rim=2, pitch=7, leg=3), button(28, 82, 11.500, "mustard", "red"), felt(disc(80, 82, 18), "dark", 7, "+", rim=2, pitch=7, leg=3), button(80, 82, 11.5, "mustard", "red"), yarn("M58 52V72", "petrol", 1.6, back=5), yarn("M62 58H69", "cream", 2.6, into=1)],
    train=[felt("M60 12H104V24C104 26 102 27 100 27H64C62 27 60 26 60 24Z", "red", 6, "-", rim=2, pitch=7, leg=3), felt("M66 26H99V80H66Z", "petrol", 8, "+"), felt(box(74, 35, 91, 53, 2), "cream", 3, rim=.6), felt("M24 20H42L39 30V48H27V30Z", "dark", 6, "+", rim=1.8, pitch=6.4, leg=3), felt("M49 42C49 32 61 32 61 42V50H49Z", "mustard", 6, rim=.6), felt("M18 44H70V80H18C10 78 8 70 8 62S10 46 18 44Z", "red", 11, "-"), felt(box(30, 43, 36, 81, 1), "mustard", 3, rim=.4), felt("M12 80H102V90H4Z", "dark", 5, rim=.6), *[q for x, y, q_ in ((24, 91, 11.5), (50, 91, 11.5), (83, 87, 16)) for q in (felt(disc(x, y, q_), "brown", 5, "+", rim=1.6, pitch=6, leg=2.6, tw=1.2), button(x, y, q_ * .62, "mustard", "red"))]],
    news=[felt("M16 16H98V96C98 100 96 102 92 102H22Z", "#CFC4AE", 5, "-", rim=2), felt("M10 8H90V94C90 98 88 100 84 100H16C12 100 10 98 10 94Z", "cream", 6, "-", rim=2.6), yarn("M20 22H80", "dark", 6.4, into=1), felt(box(19, 34, 49, 62, 2), "sky", 3, "-", rim=1.4, pitch=6, leg=2.6, tw=1.1), felt("M20 61C26 48 32 52 36 56C40 50 45 52 48 61Z", "green", 3, rim=.4), *[yarn(f"M56 {y}H{X}", "gray", 2.6, back=9) for y, X in ((38, 81), (47, 81), (56, 74))], *[yarn(f"M20 {y}H{X}", "gray", 2.6, back=9) for y, X in ((72, 81), (81, 81), (90, 60))]],
    books=[felt("M4 24C20 18 42 18 54 28C66 18 88 18 104 24V96C88 90 66 90 54 100C42 90 20 90 4 96Z", "red", 6, "-", rim=2), felt("M10 18C26 12 44 14 54 24V93C44 83 26 81 10 87Z", "cream", 7, "-", rim=2.4), felt("M98 18C82 12 64 14 54 24V93C64 83 82 81 98 87Z", "cream", 7, "-", rim=2.4), yarn("M32 78V52", "green", 3), felt("M32 76C22 74 19 66 20 60C28 62 32 68 32 76Z", "green", 4, rim=.5), felt("M32 76C40 73 44 66 43 60C36 62 32 68 32 76Z", "green", 4, rim=.5), felt("M32 54C22 54 20 44 21 30L27 37L32 29L37 37L43 30C44 44 42 54 32 54Z", "coral", 6, "-", rim=1.2, pitch=6, leg=2.4, tw=1.1), *[yarn(f"M63 {y}C71 {y - 4} 80 {y - 5} 89 {y - 4}", "petrol", 2.8, back=9) for y in (36, 47, 58, 69)], felt("M50 12H58V34L54 29L50 34Z", "teal", 3, rim=.4)],
    recorder=[felt(box(4, 20, 104, 90, 7), "orange", 9, "-"), felt(box(15, 29, 93, 69, 3), "cream", 3, "-", rim=1.4, pitch=7, leg=2.8, tw=1.2), yarn("M24 36H84", "red", 2.8, back=9), felt(box(22, 43, 86, 65, 10), "dark", 3, rim=.6), button(34, 54, 9, "cream", "red"), button(74, 54, 9, "cream", "red"), felt("M28 90L33 75H75L80 90Z", "brown", 5, "-", rim=1.6, pitch=6, leg=2.8)],
    podcasts=[yarn("M19 62C15 -4 93 -4 89 62", "plum", 11), yarn("M34 20C46 11 62 11 74 20", "pink", 5), felt("M22 54C8 50 3 60 3 74S8 98 22 94Z", "plum", 9, "+", rim=2.4), felt("M86 54C100 50 105 60 105 74S100 98 86 94Z", "plum", 9, "+", rim=2.4), felt("M20 50C32 46 38 58 38 74S32 102 20 98C16 96 16 52 20 50Z", "pink", 10, "-", rim=2.4), felt("M88 50C76 46 70 58 70 74S76 102 88 98C92 96 92 52 88 50Z", "pink", 10, "-", rim=2.4)],
    radio=[yarn("M84 30L98 5", "steel", 3, twist=0), bead(98, 5, 4, "red"), yarn("M26 34C26 12 74 12 74 34", "brown", 5), felt(box(4, 30, 104, 98, 8), "leaf", 11, "-"), felt(disc(35, 65, 23), "cream", 4, "-", rim=1.4, pitch=7, leg=3), *[yarn(f"M{35 - q} {y}H{35 + q}", "brown", 2.6, into=1) for y, q in ((53, 12), (61, 16), (69, 16), (77, 12))], felt(box(65, 42, 96, 56, 2), "cream", 3, rim=.6), yarn("M83 44V54", "red", 2.4, into=1), button(80, 76, 13, "red", "cream")],
    tv=[yarn("M52 26L32 4M56 26L78 5", "steel", 3, twist=0), bead(32, 4, 4, "red"), bead(78, 5, 4, "red"), felt("M22 86H32L24 105H16Z", "brown", 5, rim=.6), felt("M76 86H86L92 105H84Z", "brown", 5, rim=.6), felt(box(4, 24, 104, 92, 10), "#B5713C", 11, "-"), felt("M20 34H68C74 34 77 37 77 43V73C77 79 74 82 68 82H20C14 82 12 79 12 73V43C12 37 14 34 20 34Z", "sky", 7, "petrol", rim=2, pitch=7, leg=3.2), felt("M18 77C26 60 36 58 44 68C52 58 64 62 72 77Z", "green", 3, rim=.5), button(58, 48, 6, "mustard", "red"), button(90, 44, 6.6, "cream", "red"), button(90, 62, 6.6, "cream", "red"), yarn("M84 75H96M84 81H96", "cream", 2, into=1)],
    school=[yarn("M36 22C36 4 72 4 72 22", "brown", 5.4), felt("M12 60C2 62 2 92 12 94Z", "orange", 7, "-", rim=1.6, pitch=7), felt("M96 60C106 62 106 92 96 94Z", "orange", 7, "-", rim=1.6, pitch=7), felt("M10 34C10 24 16 20 24 20H84C92 20 98 24 98 34V92C98 99 94 103 87 103H21C14 103 10 99 10 92Z", "red", 11, "-"), felt("M8 30C8 20 14 16 24 16H84C94 16 100 20 100 30V52C100 64 78 68 54 68S8 64 8 52Z", "coral", 9, "-"), *[q for x in (32, 76) for q in (felt(box(x - 5, 44, x + 5, 84, 2), "brown", 4, "+", rim=1, pitch=6, leg=2, tw=1), button(x, 77, 6.4, "mustard", "brown"))]],
    drawing=[*put([felt("M-3 40L-5 -10H5L3 40C2 44 -2 44 -3 40Z", "red", 6, rim=.6), felt(box(-6, -20, 6, -9, 1), "steel", 4, rim=.4), felt("M-7 -19C-10 -32 -3 -36 0 -48C3 -36 10 -32 7 -19Z", "blue", 7, "-", rim=1, pitch=6, leg=2.6)], 38, move=(75, 42), size=1.06), felt("M52 24C82 22 104 40 100 64C98 76 86 78 78 74C68 70 62 78 68 86C72 96 62 102 48 101C22 100 4 84 5 62C6 40 26 26 52 24Z" + "M79 57A6 6 0 1 0 91 57A6 6 0 1 0 79 57Z", "tan", 8, "-", hole=1), *[felt(disc(x, y, q), c, 7, rim=.3, high=2.4) for x, y, q, c in ((24, 54, 8.5, "red"), (42, 40, 8.5, "mustard"), (64, 41, 8, "leaf"), (24, 76, 8.5, "blue"), (45, 86, 8.5, "plum"))]],
    recipes=[yarn("M72 18C90 6 98 20 82 26", "red", 4), felt("M24 64C10 62 2 48 8 40C14 34 22 42 30 48Z", "mustard", 8, "-"), felt("M28 74C28 60 20 48 22 30C24 12 38 4 54 4S84 14 84 32C84 50 78 60 78 74Z", "mustard", 13, "-", cuts=(("M34 20L72 62M52 8L82 42M26 42L54 74M72 14L30 56M84 32L44 74", 1., 1.1),)), felt(box(20, 70, 86, 102, 6), "red", 8, "+"), felt("M53 93C44 87 40 82 42 78C45 75 51 76 53 80C55 76 61 75 64 78C66 82 62 87 53 93Z", "cream", 5, rim=.5)],
    coffee=[felt("M74 38H88C102 38 106 48 104 60C102 74 92 80 76 82V72C86 70 92 66 93 58C94 50 92 48 86 48H74Z", "cream", 7, "tan", rim=1.4, pitch=7, leg=2.8), felt("M8 24H80V86C80 98 74 104 62 104H26C14 104 8 98 8 86Z", "cream", 10, "tan"), felt(egg(44, 24, 36, 10), "cream", 3, "tan", rim=1.2, pitch=7, leg=2.6), felt(egg(44, 25, 29, 6.6), "brown", 2, rim=.4), felt("M6 44C30 52 58 52 82 44V82C58 90 30 90 6 82Z", "petrol", 9, "+"), button(32, 60, 6, "mustard", "brown"), button(32, 75, 6, "mustard", "brown"), yarn("M44 53V84", "sky", 1.8, back=5)],
    tickets=[yarn("M54 26V4", "brown", 3), felt("M54 4L78 10L54 17Z", "teal", 4, rim=.6), *[felt(q, c, 9, "-", pitch=7) for q, c in (("M8 58L20 58L24 102H12Z", "red"), ("M100 58L88 58L84 102H96Z", "red"), ("M19 58H37L38 102H23Z", "cream"), ("M89 58H71L70 102H85Z", "cream"), ("M35 58H73L70 102H38Z", "red"))], felt("M54 60C52 82 46 94 40 102H68C62 94 56 82 54 60Z", "dark", 2, rim=.5), *[felt(q, c, 8, "-", pitch=7) for q, c in (("M53 22C46 40 26 50 3 56C2 66 22 68 24 58Z", "red"), ("M55 22C62 40 82 50 105 56C106 66 86 68 84 58Z", "red"), ("M53 21C48 40 40 50 22 58C22 68 42 70 42 60Z", "cream"), ("M55 21C60 40 68 50 86 58C86 68 66 70 66 60Z", "cream"), ("M54 20C52 40 48 50 41 60C41 71 67 71 67 60C60 50 56 40 54 20Z", "red"))], felt(disc(54, 21, 4.6), "mustard", 5, rim=.3)],
    flashlight=[yarn("M34 28C28 -4 80 -4 74 28", "brown", 4.4), felt("M30 32C30 20 42 14 54 14S78 20 78 32Z", "petrol", 8, "+"), felt("M26 36H82L86 86H22Z", "#FFE3A0", 7, rim=1.6), felt("M54 82C42 82 38 74 42 65C45 58 52 54 52 43C64 50 70 62 68 71C67 78 62 82 54 82Z", "orange", 7, "red", rim=2, pitch=6, leg=3), felt("M54 81C48 81 46 76 48 71C50 67 54 65 55 60C61 66 62 72 60 76C59 79 57 81 54 81Z", "mustard", 4, rim=.4), felt("M24 34H33L30 88H19Z", "petrol", 5, rim=.8), felt("M84 34H75L78 88H89Z", "petrol", 5, rim=.8), felt(box(20, 29, 88, 39, 4), "petrol", 6, "+", rim=1.4, pitch=7, leg=2.6), felt(box(12, 85, 96, 102, 5), "petrol", 8, "+", rim=1.8, pitch=7)],
    compass=[felt(disc(54, 13, 11) + disc(54, 12, 5.5), "mustard", 5, hole=1, rim=.6), felt(disc(54, 60, 45), "mustard", 9, "-", rim=3), felt(disc(54, 60, 34), "cream", 4, rim=.8), *[yarn(f"M{54 + 29 * a} {60 + 29 * b}L{54 + 23 * a} {60 + 23 * b}", "brown", 3, into=1) for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))], *put([felt("M0 -29L8 0H-8Z", "red", 7, "-", rim=1.2, pitch=6, leg=2.6, tw=1.1), felt("M0 29L8 0H-8Z", "blue", 7, "-", rim=1.2, pitch=6, leg=2.6, tw=1.1)], 34, move=(54, 60)), bead(54, 60, 5, "brass")],
    scanner=put([yarn("M54 18C44 -8 84 -6 70 8C64 14 56 12 54 18", "red", 3), felt("M40 8H68L88 28V98C88 102 86 104 82 104H26C22 104 20 102 20 98V28Z" + disc(54, 20, 5), "tan", 8, "-", hole=1), felt(box(28, 42, 80, 88, 3), "cream", 3, rim=.8), *[yarn(f"M{x} 48V{82}", "dark", w, into=1) for x, w in ((34, 3), (40, 5), (47, 2.6), (53, 5), (60, 3), (66, 2.6), (73, 5))]], 10, at=(54, 54)),
    passwords=[*put([felt(disc(0, -28, 22) + disc(0, -28, 9), "mustard", 8, "-", hole=1, rim=2.4), felt("M-6 -8H6V42C6 46 -6 46 -6 42Z", "mustard", 8, "-", rim=1.8, pitch=7, leg=3), felt("M5 18H20V26H13V30H20V39H5Z", "mustard", 6, "-", rim=1.4, pitch=6, leg=2.4, tw=1.1), felt(box(-9, -9, 9, -1, 3), "mustard", 6, rim=.6)], -40, move=(54, 55), size=1.12), yarn("M28 34C18 44 12 52 18 62", "red", 2.8), felt(disc(19, 64, 6.4), "red", 6, rim=.4), *[yarn(f"M19 68L{x} 97", "red", 3) for x in (10, 14.5, 19, 23.5, 28)], yarn("M13 73H25", "cream", 2.6)],
    security=[felt("M26 56V34C26 -2 82 -2 82 34V56H69V34C69 14 39 14 39 34V56Z", "gray", 9, "-", rim=1.8), felt("M20 48H88C95 48 98 51 98 58V90C98 100 92 104 84 104H24C16 104 10 100 10 90V58C10 51 13 48 20 48Z", "petrol", 13, "+"), felt("M54 58C64 58 70 65 70 73C70 79 67 83 63 86L66 97H42L45 86C41 83 38 79 38 73C38 65 44 58 54 58Z", "mustard", 4, rim=.6), button(54, 73, 11, "cream", "dark", 2)],
    assistant=[*[yarn(q, c, 4) for q, c in (("M50 52C60 62 54 72 64 78S72 92 82 92", "coral"), ("M52 50C68 56 68 66 78 66S90 76 98 72", "teal"))], *put([felt("M-4 0H4V62C4 66 -4 66 -4 62Z", "wood", 6, rim=.6), yarn("M-4 50L4 44M-4 58L4 52M-4 42L4 36", "red", 2)], 32, move=(45, 44), size=1.0), *put([felt("M0 -36L10 -12L36 -11L16 6L23 32L0 17L-23 32L-16 6L-36 -11L-10 -12Z", "mustard", 11, "-", melt=1.1), button(0, 0, 7, "red", "cream")], -10, move=(42, 40), size=1.06)],
    search=[*put([felt("M-8 30H8V70C8 76 -8 76 -8 70Z", "red", 9, "-", rim=1.8), felt(box(-9, 26, 9, 36, 2), "mustard", 6, rim=.6), felt(disc(0, 0, 31), "sky", 4, rim=.6), *put([button(0, 0, 18, "coral", "cream")], 42), felt(disc(0, 0, 36) + disc(0, 0, 26), "brown", 7, "+", hole=1, rim=2, pitch=7, leg=3)], -42, move=(42, 42))],
    cloud=[felt("M24 90C8 90 2 78 5 68C7 58 14 54 20 54C18 36 32 26 44 32C50 14 82 14 84 40C98 40 106 52 104 66C103 80 94 90 82 90Z", "sky", 15, "blue", cuts=(("M54 60L34 50M54 60L76 50M54 60L42 80M54 60L70 78", 1.6, 1.8),)), button(54, 60, 7, "cream", "blue")],
    home=[felt(box(74, 10, 86, 38, 1), "coral", 6, "-", rim=1.2, pitch=6, leg=2.6), felt("M16 48H92V100C92 102 91 103 89 103H19C17 103 16 102 16 100Z", "cream", 10, "tan"), felt("M54 6L104 48C106 52 102 56 97 55H11C6 56 2 52 4 48Z", "red", 10, "-"), felt("M44 103V76C44 62 66 62 66 76V103Z", "teal", 6, "-", rim=1.8, pitch=6.4, leg=3), button(61, 86, 2.8, "mustard", "brown", 2), *[q for x in (23, 72) for q in (felt(box(x, 64, x + 15, 80, 2), "sky", 3, rim=.6), yarn(f"M{x + 7.5} 64V80M{x} 72H{x + 15}", "white", 1.8, into=1))], button(54, 36, 6.4, "cream", "red")],
    pets=[yarn("M88 80C108 76 106 52 92 54S84 74 98 38C102 26 92 18 84 22", "pink", 4), felt("M8 82C14 58 40 40 64 42C86 44 98 60 96 80C95 88 92 90 86 90H18C10 90 6 88 8 82Z", "#E9D9BF", 14, "-"), felt("M32 56C20 48 22 28 38 28C54 28 56 46 46 56C42 60 36 60 32 56Z", "#E9D9BF", 6, "-", rim=2), felt("M35 52C28 46 30 35 38 35C47 35 48 45 43 52Z", "pink", 4, rim=.6), bead(24, 68, 3, "dark"), felt(disc(8, 82, 5.4), "pink", 6, rim=.3), yarn("M18 79L4 70M18 82L2 92M20 84L12 98", "dark", 1.4), felt("M58 90C58 74 80 74 80 90Z", "mustard", 5, "brown", rim=1.6, pitch=6, leg=2.8)],
    sleep=[yarn("M10 52C-2 30 22 18 54 18S110 30 98 52", "plum", 4), felt("M10 42C24 30 84 30 98 42C108 56 102 82 84 86C68 90 62 76 54 70C46 76 40 90 24 86C6 82 0 56 10 42Z", "plum", 12, "+"), yarn("M19 57C25 67 37 67 43 57M65 57C71 67 83 67 89 57", "cream", 3.2, into=1), yarn("M22 63L18 69M31 65V72M40 63L44 69M68 63L64 69M77 65V72M86 63L90 69", "cream", 2.4, into=1)],
    calm=[felt("M10 14C24 20 84 20 98 14C92 32 92 78 98 96C84 90 24 90 10 96C16 78 16 32 10 14Z", "#B9A3D0", 14, "plum"), yarn("M54 88C54 66 52 50 56 32M54 72C46 68 42 62 40 54M54 72C62 66 66 60 68 52", "green", 3), *[felt(egg(x, y, 4.6, 4), "plum", 5, rim=.3) for x, y in ((51, 50), (60, 47), (52, 41), (60, 38), (53, 32), (58, 27), (38, 52), (43, 47), (36, 44), (41, 39), (66, 50), (71, 45), (66, 41), (72, 36))], yarn("M46 78C50 72 58 72 62 78", "mustard", 3)],
    sports=[*put([felt("M-5 24H5V66C5 70 -5 70 -5 66Z", "red", 7, rim=.8, cuts=(("M-5 36L5 32M-5 44L5 40M-5 52L5 48M-5 60L5 56", 1, 1),)), *[yarn(q, "cream", 1.7) for q in [f"M{x} -40V12" for x in (-16, -8, 0, 8, 16)] + [f"M-22 {y}H22" for y in (-36, -28, -20, -12, -4, 4)]], felt("M0 -46C18 -46 28 -32 28 -16C28 4 14 20 6 28H-6C-14 20 -28 4 -28 -16C-28 -32 -18 -46 0 -46Z" + "M0 -39C-14 -39 -21 -28 -21 -15C-21 0 -10 14 0 14S21 0 21 -15C21 -28 14 -39 0 -39Z", "teal", 6, "-", hole=1, rim=1.4, pitch=7, leg=2.6)], 36, move=(60, 45), size=.98), felt(disc(84, 82, 18), "#D3DB4E", 12, rim=.6), yarn("M71 71C80 74 82 88 74 96M98 72C90 74 86 86 94 96", "white", 2.6)],
    work=[felt("M40 6H68L63 26H45Z", "blue", 8, "-", rim=2, pitch=7), felt("M46 27H62L76 84L54 105L32 84Z", "blue", 10, "-"), felt("M43.500 41L64 33L66 41L42 50Z", "mustard", 2, rim=.5), felt("M39 59L68.5 48L70.6 56L36.500 69Z", "mustard", 2, rim=.5), felt("M34 78L72.5 64L74.500 72L37 86.500Z", "mustard", 2, rim=.5)],
    gifts=[felt(box(12, 44, 96, 103, 4), "mustard", 11, "-"), felt(box(46, 44, 62, 103, 1), "red", 3, rim=.6), felt(box(6, 32, 102, 50, 4), "mustard", 8, "-", rim=2.4), felt(box(45, 31, 63, 51, 1), "red", 4, rim=.6), felt("M52 28C40 32 18 36 18 20C18 4 40 6 52 24Z", "red", 9, "-", rim=2.2, pitch=7, leg=3), felt("M56 28C68 32 90 36 90 20C90 4 68 6 56 24Z", "red", 9, "-", rim=2.2, pitch=7, leg=3), felt(box(46, 17, 62, 34, 5), "red", 7, "-", rim=1.4, pitch=6, leg=2.6)],
    tasks=[felt(box(25, 78, 85, 104, 5), "blue", 8, "+"), felt("M38 48L38 14C38 2 56 2 56 14V44C62 40 68 42 70 46C76 43 81 46 82 51C88 50 92 55 91 61C91 74 84 82 80 88H32C28 80 22 76 17 66C13 58 20 50 27 55L38 64Z", "#E9AE8C", 10, "-", cuts=(("M56 46V60M69 47V62M81 52V64", 1.8, 1.3),)), felt("M41 10C43 5 51 5 53 10V15H41Z", "pink", 2, rim=.4), yarn("M35 29C42 33 52 33 59 29", "red", 4.4), yarn("M58 30C68 12 88 14 58 30C84 32 86 48 58 30M58 30C66 40 66 44 72 50" , "red", 3.6)],
)


@lru_cache(8)
def big(job): return Cloth(108 * K, 108 * K).sew(put(THINGS[job], at=(54, 54), size=.94)).picture()


def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


THINGS["messages"] = put(THINGS["messages"], move=(0, 1))
STYLE = dict(name="Felt", halo=.95, has=tuple(THINGS), draw=draw)

"""Pressed Flowers: things laid from dried leaves, petals, stems and seeds, as on a page of an old plant collection. Only parts of plants, all flat, with their veins, brown at the edges; here and there a narrow strip of paper holds them."""
import zlib
from four import *
from drawing import trace
from matter import cloud, shaken, step, mix

OAK, RUST, WINE, POPPY, STRAW, HAY, MOSS, SAGE, DEEP, BUTTER, BLUE, MAUVE, IVORY, STEM, SEED, GOLD = "#9A6A38", "#B4532A", "#7E2A34", "#C8402F", "#D9BE84", "#C6A45C", "#5F7A3C", "#8A9C6C", "#28674A", "#E8B32E", "#5E7FB4", "#8A6394", "#EFE3C4", "#5B5A2C", "#3E2A1C", "#D08A28"
heart = "M54 100C24 78 6 60 6 37C6 19 19 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C89 8 102 19 102 37C102 60 84 78 54 100Z"
at = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
poly = lambda q: "M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in q) + "Z"


# ---- Parts. rib: the line the veins come from. veins: "side" (a leaf), "fan" (a petal), "round" (a leaf with its stalk in the middle), "long" (grass)
def leaf(color, shape, rib, veins="side", gap=8.5, lean=.75, spots=.5, second=None, thin=0., brown=1., rough=.35, cut=None, clip=None, light=.5):
    rib = [(float(a), float(b)) for a, b in (rib if isinstance(rib[0], (tuple, list)) else [rib[:2], rib[2:]])]
    return dict(kind="leaf", color=color, shape=[F(shape)] if isinstance(shape, str) else shape, rib=rib, veins=veins, gap=gap, lean=lean, spots=spots, second=second or OAK, thin=thin, brown=brown, rough=rough, cut=[F(cut)] if isinstance(cut, str) else cut, clip=[F(clip)] if isinstance(clip, str) else clip, light=light)


def way(x0, y0, x1, y1, bend=0, n=14):
    """A line from one place to another, bent to one side."""
    dx, dy = x1 - x0, y1 - y0; return [(x0 + dx * t - dy * bend * 4 * t * (1 - t), y0 + dy * t + dx * bend * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]


def along(rib, half):
    """The outline of a leaf that is half(t) wide at t of the way."""
    q = np.array(rib); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; m = np.c_[-d[:, 1], d[:, 0]]; w = np.array([half(t) for t in np.linspace(0, 1, len(q))])[:, None]
    return poly(np.r_[q + m * w, (q - m * w)[::-1]])


def blade(color, x0, y0, x1, y1, w, bend=0, saw=0, full=.42, **k):
    """A whole leaf, from its stalk to its tip. full: where it is widest. saw: how deep its teeth are."""
    rib = way(x0, y0, x1, y1, bend, 60 if saw else 30); p = math.log(.5) / math.log(full); f = lambda t: w * math.sin(math.pi * min(1, max(0, t)) ** p) ** .85 * (1 + saw * ((t * 13) % 1 - .5)) + .25
    return leaf(color, along(rib, f), rib[::4], **k)


def petal(color, x, y, a, long, w, notch=0, **k):
    """A petal: narrow where it grew, broad outside."""
    q = [(0, 0), (.42, .32), (.95, .62), (1, .80), (.72, .97), (.30, 1.0 + .02), (0, 1 - notch), (-.30, 1.02), (-.72, .97), (-1, .80), (-.95, .62), (-.42, .32)]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); g = lambda u, v: (x + u * w * c + v * long * s, y + u * w * s - v * long * c); q = [g(*v) for v in q]; n = len(q); d = f"M{q[0][0]:.2f} {q[0][1]:.2f}"
    for i in range(n):                                                                             # a smooth line through all of them
        a0, a1, a2, a3 = (np.array(q[(i + j) % n]) for j in (-1, 0, 1, 2)); b1, b2 = a1 + (a2 - a0) / 6, a2 - (a3 - a1) / 6; d += f"C{b1[0]:.2f} {b1[1]:.2f} {b2[0]:.2f} {b2[1]:.2f} {a2[0]:.2f} {a2[1]:.2f}"
    return leaf(color, d + "Z", (x, y, *g(0, 1)), **{**dict(veins="fan", thin=.16, spots=.25, gap=9, second="#8A4A2A"), **k})


def stem(d, w=3.2, color=STEM): return dict(kind="stem", d=d, w=w, color=color)
def seed(x, y, r=3, a=0, color=SEED, long=1.45): return dict(kind="seed", x=x, y=y, r=r, a=a, color=color, long=long)
def strip(x, y, a=0, long=20, w=5): return dict(kind="strip", x=x, y=y, a=a, long=long, w=w)


def daisy(x, y, r, color, heart_=BUTTER, n=15, mid=.36, wide=1.0, dark="#7A4A1C", turn=0, **k):
    """A flower with many narrow petals and a head of small seeds."""
    g = np.random.default_rng(int(x * 7 + y * 13 + r)); out = [petal(color, *at(x, y, r * mid * .6, 360 / n * i + turn), 360 / n * i + turn + g.normal(0, 3), r * (1 - mid * .6) * g.uniform(.92, 1.02), r * wide * 3.1 / n, **k) for i in [*range(0, n, 2), *range(1, n, 2)]]
    out.append(leaf(heart_, disc(x, y, r * mid), (x, y, x, y - r), "round", gap=40, spots=.2, second=dark)); m = int(7 + r * mid * 2.6)
    return out + [seed(*at(x, y, r * mid * .90 * math.sqrt((i + .5) / m), i * 137.5), max(.7, r * .042), i * 137.5, (dark, "#A8691F")[i % 2], 1.2) for i in range(m)]


def five(x, y, r, color, turn=0, n=5, notch=.12, eye=BUTTER, w=.62, **k):
    """A flower with five broad petals that lie over each other."""
    return [petal(color, x, y, 360 / n * i + turn, r, r * w, notch, **k) for i in range(n)] + [seed(*at(x, y, r * .15, i * 60), r * .085, i * 60, eye, 1.3) for i in range(6)] + [seed(x, y, r * .09, 0, "#6B5A1E", 1)]


# ---- How they look
_net = {}


def net(n, cell):
    """The finest veins: small fields, no two alike."""
    if (n, cell) not in _net:
        k = n / 108; g = np.random.default_rng(5); m = int(108 / cell) + 4; px, py = g.random((m, m)), g.random((m, m)); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / k / cell + 1; i, j = x.astype(int), y.astype(int); d1, d2 = np.full(x.shape, 9., np.float32), np.full(x.shape, 9., np.float32)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                d = np.hypot(i + a + px[j + b, i + a] - x, j + b + py[j + b, i + a] - y); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
        _net[n, cell] = np.clip(1 - (d2 - d1) * 5, 0, 1).astype(np.float32)
    return _net[n, cell]


def lie(rib, x, y):
    """For every place: how far along the rib, and how far beside it."""
    q = np.array(rib, np.float32); d = np.diff(q, axis=0); l = np.hypot(*d.T); s = np.r_[0, np.cumsum(l)]; best = np.full(x.shape, 1e9, np.float32); u, v = np.zeros_like(best), np.zeros_like(best); m = len(d)
    for i in range(m):
        ex, ey = d[i] / l[i]; px, py = x - q[i, 0], y - q[i, 1]; t = px * ex + py * ey; w = py * ex - px * ey; c = np.clip(t, -1e3 if i == 0 else 0, 1e3 if i == m - 1 else l[i]); e = (t - c) ** 2 + w ** 2; o = e < best; best = np.where(o, e, best); u = np.where(o, s[i] + c, u); v = np.where(o, w, v)
    return u, v, float(s[-1])


line = lambda d, w, e: np.clip((w / 2 - d) / e + .5, 0, 1)


def leafy(p, n, s, below, a):
    k = n / 108 * .96; g = lambda q: mask([G(q, size=.96)], n); m = shaken(g(p["shape"]), p["rough"], n, s)
    if p["cut"]: m = m * (1 - g(p["cut"]))
    if p["clip"]: m = m * g(p["clip"])
    on = np.argwhere(m > .02); (y0, x0), (y1, x1) = on.min(0), on.max(0) + 1; b = np.s_[y0:y1, x0:x1]; y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); x, y = (x + .5) / k - 54 / .96 + 54, (y + .5) / k - 54 / .96 + 54; e = 1 / k
    c1, c2, fine = cloud(n, s, 17, 17)[b], cloud(n, s + 1, 5, 5)[b], cloud(n, s + 2, .8, .8)[b]; wob = (cloud(n, s + 3, 9, 9)[b] - .5) * 2.6; u, v, long = lie(p["rib"], x, y); gap = p["gap"]; av = np.abs(v); base = hx(p["color"]); q = p["veins"]; mn = net(n, 2.3)[b]
    if q == "side":
        side = (v > 0) * .5; f = (u + side * gap * .55 - p["lean"] * av + .012 * av ** 2 + wob * .5) / gap; big = line(np.abs(f % 1 - .5) * gap * .8, np.clip(1.25 - av * .022, .45, 1.3), e); f2 = (u * .55 + av * 1.05 + wob) / (gap * .30); small_ = line(np.abs(f2 % 1 - .5) * gap * .3, .42, e) * .45; mid = line(av, 2.3 * np.clip(1.15 - u / max(long, 1) * .8, .35, 1.2), e); vein = np.maximum(np.maximum(big * .85, mid), np.maximum(small_, mn * .42))
    elif q == "round":
        r, t = np.hypot(x - p["rib"][0][0], y - p["rib"][0][1]), np.arctan2(y - p["rib"][0][1], x - p["rib"][0][0]) + wob * .03; N = max(5, round(72 / gap)); f = np.abs((t * N / 2 / math.pi) % 1 - .5) * 2 * math.pi / N * r; f2 = np.abs((t * 2 * N / 2 / math.pi + .5 * 0) % 1 - .5) * math.pi / N * r; mid = line(r, 5.0, e * 2); vein = np.maximum(np.maximum(line(f, 1.35, e), line(f2, .8, e) * (r > 17) * .8), np.maximum(mn * .45, mid)); u, long = r, float(r[m[b] > .5].max()) if (m[b] > .5).any() else 1.
    elif q == "fan":
        t = np.arctan2(v, u + long * .18) + wob * .012; f = np.abs((t * 180 / math.pi / gap) % 1 - .5) * gap * math.pi / 180 * np.maximum(u + long * .18, 1); vein = np.maximum(line(f, .55, e) * .75, .30 * cloud(n, s + 6, 1.1, 1.1)[b])
    else: vein = np.maximum(line(np.abs((v + wob * .15) / (gap * .28) % 1 - .5) * gap * .28, .55, e) * .8, line(av, 1.1, e))
    r_, g_, b_ = base; dark = float(base @ np.array((.3, .59, .11), np.float32)); col = np.broadcast_to(base, m[b].shape + (3,)) * (.84 + .34 * c1 + .16 * (c2 - .5) + .10 * (fine - .5))[..., None]
    col = mix(col, hx(p["second"]) * (.8 + .4 * c2)[..., None], (p["spots"] * step(c1 + .35 * (c2 - .5), .58, .92))[..., None])                 # where it lost its color first
    if q == "fan": z = np.clip(u / max(long, 1), 0, 1); col = mix(col, mix(col, np.array((1, .95, .82), np.float32), .55), ((1 - z) ** 1.6 * .8)[..., None]); col = col * (1 - .24 * vein * (.4 + z) * (.5 + .5 * min(1., long / 25)))[..., None]
    else:
        pale = mix(base, np.array((.96, .88, .62), np.float32), p["light"]) if dark < .62 else base * np.array((.62, .50, .34), np.float32); col = mix(col, pale, (vein * (.72 if dark < .62 else .6))[..., None])
        h = blur(np.pad(vein, 1, mode="edge"), .5 * k)[1:-1, 1:-1]; gy, gx = np.gradient(h); col = col * (1 - np.clip((gx * .5 + gy * .8) * k * -.30, -.22, .22))[..., None]
    size = min(1., math.sqrt(float(m.sum())) / k / 26); far = blur(m, max(.5, 2.2 * size) * k)[b]; edge = np.clip(1 - (far - .5) * 2, 0, 1); old = np.clip(edge * (.45 + .9 * c2) - .15, 0, 1) * p["brown"] * (.35 + .65 * size); col = mix(col, col * np.array((.56, .40, .27), np.float32), old[..., None] * .9); rim = np.clip(1 - (blur(m, (.45 + .3 * size) * k)[b] - .5) * 2, 0, 1); col = col * (1 - (.20 + .18 * size) * rim)[..., None]
    if p["thin"]: t = p["thin"] * a[b] * m[b]; col = mix(col, col * (below[b] * 1.05 + .10), np.clip(t * 1.6, 0, .75)[..., None])                 # what lies under a petal shows through
    out = np.zeros((n, n, 3), np.float32); out[b] = np.clip(col, 0, 1); return out, m


def other(p, n, s):
    k = n / 108 * .96; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x + .5) / k - 54 / .96 + 54, (y + .5) / k - 54 / .96 + 54; e = 1 / k; f = cloud(n, s, 1.0, 1.0)
    if p["kind"] == "stem":
        best, uu, vv, off = np.full(x.shape, 1e9, np.float32), np.zeros_like(x), np.zeros_like(x), 0.
        for q, closed in trace(p["d"]):
            q = [a for i, a in enumerate(q) if i == 0 or math.dist(a, q[i - 1]) > .01]; q = q + q[:1] if closed and math.dist(q[0], q[-1]) > .01 else q; q = np.array(q, np.float32); d = np.diff(q, axis=0); l = np.hypot(*d.T); cum = np.r_[0, np.cumsum(l)]
            for i in range(len(d)):
                ex, ey = d[i] / l[i]; px, py = x - q[i, 0], y - q[i, 1]; t = np.clip(px * ex + py * ey, 0, l[i]); r = np.hypot(px - t * ex, py - t * ey); w = py * ex - px * ey; o = r < best; best = np.where(o, r, best); uu = np.where(o, cum[i] + t, uu); vv = np.where(o, np.sign(w) * r, vv)
        w = p["w"] * (.90 + .22 * cloud(n, s + 1, 9, 9)); m = line(best, w, e); z = vv / np.maximum(w / 2, .1); c = hx(p["color"]) * (.80 + .30 * (1 - z ** 2) + .22 * line(np.abs((z * 1.6 + .2 * f) % 1 - .5), .34, .25) + .35 * (cloud(n, s + 2, 13, 13) - .5))[..., None]; return np.clip(c * (1 - .42 * np.abs(z).clip(0, 1) ** 4)[..., None], 0, 1), m
    a = math.radians(p["a"]); u, v = (x - p["x"]) * math.cos(a) + (y - p["y"]) * math.sin(a), (y - p["y"]) * math.cos(a) - (x - p["x"]) * math.sin(a)
    if p["kind"] == "seed":
        v = v / p["long"]; r = np.hypot(u * (1 + .22 * v / p["r"]), v); m = line(r, 2 * p["r"], e); z = np.clip(1 - np.hypot(u + p["r"] * .35, v + p["r"] * .35) / p["r"], 0, 1); return np.clip(hx(p["color"]) * (.72 + .30 * f + .95 * z ** 1.5 + .12 * np.sin(u / p["r"] * 7))[..., None], 0, 1), m
    w = p["w"] / 2 + .15 * (cloud(n, s, 3, 3) - .5); m = line(np.maximum(np.abs(v) - w, np.abs(u) - p["long"] / 2 - .4 * np.sin(v * 3 + p["x"])), 0, e); z = 1 - .18 * np.exp(-((p["long"] / 2 - np.abs(u)) / 1.6) ** 2); return np.clip(hx("#F4EBD2") * (z * (.95 + .08 * f) - .10 * line(np.abs(np.abs(v) - w), .8, e))[..., None], 0, 1), m


def make(parts, name, px, fine=1.5):
    n = round(px * fine); k = n / 108; s0 = zlib.crc32(name.encode()) % 90000; col, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); flat = []
    for p in parts: flat += p if isinstance(p, list) else [p]
    for i, p in enumerate(flat):
        s = s0 + 61 * i; c, m = leafy(p, n, s, col, a) if p["kind"] == "leaf" else other(p, n, s); z = blur(np.roll(m, (round(.9 * k), round(.5 * k)), (0, 1)), .8 * k); col = col * (1 - (.46 * z * (1 - m))[..., None]); col = mix(col, c, m[..., None]); a = np.maximum(a, m)      # flat: the shadow is as thin as a leaf
    return done(col, a, px)


R = lambda x, y, w, h: f"M{x} {y}H{x + w}V{y + h}H{x}Z"
BUB = "M18 8H90C98 8 104 14 104 22V60C104 68 98 74 90 74H46L24 94V74H18C10 74 4 68 4 60V22C4 14 10 8 18 8Z"
PRESSED = dict(
    # one long leaf bent like a hand set, a round leaf at each end
    phone=[leaf(DEEP, "M20 10C28 4 38 8 41 18L45 32C46 38 44 42 39 45L33 49C38 60 48 70 59 75L63 69C66 64 70 62 76 63L90 67C100 70 104 80 98 88C90 99 78 104 66 100C38 91 17 70 8 42C4 30 10 18 20 10Z", [(22, 6), (14, 34), (28, 64), (52, 86), (92, 86)], gap=8, second=MOSS), leaf(POPPY, "M20 10C28 4 38 8 41 18L45 32C46 38 44 42 39 45L31 50L9 41C5 28 10 18 20 10Z", (22, 50, 26, 6), "fan", gap=8, thin=.12), leaf(POPPY, "M98 88C90 99 78 104 67 100L58 77L63 69C66 64 70 62 76 63L90 67C100 70 104 80 98 88Z", (56, 86, 104, 80), "fan", gap=8, thin=.12), strip(31, 71, -42, 25, 5.5)],
    messages=[leaf("#DDA03A", "M42 6H92C99 6 104 11 104 18V48C104 55 99 60 92 60H42C35 60 30 55 30 48V18C30 11 35 6 42 6Z", (104, 60, 34, 4), second=RUST), leaf(MOSS, "M16 30H74C81 30 86 35 86 42V74C86 81 81 86 74 86H40L20 104V86H16C9 86 4 81 4 74V42C4 35 9 30 16 30Z", (18, 98, 80, 34), second=OAK, gap=10), *[daisy(x, 58, 9.5, IVORY, n=9, mid=.42) for x in (23, 45, 67)]],
    mail=[leaf(STRAW, R(4, 20, 100, 70), (54, 92, 54, 16), gap=9, second=OAK), leaf(OAK, "M4 90L42 54L54 62L66 54L104 90Z", (54, 58, 54, 96), gap=9, light=.4), leaf(SAGE, "M4 20H104L60 60C56 63 52 63 48 60Z", (54, 14, 54, 66), gap=8, second=HAY), five(54, 56, 15.5, POPPY, 0)],
    camera=[leaf(OAK, "M36 22L42 11C43 9 45 8 47 8H61C63 8 65 9 66 11L72 22H92C99 22 104 27 104 34V84C104 91 99 96 92 96H16C9 96 4 91 4 84V34C4 27 9 22 16 22Z", (2, 92, 106, 26), gap=11, second=RUST), leaf(DEEP, R(4, 38, 100, 9), (4, 42, 104, 42), "long"), daisy(54, 60, 32, IVORY, n=17, mid=.40), seed(90, 31, 4, 90, POPPY)],
    photos=[leaf("#BFD0DC", R(12, 14, 84, 80), (54, 98, 54, 6), "fan", gap=7, spots=.1, thin=0), daisy(75, 34, 12, BUTTER, GOLD, n=12), leaf(SAGE, "M12 72L36 42L66 80V94H12Z", (36, 96, 36, 40), gap=8), leaf(DEEP, "M34 94L68 56L96 82V94Z", (68, 98, 68, 54), gap=8, second=MOSS), *[leaf(c, s, r, "long", gap=9, second=RUST) for c, s, r in ((HAY, R(5, 8, 98, 11), (4, 13, 104, 13)), (HAY, R(5, 89, 98, 11), (104, 95, 4, 95)), (OAK, R(6, 5, 11, 98), (12, 104, 12, 4)), (OAK, R(91, 5, 11, 98), (97, 4, 97, 104)))], strip(11, 14, -45, 17, 4), strip(97, 94, -45, 17, 4), strip(97, 14, 45, 17, 4), strip(11, 94, 45, 17, 4)],
    maps=[leaf(SAGE, "M4 56L36 46V94L4 104Z", (4, 100, 38, 48), gap=8), leaf(STRAW, "M36 46L72 56V104L36 94Z", (38, 92, 72, 58), gap=8), leaf(MOSS, "M72 56L104 46V94L72 104Z", (72, 102, 106, 48), gap=8), stem("M10 88C24 78 30 84 40 82S62 92 74 84S92 80 98 70", 2.4, RUST), leaf(POPPY, PIN, (54, 90, 54, 2), "fan", gap=7, thin=.1), daisy(54, 33, 15, IVORY, n=11, mid=.44)],
    calendar=[leaf(IVORY, "M12 16H96C100 16 103 19 103 23V96C103 100 100 103 96 103H12C8 103 5 100 5 96V23C5 19 8 16 12 16Z", (54, 106, 54, 14), gap=11, second=STRAW), leaf(WINE, "M12 14H96C100 14 103 17 103 21V40H5V21C5 17 8 14 12 14Z", (2, 34, 106, 22), gap=9, second=RUST), stem("M30 5V25", 5.5), stem("M78 5V25", 5.5), *[seed(22 + 16 * i, 54 + 15.5 * j, 3.6, 20 * i - 30, SEED) for j in range(3) for i in range(5) if (i, j) not in ((3, 1), (0, 0), (4, 2))], five(70, 69.5, 11, BLUE, 12)],
    # a leaf whose stalk stands in the middle is a dial already
    clock=[leaf(SAGE, "M54 4C70 3 84 9 93 21C104 33 107 50 102 66C97 83 85 97 69 102C52 107 34 103 21 92C8 81 2 64 5 47C8 25 28 5 54 4Z", (54, 54, 54, 4), "round", gap=6, second=HAY), leaf(IVORY, disc(54, 54, 37), (54, 54, 54, 10), "round", gap=6, second=STRAW), *[seed(*at(54, 54, 31, 30 * i), 3.4 if i % 3 == 0 else 2.2, 30 * i, SEED, 1.7) for i in range(12)], blade(WINE, 54, 58, 40, 32, 4.6), blade(DEEP, 51, 57, 76, 38, 3.8), seed(54, 54, 4.6, 0, GOLD, 1)],
    music=[stem("M41 82V24", 5.6), stem("M91 72V14", 5.6), leaf(DEEP, "M38 20C56 18 76 12 94 4V24C76 32 58 37 38 39Z", (36, 32, 96, 12), gap=7), leaf(WINE, "M8 88C6 76 17 67 29 67C39 67 45 74 44 82C43 94 32 102 21 101C13 100 9 95 8 88Z", (6, 98, 46, 68), gap=7, second=RUST), leaf(WINE, "M58 78C56 66 67 57 79 57C89 57 95 64 94 72C93 84 82 92 71 91C63 90 59 85 58 78Z", (56, 88, 96, 58), gap=7, second=RUST)],
    weather=[daisy(72, 36, 31, BUTTER, GOLD, n=16, mid=.40), *[five(x, y, r, c, t, w=.66) for x, y, r, c, t in ((84, 62, 19, "#A9BEDD", 10), (24, 64, 20, "#A9BEDD", 30), (46, 48, 22, "#C6D3E6", 0), (66, 58, 21, "#D7DFEA", 40), (44, 66, 20, "#DCE4EC", 15))], *[petal(BLUE, x + 5, 85, 200, 20, 5.6, thin=0) for x in (28, 52, 76)]],
    settings=[leaf(MOSS, cog(54, 54, 50, 37, 8, .5, .66), (54, 54, 54, 4), "round", gap=4.6, second=HAY), leaf(OAK, disc(54, 54, 27), (54, 54, 54, 24), "round", gap=6, second=RUST), daisy(54, 54, 20, IVORY, n=13, mid=.42)],
    store=[leaf(HAY, R(12, 40, 84, 63), (54, 106, 54, 38), gap=10, second=OAK), leaf(DEEP, R(62, 60, 23, 43), (73, 104, 73, 56), gap=7), leaf("#BFD0DC", R(22, 60, 31, 25), (37, 88, 37, 56), "fan", spots=.1), stem("M22 60H53V85H22Z", 3), stem("M37.500 60V85", 2.2), seed(67, 83, 2.2, 0, BUTTER, 1), *[leaf((POPPY, IVORY)[i % 2], f"M{16 + 15.2 * i:.1f} 6H{31.2 + 15.2 * i:.1f}L{24 + 20 * i:.1f} 38C{24 + 20 * i:.1f} 54 {4 + 20 * i:.1f} 54 {4 + 20 * i:.1f} 38Z", (23.6 + 15.2 * i, 2, 14 + 20 * i, 52), "fan", gap=8, thin=.1) for i in range(5)]],
    health=[leaf(POPPY, heart, (54, 104, 54, 12), gap=11, second=WINE, light=.35), stem("M8 56H34L43 38L56 74L67 48L72 56H100", 5.2, "#E9DDB4")],
    food=[stem("M32 58V103", 7.5, OAK), *[blade(MOSS, 32 + x * .5, 52, 32 + x, 5, 3.6, gap=5, full=.5) for x in (-15, -5, 5, 15)], leaf(DEEP, "M12 38C14 60 22 66 32 66S50 60 52 38C44 50 20 50 12 38Z", (32, 70, 32, 40), gap=6), stem("M80 64V103", 7.5, OAK), blade(SAGE, 80, 70, 78, 2, 14, full=.40, gap=7), strip(32, 86, 0, 20, 5), strip(80, 86, 0, 20, 5)],
    home=[leaf(OAK, R(75, 10, 13, 30), (81, 42, 81, 8), "long"), leaf(STRAW, "M16 46L54 14L92 46V103H16Z", (54, 108, 54, 12), gap=11, second=HAY), leaf(DEEP, R(58, 62, 22, 41), (69, 106, 69, 60), gap=7), leaf(BUTTER, R(26, 60, 22, 22), (37, 84, 37, 56), "fan", spots=.1), stem("M26 60H48V82H26ZM37 60V82M26 71H48", 2.4), seed(75, 84, 2, 0, BUTTER, 1), blade(RUST, 54, 6, 1, 56, 12, bend=.02, full=.5, gap=7, second=WINE), blade(RUST, 54, 6, 107, 56, 12, bend=-.02, full=.5, gap=7, second=WINE), seed(54, 11, 4.5, 0, SEED)],
    pets=[blade(OAK, 26, 56, 14, 4, 17, full=.45, gap=6, second=RUST), blade(OAK, 82, 56, 94, 4, 17, full=.45, gap=6, second=RUST), leaf(HAY, "M54 22C82 22 100 38 99 62C98 86 78 101 54 101S10 86 9 62C8 38 26 22 54 22Z", (54, 20, 54, 104), gap=10, second=OAK), blade(OAK, 54, 46, 54, 20, 5, gap=5), blade(OAK, 42, 42, 36, 24, 3.6, gap=5), blade(OAK, 66, 42, 72, 24, 3.6, gap=5), leaf(IVORY, "M54 68C64 64 78 68 77 80C76 92 64 97 54 97S32 92 31 80C30 68 44 64 54 68Z", (54, 66, 54, 100), "fan", spots=.1), petal(POPPY, 54, 80, 0, 12, 7.5), stem("M54 78C54 88 44 90 40 84M54 78C54 88 64 90 68 84", 2.2, SEED), stem("M26 76L4 70M27 83L6 86M82 76L104 70M81 83L102 86", 1.9, STEM), seed(35, 57, 6, 0, SEED, 1.35), seed(73, 57, 6, 0, SEED, 1.35)])

man = lambda x, y, z, head, coat: [leaf(coat, f"M{x - 24 * z} {y + 46 * z}C{x - 26 * z} {y + 24 * z} {x - 14 * z} {y + 14 * z} {x} {y + 14 * z}S{x + 26 * z} {y + 24 * z} {x + 24 * z} {y + 46 * z}Z", (x, y + 50 * z, x, y + 10 * z), gap=7 * z), leaf(head, disc(x, y, 14 * z), (x, y, x, y - 14 * z), "round", gap=10, second=OAK)]
PLANE = [blade(MOSS, 50, 52, 6, 70, 11, bend=.05, full=.40, gap=6), blade(MOSS, 58, 52, 102, 70, 11, bend=-.05, full=.40, gap=6), blade(MOSS, 53, 88, 34, 101, 6, gap=5), blade(MOSS, 55, 88, 74, 101, 6, gap=5)]


def spin(parts, a, x=54, y=54, size=1.):
    """The same parts, turned around the middle and laid at x, y."""
    c, w = math.cos(math.radians(a)) * size, math.sin(math.radians(a)) * size; g = lambda u, v: (x + (u - 54) * c - (v - 54) * w, y + (u - 54) * w + (v - 54) * c); out = []; q = dict(turn=a, size=size, move=(x - 54, y - 54))
    for p in (r for v in parts for r in (v if isinstance(v, list) else [v])):
        if p["kind"] == "leaf": out.append(dict(p, shape=[G(p["shape"], **q)], rib=[g(*v) for v in p["rib"]], cut=[G(p["cut"], **q)] if p["cut"] else None, clip=[G(p["clip"], **q)] if p["clip"] else None))
        elif p["kind"] == "stem": out.append(dict(p, d="".join("M" + "L".join("%.2f %.2f" % g(*v) for v in l) + ("Z" if shut else "") for l, shut in trace(p["d"])), w=p["w"] * size))
        else: u, v = g(p["x"], p["y"]); out.append(dict(p, x=u, y=v, a=p["a"] + a, **({"r": p["r"] * size} if "r" in p else {"long": p["long"] * size, "w": p["w"] * size})))
    return out


BASKET = "M12 48H96L88 98C87 101 85 103 82 103H26C23 103 21 101 20 98Z"
PRESSED.update(
    video=[leaf(OAK, R(6, 44, 96, 59), (4, 104, 104, 42), gap=10, second=RUST), *[leaf((SEED, IVORY)[i % 2], f"M{6 + 16 * i} 29H{22 + 16 * i}L{16 + 16 * i} 44H{16 * i}Z", (14 + 16 * i, 28, 8 + 16 * i, 46), "fan", clip=R(6, 28, 96, 17), spots=.1) for i in range(7)], *spin([leaf((IVORY, SEED)[i % 2], f"M{6 + 16 * i} 29H{22 + 16 * i}L{28 + 16 * i} 44H{12 + 16 * i}Z", (14 + 16 * i, 28, 20 + 16 * i, 46), "fan", clip=R(6, 28, 96, 17), spots=.1) for i in range(-1, 6)], -13, 52, 34), seed(11, 40, 3, 0, GOLD, 1), leaf(POPPY, "M42 56L74 73L42 91Z", (38, 73, 76, 73), "fan", gap=7, thin=.1)],
    browser=[leaf("#86A9C6", disc(54, 54, 49), (54, 54, 54, 4), "round", gap=9, spots=.15, second=IVORY, light=.35), leaf(MOSS, "M16 30C26 14 42 7 54 8C60 14 50 20 47 27C50 34 38 38 34 46C28 52 16 46 11 42Z", (12, 44, 52, 8), gap=6), leaf(MOSS, "M64 26C76 20 90 26 98 38C103 50 98 60 90 58C84 64 76 56 68 54C60 46 56 34 64 26Z", (62, 28, 100, 56), gap=6), leaf(DEEP, "M30 58C42 54 56 60 58 70C54 82 46 86 42 98C30 94 24 76 30 58Z", (34, 56, 42, 98), gap=6), leaf(DEEP, "M76 72C84 66 94 70 92 76C86 86 80 92 74 92C70 86 70 78 76 72Z", (72, 92, 92, 70), gap=5)],
    files=[leaf(OAK, "M8 18H38C42 18 44 20 46 24L50 30H96C100 30 103 33 103 37V60H5V22C5 19 6 18 8 18Z", (4, 60, 104, 24), gap=9, second=RUST), leaf(IVORY, R(17, 24, 74, 44), (54, 70, 54, 20), gap=9, second=STRAW), leaf(HAY, "M5 44H103V93C103 97 100 100 96 100H12C8 100 5 97 5 93Z", (54, 104, 54, 40), gap=10, second=OAK), five(54, 71, 15, BLUE, 10)],
    notes=[leaf(IVORY, "M14 6H82C85 6 87 8 87 11V97C87 100 85 102 82 102H14C11 102 9 100 9 97V11C9 8 11 6 14 6Z", (48, 106, 48, 2), gap=12, second=STRAW), *[stem(f"M22 {y}H{x}", 3, STEM) for y, x in ((28, 74), (44, 74), (60, 60), (76, 46))], *spin([leaf(GOLD, R(48, 14, 12, 66), (54, 80, 54, 12), "long", gap=9), leaf(POPPY, "M48 14C46 4 62 4 60 14Z", (54, 16, 54, 4), "fan"), leaf(STRAW, "M48 80H60L54 97Z", (54, 78, 54, 98), "fan"), seed(54, 95, 2.2, 0)], 40, 74, 64, .92)],
    calculator=[leaf(SAGE, "M22 4H86C92 4 96 8 96 14V94C96 100 92 104 86 104H22C16 104 12 100 12 94V14C12 8 16 4 22 4Z", (54, 108, 54, 2), gap=12, second=HAY), leaf(IVORY, R(21, 14, 66, 21), (18, 24, 90, 24), "fan", spots=.1), stem("M66 19V30M74 19H81V30M66 19H66", 2.6, SEED), *[seed(29 + 16.7 * i, 48 + 15.3 * j, 5.4, 25 * i, (SEED, POPPY)[i == 3], 1.05) for i in range(4) for j in range(4)]],
    games=[leaf(WINE, "M30 28H78C96 28 104 44 106 72C107 88 96 96 87 88L74 74H34L21 88C12 96 1 88 2 72C4 44 12 28 30 28Z", [(4, 88), (22, 52), (54, 44), (86, 52), (104, 88)], gap=9, second=RUST), stem("M31 41V63M20 52H42", 6.6, "#E9DDB4"), *[seed(x, y, 4.8, 0, c, 1) for x, y, c in ((77, 42, BUTTER), (87, 52, "#9DB4D6"), (77, 62, SAGE), (67, 52, IVORY))]],
    contacts=[leaf(DEEP, "M20 5H92C97 5 100 8 100 13V95C100 100 97 103 92 103H20C15 103 12 100 12 95V13C12 8 15 5 20 5Z", (22, 106, 96, 2), gap=11, second=MOSS), *[stem(f"M5 {y}H22", 5, HAY) for y in (22, 43, 64, 85)], leaf(IVORY, disc(60, 54, 32), (60, 54, 60, 22), "round", gap=8, second=STRAW), *[dict(q, clip=[F(disc(60, 54, 32))]) for q in man(60, 47, .86, HAY, POPPY)]],
    wallet=[leaf(MOSS, "M22 30L84 8L92 34H22Z", (18, 34, 96, 12), gap=7), leaf(SAGE, "M14 34L70 16L80 36H14Z", (12, 34, 78, 20), gap=7), leaf(OAK, "M12 30H92C98 30 102 34 102 40V90C102 96 98 100 92 100H14C8 100 4 96 4 90V38C4 33 7 30 12 30Z", (2, 96, 106, 34), gap=10, second=RUST), leaf(WINE, "M72 53H106V77H72C65 77 60 72 60 65S65 53 72 53Z", (106, 65, 58, 65), gap=6), daisy(75, 65, 8.5, IVORY, n=9, mid=.45)],
    bank=[leaf(HAY, "M54 5L104 36V42H4V36Z", (54, 44, 54, 2), gap=8, second=OAK), daisy(54, 27, 9.5, IVORY, n=10, mid=.42), *[leaf(STRAW, f"M{x} 45H{x + 13}V87H{x}Z", (x + 6.5, 90, x + 6.5, 42), "long", second=OAK) for x in (12, 36, 60, 83)], leaf(OAK, R(6, 86, 96, 8), (4, 90, 104, 90), "long"), leaf(OAK, R(2, 94, 104, 9), (104, 98, 2, 98), "long")],
    shopping=[stem("M22 50C24 14 40 6 54 6S84 14 86 50", 5.4, OAK), *five(36, 44, 16, POPPY, 8), *daisy(58, 38, 17, IVORY, n=12), *five(77, 45, 14, BUTTER, 20, eye=OAK), leaf(HAY, BASKET, (54, 106, 54, 46), "long", gap=12, second=OAK), *[stem(f"M{12 + (y - 48) * .16 + 1:.1f} {y}H{95 - (y - 48) * .16:.1f}", 3.6, c) for y, c in ((62, OAK), (76, "#A98548"), (90, OAK))], stem("M10 48H98", 6, OAK)],
    flights=spin([*PLANE, blade(DEEP, 54, 104, 54, 2, 9, full=.62, gap=6)], 45, 53, 55),
    travel=[stem("M38 26V14C38 9 41 7 45 7H63C67 7 70 9 70 14V26", 5.6, STEM), leaf(RUST, "M14 24H94C100 24 104 28 104 34V92C104 98 100 102 94 102H14C8 102 4 98 4 92V34C4 28 8 24 14 24Z", (2, 98, 106, 28), gap=11, second=WINE), leaf(OAK, R(20, 24, 11, 78), (25, 104, 25, 22), "long"), leaf(OAK, R(77, 24, 11, 78), (82, 22, 82, 104), "long"), *daisy(54, 62, 18, IVORY, n=13)],
    car=[leaf(POPPY, "M24 48L34 26C36 22 39 20 43 20H67C71 20 74 22 76 26L86 48C98 49 104 54 104 62V82H4V62C4 54 10 49 24 48Z", (2, 78, 106, 40), gap=10, second=WINE), leaf("#C9D6DE", "M33 48L41 30H51V48Z", (42, 50, 44, 28), "fan", spots=.1), leaf("#C9D6DE", "M57 48V30H67L76 48Z", (62, 50, 62, 28), "fan", spots=.1), seed(98, 63, 4, 0, BUTTER, 1.2), *[q for x in (28, 80) for q in (leaf("#4A3524", disc(x, 82, 17), (x, 82, x, 60), "round", gap=8), *daisy(x, 82, 10.5, IVORY, n=9, mid=.42))]],
    train=[*five(24, 14, 10, "#D7DFEA", 10), *five(43, 9, 7, "#D7DFEA", 40), leaf(OAK, "M20 26H36L33 46H23Z", (28, 48, 28, 24), gap=6), leaf(DEEP, "M14 42H66V80H14C8 80 6 74 6 61S8 42 14 42Z", (66, 61, 4, 61), gap=8, second=MOSS), leaf(POPPY, R(62, 20, 38, 62), (81, 84, 81, 14), gap=9, second=WINE), leaf(OAK, R(56, 13, 50, 9), (54, 17, 108, 17), "long"), leaf(BUTTER, R(71, 31, 20, 20), (81, 52, 81, 28), "fan", spots=.1), stem("M46 42V31", 6, GOLD), leaf(OAK, R(4, 78, 100, 8), (2, 82, 106, 82), "long"), *[q for x, r in ((22, 13), (50, 13), (83, 16)) for q in daisy(x, 103 - r, r, HAY, "#5A3A1C", n=10, mid=.42, dark=SEED)]],
    fitness=spin([stem("M20 54H88", 8, OAK), *[leaf(c, s, (x, 90, x, 16), gap=7, second=RUST) for c, s, x in ((WINE, rr(20, 22, 17, 64, 8), 28.5), (WINE, rr(71, 22, 17, 64, 8), 79.5), (MOSS, rr(6, 34, 14, 40, 7), 13), (MOSS, rr(88, 34, 14, 40, 7), 95))], strip(54, 54, 0, 12, 14)], -35),
    news=[leaf(HAY, R(20, 8, 82, 88), (60, 100, 60, 4), gap=11, second=OAK), leaf(IVORY, "M8 14H88V102H12C9 102 6 100 6 97V16C6 15 7 14 8 14Z", (47, 106, 47, 10), gap=12, second=STRAW), leaf(WINE, R(14, 22, 66, 11), (12, 27, 82, 27), gap=6), leaf("#A9C0D2", R(14, 41, 30, 27), (29, 70, 29, 38), "fan", spots=.1), *five(29, 55, 9, BUTTER, eye=OAK), *[stem(f"M{x} {y}H80", 2.8, STEM) for x, y in ((52, 44), (52, 54), (52, 64), (15, 78), (15, 89))]],
    books=[leaf(WINE, "M4 22L54 28L104 22V96L54 102L4 96Z", (2, 60, 106, 60), gap=9, second=RUST), leaf(IVORY, "M54 28C42 14 24 12 10 14V86C26 84 42 88 54 98Z", (54, 98, 26, 12), gap=10, second=STRAW), leaf(IVORY, "M54 28C66 14 84 12 98 14V86C82 84 66 88 54 98Z", (54, 98, 82, 12), gap=10, second=STRAW), *[stem(f"M{18 if m > 0 else 90} {y}C{54 - m * 26} {y - 1} {54 - m * 16} {y + 4} {54 - m * 9} {y + 9}", 2.6, STEM) for m in (1, -1) for y in (30, 43, 56)], leaf(POPPY, "M78 12H88V44L83 38L78 44Z", (83, 10, 83, 46), "fan")],
    recorder=[stem("M26 44V52C26 70 38 80 54 80S82 70 82 52V44", 5, STEM), stem("M54 80V98", 6, OAK), blade(DEEP, 54, 99, 24, 101, 5, gap=5), blade(DEEP, 54, 99, 84, 101, 5, gap=5), leaf(OAK, rr(36, 4, 36, 66, 18), (54, 72, 54, 2), gap=8, second=RUST), *[seed(54 + (i - 2) * 6.8 + (j % 2) * 3.4, 12 + j * 6.2, 1.9, 0, "#F1DFA6", 1.3) for j in range(5) for i in range(5 - j % 2) if math.hypot(((i - 2) * 6.8 + (j % 2) * 3.4), min(0, 12 + j * 6.2 - 22)) < 15], leaf(BUTTER, R(36, 44, 36, 6), (34, 47, 74, 47), "long")],
    podcasts=[stem("M14 66V52C14 24 32 8 54 8S94 24 94 52V66", 8, OAK), leaf(POPPY, "M20 50C32 50 35 58 35 72S32 94 20 94C8 94 3 84 3 72S8 50 20 50Z", (20, 98, 20, 46), "fan", gap=8, thin=0), leaf(POPPY, "M88 50C76 50 73 58 73 72S76 94 88 94C100 94 105 84 105 72S100 50 88 50Z", (88, 98, 88, 46), "fan", gap=8, thin=0), stem("M43 66C43 82 65 82 65 66M54 79V96M44 97H64", 3.2, STEM), leaf(DEEP, rr(46, 40, 16, 32, 8), (54, 74, 54, 38), gap=5)],
    radio=[stem("M70 34L96 6", 3.4, STEM), seed(97, 6, 4.2, 0, POPPY, 1), leaf(OAK, "M12 30H96C101 30 104 33 104 38V92C104 97 101 100 96 100H12C7 100 4 97 4 92V38C4 33 7 30 12 30Z", (2, 96, 106, 34), gap=11, second=RUST), daisy(34, 65, 25, IVORY, n=16, mid=.44), leaf(BUTTER, R(66, 42, 30, 15), (64, 50, 98, 50), "fan", spots=.1), stem("M84 40V59", 2.4, POPPY), daisy(73, 77, 9, "#D8C8A0", n=9), daisy(92, 77, 9, "#D8C8A0", n=9)],
    tv=[stem("M54 26L34 5M54 26L76 5", 3.4, STEM), stem("M28 94L23 104M80 94L85 104", 5, OAK), leaf(OAK, "M14 24H94C100 24 104 28 104 34V87C104 93 100 97 94 97H14C8 97 4 93 4 87V34C4 28 8 24 14 24Z", (2, 94, 106, 28), gap=11, second=RUST), leaf("#BFD0DC", rr(13, 33, 65, 55, 8), (45, 90, 45, 28), "fan", spots=.1), leaf(MOSS, "M13 78L34 56L52 76L62 66L78 80V80C78 86 74 88 70 88H21C16 88 13 85 13 80Z", (45, 92, 40, 54), gap=6), *daisy(61, 48, 9.5, BUTTER, GOLD, n=11), *[seed(91, y, 4.6, 0, c, 1) for y, c in ((44, IVORY), (59, IVORY), (76, POPPY))]],
    translate=[leaf(GOLD, "M48 4H94C100 4 104 8 104 14V56C104 62 100 66 94 66H92V80L78 66H48C42 66 38 62 38 56V14C38 8 42 4 48 4Z", (104, 70, 44, 2), second=RUST), stem("M75 14V21M60 23H91M83 24C80 38 70 48 58 54M66 24C70 38 80 48 92 54", 3.5, SEED), leaf(DEEP, "M14 36H62C68 36 72 40 72 46V84C72 90 68 94 62 94H32L16 106V94H14C8 94 4 90 4 84V46C4 40 8 36 14 36Z", (14, 98, 68, 38), second=MOSS), stem("M23 84L38 46L53 84M28 72H48", 5, "#EFE3C4")],
    school=[leaf(WINE, "M26 50V78C34 88 74 88 82 78V50Z", (54, 90, 54, 46), gap=7), leaf(DEEP, "M54 16L106 42L54 68L2 42Z", (4, 42, 106, 42), gap=8, second=MOSS), stem("M54 42L92 50V74", 3.2, GOLD), *[blade(BUTTER, 92, 72, 92 + x, 97, 2.6, gap=5) for x in (-8, 8, -4, 4, 0)], seed(92, 73, 3.6, 0, OAK, 1), seed(54, 42, 4, 90, GOLD, 1)],
    drawing=[leaf(STRAW, "M52 10C82 8 104 26 104 50C104 66 92 70 80 68C68 66 62 74 68 84C73 93 66 100 52 100C24 100 4 80 4 55S24 12 52 10Z", (8, 78, 102, 28), gap=12, second=OAK), *five(29, 40, 11.5, POPPY), *five(53, 27, 11.5, BUTTER, 20, eye=OAK), *five(79, 36, 11.5, BLUE, 5), *five(23, 65, 11.5, MAUVE, 30), *five(42, 82, 11.5, "#F0F0E4", 12), *spin([stem("M54 40V100", 5, OAK), leaf(HAY, R(49, 30, 10, 13), (54, 44, 54, 28), "long"), petal(WINE, 54, 32, 0, 24, 7, thin=0)], 28, 84, 70, .76)],
    recipes=[*[petal("#F4EFE0", 54, 74, a, l, w, thin=.05) for a, l, w in ((-62, 50, 21), (62, 50, 21), (-32, 64, 22), (32, 64, 22), (0, 69, 23))], leaf(IVORY, "M24 66C40 72 68 72 84 66V98C84 101 82 103 79 103H29C26 103 24 101 24 98Z", (54, 106, 54, 62), "fan", gap=8, spots=.2), stem("M25 92H83", 4.4, POPPY), stem("M38 74V86M54 76V86M70 74V86", 2.2, HAY)],
    coffee=[*[stem(f"M{x} 34C{x - 7} 26 {x + 7} 18 {x} 8", 3, SAGE) for x in (36, 52, 68)], stem("M84 50C102 46 106 72 82 76", 6, WINE), leaf(WINE, "M16 42H88V64C88 82 76 92 60 92H44C28 92 16 82 16 64Z", (52, 96, 52, 38), gap=9, second=RUST), leaf(OAK, "M16 42H88V48H16Z", (14, 45, 90, 45), "long"), *five(51, 68, 14, IVORY, 10), blade(MOSS, 4, 98, 102, 98, 6, bend=.0, gap=6)],
    tickets=spin([leaf(POPPY, "M8 28H100V44A10 10 0 0 0 100 64V80H8V64A10 10 0 0 0 8 44Z", (4, 54, 104, 54), gap=9, second=WINE, light=.35), *five(37, 54, 17, IVORY), *[seed(70, y, 2.2, 0, IVORY, 1.3) for y in (35, 44.5, 54, 63.5, 73)], stem("M80 42V66M88 42V66", 3, "#EFE3C4")], -14),
    flashlight=spin([leaf(BUTTER, "M38 40L14 2C40 -5 68 -5 94 2L70 40Z", (54, 46, 54, -4), "fan", gap=9, thin=0, second=GOLD), leaf("#F6DE92", "M47 40L38 5C48 3 60 3 70 5L61 40Z", (54, 46, 54, 0), "fan", gap=9, thin=.2), leaf(OAK, "M34 34H74V44L66 58H42L34 44Z", (54, 60, 54, 30), gap=6, second=RUST), leaf(DEEP, rr(41, 56, 26, 48, 5), (54, 106, 54, 54), gap=8, second=MOSS), leaf(OAK, R(41, 92, 26, 6), (40, 95, 68, 95), "long"), seed(54, 70, 4.4, 0, POPPY, 1.1)], 38, 51, 58, .86),
    compass=[leaf(OAK, disc(54, 54, 50), (54, 54, 54, 4), "round", gap=6, second=RUST), leaf(IVORY, disc(54, 54, 38), (54, 54, 54, 14), "round", gap=7, second=STRAW), *[seed(*at(54, 54, 32, a), 3.2 if a % 90 == 0 else 1.9, a, SEED, 1.7) for a in range(0, 360, 45)], blade(POPPY, 54, 54, 73, 27, 6.5, full=.2, gap=5), blade(DEEP, 54, 54, 35, 81, 6.5, full=.2, gap=5), seed(54, 54, 5, 0, GOLD, 1)],
    scanner=[stem("M6 30V14C6 9 9 6 14 6H30M78 6H94C99 6 102 9 102 14V30M102 78V94C102 99 99 102 94 102H78M30 102H14C9 102 6 99 6 94V78", 6.4, OAK), leaf(IVORY, R(19, 24, 70, 60), (54, 88, 54, 20), gap=11, second=STRAW), *[stem(f"M{x} 32V76", w, SEED) for x, w in ((28, 5), (37, 2.6), (45, 5.4), (54, 2.6), (62, 2.6), (70, 5.4), (80, 3.6))], blade(POPPY, 8, 54, 100, 54, 4, gap=5)],
    passwords=spin([stem("M54 48V100", 8, OAK), stem("M54 82H70M54 96H74", 7, OAK), *five(54, 27, 25, GOLD, 0, notch=.10, w=.70, eye=OAK), leaf(IVORY, disc(54, 27, 9), (54, 27, 54, 18), "round", gap=12)], 40, 50, 55, .98),
    security=[leaf(DEEP, "M54 4L98 18V50C98 76 80 94 54 104C28 94 10 76 10 50V18Z", (54, 106, 54, 2), gap=11, second=MOSS), leaf(SAGE, "M54 16L87 26V50C87 70 74 84 54 92C34 84 21 70 21 50V26Z", (54, 94, 54, 14), gap=9, second=HAY), stem("M35 52L49 67L75 37", 8, WINE)],
    assistant=[stem("M46 32V18", 4, STEM), seed(46, 14, 5.4, 0, POPPY, 1), leaf(MOSS, R(2, 56, 12, 24), (8, 82, 8, 54), gap=5), leaf(MOSS, R(78, 56, 12, 24), (84, 82, 84, 54), gap=5), leaf(SAGE, rr(11, 30, 70, 68, 14), (46, 102, 46, 26), gap=10, second=HAY), leaf(IVORY, rr(20, 44, 52, 38, 10), (46, 84, 46, 40), "fan", spots=.1), *daisy(34, 59, 8, BLUE, SEED, n=8, mid=.5), *daisy(58, 59, 8, BLUE, SEED, n=8, mid=.5), stem("M38 72C42 77 50 77 54 72", 2.8, SEED), leaf(BUTTER, "M72 4H98C102 4 105 7 105 11V24C105 28 102 31 98 31H86L76 40V31H72C68 31 65 28 65 24V11C65 7 68 4 72 4Z", (76, 36, 104, 4), gap=6), *[seed(x, 17.5, 2.6, 0, OAK, 1) for x in (76, 85, 94)]],
    search=[leaf(OAK, "M66 74L74 66L102 92C106 97 99 105 93 101Z", (68, 68, 104, 104), "long", second=RUST), leaf("#CBD9DF", disc(44, 44, 33), (44, 44, 44, 10), "round", gap=8, spots=.1, light=.2), blade(MOSS, 36, 66, 54, 24, 11, bend=-.1, gap=7), stem(ring(44, 44, 36).split("Z")[0] + "Z", 8, HAY), seed(68, 68, 5, -45, GOLD, 1.2)],
    downloads=[leaf(OAK, "M4 62H26L34 78H74L82 62H104V94C104 99 101 102 96 102H12C7 102 4 99 4 94Z", (2, 100, 106, 66), gap=9, second=RUST), leaf(DEEP, "M43 5H65V36H84L54 69L24 36H43Z", (54, 2, 54, 72), gap=8, second=MOSS)],
    cloud=[leaf("#B7C8DC", "M28 92C13 92 4 82 4 69S14 47 27 47C31 30 42 20 56 20C72 20 83 31 85 47C97 48 105 57 105 69C105 83 96 92 83 92Z", (54, 108, 54, 14), "fan", gap=7, spots=.15, second=IVORY, thin=0), blade(MOSS, 54, 84, 32, 60, 7, gap=5), blade(MOSS, 54, 84, 76, 60, 7, gap=5), leaf(DEEP, "M47 84V60H35L54 37L73 60H61V84Z", (54, 88, 54, 34), gap=6)],
    people=[*man(75, 28, 1.08, HAY, DEEP), *man(36, 38, 1.32, STRAW, POPPY)],
    plants=[stem("M54 70C54 50 53 30 54 12", 3, MOSS), *[blade((MOSS, DEEP)[i % 2], 54, y, 54 + m * w, y - 13, h, bend=m * -.10, gap=6) for i, (y, w, h) in enumerate(((66, 42, 7.5), (54, 37, 7), (42, 30, 6), (31, 21, 5))) for m in (-1, 1)], blade(MOSS, 54, 24, 54, 3, 5, gap=5), leaf(RUST, "M24 72H84L77 99C76 102 74 104 71 104H37C34 104 32 102 31 99Z", (54, 108, 54, 70), gap=8, second=WINE), leaf(OAK, R(20, 64, 68, 12), (18, 70, 90, 70), "long")],
    sleep=[leaf(BUTTER, "M66 6C42 8 22 28 22 56S44 103 70 103C82 103 92 98 99 90C72 90 54 74 54 50C54 32 58 16 66 6Z", [(66, 6), (42, 26), (37, 56), (52, 84), (98, 92)], gap=8, second=RUST), *five(82, 34, 14, IVORY, 0), *five(84, 66, 9.5, "#A9BEDD", 20)],
    calm=[petal(RUST, 54, 48, 0, 44, 13, thin=0), petal(BUTTER, 54, 48, 0, 28, 8, thin=0), stem("M54 54V40", 2.6, SEED), leaf(IVORY, rr(34, 50, 40, 46, 4), (54, 100, 54, 46), "fan", gap=8, spots=.2, second=STRAW), *[blade((MOSS, DEEP)[i % 2], 54, 100, 54 + x, 82 + abs(x) * .10, 7, bend=.12 * (1 if x > 0 else -1), gap=5) for i, x in enumerate((-48, 48, -34, 34))], *five(54, 92, 13, POPPY)],
    sports=[*spin([stem("M54 66V104", 7.5, OAK), stem("M42 60C44 68 50 72 54 74C58 72 64 68 66 60", 4, OAK), *[stem(f"M{x} {38 - h}V{38 + h}", 1.7, "#E6DAB0") for x, h in ((36, 22), (45, 30), (54, 32), (63, 30), (72, 22))], *[stem(f"M{54 - h} {y}H{54 + h}", 1.7, "#E6DAB0") for y, h in ((16, 16), (27, 23), (38, 25), (49, 23), (60, 16))], stem("M54 4C72 4 81 20 81 37C81 56 68 68 54 68S27 56 27 37C27 20 36 4 54 4Z", 6.4, WINE), strip(54, 92, 0, 12, 10)], 35, 50, 52, .98), leaf(SAGE, disc(86, 84, 15), (74, 94, 98, 74), "fan", gap=9, spots=.1, thin=0), stem("M76 74C86 78 90 88 87 98", 2.4, IVORY)],
    work=[stem("M38 32V20C38 14 41 11 46 11H62C67 11 70 14 70 20V32", 6, STEM), leaf(OAK, rr(4, 29, 100, 72, 8), (2, 98, 106, 32), gap=11, second=RUST), leaf(WINE, "M4 37C4 32 7 29 12 29H96C101 29 104 32 104 37V52C80 64 28 64 4 52Z", (54, 26, 54, 64), gap=8, second=RUST), *five(54, 62, 12, BUTTER, eye=OAK)],
    gifts=[leaf(SAGE, R(11, 46, 86, 57), (54, 106, 54, 42), gap=11, second=HAY), leaf(DEEP, R(5, 32, 98, 17), (2, 41, 106, 41), gap=7, second=MOSS), leaf(POPPY, R(46, 32, 16, 71), (54, 106, 54, 28), "fan", gap=8, thin=0), petal(POPPY, 54, 32, -58, 40, 12, thin=0), petal(POPPY, 54, 32, 58, 40, 12, thin=0), petal(POPPY, 54, 32, -22, 27, 9, thin=0), petal(POPPY, 54, 32, 22, 27, 9, thin=0), *daisy(54, 31, 9, IVORY, n=9)],
    tasks=[leaf(OAK, rr(10, 12, 88, 92, 8), (12, 106, 96, 10), gap=11, second=RUST), leaf(IVORY, R(18, 23, 72, 73), (54, 100, 54, 18), gap=12, second=STRAW), leaf(DEEP, "M36 26V16C36 13 38 11 41 11H46C47 1 61 1 62 11H67C70 11 72 13 72 16V26Z", (54, 28, 54, 2), gap=5), *[stem(f"M50 {y}H82", 3, STEM) for y in (43, 62, 81)], stem("M25 42L31 48L41 36M25 61L31 67L41 55", 4, MOSS), seed(33, 81, 5, 0, HAY, 1)],
    meetings=[stem("M54 74L30 104M54 74L78 104M54 70V100", 4.4, OAK), leaf(IVORY, R(9, 13, 90, 63), (54, 80, 54, 10), gap=11, second=STRAW), leaf(OAK, R(4, 7, 100, 10), (2, 12, 106, 12), "long"), *[blade(c, x, 70, x, y, 6.5, full=.5, gap=5) for x, y, c in ((26, 48, SAGE), (43, 39, MOSS), (60, 31, DEEP), (78, 20, POPPY))], stem("M16 70H92", 2.8, SEED)])
PRESSED["video"] = spin(PRESSED["video"], 0, 55, 55, .93)

crisp = lambda im: (im.putalpha(im.getchannel("A").point([min(255, max(0, round((v - 40) * 255 / 175))) for v in range(256)])), im)[1]
draw = lambda job, px, dark: crisp(make(PRESSED[job], "pressed" + job, px))
STYLE = dict(name="Pressed Flowers", halo=.95, has=tuple(PRESSED), draw=draw)

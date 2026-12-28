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
    settings=[leaf(MOSS, cog(54, 54, 50, 37, 8, .5, .66), (54, 54, 54, 4), "round", gap=4.6, second=HAY), leaf(OAK, disc(54, 54, 27), (54, 54, 54, 24), "round", gap=6, cut=None, second=RUST), daisy(54, 54, 20, IVORY, n=13, mid=.42)],
    store=[leaf(HAY, R(12, 40, 84, 63), (54, 106, 54, 38), gap=10, second=OAK), leaf(DEEP, R(62, 60, 23, 43), (73, 104, 73, 56), gap=7), leaf("#BFD0DC", R(22, 60, 31, 25), (37, 88, 37, 56), "fan", spots=.1), stem("M22 60H53V85H22Z", 3), stem("M37.500 60V85", 2.2), seed(67, 83, 2.2, 0, BUTTER, 1), *[leaf((POPPY, IVORY)[i % 2], f"M{16 + 15.2 * i:.1f} 6H{31.2 + 15.2 * i:.1f}L{24 + 20 * i:.1f} 38C{24 + 20 * i:.1f} 54 {4 + 20 * i:.1f} 54 {4 + 20 * i:.1f} 38Z", (23.6 + 15.2 * i, 2, 14 + 20 * i, 52), "fan", gap=8, thin=.1) for i in range(5)]],
    health=[leaf(POPPY, heart, (54, 104, 54, 12), gap=11, second=WINE, light=.35), stem("M8 56H34L43 38L56 74L67 48L72 56H100", 5.2, "#E9DDB4")],
    food=[stem("M32 58V103", 7.5, OAK), *[blade(MOSS, 32 + x * .5, 52, 32 + x, 5, 3.6, gap=5, full=.5) for x in (-15, -5, 5, 15)], leaf(DEEP, "M12 38C14 60 22 66 32 66S50 60 52 38C44 50 20 50 12 38Z", (32, 70, 32, 40), gap=6), stem("M80 64V103", 7.5, OAK), blade(SAGE, 80, 70, 78, 2, 14, full=.40, gap=7), strip(32, 86, 0, 20, 5), strip(80, 86, 0, 20, 5)],
    home=[leaf(OAK, R(75, 10, 13, 30), (81, 42, 81, 8), "long"), leaf(STRAW, "M16 46L54 14L92 46V103H16Z", (54, 108, 54, 12), gap=11, second=HAY), leaf(DEEP, R(58, 62, 22, 41), (69, 106, 69, 60), gap=7), leaf(BUTTER, R(26, 60, 22, 22), (37, 84, 37, 56), "fan", spots=.1), stem("M26 60H48V82H26ZM37 60V82M26 71H48", 2.4), seed(75, 84, 2, 0, BUTTER, 1), blade(RUST, 54, 6, 1, 56, 12, bend=.02, full=.5, gap=7, second=WINE), blade(RUST, 54, 6, 107, 56, 12, bend=-.02, full=.5, gap=7, second=WINE), seed(54, 11, 4.5, 0, SEED)],
    pets=[blade(OAK, 26, 56, 14, 4, 17, full=.45, gap=6, second=RUST), blade(OAK, 82, 56, 94, 4, 17, full=.45, gap=6, second=RUST), leaf(HAY, "M54 22C82 22 100 38 99 62C98 86 78 101 54 101S10 86 9 62C8 38 26 22 54 22Z", (54, 20, 54, 104), gap=10, second=OAK), blade(OAK, 54, 46, 54, 20, 5, gap=5), blade(OAK, 42, 42, 36, 24, 3.6, gap=5), blade(OAK, 66, 42, 72, 24, 3.6, gap=5), leaf(IVORY, "M54 68C64 64 78 68 77 80C76 92 64 97 54 97S32 92 31 80C30 68 44 64 54 68Z", (54, 66, 54, 100), "fan", spots=.1), petal(POPPY, 54, 80, 0, 12, 7.5), stem("M54 78C54 88 44 90 40 84M54 78C54 88 64 90 68 84", 2.2, SEED), stem("M26 76L4 70M27 83L6 86M82 76L104 70M81 83L102 86", 1.9, STEM), seed(35, 57, 6, 0, SEED, 1.35), seed(73, 57, 6, 0, SEED, 1.35)])

crisp = lambda im: (im.putalpha(im.getchannel("A").point([min(255, max(0, round((v - 40) * 255 / 175))) for v in range(256)])), im)[1]
draw = lambda job, px, dark: crisp(make(PRESSED[job], "pressed" + job, px))
STYLE = dict(name="Pressed Flowers", halo=.95, has=tuple(PRESSED), draw=draw)

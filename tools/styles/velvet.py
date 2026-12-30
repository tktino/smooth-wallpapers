"""Velvet and Brass: small upholstered pieces, firmly stuffed deep green velvet held by a slim, round brass frame, now and then a brass button that pulls the velvet in.
The velvet is a real skin: it is stretched over the shape and pinned at the frame and at the buttons, and what it looks like follows from the way it turns. Velvet is the reverse of lacquer: darkest where one looks straight at it, bright where it turns away; where a hand has brushed it the pile leans the other way. A warm cream only where a thing needs a light face.
  python3 -W ignore tools/styles/try.py velvet <picture.png>"""
import math
import numpy as np
from PIL import Image
from balancing import F, FAR, P, ball, blur, box, curve, disc, far, lin, plate, solid as body, step, tube, turned, unit

V, B, C = 0, 1, 2                                                       # velvet, brass, cream
SUN = unit(-.50, .66, .56); FINE = 9; WIRE = 6.4
GREEN = [(0, "#041C19"), (.22, "#062E29"), (.44, "#09453D"), (.64, "#0F6656"), (.84, "#1F957A"), (1, "#55CFAA")]      # deep bottle green toward blue at the seams, and in the field of light nearly the sofa's own
GOLD = [(0, "#241305"), (.20, "#5A3510"), (.42, "#A06E24"), (.62, "#D3A047"), (.82, "#F4D588"), (1, "#FFF6D8")]


def ramp(stops, v):
    at = [a for a, _ in stops]; c = np.stack([lin(h) for _, h in stops]); return np.stack([np.interp(v, at, c[:, i]) for i in range(3)], -1).astype(F)


# ---- the pieces

def rnd(p, r, n=9):
    """A shape with its corners rounded."""
    p = P(p); out = []
    for i, b in enumerate(p):
        a, c = p[i - 1], p[(i + 1) % len(p)]; la, lc = math.dist(a, b), math.dist(b, c); q = min(r, la / 2, lc / 2); s = (b[0] + (a[0] - b[0]) * q / la, b[1] + (a[1] - b[1]) * q / la); e = (b[0] + (c[0] - b[0]) * q / lc, b[1] + (c[1] - b[1]) * q / lc)
        for t in (j / n for j in range(n + 1)): out.append(tuple((1 - t) ** 2 * s[k] + 2 * t * (1 - t) * b[k] + t * t * e[k] for k in (0, 1)))
    return out


def pad(p, high=22., z=0., wire=WIRE, buttons=(), holes=(), size=4.6, pull=.62, seams=(), way=(-.38, -.42, 1.), inner=None):
    """A cushion in a brass frame. buttons: where the velvet is pinned down, as (x, y) or (x, y, radius). seams: lines that press in, without brass. way: where in the cushion the light comes in, and how far it reaches. inner: how thick the brass round a hole is."""
    p = P(p); buttons = [(*b, size)[:3] for b in buttons]; holes = [P(h) for h in holes]
    return [dict(kind="pad", p=p, high=high, z=z, m=V, holes=holes, pins=buttons, pull=pull, seams=[P(q) for q in seams], way=way)] + [tube(q, w, B, z, True) for q, w in [(p, wire)] + [(h, inner or wire * .8) for h in holes] if w] + [dict(kind="stud", x=x, y=y, r=r, m=B) for x, y, r in buttons]


def rod(p, w, z=0., end=None): return [tube(p, w, B, z, end=end)]
def ring(x, y, r, w, z=0.): return [tube(disc(x, y, r), w, B, z, True)]
def laid(p, w): return [dict(tube(p, w, B), laid=True)]                    # brass that lies on whatever is under it and follows it
def over(bodies): return [dict(b, over=True) for b in bodies]             # set into what is behind it: nothing of that comes through
def panel(p, w, z): return over([plate(P(p), 4, C, z, 0.), tube(p, w, B, z + 1, True)])                          # a light face in a brass frame
def face(p, z=0., thick=5.): return [plate(p, thick, C, z, .0)]
def bolster(path, w, high=12., z=0., wire=5.):
    """A long round cushion along a line."""
    p = P(path); q = []
    for s in (1, -1):
        e = p if s > 0 else p[::-1]; way = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip([e[0]] + e[:-1], e[1:] + [e[-1]])]; q += [(x - w / 2 * math.sin(d), y + w / 2 * math.cos(d)) for (x, y), d in zip(e, way)]; q += [(e[-1][0] + w / 2 * math.cos(way[-1] + math.pi / 2 - math.pi * i / 10), e[-1][1] + w / 2 * math.sin(way[-1] + math.pi / 2 - math.pi * i / 10)) for i in range(1, 10)]
    return pad(q, high, z, wire)


def place(bodies, deg=0., dx=0., dy=0., x=54, y=54):
    """Turned round x, y and moved."""
    go = lambda q: [(a + dx, b + dy) for a, b in turned(q, deg, x, y)]; out = []
    for b in bodies:
        b = dict(b)
        if "p" in b: b["p"] = go(b["p"])
        for k in ("holes", "seams"):
            if k in b: b[k] = [go(h) for h in b[k]]
        if "pins" in b: b["pins"] = [(*go([(u, v)])[0], r) for u, v, r in b["pins"]]
        if "x" in b: b["x"], b["y"] = go([(b["x"], b["y"])])[0]
        out.append(b)
    return out


def spin(bodies, deg): return place(bodies, deg)


def skin(p, holes, X, Y):
    """How high the stuffed velvet stands, 0 to 1: a skin under pressure, held at the frame."""
    n = X.shape[0]; u = None
    for m, runs in ((36, 260), (72, 260), (144, 220), (288, 160)):
        k = (np.arange(m) + .5) / m * n - .5; GX, GY = np.meshgrid(np.interp(k, np.arange(n), X[0]).astype(F), np.interp(k, np.arange(n), Y[:, 0]).astype(F)); on = far(GX, GY, p, True)[4]; f = (GX[0, 1] - GX[0, 0]) ** 2 / 4
        for h in holes: on &= ~far(GX, GY, h, True)[4]
        u = np.zeros((m, m), F) if u is None else np.asarray(Image.fromarray(u).resize((m, m), Image.BICUBIC)).copy(); w = on.astype(F)
        for _ in range(runs): u = ((np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1)) / 4 + f) * w
    return np.asarray(Image.fromarray((u / u.max()).astype(F)).resize((n, n), Image.BICUBIC))


def height(b, X, Y):
    cell = float(X[0, 1] - X[0, 0]); h = np.clip(blur(skin(b["p"], b["holes"], X, Y), .5 / cell), 0, 1) ** .86; pins = b["pins"]
    if pins:
        gap = min([math.dist(a[:2], c[:2]) for a in pins for c in pins if a is not c] or [30.]); down = np.zeros_like(X); bell = lambda d, w: np.exp(-(d / w) ** 2)
        for i, (x, y, r) in enumerate(pins):
            down += bell(np.clip(np.hypot(X - x, Y - y) - r * .9, 0, None), gap * .24) ** 3
            for x1, y1, _ in pins[i + 1:]:
                if math.dist((x, y), (x1, y1)) < gap * 1.25: down += (.60 * bell(far(X, Y, [(x, y), (x1, y1)], False)[0], gap * .20)) ** 3       # a soft valley from button to button
        h = h * (1 - b["pull"] * blur(np.minimum(down, 1.3) ** (1 / 3), 1.2 / cell))
    if b["seams"]:
        down = np.zeros_like(X)
        for q in b["seams"]: down = np.maximum(down, np.exp(-(far(X, Y, q, False)[0] / 4.2) ** 2))
        h = h * (1 - .5 * b["pull"] * blur(down, .8 / cell))
    return b["high"] * h


def field(b, X, Y):
    """The one broad field, about a third of the cushion, where a hand went over it and the pile lies the other way. It comes in from the upper left and ends in a soft round; no two end alike."""
    xs, ys = zip(*b["p"]); hw, hh = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2; u, v = (X - min(xs)) / hw - 1, (Y - min(ys)) / hh - 1; a, c, far_ = b["way"]; g = (hw * 1.7 + hh * 2.9 + len(b["p"])) % 6.283; r = math.radians(24 * math.sin(g * 3)); u, v = u - a, v - c; u, v = u * math.cos(r) + v * math.sin(r), v * math.cos(r) - u * math.sin(r)
    q = np.arctan2(v, u); d = np.hypot(u * (.92 + .16 * math.sin(g)), v * (1.18 + .20 * math.cos(g * 2))) * (1 + .13 * np.sin(2 * q + g) + .08 * np.sin(3 * q + g * 2)) / far_; small = float(step(17, 9, min(hw, hh)))
    return step(1.02 + .25 * small, .22 - .2 * small, d) * (1 - .38 * small)


def noise(X, Y, wide, seed):
    """Soft, uneven patches, -1 to 1."""
    r = np.random.default_rng(seed); out = np.zeros_like(X)
    for i in range(7): a = r.uniform(0, 2 * math.pi); f = r.uniform(.7, 1.6) / wide; out += np.sin((X * math.cos(a) + Y * math.sin(a)) * f * 2 * math.pi + r.uniform(0, 6.3) + 1.2 * np.sin((X * math.sin(a) - Y * math.cos(a)) * f * 3 + i))
    return out / 4


def build(bodies, k, seed=5, size=101.):
    def lay(k, c, s, n):
        g = (np.arange(n) + .5) / k; X, Y = np.meshgrid(((g - 54) / s + c[0]).astype(F), ((g - 54) / s + c[1]).astype(F)); z = np.full((n, n), FAR, F); N = np.zeros((n, n, 3), F); N[..., 2] = 1; M = np.zeros((n, n), np.int8); E = np.zeros((n, n), F); L = np.zeros((n, n), F); Q = np.zeros((n, n), F); tops = {}
        for b in bodies:
            if b["kind"] == "pad":
                on_ = far(X, Y, b["p"], True)[4]
                for h in b["holes"]: on_ &= ~far(X, Y, h, True)[4]
                t = height(b, X, Y) if k > 2 else np.zeros_like(X); cell = float(X[0, 1] - X[0, 0]); gy, gx = np.gradient(t, cell); l = np.sqrt(gx * gx + gy * gy + 1); x, y, up = -gx / l, gy / l, 1 / l; h = np.where(on_, b["z"] + t, FAR); e = np.full_like(X, 9)
                for bx, by, r in b["pins"]: i, j = np.unravel_index(np.argmin(np.hypot(X - bx, Y - by)), X.shape); tops[bx, by] = b["z"] + t[i, j]
            elif b["kind"] == "stud": h, x, y, up, e = body(ball(b["x"], b["y"], b["r"], B, 0), X, Y); h = np.where(h > FAR / 2, tops[b["x"], b["y"]] + 4 + h * .8, FAR)
            else:
                h, x, y, up, e = body(b, X, Y)
                if b.get("laid"): h = np.where((h > FAR / 2) & (z > FAR / 2), z + (h - b["z"]) * .8, FAR)
            on = h > (FAR / 2 if b.get("over") else z); z = np.where(on, h, z); N[on] = np.stack([x, y, up], -1)[on]; M[on] = b["m"]; E[on] = e[on]; L[on] = field(b, X, Y)[on] if b["kind"] == "pad" and k > 2 else 0; Q[on] = np.clip(1 - t / b["high"], 0, 1)[on] if b["kind"] == "pad" and k > 2 else 0
        return z, N, M, E, X, Y, L, Q
    z, *_, X, Y, _, _ = lay(2, (54, 54), .7, 216); on = z > FAR / 2; x0, x1, y0, y1 = X[on].min(), X[on].max(), Y[on].min(), Y[on].max(); s = size / max(x1 - x0, y1 - y0); n = round(108 * k)
    z, N, M, E, X, Y, L, Q = lay(k, ((x0 + x1) / 2, (y0 + y1) / 2), s, n); on = z > FAR / 2; ks = k * s; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]
    # the lamp, with real shadows
    lit = np.ones((n, n), F); pad_ = np.where(on, z, -200).astype(F)
    for q in np.concatenate([np.linspace(.8, 10, 14), np.linspace(11, 26, 12)]):
        dx, dy = round(q * SUN[0] * ks), round(-q * SUN[1] * ks); sh = np.full_like(pad_, -200); ya, yb = max(0, -dy), min(n, n - dy); xa, xb = max(0, -dx), min(n, n - dx)
        if ya >= yb or xa >= xb: break
        sh[ya:yb, xa:xb] = pad_[ya + dy:yb + dy, xa + dx:xb + dx]; lit = np.minimum(lit, 1 - np.clip((sh - (z + q * SUN[2])) / (.6 + q * .14), 0, 1) * (1 - step(12, 26, q)))
    lit = blur(lit, .6 * ks); base = np.where(on, z, z[on].min() - 4).astype(F); near = np.ones((n, n), F)
    for r, much in ((1.4, .20), (4., .07), (9, .025)): near *= np.exp(-much * np.clip(blur(base, r * ks) - base, 0, None))
    for i in range(3): q = blur(np.where(M == B, N[..., i], 0).astype(F), .45 * ks) / np.maximum(blur((M == B).astype(F), .45 * ks), 1e-3); N[..., i] = np.where((M == B) & (E > .7), q, N[..., i])
    l = np.sqrt((N * N).sum(-1)); nx, ny, nz = N[..., 0] / l, N[..., 1] / l, N[..., 2] / l
    # velvet is matte: the lamp runs over it in wide, soft fields, brightest where the cloth turns up to it or away from us; where a hand brushed it the pile leans the other way
    a = math.radians(14); X1, Y1 = X * math.cos(a) + Y * math.sin(a), (Y * math.cos(a) - X * math.sin(a)) * .42; hand = step(-.42, .42, noise(X1, Y1, 46, seed)) - .5
    facing = np.clip(nx * SUN[0] + ny * SUN[1] + nz * SUN[2], 0, 1); lamp = np.clip((nx * SUN[0] + ny * SUN[1] + nz * SUN[2] + .55) / 1.55, 0, 1); side = np.clip(1 - nz, 0, 1); soft = blur(lit, 1.6 * ks)
    r = np.random.default_rng(3); nap = np.zeros((n, n), F)
    for wide, much in ((.18, .8), (.40, 1.)): q = blur(r.normal(0, 1, (n, n)).astype(F), max(wide * ks * .5, 1)); nap += much * q / q.std()
    away = side ** .8 * (.40 + .60 * np.clip(.55 + .6 * ny - .45 * nx, 0, 1))                                    # toward the edge that turns away from us the pile brightens
    rim = Q ** 1.7 * step(.985, .80, Q) * (.62 + .38 * np.clip(.5 - .5 * ny + .4 * nx, 0, 1))
    v = (.06 + .34 * rim + .30 * lamp ** 1.25 + .46 * L * (.55 + .45 * lamp) + .50 * away + .07 * hand) * (.62 + .38 * soft) * (.55 + .45 * near) * (1 + .024 * nap) + .010 * nap; v = np.where(v > .58, .58 + .36 * np.tanh((v - .58) / .42), v); green = ramp(GREEN, np.clip(v, 0, 1))      # the light never runs flat
    # brass: what a round polished rod sees in the lounge, by the direction it looks
    ry = 2 * nz * ny; rx = 2 * nz * nx; rz = 2 * nz * nz - 1
    g = .37 + .15 * ry - .07 * rx + .60 * np.exp(-((rx + .45) ** 2 / .20 + (ry - .60) ** 2 / .20)) + .22 * np.exp(-(rx + .55) ** 2 / .12) * step(-.9, .2, ry) + .17 * np.exp(-((rx - .40) ** 2 / .5 + (ry + .72) ** 2 / .16))      # one lamp, a pale wall beside it, and low the warm floor
    g = g * (.62 + .38 * lit) * (.45 + .55 * near) * (1 - .62 * step(.50, .08, nz)); rand = blur(on.astype(F), .9 * ks); g = g * (1 - .62 * step(.80, .56, rand))                                  # at its very outside the brass sees the dark room: a thin brown line
    gold = ramp(GOLD, np.clip(g, 0, 1))
    cream = lin("#F6E7C6") * (np.array([1.04, 1, .92], F) * (.42 + .80 * facing * lit)[..., None] * near[..., None])
    pic = np.where((M == V)[..., None], green, np.where((M == B)[..., None], gold, cream)); return np.clip(pic, 0, 1), on.astype(F)


# ---- the things

def wavy(x, y0, y1, w): return [(x + w * math.sin(i / 20 * 2 * math.pi), y0 + (y1 - y0) * i / 20) for i in range(21)]
def grid(xs, ys): return [(x, y) for y in ys for x in xs]
def _phone():
    """The receiver from its side: grip and both ears seen from the same place, the ears turned in toward each other."""
    def ear(y, d):
        turn = lambda q: turned(q, d, 66, y); return pad(turn(rnd([(76, y - 12), (47, y - 14), (47, y + 14), (76, y + 12)], 7)), 12, 17) + pad(turn(box(36, y - 17, 13, 34, 6)), 8, 22, 3.8)
    return spin(pad(curve("64,11 76,14 87,30 91,54 87,78 76,94 64,97 60,84 66,72 69,54 66,36 60,24", True), 17, 0) + ear(20, -14) + ear(88, 14), 42)
def _messages(): return pad(curve("54,10 88,16 101,44 88,72 60,79 46,83 21,102 20,74 8,60 7,38 22,16", True), 19, 0, buttons=((31, 45), (54, 45), (77, 45)), size=6, seams=("10,45 31,45", "77,45 98,45"), way=(-.42, -.50, 1.))
def _camera(): return pad(box(5, 26, 98, 66, 15), 22, 0, buttons=[(x, y, 3.6) for x, y in ((19, 42), (89, 42), (19, 77), (89, 77))], way=(-.60, -.35, .95)) + pad(rnd("34,27 40,12 68,12 74,27", 5), 9, -5) + rod("17,22 24,22", 10, -3) + pad(disc(54, 59, 22.5), 11, 26, 5) + ring(54, 59, 9.5, 3.8, 36) + [ball(54, 59, 3.8, B, 36)]
def _calendar(): return pad(box(8, 20, 92, 81, 14), 22, 0, buttons=[(x, y, 9 if (x, y) == (64, 65) else 5.2) for x, y in grid((24, 44, 64, 84), (46, 65, 84))], pull=.75) + rod("13,23 95,23", 16, 6) + [tube([(x, 9), (x, 25)], 9, B, 12) for x in (32, 76)]
def _music():
    head = lambda x, y: pad(turned(disc(x, y, 18, 14), -20, x, y), 16, 8)
    return rod("40,84 40,24", 7) + rod("94,74 94,14", 7) + pad(rnd("37,20 97,6 97,27 37,41", 4), 14, 3) + head(25, 86) + head(79, 76)
def _clock():
    bell = lambda x, d: pad(turned(rnd([(x - 17, 30), *[(x - 17 * math.cos(math.pi * i / 12), 30 - 17 * math.sin(math.pi * i / 12)) for i in range(1, 12)], (x + 17, 30)], 3), d, x, 30), 9, -8)
    return rod("28,88 18,103", 9, -8) + rod("80,88 90,103", 9, -8) + rod("54,22 54,8", 6, -12) + bell(26, -38) + bell(82, 38) + pad(disc(54, 61, 41), 12, 0, holes=(disc(54, 61, 26),)) + face(disc(54, 61, 27), -4) + [ball(54 + 20 * math.sin(a), 61 - 20 * math.cos(a), 2.4, B, -1) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)] + rod("54,61 54,44", 5, 4) + rod("54,61 66,68", 6, 5) + [ball(54, 61, 4.6, B, 6)]

def _car():
    wheel = lambda x: pad(disc(x, 82, 14.5), 9, 16, 6) + [ball(x, 82, 5, B, 22)]; glass = lambda q: [plate(P(q), 4, C, 17, 0.), tube(P(q), 3.6, B, 18, True)]
    return pad(rnd("26,52 39,23 69,23 87,52", 9), 13, -2) + glass(rnd("37,49 45,31 53,31 53,49", 3)) + glass(rnd("60,49 60,31 67,31 76,49", 3)) + pad(rnd("4,64 9,49 30,46 80,46 99,53 104,66 102,82 6,82", 9), 18, 2, seams=("56,52 56,78",)) + wheel(28) + wheel(81) + rod("49,60 58,60", 5, 20) + [ball(100, 63, 5.5, B, 8)]
def _bank(): return pad(rnd("54,5 104,37 4,37", 7), 14, 4) + [ball(54, 26, 5, B, 16)] + [q for x in (22, 54, 86) for q in pad(box(x - 9.5, 45, 19, 40, 5), 10, -2, 4.2)] + rod("10,44 98,44", 8, 3) + pad(box(4, 86, 100, 17, 8), 11, 3, 5.6)
def _coffee(): return [tube(disc(81, 56, 14), 7.5, B, -4, True)] + pad(rnd("16,38 82,38 79,66 64,87 34,87 19,66", 14), 20, 0, buttons=((49, 63, 5),)) + rod("17,38 81,38", 11, 6) + bolster("12,97 86,97", 15, 11, 4, 5.6) + rod(wavy(38, 27, 5, 4), 6) + rod(wavy(60, 27, 5, 4), 6)
def _pets():
    """A sitting cat from the front."""
    eye = lambda x: [ball(x, 36, 6.4, B, 29), ball(x, 36, 3.1, V, 35)]; a = [math.radians(d) for d in range(-14, 195, 12)]
    head = [(82, 3)] + [(54 + 33 * math.cos(q), 34 + 26 * math.sin(q)) for q in a] + [(26, 3), (43, 12), (65, 12)]
    return bolster(curve("64,92 88,95 101,84 101,69 94,56"), 14, 11, -16, 5) + pad(curve("40,50 68,50 79,68 86,88 78,102 54,103 30,102 22,88 29,68", True), 22, 0, way=(-.35, -.30, 1.)) + pad(disc(43, 98, 11, 7), 8, 18, 3.6) + pad(disc(65, 98, 11, 7), 8, 18, 3.6) + rod(curve("36,57 45,63 54,65 63,63 72,57"), 5.4, 19) + pad(rnd(head, 5), 18, 16, way=(-.78, -.42, 1.05)) + [ball(54, 67, 5, B, 26)] + eye(41) + eye(67) + [plate(rnd("50.5,46 57.5,46 54,50.5", 2), 4, B, 33)]

def cloud(circles, x, y, base):
    """One outline round several circles, flat below."""
    out = []
    for i in range(120):
        a = math.radians(3 * i); r = 1.
        while (any(math.hypot(x + r * math.cos(a) - cx, y + r * math.sin(a) - cy) < cr for cx, cy, cr in circles) or circles[0][0] < x + r * math.cos(a) < circles[-1][0] and r * math.sin(a) > 0) and y + r * math.sin(a) < base: r += .1
        out.append((x + r * math.cos(a), y + r * math.sin(a)))
    return out
def dome(x, y, w, h, r=5): return rnd([(x - w, y), *[(x - w * math.cos(math.pi * i / 16), y - h * math.sin(math.pi * i / 16)) for i in range(1, 16)], (x + w, y)], r)
def leaf(x, y, long, wide, deg):
    """A leaf that grows from x, y; its middle line presses in."""
    t = [i / 14 for i in range(15)]; q = [(x + wide / 2 * math.sin(math.pi * s ** .8), y - long * s) for s in t] + [(x - wide / 2 * math.sin(math.pi * s ** .8), y - long * s) for s in t[::-1][1:-1]]; return turned(q, deg, x, y), turned([(x, y - 6), (x, y - long + 7)], deg, x, y)
def bust(x, head, r, y, w, base, z): return pad(rnd([(x - w, base), *[(x - w * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), base - (base - y) * math.sin(a) ** .72) for a in (math.pi * i / 20 for i in range(1, 20))], (x + w, base)], 5), 13, z) + [ball(x, head, r, B, z + 4)]

def _mail(): return pad(box(4, 20, 100, 70, 9), 17, 0, seams=("12,83 40,62", "96,83 68,62")) + over(pad(rnd("6,22 102,22 54,70", 8), 10, 14, 4.8, buttons=((54, 53, 5.4),), way=(-.35, -.55, 1.0)))
def _photos(): return panel(box(5, 14, 98, 82, 11), 7.2, 0) + pad(rnd("10,90 10,68 38,42 70,90", 6), 12, 5, 4.6, way=(-.1, -.45, 1.0)) + pad(rnd("46,90 74,54 98,76 98,90", 6), 11, 11, 4.6) + [ball(74, 34, 9, B, 6)]
def _maps():
    pin = [(54 + 34 * math.cos(math.radians(d)), 39 + 34 * math.sin(math.radians(d))) for d in range(152, 389, 8)] + [(57, 97), (51, 97)]
    return [tube(disc(54, 97, 25, 7), 5, B, -10, True)] + pad(pin, 18, 0, holes=(disc(54, 39, 13),), way=(-.5, -.45, .95))
def _video(): return pad(disc(24, 25, 19), 9, -3, 5, holes=(disc(24, 25, 5.5),)) + pad(disc(62, 25, 19), 9, -3, 5, holes=(disc(62, 25, 5.5),)) + pad(rnd("74,62 103,46 103,94 74,78", 7), 11, -3, 5.4) + pad(box(4, 45, 74, 52, 10), 17, 0, buttons=((41, 71, 5),))
def _browser():
    bow = [(54 + 46 * math.cos(math.radians(d)), 45 + 46 * math.sin(math.radians(d))) for d in range(-68, 113, 6)]
    return rod(bow, 6.4, -4) + rod("54,88 54,99", 8, -6) + bolster("30,101 78,101", 14, 9, 0, 5) + pad(disc(54, 45, 37), 24, 0, 5.6, way=(-.42, -.40, 1.0)) + laid(curve("54,9 38,26 34,45 38,64 54,81"), 3.8) + laid(curve("54,9 70,26 74,45 70,64 54,81"), 3.8) + laid(curve("18,45 36,50 54,52 72,50 90,45"), 3.8)
def _files(): return pad(rnd("6,18 40,18 50,29 102,29 102,86 6,86", 6), 8, -10, 5.4) + face(box(14, 34, 80, 40, 3), 0) + pad(box(3, 44, 102, 52, 9), 17, 5, seams=("22,56 22,86", "86,56 86,86")) + panel(box(38, 61, 32, 17, 3), 3.8, 21)
def _weather():
    sun = [q for d in (-80, -40, 0, 40, 80) for q in rod(turned("76,3 76,-5", d, 76, 32), 5.5, -14)]
    return sun + [ball(76, 32, 21, B, -20)] + pad(cloud(((27, 60, 21), (50, 45, 25), (79, 60, 19)), 54, 62, 79), 19, 0, seams=(curve("30,45 40,47 46,55"), curve("76,46 68,50 64,58")), pull=.8, way=(-.25, -.40, 1.0)) + rod("32,89 28,99", 6.5) + rod("54,89 50,99", 6.5) + rod("76,89 72,99", 6.5)
def _settings():
    q = [(54 + r * math.sin(math.radians(45 * i + d)), 54 - r * math.cos(math.radians(45 * i + d))) for i in range(8) for r, d in ((50, -9.5), (50, 9.5), (39, 13), (39, 32))]
    return pad(rnd(q, 3), 16, 0, 5.8, holes=(disc(54, 54, 14),), seams=(disc(54, 54, 28) + [(82, 54)],), way=(-.45, -.45, .95))
def _store():
    out = pad(box(12, 40, 84, 62, 5), 11, -14) + panel(rnd("58,102 58,64 82,64 82,102", 4), 4.6, -3) + panel(box(22, 64, 26, 20, 3), 4.6, -3) + [ball(77, 84, 2.6, B, 2)]
    for i in range(5): x = 5 + 19.8 * i; out += pad(rnd([(x, 14), (x + 19, 14), *[(x + 9.5 + 9.5 * math.cos(math.pi * j / 10), 43 + 9.5 * math.sin(math.pi * j / 10)) for j in range(11)]], 2), 10, 2, 4, way=(-.2, -.35 + .1 * (i % 3), 1.1))
    return out + rod("7,13 101,13", 8, 8)
def pencil(z): return pad(box(45, 6, 18, 62, 5), 9, z, 4.8) + [plate(rnd("45,70 63,70 54,92", 2), 9, B, z)] + laid("46,18 62,18", 4)
def _notes(): return panel(box(8, 8, 78, 95, 8), 6.4, 0) + over(pad(box(5, 4, 84, 24, 7), 11, 4, 5.4, way=(-.45, -.3, 1.0))) + rod("22,42 62,42", 4.4, 3) + rod("22,57 52,57", 4.4, 3) + rod("22,72 44,72", 4.4, 3) + place(pencil(16), 34, 21, 18)
def _calculator():
    sign = lambda x, y, *q: [b for d in q for b in laid(turned([(x - 8, y), (x + 8, y)], d, x, y), 5)]
    return pad(box(12, 3, 84, 102, 13), 18, 0, seams=("54,44 54,98", "18,71 90,71"), way=(-.35, -.05, .9)) + panel(box(24, 14, 60, 21, 5), 4.4, 17) + sign(35, 56, 0, 90) + sign(73, 56, 0) + sign(35, 86, 45, 135) + laid("65,82 81,82", 5) + laid("65,90 81,90", 5)
def _games(): return pad(curve("28,28 54,33 80,28 97,40 105,76 95,90 79,76 54,71 29,76 13,90 3,76 11,40", True), 20, 0, buttons=((77, 41, 4), (77, 59, 4), (68, 50, 4), (86, 50, 4)), way=(-.35, -.45, .9)) + laid("22,50 42,50", 7) + laid("32,40 32,60", 7)
def _health():
    arc = [(78 + 26 * math.cos(math.radians(d)), 33 + 26 * math.sin(math.radians(d))) for d in range(-152, 41, 8)]; q = [(54, 25)] + arc + [(57, 97), (51, 97)] + [(108 - x, y) for x, y in arc[::-1]]
    return pad(rnd(q, 5), 23, 0, way=(-.50, -.50, .95)) + laid("5,48 34,48 43,31 56,70 65,48 103,48", 5.2)
def _contacts(): return [b for y in (26, 54, 82) for b in rod([(6, y), (28, y)], 7, 9)] + pad(box(14, 4, 88, 100, 11), 16, 0, way=(-.45, -.45, 1.0)) + laid("31,8 31,100", 4) + [ball(66, 40, 13, B, 13), plate(dome(66, 82, 24, 24, 5), 9, B, 17, .06)] + [b for y in (26, 54, 82) for b in rod([(6, y), (22, y)], 7, 13)]
def _wallet(): return pad(curve("16,42 34,32 54,29 74,32 92,42 104,68 97,94 76,102 54,103 32,102 11,94 4,68", True), 22, 0, seams=("38,42 33,72", "54,40 54,74", "70,42 75,72"), pull=.8, way=(-.45, -.10, .9)) + rod(curve("13,46 31,31 54,26 77,31 95,46"), 9, 8) + [ball(47.5, 15, 7.5, B, 8), ball(60.5, 15, 7.5, B, 12)]
def _shopping(): return pad(rnd("15,34 93,34 102,103 6,103", 8), 20, 0, buttons=((35, 47, 4.6), (73, 47, 4.6)), way=(-.30, .05, .9)) + rod(curve("35,47 35,20 44,7 54,5 64,7 73,20 73,47"), 6.6, 20) + rod("73,49 80,62", 3.4, 22) + [plate(turned(rnd("74,66 80,60 86,66 86,86 74,86", 2), -14, 80, 62), 6, B, 22, .04)]
def _food(): return pad(box(8, 78, 92, 21, 9), 13, -2, 5.6) + face(rnd("6,66 102,66 100,76 70,76 58,86 46,76 8,76", 3), 6) + rod([(8 + i * 2.3, 61 + 3 * math.sin(i * .95)) for i in range(41)], 7.5, 7) + pad(dome(54, 56, 49, 47, 9), 21, 2, buttons=((30, 38, 3.2), (45, 23, 3.2), (59, 36, 3.2), (70, 22, 3.2), (83, 39, 3.2)), pull=.4, way=(-.35, -.35, .95))
def _flights(): return spin(pad(rnd("54,34 104,68 104,82 54,68 4,82 4,68", 5), 9, -7, 5.4) + pad(rnd("54,82 76,97 76,107 54,101 32,107 32,97", 4), 6, -7, 4.8) + pad(curve("54,0 63,16 64,50 62,84 54,106 46,84 44,50 45,16", True), 14, 5, 5.4, way=(-.2, -.3, 1.0)), 42)
def _travel(): return rod("37,32 37,7 71,7 71,32", 6.4, -8) + [ball(34, 101, 6.5, B, -4), ball(74, 101, 6.5, B, -4)] + pad(box(17, 28, 74, 70, 11), 19, 0, seams=("38,48 70,48", "38,76 70,76"), way=(-.4, -.4, .9)) + laid("36,29 36,97", 5) + laid("72,29 72,97", 5)
def _train():
    wheel = lambda x, y, r: over(pad(disc(x, y, r), 7, 14, 5)) + [ball(x, y, r * .3, B, 20)]
    return [plate(rnd("17,16 41,16 35,42 23,42", 3), 10, B, -2)] + [ball(52, 40, 8, B, -2)] + pad(box(8, 38, 60, 40, 15), 17, 0, way=(-.3, -.45, 1.0)) + laid("26,38 26,78", 4.6) + laid("44,38 44,78", 4.6) + over(pad(box(60, 18, 40, 64, 6), 15, 6)) + panel(box(70, 30, 20, 20, 4), 4.2, 14) + rod("54,17 105,17", 9, 6) + rod("4,83 102,83", 6, 4) + wheel(23, 90, 12.5) + wheel(50, 90, 12.5) + wheel(82, 86, 17)
def _fitness():
    side = lambda s: [b for x, y, w, h, z in ((14, 16, 24, 76, 2), (-3, 30, 19, 48, -2)) for b in pad(box(x if s else 108 - x - w, y, w, h, 8), 13, z, 5.4, way=(-.3, -.35, 1.0))]
    return spin(rod("-10,54 118,54", 9, -4) + rod("38,54 70,54", 12, 0) + side(1) + side(0), -32)
def _news(): return pad(box(72, 26, 34, 72, 7), 10, -8, 5.4) + panel(box(4, 8, 82, 90, 7), 6.4, 0) + rod("18,24 72,24", 8.5, 3) + over(pad(box(16, 38, 40, 34, 5), 11, 3, 4.4, way=(-.4, -.4, 1.0))) + rod("64,42 74,42", 4.4, 3) + rod("64,55 74,55", 4.4, 3) + rod("64,68 74,68", 4.4, 3) + rod("18,84 73,84", 4.4, 3)
def _books():
    book = lambda x, y, w, z: pad(box(x, y, w, 98 - y, 5), 13, z, 5.4, way=(-.2, -.25, 1.1)) + laid([(x, y + 15), (x + w, y + 15)], 4.4) + laid([(x, 83), (x + w, 83)], 4.4)
    return book(4, 10, 28, 0) + book(34, 26, 24, 0) + over(place(book(62, 18, 25, 2), -13, 17, -3, 74, 98)) + rod("3,102 112,102", 6.5, 0)
def _recorder(): return pad(box(3, 18, 102, 72, 10), 15, 0, holes=(disc(33, 60, 9), disc(75, 60, 9)), way=(-.4, -.2, .9)) + panel(box(17, 28, 74, 15, 4), 4, 12) + laid("28,88 34,76 74,76 80,88", 4.2)
def _podcasts(): return rod(curve("22,40 25,62 38,76 54,80 70,76 83,62 86,40"), 7, -4) + rod("54,80 54,98", 8, -4) + bolster("32,100 76,100", 15, 9, 0, 5) + pad(box(34, 2, 40, 66, 20), 19, 2, way=(-.35, -.45, 1.0)) + laid("34,28 74,28", 4.4) + laid("34,41 74,41", 4.4)
def _radio(): return rod("26,38 88,8", 5, -8) + [ball(88, 8, 5, B, -6)] + pad(box(3, 32, 102, 66, 12), 18, 0, way=(.25, -.35, .8)) + over(pad(disc(34, 65, 21), 9, 15, 5, buttons=((34, 65, 5),))) + panel(box(64, 45, 31, 15, 4), 4, 16) + [ball(80, 78, 8.5, B, 14)]
def _tv(): return rod("54,26 34,6", 5, -6) + rod("54,26 76,6", 5, -6) + [ball(34, 6, 4.4, B, -5), ball(76, 6, 4.4, B, -5)] + rod("27,86 19,103", 7, -6) + rod("81,86 89,103", 7, -6) + pad(box(2, 22, 104, 70, 13), 17, 0, way=(-.6, .25, .9)) + panel(box(15, 33, 60, 48, 12), 5, 12) + [ball(89, 44, 5, B, 14), ball(89, 60, 5, B, 14)]
def _translate():
    one = pad(rnd("2,4 62,4 62,58 30,58 13,74 14,58 2,58", 8), 14, 0, 5.4, way=(-.4, -.45, 1.0)) + laid("20,46 32,16 44,46", 5.2) + laid("25,36 39,36", 4.6)
    return one + pad(rnd("42,38 106,38 106,94 96,94 97,107 80,94 42,94", 8), 14, 14, 5.4, way=(-.3, -.35, 1.0)) + laid("74,46 74,51", 4.6) + laid("57,57 91,57", 4.6) + laid(curve("84,58 77,73 58,86"), 4.6) + laid(curve("64,58 71,73 90,86"), 4.6)
def _school():
    glass = "42,8 66,8 66,38 97,88 90,102 18,102 11,88 42,38"
    return [tube(rnd(glass, 6), 6.4, B, 0, True)] + pad(rnd("29,59 79,59 97,88 90,102 18,102 11,88", 6), 16, 0, buttons=((40, 86, 4), (64, 78, 5)), way=(-.4, -.3, .95)) + rod("37,8 71,8", 9, 3)
def _drawing():
    q = curve("54,8 88,15 105,42 98,64 78,68 72,80 78,94 60,101 26,93 5,64 12,28", True)
    return pad(q, 14, 0, buttons=((27, 46, 6), (44, 27, 6), (68, 25, 6), (87, 42, 6)), holes=(disc(40, 74, 8.5),), pull=.5, way=(-.2, -.05, .9)) + rod("66,64 102,102", 6, 18, 5) + pad(turned(curve("60,40 67,54 64,66 56,66 53,54", True), -45, 60, 60), 8, 18, 4)
def _recipes(): return rod(curve("16,54 3,55 3,71 17,72"), 7, -4) + rod(curve("92,54 105,55 105,71 91,72"), 7, -4) + pad(dome(54, 41, 39, 23, 5), 12, -3, 5.4) + [ball(54, 11, 7.5, B, -2)] + pad(rnd("13,44 95,44 93,90 84,101 24,101 15,90", 8), 21, 0, seams=("36,54 36,92", "72,54 72,92"), way=(-.42, -.45, .95)) + rod("10,44 98,44", 8.5, 5)
def _tickets():
    bite = lambda y, s: [(74 - 8 * math.cos(math.pi * i / 10) * s, y + s * 8 * math.sin(math.pi * i / 10)) for i in range(11)]; q = [(3, 30), *bite(30, 1), (105, 30), (105, 78), *bite(78, -1), (3, 78)]
    tear = lambda z: [ball(74, y, 2.5, B, z) for y in (47, 54, 61)]
    return place(panel(q, 5.2, -8) + tear(-4), 20, 0, -17) + place(pad(q, 13, 6, 5.6, buttons=((36, 54, 5),), way=(-.45, -.35, .95)) + [b for y in (45, 54, 63) for b in laid([(74, y - 1.6), (74, y + 1.6)], 5)], -14, 0, 14)
def _flashlight(): return spin(rod("54,3 54,-10", 6.4) + rod("30,3 22,-8", 6.4) + rod("78,3 86,-8", 6.4) + pad(box(37, 42, 34, 66, 10), 16, 0, buttons=((54, 66, 6),), way=(-.3, -.1, 1.0)) + pad(rnd("24,18 84,18 73,46 35,46", 5), 15, 4, way=(-.35, -.35, 1.0)) + rod("22,16 86,16", 9, 9), 40)
def _compass():
    needle = pad(rnd("54,15 65,54 43,54", 3), 8, 12, 4.4) + [plate(rnd("43,55 65,55 54,93", 3), 9, B, 13, .05), ball(54, 54, 5, B, 17)]
    return pad(disc(54, 54, 50), 13, 0, holes=(disc(54, 54, 31),), buttons=((54, 13.5, 3.6), (94.5, 54, 3.6), (54, 94.5, 3.6), (13.5, 54, 3.6)), pull=.4, way=(-.55, -.55, .85)) + spin(needle, 38)
def _scanner(): return [b for d in (0, 90, 180, 270) for b in rod(turned("7,30 7,7 30,7", d), 8)] + panel(box(20, 15, 68, 78, 7), 5.4, 0) + rod("35,33 73,33", 5.4, 3) + rod("35,75 60,75", 5.4, 3) + over(bolster("9,54 99,54", 14.5, 10, 6, 4.8))
def _passwords(): return spin(rod("54,50 54,110", 10, -2) + rod("54,88 74,88", 9, -2) + rod("54,105 71,105", 9, -2) + pad(disc(54, 26, 31), 15, 0, holes=(disc(54, 20, 9),), way=(-.5, -.2, .95)) + rod("44,60 64,60", 7, 2), 38)
def _security(): return rod([(32, 52), *[(54 - 22 * math.cos(math.pi * i / 16), 27 - 22 * math.sin(math.pi * i / 16)) for i in range(17)], (76, 52)], 10, -4) + pad(box(12, 44, 84, 60, 13), 21, 0, seams=("26,54 26,94", "82,54 82,94"), way=(-.35, -.4, .95)) + laid("54,70 54,87", 7) + [ball(54, 69, 8, B, 18)]
def _assistant(): return rod("54,32 54,14", 6, -4) + [ball(54, 9, 7.5, B, -4)] + rod("5,54 5,74", 9, -4) + rod("103,54 103,74", 9, -4) + pad(box(9, 28, 90, 72, 21), 18, 0, way=(-.4, -.55, .9)) + panel(box(22, 45, 64, 38, 14), 5, 14) + [ball(42, 64, 6.6, B, 14), ball(66, 64, 6.6, B, 14)]
def _search(): return bolster("73,73 97,97", 23, 12, -2, 5.6) + rod("67,67 71,71", 11, -2) + pad(disc(43, 43, 40), 13, 0, 5.8, holes=(disc(43, 43, 24),), way=(-.5, -.5, .95))
def arrow(x, y, z, high=11): return pad([(x + a, y + b) for a, b in rnd("-12,0 12,0 12,30 31,30 0,62 -31,30 -12,30", 4)], high, z, 5.6, way=(-.35, -.35, 1.0))
def _downloads(): return pad(rnd("3,56 24,56 34,76 74,76 84,56 105,56 105,103 3,103", 7), 15, 0, seams=("28,70 28,98", "80,70 80,98"), way=(-.55, -.1, .85)) + arrow(54, 3, 12)
def _cloud(): return pad(cloud(((25, 58, 22), (51, 38, 29), (84, 56, 21)), 54, 58, 78), 20, 0, way=(-.35, -.45, .95)) + rod("54,103 54,58", 8, 22) + rod("38,70 54,53 70,70", 8, 22)
def _home(): return pad(box(76, 9, 16, 34, 3), 7, -14, 4.8) + pad(box(16, 44, 76, 59, 6), 14, -4, way=(-.5, .1, .9)) + panel(rnd([(42, 103), (42, 78), *[(54 - 12 * math.cos(math.pi * i / 10), 78 - 12 * math.sin(math.pi * i / 10)) for i in range(1, 10)], (66, 78), (66, 103)], 2), 4.6, 9) + [ball(61, 88, 2.6, B, 14)] + pad(rnd("54,4 107,55 1,55", 8), 14, 6, buttons=((54, 37, 5),), way=(-.25, -.05, 1.0))
def _people(): return bust(20, 47, 12.5, 63, 19, 95, -10) + bust(88, 47, 12.5, 63, 19, 95, -10) + bust(54, 31, 17, 52, 29, 102, 6)
def _meetings():
    say = rnd("8,2 100,2 100,42 84,42 82,54 68,42 40,42 27,55 24,42 8,42", 6)
    return pad(say, 15, 2, 5.6, way=(-.45, -.35, .95)) + laid("26,16 82,16", 4.6) + laid("26,29 64,29", 4.6) + bust(25, 68, 11.5, 82, 22, 105, 0) + bust(83, 68, 11.5, 82, 22, 105, 0)
def _plants():
    out = []
    for long, wide, d, z in ((50, 23, -66, -8), (50, 23, 66, -8), (60, 25, -33, -3), (60, 25, 33, -3), (66, 27, 0, 3)): q, rib = leaf(54, 71, long, wide, d); out += pad(q, 9, z, 4.8, seams=(rib,), pull=.8, way=(-.35, -.25, 1.1))
    return out + pad(rnd("28,76 80,76 73,104 35,104", 6), 14, 4, way=(-.45, -.3, 1.0)) + rod("25,73 83,73", 9, 12)
def blunt(q, n=2):
    """Corners a little rounder, all else as it is."""
    for _ in range(n): q = [((q[i - 1][0] + 2 * p[0] + q[(i + 1) % len(q)][0]) / 4, (q[i - 1][1] + 2 * p[1] + q[(i + 1) % len(q)][1]) / 4) for i, p in enumerate(q)]
    return q
def _sleep():
    """The moon, sunk a little into a tufted pillow."""
    x, y, r, u, v, c = 51, 35, 36, 66, 25, 27; go = lambda x, y, r: [(x + r * math.cos(math.radians(d)), y + r * math.sin(math.radians(d))) for d in range(360)]
    def run(q): j = max(range(len(q)), key=lambda i: math.dist(q[i], q[i - 1])); return q[j:] + q[:j]
    a = run([q for q in go(x, y, r) if math.dist(q, (u, v)) > c]); b = run([q for q in go(u, v, c) if math.dist(q, (x, y)) < r])
    if math.dist(a[-1], b[0]) > math.dist(a[-1], b[-1]): b = b[::-1]
    q = []
    for (x0, y0), (x1, y1), (sx, sy) in (((2, 63), (106, 63), (0, 4)), ((106, 63), (106, 110), (-8, 0)), ((106, 110), (2, 110), (0, -3)), ((2, 110), (2, 63), (8, 0))): q += [(x0 + (x1 - x0) * s + sx * math.sin(math.pi * s), y0 + (y1 - y0) * s + sy * math.sin(math.pi * s)) for s in (k / 24 for k in range(24))]
    return pad((a + b)[::4], 15, -8, 5.8, way=(-.45, -.35, 1.0)) + over(pad(blunt(q), 22, 6, 5.8, buttons=((54, 87, 5.6),), pull=.7, seams=("32,77 46,84", "76,77 62,84", "32,98 46,91", "76,98 62,91"), way=(-.45, -.5, 1.0)))
def _calm():
    """Four round cushions, one on the other, each leaning the other way."""
    out = []
    for y, w, d, dx, z in ((92, 104, -3, 0, 0), (66.5, 86, 4, 2, 1), (41.5, 68, -5, -2, 2), (17.5, 50, 5, 1, 3)): out += place(pad(box(54 - w / 2, 41.5, w, 25, 12.4), 13, z, 5, seams=([(54 - w / 2 + 6, 54), (54 + w / 2 - 6, 54)],), pull=.55, way=(-.4, -.45, 1.0)), d, dx, y - 54)
    return out
def _sports():
    lines = [b for x in (34, 47.3, 60.7, 74) for b in rod([(x, 0), (x, 80)], 3.2, -3)] + [b for y in (12, 26, 40, 54, 68) for b in rod([(18, y), (90, y)], 3.2, -4)]; inside = disc(54, 40, 33, 38)
    for b in lines: b["p"] = [q for q in [(b["p"][0][0] + (b["p"][1][0] - b["p"][0][0]) * i / 40, b["p"][0][1] + (b["p"][1][1] - b["p"][0][1]) * i / 80) for i in range(81)] if ((q[0] - 54) / 33) ** 2 + ((q[1] - 40) / 38) ** 2 < 1]
    return place(lines + rod("38,72 52,90", 7, -2) + rod("70,72 56,90", 7, -2) + pad(box(43, 84, 22, 44, 8), 13, 0, 5.4) + [tube(inside, 9, B, 0, True)], -38, 6, 0) + over(pad(disc(16, 84, 21), 15, 5, 5.4, seams=(curve("6,68 14,84 6,100"),), way=(-.2, -.35, 1.0)))
def _work(): return rod("35,34 35,13 73,13 73,34", 8.5, -4) + pad(box(3, 28, 102, 70, 11), 20, 0, seams=("26,62 26,92", "82,62 82,92"), way=(-.4, -.35, .95)) + laid(curve("5,54 28,59 54,61 80,59 103,54"), 5) + [plate(box(44, 51, 20, 20, 4), 8, B, 19, .05)]
def _gifts():
    loop = lambda s: pad([(54 + s * (x - 54), y) for x, y in curve("54,28 38,4 16,2 9,16 24,28", True)], 10, 4, 5.2, way=(-.3, -.3, 1.0))
    return pad(box(12, 48, 84, 55, 7), 16, -4, way=(-.5, -.2, .9)) + pad(box(5, 28, 98, 25, 7), 12, 4, way=(-.45, -.3, 1.0)) + laid("54,29 54,102", 10) + loop(1) + loop(-1) + [ball(54, 27, 8, B, 14)]
def _tasks(): return pad(box(3, 17, 86, 86, 15), 14, 0, holes=(box(25, 39, 42, 42, 7),), way=(-.6, -.5, .85)) + rod("30,52 49,72 102,10", 12, 16)


HAS = """phone messages mail camera photos maps calendar clock music video browser files weather settings store notes calculator games health contacts
wallet bank shopping food flights travel car train fitness news books recorder podcasts radio tv translate school drawing recipes coffee tickets
flashlight compass scanner passwords security assistant search downloads cloud home people pets plants sleep calm sports work gifts tasks meetings""".split()


def draw(job, px=432, dark=False):
    pic, on = build(globals()["_" + job](), FINE, sum(map(ord, job))); a = np.concatenate([(pic ** (1 / 2.2)) * on[..., None], on[..., None]], -1); im = [Image.fromarray(a[..., i].astype(F)).resize((px, px), Image.BOX if FINE * 108 % px == 0 else Image.LANCZOS) for i in range(4)]
    o = np.clip(np.stack([np.asarray(i) for i in im], -1), 0, 1); o[..., :3] /= np.maximum(o[..., 3:], 1e-3); return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


STYLE = dict(name="Velvet and Brass", has=HAS, draw=draw, halo=.05)

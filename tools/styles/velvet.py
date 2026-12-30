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


def pad(p, high=22., z=0., wire=WIRE, buttons=(), holes=(), size=4.6, pull=.62, seams=(), way=(-.10, -.22, -16)):
    """A cushion in a brass frame. buttons: where the velvet is pinned down, as (x, y) or (x, y, radius). seams: lines that press in, without brass. way: where the field of light lies in the cushion, and how it slants."""
    p = P(p); buttons = [(*b, size)[:3] for b in buttons]; holes = [P(h) for h in holes]
    return [dict(kind="pad", p=p, high=high, z=z, m=V, holes=holes, pins=buttons, pull=pull, seams=[P(q) for q in seams], way=way)] + [tube(q, wire, B, z, True) for q in (p, *holes) if wire] + [dict(kind="stud", x=x, y=y, r=r, m=B) for x, y, r in buttons]


def rod(p, w, z=0., end=None): return [tube(p, w, B, z, end=end)]
def ring(x, y, r, w, z=0.): return [tube(disc(x, y, r), w, B, z, True)]
def face(p, z=0., thick=5.): return [plate(p, thick, C, z, .0)]
def bolster(path, w, high=12., z=0., wire=5.):
    """A long round cushion along a line."""
    p = P(path); q = []
    for s in (1, -1):
        e = p if s > 0 else p[::-1]; way = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip([e[0]] + e[:-1], e[1:] + [e[-1]])]; q += [(x - w / 2 * math.sin(d), y + w / 2 * math.cos(d)) for (x, y), d in zip(e, way)]; q += [(e[-1][0] + w / 2 * math.cos(way[-1] + math.pi / 2 - math.pi * i / 10), e[-1][1] + w / 2 * math.sin(way[-1] + math.pi / 2 - math.pi * i / 10)) for i in range(1, 10)]
    return pad(q, high, z, wire)


def spin(bodies, deg):
    out = []
    for b in bodies:
        b = dict(b)
        if "p" in b: b["p"] = turned(b["p"], deg)
        if "holes" in b: b["holes"] = [turned(h, deg) for h in b["holes"]]
        if "pins" in b: b["pins"] = [(*turned([(x, y)], deg)[0], r) for x, y, r in b["pins"]]
        if "x" in b: b["x"], b["y"] = turned([(b["x"], b["y"])], deg)[0]
        out.append(b)
    return out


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
    """The one broad field, about a third of the cushion, where a hand went over it and the pile lies the other way: a clear edge below, a soft one above."""
    xs, ys = zip(*b["p"]); cx, cy, hw, hh = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2; a, c, d = b["way"]; d = math.radians(d); u, v = (X - cx) / hw - a, (Y - cy) / hh - c; u, v = u * math.cos(d) + v * math.sin(d), v * math.cos(d) - u * math.sin(d); v = v + .10 * np.sin(u * 3.1 + cx) + .05 * np.sin(u * 7 + cy)
    return step(1.12, .45, np.abs(u)) * step(-.62, -.02, v) * step(.44, .16, v)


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
            else: h, x, y, up, e = body(b, X, Y)
            on = h > z; z = np.where(on, h, z); N[on] = np.stack([x, y, up], -1)[on]; M[on] = b["m"]; E[on] = e[on]; L[on] = field(b, X, Y)[on] if b["kind"] == "pad" and k > 2 else 0; Q[on] = np.clip(1 - t / b["high"], 0, 1)[on] if b["kind"] == "pad" and k > 2 else 0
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
    v = (.06 + .34 * rim + .30 * lamp ** 1.25 + .46 * L * (.55 + .45 * lamp) + .50 * away + .07 * hand) * (.62 + .38 * soft) * (.55 + .45 * near) * (1 + .024 * nap) + .010 * nap; green = ramp(GREEN, np.clip(v, 0, 1))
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
        turn = lambda q: turned(q, d, 66, y); return pad(turn(rnd([(76, y - 12), (47, y - 14), (47, y + 14), (76, y + 12)], 7)), 12, 17) + pad(turn(box(36, y - 17, 13, 34, 6)), 8, 22, 4.6)
    return spin(pad(curve("64,11 76,14 87,30 91,54 87,78 76,94 64,97 60,84 66,72 69,54 66,36 60,24", True), 17, 0) + ear(20, -14) + ear(88, 14), 42)
def _messages(): return pad(curve("54,10 88,16 101,44 88,72 60,79 46,83 21,102 20,74 8,60 7,38 22,16", True), 19, 0, buttons=((31, 45), (54, 45), (77, 45)), size=6, seams=("10,45 31,45", "77,45 98,45"), way=(-.06, -.46, -8))
def _camera(): return pad(box(5, 26, 98, 66, 15), 22, 0, buttons=[(x, y, 3.6) for x, y in ((19, 42), (89, 42), (19, 77), (89, 77))], way=(-.30, -.30, -14)) + pad(rnd("34,27 40,12 68,12 74,27", 5), 9, -5) + rod("17,22 24,22", 10, -3) + pad(disc(54, 59, 22.5), 11, 26, 5) + ring(54, 59, 9.5, 3.8, 36) + [ball(54, 59, 3.8, B, 36)]
def _calendar(): return pad(box(8, 20, 92, 81, 14), 22, 0, buttons=[(x, y, 9 if (x, y) == (64, 65) else 5.2) for x, y in grid((24, 44, 64, 84), (46, 65, 84))], pull=.75) + rod("13,23 95,23", 16, 6) + [tube([(x, 9), (x, 25)], 9, B, 12) for x in (32, 76)]
def _music():
    head = lambda x, y: pad(turned(disc(x, y, 18, 14), -20, x, y), 16, 8)
    return rod("40,84 40,24", 7) + rod("94,74 94,14", 7) + pad(rnd("37,20 97,6 97,27 37,41", 4), 14, 3) + head(25, 86) + head(79, 76)
def _clock():
    bell = lambda x, d: pad(turned(rnd([(x - 17, 30), *[(x - 17 * math.cos(math.pi * i / 12), 30 - 17 * math.sin(math.pi * i / 12)) for i in range(1, 12)], (x + 17, 30)], 3), d, x, 30), 9, -8)
    return rod("28,88 18,103", 9, -8) + rod("80,88 90,103", 9, -8) + rod("54,22 54,8", 6, -12) + bell(26, -38) + bell(82, 38) + pad(disc(54, 61, 41), 12, 0, holes=(disc(54, 61, 26),)) + face(disc(54, 61, 27), -4) + [ball(54 + 20 * math.sin(a), 61 - 20 * math.cos(a), 2.4, B, -1) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)] + rod("54,61 54,44", 5, 4) + rod("54,61 66,68", 6, 5) + [ball(54, 61, 4.6, B, 6)]

def _car():
    wheel = lambda x: pad(disc(x, 82, 14.5), 9, 16, 6) + [ball(x, 82, 5, B, 22)]; glass = lambda q: [plate(P(q), 4, C, 17, 0.), tube(P(q), 4.4, B, 18, True)]
    return pad(rnd("26,52 39,23 69,23 87,52", 9), 13, -2) + glass(rnd("37,49 45,31 53,31 53,49", 3)) + glass(rnd("60,49 60,31 67,31 76,49", 3)) + pad(rnd("4,64 9,49 30,46 80,46 99,53 104,66 102,82 6,82", 9), 18, 2) + wheel(28) + wheel(81) + rod("49,60 58,60", 5, 20) + [ball(100, 63, 5.5, B, 8)]
def _bank(): return pad(rnd("54,5 104,37 4,37", 7), 14, 4) + [ball(54, 26, 5, B, 16)] + [q for x in (22, 54, 86) for q in pad(box(x - 9.5, 45, 19, 40, 5), 10, -2, 4.8)] + rod("10,44 98,44", 8, 3) + pad(box(4, 86, 100, 17, 8), 11, 3, 5.6)
def _coffee(): return [tube(disc(81, 56, 14), 7.5, B, -4, True)] + pad(rnd("16,38 82,38 79,66 64,87 34,87 19,66", 14), 20, 0) + rod("17,38 81,38", 11, 6) + bolster("12,97 86,97", 15, 11, 4, 5.6) + rod(wavy(38, 27, 5, 4), 6) + rod(wavy(60, 27, 5, 4), 6)
def _pets():
    """A sitting cat from the front."""
    eye = lambda x: [ball(x, 36, 6.4, B, 29), ball(x, 36, 3.1, V, 35)]; a = [math.radians(d) for d in range(-14, 195, 12)]
    head = [(82, 3)] + [(54 + 33 * math.cos(q), 34 + 26 * math.sin(q)) for q in a] + [(26, 3), (43, 12), (65, 12)]
    return bolster(curve("64,92 88,95 101,84 101,69 94,56"), 14, 11, -16, 5) + pad(curve("40,50 68,50 79,68 86,88 78,102 54,103 30,102 22,88 29,68", True), 22, 0, way=(-.10, -.06, -20)) + pad(disc(43, 98, 11, 7), 8, 18, 3.6) + pad(disc(65, 98, 11, 7), 8, 18, 3.6) + rod(curve("36,57 45,63 54,65 63,63 72,57"), 5.4, 19) + pad(rnd(head, 5), 18, 16, way=(-.05, -.34, -8)) + [ball(54, 67, 5, B, 26)] + eye(41) + eye(67) + [plate(rnd("50.5,46 57.5,46 54,50.5", 2), 4, B, 33)]


HAS = "phone messages camera calendar music clock car bank coffee pets".split()


def draw(job, px=432, dark=False):
    pic, on = build(globals()["_" + job](), FINE, sum(map(ord, job))); a = np.concatenate([(pic ** (1 / 2.2)) * on[..., None], on[..., None]], -1); im = [Image.fromarray(a[..., i].astype(F)).resize((px, px), Image.BOX if FINE * 108 % px == 0 else Image.LANCZOS) for i in range(4)]
    o = np.clip(np.stack([np.asarray(i) for i in im], -1), 0, 1); o[..., :3] /= np.maximum(o[..., 3:], 1e-3); return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


STYLE = dict(name="Velvet and Brass", has=HAS, draw=draw, halo=.02)

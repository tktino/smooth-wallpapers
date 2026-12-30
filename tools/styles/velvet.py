"""Velvet and Brass: small upholstered pieces, firmly stuffed deep green velvet held by a slim, round brass frame, now and then a brass button that pulls the velvet in.
The velvet is a real skin: it is stretched over the shape and pinned at the frame and at the buttons, and what it looks like follows from the way it turns. Velvet is the reverse of lacquer: darkest where one looks straight at it, bright where it turns away; where a hand has brushed it the pile leans the other way. A warm cream only where a thing needs a light face.
  python3 -W ignore tools/styles/try.py velvet <picture.png>"""
import math
import numpy as np
from PIL import Image
from balancing import F, FAR, P, ball, blur, box, curve, disc, far, lin, lying, plate, solid as body, step, tube, turned, unit

V, B, C = 0, 1, 2                                                       # velvet, brass, cream
SUN = unit(-.50, .66, .56); FINE = 9; WIRE = 6.4
GREEN = [(0, "#01100B"), (.16, "#032619"), (.36, "#07543A"), (.60, "#119060"), (.82, "#3FCB90"), (1, "#A6F2CB")]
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


def pad(p, high=22., z=0., wire=WIRE, buttons=(), holes=(), size=4.6, pull=.62):
    """A cushion in a brass frame. buttons: where the velvet is pinned down, as (x, y) or (x, y, radius)."""
    p = P(p); buttons = [(*b, size)[:3] for b in buttons]; holes = [P(h) for h in holes]
    return [dict(kind="pad", p=p, high=high, z=z, m=V, holes=holes, pins=buttons, pull=pull)] + [tube(q, wire, B, z, True) for q in (p, *holes) if wire] + [dict(kind="stud", x=x, y=y, r=r, m=B) for x, y, r in buttons]


def rod(p, w, z=0., end=None): return [tube(p, w, B, z, end=end)]
def ring(x, y, r, w, z=0.): return [tube(disc(x, y, r), w, B, z, True)]
def face(p, z=0., thick=5.): return [plate(p, thick, C, z, .0)]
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
    cell = float(X[0, 1] - X[0, 0]); h = np.clip(blur(skin(b["p"], b["holes"], X, Y), .5 / cell), 0, 1) ** .5; pins = b["pins"]
    if pins:
        gap = min([math.dist(a[:2], c[:2]) for a in pins for c in pins if a is not c] or [30.]); down = np.zeros_like(X)
        for i, (x, y, r) in enumerate(pins):
            down += np.exp(-np.clip(np.hypot(X - x, Y - y) - r * 1.05, 0, None) / (gap * .17)) ** 3
            for x1, y1, _ in pins[i + 1:]:
                if math.dist((x, y), (x1, y1)) < gap * 1.25: down += (.66 * np.exp(-far(X, Y, [(x, y), (x1, y1)], False)[0] / (gap * .17))) ** 3       # a fold from button to button
        h = h * (1 - b["pull"] * blur(np.minimum(down, 1.3) ** (1 / 3), .7 / cell))
    return b["high"] * h


def noise(X, Y, wide, seed):
    """Soft, uneven patches, -1 to 1."""
    r = np.random.default_rng(seed); out = np.zeros_like(X)
    for i in range(7): a = r.uniform(0, 2 * math.pi); f = r.uniform(.7, 1.6) / wide; out += np.sin((X * math.cos(a) + Y * math.sin(a)) * f * 2 * math.pi + r.uniform(0, 6.3) + 1.2 * np.sin((X * math.sin(a) - Y * math.cos(a)) * f * 3 + i))
    return out / 4


def build(bodies, k, size=101.):
    def lay(k, c, s, n):
        g = (np.arange(n) + .5) / k; X, Y = np.meshgrid(((g - 54) / s + c[0]).astype(F), ((g - 54) / s + c[1]).astype(F)); z = np.full((n, n), FAR, F); N = np.zeros((n, n, 3), F); N[..., 2] = 1; M = np.zeros((n, n), np.int8); E = np.zeros((n, n), F); tops = {}
        for b in bodies:
            if b["kind"] == "pad":
                on_ = far(X, Y, b["p"], True)[4]
                for h in b["holes"]: on_ &= ~far(X, Y, h, True)[4]
                t = height(b, X, Y) if k > 2 else np.zeros_like(X); cell = float(X[0, 1] - X[0, 0]); gy, gx = np.gradient(t, cell); l = np.sqrt(gx * gx + gy * gy + 1); x, y, up = -gx / l, gy / l, 1 / l; h = np.where(on_, b["z"] + t, FAR); e = np.full_like(X, 9)
                for bx, by, r in b["pins"]: i, j = np.unravel_index(np.argmin(np.hypot(X - bx, Y - by)), X.shape); tops[bx, by] = b["z"] + t[i, j]
            elif b["kind"] == "stud": h, x, y, up, e = body(ball(b["x"], b["y"], b["r"], B, 0), X, Y); h = np.where(h > FAR / 2, tops[b["x"], b["y"]] + 4 + h * .8, FAR)
            else: h, x, y, up, e = body(b, X, Y)
            on = h > z; z = np.where(on, h, z); N[on] = np.stack([x, y, up], -1)[on]; M[on] = b["m"]; E[on] = e[on]
        return z, N, M, E, X, Y
    z, *_, X, Y = lay(2, (54, 54), .7, 216); on = z > FAR / 2; x0, x1, y0, y1 = X[on].min(), X[on].max(), Y[on].min(), Y[on].max(); s = size / max(x1 - x0, y1 - y0); n = round(108 * k)
    z, N, M, E, X, Y = lay(k, ((x0 + x1) / 2, (y0 + y1) / 2), s, n); on = z > FAR / 2; ks = k * s; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]
    # the lamp, with real shadows
    lit = np.ones((n, n), F); pad_ = np.where(on, z, -200).astype(F)
    for q in np.concatenate([np.linspace(.8, 10, 14), np.linspace(12, 50, 18)]):
        dx, dy = round(q * SUN[0] * ks), round(-q * SUN[1] * ks); sh = np.full_like(pad_, -200); ya, yb = max(0, -dy), min(n, n - dy); xa, xb = max(0, -dx), min(n, n - dx)
        if ya >= yb or xa >= xb: break
        sh[ya:yb, xa:xb] = pad_[ya + dy:yb + dy, xa + dx:xb + dx]; lit = np.minimum(lit, 1 - np.clip((sh - (z + q * SUN[2])) / (.6 + q * .14), 0, 1))
    lit = blur(lit, .6 * ks); base = np.where(on, z, z[on].min() - 4).astype(F); near = np.ones((n, n), F)
    for r, much in ((1.4, .20), (4., .07), (9, .025)): near *= np.exp(-much * np.clip(blur(base, r * ks) - base, 0, None))
    for i in range(3): q = blur(np.where(M == B, N[..., i], 0).astype(F), .45 * ks) / np.maximum(blur((M == B).astype(F), .45 * ks), 1e-3); N[..., i] = np.where((M == B) & (E > .7), q, N[..., i])
    l = np.sqrt((N * N).sum(-1)); nx, ny, nz = N[..., 0] / l, N[..., 1] / l, N[..., 2] / l
    # velvet: the pile leans a little downward, and the other way where a hand went over it
    hand = step(-.12, .30, noise(X, Y, 62, 5)); lean = .30 - .62 * hand; tx, ty = nx + lean * .55, ny - lean; tz = nz; l = np.sqrt(tx * tx + ty * ty + tz * tz); tx, ty, tz = tx / l, ty / l, tz / l
    side = np.clip(1 - nz, 0, 1); turn = np.clip(1 - tz, 0, 1); facing = np.clip(nx * SUN[0] + ny * SUN[1] + nz * SUN[2], 0, 1); wrap = np.clip(.45 + .55 * (nx * SUN[0] + ny * SUN[1]) / .83, 0, 1)
    sheen = .86 * side ** .72 * (.30 + .70 * wrap) + .80 * turn ** 1.1 * (.35 + .65 * facing)
    grain = np.random.default_rng(3).normal(0, 1, (n, n)).astype(F); grain = blur(grain, max(.10 * ks, 1)); grain /= grain.std()
    v = (.125 + sheen * (.34 + .66 * lit)) * near * (1 + .022 * grain); green = ramp(GREEN, np.clip(v, 0, 1))
    # brass: what a round polished rod sees in the lounge, by the direction it looks
    ry = 2 * nz * ny; rx = 2 * nz * nx; rz = 2 * nz * nz - 1
    g = .43 + .16 * ry - .10 * rx + .66 * np.exp(-((rx + .52) ** 2 / .22 + (ry - .55) ** 2 / .14)) + .30 * np.exp(-(ry - .22) ** 2 / .035) * step(-1, .4, rz) - .26 * np.exp(-(ry + .38) ** 2 / .03) + .20 * np.exp(-(ry + .78) ** 2 / .03)
    g = g * (.62 + .38 * lit) * (.45 + .55 * near) * (1 - .62 * step(.50, .08, nz)); gold = ramp(GOLD, np.clip(g, 0, 1))
    cream = lin("#F6E7C6") * (np.array([1.04, 1, .92], F) * (.42 + .80 * facing * lit)[..., None] * near[..., None])
    pic = np.where((M == V)[..., None], green, np.where((M == B)[..., None], gold, cream)); return np.clip(pic, 0, 1), on.astype(F)


# ---- the things

def grid(xs, ys): return [(x, y) for y in ys for x in xs]
def _phone():
    ear = lambda y: pad(rnd([(24, y - 14), (60, y - 14), (64, y + 14), (24, y + 14)], 9), 15, 15)
    return spin(pad(curve("52,16 68,20 82,36 86,54 82,72 68,88 52,92 52,76 61,68 65,54 61,40 52,32", True), 17, 0) + ear(20) + ear(88), 40)
def _messages(): return pad(curve("54,10 88,16 101,44 88,72 60,79 46,83 21,102 20,74 8,60 7,38 22,16", True), 17, 0, buttons=((31, 45), (54, 45), (77, 45)), size=6.6)
def _camera(): return pad(box(5, 26, 98, 66, 15), 20, 0) + pad(rnd("34,27 40,12 68,12 74,27", 5), 8, -5) + [lying(20, 22, 17, 10, B, -3)] + pad(disc(54, 59, 25), 10, 15, 7.5) + ring(54, 59, 11.5, 5.5, 24) + [ball(54, 59, 5, B, 22)] + [ball(89, 40, 4.6, B, 16)]
def _calendar(): return pad(box(8, 20, 92, 81, 14), 22, 0, buttons=[(x, y, 9 if (x, y) == (64, 65) else 5.2) for x, y in grid((24, 44, 64, 84), (46, 65, 84))], pull=.75) + [lying(54, 23, 98, 16, B, 9)] + [tube([(x, 9), (x, 25)], 9, B, 18) for x in (32, 76)]
def _music():
    head = lambda x, y: pad(turned(disc(x, y, 18, 14), -20, x, y), 16, 8)
    return rod("40,84 40,24", 7) + rod("94,74 94,14", 7) + pad(rnd("37,20 97,6 97,27 37,41", 4), 14, 3) + head(25, 86) + head(79, 76)
def _clock():
    bell = lambda x, d: pad(turned(rnd([(x - 17, 30), *[(x - 17 * math.cos(math.pi * i / 12), 30 - 17 * math.sin(math.pi * i / 12)) for i in range(1, 12)], (x + 17, 30)], 3), d, x, 30), 9, -8)
    return rod("28,88 18,103", 9, -8) + rod("80,88 90,103", 9, -8) + rod("54,22 54,8", 6, -12) + bell(26, -38) + bell(82, 38) + pad(disc(54, 61, 41), 12, 0, holes=(disc(54, 61, 26),)) + face(disc(54, 61, 27), -4) + [ball(54 + 20 * math.sin(a), 61 - 20 * math.cos(a), 2.4, B, -1) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)] + rod("54,61 54,44", 5, 4) + rod("54,61 66,68", 6, 5) + [ball(54, 61, 4.6, B, 6)]


HAS = "phone messages camera calendar music clock".split()


def draw(job, px=432, dark=False):
    pic, on = build(globals()["_" + job](), FINE); a = np.concatenate([(pic ** (1 / 2.2)) * on[..., None], on[..., None]], -1); im = [Image.fromarray(a[..., i].astype(F)).resize((px, px), Image.BOX if FINE * 108 % px == 0 else Image.LANCZOS) for i in range(4)]
    o = np.clip(np.stack([np.asarray(i) for i in im], -1), 0, 1); o[..., :3] /= np.maximum(o[..., 3:], 1e-3); return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


STYLE = dict(name="Velvet and Brass", has=HAS, draw=draw, halo=.9)

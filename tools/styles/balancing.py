"""Balancing Act: things built from a few fat, toy-like bodies in thick lacquer, black and white by turns, with exactly one red part each, where it means something. The bodies are real ones with a depth: rings lying on their side, rings facing us, pills, balls, thick plates. They push into each other, throw their shadows on each other and stand in each other's mirror. The room they mirror is the one of the wallpaper Butter Check: a window with panes at the upper left, a dark room behind us, a butter-yellow wall behind the thing, a checkered floor.
  python3 -W ignore tools/styles/try.py balancing <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image

F = np.float32
lin = lambda c: np.array([(int(c[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)], F)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
unit = lambda *v: np.array(v, F) / math.sqrt(sum(x * x for x in v))
SUN = unit(-.50, .62, .60); FAR = -1e4
K, W, R = 0, 1, 2                                                       # black, white, red
SKIN = np.stack([lin("#17120E"), lin("#FAF7F1"), lin("#F0290F")]); COAT = np.array([1., .7, .85], F)


# ---- outlines

def P(s): return [tuple(map(float, q.split(","))) for q in s.split()] if isinstance(s, str) else list(s)
def disc(x, y, r, r2=None, n=72): return [(x + r * math.cos(2 * math.pi * i / n), y + (r2 or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]
def turned(q, deg, x=54, y=54): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [(x + (a - x) * c - (b - y) * s, y + (a - x) * s + (b - y) * c) for a, b in P(q)]


def curve(s, closed=False, n=22):
    """A soft curve through all the points."""
    p = P(s); m = len(p); g = (lambda i: p[i % m]) if closed else (lambda i: p[min(max(i, 0), m - 1)]); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (g(i + j) for j in (-1, 0, 1, 2))
        for t in (j / n for j in range(n)): out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out if closed else out + [p[-1]]


def box(x, y, w, h, r, n=26):
    return [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, q in ((x + w - r, y + r, 3), (x + w - r, y + h - r, 0), (x + r, y + h - r, 1), (x + r, y + r, 2)) for t in (math.pi / 2 * (q + i / n) for i in range(n + 1))]


# ---- the bodies. z is where the middle of a body stands, toward us

def tube(path, w, m, z=0., closed=False, end=None): return dict(kind="tube", p=P(path) + (P(path)[:1] if closed else []), w=w, end=end or w, m=m, z=z)      # a pill, straight or bent; closed: a ring that faces us
def ball(x, y, r, m, z=0., inlay=None): return dict(kind="ball", x=x, y=y, r=r, m=m, z=z, inlay=inlay)      # inlay: (another lacquer, where on the ball)
def lying(x, y, wide, high, m, z=0., turn=0., flat=0.): return dict(kind="lying", x=x, y=y, wide=wide / 2, high=high / 2, m=m, z=z, turn=turn, flat=flat)      # a fat ring seen from its side, as in the tower; flat: how much of its height is straight
def plate(p, thick, m, z=0., bulge=.10, holes=()): return dict(kind="plate", p=P(p), t=thick, m=m, z=z, bulge=bulge, holes=[P(h) for h in holes])             # a thick plate; its edge is rounded with half its thickness


def far(X, Y, p, closed, w=None, end=None):
    """How far from a line, the way to it, and for a tapering pill how thick it is there."""
    best = np.full(X.shape, 1e9, F); bx = np.zeros_like(X); by = np.zeros_like(X); odd = np.zeros(X.shape, bool); q = p + p[:1] if closed else p; run = [0.]
    for a, b in zip(q, q[1:]): run.append(run[-1] + math.dist(a, b))
    wide = np.zeros_like(X)
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(q, q[1:])):
        dx, dy = x1 - x0, y1 - y0; l = dx * dx + dy * dy
        if l < 1e-9: continue
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / l, 0, 1); ex = X - x0 - t * dx; ey = Y - y0 - t * dy; r = (w + (end - w) * (run[i] + t * (run[i + 1] - run[i])) / run[-1]) / 2 if w else 0; d = np.sqrt(ex * ex + ey * ey); on = d - r < best - wide
        best = np.where(on, d, best); bx = np.where(on, ex, bx); by = np.where(on, ey, by); wide = np.where(on, r, wide)
        if closed: odd ^= ((y0 > Y) != (y1 > Y)) & (X < dx * (Y - y0) / (dy or 1e-9) + x0)
    return best, bx, by, wide, odd


def solid(b, X, Y):
    """Height, the way the surface looks (x to the right, y up, z to us), and how far it is to the body's own edge; height is FAR where the body is not."""
    if b["kind"] == "ball":
        x, y = (X - b["x"]) / b["r"], (Y - b["y"]) / b["r"]; q = 1 - x * x - y * y; h = np.sqrt(np.clip(q, 0, 1)); return np.where(q > 0, b["z"] + b["r"] * h, FAR), x, -y, h, b["r"] * (1 - np.sqrt(np.clip(x * x + y * y, 0, 1)))
    if b["kind"] == "tube":
        d, ex, ey, r, _ = far(X, Y, b["p"], False, b["w"], b["end"]); q = r * r - d * d; h = np.sqrt(np.clip(q, 0, None)); r = np.maximum(r, 1e-6); return np.where(q > 0, b["z"] + h, FAR), ex / r, -ey / r, h / r, r - d
    if b["kind"] == "lying":
        c, s = math.cos(math.radians(b["turn"])), math.sin(math.radians(b["turn"])); x = (X - b["x"]) * c + (Y - b["y"]) * s; y = -(X - b["x"]) * s + (Y - b["y"]) * c; st = b["flat"] * b["high"]; r = b["high"] - st; u = np.sign(y) * np.clip(np.abs(y) - st, 0, None) / r; q = 1 - u * u
        out = np.sqrt(np.clip(q, 0, 1)); ro = b["wide"] - r + r * out; v = x / ro; on = (q > 0) & (np.abs(v) < 1); front = np.sqrt(np.clip(1 - v * v, 0, 1)); nx, ny = out * v, u; return np.where(on, b["z"] + ro * front, FAR), nx * c - ny * s, -(nx * s + ny * c), out * front, np.minimum(b["high"] - np.abs(y), (ro - np.abs(x)) * np.maximum(out, .2))
    d, ex, ey, _, odd = far(X, Y, b["p"], True); inside = odd; sg = np.where(inside, 1, -1); l = np.maximum(d, 1e-6); gx, gy = -ex / l, -ey / l; d = d * sg                               # g: the way to the nearest edge, seen from inside
    for h in b["holes"]:
        e, hx, hy, _, o = far(X, Y, h, True); e = np.where(o, -e, e); near = e < d; m = np.maximum(np.abs(e), 1e-6); d = np.where(near, e, d); gx = np.where(near, -hx / m, gx); gy = np.where(near, -hy / m, gy)
    r = b["t"] / 2; u = np.clip(1 - d / r, 0, 1); up = np.sqrt(1 - u * u); xs, ys = zip(*b["p"]); cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; hw, hh = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2; px, py = (X - cx) / hw, (Y - cy) / hh; k = b["bulge"]
    nx, ny = gx * u + k * px * up, -(gy * u + k * py * up); l = np.sqrt(nx * nx + ny * ny + up * up) + 1e-6; return np.where(d > 0, b["z"] + r * up - k * (px * px * hw + py * py * hh) / 2, FAR), nx / l, ny / l, up / l, d


# ---- the room

def room(x, y, z, night=False):
    """What one sees in the room in this direction: x to the right, y up, z behind the one who looks."""
    big = lambda v: np.where(np.abs(v) < 1e-5, 1e-5, v); x, y, z = big(x), big(y), big(z)
    side = np.where(x > 0, 7., -7.) / x; tall = np.where(y > 0, 6.2, -1.7) / y; deep = np.where(z > 0, 5.5, -2.2) / z; t = np.minimum(np.minimum(side, tall), deep); hx, hy, hz = x * t, y * t, z * t; up = np.clip((hy + 1.7) / 7.9, 0, 1)[..., None]
    pic = lin("#6A5640") * (1 - up) + lin("#3A2E24") * up                                                                   # the room behind us
    wall = lin("#F2B93A") * (1 - up) * 1.05 * step(-.45, -.97, z)[..., None] + lin("#8E6A1E") * up; pic = np.where((t == deep)[..., None] & (z < 0)[..., None], wall, pic)
    s = np.clip((hz + 2.2) / 7.7, 0, 1)[..., None]; left = lin("#8A6420") * (1 - s) + lin("#2A1D12") * s; right = lin("#7A5018") * (1 - s) + lin("#1E150E") * s; pic = np.where((t == side)[..., None], np.where((x < 0)[..., None], left, right), pic); pic = np.where(((t == tall) & (y > 0))[..., None], lin("#4A371C") * (1 - s) + lin("#1A130E") * s, pic)
    u, v = hx / 1.7 + 40.25, hz / 1.7 + 40.5; c = np.clip(np.sin(u * math.pi) * np.sin(v * math.pi) * 7, -1, 1) * .5 + .5; away = np.exp(-np.hypot(hx, hz - 1) / 4.2); c = .42 + (c - .42) * away; f = (lin("#17100A") * (1 - c)[..., None] + lin("#F3DDB0") * c[..., None]) * (.30 + .55 * away)[..., None]
    pic = np.where(((t == tall) & (y < 0))[..., None], f, pic)
    # the window, by its direction
    a, e = np.arctan2(x, z), np.arcsin(np.clip(y / np.sqrt(x * x + y * y + z * z), -1, 1)); u, v = (a + .84) / .44, (e - .62) / .37; pane = step(1.04, .97, np.maximum(np.abs(u), np.abs(v))) * step(.05, .10, np.abs(u)) * step(.04, .09, np.abs(np.abs(v) - .33)); return pic * (.45 if night else 1) + (np.array([.30, .34, .46] if night else [1.9, 1.75, 1.45], F) * pane[..., None])


def blur(a, r):
    """Three boxes in a row, close to a bell."""
    n = max(int(r * 1.0), 1)
    for ax in (0, 1) * 3:
        p = np.concatenate([np.repeat(a.take([0], ax), n + 1, ax), a, np.repeat(a.take([-1], ax), n, ax)], ax); c = np.cumsum(p, ax, dtype=np.float64); s = 2 * n + 1; hi = np.take(c, range(s, c.shape[ax]), ax); lo = np.take(c, range(0, c.shape[ax] - s), ax); a = ((hi - lo) / s).astype(F)
    return a


def build(bodies, k, night=False, size=101.):
    """k: dots per unit, on a picture of 108 units."""
    def lay(k, c, s, n):
        g = (np.arange(n) + .5) / k; X, Y = np.meshgrid(((g - 54) / s + c[0]).astype(F), ((g - 54) / s + c[1]).astype(F)); z = np.full((n, n), FAR, F); N = np.zeros((n, n, 3), F); N[..., 2] = 1; M = np.zeros((n, n), np.int8); E = np.zeros((n, n), F)
        for b in bodies:
            h, x, y, up, e = solid(b, X, Y); on = h > z; z = np.where(on, h, z); N[on] = np.stack([x, y, up], -1)[on]; M[on] = b["m"]; E[on] = e[on]
            if b.get("inlay"): M[on & b["inlay"][1](x, y, up)] = b["inlay"][0]
        return z, N, M, E, X, Y
    z, *_ , X, Y = lay(2, (54, 54), .7, 216); on = z > FAR / 2; x0, x1, y0, y1 = X[on].min(), X[on].max(), Y[on].min(), Y[on].max(); s = size / max(x1 - x0, y1 - y0); n = round(108 * k)
    z, N, M, E, X, Y = lay(k, ((x0 + x1) / 2, (y0 + y1) / 2), s, n); on = z > FAR / 2; ks = k * s; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]
    # the sun, with real shadows: walk toward it and look whether something stands in the way
    lit = np.ones((n, n), F); pad = np.where(on, z, -200).astype(F)
    for q in np.concatenate([np.linspace(.8, 10, 14), np.linspace(12, 62, 24)]):
        dx, dy = round(q * SUN[0] * ks), round(-q * SUN[1] * ks); sh = np.full_like(pad, -200); ya, yb = max(0, -dy), min(n, n - dy); xa, xb = max(0, -dx), min(n, n - dx)
        if ya >= yb or xa >= xb: break
        sh[ya:yb, xa:xb] = pad[ya + dy:yb + dy, xa + dx:xb + dx]; over = sh - (z + q * SUN[2]); lit = np.minimum(lit, 1 - np.clip(over / (.5 + q * .10), 0, 1))
    lit = blur(lit, .5 * ks)
    # nearness: where a neighbor stands close and higher, less of the room's light arrives
    base = np.where(on, z, np.where(on, z, z[on].min() - 6)).astype(F); near = np.ones((n, n), F)
    for r, much in ((1.6, .22), (4.5, .075), (10, .03)): near *= np.exp(-much * np.clip(blur(base, r * ks) - base, 0, None))
    sun = np.clip(nx * SUN[0] + ny * SUN[1] + nz * SUN[2], 0, 1) * lit; low = .5 - .5 * ny; amb = lin("#ECEAE6") * (1 - low)[..., None] + lin("#DCC6A2") * low[..., None]; back = np.clip(1 - nz, 0, 1)[..., None]
    if night: light = np.array([.80, .72, .68], F) * (sun * .66)[..., None] + ((lin("#CBC3C6") * (1 - low)[..., None] + lin("#D0BDB4") * low[..., None]) * .96 + lin("#B97F2A") * .05 * back) * near[..., None]
    else: light = np.array([1.0, .95, .885], F) * (sun * .92)[..., None] + (amb * .66 + lin("#F2B93A") * .07 * back) * near[..., None]
    own = SKIN[M] * light * (1 - (.15 if night else .42) * np.clip(1 - nz, 0, 1) ** 1.8 * (M == W))[..., None] * np.where((M == R)[..., None] & night, np.array([.80, .62, .75], F), 1)
    # the mirror: first whether a neighbor stands there, else the room
    vx, vy = (54 - X) / 230, (Y - 54) / 230; vz = 1 / np.sqrt(1 + vx * vx + vy * vy); vx, vy = vx * vz, vy * vz; d = nx * vx + ny * vy + nz * vz; rx, ry, rz = 2 * d * nx - vx, 2 * d * ny - vy, 2 * d * nz - vz; seen = room(rx, ry, rz, night); yy, xx = np.nonzero(on); Z = pad[yy, xx]; A, Bv, C = rx[yy, xx], ry[yy, xx], rz[yy, xx]; free = np.ones(len(yy), bool); got = np.zeros((len(yy), 3), F); hit = np.zeros(len(yy), F)
    for q in np.concatenate([np.linspace(1.2, 12, 16), np.linspace(14, 60, 22)]):
        u, v = np.round(xx + A * q * ks).astype(int), np.round(yy - Bv * q * ks).astype(int); ok = (u >= 0) & (u < n) & (v >= 0) & (v < n); u, v = np.clip(u, 0, n - 1), np.clip(v, 0, n - 1); h = Z + C * q; there = pad[v, u]; new = free & ok & (there > h + .2) & (there - h < 16) & (there > -150); got[new] = own[v[new], u[new]]; hit[new] = 1; free &= ~new
    H = np.zeros((n, n), F); H[yy, xx] = hit; G = np.zeros((n, n, 3), F); G[yy, xx] = got; H1 = blur(H, .35 * ks); G = np.stack([blur(G[..., i], .35 * ks) for i in range(3)], -1) / np.maximum(H1, 1e-3)[..., None]; seen = seen * (1 - H1)[..., None] + G * H1[..., None]
    # at its very edge the lacquer mirrors all it sees, there the yellow wall: a thin line, strongest where the body turns to the lit side of the wall, below and at the right
    line = step(.95, .25, E) * (.22 + .60 * step(-.7, .8, nx * .75 - ny * .65)) * (.6 if night else 1); seen = seen * (1 - .85 * step(.1, -.5, rz) * (1 - step(1.1, .4, E)) * (1 - H1))[..., None]; mirror = .065 + .935 * line; bright = np.clip(seen.max(-1), 0, 2); pic = own * (1 - mirror * COAT[M])[..., None] + seen * (mirror * COAT[M] * (1 + 1.6 * step(1.0, 1.7, bright)))[..., None] * (.35 + .65 * near)[..., None]
    pic = np.where(pic > .8, .8 + .2 * (1 - np.exp(-(pic - .8) / .2)), pic); return np.clip(pic, 0, 1), on.astype(F)


FINE = 12                                                                # dots per unit; fewer while trying out


@lru_cache(4)
def whole(job, night=False): return build(THINGS[job], FINE, night)


def draw(job, px, night=False):
    pic, a = whole(job, bool(night)); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.BOX if px > 300 else Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1)
    return Image.fromarray((np.clip(np.concatenate([np.clip(q[..., :3] / np.maximum(al, 1e-3), 0, 1) ** (1 / 2.2), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things

def facing(x, y, r, w, m, z=0.): return tube(disc(x, y, r), w, m, z, True)


def _phone():
    c = lambda q: turned(q, -45); at = lambda x, y: c([(x, y)])[0]; out = [tube(c(curve("14,44 32,36 54,33 76,36 94,44")), 29, K)]
    for x, m, a in ((16, R, 8), (92, W, -8)): out += [lying(*at(x, 49), 45, 36, W, 3, a - 45, .35), lying(*at(x + a * -.35, 71), 36, 17, m, 3, a - 45)]
    return out


def arc(x, y, r, a, b, n=40): return [(x + r * math.sin(math.radians(a + (b - a) * i / n)), y - r * math.cos(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


PIN = [(54, 92)] + arc(54, 38, 32, -126, 126, 60)
BUBBLE = curve("30,14 54,12 78,14 95,24 100,45 95,66 78,76 56,78 40,94 25,99 29,86 28,76 13,66 8,45 13,24", True)
def rnd(p, r, n=9):
    """The same outline with its corners rounded off."""
    p = P(p); out = []
    for i, b in enumerate(p):
        a, c = p[i - 1], p[(i + 1) % len(p)]; la, lc = math.dist(a, b), math.dist(b, c); q = min(r, la / 2.05, lc / 2.05); u = [b[k] + (a[k] - b[k]) * q / la for k in (0, 1)]; v = [b[k] + (c[k] - b[k]) * q / lc for k in (0, 1)]
        out += [tuple((1 - s) ** 2 * u[k] + 2 * s * (1 - s) * b[k] + s * s * v[k] for k in (0, 1)) for s in (j / n for j in range(n + 1))]
    return out


def bend(p, r):
    """An open line with its corners rounded off."""
    p = P(p); q = rnd(p, r); n = 10; return [p[0]] + q[n:-n] + [p[-1]]


def spin(bodies, deg, x=54, y=54):
    """The whole thing, leaning."""
    out = []
    for b in bodies:
        b = dict(b)
        if "p" in b: b["p"] = turned(b["p"], deg, x, y)
        else: b["x"], b["y"] = turned([(b["x"], b["y"])], deg, x, y)[0]
        if b.get("holes"): b["holes"] = [turned(h, deg, x, y) for h in b["holes"]]
        if b["kind"] == "lying": b["turn"] += deg
        out.append(b)
    return out


def rim(p, z=2., w=9.): return tube(p, w, W, z, True)                    # white around black, so it holds on a dark ground
def bust(x, y, w, h, m, z=0., thick=18): return plate([(x - w / 2, y + h - 3), (x - w / 2, y + h * .8)] + [(x - w / 2 * math.cos(a), y + h * .8 * (1 - math.sin(a))) for a in (math.pi * i / 30 for i in range(1, 30))] + [(x + w / 2, y + h * .8), (x + w / 2, y + h - 3), (x + w / 2 - 3, y + h), (x - w / 2 + 3, y + h)], thick, m, z)
def heart(x, y, s, n=90): return [(x + s * 16 * math.sin(a) ** 3, y - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (2 * math.pi * (i + .5) / n for i in range(n))]
def upright(x, y, high, thick, m, z=0., flat=0.): return lying(x, y, high, thick, m, z, 90, flat)
def ticket(x, y, w, h, b=8.): s = lambda cx, d: [(cx + d * b * math.sin(a), y + h / 2 - d * b * math.cos(a)) for a in (math.pi * i / 14 for i in range(15))]; return [(x + 3, y), (x + w - 3, y), (x + w, y + 3)] + s(x + w, -1)[::-1][::-1] * 0 + [(x + w - b * math.sin(a), y + h / 2 - b * math.cos(a)) for a in (math.pi * i / 14 for i in range(15))] + [(x + w, y + h - 3), (x + w - 3, y + h), (x + 3, y + h), (x, y + h - 3)] + [(x + b * math.sin(a), y + h / 2 + b * math.cos(a)) for a in (math.pi * i / 14 for i in range(15))] + [(x, y + 3)]
def line(p, w, m, z=0., end=None): return tube(p, w, m, z, end=end)


PAD = curve("30,28 54,33 78,28 95,40 104,68 98,86 84,84 70,68 38,68 24,84 10,86 4,68 13,40", True)
PALETTE = curve("52,10 82,15 102,38 98,60 80,68 70,78 68,94 46,100 18,86 5,58 16,26", True)
def _moon(x, y, r, u, v, s, n=60):
    """What a round thing leaves when another round thing is taken away."""
    d = math.dist((x, y), (u, v)); b = math.atan2(v - y, u - x); a = math.acos((r * r + d * d - s * s) / (2 * r * d)); c = math.pi - math.acos((s * s + d * d - r * r) / (2 * s * d)); big = [(x + r * math.cos(b + a + (2 * math.pi - 2 * a) * i / n), y + r * math.sin(b + a + (2 * math.pi - 2 * a) * i / n)) for i in range(n + 1)]
    return big + [(u + s * math.cos(b - c - (2 * math.pi - 2 * c) * i / n), v + s * math.sin(b - c - (2 * math.pi - 2 * c) * i / n)) for i in range(1, n)]


MOON = _moon(46, 58, 42, 64, 41, 35)
FRAME, SHEET = box(12, 14, 84, 80, 12), box(8, 10, 78, 82, 8)
HEART = curve("54,30 64,17 82,12 98,22 103,41 93,63 74,83 54,99 34,83 15,63 5,41 10,22 26,12 44,17", True)
COG = rnd([(54 + r * math.cos(a), 54 + r * math.sin(a)) for a, r in ((2 * math.pi * (i + d) / 8, r) for i in range(8) for d, r in ((-.27, 36), (-.18, 51), (.18, 51), (.27, 36)))], 4, 4)
TAPE, REELS = box(4, 16, 100, 78, 11), (disc(32, 57, 8.5), disc(76, 57, 8.5), box(46, 52, 16, 10, 3))
cross = lambda x, y, r, w: [(x + a, y + b) for a, b in ((-w, -r), (w, -r), (w, -w), (r, -w), (r, w), (w, w), (w, r), (-w, r), (-w, w), (-r, w), (-r, -w), (-w, -w))]
TALK1, TALK2, TALK3 = rnd("6,6 64,6 64,58 34,58 16,72 18,58 6,58", 12), rnd("46,44 104,44 104,96 94,96 94,106 78,96 46,96", 12), rnd("4,5 104,5 104,49 64,49 54,63 44,49 4,49", 13)
THINGS = dict(
    phone=_phone(),
    messages=[plate(BUBBLE, 16, W, -3, .16), tube(BUBBLE, 25, W, -9, True), tube(BUBBLE, 13.5, K, 2, True), ball(33, 45, 8.5, K, 8), ball(54, 45, 8.5, K, 8), ball(76, 45, 11, R, 8)],
    camera=[lying(54, 38, 98, 25, W), lying(54, 61, 102, 25, K), lying(54, 84, 98, 25, W), lying(76, 22, 30, 13, K), ball(25, 21, 10, R), facing(54, 61, 26, 15, K, 46), facing(54, 61, 14.5, 11, W, 48), ball(54, 61, 11, K, 46)],
    calendar=[plate(box(8, 20, 92, 82, 20), 24, K, 0, .10), tube("16,29 92,29", 21, W, 9), *[tube(f"{x},12 {x},30", 11, K, 21) for x in (33, 75)], *[ball(24 + 20 * i, 54 + 17.5 * j, 6.6 if (i, j) != (2, 1) else 9.5, W if (i, j) != (2, 1) else R, 13) for i in range(4) for j in range(3)]],
    music=[tube("33,30 33,84", 11, K), tube("89,18 89,74", 11, K), tube("34,32 88,20", 17, W, 3), tube("34,18 88,6", 19, K, 6), ball(21, 86, 18.5, W, 3), ball(77, 76, 18.5, R, 3)],
    mail=[tube(box(8, 20, 92, 70, 14), 13, K, -5, True), plate(box(6, 18, 96, 74, 16), 24, W, 0, .10), plate(curve("17,20 54,16 91,20 94,28 77,48 60,63 54,66 48,63 31,48 14,28", True), 18, K, 10, .14), ball(54, 63, 11, R, 18)],
    maps=[lying(54, 98, 46, 12, K, -12), plate(PIN, 22, K, 4, .12), tube(PIN, 9, W, 2, True), facing(54, 38, 16.5, 11, W, 17), ball(54, 38, 11, R, 18)],
    clock=[*[tube(f"{54 + d * 24},86 {54 + d * 33},100", 13, W, -6) for d in (-1, 1)], *[ball(54 + d * 29, 21, 15, W, -4) for d in (-1, 1)], tube("54,20 54,10", 10, K, -4), plate(disc(54, 60, 36), 16, W, 0, .06), facing(54, 60, 35, 15, K, 4), tube("54,60 54,40", 8, K, 13), tube("54,60 68,69", 9, R, 14)],
    weather=[ball(77, 30, 24, R, -22), ball(27, 54, 19, W), ball(50, 41, 26, W), ball(80, 53, 20, W), tube("28,60 82,60", 28, W, 3), tube("25,67 85,67", 27, K, -8), *[tube(f"{x + 3},{y} {x - 3},{y + 10}", 15, K, 4) for x, y in ((29, 92), (56, 97), (83, 92))]],
    pets=[tube(curve("76,94 92,94 101,84 99,70 97,58"), 13, K, -10), ball(97, 56, 7.5, W, -9), lying(50, 95, 74, 21, K), lying(50, 78, 64, 20, W), lying(50, 63, 52, 17, K), *[tube(f"{50 + d * 18},27 {50 + d * 23},9", 25, K, 4, end=7) for d in (-1, 1)], lying(50, 37, 64, 42, W), *[ball(50 + d * 14, 36, 5.6, K, 27) for d in (-1, 1)], lying(50, 44.5, 9, 6, K, 29), ball(50, 63, 7.5, R, 27)],
    photos=[tube(FRAME, 23, W, -9, True), tube(FRAME, 13, K, 5, True), plate(rnd("12,92 42,38 72,92", 6), 16, K, -3), plate(rnd("42,92 70,56 98,92", 6), 16, W, 2), ball(76, 34, 13, R, 0)],
    video=[plate(rnd("70,66 103,46 103,96 70,78", 5), 22, W, -4), *[b for x, q in ((25, 15), (57, 12.5)) for b in (facing(x, 40 - q, q - 4, 10, W, 0), ball(x, 40 - q, q - 6, K, 0))], plate(box(6, 44, 68, 54, 13), 26, K), rim(box(6, 44, 68, 54, 13)), ball(27, 71, 10, R, 14)],
    browser=[tube(arc(52, 46, 43, 20, 205), 10, K, -6), lying(56, 99, 56, 14, K, -6), ball(50, 46, 34, W, 0, (K, lambda x, y, up: (np.abs(y) < .045) | (np.abs(np.abs(y) - .56) < .04) | (np.abs(x) < .045 * np.sqrt(1 - y * y)) | (np.abs(np.abs(x) / np.sqrt(np.clip(1 - y * y, 1e-4, 1)) - .66) < .035))), ball(67, 6, 8, R, -6)],
    files=[plate(rnd("6,18 40,18 50,30 102,30 102,88 6,88", 9), 20, K, -6), rim(rnd("6,18 40,18 50,30 102,30 102,88 6,88", 9), -5), plate(rnd("3,48 105,48 100,96 8,96", 9), 22, W, 6), plate(box(36, 62, 36, 18, 7), 13, R, 17)],
    settings=[plate(COG, 22, K, holes=(disc(54, 54, 17),)), rim(COG, 1, 8), facing(54, 54, 25, 11, W, 10), facing(54, 54, 13.5, 11, R, 4)],
    store=[plate(box(13, 40, 82, 60, 7), 18, W, -8, holes=(box(24, 62, 23, 32, 4), box(59, 62, 26, 18, 4))), tube(box(24, 62, 23, 33, 4), 7, K, 1, True), tube(box(59, 62, 26, 18, 4), 7, K, 1, True), *[tube(f"{16 + 19 * i},24 {16 + 19 * i},42", 20, (K, W, R, W, K)[i], 4) for i in range(5)], lying(54, 14, 98, 17, W, -6)],
    notes=[plate(box(12, 14, 74, 86, 12), 18, W, -4), tube(box(12, 14, 74, 86, 12), 10, K, 0, True), *[line(f"26,{y} {x},{y}", 7, K, 4) for y, x in ((42, 70), (58, 60), (74, 50))], *[line(f"{x},6 {x},22", 9, W, 9) for x in (30, 49, 68)], *spin([line("78,34 78,74", 15, K, 14), line("78,78 78,92", 13, W, 14, 3), line("78,24 78,30", 16, R, 14)], 28, 78, 62)],
    calculator=[plate(box(12, 5, 84, 98, 15), 24, K), rim(box(12, 5, 84, 98, 15)), plate(box(25, 17, 58, 21, 7), 12, W, 9), line("36,46.5 36,63.5", 8, W, 11), line("27.5,55 44.5,55", 8, W, 11), line("63.5,55 80.5,55", 8, W, 11), line("30,75 42,87", 8, W, 11), line("42,75 30,87", 8, W, 11), line("66,81 78,81", 13, R, 11)],
    games=[plate(PAD, 26, K), rim(PAD), *[line(p, 10, W, 13) for p in ("20,48 38,48", "29,39 29,57")], *[ball(x, y, 6.5, m, 13) for x, y, m in ((79, 37, W), (68, 48, W), (79, 59, W))], ball(91, 48, 8, R, 13)],
    health=[plate(HEART, 26, W, 0, .14), tube(HEART, 13, K, 2, True), line("20,50 38,50 46,34 57,66 65,50 74,50", 7.5, K, 12), ball(79, 50, 8.5, R, 13)],
    contacts=[*[line(f"84,{y} 97,{y}", 13, W, -4) for y in (24, 43, 62, 81)], plate(box(10, 6, 78, 96, 12), 24, K), rim(box(10, 6, 78, 96, 12)), bust(49, 56, 48, 30, W, 9, 14), ball(49, 39, 13.5, R, 12)],
    wallet=[lying(54, 92, 84, 19, K, -4), plate(curve("22,42 54,38 86,42 101,66 94,90 54,96 14,90 7,66", True), 40, W, 0, .1), tube(curve("17,46 28,31 54,25 80,31 91,46"), 15, K, 14), ball(54, 18, 12, R, 14)],
    bank=[lying(54, 98, 102, 15, K, 2), lying(54, 85, 88, 13, W), *[line(f"{x},54 {x},76", 13, m, -2) for x, m in ((21, K), (43, W), (65, W), (87, K))], lying(54, 46, 94, 13, W, 2), plate(rnd("4,39 54,4 104,39", 8), 22, K), rim(rnd("4,39 54,4 104,39", 8), 1, 7), ball(54, 28, 8, R, 10)],
    shopping=[tube(arc(54, 36, 22, -90, 90) + [(76, 46)], 11, K, -8), plate(rnd("14,36 94,36 104,98 4,98", 10), 30, W, 0, .12), lying(54, 97, 98, 15, K, -26), tube([(36, 48)] + arc(54, 36, 18, -90, 90) + [(72, 48)], 9, K, 14), *spin([plate(rnd("66,58 73,51 80,58 80,80 66,80", 4), 12, R, 17)], -10, 73, 52)],
    food=[lying(54, 92, 90, 22, W, 0), lying(54, 74, 100, 19, K, 0), lying(54, 59, 94, 14, R, 0), plate([(6, 48)] + [(54 - 47 * math.cos(a), 46 - 36 * math.sin(a)) for a in (math.pi * i / 40 for i in range(41))] + [(102, 48), (96, 54), (12, 54)], 40, W, 14, .14), *spin([line("30,26 34,24", 5, K, 32), line("52,19 57,19", 5, K, 32), line("74,25 78,27", 5, K, 32), line("42,36 47,36", 5, K, 33), line("64,37 69,36", 5, K, 33)], 0)],
    flights=spin([tube("54,10 54,96", 19, W, 7), plate(rnd("54,32 106,60 106,76 54,62 2,76 2,60", 6), 15, K, -2), rim(rnd("54,32 106,60 106,76 54,62 2,76 2,60", 6), -4, 8), plate(rnd("54,80 78,95 78,105 54,99 30,105 30,95", 4), 13, R, 4), line("50,17 58,17", 6, K, 15)], 45),
    travel=[*[line(f"{x},34 {x},10", 8, K, -8) for x in (40, 68)], line("38,8 70,8", 11, W, -6), *[ball(x, 97, 9, K, -2) for x in (30, 78)], plate(box(13, 30, 82, 64, 13), 26, K), rim(box(13, 30, 82, 64, 13)), *[line(f"{x},34 {x},90", 9, W, 11) for x in (31, 77)], plate(rnd("44,54 54,45 64,54 64,80 44,80", 5), 13, R, 16), ball(54, 56, 3.6, W, 21)],
    car=[plate(curve("20,60 30,36 46,26 66,26 80,38 92,60", False), 22, K, -4), rim(curve("20,60 30,36 46,26 66,26 80,38 92,60", False), -3, 7), *[plate(rnd(p, 5), 12, W, 5) for p in ("33,52 39,37 51,34 51,52", "58,34 68,35 80,52 58,52")], line("20,68 88,68", 32, W, 2), line("14,80 94,80", 10, K, -4), *[b for x in (29, 79) for b in (facing(x, 84, 9, 12, K, 14), ball(x, 84, 5.5, W, 14))], ball(100, 63, 8, R, 12)],
    train=[line("80,40 80,20", 13, K, -4, 23), plate(box(6, 14, 38, 62, 8), 24, K), rim(box(6, 14, 38, 62, 8), 1, 7), plate(box(16, 24, 18, 20, 6), 12, W, 9), *[upright(x, 56, 40, 17, m, 0) for x, m in ((52, W), (66, K), (80, W))], line("10,80 92,80", 11, W, 0), *[b for x in (20, 48, 76) for b in (facing(x, 89, 9, 11, K, 10), ball(x, 89, 5, W, 10))], ball(96, 56, 10, R, 0)],
    fitness=spin([line("2,54 106,54", 11, W), upright(17, 54, 42, 15, W), upright(33, 54, 68, 18, K), upright(75, 54, 68, 18, K), upright(91, 54, 42, 15, R)], -35),
    news=[tube([(90, 26), (102, 26), (102, 100), (30, 100)], 9, K, -8), tube(SHEET, 19, W, -8, True), tube(SHEET, 10, K, 4, True), line("12,26 82,26", 13, W, 0), plate(box(8, 42, 36, 28, 5), 14, R, 0), *[line(f"54,{y} 84,{y}", 8, K, -1) for y in (46, 63)], line("12,80 82,80", 8, K, -1)],
    books=[plate(box(6, 76, 94, 25, 11), 25, K), line("28,88 94,88", 11, W, 9), plate(box(14, 50, 82, 25, 11), 25, W), line("22,62 70,62", 9, K, 10), *spin([plate(box(8, 23, 88, 25, 11), 25, K), line("14,36 76,36", 11, W, 9)], -7, 54, 36), plate(rnd("76,56 90,56 90,94 83,86 76,94", 3), 11, R, 16)],
    recorder=[plate(TAPE, 24, K, holes=REELS), rim(TAPE), plate(box(14, 42, 80, 30, 14), 12, W, 9, holes=REELS), *[facing(x, 57, 12, 5, K, 16) for x in (32, 76)], plate(box(18, 25, 72, 11, 4), 10, R, 10), plate(rnd("26,93 33,79 75,79 82,93", 4), 10, W, 9)],
    podcasts=[tube(arc(54, 44, 36, 90, 270), 11, W, -4), line("54,80 54,94", 11, K, -4), lying(54, 99, 60, 15, W, 0), lying(54, 14, 38, 20, R), lying(54, 30, 46, 16, K), lying(54, 44, 48, 16, W), lying(54, 58, 44, 16, K)],
    radio=[line("30,38 96,8", 16, W, -14), line("30,38 96,8", 7, K, -5), plate(box(3, 36, 102, 60, 15), 26, W, 0, .12), tube(box(3, 36, 102, 60, 15), 10, K, 0, True), facing(33, 66, 16, 8, K, 12), facing(33, 66, 6, 7, K, 12), line("62,52 92,52", 8, K, 11), ball(79, 74, 11, R, 12), *[line(f"{x},96 {x},101", 11, K, -4) for x in (24, 84)]],
    tv=[*[line(p, 9, W, -8) for p in ("52,32 30,6", "56,32 78,6", "28,88 20,102", "80,88 88,102")], plate(box(4, 27, 100, 66, 16), 26, K), rim(box(4, 27, 100, 66, 16)), plate(box(16, 38, 58, 44, 15), 13, W, 9), ball(88, 49, 7.5, R, 12), ball(88, 70, 6, W, 12)],
    translate=[plate(TALK1, 20, K, -4), rim(TALK1, -3), line("23,48 35,17 47,48", 8, W, 8), line("28,38 42,38", 8, R, 11), plate(TALK2, 20, W, 8), tube(TALK2, 9, K, 9, True), line("74,54 76,58", 7, K, 18), line("59,65 92,65", 7, K, 18), line(curve("84,66 78,80 60,92"), 7, K, 18), line(curve("67,66 74,81 92,92"), 7, K, 18)],
    school=[lying(54, 99, 96, 15, K, -4), plate(rnd("42,8 66,8 66,40 98,88 92,100 16,100 10,88 42,40", 9), 30, W, 0, .12), lying(54, 12, 44, 15, K, 6), plate(rnd("36,62 72,62 88,88 82,93 26,93 20,88", 6), 14, R, 14)],
    drawing=[plate(PALETTE, 22, W, 0, .1, holes=(disc(34, 74, 8.5),)), *[ball(x, y, 8.5, K, 8) for x, y in ((22, 48), (40, 28), (66, 26))], line("101,99 72,64", 11, K, 20), line("72,64 67,58", 13, W, 20), line("65,56 51,40", 15, R, 20, 4)],
    recipes=[*[line(f"{x},62 {x + d * 8},62", 15, W, -6) for x, d in ((10, -1), (98, 1))], plate(rnd("10,44 98,44 94,92 84,101 24,101 14,92", 9), 40, K, 0, .1), rim(rnd("10,44 98,44 94,92 84,101 24,101 14,92", 9), 0, 7), lying(54, 41, 100, 18, W, 6), lying(54, 28, 70, 16, K, 6), ball(54, 14, 10, R, 6)],
    coffee=[tube(arc(80, 60, 16, 0, 180), 12, R, -4), plate(rnd("8,40 86,40 80,78 64,93 30,93 14,78", 10), 40, W, 0, .1), lying(47, 41, 86, 14, K, -24), lying(47, 98, 94, 15, K, 0), *[line([(x + 4.5 * math.sin(i / 20 * 2 * math.pi), 27 - i * 1.2) for i in range(21)], 8, K, 4) for x in (34, 58)]],
    tickets=[*spin([plate(ticket(6, 30, 96, 50), 16, K, -8), rim(ticket(6, 30, 96, 50), -8, 7)], -27), *spin([plate(ticket(3, 42, 100, 50), 18, W, 4), ball(40, 67, 12.5, R, 11), *[ball(76, y, 3.6, K, 13) for y in (51, 62, 73, 84)]], -6)],
    flashlight=spin([line("12,54 54,54", 27, K), upright(14, 54, 30, 13, W, 1), plate(rnd("46,42 76,26 76,82 46,66", 7), 30, W, 0), upright(78, 54, 64, 15, K, 2), line("32,50 42,50", 11, R, 12), *[line(p, 9, K) for p in ("94,54 106,54", "92,34 102,28", "92,74 102,80")]], -45, 54, 54),
    compass=[facing(54, 9, 7, 8, K, -6), facing(54, 61, 38, 24, W, -9), facing(54, 61, 38, 14, K, 4), *[line(p, 7, W, 0) for p in ("54,30 54,34", "54,88 54,92", "23,61 27,61", "81,61 85,61")], line("54,61 78,27", 19, R, 14, 4), line("54,61 30,95", 19, K, 14, 4), line("54,61 30,95", 28, W, -4, 12), ball(54, 61, 6, W, 21)],
    scanner=[*[tube(bend(f"{x},{y + d * 25} {x},{y} {x + e * 25},{y}", 9), w, m, z) for w, m, z in ((20, W, -8), (11, K, 2)) for x, e in ((9, 1), (99, -1)) for y, d in ((9, 1), (99, -1))], *[line(f"{x},32 {x},76", w, m, -4) for x, w, m in ((29, 11, K), (42, 8, W), (55, 12, K), (68, 8, W), (80, 10, K))], line("6,54 102,54", 12, R, 10)],
    passwords=spin([line("46,54 104,54", 15, W), line("80,58 80,76", 13, K, -2), line("98,58 98,70", 13, K, -2), facing(24, 54, 19, 24, W, -7), facing(24, 54, 19, 14, K, 4), upright(52, 54, 27, 13, R, 3)], -45),
    security=[tube([(32, 54)] + arc(54, 32, 22, -90, 90) + [(76, 54)], 14, W, -6), plate(box(11, 46, 86, 55, 14), 26, K), rim(box(11, 46, 86, 55, 14)), ball(54, 67, 9.5, R, 11), line("54,67 54,85", 8, R, 11, 14)],
    assistant=[line("54,30 54,16", 7, K, -4), *[upright(x, 50, 26, 12, K, -4) for x in (8, 100)], lying(54, 97, 66, 18, K, -2), lying(54, 83, 48, 14, W, -4), plate(box(12, 26, 84, 50, 21), 34, W, 0, .1), plate(box(21, 36, 66, 29, 14), 14, K, 13), *[ball(x, 50.5, 7.5, W, 19) for x in (41, 67)], ball(54, 11, 9.5, R, -4)],
    search=[tube("66,66 78,78", 13, W, -2), tube("80,80 94,94", 20, K), tube("95,95 98,98", 21, R, 0), facing(42, 42, 31, 25, W, -9), facing(42, 42, 31, 14, K, 2)],
    downloads=[*[tube(bend("10,66 10,96 98,96 98,66", 9), w, m, z) for w, m, z in ((24, W, -9), (14, K, 1))], line("54,10 54,46", 20, K, 2), plate(rnd("20,42 88,42 54,80", 9), 20, R, 5)],
    cloud=[ball(26, 38, 20, W), ball(50, 27, 26, W), ball(82, 36, 21, W), tube("27,46 83,46", 26, W, 3), tube("24,52 86,52", 25, K, -8), line("54,86 54,101", 14, R, 0), plate(rnd("28,91 80,91 54,67", 6), 16, R, 2)],
    home=[line("80,36 80,18", 15, W, -10), plate(rnd("16,54 54,18 92,54 92,101 16,101", 8), 22, W, -4), line("9,54 54,14 99,54", 26, W, -4), line("9,54 54,14 99,54", 16, K, 8), plate(box(41, 62, 26, 39, 8), 14, R, 6)],
    people=[*[b for x in (20, 88) for b in (bust(x, 60, 42, 38, W, -8), ball(x, 45, 13.5, K, -8))], bust(54, 52, 50, 48, K, 4, 24), rim(bust(54, 52, 50, 48, K)["p"], 4, 8), ball(54, 31, 17, R, 6)],
    plants=[line("54,64 54,30", 8, K, -4), *[line(f"54,66 {54 + d * a},{y}", w, m, z, e) for d in (-1, 1) for a, y in ((37, 47), (27, 22)) for w, m, z, e in ((12, W, -24, 30), (5, K, -4, 21))], ball(54, 16, 14, R, 6), plate(rnd("22,70 86,70 78,102 30,102", 8), 36, W, 4, .1), lying(54, 68, 74, 16, K, 12)],
    sleep=[plate(MOON, 24, W, 0, .1), tube(MOON, 9.5, K, 3, True), line("64,8 92,8 64,37 92,37", 11, R, 4), line("97,49 109,49 97,60 109,60", 7, K, 4)],
    calm=[lying(50, 94, 92, 22, K), lying(60, 74, 70, 20, W, 2, -5), lying(47, 55, 56, 19, K, 0, 6), lying(60, 37, 42, 18, W, 2, -8), lying(50, 21, 28, 16, R, 0, 7)],
    sports=[*spin([*[line(p, 4.2, W, -4) for p in ("42,10 42,62", "54,6 54,66", "66,10 66,62", "28,24 80,24", "26,36 82,36", "28,48 80,48")], tube(disc(54, 36, 27, 32), 18, W, -8, True), tube(disc(54, 36, 27, 32), 11, K, 2, True), line("54,70 54,84", 12, W), line("54,86 54,106", 16, K, 2)], 38), ball(86, 88, 14, R, 4)],
    work=[tube(bend("34,38 34,14 74,14 74,38", 9), 21, W, -14), tube(bend("34,38 34,14 74,14 74,38", 9), 11, K, -5), plate(box(4, 32, 100, 66, 14), 26, K), rim(box(4, 32, 100, 66, 14)), line("12,60 96,60", 9, W, 11), plate(box(43, 50, 22, 22, 7), 14, R, 16)],
    gifts=[*[tube(turned(disc(54 + d * 21, 20, 17, 10), d * 22, 54 + d * 21, 20), 10, W, 0, True) for d in (-1, 1)], plate(box(12, 46, 84, 55, 9), 26, W, -4), plate(box(5, 32, 98, 23, 10), 23, K, 6), line("54,60 54,94", 14, K, 8), ball(54, 24, 11.5, R, 8)],
    tasks=[tube(box(10, 18, 78, 78, 18), 25, W, -8, True), tube(box(10, 18, 78, 78, 18), 15, K, 3, True), line("33,54 50,72 98,14", 17, R, 14)],
    meetings=[plate(TALK3, 22, W, 0, .1), tube(TALK3, 10, K, 2, True), *[ball(x, 27, 7.5 if x != 54 else 9.5, R if x == 54 else K, 10) for x in (32, 54, 76)], bust(25, 84, 46, 22, K, 0), ball(25, 71, 13, W, 2), bust(83, 84, 46, 22, W, 0), ball(83, 71, 13, K, 2)],
)
STYLE = dict(name="Balancing Act", has=tuple(THINGS), draw=draw, halo=.9)

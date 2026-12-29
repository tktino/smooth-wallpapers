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
def ball(x, y, r, m, z=0.): return dict(kind="ball", x=x, y=y, r=r, m=m, z=z)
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


@lru_cache(4)
def whole(job, night=False): return build(THINGS[job], 12, night)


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
THINGS = dict(
    phone=_phone(),
    messages=[plate(BUBBLE, 16, W, -3, .16), tube(BUBBLE, 25, W, -9, True), tube(BUBBLE, 13.5, K, 2, True), ball(33, 45, 8.5, K, 8), ball(54, 45, 8.5, K, 8), ball(76, 45, 11, R, 8)],
    camera=[lying(54, 38, 98, 25, W), lying(54, 61, 102, 25, K), lying(54, 84, 98, 25, W), lying(76, 22, 30, 13, K), ball(25, 21, 10, R), facing(54, 61, 26, 15, K, 46), facing(54, 61, 14.5, 11, W, 48), ball(54, 61, 11, K, 46)],
    calendar=[plate(box(8, 20, 92, 82, 20), 24, K, 0, .10), tube("16,29 92,29", 21, W, 9), *[tube(f"{x},12 {x},30", 11, K, 21) for x in (33, 75)], *[ball(24 + 20 * i, 54 + 17.5 * j, 6.6 if (i, j) != (2, 1) else 9.5, W if (i, j) != (2, 1) else R, 13) for i in range(4) for j in range(3)]],
    music=[tube("33,30 33,84", 11, K), tube("89,18 89,74", 11, K), tube("34,32 88,20", 17, W, 3), tube("34,18 88,6", 19, K, 6), ball(21, 86, 18.5, W, 3), ball(77, 76, 18.5, R, 3)],
    mail=[tube(box(8, 20, 92, 70, 14), 13, K, -5, True), plate(box(6, 18, 96, 74, 16), 24, W, 0, .10), plate(curve("17,20 54,16 91,20 94,28 77,48 60,63 54,66 48,63 31,48 14,28", True), 18, K, 10, .14), ball(54, 63, 11, R, 18)],
    maps=[lying(54, 98, 46, 12, K, -12), plate(PIN, 22, K, 4, .12), tube(PIN, 9, W, 2, True), facing(54, 38, 16.5, 11, W, 17), ball(54, 38, 11, R, 18)],
    clock=[*[tube(f"{54 + d * 24},86 {54 + d * 33},100", 13, W, -6) for d in (-1, 1)], *[ball(54 + d * 29, 21, 15, W, -4) for d in (-1, 1)], tube("54,20 54,10", 10, K, -4), plate(disc(54, 60, 36), 16, W, 0, .06), facing(54, 60, 35, 15, K, 4), tube("54,60 54,40", 8, K, 13), tube("54,60 68,69", 9, R, 14)],
    weather=[ball(77, 30, 24, R, -22), ball(27, 54, 19, W), ball(50, 41, 26, W), ball(80, 53, 20, W), tube("28,60 82,60", 28, W, 3), tube("25,67 85,67", 27, K, -8), *[tube(f"{x + 3},{y} {x - 3},{y + 11}", 11, m, 4) for x, y, m in ((30, 88, W), (56, 93, K), (81, 88, W))]],
    pets=[tube(curve("76,94 92,94 101,84 99,70 97,58"), 13, K, -10), ball(97, 56, 7.5, W, -9), lying(50, 95, 74, 21, K), lying(50, 78, 64, 20, W), lying(50, 63, 52, 17, K), *[tube(f"{50 + d * 18},27 {50 + d * 23},9", 25, K, 4, end=7) for d in (-1, 1)], lying(50, 37, 64, 42, W), *[ball(50 + d * 14, 36, 5.6, K, 27) for d in (-1, 1)], lying(50, 44.5, 9, 6, K, 29), ball(50, 63, 7.5, R, 27)],
)
STYLE = dict(name="Balancing Act", has=tuple(THINGS), draw=draw, halo=.9)

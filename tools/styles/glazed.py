"""Tile Street: things of a street, built of large glazed tiles. White clay under thick glaze: at every rim the glaze is thin and the clay shows, in the hollows it pools and darkens. Each tile is a little cushion, tilted a hair differently, with a window mirrored in it.
A thing is a list of pieces, from the back to the front:
  tile(path, color, grid, pat=, c2=, ...)  a surface laid with tiles; the grid says how they follow the form
  glaze(path, color, up=)                  one piece of glazed clay, rounded up high
  rod(path, color, w=)                     a round bar of glazed clay
Grids: flat(w, h, x0, y0, shift) cyl(cx, R, n, h, y0, bow) ball(cx, cy, R, n, m) ring(cx, cy, (radii), n, squash) arch(cx, cy, r, wide, n, h)
Paths are written on 108 by 108 units."""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from felt import Cloth, put, far, soft, box, disc, egg, clouds, tile as cut, ONE, K

W = dict(cobalt="#1D4C9E", deep="#143270", sea="#2F9486", mint="#9CCFBE", honey="#E09A2A", ox="#9A2C28", white="#F6F1E4", leaf="#4B8C4A", sky="#8FC0DC", ink="#1B2138", iron="#3A4152", clay="#EFE6D3", joint="#DDD3BE", rose="#D98A78")
rgb = lambda c: np.array([int(W.get(c, c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
SUN = np.array([-.42, -.56, .714])
TAU = 2 * math.pi

tile = lambda d, c, grid, pat=None, c2="white", c3=None, **k: dict(of="glazed", d=d, c=c, grid=grid, pat=pat, c2=c2, c3=c3 or c2, **k)
glaze = lambda d, c, up=5, **k: dict(of="glazed", d=d, c=c, grid=None, up=up, **k)
rod = lambda d, c, w=4, **k: dict(of="glazed", d=d, c=c, grid=None, up=w * .5, w=w, **k)


# ---- how the tiles lie: where a point is, counted in tiles, and how the form turns away there
def flat(w, h, x0=0, y0=0, shift=0):
    def g(x, y): v = (y - y0) / h; return (x - x0) / w + shift * (np.floor(v) % 2), v, 0 * x, 0 * x
    return g


def cyl(cx, R, n, h, y0=0, bow=0, shift=0):
    def g(x, y): s = np.clip((x - cx) / R, -.999, .999); v = (y - y0 - bow * np.sqrt(1 - s * s)) / h; return np.arcsin(s) / math.pi * n + n / 2 + shift * (np.floor(v) % 2), v, s * .92, 0 * x
    return g


def ball(cx, cy, R, n, m, turn=.0):
    def g(x, y): a, b = (x - cx) / R, (y - cy) / R; l = np.maximum(np.hypot(a, b), 1e-6); q = np.minimum(l, .995) / l; a, b = a * q, b * q; z = np.sqrt(np.maximum(1 - a * a - b * b, 1e-4)); lat = np.arcsin(np.clip(b, -1, 1)); return np.arctan2(a, z) / math.pi * n + n / 2 + turn, lat / math.pi * m + m / 2, a * .94, b * .94
    return g


def ring(cx, cy, radii, n, squash=1., turn=0.):
    r_ = np.array(radii, float); n = np.atleast_1d(n)
    def g(x, y): a, b = x - cx, (y - cy) / squash; l = np.hypot(a, b); v = np.interp(l, np.r_[0, r_], np.arange(len(r_) + 1.)); i = np.clip(np.floor(v).astype(int), 0, len(r_) - 1); k = np.resize(n, len(r_))[i]; return (np.arctan2(a, -b) / TAU + .5) * k + turn, v, 0 * x, 0 * x
    return g


def arch(cx, cy, r, n, h):
    """Along a gate: wedges above, blocks below."""
    def g(x, y): a, b = x - cx, y - cy; l = np.hypot(a, b); up = b < 0; return np.where(up, (np.arctan2(a, -b) / math.pi + .5) * n, np.where(a < 0, -b / h, n + b / h)), np.where(up, l, abs(a)) / r - 1 + 50, 0 * x, 0 * x
    return g


# ---- what is pressed into a tile; a and b run from -1 to 1. Below 0 is inside; the first shape carries the second color, the next the third
def leaves(a, b):
    """Four leaves from the middle to the corners and a round seed."""
    p, q = abs(a), abs(b); s, t = (p + q) / 1.414, (p - q) / 1.414; return [np.maximum(abs(t) - .25 * np.sin(np.clip((s - .26) / .86, 0, 1) * math.pi) ** .8, .28 - s), np.hypot(a, b) - .17]
def star(a, b): t = np.arctan2(a, b); r = np.hypot(a, b); w = abs((t / TAU * 8) % 1 - .5) * 2; return [r - (.34 + .44 * w ** 1.3), r - .2]
def rings(a, b): r = np.hypot(a, b); return [abs(r - .56) - .13, r - .22]
def petal(a, b): return [np.minimum(np.hypot(abs(a) - 1, abs(b) - 1) - .52, np.hypot(a, b) - .30), np.hypot(a, b) - .13]
def sprig(a, b): return [np.minimum(np.hypot((abs(a) - .34) / .30, (b + .02 + .5 * (abs(a) - .34)) / .46) - 1, np.hypot(a / .20, (b + .52) / .34) - 1) * .25, np.maximum(abs(a) - .06, abs(b - .2) - .62)]
def scale(a, b): return [np.hypot(a, (b + 1) * .8) - 1.12]
def bar(a, b): return [abs(b) - .34]


class Kiln(Cloth):
    def glazed(s, p):
        k, A = s.k, p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2]))); s.n += 1; ways = [(np.c_[np.array(q, float), np.ones(len(q))] @ A[:2].T * k, cl) for q, cl in trace(p["d"])]; al = np.concatenate([q for q, _ in ways]); wide = p.get("w", 0) * z * k
        b = s.room(*al.min(0), *al.max(0), wide / 2 + 3 * k + 14 * k * (s.a.max() > 0)); x0, y0, x1, y1 = b; w, h = x1 - x0, y1 - y0
        if w < 3 or h < 3: return
        im = Image.new("L", (w * 2, h * 2)); dr = ImageDraw.Draw(im)
        if wide:
            for q, cl in ways:
                q = [((x - x0) * 2, (y - y0) * 2) for x, y in (np.r_[q, q[:1]] if cl else q)]; dr.line(q, fill=255, width=max(2, int(wide * 2)), joint="curve")
                for x, y in q: dr.ellipse((x - wide, y - wide, x + wide, y + wide), fill=255)
        else:
            ways.sort(key=lambda q: -np.ptp(q[0][:, 0]) * np.ptp(q[0][:, 1]))
            for i, (q, _) in enumerate(ways): dr.polygon([((x - x0) * 2, (y - y0) * 2) for x, y in q], fill=0 if i and p.get("hole") else 255)
        m = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
        if not wide: m = np.clip((soft(m, p.get("melt", .5) * k * z) - .5) * 2.4 + .5, 0, 1)
        t_ = 2; ms = m[::t_, ::t_] > .5; edge = far(ms, 26 * z * k / t_) * t_ / k; edge = np.asarray(Image.fromarray(edge).resize((ms.shape[1] * t_, ms.shape[0] * t_), Image.BICUBIC), np.float32)[:h, :w]; edge = np.maximum(soft(edge, (.55 if p.get("up") else .18) * k), 0)
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32) / k; I = np.linalg.inv(A); X, Y = I[0, 0] * xs + I[0, 1] * ys + I[0, 2], I[1, 0] * xs + I[1, 1] * ys + I[1, 2]; cl = cut(clouds(), y0, x0, h, w, s.n); cl2 = cut(clouds(), y0 * 3, x0 * 3, h, w, s.n + 5)
        up = p.get("up", 0) * z; nx, ny = p.get("n", (0, 0)); nx, ny = nx + 0 * X, ny + 0 * X; base = np.broadcast_to(rgb(p["c"]), (h, w, 3)).copy(); ridge = np.zeros((h, w), np.float32); g = None; d = edge
        if p["grid"]:
            u, v, fx, fy = p["grid"](X, Y); nx, ny = nx + fx, ny + fy; J = p.get("joint", .85) * z / 2; i, j = np.floor(u), np.floor(v); a, b_ = u - i, v - j
            gu, gv = np.minimum(np.hypot(*np.gradient(u, 1 / k)), np.hypot(*np.gradient((u + .5) % 1, 1 / k))), np.hypot(*np.gradient(v, 1 / k)); gu, gv = np.maximum(gu, 1e-4), np.maximum(gv, 1e-4); du, dv = np.minimum(a, 1 - a) / np.minimum(gu, 5), np.minimum(b_, 1 - b_) / np.minimum(gv, 5)
            g = np.minimum(du, dv) - J; r_ = .9 * z; c_ = np.clip(1 - du / (r_ + J), 0, 1) ** 2 + np.clip(1 - dv / (r_ + J), 0, 1) ** 2; g = np.where(c_ > 0, np.minimum(g, (1 - np.sqrt(c_)) * (r_ + J) - J), g); d = np.minimum(edge, np.maximum(g, 0))
            h1 = np.sin(i * 12.9898 + j * 78.233 + s.n * 3.1) * 43758.5453; h1 = h1 - np.floor(h1); h2 = np.sin(i * 39.346 + j * 11.135 + s.n) * 24634.634; h2 = h2 - np.floor(h2); nx, ny = nx + (h1 - .5) * .15 + (a - .5) * .46, ny + (h2 - .5) * .15 + (b_ - .5) * .50
            if p.get("alt"): q = ((i + j) % 2 == 1)[..., None]; base = np.where(q, rgb(p["alt"]), base)
            if p["pat"] is not None:
                for f_, c in zip(p["pat"](a * 2 - 1, b_ * 2 - 1), (p["c2"], p["c3"])): sz = 2 * np.maximum(gu, gv); D = f_ / sz; q = step(.25, -.25, D)[..., None] if p.get("on") is None else (step(.25, -.25, D) * p["on"](i, j))[..., None]; base = base * (1 - q) + rgb(c) * q; ridge = np.maximum(ridge, np.exp(-(D / (.42 * z)) ** 2) * (1 if p.get("on") is None else p["on"](i, j)))
            base = base * (1 + (h1 - .5) * .15)[..., None]
        for d_, c in p.get("zones", ()):                     # fields of another glaze that run over the joints
            zi = Image.new("L", (w * 2, h * 2)); e = ImageDraw.Draw(zi)
            for r, _ in trace(d_): r = np.c_[np.array(r, float), np.ones(len(r))] @ A[:2].T * k; e.polygon([((x - x0) * 2, (y - y0) * 2) for x, y in r], fill=255)
            q = soft(np.asarray(zi.resize((w, h), Image.BOX), np.float32) / 255, .16 * k); base = base * (1 - q[..., None]) + rgb(c) * q[..., None] * (1 if g is None else (1 + (h1 - .5) * .15)[..., None]); q = soft(q, .28 * k); ridge = np.maximum(ridge, 4 * q * (1 - q) * .85)
        r = p.get("edge", 1.5) * z; H = 1.15 * r * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1))
        if up: R = max(min(float(edge.max()), p.get("round", 14) * z), .3); H = H * .35 + up * np.sqrt(np.clip(1 - (1 - np.clip(edge / R, 0, 1)) ** 2.1, 0, 1))
        if up: H = soft(H, min(1.1, .16 * R) * k)
        H = soft(H + .28 * ridge, .12 * k) + .10 * cl2; gy, gx = np.gradient(H, 1 / k); gx, gy = np.clip(gx, -2.2, 2.2), np.clip(gy, -2.2, 2.2); nx, ny = nx - gx, ny - gy; l = np.sqrt(nx * nx + ny * ny + 1); nx, ny, nz = nx / l, ny / l, 1 / l
        # the glaze: thin on rims and ridges, thick in the hollows and toward the foot of a tile
        thin = np.maximum(1 - step(.0, p.get("rim", 1.25) * z, d), ridge * .72); pool = np.clip(np.exp(-((d - 2.1 * z) / (1.0 * z)) ** 2) * .55 + .28 * cl + (.30 * (b_ - .4) if g is not None else 0), -.3, 1); lum = base.mean(-1, keepdims=True); dark = base ** (1.10 + .60 * np.maximum(pool, 0)[..., None]); dark = dark * (1 - .10 * np.maximum(pool, 0)[..., None]) * (1 - .10 * np.minimum(pool, 0)[..., None])
        clay = rgb("clay"); q = (thin * .84)[..., None]; c = dark * (1 - q) + (clay * .82 + base * .18) * q
        dif = np.clip(nx * SUN[0] + ny * SUN[1] + nz * SUN[2], 0, 1) / SUN[2]; t = .40 + .60 * dif; c = c * np.stack([t ** .92, t, t ** 1.08], -1) * p.get("lum", 1)
        f1 = np.exp(-(abs(cl2 * 1.0 + .42 * cl) / .035) ** 2) + .7 * np.exp(-(abs(cl - .55 * cl2 + .4) / .03) ** 2); c = c * (1 - p.get("crackle", .10) * np.clip(f1, 0, 1) * (1 - thin))[..., None]
        rx, ry = 2 * nz * nx, 2 * nz * ny; win = np.exp(-(abs(rx + .47) / .17) ** 4 - (abs(ry + .56) / .20) ** 4); low = np.exp(-(abs(rx - .55) / .16) ** 2 - (abs(ry - .66) / .16) ** 2); fres = .015 + .34 * (1 - nz) ** 3; sh = p.get("shine", 1); c = c + (1 - c) * np.clip(sh * (.80 * win + .16 * low + fres * np.clip(.6 - ry, 0, 1) + .045 * np.clip(-ry * 1.4 - rx * .6, 0, 1)), 0, .93)[..., None] * np.array([.97, .99, 1.])
        if g is not None: j_ = step(.10 * z, -.10 * z, g) * (edge > .35 * z); joint = rgb(p.get("jc", "joint")) * (.80 + .20 * dif)[..., None] * p.get("lum", 1) * (1 + .05 * cl2)[..., None]; c = c * (1 - j_[..., None]) + joint * j_[..., None]
        s.fall(m, b, p.get("high", 1.8 + .5 * up), .5); s.over(b, c, m)

    def sew(s, l):
        for p in l: s.glazed(p)
        return s


digits = {"1": "M-6 -9L2 -16V16", "3": "M-8 -13C-3 -18 9 -17 8 -8C7 -2 0 -1 -2 -1C2 -1 10 0 9 8C8 18 -5 18 -9 12"}
foot = lambda x, y, X, Y, c, n, **k: tile(box(x, y, X, Y, 1.6), c, flat((X - x) / n, Y - y, x, y), **k)

THINGS = dict(
    phone=[rod("M14 40C4 50 16 58 8 66S14 82 20 84", "ink", 3), glaze(box(32, 28, 42, 50, 2), "honey", 3), glaze(box(66, 28, 76, 50, 2), "honey", 3),
           tile("M34 42H74C82 42 86 46 88 53L98 90H10L20 53C22 46 26 42 34 42Z", "cobalt", flat(22, 16, 10, 42), leaves, "sky", "honey"), foot(5, 89, 103, 102, "honey", 6, pat=None),
           glaze(disc(54, 68, 22), "white", 3), *[glaze(disc(54 + 14.5 * math.sin(t), 68 - 14.5 * math.cos(t), 3.7), "deep", .6, high=.2, shine=.5) for t in (math.radians(25 + 33 * i) for i in range(10))], glaze(disc(54, 68, 7.5), "honey", 3),
           tile("M4 24C4 9 26 4 54 4S104 9 104 24V32C104 38 100 40 94 40H84C78 40 76 36 76 31C75 25 66 22 54 22S33 25 32 31C32 36 30 40 24 40H14C8 40 4 38 4 32Z", "cobalt", flat(16.7, 60, 4, -10), None, up=6, joint=1)],
    messages=[tile("M22 24H86V97H22Z", "sea", cyl(54, 32, 6, 22.6, 22, 3), star, "white", "honey"), tile("M16 90C28 97 80 97 92 90V101C80 107 28 107 16 101Z", "ox", cyl(54, 38, 7, 30, 84, 5)), tile("M54 6C70 7 84 14 90 24C80 31 28 31 18 24C24 14 38 7 54 6Z", "honey", cyl(54, 36, 7, 30, -4, 5), None, up=5), glaze(disc(54, 7, 5.5), "ox", 4),
              *put([glaze(box(-22, -19, 22, 19, 1.6), "white", 1.2, high=2.6), rod("M-15 -10C-11 -14 -9 -6 -4 -10S4 -6 8 -10S14 -9 16 -10", "cobalt", 3, high=.3), rod("M-15 0C-11 -4 -9 4 -4 0S3 3 5 0", "cobalt", 3, high=.3), glaze("M9 15C1 9 -1 5 1 2C3 0 7 0 9 4C11 0 15 0 17 2C19 5 17 9 9 15Z", "ox", 2.4, high=.6)], -9, move=(38, 46), size=1.12),
              *put([glaze(box(-17, -14, 17, 14, 1.6), "honey", 1.2, high=2.6), rod("M-10 -5C-7 -9 -5 -1 -1 -5S6 -1 10 -5", "ink", 2.8, high=.3), rod("M-10 5C-7 1 -5 9 -1 5", "ink", 2.8, high=.3)], 8, move=(74, 74), size=1.15)],
    camera=[tile(box(34, 14, 74, 36, 3), "white", flat(13.33, 14, 34, 15)), glaze(box(12, 25, 28, 36, 3), "ox", 3), tile(box(5, 33, 103, 93, 4), "sea", flat(16.33, 15, 5, 33), petal, "mint", "honey", on=lambda i, j: ((i + j) % 2 == 0) * 1.), foot(2, 91, 106, 103, "cobalt", 7), glaze(box(9, 38, 25, 50, 2), "honey", 2), rod("M17 38V50", "white", 1.4, high=.2),
            glaze("M84 91V68C84 60 98 60 98 68V91Z", "ox", 2), glaze(disc(94.5, 80, 1.7), "honey", 1.2), tile(disc(52, 62, 30), "white", ring(52, 62, (21, 30), 12), None, up=3, round=6), tile(disc(52, 62, 21), "cobalt", ring(52, 62, (13, 21), 8), None), glaze(disc(52, 62, 13), "ink", 4, shine=1.3), glaze(egg(47, 56, 3.4, 2.8), "white", 1, high=.1)],
    browser=[tile("M42 70H66L70 92H38Z", "white", flat(14, 11, 40, 70)), tile(disc(54, 40, 36.5), "cobalt", ball(54, 40, 36.5, 7, 6, .5), None, zones=(("M24 22C32 8 48 4 56 8C62 14 50 20 54 28C48 36 42 32 38 40C44 48 32 54 26 46C20 40 18 30 24 22Z", "leaf"), ("M52 44C60 38 70 44 70 52C68 62 60 66 57 74C50 70 46 54 52 44Z", "leaf"), ("M70 16C80 18 90 30 90 40C86 48 78 42 76 36C68 34 64 22 70 16Z", "leaf")), joint=.8),
             tile(egg(54, 84, 48, 9), "sea", ring(54, 84, (40, 48), 18, .19)), glaze(egg(54, 84, 41, 6.6), "sky", .6, high=.2, shine=1.3), rod("M22 84C30 82 34 86 40 84M66 86C74 83 80 87 86 84", "white", 1.4, high=.1), tile("M42 72H66L68 84C60 87 48 87 40 84Z", "white", flat(14, 14, 40, 72)), tile("M6 84C8 96 100 96 102 84L97 99C82 107 26 107 11 99Z", "honey", cyl(54, 48, 9, 26, 77, 9), rings, "ox", "white")],
    mail=[tile(box(22, 24, 86, 96, 1), "ox", flat(16, 18, 22, 24), leaves, "rose", "honey", on=lambda i, j: (j != 1) * 1.), foot(16, 93, 92, 104, "ink", 4), tile("M18 25L46 9H62L90 25Z", "honey", flat(14.4, 20, 18, 7)), foot(14, 23, 94, 32, "honey", 5), glaze(disc(54, 8, 6), "honey", 4),
          *put([glaze(box(-33, -21, 33, 24, 1.6), "white", 1.6, high=3.4), rod("M-30 -18L0 4L30 -18", "cobalt", 3, high=.4), glaze(disc(0, 4, 6), "ox", 3, high=.8)], -6, move=(54, 51), size=1.02), glaze(box(17, 62, 91, 80, 4), "honey", 4, high=3), glaze(box(25, 65, 83, 71, 2), "ink", .4, high=.1, shine=.3), rod("M30 76H78", "ox", 2, high=.2)],
    photos=[tile("M8 25C8 12 20 17 28 12C38 2 70 2 80 12C88 17 100 12 100 25V83C100 96 88 91 80 96C70 106 38 106 28 96C20 91 8 96 8 83Z", "honey", ring(54, 54, (30, 80), 20), None, up=4, round=6), tile("M17 30C17 22 25 25 32 20C40 12 68 12 76 20C83 25 91 22 91 30V78C91 86 83 83 76 88C68 96 40 96 32 88C25 83 17 86 17 78Z", "sky", flat(25, 25, 16.500, 16.5), None, high=.4,
            zones=((disc(70, 34, 8), "honey"), ("M10 56C22 40 32 42 42 54L48 60H10Z", "sea"), ("M34 60C48 34 62 40 74 60Z", "leaf"), ("M10 59H98V98H10Z", "cobalt"), ("M10 78C30 70 48 82 62 86C76 88 90 80 98 78V100H10Z", "honey"), ("M56 70H80L75 78H61Z", "ox"), ("M66 47L67 68H55Z", "white"), ("M69 52L79 68H69Z", "white")))],
    calendar=[rod("M36 16C40 2 68 2 72 16", "ink", 3), tile("M8 32C8 22 18 22 28 20C36 10 72 10 80 20C90 22 100 22 100 32V96C100 100 98 102 94 102H14C10 102 8 100 8 96Z", "sea", flat(15.34, 15.3, 8, 25.4), leaves, "mint", "honey"), glaze(petals(54, 28, 7.5, 2, 8), "ox", 3, melt=.3), glaze(disc(54, 28, 3), "honey", 2, high=.4),
              *[q for x, n in ((33, "3"), (75, "1")) for q in (glaze(box(x - 19.5, 41, x + 19.5, 94, 3), "white", 2.6, high=3), *put([rod(digits[n], "cobalt", 7.4, high=.5)], move=(x, 68), size=1.18))]],
    music=[foot(12, 94, 26, 104, "ink", 1), foot(82, 94, 96, 104, "ink", 1), tile(box(10, 18, 98, 98, 1), "sea", flat(17.6, 17, 10, 18), star, "white", "honey"), foot(4, 9, 104, 19, "ox", 6), glaze(box(32, 25, 76, 48, 2), "white", 1.4, high=2.4), *[rod(f"M37 {y}H71", "cobalt", 1.2, high=.1) for y in (31, 35, 39, 43)], *[glaze(egg(x, y, 2.6, 2), "ink", 1, high=.1) for x, y in ((42, 41), (50, 37), (58, 39), (66, 33))],
           glaze(box(2, 52, 106, 80, 3), "ox", 4, high=5), *[glaze(box(8 + i * 11.5, 55, 19 + i * 11.5, 77, 1.4), "white", 1.6, high=.8, crackle=.05) for i in range(8)], *[glaze(box(16.2 + i * 11.5, 54, 22.6 + i * 11.5, 68, 1.2), "ink", 2.2, high=1) for i in (0, 1, 3, 4, 5)]],
    weather=put([tile("M30 58H78V100H30Z", "white", cyl(54, 24, 5, 14.5, 56, 2), leaves, "cobalt", "honey"), tile("M24 95C36 101 72 101 84 95V102C72 107 36 107 24 102Z", "cobalt", cyl(54, 30, 6, 30, 80, 5)), glaze("M47 92V78C47 69 61 69 61 78V92Z", "ink", 1.4), tile("M54 31C58 42 72 52 86 58C80 66 28 66 22 58C36 52 50 42 54 31Z", "honey", cyl(54, 34, 8, 8.5, 29, 6, .5), scale, "honey", "ox", up=3),
             rod("M54 40V26M34 30H74", "ink", 3), glaze("M28 30L37 24.500V35.500Z", "ink", 1.6), glaze("M72 25H80V35H72Z", "ink", 1.6), rod("M50 30V25M58 30V25", "honey", 2.4), glaze("M62 16C70 14 72 2 62 1C76 -3 88 4 86 14C93 10 94 20 88 24C80 28 70 28 64 25Z", "deep", 3.4), glaze("M34 12C34 5 42 2 48 6C52 9 51 14 56 16C62 17 68 15 72 18C72 25 64 29 54 28C44 27 39 21 39 15Z", "ox", 4.6), glaze("M50 17C56 17 64 18 68 19C64 24 56 25 52 22Z", "honey", 2, high=.6), glaze("M38 5C35 1 40 -1 41 2C42 -3 47 -2 46 2C50 0 51 5 47 6Z", "ox", 1.8), glaze("M36 9L26 12L36 14Z", "honey", 1.8), glaze(egg(37.5, 18, 2.2, 3.4), "ox", 1.8), glaze(disc(41, 9, 1.4), "white", .6, high=.1)], at=(54, 107), size=.95),
    settings=[tile("M28 104V26C28 2 80 2 80 26V104Z", "white", flat(17.4, 17.4, 28, 0), petal, "sky", "cobalt"), foot(16, 95, 84, 105, "cobalt", 4), rod("M54 60V84", "honey", 11), rod("M54 87H88C96 87 97 92 97 98", "honey", 10), glaze(box(90, 95, 104, 102, 2), "honey", 3), glaze(disc(54, 44, 13), "ink", 4), *[rod(f"M54 44Q{54 + 20 * math.sin(t - .42):.2f} {44 - 20 * math.cos(t - .42):.2f} {54 + 31 * math.sin(t):.2f} {44 - 31 * math.cos(t):.2f}", "ox", 7) for t in np.arange(5) * TAU / 5], tile(petals(54, 44, 39, 2.6, 10) + disc(54, 44, 27), "ox", ring(54, 44, (20, 60), 10), None, up=5, hole=1), glaze(disc(54, 44, 10), "honey", 5), glaze(disc(54, 44, 4), "ink", 2, high=.4)],
    coffee=[tile("M49 80H59L62 98H46Z", "cobalt", flat(20, 9, 44, 80)), tile("M30 101C32 94 76 94 78 101V104H30Z", "cobalt", flat(16, 20, 30, 90)), tile("M4 72C6 84 102 84 104 72V79C100 92 8 92 4 79Z", "ox", cyl(54, 50, 10, 40, 60, 11)), tile(egg(54, 72, 50, 13.5), "white", ring(54, 72, (17, 35, 50), (6, 12, 18), .27), None, alt="sea"), glaze(egg(50, 70, 34, 8.4), "white", 1.6, high=1.6), glaze(egg(50, 69, 24, 5.4), "sky", .6, high=.2),
            rod("M74 32C92 26 96 52 70 54", "cobalt", 7), tile("M20 24H80C81 46 72 66 60 69H40C28 66 19 46 20 24Z", "cobalt", cyl(50, 31, 5, 17.5, 28, 5), leaves, "white", "honey"), glaze(egg(50, 24, 30.5, 8), "white", 1.6, high=.6), glaze(egg(50, 25, 26, 5.8), "#4A2414", .5, high=.1, shine=1.2)],
    security=[tile("M6 104V51C6 -11 102 -11 102 51V104Z", "cobalt", arch(54, 51, 48, 9, 17.7), None, alt="white"), tile("M25 104V52C25 15 83 15 83 52V104Z", "ox", flat(14.5, 90, 25, 14), None, edge=2, rim=.8, high=.6), *[glaze(disc(x, y, 2.3), "honey", 1.6, high=.4) for x in (32.2, 46.7, 61.2, 75.7) for y in (38, 96)],
              rod("M41 66V52C41 36 67 36 67 52V66", "iron", 7.500, high=2.4), glaze(box(31, 58, 77, 93, 6), "honey", 7, high=4), glaze(disc(54, 71, 5), "ink", .6, high=.1, shine=.4), glaze("M51.500 72H56.500L58.500 84H49.500Z", "ink", .6, high=.1, shine=.4)],
)


@lru_cache(8)
def big(job): return Kiln(108 * K, 108 * K).sew(put(THINGS[job], at=(54, 54), size=.95)).picture()


def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Tile Street", halo=.95, has=tuple(THINGS), draw=draw)

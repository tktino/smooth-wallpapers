"""Buildings, drawn in one slanted view under one lamp: brick, plaster, stone, wood, shingle, copper and glass, close enough to see each stone. Walls and roofs are flat pieces, towers and domes are bands of small ones; every piece is painted in its own plane, shadows are laid on it where the other pieces stand before the lamp. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

F = np.float32; N = 1296; K = N / 108
A, E = math.radians(27), math.radians(24)                    # how far the view is turned, and how far it looks down
EYE = np.array([-math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E)])
RIGHT = np.array([math.cos(A), -math.sin(A), 0]); UP = np.array([math.sin(A) * math.sin(E), math.cos(A) * math.sin(E), math.cos(E)])
LAMP = np.array([.42, -.60, .68]); LAMP /= np.linalg.norm(LAMP); HALF = (LAMP + EYE) / np.linalg.norm(LAMP + EYE)
rgb = lambda h: np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], F) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)


# ---- Chance that is the same every time
def dice(i, j, s=0):
    q = np.sin(np.asarray(i, np.float64) * 127.1 + np.asarray(j, np.float64) * 311.7 + s * 74.7) * 43758.5453; return (q - np.floor(q)).astype(F)


def cloudy(u, v, r, s=0):
    u, v = u / r, v / r; i, j = np.floor(u), np.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (dice(i, j, s) * (1 - a) + dice(i + 1, j, s) * a) * (1 - b) + (dice(i, j + 1, s) * (1 - a) + dice(i + 1, j + 1, s) * a) * b - .5


mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]
flat = lambda c, u: np.ones(u.shape + (3,), F) * rgb(c)


# ---- Materials: from the place on the piece to (color, height, gloss, own light)
def plaster(c, dirt=1.):
    def m(u, v): t = flat(c, u) * (1 + .10 * cloudy(u, v, 9, 1) + .07 * cloudy(u, v, 2.2, 2))[..., None]; return mix(t, t * rgb("#C9A98C"), np.clip(cloudy(u, v * .35, 5, 3) * dirt, 0, 1) * .7), .06 * cloudy(u, v, .9, 4) + .22 * cloudy(u, v, 3.1, 5), 0, 0
    return m


def courses(c, joint, w, h, gap=.32, spread=.16, rough=.25, shift=.5, other=None, gloss=0.):
    """Bricks or blocks in rows."""
    def m(u, v):
        j = np.floor(v / h); x = u / w + shift * (j % 2); i = np.floor(x); a = np.minimum(x - i, 1 - x + i) * w; b = np.minimum(v / h - j, 1 - v / h + j) * h; d = np.minimum(a, b) - gap / 2
        t = flat(c, u) * (1 + spread * (dice(i, j) - .5) * 2)[..., None]
        if other: t = mix(t, flat(other, u), dice(i, j, 5) * .75)
        t = t * (1 + .14 * cloudy(u, v, 1.1, 2))[..., None]; k = step(-.05, .12, d)
        return mix(flat(joint, u), t, k), .42 * step(-.1, .32, d) + rough * (.35 * cloudy(u, v, .9, 3) + cloudy(u, v, 2.7, 9)) * k + .25 * (dice(i, j, 8) - .5) * k, gloss * k, 0
    return m


brick = lambda c="#B4513A", joint="#D9C3A5", w=5.4, h=2.5: courses(c, joint, w, h, other="#8E3B2E" if c == "#B4513A" else None)
stone = lambda c="#D8CBB2", joint="#A3937A", w=10, h=5.2: courses(c, joint, w, h, gap=.35, spread=.08, rough=.3)


def shingle(c, other, w=3.7, h=3.3, round_=1., gloss=.05):
    """Tiles in rows, each row lying on the one below."""
    def m(u, v):
        best = None
        for k in (0, 1):                                    # the row that hangs down over this one, else this one
            j = np.floor(v / h) + 1 - k; x = u / w + .5 * (j % 2); i = np.floor(x); a = (x - i - .5) * 2; y = v / h - j; low = -.42 * round_ * (1 - np.sqrt(np.clip(1 - a * a, 0, 1))) * -1 - .42 * round_ if k == 0 else -9
            here = y > low if k == 0 else np.ones(u.shape, bool); y2 = y - (low if k == 0 else -.0)
            t = flat(c, u); t = mix(t, flat(other, u), dice(i, j, 1) * .85); t = t * (1 + .16 * cloudy(u, v, 1.3, 4))[..., None]; g = step(0, .1, 1 - np.abs(a)); z = (.75 - .55 * y) * (.6 + .4 * g) if k == 0 else (.45 - .50 * y) * (.6 + .4 * g); t = t * (.62 + .38 * g)[..., None]
            if k == 0: first = (t, z, here)
            else: edge = step(0, .20, np.where(first[2], 1, 0)); shade = 1 - .42 * step(.42, .95, y); t = t * shade[..., None]; T = np.where(first[2][..., None], first[0], t); Z = np.where(first[2], first[1], z); best = (T, Z, gloss, 0)
        return best
    return m


def copper(c="#5FA893", bare="#B8704A", w=4.4, green=.8):
    """Sheets with standing seams, gone green where the rain runs."""
    def m(u, v): x = u / w; i = np.floor(x + .5); d = np.abs(x - i) * w; p = np.clip(.5 + 1.5 * cloudy(u * 1.5, v * .35, 3.2, 2) + (green - .5) * 1.6, 0, 1); t = mix(flat(bare, u), flat(c, u), p) * (1 + .13 * (dice(np.floor(x), 0) - .5) + .10 * cloudy(u, v, 1.2, 6))[..., None]; return t, .7 * step(.55, .22, d) + .1 * cloudy(u, v, 2.4, 7), .30 - .15 * p, 0
    return m


def wood(c, w=4., across=False, gap=.28, gloss=.04):
    def m(u, v):
        if across: u, v = v, u
        i = np.floor(u / w); d = np.minimum(u / w - i, 1 - u / w + i) * w - gap / 2; g = cloudy(u * 3.2 + 7 * dice(i, 1), v * .28, 1.3, 3) + .6 * cloudy(u * 7, v * .5, 1.1, 5)
        t = flat(c, u) * (1 + .15 * (dice(i, 3) - .5) + .24 * g)[..., None]; k = step(-.05, .14, d); return t * (.35 + .65 * k)[..., None], .4 * k + .07 * g, gloss, 0
    return m


def plain(c, gloss=.06, rough=.06, glow=0.):
    def m(u, v): return flat(c, u) * (1 + rough * 1.6 * cloudy(u, v, 1.6, 2) + rough * cloudy(u, v, 4.5, 3))[..., None], rough * cloudy(u, v, .8, 4), gloss, glow
    return m


def metal(c, gloss=.8):
    def m(u, v): return flat(c, u) * (1 + .12 * cloudy(u, v, 3, 2) + .06 * cloudy(u * 6, v, 1, 3))[..., None], .03 * cloudy(u, v, 1.5, 4), gloss, 0
    return m


def stripes(a, b, w, gloss=.05):
    def m(u, v): k = step(-.02, .02, np.sin(u / w * math.pi) * .3); return mix(flat(a, u), flat(b, u), k) * (1 + .06 * cloudy(u, v, 2, 1))[..., None], .12 * cloudy(u * 2, v, 1.6, 3), gloss, 0
    return m


def grass(c="#6FA04A"):
    def m(u, v): return flat(c, u) * (1 + .35 * cloudy(u, v, 1.2, 1) + .25 * cloudy(u, v, .5, 2) + .15 * cloudy(u, v, 5, 3))[..., None], .5 * cloudy(u, v, .7, 4), 0, 0
    return m


def pane(z0, z1, warm="#FFC55A", deep="#E07A2C", cold=0., bars=None, width=.7, frame="#F4EAD6"):
    """A window with a lamp behind it; bars: (w, h) of one pane, in a grid from (u0, v0)."""
    def m(u, v):
        y = np.clip((v - z0) / max(z1 - z0, 1e-3), 0, 1); t = mix(flat(warm, u), flat(deep, u), np.clip(np.abs(y - .42) * 1.5, 0, 1) ** 1.4 * .9); t = mix(t, flat("#9CD2EA", u), cold); s = step(.55, .75, np.sin((u + v * .8) * .33 + 1)) * .16; t = mix(t, np.ones_like(t), s); h = np.zeros(u.shape, F); gl = np.full(u.shape, .5, F); own = np.full(u.shape, .62 - .40 * cold, F)
        if bars:
            u0, v0, w, h_ = bars; d = np.minimum(np.abs((u - u0) / w - np.round((u - u0) / w)) * w, np.abs((v - v0) / h_ - np.round((v - v0) / h_)) * h_) - width / 2; k = step(.06, -.06, d); near = step(.55, 0, d) * (1 - k); t = mix(t * (1 - .35 * near)[..., None], flat(frame, u), k); h = .5 * step(.1, -.2, d); gl = gl * (1 - k); own = own * (1 - k)
        return t, h, gl, own
    return m


# ---- Pieces
class Piece:
    def __init__(s, cells, mat, edge=.0, under=(), inset=0., clear=1., shade=True, dim=1.): s.cells, s.mat, s.edge, s.under, s.inset, s.clear, s.shade, s.dim = cells, mat, edge, under, inset, clear, shade, dim


def turned(p): p = np.asarray(p, float); q = np.roll(p, -1, 0); return unit([((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])).sum(), ((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])).sum(), ((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])).sum()])


def ways(n):
    """The two directions in a plane: along the ground, and up the slope."""
    u = np.array([1., 0, 0]) if abs(n[2]) > .999 else unit(np.cross([0, 0, 1], n)); return u, np.cross(n, u)


class Building:
    def __init__(s): s.pieces, s.stops = [], []

    def face(s, pts, mat, n=None, casts=True, **k):
        p = np.asarray(pts, float); n = turned(p) if n is None else unit(n)
        if casts and n @ LAMP > .02: s.stops.append(p)
        if n @ EYE <= .012: return
        u, v = ways(n); s.pieces.append(Piece([(p, np.stack([p @ u, p @ v], 1), np.tile(n, (len(p), 1)))], mat, **{"edge": 1., **k}))

    def solid(s, pts, by, mat, side=None, end=None, **k):
        """A flat shape pushed along: mat on its front, side around, end behind."""
        p = np.asarray(pts, float); by = np.asarray(by, float); n = turned(p)
        if n @ by > 0: p = p[::-1]; n = -n
        q = p + by; side = side or mat
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]; f = [a, q[i], q[(i + 1) % len(p)], b]; s.face(f, side[i] if isinstance(side, (list, tuple)) else side, **k)
        s.face(q[::-1], end or mat, **k); s.face(p, mat, **k)

    def box(s, x0, x1, y0, y1, z0, z1, front, left=None, top=None, **k):
        P = lambda *v: v; left = left or front; top = top or front
        s.face([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], left, **k); s.face([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], front, **k); s.face([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], front, **k)
        s.face([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], front, **k); s.face([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], top, **k)

    def skin(s, pts, nor, uv, mat, casts=True, **k):
        """A bent surface: a net of points with their directions."""
        pts, nor, uv = (np.asarray(q, float) for q in (pts, nor, uv)); cells = []
        for i in range(pts.shape[0] - 1):
            for j in range(pts.shape[1] - 1):
                at = ([i, i + 1, i + 1, i], [j, j, j + 1, j + 1]); p, n = pts[at], nor[at]
                if n.mean(0) @ EYE > -.06: cells.append((p, uv[at], n))
        cells.sort(key=lambda c: c[0].mean(0) @ EYE)
        if cells: s.pieces.append(Piece(cells, mat, **k))
        if casts:
            a = max(1, (pts.shape[0] - 1) // 16); b = max(1, (pts.shape[1] - 1) // 6); I = list(range(0, pts.shape[0], a)); J = list(range(0, pts.shape[1], b)); I = I if I[-1] == pts.shape[0] - 1 else I + [pts.shape[0] - 1]; J = J if J[-1] == pts.shape[1] - 1 else J + [pts.shape[1] - 1]
            for i, i2 in zip(I, I[1:]):
                for j, j2 in zip(J, J[1:]):
                    if nor[i, j] @ LAMP > -.2: s.stops.append(pts[[i, i2, i2, i], [j, j, j2, j2]])

    def turn(s, x, y, line, mat, a0=0., a1=360., m=96, lid=None, wrap=None, **k):
        """Turned on the wheel: line is (radius, height), from below."""
        line = [np.array(q, float) for q in line]; th = np.radians(np.linspace(a0, a1, m + 1)); d = np.gradient(np.array(line), axis=0) if len(line) > 2 else np.tile(line[1] - line[0], (2, 1)); run = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(line, line[1:])])]); R = wrap or max(q[0] for q in line)
        pts = [[(x + r * math.cos(t), y + r * math.sin(t), z) for r, z in line] for t in th]; nor = [[unit((q[1] * math.cos(t), q[1] * math.sin(t), -q[0])) for q in d] for t in th]; uv = [[(t * R, line[0][1] + c) for c in run] for t in th]
        s.skin(pts, nor, uv, mat, **k)
        if lid: s.round(x, y, line[-1][1], line[-1][0], lid)

    def round(s, x, y, z, r, mat, **k): s.face([(x + r * math.cos(t), y + r * math.sin(t), z) for t in np.linspace(0, math.tau, 60, False)], mat, **k)

    def sides(s, x, y, m, low, high, z0, z1, mat, turn_=0., **k):
        """A straight-sided tower or roof with m sides; mat may be one for each side."""
        t = np.radians(turn_ + 360 / m * np.arange(m + 1)); faces = []
        for i in range(m):
            p = [(x + r * math.cos(t[q]), y + r * math.sin(t[q]), z) for r, q, z in ((low, i, z0), (low, i + 1, z0), (high, i + 1, z1), (high, i, z1))]; p = p if high > .01 else p[:3]; faces.append((np.mean(p, 0) @ EYE, p, mat[i % len(mat)] if isinstance(mat, (list, tuple)) else mat))
        for _, p, q in sorted(faces, key=lambda f: f[0]): s.face(p, q, **k)

    def bar(s, a, b, r, mat, r2=None, m=20, ends=True, **k):
        """A round bar from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float); w = unit(b - a); p = unit(np.cross(w, [0, 0, 1] if abs(w[2]) < .9 else [1, 0, 0])); q = np.cross(w, p); r2 = r if r2 is None else r2; L = np.linalg.norm(b - a); th = np.linspace(0, math.tau, m + 1); d = [math.cos(t) * p + math.sin(t) * q for t in th]
        s.skin([[a + r * e, b + r2 * e] for e in d], [[e, e] for e in d], [[(t * r, 0), (t * r, L)] for t in th], mat, **k)
        if ends:
            for c, e, z in ((a, -w, r), (b, w, r2)):
                if z > .05: s.face([c + z * f for f in (d[:-1] if e @ w > 0 else d[:-1][::-1])], mat, n=e, casts=False, edge=0)

    def path(s, pts, r, mat, **k):
        for a, b in zip(pts, pts[1:]): w = unit(np.subtract(b, a)) * r * .35; s.bar(np.subtract(a, w), np.add(b, w), r, mat, ends=False, **k)

    def ball(s, c, r, mat, squash=1., **k): s.turn(c[0], c[1], [(max(r * math.cos(t), .001), c[2] + r * squash * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 15)], mat, m=40, **k)

    def vault(s, x, y0, y1, z, r, mat, high=None, m=40, **k):
        """A round roof over a hall that runs back."""
        high = high or r; t = np.linspace(0, math.pi, m + 1); a = [(x + r * math.cos(q), z + high * math.sin(q)) for q in t]; n = [unit((math.cos(q) / r, 0, math.sin(q) / high)) for q in t]; s.skin([[(p[0], y0, p[1]), (p[0], y1, p[1])] for p in a], [[q, q] for q in n], [[(q * r, 0), (q * r, y1 - y0)] for q in t], mat, **k)

    def lean(s, i, j, k, z0=0.):
        """All pieces since i (and shadows since j) lean to the side by k for each step up."""
        def f(p): p = np.array(p, float); p[..., 0] += k * np.maximum(p[..., 2] - z0, 0); return p
        for q in s.pieces[i:]: q.cells = [(f(a), u, np.stack([unit((n[0], n[1], n[2] - k * n[0])) for n in m])) for a, u, m in q.cells]
        s.stops[j:] = [f(q) for q in s.stops[j:]]

    def slab(s, side, k, pts, out, mat, rim=None, **g):
        """A flat shape (along, up) that stands out from a wall."""
        s.solid([s.on(side, k, a, z) for a, z in pts], s.on(side, 0, 0, 0, out), mat, side=rim, end=mat, **g)

    def disc(s, side, k, c, z, r, out, mat, r2=None, m=48, **g): s.bar(s.on(side, k, c, z), s.on(side, k, c, z, out), r, mat, r2=r2, m=m, **g)

    # -- openings
    def on(s, side, k, a, z, out=0.): return (a, k - out, z) if side == "front" else (k - out, a, z)

    def hole(s, side, k, c, z0, w, h, arch=0., grow=0., m=18, round_=False):
        """The outline of an opening: straight, with a bow on top, or round."""
        w2 = w / 2 + grow; z0 -= grow; f = 1 if side == "front" else -1
        if round_: return [(c + f * w2 * math.cos(t), z0 + w2 + w2 * math.sin(t)) for t in np.linspace(0, math.tau, 48, False)]
        top = z0 + h + 2 * grow; b = arch * w2; q = [(c - f * w2, z0), (c + f * w2, z0)]
        return q + ([(c + f * w2 * math.cos(t), top - b + b * math.sin(t)) for t in np.linspace(0, math.pi, m)] if arch else [(c + f * w2, top), (c - f * w2, top)])

    def window(s, side, k, c, z0, w, h, arch=0., frame="#F4EAD6", rim=1.3, out=.9, bars=(2, 2), round_=False, sill=None, glass=None, inset=1.6, **g):
        f = plain(frame) if isinstance(frame, str) else frame; big = [s.on(side, k, a, z) for a, z in s.hole(side, k, c, z0, w, h, arch, rim, round_=round_)]; by = s.on(side, 0, 0, 0, out); s.solid(big, by, f, end=f)
        q = s.hole(side, k, c, z0, w, h, arch, 0, round_=round_); f_ = 1 if side == "front" else -1; h = w if round_ else h
        grid = (c * f_, z0 + h / 2 if round_ else z0, w / bars[0], h / bars[1]) if bars else None
        if bars and bars[0] % 2: grid = (c * f_ + w / bars[0] / 2,) + grid[1:]
        s.face([s.on(side, k, a, z, out + .02) for a, z in q], glass or pane(z0, z0 + h, bars=grid, frame=frame if isinstance(frame, str) else "#F4EAD6", **g), inset=inset, edge=0, casts=False)
        if sill: a, b = s.on(side, k, c - w / 2 - rim - .7, z0 - rim - 1.1, 0), s.on(side, k, c + w / 2 + rim + .7, z0 - rim, 2.); s.box(*(sorted((a[i], b[i]))[j] for i in range(3) for j in (0, 1)), plain(sill))

    def door(s, side, k, c, z0, w, h, arch=0., mat=None, frame="#F4EAD6", rim=1.3, out=.8, inset=1.4):
        f = plain(frame) if isinstance(frame, str) else frame; s.solid([s.on(side, k, a, z) for a, z in s.hole(side, k, c, z0, w + 2 * rim, h + rim, arch)], s.on(side, 0, 0, 0, out), f, end=f); s.face([s.on(side, k, a, z, out + .02) for a, z in s.hole(side, k, c, z0, w, h, arch)], mat, inset=inset, edge=0, casts=False)

    def gable(s, x0, x1, y0, y1, z, h, roof, wall, over=2., thick=1.4, along="x", trim=None):
        """A roof with two slopes; along: the way of its ridge."""
        trim = trim or plain("#EFE3CC"); wall_ = wall
        if along == "x":
            m = (y0 + y1) / 2; d = (y1 - y0) / 2; f = h / d; e = over
            s.face([(x0, y1, z), (x0, y0, z), (x0, m, z + h)], wall_); s.face([(x1, y0, z), (x1, y1, z), (x1, m, z + h)], wall_)
            for g in (1, -1): a, b = (m + g * (d + e), z - e * f), (m, z + h); s.solid([(x0 - e, *a), (x1 + e, *a), (x1 + e, *b), (x0 - e, *b)], (0, 0, thick), trim, end=roof)
        else:
            m = (x0 + x1) / 2; d = (x1 - x0) / 2; f = h / d; e = over
            s.face([(x0, y0, z), (x1, y0, z), (m, y0, z + h)], wall_); s.face([(x1, y1, z), (x0, y1, z), (m, y1, z + h)], wall_)
            for g in (1, -1): a, b = (m + g * (d + e), z - e * f), (m, z + h); s.solid([(a[0], y0 - e, a[1]), (a[0], y1 + e, a[1]), (b[0], y1 + e, b[1]), (b[0], y0 - e, b[1])], (0, 0, thick), trim, end=roof)

    def hip(s, x0, x1, y0, y1, z, h, roof, inx, iny, over=2., thick=1.3, trim=None, top=None):
        x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over; s.box(x0, x1, y0, y1, z, z + thick, trim or plain("#EFE3CC")); z += thick; a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; b = [(x0 + inx, y0 + iny), (x1 - inx, y0 + iny), (x1 - inx, y1 - iny), (x0 + inx, y1 - iny)]
        for i in (2, 1, 3, 0): j = (i + 1) % 4; s.face([(*a[i], z), (*a[j], z), (*b[j], z + h), (*b[i], z + h)], roof)
        s.face([(*q, z + h) for q in b], top or roof)

    # -- the picture
    def paint(s, px, room=101.):
        P = np.concatenate([c[0] for p in s.pieces for c in p.cells]); a = np.stack([P @ RIGHT, -(P @ UP)], 1); lo, hi = a.min(0), a.max(0); z = room / max(hi - lo); o = np.array([54, 54]) - (lo + hi) / 2 * z; at = lambda p: np.stack([np.asarray(p) @ RIGHT, -(np.asarray(p) @ UP)], -1) * z + o
        M = np.stack([RIGHT, -UP]) * z; C = np.zeros((N, N, 3), F); full = np.zeros((N, N), bool)
        for p in s.pieces:
            q = [at(c[0]) for c in p.cells]; al = np.concatenate(q); a0 = np.maximum(np.floor(al.min(0) * K) - 1, 0).astype(int); a1 = np.minimum(np.ceil(al.max(0) * K) + 2, N).astype(int); W, H = a1 - a0
            if min(W, H) < 1: continue
            im = Image.new("I", (int(W), int(H)), 0); d = ImageDraw.Draw(im)
            for i, c in enumerate(q): d.polygon([tuple(v) for v in c * K - a0], fill=i + 1)
            idx = np.asarray(im); on = idx > 0
            if not on.any(): continue
            yy, xx = np.nonzero(on); I = idx[on] - 1; X = np.stack([(xx + a0[0]) / K, (yy + a0[1]) / K, np.ones(len(xx))], 1)
            co = np.stack([np.linalg.lstsq(np.c_[c2, np.ones(len(c2))], np.c_[c[1], c[2]], rcond=1e-6)[0] for c, c2 in zip(p.cells, q)]); val = np.einsum("nk,nkm->nm", X, co[I]); u, v = val[:, 0].astype(F), val[:, 1].astype(F); n = val[:, 2:]; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
            t, h, gloss, own = p.mat(u, v); h = np.broadcast_to(h, u.shape); e = .07; hu = (np.broadcast_to(p.mat(u + e, v)[1], u.shape) - h) / e; hv = (np.broadcast_to(p.mat(u, v + e)[1], u.shape) - h) / e
            flatn = len(p.cells) == 1
            if flatn: U, V = ways(p.cells[0][2][0])
            else: U = np.cross([0, 0, 1], n); U = U / np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-3); V = np.cross(n, U)
            b = n - np.clip(hu, -1.6, 1.6)[:, None] * U * .55 - np.clip(hv, -1.6, 1.6)[:, None] * V * .55; b = b / np.linalg.norm(b, axis=1, keepdims=True)
            sun = np.ones(len(u), F); near = np.ones(len(u), F)
            if flatn and p.shade: S, G = s.shades(p.cells[0][0], p.cells[0][2][0], at, a0, (W, H), z); sun = 1 - S[on]; near = 1 - G[on]
            for v0, v1, k in p.under: near = near * (1 - k * step(v0, v1, v))                      # the dark below a roof that hangs over a round wall
            if p.inset or p.edge:
                g = np.pad(on, 1); r = p.inset * z * K if p.inset else 1
                soft = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(r * .55, .9 * K * .25))), F)[1:-1, 1:-1] / 255
            if p.inset: i1 = np.roll(soft, (round(r * .7), -round(r * .5)), (0, 1)); sun = sun * (1 - .0); t = t * (1 - .75 * np.clip(1 - i1[on], 0, 1) ** 1.2)[:, None]; own = own * (1 - .8 * np.clip(1 - i1[on], 0, 1))
            lit = np.clip(b @ LAMP, 0, 1).astype(F) * sun; sky = (.5 + .5 * b[:, 2]).astype(F); back = np.clip(b @ unit([-.8, -.45, .1]), 0, 1).astype(F)
            L = lit[:, None] * np.array([1.04, .97, .85], F) * 1.0 + (sky[:, None] * np.array([.42, .45, .52], F) + back[:, None] * np.array([.62, .42, .20], F) + np.array([.10, .085, .09], F)) * near[:, None]
            c = t * L * p.dim; c = c + t * np.asarray(own * np.ones(len(u), F))[:, None] * .85
            sp = np.clip(b @ HALF, 0, 1) ** 38 * sun * .9 + step(.55, .95, b @ unit([-.35, -.25, .9])) * .16; c = c + (sp * gloss)[:, None] * np.array([1, .96, .88], F)
            if p.edge: k = np.clip((.93 - soft[on]) * 2.0, 0, 1) * .17 * p.edge; c = c * (1 + k * (sun * .8 + .2))[:, None] + k[:, None] * .05 * sun[:, None]
            sl = (slice(a0[1], a1[1]), slice(a0[0], a1[0]))
            if p.clear < 1: k = np.where(full[sl][on], p.clear, 1.)[:, None]; c = C[sl][on] * (1 - k) + c * k
            C[sl][on] = c; full[sl] |= on
        C = np.clip(C, 0, None); C = np.where(C > .8, .8 + .2 * np.tanh((C - .8) / .2), C); g = C.mean(-1, keepdims=True); C = np.clip(g + (C - g) * 1.10, 0, 1)
        a = full.astype(F)[..., None]; r = N // 432; C, a = ((C * a).reshape(432, r, 432, r, 3).mean((1, 3)), a.reshape(432, r, 432, r, 1).mean((1, 3))); out = np.dstack([C / np.maximum(a, 1e-4), a]); im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), "RGBA"); return im if px == 432 else im.resize((px, px), Image.LANCZOS)

    def shades(s, own, n, at, a0, size, z):
        """What the other pieces throw onto this one: hard near, soft far, and the dark of corners."""
        W, H = map(int, size); p0 = own[0]; nl = n @ LAMP; far = [Image.new("L", (W, H), 0) for _ in range(3)]; pens = [ImageDraw.Draw(i) for i in far]; used = [0, 0, 0]; R = 6.; corner = Image.new("L", (W, H), 0); cp = ImageDraw.Draw(corner); cu = 0

        def cut(p, d, lo):
            out = []
            for i in range(len(p)):
                a, b, x, y = p[i], p[i - 1], d[i] - lo, d[i - 1] - lo
                if (x > 0) != (y > 0): out.append(a + (b - a) * (x / (x - y)))
                if x > 0: out.append(a)
            return np.array(out)
        for q in s.stops:
            d = (q - p0) @ n
            if d.max() < .06: continue
            if nl > .02:
                w = cut(q, d, .05)
                if len(w) > 2:
                    t = ((w - p0) @ n) / nl; f = (at(w - t[:, None] * LAMP) * K - a0)
                    if f[:, 0].max() > 0 and f[:, 1].max() > 0 and f[:, 0].min() < W and f[:, 1].min() < H: i = 0 if t.mean() < 6 else 1 if t.mean() < 22 else 2; pens[i].polygon([tuple(v) for v in f], fill=255); used[i] = 1
            if d.min() < R:
                w = cut(q, d, .05)
                if len(w) > 2:
                    w = cut(w, R - (w - p0) @ n, 0)
                    if len(w) > 2: h = (w - p0) @ n; f = at(w - h[:, None] * n) * K - a0; cp.line([tuple(v) for v in f] + [tuple(f[0])], fill=int(255 * (1 - h.min() / R)), width=int(R * .35 * z * K)); cu = 1
        S = np.zeros((H, W), F)
        for i, b in enumerate((.22, .7, 1.5)):
            if used[i]: S = 1 - (1 - S) * (1 - np.asarray(far[i].filter(ImageFilter.GaussianBlur(b * K)), F) / 255)
        if nl <= .02: S[:] = 1
        G = np.asarray(corner.filter(ImageFilter.GaussianBlur(R * .30 * z * K)), F) / 255 * .75 if cu else np.zeros((H, W), F)
        return S, G

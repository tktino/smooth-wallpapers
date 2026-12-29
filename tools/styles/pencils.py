"""Colored Pencil: things drawn with colored pencils in many layers on white paper with a tooth.
Every stroke is laid down one by one and follows the form. A light hand only reaches the high places of the paper, so white grains stay; a heavy hand fills it.
Colors lie over each other and darken as real ones do. Shadows are blue and violet, never black. The light is the paper itself."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw

F4 = np.float32
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], F4) / 255
PAPER = hx("#FFFDF7")


# ---------------------------------------------------------------- outlines, in 432 units
def sp(P, n=14, closed=True):
    """A smooth line through the places given."""
    P = np.asarray(P, float); m = len(P); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i + j) % m] if closed else P[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if closed else [P[-1:]]))
def ell(x, y, a, b=None, turn=0, n=90, t0=0, t1=360):
    t = np.radians(np.linspace(t0, t1, n, endpoint=t1 - t0 < 360)); r = math.radians(turn); u, v = a * np.cos(t), (b or a) * np.sin(t)
    return np.c_[x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r)]
def box(x0, y0, x1, y1, r=10): return np.vstack([ell(x, y, r, n=9, t0=a, t1=a + 90) for x, y, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270))])
def band(P, w):
    P = np.asarray(P, float); w = np.broadcast_to(w, (len(P),))[:, None]; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.c_[-d[:, 1], d[:, 0]]; return np.vstack([P + n * w, (P - n * w)[::-1]])


# ---------------------------------------------------------------- the sheet of paper
def blur(a, s):
    """Softly smeared, s in dots."""
    if s < .3: return a
    p = int(3 * s) + 1; q = np.pad(a, p, mode="edge"); H, W = q.shape; f = np.exp(-2 * (math.pi * s) ** 2 * (np.fft.fftfreq(H)[:, None] ** 2 + np.fft.rfftfreq(W)[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(q) * f, s=(H, W))[p:-p, p:-p].astype(F4)
def even(a): r = np.argsort(np.argsort(a.ravel()[::7])); v = np.sort(a.ravel()[::7]); return np.interp(a, v, np.linspace(0, 1, len(v))).astype(F4)
@lru_cache(4)
def tooth(w, h, k):
    """How high the paper is at each dot, 0 to 1: fine felted grain."""
    g = np.random.default_rng(5); a = g.normal(0, 1, (h, w)).astype(F4); n = lambda b: b / b.std(); return 1 - even(n(blur(a, .38 * k)) + .6 * n(blur(a[::-1], .75 * k)) + .25 * n(blur(a[:, ::-1], 2.2 * k)))


class Sheet:
    def __init__(s, w=432, h=432, k=3, paper=PAPER):
        s.w, s.h, s.k = w, h, k; s.W, s.H = round(w * k), round(h * k); s.C = np.empty((s.H, s.W, 3), F4); s.C[:] = paper; s.g = tooth(s.W, s.H, k); s.rng = np.random.default_rng(11); s.A = np.zeros((s.H, s.W), F4); s.Y, s.X = (np.mgrid[0:s.H, 0:s.W] / k).astype(F4)
    def mask(s, *Ps, soft=.45, cut=()):
        im = Image.new("L", (s.W, s.H)); d = ImageDraw.Draw(im); [d.polygon([tuple(p) for p in np.asarray(P) * s.k], fill=255) for P in Ps]; [d.polygon([tuple(p) for p in np.asarray(P) * s.k], fill=0) for P in cut]; return blur(np.asarray(im, F4) / 255, soft * s.k)
    def clear(s, m):
        """What stands in front hides what is behind: new paper."""
        s.C += (PAPER - s.C) * m[..., None]; s.A = np.maximum(s.A, m)
    def press(s, p, color, full=1.):
        """Color goes where the hand presses harder than the paper is deep."""
        a = np.clip(p * 1.30 - (1 - s.g) * .50, 0, 1) * full; s.C *= 1 - a[..., None] * (1 - hx(color) if isinstance(color, str) else 1 - color)
    def hatch(s, m, d, color, a, width=3.1, length=46, cover=2.6, wander=.10, full=1., lay=5):
        """Many single strokes: m where, d how hard (0 to 1), a their direction (one angle, or one for each dot)."""
        k = s.k; ys, xs = np.nonzero(m[::4, ::4] > .3)
        if not len(ys): return s
        area = len(ys) * 16 / k ** 2; n = int(area / (width * length) * cover) + 4; g = s.rng; i = g.integers(0, len(ys), n); x, y = xs[i] * 4. + g.uniform(0, 4, n), ys[i] * 4. + g.uniform(0, 4, n); M = 9; step = length * k * g.uniform(.6, 1.35, n) / (2 * M)
        off = g.normal(0, wander, n); at = (lambda x, y: np.broadcast_to(a, (s.H, s.W))[np.clip(y, 0, s.H - 1).astype(int), np.clip(x, 0, s.W - 1).astype(int)] + off); way = [(x, y)]
        for sign in (1, -1):
            px, py = x.copy(), y.copy(); t0 = at(px, py); q = []; vx, vy = np.cos(t0) * sign, np.sin(t0) * sign
            for _ in range(M):
                t = at(px, py); cx, cy = np.cos(t), np.sin(t); f = np.where(cx * vx + cy * vy < 0, -1, 1); vx, vy = cx * f, cy * f; px = px + vx * step; py = py + vy * step; q.append((px, py))
            way = way + q if sign > 0 else q[::-1] + way
        X = np.array([p[0] for p in way]); Y = np.array([p[1] for p in way]); yi, xi = np.clip(Y, 0, s.H - 1).astype(int), np.clip(X, 0, s.W - 1).astype(int); D = (d * m if np.ndim(d) else d * m)[yi, xi]
        T = np.sin(np.linspace(.12, .88, len(way)) * math.pi)[:, None] ** .45; V = np.clip(D * T * g.uniform(.72, 1.28, n), 0, 1); w = width * k * g.uniform(.7, 1.2, n); p = np.zeros((s.H, s.W), F4)
        for b in range(lay):
            im = Image.new("L", (s.W, s.H)); dr = ImageDraw.Draw(im)
            for j in range(b, n, lay):
                if V[:, j].max() < .05: continue
                for r in range(len(way) - 1): dr.line((X[r, j], Y[r, j], X[r + 1, j], Y[r + 1, j]), fill=int(255 * (V[r, j] + V[r + 1, j]) / 2), width=max(1, round(w[j])))
            p = 1 - (1 - p) * (1 - np.asarray(im, F4) / 255 * .80)
        s.press(blur(p, .28 * k) * m, color, full); return s
    def line(s, P, color, w=2.2, hard=.95, closed=True, passes=2, m=None, vary=.35):
        """A sharper line with a pointed pencil, never of one weight. Round an outline it is pressed on the shaded side and almost gone toward the light."""
        k = s.k; P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if closed else P; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(8, int(q[-1] / 2.2)); t = np.linspace(0, q[-1], n); P = np.c_[np.interp(t, q, P[:, 0]), np.interp(t, q, P[:, 1])]; f = np.full(n, .62)
        if closed:
            T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; turn = np.sign((P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum()) or 1; f = ease(.5 + .62 * turn * (T[:, 1] * .62 - T[:, 0] * .78)); c_ = np.hanning(9); f = np.convolve(np.r_[f[-5:-1], f, f[1:5]], c_ / c_.sum(), "valid")[:n]
        for z in range(passes):
            g = s.rng; ph = g.uniform(0, 6.28, 4); wob = lambda i: .42 * (np.sin(t / 17 + ph[i]) + .6 * np.sin(t / 7.3 + ph[i + 1])); N = P + np.c_[wob(0), wob(2)] * (.5 + .5 * z); im = Image.new("L", (s.W, s.H)); d = ImageDraw.Draw(im); v = (1 - vary * (.5 + .5 * np.sin(t / 23 + ph[1]))) * (.30 + 1.12 * f); hd = np.clip(.20 + 1.05 * f, 0, 1); e = np.ones(n) if closed else np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 5, .25, 1)
            for i in range(n - 1): r = max(.5, w * k * v[i] * e[i] / 2); x, y = N[i] * k; d.line((x, y, *(N[i + 1] * k)), fill=int(255 * hard * hd[i]), width=max(1, round(2 * r)))
            p = blur(np.asarray(im, F4) / 255, .22 * k); s.press(p * (m if m is not None else 1), color)
        return s
    def out(s, size, edge=1.):
        a = np.clip(s.A, 0, 1); im = np.dstack([np.clip(s.C, 0, 1), a]); im = Image.fromarray(np.uint8(im * 255 + .5), "RGBA"); p = np.asarray(im, F4) / 255; p[..., :3] *= p[..., 3:]; f = s.k * 432 // size if s.W % size == 0 else 0
        chan = [Image.fromarray(p[..., i]).resize((size, size), Image.BOX if f else Image.LANCZOS) for i in range(4)]; q = np.dstack([np.asarray(c) for c in chan]); q[..., :3] /= np.maximum(q[..., 3:], 1e-4); return Image.fromarray(np.uint8(np.clip(q, 0, 1) * 255 + .5), "RGBA")


# ---------------------------------------------------------------- form: how round things take the light
SUN = np.array([-.52, -.60, .61], F4)
def swell(m, flat=0.):
    """A shape puffed up like a cushion: its slope in x and y. The bigger flat, the wider its level middle."""
    f = max(1, m.shape[0] // 216); q = m[:m.shape[0] // f * f, :m.shape[1] // f * f].reshape(m.shape[0] // f, f, m.shape[1] // f, f).mean((1, 3)); u = None
    for z in (8, 4, 2, 1):
        h, w = q.shape[0] // z, q.shape[1] // z; i = np.asarray(Image.fromarray(q).resize((w, h), Image.BOX)) > .5; u = np.zeros((h, w), F4) if u is None else np.asarray(Image.fromarray(u).resize((w, h), Image.BILINEAR)); c = z * z * .25
        for _ in range(260):
            v = np.pad(u, 1); u = (.25 * (v[2:, 1:-1] + v[:-2, 1:-1] + v[1:-1, 2:] + v[1:-1, :-2]) + c) * i
    t = u.max(); u = t * (1 - np.exp(-u / t * flat)) / max(1e-6, 1 - math.exp(-flat)) if flat else u; h = blur(np.sqrt(np.maximum(u, 0) * 2), 1.4); gy, gx = np.gradient(h); up = lambda a: np.asarray(Image.fromarray(a.astype(F4)).resize((m.shape[1], m.shape[0]), Image.BICUBIC)); return up(gx), up(gy)
def dark(gx, gy, bend=1., back=.30):
    """0 where the light falls straight on, 1 where it is turned away; a little light comes back at the far rim."""
    gx, gy = gx * bend, gy * bend; n = np.sqrt(gx ** 2 + gy ** 2 + 1); l = (-gx * SUN[0] - gy * SUN[1] + SUN[2]) / n; away = np.clip((gx * SUN[0] + gy * SUN[1]) / n, 0, 1); return np.clip(1 - (l + .12) / 1.10 - back * ease((away - .72) / .28), 0, 1)
def round_(gx, gy, s=9):
    """Strokes that run around the form."""
    c, n = gx ** 2 - gy ** 2, 2 * gx * gy; return .5 * np.arctan2(blur(n, s), blur(c, s)) + math.pi / 2


def poles(s, x, y, rx, ry, up=1.5):
    """Strokes that run like the lines from pole to pole on a globe: down over a round fruit."""
    u = (s.X - x) / rx; v = (s.Y - y) / ry; e = u / np.sqrt(np.maximum(1 - np.clip(v / up, -.97, .97) ** 2, .06)); return math.pi / 2 + np.arctan(e * v / up / up * ry / rx * 1.6 * -1 * -1)
def bow(s, x, y, a, r):
    """Strokes with a slight common curve, as a wrist makes them: a is their direction at (x, y), r how wide the curve."""
    cx, cy = x - r * math.sin(a), y + r * math.cos(a); return np.arctan2(s.Y - cy, s.X - cx) + math.pi / 2
# each pencil box: light, middle, deep, shadow, sharp line
BOX = dict(red=("#FF8F55", "#E8322B", "#A8102F", "#4B2A86", "#5A0E33"), coral=("#FFAE76", "#F2543F", "#BE2446", "#5B3494", "#6A1638"), orange=("#FFC04D", "#F58A1F", "#CF4A1B", "#6B3A8C", "#7A2A1E"), yellow=("#FFE45C", "#FBB81C", "#DB7A17", "#7A4C9A", "#7A3E16"), leaf=("#C3DE4F", "#5DA83A", "#1E6E48", "#2D3F92", "#123F3C"),
           teal=("#97DDC4", "#1FA398", "#0B6677", "#33358F", "#0A3350"), sky=("#93D8F5", "#2F9BDD", "#1A56B0", "#46309A", "#142C6B"), blue=("#86B4F7", "#2F62D6", "#1D3398", "#4A2590", "#171F5E"), violet=("#C9A5F0", "#8450C8", "#4F2B96", "#27328C", "#2C1757"), brown=("#E0A870", "#A9643A", "#6B3830", "#3A3384", "#3A1C2E"),
           gold=("#FFE08A", "#E3A62F", "#A86A22", "#5D3F8E", "#5B3416"), gray=("#C3CDE0", "#8C9ABD", "#56628F", "#4A3B8A", "#2B2D5C"), white=("#E6EAF8", "#BFC9EA", "#93A0D2", "#8B7CC6", "#3B4683"), wine=("#F0808A", "#BE2B4F", "#7C1540", "#3C2A80", "#450E30"))
def shade(s, m, d, a, box, light=.06, width=2.5, length=62, base=.30, rich=1., cross=.42):
    """The layers of one form. d: how dark (0 to 1); a: which way the strokes run. The lightest place stays paper; all others get at least the light color."""
    L, M, D, V, _ = BOX[box] if isinstance(box, str) else box; on = .14 + .86 * ease((d - light + .04) / .22)
    s.hatch(m, on * (base + .42 * ease(d / .42)), L, a, width * 1.3, length, 2.8, .07)
    s.hatch(m, on * (.10 + .34 * ease(d / .5)), L, a - cross, width * 1.2, length * .8, 2.2, .07)
    s.hatch(m, ease((d - light - .05) / .34) * (.34 + .52 * ease((d - .22) / .4)) * rich, M, a + .10, width, length, 2.5, .07)
    s.hatch(m, ease((d - .22) / .36) * .55 * rich, M, a - cross * .6, width, length * .8, 1.9, .08)
    s.hatch(m, ease((d - .40) / .38) * .74 * rich, D, a - .06, width * .9, length * .9, 2.5, .08)
    s.hatch(m, ease((d - .58) / .36) * .58, V, a + cross * .8, width * .85, length * .7, 2.1, .08)
    s.hatch(m, (.14 + .5 * ease((d - .25) / .5)) * on * rich, M, a, width * .55, length * 1.1, 1.0, .05); return s
def rim(s, m, w=16, hard=.68):
    """Color along the edge, also on the lit side, so that a thing keeps its shape on white."""
    return hard * (1 - ease((blur(m, w * s.k) - .5) / .40)) * m
def tufts(s, P, a, tone, n=520, long=15, w=1.9, hard=.85, m=None):
    """The edge of a fur: short strokes across the outline P, a: which way the hair lies."""
    k = s.k; P = np.asarray(P, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]; t = s.rng.uniform(0, q[-1], n); C = np.vstack([P, P[:1]]); x, y = np.interp(t, q, C[:, 0]), np.interp(t, q, C[:, 1]); b = np.broadcast_to(a, (s.H, s.W))[np.clip(y * k, 0, s.H - 1).astype(int), np.clip(x * k, 0, s.W - 1).astype(int)] + s.rng.normal(0, .20, n); L = long * s.rng.uniform(.5, 1.2, n); p = np.zeros((s.H, s.W), F4)
    for z in range(3):
        im = Image.new("L", (s.W, s.H)); d = ImageDraw.Draw(im)
        for i in range(z, n, 3):
            u, v = math.cos(b[i]), math.sin(b[i]); A_, B_ = -.62 * L[i], .38 * L[i]; e = np.linspace(A_, B_, 6); c_ = 1.6 * np.sin(np.linspace(0, 3.1, 6)) * (1 if i % 2 else -1)
            for j in range(5): d.line((k * (x[i] + u * e[j] - v * c_[j]), k * (y[i] + v * e[j] + u * c_[j]), k * (x[i] + u * e[j + 1] - v * c_[j + 1]), k * (y[i] + v * e[j + 1] + u * c_[j + 1])), fill=int(255 * hard), width=max(1, round(w * k * (1 - .75 * j / 4))))
        p = np.maximum(p, np.asarray(im, F4) / 255)
    p = blur(p, .22 * k) * (1 if m is None else m); s.A = np.maximum(s.A, p); s.press(p, tone)
def body(s, P, box, flat=0., bend=1., turn=None, edge=2.6, light=.06, cut=(), add=0., **k):
    """One round thing from its outline."""
    m = s.mask(P, cut=cut); s.clear(m); gx, gy = swell(m, flat); d = np.maximum(np.clip(dark(gx, gy, bend) + add, 0, 1), rim(s, m)); shade(s, m, d, round_(gx, gy) if turn is None else turn, box, light, **k)
    if edge: [s.line(q, (BOX[box] if isinstance(box, str) else box)[4], edge, m=s.mask(P, soft=.6)) for q in (P, *cut)]
    return m, d
def fall(s, m, on, dx=7, dy=9, soft=7, hard=.62, color="#5A4AA8", a=.9):
    """The shadow that one part (m) throws on what lies behind it (on)."""
    k = s.k; q = blur(np.roll(m, (round(dy * k), round(dx * k)), (0, 1)), soft * k / 2) * (1 - m) * on; s.hatch(on * (1 - m), q * hard, color, a, 2.8, 26, 3.2)


# ---------------------------------------------------------------- the things
def cord(s, P, w, box="coral", d0=.0):
    m = s.mask(band(P, w)); s.clear(m); yy = np.interp(np.arange(s.W) / s.k, np.sort(P[:, 0]), P[np.argsort(P[:, 0]), 1]); shade(s, m, np.clip(.30 + d0 + .4 * (s.Y - yy[None]) / 9, .1, 1), .5, box, .05, width=2., length=14, base=.5); s.line(band(P, w), BOX[box][4], 2.2)
def phone(s):
    n = 7; t = np.linspace(0, 1, 60 * n); w = 2 * math.pi * n * t; cx, cy = 146 + 206 * t, 381 - 14 * np.sin(t * 2.6) - 26 * t ** 2; r = 19; coil = np.c_[cx + r * .72 * np.sin(w), cy - r * np.cos(w)]; T_ = np.gradient(coil, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]
    end = coil[-1]; cord(s, sp([end - [6, 0], end + [6, 0], end + [20, 4], end + [32, 16], end + [36, 32]], closed=False), 6.2, d0=.05); body(s, box(end[0] + 26, end[1] + 28, end[0] + 46, end[1] + 58, 5), "gold", edge=2.4, length=14, width=2.2)
    for near in (0, 1):                                              # the far half of every turn, then the near half
        for i in range(n + 1):
            q = np.nonzero((w >= math.pi * (2 * i - near) - .30) & (w <= math.pi * (2 * i + 1 - near) + .30))[0]
            if len(q) > 6: P = band(coil[q], 6.4); m = s.mask(P); s.clear(m); shade(s, m, np.clip((.20 if near else .62) + .45 * np.abs((s.Y - (cy[q].mean() - 2)) / 24) ** 1.5, 0, 1), .5 if near else 1.0, "coral", .05, width=2., length=14, base=.5); [s.line(coil[q] + z * 6.2 * N_[q], BOX["coral"][4], 1.7 + .5 * z, closed=False) for z in (-1, 1)]
    cord(s, sp([(96, 318), (98, 344), (108, 362), (124, 365), (140, coil[0][1] + 1), (152, coil[0][1])], closed=False), 6.4); body(s, sp([(84, 322), (106, 318), (114, 344), (108, 354), (96, 356), (88, 350)]), "coral", edge=2.4, length=16, width=2.2)
    grip = sp([(98, 250), (112, 206), (150, 154), (204, 108), (256, 82), (298, 78), (330, 112), (316, 142), (276, 150), (232, 176), (190, 216), (166, 258), (160, 298), (128, 312), (100, 290)])
    m, d = body(s, grip, "teal", bend=.95, edge=2.8, turn=bow(s, 170, 170, -.80, 420), length=80)
    for x, y, a in ((112, 300, math.radians(28)), (320, 112, math.radians(28))):
        U = np.array([math.cos(a), math.sin(a)]); V_ = np.array([-U[1], U[0]]); T = lambda P: np.array([x, y]) + np.asarray(P, float)[:, :1] * U + np.asarray(P, float)[:, 1:] * V_
        cup = T(sp([(-56, -6), (-46, -34), (0, -46), (46, -34), (56, -6), (57, 16), (40, 34), (0, 41), (-40, 34), (-57, 16)])); mc = s.mask(cup); fall(s, mc, m, 3, 4, 8, .7, BOX["teal"][3]); body(s, cup, "teal", bend=1.0, edge=3.0, turn=a + .1 * (s.X - x) / 30, length=50)
        rim = T(sp([(-57, 10), (-30, 21), (0, 24), (30, 21), (57, 10), (54, 24), (30, 37), (0, 41), (-30, 37), (-54, 24)])); body(s, rim, "teal", edge=2.2, turn=a, length=40, add=.30)
def messages(s):
    back = np.vstack([sp([(186, 66), (262, 48), (346, 60), (396, 104), (402, 168), (384, 214), (392, 268), (344, 240), (280, 250), (196, 236), (150, 190), (146, 114)])]); mb, _ = body(s, back, "teal", flat=1.6, bend=1.1, edge=3.0, turn=bow(s, 290, 150, -.75, 520), add=.07, length=80)
    f = sp([(40, 214), (56, 164), (112, 138), (196, 134), (272, 148), (314, 190), (316, 254), (282, 304), (208, 324), (140, 324), (104, 344), (62, 382), (72, 318), (42, 278)]); mf = s.mask(f); fall(s, mf, mb, 9, 11, 9, .75); m, _ = body(s, f, "coral", flat=1.6, bend=1.1, edge=3.0, turn=bow(s, 180, 230, -.75, 520), add=.07, length=80)
    for x in (112, 178, 244):
        q = s.mask(ell(x, 232, 20)); s.clear(q * 1.); s.hatch(q, .5 * ease((s.X - x + s.Y - 232) / 26), BOX["white"][2], .8, 2.2, 14); s.line(ell(x, 232, 20), BOX["coral"][4], 2.0, m=m)
def camera(s):
    b = box(48, 118, 384, 372, 26); top = sp([(150, 122), (158, 78), (178, 62), (254, 62), (274, 78), (282, 122)]); m0, _ = body(s, top, "gold", flat=1.2, edge=2.8); body(s, box(320, 88, 362, 124, 8), "red", edge=2.6, length=20); body(s, box(66, 98, 118, 124, 8), "gold", edge=2.4, length=20)
    q = s.mask(box(188, 78, 244, 106, 7)); s.clear(q); shade(s, q, np.clip(.25 + (s.X - 188) / 90 + (s.Y - 78) / 80, 0, 1), .8, "blue", .3, length=20, width=2.4); s.line(box(188, 78, 244, 106, 7), BOX["gold"][4], 2.2)
    m, d = body(s, b, "brown", flat=3.2, bend=1.2, edge=3.2, turn=.35, add=.06); edge = s.mask(box(48, 118, 384, 148, 10)) * m; s.clear(edge); shade(s, edge, np.clip(.12 + (s.Y - 118) / 44 + (s.X - 48) / 900, 0, 1), 0., "gold", length=40); s.line([(50, 148), (382, 148)], BOX["brown"][4], 2.4, closed=False)
    x, y = 216, 256
    for i, (r, c) in enumerate(((102, "wine"), (86, "wine"), (70, "wine"))):
        P = box(x - r, y - r * .93, x + r, y + r * .93, 15); q = s.mask(P)
        if not i: fall(s, q, m, 9, 11, 10, .85, BOX["brown"][3])
        s.clear(q); u, v = (s.X - x) / r, (s.Y - y) / r / .93; side = np.abs(u) > np.abs(v); e = np.where(side, np.where(u < 0, .22, .74), np.where(v < 0, .14, .92)); f = (1 - np.maximum(np.abs(u), np.abs(v))) * r / 16; shade(s, q, np.clip(e + .22 * ease(f), 0, 1), np.where(side, math.pi / 2, 0.), c, .16, length=34, width=2.7); s.line(P, BOX[c][4], 2.4)
    P = ell(x, y, 60); q = s.mask(P); s.clear(q); a = np.arctan2(s.Y - y, s.X - x); shade(s, q, np.clip(.46 - .44 * np.cos(a + 2.28), 0, 1), a + math.pi / 2, "gold", .12, length=30, width=2.6); s.line(P, BOX["gold"][4], 2.8)
    P = ell(x, y, 42); q = s.mask(P); s.clear(q); r = np.hypot(s.X - x, s.Y - y) / 42; d = np.clip(1.0 - .62 * np.clip(((s.X - x) + (s.Y - y)) / 60 + .35, 0, 1) * (1 - r ** 4), 0, 1); hi = s.mask(ell(x - 15, y - 16, 12, 8, -42)); d2 = d * (1 - hi) ; shade(s, q, d2, a + math.pi / 2, ("#7CC4F2", "#2A62CE", "#1B2F92", "#3A1F78", "#15174A"), .10, length=26, width=2.6); s.line(P, "#15174A", 3.2)
def calendar(s):
    back = sp([(60, 96), (372, 96), (380, 240), (376, 392), (216, 396), (56, 392), (52, 240)], 14); back = box(56, 88, 382, 396, 12); m, _ = body(s, back, "white", flat=5, edge=2.6, add=.24)
    P = np.vstack([box(44, 74, 370, 382, 12)[9:27], [(44, 382)]]); pg = np.vstack([[(44, 86)], sp([(44, 86), (44, 230), (46, 380)], closed=False), sp([(46, 380), (150, 384), (262, 378)], closed=False), sp([(262, 378), (322, 352), (358, 300)], closed=False), sp([(358, 300), (370, 200), (370, 86)], closed=False)]); q = s.mask(pg); fall(s, q, m, 6, 8, 8, .8, "#6E62B8"); s.clear(q)
    d = np.maximum(np.clip(.10 + .55 * ease((s.X + s.Y - 470) / 260), 0, 1), rim(s, q, 13, .62)); s.hatch(q, .36 + .10 * d, "#F0CF8C", .75, 3.4, 60, 3.0, .06); s.hatch(q, rim(s, q, 9, .62), "#D9A25A", .75, 2.6, 30, 3.0, .08); shade(s, q, d, .75, "white", .16, base=.26, length=60); s.line(pg, BOX["white"][4], 2.8)
    c = sp([(262, 378), (270, 350), (268, 318), (300, 318), (334, 312), (358, 300), (330, 346)]); qc = s.mask(c); fall(s, qc, q, -7, -7, 8, .7, "#6E62B8"); s.clear(qc); shade(s, qc, np.clip(.12 + (s.X + s.Y - 586) / 120, 0, 1), -.75, "yellow", .12, length=26, width=2.6); s.line(c, BOX["white"][4], 2.6)
    h = box(38, 66, 376, 158, 14); mh = s.mask(h); fall(s, mh, q, 2, 10, 9, .75, "#6E62B8"); body(s, h, "leaf", flat=2.4, bend=1.2, turn=.12, edge=3.0, length=64)
    for x in (120, 294): qh = s.mask(ell(x, 106, 15, 12)); s.press(blur(qh, 2) * .9, "#123F3C"); body(s, sp([(x - 11, 104), (x - 12, 50), (x, 36), (x + 12, 50), (x + 11, 104), (x, 110)]), "gold", edge=2.4, length=22, width=2.6)
    one = np.array([(108, 214), (146, 184), (172, 184), (172, 344), (136, 344), (136, 232), (112, 246)], float); seven = np.array([(196, 184), (318, 184), (318, 214), (268, 344), (228, 344), (278, 220), (196, 220)], float); mm = s.mask(one, seven)
    s.hatch(mm, .72, BOX["blue"][1], 1.05, 3.2, 40, 3.4); s.hatch(mm, .58, BOX["blue"][2], .75, 3.0, 40, 2.6); s.hatch(mm, .75 * ease((s.Y - 230) / 130), BOX["violet"][2], 1.2, 3.0, 34, 2.4); [s.line(t, BOX["blue"][4], 2.6) for t in (one, seven)]
def cherries(s):
    A, B_ = (118, 312), (312, 278); la = sp([(126, 262), (130, 190), (150, 96)], closed=False); lb = sp([(320, 226), (326, 150), (334, 62)], closed=False)
    for l in (la, lb): body(s, band(l, np.linspace(4.6, 6.4, len(l))), "leaf", edge=2.2, length=26, width=2.4)
    beam = sp([(136, 82), (200, 62), (270, 46), (344, 24), (356, 42), (350, 64), (280, 84), (206, 102), (142, 120), (128, 102)]); body(s, beam, "brown", bend=1.1, turn=-.27, edge=2.8, length=40)
    lf = sp([(212, 98), (218, 134), (244, 172), (282, 196), (296, 208), (296, 176), (288, 138), (262, 106), (232, 92)]); mid = sp([(214, 96), (246, 136), (294, 204)], closed=False); m = s.mask(lf); s.clear(m); side = (s.X - 214) * (204 - 96) - (s.Y - 96) * (294 - 214) > 0; shade(s, m, np.where(side, .30, .68) + .1 * np.sin((s.X * .4 + s.Y) / 7), np.where(side, .35, 1.6), "leaf", .14, length=30, width=2.6); s.line(lf, BOX["leaf"][4], 2.6); s.line(mid, BOX["leaf"][4], 2.0, closed=False)
    for (x, y), r in ((A, 82), (B_, 78)):
        P = sp([(x + r * math.cos(t) * (1.04 if math.sin(t) > -.3 else 1.0), y + r * math.sin(t) * .96 + (13 * math.exp(-((t - 4.75) / .30) ** 2))) for t in np.linspace(0, 6.283, 28, endpoint=False)]); m = s.mask(P); s.clear(m); gx, gy = swell(m); d = np.clip(dark(gx, gy) + .10, 0, 1); hi = s.mask(sp([(x - 46, y - 18), (x - 38, y - 42), (x - 18, y - 52), (x - 12, y - 42), (x - 28, y - 30), (x - 34, y - 12)]), soft=1.6); dent = np.exp(-(((s.X - x - 6) / 26) ** 2 + ((s.Y - y + r * .84) / 11) ** 2)); shade(s, m, np.clip(d + .55 * dent, 0, 1) * (1 - hi), poles(s, x + 4, y + 6, r, r), "red", .02, length=58, base=.62, rich=1.05); s.line(P, BOX["red"][4], 3.0)
def violin(s):
    a = math.radians(-37); K = .90; O = np.array([225., 227.]); U = np.array([math.cos(a), math.sin(a)]); V = np.array([-math.sin(a), math.cos(a)]); at = lambda P: O + K * (np.asarray(P, float)[:, :1] * U + np.asarray(P, float)[:, 1:] * V); X, Y = s.X - O[0], s.Y - O[1]; x, y = (X * U[0] + Y * U[1]) / K, (X * V[0] + Y * V[1]) / K; along = a + math.pi / 2; k_ = lambda P: at(sp(P)); both = lambda h: h + [(-p, q) for p, q in h[::-1]]
    WOOD = ("#FFC062", "#DE7428", "#8F3320", "#43307E", "#3E1620"); EBONY = ("#A9A6C4", "#5B5680", "#2E2850", "#2A2160", "#1A1230")
    b = math.radians(-34); W = lambda P: np.array([222., 226.]) + np.asarray(P, float)[:, :1] * [math.cos(b), math.sin(b)] + np.asarray(P, float)[:, 1:] * [-math.sin(b), math.cos(b)]                         # the bow lies behind
    stick = W(sp([(-172, 96), (0, 92), (170, 96), (208, 100)], closed=False) * [1, 1] - [0, 100]); hair = W([(-170, 12), (178, 12)]); body(s, band(np.linspace(hair[0], hair[1], 40), 3.6), "white", edge=1.6, length=40, width=2.); body(s, band(stick, 4.4), "wine", edge=2.2, length=40, width=2.2); body(s, W(box(164, -2, 192, 17, 4)), EBONY, edge=2., length=14, width=2.); body(s, W(sp([(-184, -9), (-170, -9), (-164, 14), (-174, 15)])), EBONY, edge=1.8, length=10, width=2.)
    half = [(0, -66), (22, -64), (48, -56), (63, -38), (67, -16), (62, 4), (55, 13), (62, 20), (61, 24), (50, 34), (45, 50), (45, 68), (50, 86), (63, 97), (64, 101), (59, 107), (72, 122), (83, 146), (84, 172), (71, 198), (42, 213), (0, 217)]; out = k_([(p * 1.02, q) for p, q in both(half)[:-1]]); side = out + [6, 8]
    m = s.mask(side); s.clear(m); shade(s, m, np.full_like(x, .78), along, WOOD, .02, length=40); s.line(side, WOOD[4], 3.0)
    m = s.mask(out); s.clear(m); gx, gy = swell(m, 1.4); d = np.clip(dark(gx, gy, 1.05) + .10 + .05 * np.sin(x * 1.1 + 1.5 * np.sin(y / 40)) + .22 * np.exp(-((np.abs(x) - 58) / 9) ** 2) * (y > 6) * (y < 104), 0, 1); d = np.maximum(d, rim(s, m, 13, .62)); shade(s, m, d, along + .12 * np.sin(x / 30), WOOD, .05, length=70, base=.5, rich=1.05); s.line(out, WOOD[4], 3.0); inner = O + (out - O) * 1.0; c = out.mean(0); s.line(c + (out - c) * [.925, .925], "#6B2A1C", 1.2, passes=1, hard=.7)
    for z in (-1, 1):                                                # the two f-shaped openings
        f = at(sp([(z * 24, 40), (z * 30, 34), (z * 35, 42), (z * 31, 62), (z * 35, 84), (z * 42, 92), (z * 46, 84)], closed=False)); s.line(f, "#2A1230", 5.0, closed=False); s.line(f, "#2A1230", 5.0, closed=False)
    tail = k_([(-10, 122), (10, 122), (17, 160), (8, 206), (-8, 206), (-17, 160)]); mt = s.mask(tail); fall(s, mt, m, 4, 5, 6, .8, WOOD[3]); body(s, tail, EBONY, edge=2.4, turn=along, length=30, width=2.4)
    neck = at([(-11, -172), (11, -172), (16, 34), (-16, 34)]); mn = s.mask(neck); fall(s, mn, m, 5, 6, 7, .8, WOOD[3]); head = k_([(-10, -168), (-12, -192), (-9, -216), (-18, -226), (-15, -244), (0, -251), (15, -244), (18, -226), (9, -216), (12, -192), (10, -168)])
    for z, q in ((-1, -190), (1, -200), (-1, -206), (1, -184)): body(s, at(np.array([(z * 8, q - 3.5), (z * 24, q - 4), (z * 33, q - 7), (z * 35, q), (z * 33, q + 7), (z * 24, q + 4), (z * 8, q + 3.5)])), EBONY, edge=1.8, length=8, width=2.)
    body(s, head, WOOD, edge=2.4, turn=along, length=22, width=2.4); s.line(at(ell(0, -234, 8, n=40)), WOOD[4], 2.0); body(s, neck, EBONY, edge=2.4, turn=along, length=60, add=.06)
    br = k_([(-26, 74), (-22, 64), (0, 60), (22, 64), (26, 74), (14, 73), (0, 70), (-14, 73)]); body(s, br, "gold", edge=2.0, length=12, width=2.); [s.line(at([(z * 2.6, -170), (z * 5.2, 64), (z * 3.8, 128)]), "#F4F1FF" if 0 else "#6F6A92", 1.3, closed=False, passes=1, hard=.8) for z in (-1.5, -.5, .5, 1.5)]
def cat(s):
    X, Y = s.X, s.Y; G = ("#D9BC9A", "#A07E62", "#5F4A4C", "#3B3578", "#33253F")
    chest = sp([(128, 292), (84, 326), (56, 366), (52, 392), (92, 396), (150, 406), (216, 416), (282, 406), (340, 396), (380, 392), (376, 366), (348, 326), (304, 292), (216, 270)]); half = [(216, 84), (258, 88), (286, 78), (318, 44), (340, 24), (352, 30), (358, 72), (356, 124), (366, 168), (374, 214), (378, 250), (358, 286), (318, 322), (268, 342), (216, 348)]; head = sp(half + [(432 - x, y) for x, y in half[-2:0:-1]], 10)
    def fur(m, d, a, tone, wide=2.4, long=22):
        s.hatch(m, .30 + .45 * d, tone[0], a, wide * 1.3, long, 3.6, .22); s.hatch(m, ease((d - .18) / .4) * .72, tone[1], a, wide, long, 4., .22); s.hatch(m, ease((d - .45) / .35) * .85, tone[2], a, wide * .9, long, 4., .20); s.hatch(m, ease((d - .66) / .3) * .6, tone[3], a + .15, wide * .9, long, 3., .2)
    WHITE = ("#E8E9F6", "#C0C6E4", "#939CCB", "#8376BE", "#3B4683")
    m = s.mask(chest); s.clear(m); a = np.arctan2(Y - 160, X - 216); bib = ease((62 - np.abs(X - 216) + (Y - 330) * .1) / 16); d = np.clip(.45 + .30 * np.sin(np.abs(X - 216) / 13 + Y / 40) + .35 * ease((X - 230) / 130) + .30 * np.exp(-((Y - 318) / 26) ** 2), 0, 1); fur(m * (1 - bib), d, a, G); fur(m * bib, np.clip(.05 + .6 * np.exp(-((Y - 340) / 22) ** 2) + .4 * ease((X - 226) / 60) + .6 * ease((Y - 384) / 16), 0, 1), a, WHITE)
    pale = ease((66 - np.abs(X - 216)) / 12); tufts(s, chest, a, G[2], 620, 18, 2.0, .8, 1 - pale); tufts(s, chest, a, G[4], 330, 14, 1.5, .8, 1 - pale); tufts(s, chest, a, WHITE[3], 420, 16, 1.7, .7, pale)
    m = s.mask(head); s.clear(m); hx_, hy = X - 216, Y - 214; rr = np.hypot(hx_ / 150, hy / 132); a = np.arctan2(hy + 10, hx_); ear = np.clip(((108 - Y) / 30), 0, 1); a = np.where(Y < 108, np.arctan2(Y - 190, (X - np.where(X < 216, 116, 316)) * 1.6), a); d = np.clip(.30 + .26 * ease((hx_ + hy * .7) / 170) + .22 * ease((rr - .72) / .3), 0, 1)
    stripe = np.zeros_like(X); w = lambda P, wd: s.mask(band(sp(P, closed=False), wd), soft=2.2)
    for z in (-1, 1):
        f = lambda *p: [(216 + z * x, y) for x, y in p]
        for P, wd in ((f((11, 158), (15, 126), (12, 92)), 6), (f((40, 150), (38, 122), (50, 92)), 7), (f((66, 146), (80, 122), (92, 98)), 5.5), (f((96, 206), (122, 200), (150, 184)), 5), (f((100, 232), (124, 234), (152, 224)), 5.5), (f((92, 262), (116, 270), (142, 262)), 5)): stripe = np.maximum(stripe, w(P, wd))
    muz = np.clip(s.mask(sp([(216, 176), (232, 214), (262, 236), (284, 268), (268, 312), (216, 340), (164, 312), (148, 268), (170, 236), (200, 214)]), soft=5), 0, 1); d = np.clip(d + .55 * stripe, 0, 1)
    fur(m * (1 - muz), d, a, G); fur(m * muz, np.clip(.04 + .55 * ease((hx_ + (Y - 270)) / 95) + .30 * ease((Y - 312) / 24), 0, 1), a, WHITE)
    for z in (-1, 1):
        I = [(216 + z * x, y) for x, y in ((124, 52), (108, 70), (84, 98), (98, 108), (122, 122), (131, 92))]; q = s.mask(sp(I), soft=1.4); s.clear(q * .9); s.hatch(q, .62, "#F4A3A0", 1.57 + z * .5, 2.6, 22, 3.4); s.hatch(q, .6 * ease((Y - 88) / 40), "#A85A7E", 1.57 + z * .5, 2.4, 20, 2.6)
        ex, ey = 216 + z * 60, 194; E_ = sp([(ex - z * 34, ey + 12), (ex - z * 16, ey - 15), (ex + z * 10, ey - 23), (ex + z * 34, ey - 10), (ex + z * 24, ey + 14), (ex - z * 4, ey + 21)]); q = s.mask(E_, soft=.5); s.clear(q); r = np.hypot(X - ex, Y - ey); ang = np.arctan2(Y - ey, X - ex); hi = s.mask(ell(ex - 9, ey - 9, 7.5, 6)); dd = np.clip(.34 + .5 * ease((ey - 2 - Y) / 18) + .3 * ease((r - 20) / 12), 0, 1); shade(s, q * (1 - hi), dd, ang, ("#E5EE72", "#9CC53C", "#3F8A4A", "#24557A", "#1B2A4A"), .02, length=14, width=2., base=.7); p = s.mask(ell(ex, ey - 1, 9.5, 17), soft=.6) * (1 - hi); s.hatch(p, 1., "#241C4C", 1.57, 2.6, 18, 5.); s.hatch(p, .9, "#2A2350", 1.2, 2.6, 18, 4.); s.line(E_, "#2A1B3C", 4.2)
    no = sp([(196, 246), (216, 242), (236, 246), (228, 262), (216, 270), (204, 262)]); body(s, no, ("#F9B1A8", "#E07F84", "#B04C68", "#6B3C86", "#4F2140"), edge=2.4, length=12, width=2.)
    for z in (-1, 1): s.line(sp([(216, 270), (216, 282), (216 + z * 18, 294), (216 + z * 38, 286)], closed=False), "#4F2B55", 2.6, closed=False); [s.line(sp([(216 + z * 48, 274 + 6 * i), (216 + z * 92, 268 + 11 * i), (216 + z * 134, 274 + 18 * i)], closed=False), "#6A5B8A", 1.5, closed=False, hard=.75, passes=1) for i in range(3)]; [s.hatch(s.mask(ell(216 + z * (34 + 9 * i), 274 + 5 * (i % 2), 1.8)), .8, "#6A5B8A", 0., 2., 4, 6) for i in range(3)]
    down = np.arctan2(Y - 200, (X - 216) * .8); pale = ease((58 - np.abs(X - 216)) / 14) * (Y > 280); tufts(s, head, a, G[2], 760, 17, 2.0, .8, 1 - pale); tufts(s, head, a, G[4], 420, 13, 1.5, .8, 1 - pale); tufts(s, head, a, WHITE[3], 420, 15, 1.6, .75, pale)
    for z in (-1, 1): tufts(s, sp([(216 + z * x, y) for x, y in ((124, 52), (108, 70), (84, 98), (98, 108))], closed=False), 1.57 - z * .9, "#8A6A70", 60, 22, 1.4, .6)


has = dict(phone=phone, messages=messages, camera=camera, calendar=calendar, music=violin, pets=cat, food=cherries)
def draw(job, size, night=0):
    s = Sheet(); has[job](s); return s.out(size)
STYLE = dict(name="Colored Pencil", has=set(has), draw=draw)

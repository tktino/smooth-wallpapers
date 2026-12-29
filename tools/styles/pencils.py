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
    def line(s, P, color, w=2.2, hard=.95, closed=True, passes=2, m=None, vary=.35, ink=False):
        """A sharper line with a pointed pencil, never of one weight. An outline is no line at all, see hem."""
        if closed and not ink: return s.hem(P, color, w, m)
        k = s.k; P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if closed else P; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(8, int(q[-1] / 2.2)); t = np.linspace(0, q[-1], n); P = np.c_[np.interp(t, q, P[:, 0]), np.interp(t, q, P[:, 1])]; f = np.full(n, .62)
        if closed:
            T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; turn = np.sign((P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum()) or 1; f = ease(.5 + .62 * turn * (T[:, 1] * .62 - T[:, 0] * .78)); c_ = np.hanning(9); f = np.convolve(np.r_[f[-5:-1], f, f[1:5]], c_ / c_.sum(), "valid")[:n]
        for z in range(passes):
            g = s.rng; ph = g.uniform(0, 6.28, 4); wob = lambda i: .42 * (np.sin(t / 17 + ph[i]) + .6 * np.sin(t / 7.3 + ph[i + 1])); N = P + np.c_[wob(0), wob(2)] * (.5 + .5 * z); im = Image.new("L", (s.W, s.H)); d = ImageDraw.Draw(im); v = (1 - vary * (.5 + .5 * np.sin(t / 23 + ph[1]))) * (.30 + 1.12 * f); hd = np.clip(.20 + 1.05 * f, 0, 1); e = np.ones(n) if closed else np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 5, .25, 1)
            for i in range(n - 1): r = max(.5, w * k * v[i] * e[i] / 2); x, y = N[i] * k; d.line((x, y, *(N[i + 1] * k)), fill=int(255 * hard * hd[i]), width=max(1, round(2 * r)))
            p = blur(np.asarray(im, F4) / 255, .22 * k); s.press(p * (m if m is not None else 1), color)
        return s
    def hem(s, P, color, w=2.2, on=None):
        """The edge of a thing, made by the pencil itself: short strokes of its own darker color laid close together, close on the shaded side, open where the light falls."""
        m = s.mask(P); k = s.k; f = blur(m, (1.6 + .9 * w) * k); gy, gx = np.gradient(f); n = np.sqrt(gx ** 2 + gy ** 2) + 1e-6; away = ease(.5 + .6 * (-gx * .62 - gy * .78) / n); b = (1 - ease((f - .5) / .36)) * m; pale = ease((blur(s.C.mean(2), 4 * k) - .60) / .22)
        s.hatch(m if on is None else m * on, b * np.maximum(.34 + .66 * away, .92 * pale), color, np.arctan2(gx, -gy), 1.7, 13, 4.2, .16); s.hatch(m if on is None else m * on, b * np.maximum(away * .8, .72 * pale), color, np.arctan2(gx, -gy) + .35, 1.5, 9, 3.0, .2); return s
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
BOX = dict(red=("#FF8F55", "#E8322B", "#A8102F", "#4B2A86", "#7E0C2A"), coral=("#FFAE76", "#F2543F", "#BE2446", "#5B3494", "#9A1F38"), orange=("#FFC04D", "#F58A1F", "#CF4A1B", "#6B3A8C", "#A03C16"), yellow=("#FFE45C", "#FBB81C", "#DB7A17", "#7A4C9A", "#A85A12"), leaf=("#C3DE4F", "#5DA83A", "#1E6E48", "#2D3F92", "#14563A"),
           teal=("#97DDC4", "#1FA398", "#0B6677", "#33358F", "#075260"), sky=("#93D8F5", "#2F9BDD", "#1A56B0", "#46309A", "#143F96"), blue=("#86B4F7", "#2F62D6", "#1D3398", "#4A2590", "#1A2C86"), violet=("#C9A5F0", "#8450C8", "#4F2B96", "#27328C", "#3E2184"), brown=("#E0A870", "#A9643A", "#6B3830", "#3A3384", "#552A26"),
           gold=("#FFE08A", "#E3A62F", "#A86A22", "#5D3F8E", "#804A16"), gray=("#C3CDE0", "#8C9ABD", "#56628F", "#4A3B8A", "#414C7C"), white=("#E6EAF8", "#BFC9EA", "#93A0D2", "#8B7CC6", "#7280BC"), cream=("#F6DFA6", "#E2B870", "#B98552", "#7F74BC", "#A8794A"), black=("#A3A9C6", "#5D6288", "#30325C", "#2A2160", "#232448"),
           wine=("#F0808A", "#BE2B4F", "#7C1540", "#3C2A80", "#5E1034"))
def shade(s, m, d, a, box, light=.06, width=None, length=None, base=.30, rich=1., cross=.42):
    """The layers of one form. d: how dark (0 to 1); a: which way the strokes run. The lightest place stays paper; all others get at least the light color."""
    L, M, D, V, _ = BOX[box] if isinstance(box, str) else box; on = .14 + .86 * ease((d - light + .04) / .22); size = math.sqrt(m.sum()) / s.k; length = length or np.clip(.62 * size, 9, 66); width = width or np.clip(1.7 + size / 170, 1.8, 2.6)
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
    d = np.maximum(np.clip(.10 + .55 * ease((s.X + s.Y - 470) / 260), 0, 1), rim(s, q, 13, .62)); s.hatch(q, .36 + .10 * d, "#F0CF8C", .75, 3.4, 60, 3.0, .06); s.hatch(q, rim(s, q, 9, .62), "#D9A25A", .75, 2.6, 30, 3.0, .08); shade(s, q, d, .75, "white", .16, base=.26, length=60); s.line(pg, "#8D86B8", 3.4)
    c = sp([(262, 378), (270, 350), (268, 318), (300, 318), (334, 312), (358, 300), (330, 346)]); qc = s.mask(c); fall(s, qc, q, -7, -7, 8, .7, "#6E62B8"); s.clear(qc); shade(s, qc, np.clip(.12 + (s.X + s.Y - 586) / 120, 0, 1), -.75, "yellow", .12, length=26, width=2.6); s.line(c, BOX["yellow"][4], 2.2)
    h = box(38, 66, 376, 158, 14); mh = s.mask(h); fall(s, mh, q, 2, 10, 9, .75, "#6E62B8"); body(s, h, "leaf", flat=2.4, bend=1.2, turn=.12, edge=3.0, length=64)
    for x in (120, 294): qh = s.mask(ell(x, 106, 15, 12)); s.press(blur(qh, 2) * .9, "#123F3C"); body(s, sp([(x - 11, 104), (x - 12, 50), (x, 36), (x + 12, 50), (x + 11, 104), (x, 110)]), "gold", edge=2.4, length=22, width=2.6)
    one = np.array([(108, 214), (146, 184), (172, 184), (172, 344), (136, 344), (136, 232), (112, 246)], float); seven = np.array([(196, 184), (318, 184), (318, 214), (268, 344), (228, 344), (278, 220), (196, 220)], float); mm = s.mask(one, seven)
    s.hatch(mm, .72, BOX["blue"][1], 1.05, 3.2, 40, 3.4); s.hatch(mm, .58, BOX["blue"][2], .75, 3.0, 40, 2.6); s.hatch(mm, .75 * ease((s.Y - 230) / 130), BOX["violet"][2], 1.2, 3.0, 34, 2.4); [s.line(t, BOX["blue"][4], 2.0) for t in (one, seven)]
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
        ex, ey = 216 + z * 60, 194; E_ = sp([(ex - z * 34, ey + 12), (ex - z * 16, ey - 15), (ex + z * 10, ey - 23), (ex + z * 34, ey - 10), (ex + z * 24, ey + 14), (ex - z * 4, ey + 21)]); q = s.mask(E_, soft=.5); s.clear(q); r = np.hypot(X - ex, Y - ey); ang = np.arctan2(Y - ey, X - ex); hi = s.mask(ell(ex - 9, ey - 9, 7.5, 6)); dd = np.clip(.34 + .5 * ease((ey - 2 - Y) / 18) + .3 * ease((r - 20) / 12), 0, 1); shade(s, q * (1 - hi), dd, ang, ("#E5EE72", "#9CC53C", "#3F8A4A", "#24557A", "#1B2A4A"), .02, length=14, width=2., base=.7); p = s.mask(ell(ex, ey - 1, 9.5, 17), soft=.6) * (1 - hi); s.hatch(p, 1., "#241C4C", 1.57, 2.6, 18, 5.); s.hatch(p, .9, "#2A2350", 1.2, 2.6, 18, 4.); s.line(E_, "#3A2A44", 4.2, ink=True)
    no = sp([(196, 246), (216, 242), (236, 246), (228, 262), (216, 270), (204, 262)]); body(s, no, ("#F9B1A8", "#E07F84", "#B04C68", "#6B3C86", "#4F2140"), edge=2.4, length=12, width=2.)
    for z in (-1, 1): s.line(sp([(216, 270), (216, 282), (216 + z * 18, 294), (216 + z * 38, 286)], closed=False), "#4F2B55", 2.6, closed=False); [s.line(sp([(216 + z * 48, 274 + 6 * i), (216 + z * 92, 268 + 11 * i), (216 + z * 134, 274 + 18 * i)], closed=False), "#6A5B8A", 1.5, closed=False, hard=.75, passes=1) for i in range(3)]; [s.hatch(s.mask(ell(216 + z * (34 + 9 * i), 274 + 5 * (i % 2), 1.8)), .8, "#6A5B8A", 0., 2., 4, 6) for i in range(3)]
    down = np.arctan2(Y - 200, (X - 216) * .8); pale = ease((58 - np.abs(X - 216)) / 14) * (Y > 280); tufts(s, head, a, G[2], 760, 17, 2.0, .8, 1 - pale); tufts(s, head, a, G[4], 420, 13, 1.5, .8, 1 - pale); tufts(s, head, a, WHITE[3], 420, 15, 1.6, .75, pale)
    for z in (-1, 1): tufts(s, sp([(216 + z * x, y) for x, y in ((124, 52), (108, 70), (84, 98), (98, 108))], closed=False), 1.57 - z * .9, "#8A6A70", 60, 22, 1.4, .6)


# ---------------------------------------------------------------- more tools for the other things
R_ = math.radians
def rnd(P, r=8):
    """Straight sides with rounded corners."""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, (n,)); out = []; t = np.linspace(0, 1, 7)[:, None]
    for i in range(n): a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = a - b, c - b; q = min(r[i], np.linalg.norm(u) * .48, np.linalg.norm(v) * .48); p0, p1 = b + u / np.linalg.norm(u) * q, b + v / np.linalg.norm(v) * q; out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t ** 2 * p1)
    return np.vstack(out)
def tilt(P, a, o=(216, 216)): a = R_(a); P = np.asarray(P, float) - o; return np.c_[P[:, 0] * math.cos(a) - P[:, 1] * math.sin(a), P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a)] + o
def bar(p, q, w): return band(np.linspace(np.asarray(p, float), np.asarray(q, float), 12), w)
def rod(p, q, w, r=None):
    """A straight round bar with round ends."""
    p, q = np.asarray(p, float), np.asarray(q, float); a = math.degrees(math.atan2(*(q - p)[::-1])); return np.vstack([ell(*q, w, turn=a, n=14, t0=-90, t1=90.01), ell(*p, w, turn=a, n=14, t0=90, t1=270.01)])
def flat(s, P, box, d=.34, a=.75, g=.30, on=None, edge=2.4, cut=(), hard=.50, **k):
    """A flat side: even strokes, a little darker away from the light."""
    P = np.asarray(P, float); m = s.mask(P, cut=cut); m = m if on is None else m * on; s.clear(m); lo, hi = P.min(0), P.max(0); q = np.clip(((s.X - lo[0]) / (hi[0] - lo[0] + 1e-6) + (s.Y - lo[1]) / (hi[1] - lo[1] + 1e-6)) / 2, 0, 1); shade(s, m, np.maximum(np.clip(d + g * (q - .5), 0, 1), rim(s, m, 9, hard) if hard else 0), a, box, k.pop("light", .05), **k)
    if edge: [s.hem(z, (BOX[box] if isinstance(box, str) else box)[4], edge, m) for z in (P, *cut)]
    return m
def solid(s, P, box, a=None, r=420, **k):
    """A round thing; a: the direction of its strokes, in a slight common curve."""
    P = np.asarray(P, float); c = P.mean(0); return body(s, P, box, turn=None if a is None else bow(s, *c, a, r), **k)[0]
def mark(s, P, color, a=.8, on=None, hard=.85, w=2.3, l=26):
    """A painted sign: one color, laid on firmly."""
    m = s.mask(P); m = m if on is None else m * on; s.hatch(m, hard, color, a, w, l, 3.6); s.hatch(m, hard * .7, color, a + .5, w, l * .7, 2.4); return m
def pen(s, P, color, w=3., hard=.9, on=None): s.line(np.asarray(P, float), color, w, hard=hard, closed=False, m=on)
def disc(s, x, y, r, box, a=.7, **k): return solid(s, ell(x, y, r), box, a, **k)
def ring(s, x, y, r, r2, box, **k):
    """A flat ring, lit from the upper left."""
    m = s.mask(ell(x, y, r), cut=[ell(x, y, r2)]); s.clear(m); q = np.arctan2(s.Y - y, s.X - x); shade(s, m, np.maximum(np.clip(.50 - .36 * np.cos(q + 2.28), 0, 1), .24), q + math.pi / 2, box, .08, **k); s.hem(ell(x, y, r), BOX[box][4], 2.4, m); s.hem(ell(x, y, r2), BOX[box][4], 1.8, m); return m
def leaf(s, x, y, a, l, w=.26, box="leaf"):
    a = R_(a); t = np.linspace(0, 1, 26); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); M_ = np.array([x, y]) + u * (t * l)[:, None] + v * (.06 * l * np.sin(t * 3))[:, None]; P = band(M_, l * w * np.sin(math.pi * t ** .8) + .6); m = s.mask(P); s.clear(m); side = ((s.X - x) * v[0] + (s.Y - y) * v[1]) > .06 * l * .7; shade(s, m, np.maximum(np.where(side, .62, .26), rim(s, m, 6, .4)), a + np.where(side, .5, -.5), box, .05, length=l * .28); s.hem(P, BOX[box][4], 2., m); s.line(M_, BOX[box][4], 1.8, closed=False, passes=1); return m
VIO = "#5A4AA8"


# ---------------------------------------------------------------- the other things
def mail(s):
    T = lambda P: tilt(P, -7); m = flat(s, T(rnd([(38, 116), (394, 116), (394, 334), (38, 334)], 12)), "cream", .36, -.3, .3, edge=5.4, base=.55)
    lo = flat(s, T(rnd([(42, 332), (190, 214), (242, 214), (390, 332)], [4, 24, 24, 4])), "cream", .46, .2, .2, m, base=.6); f = T(rnd([(40, 118), (392, 118), (238, 252), (194, 252)], [6, 6, 26, 26])); fall(s, s.mask(f), m, 3, 10, 9, .7); flat(s, f, "cream", .20, -.5, .30, base=.6)
    w = T(sp([(216 + (46 + 4 * math.sin(i * 2.4)) * math.cos(i * .524), 238 + (44 + 4 * math.cos(i * 1.9)) * math.sin(i * .524)) for i in range(12)])); fall(s, s.mask(w), m, 5, 7, 7, .7); solid(s, w, "red", .8); c = T(ell(216, 238, 27)); q = s.mask(c); s.hatch(q, .5 * ease((30 - (s.X - 200) - (s.Y - 222)) / 40), BOX["red"][2], .8, 2., 18); s.hem(c, BOX["red"][4], 2.6)
def photos(s):
    b = tilt(rnd([(120, 52), (386, 52), (386, 330), (120, 330)], 7), 9, (250, 190)); mb = flat(s, b, "white", .56, .4, .3, edge=4.4, base=.6); flat(s, tilt(rnd([(142, 74), (364, 74), (364, 276), (142, 276)], 3), 9, (250, 190)), "orange", .30, .2, .5)
    T = lambda P: tilt(P, -8, (190, 230)); f = T(rnd([(44, 94), (322, 94), (322, 386), (44, 386)], 7)); m = s.mask(f); fall(s, m, mb, 8, 8, 9, .8); flat(s, f, "white", .40, .7, .26, hard=.8, edge=4.6, base=.7); sky = T(rnd([(66, 116), (300, 116), (300, 328), (66, 328)], 3)); q = flat(s, sky, "sky", .30, 0., -.35); disc(s, *T([(236, 168)])[0], 25, "yellow")
    flat(s, T(sp([(60, 262), (112, 206), (156, 196), (204, 236), (262, 262), (310, 250), (310, 340), (60, 340)])), "teal", .42, .5, .3, q); flat(s, T(sp([(56, 292), (120, 284), (190, 262), (250, 236), (312, 240), (312, 340), (56, 340)])), "leaf", .32, -.35, .4, q)
def maps(s):
    X = (34, 156, 278, 398); D = (0, 30, 0, 30); mm = []
    for i in range(3): P = [(X[i], 92 + D[i]), (X[i + 1], 92 + D[i + 1]), (X[i + 1], 352 + D[i + 1]), (X[i], 352 + D[i])]; mm.append(flat(s, P, "leaf", (.30, .54, .36)[i], (.25, -.25, .25)[i], .16, edge=3.6))
    m = np.maximum.reduce(mm); r_ = band(sp([(30, 200), (92, 214), (150, 262), (206, 258), (252, 290), (330, 296), (402, 330)], closed=False), 17); q = s.mask(r_) * m; s.clear(q); fold = .20 + .22 * mm[1]; shade(s, q, fold + .1, .3, "sky", .05, length=40); field = s.mask(sp([(300, 128), (400, 126), (404, 230), (340, 244), (296, 200)])) * m; s.clear(field); shade(s, field, fold + .08, .8, "yellow", .05, length=36)
    [mark(s, bar(*z, 4.2), "#C2252B", .4, m, l=12) for z in (((62, 306), (84, 294)), ((102, 284), (124, 274)), ((144, 268), (166, 272)), ((182, 262), (200, 246)))]
    pin = sp([(232, 262), (198, 196), (172, 148), (172, 100), (200, 64), (240, 56), (280, 72), (298, 110), (292, 152), (264, 200)]); fall(s, s.mask(pin), m, 14, 8, 8, .7); solid(s, pin, "red", 1.2); c = ell(236, 118, 25); q = s.mask(c); s.clear(q); shade(s, q, np.clip(.05 + (s.X + s.Y - 340) / 90, 0, .5), .8, "cream", .05, length=18); s.hem(c, BOX["red"][4], 2.2)
def clock(s):
    for z in (-1, 1): solid(s, rod((216 + z * 86, 346), (216 + z * 116, 392), 13), "blue", 1.1); solid(s, tilt(np.vstack([ell(216 + z * 88, 96, 60, 52, n=40, t0=180, t1=360.01)]), z * 32, (216 + z * 88, 96)), "red", .4)
    solid(s, rod((216, 88), (216, 48), 8), "blue", 1.5); solid(s, box(192, 30, 240, 58, 12), "blue", .2); disc(s, 216, 236, 156, "yellow"); f = ell(216, 236, 118); m = s.mask(f); s.clear(m); shade(s, m, np.maximum(.10 + .45 * ease((s.X + s.Y - 480) / 160) + .34 * ease((70 - (s.X - 130) - (s.Y - 150)) / 60), 0), .75, "cream", .10); s.hem(f, BOX["yellow"][4], 3.)
    for i in range(12): a = R_(i * 30); u = np.array([math.sin(a), -math.cos(a)]); mark(s, bar(np.array([216, 236]) + u * (88 if i % 3 else 80), np.array([216, 236]) + u * 102, 3.2 if i % 3 else 5), BOX["blue"][2], a, l=10)
    for a, l, w in ((-58, 60, 8), (48, 84, 6)): u = np.array([math.sin(R_(a)), -math.cos(R_(a))]); solid(s, rod(np.array([216, 236]) - u * 14, np.array([216, 236]) + u * l, w), "blue", R_(a))
    disc(s, 216, 236, 13, "red")
def video(s):
    solid(s, rnd([(258, 238), (398, 176), (398, 352), (258, 292)], 12), "black", .3, add=.10, base=.5); solid(s, box(40, 196, 300, 366, 24), "sky", .3, flat=2.5, add=.12, base=.55)
    for x, y, r in ((114, 120, 82), (248, 142, 58)):
        P = ell(x, y, r); h = [ell(x + r * .56 * math.cos(q), y + r * .56 * math.sin(q), r * .19, n=24) for q in np.arange(5) * 1.2566 + .3]; m = s.mask(P); s.clear(m); q = np.arctan2(s.Y - y, s.X - x); shade(s, m, np.clip(.46 - .34 * np.cos(q + 2.28), .12, 1), q + 1.57, "orange", .06); s.hem(P, BOX["orange"][4], 2.8)
        for z in h: c = s.mask(z); s.clear(c); shade(s, c, np.full_like(s.X, .74), .8, "brown", .05); s.hem(z, BOX["orange"][4], 1.6)
        disc(s, x, y, r * .16, "brown")
    disc(s, 92, 284, 24, "red"); [mark(s, bar((150, y), (246, y), 5), BOX["blue"][3], 0.) for y in (262, 286, 310)]
def browser(s):
    ring_ = band(ell(210, 190, 164, turn=0, n=80, t0=-78, t1=118), 9); solid(s, sp([(140, 402), (146, 380), (196, 368), (200, 340), (232, 340), (236, 368), (286, 380), (292, 402), (216, 408)]), "gold", .2); solid(s, ring_, "gold")
    P = ell(204, 186, 146); m = s.mask(P); s.clear(m); gx, gy = swell(m); d = np.clip(dark(gx, gy) + .10, 0, 1); d = np.maximum(d, rim(s, m, 14, .6)); shade(s, m, d, poles(s, 204, 186, 146, 146), "sky", .04)
    land = [sp(z) for z in ([(98, 96), (140, 62), (190, 52), (214, 74), (198, 104), (172, 116), (160, 146), (130, 150), (104, 136)], [(146, 164), (186, 172), (204, 204), (190, 250), (166, 294), (148, 262), (138, 210)], [(248, 84), (300, 90), (336, 130), (346, 178), (318, 196), (300, 236), (272, 256), (252, 212), (232, 176), (244, 130)], [(226, 300), (262, 288), (276, 304), (240, 322)])]; q = s.mask(*land) * m; s.clear(q); shade(s, q, np.clip(d + .06, .14, 1), poles(s, 204, 186, 146, 146) + .3, "leaf", .03); [s.hem(z, BOX["leaf"][4], 2., m) for z in land]; s.hem(P, BOX["sky"][4], 3.2)
def files(s):
    for i, (x, c, h) in enumerate(((66, "blue", 78), (150, "red", 104), (236, "leaf", 130))): flat(s, rnd([(56 + 6 * i, h + 40), (x, h + 40), (x + 10, h), (x + 86, h), (x + 96, h + 40), (376 - 6 * i, h + 40), (376 - 6 * i, 330), (56 + 6 * i, 330)], [8, 4, 8, 8, 4, 8, 4, 4]), c, .30, .3, .3); fall(s, s.mask(rnd([(40, 184), (392, 184), (380, 390), (52, 390)], 14)), s.A, 0, -12, 9, .7) if i == 2 else None
    m = flat(s, rnd([(36, 184), (396, 184), (380, 392), (52, 392)], 16), "gold", .36, .12, .4); q = flat(s, box(136, 230, 296, 306, 10), "cream", .14, .6, .2); pen(s, [(160, 258), (272, 256)], BOX["brown"][2], 5); pen(s, [(160, 282), (238, 281)], BOX["brown"][2], 5); solid(s, rod((180, 346), (252, 346), 11), "brown", 0.)
def weather(s):
    for i in range(9): a = R_(i * 40 - 170); u = np.array([math.cos(a), math.sin(a)]); c = np.array([270, 154]); solid(s, rod(c + u * 108, c + u * 132, 9), "orange", a) if not .1 < a < 2.4 else None
    disc(s, 270, 154, 90, "yellow", add=.12, base=.5); P = np.vstack([sp([(76, 304), (34, 268), (46, 218), (96, 202), (112, 154), (168, 136), (218, 164), (238, 196), (290, 184), (332, 212), (332, 252), (362, 278), (338, 308), (210, 310)], 12)]); m = s.mask(P); fall(s, m, s.A, 5, -4, 9, .6); s.clear(m); gx, gy = swell(m); d = np.clip(dark(gx, gy, 1.1) * .66 + .24, 0, 1); shade(s, m, np.maximum(d, rim(s, m, 13, .5)), bow(s, 200, 330, 0., 330), ("#CFE3F8", "#93B4E6", "#6A7FCB", "#6A55B4", "#4F62B2"), .05, base=.7); s.hem(P, "#4F62B2", 4.4)
    for x, y in ((112, 356), (196, 372), (280, 352)): solid(s, sp([(x + 9, y - 36), (x + 18, y - 6), (x + 8, y + 18), (x - 10, y + 18), (x - 17, y), (x - 8, y - 20)]), "blue", 1.7)
def settings(s):
    T = lambda P: tilt(P, 45, (196, 222)); h = [(170, 176), (128, 150), (112, 104), (124, 60), (158, 34), (166, 88), (196, 106), (226, 88), (234, 34), (268, 60), (280, 104), (264, 150), (222, 176), (222, 392), (196, 418), (170, 392)]; P = T(rnd(h, [18, 22, 22, 18, 8, 12, 12, 12, 8, 18, 22, 22, 18, 24, 24, 24])); solid(s, P, "sky", R_(135), flat=1.2); a, b = T([(196, 220), (196, 356)]); mark(s, rod(a, b, 8), BOX["blue"][2], R_(135), l=40, hard=.7)
    c = np.array([322, 318]); H = rnd([c + 78 * np.array([math.cos(R_(60 * i + 12)), math.sin(R_(60 * i + 12))]) for i in range(6)], 12); hole = ell(*c, 35); m = s.mask(H, cut=[hole]); s.clear(m); q = np.floor(((np.degrees(np.arctan2(s.Y - c[1], s.X - c[0])) - 12) % 360) / 60) * 60 + 42; shade(s, m, np.maximum(np.clip(.46 - .36 * np.cos(np.radians(q) + 2.28), 0, 1), rim(s, m, 6, .4)), np.radians(q) + 1.57, "gold", .06, length=30); s.hem(H, BOX["gold"][4], 3.); s.hem(hole, BOX["gold"][4], 2.6, m)
def store(s):
    for x in (66, 366): solid(s, rod((x, 170), (x, 380), 10), "brown", 1.57)
    m = flat(s, box(72, 196, 360, 300, 4), "blue", .66, .2, .2, hard=0)
    for i, (x, c) in enumerate(((112, "red"), (164, "leaf"), (216, "red"), (268, "leaf"), (320, "red"), (138, "leaf"), (190, "red"), (242, "leaf"), (294, "red"))): disc(s, x, 292 - 34 * (i > 4) , 29, c)
    flat(s, box(44, 304, 388, 392, 10), "brown", .38, .06, .3); [pen(s, [(52, y), (380, y)], BOX["brown"][2], 3.) for y in (334, 362)]
    n = 6; w = 372 / n
    for i in range(n): x = 30 + i * w; u = 62 + i * (308 / n); P = np.vstack([[(u, 44), (u + 308 / n, 44), (x + w, 156)], ell(x + w / 2, 156, w / 2, 32, n=20, t0=0, t1=180.01), [(x, 156)]]); solid(s, P, "red", 1.57 + (2.5 - i) * -.05, flat=1.5) if i % 2 == 0 else flat(s, P, "cream", .16, 1.57, .3)
def notes(s):
    T = lambda P: tilt(P, -6); flat(s, T(rnd([(82, 50), (356, 50), (356, 396), (82, 396)], 14)), "white", .5, 1.5, .1); m = flat(s, T(rnd([(72, 38), (346, 38), (346, 384), (72, 384)], 16)), "blue", .38, .9, .36); q = flat(s, T(box(140, 86, 306, 162, 8)), "cream", .16, .6, .2); pen(s, T([(162, 114), (284, 114)]), BOX["blue"][2], 4.5); pen(s, T([(162, 136), (244, 136)]), BOX["blue"][2], 4.5)
    for i in range(8): y = 66 + i * 42; solid(s, T(rod((58, y), (92, y), 7)), "gold", 0.)
    a, b = np.array([360., 196.]), np.array([176., 366.]); pencil(s, a, b, 19, "yellow", m)
def pencil(s, a, b, w, c, on=None, long=40):
    """One colored pencil from its end a to its point b."""
    u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); L = np.linalg.norm(b - a); at = lambda x, y: a + u * x + v * y; g = math.atan2(u[1], u[0]); P = [at(0, -w), at(L - long, -w), at(L, 0), at(L - long, w), at(0, w)]
    if on is not None: fall(s, s.mask(P), on, 7, 9, 7, .75)
    q = (s.X - a[0]) * v[0] + (s.Y - a[1]) * v[1]; lit = np.sign(v[0] * .6 + v[1] * .78) or 1
    for z, d in ((-1, .16), (0, .38), (1, .70)): zz = z * lit; y0, y1 = sorted((zz * w * .667 - w * .333, zz * w * .667 + w * .333)); m = flat(s, [at(0, y0), at(L - long + 3, y0), at(L - long + 3, y1), at(0, y1)], c, d, g, .1, edge=0, hard=0)
    flat(s, [at(L - long, -w), at(L, 0), at(L - long, w), at(L - long - 6, w * .4), at(L - long + 2, 0), at(L - long - 6, -w * .4)], "cream", .30, g, .2, edge=1.4, hard=0); mark(s, [at(L - long * .42, -w * .42), at(L, 0), at(L - long * .42, w * .42)], BOX[c][2], g, l=14); flat(s, rnd([at(-5, -w), at(14, -w), at(14, w), at(-5, w)], 5), "white", .4, g + 1.57, .3); s.hem(np.array([at(0, -w), at(L - long, -w), at(L - long, w), at(0, w)]), BOX[c][4], 2.4)
def calculator(s):
    fr = [box(38, 46, 394, 388, 22)]; hole = box(70, 78, 362, 356, 8); m = s.mask(fr[0], cut=[hole]); s.clear(m); gx, gy = swell(m); shade(s, m, np.maximum(np.clip(dark(gx, gy, .9), 0, 1), .2), np.where(np.abs(s.X - 216) > 146, 1.57, 0.), "brown", .05); s.hem(fr[0], BOX["brown"][4], 3.2); s.hem(hole, BOX["brown"][4], 2.4, m)
    rows = ((112, "red", (92, 134, 176, 300, 340)), (178, "yellow", (92, 134, 256, 298, 340)), (246, "leaf", (92, 214, 256, 298, 340)), (314, "blue", (92, 134, 176, 218, 340)))
    for y, c, xs in rows: solid(s, rod((68, y), (364, y), 4.5), "gold", 0.); [solid(s, ell(x, y, 20, 29), c, 1.57) for x in xs]
def games(s):
    [solid(s, box(x, 88, x + 84, 132, 16), "gray", 0.) for x in (78, 270)]; P = sp([(92, 116), (156, 108), (216, 116), (276, 108), (340, 116), (384, 166), (408, 254), (412, 334), (380, 368), (338, 346), (296, 294), (216, 284), (136, 294), (94, 346), (52, 368), (20, 334), (24, 254), (48, 166)]); m = solid(s, P, "violet", .3, flat=.9, edge=3.4)
    c = np.array([120., 188.]); t = np.vstack([[(-15, -44), (15, -44), (15, -15), (44, -15), (44, 15), (15, 15), (15, 44), (-15, 44), (-15, 15), (-44, 15), (-44, -15), (-15, -15)]]) + c; t = rnd(t, 5); fall(s, s.mask(t), m, 4, 6, 5, .6); solid(s, t, "black", .8)
    for x, y, r, k in ((290, 212, 23, "yellow"), (336, 166, 23, "red"), (176, 246, 24, "gray"), (252, 246, 24, "gray")): z = ell(x, y, r); fall(s, s.mask(z), m, 4, 6, 5, .6); solid(s, z, k, .7)
    [solid(s, rod((x - 9, 150), (x + 9, 150), 6), "cream", 0.) for x in (198, 238)]
def health(s):
    P = sp([(216, 128), (246, 78), (306, 54), (364, 78), (392, 138), (380, 202), (332, 268), (270, 330), (216, 384), (162, 330), (100, 268), (52, 202), (40, 138), (68, 78), (126, 54), (186, 78)]); m = s.mask(P); s.clear(m); gx, gy = swell(m); d = np.maximum(np.clip(dark(gx, gy) + .08, 0, 1), rim(s, m, 14, .6)); hi = s.mask(sp([(82, 152), (92, 112), (124, 92), (142, 102), (112, 124), (102, 160)]), soft=3); shade(s, m, d * (1 - hi), bow(s, 216, 210, .95, 360), "red", .03); s.hem(P, BOX["red"][4], 3.4)
    L = [(104, 220), (156, 220), (180, 178), (212, 288), (242, 172), (268, 220), (328, 220)]; q = s.mask(*[rod(a, b, 8.5) for a, b in zip(L[:-1], L[1:])]) * m; fall(s, q, m, 3, 6, 4, .5, BOX["red"][4]); s.clear(q); shade(s, q, np.full_like(s.X, .10), .3, "cream", .05, length=14)
def contacts(s):
    for i, c in enumerate(("yellow", "leaf", "sky", "orange")): solid(s, box(334, 78 + i * 70, 388, 134 + i * 70, 10), c, 0., flat=2)
    flat(s, box(74, 46, 356, 396, 14), "white", .45, 1.5, .2); m = flat(s, box(56, 36, 344, 388, 18), "wine", .40, .9, .4); flat(s, box(56, 36, 92, 388, 14), "wine", .70, 1.57, .2); o = ell(220, 200, 92, 108); q = flat(s, o, "cream", .14, .6, .24); solid(s, np.vstack([sp([(146, 268), (166, 232), (220, 218), (274, 232), (294, 268), (270, 300), (220, 312), (170, 300)])]), "blue", 1.2); disc(s, 220, 170, 38, "blue")
def wallet(s):
    flat(s, tilt(box(116, 62, 330, 230, 12), -9), "leaf", .32, .3, .3); m = flat(s, tilt(box(96, 98, 340, 260, 12), 4), "sky", .30, .5, .3); mark(s, tilt(bar((112, 128), (324, 128), 9), 4), BOX["blue"][3], 0., m); P = box(34, 156, 392, 380, 30); fall(s, s.mask(P), s.A, 0, -10, 9, .6); m = flat(s, P, "brown", .42, .35, .36, edge=3.)
    q = rnd([(52, 174), (374, 174), (374, 362), (52, 362)], 20); [pen(s, q[i:i + 2] if len(q) < 60 else q[i:i + 2], "#FFD9A0", 3., .8) for i in ()]
    for a, b in (((62, 176), (362, 176)), ((62, 360), (362, 360))): [mark(s, bar((x, a[1]), (x + 13, a[1]), 2.4), "#F6C98A", 0., m, l=8) for x in range(a[0], b[0] - 10, 24)]
    t = np.vstack([ell(306, 268, 42, n=40, t0=90, t1=270.01), [(392, 226), (392, 310)]]); fall(s, s.mask(t), m, -4, 9, 7, .7); solid(s, t, "wine", .1, flat=1.6); disc(s, 308, 268, 17, "yellow")
def bank(s):
    flat(s, box(70, 178, 362, 340, 3), "blue", .66, 1.57, .1, hard=0)
    for x in (96, 176, 256, 336): solid(s, box(x - 21, 186, x + 21, 336, 5), "cream", 1.57, edge=3.); [flat(s, box(x - 28, y, x + 28, y + 15, 4), "cream", .34, 0., .3) for y in (176, 328)]
    flat(s, box(46, 344, 386, 368, 4), "gray", .30, 0., .3); flat(s, box(26, 368, 406, 396, 4), "gray", .46, 0., .3); flat(s, box(46, 152, 386, 177, 4), "cream", .32, 0., .3); m = flat(s, rnd([(216, 34), (404, 152), (28, 152)], [10, 6, 6]), "red", .44, .55, .34, edge=3.); c = rnd([(216, 72), (318, 136), (114, 136)], 5); q = flat(s, c, "cream", .22, .2, .3, m)
def shopping(s):
    h = band(np.vstack([ell(216, 200, 128, 150, n=70, t0=180, t1=360.01)]), 13); solid(s, h, "brown")
    for x, y, a in ((122, 186, 20), (306, 184, -24), (212, 158, 8), (168, 206, -14), (262, 206, 26)): L = tilt(np.vstack([ell(x, y, 50, 39, n=60), ]) + np.c_[np.where(np.abs(np.cos(np.linspace(0, 6.2832, 60, endpoint=False))) > .985, 9 * np.sign(np.cos(np.linspace(0, 6.2832, 60, endpoint=False))), 0), np.zeros(60)], a, (x, y)); fall(s, s.mask(L), s.A, 3, 5, 6, .45); solid(s, L, "yellow", R_(a) + .5)
    leaf(s, 226, 138, -38, 74); P = rnd([(44, 220), (388, 220), (350, 392), (82, 392)], [6, 6, 26, 26]); m = s.mask(P); s.clear(m); n = 5; u = (s.Y - 222) / 34; row = np.floor(u); w = (s.X - 216) / (1 - .2 * (s.Y - 220) / 172); col = np.floor(w / 43 + .5 * (row % 2)); fx = (w / 43 + .5 * (row % 2)) % 1; fy = u % 1; d = np.clip(.26 + .75 * np.maximum(np.abs(fx - .45) * 1.7 - .42, np.abs(fy - .42) * 1.7 - .46).clip(0, 1) + .22 * (s.X - 80) / 300, .06, 1); shade(s, m, d, np.where((col + row) % 2 > 0, .16, -.16), "brown", .06, width=2.3, length=26); s.hem(P, BOX["brown"][4], 3., m); r = rod((40, 222), (392, 222), 14); fall(s, s.mask(r), m, 0, 9, 6, .7); solid(s, r, "brown", 0.)
def flights(s):
    T = lambda P: tilt(P, 45, (216, 222)); flat(s, T(rnd([(196, 176), (30, 268), (30, 304), (196, 276)], [6, 12, 12, 4])), "red", .30, R_(20), .3, edge=3.); flat(s, T(rnd([(236, 176), (402, 268), (402, 304), (236, 276)], [6, 12, 12, 4])), "red", .52, R_(75), .3, edge=3.)
    [solid(s, T(rod((x, 226), (x, 262), 13)), "yellow", R_(135)) for x in (112, 320)]
    flat(s, T(rnd([(204, 352), (134, 396), (134, 420), (206, 402)], [4, 8, 8, 4])), "red", .30, R_(20), .3); flat(s, T(rnd([(228, 352), (298, 396), (298, 420), (226, 402)], [4, 8, 8, 4])), "red", .52, R_(75), .3); f = T(sp([(216, 20), (240, 52), (247, 110), (246, 250), (238, 350), (224, 424), (208, 424), (194, 350), (186, 250), (185, 110), (192, 52)])); solid(s, f, "sky", R_(135), edge=3.); mark(s, T(sp([(216, 58), (234, 72), (232, 90), (216, 84), (200, 90), (198, 72)])), BOX["blue"][2], R_(45)); solid(s, T(rod((216, 356), (216, 416), 7)), "red", R_(135))
def travel(s):
    solid(s, band(np.vstack([[(158, 122), (158, 72)], ell(176, 72, 18, n=10, t0=180, t1=270.01), ell(256, 72, 18, n=10, t0=270, t1=360.01), [(274, 72), (274, 122)]]), 11), "brown"); P = box(32, 112, 400, 376, 34); m = flat(s, P, "orange", .34, .6, .42, edge=3.); [pen(s, [(40, y), (392, y)], BOX["orange"][3], 3.4, .8) for y in (166,)]
    for x in (112, 320): b = box(x - 21, 108, x + 21, 380, 6); fall(s, s.mask(b), m, 6, 3, 6, .6); solid(s, b, "brown", 1.57, flat=1.5); ring(s, x, 234, 27, 14, "yellow")
    for x, y, c in ((216, 220, "teal"), (228, 310, "blue")): solid(s, ell(x, y, 40, 27, 14 if c == "blue" else -10), c, .3, flat=2)
    [solid(s, box(x - 16, 372, x + 16, 392, 6), "brown", 0.) for x in (72, 360)]
def car(s):
    P = sp([(30, 284), (32, 236), (62, 208), (112, 196), (142, 142), (184, 112), (250, 108), (296, 134), (330, 194), (380, 214), (404, 248), (404, 292), (380, 312), (60, 312)]); solid(s, P, "red", .25, edge=3.2); g = "sky"
    for z in (sp([(134, 194), (154, 154), (186, 134), (212, 132), (212, 196)], 8), sp([(230, 132), (256, 132), (284, 152), (302, 196), (230, 196)], 8)): q = s.mask(z); s.clear(q); shade(s, q, np.clip(.14 + .4 * ((s.X + s.Y - 300) % 90 > 58), 0, 1), -.9, g, .05, length=34); s.hem(z, BOX["blue"][3], 3.)
    pen(s, sp([(221, 130), (221, 220), (218, 304)], closed=False), BOX["red"][4], 3.); pen(s, sp([(40, 246), (150, 232), (280, 232), (394, 250)], closed=False), BOX["red"][4], 3.); solid(s, rod((240, 224), (262, 224), 5), "gray", 0.); disc(s, 386, 246, 15, "yellow"); solid(s, rod((26, 298), (406, 298), 10), "gray", 0.)
    for x in (112, 322): disc(s, x, 312, 50, "black"); disc(s, x, 312, 27, "white"); disc(s, x, 312, 10, "red")
def train(s):
    solid(s, rnd([(330, 188), (346, 188), (372, 70), (304, 70)], 6), "black", 1.57); solid(s, box(296, 56, 380, 82, 10), "yellow", 0.); solid(s, np.vstack([ell(248, 162, 30, 38, n=30, t0=180, t1=360.01)]), "yellow", 1.); P = box(120, 150, 392, 272, 30); solid(s, P, "leaf", 0., edge=3.); [solid(s, box(x, 146, x + 16, 276, 4), "yellow", 1.57) for x in (212, 292)]
    m = flat(s, box(44, 84, 186, 284, 8), "red", .36, 1.2, .3, edge=3.); w = box(76, 116, 156, 186, 8); q = s.mask(w); s.clear(q); shade(s, q, np.clip(.16 + .4 * ((s.X + s.Y - 210) > 60), 0, 1), -.9, "sky", .05, length=30); s.hem(w, BOX["red"][4], 3.); solid(s, box(28, 62, 204, 92, 12), "black", 0.); solid(s, box(36, 270, 400, 304, 8), "red", 0.); flat(s, rnd([(388, 290), (420, 352), (352, 352), (352, 290)], 6), "gray", .5, 1.2, .2)
    for x, r in ((98, 54), (222, 40), (314, 40)): y = 392 - r; ring(s, x, y, r, r * .62, "black"); q = ell(x, y, r * .62); f = s.mask(q); s.clear(f); shade(s, f, np.full_like(s.X, .5), .7, "red", .05); [solid(s, bar((x - r * .6 * math.cos(R_(a)), y - r * .6 * math.sin(R_(a))), (x + r * .6 * math.cos(R_(a)), y + r * .6 * math.sin(R_(a))), 4), "yellow", R_(a), edge=1.4) for a in (0, 60, 120)]; disc(s, x, y, r * .2, "yellow")
    solid(s, rod((98, 338), (314, 352), 7), "gray", 0.)
def fitness(s):
    so = sp([(22, 320), (30, 300), (120, 306), (230, 316), (330, 306), (404, 298), (414, 322), (398, 350), (320, 360), (200, 358), (60, 362), (28, 350)]); up = sp([(34, 306), (40, 246), (30, 172), (52, 142), (84, 162), (124, 162), (150, 128), (178, 124), (214, 182), (268, 226), (346, 246), (398, 272), (408, 306), (330, 316), (230, 324), (120, 316)]); solid(s, up, "blue", .45, edge=5., add=.16); solid(s, sp([(288, 236), (350, 246), (398, 272), (410, 308), (330, 318), (296, 292)]), "orange", .6); solid(s, sp([(34, 306), (40, 246), (34, 196), (70, 214), (96, 262), (100, 316)]), "orange", 1.3); solid(s, so, "cream", 0., edge=5., add=.04, base=.5)
    disc(s, 176, 262, 27, "cream")
    for i in range(4): x, y = 156 + i * 27, 158 + i * 23; solid(s, rod((x, y + 14), (x + 34, y - 12), 6), "cream", -.6)
    [pen(s, [(x, 336), (x + 12, 358)], BOX["cream"][4], 3.) for x in range(60, 390, 34)]
def news(s):
    T = lambda P: tilt(P, -5); flat(s, T(rnd([(62, 96), (398, 96), (398, 388), (62, 388)], 8)), "gray", .42, .1, .2); m = flat(s, T(rnd([(38, 58), (378, 58), (378, 372), (38, 372)], 8)), "cream", .28, .5, .24, edge=3.8, base=.6); ink = BOX["blue"][3]
    flat(s, T(box(60, 78, 356, 128, 4)), "red", .5, 0., .1, m); [mark(s, T(bar((x, 103), (x + l, 103), 8)), "#FFF6E0", 0., m) for x, l in ()]
    for x, l in ((78, 62), (154, 34), (202, 86), (302, 36)): q = T(box(x, 92, x + l, 114, 3)); w = s.mask(q); s.clear(w); shade(s, w, np.full_like(s.X, .14), .3, "cream", .06, length=18)
    p = T(box(60, 148, 204, 268, 4)); q = flat(s, p, "sky", .30, .2, -.3); disc(s, *T([(166, 182)])[0], 16, "yellow"); flat(s, T(sp([(54, 236), (100, 206), (140, 232), (176, 216), (212, 238), (212, 276), (54, 276)])), "leaf", .4, -.3, .3, q)
    [pen(s, T([(226, y), (354 - (i % 3 == 2) * 40, y)]), ink, 5., .75) for i, y in enumerate((158, 180, 202, 224, 246, 268))]; [pen(s, T([(x, y), (x + 136 - (i == 2) * 46, y)]), ink, 5., .75) for x in (62, 220) for i, y in enumerate((296, 318, 340))]
def books(s):
    def book(P, c, b, a): m = flat(s, P, c, .34, a, .1, hard=0, edge=0); q = np.asarray(P, float); u = q[len(q) // 2] * 0; solid(s, P, c, a, flat=1.2, edge=3.); return m
    for x0, x1, y, c in ((74, 154, 76, "red"), (156, 252, 44, "teal")):
        P = box(x0, y, x1, 386, 12); m = s.mask(P); solid(s, P, c, 1.57, flat=.8, edge=3.); [mark(s, box(x0 + 2, z, x1 - 2, z + 11, 1), BOX["yellow"][0 if c == "red" else 1], 0., m, l=16) for z in (y + 34, y + 58, 340)]; solid(s, ell((x0 + x1) / 2, 214, 17, 26), "yellow", 1.)
    T = lambda P: tilt(P, -15, (262, 386)); P = T(box(266, 92, 354, 386, 12)); fall(s, s.mask(P), s.A, -7, 2, 7, .5); m = s.mask(P); solid(s, P, "yellow", R_(73), flat=.8, edge=3.); [mark(s, T(box(268, z, 352, z + 12, 1)), BOX["blue"][1], R_(-17), m, l=16) for z in (126, 152, 338)]; solid(s, T(ell(310, 238, 17, 28)), "blue", 1.)
def recorder(s):
    solid(s, sp([(112, 392), (120, 366), (180, 354), (216, 350), (252, 354), (312, 366), (320, 392), (216, 400)]), "black", 0.); solid(s, rod((216, 300), (216, 362), 11), "gray", 1.57); solid(s, band(np.vstack([[(108, 170)], ell(216, 212, 108, 104, n=50, t0=180, t1=0)[:], [(324, 170)]]), 11), "gray")
    P = box(140, 30, 292, 284, 76); m = s.mask(P); s.clear(m); gx, gy = swell(m); mesh = np.maximum(np.sin((s.X + s.Y) / 4.3), np.sin((s.X - s.Y) / 4.3)); up = s.Y < 168; shade(s, m, np.clip(dark(gx, gy) + .12 * mesh * up, 0, 1), np.where(up, .78, 1.57), "red", .05, length=36); q = s.mask(box(130, 162, 302, 184, 4)) * m; s.clear(q); shade(s, q, np.clip(dark(gx, gy), 0, 1), 0., "yellow", .05); s.hem(P, BOX["red"][4], 3.2, m); [pen(s, [(166, y), (234, y)], "#7E0C2A", 4., .8, m) for y in (72, 96, 120, 144)]; disc(s, 216, 226, 13, "yellow")
def podcasts(s):
    solid(s, band(np.vstack([[(66, 292)], ell(216, 208, 150, 158, n=80, t0=180, t1=360.01), [(366, 292)]]), 17), "violet", edge=3.); solid(s, band(ell(216, 208, 150, 158, n=60, t0=222, t1=318.01), 24), "brown", .1)
    for z in (-1, 1): x = 216 + z * 142; solid(s, ell(x - z * 24, 300, 30, 74), "brown", 1.57); solid(s, ell(x + z * 10, 300, 42, 84), "violet", 1.4, edge=3.); solid(s, ell(x + z * 18, 300, 20, 42), "yellow", 1.4)
def radio(s):
    solid(s, rod((306, 128), (372, 36), 5), "gray", -.95); disc(s, 372, 36, 11, "red"); P = np.vstack([ell(216, 226, 180, 126, n=60, t0=180, t1=360.01), box(36, 210, 396, 366, 20)[:20]]); m = solid(s, P, "leaf", .2, flat=.9, edge=3.); g_ = ell(148, 244, 82); q = s.mask(g_); s.clear(q); shade(s, q, np.clip(.30 + .55 * (np.sin((s.Y - 244) / 3.4) > .35), 0, 1), 0., "cream", .05, width=2.2); s.hem(g_, BOX["leaf"][4], 3.4)
    d = box(254, 168, 366, 232, 12); q = s.mask(d); s.clear(q); shade(s, q, np.clip(.12 + (s.Y - 168) / 300, 0, 1), 0., "yellow", .05); s.hem(d, BOX["leaf"][4], 3.); [pen(s, [(x, 184), (x, 200 + 8 * (i % 2))], BOX["brown"][3], 3.) for i, x in enumerate(range(270, 356, 14))]; pen(s, [(318, 176), (318, 226)], BOX["red"][1], 5.); [disc(s, x, 288, 24, "brown") for x in (282, 342)]; [solid(s, box(x - 20, 362, x + 20, 384, 6), "brown", 0.) for x in (96, 336)]
def tv(s):
    [solid(s, rod((216, 124), (216 + z * 74, 34), 5), "gray", 1.) for z in (-1, 1)]; [disc(s, 216 + z * 74, 34, 11, "red") for z in (-1, 1)]; [solid(s, rnd([(x - 14, 344), (x + 14, 344), (x + z * 16 + 7, 402), (x + z * 16 - 7, 402)], 5), "brown", 1.5) for x, z in ((92, -1), (340, 1))]; P = box(28, 112, 404, 356, 34); m = flat(s, P, "brown", .40, .1, .36, edge=3.2)
    g_ = sp([(56, 146), (170, 136), (290, 146), (300, 234), (290, 322), (170, 332), (56, 322), (46, 234)]); q = s.mask(g_); s.clear(q); shade(s, q, np.maximum(np.clip(.24 + ((s.X - 60) + (s.Y - 140)) / 900 - .3 * np.exp(-((s.X + .8 * s.Y - 250) / 26) ** 2), 0, 1), rim(s, q, 16, .72)), .8, "teal", .06, length=50); s.hem(g_, BOX["brown"][3], 4.); disc(s, 350, 178, 25, "yellow"); disc(s, 350, 242, 25, "yellow"); [pen(s, [(328, y), (372, y)], BOX["brown"][3], 5.) for y in (290, 306, 322)]
def translate(s):
    a = rnd([(34, 46), (268, 46), (268, 236), (150, 236), (98, 290), (98, 236), (34, 236)], [18, 18, 18, 8, 4, 8, 18]); b = rnd([(172, 172), (400, 172), (400, 352), (338, 352), (338, 402), (288, 352), (172, 352)], [18, 18, 18, 8, 4, 8, 18]); ma = flat(s, a, "blue", .42, .8, .3, edge=3.); W_ = lambda P, on: (lambda q: (s.clear(q), shade(s, q, np.full_like(s.X, .10), .8, "white", .05, length=16)))(s.mask(P) * on)
    A_ = [bar((92, 202), (134, 84), 11), bar((134, 84), (176, 202), 11), bar((108, 164), (160, 164), 9)]; W_(A_[0], ma); W_(A_[1], ma); W_(A_[2], ma); fall(s, s.mask(b), ma, -5, -4, 8, .6); mb = flat(s, b, "orange", .40, .8, .34, edge=3.)
    for z in (bar((286, 194), (286, 216), 9), bar((222, 230), (350, 230), 9), band(sp([(322, 236), (290, 292), (222, 328)], closed=False), 9), band(sp([(250, 236), (282, 292), (350, 328)], closed=False), 9)): W_(z, mb)
def school(s):
    solid(s, band(np.vstack([[(160, 92), (160, 60)], ell(216, 60, 56, 30, n=24, t0=180, t1=360.01), [(272, 92)]]), 10), "brown"); [solid(s, box(x, 214, x + 46, 372, 18), "coral", 1.57) for x in (22, 364)]; P = box(50, 90, 382, 390, 34); m = flat(s, P, "coral", .42, 1.3, .3, edge=3.); f = rnd([(44, 88), (388, 88), (396, 250), (330, 284), (102, 284), (36, 250)], [30, 30, 30, 30, 30, 30]); fall(s, s.mask(f), m, 2, 12, 8, .7); flat(s, f, "coral", .30, .35, .36, edge=3.)
    for x in (130, 302): b = box(x - 17, 170, x + 17, 336, 8); fall(s, s.mask(b), s.A, 5, 3, 5, .5); solid(s, b, "brown", 1.57, flat=1.4); q = box(x - 27, 266, x + 27, 312, 8); w = s.mask(q, cut=[box(x - 14, 279, x + 14, 299, 3)]); s.clear(w); shade(s, w, np.clip(.2 + (s.Y - 262) / 90, 0, 1), 0., "yellow", .05, length=16); s.hem(q, BOX["yellow"][4], 2.6, w)
def drawing(s):
    for i, (a, b, c) in enumerate((((58, 66), (186, 330), "blue"), ((374, 66), (246, 330), "yellow"), ((216, 26), (216, 346), "red"))): pencil(s, np.array(a, float), np.array(b, float), 29, c, s.A, 62)
    for x0, x1, y, c in ((60, 168, 384, "blue"), (264, 372, 384, "yellow"), (162, 270, 392, "red")): t = np.linspace(0, 1, 40); pen(s, np.c_[x0 + (x1 - x0) * t, y + 9 * np.sin(t * 15)], BOX[c][1], 9., .95)
def recipes(s):
    solid(s, rod((262, 214), (356, 50), 11), "brown", -1.05); solid(s, ell(366, 44, 32, 24, -60), "brown", -1.05); top = ell(204, 200, 176, 46); q = s.mask(top); s.clear(q); shade(s, q, np.clip(.55 - (s.Y - 160) / 200, 0, 1), 0., "blue", .05); d = sp([(54, 208), (90, 178), (150, 184), (200, 168), (262, 184), (316, 178), (352, 206), (290, 232), (204, 240), (110, 230)]); solid(s, d, "yellow", .2)
    solid(s, rod((248, 214), (274, 192), 11), "brown", -1.05, edge=1.4); P = np.vstack([ell(204, 200, 176, 46, n=50, t0=180, t1=0), sp([(380, 200), (372, 270), (330, 340), (276, 378), (204, 386), (132, 378), (78, 340), (36, 270), (28, 200)], closed=False)]); m = s.mask(P); fall(s, m, s.A, 0, -5, 5, .5); solid(s, P, "blue", 0., edge=3.)
    for i in range(7): x = 204 + 150 * math.sin((i - 3) * .42); disc(s, x, 292 - 16 * abs(math.sin((i - 3) * .42)) * 1.2, 12 - abs(i - 3), "cream")
def coffee(s):
    solid(s, ell(194, 356, 178, 38), "blue", 0., edge=3.); solid(s, ell(194, 348, 112, 20), "blue", 0., edge=1.6); ring_ = band(np.vstack([ell(316, 232, 56, 54, n=50, t0=-100, t1=112)]), 15); solid(s, ring_, "sky"); P = sp([(56, 160), (62, 226), (88, 296), (132, 340), (194, 348), (256, 340), (300, 296), (326, 226), (332, 160), (194, 140)]); solid(s, P, "sky", 1.45, edge=3., add=.10); t = ell(194, 160, 139, 38); m = s.mask(t); s.clear(m); shade(s, m, np.full_like(s.X, .12), 0., "sky", .05); s.hem(t, BOX["sky"][4], 3.); solid(s, ell(194, 164, 120, 28), "brown", 0., add=.22)
    for x in (150, 214): solid(s, band(sp([(x, 124), (x - 15, 96), (x + 13, 68), (x - 2, 34)], closed=False), 7), "gray", 1.57)
    for x, y, a in ((366, 368, 30), (396, 342, -40)): solid(s, ell(x, y, 23, 16, a), "brown", R_(a)); pen(s, tilt(sp([(x - 18, y), (x, y - 4), (x + 18, y + 1)], closed=False), a, (x, y)), "#3B1C1C", 3.4)
def tickets(s):
    def one(a, o, c, c2, d):
        cut_ = [ell(38, y, 14, n=20) for y in (0,)]; T = lambda P: tilt(np.asarray(P, float) + np.array(o) - 216, a, o); P = np.vstack([[(44, 132), (388, 132)], ell(388, 216, 26, n=24, t0=270, t1=90), [(388, 300), (44, 300)], ell(44, 216, 26, n=24, t0=90, t1=-90)]); fall(s, s.mask(T(P)), s.A, 6, 9, 8, .6); m = flat(s, T(P), c, d, .5, .34, edge=3.); [mark(s, T(bar((296, y), (296, y + 11), 3.2)), BOX[c2][0], 1.57, m, l=9) for y in range(142, 292, 22)]; q = T(rnd([(92, 162), (270, 162), (270, 270), (92, 270)], 8)); w = flat(s, q, c2, .22, .3, .2, m); return T, m
    one(17, (222, 176), "leaf", "yellow", .40); T, m = one(-9, (212, 262), "orange", "cream", .38); st = [(181 + (34 if i % 2 == 0 else 15) * math.sin(i * math.pi / 5), 216 - (34 if i % 2 == 0 else 15) * math.cos(i * math.pi / 5)) for i in range(10)]; solid(s, T(st), "red", .6)
def flashlight(s):
    T = lambda P: tilt(P, 38, (216, 216)) + [6, 4]; beam = T(rnd([(132, 158), (150, 274), (36, 318), (36, 114)][::-1], [30, 30, 8, 8])); m = s.mask(beam); s.clear(m); u = T([(140, 216)])[0]; far = np.clip(np.hypot(s.X - u[0], s.Y - u[1]) / 160, 0, 1); shade(s, m, np.clip(.46 - .26 * far, 0, 1), R_(38), "yellow", .04, base=.6); s.hem(beam, BOX["yellow"][1], 3.4)
    h = T(rnd([(128, 146), (160, 140), (230, 176), (230, 256), (160, 292), (128, 286)], 10)); solid(s, h, "red", R_(38), edge=3.); solid(s, T(box(222, 172, 414, 260, 16)), "red", R_(38), edge=3.); [solid(s, T(box(x, 168, x + 15, 264, 5)), "gray", R_(128)) for x in (232, 384)]; solid(s, T(box(284, 186, 336, 212, 12)), "yellow", R_(38)); solid(s, T(ell(134, 216, 17, 74)), "cream", R_(128))
def compass(s):
    ring(s, 216, 48, 32, 17, "gold"); solid(s, box(200, 66, 232, 92, 6), "gold", 1.57); disc(s, 216, 242, 164, "gold", edge=3.2, add=.12); f = ell(216, 242, 128); m = s.mask(f); s.clear(m); shade(s, m, np.clip(.16 + .42 * ease((70 - (s.X - 120) - (s.Y - 146)) / 70) + .18 * ease((s.X + s.Y - 520) / 100), 0, 1), .75, "cream", .05, base=.5); s.hem(f, BOX["gold"][4], 3.4)
    for i in range(16): a = R_(i * 22.5); u = np.array([math.sin(a), -math.cos(a)]); c = np.array([216, 242]); mark(s, bar(c + u * (94 if i % 4 == 0 else 104), c + u * 114, 5 if i % 4 == 0 else 2.6), BOX["brown"][3], a, l=10)
    c = np.array([216., 242.]); u = np.array([math.sin(R_(36)), -math.cos(R_(36))]); v = np.array([-u[1], u[0]])
    for z, col in ((1, "red"), (-1, "blue")): t = c + u * z * 98; fall(s, s.mask([c - v * 24, t, c + v * 24]), m, 5, 7, 6, .5); flat(s, [c - v * 24, t, c], col, .28, R_(-54), .1, edge=1.6); flat(s, [c, t, c + v * 24], col, .62, R_(-54), .1, edge=1.6)
    disc(s, 216, 242, 13, "yellow")
def scanner(s):
    P = rnd([(98, 62), (276, 62), (334, 120), (334, 370), (98, 370)], [10, 6, 6, 10, 10]); m = flat(s, P, "cream", .24, .7, .24, edge=4., base=.55); c = rnd([(276, 62), (334, 120), (276, 120)], [2, 2, 8]); fall(s, s.mask(c), m, 3, 6, 5, .6); flat(s, c, "cream", .50, .3, .2); [pen(s, [(128, y), (304 - d, y)], BOX["blue"][2], 7., .8) for y, d in ((146, 40), (176, 0), (268, 0), (298, 24), (328, 80))]; q = s.mask(box(128, 92, 232, 118, 4)); s.clear(q); shade(s, q, np.full_like(s.X, .4), .3, "blue", .05)
    for x, y, u, v in ((36, 36, 1, 1), (396, 36, -1, 1), (396, 396, -1, -1), (36, 396, 1, -1)): solid(s, band(np.vstack([[(x, y + v * 74)], np.linspace((x, y + v * 26), (x, y + v * 22), 3), [(x + u * 7, y + v * 7)], np.linspace((x + u * 22, y), (x + u * 26, y), 3), [(x + u * 74, y)]]), 12), "teal", .7)
    r = rod((34, 222), (398, 222), 11); g_ = s.mask(r); fall(s, g_, m, 0, 8, 8, .5, BOX["red"][1]); solid(s, r, "red", 0., edge=2.6)
def key(s, o, a, c, l=1.):
    T = lambda P: tilt(np.asarray(P, float) * [l, l] + np.array(o), a, o); st = T(rnd([(-13, 40), (13, 40), (13, 296), (-13, 296)], 8)); [solid(s, T(rnd(z, 5)), c, R_(a)) for z in ([(6, 212), (62, 212), (62, 240), (6, 240)], [(6, 258), (74, 258), (74, 290), (48, 290), (48, 280), (6, 280)])]; solid(s, st, c, R_(a + 90)); solid(s, T(rnd([(-22, 54), (22, 54), (22, 70), (-22, 70)], 6)), c, R_(a))
    P, h = T(ell(0, 0, 66, 60)), T(ell(0, -4, 34, 29)); m = s.mask(P, cut=[h]); s.clear(m); u = T([(0, 0)])[0]; q = np.arctan2(s.Y - u[1], s.X - u[0]); shade(s, m, np.clip(.52 - .32 * np.cos(q + 2.28), .24, 1), q + 1.57, c, .05, length=26); s.hem(P, BOX[c][4], 3., m); s.hem(h, BOX[c][4], 2.4, m)
def passwords(s): key(s, (272, 104), 38, "gray"); key(s, (146, 106), -38, "yellow")
def security(s):
    P = np.vstack([[(112, 226)], ell(216, 148, 104, 112, n=60, t0=180, t1=360.01), [(320, 226)]]); solid(s, band(P, 23), "gray", edge=3.); solid(s, box(56, 190, 376, 396, 34), "blue", .35, flat=1.6, edge=3.2); r = ell(216, 292, 56); solid(s, r, "yellow", .7); k = np.vstack([ell(216, 280, 17, n=40, t0=125, t1=415), [(232, 324), (200, 324)]]); q = s.mask(k); s.clear(q); shade(s, q, np.full_like(s.X, .85), 1.57, "brown", .05); s.hem(k, BOX["brown"][4], 2.4)
def assistant(s):
    solid(s, rod((216, 92), (216, 48), 7), "gray", 1.57); disc(s, 216, 38, 22, "red"); [solid(s, box(x, 142, x + 34, 210, 12), "yellow", 1.57) for x in (44, 354)]; [solid(s, rod((216 + z * 104, 314), (216 + z * 150, 352), 16), "yellow", .6) for z in (-1, 1)]; solid(s, rnd([(136, 268), (296, 268), (322, 398), (110, 398)], 24), "teal", 1.4, edge=3.); solid(s, box(192, 246, 240, 280, 6), "gray", 0.); P = box(70, 86, 362, 262, 46); m = solid(s, P, "teal", .3, flat=1.4, edge=3.2)
    g_ = box(102, 116, 330, 230, 34); q = s.mask(g_); s.clear(q); shade(s, q, np.clip(.72 + ((s.X - 102) + (s.Y - 116)) / 1400, 0, 1), .8, "blue", .04); s.hem(g_, BOX["blue"][4], 3.); [disc(s, x, 164, 20, "yellow") for x in (164, 268)]; solid(s, band(sp([(186, 200), (216, 210), (246, 200)], closed=False), 5), "yellow", 0., edge=1.6); disc(s, 216, 336, 24, "red")
def search(s):
    a, b = np.array([268., 268.]), np.array([384., 384.]); solid(s, bar(a - 8, a + 26, 15), "gray", .78); solid(s, rod(a + 28, b, 26), "red", .78, edge=3.2); P = ell(168, 166, 104); m = s.mask(P); s.clear(m); shade(s, m, np.clip(.24 + .30 * ease((s.X + s.Y - 300) / 170) + .30 * ease((60 - (s.X - 80) - (s.Y - 78)) / 70), 0, 1), poles(s, 168, 166, 104, 104), "sky", .04, base=.85); ring(s, 168, 166, 136, 102, "gold"); hi = s.mask(band(ell(168, 166, 78, t0=186, t1=258.01), 7), soft=2); s.C += (np.array([1, 1, 1], F4) - s.C) * (.7 * hi)[..., None]
def downloads(s):
    P = rnd([(28, 268), (92, 268), (116, 318), (316, 318), (340, 268), (404, 268), (404, 394), (28, 394)], [14, 10, 10, 10, 10, 14, 26, 26]); solid(s, P, "blue", .2, flat=1.4, edge=3.2); a = rnd([(172, 38), (260, 38), (260, 156), (330, 156), (216, 288), (102, 156), (172, 156)], [12, 12, 6, 14, 14, 14, 6]); fall(s, s.mask(a), s.A, 5, 9, 8, .5); solid(s, a, "leaf", 1.35, flat=1.5, edge=3.2)
def cloud(s):
    P = sp([(66, 336), (24, 288), (38, 226), (94, 202), (108, 132), (172, 86), (246, 100), (284, 152), (344, 158), (376, 206), (404, 250), (398, 310), (354, 342), (210, 346)], 14); m = s.mask(P); s.clear(m); gx, gy = swell(m); puff = np.maximum.reduce([np.exp(-(((s.X - x) / r) ** 2 + ((s.Y - y) / r) ** 2) ** 2) for x, y, r in ((176, 154, 74), (92, 250, 58), (318, 222, 66), (210, 262, 80))]); d = np.clip(dark(gx, gy, 1.1) * .72 + .36 - .24 * puff + .22 * ease((s.Y - 262) / 80), .18, 1); shade(s, m, np.maximum(d, rim(s, m, 13, .55)), bow(s, 210, 380, 0., 300), "sky", .05, base=.5); s.hem(P, BOX["sky"][4], 3.6)
def home(s):
    solid(s, rod((362, 300), (362, 384), 11), "brown", 1.57); solid(s, sp([(362, 158), (404, 196), (412, 252), (390, 304), (344, 312), (314, 280), (312, 226), (330, 180)]), "leaf", .8); solid(s, box(228, 56, 268, 150, 4), "brown", 0.); m = flat(s, box(62, 190, 302, 392, 5), "cream", .30, 1.3, .3, edge=3.6, base=.5); roof = rnd([(182, 46), (338, 210), (320, 232), (44, 232), (26, 210)], [16, 12, 8, 8, 12]); fall(s, s.mask(roof), m, 3, 12, 8, .7); solid(s, roof, "red", .85, flat=1.8, edge=3.2)
    d = np.vstack([ell(130, 306, 32, 36, n=30, t0=180, t1=360.01), [(162, 394), (98, 394)]]); solid(s, d, "blue", 1.57, flat=1.4); disc(s, 150, 342, 6, "yellow"); w = box(202, 270, 272, 340, 5); q = s.mask(w); s.clear(q); shade(s, q, np.clip(.14 + .3 * ((s.X + s.Y - 540) > 0), 0, 1), -.9, "yellow", .05); s.hem(w, BOX["brown"][4], 4.4); solid(s, bar((237, 270), (237, 340), 4), "brown", 1.57); solid(s, bar((202, 305), (272, 305), 4), "brown", 0.); disc(s, 182, 162, 21, "yellow")
def peg(s, x, y0, y1, w, r, c, c2): solid(s, sp([(x - w * .62, y0 + r * 1.75), (x + w * .62, y0 + r * 1.75), (x + w * .98, (y0 + y1) / 2 + 30), (x + w, y1 - 18), (x + w * .8, y1), (x - w * .8, y1), (x - w, y1 - 18), (x - w * .98, (y0 + y1) / 2 + 30)]), c, 1.45, edge=3.2); solid(s, ell(x, y0 + r, r), c2, .7, edge=3.)
def people(s): peg(s, 144, 34, 394, 86, 62, "blue", "orange"); fall(s, s.mask(ell(300, 300, 88, 110)), s.A, -8, 0, 8, .5); peg(s, 306, 146, 394, 72, 51, "red", "orange")
def plants(s):
    solid(s, band(sp([(214, 270), (222, 210), (212, 140)], closed=False), 9), "leaf", 1.5); leaf(s, 216, 218, -28, 178, .30); leaf(s, 218, 196, -152, 184, .32); leaf(s, 213, 150, -84, 122, .24); solid(s, rnd([(106, 292), (326, 292), (296, 400), (136, 400)], [4, 4, 16, 16]), "orange", 1.4, edge=3.); r = box(88, 248, 344, 302, 12); fall(s, s.mask(r), s.A, 0, 9, 6, .5); solid(s, r, "orange", 0., edge=3.)
def sleep(s):
    o, h = ell(192, 206, 172, n=240), ell(266, 146, 146, n=240); a = o[np.hypot(o[:, 0] - 266, o[:, 1] - 146) > 146]; k = np.argmax(np.linalg.norm(np.diff(a, axis=0, append=a[:1]), axis=1)) + 1; a = np.roll(a, -k, 0); b = h[np.hypot(h[:, 0] - 192, h[:, 1] - 206) < 172]; k = np.argmax(np.linalg.norm(np.diff(b, axis=0, append=b[:1]), axis=1)) + 1; b = np.roll(b, -k, 0)[::-1]; solid(s, np.vstack([a, b]), "yellow", .6, edge=3.4)
    P = sp([(210, 382), (184, 352), (196, 316), (232, 306), (248, 264), (294, 248), (334, 270), (348, 302), (386, 306), (406, 338), (394, 374), (356, 388), (276, 388)], 12) + [8, -26]; fall(s, s.mask(P), s.A, -6, -3, 8, .6); solid(s, P, "sky", .1, edge=3.4, add=.08)
def calm(s):
    leaf(s, 336, 330, -62, 128, .28); leaf(s, 340, 338, -22, 82, .30)
    for P, c, a in (([(44, 344), (62, 306), (140, 288), (236, 286), (330, 298), (374, 336), (360, 380), (280, 396), (140, 396), (64, 384)], "gray", .1), ([(84, 252), (108, 216), (180, 202), (262, 208), (322, 236), (326, 272), (280, 296), (170, 300), (104, 288)], "coral", .1), ([(122, 174), (140, 142), (200, 128), (262, 138), (290, 168), (280, 200), (220, 214), (150, 208)], "teal", .1), ([(160, 102), (174, 68), (214, 52), (252, 68), (264, 102), (244, 132), (200, 138), (170, 128)], "yellow", .2)): z = sp(P); fall(s, s.mask(z), s.A, 3, 9, 7, .7); solid(s, z, c, a, edge=3.2)
def sports(s):
    P = ell(216, 216, 180); m = s.mask(P); s.clear(m); gx, gy = swell(m); d = np.maximum(np.clip(dark(gx, gy) + .06, 0, 1), rim(s, m, 14, .6)); shade(s, m, d, poles(s, 216, 216, 180, 180) + .4, "orange", .04); T = lambda P: tilt(P, -24); C_ = BOX["brown"][3]
    for z in (sp([(36, 216), (120, 236), (216, 242), (312, 236), (396, 216)], closed=False), sp([(216, 36), (236, 120), (242, 216), (236, 312), (216, 396)], closed=False), sp([(92, 76), (140, 140), (154, 216), (140, 292), (92, 356)], closed=False), sp([(340, 76), (304, 140), (318, 216), (304, 292), (340, 356)], closed=False)): q = s.mask(band(T(z), 5.4)) * m; s.hatch(q, .95 * q, C_, .5, 2.4, 14, 5.); s.hatch(q, .7 * q, BOX["brown"][4], 1.2, 2., 10, 3.)
    s.hem(P, BOX["orange"][4], 3.2)
def work(s):
    solid(s, band(np.vstack([[(148, 130)], ell(170, 78, 22, n=12, t0=180, t1=270.01), ell(262, 78, 22, n=12, t0=270, t1=360.01), [(284, 130)]]), 12), "black"); m = flat(s, box(34, 122, 398, 384, 30), "blue", .50, .25, .3, edge=3.2); f = rnd([(34, 122), (398, 122), (398, 236), (234, 274), (198, 274), (34, 236)], [30, 30, 10, 14, 14, 10]); fall(s, s.mask(f), m, 1, 10, 8, .7); flat(s, f, "blue", .28, .1, .36, edge=3.2); q = box(182, 238, 250, 308, 12); fall(s, s.mask(q), m, 4, 7, 6, .6); solid(s, q, "yellow", 0., flat=1.4, edge=3.); disc(s, 216, 270, 9, "brown"); [solid(s, box(x - 14, 134, x + 14, 152, 4), "yellow", 0.) for x in (148, 284)]
def gifts(s):
    m = flat(s, box(62, 214, 370, 396, 12), "violet", .46, 1.3, .32, edge=3.2); l = box(40, 150, 392, 226, 12); fall(s, s.mask(l), m, 0, 11, 7, .7); flat(s, l, "violet", .28, .1, .34, edge=3.2); solid(s, box(190, 150, 242, 396, 3), "yellow", 1.57, flat=1.4)
    for z in (-1, 1): M_ = lambda P: np.array([(216 + z * (x - 216), y) for x, y in P], float); solid(s, sp(M_([(224, 140), (262, 82), (314, 40), (362, 46), (372, 92), (336, 132), (276, 150)])), "yellow", z * -.6, edge=3.); h = sp(M_([(256, 128), (290, 92), (322, 74), (342, 84), (330, 108), (296, 128)])); q = s.mask(h); s.clear(q); shade(s, q, np.full_like(s.X, .80), z * -.6, "orange", .05, length=24); s.hem(h, BOX["yellow"][4], 2.4)
    solid(s, box(186, 104, 246, 158, 18), "yellow", .3, edge=3.)
def tasks(s):
    P = box(60, 54, 372, 398, 24); solid(s, P, "brown", 1.4, flat=2, edge=3.2); m = flat(s, box(88, 88, 344, 372, 6), "cream", .20, .7, .24, edge=3., base=.5); solid(s, rnd([(136, 60), (172, 60), (182, 26), (250, 26), (260, 60), (296, 60), (296, 106), (136, 106)], [8, 6, 14, 14, 6, 8, 8, 8]), "gray", .1, edge=3.); disc(s, 216, 52, 10, "yellow")
    for i, y in enumerate((158, 232, 306)):
        q = box(110, y - 24, 158, y + 24, 7); w = s.mask(q); flat(s, q, "leaf" if i < 2 else "white", .5 if i < 2 else .3, .8, .2, edge=3.)
        if i < 2: z = s.mask(band(np.array([(121., y), (131., y + 12.), (149., y - 12.)]), 5)); s.clear(z); shade(s, z, np.full_like(s.X, .06), .5, "cream", .05)
        pen(s, [(180, y), (318 - 30 * (i == 1), y)], BOX["blue"][2], 9., .85)
def meetings(s):
    b = rnd([(96, 28), (336, 28), (336, 148), (238, 148), (216, 180), (194, 148), (96, 148)], [26, 26, 26, 8, 4, 8, 26]); flat(s, b, "yellow", .26, .8, .34, edge=3.4); [disc(s, x, 88, 14, "red") for x in (160, 216, 272)]
    for x, c in ((98, "teal"), (334, "red")): solid(s, sp([(x - 78, 396), (x - 74, 326), (x - 42, 284), (x, 276), (x + 42, 284), (x + 74, 326), (x + 78, 396), (x, 400)]), c, 1.45, edge=3.2); solid(s, ell(x, 224, 45, 49), "brown" if c == "teal" else "orange", .7, edge=3.)


has = dict(phone=phone, messages=messages, camera=camera, calendar=calendar, music=violin, pets=cat, food=cherries,
           mail=mail, photos=photos, maps=maps, clock=clock, video=video, browser=browser, files=files, weather=weather, settings=settings, store=store, notes=notes, calculator=calculator, games=games, health=health, contacts=contacts,
           wallet=wallet, bank=bank, shopping=shopping, flights=flights, travel=travel, car=car, train=train, fitness=fitness, news=news, books=books, recorder=recorder, podcasts=podcasts, radio=radio, tv=tv, translate=translate, school=school, drawing=drawing, recipes=recipes, coffee=coffee, tickets=tickets,
           flashlight=flashlight, compass=compass, scanner=scanner, passwords=passwords, security=security, assistant=assistant, search=search, downloads=downloads, cloud=cloud, home=home, people=people, plants=plants, sleep=sleep, calm=calm, sports=sports, work=work, gifts=gifts, tasks=tasks, meetings=meetings)
def draw(job, size, night=0):
    s = Sheet(); has[job](s)
    if job == "calculator": return s.out(size * 2).rotate(1.6, Image.BICUBIC).resize((size, size), Image.LANCZOS)      # by hand nothing is quite straight
    return s.out(size)
STYLE = dict(name="Colored Pencil", has=tuple(has), halo=dict(width=.3, solid=.3), draw=draw)

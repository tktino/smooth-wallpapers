"""Things of leaded glass: panes with streaks, bubbles and light from behind, lead that is round and shines, solder where it meets, and the brass and wood they stand on. All in units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
import math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

F = np.float32; K = 12; N = 118 * K
rgb = lambda h: np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], F) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
RUBY, WINE, ROSE, AMBER, HONEY, ORANGE, LIME, GREEN, TEAL, AQUA, SKY, BLUE, VIOLET, LILAC, MILK = "#E01236", "#A80C34", "#F4668E", "#FF9A10", "#FFC93A", "#FF6A1C", "#9AD23C", "#12A052", "#0FAE9E", "#5ADCD2", "#62C0F6", "#2A55DC", "#8A3AC8", "#B98AF0", "#FFF0D2"


# ---- Chance that is the same every time
def dice(i, j, s=0): q = np.sin(np.asarray(i, np.float64) * 127.1 + np.asarray(j, np.float64) * 311.7 + s * 74.7) * 43758.5453; return (q - np.floor(q)).astype(F)


def cloudy(u, v, r, s=0):
    u, v = u / r, v / r; i, j = np.floor(u), np.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (dice(i, j, s) * (1 - a) + dice(i + 1, j, s) * a) * (1 - b) + (dice(i, j + 1, s) * (1 - a) + dice(i + 1, j + 1, s) * a) * b - .5


# ---- Shapes
def path(d):
    """The points of a drawn line: M, L, C, Q and Z, all absolute."""
    if not isinstance(d, str): return np.asarray(d, float)
    out = []
    for c, a in re.findall(r"([MLCQZ])([^MLCQZ]*)", d):
        v = np.array([float(x) for x in re.findall(r"-?\d*\.?\d+", a)]).reshape(-1, 2)
        if c in "ML": out += list(v)
        elif c in "CQ":
            m = 3 if c == "C" else 2
            for k in range(0, len(v), m):
                p = [out[-1], *v[k:k + m]]; t = np.linspace(0, 1, 49)[1:, None]
                out += list((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]) if m == 3 else list((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2])
    return np.array(out)


def arc(x, y, r, a0=0, a1=360, ry=None, n=None): t = np.radians(np.linspace(a0, a1, n or max(8, int(abs(a1 - a0) / 5) + 1))); return np.stack([x + r * np.cos(t), y + (ry or r) * np.sin(t)], 1)


def disc(x, y, r, ry=None): return arc(x, y, r, 0, 355, ry, 72)
def box(x0, y0, x1, y1): return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
def turned(p, a, c): p = path(p); a = math.radians(a); d = p - c; return np.stack([d[:, 0] * math.cos(a) - d[:, 1] * math.sin(a), d[:, 0] * math.sin(a) + d[:, 1] * math.cos(a)], 1) + c
def joined(*p): return np.concatenate([path(q) for q in p])


def rounds(size, p, w, m, close=False):
    """A line that is round on top: 0 at its edge, 1 along its middle. Drawn twice as large."""
    im = Image.new("L", (size[0] * 2, size[1] * 2), 0); d = ImageDraw.Draw(im); q = [tuple(v * 2) for v in p]; q = q + q[:2] if close else q
    for k in range(m):
        z = k / m; g = max(1, round(w * 2 * math.sqrt(1 - z * z))); f = int(255 * (z + .06)); d.line(q, fill=f, width=g, joint="curve"); h = (g - 1) / 2
        for v in (q[0], q[-1]): d.ellipse([v[0] - h, v[1] - h, v[0] + h, v[1] + h], fill=f)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(2 + w * .05)).resize(size, Image.BOX), F) / 255


def soft(m, r):
    """Blurred, r in units."""
    return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * K)), F) / 255


class Work:
    def __init__(s): s.C = np.zeros((N, N, 3), F); s.A = np.zeros((N, N), F); s.H = np.zeros((N, N), F); s.T = np.zeros((N, N), F); s.last = None; s.count = 0; s.clip = None

    def cut(s, pts, more=0.):
        """The part of the picture where a shape lies, and the shape in it."""
        p = path(pts) * K; a = np.maximum(np.floor(p.min(0) - more * K) - 2, 0).astype(int); b = np.minimum(np.ceil(p.max(0) + more * K) + 3, N).astype(int); b = np.maximum(b, a + 1); im = Image.new("L", tuple(int(v) for v in b - a), 0); ImageDraw.Draw(im).polygon([tuple(v) for v in p - a], fill=255); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]].astype(F) / K
        return (slice(a[1], b[1]), slice(a[0], b[0])), np.asarray(im, F) / 255, xx, yy

    # -- glass
    def pane(s, pts, color, w=2., ang=70, lamp=None, lit=1., clear=0., streak=1., solder=True, milk=0., ball=None):
        """One piece of glass. lamp: (x, y, reach, strength) of a light behind; ang: the way its streaks run; clear: how much one sees through; ball: (x, y, r) if it is bent around a ball."""
        s.count += 1; q = s.count; pts = path(pts); sl, m, x, y = s.cut(pts); m = m if s.clip is None else m * s.clip[sl]; a = math.radians(ang + 14 * (dice(q, 3) - .5)); u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); c = np.clip(rgb(color), .035, 1)
        v2 = v + 2.4 * cloudy(u, v, 13, q); wave = cloudy(u * .22, v2, 2.6, q + 9) + .55 * cloudy(u * .30, v2, 1.1, q + 5); d = np.clip((soft(m, 2.6) - .5) * 2, 0, 1); thick = 1.02 + streak * .85 * wave + .42 * (1 - d) + .30 * cloudy(x, y, 15, q + 2)
        L = lit * (1.0 + .16 * (1 - (y - 8) / 92))
        if lamp: L = L * .80 + lamp[3] * np.exp(-((x - lamp[0]) ** 2 + (y - lamp[1]) ** 2) / lamp[2] ** 2)
        if ball: r = np.hypot(x - ball[0], y - ball[1]) / ball[2]; L = L * (1.06 - .42 * np.clip(r, 0, 1) ** 3.2)
        t = c ** np.clip(thick, .25, 2.2)[..., None] * L[..., None]; t = t + (np.clip(L - .95, 0, 1) * .55)[..., None] * c ** .35 * (.35 + .65 * d)[..., None]
        if milk: t = t * (1 - milk) + milk * (c ** .6 * (1.04 + .22 * wave)[..., None] * L[..., None])
        e = soft(m, .55); k = np.roll(e, (-7, -7), (0, 1)) - np.roll(e, (7, 7), (0, 1)); t = t + np.clip(-k, 0, 1)[..., None] * .42 * c ** .45 - np.clip(k, 0, 1)[..., None] * .22 * t      # light gathers at the lower edge
        far = pts.max(0) - pts.min(0)
        for i in range(int(np.clip(far.prod() / 190, 1, 4))):                                              # bubbles
            bx, by = pts.min(0) + far * (.15 + .7 * dice(i, q, 1), .15 + .7 * dice(i, q, 2)); r = .30 + .38 * dice(i, q, 3); g = np.hypot((x - bx) * .8, y - by) / r; t = t * (1 - .30 * step(1.25, .95, g) * step(.55, .85, g))[..., None] + (.5 * step(.55, .1, np.hypot(x - bx + .15 * r, y - by + .2 * r) / r * 1.5))[..., None] * c ** .25
        g = x * .8 + y * .6; h = (pts @ [.8, .6]); g = (g - h.min()) / max(np.ptp(h), 1); sheen = step(.13, .19, g + .02 * wave) * step(.33, .28, g + .02 * wave) + .5 * step(.37, .385, g) * step(.425, .41, g); t = t + (sheen * .17 * d + .05 * step(.1, .5, cloudy(x, y, 5, q)))[..., None]
        C = s.C[sl]; o = m * (1 - clear * (1 - .35 * sheen)); A = s.A[sl]; o = o + (1 - A) * (m - o); s.C[sl] = C * (1 - o)[..., None] + t * o[..., None]; s.A[sl] = np.maximum(A, m) if clear == 0 else A + (1 - A) * m * .8
        if w: s.lead(pts, w, True, solder)
        return s

    def lead(s, pts, w=2., close=False, solder=False):
        """A lead line, round on top. It waits for set()."""
        p = path(pts); sl, _, _, _ = s.cut(p, w); o = np.array([sl[1].start, sl[0].start]); s.H[sl] = np.maximum(s.H[sl], rounds((sl[1].stop - o[0], sl[0].stop - o[1]), p * K - o, w * K, 10, close) * min(w, 5) * (1 if s.clip is None else s.clip[sl]))
        if solder:
            a = p - np.roll(p, 1, 0); b = np.roll(p, -1, 0) - p; t = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))
            for v, g in zip(p, t):
                if g > 34: s.solder(*v, w * .74)
        return s

    def solder(s, x, y, r=1.6):
        sl, _, xx, yy = s.cut([(x - r, y - r), (x + r, y + r)], 1); g = np.hypot(xx - x, (yy - y) * 1.1) / r * (1 + .12 * math.sin(x * 9 + y)); h = np.sqrt(np.clip(1 - g * g, 0, 1)) * r * 1.05; s.T[sl] = np.maximum(s.T[sl], step(1.0, .8, g)); s.H[sl] = np.maximum(s.H[sl], h); return s

    def set(s):
        """Lays all waiting lead on the glass."""
        H = s.H; m = step(.02, .12, H); yy, xx = np.mgrid[0:N, 0:N].astype(F) / K; H = np.asarray(Image.fromarray(np.clip(H / 5 * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), F) / 51 + .10 * cloudy(xx, yy, 1.3, 7) * m
        gy, gx = np.gradient(H, 1 / K); n = np.stack([-gx, -gy, np.full_like(gx, .85)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([-.50, -.62, .60]); l /= np.linalg.norm(l); h = l + [0, 0, 1]; h /= np.linalg.norm(h)
        f = np.clip(n @ l, 0, 1); sp = np.clip(n @ h, 0, 1); b = rgb("#343A48") * (1 - s.T[..., None]) + rgb("#8E98A8") * s.T[..., None]; c = b * (.42 + .95 * f)[..., None] + (.55 * sp ** 22 * (.8 + .5 * s.T))[..., None] * np.array([.92, .97, 1.06], F)
        sh = soft(np.roll(m, (6, 5), (0, 1)), .55) * .42; s.C *= (1 - sh * (1 - m))[..., None]; s.C = s.C * (1 - m[..., None]) + c * m[..., None]; s.A = np.maximum(s.A, m); s.H = np.zeros((N, N), F); s.T = np.zeros((N, N), F); return s

    def glass(s, outline, parts, cuts=(), lamp=None, rim=3.2, w=2.2, ball=None, lit=1., clear=0., milk=()):
        """A thing cut from an outline: parts are (shape or None for all of it, color, way of the streaks), cuts the lead between them. Solder sits where a cut meets the outline; milk: which parts are milk glass."""
        o = path(outline); lo, hi = o.min(0), o.max(0); m = (lo + hi) / 2; lamp = lamp or (*m, max(hi - lo) * .5, .42); im = Image.new("L", (N, N), 0); ImageDraw.Draw(im).polygon([tuple(v) for v in o * K], fill=255); s.clip = np.asarray(im, F) / 255; blobs = []
        for i, q in enumerate(parts): p, c, a = (*q, 70)[:3]; s.pane(o if p is None else p, c, 0, a, lamp, lit, clear, milk=.6 if i in milk else 0., ball=ball)
        for c in cuts:
            q = path(c); q = np.concatenate([q[i] + (q[i + 1] - q[i]) * np.linspace(0, 1, 24, endpoint=False)[:, None] for i in range(len(q) - 1)] + [q[-1:]]) if len(q) < 14 else q; s.lead(q, w); g = np.clip((q * K).astype(int), 0, N - 1); on = s.clip[g[:, 1], g[:, 0]] > .5; k = np.nonzero(on)[0]
            if len(k) and np.hypot(*(q[0] - q[-1])) > .5: blobs += [q[k[0]], q[k[-1]]]
        s.clip = None; s.lead(o, rim, True, True); [s.solder(*v, w * .74) for v in blobs]; return s.set()

    # -- what holds the glass
    def solid(s, pts, kind="brass", color=None, bevel=1.6, turn=None, ang=0, own=0.):
        """Brass, wood, paper or plain. turn: 'v' or 'h' if it is round about an upright or a lying axis."""
        color = color or {"brass": "#D9A23A", "wood": "#9A5A2E", "dark": "#3A2C2A", "paper": "#FFF6E2", "plain": "#D8C8A8"}[kind]; sl, m, x, y = s.cut(pts); e = soft(m, bevel * .5); gy, gx = np.gradient(e, 1 / K); k = bevel * 1.5; n = np.stack([-gx * k, -gy * k, np.full_like(gx, .8)], -1)
        if turn:
            on = m > .5; ax = 1 if turn == "v" else 0; c = x if turn == "v" else y; lo = np.where(on, c, 1e6).min(ax, keepdims=True); hi = np.where(on, c, -1e6).max(ax, keepdims=True); t = np.clip((c - (lo + hi) / 2) / np.maximum((hi - lo) / 2, .1), -1, 1); z = np.sqrt(np.clip(1 - t * t, .02, 1)); n[..., 0 if turn == "v" else 1] += t * .95; n[..., 2] = z
        n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([-.50, -.62, .60]); l /= np.linalg.norm(l); h = l + [0, 0, 1]; h /= np.linalg.norm(h); f = np.clip(n @ l, 0, 1); sp = np.clip(n @ h, 0, 1); c = rgb(color) * np.ones(m.shape + (3,), F)
        a = math.radians(ang); u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        if kind == "wood": g = cloudy(u * .20, v * 1.5 + 1.2 * cloudy(u, v, 14, 3), 1.6, 4) + .6 * cloudy(u * .3, v * 3, 1.2, 5); c = c * (1 + .42 * g)[..., None]; t = c * (.42 + .82 * f)[..., None] + (.22 * sp ** 26)[..., None]
        elif kind == "brass": r = n[..., 1] * .6 - n[..., 0] * .5; band = .5 + .5 * np.sin(r * 4.2 + 1.0); t = c * (.34 + .62 * f + .26 * band)[..., None] + (.75 * sp ** 30)[..., None] * np.array([1, .95, .78], F) + (np.clip(n[..., 0] * .7 + n[..., 1] * .4, 0, 1) ** 3 * .20)[..., None] * np.array([1, .6, .3], F)
        else: t = c * ((.62 if kind == "paper" else .46) + .74 * f + .05 * cloudy(x, y, 1.2, 3))[..., None] + (.10 * sp ** 20)[..., None]
        t = t + c * own; s.C[sl] = s.C[sl] * (1 - m[..., None]) + t * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m); s.last = (sl, m); return s

    def tube(s, pts, w, kind="brass", color=None):
        """A round bar along a line."""
        p = path(pts); sl, _, x, y = s.cut(p, w); o = np.array([sl[1].start, sl[0].start]); q = rounds((sl[1].stop - o[0], sl[0].stop - o[1]), p * K - o, w * K, 16 + int(w * 5)); h = q * w / 2; m = step(.01, .07, q); gy, gx = np.gradient(h, 1 / K); n = np.stack([-gx, -gy, np.full_like(gx, .8)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([-.50, -.62, .60]); l /= np.linalg.norm(l); g = l + [0, 0, 1]; g /= np.linalg.norm(g)
        c = rgb(color or {"brass": "#D9A23A", "wood": "#9A5A2E", "dark": "#3A2C2A"}[kind]); f = np.clip(n @ l, 0, 1); sp = np.clip(n @ g, 0, 1); t = c * (.36 + .85 * f)[..., None] + ((.7 if kind == "brass" else .22) * sp ** 24)[..., None] * np.array([1, .95, .8], F)
        if kind == "wood": t = t * (1 + .3 * cloudy(x * 2, y * .5, 1.4, 4))[..., None]
        s.C[sl] = s.C[sl] * (1 - m[..., None]) + t * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m); s.last = (sl, m); return s

    def ball(s, x, y, r, kind="brass", color=None): return s.solid(disc(x, y, r), kind, color, bevel=r * 1.1, turn="v")

    def chain(s, x0, y0, x1, y1, n=None, r=1.5):
        n = n or max(1, round(math.hypot(x1 - x0, y1 - y0) / (r * 1.75))); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for i in range(n):
            t = (i + .5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; p = turned(arc(x, y, r * 1.15, 0, 360, r * .75), a, (x, y)); s.tube(p if i % 2 == 0 else [(x - r * math.cos(math.radians(a)), y - r * math.sin(math.radians(a))), (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))], .95)
        return s

    # -- light and shade on the piece laid last
    def cast(s, pts, color, k=.8, blur=1.6):
        """Colored light that the glass throws there."""
        (sl, m) = s.last; im = Image.new("L", (m.shape[1], m.shape[0]), 0); o = np.array([sl[1].start, sl[0].start]); ImageDraw.Draw(im).polygon([tuple(v) for v in path(pts) * K - o], fill=255); g = np.asarray(im.filter(ImageFilter.GaussianBlur(blur * K)), F) / 255 * m * k; C = s.C[sl]; b = C.mean(-1, keepdims=True); s.C[sl] = C * (1 - .55 * g[..., None]) + g[..., None] * rgb(color) ** .8 * (.45 + 1.0 * b); return s

    def dim(s, pts, k=.5, blur=1.6):
        (sl, m) = s.last; im = Image.new("L", (m.shape[1], m.shape[0]), 0); o = np.array([sl[1].start, sl[0].start]); ImageDraw.Draw(im).polygon([tuple(v) for v in path(pts) * K - o], fill=255); g = np.asarray(im.filter(ImageFilter.GaussianBlur(blur * K)), F) / 255 * m * k; s.C[sl] *= (1 - g)[..., None]; return s

    def picture(s, px, room=101.):
        """Fitted into the picture and made small."""
        if s.H.any(): s.set()
        C = np.where(s.C > .82, .82 + .18 * np.tanh((s.C - .82) / .22), s.C); C = np.clip(C, 0, 1); yy, xx = np.nonzero(s.A > .3); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1; im = Image.fromarray((np.dstack([C * s.A[..., None], s.A]) * 255 + .5).astype(np.uint8), "RGBA").crop((x0, y0, x1, y1)); z = room / 108 * 432 / max(x1 - x0, y1 - y0); w, h = round((x1 - x0) * z), round((y1 - y0) * z)
        q = np.asarray(im, F) / 255; r = np.stack([np.asarray(Image.fromarray(q[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)], -1); a = np.clip(r[..., 3:], 0, 1); c = np.clip(r[..., :3] / np.maximum(a, 1e-3), 0, 1); out = Image.new("RGBA", (432, 432), (0, 0, 0, 0)); out.paste(Image.fromarray((np.dstack([c, a]) * 255 + .5).astype(np.uint8), "RGBA"), ((432 - w) // 2, (432 - h) // 2)); return out if px == 432 else out.resize((px, px), Image.LANCZOS)

"""Pictures scratched out of black wax, with bright card below it. Every mark is a field over the sheet: how far the wax is gone there, 0 to 1.
Marks: hatch, wide, waves, rings, rays, dots, scales, and single strokes. Colors of the card run into each other along one direction. Units of 108, y down; later pieces lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, rgb, step, dice, cloudy, path, arc, disc, box, turned, joined
from needle import even
from whittle import away
from topiary import rr, polar
from corrugated import ribbon, star, gear

CARD = [rgb(c) for c in ("#FF3E86", "#FF6A33", "#FFC01E", "#86D233", "#14CBA0", "#22A9F6", "#6E66F5", "#C84BE9")]
RIM, LINE = 2.3, 1.5                                       # bare card round a thing; wax left standing round each piece


def card(t):
    """The color of the card, t once round the rainbow."""
    n = len(CARD); t = np.mod(t, 1) * n; i = np.floor(t).astype(int) % n; f = (t - np.floor(t)); f = f * f * (3 - 2 * f); q = np.array(CARD, F); return q[i] * (1 - f[..., None]) + q[(i + 1) % n] * f[..., None]


# ---- Marks: each takes x, y, the distance d to the edge of its piece, the light on it (1 toward it, -1 away) and a number for chance
def turn(x, y, a): a = math.radians(a); return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def blunt(d, w): q = np.clip(d / (w * .5), 0, 1); return np.sqrt(q * (2 - q))    # a stroke ends round, as the stick is


def bars(u, v, d, l, no, gap, w, jag=2., long=0, k=12):
    """Strokes along u, one beside the other in v, each drawn by hand: never quite even, thin where it starts and ends."""
    v = v + .5 * cloudy(u, v, 15, no); n = np.floor(v / gap); c = (n + .5 + .16 * (dice(n, no, 1) - .5)) * gap; h = w / 2 * (.84 + .32 * dice(n, no, 2)) * (1 + .26 * l); h = h * blunt(d - LINE * .8 - jag * dice(n, no, 3), w)
    if long: z = np.mod(u + dice(n, no, 4) * long, long); h = h * blunt(np.minimum(z, long - z) - .5, w)
    a = np.clip((h + .24 * cloudy(u * .5, v * 2.4, 1., no + 5) - np.abs(v - c)) * k * .8 + .5, 0, 1); a = a * (1 - .9 * step(.62, .78, cloudy(u * .05, v, .42, no + 6)))                  # hairs of wax the stick left
    if k < 8: a = a * step(.05, .4, h)                      # drawn small: no hairs beyond the ends
    j = np.round(v / gap); e = (.30 * (dice(j, no, 7) > .4) * step(1.5, 3.5, d - 5 * dice(j, no, 8)) + .10 * cloudy(u, v, 1.6, no + 9)) * (gap - w > 1.2)                                   # thin second scratches in between
    return np.maximum(a, np.where(e > .12, np.clip((e - np.abs(v - (j + .10 * (dice(j, no, 9) - .5)) * gap)) * k * .8 + .5, 0, 1), 0))


def follow(gap=5.6, w=3.8, **q): return lambda x, y, d, l, no, k: bars(x + y, d - LINE * .6, d + 9, l, no, gap, w, k=k, **q)      # strokes that run along the outline
def cross(gap=8., w=5.2, ang=45): return lambda x, y, d, l, no, k: np.minimum(hatch(ang, gap, w)(x, y, d, l, no, k), hatch(ang + 90, gap, w)(x, y, d, l, no + 3, k))
def hatch(ang=-45, gap=5.4, w=3.4, **q): return lambda x, y, d, l, no, k: bars(*turn(x, y, ang), d, l, no, gap, w, k=k, **q)
def waves(ang=0, gap=6., w=3.6, high=2., long=18., **q):
    def f(x, y, d, l, no, k): u, v = turn(x, y, ang); return bars(u, v + high * np.sin(u * 2 * np.pi / long), d, l, no, gap, w, k=k, **q)
    return f
def rings(cx, cy, gap=6., w=3.8, flat=1., **q): return lambda x, y, d, l, no, k: bars(np.arctan2(y - cy, x - cx) * 20, np.hypot(x - cx, (y - cy) / flat), d, l, no, gap, w, k=k, **q)
def rays(cx, cy, n=24, open_=.62, a=0., inner=0.):
    def f(x, y, d, l, no, k):
        r = np.hypot(x - cx, y - cy); t = (np.arctan2(y - cy, x - cx) / (2 * np.pi) + 1 + a / 360) * n; i = np.floor(t); g = 2 * np.pi * r / n; h = open_ / 2 * g * (.86 + .28 * dice(np.mod(i, n), no)) * (1 + .2 * l) * blunt(d - LINE * .8 - 1.6 * dice(np.mod(i, n), no, 3), 3) * blunt(r - inner - 1.6 * dice(np.mod(i, n), no, 4), 3); return np.clip((h + .28 * cloudy(r * .4, t * 3, 1., no + 5) - np.abs(t - i - .5) * g) * k * .8 + .5, 0, 1)
    return f
def wide(ang=-30, left=.20):
    """Scraped with the flat of the stick: nearly all gone, thin hairs of wax left between the strokes."""
    def f(x, y, d, l, no, k):
        u, v = turn(x, y, ang); v = v + 1.2 * cloudy(u, v, 26, no); hair = cloudy(u * .045, v, .62, no + 1) + .55 * cloudy(u * .06, v, 1.9, no + 2); a = np.clip((.62 - left * (1.15 - .85 * l) - hair) / .10, 0, 1); return a * np.clip((d - LINE - .9 * cloudy(u * .3, v, 1.4, no + 3)) * k * .5 + .3, 0, 1)
    return f
def dots(gap=8., r=2.4, ang=30):
    def f(x, y, d, l, no, k):
        u, v = turn(x, y, ang); j = np.floor(v / (gap * .87)); i = np.floor(u / gap - .5 * np.mod(j, 2)); cu, cv = (i + .5 + .5 * np.mod(j, 2)) * gap, (j + .5) * gap * .87; cu, cv = cu + gap * .16 * (dice(i, j, no) - .5), cv + gap * .16 * (dice(i, j, no + 1) - .5); q = np.hypot(u - cu, v - cv) + .5 * cloudy(u, v, 1.4, no); return np.clip((r * (.85 + .3 * dice(i, j, no + 2)) * (1 + .22 * l) - q) * k * .7 + .5, 0, 1) * np.clip((d - LINE) * k * .5, 0, 1)
    return f
def scales(w=13., ang=0, n=5, high=.62):
    """Rows of round scales, each of a few short strokes."""
    def f(x, y, d, l, no, k):
        u, v = turn(x, y, ang); h = w * high; out = np.zeros_like(u); R = w * .60; j0 = np.floor(v / h)
        for e in (1, 0, -1, -2):                              # the rows above lie over the ones below
            j = j0 + e; o = .5 * np.mod(j, 2); i = np.round(u / w - o); a, b = u - (i + o) * w, v - j * h; r = np.hypot(a, b); m = (r < R) & (b > -R * .2); t = (np.arctan2(a, b + R * .9) / .95 + .5) * n; g = np.abs(t - np.floor(t) - .5); s_ = np.clip((.36 * (1 + .2 * l) - g) * w / n * k * .8 + .5, 0, 1) * np.clip((R - 1.3 - r) * k * .6 + .5, 0, 1); out = np.where(m, s_, out)
        return out * np.clip((d - LINE + .4) * k * .5, 0, 1)
    return f


class Sheet:
    """w, h: size in units; k: pixels to a unit; tone: where on the rainbow its middle lies; span: how much of it the picture takes; whole: the card is the whole sheet."""
    def __init__(s, tone=0., w=118, h=118, k=12, span=.42, ang=35, whole=False, o=0, crumbs=210):
        s.k, s.tone, s.span, s.ang = k, tone, span, ang; s.w, s.h = w, h; s.H, s.W = round(h * k), round(w * k); s.M = np.zeros((s.H, s.W), F); s.U = np.ones((s.H, s.W), F) if whole else np.zeros((s.H, s.W), F); s.whole = whole; s.no = 0; s.o, s.crumbs = o, crumbs      # o: spare field round the picture, so that nothing is cut off

    def cut(s, p, more):
        a = np.clip(np.floor((p.min(0) + s.o - more) * s.k), 0, (s.W - 2, s.H - 2)).astype(int); b = np.maximum(np.clip(np.ceil((p.max(0) + s.o + more) * s.k), 1, (s.W, s.H)).astype(int), a + 2); return a, b, np.s_[a[1]:b[1], a[0]:b[0]]

    def far(s, ps, a, b):
        """Distance to the outlines, positive inside."""
        H, W = b[1] - a[1], b[0] - a[0]; q = 3; hq, wq = -(-H // q) + 1, -(-W // q) + 1; gy, gx = np.mgrid[0:hq, 0:wq].astype(F); gx, gy = (gx * (W - 1) / (wq - 1) + a[0] + .5) / s.k - s.o, (gy * (H - 1) / (hq - 1) + a[1] + .5) / s.k - s.o; d = np.full(gx.shape, 1e9, F); im = Image.new("L", (wq * 4, hq * 4), 0); D = ImageDraw.Draw(im)
        for n, p in enumerate(ps): d = np.minimum(d, away(p, gx, gy))
        yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]].astype(F); im = Image.new("L", (W, H), 0); D = ImageDraw.Draw(im)
        for n, p in enumerate(ps): D.polygon([tuple(v) for v in (p + s.o) * s.k - a], fill=0 if n else 255)
        inside = np.asarray(im) > 127; d = np.asarray(Image.fromarray(d).resize((W, H), Image.BILINEAR), F); return np.where(inside, d, -d), (xx + .5) / s.k - s.o, (yy + .5) / s.k - s.o

    def piece(s, pts, *marks, holes=(), clip=None, light=1., gap=None, free=False):
        """One part of the drawing: first covered with wax, then scratched. free: it only marks, and adds nothing to the outline of the card."""
        s.no += 1; no = s.no * 11; p = path(pts); a, b, sl = s.cut(p, 2.); d, x, y = s.far([p] + [path(h) for h in holes], a, b); on = np.clip(d * s.k + .5, 0, 1)
        if clip is not None: c, _, _ = s.far([path(clip)], a, b); d = np.minimum(d, c); on = np.clip(d * s.k + .5, 0, 1)
        s.M[sl] *= 1 - np.clip((d + (LINE * .7 if gap is None else gap)) * s.k + .5, 0, 1); mid, half = (p.min(0) + p.max(0)) / 2, np.ptp(p, axis=0).max() / 2 + 1e-3; l = np.clip(-((x - mid[0]) * .6 + (y - mid[1]) * .8) / half * 1.3, -1, 1) * light
        for f in marks: s.M[sl] = np.maximum(s.M[sl], f(x, y, d, l, no, s.k) * on)
        if not free: s.U[sl] = np.maximum(s.U[sl], on)
        return s

    def stroke(s, pts, w=2.6, wax=False, thin=True, card_=False):
        """One pull of the stick. wax: the other way round, a line where the wax stays."""
        s.no += 1; p = even(path(pts), .5); a, b, sl = s.cut(p, w + 1); im = Image.new("L", (b[0] - a[0], b[1] - a[1]), 0); D = ImageDraw.Draw(im); n = len(p); z = np.arange(n) * .5; e = np.minimum(z, z[-1] - z); r = w / 2 * (np.interp(e, [0, 2.6], [.35, 1]) if thin else np.ones(n)) * (1 + .16 * (2 * dice(np.floor(z / 1.6), s.no) - 1))
        for (u, v), q in zip((p + s.o) * s.k - a, r * s.k): D.ellipse([u - q, v - q, u + q, v + q], fill=255)
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.05 * s.k)), F) / 255; s.M[sl] = s.M[sl] * (1 - m) if wax else np.maximum(s.M[sl], m)
        if card_: s.U[sl] = np.maximum(s.U[sl], m)
        return s

    def dot(s, x, y, r, wax=False): q = arc(x, y, r, 0, 345, n=24); s.no += 1; a, b, sl = s.cut(q, 1); d, _, _ = s.far([q], a, b); m = np.clip(d * s.k + .5, 0, 1); s.M[sl] = s.M[sl] * (1 - m) if wax else np.maximum(s.M[sl], m); return s

    def soft(s, m, r): return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * s.k)), F) / 255

    def finish(s, wax="#1B1822", sheen=.17, seed=1):
        """Card, wax, crumbs. Gives the colors, the outline and how far each spot is open."""
        k = s.k; y, x = np.mgrid[0:s.H, 0:s.W].astype(F); x, y = (x + .5) / k - s.o, (y + .5) / k - s.o; w0, h0 = s.w - 2 * s.o, s.h - 2 * s.o; A = s.U if s.whole else np.clip((s.soft(s.U, 1.35) - .048) * 30, 0, 1); r = np.random.default_rng(seed)
        M = s.M if s.whole else np.where(s.U > .5, s.M, 1.); M = np.maximum(M, 0) if s.whole else np.maximum(M, 1 - np.clip(s.soft(s.U, .12) * 2.2 - .6, 0, 1))
        # crumbs lie where a stroke ended
        gy, gx = np.gradient(s.soft(M, .5)); ends = np.argwhere((np.hypot(gx, gy)[::6, ::6] * k > .35) & (A[::6, ::6] > .9)) * 6; im = Image.fromarray(np.zeros((s.H, s.W), np.uint8)); D = ImageDraw.Draw(im)
        if len(ends):
            for i in r.choice(len(ends), min(len(ends), int(s.w * s.h / s.crumbs))): v, u = ends[i]; q = k * (.25 + .55 * r.random() ** 2); D.polygon([(u + q * (1 + .5 * r.random()) * math.cos(t), v + q * (.7 + .5 * r.random()) * math.sin(t)) for t in np.arange(6) * 1.05 + r.random()], fill=255)
        M = M * (1 - np.asarray(im, F) / 255)
        u, v = turn(x, y, s.ang); mu, _ = turn(np.float32(w0 / 2), np.float32(h0 / 2), s.ang); size = max(s.w, s.h) if s.whole else 108; t = s.tone + s.span * ((u - mu) / size) + .055 * cloudy(x, y, 24 * size / 108, 3) + .02 * cloudy(x, y, 9, 4); C = card(t) * (1.02 + .05 * cloudy(x, y, 1.1, 5) + .06 * cloudy(u * .2, v, 3., 6))[..., None]
        hair = np.clip(cloudy(u * .05, v * 1.2, .5, 7) - .34, 0, 1) * .25; W = rgb(wax) * (1 + (.015 * cloudy(x, y, 90, 8) if s.whole else .22 * cloudy(x, y, 3.2, 8) + .14 * cloudy(x, y, .8, 9)))[..., None]; W = W + ((sheen * np.exp(-((x * .62 + y * .78 - .50 * (w0 * .62 + h0 * .78) + 20 + 6 * cloudy(x, y, 30, 10)) / 15) ** 2) if not s.whole else 0) + hair * .5)[..., None] * np.array([.92, .95, 1.1], F)
        e = s.soft(M, .22); gy, gx = np.gradient(e, 1 / k); slope = gx * .6 + gy * .8; m = M[..., None]; C = C * (1 - .42 * np.clip(slope, 0, 1.2) * M)[..., None]; W = W + (.16 * np.clip(-slope, 0, 1.2))[..., None]; return np.clip(W * (1 - m) + C * m, 0, 1), A, M

    def picture(s, px):
        C, A, M = s.finish(); s.open = float((M * A).sum() / A.sum()); yy, xx = np.nonzero(A > .3); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1; s.room = min(x0, y0, s.W - x1, s.H - y1) / s.k; q = np.dstack([C * A[..., None], A])[y0:y1, x0:x1]; z = 404 / max(x1 - x0, y1 - y0); w, h = round((x1 - x0) * z), round((y1 - y0) * z)
        r = np.stack([np.asarray(Image.fromarray(q[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)], -1); a = np.clip(r[..., 3:], 0, 1); c = np.clip(r[..., :3] / np.maximum(a, 1e-3), 0, 1); out = Image.new("RGBA", (432, 432), (0, 0, 0, 0)); out.paste(Image.fromarray((np.dstack([c, a]) * 255 + .5).astype(np.uint8), "RGBA"), ((432 - w) // 2, (432 - h) // 2)); return out if px == 432 else out.resize((px, px), Image.LANCZOS)

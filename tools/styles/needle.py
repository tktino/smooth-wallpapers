"""Small things sewn from dark blue linen and stitched in white cotton. Every stitch lies on the grid of the cloth and goes over 1, 3 or 5 of its threads.
Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, K, N, rgb, step, dice, cloudy, path, arc, disc, box, turned, joined, soft

INDIGO, DEEP, WASHED, COTTON, RED = "#1B3273", "#0F1D48", "#4A6DB2", "#FFFCF4", "#DC342C"
LONGEST = 5
L = np.array([-.52, -.64, .57], F)


# ---- Counted patterns: which threads of the cloth lie under a stitch. i counts across, j down, both from the middle of the piece.
def full(i, j): return np.ones(np.broadcast(i, j).shape, bool)
def bare(i, j): return np.zeros(np.broadcast(i, j).shape, bool)
def spots(w=12, h=16, r=2):
    """Small full diamonds, set off from row to row."""
    def f(i, j): q = np.floor((j + h // 4) / (h // 2)); return fold(i + w // 2 * np.mod(q, 2), w) + np.abs(np.mod(j + h // 4, h // 2) - h // 4) <= r
    return f


def fold(a, n): return np.abs(np.mod(a + n // 2, n) - n // 2)


def net(w=20, t=18, k=3, heart=3):
    """Diamonds side by side: a line k threads wide, some cloth, and a full diamond in the middle."""
    def f(i, j): e = w / 2 - fold(i, w) - np.round(fold(j, t) * w / t); e = np.abs(e); return (e < k) | (e >= w / 2 - heart)
    return f


def zig(w=16, h=10, k=4, up=0): return lambda i, j: np.mod(j + fold(i + up, w), h) < k
def half(i, j): return np.mod(i + 2 * np.mod(j, 2), 4) != 0
def seeds(i, j): return (np.mod(j, 2) == 0) & (np.mod(i + 3 * np.mod(j // 2, 2) + 1, 6) < 3)
def rows(k=2, n=4): return lambda i, j: np.mod(j, n) < k


def counted(on):
    """No stitch longer than five: a long one is caught down in between, the free thread moves from row to row. Gives for each thread how far its stitch reaches to the left and to the right."""
    on = on.copy(); h, w = on.shape
    for j in range(h):
        i = 0
        while i < w:
            if not on[j, i]: i += 1; continue
            k = i
            while k < w and on[j, k]: k += 1
            if k - i > LONGEST:
                for c in range(i, k):
                    if (c + (j % 2) * 3) % 6 == 5 and i < c < k - 1: on[j, c] = False
            i = k
    a, b = np.zeros(on.shape, np.int32), np.zeros(on.shape, np.int32)
    for i in range(w): a[:, i] = np.where(on[:, i], (a[:, i - 1] + 1 if i else 1), 0)
    for i in range(w - 1, -1, -1): b[:, i] = np.where(on[:, i], (b[:, i + 1] + 1 if i < w - 1 else 1), 0)
    return on, a, b


def even(p, d, close=False):
    """Points at even steps of about d along a line."""
    p = path(p); p = np.concatenate([p, p[:1]]) if close else p; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); n = max(2, round(s[-1] / d)); t = np.linspace(0, s[-1], n + 1)[:-1] if close else np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)


def inset(p, d):
    """The outline moved inward."""
    p = even(p, .8, True); t = np.roll(p, -2, 0) - np.roll(p, 2, 0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; x, y = p.T; s = np.sign((x * np.roll(y, -1) - np.roll(x, -1) * y).sum()); return p + np.stack([-t[:, 1], t[:, 0]], 1) * d * s


class Sewn:
    def __init__(s): s.C = np.zeros((N, N, 3), F); s.A = np.zeros((N, N), F)

    def cut(s, p, more=0.):
        p = path(p) * K; a = np.maximum(np.floor(p.min(0) - more * K) - 2, 0).astype(int); b = np.maximum(np.minimum(np.ceil(p.max(0) + more * K) + 3, N).astype(int), a + 1); return (slice(a[1], b[1]), slice(a[0], b[0])), a

    def mask(s, p, sl, a): im = Image.new("L", (sl[1].stop - a[0], sl[0].stop - a[1]), 0); ImageDraw.Draw(im).polygon([tuple(v) for v in path(p) * K - a], fill=255); return np.asarray(im, F) / 255

    def under(s, m, sl, d=1.0, blur=1.1, k=.5):
        """The shadow a thing throws on what lies below it."""
        f = np.zeros((N, N), F); f[sl] = m; f = np.roll(f, (int(d * K), int(d * .7 * K)), (0, 1)); s.C *= (1 - k * soft(f, blur))[..., None]

    # -- cloth
    def cloth(s, pts, pat=None, cw=1.8, ch=2.7, ang=0, at=None, color=INDIGO, puff=5., high=1., bend=None, parts=(), edge="cord", w=2.1, margin=1.5, thread=COTTON, shade=.5):
        """One piece of linen, filled out softly. pat: its stitch pattern; parts: (shape, pattern, thread) that differ; bend: (x, y, rx, ry), the cloth lies around a ball or a roll (rx or ry None)."""
        p = path(pts); sl, a = s.cut(p, 1); m = s.mask(p, sl, a); yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; mid = np.array(at if at is not None else (p.min(0) + p.max(0)) / 2, float); x, y = xx - mid[0], yy - mid[1]
        if s.A.any() and shade: s.under(m, sl, k=shade)
        if bend:
            bx, by, rx, ry = bend; X, Y = xx - bx, yy - by; g = np.ones_like(X)
            if rx and ry: r = np.clip(np.hypot(X / rx, Y / ry), 1e-4, .97); g = np.arcsin(r) / r; x, y = X * g + bx - mid[0], Y * g + by - mid[1]
            elif rx: x = np.arcsin(np.clip(X / rx, -.97, .97)) * rx + bx - mid[0]
            else: y = np.arcsin(np.clip(Y / ry, -.97, .97)) * ry + by - mid[1]
        r = math.radians(ang); u, v = x * math.cos(r) + y * math.sin(r), -x * math.sin(r) + y * math.cos(r); u = u + .25 * cloudy(xx, yy, 22, 1); v = v + .35 * cloudy(xx, yy, 18, 2)
        gx, gy = u / cw + .5, v / ch + .5; i, j = np.floor(gx).astype(int), np.floor(gy).astype(int); i0, j0 = i.min(), j.min(); W, H = i.max() - i0 + 1, j.max() - j0 + 1; q = (j - j0) * W + i - i0
        # the cloth: threads over and under
        fu, fv = gx * 2, gy * 2 * ch / cw / 1.6; tu, tv = np.floor(fu), np.floor(fv); over = np.mod(tu + tv, 2) < 1; a1, a2 = fu - tu - .5, fv - tv - .5; Hc = np.where(over, np.cos(a1 * 2.7) * (.75 + .25 * np.cos(a2 * 3)), np.cos(a2 * 2.7) * (.75 + .25 * np.cos(a1 * 3))) * .16
        tint = np.where(over, dice(tu, 0, 5), dice(tv, 1, 6)) - .5; c = rgb(color) * (1 + .34 * tint + .22 * cloudy(xx, yy, 9, 3) + .30 * (Hc / .16 - .7))[..., None]
        # the stitches
        n = np.bincount(q.ravel(), minlength=W * H); inner = soft(m, margin * .62) > .86; share = np.bincount(q.ravel(), inner.ravel().astype(float), W * H) / np.maximum(n, 1); I, J = np.meshgrid(np.arange(W) + i0, np.arange(H) + j0); on = np.asarray((pat or bare)(I, J)).copy(); col = np.zeros((H, W), int); cols = [thread]; den = np.full((H, W), pat is full)
        for z in parts:
            shape, f, t = (*z, thread)[:3]; k = (np.bincount(q.ravel(), s.mask(shape, sl, a).ravel(), W * H) / np.maximum(n, 1)).reshape(H, W) > .5; on = np.where(k, f(I, J), on)
            if t not in cols: cols.append(t)
            col[k] = cols.index(t); den[k] = f is full
        on &= share.reshape(H, W) > .95; on, le, ri = counted(on); jj, ii = j - j0, i - i0; lies = on[jj, ii]; thick = soft(den[jj, ii].astype(F), .3) * m; fx = gx - np.floor(gx); l, g = (le[jj, ii] - 1 + fx) * cw, (ri[jj, ii] - fx) * cw; one = dice(jj, ii - le[jj, ii], 9) - .5
        end = np.clip(np.minimum(l, g) / (.9 * cw), 0, 1); wide = (.62 + .38 * np.sqrt(end)) * (1 + .10 * one); wide = wide * (1 - thick) + thick * (.72 + .24 * np.sqrt(end)); rr = np.abs((gy - np.floor(gy) - .5) * 2 + .16 * one) / wide; cov = np.where(lies, np.clip((1.0 - rr) * ch * K / 2 + .5, 0, 1), 0).astype(F); body = np.where(lies, np.sqrt(np.clip(1 - rr * rr, 0, 1)) * (.45 + .55 * np.sqrt(end)), 0)
        ply = np.sin(6.283 * (l / (cw * .95) + (gy - np.floor(gy)) * .9)); Ht = body * ch * .42 + .07 * ply * cov; fall = np.roll(cov, (5, 4), (0, 1)); fall = soft(fall, .28) * (1 - cov); c = c * (1 - .85 * thick[..., None]) + .85 * thick[..., None] * (rgb("#A9BEE6") if thread == COTTON else rgb(thread) * .62); c = c * (1 - .55 * fall * (1 - .8 * thick))[..., None]; Ht = Ht * (1 - .25 * thick)
        ct = np.stack([rgb(t) for t in cols])[col[jj, ii]] * (1 + .10 * one + .05 * ply)[..., None]; c = c * (1 - cov[..., None]) + ct * cov[..., None]
        # light on all of it
        e = np.clip((soft(m, puff * .55) - .5) * 2, 0, 1); e2 = np.clip((soft(m, puff * 1.5) - .5) * 2, 0, 1); Hp = (np.sqrt(e) * .6 + np.sqrt(e2) * .4) * puff * high; Hp = soft(Hp / max(puff * high, 1e-3), .7) * puff * high; g1y, g1x = np.gradient(Hp, 1 / K); g2y, g2x = np.gradient(Hc * (1 - cov) + Ht, 1 / K)
        nn = np.stack([-g1x - .55 * g2x, -g1y - .55 * g2y, np.ones_like(g1x) * 1.0], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); f = np.clip(nn @ (L / np.linalg.norm(L)), 0, 1); lo, hi = p.min(0), p.max(0); far = max(hi - lo) / 2; big = np.clip(((xx - (lo[0] + hi[0]) / 2) * .55 + (yy - (lo[1] + hi[1]) / 2) * .8) / far, -1, 1); t = c * (.50 + .82 * f + cov * (.10 + .10 * thick) * (1 - f))[..., None] * (1 + .07 * high - .20 * high * step(-.5, 1, big))[..., None] * (1 - .16 * step(.35, 0, e))[..., None]
        s.C[sl] = s.C[sl] * (1 - m[..., None]) + t * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m)
        if edge == "cord": s.cord(p, w, close=True)
        elif edge == "run": s.run(inset(p, 2.2), close=True)
        return s

    # -- the same in short: stitched full, plain linen, dark, red
    def white(s, p, **k): return s.cloth(p, full, **k)
    def plain(s, p, **k): return s.cloth(p, None, **k)
    def deep(s, p, **k): return s.cloth(p, None, **{"color": DEEP, "puff": 3, **k})
    def red(s, p, **k): return s.cloth(p, None, **{"color": RED, "puff": 3, **k})

    # -- thread
    def lay(s, H, m, sl, color, k=.42):
        s.under(m, sl, .5, .45, k); gy, gx = np.gradient(H, 1 / K); n = np.stack([-gx, -gy, np.ones_like(gx) * .9], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); f = np.clip(n @ (L / np.linalg.norm(L)), 0, 1); t = rgb(color) * (.62 + .60 * f)[..., None]; s.C[sl] = s.C[sl] * (1 - m[..., None]) + t * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m); return s

    def cord(s, pts, w=2.1, color=COTTON, close=False, slant=38):
        """A cord of twisted cotton: one slanting ply beside the other."""
        d = w * .52; p = even(pts, d, close); t = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if close else np.gradient(p, axis=0); sl, a = s.cut(p, w); im = Image.new("L", ((sl[1].stop - a[0]) * 2, (sl[0].stop - a[1]) * 2), 0); D = ImageDraw.Draw(im); th = np.arctan2(t[:, 1], t[:, 0]) + math.radians(slant); q = np.linspace(0, 2 * np.pi, 15)[:-1]; ex, ey = np.cos(q) * w * .60, np.sin(q) * w * .36
        for z in range(7):
            r = math.sqrt(1 - (z / 7) ** 2); v = int(255 * (z + 1.6) / 8.6)
            for (x, y), h in zip(p, th): D.polygon([((x + r * (X * math.cos(h) - Y * math.sin(h))) * K * 2 - a[0] * 2, (y + r * (X * math.sin(h) + Y * math.cos(h))) * K * 2 - a[1] * 2) for X, Y in zip(ex, ey)], fill=v)
        h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)).resize((im.width // 2, im.height // 2), Image.BOX), F) / 255; return s.lay(h * w * .5, step(.05, .20, h), sl, color)

    def line(s, pts, w=1.6, color=COTTON):
        """One thick soft thread."""
        p = path(pts); sl, a = s.cut(p, w); im = Image.new("L", ((sl[1].stop - a[0]) * 2, (sl[0].stop - a[1]) * 2), 0); D = ImageDraw.Draw(im); q = [tuple(v * 2 * K - a * 2) for v in p]
        for z in range(9):
            g = max(1, w * 2 * K * math.sqrt(1 - (z / 9) ** 2)); v = int(255 * (z + 1.2) / 10); D.line(q, fill=v, width=round(g), joint="curve"); h = g / 2 - .5
            for e in (q[0], q[-1]): D.ellipse([e[0] - h, e[1] - h, e[0] + h, e[1] + h], fill=v)
        h = np.asarray(im.filter(ImageFilter.GaussianBlur(2)).resize((im.width // 2, im.height // 2), Image.BOX), F) / 255; return s.lay(h * w * .5, step(.04, .14, h), sl, color)

    def run(s, pts, long=3.2, gap=2., w=1.5, color=COTTON, close=False):
        """Running stitches along a line."""
        p = even(pts, .4, close); n = max(1, round(len(p) * .4 / (long + gap))); 
        for i in range(n): a = int(i * len(p) / n); s.line(p[a:a + max(2, int(len(p) / n * long / (long + gap)))], w, color)
        return s

    def fray(s, x, y, ang, n=5, long=6, w=.9, color=COTTON, wide=50):
        """The loose end of a cord."""
        for i in range(n): a = math.radians(ang + wide * ((i + .5) / n - .5)); l = long * (.75 + .5 * dice(i, x, 4)); b = a + .5 * (dice(i, y, 5) - .5); s.line(path(f"M{x} {y}Q{x + l * .5 * math.cos(a)} {y + l * .5 * math.sin(a)} {x + l * math.cos(b)} {y + l * math.sin(b)}"), w, color)
        return s

    def button(s, x, y, r, color=COTTON, thread=RED, ang=0):
        """A turned button on two holes."""
        p = disc(x, y, r); sl, a = s.cut(p, 1); m = s.mask(p, sl, a); s.under(m, sl, .9, .6, .6); yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; q = np.hypot(xx - x, yy - y) / r; s.lay((np.sqrt(np.clip(1 - q ** 4, 0, 1)) * .35 - .22 * step(.75, .6, q)) * r * .8, m, sl, color, 0); d = r * .30; c, z = math.cos(math.radians(ang)), math.sin(math.radians(ang)); return s.line([(x - d * c, y - d * z), (x + d * c, y + d * z)], r * .30, thread)

    def knot(s, x, y, r, color=COTTON): p = disc(x, y, r); sl, a = s.cut(p, 1); m = s.mask(p, sl, a); yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; q = np.hypot(xx - x, yy - y) / r; return s.lay(np.sqrt(np.clip(1 - q * q, 0, 1)) * r * .8 + .12 * np.sin((xx + yy * .6) * 6.28 / (r * .55)), m, sl, color)

    def hem(s, r=4.1, color="#0A1330"):
        """The dark cloth on the back, wider than the thing, and the short shadow it throws: both part the thing from a stitched ground."""
        g = np.max([np.roll(s.A, (round(q * K * math.sin(a)), round(q * K * math.cos(a))), (0, 1)) for q in (r, r * .6) for a in np.arange(36) * math.pi / 18], 0); g = np.maximum(step(.35, .65, soft(np.maximum(g, s.A), .35)), s.A); f = np.clip(soft(np.roll(g, (10, 6), (0, 1)), 1.3) * .54 - .03, 0, 1)
        s.C = s.C * s.A[..., None] + rgb(color) * (1 - s.A[..., None]); s.C = s.C * g[..., None] + rgb("#050A1C") * (1 - g[..., None]); s.A = g + (1 - g) * f; return s

    def picture(s, px, room=101.):
        """Fitted into the picture and made small."""
        s.C = np.pad(s.C, ((96, 96), (96, 96), (0, 0))); s.A = np.pad(s.A, 96); s.hem(); C = np.clip(s.C, 0, 1); yy, xx = np.nonzero(s.A > .004); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1; q = np.dstack([C * s.A[..., None], s.A])[y0:y1, x0:x1]; z = room / 108 * 432 / max(x1 - x0, y1 - y0); w, h = round((x1 - x0) * z), round((y1 - y0) * z)
        r = np.stack([np.asarray(Image.fromarray(q[..., i].astype(F)).resize((w, h), Image.LANCZOS)) for i in range(4)], -1); a = np.clip(r[..., 3:], 0, 1); c = np.clip(r[..., :3] / np.maximum(a, 1e-3), 0, 1); out = Image.new("RGBA", (432, 432), (0, 0, 0, 0)); out.paste(Image.fromarray((np.dstack([c, a]) * 255 + .5).astype(np.uint8), "RGBA"), ((432 - w) // 2, (432 - h) // 2)); return out if px == 432 else out.resize((px, px), Image.LANCZOS)

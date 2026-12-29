"""Things carved from bars of soap with a small knife: flat soft cuts, worn edges, light that glows where the soap is thin; and what lies about in a bathroom: foam, drops, cord, a wooden dish.
Every body is a rounded block; the knife takes flat pieces off it, and what is left is the lowest of all these planes. Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, K, N, rgb, step, dice, cloudy, path, arc, disc, box, turned, joined, soft
from needle import Sewn, even, L

ROSE, PEACH, BUTTER, MINT, SKY, LILAC, CREAM, OAT, COTTON = "#F597AC", "#F9B286", "#F3D478", "#7ED0AA", "#86BDEE", "#B79AEA", "#F8E4CC", "#C98F5C", "#FFF9EC"
LN = L / np.linalg.norm(L); Q = 4                    # the shape of a body is worked out on a grid four times as coarse


def away(p, xx, yy):
    """How far each spot is from an outline."""
    a = path(p); b = np.roll(a, -1, 0); best = np.full(xx.shape, 1e9, F)
    for (ax, ay), (bx, by) in zip(a, b):
        dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy
        if q < 1e-9: continue
        t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / q, 0, 1); best = np.minimum(best, (xx - ax - t * dx) ** 2 + (yy - ay - t * dy) ** 2)
    return np.sqrt(best)


def uneven(pts, by, no):
    """An outline as a knife leaves it: short straight chips, one after the other."""
    p = even(pts, 1.1, True); n = len(p); size = min(np.ptp(p[:, 0]), np.ptp(p[:, 1])); by = by * min(1., size / 34); s = np.arange(n) * 1.1; k = max(5, round(n * 1.1 / 17)); at = np.sort([(i + .7 * (dice(i, no, 33) - .5)) * n * 1.1 / k for i in range(k)]); z = np.array([dice(i, no, 31) * 2 - 1.1 for i in range(k)]); w = np.interp(s, at, z, period=n * 1.1)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; return p + np.stack([t[:, 1], -t[:, 0]], 1) * (w * by)[:, None]


def smooth(a, n):
    for _ in range(n): q = np.pad(a, 1, mode="edge"); q = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; a = (q[:, :-2] + 2 * q[:, 1:-1] + q[:, 2:]) / 4
    return a


def big(a, shape): return np.asarray(Image.fromarray(a.astype(F)).resize((shape[1], shape[0]), Image.BICUBIC), F)


class Soap(Sewn):
    count = 0

    def bar(s, pts, color, two=None, high=1., cut=15., deep=26., holes=(), cuts=(), wood=False, worn=1.5, tilt=.42, ang=20, shade=.55, glow=1., rough=.62, seed=None):
        """A carved body. two: a second color in one or two thin veins; rough: how uneven the knife left the outline; cut: how large the knife's flats are; deep: from how far in it is rounded; cuts: (line, width) carved into it; wood: turned wood in place of soap."""
        s.count += 1; no = seed or s.count; p = path(pts) if wood or not rough else uneven(pts, rough, no); sl, a = s.cut(p, 1); m = s.mask(p, sl, a)
        for h in holes: m = m * (1 - s.mask(h, sl, a))
        m = step(.40, .60, soft(m, worn * .55)); s.under(m, sl, 1.1, 1.3, shade) if s.A.any() and shade else None
        yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; H, W = m.shape; hq, wq = -(-H // Q), -(-W // Q); gy, gx = np.mgrid[0:hq, 0:wq].astype(F); gx, gy = (gx + .5) * W / wq / K + a[0] / K, (gy + .5) * H / hq / K + a[1] / K
        ins = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((wq, hq), Image.BOX), F) / 255; d = away(p, gx, gy)
        for h in holes: d = np.minimum(d, away(h, gx, gy))
        d = np.where(ins > .5, d, -d * .5); R = min(deep, max(d.max(), 1)); t = np.clip(d / R, -.2, 1); body = R * .52 * high * (1 - (1 - t) ** 2.0); body = smooth(body, 2)
        if not wood:                                      # the knife: at each place a plane, and the lowest counts
            by, bx = np.gradient(body); by, bx = by / (H / hq / K), bx / (W / wq / K); c = min(cut, max(R * 1.3, 4.)); n1, n2 = int(np.ptp(gx) / c) + 2, int(np.ptp(gy) / (c * .87)) + 2; low = None; soft_ = 5. / max(R / 12, .5)
            for j in range(n2):
                for i in range(n1):
                    x = gx.min() + (i + .5 * (j % 2) + .55 * (dice(i, j, no) - .5)) * c; y = gy.min() + (j + .55 * (dice(i, j, no + 7) - .5)) * c * .87; k = int(np.clip((x - gx.min()) / (W / wq / K), 0, wq - 1)), int(np.clip((y - gy.min()) / (H / hq / K), 0, hq - 1))
                    if d[k[1], k[0]] < .35 * min(R, 6): continue
                    u, v = gx - x, gy - y; far = np.hypot(u, v); e = body[k[1], k[0]] + (bx[k[1], k[0]] + tilt * high * (dice(i, j, no + 3) - .5)) * u + (by[k[1], k[0]] + tilt * high * (dice(i, j, no + 5) - .5)) * v + .035 * np.clip(far - c * 1.15, 0, None) ** 2
                    low = np.exp(-soft_ * np.clip(e, -20, 60)) if low is None else low + np.exp(-soft_ * np.clip(e, -20, 60))
            if low is not None: q = -np.log(np.maximum(low, 1e-30)) / soft_; body = q
        body = smooth(body, 1); ly, lx = np.gradient(body); ly, lx = ly / (H / hq / K), lx / (W / wq / K); ridge = -(np.gradient(ly, axis=0) + np.gradient(lx, axis=1)); ridge = big(np.clip(smooth(ridge, 1) * 1.5, 0, 1), m.shape); g = np.zeros(m.shape, F)
        for line, w in cuts:
            im = Image.new("L", (W, H), 0); D = ImageDraw.Draw(im); z = [tuple(v * K - a) for v in path(line)]; D.line(z, fill=255, width=max(1, round(w * K)), joint="curve")
            for e in (z[0], z[-1]): D.ellipse([e[0] - w * K / 2, e[1] - w * K / 2, e[0] + w * K / 2, e[1] + w * K / 2], fill=255)
            g = np.maximum(g, np.clip(soft(np.asarray(im, F) / 255, w * .16), 0, 1))
        gy2, gx2 = np.gradient(-g * 1.1, 1 / K); dy, dx = big(ly, m.shape) + gy2, big(lx, m.shape) + gx2; nn = np.stack([-dx, -dy, np.full_like(dx, .92)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); f = nn @ LN; ha = LN + [0, 0, 1]; ha = ha / np.linalg.norm(ha); sp = np.clip(nn @ ha, 0, 1)
        r = math.radians(ang); u, v = xx * math.cos(r) + yy * math.sin(r), -xx * math.sin(r) + yy * math.cos(r); c = rgb(color) * np.ones(m.shape + (1,), F)
        if two:                                           # one or two veins that swirl, swell and fade
            w = v + .30 * W / K * cloudy(u, v, 30, no) + 6 * cloudy(u, v, 11, no + 1); lo, hi = np.percentile(w, 20), np.percentile(w, 80); vein = np.zeros_like(w)
            for q, z in ((.30, 1.), (.78, .62)): b = (w - lo) / max(hi - lo, 1e-3) - q; wide = (.020 + .075 * np.clip(.5 + .9 * cloudy(u, v, 15, no + 5 + int(q * 9)), 0, 1)) * (30 / max(H / K, 30)) * 1.5; vein = np.maximum(vein, z * np.exp(-(b / wide) ** 2) * np.clip(.62 + 1.1 * cloudy(u, v, 21, no + 9 + int(q * 9)), 0, 1))
            c = c * (1 - .92 * vein[..., None]) + rgb(two) * .92 * vein[..., None]
        if wood: w = cloudy(u * .16, v * 1.3, 1.5, no) + .6 * cloudy(u * .3, v * 3, 1.2, no + 1); c = c * (1 + .20 * w)[..., None]
        f = np.clip((f + .10) / 1.02, 0, 1); f = f * f * (3 - 2 * f) * .55 + f * .45; dark, lit = (c ** 2.2 * .90 if wood else .80 * c ** 1.9 + .10 * c), (c ** .5 if wood else c ** .72); mid = c * 1.02; k = f[..., None]; t = np.where(k < .62, dark + (mid - dark) * (k / .62), mid + (lit - mid) * ((k - .62) / .38))
        if not wood: thin = np.clip(np.exp(-np.clip(big(d, m.shape), 0, 99) / 3.3) * 1.25, 0, 1) * glow; q = c ** 1.55; t = t * (1 - .8 * thin[..., None]) + .8 * thin[..., None] * (q * .46 + .64 * q / np.maximum(q.max(-1, keepdims=True), .1)); t = t * (1 + .05 * cloudy(u * .12, v, 1.6, no))[..., None] + (.30 * ridge * (1 - g))[..., None]
        t = t * (1 - g[..., None]) + g[..., None] * c ** 3.2 * .74 * (.7 + .5 * f)[..., None]; t = t + (.30 * sp ** 26 * (1 - g))[..., None]; s.C[sl] = s.C[sl] * (1 - m[..., None]) + t * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m); return s

    # -- what lies about
    def bubble(s, x, y, r, k=1.):
        """One soap bubble: nearly clear, a bright rim, all colors faintly in it."""
        p = disc(x, y, r); sl, a = s.cut(p, .5); m = s.mask(p, sl, a); yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; u, v = (xx - x) / r, (yy - y) / r; q = np.hypot(u, v); hue = 5 * q + 2.2 * np.arctan2(v, u); film = np.stack([.80 + .20 * np.cos(hue), .84 + .14 * np.cos(hue + 2.1), .94 + .10 * np.cos(hue + 4.2)], -1)
        o = (.42 + .50 * step(.55, 1, q)) * m * k; c = film * (1 - .42 * step(.72, 1., q) * step(-.6, .8, u + v))[..., None]; hi = step(.24, .10, np.hypot(u + .38, (v + .42) * 1.3)) + .6 * step(.16, .06, np.hypot(u - .42, v - .46)); c = c + hi[..., None]; o = np.maximum(o, np.clip(hi, 0, 1) * m)
        A = s.A[sl]; s.C[sl] = s.C[sl] * (1 - o[..., None]) + c * o[..., None] + (1 - A)[..., None] * 0; n = A + (1 - A) * m * .96; s.C[sl] = np.where((A < .5)[..., None], c * .55 + film * .45, s.C[sl]); s.A[sl] = np.maximum(A, n); return s

    def foam(s, pts, n=26, r=(2.2, 6.), seed=1):
        """Foam along a line: big bubbles behind, small ones in front."""
        p = even(pts, .5); q = []
        for i in range(n): k = p[int(dice(i, seed) * (len(p) - 1))]; z = r[0] + (r[1] - r[0]) * dice(i, seed, 2) ** 1.6; q.append((z, k[0] + (dice(i, seed, 3) - .5) * 5, k[1] - z * .5 + (dice(i, seed, 4) - .5) * 3))
        for z, x, y in sorted(q, reverse=True): s.white(x, y, z)
        return s

    def white(s, x, y, r):
        """A ball of white foam."""
        p = disc(x, y, r); sl, a = s.cut(p, .5); m = s.mask(p, sl, a); s.under(m, sl, .5, .7, .28); yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; u, v = (xx - x) / r, (yy - y) / r; q = np.clip(np.hypot(u, v), 0, 1); f = np.clip((-u * .5 - v * .62 + np.sqrt(np.clip(1 - q * q, 0, 1)) * .6), 0, 1); hue = 4 * q + 2 * np.arctan2(v, u)
        c = np.array([.66, .76, .94], F) + (np.array([1.02, 1.01, 1.0], F) - np.array([.66, .76, .94], F)) * (f ** .7)[..., None] + (.05 * step(.5, 1, q))[..., None] * np.stack([np.cos(hue), np.cos(hue + 2.1), np.cos(hue + 4.2)], -1) + (step(.22, .08, np.hypot(u + .36, (v + .40) * 1.3)) * .5)[..., None]
        s.C[sl] = s.C[sl] * (1 - m[..., None]) + c * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m); return s

    def drop(s, x, y, r, long=1.):
        """A drop of water on what lies below."""
        p = disc(x, y, r, r * long); sl, a = s.cut(p, 1); m = s.mask(p, sl, a); s.under(m, sl, .35, .3, .35); yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; u, v = (xx - x) / r, (yy - y) / r / long; q = np.hypot(u, v); k = np.clip(u * .6 + v * .7, -1, 1); c = s.C[sl]; c2 = c * .80 + .20 + (.34 * step(-.1, .9, k) * step(1.02, .7, q) - .20 * step(.1, -.8, k))[..., None] * (.4 + .6 * c) + (step(.34, .14, np.hypot(u + .34, v + .38)) * .9)[..., None]
        s.C[sl] = c * (1 - m[..., None]) + c2 * m[..., None]; return s

    def dish(s, x0, x1, y, h=9): return s.bar(joined([(x0, y), (x1, y)], arc(x1 - h * .9, y, h * .9, 0, 90, h), arc(x0 + h * .9, y, h * .9, 90, 180, h)), OAT, wood=True, high=1.1, ang=2, deep=9)

    def picture(s, px, room=101.):
        C = np.clip(np.where(s.C > .86, .86 + .14 * np.tanh((s.C - .86) / .20), s.C), 0, 1); yy, xx = np.nonzero(s.A > .3); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1; q = np.dstack([C * s.A[..., None], s.A])[y0:y1, x0:x1]; z = room / 108 * 432 / max(x1 - x0, y1 - y0); w, h = round((x1 - x0) * z), round((y1 - y0) * z)
        r = np.stack([np.asarray(Image.fromarray(q[..., i].astype(F)).resize((w, h), Image.LANCZOS)) for i in range(4)], -1); a = np.clip(r[..., 3:], 0, 1); c = np.clip(r[..., :3] / np.maximum(a, 1e-3), 0, 1); out = Image.new("RGBA", (432, 432), (0, 0, 0, 0)); out.paste(Image.fromarray((np.dstack([c, a]) * 255 + .5).astype(np.uint8), "RGBA"), ((432 - w) // 2, (432 - h) // 2)); return out if px == 432 else out.resize((px, px), Image.LANCZOS)

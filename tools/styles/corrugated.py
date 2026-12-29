"""Things built from corrugated board: pieces cut by hand and glued on one another, with the wavy core wherever a knife went through; ribbed strips rolled up; poster paint, brown paper tape, string.
All is seen a little from above and from the right, so every piece shows its top and its right edge. Light from the top left. Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw
from whittle import *
from whittle import away, uneven, big, smooth
from topiary import rr, polar

RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, NAVY, VIOLET, PINK, WHITE, BLACK, PALE, BROWN, BARE = "#DC3B2C", "#EE6A12", "#FFBE0A", "#4FA246", "#219E98", "#2C74CE", "#2B4485", "#7D55BC", "#F07FA2", "#FAF3E3", "#35323A", "#A9D3EE", "#8A5230", "#CB9A62"
BACK = np.array([.50, -.866])                             # where the back of a thing lies on the picture
WAVE = 5.6                                                # from one crest of the core to the next
LIGHT = np.array([-.52, -.64, .57]); LIGHT = LIGHT / np.linalg.norm(LIGHT)


def star(x, y, r, r2, n=5, a=-90): return np.array([polar((x, y), r if k % 2 == 0 else r2, a + 180 / n * k) for k in range(2 * n)])
def gear(x, y, r, n, deep, a=0, wide=.52): return np.array([polar((x, y), q, a + 360 / n * (k + o)) for k in range(n) for o, q in ((-wide / 2 - .07, r - deep), (-wide / 2 + .05, r), (wide / 2 - .05, r), (wide / 2 + .07, r - deep))])
def ribbon(line, w, taper=0):
    """The outline of a strip along a line."""
    p = even(line, 1.); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); k = np.linspace(0, 1, len(p))[:, None]; h = w / 2 * (1 - taper * k); return np.concatenate([p + n * h, (p - n * h)[::-1]])


class Board(Soap):
    """dx, dy, z: moves all that is drawn and makes it larger or smaller. wave: from crest to crest of the core. lamp: a light burns inside; G is then where it shines out."""
    no = 0

    def __init__(s, dx=0., dy=0., z=1., wave=WAVE, lamp=False): super().__init__(); s.z = z; s.o = np.array([dx, dy], float); s.wave = wave; s.fine = min(1., wave / WAVE); s.G = np.zeros((N, N), F) if lamp else None

    def put(s, sl, m, c):
        m = m[..., None]; s.C[sl] = s.C[sl] * (1 - m) + np.clip(c, 0, 1.2) * m; s.A[sl] = np.maximum(s.A[sl], m[..., 0])
        if s.G is not None: s.G[sl] *= 1 - m[..., 0]

    def shadow(s, m, sl, d, k=.62):
        """What a piece throws on the pieces below it."""
        if not s.A.any() or d <= 0: return
        f = np.zeros((N, N), F); f[sl] = m; f = np.roll(f, (int(d * .95 * K), int(d * .62 * K)), (0, 1)); g = soft(f, .35 + d * .24); h = np.zeros((N, N), F); h[sl] = m; g = np.maximum(g * k, soft(h, .7) * .42); s.C *= 1 - g[..., None] * np.array([.86, .94, 1.], F)

    def paint(s, xx, yy, d, color, ang, no, thin=1.4, flute=90, two=None):
        """The face of a board: paper with the ribs just showing, and paint brushed over it."""
        xx, yy, d, WAVE = xx / s.fine, yy / s.fine, d / s.fine, s.wave / s.fine; r = math.radians(flute); across = xx * math.sin(r) - yy * math.cos(r); along = xx * math.cos(r) + yy * math.sin(r); base = rgb(BARE) * (1 + .07 * cloudy(xx, yy, 11, no) + .05 * cloudy(along * .3, across * 1.6, 1.1, no + 1) + .022 * np.cos(across * 2 * np.pi / WAVE))[..., None]
        if not color: return base
        r = math.radians(ang); u, v = xx * math.cos(r) + yy * math.sin(r), -xx * math.sin(r) + yy * math.cos(r); v = v + 1.6 * cloudy(u, v, 24, no + 2); hair = cloudy(u * .06, v, .62, no + 3); wide = cloudy(u * .10, v, 3.4, no + 4); c = rgb(color); lum = float(c @ [.3, .59, .11]); c = c * (1 + (.17 * hair + .16 * wide + .05 * cloudy(xx, yy, 17, no + 5)))[..., None] + (.05 * np.clip(hair, 0, 1))[..., None]
        full = np.clip((d - thin * (.55 + 1.3 * (hair + .5) * (.5 + wide + .5)) + .55) / .75, 0, 1); dry = step(.30, .47, hair + .55 * wide - .10) * step(9, 0, d) * .75; k = (full * (1 - dry) * .97)[..., None]; c = c * (1 - .34 * float(rgb(color).max() - rgb(color).min()) ** 1.3 * step(2., 9., d.max()) * step(3.4, .4, d - thin))[..., None]; base = base * (1 - .85 * full * (1 - full))[..., None]; return base * .97 * (1 - k) + c * k * (1 + .018 * np.cos(across * 2 * np.pi / WAVE))[..., None]

    def slab(s, pts, color=None, th=6.4, ply=1, holes=(), ang=-28, flute=90, lift=None, wrap=None, rib=False, thin=1.4, rough=.35, bend=None, creases=(), shade=.62, glow=1., leak=0., at=None, wave=None):
        """One piece of board, th thick for each of its ply layers. wave: how fine the core is, by itself finer on small pieces; wrap: the edge is covered with this color (a box with folded corners, or with rib a ribbed strip laid around); lift: how high it stands above what is below; bend: (angle, how much) if the face is bent like a roll."""
        s.no += 1; no = s.no * 7; o, g = (s.o, s.z) if at is None else (at, 1.); th = th * g; T_ = th * ply; pts = path(pts) * g + o; WAVE = wave or s.wave * float(np.interp(np.ptp(pts, axis=0).min(), [9, 34], [.62, 1.])); z_ = min(1., WAVE / 5.6); holes = [path(h) * g + o for h in holes]; creases = [path(q) * g + o for q in creases]; p = uneven(pts, rough, no) if rough else pts; v = BACK * T_; a0 = np.minimum(p.min(0), (p + v).min(0)) - 1.5; b0 = np.maximum(p.max(0), (p + v).max(0)) + 1.5; a = np.clip(np.floor(a0 * K), 0, N - 2).astype(int); b = np.clip(np.ceil(b0 * K), 1, N).astype(int); sl = np.s_[a[1]:b[1], a[0]:b[0]]; m = s.mask(p, sl, a); hs = [path(h) for h in holes]
        for h in hs: m = m * (1 - s.mask(h, sl, a))
        yy, xx = np.mgrid[sl].astype(F) / K; H, W = m.shape
        # the edge: for each spot the nearest layer that covers it
        on = m > .5; t = np.full(m.shape, 2., F); n = max(int(T_ * K * .9), 2)
        for i in range(n, -1, -1):
            q = i / n; dx, dy = int(round(v[0] * q * K)), int(round(v[1] * q * K)); src = on[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]; t[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)][src] = q
        side = (t <= 1) & ~on; whole = np.clip(soft((t <= 1).astype(F), .05), 0, 1); s.shadow(whole, sl, (T_ * .42 + .8) if lift is None else lift, shade)
        if side.any():
            sm, nx, ny = (Image.new("F", (W, H), 0) for _ in range(3)); D = [ImageDraw.Draw(q) for q in (sm, nx, ny)]; fl = np.array([math.cos(math.radians(flute)), math.sin(math.radians(flute))])
            for ring_ in [p] + hs:
                e = even(ring_, .14, True); z = np.roll(e, -1, 0) - e; l = np.maximum(np.hypot(*z.T), 1e-6); z = z / l[:, None]; w = np.maximum(np.abs(z[:, 0] * fl[1] - z[:, 1] * fl[0]), .42) if not rib else 1.; cu = np.cumsum(l * w); area = .5 * np.sum(e[:, 0] * np.roll(e[:, 1], -1) - np.roll(e[:, 0], -1) * e[:, 1]); sg = 1 if (area > 0) == (ring_ is p) else -1; f = np.roll(e, -1, 0)
                for wide in (9, 3):                       # first broad, so that no spot is missed, then exact
                    for j in range(len(e)):
                        line = [tuple(e[j] * K - a), tuple(f[j] * K - a)]
                        for d_, val in zip(D, (cu[j], sg * z[j, 1], -sg * z[j, 0])): d_.line(line, fill=float(val), width=wide)
            iy, ix = np.nonzero(side); q = t[iy, ix]; jx = np.clip(np.round(ix - v[0] * q * K).astype(int), 0, W - 1); jy = np.clip(np.round(iy - v[1] * q * K).astype(int), 0, H - 1); S_, X_, Y_ = (np.asarray(k_, F)[jy, jx] for k_ in (sm, nx, ny)); lit = .60 + .52 * np.clip(-X_ * .45 - Y_ * .90, -.35, 1)
            if wrap:
                c = rgb(wrap) * np.ones((len(q), 1), F); c = c * (1 + .12 * cloudy(S_ * .3, q * T_, 1.2, no) + .10 * cloudy(S_, q * T_ * .2, 2.4, no + 1))[:, None]
                if rib: w = np.cos(S_ * 2 * np.pi / (WAVE * .82)); c = c * (.80 + .34 * w)[:, None]
                bare = np.clip(np.maximum(step(.8, .25, q * T_), step(T_ - .7, T_ - .2, q * T_)), 0, 1)[:, None] * .8; c = c * (1 - bare) + rgb(BARE) * 1.05 * bare
            else:
                k_ = np.mod(q * ply, 1.); w = .5 + .34 * np.sin(S_ * 2 * np.pi / WAVE + 1.9 * np.floor(q * ply)); far = np.abs(k_ - w) * th / np.sqrt(1 + (.34 * th * 2 * np.pi / WAVE * np.cos(S_ * 2 * np.pi / WAVE)) ** 2 * .55); wire = np.clip((.60 * z_ - far) / .16 + .5, 0, 1); lin = np.clip((np.maximum(.95 * z_ - k_ * th, .95 * z_ - (1 - k_) * th)) / .14 + .5, 0, 1); gap = (1 - wire) * (1 - lin); c = rgb("#5E361A") * (1.0 + .25 * k_)[:, None]; c = c * (1 - wire[:, None]) + rgb("#DDAE72") * wire[:, None]; c = c * (1 - lin[:, None]) + rgb("#EBC490") * lin[:, None]
            C = np.zeros((H, W, 3), F); C[iy, ix] = c * lit[:, None]; s.put(sl, side.astype(F), C)
            if s.G is not None and leak and not wrap: g_ = np.zeros((H, W), F); g_[iy, ix] = gap * leak; s.G[sl] = np.maximum(s.G[sl], g_)
        # the face
        hq, wq = -(-H // Q), -(-W // Q); gy, gx = np.mgrid[0:hq, 0:wq].astype(F); gx, gy = (gx + .5) * W / wq / K + a[0] / K, (gy + .5) * H / hq / K + a[1] / K; d = away(p, gx, gy)
        for h in hs: d = np.minimum(d, away(h, gx, gy))
        d = np.clip(big(d, m.shape), 0, 99); c = s.paint(xx, yy, d, color, ang, no, thin, flute); e = soft(m, .55); ey, ex = np.gradient(e, 1 / K); rim = np.clip((ex * -.6 + ey * -.8), -1.2, 1.2) * -1; c = c * (1 + np.where(rim > 0, .22, .30) * rim)[..., None]; w = (p.max(0) - p.min(0)).max(); c = c * (1.05 - .13 * np.clip(((xx - p[:, 0].min()) * .5 + (yy - p[:, 1].min()) * .85) / w, 0, 1.2))[..., None]
        if bend: r = math.radians(bend[0]); z = -xx * math.sin(r) + yy * math.cos(r); lo, hi = z[on].min(), z[on].max(); z = (z - lo) / (hi - lo) * 2 - 1; c = c * (1 + bend[1] * (.35 - 1.1 * np.clip(z + .35, 0, 2) ** 2 * .7 - .35 * np.clip(-z - .6, 0, 1)))[..., None]
        for line in creases:
            q = np.clip(s.stroke_(line, 1.5, sl, a), 0, 1); r = np.roll(q, (int(.8 * K), int(.5 * K)), (0, 1)); c = c * (1 - .46 * q)[..., None] + (.16 * np.clip(r - q, 0, 1))[..., None]
        s.put(sl, m, c * glow); return s

    def stroke_(s, line, w, sl, a):
        im = Image.new("L", (sl[1].stop - a[0], sl[0].stop - a[1]), 0); ImageDraw.Draw(im).line([tuple(q * K - a) for q in path(line)], fill=255, width=max(1, int(w * K)), joint="curve"); return soft(np.asarray(im, F) / 255, w * .22)

    def box(s, x0, y0, x1, y1, deep, color, side=None, r=1.2, **k): return s.slab(rr(x0, y0, x1, y1, r), color, th=deep, wrap=side or color, rough=.15, **{"lift": 3., **k})

    def roll(s, A, B, r0, r1=None, color=RED, flat=.30, rib=True, cap=None, hollow=True, lift=2.5, wide=2.6, ang=None, sleeve=False):
        """A strip rolled into a tube from A (its foot) to B (its open end). cap: a lid of this color in place of the opening."""
        s.no += 1; no = s.no * 7; r1 = r1 or r0; WAVE = s.wave; r0, r1, wide = r0 * s.z, r1 * s.z, wide * s.z; A, B = np.array(A, float) * s.z + s.o, np.array(B, float) * s.z + s.o; ax = B - A; ln = np.hypot(*ax); ax /= ln; n = np.array([-ax[1], ax[0]]); el = lambda c, r, a0, a1: np.array([c + n * r * math.cos(t) + ax * r * flat * math.sin(t) for t in np.radians(np.linspace(a0, a1, 40))]); p = np.concatenate([el(B, r1, 360, 180) if sleeve else el(B, r1, 0, 180), el(A, r0, 180, 360)]); sl, a = s.cut(p, 1.); m = s.mask(p, sl, a); s.shadow(m, sl, lift); yy, xx = np.mgrid[sl].astype(F) / K
        u = (xx - A[0]) * ax[0] + (yy - A[1]) * ax[1]; r = r0 + (r1 - r0) * np.clip(u / ln, 0, 1); z = np.clip(((xx - A[0]) * n[0] + (yy - A[1]) * n[1]) / r, -1, 1); th = np.arcsin(z); R = max(r0, r1); cnt = max(round(np.pi * R / (WAVE * .80)), 4); ph = th / np.pi * 2 * np.pi * cnt; tilt = th + (.62 * np.sin(ph) if rib else 0); nn = np.stack([n[0] * np.sin(tilt), n[1] * np.sin(tilt), np.cos(tilt)], -1); f = np.clip(nn @ LIGHT, 0, 1); edge = np.clip(np.minimum(u + r * flat, ln - u + (r * flat if sleeve else 0)), 0, 99); c = s.paint(xx, yy, np.minimum(edge, 9), color, math.degrees(math.atan2(*ax[::-1])) if ang is None else ang, no, flute=math.degrees(math.atan2(*ax[::-1]))); c = c * (.40 + .82 * f)[..., None]
        if rib: c = c * (1 - .30 * np.clip(-np.cos(ph), 0, 1) ** 2)[..., None]
        s.put(sl, m, c)
        if sleeve: return s                               # laid around something, so no opening shows
        p = el(B, r1, 0, 351); m = s.mask(p, sl, a); x, y = ((xx - B[0]) * n[0] + (yy - B[1]) * n[1]) / r1, ((xx - B[0]) * ax[0] + (yy - B[1]) * ax[1]) / (r1 * flat); rho, phi = np.hypot(x, y), np.arctan2(y, x)
        if cap: s.slab(p, cap if cap != "bare" else None, th=2., lift=0, at=0.); return s
        q = (1 - rho) * r1 / wide; w = .5 + .30 * np.sin(phi * round(2 * np.pi * r1 / WAVE)); wire = np.clip((.60 - np.abs(q - w) * wide) / .3 + .5, 0, 1)[..., None]; lin = np.clip(np.maximum(.55 - q * wide, .55 - np.abs(1 - q) * wide) / .15 + .5, 0, 1)[..., None]; c = rgb("#5A3418") * (1 - wire) + rgb("#DDAE72") * wire; c = c * (1 - lin) + rgb("#F0CB98") * lin; ins = np.clip((q - 1.) * wide / .2, 0, 1)[..., None]; dark = rgb(BARE) * (.30 + .30 * np.clip(-y, 0, 1))[..., None]; s.put(sl, m, c * (1 - ins) + dark * ins); return s

    def tape(s, line, w=9, ends=True, no=1):
        """A strip of brown paper tape, torn off at both ends."""
        A, B = (np.array(q, float) * s.z + s.o for q in (path(line)[0], path(line)[-1])); ax = (B - A) / np.hypot(*(B - A)); n = np.array([-ax[1], ax[0]]); w = w * s.z; k = 7; e = lambda c, d, sg: [c + n * w * (.5 - i / k) * sg + ax * d * (1.3 if i % 2 else 0) for i in range(k + 1)]; p = np.array(e(B, 1, 1) + e(A, -1, -1)); sl, a = s.cut(p, 1); m = s.mask(p, sl, a) * np.clip(s.A[sl], 0, 1); s.shadow(m, sl, .5, .4); yy, xx = np.mgrid[sl].astype(F) / K; u = (xx - A[0]) * ax[0] + (yy - A[1]) * ax[1]; v = (xx - A[0]) * n[0] + (yy - A[1]) * n[1]
        c = rgb("#B97F45") * (1 + .10 * cloudy(u * .3, v, 1.5, no + 60) + .10 * cloudy(u, v * .2, 5, no + 61) + .10 * np.exp(-((v / w + .18) / .12) ** 2))[..., None]; e = soft(m, .3); gy, gx = np.gradient(e, 1 / K); c = c * (1 + .22 * np.clip(gx * .6 + gy * .8, -1, 1))[..., None]; s.put(sl, m * .95, c); return s

    def punch(s, x, y, r=2.4):
        """A hole pushed through with a pencil: dark, with a torn bright rim."""
        x, y, r = x * s.z + s.o[0], y * s.z + s.o[1], r * s.z; q = np.array([polar((x, y), r * (1.22 + .22 * dice(k, x, y)), k * 24) for k in range(15)]); sl, a = s.cut(q, 1); m = s.mask(q, sl, a); s.put(sl, m, rgb("#E3B984") * np.ones(m.shape + (1,), F)); m = np.clip(soft(s.mask(disc(x, y, r), sl, a), .12), 0, 1); yy = np.mgrid[sl].astype(F)[0] / K; s.put(sl, m, rgb("#3A2010") * (.8 + .5 * np.clip((yy - y) / r, 0, 1))[..., None]); return s

    def string(s, line, w=1.5, color="#EFE0BE", lift=1.2):
        """Kitchen string, twisted."""
        w = w * s.z; p = even(path(line) * s.z + s.o, .4); sl, a = s.cut(p, w + 1); m = np.clip(s.stroke_(p, w, sl, a) * 1.6 - .3, 0, 1); s.shadow(m, sl, lift, .45); im = Image.new("F", (m.shape[1], m.shape[0]), 0); D = ImageDraw.Draw(im); [D.line([tuple(p[i] * K - a), tuple(p[i + 1] * K - a)], fill=float(i * .4), width=int(w * K + 6)) for i in range(len(p) - 1)]; yy, xx = np.mgrid[sl].astype(F) / K; t = np.asarray(im, F); c = rgb(color) * (.76 + .30 * np.sin((t + (yy - xx) * .4) * 2 * np.pi / 1.7))[..., None]; e = soft(m, .35); gy, gx = np.gradient(e, 1 / K); s.put(sl, m, c * (1 + .35 * np.clip(gx * .6 + gy * .8, -1, 1))[..., None]); return s

    def wall(s, pts, color="#3A2413"):
        """What one sees through a hole: the dark inside, or the lamp."""
        pts = path(pts) * s.z + s.o; sl, a = s.cut(pts, .5); m = s.mask(pts, sl, a); s.put(sl, m, rgb(color) * np.ones(m.shape + (1,), F))
        if s.G is not None: s.G[sl] = np.maximum(s.G[sl], m)
        return s

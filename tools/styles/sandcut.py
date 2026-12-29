"""Things packed of damp sand and carved, in low sun from the upper left. One height map for a whole thing, so that every edge catches the light and every cut and step throws its real shadow. Dry sand is warm and pale, wet sand clearly darker: it lies in cuts and second parts. Finds are set in: sea glass, shells, smooth pebbles, a flag of red paper.
pack: a block or a round body of sand up to a height. carve: a recess with a level floor. line: a groove. chew: a corner that has crumbled away. loose: sand at the foot. glass, shell, stone, paper: finds. Units of 108, y down. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image
from glazier import F, rgb, cloudy, path, arc, disc, turned, joined
from needle import even
from topiary import rr, polar
from wax import Sheet
from furnace import step, drawn, puff

lin = lambda h: rgb(h) ** 2.2
SUN = np.array([-.62, -.62, .48], F); SUN = SUN / np.sqrt((SUN * SUN).sum())
DRY, WET = lin("#E2CE9C"), lin("#766045")
SEA, GREEN, RED, WHITE = "#1272BC", "#189C7A", "#D8301F", "#FFF6E6"
bar = lambda line, w: dict(line=line, w=w)                      # a bar with round ends


def soften(p, r=1.5):
    """An outline with its corners worn a little round."""
    p = even(path(p), .4, True); i = np.arange(-int(8 * r), int(8 * r) + 1) * .4; g = np.exp(-(i / r) ** 2 / 2); g /= g.sum(); m = len(i) // 2; q = np.concatenate([p[-m:], p, p[:m]]); return np.stack([np.convolve(q[:, j], g, "valid") for j in (0, 1)], 1)


class Sand(Sheet):
    def __init__(s, w=146, h=142, k=9, o=13):
        super().__init__(w=w, h=h, k=k, o=o); z = (s.H, s.W); s.Z, s.D, s.R, s.On, s.Gl = (np.zeros(z, F) for _ in range(5)); s.Cf = np.zeros(z + (3,), F); s.In = np.zeros(z, F); s.sun, s.sky, s.warm = (1.72, 1.55, 1.26), (.17, .20, .34), (.10, .07, .04); s.pale = 0.; s.big = 9      # height; how wet; how rough; where a find lies; how much it mirrors; its color; light that comes through it

    def dim(s, h, r):
        """A soft copy, by a bell of r units; the border is carried on outward."""
        i = np.arange(-int(3 * r * s.k) - 1, int(3 * r * s.k) + 2) / s.k; g = np.exp(-(i / r) ** 2 / 2); g /= g.sum(); m = len(g) // 2
        for _ in (0, 1): p = np.pad(h, ((m, m), (0, 0)), mode="edge"); n = p.shape[0] + len(g) - 1; h = np.fft.irfft(np.fft.rfft(p, n, axis=0) * np.fft.rfft(g, n)[:, None], n, axis=0)[2 * m:][:h.shape[0]].T
        return h.astype(F)

    def field(s, pts, holes=(), more=2.):
        """How far each spot lies inside a shape or a bar."""
        s.no += 1
        if not isinstance(pts, dict): p = path(pts); a, b, sl = s.cut(p, more); d, x, y = s.far([p, *[path(h) for h in holes]], a, b); return d, x, y, sl, p
        p = path(pts["line"]); w = pts["w"] / 2; a, b, sl = s.cut(np.concatenate([p - w, p + w]), more); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]].astype(F); x, y = (xx + .5) / s.k - s.o, (yy + .5) / s.k - s.o; d = np.full(x.shape, 1e9, F)
        for u, v in zip(p, p[1:]): q = v - u; t = np.clip(((x - u[0]) * q[0] + (y - u[1]) * q[1]) / max(q @ q, 1e-6), 0, 1); d = np.minimum(d, np.hypot(x - u[0] - t * q[0], y - u[1] - t * q[1]))
        return (w - d).astype(F), x, y, sl, p

    def uneven(s, d, x, y, much=1.): return d + much * (.30 * cloudy(x, y, 1.3, s.no * 5) + .75 * cloudy(x, y, 6.5, s.no * 5 + 1))      # an edge of grains is never a clean line

    def pack(s, pts, top=8., low=0., edge=2., swell=0., wide=0., wet=0., holes=(), chew=(), lean=(0, 0), rough=0., tube=None, lump=0.):
        """top: how high its face lies. swell: how much a round body rises above that, like a blown skin; wide: how flat it stays. chew: (x, y, r) where it has crumbled."""
        d, x, y, sl, p = s.field(pts, holes); d = s.uneven(d, x, y); worn = np.zeros_like(d)
        for u, v, r in chew: e = np.hypot(x - u, y - v) - r * (1 + .55 * cloudy(x, y, r * .55, s.no + 40) + .25 * cloudy(x, y, 1.6, s.no + 41)); d = np.minimum(d, e + .35 * r); worn = np.maximum(worn, step(.45 * r, .1 * r, e))
        on = np.clip(d * s.k + .5, 0, 1); t = np.clip(d / edge, 0, 1); h = low + (top - low) * (t * (2 - t)) ** .8
        if swell: u = np.sqrt(np.maximum(puff(on, s.k, wide or 60.), 0)); h = h + swell * u / max(float(u.max()), 1e-3)
        if tube: x0, w0, y0, w1, y1 = tube; q = np.clip((x - x0) / np.maximum(w0 + (w1 - w0) * (y - y0) / (y1 - y0), .1), -1, 1); h = h + w0 * .9 * np.sqrt(1 - .97 * q * q) * np.clip(d / .8, 0, 1)      # a bucket turned over: middle, half its width at two heights
        if lump: h = h + lump * (cloudy(x, y, 4.2, s.no + 50) + .6 * cloudy(x, y, 1.9, s.no + 51)) * np.clip(d / 1.5, 0, 1)
        if any(lean): h = h + lean[0] * (x - p[:, 0].mean()) + lean[1] * (y - p[:, 1].mean())
        h = h - worn * (1.4 + 1.8 * cloudy(x, y, 1.7, s.no + 42) + 1.2 * cloudy(x, y, .8, s.no + 43))
        s.Z[sl] = s.Z[sl] * (1 - on) + np.maximum(h, 0) * on; s.D[sl] = s.D[sl] * (1 - on) + wet * on; s.R[sl] = s.R[sl] * (1 - on) + np.maximum(rough, worn) * on; s.On[sl] *= 1 - on; s.U[sl] = np.maximum(s.U[sl], on); return s

    def carve(s, pts, deep=3., wet=1., wall=.55, holes=(), to=None):
        """to: down to this height instead of by a depth."""
        d, x, y, sl, _ = s.field(pts, holes); d = s.uneven(d, x, y, .6); t = step(0, wall, d); s.Z[sl] = s.Z[sl] - deep * t if to is None else s.Z[sl] * (1 - t) + to * t; s.D[sl] = np.maximum(s.D[sl], wet * step(-.05, .25, d)) if wet else s.D[sl]; return s

    def line(s, l, w=2., deep=1.6, wet=.8):
        """A groove, drawn with a stick: round at the bottom, a small ridge of pushed sand beside it."""
        d, x, y, sl, _ = s.field(bar(l, w), more=3.); d = s.uneven(d, x, y, .5); on = s.U[sl] * (1 - s.On[sl]); q = np.clip(d / (w / 2), 0, 1); s.Z[sl] += (-deep * np.sqrt(q * (2 - q)) + .22 * np.exp(-((d + .45) / .35) ** 2)) * on; s.D[sl] = np.maximum(s.D[sl], wet * step(-.1, .3, d) * on); return s

    def skirt(s, x0, x1, y, h=8., z=14., no=1, wet=0.):
        """A low, uneven heap of loose sand at the foot; it covers the lower edge of what stands in it."""
        g = np.random.default_rng(no); t = np.linspace(0, 1, 90); a = np.clip(4 * t * (1 - t), 0, 1) ** .55; up = sum(g.uniform(.5, 1) * np.sin(2 * np.pi * (t * f + g.random())) for f in (1.3, 2.4, 4.1)) / 4.2; top = y - h * a * (.72 + .42 * up) - .3; X = x0 + (x1 - x0) * t
        s.pack(joined(np.stack([X, top], 1), np.stack([X, y + 2.4 * np.sqrt(np.clip(4 * t * (1 - t), 0, 1))], 1)[::-1]), z, low=z * .55, edge=h * .5, rough=.9, lump=2.6, lean=(0, .35), wet=wet)
        for i, u in enumerate((-.045, 1.05, -.01, 1.015, .97, .03)): q = (1.5, 1.7, 2.2, 2., 2.4, 2.3)[i]; s.pack(arc(x0 + (x1 - x0) * u, y + 1.2 - q * .5, q, 0, 330, q * .85, 14), z * .6, low=z * .3, edge=.8, swell=q, rough=.5)
        for i in range(8): u = g.uniform(.05, .95); q = g.uniform(.9, 2.3); v = y - h * .45 * np.interp(u, t, a) * g.uniform(-.2, 1); s.pack(arc(x0 + (x1 - x0) * u, v, q, 0, 330, q * .85, 12), z + .6, low=z * .8, edge=.6, swell=q * .8, rough=.8)
        return s

    def merlons(s, x0, x1, y, n, h=7., z=9., gap=.8, **q):
        """A row of battlements, as a bucket leaves them."""
        w = (x1 - x0) / (n + (n - 1) * gap)
        for i in range(n): a = x0 + i * w * (1 + gap); s.pack(soften([(a + .3, y - h), (a + w - .3, y - h), (a + w + .2, y + 3), (a - .2, y + 3)], .7), z, **q)
        return s

    def loose(s, x0, x1, y, n=14, r=(.7, 1.9), wet=0., no=1):
        """Loose sand that fell to the foot."""
        g = np.random.default_rng(no)
        for i in range(n): u = g.uniform(x0, x1); q = g.uniform(*r) * (1 if g.random() < .4 else .7); v = y - q * .55 + g.uniform(-.6, .4); z0 = float(s.Z[min(max(int((v + s.o) * s.k), 0), s.H - 1), min(max(int((u + s.o) * s.k), 0), s.W - 1)]); s.pack(arc(u, v, q, 0, 330, q * .8, 12), z0 + .8, low=z0, edge=.5, swell=q, wet=wet, rough=.5)
        return s

    # ---- finds
    def find(s, pts, color, top, swell, edge, gloss, through=0., holes=(), wide=0.):
        d, x, y, sl, p = s.field(pts, holes); on = np.clip(d * s.k + .5, 0, 1); t = np.clip(d / edge, 0, 1); q = np.clip(d / (wide or max(float(d.max()), 1e-3)), 0, 1); h = top - edge * .6 * (1 - np.sqrt(t * (2 - t))) + swell * np.sqrt(q * (2 - q)); e = np.clip(-d, 0, 9); s.D[sl] = np.maximum(s.D[sl], .7 * np.exp(-(e / .8) ** 2) * s.U[sl])
        s.Z[sl] = s.Z[sl] * (1 - on) + h * on; s.On[sl] = np.maximum(s.On[sl], on); s.U[sl] = np.maximum(s.U[sl], on); C = color if isinstance(color, np.ndarray) and color.ndim == 3 else np.broadcast_to(lin(color), d.shape + (3,)); s.Cf[sl] = s.Cf[sl] * (1 - on[..., None]) + C * on[..., None]; s.Gl[sl] = s.Gl[sl] * (1 - on) + gloss * on
        m, z = (p.min(0) + p.max(0)) / 2, max(np.ptp(p, axis=0).max() / 2, 1e-3); s.In[sl] = s.In[sl] * (1 - on) + through * np.clip(.42 + .62 * ((x - m[0]) * .7 + (y - m[1]) * .7) / z, 0, 1) * on; return d, x, y, sl, on

    def glass(s, pts, color, top=8., swell=3., gloss=.35): s.find(pts, color, top, swell, 1.2, gloss, 1.); return s       # worn by the sea: frosted, light comes through
    def stone(s, pts, color, top=8., swell=4., gloss=.45): s.find(pts, color, top, swell, 1.2, gloss, .12); return s
    def shell(s, x, y, r, top=8., a=0., ribs=9):
        """A cockle, seen from outside."""
        t = np.radians(np.linspace(-205, 25, 60)); q = [(x + r * math.cos(v) * (1 + .035 * math.cos((v + math.pi / 2) * ribs * 1.56)), y - r * .08 + r * .98 * math.sin(v) * (1 + .035 * math.cos((v + math.pi / 2) * ribs * 1.56))) for v in t]; p = turned(joined(q, [(x + r * .28, y + r * .86), (x - r * .28, y + r * .86)]), a, (x, y)); d, u, v, sl, on = s.find(soften(p, max(.05 * r, .3)), WHITE, top, r * .45, .9, .10, .25)
        c = turned([(x, y + r * .95)], a, (x, y))[0]; w = np.arctan2(u - c[0], c[1] - v) - math.radians(a); z = np.hypot(u - c[0], v - c[1]) / (1.95 * r); rib = np.cos(w * ribs * 3.0); s.Z[sl] += .055 * r * rib * on * step(.12, .5, z); s.Cf[sl] *= (1 - on * .30 * step(.35, -.8, rib) * step(.15, .4, z))[..., None] * (1 - on[..., None] * .5 * np.array([.10, .34, .50], F) * (np.exp(-((z - .30) / .16) ** 2) + .4 * np.exp(-((z - .74) / .05) ** 2))[..., None]); return s

    def paper(s, pts, color=RED, top=9., wave=()):
        """A piece of paper; wave: (x, y, way, how long, how high) of its folds in the wind."""
        d, x, y, sl, on = s.find(pts, color, top, 0, .25, .03, .22)
        if wave: u, v, a, n, h = wave; s.Z[sl] += on * h * np.sin(((x - u) * math.cos(math.radians(a)) + (y - v) * math.sin(math.radians(a))) * 2 * math.pi / n)
        return s

    def finish(s, *_):
        k = s.k; yy, xx = np.mgrid[0:s.H, 0:s.W].astype(F); x, y = (xx + .5) / k - s.o, (yy + .5) / k - s.o; sand = 1 - s.On; g = np.random.default_rng(7); r1 = s.dim(g.standard_normal(s.Z.shape).astype(F), .17); r1 /= r1.std(); r2 = s.dim(g.standard_normal(s.Z.shape).astype(F), .42); r2 /= r2.std()
        Z = s.dim(s.Z, .13); G = Z + sand * ((.060 + .10 * s.R) * r1 + (.045 + .16 * s.R) * r2 + .22 * cloudy(x, y, 9, 3) + .10 * cloudy(x, y, 2.2, 4) + .10 * cloudy((x - y * .35) / 9, (y + x * .35) * 1.0, 1.5, 6)); gy, gx = np.gradient(G, 1 / k); gx, gy = np.clip(gx, -3.2, 3.2), np.clip(gy, -3.2, 3.2); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.sqrt((n * n).sum(-1, keepdims=True)); f = np.clip(n @ SUN, 0, 1)
        # shadows: a spot is dark if on its way to the sun something stands higher than the ray
        tan, lit = SUN[2] / math.hypot(SUN[0], SUN[1]), np.zeros_like(Z); hard = (.72, .9, 1.08, 1.28); hid = [np.full_like(Z, -9.) for _ in hard]
        for i in range(1, 36):
            t = .34 * i * (1 + i * .018); q = round(t * k * .7071); up = np.zeros_like(Z); up[q:, q:] = Z[:-q, :-q]
            for h, e in zip(hid, hard): np.maximum(h, up - Z - t * tan * e, out=h)
        for h in hid: lit += 1 - step(-.05, .35, h)
        lit /= len(hard); ao = np.clip(1 - .13 * np.clip(s.dim(Z, 1.6) - Z, 0, 9) - .05 * np.clip(s.dim(Z, 5.) - Z, 0, 9), .3, 1)
        w = np.clip(s.D + .10 * cloudy(x, y, 5, 8) * (s.D > .05), 0, 1)[..., None]; A = DRY * (1 - w) + WET * w; low = step(24, 0, np.max(np.where(s.U > .5, y, 0)) - y)[..., None]; A = A * (1 - .12 * low * (1 - w)) * (1 + .055 * r1 + .035 * r2 + .10 * cloudy(x, y, 14, 9))[..., None]; r3 = s.dim(g.standard_normal(s.Z.shape).astype(F), .15); r3 /= r3.std(); A = A * (1 - .50 * step(1.9, 2.5, r3) + .30 * step(-2.1, -2.7, r3))[..., None]      # single dark and pale grains
        A = A * (1 - s.pale) + s.pale * 1.1 * A.mean(-1, keepdims=True); sun, sky, warm = (np.array(v, F) for v in (s.sun, s.sky, s.warm)); face = (lit * f ** .85)[..., None]; C = A * (face * sun + ao[..., None] * (sky + warm * np.clip(.4 + n[..., 1:2] * .8, 0, 1)))
        # coarse grains: many small ones, and a few that can still be seen on a home
        g = np.random.default_rng(23); A = A.copy(); spots = np.argwhere((s.U[::9, ::9] > .98) & (s.On[::9, ::9] < .02)) * 9
        for i, r in enumerate(np.r_[g.uniform(1.25, 1.6, s.big), g.uniform(.30, .75, int(len(spots) / 38))]):
            v, u = spots[g.integers(len(spots))]; m = int(r * k * 1.5) + 2; t = np.s_[max(v - m, 0):v + m, max(u - m, 0):u + m]; e = np.hypot((xx[t] - u) / k, (yy[t] - v) / k * g.uniform(1, 1.3)) + r * .5 * cloudy(x[t], y[t], r * .9, i) ; q = (step(r, r * .72, e) * sand[t] * step(.6, .95, s.dim(s.On[t], .1) * 0 + 1))[..., None]; A[t] = A[t] * (1 - q) + lin(("#4C4038", "#FFFDF4", "#6B5546", "#FFFFFF")[i % 4]) * (.9 + .5 * np.clip(-(xx[t] - u + yy[t] - v) / (k * r * 2), -.5, .5))[..., None] * q
        C = A * (face * sun + ao[..., None] * (sky + warm * np.clip(.4 + n[..., 1:2] * .8, 0, 1)))
        # finds
        B = s.Cf * (face * sun * .95 + ao[..., None] * (sky * 1.15 + .10)); B = B + s.Cf ** .72 * (s.In * (.35 + .65 * lit))[..., None] * .46; hv = SUN + np.array([0, 0, 1.], F); hv /= np.sqrt((hv * hv).sum()); sp = np.clip(n @ hv, 0, 1); B = B + (s.Gl * (1.1 * sp ** 34 + .26 * sp ** 5) * (.25 + .75 * lit))[..., None]
        C = C * sand[..., None] + B * s.On[..., None]; m = np.maximum(C.max(-1, keepdims=True), 1e-4); C = C * 1.14 * (1 - np.exp(-1.30 * m)) / m; return np.clip(C, 0, 1) ** (1 / 2.2), np.clip(s.U, 0, 1), np.ones_like(s.U)

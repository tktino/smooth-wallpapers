"""Things of blown glass, standing before a bright window. Nothing is painted on: each part takes light away, the more glass one looks through the more, and what is left comes through. So a rim is deep, the middle of a thin wall is clear, and the far wall, the handle behind and the other side of a ring show through by themselves.
part: a hollow body with a wall, or a solid one. rod: a solid rod, drawn out while soft. thread: a fine line of milk glass laid on. Units of 108, y down; later parts lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, rgb, dice, cloudy, path, arc, disc, box, turned, joined
from needle import even
from topiary import rr, polar
from corrugated import star, gear
from wax import Sheet

COBALT, AMBER, BOTTLE, RUBY, SMOKE, SEA, CLEAR, MILK = "#0E2FA8", "#C8620A", "#0F6236", "#A00D22", "#4A3172", "#0A7F7C", "#B9D3D6", "#FFF8EA"
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bell = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
DEEP = 15.                                                     # so much glass, in units, gives a color its full depth
grown = lambda a, shape: np.asarray(Image.fromarray(a.astype(F)).resize((shape[1], shape[0]), Image.BICUBIC), F)


def puff(on, k, flat):
    """The square of the height of a skin blown up over a shape: a disc becomes half a ball. flat: how high it may grow at most."""
    H, W = on.shape; sizes = [(H, W)]
    while min(sizes[-1]) > 24: sizes.append((-(-sizes[-1][0] // 2), -(-sizes[-1][1] // 2)))
    u = None
    for h, w in sizes[::-1]:
        m = (np.asarray(Image.fromarray(on.astype(F)).resize((w, h), Image.BOX), F) > .5).astype(F); e = H / h / k; u = np.zeros((h, w), F) if u is None else grown(u, (h, w)) * m; c = 4 + e * e * 4 / flat ** 2
        for _ in range(140 if min(h, w) < 60 else 60 if h < H else 24): p = np.pad(u, 1); u = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * e * e) / c * m
    return u


def hand(p, much=.35, no=1):
    """An outline as a hand makes it: never quite even."""
    p = even(p, .8, True); t = np.roll(p, -2, 0) - np.roll(p, 2, 0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; w = 2 * np.pi * np.arange(len(p)) / len(p); r = np.random.default_rng(no); return p + np.stack([-t[:, 1], t[:, 0]], 1) * (much * sum(np.sin(w * n + r.uniform(0, 6)) * r.uniform(.4, 1) / 1.4 for n in (2, 3, 5)))[:, None]


def drawn(line, *w):
    """The outline of a rod along a line; w: how thick it is from its start to its end, at even steps."""
    p = even(line, .7); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); z = np.linspace(0, len(w) - 1, len(p)); i = np.minimum(z.astype(int), max(len(w) - 2, 0)); f = z - i; f = f * f * (3 - 2 * f); q = np.array([*w, w[-1]], float); h = ((q[i] * (1 - f) + q[i + 1] * f) / 2)[:, None]
    g = lambda v: math.degrees(math.atan2(v[1], v[0])); a, b = g(p[1] - p[0]), g(p[-1] - p[-2]); return joined(arc(*p[0], float(h[0, 0]), a + 90, a + 270)[1:-1], p - n * h, arc(*p[-1], float(h[-1, 0]), b - 90, b + 90)[1:-1], (p + n * h)[::-1])


def inside(p, soft=.6):
    """A field: 1 inside an outline."""
    def f(x, y):
        x0, y0, k = x[0, 0], y[0, 0], float(1 / (x[0, 1] - x[0, 0])); im = Image.new("L", x.shape[::-1], 0); ImageDraw.Draw(im).polygon([tuple(v) for v in (path(p) - (x0, y0)) * k], fill=255); return np.asarray(im.filter(ImageFilter.GaussianBlur(soft * k)), F) / 255
    return f


def bent(line, r=5):
    """A line with its corners rounded."""
    p = path(line); out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = a - b, c - b; t = np.linspace(0, 1, 9)[:, None]; g, h = b + u / np.hypot(*u) * r, b + v / np.hypot(*v) * r; out += list((1 - t) ** 2 * g + 2 * t * (1 - t) * b + t * t * h)
    return np.array(out + [p[-1]])


class Glass(Sheet):
    def __init__(s, w=134, h=134, k=9, o=8): super().__init__(w=w, h=h, k=k, o=o); z = (s.H, s.W); s.ink = COBALT; s.D, s.K, s.G = np.zeros(z + (3,), F), np.ones(z, F), np.zeros(z + (3,), F)

    def mask(s, ps, a, b):
        im = Image.new("L", ((b[0] - a[0]) * 3, (b[1] - a[1]) * 3), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in ((path(p) + s.o) * s.k - a) * 3], fill=0 if n else 255) for n, p in enumerate(ps)]; return np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255

    def part(s, pts, color=CLEAR, wall=None, holes=(), flat=40., much=1., cloud=None, uneven=.35, shine=1., at=(-.52, -.62), size=(.10, .34), bubbles=0, glow=1., bend=1., fuse=.5):
        """wall: how thick; without it the part is solid. much: how strongly it is colored, a number or a field over x, y. cloud: (color, field) a second color that drifts in it. at, size: where the window shines on it, and how wide and high it is there. glow: the light that gathers where it leaves. fuse: how much of the thinner glass counts where two parts are melted together. Clear parts get a rim of s.ink, the one color of the thing."""
        s.no += 1; no = s.no * 13; uneven = uneven * np.clip(np.ptp(path(pts), axis=0).min() / 30, .12, 1); p = hand(path(pts), uneven, no) if uneven else path(pts); hs = [hand(path(h), uneven, no + 1) if uneven else path(h) for h in holes]; a, b, sl = s.cut(p, 3.); on = s.mask([p, *hs], a, b); d, x, y = s.far([p, *hs], a, b); k = s.k; u = puff(on > .5, k, flat)
        q = np.pad(u, 1, mode="edge"); u = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 4 * q[1:-1, 1:-1]) / 8; gy, gx = np.gradient(u, 1 / k); h = np.sqrt(np.maximum(u, 0)); wob = .05 * h
        nx, ny, nz = -gx / 2 + wob * cloudy(x, y, 11, no), -gy / 2 + wob * cloudy(x, y, 11, no + 1), h + .02; l = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / l, ny / l, nz / l; e = np.hypot(nx, ny); far = (nx * .6 + ny * .8)
        striae = 1 + .16 * cloudy(x * .9 + y * .3, y * .25 - x * .1, 3.4, no + 3) + .14 * cloudy(x, y, 13, no + 4)
        if wall: w = wall * (1 + .30 * cloudy(x, y, 24, no + 5)); hi = np.sqrt(np.maximum(puff(d > wall, k, flat), 0)); long = np.maximum(2 * (h - hi), 2 * w * np.clip(d / wall, 0, 1)); t = d / wall
        else: long = 2 * h + 11 * step(.62, .97, e) * np.clip(h.max() / 5, .35, 1); t = None       # near its edge a solid piece throws the light a long way through itself
        long = long * striae * on; m = much(x, y) if callable(much) else much; sig = -np.log(np.maximum(rgb(color), .004)) / DEEP; S = sig * np.asarray(m, F)[..., None] if np.ndim(m) else sig * m; S = np.broadcast_to(S, on.shape + (3,)).copy()
        if cloud: S += -np.log(np.maximum(rgb(cloud[0]), .004)) / DEEP * cloud[1](x, y)[..., None]
        T = np.exp(-S * long[..., None])
        # what lies behind is seen bent, most through a solid part and near a rim
        if s.U[sl].any() and bend:
            push = bend * on * (9 * e ** 3 if t is None else 5 * e ** 2 * step(1.25, .3, t) + .8 * e); yy, xx = np.mgrid[0:on.shape[0], 0:on.shape[1]]; j, i = np.clip((yy - ny * push * k).astype(int), 0, on.shape[0] - 1), np.clip((xx - nx * push * k).astype(int), 0, on.shape[1] - 1)
            for q in (s.D, s.K, s.G): q[sl] = q[sl][j, i]
        # edges: where the light is thrown aside, the dark of the room shows
        line = .62 * step(.78, 1., e) if t is None else (.62 * bell(t, 0, .20) + .40 * bell(t, 1., .13) * step(.30, .8, e)) + .10 * step(.7, 1., e)
        new = S * long[..., None]
        if color == CLEAR: new = new + -np.log(np.maximum(rgb(s.ink), .004)) * (.80 * step(2.9, .5, d) * on)[..., None]
        s.D[sl] = np.maximum(s.D[sl], new) + fuse * np.minimum(s.D[sl], new); s.K[sl] *= 1 - on * line * (1 - .35 * np.clip(far, 0, 1)); s.G[sl] *= T * (1 - .25 * on)[..., None]
        tint = np.exp(-sig * np.mean(m) * 5.); mid, hf = (p.min(0) + p.max(0)) / 2, max(np.ptp(p, axis=0).min() / 2, 1.); size_ = np.clip(hf / 22, .25, 1)
        g = glow * np.exp(-((nx - .47) ** 2 + (ny - .60) ** 2) / .055) * (.55 if t is None else .42) * size_ ** .5; edge_ = .30 * bell(e, .90, .05) * np.clip(far, 0, 1) ** 1.5 if t is None else .42 * bell(t, .55, .20) * np.clip(far, 0, 1) ** 1.3 + .16 * bell(t, .5, .2) * np.clip(-far, 0, 1)
        s.G[sl] += (on * (g + edge_ * glow))[..., None] * (tint * .85 + .10)
        # the window on its skin: one bent, soft shape, and a faint long one along the edge
        rx, ry = 2 * nz * nx + .05 * cloudy(x, y, 7, no + 7), 2 * nz * ny + .05 * cloudy(x, y, 7, no + 8); c, v = rx - at[0], ry - at[1]; al, ac = c * .55 + v * .83, -c * .83 + v * .55; W = step(0, .11, size[0] - np.abs(al - .30 * ac * ac)) * step(0, .22, size[1] - np.abs(ac)) * (.62 + .38 * step(size[1], -size[1], ac)); side = bell(rx, -.93, .10) * step(.75, .1, np.abs(ry))
        s.G[sl] += (on * shine * (.92 * W * size_ ** .4 + .22 * side))[..., None] * np.array([.97, .99, 1.], F)
        r = np.random.default_rng(no); ok = np.argwhere((on[::4, ::4] > .9) & (nz[::4, ::4] > .5) & (h[::4, ::4] > 3)) * 4
        for _ in range(bubbles if len(ok) else 0):
            i, j = ok[r.integers(len(ok))]; q = r.choice([.5, .8, 1.3, 2.]) * r.uniform(.8, 1.2); dx, dy = x - x[i, j], (y - y[i, j]) * r.uniform(.75, 1.); z = np.hypot(dx, dy) / q; f = (dx * .6 + dy * .8) / q; s.K[sl] *= 1 - .42 * bell(z, .9, .16) * np.clip(.7 - f, 0, 1); s.G[sl] += (bell(z, .72, .2) * np.clip(f, 0, 1) * .40 + .7 * np.exp(-((dx + q * .3) ** 2 + (dy + q * .35) ** 2) / (q * .2) ** 2))[..., None] * (tint * .5 + .5)
        s.U[sl] = np.maximum(s.U[sl], on); return s

    def rod(s, line, w, color=CLEAR, **q): return s.part(drawn(line, *(w if np.ndim(w) else (w,))), color, **{"uneven": .15, "size": (.09, .9), "glow": .8, **q})

    def milk(s, pts, color=MILK, holes=(), pen=None):
        """A piece of milk glass laid on: one cannot look through it. pen: pts is a line, drawn so thick, one number or several from start to end."""
        s.no += 1; p = path(pts) if pen is None else even(path(pts), .25); w = np.atleast_1d(pen or 0); a, b, sl = s.cut(p, 3. + max(w) / 2); im = Image.new("L", ((b[0] - a[0]) * 3, (b[1] - a[1]) * 3), 0); D = ImageDraw.Draw(im)
        for (cx, cy), q in zip(((p + s.o) * s.k - a) * 3, np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w) * s.k * 1.5) if pen is not None else (): D.ellipse([cx - q, cy - q, cx + q, cy + q], fill=255)
        on = s.mask([p, *holes], a, b) if pen is None else np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255; u = puff(on > .5, s.k, 40.); u = (np.pad(u, 1)[:-2, 1:-1] + np.pad(u, 1)[2:, 1:-1] + 2 * u) / 4; gy, gx = np.gradient(u, 1 / s.k); h = np.sqrt(np.maximum(u, 0)) + .05; l = np.sqrt(gx * gx / 4 + gy * gy / 4 + h * h); n = (-gx / 2 / l, -gy / 2 / l, h / l); f = np.clip(.80 - .16 * (n[0] * .6 + n[1] * .8) + .10 * n[2], 0, 1.) + .35 * step(.90, .97, -n[0] * .45 - n[1] * .55 + n[2] * .70)
        sh = np.roll(on, (round(1.2 * s.k), round(.9 * s.k)), (0, 1)); s.K[sl] *= 1 - .35 * s.soft(sh, .9) * (1 - on) * (s.U[sl] > .5); s.G[sl] *= (1 - on)[..., None]; s.K[sl] *= 1 - on; s.G[sl] += (on * f)[..., None] * rgb(color) * .93; s.U[sl] = np.maximum(s.U[sl], on); return s

    def thread(s, line, w=1.2, much=.8, color=MILK):
        s.no += 1; p = even(path(line), .3); a, b, sl = s.cut(p, w + 1); im = Image.new("L", (b[0] - a[0], b[1] - a[1]), 0); D = ImageDraw.Draw(im); n = len(p); r = w / 2 * s.k * (.55 + .45 * np.sin(np.linspace(0, np.pi, n)) ** .5)
        for (u, v), q in zip((p + s.o) * s.k - a, r): D.ellipse([u - q, v - q, u + q, v + q], fill=255)
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.12 * s.k)), F) / 255 * much * (s.U[sl] > .5); s.K[sl] *= 1 - m; s.G[sl] = s.G[sl] * (1 - m[..., None]) + (m * (.72 + .28 * s.soft(m, .25)))[..., None] * rgb(color); return s

    def finish(s, *_):
        y, x = np.mgrid[0:s.H, 0:s.W].astype(F) / s.k - s.o; B = (.94 + .10 * np.clip((x * .6 + y * .8 - 80) / 80, -1, 1))[..., None] * np.array([.985, .995, 1.0], F)       # the light behind
        C = B * np.exp(-s.D) * s.K[..., None] + s.G; return np.clip(1 - np.exp(-np.maximum(C, 0) ** 1.55 * 2.9), 0, 1) ** .95 * .99, s.U, np.ones_like(s.U)

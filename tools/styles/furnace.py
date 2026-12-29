"""Things blown from thick glass at the flame, two colors flowing in each, light coming through them.
blow: one gather of glass, puffed up inside its outline; it is bright where one looks straight through the wall and deep where one looks along it, light gathers on the side away from the lamp, a window shines on it once. pull: a rod drawn out while soft. Colors run through each other as bands, combed bands, swirls or halves. Light from the upper left. Units of 108, y down; later pieces lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, rgb, dice, cloudy, path, arc, disc, box, turned, joined
from needle import even
from topiary import rr, polar
from corrugated import star, gear
from wax import Sheet

RUBY, ROSE, AMBER, HONEY, LEAF, EMERALD, SEA, AQUA, COBALT, VIOLET, SMOKE, MILK = "#DC1536", "#F2588F", "#F78A0A", "#FFC02A", "#7CC62C", "#0C9C58", "#10BBAA", "#4CC6EE", "#2450E0", "#8438D0", "#3D3658", "#FFF3DE"
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
LAMP = np.array([-.60, -.80], F)


def grown(a, shape): return np.asarray(Image.fromarray(a.astype(F)).resize((shape[1], shape[0]), Image.BICUBIC), F)


def puff(on, k, flat):
    """The square of the height of a skin blown up over a shape: a disc becomes half a ball. flat: how high it may grow at most."""
    H, W = on.shape; sizes = [(H, W)]
    while min(sizes[-1]) > 24: sizes.append((-(-sizes[-1][0] // 2), -(-sizes[-1][1] // 2)))
    u = None
    for h, w in sizes[::-1]:
        m = (np.asarray(Image.fromarray(on.astype(F)).resize((w, h), Image.BOX), F) > .5).astype(F); e = H / h / k; u = np.zeros((h, w), F) if u is None else grown(u, (h, w)) * m; c = 4 + e * e * 4 / flat ** 2
        for _ in range(140 if min(h, w) < 60 else 60 if h < H else 24):
            p = np.pad(u, 1); u = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * e * e) / c * m
    return u


# ---- How two colors lie in a piece: each gives 0 for the first and 1 for the second
def edge(v, s=.45): return np.clip(v / s + .5, 0, 1)
def veil(z, w, fade=.62):
    """A ribbon of color w wide: a clear edge on one side, thinning out toward the other."""
    return edge(z, .7) * (1 - step(1 - fade, 1.02, z / w))
def bands(ang=0, gap=16., share=.75, wave=0., long=30., at=0., fade=.62):
    """Ribbons; wave: combed into arches, as with a hook through soft glass."""
    a = math.radians(ang)
    def f(x, y, no): u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); u = u + 3 * cloudy(u, v, 20, no + 2); v = v - wave * np.abs(np.sin(np.pi * u / long)) ** .8 + 5 * cloudy(u, v, 30, no) + at; return veil(np.mod(v / gap, 1) * gap, share * gap, fade)
    return f
def swirl(cx, cy, n=4, twist=9., share=.8, a=0., inner=0., fade=.7):
    def f(x, y, no): r = np.hypot(x - cx, y - cy); t = np.mod((np.arctan2(y - cy, x - cx) + math.radians(a)) / (2 * np.pi) * n + r * twist / 200 * n / 5 + .22 * cloudy(x, y, 18, no), 1); w = 2 * np.pi * np.maximum(r, 1) / n; return veil(t * w, share * w, fade) * step(inner, inner + 4, r)
    return f
def half(ang=0, at=59., wave=5., long=34.):
    """The second color below a line, running into the first."""
    a = math.radians(ang)
    def f(x, y, no): u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); return edge(v - at - wave * np.sin(u * 2 * np.pi / long) - wave * .7 * cloudy(u, v, 13, no), .8)
    return f
def spot(*ps):
    """The second color inside outlines."""
    def f(x, y, no):
        x0, y0, k = x[0, 0], y[0, 0], float(1 / (x[0, 1] - x[0, 0])); im = Image.new("L", (x.shape[1] * 2, x.shape[0] * 2), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in (path(p) - (x0, y0)) * k * 2], fill=255) for p in ps]; return np.asarray(im.filter(ImageFilter.GaussianBlur(.18 * k)).resize(x.shape[::-1], Image.BOX), F) / 255
    return f


def pulled(line, w0, w1=None, ends=(0, 0), swell=2.2):
    """The outline of a rod along a line, w0 thick at its start, w1 at its end; ends: drops of that radius where it was melted off."""
    w1 = w0 if w1 is None else w1; p = even(line, .7); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); z = np.linspace(0, 1, len(p)); s = np.arange(len(p)) * .7; h = (w0 + (w1 - w0) * z) / 2
    for q, e in ((s, ends[0]), (s[-1] - s, ends[1])):
        if e: h = np.maximum(h, e * np.sqrt(np.clip(1 - ((q - e * .1) / (e * swell * .6)) ** 2, 0, 1)))
    f = lambda v: math.degrees(math.atan2(v[1], v[0])); a, b = f(p[1] - p[0]), f(p[-1] - p[-2]); h = h[:, None]
    return joined(arc(*p[0], float(h[0, 0]), a + 90, a + 270)[1:-1], p - n * h, arc(*p[-1], float(h[-1, 0]), b - 90, b + 90)[1:-1], (p + n * h)[::-1])


class Glass(Sheet):
    def __init__(s, w=134, h=134, k=9, o=8): super().__init__(w=w, h=h, k=k, o=o); s.C = np.zeros((s.H, s.W, 3), F)

    def mask(s, ps, a, b):
        im = Image.new("L", ((b[0] - a[0]) * 3, (b[1] - a[1]) * 3), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in ((path(p) + s.o) * s.k - a) * 3], fill=0 if n else 255) for n, p in enumerate(ps)]; return np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255

    def blow(s, pts, one, two=None, mix=None, holes=(), flat=20., deep=1., see=.30, milk=False, bubbles=5, shine=1., drop=1.):
        """flat: how thick it may grow (small: a slab with a round edge). deep: how strong the color is. see: how much of what lies behind shows through. milk: glass one cannot look through."""
        s.no += 1; no = s.no * 13; p = path(pts); a, b, sl = s.cut(p, 7.); on = s.mask([p, *holes], a, b); k = s.k; y, x = np.mgrid[sl[0], sl[1]].astype(F) / k - s.o
        if s.U.any() and drop:       # its shade on what lies behind, and the colored light that falls through it
            under = s.U[sl]; sh = np.roll(on, (round(2.6 * drop * k), round(2. * drop * k)), (0, 1)); q = s.soft(sh, 1.3 * drop) * under; s.C[sl] = s.C[sl] * (1 - q[..., None] * (1 - (.42 + .40 * rgb(one)))) * (1 - .35 * s.soft(on, .5) * under)[..., None]
        u = puff(on > .5, k, flat); u = s_ = u if min(u.shape) < 4 else np.pad(u, 1, mode="edge"); u = (s_[:-2, 1:-1] + s_[2:, 1:-1] + s_[1:-1, :-2] + s_[1:-1, 2:] + 4 * s_[1:-1, 1:-1]) / 8
        gy, gx = np.gradient(u, 1 / k); wob = .035 * np.sqrt(np.maximum(u, 0)); nx, ny, nz = -gx / 2 + wob * cloudy(x, y, 9, no) * 2, -gy / 2 + wob * cloudy(x, y, 9, no + 1) * 2, np.sqrt(np.maximum(u, 0)) + .02; l = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / l, ny / l, nz / l; e = np.hypot(nx, ny)
        c1 = rgb(one); m = mix(x + 2.4 * nx * e, y + 2.4 * ny * e, no) if mix else 0 * x; c = c1 + (rgb(two or one) - c1) * m[..., None]
        if mix: g = np.gradient(m, 1 / k); c = c * (1 - .16 * np.clip(np.hypot(*g) * .5, 0, 1))[..., None]                     # where the colors meet the glass is a little deeper
        far = -(nx * LAMP[0] + ny * LAMP[1]); streak = cloudy(x * .8 + y * .5, y * .35 - x * .2, 3.2, no + 4) * .5 + cloudy(x, y, 8, no + 5)
        if milk: C = c * (.80 + .22 * (1 - far) * .5 + .12 * nz + .05 * streak)[..., None] * (1 - .42 * step(.70, 1., e) * (.5 + .5 * np.clip(far, -1, 1)))[..., None]
        else:
            mid, hf = (p.min(0) + p.max(0)) / 2, max(np.ptp(p, axis=0).max() / 2, 1); pos = np.clip(((x - mid[0]) * .6 + (y - mid[1]) * .8) / hf, -1, 1); q = .72 * far * np.clip(e / .8, 0, 1) + .42 * pos; hot = step(-.25, .85, q); rim = step(.86, .97, e)
            T = deep * (1.36 - 1.05 * hot + .75 * rim + .30 * streak + .25 * (.45 - rgb(one).mean())); C = np.maximum(c, .010) ** np.maximum(T, .2)[..., None]; C = C * (.80 + .36 * hot)[..., None] + (.13 * step(.45, 1.05, q) * (1 - rim))[..., None] * (c * .5 + .5)
            g = np.exp(-((nx + .62 * LAMP[0]) ** 2 + (ny + .62 * LAMP[1]) ** 2) / .075) * .55 + np.exp(-((pos - .52) / .34) ** 2 - (((x - mid[0]) * .8 - (y - mid[1]) * .6) / hf / .62) ** 2) * (.40 if flat < 15 else .22); C = C + (np.clip(g, 0, .7) * (1 - rim))[..., None] * (np.maximum(c, .03) ** .55 - .25 * C)      # light gathered by the round of it
            # the clear glass round the color: a light band between two dark lines
            w = step(.870, .895, e) * (1 - step(.945, .985, e)); C = C * (1 - .62 * w)[..., None] + (.62 * w * (.62 + .42 * np.clip(far, -1, 1)))[..., None] * np.maximum(c, .02) ** .42; C = C * (1 - .34 * np.exp(-((e - .868) / .013) ** 2) - .30 * step(.955, 1., e))[..., None]
            if see:
                under = s.U[sl][..., None] * see; q = np.stack([s.soft(s.C[sl][..., i], .35) for i in range(3)], -1); C = C * (1 - under) + under * (C * .45 + C * q * 1.1 + .06 * q)
        r = np.random.default_rng(no); ok = np.argwhere((on[::4, ::4] > .9) & (nz[::4, ::4] > .62) & (u[::4, ::4] > 9)) * 4
        for _ in range(bubbles if len(ok) else 0):
            v, w = ok[r.integers(len(ok))]; q = r.uniform(.45, 1.15); dx, dy = x - x[v, w], y - y[v, w]; z = np.hypot(dx, dy * r.uniform(.85, 1.15)) / q; i = z < 1.6; h = np.clip((1 - z) * q * k + .5, 0, 1); t = (dx * .6 + dy * .8) / q; C = C * (1 - .30 * h * np.exp(-((z - .85) / .2) ** 2) * np.clip(.6 - t, 0, 1))[..., None] + (h * (.10 + .55 * np.clip(t - .25, 0, 1) + .75 * np.exp(-(((dx + q * .35) ** 2 + (dy + q * .4) ** 2) / (q * .26) ** 2))))[..., None] * (.35 * c + .65) * i[..., None]
        # the window in it, once sharp, once faint on the far wall
        rx, ry = 2 * nz * nx, 2 * nz * ny; al, ac = rx * .60 + ry * .80, -rx * .80 + ry * .60; win = lambda c0, w, h, z: step(0, z, w - np.abs(al - c0)) * step(0, z, h - np.abs(ac)); S = win(-.76, .125, .40, .07) * .92 * shine + .16 * win(-.76, .36, .85, .4) * shine
        S = S * (1 - .75 * step(.02, .05, .045 - np.abs(ac + .06))) if flat > 10 and np.ptp(p, axis=0).min() > 34 else S; far_ = win(.80, .10, .30, .10) * (.10 if milk else .30)
        C = C * (1 - S[..., None]) + S[..., None] + far_[..., None] * (c * .45 + .55); s.C[sl] = s.C[sl] * (1 - on[..., None]) + np.clip(C, 0, 1) * on[..., None]; s.U[sl] = np.maximum(s.U[sl], on); return s

    def pull(s, line, w0, one, w1=None, two=None, mix=None, ends=(0, 0), **q): return s.blow(pulled(line, w0, w1, ends), one, two, mix, **{"bubbles": 0, **q})

    def finish(s, *_): return np.clip(s.C, 0, 1), s.U, np.ones_like(s.U)

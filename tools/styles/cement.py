"""Things cast from polished cement with chips of marble, glass and brick in it, and thin brass strips between the colors.
cast: a slab with a rounded edge that lies on what was there before. field: another color in that slab, with brass along its border. strip, stud: brass let into it. Light from the upper left. Units of 108, y down; later pieces lie in front. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, rgb, step, dice, cloudy, path, arc, disc, box, turned, joined
from needle import even
from topiary import rr, polar
from corrugated import ribbon, star, gear
from whittle import smooth
from wax import Sheet

CREAM, BLUSH, CORAL, BRICK, OCHRE, SAGE, PINE, SKY, BLUE, NIGHT, PLUM = "#F4EADB", "#F0B7A4", "#E2694F", "#A8432F", "#EBAA36", "#A3C39A", "#1E6E5E", "#9CCBE0", "#2F63A6", "#2A3350", "#7F3C62"
BRASS = "brass"
CHIPS = {CREAM: ("#EC9A80", "#EFC36C", "#8FB3A0", "#D8C7AE", "#D8C7AE", "#C4AE92", "#8D8790"), BLUSH: (CREAM, CREAM, BRICK, "#D98873", PLUM), CORAL: ("#F6B9A0", BRICK, BRICK, "#F6A884"), BRICK: ("#D98873", CORAL, "#7C2C20"), OCHRE: (CREAM, "#FAD98A", "#C27A1C", "#C27A1C", BRICK), SAGE: (CREAM, PINE, "#CFE2C6", "#7FA67A", "#7FA67A"),
         PINE: (SAGE, CREAM, "#124A40", "#3E9482", "#3E9482"), SKY: (CREAM, BLUE, "#D3EAF2", "#6FAACB", "#6FAACB"), BLUE: (SKY, CREAM, "#1D4377", "#5B8CCB", "#5B8CCB"), NIGHT: ("#56628A", "#56628A", CREAM, "#181E33", SKY), PLUM: (BLUSH, "#A8648A", "#A8648A", "#54233F", CREAM)}
L = np.array([-.50, -.62, .60], F); L = L / np.linalg.norm(L); V = L + (0, 0, 1); V = V / np.linalg.norm(V)
AREA = lambda p: abs((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) / 2


def metal(x, y):
    """Brushed brass: bands of light that lie across it."""
    t = .5 + .5 * np.sin((x * .62 + y * .78) * .145 + 1.3 + 1.2 * cloudy(x, y, 26, 5)); t = np.clip(t + .10 * cloudy(x * 2.2, y * .3, .5, 6), 0, 1)[..., None]; a, b, c = rgb("#A66B1E"), rgb("#DDA23A"), rgb("#FFEDB4")
    return np.where(t < .55, a + (b - a) * (t / .55), b + (c - b) * ((t - .55) / .45))


def scatter(r, p, big, share=.32):
    """Broken chips over a shape: a few large ones first, small ones between them. None touches another."""
    if share <= 0: return []
    a, b = p.min(0) - 1, p.max(0) + 1; room = np.prod(b - a); out = []; at = np.zeros((0, 3))
    for size, part in ((4.3, .40), (2.6, .10), (1.35, .20), (.75, .12)):
        for _ in range(int(room * share * part / (2.2 * (size * big) ** 2)) + 1):
            q = size * big * r.uniform(.8, 1.2)
            for _ in range(7):
                c = r.uniform(a, b)
                if not len(at) or (np.hypot(*(at[:, :2] - c).T) > at[:, 2] + q + .35 * big).all():
                    at = np.vstack([at, [*c, q]]); n = r.integers(4, 8); t = (np.arange(n) + r.uniform(-.32, .32, n)) * 2 * np.pi / n + r.uniform(0, 6); e = q * r.uniform(.68, 1., n); w = np.stack([np.cos(t) * e, np.sin(t) * e * r.uniform(.62, 1.)], 1); out.append((turned(w, r.uniform(0, 180), (0, 0)) + c, r.random(), r.uniform(-.07, .07))); break
    return out


def bar(line, w):
    """A strip along a line with round ends."""
    p = even(line, 1.); a, b = p[1] - p[0], p[-1] - p[-2]; f = lambda v: math.degrees(math.atan2(v[1], v[0])); e = ribbon(line, w); n = len(e) // 2; return joined(arc(*p[0], w / 2, f(a) + 270, f(a) + 90)[1:-1], e[:n], arc(*p[-1], w / 2, f(b) + 90, f(b) - 90)[1:-1], e[n:])


def bend(line, r):
    """The corners of a line rounded, so that a strip can follow it."""
    p = path(line); out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = a - b, c - b; t = np.linspace(0, 1, 9)[:, None]; g, h = b + u / np.hypot(*u) * r, b + v / np.hypot(*v) * r; out += list((1 - t) ** 2 * g + 2 * t * (1 - t) * b + t * t * h)
    return np.array(out + [p[-1]])


class Slab(Sheet):
    def __init__(s, w=134, h=134, k=9, o=8, whole=False):
        super().__init__(w=w, h=h, k=k, o=o, whole=whole); s.C = np.zeros((s.H, s.W, 3), F); s.L = np.ones((s.H, s.W), F); s.S = np.zeros((s.H, s.W), F); s.on = np.zeros((s.H, s.W), F)

    def mask(s, ps, a, b):
        im = Image.new("L", ((b[0] - a[0]) * 4, (b[1] - a[1]) * 4), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in ((path(p) + s.o) * s.k - a) * 4], fill=0 if n else 255) for n, p in enumerate(ps)]; return np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255

    def mix(s, sl, m, c): m = m[..., None]; s.C[sl] = s.C[sl] * (1 - m) + c * m

    def cement(s, p, color, a, x, y, big=None, share=.32):
        """The color of a field with its chips, ground flat."""
        if color == BRASS: return metal(x, y)
        C = np.ones(x.shape + (3,), F) * rgb(color) * (1 + .045 * cloudy(x, y, 17, s.no) + .05 * cloudy(x, y, .55, s.no + 1))[..., None]; big = np.clip(math.sqrt(AREA(p)) / 46, .42, 1.) if big is None else big; H, W = x.shape; r = np.random.default_rng(s.no * 7 + 3); im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); D = ImageDraw.Draw(im); T = CHIPS[color]
        for q, t, l in scatter(r, p, big, share * .88): D.polygon([tuple(v) for v in ((q + s.o) * s.k - a) * 2], fill=tuple(int(v) for v in np.clip(rgb(T[int(t * len(T))]) * .56 + rgb(color) * .44 + l, 0, 1) * 255) + (255,))
        q = np.asarray(im, F) / 255; q[..., :3] *= q[..., 3:]; q = (q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4; vein = 1 + .16 * cloudy(x + 2 * cloudy(x, y, 3, 8), y * 2.2, 1.7, s.no + 2)[..., None]
        return C * (1 - q[..., 3:]) + q[..., :3] * vein

    def cast(s, pts, color, holes=(), high=3.6, big=None, share=.32, lift=1.):
        s.no += 1; p = path(pts); a, b, sl = s.cut(p, 7.); d, x, y = s.far([p] + [path(h) for h in holes], a, b); on = s.mask([p, *holes], a, b); k = s.k
        if s.U.any() and lift: sh = np.roll(on, (round(1.9 * lift * k), round(1.3 * lift * k)), (0, 1)); s.L[sl] *= 1 - .50 * np.maximum(s.soft(sh, 1.15 * lift), .8 * s.soft(on, .55))
        high = min(high, max(.8, d.max() * .8)); t = np.clip(d / high, 0, 1); lean = (1 - t) ** 1.35 * 1.18; gy, gx = np.gradient(smooth(d, 3), 1 / k); g = np.maximum(np.hypot(gx, gy), 1e-3); n = (-gx / g * np.sin(lean), -gy / g * np.sin(lean), np.cos(lean)); f = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]; f = np.clip(f, 0, 1) / L[2]; e = np.clip(n[0] * V[0] + n[1] * V[1] + n[2] * V[2], 0, 1)
        m = color == BRASS; s.L[sl] = s.L[sl] * (1 - on) + (.42 + .58 * f) * on; s.S[sl] = s.S[sl] * (1 - on) + (e ** 38 * (.55 if m else .34) * (1 - t ** 6)) * on; s.mix(sl, on, s.cement(p, color, a, x, y, big, share)); s.U[sl] = np.maximum(s.U[sl], on); s.on[:] = 0; s.on[sl] = on; return s

    def inlay(s, sl, m):
        """Brass let into the slab: m where it is. A hair of shade round it, light on the edge toward the lamp."""
        m = m * s.on[sl]; s.C[sl] *= 1 - .38 * (np.clip(s.soft(m, .42) * 1.7, 0, 1) * (1 - m))[..., None]; y, x = np.mgrid[sl[0], sl[1]].astype(F) / s.k - s.o; e = s.soft(m, .28); gy, gx = np.gradient(e, 1 / s.k); s.mix(sl, m, np.clip(metal(x, y) + (.34 * np.clip(gx * .6 + gy * .8, -1., 1.))[..., None], 0, 1)); return s

    def field(s, pts, color, holes=(), w=2.5, clip=None, big=None, share=.32):
        s.no += 1; p = path(pts); a, b, sl = s.cut(p, w + 1); d, x, y = s.far([p] + [path(h) for h in holes], a, b); m = s.mask([p, *holes], a, b); line = np.clip((w / 2 - np.abs(d)) * s.k + .5, 0, 1)
        if clip is not None: c, _, _ = s.far([path(clip)], a, b); c = s.mask([clip], a, b); m, line = m * c, line * c
        s.mix(sl, m * s.on[sl], s.cement(p, color, a, x, y, big, share))
        return s.inlay(sl, line) if w else s

    def strip(s, pts, w=2.5, close=False):
        s.no += 1; p = even(path(pts), .4, close); a, b, sl = s.cut(p, w + 1); im = Image.new("L", ((b[0] - a[0]) * 2, (b[1] - a[1]) * 2), 0); D = ImageDraw.Draw(im); q = w * s.k
        for u, v in ((p + s.o) * s.k - a) * 2: D.ellipse([u - q, v - q, u + q, v + q], fill=255)
        return s.inlay(sl, np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255)

    def stud(s, x, y, r): return s.field(disc(x, y, r), BRASS, w=.1)

    def finish(s, *_):
        y, x = np.mgrid[0:s.H, 0:s.W].astype(F) / s.k - s.o; z = x * .64 + y * .77; shine = .105 * np.exp(-((z - 47 - 3 * cloudy(x, y, 30, 1)) / 10) ** 2) + .06 * np.exp(-((z - 68) / 3.2) ** 2)
        return np.clip(s.C * s.L[..., None] + (s.S + shine * np.clip(s.L, 0, 1) ** 2)[..., None] * np.array([1, .97, .90], F), 0, 1), s.U, np.ones_like(s.U)

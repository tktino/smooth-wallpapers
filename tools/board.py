"""A board to paint on for drawn wallpapers: shapes, lines drawn by a hand, brush strokes. Units and colors as in craft.py. Needs numpy and Pillow."""
from PIL import ImageDraw
from craft import *
from render import SCENE


def curve(pts, closed=False, n=12):
    """A smooth line through points."""
    p = [np.array(v, float) for v in pts]; m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out if closed else out + [tuple(p[-1])]


class Board:
    def __init__(s, name, over):
        w, h = SCENE[name]; s.x, s.y = grid(w, h, over=over); s.k = min(w, h) * over / 360; s.h, s.w = s.x.shape; s.r = np.random.RandomState(5); s.a = np.zeros((s.h, s.w, 3), F)

    def at(s, p): return [((u * s.k + s.w / 2), (v * s.k + s.h / 2)) for u, v in p]

    def drawn(s, what, rows=None, more=0.0):
        """What a pen draws, twice as fine and made small again. rows: points in samples that frame it, so that only that part is worked on."""
        l, t, r, b = 0, 0, s.w, s.h
        if rows is not None: p = np.concatenate([np.asarray(q, float).reshape(-1, 2) for q in rows]); (l, t), (r, b) = np.floor(p.min(0) - more - 2).astype(int), np.ceil(p.max(0) + more + 2).astype(int); l, t, r, b = max(l, 0), max(t, 0), min(r, s.w), min(b, s.h)
        out = np.zeros((s.h, s.w), F)
        if r > l and b > t: im = Image.new("L", ((r - l) * 2, (b - t) * 2)); what(ImageDraw.Draw(im), l * 2, t * 2); out[t:b, l:r] = np.asarray(im.reduce(2), F) / 255
        return out

    def shape(s, *rings): q = [s.at(p) for p in rings]; return s.drawn(lambda g, l, t: [g.polygon([(u * 2 - l, v * 2 - t) for u, v in p], fill=255) for p in q], q)

    def lines(s, rows, wide, uneven=.28):
        """Drawn by a hand: the line swells and thins."""
        at = [s.at(p) for p in rows]

        def what(g, l0, t0):
            for q, p in enumerate(at):
                p = np.array(p) * 2; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(2, int(l[-1] / max(1.5, wide * s.k * .3))); t = np.linspace(0, l[-1], n)
                for u, v, e in zip(np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1]), t / s.k / 2): r = wide * s.k * (1 + uneven * (math.sin(e * .21 + q * 2) * .6 + math.sin(e * .083 + q) * .4)); g.ellipse((u - r - l0, v - r - t0, u + r - l0, v + r - t0), fill=255)
        return s.drawn(what, at, wide * s.k)

    def lay(s, m, c):
        """Paint c, a color or a picture, where m says; only the part that changes is touched."""
        q = m > 0; v, u = np.flatnonzero(q.any(1)), np.flatnonzero(q.any(0))
        if len(v): w = np.s_[v[0]:v[-1] + 1, u[0]:u[-1] + 1]; k = np.asarray(m[w], F)[..., None]; s.a[w] = s.a[w] * (1 - k) + (c[w] if np.ndim(c) == 3 else np.asarray(c, F)) * k

    def ink(s, c, rows, wide=1.0, much=.95): s.lay(s.lines(rows, wide) * much, lin(c))

    def lit(s, m, r, sun):
        """Which way a swelling shape turns: over 0 to the sun, under 0 away."""
        gy, gx = np.gradient(blur(m, r * s.k)); return np.clip(-(gx * sun[0] + gy * sun[1]) * s.k * r * 1.6, -1, 1)

    def brush(s, m, n, long, wide, way, uneven=.05, much=.85):
        """Go over a place with n strokes that take their color from what is there."""
        ys, xs = np.nonzero(m > .9)
        if not len(ys): return
        q = s.r.randint(0, len(ys), n); ys, xs = ys[q], xs[q]; base = np.clip(s.a, 0, 1) ** (1 / 2.2) * 255; im = Image.fromarray(base.astype(np.uint8)); g = ImageDraw.Draw(im)
        c = np.clip(base[ys, xs] * (1 + uneven * s.r.normal(0, 1, (n, 1)) + uneven * .35 * s.r.normal(0, 1, (n, 3))), 0, 255).astype(int); ang = (way(xs, ys) if callable(way) else way) + s.r.normal(0, .16, n); L = long * s.k * s.r.uniform(.5, 1.25, n); B = wide * s.k * s.r.uniform(.6, 1.3, n)
        for u, v, e, l, b, col in zip(xs, ys, ang, L, B, c):
            p, o = math.cos(e), math.sin(e); g.polygon([(u + p * l * i - o * b * j, v + o * l * i + p * b * j) for i, j in ((-.5, -.2), (-.3, -.5), (.25, -.45), (.5, 0), (.3, .42), (-.35, .5))], fill=tuple(col))
        s.a = mix(s.a, (np.asarray(im, F) / 255) ** 2.2, m * much)


def two(c, t): return mix(lin(c[1]), lin(c[0]), np.clip(t, 0, 1))

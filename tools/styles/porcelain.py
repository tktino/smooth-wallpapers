"""Things of thin glazed porcelain that were broken once and put together again with lacquer and gold (kintsugi, "golden joinery"). The body is full and round, under one deep glaze: thin and pale at every edge, pooled and dark where it ran together, with a window mirrored in it. The seams lie on it a little raised, with soft edges, thicker where they meet; under the gold a trace of red lacquer. A lost chip is filled wholly in gold.
ware: a glazed part. bare: unglazed clay. pool: something that lies level, as coffee in a cup. seam: gold along a crack. chip: a lost piece in gold. Units of 108, y down; later parts lie in front. The light comes from the upper left. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, rgb, cloudy, path, arc, disc, box, turned, joined
from needle import even
from topiary import rr, polar
from corrugated import star, gear
from wax import Sheet
from furnace import drawn, bent, bell, step, grown, puff, hand

# light, middle and depth of each glaze
CELADON, INK, MILK, KAKI, MOSS, PLUM, DARK = ("#D3E8D2", "#8DBCA4", "#3C7466"), ("#5F8FD2", "#1E4A94", "#0A1E50"), ("#FFFBEE", "#EFE5CF", "#988F96"), ("#FFB070", "#DE5C22", "#86260F"), ("#B4C468", "#647F36", "#273F1E"), ("#B585B8", "#713A72", "#33163B"), ("#7A4A34", "#36201A", "#120809")
CLAY = ("#F3E3C8", "#D9BF98", "#8E6E52")
lin = lambda h: rgb(h) ** 2.2
SUN = np.array([-.50, -.60, .625], F); SUN = SUN / np.sqrt((SUN * SUN).sum())


def crack(line, much=.75, no=1):
    """How a break runs: nearly straight stretches with small sudden turns, never a smooth curve."""
    p = even(path(line), 1.); n = len(p); r = np.random.default_rng(no); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; q = [0.]
    while q[-1] < n - 1: q.append(q[-1] + r.uniform(3.5, 8.5))
    v = r.uniform(-1, 1, len(q)) * much; v[0] = 0; w = np.interp(np.arange(n), q, v) * np.clip((n - 1 - np.arange(n)) / 3, 0, 1); w = np.convolve(np.pad(w, 1, mode="edge"), [.25, .5, .25], "valid"); return p + np.stack([-t[:, 1], t[:, 0]], 1) * w[:, None]


bar = lambda line, w: dict(line=line, w=w)                      # a bar with round ends and bends


class Ware(Sheet):
    def __init__(s, w=134, h=134, k=9, o=8): super().__init__(w=w, h=h, k=k, o=o); z = (s.H, s.W); s.C, s.G, s.now = np.zeros(z + (3,), F), np.zeros(z + (2,), F), np.zeros(z, F); s.Au = np.zeros(z, F)      # color; how the surface leans; the part that seams belong to; where gold lies

    def mask(s, ps, a, b):
        im = Image.new("L", ((b[0] - a[0]) * 3, (b[1] - a[1]) * 3), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in ((path(p) + s.o) * s.k - a) * 3], fill=0 if n else 255) for n, p in enumerate(ps)]; return np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255

    def lay(s, sl, on, C, G, keep=False, cast=.50):
        """Puts a part in front, with its soft shadow on what lies behind."""
        if cast:
            m = np.zeros((s.H, s.W), F); m[sl] = on; d = (int(1.7 * s.k), int(1.3 * s.k)); s.C *= (1 - cast * s.soft(np.roll(m, d, (0, 1)), 1.5))[..., None]
        s.C[sl] = s.C[sl] * (1 - on[..., None]) + C * on[..., None]; s.G[sl] = s.G[sl] * (1 - on[..., None]) + G * on[..., None]; s.U[sl] = np.maximum(s.U[sl], on)
        if not keep: s.now = np.zeros_like(s.now)
        s.now[sl] = np.maximum(s.now[sl], on); return s

    def form(s, pts, flat, holes, uneven, lean):
        s.no += 1
        if isinstance(pts, dict):                                 # a bar with round bends, by its distance from a line
            p = path(pts["line"]); w = pts["w"] / 2; a, b, sl = s.cut(np.concatenate([p - w, p + w]), 2.); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]].astype(F); x, y = (xx + .5) / s.k - s.o, (yy + .5) / s.k - s.o; d = np.full(x.shape, 1e9, F)
            for u, v in zip(p, p[1:]): q = v - u; t = np.clip(((x - u[0]) * q[0] + (y - u[1]) * q[1]) / max(q @ q, 1e-6), 0, 1); d = np.minimum(d, np.hypot(x - u[0] - t * q[0], y - u[1] - t * q[1]))
            d = (w - d + .12 * cloudy(x, y, 9, s.no)).astype(F); on = np.clip(d * s.k + .5, 0, 1)
        else: p = path(pts); p = hand(p, uneven, s.no) if uneven else p; a, b, sl = s.cut(p, 2.); on = s.mask([p, *holes], a, b); d, x, y = s.far([p, *[path(h) for h in holes]], a, b)
        h = np.sqrt(np.maximum(puff(on, s.k, flat), 0))
        gy, gx = np.gradient(h, 1 / s.k); e = np.clip(d / .9, .0, 1); gx, gy = [np.clip(g, -4, 4) + .030 * v for g, v in ((gx, cloudy(x, y, 13, s.no * 7) * 2.2), (gy, cloudy(x, y, 13, s.no * 7 + 1) * 2.2))]; return p, a, b, sl, on, d, x, y, gx + lean[0], gy + lean[1]

    def look(s, gx, gy): n = np.stack([-gx, -gy, np.ones_like(gx)], -1); return n / np.sqrt((n * n).sum(-1, keepdims=True))

    def ware(s, pts, glaze, flat=60., holes=(), uneven=.28, lean=(0, 0), keep=False, cast=.50, thin=1., gloss=1.):
        """flat: how high the body may swell at most: 60 is full and round, 5 a cushion, 2 nearly level. lean: how the whole part is tilted. thin: how much the clay shows through at the edges."""
        p, a, b, sl, on, d, x, y, gx, gy = s.form(pts, flat, holes, uneven, lean); n = s.look(gx, gy); f = n @ SUN; one, two, deep = map(lin, glaze); t = np.clip(.5 + .5 * f, 0, 1) ** 1.6
        C = deep + (two - deep) * step(.10, .66, t)[..., None] + (one - two) * (.62 * step(.60, 1.02, t))[..., None]; C = C * (1 + .07 * cloudy(x, y, 26, s.no * 7 + 2) + .025 * cloudy(x, y, 5, s.no * 7 + 3))[..., None]
        down = np.clip(n[..., 1] * .8 + n[..., 0] * .35, 0, 1); q = np.exp(-((d - 3.4) / 2.6) ** 2); C = C * (1 - (.18 + .34 * down) * q)[..., None] + (.55 * (.10 + .30 * down) * q)[..., None] * deep                # the glaze ran together before the edge
        q = np.exp(-(np.clip(d - .15, 0, 99) / .62) ** 2) * thin * (.42 + .34 * np.clip(f, 0, 1)); C = C * (1 - q)[..., None] + q[..., None] * (one * .75 + lin("#FFF4DE") * .25)                                         # and is thin on it
        # what it mirrors: a tall window at the upper left, the bright room at the edges, a little light from the table
        rx, ry, rz = 2 * n[..., 2] * n[..., 0], 2 * n[..., 2] * n[..., 1], 2 * n[..., 2] ** 2 - 1; u, v = (rx * .80 + ry * -.60 + .06) / .30, (rx * .60 + ry * .80 + .78) / .20; w = step(1.2, .72, (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6)) * step(-.25, .1, rz); w = s.soft(w, .42) * step(.1, 1.3, d)
        wide = np.exp(-((rx + .52) ** 2 + (ry + .60) ** 2) / .20); edge = np.clip(1 - n[..., 2], 0, 1) ** 2.2; C = C + (gloss * (.70 * w + .15 * wide))[..., None] * lin("#FFFAF0") + (gloss * edge * (.10 + .16 * step(-.2, .8, -ry)))[..., None] * lin("#DCE6F4") + (gloss * .16 * edge * step(.35, .95, ry))[..., None] * lin("#FFD9A8")
        return s.lay(sl, on, C, np.stack([gx, gy], -1), keep, cast)

    def bare(s, pts, flat=6., holes=(), clay=CLAY, **q):
        """Clay without glaze: matt, a little sandy."""
        p, a, b, sl, on, d, x, y, gx, gy = s.form(pts, flat, holes, .2, (0, 0)); n = s.look(gx, gy); t = np.clip(.5 + .5 * (n @ SUN), 0, 1); one, two, deep = map(lin, clay); C = deep + (two - deep) * step(.25, .75, t)[..., None] + (one - two) * step(.68, 1., t)[..., None]
        return s.lay(sl, on, C * (1 + .10 * cloudy(x, y, .6, s.no) + .08 * cloudy(x, y, 4, s.no + 1))[..., None], np.stack([gx, gy], -1), **q)

    def pool(s, pts, dark, light, cast=0., glint=.35):
        """Something level: coffee in a cup."""
        s.no += 1; p = path(pts); a, b, sl = s.cut(p, 2.); on = s.mask([p], a, b); d, x, y = s.far([p], a, b); m, h = (p.min(0) + p.max(0)) / 2, np.ptp(p, axis=0) / 2; t = np.clip(.5 + .5 * ((x - m[0]) / h[0] * .8 + (y - m[1]) / h[1] * .6), 0, 1)
        C = lin(dark) * (1 - t)[..., None] + lin(light) * t[..., None]; C = C * (1 - .55 * np.exp(-(np.clip(d, 0, 99) / 1.6)) * step(.9, .2, t))[..., None] + (glint * bell((x - m[0]) / h[0] * .9 + (y - m[1]) / h[1] * .5, -.42, .10) * step(.6, 2., d))[..., None]; return s.lay(sl, on, C, np.zeros(on.shape + (2,), F), True, cast)

    def gold(s, sl, x, y, e, thick, no):
        """Lays gold where e, the distance from its edge, is above 0."""
        k = s.k; e = e + .10 * cloudy(x, y, 1.6, no) + .16 * cloudy(x, y, 5, no + 1); M = s.now[sl]; on = np.clip(e * k * .8 + .5, 0, 1) * M; q = np.clip(e / thick, 0, 1); h = .62 * thick * np.sqrt(q * (2 - q)) * (1 + .10 * cloudy(x, y, 4, no + 2)); hy, hx = np.gradient(h, 1 / k)
        full = np.zeros((s.H, s.W), F); full[sl] = on; shade = s.soft(np.roll(full, (int(.55 * k), int(.42 * k)), (0, 1)), .35)[sl] * M; s.C[sl] *= (1 - .42 * shade)[..., None]
        G = s.G[sl] * .8; gx, gy = np.clip(hx, -1.6, 1.6) * .85 + G[..., 0], np.clip(hy, -1.6, 1.6) * .85 + G[..., 1]; n = s.look(gx, gy); f = n @ SUN; t = np.clip(.5 + .5 * f, 0, 1); C = lin("#6E3A10") + (lin("#D2922A") - lin("#6E3A10")) * step(.22, .72, t)[..., None] + (lin("#FBD479") - lin("#D2922A")) * step(.66, 1., t)[..., None]
        hv = SUN + np.array([0, 0, 1.], F); hv = hv / np.sqrt((hv * hv).sum()); C = C * (1 + .06 * cloudy(x, y, .35, no + 3) + .05 * cloudy(x, y, 2.4, no + 4))[..., None] + (.42 * np.clip(n @ hv, 0, 1) ** 12)[..., None] * lin("#FFE7A8")
        q = np.exp(-(np.clip(e, 0, 9) / .26) ** 2) * .55; C = C * (1 - q)[..., None] + q[..., None] * lin("#6A2412"); s.C[sl] = s.C[sl] * (1 - on[..., None]) + C * on[..., None]; s.Au[sl] = np.maximum(s.Au[sl], on); return s

    def seam(s, *lines, w=3., much=.75):
        """Cracks that meet: each line starts or ends on another, or at the rim. Thicker where they meet."""
        s.no += 1; no = s.no * 13; P = [crack(l, much, no + i) for i, l in enumerate(lines)]; a, b, sl = s.cut(np.concatenate(P), w + 2); H, W = b[1] - a[1], b[0] - a[0]; yy, xx = np.mgrid[0:H, 0:W].astype(F); x, y = (xx + a[0] + .5) / s.k - s.o, (yy + a[1] + .5) / s.k - s.o; e = None
        for i, p in enumerate(P):
            q = 2; X, Y = x[::q, ::q], y[::q, ::q]; d, z = np.full(X.shape, 1e9, F), np.zeros(X.shape, F); g = np.random.default_rng(no + i); n = len(p); wd = w / 2 * (1 + .16 * np.interp(np.arange(n), np.linspace(0, n - 1, 7), g.uniform(-1, 1, 7)))
            for j in range(n - 1):
                v = p[j + 1] - p[j]; t = np.clip(((X - p[j, 0]) * v[0] + (Y - p[j, 1]) * v[1]) / max(v @ v, 1e-6), 0, 1); r = np.hypot(X - p[j, 0] - t * v[0], Y - p[j, 1] - t * v[1]) - wd[j]; d = np.minimum(d, r)
            r = -np.asarray(Image.fromarray(d.astype(F)).resize((W, H), Image.BILINEAR), F); e = r if e is None else np.maximum(e, r) + .9 * np.clip(1 - np.abs(e - r) / 1.8, 0, 1) ** 2 * step(-1.6, .3, np.minimum(e, r))
        return s.gold(sl, x, y, e, w * .52, no)

    def chip(s, pts, w=2.4): s.no += 1; p = crack(joined(path(pts), path(pts)[:1]), .5, s.no); a, b, sl = s.cut(p, 2.); d, x, y = s.far([p], a, b); return s.gold(sl, x, y, d, w, s.no * 13)

    def finish(s, *_): return np.clip(s.C, 0, 1) ** (1 / 2.2), s.U, np.ones_like(s.U)

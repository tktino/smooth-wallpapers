"""Things of thin glazed porcelain that were broken once and put together again with lacquer and gold (kintsugi, "golden joinery"). The body is thrown and round, or pressed, under one deep glaze: thin on every edge, so that the clay shows through, darker where it pools, never quite even; one window mirrored in each body. Where a thing stands the clay is bare. The seams are set into it, uneven in width, thicker where they meet, here and there a dark line of lacquer beside the gold. A lost chip is filled wholly in gold.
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
CELADON, INK, MILK, KAKI, MOSS, PLUM, DARK = ("#D3E8D2", "#8DBCA4", "#3C7466"), ("#4C7CC6", "#193F88", "#081A48"), ("#FFFBEE", "#EFE5CF", "#988F96"), ("#FFB070", "#DE5C22", "#86260F"), ("#A3B65A", "#587431", "#20381A"), ("#B585B8", "#713A72", "#33163B"), ("#7A4A34", "#36201A", "#120809")
CLAY = ("#EBCFA6", "#C99C70", "#7A4E34")
lin = lambda h: rgb(h) ** 2.2
SUN = np.array([-.50, -.60, .625], F); SUN = SUN / np.sqrt((SUN * SUN).sum())


def cells(x, y, size, no):
    """A field of cells: how far each spot is from the border between two, and a number for each cell with the distance from its middle."""
    i, j = np.floor(x / size), np.floor(y / size); one, two, who = np.full(x.shape, 9e9, F), np.full(x.shape, 9e9, F), np.zeros(x.shape, F); r = lambda a, b, n: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + n * 74.7 + no * 17.3)) * 4375.85)[0]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): u, v = i + a, j + b; d = np.hypot(x - (u + .1 + .8 * r(u, v, 1)) * size, y - (v + .1 + .8 * r(u, v, 2)) * size).astype(F); near = d < one; two = np.where(near, one, np.minimum(two, d)); who = np.where(near, r(u, v, 3), who); one = np.where(near, d, one)
    return two - one, who, one


def crack(line, much=.75, no=1):
    """How a break runs: nearly straight stretches with small sudden turns, never a smooth curve."""
    p = even(path(line), 1.); n = len(p); r = np.random.default_rng(no); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; q = [0.]
    while q[-1] < n - 1: q.append(q[-1] + r.uniform(3.5, 8.5))
    v = r.uniform(-1, 1, len(q)) * much; v[0] = 0; w = np.interp(np.arange(n), q, v) * np.clip((n - 1 - np.arange(n)) / 3, 0, 1); w = np.convolve(np.pad(w, 1, mode="edge"), [.25, .5, .25], "valid"); return p + np.stack([-t[:, 1], t[:, 0]], 1) * w[:, None]


bar = lambda line, w: dict(line=line, w=w)                      # a bar with round ends and bends


def soften(p, r=2.):
    """An outline with its corners worn round, as wet clay leaves the mold."""
    p = even(path(p), .4, True); i = np.arange(-int(8 * r), int(8 * r) + 1) * .4; g = np.exp(-(i / r) ** 2 / 2); g /= g.sum(); m = len(i) // 2; q = np.concatenate([p[-m:], p, p[:m]]); return np.stack([np.convolve(q[:, j], g, "valid") for j in (0, 1)], 1)


class Ware(Sheet):
    def __init__(s, w=134, h=134, k=9, o=8): super().__init__(w=w, h=h, k=k, o=o); z = (s.H, s.W); s.C, s.G, s.now = np.zeros(z + (3,), F), np.zeros(z + (2,), F), np.zeros(z, F); s.Au = np.zeros(z, F)      # color; how the surface leans; the part that seams belong to; where gold lies

    def mask(s, ps, a, b):
        im = Image.new("L", ((b[0] - a[0]) * 3, (b[1] - a[1]) * 3), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in ((path(p) + s.o) * s.k - a) * 3], fill=0 if n else 255) for n, p in enumerate(ps)]; return np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255

    def lay(s, sl, on, C, G, keep=False, cast=.50):
        """Puts a part in front, with its soft shadow on what lies behind."""
        if cast:
            m = np.zeros((s.H, s.W), F); m[sl] = on; d = (int(1.7 * s.k), int(1.3 * s.k)); s.C *= (1 - .72 * cast * s.soft(np.roll(m, d, (0, 1)), 1.5))[..., None] * (1 - .62 * cast * s.soft(m, .75))[..., None]
        s.C[sl] = s.C[sl] * (1 - on[..., None]) + C * on[..., None]; s.G[sl] = s.G[sl] * (1 - on[..., None]) + G * on[..., None]; s.U[sl] = np.maximum(s.U[sl], on)
        if not keep: s.now = np.zeros_like(s.now)
        s.now[sl] = np.maximum(s.now[sl], on); return s

    def form(s, pts, flat, holes, uneven, lean, grooves=()):
        s.no += 1
        if isinstance(pts, dict):                                 # a bar with round bends, by its distance from a line
            p = path(pts["line"]); w = pts["w"] / 2; a, b, sl = s.cut(np.concatenate([p - w, p + w]), 2.); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]].astype(F); x, y = (xx + .5) / s.k - s.o, (yy + .5) / s.k - s.o; d = np.full(x.shape, 1e9, F)
            for u, v in zip(p, p[1:]): q = v - u; t = np.clip(((x - u[0]) * q[0] + (y - u[1]) * q[1]) / max(q @ q, 1e-6), 0, 1); d = np.minimum(d, np.hypot(x - u[0] - t * q[0], y - u[1] - t * q[1]))
            d = (w - d + .12 * cloudy(x, y, 9, s.no)).astype(F); on = np.clip(d * s.k + .5, 0, 1)
        else: p = path(pts); p = hand(p, uneven, s.no) if uneven else p; a, b, sl = s.cut(p, 2.); on = s.mask([p, *holes], a, b); d, x, y = s.far([p, *[path(h) for h in holes]], a, b)
        k = s.k; h = np.sqrt(np.maximum(puff(on, k, flat), 0)); full = np.clip((flat - 14) / 26, 0, 1)
        if full < 1: e = np.clip(d / min(3.6, .30 * flat + .8), 0, 1); h = full * h + (1 - full) * (.30 * h + min(2.7, .26 * flat + .5) * np.sqrt(e * (2 - e)))       # pressed: a rounded edge, then nearly level
        for line, w, deep in grooves:
            q = path(line); g = np.full(d.shape, 1e9, F)
            for u, v in zip(q, q[1:]): z = v - u; m = np.clip(((x - u[0]) * z[0] + (y - u[1]) * z[1]) / max(z @ z, 1e-6), 0, 1); g = np.minimum(g, np.hypot(x - u[0] - m * z[0], y - u[1] - m * z[1]))
            h = h - deep * np.exp(-(g / w) ** 2)
        h = s.dim(h, .28); s.ridge = np.clip((h - s.dim(h, 2.2)) / .55, -1.5, 1.5) * step(1., 4.5, d) + np.clip((h - s.dim(h, .9)) / .3, -1, 1) * .5 * step(1.5, 3., d); gy, gx = np.gradient(h, 1 / k)
        gx, gy = [np.clip(g, -4, 4) + .075 * v for g, v in ((gx, cloudy(x, y, 17, s.no * 7)), (gy, cloudy(x, y, 17, s.no * 7 + 1)))]; return p, a, b, sl, on, d, x, y, gx + lean[0], gy + lean[1]

    def dim(s, h, r):
        """A soft copy of a height, by a bell of r units; nothing lies outside the part."""
        i = np.arange(-int(3 * r * s.k) - 1, int(3 * r * s.k) + 2) / s.k; g = np.exp(-(i / r) ** 2 / 2); g /= g.sum()
        for _ in (0, 1): n = h.shape[0] + len(g) - 1; h = np.fft.irfft(np.fft.rfft(h, n, axis=0) * np.fft.rfft(g, n)[:, None], n, axis=0)[len(g) // 2:][:h.shape[0]].T
        return h.astype(F)

    def look(s, gx, gy): n = np.stack([-gx, -gy, np.ones_like(gx)], -1); return n / np.sqrt((n * n).sum(-1, keepdims=True))

    def ware(s, pts, glaze, flat=60., holes=(), uneven=.28, lean=(0, 0), keep=False, cast=.50, thin=1., gloss=1., foot=0., grooves=()):
        """flat: how high the body may swell at most: 40 and more is thrown and round, 14 and less pressed in a mold, with a rounded edge and a nearly level face. foot: so far above its lowest point the glaze stops and the clay is bare. grooves: (line, width, depth), pressed into the clay; there the glaze pools."""
        p, a, b, sl, on, d, x, y, gx, gy = s.form(pts, flat, holes, uneven, lean, grooves); n = s.look(gx, gy); f = n @ SUN; one, two, deep = map(lin, glaze); no = s.no * 7; top, size = p.min(0), np.maximum(np.ptp(p, axis=0), 1.); big = float(min(size.max() / 60, 1)); dark = glaze is DARK; clay = lin("#D8AC80") * .72 + one * .28 if dark else lin("#E6C79E") * .66 + one * .34
        # how thick the glaze lies: thin on edges and ridges, thicker in hollows and further down, never quite even
        T = .88 + big * (.34 * (np.clip((y - top[1]) / size[1], 0, 1) - .5) + .26 * cloudy(x, y, 24, no + 2) + .10 * cloudy(x, y, 7, no + 3)) + .035 * cloudy(x, y, 1.2, no + 4) - .36 * np.clip(s.ridge, 0, 1.5) + .75 * np.clip(-s.ridge, 0, 1.5) + .30 * big * np.clip(.8 + .8 * cloudy(x, y, 15, no + 10), 0, 1.6) * np.exp(-((d - 5.2) / 2.4) ** 2)
        edge = np.clip(d, 0, 99) / ((1.75 if dark else 1.25) * (1 + .40 * cloudy(x, y, 6, no + 5)) * (.45 + .55 * big)); T = T * (1 - thin * .92 * np.exp(-np.maximum(edge, 0) ** 1.5)); bare = np.zeros_like(d)
        if foot: line = p[:, 1].max() - foot + .5 * cloudy(x, y, 9, no + 6) + .25 * cloudy(x, y, 3, no + 7); bare = step(-.10, .10, y - line); T = T + .75 * np.exp(-((line - y - 1.) / 1.5) ** 2) * (y < line)
        C = np.stack([np.interp(T, [.02, .34, .92, 1.75], [clay[i], one[i] * .80 + two[i] * .20, two[i], deep[i] * .80 + two[i] * .20]) for i in range(3)], -1).astype(F)
        if big > .3: far, who, mid = cells(x + .8 * cloudy(x, y, 5, no + 11), y + .8 * cloudy(x, y, 5, no + 12), 8.5, no); C = C * (1 - .13 * np.exp(-(far / .16) ** 2) * step(.35, .9, T) * (.5 + .5 * who))[..., None]; _, who, mid = cells(x, y, 6.5, no + 1); C = C * (1 - .30 * (who > .72) * np.exp(-(mid / (.17 + .12 * who)) ** 2))[..., None]        # a fine net of cracks in the glaze, and a few pits
        lit = .34 + 1.06 * np.clip(f, 0, 1) ** 1.05; C = C * lit[..., None] * (np.array([1., 1., 1.], F) + np.clip(f - .62, -.5, .4)[..., None] * np.array([.10, .02, -.10], F))
        # one window, mirrored once in each body, and the bright room, softly
        rx, ry, rz = 2 * n[..., 2] * n[..., 0], 2 * n[..., 2] * n[..., 1], 2 * n[..., 2] ** 2 - 1; u, v = (rx * .80 + ry * -.60 + .06) / .24, (rx * .60 + ry * .80 + .74) / .17; w = np.exp(-(np.abs(u) ** 2.6 + np.abs(v) ** 2.6)) * step(-.25, .1, rz) * step(.3, 1.1, d) * on; q = s.dim(w, 1.6) * (1 - .35 * ((x - top[0]) / size[0] + (y - top[1]) / size[1])); j = np.unravel_index(int(np.argmax(q)), q.shape); at = np.hypot(x - x[j], y - y[j]) / (4. + .13 * size.max()); w = s.dim(w * np.exp(-at ** 4), .34 if flat > 14 else .55); w = w * min(1 / max(float(w.max()), 1e-3), 3.)
        if flat <= 14:                                            # on a level piece the window lies along the edge that turns toward it
            q = np.exp(-(np.abs(d - 3.5) / 1.35) ** 3) * on; j = np.unravel_index(int(np.argmax(q * np.clip(gx * .6 + gy * .8, 0, 1) * np.exp(-(((x - top[0]) / size[0] - .20) ** 2 + ((y - top[1]) / size[1] - .10) ** 2) / .05))), q.shape); w = s.dim(q * np.exp(-(np.hypot(x - x[j], y - y[j]) / (2.5 + .13 * size.max())) ** 4) * np.clip(gx * 2 + gy * 2.6 + .35, 0, 1), .34); w = 1.1 * big * w / max(float(w.max()), 1e-3)
        face = np.exp(-(((x - top[0]) / size[0] * .7 + (y - top[1]) / size[1] * .7 - .34) / .16) ** 2) * step(3, 9, d) * (flat <= 14) * big
        s.win = np.zeros((s.H, s.W), F); s.win[sl] = w * on; w = w * (gloss >= 1)
        wide = np.exp(-((rx + .45) ** 2 + (ry + .55) ** 2) / .34); far = np.clip(1 - n[..., 2], 0, 1) ** 2.4; C = C + (gloss * (.50 * w + .055 * wide + .045 * face))[..., None] * lin("#FFF8EC") + (gloss * far * .10 * step(-.2, .8, -ry))[..., None] * lin("#DCE6F4") + (gloss * .10 * far * step(.35, .95, ry))[..., None] * lin("#FFD9A8")
        if foot: B = lin("#C99C70") * (.36 + 1.0 * np.clip(f, 0, 1))[..., None] * (1 + .12 * cloudy(x, y, .55, no + 8) + .10 * cloudy(x, y, 4, no + 9))[..., None]; B = B * (1 - .35 * np.exp(-((y - line) / .5) ** 2))[..., None] + (.10 * np.exp(-((y - line - .5) / .9) ** 2))[..., None] * lin("#B4511E"); C = C * (1 - bare)[..., None] + B * bare[..., None]
        return s.lay(sl, on, C, np.stack([gx, gy], -1), keep, cast)

    def part(s, *a, **q): return s.ware(*a, **{"gloss": .5, **q})                                    # a smaller part of a thing: only the largest mirrors the window

    def glint(s, much=1.): s.C = s.C + (.50 * much * s.win)[..., None] * lin("#FFF8EC"); return s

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
        k = s.k; e = e + .10 * cloudy(x, y, 1.6, no) + .16 * cloudy(x, y, 5, no + 1); M = s.now[sl]; on = np.clip(e * k * .8 + .5, 0, 1) * M; q = np.clip(e / thick, 0, 1); h = min(.34 * thick, .75) * np.sqrt(q * (2 - q)) * (1 + .22 * cloudy(x, y, 3, no + 2)) + .05 * cloudy(x, y, 1.1, no + 5); hy, hx = np.gradient(h, 1 / k)
        s.C[sl] *= (1 - .34 * np.exp(-(np.minimum(e, 0) / .42) ** 2) * M)[..., None]; lac = np.clip((e + min(thick / 1.5, 1) * (-.12 + .50 * step(-.1, .7, cloudy(x, y, 8, no + 6)))) * k * .8 + .5, 0, 1) * M; s.C[sl] = s.C[sl] * (1 - .88 * lac)[..., None] + (.88 * lac)[..., None] * lin("#34100C")
        G = s.G[sl] * .8; gx, gy = np.clip(hx, -1.6, 1.6) * .85 + G[..., 0], np.clip(hy, -1.6, 1.6) * .85 + G[..., 1]; n = s.look(gx, gy); f = n @ SUN; t = np.clip(.5 + .5 * f, 0, 1); C = lin("#6E3A10") + (lin("#D2922A") - lin("#6E3A10")) * step(.22, .72, t)[..., None] + (lin("#FBD479") - lin("#D2922A")) * step(.66, 1., t)[..., None]
        hv = SUN + np.array([0, 0, 1.], F); hv = hv / np.sqrt((hv * hv).sum()); C = C * (1 + .06 * cloudy(x, y, .35, no + 3) + .05 * cloudy(x, y, 2.4, no + 4))[..., None] + (.30 * np.clip(n @ hv, 0, 1) ** 9)[..., None] * lin("#FFE7A8")
        q = np.exp(-(np.clip(e, 0, 9) / .20) ** 2) * .40; C = C * (1 - q)[..., None] + q[..., None] * lin("#6A2412"); s.C[sl] = s.C[sl] * (1 - on[..., None]) + C * on[..., None]; s.Au[sl] = np.maximum(s.Au[sl], on); return s

    def seam(s, *lines, w=2.9, much=.75, pool=1.):
        """Cracks that meet: each line starts or ends on another, or at the rim. Thicker where they meet."""
        s.no += 1; no = s.no * 13; P = [crack(l, much, no + i) for i, l in enumerate(lines)]; a, b, sl = s.cut(np.concatenate(P), w + 2); H, W = b[1] - a[1], b[0] - a[0]; yy, xx = np.mgrid[0:H, 0:W].astype(F); x, y = (xx + a[0] + .5) / s.k - s.o, (yy + a[1] + .5) / s.k - s.o; e = None
        for i, p in enumerate(P):
            q = 2; X, Y = x[::q, ::q], y[::q, ::q]; d, z = np.full(X.shape, 1e9, F), np.zeros(X.shape, F); g = np.random.default_rng(no + i); n = len(p); z = max(int(n / 7), 3) + 1; wd = w / 2 * (.98 + .36 * np.interp(np.arange(n), np.linspace(0, n - 1, z), g.uniform(-1, .9, z)))
            for j in range(n - 1):
                v = p[j + 1] - p[j]; t = np.clip(((X - p[j, 0]) * v[0] + (Y - p[j, 1]) * v[1]) / max(v @ v, 1e-6), 0, 1); r = np.hypot(X - p[j, 0] - t * v[0], Y - p[j, 1] - t * v[1]) - wd[j]; d = np.minimum(d, r)
            r = -np.asarray(Image.fromarray(d.astype(F)).resize((W, H), Image.BILINEAR), F); e = r if e is None else np.maximum(e, r) + .7 * pool * np.clip(1 - np.abs(e - r) / 1.8, 0, 1) ** 2 * step(-1.6, .3, np.minimum(e, r))
        return s.gold(sl, x, y, e, w * .52, no)

    def chip(s, pts, w=2.4): s.no += 1; p = crack(joined(path(pts), path(pts)[:1]), .5, s.no); a, b, sl = s.cut(p, 2.); d, x, y = s.far([p], a, b); return s.gold(sl, x, y, d, w, s.no * 13)

    def finish(s, *_): return np.clip(s.C, 0, 1) ** (1 / 2.2), s.U, np.ones_like(s.U)

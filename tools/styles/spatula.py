"""Thick oil color laid on with a knife. Each stroke is one broad pull of paint: two colors half mixed in it run along the way it was pulled, it is smooth where the blade pressed, piled up at its sides and most at its end, torn where the paint ran out. What a stroke leaves bare shows the toned canvas or the paint below. The light comes from the upper left and lives on the ridges alone.
canvas: the toned cloth. knife: a stroke that fills an outline. pull: a stroke along a line. dab: one short touch, thick. Units of 108, y down; later strokes lie on top. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from glazier import F, rgb, cloudy, path, arc, disc, box, turned, joined
from needle import even
from topiary import rr, polar
from corrugated import star, gear
from wax import Sheet
from furnace import drawn, bent, bell, step, grown

CLOTH = "#B4875C"
lin = lambda h: rgb(h) ** 2.2


def worn(p, r):
    """An outline with its corners worn round."""
    p = even(p, .7, True); n = max(1, int(min(r / .7, len(p) / 9))); w = np.hanning(2 * n + 3)[1:-1]; w /= w.sum(); return sum(np.roll(p, i - n, 0) * w[i] for i in range(2 * n + 1))


def blade(line, w, slant=0., no=1):
    """The outline of a pull, no straighter than a hand makes it. w: one width or several from start to end; slant: how far the end leans."""
    p = even(path(line), 1.); q = np.random.default_rng(no); z = np.linspace(0, 1, len(p)); chord = p[-1] - p[0]; long = np.hypot(*chord)
    if np.hypot(*np.diff(p, axis=0).T).sum() < long * 1.01 + .01: p = p + np.outer(np.sin(np.pi * z) * q.uniform(-.030, .030) + np.sin(2 * np.pi * z) * q.uniform(-.008, .008), np.array([-chord[1], chord[0]]))
    t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); w = np.atleast_1d(np.asarray(w, float)); h = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w)[:, None] / 2 * (1 + .05 * np.sin(2 * np.pi * z * q.uniform(.6, 1.4) + q.uniform(0, 6)))[:, None]; a, b = p - n * h, p + n * h
    a[0] -= t[0] * slant; b[0] += t[0] * slant; a[-1] -= t[-1] * slant; b[-1] += t[-1] * slant; return np.concatenate([a, b[::-1]])


class Oil(Sheet):
    def __init__(s, w=134, h=134, k=9, o=8): super().__init__(w=w, h=h, k=k, o=o); z = (s.H, s.W); s.gloss = 1.; s.C, s.Z, s.K = np.zeros(z + (3,), F), np.zeros(z, F), np.zeros(z, F)       # color, thickness, how much bare cloth shows

    def mask(s, ps, a, b):
        im = Image.new("L", ((b[0] - a[0]) * 2, (b[1] - a[1]) * 2), 0); D = ImageDraw.Draw(im); [D.polygon([tuple(v) for v in ((path(p) + s.o) * s.k - a) * 2], fill=0 if n else 255) for n, p in enumerate(ps)]; return np.asarray(im.resize((b[0] - a[0], b[1] - a[1]), Image.BOX), F) / 255

    def canvas(s, pts, color=CLOTH, holes=()):
        """Toned cloth: thin wash, the weave shows."""
        s.no += 1; p = path(pts); a, b, sl = s.cut(p, 2.); d, x, y = s.far([p, *holes], a, b); on = np.clip((d + .5 * cloudy(x, y, 3., s.no)) * s.k + .5, 0, 1); q = 2 * np.pi / 1.15; weave = np.sin(x * q) * np.sin(y * q)
        s.C[sl] = s.C[sl] * (1 - on[..., None]) + on[..., None] * lin(color) * (1 + .16 * weave + .30 * cloudy(x, y, 13, s.no + 1))[..., None]; s.Z[sl] = s.Z[sl] * (1 - on) + on * (.16 + .05 * weave); s.U[sl] = np.maximum(s.U[sl], on); s.K[sl] = np.maximum(s.K[sl], on); return s

    def way(s, a, b, line):
        """How far along a line, and how far beside it, every place is."""
        H, W = b[1] - a[1], b[0] - a[0]; q = 6; h, w = -(-H // q) + 1, -(-W // q) + 1; y, x = np.mgrid[0:h, 0:w].astype(F); x, y = (x * W / (w - 1) + a[0]) / s.k - s.o, (y * H / (h - 1) + a[1]) / s.k - s.o; p = even(path(line), 1.5); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        r = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); i = np.argmin((x[..., None] - p[:, 0]) ** 2 + (y[..., None] - p[:, 1]) ** 2, -1); dx, dy = x - p[i, 0], y - p[i, 1]; return grown(r[i] + dx * t[i, 0] + dy * t[i, 1], (H, W)), grown(-dx * t[i, 1] + dy * t[i, 0], (H, W))

    def knife(s, pts, one, two=None, ang=0., line=None, round_=None, mix=.45, lean=0., load=1., bare=.35, holes=(), torn=1., fine=1., wear=3.2, nicks=1., dry=0., streak=1., rim=1., shaky=1.):
        """one, two: the colors on the blade. ang: the way it is pulled, or line: a line it follows, or round_: a middle it goes around. mix: how much of the second; lean: the second gathers on the right of the way (+) or on its left (-). load: how much paint. bare: how much stays uncovered where the paint runs out. torn: how ragged the ends are. wear: how round the corners. nicks: how many small folds the blade left. dry: how far it breaks open at its ends (one number, or start and end), so that it melts into what lies below. streak: how strongly the colors run in lines. rim: how high its sides pile up. shaky: how uneven its outline."""
        s.no += 1; no = s.no * 11; two = two or one; dry = np.broadcast_to(dry, 2); p = worn(path(pts), wear) if wear else path(pts); a, b, sl = s.cut(p, 3.); d, x, y = s.far([p, *holes], a, b); k = s.k; g = math.radians(ang)
        if round_: r = np.hypot(x - round_[0], y - round_[1]); u, v = np.arctan2(y - round_[1], x - round_[0]) * np.maximum(r.max() * .6, 1), r
        elif line is not None: u, v = s.way(a, b, line)
        else: u, v = x * math.cos(g) + y * math.sin(g), -x * math.sin(g) + y * math.cos(g)
        gy, gx = np.gradient(d, 1 / k); uy, ux = np.gradient(u, 1 / k); m = np.maximum(np.hypot(ux, uy), 1e-3); end = np.clip(-(gx * ux + gy * uy) / m, -1, 1)                    ; end = s.soft(end * .5 + .5, .8) * 2 - 1        # 1 where the stroke ends, -1 where it starts, 0 along its sides
        V = v + 3.2 * cloudy(u, v, 24, no) + 1.1 * cloudy(u, v, 9, no + 20); f = fine; hair = cloudy(u * .06, V, .8 * f, no + 1); rib = cloudy(u * .07, V, 2.6 * f, no + 2); wide = cloudy(u * .09, V, 7.5 * f, no + 3)
        e = d + shaky * 1.3 * cloudy(x, y, 8., no + 4) + shaky * .5 * cloudy(x, y, 2.6, no + 21) + .15 - torn * np.abs(end) ** 2 * (2.6 * (cloudy(u * .05, V, 3.4, no + 22) + .4) + .5 * (rib + .5)); on = np.clip(e * k * .7 + .5, 0, 1)
        # where the paint ran out: long gaps, more toward the end
        ins = on > .5; lo, hi = (u[ins].min(), u[ins].max()) if ins.any() else (0, 1); t = (u - lo) / max(hi - lo, 1e-3); gap = 1.15 * cloudy(u * .16, V, 2.4, no + 5) + .40 * cloudy(u * .3, V, 1., no + 6) + .30 * cloudy(x, y, 1., no + 7); on = on * (1 - step(0, .10, gap - (.93 - .62 * bare * (.35 + .65 * step(.45, 1., t)) - .10 * bare * step(4, 1, d) - 1.25 * (dry[0] * step(.30, 0., t + .16 * cloudy(u * .1, V, 4., no + 23)) + dry[1] * step(.30, 0., 1 - t + .16 * cloudy(u * .1, V, 4., no + 23))))))
        side = 0 if not ins.any() else (v - v[ins].mean()) / max(np.ptp(v[ins]) / 2, 1e-3); w = np.clip(mix + 1.35 * wide + streak * (.42 * rib + .10 * hair) + .45 * lean * side, 0, 1); w = w * w * (3 - 2 * w); c = lin(one) * (1 - w)[..., None] + lin(two) * w[..., None]; c = c * (1 + streak * (.05 * hair + .08 * rib))[..., None]
        # how thick it lies
        blob = np.clip(.55 + 1.5 * cloudy(x, y, 7, no + 8) + .5 * cloudy(x, y, 2.8, no + 11), .06, 1.5); q = np.clip(e / 1.1, 0, 1); body = np.sqrt(q * (2 - q))
        z = load * (.62 * body + rim * 1.05 * bell(e, 1.05, .95) * (1 - .8 * np.abs(end)) * blob + (1 - .85 * max(dry)) * rim * 1.55 * bell(e, 1.5, 1.25) * np.clip(end, 0, 1) * (.35 + .65 * blob) + step(.5, 3, e) * (.05 * hair + .20 * rib + .22 * cloudy(u * .5 + v * .3, v - u * .2, 17, no + 9)) + .30 * nicks * step(.16, .34, cloudy(u * .12, V, 3.1, no + 10)) * step(1, 4, e))
        old = s.Z[sl]; s.Z[sl] = old * (1 - on) + on * (.55 * s.soft(np.clip(old / 6, 0, 1), .8) * 6 + np.maximum(z, .05)); s.K[sl] *= 1 - on; s.C[sl] = s.C[sl] * (1 - on[..., None]) + on[..., None] * c; s.U[sl] = np.maximum(s.U[sl], np.clip(e * k * .7 + .5, 0, 1) * (on > .02)); return s

    def pull(s, line, w, one, two=None, slant=0., **q): return s.knife(blade(line, w, slant, s.no + 1), one, two, line=line, **q)
    def dab(s, x, y, ang, long, w, one="#FFFBEF", two=None, **q): t = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]) * long / 2; return s.pull([(x - t[0], y - t[1]), (x + t[0] * .1 - t[1] * .10, y + t[1] * .1 + t[0] * .10), (x + t[0], y + t[1])], (w * .75, w * 1.1, w * .85), one, two, **{"load": 1.35, "bare": 0, "torn": .25, "wear": min(w, long) * .55, **q})

    def inside(s):
        """Bare cloth belongs between the strokes. Where it lies open at the outline of a thing it is cut away."""
        if s.K.max() < .5: return s.U
        q = 3; P = np.pad((s.U * (1 - s.K))[::q, ::q] > .5, 1).astype(np.uint8) * 255; P = np.array(Image.fromarray(P).filter(ImageFilter.MaxFilter(5))); P[(P == 0) & (np.pad(s.U[::q, ::q], 1) < .02)] = 64; im = Image.fromarray(P).copy()
        for y, x in zip(*np.nonzero(P == 64)):               # every open place, also the hole of a wheel, reaches as far as cloth lies next to it
            if im.getpixel((int(x), int(y))) == 64: ImageDraw.floodfill(im, (int(x), int(y)), 128, thresh=64)
        out = np.asarray(im.point(lambda v: 255 * (v == 128)).filter(ImageFilter.MaxFilter(7)), F)[1:-1, 1:-1] / 255
        return s.U * (1 - np.clip(s.K / np.maximum(s.U, 1e-3), 0, 1) * np.repeat(np.repeat(out, q, 0), q, 1)[:s.H, :s.W])

    def finish(s, *_):
        Z = np.asarray(Image.fromarray(s.Z).resize((s.W, s.H)), F); q = np.pad(Z, 1, mode="edge"); Z = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 2 * Z) / 6; Z = (Z + np.roll(Z, 1, 0) + np.roll(Z, 1, 1) + np.roll(Z, (1, 1), (0, 1))) / 4; gy, gx = np.gradient(Z, 1 / s.k); n = np.stack([-gx * .85, -gy * .85, np.ones_like(gx)], -1); n /= np.sqrt((n * n).sum(-1, keepdims=True))
        L = np.array([-.50, -.60, .625], F); f = n @ L / .625; low = np.clip(s.soft(np.clip(np.roll(Z, (int(.9 * s.k), int(.75 * s.k)), (0, 1)) / 6, 0, 1), .5) * 6 - Z, 0, 1.2); hv = L + np.array([0, 0, 1.], F); hv /= np.sqrt((hv * hv).sum()); sp = np.clip(n @ hv, 0, 1) ** 26; flat = hv[2] ** 26
        C = s.C * (np.clip(.10 + .90 * f, .30, 1.42) * (1 - .30 * low))[..., None] * np.where((f < 1)[..., None], np.array([.97, .98, 1.05], F), 1.) + (np.clip(sp - flat * 1.15, 0, 1) * .42 * s.gloss)[..., None] * np.array([1., .97, .90], F)
        return np.clip(C, 0, 1) ** (1 / 2.2), s.inside(), np.ones_like(s.U)

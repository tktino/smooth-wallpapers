"""A tall old hedge an hour before sunset. On its top a hare and a wren, clipped from the same leaves, and what the gardener left behind. By night the moon behind the hare, fireflies and a lantern.
Drawn leaf by leaf with tools/styles/shears.py. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image
from render import SCENE
from two import both, fine
import shears
from shears import Hedge, cloudy, dice, disc, path, rgb, step, F, TURNS, LARGE

EDGE = {"tall": 951, "wide": 568}                                   # where the hedge ends above
G = "#3E6B52"                                                       # what the figures are clipped from; the light of the scene is laid over it later


# ---- The figures
def hare():
    """Sitting upright and looking to the right, ears laid back a little."""
    z = .74; q = lambda p: path(p) * z + (12, 16); k = dict(leaf=2.5, rough=.2); b = Hedge()
    b.bush(q("M73 26C67 14 62 -4 65 -24C76 -16 82 4 81 24Z"), G, deep=5, **k); b.bush(q(disc(7, 90, 8)), G, deep=6, **k)
    b.bush(q("M16 104C4 92 2 70 14 56C25 43 42 42 56 41C70 40 78 50 77 64C76 80 74 92 74 104Z"), G, deep=22, **k)
    b.bush(q("M63 58L78 55C80 70 79 82 79 93C86 95 89 99 87 104L64 104C66 88 62 74 63 58Z"), G, deep=8, shade=.4, **k)
    b.bush(q("M14 104C5 90 10 68 28 63C46 60 58 74 56 91C56 97 62 98 65 104Z"), G, deep=15, shade=.55, **k)
    b.bush(q("M53 52C53 33 62 21 77 21C88 21 96 27 101 34C104 41 100 47 92 48C86 51 80 57 73 63C62 66 53 62 53 52Z"), G, deep=13, shade=.35, **k)
    b.bush(q("M68 29C52 24 37 10 29 -11C43 -11 63 2 77 24Z"), G, deep=5, shade=.5, **k); return b


def wren():
    """Small and round, its head and its tail up, looking to the left."""
    k = dict(leaf=5.2, rough=.4); b = Hedge(); b.bush("M62 60L82 14C90 10 102 14 105 21L88 70Z", G, plane=5, **k); b.bush("M16 50C16 38 26 34 40 38C58 40 78 46 88 58C86 80 70 96 50 96C28 96 14 74 16 50Z", G, deep=26, **k); b.bush("M20 28L-1 36L20 45Z", G, deep=5, leaf=3.6, shade=.2); b.bush(disc(33, 36, 18), G, deep=18, shade=.25, **k); b.bush("M46 58C60 54 76 58 84 64C76 78 58 80 48 72Z", G, deep=8, shade=.5, **k); return b


class Garden:
    def __init__(s, name, over, night):
        s.w, s.h = SCENE[name]; s.k, s.night, s.name = over, night, name; s.W, s.H = round(s.w * over), round(s.h * over); s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype(F); s.x = (s.x + .5) / over; s.y = (s.y + .5) / over
        s.C = np.zeros((s.H, s.W, 3), F); s.A = np.zeros((s.H, s.W), F); s.near = np.zeros((s.H, s.W), F); s.base = EDGE[name]

    def box_(s, x0, y0, x1, y1): k = s.k; return np.s_[max(0, int(y0 * k)):min(s.H, int(y1 * k) + 1), max(0, int(x0 * k)):min(s.W, int(x1 * k) + 1)]
    def lay(s, q, m, c, near=None, front=True):
        s.C[q] = s.C[q] * (1 - m[..., None]) + np.asarray(c, F) * m[..., None]
        if front: s.A[q] = np.maximum(s.A[q], m)
        if near is not None: s.near[q] = s.near[q] * (1 - m) + near * m

    # -- behind
    def sky(s, moon, clouds):
        at = s.y / s.base; stops = [(0, "#0A1126"), (.45, "#121E40"), (.78, "#22335F"), (1, "#3A4F82")] if s.night else [(0, "#2F4F88"), (.40, "#45669E"), (.565, "#54719F"), (.68, "#8492AE"), (.81, "#C9B0A0"), (.92, "#F2CF98"), (1, "#FCE2AC")]
        s.C[:] = np.stack([np.interp(at, [a for a, _ in stops], [rgb(c)[i] for _, c in stops]) for i in range(3)], -1)
        for lay_, (size, long, far) in enumerate(((150, 6.5, 0), (60, 8, 3), (24, 9, 6))): n = cloudy(s.x / long + s.y * .16, s.y + s.x * .05, size, 11 + lay_) if lay_ == 0 else n + cloudy(s.x / long + s.y * .16, s.y + s.x * .05, size, 11 + lay_) * (.55, .3)[lay_ - 1]
        m = step(.08, .62, n) * np.interp(at, [0, .50, .575, .68, .86, 1], [.07, .07, .10, .5, .62, .2]) * clouds; c = np.stack([np.interp(at, [0, .6, 1], [rgb(v)[i] for v in (("#20305A", "#33466F", "#5A6A96") if s.night else ("#7C97BE", "#E8C6B4", "#FFF0CC"))]) for i in range(3)], -1); s.C += (c - s.C) * (m * (.55 if s.night else 1))[..., None]
        if s.night:
            g = np.random.default_rng(5); lo, hi = .10 * s.h, .235 * s.h
            for x, y, r, a in zip(g.uniform(10, s.w - 10, 90), g.uniform(10, s.base - 90, 90), g.uniform(.7, 1.5, 90), g.uniform(.25, .8, 90)):
                if lo < y < hi and .06 * s.w < x < .94 * s.w: continue
                q = s.box_(x - 4, y - 4, x + 4, y + 4); d = np.hypot(s.x[q] - x, s.y[q] - y); s.C[q] += (a * np.exp(-(d / r) ** 2))[..., None] * rgb("#DDE6FF")
            x, y, r = moon; d = np.hypot(s.x - x, s.y - y); s.C += (.20 * np.exp(-(np.clip(d - r, 0, None) / 46)) + .10 * np.exp(-(np.clip(d - r, 0, None) / 150)))[..., None] * rgb("#F4E6C0"); q = s.box_(x - r - 4, y - r - 4, x + r + 4, y + r + 4)
            u, v = s.x[q], s.y[q]; f = .95 + .10 * cloudy(u, v, r * .42, 3) + .07 * cloudy(u, v, r * .16, 4) + .03 * cloudy(u, v, r * .05, 6) - .10 * (d[q] / r) ** 4; s.lay(q, np.clip((r - d[q]) * s.k / 1.6 + .5, 0, 1), rgb("#FBEFCF") * f[..., None], 0, False)
        s.moon = moon

    def far(s, things):
        """Old trees clipped to cones and balls, far off in the haze."""
        c = rgb("#2A3C66") if s.night else rgb("#B79A72"); m = np.zeros_like(s.A)
        for kind, x, w, h in things:
            y0 = s.base - h; e = 1.6 * cloudy(s.x, s.y, 5, 9) + 1.2 * cloudy(s.x, s.y, 2.2, 8); t = np.clip((s.y - y0) / h, 0, 1); d = (w / 2 * t ** .8 - np.abs(s.x - x) + e) if kind == "cone" else w / 2 - np.hypot(s.x - x, s.y - y0 - w / 2) + e
            if kind == "ball": d = np.maximum(d, np.where(s.y > y0 + w * .7, 4 - np.abs(s.x - x), -9))
            m = np.maximum(m, np.clip(d * s.k * .5 + .5, 0, 1) * (s.y > y0 - 4))
        f = 1 - .10 * np.clip((s.x - s.w * .5) / s.w, -1, 1) + .10 * cloudy(s.x, s.y, 7, 5); s.C += (c * f[..., None] - s.C) * (m * (.75 if s.night else .62))[..., None]; s.near = np.maximum(s.near, m * .12)

    # -- the light of the scene on leaves
    def tone(s, f, sun=0.):
        """f: how light a leaf is, sun: how much of the low sun reaches it."""
        f = np.clip(f, 0, 1.15); a = [rgb(c) for c in (("#040A14", "#1B3646", "#4E7488") if s.night else ("#081A18", "#2F5F40", "#86A256"))]; q = np.where(f[..., None] < .55, a[0] + (a[1] - a[0]) * (f / .55)[..., None], a[1] + (a[2] - a[1]) * ((f - .55) / .45)[..., None]); return q + (rgb("#FFC868" if not s.night else "#C9D8F2") - q) * (np.clip(sun, 0, 1) * np.clip(f * 1.5, 0, 1))[..., None]

    def figure(s, b, x, foot, high, near, bright=1.):
        """One clipped figure: its foot sinks into the leaves of the hedge."""
        a = np.dstack([np.clip(b.C, 0, 1), b.A]); rows, cols = np.where(b.A.max(1) > .5)[0], np.where(b.A.max(0) > .5)[0]; a = a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]; z = high * s.k / a.shape[0]; size = (round(a.shape[1] * z), round(a.shape[0] * z)); P = 14
        im = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize(size, Image.LANCZOS), F) for i in range(4)]); im = np.pad(np.clip(im, 0, 1), ((P, P), (P, P), (0, 0))); m = im[..., 3]; g = im[..., :3] @ np.array([.3, .55, .15], F) / np.maximum(m, .02); f = np.clip((g - .05) / .50, 0, 1.1) * bright
        soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(shears.ImageFilter.GaussianBlur(5 * s.k)), F) / 255; gy, gx = np.gradient(soft); n = np.hypot(gx, gy) + 1e-6; rim = np.clip(1.25 - soft * 1.35, 0, 1) * m
        sun = rim * np.clip(.35 + .75 * (gx - .25 * -gy) / n, 0, 1) * (.50 if s.night else .95) + (0 if s.night else .26 * step(.42, .85, f)); x0, y0 = round(x * s.k - size[0] / 2) - P, round(foot * s.k) - size[1] - P; q = np.s_[max(y0, 0):y0 + m.shape[0], max(x0, 0):x0 + m.shape[1]]; s.lay(q, m, s.tone(f * (.92 if s.night else 1.06), sun), near)

    def hedge(s, edge, size, niche=None):
        """The hedge itself. edge(x): its upper edge; size: of its leaves. The low sun comes from the left and lies in broad soft waves on the face."""
        k = s.k; e = edge(s.x[0]); d = s.y - e[None]; w, h = s.w, s.h; deep = np.clip(d / (h - s.base), 0, 1)
        wave = cloudy(s.x + s.y * .55, s.y * .55 - s.x * .12, 300, 21) + .5 * cloudy(s.x + s.y * .4, s.y * .7, 130, 22); clump = cloudy(s.x, s.y, 46, 23) + .6 * cloudy(s.x, s.y, 23, 24); f = .47 - .15 * deep + .30 * wave + .07 * clump - .07 * (s.x / w - .5); f += .30 * np.exp(-(np.clip(d, 0, None) / 17) ** 2) - .10 * np.exp(-((d - 44) / 20) ** 2)
        sun = np.clip(.78 * wave + .16 - .30 * (s.x / w) - .30 * deep, 0, 1) * .62 + .50 * np.exp(-(np.clip(d, 0, None) / 13) ** 2) * (1 - .35 * s.x / w)
        if niche is not None: n = niche(s.x, s.y); f = f * (1 - .66 * step(-3, 26, n)) + .26 * np.exp(-((n + 9) / 9) ** 2) * (s.x > niche.x) * (d > 0) + .10 * np.exp(-((n + 9) / 9) ** 2); sun *= 1 - step(-4, 6, n)
        if s.night: sun = .22 * np.exp(-(np.clip(d, 0, None) / 11) ** 2) + np.clip(.10 * wave, 0, 1); f *= .86
        base = np.clip((d - 2) * k + .5, 0, 1); q = s.box_(0, e.min() - 30, w, h); s.lay(q, base[q], s.tone(f[q] * .30), None); s.near = s.near * (1 - base) + (.55 + .35 * deep) * base
        kinds = [leaf for leaf in shears.leaves(round(size * k / shears.K, 2), .52)]
        def paint(gap, seed, up, spread, share=1., glint=0.):
            i, j = np.meshgrid(np.arange(int(w / gap) + 3), np.arange(int((h - e.min() + 20) / gap) + 3)); i, j = i.ravel(), j.ravel(); o = np.argsort(dice(i, j, seed + 5)); i, j = i[o], j[o]; x, y = (i - 1 + dice(i, j, seed)) * gap, e.min() - 8 + (j + dice(i, j, seed + 1)) * gap; r = [dice(i, j, seed + z) for z in (2, 3, 4, 6, 7)]
            ok = (y > np.interp(x, s.x[0], e) + 1.5 - 3 * r[4]) & (r[2] < share) & (y < h + 12); x, y = x[ok], y[ok]; r = [v[ok] for v in r]; kx, ky = np.clip((x * k).astype(int), 0, s.W - 1), np.clip((y * k).astype(int), 0, s.H - 1); f0 = f[ky, kx] * (1 + up) + spread * (r[1] - .5); hot = r[3] < glint; c = s.tone(np.where(hot, f0 + .22, f0), sun[ky, kx] * (.55 + .9 * r[0])) * (1 + .10 * np.stack([r[2] / share - .5, .3 * (r[0] - .5), .5 - r[2] / share], -1)); c = np.where(hot[:, None], c * .8 + .2 * (rgb("#8FB0D8") * .55 if s.night else rgb("#CFE0D8") * .75), c); way = (r[0] * TURNS).astype(int) % TURNS + TURNS * (r[1] * LARGE).astype(int)
            for a in range(len(x)):
                m, v, sh, n = kinds[way[a]]; X, Y = int(x[a] * k), int(y[a] * k); y0, y1, x0, x1 = max(Y - n, 0), min(Y + n + 1, s.H), max(X - n, 0), min(X + n + 1, s.W)
                if y0 >= y1 or x0 >= x1: continue
                q, t = np.s_[y0:y1, x0:x1], np.s_[y0 - Y + n:y1 - Y + n, x0 - X + n:x1 - X + n]; M = m[t]; s.C[q] = s.C[q] * sh[t] * (1 - M) + np.clip(c[a] * (1 + 1.3 * v[t]), 0, 1) * M; s.A[q] = np.maximum(s.A[q], M[..., 0])
        paint(size * .56, 31, -.38, .10); paint(size * .60, 41, -.04, .15, .88); paint(size * .82, 51, .20, .14, .36, .016)

    # -- what the gardener left
    def rod(s, pts, r, color, near=.7, wood=True, r1=None):
        """A round bar along a line, lit from the left."""
        p = np.array(pts, F); pad = r + 3; q = s.box_(p[:, 0].min() - pad, p[:, 1].min() - pad, p[:, 0].max() + pad, p[:, 1].max() + pad); x, y = s.x[q], s.y[q]; best = np.full(x.shape, 1e9, F); side = np.zeros_like(x); along = np.zeros_like(x); L = 0.; R = np.full(x.shape, r, F); whole = np.hypot(*np.diff(p, axis=0).T).sum()
        for a, b in zip(p[:-1], p[1:]): v = b - a; l = float(np.hypot(*v)); u = v / l; t = np.clip((x - a[0]) * u[0] + (y - a[1]) * u[1], 0, l); dx, dy = x - a[0] - t * u[0], y - a[1] - t * u[1]; d = np.hypot(dx, dy); c = d < best; best = np.where(c, d, best); side = np.where(c, dx * -.8 + dy * -.6, side); along = np.where(c, L + t, along); L += l
        if r1 is not None: R = r + (r1 - r) * along / whole
        n = side / R; f = np.clip(.52 + .46 * n - .25 * np.abs(n) ** 3, .1, 1.05) * (1 + (.22 * cloudy(along / 9, side, 1.1, 5) + .10 * cloudy(along, side, 7, 6) if wood else 0) + .30 * np.exp(-((n - .45) / .2) ** 2) * (not wood)); m = np.clip((R - best) * s.k + .5, 0, 1); s.lay(q, m, s.metal(color, f * (1 if wood else 1.15)), near)

    def metal(s, color, f): c = rgb(color) * f[..., None]; return c * np.array([.26, .36, .56], F) if s.night else c * np.array([1.12, 1.0, .84], F)

    def sheet(s, pts, color, f=lambda x, y: 1 + 0 * x, near=.7):
        """A flat piece."""
        p = path(pts) if isinstance(pts, str) else np.array(pts, F); q = s.box_(p[:, 0].min() - 3, p[:, 1].min() - 3, p[:, 0].max() + 3, p[:, 1].max() + 3); H, W = s.x[q].shape; im = Image.new("L", (W * 4, H * 4)); oy, ox = q[0].start, q[1].start; shears.ImageDraw.Draw(im).polygon([((a * s.k - ox) * 4, (b * s.k - oy) * 4) for a, b in p], fill=255); m = np.asarray(im.resize((W, H), Image.BOX), F) / 255; s.lay(q, m, s.metal(color, np.clip(f(s.x[q], s.y[q]), 0, 1.4)), near)

    def shears(s, x, y, z=1., lean=0.):
        """The gardener's shears, standing with the tips of the blades in the hedge at (x, y)."""
        t = math.radians(lean); at = lambda p: [(x + z * (u * math.cos(t) - v * math.sin(t)), y + z * (u * math.sin(t) + v * math.cos(t))) for u, v in p]
        for d in (1, -1):
            f = lambda q: at([(d * u, v) for u, v in q]); s.sheet(f([(-6, -50), (6, -56), (17, 0), (10, 6)]), "#5C6873", lambda X, Y, d=d: .90 + .16 * cloudy(X, Y, 9, 4) + .22 * d); s.rod(f([(1, -52), (-7, -66), (-10, -78)]), 2.8 * z, "#7C858F", wood=False); s.rod(f([(-10, -78), (-22, -138)]), 4.4 * z, "#B5793F", r1=5.6 * z); s.rod(f([(-9.6, -76), (-11.2, -84)]), 5.4 * z, "#C9A24A", wood=False)
        s.rod(at([(-.5, -53), (.5, -53)]), 5 * z, "#8C959E", wood=False)

    def ladder(s, x0, y0, x1, y1, wide, steps):
        """An old ladder that leans on the hedge: from its top (x0, y0) down to (x1, y1)."""
        a, b = np.array([x0, y0]), np.array([x1, y1]); grow = 1.22
        q = s.box_(min(x0, x1) - wide, s.base, max(x0, x1) + wide * 1.4, y1); s.C[q] *= (1 - .42 * np.clip(np.exp(-((s.x[q] - np.interp(s.y[q], [y0, y1], [x0, x1]) - 16) / (wide * .62)) ** 4), 0, 1))[..., None]
        for i in range(steps): t = (i + .55) / steps; c = a + (b - a) * t; w = wide / 2 * (1 + (grow - 1) * t); s.rod([(c[0] - w, c[1] + 2), (c[0] + w, c[1] - 1)], 5.6, "#B98350")
        for d in (-1, 1): s.rod([(x0 + d * wide / 2, y0), (x1 + d * wide / 2 * grow, y1)], 7, "#A8743F", r1=8.4)

    def lantern(s, x, y, z=1.):
        """Hangs by its ring at (x, y)."""
        p = lambda q: [(x + u * z, y + v * z) for u, v in q]; s.rod(p([(9 * math.sin(t), 9 - 9 * math.cos(t)) for t in np.linspace(0, 6.3, 20)]), 1.7 * z, "#4A4E56", wood=False)
        glass = p([(-15, 38), (15, 38), (19, 80), (-19, 80)]); q = s.box_(x - 26 * z, y + 30 * z, x + 26 * z, y + 90 * z); u, v = s.x[q], s.y[q]; m = np.clip((np.interp((v - y) / z, [38, 80], [15, 19]) * z - np.abs(u - x)) * s.k + .5, 0, 1) * (v > y + 38 * z) * (v < y + 80 * z); d = np.hypot((u - x) / 9, (v - y - 64 * z) / 17) / z; s.lay(q, m, (rgb("#FFB650") + (rgb("#FFF6D0") - rgb("#FFB650")) * np.exp(-d ** 2 * 1.3)[..., None]) if s.night else rgb("#E9D3A0") * (.62 + .34 * step(6, -8, u - x))[..., None], .72)
        if not s.night: s.rod(p([(0, 66), (0, 78)]), 3.6 * z, "#F4ECD8", wood=False)
        for d in (-1, -.02, 1): s.rod(p([(d * 15, 38), (d * 19, 80)]), 1.6 * z, "#3C4048", wood=False)
        s.sheet(p([(-7, 18), (7, 18), (21, 38), (-21, 38)]), "#4C525C", lambda X, Y: 1.05 - .4 * step(-10 * z, 16 * z, X - x)); s.rod(p([(-20, 38), (20, 38)]), 2.4 * z, "#4A4E56", wood=False); s.rod(p([(-22, 81), (22, 81)]), 3.2 * z, "#4A4E56", wood=False); s.rod(p([(0, 14), (0, 20)]), 4 * z, "#4A4E56", wood=False); s.lamp = (x, y + 62 * z, z)

    def glow(s, flies):
        if not s.night: return
        x, y, z = s.lamp; d = np.hypot(s.x - x, s.y - y); s.C += ((.36 * np.exp(-(d / (105 * z)) ** 2) + .30 * np.exp(-(d / (34 * z)) ** 2))[..., None]) * rgb("#FFAE52") * (.22 + 2.6 * s.C)
        for i, (x, y) in enumerate(flies): q = s.box_(x - 60, y - 60, x + 60, y + 60); d = np.hypot(s.x[q] - x, s.y[q] - y); z = .8 + .5 * dice(i, 1, 3); s.C[q] += (.26 * np.exp(-(d / (15 * z)) ** 2) + .95 * np.exp(-(d / (3.6 * z)) ** 2))[..., None] * rgb("#E4FF96")


def bumpy(x, base): return base + 3.2 * cloudy(x, 0 * x, 90, 5) + 1.6 * cloudy(x, 0 * x, 22, 6)


def paint(name, i, over):
    s = Garden(name, over, i == 3); b = s.base
    if name == "tall":
        s.sky((372, 752, 172), .9); s.far([("cone", 46, 62, 92), ("cone", 640, 54, 74), ("ball", 826, 60, 66), ("cone", 1010, 72, 112), ("cone", 1070, 60, 84)])
        s.shears(140, b + 12, 1.42, -11); s.figure(hare(), 392, b + 12, 332, .6); s.figure(wren(), 716, b + 10, 108, .6)
        s.rod([(934, b + 14), (934, b - 152), *[(913.5 + 20.5 * math.cos(t), b - 152 - 20.5 * math.sin(t)) for t in np.linspace(.2, math.pi, 14)]], 3.6, "#4A4E56", wood=False); s.lantern(893, b - 160, 1.12); s.hedge(lambda x: bumpy(x, b), 16)
        s.glow([(40, 1050), (1046, 1180), (58, 1420), (1036, 1540), (44, 1800), (1050, 1930), (70, 2160), (1030, 880), (560, 905), (60, 840)])
    else:
        g = (1640, 210, 150); top = lambda x: b - g[2] * np.sqrt(np.clip(1 - ((x - g[0]) / (g[1] * 1.0)) ** 2, 0, 1)) ** .9; inner = lambda x, y: np.where(y > b + 40, 112 - np.abs(x - g[0]), 112 - np.hypot(x - g[0], (y - b - 40) * .92)); inner.x = g[0]
        s.sky((905, 420, 128), .9); s.far([("cone", 60, 70, 86), ("ball", 170, 60, 66), ("cone", 740, 60, 70), ("ball", 1240, 66, 60), ("cone", 1330, 60, 78), ("cone", 1960, 74, 100), ("ball", 2060, 64, 70), ("cone", 2150, 66, 90)])
        s.shears(610, b + 10, 1.2, 12); s.figure(hare(), 922, b + 11, 232, .6); s.figure(wren(), 1628, b - g[2] + 9, 76, .62)
        s.hedge(lambda x: np.minimum(bumpy(x, b), top(x) + 3 * cloudy(x, 0 * x, 24, 6)), 15, inner); s.ladder(330, b - 74, 262, 1440, 96, 11); s.rod([(1640, b - 84), (1640, b - 34)], 2.4, "#4A4E56", wood=False); s.lantern(1640, b - 36, 1.25)
        s.glow([(40, 700), (90, 1060), (480, 1290), (1800, 640), (1590, 800), (1690, 1010), (2120, 760), (2160, 1120), (1980, 1310), (1420, 520), (740, 540)])
    return fine(np.clip(s.C, 0, 1) ** 2.2, .006), np.clip(s.A, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "After the Shears", "about": "A clipped hare and a wren on an old hedge, and the shears left behind. The moon rises at night.", "added": "2026-12-29", "tags": ["garden", "topiary", "hedge", "hare", "bird", "leaves", "sunset", "moon", "lantern", "fireflies", "day and night"]}, paint, {"tall": .2178, "wide": .2178}, over=1.5, jobs=2, quality=92)

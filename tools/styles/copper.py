"""Hammered Copper: every app is a small thing beaten by hand from sheet metal. The marks of the hammer run in rows along the outline of each sheet, and every mark is a shallow hollow of its own.
Bright copper mirrors what is round it; copper that stood in the weather is blue-green and dull, and where a hand or the rain rubs it the metal shows again. Brass and tin come in small parts only.
Light from the upper left. One viewpoint for each thing.
  python3 -W ignore tools/styles/try.py copper <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, arc, soft
from stoneware import _swell, box, cog, mir, rain, ring, steam

F = np.float32
# what a metal looks like from the dark to the brightest thing it mirrors
METAL = dict(copper="#1C0906 #4E1C0E #963F1C #CB6A34 #EC9A62 #FACBA4 #FFF4E8", brass="#1E1304 #553809 #9A6B1A #D09C36 #EECA6C #FBEAAE #FFFBEA", tin="#14171A #3B4247 #6E777C #A0A9AC #CBD2D2 #EAEEED #FFFFFF",
             burnt="#0B0504 #1D0D0A #341912 #4C271B #7A4A37 #C49A84 #FFF1E6", green="#123F3A #1F6158 #34857A #55A796 #7FC4B1 #B2E0D0 #E6F8F0")
STOPS = (0, .20, .42, .62, .80, .93, 1.06)
# one room for all of them: light above, a bright window, then the dark horizon, and a warm glow from the floor
ROOM = ((-1.3, .34), (-.95, .62), (-.70, .80), (-.50, 1.0), (-.34, .97), (-.17, .74), (.02, .54), (.13, .22), (.22, .09), (.33, .13), (.46, .40), (.62, .62), (.78, .52), (.95, .22), (1.3, .10))


def ramp(m, e):
    c = [lin(v) for v in METAL[m].split()]; return np.stack([np.interp(e, STOPS, [v[i] for v in c]) for i in range(3)], -1).astype(F)


def sheet(poly, m="copper", dent=5.2, rim=0, flat=8, inlay=(), seams=(), holes=(), age=0., deep=1., form="plate", mid=None, bow=0, bare=(), rain=False, shine=.42, seed=0):
    """One sheet of metal. dent: how large the hammer marks are (0: smooth and polished); rim: how thick its rolled edge is; flat: how high it is beaten out; inlay: (metal, outline) let into it; seams: (path, width), folds
    that stand up; age: how much green has grown on it; deep: how deep the marks are; form: plate, or turned (a vessel: it mirrors in upright bands, and the marks go round it, bent by bow), long (the same lying down: a body or a neck, light along its back), or bead (small and round: one soft light and no bands); mid: marks in circles round this
    point; bare: (x, y, radius), where the green is rubbed off; rain: whether water runs down it; shine: how much the green still mirrors."""
    return dict(q=P(poly), m=m, dent=dent, rim=rim, flat=flat, inlay=[(c, P(q)) for c, q in inlay], seams=[(P(q), w) for q, w in seams], holes=[P(h) for h in holes], age=age, deep=deep, form=form, mid=[mid] if mid else [], bow=bow, bare=[([(x, y)], r) for x, y, r in bare], rain=rain, shine=shine, seed=seed, w=0)


def rod(path, w, m="copper", dent=0, **k): return dict(sheet(path, m, dent, flat=0, **k), w=w)
def rivet(x, y, r=2.6, m="copper"): return sheet(disc(x, y, r), m, 0, flat=0, form="bead")


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), **{n: s[n] * k for n in ("w", "dent", "rim", "flat", "bow")}, inlay=[(c, f(q)) for c, q in s["inlay"]], seams=[(f(q), w * k) for q, w in s["seams"]], holes=[f(h) for h in s["holes"]], mid=f(s["mid"]) if s["mid"] else [], bare=[(f(q), r * k) for q, r in s["bare"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    q = np.array([(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- the hammer
def _marks(d, on, size, s, X, Y, g):
    """Where the hammer fell, in rows that follow the form: rings round a vessel, circles round a middle, or lines along the outline. For every dot the way to the middle of its mark, and how far the next one is."""
    c = []; ys, xs = np.nonzero(on); px, py = X[ys, xs], Y[ys, xs]; tol = 1.2 * float(X[0, 1] - X[0, 0])
    if s["form"] == "turned":
        for r, y in enumerate(np.arange(py.min() - s["bow"], py.max() + size, size * .86)):
            i = np.abs(py - y - s["bow"] * .5) < tol * 2
            if not i.any(): continue
            a, b = px[i].min(), px[i].max(); n = max(round((b - a) * 1.45 / size), 3)
            for t in range(n): v = math.pi * ((t + .5 * (r % 2) + .25) / n - .5); c.append(((a + b) / 2 + (b - a) / 2 * math.sin(v), y + s["bow"] * math.cos(v)))
    else:
        v = np.hypot(px - s["mid"][0][0], py - s["mid"][0][1]) if s["mid"] else d[ys, xs]; r = v.min() // size * size + size * .5
        while r < v.max() + size * .2:
            i = np.abs(v - r) < tol
            if i.any():
                p = np.stack([px[i], py[i]], 1); m = s["mid"][0] if s["mid"] else p.mean(0); p = p[np.argsort((np.arctan2(p[:, 1] - m[1], p[:, 0] - m[0]) + r) % 6.283)]; free = np.ones(len(p), bool)
                while free.any(): j = int(np.argmax(free)); c.append(tuple(p[j])); free &= np.hypot(*(p - p[j]).T) > size * .90
            r += size * .86
    c = np.array(c, F) + g.normal(0, .045 * size, (len(c), 2)).astype(F); a, b = np.full(X.shape, 1e9, F), np.full(X.shape, 1e9, F); w = np.zeros(X.shape, int)
    for i, (u, t) in enumerate(c): e = np.hypot(X - u, Y - t); m = e < a; b = np.where(m, a, np.minimum(b, e)); a = np.where(m, e, a); w = np.where(m, i, w)
    return X - c[w, 0], Y - c[w, 1], np.clip(b - a, 0, size)


def lay(t, s, i=0):
    k = t.k; g = np.random.default_rng(s["seed"] * 31 + i * 7 + 5); m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    if m.max() < .5: return
    ys, xs = np.nonzero(m > .5); e = round(7 * k); y0, y1, x0, x1 = ys.min() / k, ys.max() / k, xs.min() / k, xs.max() / k; b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; a = m[b]; X, Y = t.x[b], t.y[b]; n = t.n; hh, ww = a.shape
    f = np.zeros_like(m); f[b] = _swell(a, k); f = np.clip(t.blur(f, .22 * k), 0, None)
    if s["flat"]: q = s["flat"] ** 2 * .42; f = q * (1 - np.exp(-f / q))
    f = f[b]; r = max(1, round(k / 4)); big = lambda v, how=Image.BICUBIC: np.asarray(Image.fromarray(v.astype(F)).resize((ww, hh), how)); low = np.asarray(Image.fromarray(a).resize((-(-ww // r), -(-hh // r)), Image.BOX)) > .5; dl = edt(np.pad(low, 1))[1:-1, 1:-1].astype(F) * r / k; d = big(dl)
    full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - hh), (b[1].start, t.W - b[1].start - ww))); smooth = lambda v, w: t.blur(full(v), w * k)[b]
    # how it is made: a rolled edge, folds, beaten marks
    H = np.zeros_like(a); rim = s["rim"]; inner = np.ones_like(a); crest = np.zeros_like(a); hollow = np.zeros_like(a); mx, my = np.zeros_like(a), np.zeros_like(a)
    for _, q in s["inlay"]: inner = np.minimum(inner, 1 - t.shape(q)[b])
    if rim: x = np.clip(smooth(np.clip(d, 0, 9), .38) / rim, 0, 1); H = H + rim * .62 * np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)) * (x < 1); crest = step(.30, .85, 1 - np.abs(2 * x - 1)) * (x < 1); body = step(rim * .95, rim * 1.5, d)
    else: body = step(.3, 2.4, d)
    field = low & (dl > rim)
    if s["dent"] and field.any():
        r_ = np.arange(low.shape[1], dtype=F) * r / k + x0 - (xs.min() - b[1].start) / k, np.arange(low.shape[0], dtype=F) * r / k + y0 - (ys.min() - b[0].start) / k; dx, dy, gap = _marks(np.clip(dl - rim, 0, None), field, s["dent"], s, *np.meshgrid(*r_), g); R = s["dent"] * .56; w = step(-.05 * s["dent"], .60 * s["dent"], gap); keep = body * inner * .105 * s["deep"]
        mx, my = -smooth(big(dx / R * w), .22) * keep, -smooth(big(dy / R * w), .22) * keep; hollow = big(np.clip(1 - np.hypot(dx, dy) / R, 0, 1)) * body * inner
    for q, w in s["seams"]: c = t.line(q, w); H = H + w * .62 * np.sqrt(np.clip(t.blur(c, .24 * w * k)[b], 0, 1)); crest = np.maximum(crest, .55 * np.clip(t.blur(t.line(q, w * .35), .1 * k)[b], 0, 1)); mx, my = mx * (1 - c[b]), my * (1 - c[b])
    for _, q in s["inlay"]: c = t.shape(q); c = t.blur(c, .30 * k); H = H - .22 * np.clip(c * (1 - c) * 4, 0, 1)[b]
    hy, hx = np.gradient(smooth(H, .15)); w2, h2 = max((x1 - x0) / 2, 1), max((y1 - y0) / 2, 1); U, V = np.clip((X - (x0 + x1) / 2) / w2, -1.2, 1.2), np.clip((Y - (y0 + y1) / 2) / h2, -1.2, 1.2)
    # which way every spot looks, and what it therefore mirrors
    if s["form"] == "turned":
        on = a > .5; some = on.any(1); L = np.where(some, on.argmax(1), 0).astype(F); Q = np.where(some, ww - on[:, ::-1].argmax(1), ww).astype(F); idx = np.arange(hh); L, Q = np.interp(idx, idx[some], L[some]), np.interp(idx, idx[some], Q[some]); half = np.maximum((Q - L) / 2, 1); half = np.convolve(np.pad(half, 20, "edge"), np.ones(41) / 41, "valid"); c = ((L + Q) / 2)[:, None]; nx = np.clip((np.arange(ww)[None] - c) / half[:, None], -1, 1) * .97; ny = np.broadcast_to(np.clip(-np.gradient(half) * .8, -.5, .5)[:, None], nx.shape) * np.sqrt(1 - nx ** 2)
        nx, ny = nx + mx * 1.5 - hx * k * .4, ny + my * 1.5 - hy * k * .5; q = 1.02 * nx + .22 * ny + .10 * V - .02; lat = .8 * V
    elif s["form"] == "long":
        on = a > .5; some = on.any(0); T = np.where(some, on.argmax(0), 0).astype(F); Q = np.where(some, hh - on[::-1].argmax(0), hh).astype(F); idx = np.arange(ww); z = max(3, round(2.5 * k)); soft = lambda v: np.convolve(np.pad(np.interp(idx, idx[some], v[some]), z, "edge"), np.ones(2 * z + 1) / (2 * z + 1), "valid"); T, Q = soft(T), soft(Q); half = np.maximum((Q - T) / 2, 1); ny = np.clip((np.arange(hh)[:, None] - (T + Q)[None] / 2) / half[None], -1, 1) * .97; nx = np.broadcast_to(np.clip(-np.gradient(half) * .8, -.5, .5)[None], ny.shape) * np.sqrt(1 - ny ** 2)
        nx, ny = nx + mx * 1.5 - hx * k * .4, ny + my * 1.5 - hy * k * .5; q = .98 * ny + .16 * nx + .04 * U; lat = .55 * U
    else:
        gy, gx = np.gradient(f); nn = np.sqrt(f + (gx * k / 2) ** 2 + (gy * k / 2) ** 2) + 1e-4; nz = np.clip(np.sqrt(f) / nn, .16, 1); sx, sy = -gx * k / 2 / nn / nz * .85 - hx * k, -gy * k / 2 / nn / nz * .85 - hy * k; l = np.sqrt(1 + sx ** 2 + sy ** 2); nx, ny = sx / l + mx * 1.5, sy / l + my * 1.5
        wide = .60 * np.clip(max(w2, h2) / 16, .55, 1); q = 1.05 * (.86 * ny + .46 * nx) + wide * (.80 * V + .30 * U - .22 * U ** 2 + .05) - .02; lat = .9 * U - .3 * V + .28
    if s["form"] == "bead": q = .30 * V + .12 * U + 9
    q = q + .018 * n["soft"][b]; E = np.interp(q, [v for v, _ in ROOM], [v for _, v in ROOM]).astype(F)
    if s["form"] == "bead": E = (.56 - .34 * V - .15 * U - .26 * np.clip(U ** 2 + V ** 2 - .45, 0, 1) + .24 * np.exp(-((V - .74) / .20) ** 2 - (U / .5) ** 2) + .42 * np.exp(-((U + .32) / .34) ** 2 - ((V + .42) / .26) ** 2)).astype(F)
    E = E * (1 - .16 * np.clip(np.abs(lat) - .35, 0, 1)) + (.24 if s["form"] == "turned" else .15) * np.exp(-((q + .43) / .13) ** 2 - (lat / .42) ** 2) - (s["form"] == "plate") * .05; shade = np.clip(1 - .50 * step(.9, 0, d) * np.clip(.5 + .8 * ny + .3 * nx, .15, 1), 0, 1)
    pic = ramp("copper" if s["m"] == "green" else s["m"], E)
    for c, o in s["inlay"]: w = np.clip(t.blur(t.shape(o), .10 * k)[b], 0, 1)[..., None]; pic = pic * (1 - w) + ramp("copper" if c == "green" else c, E) * w
    # the green: smooth where the weather had it all, thin and uneven where it only began
    runs = t.blur(np.roll(n["mid"], 131, 1), 6 * k, .22 * k); runs = (runs / runs.std())[b] * s["rain"]; fold = np.zeros_like(a); cloudy = .6 * n["soft"][b] + .4 * n["mid"][b]; old = np.zeros_like(a); down = np.clip((Y - y0) / max(y1 - y0, 1), 0, 1)
    if s["m"] == "green": old = np.ones_like(a)
    for c, o in s["inlay"]: w = np.clip(t.blur(t.shape(o), .10 * k)[b], 0, 1); old = old * (1 - w) + (c == "green") * w
    if s["age"]:
        near = np.exp(-np.clip(d - rim, 0, None) / 1.5) * (.35 + .65 * down)
        for o, w in s["seams"]: near = np.maximum(near, np.clip(t.blur(t.line(o, w * 2.2), .8 * k)[b], 0, 1) * .9)
        old = np.maximum(old, .82 * step(.62, 1.15, s["age"] + .74 * near + .16 * hollow + .07 * cloudy + .07 * runs + .08 * down) * (1 - .8 * crest))
    touch = np.clip(.85 * crest + .75 * step(1.35, .45, d) * (rim == 0), 0, 1) * np.clip(.66 + .26 * n["mid"][b] + .20 * n["soft"][b], 0, 1) * .88
    for o, r_ in s["bare"]: touch = np.maximum(touch, step(1.15, .35, np.hypot(X - o[0][0], Y - o[0][1]) / r_ + .16 * n["mid"][b] + .12 * runs))
    for o, w in s["seams"]: fold = np.maximum(fold, np.clip(t.blur(t.line(o, w * 2.6), .7 * k)[b] * 1.2, 0, 1) * (1 - crest))
    old = old * (1 - np.clip(touch, 0, 1)); thin = (1 if s["rain"] else .3) * np.clip(-.45 * cloudy - .55 * runs - .35, 0, 1)[..., None]; e = .49 - .5 * s["shine"] + s["shine"] * E + .022 * cloudy + .055 * runs - .11 * hollow - .15 * fold + .10 * np.clip(-ny - .5 * nx, -1, 1) - .06 * down; pic = pic * (1 - old[..., None]) + (ramp("green", e) * (1 - .30 * thin) + lin("#6B4A34") * .30 * thin) * old[..., None]
    if rim: pic *= (1 - .45 * np.exp(-((d - rim * 1.06) / (.16 * rim + .12)) ** 2))[..., None]
    for _, o in s["inlay"]: c = t.blur(t.shape(o), .12 * k)[b]; pic *= (1 - .55 * np.clip(c * (1 - c) * 4, 0, 1))[..., None]
    pic *= shade[..., None]; fall = np.clip(np.roll(t.blur(m, 1.4 * k), (round(1.5 * k), round(1.0 * k)), (0, 1))[b] * 1.25, 0, 1) * (1 - a)
    t.C[b] *= (1 - .62 * fall)[..., None]; al = a[..., None]; t.C[b] = t.C[b] * (1 - al) + np.clip(pic, 0, 1.1) * al; t.A[b] = t.A[b] * (1 - a) + a


def beat(t, S, seed=0):
    for i, s in enumerate(S): lay(t, s, i + seed * 17)
    return t


@lru_cache(4)
def whole(job): t = beat(Table(), fit(THINGS[job]), sum(map(ord, job))); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
def drop(x, y, r, h): return arc(x, y, r, 160, 380, 26) + curve([at(x, y, r, 20), (x + r * .42, y + h * .62), (x, y + h)], n=6)[1:] + curve([(x, y + h), (x - r * .42, y + h * .62), at(x, y, r, 160)], n=6)[1:-1]
def cup(x, y, deg): return [sheet(turned(curve([(x - 8, y - 13), (x - 15, y - 8), (x - 18, y), (x - 18, y + 8)], n=6) + curve([(x + 18, y + 8), (x + 18, y), (x + 15, y - 8), (x + 8, y - 13)], n=6), deg, x, y), "copper", 6, flat=12), rod(turned([(x - 17, y + 9), (x + 17, y + 9)], deg, x, y), 6.4)]
_ear = lambda f: [(f(x), y) for x, y in curve([(17, 48), (13, 26), (15, 8), (20, 5), (34, 15), (47, 28)], n=8)]

THINGS = dict(
    phone=all_turned([rod([(54 + 39 * math.cos(v), 50 - 27 * math.sin(v)) for v in np.linspace(-.05, math.pi + .05, 60)], 18, "green", 6.5), *cup(16, 60, 10), *cup(92, 60, -10)], -38),
    messages=[sheet(curve("38,4 66,7 78,26 72,46 50,55 33,54 17,68 20,51 5,41 3,20 16,8", True), "green", 8, 3), sheet(curve("66,40 94,44 107,60 103,80 90,89 95,107 75,94 54,93 38,81 36,60 46,45", True), "copper", 8, 3), *[rivet(x, 69, 4.6, "tin") for x in (55, 71, 87)]],
    camera=[sheet(soft(18, 15, 20, 18, 4), "brass", 0, 0, 5), sheet("41,30 49,10 79,10 87,30", "green", 0, 0, 6), sheet(soft(3, 25, 102, 76, 13), "copper", 5.6, 0, 9, age=.16), rod([*soft(5, 27, 98, 72, 11), (92, 27)], 4.4), sheet(disc(54, 64, 31, n=72), "green", 0, 0, 7), rod(ring(54, 64, 22.6), 6, "brass"), sheet(disc(54, 64, 20, n=60), "burnt", 0, 0, 0), rivet(91, 40, 4.4, "tin")],
    browser=[rod(arc(52, 47, 50, -62, 118, 50), 5, "brass"), rod([(52, 96), (52, 104)], 7, "brass"), sheet(curve("26,110 32,103 52,101 72,103 78,110", n=6), "brass", 0, 0, 5), sheet(disc(52, 47, 43, n=72), "green", 9, 0, 0, inlay=[("copper", curve(q, True)) for q in ("17,30 26,16 40,9 53,12 50,21 41,25 40,34 32,40 23,38", "34,47 46,47 54,56 50,67 43,82 37,76 35,62 30,54", "66,14 80,20 90,34 89,45 78,45 73,37 62,35 60,23", "66,46 79,49 84,58 76,74 71,79 67,68 60,58")]), *[rivet(*at(52, 47, 50, a), 4.2, "copper") for a in (-62, 118)]],
    weather=[*[sheet(turned("66.5,-1 73.5,-1 75,13 65,13", a, 70, 38), "copper", 0, 0, 4) for a in range(-90, 121, 30)], sheet(disc(70, 38, 23), "brass", 7, 3), *[sheet(rain(x, y, 6.4), "green", 0, 0, 6) for x, y in ((25, 97), (50, 104), (75, 97))], sheet(curve("22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82", True), "tin", 9, 3)],
    settings=[sheet(cog(45, 45, 45, 8), "copper", 5.6, 0, 8, holes=[disc(45, 45, 12)], mid=(45, 45), age=.12), sheet(disc(45, 45, 24, n=60), "copper", 0, 0, 0, holes=[disc(45, 45, 13)], age=.12), rod(ring(45, 45, 24.4), 3.2), rod(ring(45, 45, 13), 3.2), *[rivet(*at(45, 45, 18.8, a + 22), 2.7, "brass") for a in range(0, 360, 90)], sheet(cog(86, 86, 23, 7, .27), "green", 0, 0, 7, holes=[disc(86, 86, 7)])],
    coffee=[rod(curve("76,46 94,41 103,56 97,74 74,83"), 8.6, "brass"), sheet(mir("35.5,30 34.5,56 31.5,80 27,94", 45, 7), "copper", 5.4, 0, 0, form="turned", bow=8, age=.10, inlay=[("green", curve([(6, 55), (45, 62.5), (84, 55)], n=8) + curve([(84, 69), (45, 76.5), (6, 69)], n=8))]), sheet(disc(45, 30, 35, 9, n=60), "tin", 0, 0, 0, form="turned"), sheet(disc(45, 32, 30.5, 6.3, n=60), "burnt", 0, 0, 2), rod(ring(45, 30, 35, 9), 3.4), rivet(76, 47, 3), rivet(73, 82, 3), *[rod(steam(x, 16, 26), 4.4, "tin") for x in (34, 56)]],
    clock=[*[sheet(turned(soft(x - 5.5, 90, 11, 18, 4), a, x, 90), "green", 0, 0, 5) for x, a in ((26, 26), (82, -26))], rod(arc(54, 16, 9, 180, 360), 4.6, "copper"), *[sheet(turned(arc(x, 21, 17, 180, 360) + [(x + 17, 24), (x - 17, 24)], a, x, 24), "brass", 7, 0, 9) for x, a in ((26, -36), (82, 36))], sheet(disc(54, 61, 44, n=72), "copper", 8, 0, 7), sheet(disc(54, 61, 34, n=60), "tin", 0, 3.4, 4), *[rivet(*at(54, 61, 25, a), 2.5, "green") for a in range(0, 360, 90)], rod([(54, 61), (54, 42)], 4.4, "burnt"), rod([(54, 61), (67, 69)], 5, "burnt"), rivet(54, 61, 4, "copper")],
    music=[rod("33.5,26 33.5,84", 8.4, "copper"), rod("101.5,15 101.5,76", 8.4, "copper"), sheet("29.3,20 105.7,5 105.7,24 29.3,39", "copper", 7.5, 0, 7), sheet(turned(disc(21, 87, 20, 15), -18, 21, 87), "green", 7.5, 0, 0), sheet(turned(disc(89, 79, 20, 15), -18, 89, 79), "green", 7.5, 0, 0)],
    home=[sheet(box(74, 10, 14, 34), "copper", 6, 0, 5), rod([(72, 10), (90, 10)], 5, "brass"), sheet(box(17, 48, 74, 58), "copper", 9, 0, 6), sheet("54,6 107,53 101,60 7,60 1,53", "green", 0, 0, 7, seams=[([(54 + u * .10, 8 + abs(u) * .10), (54 + u, 59)], 2.6) for u in (-34, -17, 0, 17, 34)]), rod([(3, 58), (105, 58)], 5.4, "green"), sheet(arc(38, 82, 11, 180, 360) + [(49, 106), (27, 106)], "burnt", 0, 0, 5), rivet(44.5, 92, 2, "brass"), sheet(soft(60, 72, 22, 20, 2), "brass", 0, 0, 3), rod([(71, 72), (71, 92)], 2.8), rod([(60, 82), (82, 82)], 2.8)],
    pets=[*[sheet(_ear(f), "copper", 0, 0, 7, age=.10) for f in (lambda x: x, lambda x: 108 - x)], *[sheet([(f(x), y) for x, y in curve([(22, 38), (19, 25), (21, 15), (30, 20), (38, 28)], n=6)], "green", 0, 0, 4) for f in (lambda x: x, lambda x: 108 - x)], sheet(curve("54,20 80,25 98,44 101,66 90,88 70,99 54,101 38,99 18,88 7,66 10,44 28,25", True), "copper", 5.6, 0, 17, age=.06), *[sheet(disc(x, 56.4, 7.6, 8.2), "brass", 0, 0, 0, form="bead") for x in (34, 74)], *[sheet(disc(x, 56.9, 5, 6.5), "burnt", 0, 0, 0, form="bead") for x in (34, 74)], *[sheet(disc(x, 54.2, 1.6), "tin", 0, 0, 0, form="bead") for x in (32.2, 72.2)], *[rod([(54 + q * 22, 78 + u), (54 + q * 48, 74 + 2.4 * u)], 1.9, "tin") for q in (-1, 1) for u in (0, 4)], *[sheet(disc(x, 79.5, 11, 8.6), "tin", 0, 0, 0, form="bead") for x in (44.5, 63.5)], sheet(curve("47,67 61,67 58,73.5 54,75.5 50,73.5", True), "burnt", 0, 0, 0, form="bead")],
    maps=[sheet("3,42 36,30 36,98 3,110", "green", 8, 0, 4), sheet("36,30 72,42 72,110 36,98", "green", 8, 0, 4, age=0, seed=2, inlay=[("brass", "36,76 50,70 72,86 72,95 50,79 36,85")]), sheet("72,42 105,30 105,98 72,110", "green", 8, 0, 4, seed=4, inlay=[("brass", "72,86 88,66 105,60 105,69 92,74 72,95")]), sheet(drop(54, 30, 27, 55), "copper", 7.5, 0, 12), sheet(disc(54, 30, 11), "tin", 0, 0, 5)],
)
STYLE = dict(name="Hammered Copper", has=tuple(THINGS), draw=draw, halo=.95)

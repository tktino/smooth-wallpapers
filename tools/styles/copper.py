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
METAL = dict(copper="#1C0906 #4E1C0E #963F1C #CB6A34 #EC9A62 #FACBA4 #FFF4E8", brass="#1E1304 #553809 #9A6B1A #D09C36 #EECA6C #FBEAAE #FFFBEA", tin="#262D32 #5A656B #8C9AA0 #B2C2C9 #D5E0E4 #F0F5F6 #FFFFFF",
             burnt="#0B0504 #1D0D0A #341912 #4C271B #7A4A37 #C49A84 #FFF1E6", green="#123F3A #1F6158 #34857A #55A796 #7FC4B1 #B2E0D0 #E6F8F0")
STOPS = (0, .20, .42, .62, .80, .93, 1.06)
# one room for all of them: light above, a bright window, then the dark horizon, and a warm glow from the floor
ROOM = ((-1.3, .34), (-.95, .62), (-.70, .80), (-.50, 1.0), (-.34, .97), (-.17, .74), (.02, .54), (.13, .22), (.22, .09), (.33, .13), (.46, .40), (.62, .62), (.78, .52), (.95, .22), (1.3, .10))


def ramp(m, e):
    c = [lin(v) for v in METAL[m].split()]; return np.stack([np.interp(e, STOPS, [v[i] for v in c]) for i in range(3)], -1).astype(F)


def sheet(poly, m="copper", dent=5.2, rim=0, flat=8, inlay=(), seams=(), holes=(), age=0., deep=1., form="plate", mid=None, bow=0, bare=(), rain=False, shine=.42, tilt=0, seed=0):
    """One sheet of metal. dent: how large the hammer marks are (0: smooth and polished); rim: how thick its rolled edge is; flat: how high it is beaten out; inlay: (metal, outline) let into it; seams: (path, width), folds
    that stand up; age: how much green has grown on it; deep: how deep the marks are; form: plate, or turned (a vessel: it mirrors in upright bands, and the marks go round it, bent by bow), long (the same lying down: a body or a neck, light along its back), ball (a round body: light above, a soft dark, a warm glow below), or bead (small and round: one soft light and no bands); mid: marks in circles round this
    point; bare: (x, y, radius), where the green is rubbed off; rain: whether water runs down it; shine: how much the green still mirrors; tilt: how far the axis of a vessel leans."""
    return dict(q=P(poly), m=m, dent=dent, rim=rim, flat=flat, inlay=[(c, P(q)) for c, q in inlay], seams=[(P(q), w) for q, w in seams], holes=[P(h) for h in holes], age=age, deep=deep, form=form, mid=[mid] if mid else [], bow=bow, bare=[([(x, y)], r) for x, y, r in bare], rain=rain, shine=shine, tilt=tilt, seed=seed, w=0)


def rod(path, w, m="copper", dent=0, **k): return dict(sheet(path, m, dent, flat=0, **k), w=w)
def rivet(x, y, r=2.6, m="copper"): return sheet(disc(x, y, r), m, 0, flat=0, form="bead")


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), **{n: s[n] * k for n in ("w", "dent", "rim", "flat", "bow")}, inlay=[(c, f(q)) for c, q in s["inlay"]], seams=[(f(q), w * k) for q, w in s["seams"]], holes=[f(h) for h in s["holes"]], mid=f(s["mid"]) if s["mid"] else [], bare=[(f(q), r * k) for q, r in s["bare"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return [dict(s, tilt=s["tilt"] + deg) for s in moved(S, lambda q: turned(q, deg, x, y))]
def fit(S, size=102):
    q = np.array([(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- the hammer
def _marks(d, on, size, s, X, Y, g):
    """Where the hammer fell, in rows that follow the form: rings round a vessel, circles round a middle, or lines along the outline. For every dot the way to the middle of its mark, and how far the next one is."""
    c = []; ys, xs = np.nonzero(on); px, py = X[ys, xs], Y[ys, xs]; tol = 1.2 * float(X[0, 1] - X[0, 0])
    co, si = math.cos(math.radians(s["tilt"])), math.sin(math.radians(s["tilt"]))
    if s["form"] == "turned":
        px, py = px * co + py * si, py * co - px * si
        for r, y in enumerate(np.arange(py.min() - s["bow"], py.max() + size, size * .86)):
            i = np.abs(py - y - s["bow"] * .5) < tol * 2
            if not i.any(): continue
            a, b = px[i].min(), px[i].max(); n = max(round((b - a) * 1.45 / size), 3)
            for t in range(n): v = math.pi * ((t + .5 * (r % 2) + .25) / n - .5); c.append(((a + b) / 2 + (b - a) / 2 * math.sin(v), y + s["bow"] * math.cos(v)))
        c = [(u * co - v * si, u * si + v * co) for u, v in c]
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
    if s["form"] == "turned" and s["tilt"]:
        co, si = math.cos(math.radians(s["tilt"])), math.sin(math.radians(s["tilt"])); on = a > .5; u, v = X * co + Y * si, Y * co - X * si; i = ((v - v.min()) * k).astype(int); L, Q = np.full(i.max() + 1, 1e9), np.full(i.max() + 1, -1e9); np.minimum.at(L, i[on], u[on]); np.maximum.at(Q, i[on], u[on]); some = L < 1e8; idx = np.arange(len(L)); L, Q = np.interp(idx, idx[some], L[some]), np.interp(idx, idx[some], Q[some]); wide = np.convolve(np.pad(np.maximum((Q - L) / 2, .5), 20, "edge"), np.ones(41) / 41, "valid")
        nx = np.clip((u - ((L + Q) / 2)[i]) / wide[i], -1, 1) * .97; ny = np.clip(-np.gradient(wide) * k * .8, -.5, .5)[i] * np.sqrt(1 - nx ** 2); nx, ny = nx + (mx * co + my * si) * 1.5 - (hx * co + hy * si) * k * .4, ny + (my * co - mx * si) * 1.5 - (hy * co - hx * si) * k * .5; q = 1.02 * nx + .22 * ny + .10 * V - .02; lat = .8 * V; nx, ny = nx * co - ny * si, nx * si + ny * co
    elif s["form"] == "ball":
        nx, ny = .95 * U + mx * 1.5 - hx * k * .5, .95 * V + my * 1.5 - hy * k * .5; q = .82 * (.92 * ny + .36 * nx) - .01; lat = .9 * U + .30
    elif s["form"] == "turned":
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
    if s["form"] == "ball": E = .38 + .62 * E
    if s["m"] == "tin" and s["form"] != "bead": E = (.55 + .45 * E) if s["form"] in ("plate", "ball") and not s["w"] else .26 + .74 * E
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
def whole(job): t = beat(Table(), [dict(s, shine=min(s["shine"] * 1.35, .85)) for s in fit(THINGS[job])], sum(map(ord, job))); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
C, G, B, T, D = "copper", "green", "brass", "tin", "burnt"
two = lambda x: 108 - x
def bead(x, y, r, m, ry=None): return sheet(disc(x, y, r, ry), m, 0, 0, 0, form="bead")
def drop(x, y, r, h): return arc(x, y, r, 160, 380, 26) + curve([at(x, y, r, 20), (x + r * .42, y + h * .62), (x, y + h)], n=6)[1:] + curve([(x, y + h), (x - r * .42, y + h * .62), at(x, y, r, 160)], n=6)[1:-1]
def star(x, y, r, d=.42): return [at(x, y, r * (1, d)[i % 2], -90 + 36 * i) for i in range(10)]
def leaf(x, y, deg, l, b, m=G, **k): return sheet(turned(curve([(x, y - b * .10), (x + l * .25, y - b * .42), (x + l * .55, y - b * .50), (x + l * .85, y - b * .24), (x + l, y), (x + l * .85, y + b * .24), (x + l * .55, y + b * .50), (x + l * .25, y + b * .42), (x, y + b * .10)], n=6), deg, x, y), m, 0, 0, 5, seams=[(turned([(x + 2, y), (x + l * .90, y)], deg, x, y), 2)], **k)
def vessel(half, m, x=54, bow=6, dent=5.2, **k): return sheet(mir(half, x, bow), m, dent, 0, 0, form="turned", bow=bow, **k)
def tub(top, foot, y0, y1, ry, bow, m, x=54, **k): return sheet(arc(x, y0, top, 180, 0, 30, ry) + [(x + foot, y1)] + arc(x, y1, foot, 0, 180, 24, bow), m, 5.2, 0, 0, form="turned", bow=bow, **k)
def bust(x, y, z, head, body): return moved([sheet(curve("6,104 9,80 25,67 44,62 64,62 83,67 99,80 102,104", n=8), body, 5.4, 0, 10), sheet(disc(54, 32, 24, 27), head, 5.2, 0, 0, form="ball")], lambda q: [(x + (a - 54) * z, y + (b - 54) * z) for a, b in q], z)
def ticket(m, **k): return sheet([(6, 30), (102, 30)] + arc(102, 54, 8, -90, -270) + [(102, 78), (6, 78)] + arc(6, 54, 8, 90, -90), m, 5.2, 0, 5, **k)
_ear = lambda f: [(f(x), y) for x, y in curve([(17, 48), (13, 26), (15, 8), (20, 5), (34, 15), (47, 28)], n=8)]
_cloud = "22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82"

THINGS = dict(
    phone=all_turned([sheet(curve("5,53 8,40 27,25.5 62,18.5 97,25.5 116,40 119,53 105,52 99,47.5 85,45 62,44 39,45 25,47.5 19,52", True), G, 5, 0, 12, shine=.5), *[p for x in (13, 111) for p in (vessel("12,48 20,50.5 23.5,56 23.5,67", C, x, 9.4, 4.6), sheet(disc(x, 67, 23.5, 9.8), C, 0, 0, 0), rod(ring(x, 67, 23.5, 9.8), 2.4, B), *[sheet(disc(x + a, 67 + b, 2.3, 1.5), D, 0, 0, 0) for a, b in ((0, 0), (10.4, 0), (-10.4, 0), (5.4, 4.3), (-5.4, 4.3), (5.4, -4.3), (-5.4, -4.3))])]], -40),
    messages=[sheet(curve("38,4 66,7 78,26 72,46 50,55 33,54 17,68 20,51 5,41 3,20 16,8", True), G, 5.4, 0, 9, shine=.5), sheet(curve("66,40 94,44 107,60 103,80 90,89 95,107 75,94 54,93 38,81 36,60 46,45", True), C, 5.4, 0, 9), *[rivet(x, 69, 4.8, T) for x in (55, 71, 87)]],
    mail=[sheet(soft(3, 20, 102, 74, 6), C, 5.6, 0, 7, seams=[("6,91 42,58", 2.4), ("102,91 66,58", 2.4)]), sheet(curve([(5, 21), (103, 21)], n=2) + curve("103,24 84,44 62,63 54,66 46,63 24,44 5,24", n=8), G, 5.2, 0, 6, shine=.5), sheet(disc(54, 62, 12.5), B, 0, 0, 0, form="ball"), rod(ring(54, 62, 8), 2.2, B)],
    camera=[sheet(soft(18, 15, 20, 18, 4), B, 0, 0, 5), sheet("41,30 49,10 79,10 87,30", G, 0, 0, 6, rain=True), sheet(soft(3, 25, 102, 76, 13), C, 5.6, 0, 9, age=.16), rod([*soft(5, 27, 98, 72, 11), (92, 27)], 4.4), sheet(disc(54, 64, 31, n=72), G, 4, 0, 7), rod(ring(54, 64, 22.6), 6, B), sheet(disc(54, 64, 20, n=60), D, 0, 0, 0), rivet(91, 40, 4.4, T)],
    photos=[sheet(soft(3, 8, 102, 92, 7), C, 5.4, 0, 6), sheet(soft(16, 21, 76, 66, 2), T, 0, 0, 0), bead(37, 41, 9, B), sheet(curve("16,72 28,62 38,56 50,62 62,74", n=8) + [(62, 87), (16, 87)], G, 4.6, 0, 6, shine=.55), sheet(curve("38,87 52,68 66,53 76,50 92,64", n=8) + [(92, 87)], G, 4.6, 0, 6, seed=3), rod([*box(16, 21, 76, 66), (16, 21)], 4, C)],
    maps=[sheet("3,42 36,30 36,98 3,110", G, 5, 0, 4, shine=.55), sheet("36,30 72,42 72,110 36,98", G, 5, 0, 4, seed=2, shine=.32, inlay=[(B, "36,76 50,70 72,86 72,95 50,79 36,85")]), sheet("72,42 105,30 105,98 72,110", G, 5, 0, 4, seed=4, shine=.55, inlay=[(B, "72,86 88,66 105,60 105,69 92,74 72,95")]), sheet(drop(54, 30, 27, 55), C, 5, 0, 14), bead(54, 30, 11, T)],
    calendar=[sheet(soft(6, 14, 96, 88, 7), T, 5.6, 0, 6), sheet(soft(6, 14, 96, 27, 7), C, 5, 0, 6), *[rod([(x, 5), (x, 27)], 7, B) for x in (31, 77)], rod("36,60 46,53 46,89", 8, D), rod("59,54 79,54 67,89", 8, D)],
    clock=[*[sheet(turned(soft(x - 5.5, 90, 11, 18, 4), a, x, 90), G, 0, 0, 5) for x, a in ((26, 26), (82, -26))], rod(arc(54, 16, 9, 180, 360), 4.6, C), *[sheet(turned(arc(x, 21, 17, 180, 360) + [(x + 17, 24), (x - 17, 24)], a, x, 24), B, 0, 0, 0, form="ball") for x, a in ((26, -36), (82, 36))], sheet(disc(54, 61, 44, n=72), C, 5, 0, 8, mid=(54, 61)), sheet(disc(54, 61, 33, n=60), T, 0, 0, 0, form="ball"), rod(ring(54, 61, 33), 3.6, C), *[rivet(*at(54, 61, 25, a), 2.8, G) for a in range(0, 360, 90)], rod([(54, 61), (54, 41)], 4.8, D), rod([(54, 61), (67, 69)], 5.4, D), rivet(54, 61, 4, C)],
    music=[rod("33.5,26 33.5,84", 8.4, C), rod("101.5,15 101.5,76", 8.4, C), sheet("29.3,20 105.7,5 105.7,24 29.3,39", C, 5, 0, 7), sheet(turned(disc(21, 87, 20, 15), -18, 21, 87), G, 4.6, 0, 0, form="ball", shine=.6), sheet(turned(disc(89, 79, 20, 15), -18, 89, 79), G, 4.6, 0, 0, form="ball", shine=.6)],
    video=[sheet(soft(5, 44, 98, 60, 5), G, 5.2, 0, 7, shine=.5), sheet(box(5, 31, 98, 16), T, 0, 0, 4, inlay=[(C, [(x + 9, 31), (x + 23, 31), (x + 14, 47), (x, 47)]) for x in (12, 40, 68)]), sheet(turned(box(5, 13, 98, 16), -14, 9, 29), T, 0, 0, 4, inlay=[(C, turned([(x, 13), (x + 14, 13), (x + 23, 29), (x + 9, 29)], -14, 9, 29)) for x in (12, 40, 68)]), rivet(12, 33, 5, B), rod("17,64 60,64", 4, T), rod("17,78 44,78", 4, T), sheet("72,60 72,90 95,75", C, 0, 0, 5)],
    browser=[rod(arc(52, 47, 50, -62, 118, 50), 5, B), rod([(52, 96), (52, 104)], 7, B), sheet(curve("26,110 32,103 52,101 72,103 78,110", n=6), B, 0, 0, 5), sheet(disc(52, 47, 43, n=72), G, 5, 0, 0, form="ball", shine=.6, inlay=[(C, curve(q, True)) for q in ("17,30 26,16 40,9 53,12 50,21 41,25 40,34 32,40 23,38", "34,47 46,47 54,56 50,67 43,82 37,76 35,62 30,54", "66,14 80,20 90,34 89,45 78,45 73,37 62,35 60,23", "66,46 79,49 84,58 76,74 71,79 67,68 60,58")]), *[rivet(*at(52, 47, 50, a), 4.2, C) for a in (-62, 118)]],
    files=[sheet("4,98 4,20 8,15 38,15 48,27 98,27 104,32 104,98", C, 5.2, 0, 5), sheet(turned(soft(17, 18, 74, 60, 3), -4, 54, 50), T, 0, 0, 4), rod(turned("28,30 74,30", -4, 54, 50), 3.6, D), sheet([(1, 47), (4, 43), (104, 43), (107, 47), (102, 98), (98, 102), (10, 102), (6, 98)], G, 5.4, 0, 7, shine=.52), sheet(soft(40, 60, 28, 15, 3), B, 0, 0, 3)],
    weather=[*[sheet(turned("66.5,-1 73.5,-1 75,13 65,13", a, 70, 38), C, 0, 0, 4) for a in range(-90, 121, 30)], sheet(disc(70, 38, 23), B, 4.6, 0, 0, form="ball"), *[sheet(rain(x, y, 6.6), G, 0, 0, 6, shine=.55) for x, y in ((25, 97), (50, 104), (75, 97))], sheet(curve(_cloud, True), T, 5.4, 0, 12)],
    settings=[sheet(cog(45, 45, 45, 8), C, 5.6, 0, 8, holes=[disc(45, 45, 12)], mid=(45, 45), age=.12), sheet(disc(45, 45, 24, n=60), C, 0, 0, 0, holes=[disc(45, 45, 13)], age=.12), rod(ring(45, 45, 24.4), 3.2), rod(ring(45, 45, 13), 3.2), *[rivet(*at(45, 45, 18.8, a + 22), 2.7, B) for a in range(0, 360, 90)], sheet(cog(86, 86, 23, 7, .27), G, 4.2, 0, 7, holes=[disc(86, 86, 7)], mid=(86, 86), shine=.55)],
    store=[sheet(box(10, 38, 88, 66), T, 5.4, 0, 5), sheet(box(62, 58, 25, 46), D, 0, 0, 4), rivet(67, 82, 2.4, B), sheet(soft(19, 57, 34, 28, 2), B, 0, 0, 0), rod("36,57 36,85", 3, C), rod([*box(19, 57, 34, 28), (19, 57)], 3.4, C), *[sheet([(14 + 16 * i, 8), (30 + 16 * i, 8), (22.8 + 20.8 * i, 40)] + arc(12.4 + 20.8 * i, 40, 10.4, 0, 180, 14) + [(2 + 20.8 * i, 40)], (C, G)[i % 2], 4.4, 0, 6, rain=bool(i % 2)) for i in range(5)], rod("13,8 95,8", 5, C)],
    notes=[sheet(soft(6, 13, 80, 93, 7), G, 5, 0, 5), sheet(soft(14, 25, 64, 74, 3), T, 0, 0, 4), sheet(soft(28, 5, 36, 17, 5), C, 0, 0, 5), *[rod([(23, y), (x, y)], 3.8, D) for y, x in ((42, 66), (56, 60), (70, 50))], *all_turned([sheet(box(77, 14, 16, 60), B, 0, 0, 0, form="turned"), sheet("77,74 93,74 85,94", C, 0, 0, 3), sheet("82,86 88,86 85,95", D, 0, 0, 2), sheet(soft(77, 4, 16, 13, 4), C, 0, 0, 0, form="turned")], 28, 85, 60)],
    calculator=[sheet(soft(12, 3, 84, 102, 12), C, 5.4, 0, 8), sheet(soft(22, 13, 64, 23, 4), T, 0, 0, 0), rod([*soft(22, 13, 64, 23, 4), (82, 13)], 3), rod("60,20 60,29", 3.4, D), rod("70,20 70,29", 3.4, D), rod("78,20 78,29", 3.4, D), *[bead(x, y, 8, B if x > 70 else G) for x in (32, 54, 76) for y in (51, 70, 89)]],
    games=[sheet(curve("24,28 40,25 54,29 68,25 84,28 98,42 107,74 102,90 89,91 74,74 34,74 19,91 6,90 1,74 10,42", True), G, 5.4, 0, 12, shine=.52), sheet([(26, 38), (36, 38), (36, 46), (44, 46), (44, 56), (36, 56), (36, 64), (26, 64), (26, 56), (18, 56), (18, 46), (26, 46)], C, 0, 0, 5), *[bead(77 + a, 51 + b, 5, m) for a, b, m in ((0, -10, B), (10, 0, C), (0, 10, B), (-10, 0, C))], *[rod([(x - 3, 46), (x + 3, 46)], 3.6, T) for x in (50, 60)]],
    health=[sheet(curve("54,24 66,9 86,7 102,20 105,42 94,65 74,86 54,103 34,86 14,65 3,42 6,20 22,7 42,9", True), C, 5.6, 0, 16), rod("13,54 33,54 42,35 53,75 63,46 69,54 95,54", 6.4, T)],
    contacts=[*bust(54, 54, 1, C, G), rod(curve("40,63 54,70 68,63"), 5, B)],
    wallet=[sheet(turned(soft(18, 8, 70, 44, 3), -5, 54, 30), T, 0, 0, 5, inlay=[(G, disc(52, 21, 7))]), sheet(soft(3, 26, 100, 76, 10), G, 5.4, 0, 9, shine=.5, seams=[("10,40 96,40", 2.6)]), sheet(soft(68, 52, 39, 26, 12), C, 4.6, 0, 7), rivet(82, 65, 5.4, B)],
    bank=[sheet("54,3 105,34 3,34", G, 5, 0, 6, rain=True), bead(54, 23, 6, B), sheet(box(7, 34, 94, 10), C, 0, 0, 4), *[sheet(box(x, 45, 13, 37), T, 0, 0, 0, form="turned") for x in (12, 35.6, 59.4, 83)], sheet(box(7, 82, 94, 10), C, 0, 0, 4), sheet(box(1, 92, 106, 13), C, 5, 0, 4)],
    shopping=[rod(arc(54, 50, 34, 180, 360, 40, 45), 6.4, B), leaf(36, 52, -112, 38, 18), leaf(42, 52, -82, 40, 18), sheet(disc(68, 40, 15), C, 0, 0, 0, form="ball"), rod(curve("68,26 69,20 73,17"), 3.4, G), tub(48, 37, 48, 96, 7, 7, C, seams=[(arc(54, 63, 46, 176, 4, 24, 7), 3), (arc(54, 78, 42.5, 176, 4, 24, 7), 3)]), rod(arc(54, 48, 48, 180, 0, 36, 7), 5.4, G), *[rivet(x, 50, 4, B) for x in (20, 88)]],
    food=[*[rod(curve([(f(12), 60), (f(-3), 59), (f(-5), 70), (f(12), 74)]), 6, B) for f in (lambda x: x, two)], vessel("45,51 45,72 39,92", C, bow=6), sheet(arc(54, 49, 47, 180, 360, 40, 29) + [(101, 51), (7, 51)], G, 5, 0, 0, form="turned", bow=5, shine=.6), rod(arc(54, 50, 47, 180, 0, 30, 4), 5, T), rod("54,20 54,13", 6, B), bead(54, 10, 7.4, B, 6)],
    flights=all_turned([sheet([(48, 36), (48, 58), (4, 78), (1, 74), (3, 66)], T, 5, 0, 5), sheet([(60, 36), (60, 58), (104, 78), (107, 74), (105, 66)], T, 5, 0, 5), sheet("50,84 50,97 30,107 29,100", G, 0, 0, 4), sheet("58,84 58,97 78,107 79,100", G, 0, 0, 4), *[rod([(x, 50), (x, 65)], 8, B) for x in (27, 81)], sheet(curve("54,0 61.5,10 63,28 63,60 59,90 54,106 49,90 45,60 45,28 46.5,10", True), C, 4.6, 0, 0, form="turned"), sheet(curve("54,0 61.5,10 62.4,20 54,17 45.6,20 46.5,10", True), B, 0, 0, 0, form="turned"), sheet("48,28 51,23 57,23 60,28 58,32 50,32", D, 0, 0, 2)], 42),
    travel=[rod("37,30 37,14 41,10 67,10 71,14 71,30", 7, C), sheet(soft(2, 26, 104, 76, 9), G, 5.4, 0, 8, shine=.5), *[sheet(box(x, 26, 13, 76), C, 0, 0, 4) for x in (20, 75)], *[sheet(soft(x - 1, 42, 15, 12, 2), B, 0, 0, 3) for x in (20, 75)], rod("2,64 20,64", 2.6, G), rod("33,64 75,64", 2.6, G), rod("88,64 106,64", 2.6, G)],
    car=[sheet(curve("20,58 32,31 46,24 66,24 78,31 92,58", n=8), G, 4.8, 0, 7, rain=True), sheet("31,56 39,37 51,34 51,56", T, 0, 0, 3), sheet("57,56 57,34 68,36 80,56", T, 0, 0, 3), sheet(curve("3,82 3,66 12,56 34,53 78,53 97,57 105,67 105,82 98,87 10,87", True), C, 5.4, 0, 10), rod("54,60 54,80", 1.8, D), rod("60,63 68,63", 3, B), bead(101, 67, 4.4, B), *[q for x in (28, 80) for q in (sheet(disc(x, 87, 16), D, 0, 0, 0, form="ball"), bead(x, 87, 9, T))]],
    train=[vessel("10,6 7,15 6,44", C, 20, 1, 0), rod("9,7 31,7", 4.6, B), sheet(arc(44, 44, 9, 180, 360, 20, 13) + [(53, 47), (35, 47)], B, 0, 0, 0, form="turned"), sheet(soft(5, 42, 64, 33, 6), G, 5, 0, 0, form="long", shine=.62), *[rod([(x, 43), (x, 74)], 3.6, B) for x in (12, 33, 54)], sheet(box(65, 20, 36, 58), C, 5, 0, 5), sheet(soft(74, 30, 18, 20, 2), T, 0, 0, 3), sheet(curve("60,22 66,14 100,14 107,22", n=6), G, 0, 0, 4), rod("4,79 103,79", 7, D), *[q for x, r_ in ((20, 12), (47, 12), (82, 17)) for q in (sheet(disc(x, 104 - r_, r_), C, 0, 0, 0, form="ball"), rod(ring(x, 104 - r_, r_ - 1.6), 3.4, C), bead(x, 104 - r_, r_ * .36, T))]],
    fitness=[rod(curve("35,46 27,28 27,15 38,8 54,7 70,8 81,15 81,28 73,46"), 13, G, 4), sheet(arc(54, 66, 40, 118, 422, 60, 38), C, 5.6, 0, 0, form="ball"), sheet(disc(54, 68, 17), B, 0, 0, 0, form="ball"), rod(ring(54, 68, 17), 3.2, C)],
    news=all_turned([sheet(curve("88,24 104,24 106,28 106,92 100,101 88,101", n=2), C, 4.4, 0, 5), sheet(soft(4, 9, 88, 93, 4), T, 5.4, 0, 5), sheet(soft(12, 18, 72, 15, 1), C, 0, 0, 3), sheet(box(12, 42, 33, 30), G, 4.4, 0, 4), *[rod([(53, y), (83, y)], 3.8, D) for y in (45, 57, 69)], *[rod([(13, y), (83, y)], 3.8, D) for y in (81, 92)]], -9),
    books=[sheet(box(6, 18, 27, 86), C, 5, 0, 0, form="turned"), *[rod([(6, y), (33, y)], 3.2, B) for y in (30, 38, 90)], sheet(box(35, 5, 25, 99), G, 5, 0, 0, form="turned", shine=.55), *[rod([(35, y), (60, y)], 3.2, C) for y in (18, 88)], sheet(soft(41, 34, 13, 24, 2), T, 0, 0, 2), *all_turned([sheet(box(80, 16, 23, 87), B, 5, 0, 0, form="turned"), *[rod([(80, y), (103, y)], 3.2, C) for y in (28, 36, 88)]], -13, 92, 103)],
    recorder=[sheet(soft(2, 10, 104, 92, 9), G, 5.4, 0, 8, shine=.5), *[q for x, m in ((29, C), (79, T)) for q in (sheet(disc(x, 42, 23), m, 0, 0, 0, form="ball"), *[sheet(disc(*at(x, 42, 13, a), 5.6), D, 0, 0, 0) for a in (-90, 30, 150)], bead(x, 42, 4.6, B))], rod(curve("8,54 30,72 54,70 78,72 100,54"), 2.4, D), sheet(soft(12, 78, 34, 16, 3), T, 0, 0, 3), rod("28,92 38,81", 2.4, D), *[bead(x, 86, 5.8, C) for x in (62, 78, 94)]],
    podcasts=[rod(arc(54, 42, 34, 5, 175, 40, 35), 8, G), rod("54,77 54,94", 9, G), sheet(soft(32, 2, 44, 66, 21), C, 4.4, 0, 0, form="turned", bow=3, deep=1.5), rod(arc(54, 40, 22, 180, 0, 20, 3), 6, B), sheet(mir("9,90 24,95 30,102", 54, 4), G, 0, 0, 0, form="turned", shine=.6)],
    radio=[rod("84,38 48,7", 4, T), bead(47, 6, 4.6, B), sheet(soft(2, 32, 104, 70, 11), C, 5.4, 0, 9), sheet(disc(34, 67, 25), G, 4.4, 0, 0, mid=(34, 67), form="ball", shine=.55), rod(ring(34, 67, 25), 4, B), *[rod([(34 - a, y), (34 + a, y)], 3, D) for y, a in ((57, 13), (67, 17), (77, 13))], sheet(soft(66, 43, 32, 17, 3), T, 0, 0, 3), rod("86,45 86,58", 3, D), *[bead(x, 80, 8.4, B) for x in (72, 92)]],
    tv=[rod("54,30 32,6", 4, T), rod("54,30 78,8", 4, T), bead(31, 5, 4.4, B), bead(79, 7, 4.4, B), rod("24,92 17,106", 7, D), rod("84,92 91,106", 7, D), sheet(soft(2, 26, 104, 70, 13), C, 5.4, 0, 9), sheet(soft(12, 36, 66, 50, 12), G, 0, 0, 0, form="ball", shine=.75), rod([*soft(12, 36, 66, 50, 12), (66, 36)], 3.6, C), bead(92, 46, 6.4, B), bead(92, 63, 6.4, B), *[rod([(86, y), (98, y)], 2.6, D) for y in (76, 82)]],
    translate=[sheet(soft(2, 3, 64, 64, 10), C, 5.4, 0, 8), rod("17,55 34,14 51,55", 7, T), rod("24,42 44,42", 6, T), sheet(soft(42, 41, 64, 64, 10), G, 5.4, 0, 8, shine=.45), rod("73,49 76,56", 6, T), rod("52,63 96,63", 5.6, T), rod(curve("87,63 81,78 70,89 53,97"), 5.6, T), rod(curve("61,63 67,78 78,89 95,97"), 5.6, T)],
    school=[vessel("31,42 31,72", C, 50, 11), rod(arc(50, 72, 31, 180, 0, 30, 11), 4.4, B), sheet("50,8 105,33 50,60 -5,33", G, 5.2, 0, 4, shine=.52), rod("50,33 90,43 90,70", 3.4, B), bead(50, 32, 4.4, B, 3), bead(90, 71, 4.8, B), sheet("86,73 94,73 98,97 82,97", B, 0, 0, 3, seams=[("89,77 87,95", 1.6), ("91,77 93,95", 1.6)])],
    drawing=[sheet(curve("50,14 80,17 101,36 103,58 90,70 74,72 68,84 60,98 40,101 18,88 5,66 7,40 24,21", True), C, 5.6, 0, 9, holes=[disc(38, 78, 8, 7)]), *[bead(x, y, 8.6, m, 7.6) for x, y, m in ((25, 53, G), (38, 34, B), (61, 29, T), (83, 41, G))], *all_turned([sheet(mir("2.4,4 4.6,20 5.4,50", 78, 1), G, 0, 0, 0, form="turned", shine=.6), sheet(box(72, 48, 12, 17), B, 0, 0, 0, form="turned"), sheet(curve("72,65 71,76 78,92 85,76 84,65", n=6), D, 0, 0, 4)], 24, 78, 56)],
    recipes=[*[rod(curve([(f(10), 54), (f(-4), 52), (f(-5), 66), (f(12), 70)]), 6, B) for f in (lambda x: x, two)], sheet(disc(54, 44, 47, 11, n=60), T, 0, 0, 0, form="turned"), sheet(disc(54, 47, 41, 8, n=60), D, 0, 0, 2), rod("66,48 86,6", 6, G), rod(curve("86,6 91,1 95,6"), 5, G), tub(47, 38, 44, 102, 11, 9, C, age=.08), rod(ring(54, 44, 47, 11), 4), rod("66,48 70,40", 6, G)],
    coffee=[rod(curve("76,46 94,41 103,56 97,74 74,83"), 8.6, B), sheet(mir("35.5,30 34.5,56 31.5,80 27,94", 45, 7), C, 5.4, 0, 0, form="turned", bow=8, age=.10, inlay=[(G, curve([(6, 55), (45, 62.5), (84, 55)], n=8) + curve([(84, 69), (45, 76.5), (6, 69)], n=8))]), sheet(disc(45, 30, 35, 9, n=60), T, 0, 0, 0, form="turned"), sheet(disc(45, 32, 30.5, 6.3, n=60), D, 0, 0, 2), rod(ring(45, 30, 35, 9), 3.4), rivet(76, 47, 3), rivet(73, 82, 3), *[rod(steam(x, 16, 26), 5, T) for x in (34, 56)]],
    tickets=[*all_turned([ticket(G, shine=.5), *[bead(78, y, 2.2, D) for y in (36, 48, 60, 72)]], 24, 54, 46), *all_turned([ticket(C), *[bead(78, y, 2.2, D) for y in (36, 48, 60, 72)], sheet(star(42, 54, 15), B, 0, 0, 5)], -16, 54, 66)],
    flashlight=all_turned([*[rod(q, 6, B) for q in ("54,-6 54,-24", "30,-4 20,-20", "78,-4 88,-20")], vessel("12.5,42 12.5,100", G, bow=3, dent=4.8, shine=.6), sheet(mir("27,12 27,23 13,46", 54, 3), C, 5, 0, 0, form="turned", bow=3), sheet(disc(54, 12, 27, 7), T, 0, 0, 0, form="bead"), rod(ring(54, 12, 27, 7), 3.8), rod(arc(54, 47, 13, 180, 0, 16, 3), 4, B), rod(arc(54, 94, 12.5, 180, 0, 16, 3), 5, C), sheet(soft(49, 60, 10, 15, 5), B, 0, 0, 4)], 38),
    compass=[rod(ring(54, 10, 8), 4.6, B), sheet(soft(46, 13, 16, 10, 2), B, 0, 0, 3), sheet(disc(54, 62, 45, n=72), C, 5, 0, 8, mid=(54, 62)), sheet(disc(54, 62, 34, n=60), T, 0, 0, 0, form="ball"), rod(ring(54, 62, 34), 3.6, C), *[rod([at(54, 62, 24, a), at(54, 62, 30, a)], 3.4, D) for a in range(0, 360, 90)], sheet(turned("54,33 62,62 46,62", 38, 54, 62), G, 0, 0, 4, shine=.3), sheet(turned("54,91 62,62 46,62", 38, 54, 62), D, 0, 0, 4), rivet(54, 62, 4.6, B)],
    scanner=[sheet(soft(20, 13, 68, 82, 4), T, 5.4, 0, 5), *[rod([(30, y), (x, y)], 4, D) for y, x in ((28, 76), (40, 66), (72, 76), (83, 58))], *[rod([(a, b + q * 24), (a, b), (a + p * 24, b)], 9, C) for a, b, p, q in ((7, 7, 1, 1), (101, 7, -1, 1), (7, 101, 1, -1), (101, 101, -1, -1))], sheet(soft(1, 49, 106, 13, 5), G, 0, 0, 0, form="long", shine=.7)],
    passwords=[rod("50,50 101,101", 13, G), rod("79,79 93,65", 11, G), rod("94,94 107,81", 11, G), rod("51,59 59,51", 7, B), sheet(disc(32, 32, 31, n=60), C, 5, 0, 8, holes=[disc(32, 32, 13)], mid=(32, 32)), rod(ring(32, 32, 14), 3.6, B)],
    security=[rod([(29, 56), (29, 30)] + arc(54, 30, 25, 180, 360, 30)[1:-1] + [(79, 30), (79, 56)], 12, T), sheet(soft(8, 46, 92, 60, 13), C, 5.6, 0, 10), sheet(disc(54, 75, 20), G, 4, 0, 0, form="ball", shine=.5), rod(ring(54, 75, 20), 3.2, B), sheet(arc(54, 70, 6, 120, 420, 20) + [(59.5, 87), (48.5, 87)], D, 0, 0, 3), *[rivet(x, y, 3, B) for x in (18, 90) for y in (56, 96)]],
    assistant=[rod(curve("30,62 10,52 2,66 14,82 34,80"), 7, B), sheet(mir("9,84 11,92 25,101", 52, 4), C, 0, 0, 0, form="turned"), sheet(curve("20,68 30,57 50,53 72,56 84,55 92,45 103,38 107,45 101,60 88,76 70,86 50,88 30,82", True), C, 5.4, 0, 14), sheet(arc(50, 57, 21, 180, 360, 24, 17) + [(71, 60), (29, 60)], G, 4.4, 0, 0, form="turned", bow=2, shine=.6), bead(50, 36, 5.4, B), sheet(rain(99, 24, 8.6), B, 0, 0, 6), sheet(rain(99, 27, 4), T, 0, 0, 3)],
    search=[rod("70,70 100,100", 16, G, 4.6), rod("67,67 74,74", 17, B), sheet(disc(42, 42, 33, n=60), T, 0, 0, 0, form="ball"), rod(ring(42, 42, 35), 10, C)],
    downloads=[sheet(disc(54, 60, 44, 10, n=60), D, 0, 0, 0), sheet("42,1 66,1 66,36 86,36 54,72 22,36 42,36", B, 5.2, 0, 9), tub(44, 35, 60, 98, 10, 8, G, shine=.6), rod(arc(54, 60, 44, 180, 0, 36, 10), 5, B), *[rivet(x, 70, 3.6, B) for x in (19, 89)]],
    cloud=[sheet([(30 + x * .76, y * .76 - 10) for x, y in curve(_cloud, True)], C, 5.4, 0, 12), sheet([(x * .92, y * .92 + 18) for x, y in curve(_cloud, True)], T, 5.4, 0, 13)],
    home=[sheet(box(74, 10, 14, 34), C, 0, 0, 0, form="turned"), rod([(72, 10), (90, 10)], 5, B), sheet(box(17, 48, 74, 58), C, 5.4, 0, 6), sheet("54,6 107,53 101,60 7,60 1,53", G, 0, 0, 7, rain=True, shine=.55, seams=[([(54 + u * .10, 8 + abs(u) * .10), (54 + u, 59)], 2.6) for u in (-34, -17, 0, 17, 34)]), rod([(3, 58), (105, 58)], 5.4, G), sheet(arc(38, 82, 11, 180, 360) + [(49, 106), (27, 106)], D, 0, 0, 5), rivet(44.5, 92, 2.2, B), sheet(soft(60, 72, 22, 20, 2), B, 0, 0, 0), rod([(71, 74), (71, 90)], 2.6), rod([(62, 82), (80, 82)], 2.6)],
    people=[*bust(76, 42, .70, B, G), *bust(39, 62, .84, C, T)],
    pets=[*[sheet(_ear(f), C, 0, 0, 7) for f in (lambda x: x, two)], *[sheet([(f(x), y) for x, y in curve([(22, 38), (19, 25), (21, 15), (30, 20), (38, 28)], n=6)], G, 0, 0, 4) for f in (lambda x: x, two)], sheet(curve("54,20 80,25 98,44 101,66 90,88 70,99 54,101 38,99 18,88 7,66 10,44 28,25", True), C, 5.6, 0, 0, form="ball", inlay=[(G, q) for q in ("50.5,18 57.5,18 54,44", "36,20 43,18 45,37", "72,20 65,18 63,37", "5,60 5,67 21,66", "103,60 103,67 87,66", "9,74 12,81 25,75", "99,74 96,81 83,75")]), *[bead(x, 56.4, 7.8, B, 8.4) for x in (34, 74)], *[bead(x, 56.9, 5, D, 6.6) for x in (34, 74)], *[bead(x, 54.2, 1.7, T) for x in (32.2, 72.2)], *[rod([(54 + q * 20, 80 + u), (54 + q * 47, 76 + 2.4 * u)], 1.9, T) for q in (-1, 1) for u in (0, 4)], *[bead(x, 80, 9.6, T, 7.4) for x in (45.6, 62.4)], sheet(curve("47,69 61,69 58,74.5 54,76.5 50,74.5", True), D, 0, 0, 0, form="bead")],
    plants=[leaf(54, 72, -90, 70, 25, shine=.5), leaf(52, 74, -130, 62, 24, shine=.55), leaf(56, 74, -50, 62, 24, shine=.4), leaf(50, 76, -163, 50, 21, shine=.5), leaf(58, 76, -17, 50, 21, shine=.38), vessel("25,72 23,86 18,103", C, bow=5), sheet(mir("29,66 29,76", 54, 4), C, 0, 0, 0, form="turned"), rod(arc(54, 76, 28, 180, 0, 24, 4), 3, B)],
    sleep=[sheet(arc(50, 50, 48, 26.1, 278.6, 60) + arc(71, 39, 39, 249.2, 55.5, 44)[1:-1], B, 5.4, 0, 14), sheet([(34 + x * .74, 30 + y * .74) for x, y in curve(_cloud, True)], G, 5, 0, 12, shine=.52)],
    calm=[sheet(disc(54, 84, 52, 17, n=60), G, 5, 0, 5, shine=.45), *[leaf(54, 82, a, 62, 25, C) for a in (-150, -30, -122, -58, -90)], *[leaf(54, 86, a, 50, 24, B) for a in (-160, -20)], *[leaf(54, 88, a, 48, 25, C) for a in (-135, -45, -108, -72)]],
    sports=[*[rod(curve([(f(22), 16), (f(3), 14), (f(4), 38), (f(30), 50)]), 6.4, B) for f in (lambda x: x, two)], sheet(mir("7,58 6,72 9,84", 54, 2), B, 0, 0, 0, form="turned"), vessel("36,8 35,30 25,52 8,64", C, bow=2), sheet(disc(54, 8, 36, 5), D, 0, 0, 0), rod(ring(54, 8, 36, 5), 4), sheet(mir("26,84 28,102", 54, 3), G, 0, 0, 0, form="turned", shine=.6), sheet(star(54, 31, 13), T, 0, 0, 5)],
    work=[rod("36,34 36,20 40,16 68,16 72,20 72,34", 7, D), sheet(soft(3, 30, 102, 72, 9), C, 5.6, 0, 8), sheet([(5, 34), (10, 30), (98, 30), (103, 34), (97, 66), (92, 70), (16, 70), (11, 66)], G, 5.2, 0, 6, shine=.5), sheet(soft(44, 60, 20, 19, 3), B, 0, 0, 4), rod("54,67 54,72", 4, D)],
    gifts=[sheet(box(11, 48, 86, 56), C, 5.6, 0, 6), sheet(box(46, 48, 16, 56), G, 0, 0, 4), sheet(soft(4, 31, 100, 20, 3), C, 5, 0, 5), sheet(box(45, 31, 18, 20), G, 0, 0, 4), *[sheet([(f(x), y) for x, y in curve("54,30 44,12 28,3 16,9 18,23 34,31", True)], G, 4.2, 0, 7, holes=[[(f(x), y) for x, y in curve("42,24 34,14 26,13 26,20 34,25", True)]], shine=.55) for f in (lambda x: x, two)], bead(54, 27, 7.6, B)],
    tasks=all_turned([sheet(soft(8, 12, 92, 93, 9), C, 5.4, 0, 6), sheet(soft(17, 24, 74, 72, 3), T, 0, 0, 4), sheet(soft(33, 5, 42, 17, 5), G, 0, 0, 5), bead(54, 11, 4, B), *[p for y in (42, 60, 78) for p in (rod([(24, y), (30, y + 6), (41, y - 7)], 5.6, G), rod([(51, y), (82, y)], 4, D))]], 8),
    meetings=[*bust(54, 26, .52, B, C), *bust(21, 42, .54, C, G), *bust(87, 42, .54, C, G), sheet(mir("6,82 8,94 21,105", 54, 3), C, 0, 0, 0, form="turned"), sheet(disc(54, 79, 40, 13, n=60), T, 5, 0, 5), rod(ring(54, 79, 40, 13), 4, B)],
)
STYLE = dict(name="Hammered Copper", has=tuple(THINGS), draw=draw, halo=.95)

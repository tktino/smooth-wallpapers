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
METAL = dict(copper="#CF7A4C", rose="#E7A27C", brass="#E6B858", tin="#D2D6D3", burnt="#5B2F24", green="#56A595")
LAMP = np.array([-.50, -.62, .60], F); LAMP /= np.linalg.norm(LAMP)


def sheet(poly, m="copper", dent=7.5, rim=0, flat=8, inlay=(), seams=(), holes=(), age=0., deep=1., seed=0):
    """One sheet of metal. dent: how large the marks are (0: smooth); rim: how thick its rolled edge is; flat: how high it is beaten out; inlay: (metal, outline) let into it; seams: (path, width), folds that stand up;
    age: how much green has grown on it, from below; deep: how deep the marks are."""
    return dict(q=P(poly), m=m, dent=dent, rim=rim, flat=flat, inlay=[(c, P(q)) for c, q in inlay], seams=[(P(q), w) for q, w in seams], holes=[P(h) for h in holes], age=age, deep=deep, seed=seed, w=0)


def rod(path, w, m="copper", dent=0, **k): return dict(sheet(path, m, dent, flat=0, **k), w=w)
def rivet(x, y, r=2.6, m="copper"): return sheet(disc(x, y, r), m, 0, flat=0)


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), **{n: s[n] * k for n in ("w", "dent", "rim", "flat")}, inlay=[(c, f(q)) for c, q in s["inlay"]], seams=[(f(q), w * k) for q, w in s["seams"]], holes=[f(h) for h in s["holes"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    q = np.array([(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- the hammer
def _marks(d, on, size, k, g):
    """Where the hammer fell: rows along the outline, from the edge inward. For every dot the way to the middle of its mark, and how far it is from the ridge to the next."""
    c = []; y, x = np.nonzero(on); v = d[y, x]; row = 0
    while True:
        at_ = (row + .46) * size * .92; i = np.nonzero(np.abs(v - at_) < .55 / k + .12)[0]
        if at_ > v.max() + .1 * size: break
        p = np.stack([x[i], y[i]], 1) / k
        if len(p):
            a = np.arctan2(p[:, 1] - p[:, 1].mean(), p[:, 0] - p[:, 0].mean()); p = p[np.argsort(a + g.uniform(0, 6.28))]; free = np.ones(len(p), bool); near = size * g.uniform(.80, .95)
            while free.any(): j = int(np.argmax(free)); c.append(p[j] + g.normal(0, .13 * size, 2)); free &= np.hypot(*(p - p[j]).T) > near
        row += 1
    if not c: c = [np.array([x.mean(), y.mean()]) / k]
    c = np.array(c, F); X, Y = np.meshgrid(np.arange(d.shape[1], dtype=F) / k, np.arange(d.shape[0], dtype=F) / k); a, b = np.full(d.shape, 1e9, F), np.full(d.shape, 1e9, F); w = np.zeros(d.shape, int)
    for i, (u, t) in enumerate(c): e = np.hypot(X - u, Y - t); m = e < a; b = np.where(m, a, np.minimum(b, e)); a = np.where(m, e, a); w = np.where(m, i, w)
    return X - c[w, 0], Y - c[w, 1], np.clip(b - a, 0, size), g.uniform(-1, 1, len(c)).astype(F)[w]


def _room(nx, ny, nz, u):
    """What bright metal mirrors: a wide light above on the left, a dark wall, a warm floor. u: how far down to the right on its own sheet, for a flat sheet mirrors one thing after the other."""
    rx, ry = 2 * nz * nx, 2 * nz * ny; lz = LAMP[2] + 1; q = math.sqrt(2 * lz); h = np.clip(nx * LAMP[0] / q + ny * LAMP[1] / q + nz * lz / q, 0, 1); v = u + .55 * ry + .42 * rx
    e = .10 + 1.02 * step(1.30, -.45, v) + .26 * np.exp(-((v - .42) / .13) ** 2) + .22 * np.exp(-((v - 1.15) / .20) ** 2); return e, .46 * np.exp(-((v - .30) / .11) ** 2) + .20 * np.exp(-((v - .02) / .12) ** 2) + .75 * np.exp(-(1 - h) / .022), np.exp(-(1 - h) / .0040)


def lay(t, s, i=0):
    k = t.k; g = np.random.default_rng(s["seed"] * 31 + i * 7 + 5); m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    if m.max() < .5: return
    ys, xs = np.nonzero(m > .5); e = round(7 * k); y0, y1 = ys.min() / k, ys.max() / k; b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; a = m[b]; Y = t.y[b]; n = t.n; hh, ww = a.shape
    f = np.zeros_like(m); f[b] = _swell(a, k); f = np.clip(t.blur(f, .22 * k), 0, None)
    if s["flat"]: q = s["flat"] ** 2 * .42; f = q * (1 - np.exp(-f / q))
    f = f[b]; r = max(1, round(k / 4)); big = lambda v, how=Image.BICUBIC: np.asarray(Image.fromarray(v.astype(F)).resize((ww, hh), how)); low = np.asarray(Image.fromarray(a).resize((-(-ww // r), -(-hh // r)), Image.BOX)) > .5; dl = edt(np.pad(low, 1))[1:-1, 1:-1].astype(F) * r / k; d = big(dl)
    full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - hh), (b[1].start, t.W - b[1].start - ww))); smooth = lambda v, w: t.blur(full(v), w * k)[b]
    # how it is made: beaten marks, a rolled edge, folds
    sx, sy = np.zeros_like(a), np.zeros_like(a); ridge = np.zeros_like(a); tone = np.zeros_like(a); glint = np.zeros_like(a); H = np.zeros_like(a); rim = s["rim"]; inner = np.ones_like(a)
    for _, q in s["inlay"]: inner = np.minimum(inner, 1 - t.shape(q)[b])
    if rim: x = np.clip(smooth(np.clip(d, 0, 9), .38) / rim, 0, 1); H = H + rim * .62 * np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)) * (x < 1); body = step(rim * .9, rim * 1.15, d)
    else: body = step(.0, 1.1, d)
    if s["dent"]:
        dx, dy, gap, tn = _marks(np.clip(dl - rim, 0, None), low & (dl > rim), s["dent"], k / r, g) if (low & (dl > rim)).any() else (np.zeros_like(dl),) * 4; q = np.minimum(np.hypot(dx, dy) / (s["dent"] * .62), 1.) ; much = .50 * s["deep"] / (s["dent"] * .62)
        soft_ = step(-.10 * s["dent"], .72 * s["dent"], gap); keep = body * (.35 + .65 * inner); sx, sy = -smooth(big(-dx * much * soft_), .10) * keep, -smooth(big(-dy * much * soft_), .10) * keep; ridge = big(np.exp(-gap / (.20 * s["dent"]))) * keep; tone = big(tn) * keep; glint = smooth(big(np.exp(-((dx / s["dent"] - .20) ** 2 + (dy / s["dent"] - .22) ** 2 + .9 * (dx - dy) ** 2 / s["dent"] ** 2 * -.35) / .017) * np.clip(.10 + 1.1 * tn, 0, 1)), .08) * keep
    for q, w in s["seams"]: c = t.line(q, w); H = H + w * .75 * np.sqrt(np.clip(t.blur(c, .22 * w * k)[b], 0, 1)); ridge = np.maximum(ridge, np.clip(t.blur(c, .1 * k)[b], 0, 1) * .6); sx, sy = sx * (1 - c[b]), sy * (1 - c[b])
    for _, q in s["inlay"]: c = t.shape(q); H = H - .30 * np.clip(t.blur(c, .30 * k) * (1 - t.blur(c, .30 * k)) * 4, 0, 1)[b]
    gy, gx = np.gradient(f); hy, hx = np.gradient(smooth(H, .13)); nn = np.sqrt(f + (gx * k / 2) ** 2 + (gy * k / 2) ** 2) + 1e-4; nz0 = np.clip(np.sqrt(f) / nn, .16, 1)
    sx, sy = -gx * k / 2 / nn / nz0 * .85 - hx * k + sx, -gy * k / 2 / nn / nz0 * .85 - hy * k + sy; l = np.sqrt(1 + sx ** 2 + sy ** 2); nx, ny, nz = sx / l, sy / l, 1 / l
    # which metal lies where, and how green it is
    tint = np.broadcast_to(lin(METAL["copper" if s["m"] == "green" else s["m"]]), (hh, ww, 3)).copy(); aged = np.full_like(a, 1. if s["m"] == "green" else 0.)
    if s["age"]: v = (Y - y0) / max(y1 - y0, 1); aged = np.maximum(aged, step(.42, .62, v * .75 + s["age"] * .6 + .11 * n["mid"][b] + .07 * n["soft"][b]) * .95)
    for c, q in s["inlay"]: w_ = np.clip(t.blur(t.shape(q), .10 * k)[b], 0, 1); tint = tint * (1 - w_[..., None]) + lin(METAL["copper" if c == "green" else c]) * w_[..., None]; aged = aged * (1 - w_) + (c == "green") * w_
    crest = np.clip(ridge * .34 + (step(.30, .75, H / max(rim * .62, .1)) * .75 if rim else 0) + .55 * step(1.2, .2, d), 0, 1); aged = aged * (1 - .72 * crest * np.clip(.55 + .42 * n["mid"][b] + .2 * n["fine"][b], 0, 1))
    X = t.x[b]; u = .5 * (X - xs.min() / k) / max((xs.max() - xs.min()) / k, 12) + .5 * (Y - y0) / max(y1 - y0, 12); env, glow, spark = _room(nx, ny, nz, .10 + .80 * u + .03 * n["soft"][b]); env = env * (1 + .20 * tone + .035 * n["soft"][b] ); pale = tint ** .32; lum = float(np.mean(tint @ np.array([.21, .72, .07])))
    bright = tint * (env * 1.12)[..., None] * (1 - .75 * np.clip(.62 - env, 0, 1)[..., None] * np.array([0, .9, 1.2], F) * (1 if lum < .55 else .25)) + pale * (glow * .55)[..., None] + pale * (np.clip(glint, 0, 1) * (.62 - .30 * u) * (1 if lum > .04 else .3))[..., None] + np.array([1., .96, .90], F) * (spark * (.85 if lum > .04 else .45))[..., None]
    lit = .36 + .80 * np.clip(nx * LAMP[0] * .9 + ny * LAMP[1] * .9 + nz * LAMP[2], 0, 1) + .10 * np.clip(-ny, 0, 1); runs = t.blur(np.roll(n["mid"], 131, 1), 5 * k, .1 * k); streak = np.clip(.46 + .13 * n["mid"][b] + .20 * n["soft"][b] + .12 * (runs / runs.std())[b] + .05 * n["fine"][b] + .22 * ridge, 0, 1)[..., None]
    dull = (lin("#2B7A72") * (1 - streak) + lin("#93D0BA") * streak) * (1 + .05 * n["fine"][b] + .10 * tone)[..., None] * lit[..., None] + np.array([.9, 1., .95], F) * (.10 * glow + .10 * np.clip(glint, 0, 1))[..., None]
    pic = bright * (1 - aged[..., None]) + dull * aged[..., None]
    if rim: pic *= (1 - .38 * np.exp(-((d - rim * 1.08) / (.22 * rim + .12)) ** 2))[..., None]
    for _, q in s["inlay"]: c = t.shape(q); c = t.blur(c, .12 * k)[b]; pic *= (1 - .50 * np.clip(c * (1 - c) * 4, 0, 1))[..., None]
    pic *= (1 - .22 * step(.7, 0, d))[..., None]; fall = np.clip(np.roll(t.blur(m, 1.5 * k), (round(1.5 * k), round(1.0 * k)), (0, 1))[b] * 1.25, 0, 1) * (1 - a)
    t.C[b] *= (1 - .58 * fall)[..., None]; al = a[..., None]; t.C[b] = t.C[b] * (1 - al) + np.clip(pic, 0, 1.1) * al; t.A[b] = t.A[b] * (1 - a) + a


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
    camera=[sheet(soft(18, 15, 20, 20, 4), "brass", 0, 2, 5), sheet("42,30 49,11 79,11 86,30", "green", 7, 0, 6), sheet(soft(3, 25, 102, 76, 13), "copper", 8, 3.6, 9), sheet(disc(54, 64, 31), "green", 7, 0, 6), sheet(disc(54, 64, 25), "brass", 0, 5, 5), sheet(disc(54, 64, 19.5), "burnt", 0, 0, 9), sheet(disc(48, 58, 4.6), "tin", 0, 0, 2), rivet(91, 40, 4.4, "tin")],
    browser=[rod(arc(52, 47, 50, -62, 118, 50), 5, "brass"), rod([(52, 96), (52, 104)], 7, "brass"), sheet(curve("26,110 32,103 52,101 72,103 78,110", n=6), "brass", 0, 0, 5), sheet(disc(52, 47, 43, n=72), "green", 9, 0, 0, inlay=[("copper", curve(q, True)) for q in ("17,30 26,16 40,9 53,12 50,21 41,25 40,34 32,40 23,38", "34,47 46,47 54,56 50,67 43,82 37,76 35,62 30,54", "66,14 80,20 90,34 89,45 78,45 73,37 62,35 60,23", "66,46 79,49 84,58 76,74 71,79 67,68 60,58")]), *[rivet(*at(52, 47, 50, a), 4.2, "copper") for a in (-62, 118)]],
    weather=[*[sheet(turned("66.5,-1 73.5,-1 75,13 65,13", a, 70, 38), "copper", 0, 0, 4) for a in range(-90, 121, 30)], sheet(disc(70, 38, 23), "brass", 7, 3), *[sheet(rain(x, y, 6.4), "green", 0, 0, 6) for x, y in ((25, 97), (50, 104), (75, 97))], sheet(curve("22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82", True), "tin", 9, 3)],
    settings=[sheet(cog(45, 45, 45, 8), "copper", 8, 0, 8, holes=[disc(45, 45, 12)]), sheet(disc(45, 45, 25), "copper", 7, 3, 6, holes=[disc(45, 45, 12)]), *[rivet(*at(45, 45, 18.5, a + 22), 2.7, "brass") for a in range(0, 360, 90)], sheet(cog(86, 86, 23, 7, .27), "green", 7, 0, 7, holes=[disc(86, 86, 7)])],
    coffee=[rod(curve("76,48 94,42 103,56 97,74 76,82"), 9, "brass"), sheet(mir("35,30 34.5,56 32,78 25,95", 45, 7), "copper", 8.5, 0, 0, inlay=[("green", curve([(8, 56), (45, 62), (82, 56)], n=8) + curve([(82, 71), (45, 78), (8, 71)], n=8))]), sheet(disc(45, 30, 37, 9.4), "tin", 0, 0, 2), sheet(disc(45, 30.8, 31.5, 6.4), "burnt", 0, 0, 2), rivet(75, 50, 3), rivet(74, 80, 3), *[rod(steam(x, 17, 27), 4.6, "tin") for x in (34, 56)]],
    clock=[*[sheet(turned(soft(x - 5.5, 90, 11, 18, 4), a, x, 90), "green", 0, 0, 5) for x, a in ((26, 26), (82, -26))], rod(arc(54, 16, 9, 180, 360), 4.6, "copper"), *[sheet(turned(arc(x, 21, 17, 180, 360) + [(x + 17, 24), (x - 17, 24)], a, x, 24), "brass", 7, 0, 9) for x, a in ((26, -36), (82, 36))], sheet(disc(54, 61, 44, n=72), "copper", 8, 0, 7), sheet(disc(54, 61, 34, n=60), "tin", 0, 3.4, 4), *[rivet(*at(54, 61, 25, a), 2.5, "green") for a in range(0, 360, 90)], rod([(54, 61), (54, 42)], 4.4, "burnt"), rod([(54, 61), (67, 69)], 5, "burnt"), rivet(54, 61, 4, "copper")],
    music=[rod("33.5,26 33.5,84", 8.4, "copper"), rod("101.5,15 101.5,76", 8.4, "copper"), sheet("29.3,20 105.7,5 105.7,24 29.3,39", "copper", 7.5, 0, 7), sheet(turned(disc(21, 87, 20, 15), -18, 21, 87), "green", 7.5, 0, 0), sheet(turned(disc(89, 79, 20, 15), -18, 89, 79), "green", 7.5, 0, 0)],
    home=[sheet(box(74, 10, 14, 34), "copper", 6, 0, 5), rod([(72, 10), (90, 10)], 5, "brass"), sheet(box(17, 48, 74, 58), "copper", 9, 0, 6), sheet("54,6 107,53 101,60 7,60 1,53", "green", 0, 0, 7, seams=[([(54 + u * .10, 8 + abs(u) * .10), (54 + u, 59)], 2.6) for u in (-34, -17, 0, 17, 34)]), rod([(3, 58), (105, 58)], 5.4, "green"), sheet(arc(38, 82, 11, 180, 360) + [(49, 106), (27, 106)], "burnt", 0, 0, 5), rivet(44.5, 92, 2, "brass"), sheet(soft(60, 72, 22, 20, 2), "brass", 0, 0, 3), rod([(71, 72), (71, 92)], 2.8), rod([(60, 82), (82, 82)], 2.8)],
    pets=[*[sheet(_ear(f), "copper", 7, 0, 7) for f in (lambda x: x, lambda x: 108 - x)], *[sheet([(f(x), y) for x, y in curve([(22, 38), (19, 25), (21, 15), (30, 20), (38, 28)], n=6)], "green", 0, 0, 4) for f in (lambda x: x, lambda x: 108 - x)], sheet(curve("54,20 80,25 98,44 101,66 90,88 70,99 54,101 38,99 18,88 7,66 10,44 28,25", True), "copper", 9, 0, 16), *[sheet(disc(x, 57, 9.6, 10.4), "brass", 0, 0, 5) for x in (33, 75)], *[sheet(disc(x, 57.5, 6, 7.6), "burnt", 0, 0, 3) for x in (33, 75)], *[rivet(x, 54, 2.1, "tin") for x in (31, 73)], *[rod([(54 + q * 22, 78 + u), (54 + q * 50, 73 + 2.6 * u)], 1.9, "tin") for q in (-1, 1) for u in (0, 4)], *[sheet(disc(x, 80, 11.5, 9), "tin", 5, 0, 7) for x in (44, 64)], sheet(curve("46,66 62,66 58,74 54,76 50,74", True), "burnt", 0, 0, 4)],
    maps=[sheet("3,42 36,30 36,98 3,110", "green", 8, 0, 4), sheet("36,30 72,42 72,110 36,98", "green", 8, 0, 4, age=0, seed=2, inlay=[("brass", "36,76 50,70 72,86 72,95 50,79 36,85")]), sheet("72,42 105,30 105,98 72,110", "green", 8, 0, 4, seed=4, inlay=[("brass", "72,86 88,66 105,60 105,69 92,74 72,95")]), sheet(drop(54, 30, 27, 55), "copper", 7.5, 0, 12), sheet(disc(54, 30, 11), "tin", 0, 0, 5)],
)
STYLE = dict(name="Hammered Copper", has=tuple(THINGS), draw=draw, halo=.95)

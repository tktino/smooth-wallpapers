"""Stoneware: every app is a small thing of thrown or modeled clay. The clay is speckled and stays bare at the foot. A quiet glaze covers it, and a second one is poured over from above:
it runs down in drops, gathers thick and deep at its lower edge, and is so thin over every rim that the clay shows through.
  python3 -W ignore tools/styles/try.py stoneware <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, arc, band, soft

F = np.float32
GLAZE = dict(cobalt="#1F4FA8", teal="#148A8C", sky="#66AEDA", celadon="#9CC7A6", moss="#7C9A34", pine="#2A6B4C", honey="#DE9226", butter="#EFC765", ox="#AE2A20", coral="#DC6B48", rose="#E09A98", plum="#74407C", cream="#F2DFB6", white="#FBF0D6", iron="#43261B", night="#222B45")
CLAY = dict(buff="#C8906A", red="#AE6640", dark="#74503C")
LAMP = np.array([-.46, -.60, .66], F); LAMP /= np.linalg.norm(LAMP)


def pot(poly, over="cobalt", under="cream", clay="buff", run=.40, foot=.14, flat=0, spots=(), cuts=(), holes=(), drops=1., rings=0, seed=0):
    """One piece of clay. over: the glaze poured from above, down to about `run` of the height; under: the quiet one, down to `foot` above the ground (None: bare clay);
    spots: (glaze, outline) painted on; cuts: (path, width), lines cut into the clay, where glaze gathers; drops: how far the glaze runs; rings: how far apart the finger rings of the wheel are."""
    return dict(q=P(poly), over=over, under=under, clay=clay, run=run, foot=foot, flat=flat, spots=[(c, P(q)) for c, q in spots], cuts=[(P(q), w) for q, w in cuts], holes=[P(h) for h in holes], drops=drops, rings=rings, seed=seed, w=0)


def coil(path, w, over="cobalt", under=None, run=1.2, foot=0, **k): return dict(pot(path, over, under, run=run, foot=foot, **k), w=w)
def dot(x, y, r, c="ox", **k): return pot(disc(x, y, r), c, None, run=1.3, foot=0, **k)


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), w=s["w"] * k, flat=s["flat"] * k, rings=s["rings"] * k, spots=[(c, f(q)) for c, q in s["spots"]], cuts=[(f(q), w * k) for q, w in s["cuts"]], holes=[f(h) for h in s["holes"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    q = np.array([(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- form
def _swell(m, k):
    """A skin held along the outline with air under it: its height, squared. From coarse to fine."""
    f = None
    for n, turns in ((16, 260), (8, 160), (4, 90), (2, 40), (1, 16)):
        h, w = -(-m.shape[0] // n), -(-m.shape[1] // n); on = (np.asarray(Image.fromarray(m).resize((w, h), Image.BOX), F) if n > 1 else m) > .5; up = (n / k) ** 2
        f = np.zeros((h, w), F) if f is None else np.asarray(Image.fromarray(f).resize((w, h), Image.BILINEAR), F).copy(); f *= on
        for _ in range(turns): p = np.pad(f, 1); f = ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4 + up) * on
    return f


def _run(t, x0, x1, y0, h, level, much, g):
    """Where a glaze that was poured from above has come to rest: a slow wave, and here and there a heavy drop that ran on."""
    xs = np.linspace(x0 - 8, x1 + 8, 90); p = g.uniform(0, 6, 3); edge = y0 + h * level + min(h * .05, 3.2) * (np.sin(xs * .085 + p[0]) + .5 * np.sin(xs * .21 + p[1])); m = t.shape([(x0 - 9, y0 - 12), *zip(xs, edge), (x1 + 9, y0 - 12)]); x = x0 + g.uniform(3, 9); n = 0
    while x < x1 - 2 and much > 0:
        w = g.uniform(4.4, 7.6) * min(1, .45 + h / 95); l = much * h * (.10, .24, .15, .06, .20)[(n + int(p[2])) % 5] * g.uniform(.8, 1.2); y = float(np.interp(x, xs, edge)); m = np.maximum(m, t.shape([(x - w * .85, y - 3), (x + w * .85, y - 3), (x + w * .42, y + l * .45), (x + w * .40, y + l), (x - w * .40, y + l), (x - w * .42, y + l * .45)])); m = np.maximum(m, t.shape(disc(x, y + l, w * .54, w * .66))); x += w + g.uniform(4.5, 11); n += 1
    b = t.blur(m, 1.05 * t.k); return step(.5 - .22 / t.k, .5 + .22 / t.k, b)


def lay(t, s, i=0):
    k = t.k; g = np.random.default_rng(s["seed"] * 31 + i * 7 + 5); m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    if m.max() < .5: return
    ys, xs = np.nonzero(m > .5); e = round(7 * k); y0, y1, x0, x1 = ys.min() / k, ys.max() / k, xs.min() / k, xs.max() / k; h = y1 - y0; b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; a = m[b]; X, Y = t.x[b], t.y[b]
    f = np.zeros_like(m); f[b] = _swell(a, k); f = np.clip(t.blur(f, .22 * k), 0, None)
    if s["flat"]: q = s["flat"] ** 2; f = q * (1 - np.exp(-f / q))
    f = f[b]; z = np.sqrt(f); r = max(1, round(k / 2)); hh, ww = a.shape; low = np.asarray(Image.fromarray(a).resize((-(-ww // r), -(-hh // r)), Image.BOX)) > .5; d = np.asarray(Image.fromarray(edt(np.pad(low, 1))[1:-1, 1:-1].astype(F)).resize((ww, hh), Image.BICUBIC)) * r / k
    # clay: speckled, a little rough, with the rings of the wheel
    n = t.n; spark = t.n["fine"] * .4 + np.roll(n["mid"], 57, 1) * .0; bare = lin(CLAY[s["clay"]]) * (1 + .05 * n["mid"][b] + .035 * n["fine"][b] + .03 * n["soft"][b])[..., None]; grain = t.blur(np.roll(n["fine"], 31, 0), .22 * k); grain = grain / grain.std(); speck = step(1.95, 2.5, grain)[b]
    bare = bare * (1 - .62 * speck[..., None]); H = np.zeros_like(a) + .05 * n["mid"][b] + .02 * n["fine"][b]; col = bare; gloss = np.zeros_like(a) + .05
    if s["rings"]: H = H + .16 * np.sin(Y * 2 * math.pi / s["rings"] + .5 * n["soft"][b])
    for q, w in s["cuts"]: c = np.clip(t.blur(t.line(q, w), .22 * k)[b], 0, 1); H = H - .9 * w * c; col = col * (1 - .55 * c[..., None])
    cut = sum((np.clip(t.blur(t.line(q, w), .30 * k)[b], 0, 1) for q, w in s["cuts"]), np.zeros_like(a))
    # and the glazes, one over the other
    layers = ([(s["under"], _run(t, x0, x1, y0, h, 1 - s["foot"], .05 * s["drops"], g), .50)] if s["under"] else []) + [(c, step(.5 - .30 / k, .5 + .30 / k, t.blur(t.shape(q), .55 * k)), .42) for c, q in s["spots"]] + ([(s["over"], _run(t, x0, x1, y0, h, s["run"], s["drops"], g), .95)] if s["over"] else [])
    for j, (c, w, thick) in enumerate(layers):
        inner = t.blur(w, 1.5 * k); near = np.clip((1 - inner) * 2, 0, 1)[b] * w[b]; rise = np.sqrt(np.clip((t.blur(w, .55 * k) - .40) / .6, 0, 1))[b]; last = np.clip(np.roll(t.blur(w, .8 * k), round(.8 * k), 0)[b] * 1.3, 0, 1) * (1 - w[b])
        base = lin(GLAZE[c]); lum = float(base @ np.array([.21, .72, .07])); streak = np.roll(n["warp"], 41 * (j + 1), 1)[b]; tone = 1 + .10 * n["soft"][b] + .012 * streak + (.05 if lum < .4 else .014) * n["mid"][b]; pale = base + (np.array([1., .93, .80], F) - base) * .30
        own = base * tone[..., None]; own = own * (1 - .46 * near[..., None] ** 1.3); fur = np.clip(.35 + .30 * t.blur(n["warp"], .22 * k)[b] / .5 + .35 * n["mid"][b], 0, 1) * step(0, .10, near) * step(.55, .15, near) * .30; own = own * (1 - fur[..., None]) + pale * fur[..., None]
        thin = np.clip(step(1.9, .25, d) * (.72 + .22 * n["mid"][b]), 0, 1) * (.80 if lum < .55 else .66); own = own * (1 - thin[..., None]) + (lin(CLAY[s["clay"]]) * .55 + base * .22) * thin[..., None]; own = own * (1 - .58 * np.clip(cut, 0, 1)[..., None])
        if j: halo = np.clip(t.blur(w, 1.3 * k)[b] * 1.7, 0, 1) * (1 - w[b]); col = col * (1 - .42 * halo[..., None]) + (base * .55 + pale * .45) * .42 * halo[..., None]      # where two glazes meet the edge bleeds
        if lum > .4: own = own * (1 - .42 * speck[..., None])                       # iron comes up through a pale glaze
        a_ = w[b][..., None]; col = col * (1 - .30 * last[..., None]); col = col * (1 - a_) + own * a_; H = H + thick * rise + .55 * thick * near * rise; gloss = gloss * (1 - w[b]) + w[b]
    H = np.where(a > .02, H - (.05 * n["mid"][b] + .02 * n["fine"][b]) * gloss * .85, 0); gy, gx = np.gradient(f); hy, hx = np.gradient(t.blur(np.pad(H, ((b[0].start, t.H - b[0].start - hh), (b[1].start, t.W - b[1].start - ww))), .16 * k)[b]); nn = np.sqrt(f + (gx * k / 2) ** 2 + (gy * k / 2) ** 2) + 1e-4; nz0 = np.clip(z / nn, .12, 1)
    sx, sy = -gx * k / 2 / nn / nz0 - hx * k * .8, -gy * k / 2 / nn / nz0 - hy * k * .8; l = np.sqrt(1 + sx ** 2 + sy ** 2); nx, ny, nz = sx / l, sy / l, 1 / l
    lit = .30 + .92 * np.clip(nx * LAMP[0] + ny * LAMP[1] + nz * LAMP[2], 0, 1) + .10 * np.clip(ny, 0, 1); pic = col * lit[..., None]; warm = (np.clip(.95 - lit, 0, .6) * step(-.05, .10, col[..., 0] - col[..., 2]))[..., None]; pic = pic * (1 + warm * np.array([.26, .02, -.42], F)); pic *= (1 - .34 * step(.9, 0, d))[..., None]
    # the workshop window in the glaze, and the light of the wall along the other side
    pane = lambda u, w_, c: step(w_ + .04, w_ - .04, np.abs(u)) * (1 - c * step(.034, .014, np.abs(u))); win = pane(nx + .42 + .12 * ny, .15, 1) * pane(ny + .48 - .12 * nx, .19, .9) * gloss; shine = np.exp(-((nx + .40) ** 2 + (ny + .46) ** 2) / .10) * .20 * gloss; rim = (1 - nz) ** 2.4 * np.clip(.35 + .7 * nx + .2 * ny, 0, 1) * .22 * gloss
    pic = pic * (1 - .72 * win[..., None]) + np.array([.97, .99, 1.], F) * (.72 * win + shine + rim)[..., None] * (1 - .0); fall = np.clip(np.roll(t.blur(m, 1.6 * k), (round(1.5 * k), round(.9 * k)), (0, 1))[b] * 1.25, 0, 1) * (1 - a)
    t.C[b] *= (1 - .60 * fall)[..., None]; al = a[..., None]; t.C[b] = t.C[b] * (1 - al) + np.clip(pic, 0, 1.1) * al; t.A[b] = t.A[b] * (1 - a) + a


def fire(t, S, seed=0):
    for i, s in enumerate(S): lay(t, s, i + seed * 17)
    return t


@lru_cache(4)
def whole(job): t = fire(Table(), fit(THINGS[job]), len(job)); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
ring = lambda x, y, r, ry=None: disc(x, y, r, ry or r) + [disc(x, y, r, ry or r)[0]]
cog = lambda x, y, r, n, d=.22: curve([at(x, y, r * q, 360 / n * (i + a)) for i in range(n) for a, q in ((-.30, 1 - d), (-.18, 1), (.18, 1), (.30, 1 - d))], True, 3)
THINGS = dict(
    phone=[pot(turned(curve("2,44 4,28 18,20 54,16 90,20 104,28 106,44 104,60 96,66 82,64 76,54 74,44 54,41 34,44 32,54 26,64 12,66 4,60", True), -38), "pine", "butter", run=.50, foot=.10, drops=.9)],
    messages=[pot(curve("40,4 68,8 78,28 72,48 50,56 32,55 18,68 20,52 6,42 4,20 18,8", True), "teal", "cream", run=.38, foot=.20), pot(curve("66,40 94,44 107,60 103,80 90,88 94,106 76,93 54,92 38,80 36,60 46,45", True), "honey", "white", run=.24, foot=.17, drops=.55), *[dot(x, 73, 5, "iron") for x in (54, 70.5, 87)]],
    mail=[pot(soft(3, 22, 102, 70, 8), None, "cream", foot=.10, flat=11, cuts=[("8,88 42,58", 1.3), ("100,88 66,58", 1.3)]), *[coil([(x, y - 6), (x, y + l)], w, "cobalt") for x, y, l, w in ((26, 44, 9, 8), (80, 45, 13, 9))], pot(curve("4,24 54,20 104,24", n=6) + curve("104,29 80,48 54,62 28,48 4,29", n=8), "cobalt", None, run=1.3, flat=8), dot(54, 60, 10.5, "ox")],
    camera=[pot(soft(20, 14, 20, 20, 5), "ox", None, run=1.3), pot("44,28 50,12 78,12 84,28", "teal", None, run=1.3), pot(soft(3, 24, 102, 76, 15), "teal", "cream", run=.26, foot=.13, flat=15), pot(disc(54, 64, 30), None, None, "dark", flat=9), pot(disc(54, 64, 23.5), "night", None, run=1.3), dot(54, 64, 9, "sky"), dot(90, 40, 4.6, "honey")],
    browser=[pot(curve("40,92 68,92 74,106 80,110 28,110 34,106", n=5), None, None, "buff", rings=4), pot(disc(54, 50, 49, n=72), None, "sky", foot=.10, spots=[("moss", curve("20,18 42,6 52,18 44,32 36,36 34,54 30,50 26,60 22,46 12,42", True)), ("moss", curve("60,30 76,18 94,28 100,48 88,58 84,78 80,72 74,88 70,70 62,68 56,50", True)), ("moss", curve("30,68 44,66 48,78 42,92 38,86 34,90", True))])],
    photos=[pot(soft(4, 10, 100, 88, 12), "honey", "cream", run=.30, foot=.12, flat=8), pot(soft(18, 24, 72, 60, 5), None, "sky", foot=-.2, flat=4, spots=[("plum", "10,70 40,38 56,60 70,44 100,76 100,100 10,100"), ("moss", curve("10,72 36,64 62,73 100,64") + [(100, 100), (10, 100)])]), dot(75, 37, 6, "butter")],
    calendar=[*[coil(curve([(x, 28), (x - 1, 8), (x + 5, 2), (x + 11, 8), (x + 10, 28)]), 5.4, None, clay="red") for x in (24, 72)], pot(soft(6, 14, 96, 92, 9), "coral", "cream", run=.24, foot=.10, flat=11, drops=.7), coil(curve("70,52 44,52 42,70", n=2)[:0] + P("69,53 46,53 43,69") + curve("42,69 58,64 72,74 68,90 54,96 40,91"), 8.4, "cobalt")],
    music=[coil("33.5,28 33.5,84", 9.5, "plum", "cream", run=.22), coil("101.5,16 101.5,76", 9.5, "plum", "cream", run=.38), coil("35,27 100,13", 17, "plum", None), pot(turned(disc(22, 88, 20, 15), -18, 22, 88), "plum", "rose", run=.34, foot=.20), pot(turned(disc(90, 80, 20, 15), -18, 90, 80), "plum", "rose", run=.34, foot=.20)],
    weather=[*[pot(turned("66,-2 74,-2 73,9 67,9", a, 70, 38), "honey", None, run=1.3) for a in range(-75, 106, 30)], pot(disc(70, 38, 25), "honey", "butter", run=.55, foot=0), *[pot(curve([(x, y), (x + 5.5, y + 13), (x, y + 20), (x - 5.5, y + 13)], True), "cobalt", None, run=1.3) for x, y in ((24, 80), (50, 86), (76, 80))], pot(curve("22,80 6,74 2,58 14,46 26,45 36,30 54,28 68,40 72,48 90,48 102,60 98,74 84,80 54,82", True), "sky", "white", run=.42, foot=.0)],
    settings=[pot(cog(45, 45, 45, 8), "teal", "celadon", run=.44, foot=.10, flat=12, holes=[disc(45, 45, 13)], cuts=[(ring(45, 45, 25), 1.8)]), pot(cog(87, 87, 22, 7, .27), "ox", "honey", run=.40, foot=.12, flat=8, holes=[disc(87, 87, 7)])],
    coffee=[coil(curve("76,44 100,40 106,60 98,78 76,82"), 11, "cobalt", "cream", run=.42, foot=.0), pot(curve("10,30 11,58 14,82 20,98 30,104 45,105 60,104 70,98 76,82 79,58 80,30"), "cobalt", "cream", run=.36, foot=.17, rings=6, drops=1.25), pot(disc(45, 30, 36, 11), "cobalt", None, run=1.3), pot(disc(45, 31, 29, 7.4), "iron", None, run=1.3, flat=2), *[coil(curve([(x, 17), (x - 4, 10), (x + 1, 3), (x + 4, -4), (x, -11)]), 4.6, "white") for x in (34, 54)]],
    pets=[coil(curve("8,54 0,44 2,32"), 6, "iron", "honey", run=.5), *[pot(soft(x, 66, 12, 24, 5), None, "honey", foot=.45) for x in (12, 28, 64, 80)], pot(curve("6,58 14,46 40,46 66,46 80,34 92,46 94,66 82,80 48,80 16,80 6,72", True), "iron", "honey", run=.42, foot=.12), pot(curve("72,22 86,10 98,16 106,30 118,36 118,46 104,50 86,50 74,42", True), "iron", "honey", run=.40, foot=0), pot(curve("76,16 84,22 84,42 76,54 67,50 66,34", True), "iron", None, run=1.3), dot(96, 27, 3, "night"), dot(118, 37, 4.4, "night")],
)
STYLE = dict(name="Stoneware", has=tuple(THINGS), draw=draw, halo=.95)

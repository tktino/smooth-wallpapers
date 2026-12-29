"""Stoneware: every app is a small thing of thrown or modeled clay. The clay is speckled and stays bare at the foot. A quiet glaze covers it, and a second one comes from above. No two pieces
are glazed alike: a thick uneven edge, one long run, two glazes that overlap in a third color, a slanting dip, now and then a row of drops. Over every rim the glaze is so thin that the clay shows.
Every thing is seen from one side only, and all its parts are turned to it: either straight from the front, or a little from above, and then every opening and every foot is the same narrow oval.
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


def pot(poly, over="cobalt", under="cream", clay="buff", run=.40, foot=.14, how="edge", lap=None, lean=.16, at_=.3, bow=0, flat=0, spots=(), cuts=(), holes=(), drops=1., rings=0, seed=0):
    """One piece of clay. over: the glaze from above, down to about `run` of the height; under: the quiet one, down to `foot` above the ground (None: bare clay);
    how: edge (thick and uneven, no drops), one (a single long run, at `at_` of the width), slant (dipped, leaning by `lean`), row (drops); lap: a third color where the two glazes overlap;
    bow: how far an edge bends round a vessel seen a little from above; spots: (glaze, outline) painted on; cuts: (path, width), lines cut into the clay, where glaze gathers;
    drops: how far the glaze runs; rings: how far apart the finger rings of the wheel are."""
    return dict(q=P(poly), over=over, under=under, clay=clay, run=run, foot=foot, how=how, lap=lap, lean=lean, at=at_, bow=bow, flat=flat, spots=[(c, P(q)) for c, q in spots], cuts=[(P(q), w) for q, w in cuts], holes=[P(h) for h in holes], drops=drops, rings=rings, seed=seed, w=0)


def coil(path, w, over="cobalt", under=None, run=1.2, foot=0, **k): return dict(pot(path, over, under, run=run, foot=foot, **k), w=w)
def dot(x, y, r, c="ox", **k): return pot(disc(x, y, r), c, None, run=1.3, foot=0, **k)


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), w=s["w"] * k, flat=s["flat"] * k, rings=s["rings"] * k, bow=s["bow"] * k, spots=[(c, f(q)) for c, q in s["spots"]], cuts=[(f(q), w * k) for q, w in s["cuts"]], holes=[f(h) for h in s["holes"]]) for s in S]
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


def _run(t, x0, x1, y0, h, level, s, g, how):
    """Where a glaze has come to rest."""
    xs = np.linspace(x0 - 8, x1 + 8, 120); u = np.clip((xs - (x0 + x1) / 2) / max((x1 - x0) / 2, 1), -1, 1); p = g.uniform(0, 6, 3); amp = min(h * (.05 if how == "edge" else .03), 3.); wave = np.sin(xs * .085 + p[0]) + .55 * np.sin(xs * .19 + p[1]) + .22 * np.sin(xs * .43 + p[2])
    edge = y0 + h * level + amp * wave + s["bow"] * (1 - u ** 2) + (h * s["lean"] * u if how == "slant" else 0); m = t.shape([(x0 - 9, y0 - 12), *zip(xs, edge), (x1 + 9, y0 - 12)]); runs = []
    if how == "one": w = min(7.5, 3.2 + h * .055); runs = [(x0 + (x1 - x0) * s["at"], w, h * .32 * s["drops"])]
    if how == "row":
        x, n = x0 + g.uniform(3, 9), 0
        while x < x1 - 2: w = g.uniform(4.4, 7.6) * min(1, .45 + h / 95); runs.append((x, w, s["drops"] * h * (.10, .24, .04, .16, .06)[(n + int(p[2])) % 5] * g.uniform(.8, 1.2))); x += w + g.uniform(5, 13); n += 1
    for x, w, l in runs: y = float(np.interp(x, xs, edge)); m = np.maximum(m, t.shape([(x - w * 1.05, y - 3), (x + w * 1.05, y - 3), (x + w * .55, y + l * .22), (x + w * .40, y + l * .5), (x + w * .42, y + l), (x - w * .42, y + l), (x - w * .40, y + l * .5), (x - w * .55, y + l * .22)])); m = np.maximum(m, t.shape(disc(x, y + l, w * .54, w * .66)))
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
    if s["rings"]: H = H + .16 * np.sin((Y - s["bow"] * (1 - np.clip((X - (x0 + x1) / 2) * 2 / max(x1 - x0, 1), -1, 1) ** 2)) * 2 * math.pi / s["rings"] + .5 * n["soft"][b])
    for q, w in s["cuts"]: c = np.clip(t.blur(t.line(q, w), .22 * k)[b], 0, 1); H = H - .9 * w * c; col = col * (1 - .55 * c[..., None])
    cut = sum((np.clip(t.blur(t.line(q, w), .30 * k)[b], 0, 1) for q, w in s["cuts"]), np.zeros_like(a))
    # and the glazes, one over the other
    go = lambda level, how: _run(t, x0, x1, y0, h, level, s, g, how); layers = [(s["under"], go(1 - s["foot"], "slant" if s["how"] == "slant" and s["over"] is None else "foot"), .50)] if s["under"] else []
    if s["over"] and s["lap"]: layers.append((s["lap"], go(s["run"] + min(.20, 11 / h), "edge"), .55))
    if s["over"]: layers.append((s["over"], go(s["run"], s["how"]), .95))
    layers += [(c, step(.5 - .30 / k, .5 + .30 / k, t.blur(t.shape(q), .55 * k)), .55) for c, q in s["spots"]]
    for j, (c, w, thick) in enumerate(layers):
        inner = t.blur(w, 1.5 * k); near = np.clip((1 - inner) * .7 + (1 - np.roll(inner, round(-1.5 * k), 0)) * 1.15, 0, 1)[b] * w[b]; rise = np.sqrt(np.clip((t.blur(w, .55 * k) - .40) / .6, 0, 1))[b]; last = np.clip(np.roll(t.blur(w, .8 * k), round(.8 * k), 0)[b] * 1.3, 0, 1) * (1 - w[b])
        base = lin(GLAZE[c]); lum = float(base @ np.array([.21, .72, .07])); streak = np.roll(n["warp"], 41 * (j + 1), 1)[b]; tone = 1 + .10 * n["soft"][b] + .012 * streak + (.05 if lum < .4 else .014) * n["mid"][b]; pale = base + (np.array([1., .93, .80], F) - base) * .30
        own = base * tone[..., None]; own = own * (1 - .46 * near[..., None] ** 1.3); fur = np.clip(.40 + .5 * n["mid"][b], 0, 1) * step(0, .10, near) * step(.55, .15, near) * .20; own = own * (1 - fur[..., None]) + pale * fur[..., None]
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
def whole(job): t = fire(Table(), fit(THINGS[job]), sum(map(ord, job))); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
ring = lambda x, y, r, ry=None: disc(x, y, r, ry or r) + [disc(x, y, r, ry or r)[0]]
cog = lambda x, y, r, n, d=.22: curve([at(x, y, r * q, 360 / n * (i + a)) for i in range(n) for a, q in ((-.30, 1 - d), (-.18, 1), (.18, 1), (.30, 1 - d))], True, 6)
box = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
rain = lambda x, y, r: [(x, y - 2.4 * r)] + arc(x, y, r, -25, 205, 20)                   # pointed above, round below
steam = lambda x, y, h, a=3.4: [(x + a * math.sin(t * 2 * math.pi), y - h * t) for t in np.linspace(0, 1, 30)]
point = lambda x, y: [(x - .25, y), (x + .25, y)]


def mir(half, x=54, bow=0):
    """The outline of something turned on the wheel, from one half: distance from the axis, height. bow: the round of its foot."""
    L = [(x - a, b) for a, b in P(half)]; return (lambda l: l[:-1] + arc(x, L[-1][1], x - L[-1][0], 180, 0, 24, max(bow, .1)) + [(2 * x - a, b) for a, b in l[::-1][1:]])(curve(L, n=8))


def jar(half, x=54, ry=8, over="cobalt", under="cream", inside="iron", lip=None, wall=4.5, **k):
    """A vessel seen a little from above: opening, foot and the edges of the glaze are the same oval."""
    a, y = P(half)[0]; return [pot(mir(half, x, ry * .8), over, under, **{"bow": ry * .8, **k}), pot(disc(x, y, a + .8, ry), lip or over, None, run=1.4), pot(disc(x, y + .6, a - wall, ry * (1 - wall / a)), inside, None, run=1.4, flat=2)]


front = lambda x, y, a, ry, c, w=7: coil(arc(x, y, a, 0, 180, 40, ry), w, c)                # the near half of a lip, and the far one
back = lambda x, y, a, ry, c, w=7: coil(arc(x, y, a, 180, 360, 40, ry), w, c)


def bust(x, y, k, hair, coat, skin="buff", **o):
    return [pot(soft(x - 7 * k, y + 8 * k, 14 * k, 20 * k, 4), None, None, skin), pot([(x + a * k, y + b * k) for a, b in curve("-26,60 -26,38 -19,26 -8,21 8,21 19,26 26,38 26,60", n=6)], coat, None, run=1.4 if not o else .5, foot=0, **o), pot(disc(x, y, 17.5 * k, 19 * k), hair, None, skin, run=.40, how="slant", lean=.12)]


_drop = lambda x, y, r, tip: [(x, y + tip)] + arc(x, y, r, 180 - math.degrees(math.asin(r / tip)), 360 + math.degrees(math.asin(r / tip)), 40)
_leaf = lambda x, y, l, w, a: turned(curve([(x, y), (x - w, y - l * .45), (x, y - l), (x + w, y - l * .45)], True, 8), a, x, y)
_ticket = lambda x, y, w, h: [(x, y), (x + w, y)] + arc(x + w, y + h / 2, h * .17, 270, 90, 10) + [(x + w, y + h), (x, y + h)] + arc(x, y + h / 2, h * .17, 90, -90, 10)
_turn = lambda deg, *S: all_turned(list(S), deg)
_hand = lambda x, s: [pot(curve([(x - 13, 32), (x, 29), (x + 13, 32), (x + 17, 42)], n=6) + arc(x, 59, 17.6, 0, 180, 24, 5.6) + [(x - 17, 42)], "pine", None, run=1.4), front(x, 45, 17.2, 4.6, "butter", 4.6), pot(disc(x, 59.5, 18, 5.8), "iron", None, run=1.4, flat=3, cuts=[(point(x + a, 59.5 + b), 2.1) for a, b in ((-9, 0), (0, -1.6), (0, 2), (9, 0))])]
THINGS = dict(
    phone=_turn(-32, coil(curve("18,36 24,22 40,14 68,14 84,22 90,36"), 23, "pine", "butter", run=.74, how="one", at_=.2, drops=.5), *_hand(18, 1), *_hand(90, 2)),
    messages=[pot(curve("40,4 68,8 78,28 72,48 50,56 32,55 18,68 20,52 6,42 4,20 18,8", True), "teal", "cream", run=.44, foot=.20, how="slant", lean=-.14), pot(curve("66,40 94,44 107,60 103,80 90,88 94,106 76,93 54,92 38,80 36,60 46,45", True), "honey", "white", run=.24, foot=.17), *[dot(x, 71, 5.2, "iron") for x in (54, 70.5, 87)]],
    mail=[pot(soft(3, 22, 102, 70, 8), None, "cream", foot=.12, flat=11, cuts=[("8,88 42,58", 1.3), ("100,88 66,58", 1.3)]), pot([(24, 34), (33, 34), (31.5, 62)] + arc(28.5, 64, 4.4, -10, 190, 10) + [(25.5, 62)], "cobalt", None, run=1.4), pot(curve("4,24 54,20 104,24", n=6) + curve("104,29 80,48 54,62 28,48 4,29", n=8), "cobalt", None, run=1.4, flat=8), dot(54, 60, 10.5, "ox")],
    camera=[pot(soft(20, 14, 20, 20, 5), "ox", None, run=1.4), pot("44,28 50,12 78,12 84,28", "teal", None, run=1.4), pot(soft(3, 24, 102, 76, 15), "teal", "cream", run=.38, foot=.13, flat=15, lap="moss"), pot(disc(54, 64, 30), None, None, "dark", flat=9), pot(disc(54, 64, 23.5), "night", None, run=1.4), dot(54, 64, 9, "sky"), dot(90, 40, 4.6, "honey")],
    browser=[pot(curve("42,90 66,90 70,102 80,110 28,110 38,102", n=6), None, None, rings=4), pot(disc(54, 50, 49, n=72), None, "sky", foot=-.2, spots=[("moss", curve("16,30 26,16 42,8 54,10 52,20 42,26 40,36 32,42 24,40", True)), ("moss", curve("33,50 46,50 54,60 50,72 42,88 36,80 34,66 28,58", True)), ("moss", curve("70,16 86,18 97,34 96,46 84,46 78,38 66,36 64,24", True)), ("moss", curve("68,46 84,52 88,62 80,78 74,84 70,72 62,60", True))])],
    photos=[pot(soft(4, 10, 100, 88, 12), "honey", "cream", run=.46, foot=.12, flat=8, how="slant", lean=.20), pot(soft(18, 24, 72, 60, 5), None, "sky", foot=-.2, flat=4, spots=[("plum", "10,70 40,38 56,60 70,44 100,76 100,100 10,100"), ("moss", curve("10,72 36,64 62,73 100,64") + [(100, 100), (10, 100)])]), dot(75, 37, 6, "butter")],
    calendar=[*[coil(curve([(x, 28), (x - 1, 8), (x + 5, 2), (x + 11, 8), (x + 10, 28)]), 5.4, None, clay="red") for x in (24, 72)], pot(soft(6, 14, 96, 92, 9), "coral", "cream", run=.25, foot=.10, flat=11, how="one", at_=.86, drops=.62), coil(P("69,53 46,53 43,69") + curve("43,69 58,64 72,74 68,90 54,96 40,91"), 8.4, "cobalt")],
    music=[coil("33.5,28 33.5,84", 9.5, "plum", None, run=1.4), coil("101.5,16 101.5,76", 9.5, "plum", None, run=1.4), coil("35,27 100,13", 17, "plum", None, run=1.4), pot(turned(disc(22, 88, 20, 15), -18, 22, 88), "plum", None, run=.66, how="slant", lean=.10), pot(turned(disc(90, 80, 20, 15), -18, 90, 80), "plum", None, run=.66, how="slant", lean=.10)],
    weather=[*[pot(turned(soft(66, -4, 8, 14, 3), a, 70, 38), "honey", None, run=1.4) for a in range(-75, 106, 30)], pot(disc(70, 38, 25), "honey", None, run=1.4), *[pot(rain(x, y, 6), "cobalt", None, run=1.4) for x, y in ((25, 97), (50, 103), (75, 97))], pot(curve("22,80 6,74 2,58 14,46 26,45 36,30 54,28 68,40 72,48 90,48 102,60 98,74 84,80 54,82", True), "sky", "white", run=.50, foot=0)],
    settings=[pot(cog(45, 45, 45, 8), "teal", "celadon", run=.56, foot=.08, flat=12, holes=[disc(45, 45, 13)], cuts=[(ring(45, 45, 25), 1.8)], how="slant", lean=-.16), pot(cog(87, 87, 22, 7, .27), "honey", None, run=.66, flat=8, holes=[disc(87, 87, 7)])],
    coffee=[coil(curve("76,44 98,40 105,58 98,76 74,82"), 11, "cobalt", "cream", run=.42), *jar("36,30 35.5,56 33,80 27,97", 45, 11, "cobalt", "cream", "iron", wall=6, run=.33, foot=.10, rings=6, how="row", drops=1.2), *[coil(steam(x, 18, 27), 5, "white") for x in (34, 55)]],
    pets=[coil(curve("10,58 1,46 5,32"), 6, "iron", None), *[pot(soft(x, y, 12, h, 5.5), None, "honey", foot=.30) for x, y, h in ((20, 62, 30), (82, 60, 32))], pot(curve("8,58 18,49 44,51 66,47 82,34 94,46 94,66 86,78 64,77 40,75 18,78 8,70", True), None, "honey", foot=-.3, spots=[("iron", curve("0,52 18,44 44,46 66,42 80,30 80,48 66,60 44,60 26,62 14,66 0,70", True))]), *[pot(soft(x, y, 13, h, 5.5), None, "honey", foot=.26) for x, y, h in ((9, 60, 34), (71, 60, 34))], pot(curve("72,22 86,10 98,16 106,30 118,36 118,46 104,50 86,50 74,42", True), None, "honey", foot=-.3, spots=[("iron", curve("60,0 94,0 100,18 90,24 84,54 64,54", True))]), pot(curve("76,16 85,22 85,42 77,56 67,51 66,34", True), "iron", None, run=1.4), dot(97, 27, 3.2, "night"), dot(118, 37, 4.8, "night")],
    maps=[pot(curve("2,104 8,88 28,76 54,72 80,76 100,88 106,104", n=8), None, "moss", foot=.12, spots=[("butter", curve("40,108 30,96 44,90 66,86 60,78 64,70") + curve("72,70 72,80 80,86 60,94 52,100 64,108"))]), pot(_drop(54, 34, 31, 58), "ox", None, run=1.4), dot(54, 34, 12.5, "white")],
    clock=[*[pot(turned(soft(x - 6, 86, 12, 20, 5), a, x, 90), None, "honey", foot=.45) for x, a in ((27, 24), (81, -24))], pot(disc(54, 50, 47), "pine", "honey", run=.70, foot=.05, how="slant", lean=.14), pot(disc(54, 50, 34), "white", None, run=1.4, flat=7), *[dot(*at(54, 50, 26.5, a), 2.7, "iron") for a in range(0, 360, 90)], coil([(54, 50), (54, 30)], 4.6, "cobalt"), coil([(54, 50), (67, 58)], 5.4, "cobalt"), dot(54, 50, 4.6, "ox")],
    video=[pot(curve("50,86 74,97 106,97", n=8) + curve("106,112 72,112 44,98", n=8), None, "honey", foot=.0, flat=5, holes=[box(x, 101.5, 6, 6) for x in (71, 82, 93)]), pot(disc(48, 50, 47), "plum", "rose", run=.44, foot=.10, flat=9, how="one", at_=.80, drops=.8, holes=[disc(*at(48, 50, 26, a), 10) for a in range(-90, 270, 72)] + [disc(48, 50, 4.5)])],
    files=[back(54, 60, 40, 7, "teal"), pot(turned(soft(16, 10, 40, 72, 4), -13, 36, 60), "sky", None, run=1.4, flat=5, cuts=[(turned(q, -13, 36, 60), 2) for q in ("24,24 46,24", "24,33 46,33")]), pot(turned(soft(56, 14, 40, 70, 4), 14, 74, 60), "coral", None, run=1.4, flat=5, cuts=[(turned(q, 14, 74, 60), 2) for q in ("64,28 88,28", "64,37 88,37")]), pot("35,4 63,4 74,15 74,80 35,80", "white", None, run=1.4, flat=5, cuts=[("43,24 66,24", 2.2), ("43,33 66,33", 2.2), ("43,42 60,42", 2.2)]), pot(mir("40,60 39,76 34,98", 54, 6), "teal", "butter", run=.34, foot=.14, bow=5, lap="cobalt"), front(54, 60, 40, 7, "teal")],
    store=[pot(soft(15, 40, 9, 62, 3), None, "butter", foot=.05), pot(soft(84, 40, 9, 62, 3), None, "butter", foot=.05), pot(box(24, 44, 60, 40), "night", None, run=1.4, flat=1), *[dot(x, 69, 8.4, c) for x, c in ((34, "ox"), (54, "honey"), (74, "moss"))], pot(soft(8, 74, 92, 30, 4), "teal", None, run=.62, foot=.0, flat=8, how="slant", lean=.12), *[pot([(20 + 13.6 * i, 6), (33.6 + 13.6 * i, 6), (44.4 + 20 * i - 20, 42)] + arc(14 + 20 * i, 42, 10.4, 0, 180, 12), ("ox", "white")[i % 2], None, run=1.4) for i in range(5)]],
    notes=[*jar("13,60 13,70 31,80 36,92 34,103", 48, 5, "cobalt", "cream", "night", wall=3.4, run=.52, foot=.14, how="one", at_=.26, drops=.75), *moved([pot(curve("63,72 66,48 78,24 102,2 106,20 100,42 84,60 69,73", True), None, "white", foot=-.3, spots=[("sky", curve("96,-6 114,-2 112,30 98,30 90,16", True))], cuts=[(curve("64,74 74,48 98,12"), 1.8)]), coil("66,64 59,87", 3.6, "white")], lambda q: [((x - 59) * .82 + 47, (y - 87) * .82 + 61) for x, y in q], .82), front(48, 60, 11.4, 4.2, "cobalt", 4)],
    calculator=[pot([(x + (54 - x) * .055 * ((y - 54) / 52) ** 2 + (x - 54) * .05 * (y - 54) / 52, y) for x, y in curve(P("22,2 38,1.5 54,1.2 70,1.5 86,2 95,10 97,30 98,54 97,78 95,98 86,106 70,106.5 54,106.8 38,106.5 22,106 13,98 11,78 10,54 11,30 13,10"), True, 5)], "pine", "celadon", run=.33, foot=.07, flat=9, how="edge"), pot(soft(21, 11, 66, 21, 4), "butter", None, run=1.4, flat=3), *[pot(soft(21.5 + 17.4 * i, 41 + 14.6 * j, 13, 10.6, 3.4), "ox" if i == 3 else "white", None, run=1.4) for i in range(4) for j in range(4)]],
    games=[pot(curve("22,28 40,30 54,32 68,30 86,28 100,42 107,74 98,88 84,80 72,68 54,67 36,68 24,80 10,88 1,74 8,42", True), "plum", "rose", run=.52, foot=.10, lap="cobalt"), coil("22,48 40,48", 7.6, "white"), coil("31,39 31,57", 7.6, "white"), *[dot(x, y, 5, c) for x, y, c in ((77, 39, "honey"), (87, 48, "ox"), (67, 48, "teal"), (77, 57, "moss"))]],
    health=[pot(curve("54,24 66,8 86,6 102,20 102,44 84,72 54,101 24,72 6,44 6,20 22,6 42,8", True, 8), "ox", "rose", run=.62, foot=.07, how="slant", lean=.14), coil("14,48 34,48 43,31 55,66 64,48 94,48", 5.6, "white")],
    contacts=bust(54, 34, 1.42, "iron", "teal", how="one", at_=.75, lap="cobalt"),
    wallet=[pot(disc(90, 88, 16), "honey", None, run=1.4, cuts=[(ring(90, 88, 10.5), 1.6)]), pot(curve("20,38 54,34 80,38 92,62 90,88 70,102 34,102 10,90 6,62", True), "ox", "rose", run=.55, foot=.10, how="one", at_=.30, drops=.6), coil(curve("17,43 22,28 48,22 74,28 81,43"), 8, "butter"), coil("17,43 81,43", 6.4, "butter"), dot(43, 18, 6.4, "honey"), dot(55, 18, 6.4, "honey"), pot(disc(74, 96, 13), "butter", None, run=1.4, cuts=[(ring(74, 96, 8.2), 1.5)])],
    bank=[back(54, 38, 40, 9, "teal"), pot(disc(54, 40, 38, 8), "night", None, run=1.4, flat=1), *[pot(disc(x, y, 17, 6.4), c, None, run=1.4, flat=4) for x, y, c in ((38, 37, "honey"), (70, 37, "butter"), (54, 33, "honey"), (44, 27, "butter"), (63, 24, "honey"), (53, 17, "butter"))], pot(arc(54, 38, 40, 180, 0, 40, 9)[::-1] + mir("40,38 43,58 40,82 32,100", 54, 7), "teal", "cream", run=.38, foot=.12, bow=7, rings=7, how="row", drops=1.1), front(54, 39, 40, 9, "teal", 7.5)],
    shopping=[back(54, 52, 47, 8, "honey"), coil(arc(54, 50, 38, 180, 360, 40, 44), 8, "honey", None, clay="red"), dot(36, 46, 14, "ox"), dot(72, 46, 14, "moss"), pot(curve("44,48 48,18 54,14 60,18 64,48", True), "honey", None, run=1.4, cuts=[("50,30 57,28", 1.5), ("50,39 58,37", 1.5)]), pot(arc(54, 53, 46, 180, 0, 40, 8)[::-1] + mir("46,54 43,76 36,101", 54, 6), "honey", None, "red", run=.60, bow=6, how="slant", lean=.12, cuts=[(curve(f"9,{y} 54,{y + 7} 99,{y}"), 1.7) for y in (68, 81)] + [([(54 + a, 58), (54 + a * .8, 106)], 1.5) for a in (-28, -10, 10, 28)]), front(54, 52, 47, 8, "honey", 8.5)],
    food=[*[coil(curve([(54 + d * 40, 60), (54 + d * 53, 60), (54 + d * 53, 74), (54 + d * 40, 75)]), 7.5, "cobalt") for d in (-1, 1)], pot(mir("43,50 43,76 37,92 31,97", 54, 4), "cobalt", "cream", run=.42, foot=.13, bow=5, how="row"), pot(curve("8,47 16,28 36,17 54,15 72,17 92,28 100,47", n=8) + arc(54, 48, 46, 0, 180, 30, 7), "cobalt", None, run=.62, bow=4, lap="teal"), front(54, 48, 47, 7, "honey", 6), dot(54, 11, 8.6, "honey")],
    flights=_turn(38, pot("48,42 4,64 2,73 48,64 60,64 106,73 104,64 60,42", None, "white", foot=-.3, spots=[("ox", box(-4, 50, 22, 30)), ("ox", box(90, 50, 22, 30))]), pot("50,90 34,101 34,107 54,103 74,107 74,101 58,90", "ox", None, run=1.4), pot(curve("54,1 62,12 63,40 60,80 56,106 52,106 48,80 45,40 46,12", True), None, "white", foot=0, spots=[("ox", box(40, -4, 28, 19))]), pot(curve("48.5,24 54,20 59.5,24 59,30 49,30", True), "night", None, run=1.4)),
    travel=[*[coil([(x, 66), (y, 90)], 2.8, "iron") for x, y in ((32, 45), (76, 63), (54, 54))], pot(curve("54,2 84,10 97,34 88,56 68,76 40,76 20,56 11,34 24,10", True), "ox", None, run=1.4, spots=[("butter", curve("54,-2 71,12 76,36 66,80 42,80 32,36 37,12", True)), ("teal", curve("54,-2 61,14 63,38 57,82 51,82 45,38 47,14", True))]), pot(soft(42, 88, 24, 19, 5), "honey", None, run=.6, flat=7, cuts=[("42,97 66,97", 1.4)])],
    car=[pot(curve("22,50 30,24 44,14 66,14 80,26 88,50", n=6), "cobalt", None, run=1.4), pot(curve("31,46 37,29 46,22 51,22 51,46", n=3), "butter", None, run=1.4, flat=3), pot(curve("57,46 57,22 65,22 73,30 79,46", n=3), "butter", None, run=1.4, flat=3), pot(curve("4,56 12,46 32,44 80,44 98,49 105,60 104,76 92,82 14,82 3,74", True), "cobalt", "sky", run=.52, foot=0, how="edge"), *[q for x in (28, 80) for q in (pot(disc(x, 80, 15), "iron", None, run=1.4), dot(x, 80, 7, "white"))], dot(101, 60, 4.6, "honey")],
    train=[dot(22, 12, 11, "white"), dot(42, 6, 7, "white"), pot("16,28 32,28 30,48 18,48", "iron", None, run=1.4), pot(soft(6, 42, 66, 34, 14), "pine", None, run=1.4), pot(disc(47, 41, 8, 8), "honey", None, run=1.4), pot(soft(62, 22, 38, 58, 4), "ox", "coral", run=.62, foot=0, flat=9, how="slant", lean=.12), pot(soft(70, 34, 22, 18, 3), "butter", None, run=1.4, flat=2), pot(soft(58, 14, 48, 11, 5), "iron", None, run=1.4), pot(soft(4, 74, 100, 12, 5), None, None, "red"), *[q for x, y, r in ((22, 92, 13), (50, 92, 13), (84, 88, 18)) for q in (pot(disc(x, y, r), "honey", None, run=1.4, cuts=[(ring(x, y, r * .66), 1.5)]), dot(x, y, r * .3, "iron"))]],
    fitness=[coil(curve("36,46 28,24 38,8 70,8 80,24 72,46"), 13, "cobalt", None), pot(curve("54,30 78,36 93,56 91,82 78,102 66,104 42,104 30,102 17,82 15,56 30,36", True), "cobalt", "butter", run=.50, foot=.09, lap="teal"), pot(disc(54, 68, 14), "ox", None, run=1.4, flat=6)],
    news=[pot(turned(soft(20, 12, 76, 90, 4), 9, 54, 54), "honey", None, run=1.4, flat=5), pot(turned(soft(14, 8, 78, 92, 4), -9, 54, 54), None, "white", foot=.07, flat=6), *[coil(turned(q, -9, 54, 54), w_, c) for q, w_, c in (("25,21 81,21", 9, "iron"), ("25,72 81,72", 3, "iron"), ("25,81 81,81", 3, "iron"), ("62,38 81,38", 3, "iron"), ("62,47 81,47", 3, "iron"), ("62,56 81,56", 3, "iron"))], pot(turned(box(23, 34, 32, 28), -9, 54, 54), None, "sky", foot=-.3, flat=3, spots=[("moss", turned("20,66 20,54 34,46 46,55 60,50 60,66", -9, 54, 54))])],
    books=[pot(curve("2,34 28,26 54,34 80,26 106,34", n=6) + curve("106,96 80,90 54,99 28,90 2,96", n=6), "ox", None, run=1.4, flat=5), pot(curve("6,24 20,16 42,18 54,28", n=6) + curve("54,90 42,82 20,81 6,87", n=6), None, "white", foot=0, flat=7, cuts=[(curve(f"15,{y} 28,{y - 3} 44,{y + 2}"), 2) for y in (38, 50, 62)]), pot(curve("54,28 66,18 88,16 102,24", n=6) + curve("102,87 88,81 66,82 54,90", n=6), None, "white", foot=0, flat=7, cuts=[(curve(f"64,{y + 2} 80,{y - 3} 93,{y}"), 2) for y in (38, 50, 62)]), pot("72,14 82,14 82,48 77,42 72,48", "cobalt", None, run=1.4)],
    recorder=[pot(soft(2, 18, 104, 72, 8), "honey", "cream", run=.36, foot=.09, flat=9, lap="ox"), pot(soft(16, 32, 76, 34, 9), "night", None, run=1.4, flat=4), *[q for x in (35, 73) for q in (pot(disc(x, 49, 12), "white", None, run=1.4, flat=4), pot(cog(x, 49, 6.4, 6, .35), "iron", None, run=1.4))], pot("30,90 36,74 72,74 78,90", "iron", None, run=1.4, flat=4)],
    podcasts=[pot(mir("29,97 29,101 24,106", 54, 3), "teal", None, run=.6), pot(disc(54, 96, 29, 6), "teal", None, run=1.4), coil("54,80 54,95", 8, "honey"), coil(curve("24,40 26,62 40,76 54,79 68,76 82,62 84,40"), 7.4, "honey"), pot(soft(34, 2, 40, 66, 20), "ox", "white", run=.52, foot=.05, how="slant", lean=.10, cuts=[(f"36,{y} 72,{y}", 1.7) for y in (18, 27)]), dot(24, 39, 5.6, "iron"), dot(84, 39, 5.6, "iron")],
    radio=[coil("80,30 98,2", 4.6, "iron"), dot(98, 3, 4.6, "ox"), coil(curve("26,34 28,18 46,14 64,18 66,34"), 6.4, "honey"), *[pot(soft(x, 90, 13, 14, 4), "iron", None, run=1.4) for x in (17, 78)], pot(soft(3, 28, 102, 68, 24), "sky", "cream", run=.52, foot=.10, flat=14, how="slant", lean=.18), pot(disc(35, 62, 23), "iron", None, run=1.4, flat=5, cuts=[(f"{35 - w},{y} {35 + w},{y}", 2.2) for y, w in ((52, 14), (62, 17), (72, 14))]), pot(soft(64, 42, 32, 14, 4), "butter", None, run=1.4, flat=3), coil("83,45 83,53", 2.6, "ox"), dot(71, 73, 6.4, "ox"), dot(89, 73, 6.4, "ox")],
    tv=[coil("54,24 36,3", 4, "iron"), coil("54,24 74,3", 4, "iron"), dot(36, 4, 4.4, "honey"), dot(74, 4, 4.4, "honey"), coil("26,86 19,105", 7, None, "honey", foot=.35), coil("82,86 89,105", 7, None, "honey", foot=.35), pot(soft(2, 22, 104, 70, 15), "coral", "butter", run=.60, foot=.08, flat=12, how="one", at_=.9, drops=.55), pot(soft(12, 32, 66, 50, 14), "night", None, run=1.4, flat=9, spots=[("sky", curve("6,62 30,50 50,60 84,44 90,100 0,100", True)), ("moss", curve("6,76 34,68 60,74 90,66 90,100 0,100", True))]), dot(91, 44, 6, "white"), dot(91, 61, 6, "white")],
    translate=[*moved(jar("23,12 22,40 19,62", 27, 6, "honey", "butter", "iron", wall=4, run=.24, foot=.12) + [coil(q, 4.8, "cobalt") for q in ("17,55 27,27", "27,27 37,55", "21,46 33,46")], lambda q: [(x + 1, y + 24) for x, y in q]), *jar("27,42 26,74 22,101", 77, 7, "teal", "white", "iron", wall=4.6, run=.18, foot=.10, how="slant", lean=.06), *[coil(q, 4.2, "ox") for q in ("77,60 77,65", "60,69 94,69", curve("85,70 78,82 62,93"), curve("69,70 76,82 92,93"))]],
    school=[pot(curve("28,50 28,76 40,86 54,88 68,86 80,76 80,50", n=6), "cobalt", None, run=.62, foot=0, how="edge", bow=4), pot("54,16 106,42 54,68 2,42", "night", None, run=1.4, flat=5), coil(curve("54,42 82,47 95,52 95,76"), 4.2, "honey"), dot(54, 42, 4.6, "honey"), pot(curve("91,74 99,74 102,95 95,98 88,95", True), "honey", None, run=1.4, cuts=[("93,82 92,96", 1.2), ("97,82 98,96", 1.2)])],
    drawing=[pot(curve("50,14 82,20 102,42 100,70 82,80 68,78 62,86 66,98 48,104 20,94 4,70 6,40 24,20", True), None, "cream", foot=.06, flat=9, holes=[disc(82, 63, 7)]), *[pot(disc(x, y, a, a * .86), c, None, run=1.4, flat=3) for x, y, a, c in ((28, 42, 10, "ox"), (51, 30, 10, "honey"), (75, 36, 8.6, "moss"), (22, 65, 9.4, "cobalt"), (40, 82, 9.4, "plum"))], coil("62,72 103,6", 6.6, "honey"), coil("61,74 65,67", 8.4, "white"), pot(turned(curve([(54, 94), (48, 83), (51, 72), (57, 72), (60, 83)], True), 32, 54, 75), "ox", None, run=1.4)],
    recipes=[coil("70,48 96,6", 13, "teal", "white", run=.5), dot(96, 8, 9.5, "teal"), *jar("44,46 41,66 28,84 18,92", 54, 10, "teal", "cream", "iron", wall=7, run=.40, foot=0, how="row", drops=1.1), coil("66,54 73,43", 13, "white"), front(54, 47, 44, 9.6, "teal", 6), pot(mir("17,90 27,103", 54, 4), None, None), pot(_leaf(38, 52, 30, 9, -28), "moss", None, run=1.4, cuts=[(turned("38,50 38,27", -28, 38, 52), 1.4)])],
    tickets=[pot(turned(_ticket(6, 22, 88, 42), -16, 50, 43), "ox", None, run=1.4, flat=7, cuts=[(turned(f"70,{y} 70,{y + 4}", -16, 50, 43), 2.2) for y in (28, 38, 48, 57)]), pot(turned(_ticket(12, 50, 90, 44), 8, 57, 72), "honey", "butter", run=.55, foot=.0, flat=7, how="slant", lean=-.12, cuts=[(turned(f"78,{y} 78,{y + 4}", 8, 57, 72), 2.2) for y in (56, 66, 76, 86)]), dot(*turned([(43, 72)], 8, 57, 72)[0], 9, "cobalt")],
    flashlight=[coil(ring(54, 13, 11), 5.4, "iron"), pot(curve("32,34 42,24 54,21 66,24 76,34", n=6), "pine", None, run=1.4), pot(mir("27,32 33,52 33,74 27,96", 54, 0), "pine", "honey", run=.17, foot=.0, how="row", drops=.7, flat=16), *[pot([(x - w, 84), (x - w, 54)] + arc(x, 54, w, 180, 360, 12) + [(x + w, 84)], "butter", None, run=1.4, flat=2) for x, w in ((33.5, 5), (54, 8.4), (74.5, 5))], pot(soft(22, 91, 64, 13, 5), "pine", None, run=.6)],
    compass=[coil(ring(54, 9, 8), 5, "honey"), pot(disc(54, 60, 46), "honey", "butter", run=.60, foot=.06, how="one", at_=.16, drops=.5), pot(disc(54, 60, 35), "white", None, run=1.4, flat=5), *[coil([at(54, 60, 29.5, a), at(54, 60, 25, a)], 3.4, "iron") for a in range(0, 360, 90)], pot(turned("54,34 62.5,60 45.5,60", 38, 54, 60), "ox", None, run=1.4), pot(turned("54,86 62.5,60 45.5,60", 38, 54, 60), "cobalt", None, run=1.4), dot(54, 60, 4.4, "honey")],
    scanner=[pot(mir("24,16 25,24 38,36 40,66 37,90 33,99", 54, 6), "cobalt", "sky", run=.38, foot=.12, bow=6, rings=0, lap="teal"), pot(curve("28,8 54,3 80,8 82,17 54,22 26,17", True), "honey", None, run=1.4), pot(curve("20,52 54,60 88,52", n=6) + curve("88,83 54,91 20,83", n=6), "white", None, run=1.4, flat=3), *[coil([(x, y), (x, y + 21)], w, "iron") for x, y, w in ((29, 60.5, 4.4), (37, 62, 2.4), (44, 63, 4.8), (53, 63.5, 2.4), (60, 63.4, 4.8), (69, 62.4, 2.6), (77, 61, 4.4))]],
    passwords=[coil(curve("30,52 30,24 40,9 54,5 68,9 78,24 78,52"), 11.5, "cream", None), pot(soft(12, 44, 84, 62, 15), "honey", None, run=.72, flat=14, how="slant", lean=.16), pot(disc(54, 69, 9.4), "iron", None, run=1.4, flat=2), pot("50,72 58,72 61.5,92 46.5,92", "iron", None, run=1.4, flat=2)],
    security=[pot("16,8 31,8 31,17 46,17 46,8 62,8 62,17 77,17 77,8 92,8 90,38 18,38", "cobalt", None, run=1.4), pot(mir("29,36 29.6,56 32.5,82 38,104", 54, 2), "cobalt", "cream", run=.16, foot=.12, how="one", at_=.84, drops=.8, cuts=[("26,58 37,58", 1.5), ("72,75 84,75", 1.5), ("24,86 35,86", 1.5)]), pot(disc(54, 62, 10.5), "iron", None, run=1.4, flat=2), pot("49,66 59,66 64,90 44,90", "iron", None, run=1.4, flat=2)],
    assistant=[pot(mir("51,86 51,92 45,100", 54, 9), "teal", "cream", run=.62, foot=.10, bow=7), pot(disc(54, 85, 51.5, 10), "teal", None, run=1.4), pot(curve("13,80 16,54 34,36 54,32 74,36 92,54 95,80", n=8) + arc(54, 80, 41, 0, 180, 40, 8), "honey", None, run=1.4), front(54, 80, 40.5, 8, "ox", 5), coil("54,30 54,20", 7, "iron"), pot(disc(54, 16, 13, 8), "ox", None, run=1.4)],
    search=[coil("73,73 98,98", 15, "ox", "honey", run=.6), pot(disc(43, 43, 33), "sky", "celadon", run=.55, foot=0, flat=8, lap="teal", how="slant", lean=.16), coil(ring(43, 43, 35), 10.5, "honey", None)],
    downloads=[pot(disc(54, 74, 50, 13), "cobalt", None, run=1.4), pot(disc(54, 75, 43, 9.6), "night", None, run=1.4, flat=2), pot(curve("41,6 67,6", n=1) + P("67,42 88,42 54,78 20,42 41,42"), "honey", None, run=1.4), pot(arc(54, 75, 49, 0, 180, 40, 12) + curve("6,80 14,93 32,103 54,105 76,103 94,93 102,80", n=8), "cobalt", "cream", run=.52, foot=.18, bow=5), front(54, 75, 48, 12, "cobalt", 6)],
    cloud=[pot(curve("40,52 30,44 32,30 44,26 52,10 70,6 84,16 88,27 102,30 106,44 98,54 70,56", True), "cobalt", None, run=1.4), pot(curve("20,92 4,84 3,66 16,56 26,56 34,38 54,34 70,46 74,56 90,56 100,68 96,84 82,92 52,94", True), "sky", "white", run=.42, foot=0, how="slant", lean=-.14, lap="celadon")],
    home=[pot(box(73, 10, 13, 32), None, "honey", foot=0), pot(box(16, 46, 76, 58), None, "cream", foot=.10, flat=11), pot("54,6 106,50 98,58 10,58 2,50", "ox", None, run=1.4), coil(curve("7,54 30,56.5 54,54.5 78,57 101,54"), 8.6, "ox"), pot([(29, 104), (29, 82)] + arc(38, 82, 9, 180, 360, 12) + [(47, 104)], "cobalt", None, run=1.4), pot(soft(59, 73, 22, 18, 3), "butter", None, run=1.4, flat=2), coil("70,74 70,90", 2.4, "iron"), coil("60,82 80,82", 2.4, "iron")],
    people=[*bust(76, 34, 1.05, "honey", "plum"), *bust(34, 40, 1.12, "iron", "teal")],
    plants=[back(54, 63, 35, 6, "coral", 9), *[pot(_leaf(54, 66, l, w, a), c, None, run=1.4, cuts=[(turned([(54, 58), (54, 66 - l * .8)], a, 54, 66), 1.3)]) for l, w, a, c in ((48, 9, -72, "pine"), (48, 9, 72, "pine"), (58, 10, -42, "moss"), (58, 10, 42, "moss"), (64, 11, 0, "pine"), (44, 9, -21, "moss"), (44, 9, 21, "moss"))], pot(mir("34,66 30,88 24,102", 54, 4), "coral", "cream", run=.38, foot=.14, bow=4, how="row"), front(54, 63, 35, 6, "coral", 9)],
    sleep=[pot(curve("66,14 44,14 20,28 8,54 16,84 40,104 66,104 88,92 98,76 78,82 58,76 46,60 48,38 62,22", True, 6), "honey", "butter", run=.56, foot=.08, how="slant", lean=.12), pot(curve("34,20 52,4 78,2 100,18 106,40 96,36 84,28 72,32", True, 6), "cobalt", None, run=1.4), coil(curve("34,24 52,26 72,38"), 10, "white"), dot(103, 46, 8.4, "white")],
    calm=[pot(disc(54, 92, 52, 10), "teal", None, run=1.4), pot(disc(54, 91, 44, 7), "celadon", None, run=1.4, flat=2), pot(curve("14,78 24,66 54,63 86,66 95,78 84,91 54,94 24,91", True), None, "night", foot=.0), pot(curve("24,54 34,44 56,42 78,45 85,55 76,66 52,68 32,65", True), "cream", None, "red", run=.60, how="slant", lean=.14), pot(curve("36,32 44,23 58,22 71,29 71,39 60,45 45,44", True), "coral", None, run=1.4), front(54, 94, 51, 10, "teal", 8)],
    sports=[pot(disc(54, 54, 51, n=72), "honey", None, run=.86, how="edge", cuts=[("54,3 54,105", 2.6), ("3,54 105,54", 2.6), (curve("18,18 36,36 40,54 36,72 18,90"), 2.6), (curve("90,18 72,36 68,54 72,72 90,90"), 2.6)])],
    work=[coil(curve("36,30 37,14 46,11 62,11 71,14 72,30"), 8, "iron", None), pot(soft(3, 27, 102, 73, 11), "ox", "coral", run=.55, foot=.08, flat=12, lap="plum"), *[pot(soft(x, 50, 14, 19, 4), "butter", None, run=1.4) for x in (23, 71)]],
    gifts=[pot(soft(12, 48, 84, 56, 5), "teal", "celadon", run=.50, foot=.08, flat=12, how="slant", lean=.14), pot(box(46, 50, 16, 54), "ox", None, run=1.4, flat=4), pot(soft(5, 34, 98, 20, 5), "teal", None, run=1.4), pot(box(45, 34, 18, 20), "ox", None, run=1.4, flat=5), *[pot([(54 + d * a, b) for a, b in curve("0,30 10,12 28,3 41,12 36,26 18,33", True)], "ox", None, run=1.4, holes=[[(54 + d * a, b) for a, b in curve("13,26 20,15 29,12 31,19 23,25", True)]]) for d in (-1, 1)], dot(54, 29, 8.4, "coral")],
    tasks=[pot(soft(9, 10, 90, 96, 9), "cobalt", "white", run=.13, foot=.08, flat=10), pot(soft(35, 3, 38, 17, 6), "honey", None, run=1.4), *[q for y, c in ((41, "moss"), (62, "moss"), (83, "ox")) for q in (coil([(20, y), (26, y + 6), (37, y - 8)] if c == "moss" else ring(28, y - 1, 6), 5 if c == "moss" else 4, c), coil([(50, y), (86, y)], 5, "iron"))]],
    meetings=[*bust(20, 38, .80, "honey", "ox"), *bust(88, 38, .80, "iron", "plum"), *bust(54, 26, .92, "ox", "cobalt"), pot(mir("52,76 52,84 46,92", 54, 9), "honey", None, run=.7, bow=8), pot(disc(54, 76, 53, 15), "butter", None, run=1.4, flat=6), *[pot(disc(x, y, 8, 3.4), "teal", None, run=1.4) for x, y in ((26, 74), (82, 74), (54, 80))]],
)
STYLE = dict(name="Stoneware", has=tuple(THINGS), draw=draw, halo=.95)

"""Puffer: every app is a thing sewn like a down jacket. Light nylon is quilted in a few channels that follow the form, and each channel is plump with down; at the seams the cloth is drawn in, with small gathers beside them,
and the outline swells between one seam and the next. The sheen is satin: broad and soft, never a mirror. Where light comes through the thin cloth at the far edge, the color glows. Two strong colors for each thing, and now and then a zipper, a cord with a toggle, a snap or a loop.
Light from the upper left. One viewpoint for each thing.
  python3 -W ignore tools/styles/try.py puffer <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, arc, soft
from stoneware import _swell, box, cog, mir, rain, ring, steam

F = np.float32
DYE = dict(orange="#F4661A", cobalt="#2456D6", moss="#76893A", sun="#FBBC22", plum="#7C3273", ice="#A4D3EC", cream="#F6EAD3", ink="#2A2F45", steel="#AEB6C2")
LAMP = np.array([-.50, -.62, .60], F); LAMP /= np.linalg.norm(LAMP); HALF = LAMP + np.array([0, 0, 1], F); HALF /= np.linalg.norm(HALF)


def puff(c, poly, seams=(), holes=(), up=19., gather=1., w=0, seed=0):
    """One filled piece. seams: where it is quilted through; up: how high the down can rise; gather: how much the cloth is drawn in beside the seams; w: a filled tube along a path, so wide."""
    return dict(kind="puff", c=c, q=P(poly), seams=[P(v) for v in seams], holes=[P(h) for h in holes], up=up, gather=gather, w=w, seed=seed)


def flat(c, poly, w=0, kind="tape", holes=()): return dict(puff(c, poly, holes=holes, w=w), kind=kind)
def tape(c, path, w): return flat(c, path, w)                       # woven band, sewn on flat
def cord(c, path, w=3.2): return flat(c, path, w, "cord")            # round elastic cord
def hard(c, poly, w=0, **k): return flat(c, poly, w, "hard", **k)    # smooth plastic: a toggle, a lens
def snap(x, y, r=4.2, c="steel"): return [flat(c, disc(x, y, r), 0, "hard"), flat(c, disc(x, y, r * .52), 0, "hard")]


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), w=s["w"] * k, up=s["up"] * k, seams=[f(v) for v in s["seams"]], holes=[f(h) for h in s["holes"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    q = np.array([(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- sewing
def _even(q, gap, closed=False):
    """Points along a path, gap units apart, and how far along each one lies."""
    q = np.array(list(q) + ([q[0]] if closed else []), float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; s = np.arange(0, max(l[-1], gap), gap); return np.stack([np.interp(s, l, q[:, 0]), np.interp(s, l, q[:, 1])], 1), s


def _gathers(X, Y, lines, g):
    """How far every spot is from the nearest seam, and the small folds that run away from it, each of its own length."""
    pts, along, no = [], [], []
    for i, (q, closed) in enumerate(lines): p, s = _even(q, .5, closed); pts.append(p); along.append(s + 1000 * i); no += [i] * len(p)
    p = np.concatenate(pts).astype(F); s = np.concatenate(along); x, y = X.ravel(), Y.ravel(); near = np.empty(len(x), int); d = np.empty(len(x), F)
    for a in range(0, len(x), 20000): e = (x[a:a + 20000, None] - p[None, :, 0]) ** 2 + (y[a:a + 20000, None] - p[None, :, 1]) ** 2; near[a:a + 20000] = e.argmin(1); d[a:a + 20000] = np.sqrt(e.min(1))
    # one row of random folds along all seams; a fold is a narrow ridge, its neighbors are wider or shorter
    n = len(p); r = np.zeros(n); long = np.zeros(n); at_ = 0.
    while at_ < n: b = g.uniform(3.6, 8.); i = np.arange(max(int(at_ - 2 * b), 0), min(int(at_ + 2 * b) + 1, n)); v = np.exp(-((i - at_) / (b * .42)) ** 2); r[i] += v * g.uniform(.45, 1.15); long[i] = np.maximum(long[i], v * g.uniform(1.1, 3.4)); at_ += b * g.uniform(.9, 1.7)
    return d.reshape(X.shape), (r[near] * np.exp(-d / np.maximum(long[near], 1.2))).reshape(X.shape).astype(F)


def lay(t, s, i=0):
    k = t.k; g = np.random.default_rng(s["seed"] * 31 + i * 7 + 5); m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    if m.max() < .5: return
    if s["kind"] == "puff" and not s["w"] and s["up"] > 6: m = step(.40, .60, t.blur(m, 1.7 * k)) * step(.0, .5, m)       # down fills no sharp corner
    ys, xs = np.nonzero(m > .5); e = round(7 * k); b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; X, Y = t.x[b], t.y[b]; c = lin(DYE.get(s["c"], s["c"])); lum = float(c @ np.array([.21, .72, .07])); n = t.n
    big = lambda v, a: np.asarray(Image.fromarray(v.astype(F)).resize((a.shape[1], a.shape[0]), Image.BICUBIC))
    if s["kind"] == "puff":
        lines = np.zeros_like(m)
        for v in s["seams"]: lines = np.maximum(lines, t.line(v, 1.0))
        # each channel for itself, its corners round, so that the outline goes in where a seam ends
        r = max(1, round(k / 4)); lx, ly = X[::r, ::r], Y[::r, ::r]; far = lambda v: big(edt(np.pad(np.asarray(Image.fromarray(v).resize((-(-X.shape[1] // r), -(-X.shape[0] // r)), Image.BOX)) > .5, 1))[1:-1, 1:-1].astype(F) * r / k, X)
        ds = np.full(X.shape, 99., F); a = m.copy()
        if s["seams"]: ds = big(_gathers(lx, ly, [(v, False) for v in s["seams"]], g)[0], X); e_ = far(m[b]); a[b] = m[b] * step(-.14, .14, e_ - 2.3 * np.exp(-(ds / 2.6) ** 1.3) + .12)
        room = np.minimum(a, 1 - lines)
        f = _swell(room[b], k); u = s["up"] ** 2; f = u * (1 - np.exp(-f / u)); whole_ = _swell(m[b], k); u = (s["up"] * 1.6) ** 2; whole_ = u * (1 - np.exp(-whole_ / u))
        o = [(v, False) for v in s["seams"]] + ([(s["q"], True)] if not s["w"] else [(v, False) for v in _sides(s["q"], s["w"])]) + [(h, True) for h in s["holes"]]
        d, folds = _gathers(lx, ly, o, g); d, folds = big(d, X), big(folds, X)
        full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - X.shape[0]), (b[1].start, t.W - b[1].start - X.shape[1]))); smooth = lambda v, w: t.blur(full(v), w * k)[b]
        z = .74 * np.sqrt(np.clip(f, 0, None)) + .30 * np.sqrt(np.clip(whole_, 0, None)) + s["gather"] * (1.30 * smooth(folds, .28) * step(0, 1.1, d) + .13 * n["mid"][b] * step(1, 5, d)); z = smooth(z, .24)
        gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + 1.7 * (gx ** 2 + gy ** 2)); N = np.stack([-gx * 1.30 / l, -gy * 1.30 / l, 1 / l], -1)
        A = a[b]; edge = far(A)
        nl = N @ LAMP; lit = np.clip(.5 + .5 * nl, 0, 1) ** 1.55; ys_, xs_ = (Y - ys.min() / k) / max(np.ptp(ys) / k, 1), (X - xs.min() / k) / max(np.ptp(xs) / k, 1)
        lit = lit * (1.06 - .15 * ys_ - .06 * xs_)
        deep, pale = c ** 1.18 * (.20 if lum > .3 else .24), np.minimum(c * 1.45 + .055, 1.05); w = lit[..., None]
        pic = np.where(w < .62, deep + (c * 1.02 - deep) * (w / .62) ** 1.15, c * 1.02 + (pale - c * 1.02) * np.clip((w - .62) / .44, 0, 1) ** 1.4)
        nh = np.clip(N @ HALF, 0, 1); satin = .24 * nh ** 8 + .56 * nh ** 30; sheen = c * .55 + np.array([.45, .45, .45], F); pic = pic + sheen * (satin * (.62 if lum < .4 else .42))[..., None]
        # light through the cloth, where it is only one layer over a little down
        thru = np.exp(-(edge / 2.3) ** 2) * np.clip(.42 - nl, 0, 1); pic = pic + (c ** .72 * 1.05) * (thru * .85)[..., None]
        pic *= (1 - .80 * np.exp(-(ds / .62) ** 2) - .26 * np.exp(-(ds / 2.2) ** 2))[..., None]
        for v in s["seams"]: st = t.line(v, .42, (1.5, .9))[b]; pic = pic + c * .22 * st[..., None]
        pic *= (1 + .018 * n["fine"][b])[..., None]
    else:
        a = m; A = a[b]; f = _swell(A, k); h = {"tape": .8, "cord": 9, "hard": 5}[s["kind"]] ** 2; f = h * (1 - np.exp(-f / h)); full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - X.shape[0]), (b[1].start, t.W - b[1].start - X.shape[1]))); z = t.blur(full(np.sqrt(np.clip(f, 0, None))), .16 * k)[b]
        if s["kind"] == "cord": z = z + .10 * np.sin((X + Y) * 4.2)
        gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + .7 * (gx ** 2 + gy ** 2)); N = np.stack([-gx * .84 / l, -gy * .84 / l, 1 / l], -1); nl = N @ LAMP; w = (np.clip(.5 + .5 * nl, 0, 1) ** 1.5)[..., None]; nh = np.clip(N @ HALF, 0, 1)
        pic = c * (.20 + 1.05 * w) + {"tape": .03, "cord": .10, "hard": .55}[s["kind"]] * (nh ** (12 if s["kind"] != "hard" else 40))[..., None]
        if s["kind"] == "tape": pic *= (1 + .09 * np.sin((X - Y) * 5.2) * np.sin((X + Y) * 5.2))[..., None]
    fall = np.clip(np.roll(t.blur(a, 1.7 * k), (round(1.9 * k), round(1.2 * k)), (0, 1))[b] * 1.2, 0, 1) * (1 - A); t.C[b] *= (1 - .62 * fall)[..., None]
    al = A[..., None]; t.C[b] = t.C[b] * (1 - al) + np.clip(pic, 0, 1.1) * al; t.A[b] = t.A[b] * (1 - A) + A


def _sides(q, w):
    """Both edges of a tube."""
    p, _ = _even(q, 1.); d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; o = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2; return [list(map(tuple, p + o)), list(map(tuple, p - o))]


def sew(t, S, seed=0):
    for i, s in enumerate(S): lay(t, s, i + seed * 17)
    return t


@lru_cache(4)
def whole(job): t = sew(Table(), fit(THINGS[job]), sum(map(ord, job))); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
O, K, M, Y, V, I, C, N = "orange", "cobalt", "moss", "sun", "plum", "ice", "cream", "ink"
two = lambda x: 108 - x
def bend(x0, y0, x1, y1, h, n=12): """A seam from here to there that hangs through by h, as a round thing shows it."""; return [(x0 + (x1 - x0) * u - (y1 - y0) / max(math.hypot(x1 - x0, y1 - y0), 1) * 4 * h * u * (1 - u), y0 + (y1 - y0) * u + (x1 - x0) / max(math.hypot(x1 - x0, y1 - y0), 1) * 4 * h * u * (1 - u)) for u in np.linspace(0, 1, n)]
def toggle(x, y, deg=0, c=N, k=1.): return [hard(c, turned(soft(x - 4 * k, y - 5.5 * k, 8 * k, 11 * k, 3.4 * k), deg, x, y)), hard("steel", turned(soft(x - 1.9 * k, y - 8 * k, 3.8 * k, 4 * k, 1.4 * k), deg, x, y))]
def zipper(path, c=N, w=6.5, pull=None, metal="steel"):
    """Tape, two rows of teeth, and a pull with a cord."""
    p, _ = _even(P(path), 2.1); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; o = np.stack([-d[:, 1], d[:, 0]], 1); out = [tape(c, path, w)] + [hard(metal, [tuple(a + n_ * q * .25), tuple(a + n_ * q * 1.75)], 1.05) for j, (a, n_) in enumerate(zip(p, o)) for q in ((1, -1)[j % 2],)]
    if pull: x, y, deg = pull; out += [hard(metal, disc(x, y, 3.2)), *moved([hard(O if c != O else K, soft(x - 2, y + 1.5, 4, 11, 1.9))], lambda q: turned(q, deg, x, y))]
    return out
_ear = lambda f: [(f(x), y) for x, y in curve([(15, 50), (12, 28), (15, 9), (21, 6), (36, 16), (49, 30)], n=8)]
_cloud = "22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82"

THINGS = dict(
    phone=all_turned([puff(O, curve("5,53 7,38 27,23 62,16 97,23 117,38 119,53 104,53 98,49 85,47 62,46 39,47 26,49 20,53", True), [curve("13,46 34,33.5 62,30 90,33.5 111,46")]), *[p for x in (13, 111) for p in (puff(K, curve([(x - 23, 53), (x - 15, 47), (x + 15, 47), (x + 23, 53)], n=4) + arc(x, 67, 24, 0, 180, 24, 9), [arc(x, 56, 24, 180, 0, 24, 6)]), puff(I, disc(x, 67, 22, 9), up=5, gather=.6), *[hard(N, disc(x + a, 67 + b, 2.4, 1.6)) for a, b in ((0, 0), (9.5, 0), (-9.5, 0), (5, 4), (-5, 4), (5, -4), (-5, -4))])]], -40),
    messages=[puff(V, curve("38,4 66,7 78,26 72,46 50,55 33,54 17,68 20,51 5,41 3,20 16,8", True), [bend(3, 20, 78, 22, 3), bend(5, 38, 76, 38, 3)]), puff(Y, curve("66,40 94,44 107,60 103,80 90,89 95,107 75,94 54,93 38,81 36,60 46,45", True), [bend(37, 57, 107, 58, 3), bend(37, 77, 105, 77, 3)]), *[q for x in (55, 71, 87) for q in snap(x, 70, 4.4, "ink")]],
    mail=[puff(K, soft(3, 18, 102, 78, 9), ["3,96 42,57", "105,96 66,57", "3,57 24,57 42,57", "66,57 105,57", bend(24, 79, 84, 79, 3)]), puff(O, curve("10,17 54,16 98,17 106,21 104,28 86,46 64,65 54,69 44,65 22,46 4,28 2,21", True), [bend(16, 37, 92, 37, 3)]), *snap(54, 58, 5.4)],
    camera=[tape(N, curve("8,40 -2,58 2,84 12,96"), 5), puff(O, soft(33, 9, 44, 26, 9), [bend(54, 8, 54, 30, 0)], up=12), puff(C, soft(12, 16, 17, 16, 5), up=9), puff(M, soft(2, 24, 104, 80, 15), [bend(2, 46, 106, 46, 2), bend(2, 66, 106, 66, 2), bend(2, 86, 106, 86, 2)]), puff(O, disc(54, 65, 33, n=72), [[at(54, 65, 20, a), at(54, 65, 34, a)] for a in range(18, 360, 45)], holes=[disc(54, 65, 18, n=48)]), hard(N, disc(54, 65, 19, n=60)), hard(I, disc(48, 58, 4.6, 3.6)), *snap(92, 36, 4)],
    weather=[puff(Y, disc(70, 40, 37, n=90), [[at(70, 40, 20, a), at(70, 40, 38, a)] for a in range(0, 360, 36)]), puff(O, disc(70, 40, 21, n=60), up=15), *[puff(K, rain(x, y, 6.8), up=9, gather=.5) for x, y in ((25, 98), (50, 105), (75, 98))], puff(I, curve(_cloud, True), [curve("29,45 25,62 30,81"), curve("51,28 48,55 52,82"), curve("75,49 72,64 76,82")])],
    settings=[puff(V, cog(45, 45, 45, 8), [[at(45, 45, 25, a), at(45, 45, 36, a)] for a in range(23, 383, 45)] + [ring(45, 45, 25)], holes=[disc(45, 45, 11)]), puff(I, cog(86, 86, 23, 7, .27), [ring(86, 86, 13.5)], holes=[disc(86, 86, 7.5)], up=12)],
    travel=[puff(K, curve("42,22 40,6 54,0 68,6 66,22"), w=8, up=8), *[puff(K, soft(x, 58, 16, 38, 7), [bend(x, 76, x + 16, 76, 2)], up=10) for x in (3, 89)], puff(O, soft(13, 11, 82, 95, 27), [bend(14, 33, 94, 33, 5), bend(13, 48, 95, 48, 5)]), puff(K, soft(22, 57, 64, 42, 13), [bend(22, 82, 86, 82, 3)]), *zipper(bend(27, 68, 81, 68, 2.5), pull=(78, 70, 0)), *[q for x in (36, 72) for q in (tape(N, [(x, 18), (x, 54)], 5),)]],
    music=[puff(V, "33,24 33,86", w=11, up=9), puff(V, "100,13 100,77", w=11, up=9), puff(V, curve([(27.5, 21), (105.5, 4)], n=2) + curve([(105.5, 27), (27.5, 44)], n=2), [[(47, 16), (47, 40)], [(66, 12), (66, 36)], [(86, 8), (86, 32)]]), *[puff(Y, turned(disc(x, y, 23, 17), -18, x, y), [turned(bend(x - 23, y + 1, x + 23, y + 1, 4), -18, x, y)]) for x, y in ((21, 88), (88, 80))]],
    coffee=[puff(Y, curve("74,44 95,40 104,57 97,75 72,82"), w=13, up=10), puff(M, mir("37,30 37,54 34,80 29,97", 45, 7), [arc(45, 49, 38, 180, 0, 30, 8), arc(45, 67, 37, 180, 0, 30, 8), arc(45, 84, 34, 180, 0, 30, 8)]), puff(C, disc(45, 30, 40, 13, n=72), holes=[disc(45, 30, 29, 6.6)], up=8), hard("#4A2A22", disc(45, 30.5, 30, 7.2)), *[puff(I, steam(x, 15, 25), w=7.6, up=7, gather=.4) for x in (34, 56)]],
    home=[puff(O, soft(76, 6, 17, 40, 4), [bend(76, 21, 93, 21, 1.5)], up=10), puff(C, soft(13, 46, 82, 61, 8), [bend(13, 86, 95, 86, 2)]), puff(K, "50,1 58,1 109,52 107,62 99,67 9,67 1,62 -1,52", [curve("51,4 42,34 34,70"), curve("57,4 66,34 74,70")]), puff(O, arc(36, 84, 13, 180, 360) + [(49, 104), (47, 107), (25, 107), (23, 104)], up=8), *zipper([(36, 75), (36, 104)], w=5.4), puff(Y, soft(60, 75, 25, 21, 5), ["72.5,74 72.5,97"], up=8)],
    pets=[*[puff(O, _ear(f)) for f in (lambda x: x, two)], *[puff(V, [(f(x), y) for x, y in curve([(22, 38), (19, 25), (21, 16), (30, 21), (38, 28)], n=6)], up=6) for f in (lambda x: x, two)], puff(O, curve("54,20 80,25 98,44 101,66 90,88 70,99 54,101 38,99 18,88 7,66 10,44 28,25", True), [curve("54,20 54,30 54,42"), curve("37,22 41,32 42,42"), curve("71,22 67,32 66,42"), curve("8,72 20,70 30,73"), curve("100,72 88,70 78,73")], up=24), *[hard(N, disc(x, 58, 6.4, 7.6)) for x in (33, 75)], *[hard(C, disc(x, 55, 1.9)) for x in (31, 73)], *[cord(N, [(54 + q * 22, 81 + u), (54 + q * 48, 77 + 2.4 * u)], 1.8) for q in (-1, 1) for u in (0, 4)], *[puff(C, disc(x, 81, 12.4, 10), up=12) for x in (44, 64)], puff(V, curve("46,68 62,68 59,75 54,77.5 49,75", True), up=6, gather=.3)],
    sleep=[puff(K, soft(1, 68, 106, 39, 15), [curve("28,66 25,87 28,109"), curve("54,66 54,87 54,109"), curve("80,66 83,87 80,109")]), puff(Y, arc(54, 41, 42, 20.4, 280.3, 60) + arc(68, 33, 34, 221.7, 78.9, 44)[1:-1], [[at(54, 41, 44, a), at(68, 33, 32, a + b)] for a, b in ((108, 3), (150, 0), (192, -3))])],
)
STYLE = dict(name="Puffer", has=tuple(THINGS), draw=draw, halo=.95)

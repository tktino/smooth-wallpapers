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
        deep, pale = c ** 1.18 * (.20 if lum > .3 else .24) * (1 + (1.15 * step(.5, 1, ys_))[..., None] * (s["c"] in ("moss", "plum"))), np.minimum(c * 1.45 + .055, 1.05); w = lit[..., None]
        pic = np.where(w < .62, deep + (c * 1.02 - deep) * (w / .62) ** 1.15, c * 1.02 + (pale - c * 1.02) * np.clip((w - .62) / .44, 0, 1) ** 1.4)
        if s["c"] in ("moss", "plum"): pic = pic * (1 + .22 * step(.55, 1, ys_))[..., None]          # these two sink into a dark ground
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
def _lens(x, y, r): return [hard(N, disc(x, y, r, n=60)), hard("#17244E", disc(x, y, r * .76, n=48)), hard("#2C4C9C", disc(x + r * .08, y + r * .10, r * .50, n=40)), hard("#6E9BE0", disc(x + r * .14, y + r * .17, r * .24)), hard("#E4F3FC", turned(disc(x - r * .30, y - r * .36, r * .25, r * .15), -38, x - r * .30, y - r * .36))]
def _bust(x, y, k, coat, cap, zip_=True, foot=108, skin="#F0C9A4"):
    """Somebody in a down jacket and a knitted cap, seen from the front; no face."""
    f = lambda q: [(x + a * k, y + b * k) for a, b in P(q)]; b = (foot - y) / k; S = [puff(coat, f(curve(f"-13,20 13,20 32,27 41,44 43,{b - 6} 38,{b} 0,{b + 1} -38,{b} -43,{b - 6} -41,44 -32,27", True)), [f(bend(-44, 41, 44, 41, 3)), f(bend(-44, 41 + (b - 41) * .5, 44, 41 + (b - 41) * .5, 3))])]
    if zip_: S += zipper([(x, y + 30 * k), (x, foot - 1)], w=6 * k)
    return S + [puff(coat, f(curve("-20,17 0,21 20,17 21,27 0,33 -21,27", True)), up=9), puff(skin, f(disc(0, 0, 21, 22))), puff(cap, f(curve("-23,-3 -22,-18 -12,-28 0,-30 12,-28 22,-18 23,-3 0,-7", True)), [f(curve("-9,-30 -11,-18 -10,-4")), f(curve("9,-30 11,-18 10,-4"))]), puff(cap, f(disc(0, -33, 8.5)), up=9), puff("cream" if cap != "cream" else "orange", f(soft(-24.5, -13, 49, 13, 5)), [f([(a, -14), (a, 1)]) for a in (-12, 0, 12)], up=8)]
def _leaf(x, y, l, w, a, c="moss"): q = lambda v: turned([(x + p * w, y - u * l) for p, u in P(v)], a, x, y); return puff(c, q(curve("0,0 .8,.25 1,.5 .72,.8 0,1 -.72,.8 -1,.5 -.8,.25", True)), [q("0,.05 0,.8")])
def _ticket(x, y, w, h, r=6): return soft(x, y, w, h, 5)[:7] + arc(x + w, y + h / 2, r, -90, -270, 12) + soft(x, y, w, h, 5)[7:21] + arc(x, y + h / 2, r, 90, -90, 12) + soft(x, y, w, h, 5)[21:]
_cloud = "22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82"

THINGS = dict(
    phone=all_turned([puff(O, curve("5,53 7,38 27,23 62,16 97,23 117,38 119,53 104,53 98,49 85,47 62,46 39,47 26,49 20,53", True), [curve("13,46 34,33.5 62,30 90,33.5 111,46")]), *[p for x in (13, 111) for p in (puff(K, curve([(x - 23, 53), (x - 15, 47), (x + 15, 47), (x + 23, 53)], n=4) + arc(x, 67, 24, 0, 180, 24, 9), [arc(x, 56, 24, 180, 0, 24, 6)]), puff(I, disc(x, 67, 22, 9), up=5, gather=.6), *[hard(N, disc(x + a, 67 + b, 2.4, 1.6)) for a, b in ((0, 0), (9.5, 0), (-9.5, 0), (5, 4), (-5, 4), (5, -4), (-5, -4))])]], -40),
    messages=[puff(V, curve("38,4 66,7 78,26 72,46 50,55 33,54 17,68 20,51 5,41 3,20 16,8", True), [bend(3, 20, 78, 22, 3), bend(5, 38, 76, 38, 3)]), puff(Y, curve("66,40 94,44 107,60 103,80 90,89 95,107 75,94 54,93 38,81 36,60 46,45", True), ["37,58 107,58", "37,82 105,82"]), *[q for x in (55, 71, 87) for q in snap(x, 70, 4.4, "ink")]],
    mail=[puff(K, soft(3, 18, 102, 78, 9), ["3,96 42,57", "105,96 66,57", "3,57 24,57 42,57", "66,57 105,57"], ), puff(O, curve("10,17 54,16 98,17 106,21 104,28 86,46 64,65 54,69 44,65 22,46 4,28 2,21", True), [bend(16, 37, 92, 37, 3)]), *snap(54, 58, 5.4)],
    camera=[tape(N, curve("8,40 -2,58 2,84 12,96"), 5), puff(O, soft(33, 9, 44, 26, 9), [bend(54, 8, 54, 30, 0)], up=12), puff(C, soft(12, 16, 17, 16, 5), up=9), puff(M, soft(2, 24, 104, 80, 15), ["2,46 106,46", "2,66 106,66", "2,86 106,86"]), puff(O, disc(54, 65, 33, n=72), [[at(54, 65, 20, a), at(54, 65, 34, a)] for a in range(18, 360, 45)], holes=[disc(54, 65, 18, n=48)]), *_lens(54, 65, 19), *snap(92, 36, 4)],
    weather=[puff(Y, disc(70, 40, 37, n=90), [[at(70, 40, 20, a), at(70, 40, 38, a)] for a in range(0, 360, 36)]), puff(O, disc(70, 40, 21, n=60), up=15), *[puff(K, rain(x, y, 6.8), up=9, gather=.5) for x, y in ((25, 98), (50, 105), (75, 98))], puff(I, curve(_cloud, True), [curve("29,45 25,62 30,81"), curve("51,28 48,55 52,82"), curve("75,49 72,64 76,82")])],
    settings=[puff(V, cog(45, 45, 45, 8), [[at(45, 45, 25, a), at(45, 45, 36, a)] for a in range(23, 383, 45)] + [ring(45, 45, 25)], holes=[disc(45, 45, 11)]), puff(I, cog(86, 86, 23, 7, .27), [ring(86, 86, 13.5)], holes=[disc(86, 86, 7.5)], up=12)],
    travel=[puff(K, curve("42,22 40,6 54,0 68,6 66,22"), w=8, up=8), *[puff(K, soft(x, 58, 16, 38, 7), [bend(x, 76, x + 16, 76, 2)], up=10) for x in (3, 89)], puff(O, soft(13, 11, 82, 95, 27), [bend(14, 33, 94, 33, 5), bend(13, 48, 95, 48, 5)]), puff(K, soft(22, 57, 64, 42, 13), [bend(22, 82, 86, 82, 3)]), *zipper(bend(27, 68, 81, 68, 2.5), pull=(78, 70, 0)), *[q for x in (36, 72) for q in (tape(N, [(x, 18), (x, 54)], 5),)]],
    music=[puff(V, "33,24 33,86", w=11, up=9), puff(V, "100,13 100,77", w=11, up=9), puff(V, curve([(27.5, 21), (105.5, 4)], n=2) + curve([(105.5, 27), (27.5, 44)], n=2), [[(47, 16), (47, 40)], [(66, 12), (66, 36)], [(86, 8), (86, 32)]]), *[puff(Y, turned(disc(x, y, 23, 17), -18, x, y)) for x, y in ((21, 88), (88, 80))]],
    coffee=[puff(Y, curve("74,44 95,40 104,57 97,75 72,82"), w=13, up=10), puff(M, mir("37,30 37,54 34,80 29,97", 45, 7), [arc(45, 49, 38, 180, 0, 30, 8), arc(45, 67, 37, 180, 0, 30, 8), arc(45, 84, 34, 180, 0, 30, 8)]), puff(C, disc(45, 30, 40, 13, n=72), holes=[disc(45, 30, 29, 6.6)], up=8), hard("#4A2A22", disc(45, 30.5, 30, 7.2)), *[puff(I, steam(x, 15, 25), w=7.6, up=7, gather=.4) for x in (34, 56)]],
    home=[puff(O, soft(76, 6, 17, 40, 4), [bend(76, 21, 93, 21, 1.5)], up=10), puff(C, soft(13, 46, 82, 61, 8), [bend(13, 86, 95, 86, 2)]), puff(K, "50,1 58,1 109,52 107,62 99,67 9,67 1,62 -1,52", [curve("51,4 42,34 34,70"), curve("57,4 66,34 74,70")]), puff(O, arc(36, 84, 13, 180, 360) + [(49, 104), (47, 107), (25, 107), (23, 104)], up=8), *zipper([(36, 75), (36, 104)], w=5.4), puff(Y, soft(60, 75, 25, 21, 5), ["72.5,74 72.5,97"], up=8)],
    pets=[*[puff(O, _ear(f)) for f in (lambda x: x, two)], *[puff(V, [(f(x), y) for x, y in curve([(22, 38), (19, 25), (21, 16), (30, 21), (38, 28)], n=6)], up=6) for f in (lambda x: x, two)], puff(O, curve("54,20 80,25 98,44 101,66 90,88 70,99 54,101 38,99 18,88 7,66 10,44 28,25", True), [curve("54,20 54,30 54,42"), curve("37,22 41,32 42,42"), curve("71,22 67,32 66,42"), curve("8,72 20,70 30,73"), curve("100,72 88,70 78,73")], up=24), *[hard(N, disc(x, 58, 6.4, 7.6)) for x in (33, 75)], *[hard(C, disc(x, 55, 1.9)) for x in (31, 73)], *[cord(N, [(54 + q * 22, 81 + u), (54 + q * 48, 77 + 2.4 * u)], 1.8) for q in (-1, 1) for u in (0, 4)], *[puff(C, disc(x, 81, 12.4, 10), up=12) for x in (44, 64)], puff(V, curve("46,68 62,68 59,75 54,77.5 49,75", True), up=6, gather=.3)],
    sleep=[puff(K, soft(1, 68, 106, 39, 15), [curve("28,66 25,87 28,109"), curve("54,66 54,87 54,109"), curve("80,66 83,87 80,109")]), puff(Y, arc(54, 41, 42, 20.4, 280.3, 60) + arc(68, 33, 34, 221.7, 78.9, 44)[1:-1], [[at(54, 41, 44, a), at(68, 33, 32, a + b)] for a, b in ((108, 3), (150, 0), (192, -3))])],
    photos=[puff(I, soft(12, 18, 84, 72, 4), up=8), puff(Y, disc(74, 39, 10.5), up=9), puff(K, curve("6,92 22,64 36,48 52,66 74,92", n=6), up=12), puff(M, curve("26,94 50,76 70,60 88,72 104,94", n=6), up=12), puff(O, soft(3, 9, 102, 90, 12), ["2,8 20,26", "106,8 88,26", "2,100 20,82", "106,100 88,82"], holes=[soft(19, 25, 70, 58, 5)])],
    maps=[puff(I, "3,34 37,22 71,34 105,22 105,92 71,104 37,92 3,104", ["37,20 37,94", "71,32 71,106"]), puff(M, curve("8,68 22,60 32,70 31,88 8,97", True), up=7), puff(Y, curve("76,88 88,76 101,74 101,87 80,97", True), up=7), puff(O, [at(56, 30, 27, a) for a in np.linspace(155, 385, 30)] + [(58, 82), (54, 82)], [curve("38,46 47,60 55,82"), curve("74,46 65,60 57,82")]), hard(C, disc(56, 30, 10.5))],
    calendar=[puff(C, soft(5, 14, 98, 92, 10), ["5,74 103,74"]), puff(V, soft(3, 12, 102, 31, 10), ["37,10 37,44", "71,10 71,44"]), *[puff(O, [(x, 23), (x, 3)], w=9, up=8, gather=.4) for x in (22, 86)], tape(V, [(37, 63), (46, 55), (46, 95)], 9), tape(V, [(60, 55.5), (81, 55.5), (68, 95)], 9)],
    clock=[*[puff(K, [(x, 84), (x - q, 101)], w=11, up=9) for x, q in ((28, 8), (80, -8))], *[puff(Y, turned(arc(x, 26, 20, 180, 360) + [(x + 18, 32), (x - 18, 32)], q, x, 28), [turned([(x, 4), (x, 34)], q, x, 28)]) for x, q in ((24, -38), (84, 38))], puff(O, "54,13 54,4", w=9, up=8), puff(K, disc(54, 58, 44, n=72), [[at(54, 58, 27, a), at(54, 58, 46, a)] for a in range(22, 382, 45)], holes=[disc(54, 58, 28, n=48)]), puff(C, disc(54, 58, 30), up=8), *[hard(N, disc(*at(54, 58, 23, a), 2.2)) for a in range(0, 360, 90)], tape(N, "54,58 54,41", 5), tape(O, "54,58 66,65", 5.6), hard(N, disc(54, 58, 4))],
    video=[puff("#46527F", soft(4, 40, 100, 64, 9), ["4,61 104,61", "4,82 104,82"]), *all_turned([puff((Y, "#46527F")[i % 2], [(3 + 20.4 * i, 17), (23.4 + 20.4 * i, 17), (23.4 + 20.4 * i, 36), (3 + 20.4 * i, 36)], up=12) for i in range(5)], -13, 6, 36), *[puff((Y, "#46527F")[i % 2], [(4 + 20 * i, 38), (24 + 20 * i, 38), (24 + 20 * i, 55), (4 + 20 * i, 55)], up=12) for i in range(5)], *snap(11, 36, 4.6), puff(O, curve("45,64 47,63 67,77 67,81 47,95 45,94", True, 4), up=9)],
    browser=[puff(O, curve("36,103 38,96 54,93 70,96 72,103 54,106", True), up=9), puff(O, "54,86 54,97", w=9), puff(O, arc(52, 48, 45, -62, 118, 40), w=9, up=8), puff(K, disc(50, 46, 40, n=72), [curve("36,8 18,28 15,52 26,80"), curve("50,5 47,28 47,58 50,87"), curve("66,9 78,30 80,54 70,81")]), puff(M, curve("20,24 34,16 45,22 42,34 32,38 34,50 26,56 16,44 14,33", True), up=7), puff(M, curve("58,16 74,20 84,36 80,44 68,38 60,30", True), up=7), puff(M, curve("50,48 66,48 72,58 62,74 54,78 50,64", True), up=7)],
    files=[puff("#E39A12", curve("6,92 6,20 9,14 34,13 42,17 47,26 97,26 102,31 102,92", n=3)), puff(C, turned(soft(17, 18, 74, 60, 4), -3), up=8), *[tape("#B9A98C", turned([(27, y), (l, y)], -3), 3) for y, l in ((29, 72), (38, 80))], puff(Y, soft(1, 45, 106, 57, 10), ["1,74 107,74"]), *zipper("16,58 92,58", pull=(86, 60, 0))],
    store=[puff(K, soft(10, 40, 88, 65, 6), ["10,86 98,86"]), puff(I, soft(18, 54, 40, 27, 4), ["38,53 38,82"], up=8), puff(O, soft(66, 54, 23, 51, 5), up=9), *snap(71, 81, 2.4), *[puff((O, C)[i % 2], [(16 + 15.2 * i, 5), (31.2 + 15.2 * i, 5), (44.4 + 21.2 * i - 21.2, 40)] + arc(12 + 21.2 * i, 40, 10.8, 0, 180, 14), up=13) for i in range(5)]],
    notes=[puff(C, soft(8, 14, 76, 91, 8), ["8,54 84,54", "8,80 84,80"]), puff(V, soft(6, 10, 80, 22, 8), ["32,8 32,33", "59,8 59,33"]), *[tape("#8FA0C4", [(18, y), (l, y)], 3.4) for y, l in ((43, 70), (67, 50), (92, 42))], *all_turned([puff(O, soft(68, 6, 18, 15, 5), up=9), puff("steel", soft(68, 18, 18, 8, 2), up=5, gather=.2), puff(Y, box(68, 25, 18, 52), ["74,24 74,78", "80,24 80,78"], up=9), puff(C, "68,76 86,76 77,97", up=8), hard(N, "73.6,89 80.4,89 77,97")], 32, 77, 60)],
    calculator=[puff(M, soft(12, 2, 84, 104, 14), ["12,36 96,36"]), puff(I, soft(21, 10, 66, 20, 5), up=8), *[puff(O if i == 2 and j == 2 else (Y if i == 2 else C), soft(20 + 24 * i, 42 + 20 * j, 20, 16, 6), up=9) for i in range(3) for j in range(3)]],
    games=[puff(V, curve("22,26 40,29 54,31 68,29 86,26 101,42 108,74 98,90 84,82 72,69 54,67 36,69 24,82 10,90 0,74 7,42", True), [curve("2,60 18,60 34,72"), curve("106,60 90,60 74,72"), "54,28 54,68"]), puff(C, "19,47 41,47", w=9, up=8), puff(C, "30,36 30,58", w=9, up=8), *[puff(c, disc(x, y, 5.8), up=8, gather=.4) for x, y, c in ((78, 37, Y), (89, 47, O), (67, 47, I), (78, 57, M))]],
    health=[puff(O, curve("54,24 66,8 86,6 102,20 103,44 84,74 54,103 24,74 5,44 6,20 22,6 42,8", True, 8), [curve("30,5 24,28 32,56 50,102"), curve("78,5 84,28 76,56 58,102")]), tape(C, "8,50 34,50 43,33 54,67 64,50 100,50", 6.4)],
    contacts=_bust(54, 34, 1.12, K, O, skin="#C98F62"),
    wallet=[puff(I, turned(soft(20, 10, 66, 44, 4), -7, 54, 40), up=9), puff(Y, turned(disc(54, 28, 9), -7, 54, 40), up=6), puff(M, soft(3, 28, 102, 74, 12), ["3,53 78,53", "3,78 78,78"]), puff(O, soft(68, 49, 40, 31, 11), up=11), *snap(82, 64.5, 5.4)],
    bank=[puff(V, [(54, 2), (107, 32), (107, 40), (1, 40), (1, 32)], ["36,8 36,42", "72,8 72,42"], up=15), *[puff(C, [(x, 45), (x, 82)], w=13, up=12) for x in (15, 41, 67, 93)], puff(Y, soft(5, 82, 98, 12, 5), up=9), puff(V, soft(0, 92, 108, 14, 6), up=10)],
    shopping=[puff(O, curve("30,44 30,20 40,6 54,2 68,6 78,20 78,44"), w=8, up=8), puff(Y, curve("10,36 54,33 98,36 103,68 105,98 100,105 54,107 8,105 3,98 5,68", True), [curve("30,33 28,68 26,108"), curve("78,33 80,68 82,108")]), puff(V, soft(34, 58, 40, 36, 9), ["33,70 75,70"], up=12), *[tape(V, [(x, 38), (x, 50)], 9) for x in (30, 78)]],
    food=[*[puff(N, curve([(54 + d * 42, 52), (54 + d * 58, 51), (54 + d * 58, 70), (54 + d * 42, 69)]), w=9, up=8) for d in (-1, 1)], puff(O, mir("44,38 44,70 44,92 40,102", 54, 5), [curve("27,38 27,76 30,108"), "54,38 54,110", curve("81,38 81,76 78,108")]), puff(I, curve("5,38 14,26 34,19 54,17 74,19 94,26 103,38", n=8) + arc(54, 38, 49, 0, 180, 30, 5)), puff(N, "54,16 54,9", w=8, up=6), puff(N, soft(40, 1, 28, 11, 5), up=9)],
    flights=all_turned([puff(O, "50,40 3,64 2,75 50,66 58,66 106,75 105,64 58,40", ["22,52 24,74", "38,44 40,70", "86,52 84,74", "70,44 68,70"]), puff(O, "49,88 32,100 33,108 54,103 75,108 76,100 59,88", ["44,90 44,108", "64,90 64,108"], up=10), puff(I, curve("54,0 63,12 65,40 61,80 56,107 52,107 47,80 43,40 45,12", True), ["40,38 68,38", "42,62 66,62", "44,84 64,84"]), hard(N, curve("47,19 54,13 61,19 60,26 48,26", True))], 38),
    car=[puff(Y, curve("17,54 28,26 42,14 70,14 84,26 95,54", n=6)), puff(I, curve("28,48 36,29 45,22 52,22 52,48", n=3), up=8), puff(I, curve("58,48 58,22 68,22 77,29 85,48", n=3), up=8), puff(Y, curve("3,58 12,46 32,44 80,44 100,50 107,62 105,78 92,84 14,84 2,76", True), ["55,42 55,86", "3,66 107,66"]), hard(C, disc(102, 60, 4.6)), *[q for x in (27, 82) for q in (puff(N, disc(x, 83, 17), up=12), puff(C, disc(x, 83, 7), up=7))]],
    train=[*[puff(C, disc(x, y, a), up=11) for x, y, a in ((44, 6, 11), (25, 10, 9))], puff(N, "14,24 34,24 31,46 17,46", up=11), puff(M, soft(4, 40, 70, 38, 16), ["21,38 21,80", "37,38 37,80", "53,38 53,80"]), puff(Y, disc(47, 40, 9, 8), up=8), puff(O, soft(62, 24, 41, 56, 5), ["62,62 103,62"]), puff(I, soft(71, 34, 23, 20, 4), up=8), puff(N, soft(56, 14, 53, 13, 6), up=9), puff(O, soft(2, 74, 104, 13, 6), up=9), *[q for x, y, a in ((20, 93, 14), (50, 93, 14), (85, 90, 18)) for q in (puff(N, disc(x, y, a), up=11), puff(Y, disc(x, y, a * .42), up=6))]],
    fitness=all_turned([puff("steel", "20,54 88,54", w=11, up=9, gather=.3), *[q for d in (-1, 1) for q in (puff(Y, soft(54 + d * 45 - 8, 34, 16, 40, 6), [[(54 + d * 45 - 9, 54), (54 + d * 45 + 9, 54)]], up=11), puff(V, soft(54 + d * 29 - 10, 20, 20, 68, 8), [[(54 + d * 29 - 11, y), (54 + d * 29 + 11, y)] for y in (42, 66)]))]], -32),
    news=all_turned([puff(K, soft(20, 10, 82, 94, 7), up=12), puff(C, soft(8, 5, 84, 98, 7), ["8,31 92,31"]), tape(N, "18,18 82,18", 9), puff(O, soft(16, 38, 36, 32, 5), ["34,37 34,71"], up=10), *[tape("#7484AA", q, 4) for q in ("60,42 82,42", "60,53 82,53", "60,64 82,64", "18,80 82,80", "18,91 66,91")]], -9),
    books=[puff(M, soft(3, 14, 30, 90, 7), ["3,33 33,33", "3,80 33,80"]), puff(O, soft(34, 4, 29, 100, 7), ["34,24 63,24", "34,43 63,43", "34,86 63,86"]), *all_turned([puff(V, soft(66, 13, 28, 91, 7), ["66,33 94,33", "66,80 94,80"]), puff(Y, soft(72, 47, 16, 20, 4), up=7)], -11, 94, 104), puff(Y, soft(10, 47, 16, 20, 4), up=7), puff(C, soft(41, 54, 15, 22, 4), up=7)],
    recorder=[puff(I, soft(2, 5, 104, 98, 14), ["2,72 106,72"]), tape("#5A3A33", "18,19 86,30", 3), *[q for x, a, h in ((34, 30, 27), (82, 18, 17)) for q in (hard("#5A3A33", disc(x, 39, h, n=60)), puff(V, disc(x, 39, 16.5), [[at(x, 39, 4, b), at(x, 39, 18, b)] for b in (a - 120, a, a + 120)], up=12), hard("steel", disc(x, 39, 4)))], *[puff(c, soft(11 + 17 * i, 80, 14, 15, 4), up=9) for i, c in enumerate((O, C, C))], puff(Y, soft(66, 79, 31, 17, 4), up=7), tape(N, "78,94 86,83", 2.4)],
    podcasts=[puff(V, curve("26,102 30,95 54,92 78,95 82,102 54,106", True), up=10), puff(N, "54,78 54,96", w=9, up=8), puff(N, curve("20,42 24,64 38,77 54,80 70,77 84,64 88,42"), w=8, up=8), puff(V, soft(32, 1, 44, 68, 21), ["32,20 76,20", "32,35 76,35"]), puff(Y, soft(31, 45, 46, 11, 4), up=8)],
    radio=[hard("steel", "78,34 100,3", 4), hard(O, disc(100, 4, 4.8)), puff(K, curve("20,34 22,17 38,13 56,13 72,17 74,34"), w=9, up=8), puff(O, soft(2, 28, 104, 74, 15), ["66,54 106,54", "66,28 66,102"]), puff(C, disc(35, 65, 26), [ring(35, 65, 15)], up=14), puff(Y, soft(72, 36, 28, 13, 4), up=6), tape(N, "90,37 90,48", 2.6), puff(K, disc(86, 77, 13.5), [ring(86, 77, 8)], up=11), tape(C, "86,77 91,69", 3)],
    tv=[*[hard(N, [(54, 26), (x, 4)], 4) for x in (32, 78)], *[hard(O, disc(x, 5, 4.6)) for x in (32, 78)], *[puff(Y, [(x, 86), (x - q, 104)], w=9, up=8) for x, q in ((26, 7), (82, -7))], puff(I, soft(12, 32, 62, 50, 8), up=12), puff(Y, disc(60, 46, 7), up=7), puff(K, curve("8,86 24,66 40,58 56,70 78,86", n=6), up=10), puff(M, soft(2, 20, 104, 74, 15), ["1,19 16,36", "2,94 16,78", "79,19 79,95"], holes=[soft(14, 33, 58, 47, 9)]), *[puff(O, disc(92, y, 6), up=8, gather=.4) for y in (43, 62)]],
    translate=[puff(K, curve("34,2 60,5 70,24 64,44 44,52 28,51 13,65 16,48 2,38 1,18 14,6", True)), *[tape(C, q, 6) for q in ("20,42 34,12", "34,12 48,42", "26,32 42,32")], puff(O, curve("72,42 98,46 108,62 104,82 92,90 97,107 78,95 58,94 42,83 39,62 50,47", True)), *[tape(C, q, 5) for q in ("73,49 73,54", "55,60 92,60", curve("83,61 76,74 57,86"), curve("64,61 71,74 90,86"))]],
    school=[puff(K, curve("26,48 26,78 38,89 54,92 70,89 82,78 82,48", n=6), [curve("40,48 41,70 42,94"), curve("68,48 67,70 66,94")]), puff(K, "54,12 58,13 107,38 107,43 58,69 50,69 1,43 1,38 50,13", ["54,12 54,40", "54,40 54,70", "0,40 54,40", "54,40 108,40"], up=12), cord(Y, curve("54,40 80,44 95,52 95,76"), 4.4), puff(Y, disc(54, 40, 5.4, 4.4), up=6), puff(Y, curve("91,74 99,74 104,97 95,100 86,97", True), ["93,80 91,100", "97,80 99,100"], up=9)],
    drawing=[puff(C, curve("50,12 82,18 103,40 101,70 83,80 68,79 62,88 66,100 48,106 18,95 2,70 4,38 22,18", True), holes=[disc(80, 62, 8)]), *[puff(c, disc(x, y, a, a * .88), up=9, gather=.6) for x, y, a, c in ((26, 42, 11, O), (50, 30, 11, Y), (21, 67, 10.5, K), (41, 84, 10.5, M))], puff(O, "66,70 102,12", w=9, up=8), puff("steel", "61,78 67,68.5", w=10, up=7, gather=.3), puff(V, turned(curve("54,98 47,84 50,74 58,74 61,84", True), 32, 54, 75), up=9)],
    recipes=[puff(C, curve("22,74 18,60 4,48 5,28 20,18 34,20 40,6 54,1 68,6 74,20 88,18 103,28 104,48 90,60 86,74 54,78", True), [curve("30,19 34,46 33,78"), curve("46,4 47,40 46,78"), curve("62,4 61,40 62,78"), curve("78,19 74,46 75,78")]), puff(O, curve("18,74 54,79 90,74 89,99 54,105 19,99", True), [bend(17, 88, 91, 88, 4)], up=13)],
    tickets=[puff(V, turned(_ticket(4, 16, 92, 44), -16, 50, 40), [turned("70,14 70,62", -16, 50, 40)]), puff(Y, turned(_ticket(10, 52, 94, 46), 8, 57, 74), [turned("80,50 80,100", 8, 57, 74)]), puff(O, turned(disc(45, 75, 11), 8, 57, 74), up=9)],
    flashlight=all_turned([cord(O, curve("6,54 -8,46 -14,56 -6,66 6,60"), 4), puff(Y, soft(3, 40, 62, 28, 9), ["20,38 20,70", "36,38 36,70", "52,38 52,70"]), puff(N, soft(42, 34, 13, 9, 4), up=7), puff(Y, curve("62,41 72,36 84,25 90,25 90,83 84,83 72,72 62,67", n=4)), puff(N, soft(87, 21, 11, 66, 5), up=10), puff(I, curve("97,25 104,34 107,54 104,74 97,83", n=6), up=10), *[puff(O, q, w=8, up=8) for q in ("114,54 130,54", "111,33 125,24", "111,75 125,84")]], -35),
    compass=[puff(O, ring(54, 9, 9), w=6.5, up=7), puff(M, disc(54, 61, 46, n=72), [[at(54, 61, 31, a), at(54, 61, 48, a)] for a in range(0, 360, 45)], holes=[disc(54, 61, 32, n=48)]), puff(C, disc(54, 61, 33), up=9), *[tape(N, [at(54, 61, 28, a), at(54, 61, 23, a)], 3.4) for a in range(0, 360, 90)], puff(O, turned("54,35 63,61 45,61", 38, 54, 61), up=8, gather=.5), puff(K, turned("54,87 63,61 45,61", 38, 54, 61), up=8, gather=.5), *snap(54, 61, 4)],
    scanner=[puff(C, soft(19, 15, 70, 78, 7), ["19,37 89,37", "19,71 89,71"]), *[tape("#7484AA", q, 4) for q in ("30,27 66,27", "30,82 78,82")], *[puff(K, [(54 + a * 48, 54 + b * 26), (54 + a * 48, 54 + b * 43)] + [(54 + a * 43, 54 + b * 48), (54 + a * 26, 54 + b * 48)], w=11, up=9) for a in (-1, 1) for b in (-1, 1)], puff(O, "5,54 103,54", w=11, up=9)],
    passwords=all_turned([puff(Y, soft(46, 50, 16, 62, 6), ["45,74 63,74", "45,94 63,94"], up=11), puff(Y, soft(59, 84, 17, 10, 4), up=9), puff(Y, soft(59, 99, 13, 10, 4), up=9), puff(Y, disc(54, 30, 29, n=60), [[at(54, 30, 12, a), at(54, 30, 31, a)] for a in range(0, 360, 60)], holes=[disc(54, 30, 13)]), cord(V, curve("54,22 44,4 26,-6 14,2 10,16"), 4.4), *toggle(9, 24, 10, V, 1.35)], -42),
    security=[puff(Y, curve("30,54 30,26 40,10 54,6 68,10 78,26 78,54"), w=14, up=11), puff(K, soft(7, 46, 94, 60, 15), ["30,45 30,107", "78,45 78,107"]), puff(Y, soft(41, 57, 26, 38, 11), up=9), hard(N, disc(54, 70, 5.4)), hard(N, "52,70 56,70 58.4,86 49.6,86")],
    assistant=[puff(V, curve("36,92 36,100 28,107 80,107 72,100 72,92", n=5), up=9), puff(V, arc(98, 62, 13, -120, 140, 24), w=8, up=8), puff(V, curve("0,46 8,42 20,51 38,58 62,55 86,56 96,64 92,80 76,92 54,95 32,91 14,74 4,58", True), [curve("30,54 32,72 40,94"), curve("52,54 54,74 55,97"), curve("74,54 76,72 69,95")]), puff(O, curve("4,46 -12,31 -9,11 8,-12 13,4 26,14 24,34 14,46", True), up=15), puff(Y, curve("6,43 -3,31 6,12 16,28 12,42", True), up=9)],
    search=[puff(K, "76,76 98,98", w=20, up=13), *[tape(N, [(83 + d + 7.6, 83 + d - 7.6), (83 + d - 7.6, 83 + d + 7.6)], 1.4) for d in (0, 9)], puff(I, disc(43, 43, 32), up=11), puff(O, disc(43, 43, 42, n=72), [[at(43, 43, 27, a), at(43, 43, 44, a)] for a in range(0, 360, 45)], holes=[disc(43, 43, 28, n=48)])],
    downloads=[puff(M, arc(54, 66, 46, 180, 360, 30, 12), w=8, up=8), puff("#33401A", disc(54, 67, 42, 9), up=4), puff(K, "41,2 67,2 67,38 87,38 54,76 21,38 41,38", ["40,21 68,21"]), puff(M, arc(54, 68, 46, 0, 180, 30, 11)[::-1] + [(97, 88), (90, 101), (72, 107), (36, 107), (18, 101), (11, 88)], [curve("31,76 33,92 38,109"), curve("54,78 54,109"), curve("77,76 75,92 70,109")]), puff(M, arc(54, 67, 46, 0, 180, 30, 11), w=8, up=8)],
    cloud=[puff(K, [((x - 54) * .74 + 70, (y - 54) * .74 + 26) for x, y in curve(_cloud, True)], [[((x - 54) * .74 + 70, (y - 54) * .74 + 26) for x, y in curve(q)] for q in ("51,28 48,55 52,82", "75,49 72,64 76,82")]), puff(I, [((x - 54) * .92 + 47, (y - 54) * .92 + 69) for x, y in curve(_cloud, True)], [[((x - 54) * .92 + 47, (y - 54) * .92 + 69) for x, y in curve(q)] for q in ("29,45 25,62 30,81", "51,28 48,55 52,82", "75,49 72,64 76,82")])],
    people=[*_bust(76, 30, .86, M, Y, False, skin="#A46A42"), *_bust(36, 42, .92, O, K)],
    plants=[*[_leaf(54, 68, l, w, a, c) for l, w, a, c in ((46, 10, -74, M), (46, 10, 74, M), (56, 11.5, -44, "#8FA63C"), (56, 11.5, 44, "#8FA63C"), (64, 13, 0, M), (46, 10, -20, "#8FA63C"), (46, 10, 20, "#8FA63C"))], puff(O, mir("30,70 27,90 22,103", 54, 4), [arc(54, 88, 28, 180, 0, 20, 5)]), puff(O, curve("21,63 54,67 87,63 86,76 54,81 22,76", True), up=11)],
    calm=[puff(M, disc(54, 88, 53, 17), ["54,88 2,92", "54,88 30,106", "54,88 80,106", "54,88 106,92"]), *[_leaf(54, 86, l, w, a, c) for l, w, a, c in ((50, 11, -78, V), (50, 11, 78, V), (60, 13, -50, V), (60, 13, 50, V), (68, 14, -22, V), (68, 14, 22, V), (44, 11, -66, I), (44, 11, 66, I), (52, 13, -35, I), (52, 13, 35, I), (56, 14, 0, I))], puff(Y, disc(54, 86, 11, 7), up=8)],
    sports=[*[puff(K, curve([(54 + d * 32, 18), (54 + d * 50, 16), (54 + d * 50, 36), (54 + d * 28, 50)]), w=9, up=8) for d in (-1, 1)], puff(Y, "46,64 62,64 60,86 48,86", up=9), puff(K, curve("28,104 31,88 54,84 77,88 80,104 54,107", True), [bend(28, 95, 80, 95, 2)], up=11), puff(Y, mir("36,8 35,34 24,58 13,68", 54, 4), [arc(54, 25, 36, 180, 0, 24, 5), arc(54, 44, 32, 180, 0, 24, 5)]), puff(Y, disc(54, 9, 38, 8), up=8), puff("#A86E08", disc(54, 8.6, 29, 4), up=3, gather=.3)],
    work=[puff(O, curve("36,30 37,12 46,8 62,8 71,12 72,30"), w=9, up=8), puff(V, soft(2, 26, 104, 78, 13), ["2,78 106,78"]), puff(V, curve("2,34 10,26 98,26 106,34 105,56 98,62 10,62 3,56", n=3), ["36,25 36,63", "72,25 72,63"]), puff(O, soft(43, 47, 22, 27, 7), up=9), *snap(54, 64, 4.4)],
    gifts=[puff(K, soft(11, 46, 86, 60, 8), ["11,78 97,78"]), puff(Y, box(45, 46, 18, 60), up=9), puff(K, soft(4, 32, 100, 22, 7), ["30,30 30,56", "78,30 78,56"]), puff(Y, box(44, 32, 20, 22), up=9), *[puff(Y, [(54 + d * a, b) for a, b in curve("0,30 10,11 29,0 45,10 40,26 19,34", True)], [[(54 + d * a, b) for a, b in curve("6,25 20,18 30,17")]]) for d in (-1, 1)], puff(O, disc(54, 27, 9.4), up=9)],
    tasks=all_turned([puff(O, soft(10, 10, 88, 96, 11), up=14), puff(C, soft(19, 21, 70, 77, 5), ["19,47 89,47", "19,72 89,72"], up=12), puff(K, soft(35, 3, 38, 20, 7), up=10), *snap(54, 13, 4), *[tape("#6E9A1E", [(25, y), (31, y + 6), (41, y - 7)], 5.4) for y in (35, 60)], puff(Y, soft(26, 78, 14, 13, 4), up=6), *[tape("#7484AA", [(50, y), (80, y)], 5) for y in (35, 60, 85)]], -7),
    meetings=[*_bust(20, 32, .64, O, Y, False, 84, "#9A623C"), *_bust(88, 32, .64, M, O, False, 84, "#D9A67A"), *_bust(54, 24, .72, K, C, False, 84), puff(N, soft(44, 84, 20, 23, 6), up=9), puff(Y, disc(54, 81, 54, 17, n=72), up=13), puff(C, "26,75 50,73 54,84 28,86", up=5, gather=.4), tape("#7484AA", "33,78 46,77", 1.8), tape("#7484AA", "34,82 48,81", 1.8), puff(O, soft(76, 69, 13, 14, 4), up=8, gather=.4), hard("#4A2A22", disc(82.5, 70.6, 4.8, 1.9))],
)
STYLE = dict(name="Puffer", has=tuple(THINGS), draw=draw, halo=.95)

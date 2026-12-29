"""Shell and Lacquer: every app is a solid thing of deep lacquer, and its large faces are pieces of real shell, cut to fit and polished level with it. Made after the craft of shell inlay in lacquer.
The pieces are few and large, cut a little unevenly, with a hair of dark lacquer between them; the grain runs another way in each. The shell belongs to the thing: dark abalone, warm cream, or cool pearl, and pink for a few. One light from the upper left goes through all of them.
Lacquer comes in deep colors and shines like a mirror: a narrow, hard streak of light, full color right beside it. Its edge is lit toward the light and stays dark at the lower right.
  python3 -W ignore tools/styles/try.py shells <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, arc, soft
from stoneware import _swell, box, cog, mir, rain, ring

F = np.float32
# each lacquer: in the shade, its full color, and at its thin edge
LACQUER = dict(ink="#202B49 #2C3961 #A9B9DC", cocoa="#140702 #3A1A0A #C48A58", black="#030305 #131218 #A3AEC0", oxblood="#210306 #760F18 #F0705F", green="#02160F #0B4C39 #62CDA4", night="#040926 #172E80 #84A2FF", brown="#170803 #5C2C10 #E09C5C")
# the shimmer, once round: how it looks where the light comes back, and beside it
PALE = "#FFFBF0 #F8DCDC #DDD2F0 #B4D6F6 #AEE6E2 #DDF0DC".split(); DEEP = "#A9A7AE #BC6A88 #7566B4 #2474B8 #15868A #5E9A84".split()
PEARL = (PALE, DEEP)
# abalone, the dark one: green, turquoise, violet blue, and rose only where the light turns
ABALONE = ("#D5F0DC #EFB4C2 #93A0EC #58B2EC #55D8D0 #86DFA6".split(), "#1E6654 #82406C #2A2C88 #0A4488 #035C68 #08583E".split())
# the shell of large, warm snails: cream, honey, a little copper, and sage where it turns away
CREAM = ("#FFFBEE #FFEBBE #FFD9B4 #F6E0D6 #DDEBDD #FFF5D6".split(), "#DDB878 #DB9C3C #CC7E58 #B98E8C #86AE9E #DCBE7C".split())
KIND = dict(camera="abalone", weather="abalone", photos="abalone", games="abalone", pets="abalone", coffee="cream", music="cream", home="cream", phone="pearl", messages="pearl", calendar="pearl", clock="pearl")
LEFT = np.array([-.52, -.60, .61], F)


def body(c, poly, up=8., holes=(), w=0, inlay=(), marks=()):
    """One lacquered piece. up: how high its rounded body rises; w: a rod along a path, so wide; inlay: the shell in it; marks: fine lines cut into it and filled with lacquer, (path, width)."""
    return dict(c=c, q=P(poly), up=up, holes=[P(h) for h in holes], w=w, inlay=list(inlay), marks=[(P(a), b) for a, b in marks])
def face(d=4.5, cuts=(), turn=0., hue=None, dim=0., kind=None): return dict(kind=kind, q=None, d=d, holes=[], w=0, cuts=[P(a) for a in cuts], turn=turn, hue=hue, dim=dim)                          # the whole face in shell, d inside the edge, cut along these lines
def shell(poly, cuts=(), holes=(), w=0, turn=0., hue=None, dim=0., kind=None): return dict(kind=kind, q=P(poly), d=1.3, holes=[P(h) for h in holes], w=w, cuts=[P(a) for a in cuts], turn=turn, hue=hue, dim=dim)


def _set(s, f, k): return dict(s, q=f(s["q"]) if s["q"] else None, d=s["d"] * k, w=s["w"] * k, holes=[f(h) for h in s["holes"]], cuts=[f(a) for a in s["cuts"]])
def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), up=s["up"] * k, w=s["w"] * k, holes=[f(h) for h in s["holes"]], inlay=[_set(i, f, k) for i in s["inlay"]], marks=[(f(a), b * k) for a, b in s["marks"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    q = np.array([(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- shell
def pieces(m):
    """Every piece its own number, from a mask whose joints are empty."""
    n = 3; h, w = m.shape; im = Image.fromarray((m * 255).astype(np.uint8)).resize((w // n, h // n), Image.BOX).point(lambda v: 255 if v > 130 else 0); L = np.asarray(im).copy(); i = 0
    while (L == 255).any() and i < 60:
        i += 1; y, x = np.argwhere(L == 255)[0]; g = Image.fromarray(L).copy(); ImageDraw.floodfill(g, (int(x), int(y)), i); L = np.asarray(g).copy()
    L = np.where(L == 255, 0, L)
    for _ in range(4):                                                                                                      # out to the joints
        p = np.pad(L, 1); L = np.where(L == 0, np.maximum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]), L)
    return np.asarray(Image.fromarray(L).resize((w, h), Image.NEAREST)), i


def shimmer(p, c):
    p = np.mod(p, 1) * 6; i = np.floor(p).astype(int) % 6; f = (p - np.floor(p))[..., None]; C = np.stack([lin(v) for v in c]).astype(F); f = f * f * (3 - 2 * f); return C[i] * (1 - f) + C[(i + 1) % 6] * f


def nacre(t, L, n, seed, turn=0., hue=None, dim=0., kind="pearl"):
    """What the shell looks like: each piece from its own part of the shell, laid at its own angle. turn: laid further round; hue: where in the shimmer it stands, if it has to tell something; dim: turned away from the light; kind: pearl, abalone, cream, or pink, which is pearl that stays on its rose side."""
    pale, deep = dict(abalone=ABALONE, cream=CREAM).get(kind, PEARL); dark = kind == "abalone"
    r = np.random.default_rng(seed); k = t.k; X, Y = t.x, t.y; out = np.zeros(t.x.shape + (3,), F)
    for i in range(1, n + 1):
        m = L == i
        if not m.any(): continue
        ys, xs = np.nonzero(m); b = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; x, y = X[b], Y[b]; mm = m[b]; cx, cy = x[mm].mean(), y[mm].mean(); size = max(np.ptp(x), np.ptp(y))
        a = r.uniform(-.25, .25) + .5 + (seed + i) * 2.4; u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a); v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a); d = r.integers(0, 400, 2); q = lambda name: np.roll(t.n[name], (int(d[0]), int(d[1])), (0, 1))[b]
        bend = q("soft") * 1.6 + q("mid") * .10; g = v + bend + .010 * u * u * r.choice((-1, 1)); grow = g / r.uniform(19, 28) + r.uniform(0, 1)      # the way it once grew, layer by layer
        far = float(np.clip((cx + cy - 40) / 136, 0, 1)); own = r.uniform(-.13, .13); z = r.uniform(-.24, .10) - (dim[b] if np.ndim(dim) else dim); w = r.uniform(.16, .26) * max(size, 14); beam = np.exp(-((u * .8 + v * .6 - r.uniform(-.3, .2) * size) / w) ** 2); wave = np.sin(2 * math.pi * grow)
        if hue is not None: p = (hue[b] if np.ndim(hue) else hue) + 0.
        elif dark: p = .90 - .50 * far + own * .9 - turn                                                    # green toward the light, violet blue away from it
        elif kind == "cream": p = .04 + .46 * far + own * 1.1 + turn                                        # cream toward the light, honey, then a breath of copper
        elif kind == "pink": p = .02 + .30 * far + own * .6 + turn
        else: p = .10 - .60 * far + own - turn                                                              # pearl white with a breath of rose toward the light, then green, then blue
        p = p + (.10 if dark else .15 if kind == "cream" else .075) * wave + .022 * q("soft") - .0035 * (x - cx + y - cy); y_ = np.mod(g / r.uniform(2.3, 3.1) + .06 * q("mid"), 1); few = .42 if kind == "cream" else 1.; line = np.exp(-((y_ - .5) / .13) ** 2)      # the lines of growth
        back = (.52 if dark else .72 - .02 * far if kind == "cream" else .70 - .10 * far) + z + (.40 if dark else .26) * beam + (.20 if dark else .13) * np.sin(2 * math.pi * grow + 1.1) + few * (.10 if dark else .075) * (y_ - .5) - few * (.17 if dark else .13) * line - .0045 * (x - cx + y - cy) + .016 * q("fine") + .02 * q("mid")
        back = np.clip(back, 0, 1)[..., None]; col = shimmer(p, pale) * back + shimmer(p + .02, deep) * (1 - back)
        if dark: rose = (np.clip(wave - .72, 0, 1) / .28 * beam * .75)[..., None]; col = col * (1 - rose) + lin("#F2B3C0") * rose
        out[b] = np.where(mm[..., None], col + ((.05 if dark else .08) * beam * (1 + z))[..., None], out[b])
    return out


# ---- laying it
def lay(t, s, seed, kind="pearl"):
    k = t.k; m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    if m.max() < .5: return
    if not s["w"] and s["up"] > 2: m = step(.38, .62, t.blur(m, .9 * k)) * step(0, .5, m)
    ys, xs = np.nonzero(m > .5); e = round(6 * k); b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; A = m[b]
    full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - v.shape[0]), (b[1].start, t.W - b[1].start - v.shape[1]))); X, Y = t.x[b], t.y[b]
    f = _swell(A, k); u = s["up"] ** 2; z = np.sqrt(np.clip(u * (1 - np.exp(-f / u)), 0, None)); z = t.blur(full(z), .5 * k)[b] + .004 * t.n["mid"][b]
    gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + gx ** 2 + gy ** 2); N = np.stack([-gx / l, -gy / l, 1 / l], -1); edge = edt(np.pad(A > .5, 1))[1:-1, 1:-1].astype(F) / k
    down = (Y - Y[A > .5].min()) / max(float(np.ptp(Y[A > .5])), 1); dark, main, rim = (lin(v) for v in LACQUER[s["c"]].split()); side = N @ LEFT
    g = np.clip(.62 + .45 * (side - .55) - .30 * down + .03 * t.n["soft"][b], 0, 1)[..., None]; pic = dark * (1 - g) + main * g
    flat = np.hypot(N[..., 0], N[..., 1]) + 1e-4; to = -(N[..., 0] * .62 + N[..., 1] * .78) / flat; to = t.blur(full(to * A), .5 * k)[b]; thin = (step(.95, .70, edge) * step(-.45, .45, to))[..., None]; pic = pic * (1 - .92 * thin) + rim * (.92 * thin)                                # lacquer is thin at the edge, and light there
    for j, i in enumerate(s["inlay"]):
        q = step(i["d"] - .08, i["d"] + .08, edge) * (1 if i["q"] is None else (t.line(i["q"], i["w"]) if i["w"] else t.shape(i["q"], i["holes"]))[b])
        for c in i["cuts"]: q = q * (1 - t.line(c, .78)[b])
        if q.max() < .5: continue
        L, n = pieces(full(q)); col = nacre(t, L, n, seed * 31 + j * 7 + 5, i["turn"], i["hue"], i["dim"], i["kind"] or kind)[b]; into = edt(np.pad(q > .5, 1))[1:-1, 1:-1].astype(F) / k
        lit = np.exp(-(into / .42) ** 2); ey, ex = np.gradient(t.blur(full(q), .3 * k)[b]); el = np.hypot(ex, ey) + 1e-6; way = np.clip((ex * .6 + ey * .8) / el, -1, 1)
        col = col * (1 + .22 * lit * way)[..., None] * (.90 + .16 * step(.2, .95, side))[..., None]; a = q[..., None]; pic = pic * (1 - a) + col * a
    for a, w in s["marks"]: a = t.line(a, w)[b][..., None] * .92; pic = pic * (1 - a) + dark * a
    # one polish over both, a mirror: a narrow streak of the window at the upper left with a hard edge, the depth of the lacquer right beside it, and far less of the room at the lower right
    see = lambda *v: N @ (np.array(v, F) / math.sqrt(sum(a * a for a in v))); hit = see(LEFT[0], LEFT[1], LEFT[2] + 1); streak = step(.982, .987, hit); beside = step(.90, .975, hit) * (1 - streak); room = step(.988, .993, see(.50, .62, 1.05)); on = step(1.0, 1.3, edge)
    pic = pic * (1 - .45 * beside * on)[..., None]; pic = pic + np.array([1, .99, .97], F) * (.92 * streak * on)[..., None] + rim * (.30 * room * on)[..., None]
    sh = np.clip(np.roll(t.blur(m, 1.4 * k), (round(1.5 * k), round(.9 * k)), (0, 1))[b] * 1.1, 0, 1) * (1 - A); t.C[b] *= (1 - .62 * sh)[..., None]
    a = A[..., None]; t.C[b] = t.C[b] * (1 - a) + np.clip(pic, 0, 1.05) * a; t.A[b] = t.A[b] * (1 - A) + A


def build(t, S, kind="pearl"):
    for i, s in enumerate(S): lay(t, s, i + 1, kind)
    return t


@lru_cache(4)
def whole(job): t = build(Table(), fit(THINGS[job]), KIND.get(job, "pearl")); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
K_, O, G, N_, B = "black", "oxblood", "green", "night", "brown"
_cloud = "22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82"
def _at(q, k, x, y): return [((a - 54) * k + x, (b - 54) * k + y) for a, b in P(q)]
def _spokes(x, y, r0, r1, angles): return [[at(x, y, r0, a), at(x, y, r1, a)] for a in angles]
def _petal(x, y, l, w, a): return turned(curve([(x, y), (x - w, y - l * .45), (x - w * .5, y - l * .85), (x, y - l), (x + w * .5, y - l * .85), (x + w, y - l * .45)], True), a, x, y)

_ridge = curve("16,70 26,56 35,50 44,56 54,68 66,84", n=8); _ridge2 = [q for q in curve("58,72 66,62 75,57 84,59 92,65", n=8)]

THINGS = dict(
    phone=[body(O, curve("14,84 16,52 38,24 66,12 88,14 92,34 70,38 48,52 38,68 36,90", True), up=10, inlay=[face(4.6, ["10,60 50,70", "28,24 56,56", "58,6 72,44"])]), *[body(K_, turned(soft(x - 21, y - 15, 42, 30, 10), a, x, y), up=9, inlay=[face(4.8, [turned([(x, y - 20), (x, y + 20)], a, x, y)], .1)]) for x, y, a in ((85, 32, 62), (30, 88, 28))]],
    messages=[body(N_, curve("10,36 14,14 40,6 66,12 74,34 66,56 44,62 34,62 20,80 22,60 12,50", True, 8), up=9, inlay=[face(5, ["4,44 46,2", "24,70 80,20"])]), body(O, curve("36,64 42,46 70,40 98,48 104,68 96,88 88,90 92,106 74,94 52,92 40,82", True, 8), up=9, inlay=[shell(disc(x, 68, 7.4), turn=u) for x, u in ((53, 0), (71, .22), (89, .44))])],
    camera=[body(K_, soft(16, 18, 18, 14, 4), up=4), body(N_, "36,28 42,14 66,14 72,28", up=6, inlay=[face(4)]), body(N_, soft(2, 24, 104, 72, 13), up=9, inlay=[face(6, [curve("0,74 20,64 44,62"), curve("64,60 74,84 72,100"), curve("66,56 88,46 108,48"), "46,20 52,50"])]), body(K_, disc(54, 60, 31), up=9, inlay=[shell(disc(54, 60, 26), _spokes(54, 60, 10, 30, (-68, 38, 158)), [disc(54, 60, 17.5)])]), body(N_, disc(54, 60, 14.5), up=9), ],
    photos=[body(O, soft(2, 10, 104, 88, 10), up=8, holes=[]), body(K_, soft(13, 21, 82, 66, 4), up=2, inlay=[shell("16,24 92,24 92,84 16,84", [_ridge, _ridge2], [disc(72, 39, 9.8)], hue=.47), shell(disc(72, 39, 9), hue=.03, dim=-.2), shell([*_ridge, (66, 84), (16, 84)], hue=.80, dim=.36), shell([*_ridge2, (92, 84), (67, 84)], hue=.60, dim=.16)])],
    calendar=[body(G, soft(6, 12, 96, 92, 12), up=9, inlay=[shell(soft(12, 18, 84, 22, 6), ["40,10 40,44", "70,10 70,44"]), shell(curve("30,58 38,50 38,92", n=2), w=8.4, turn=.1), shell(P("54,54 80,54 64,92"), w=8.4, turn=.3)]), *[body(K_, soft(x, 2, 10, 24, 5), up=4.5) for x in (28, 70)]],
    clock=[*[body(K_, [(54 + d * 26, 88), (54 + d * 38, 104)], w=10) for d in (-1, 1)], *[body(O, turned(soft(54 - 17, -4, 34, 24, 12), d * 38, 54, 56), up=8, inlay=[face(4.5)]) for d in (-1, 1)], body(K_, disc(54, 56, 46, n=80), up=9, inlay=[shell(disc(54, 56, 37), _spokes(54, 56, 0, 40, range(-90, 270, 60)))]), body(K_, "54,58 54,32", w=6, up=3), body(K_, "53,55 71,66", w=6, up=3), body(O, disc(54, 56, 5.6), up=4)],
    weather=[body(O, [at(66, 42, (40, 27)[i % 2], i * 18 - 90) for i in range(20)], up=7, inlay=[shell(disc(66, 42, 21), [curve("40,34 62,36 92,22"), curve("70,34 78,48 80,66")], kind="cream")]), body(N_, _at(curve(_cloud, True), .96, 48, 58), up=10, inlay=[face(5, [curve("22,40 36,56 34,92"), curve("78,38 66,58 72,92")])]), *[body(N_, rain(x, y, 6.6), up=4, inlay=[face(1.9, hue=u)]) for x, y, u in ((26, 97, .66), (48, 101, .56), (70, 97, .48))]],
    music=[body(K_, turned(soft(49, -14, 10, 60, 2), 40, 54, 70), up=4, inlay=[shell(turned([(54, y), (54.1, y)], 40, 54, 70), w=5.4, turn=u) for y, u in ((-2, 0), (12, .2), (26, .4))]), body(B, turned(soft(46, -26, 16, 18, 4), 40, 54, 70), up=5, inlay=[face(3.4)]), body(B, turned(curve([(54, 30), (72, 34), (76, 48), (70, 58), (80, 72), (82, 92), (66, 104), (42, 104), (26, 92), (28, 72), (38, 58), (32, 48), (36, 34)], True), 40, 54, 70), up=9, inlay=[dict(face(5, [turned([(54, 20), (54, 110)], 40, 54, 70), turned([(20, 62), (90, 62)], 40, 54, 70)]))]), body(K_, turned(disc(54, 62, 12), 40, 54, 70), up=3), body(K_, turned([(42, 90), (66, 90)], 40, 54, 70), w=6.4, up=4)],
    home=[body(K_, soft(74, 8, 15, 34, 3), up=5, inlay=[face(3.6)]), body(G, soft(16, 46, 76, 58, 5), up=8, inlay=[shell(curve("43,103 43,76 54,65 65,76 65,103", n=6)), shell(soft(24, 66, 13, 16, 2), hue=.13), shell(soft(71, 66, 13, 16, 2), hue=.10)]), body(O, "51,3 57,3 107,48 107,53 103,58 5,58 1,53 1,48", up=9, inlay=[face(5.4, ["22,20 86,20", "14,40 94,40", "54,0 54,20", "36,20 32,40", "72,20 76,40", "54,40 54,62"])])],
    coffee=[body(B, disc(47, 92, 47, 12.1, n=90), up=5, inlay=[shell(disc(47, 91.6, 41.5, 9.6, n=90), [curve("16,80 18,92 10,104"), curve("58,88 64,98 62,106")])]), body(B, curve("80,38 98,36 104,52 94,68 74,72"), w=9.5, up=6), body(B, mir("41,30 39.5,56 31,78 19,91", 47, 4.9), up=12, inlay=[shell(mir("36,43 34,60 26.5,77 17,87", 47, 4.2) + [(83 - 36 * i / 12, 43 + 9.2 * math.sin(math.pi * i / 24)) for i in range(0, 25)], [curve("30,40 35,66 42,98"), curve("66,40 66,62 57,98")])]), body(B, disc(47, 30, 42, 10.8, n=90), up=4), body("cocoa", disc(47, 30.7, 36, 8, n=90), up=1.2)],
    pets=[body("ink", curve("74,96 94,98 102,84 94,72 96,58 101,54"), w=11, up=7, inlay=[shell(curve("88,95 97,88 98,80 93,71 96,59 100,55"), ["84,88 104,80", "86,64 104,66"], w=5.6)]), body("ink", curve("30,52 74,52 80,70 88,92 86,104 18,104 16,92 24,70", True, 6), up=12, inlay=[shell(curve("38,56 66,56 66,72 52,90 38,72", True, 6), [curve("44,50 50,66 46,94")]), *[shell(disc(52 + d * 15, 98, 9, 4.6)) for d in (-1, 1)]]), body("ink", curve("16,30 14,8 18,3 34,13 52,11 70,13 86,3 90,8 88,30 86,44 72,58 52,62 32,58 18,44", True, 6), up=11, inlay=[*[shell(curve([(52 + d * 32, 20), (52 + d * 31, 10), (52 + d * 23, 17)], True, 5), kind="pink") for d in (-1, 1)], *[shell(curve([(52 + d * 27, 34), (52 + d * 17, 27), (52 + d * 8, 37), (52 + d * 17, 42)], True, 8), hue=.76, dim=.10) for d in (-1, 1)], shell("46,45 58,45 52,51", kind="pink", dim=.1)], marks=[([(52 + d * 17, 29), (52 + d * 17, 40)], 3.) for d in (-1, 1)])],
    games=[body(N_, curve("24,24 40,28 68,28 84,24 98,34 106,72 100,90 86,88 72,72 36,72 22,88 8,90 2,72 10,34", True, 8), up=11, inlay=[shell(curve("22,29 38,33 36,66 20,83 9,85 7,72 14,37", True, 6), ["2,62 40,56"]), shell(curve("86,29 70,33 72,66 88,83 99,85 101,72 94,37", True, 6), ["106,62 68,56"], turn=-.05)]), body(K_, "15,48 33,48", w=8, up=4), body(K_, "24,39 24,57", w=8, up=4), *[body(c, disc(x, y, 5), up=4) for x, y, c in ((84, 38, O), (93.6, 48, G), (74.4, 48, K_), (84, 58, B))]],
)
STYLE = dict(name="Shell and Lacquer", has=tuple(THINGS), draw=draw, halo=.55, edge=.8)

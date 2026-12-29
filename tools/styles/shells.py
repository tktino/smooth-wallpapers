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
LACQUER = dict(cocoa="#4A220C #86491D #D9A468", black="#030305 #131218 #A3AEC0", oxblood="#210306 #760F18 #F0705F", green="#02160F #0B4C39 #62CDA4", night="#040926 #172E80 #84A2FF", brown="#170803 #5C2C10 #E09C5C")
# the shimmer, once round: how it looks where the light comes back, and beside it
PALE = "#FFFBF0 #F8DCDC #DDD2F0 #B4D6F6 #AEE6E2 #DDF0DC".split(); DEEP = "#A9A7AE #BC6A88 #7566B4 #2474B8 #15868A #5E9A84".split()
PEARL = (PALE, DEEP)
# abalone, the dark one: green, turquoise, violet blue, and rose only where the light turns
ABALONE = ("#D5F0DC #EFB4C2 #93A0EC #58B2EC #55D8D0 #86DFA6".split(), "#1E6654 #82406C #2A2C88 #0A4488 #035C68 #08583E".split())
# the shell of large, warm snails: cream, honey, a little copper, and sage where it turns away
CREAM = ("#FFFBEE #FFEBBE #FFD9B4 #F6E0D6 #DDEBDD #FFF5D6".split(), "#DDB878 #DB9C3C #CC7E58 #B98E8C #86AE9E #DCBE7C".split())
KIND = {}                                                                                                                # filled in below, with the things
# how much of its lit edge a lacquer keeps on the side away from the light: just enough to hold black on a dark home
DIM = dict(black=.32, other=.12)
LEFT = np.array([-.52, -.60, .61], F)


def body(c, poly, up=8., holes=(), w=0, inlay=(), marks=(), gloss=()):
    """One lacquered piece. up: how high its rounded body rises; w: a rod along a path, so wide; inlay: the shell in it; marks: fine lines cut into it and filled with lacquer, (path, width); gloss: outlines of long reflections."""
    return dict(c=c, q=P(poly), up=up, holes=[P(h) for h in holes], w=w, inlay=list(inlay), marks=[(P(a), b) for a, b in marks], gloss=[P(a) for a in gloss])
def face(d=4.5, cuts=(), turn=0., hue=None, dim=0., kind=None): return dict(kind=kind, q=None, d=d, holes=[], w=0, cuts=[P(a) for a in cuts], turn=turn, hue=hue, dim=dim)                          # the whole face in shell, d inside the edge, cut along these lines
def shell(poly, cuts=(), holes=(), w=0, turn=0., hue=None, dim=0., kind=None): return dict(kind=kind, q=P(poly), d=1.3, holes=[P(h) for h in holes], w=w, cuts=[P(a) for a in cuts], turn=turn, hue=hue, dim=dim)


def tee(a, *rest):
    """Joints as they are really cut: the first runs right through, and each of the others starts exactly on it."""
    a = P(a); p = np.array(a, F); q, e = p[:-1], p[1:] - p[:-1]; out = [a]
    for b in rest:
        b = P(b); near = []
        for x in b: u = np.clip(((np.array(x) - q) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); f = q + e * u[:, None]; d = np.hypot(*(f - np.array(x)).T); j = int(d.argmin()); near.append((d[j], tuple(map(float, f[j]))))
        i = min(range(len(b)), key=lambda n: near[n][0]); out.append([near[i][1], *b[i + (near[i][0] < 1):]])
    return out


def _set(s, f, k): return dict(s, q=f(s["q"]) if s["q"] else None, d=s["d"] * k, w=s["w"] * k, holes=[f(h) for h in s["holes"]], cuts=[f(a) for a in s["cuts"]])
def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), up=s["up"] * k, w=s["w"] * k, holes=[f(h) for h in s["holes"]], inlay=[_set(i, f, k) for i in s["inlay"]], marks=[(f(a), b * k) for a, b in s["marks"]], gloss=[f(a) for a in s["gloss"]]) for s in S]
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
    flat = np.hypot(N[..., 0], N[..., 1]) + 1e-4; to = -(N[..., 0] * .62 + N[..., 1] * .78) / flat; to = t.blur(full(to * A), .5 * k)[b]; least = DIM.get(s["c"], DIM["other"]); thin = (step(.95, .70, edge) * (least + (1 - least) * step(-.45, .45, to)))[..., None]; pic = pic * (1 - .92 * thin) + rim * (.92 * thin)                                # lacquer is thin at the edge, and light there
    for j, i in enumerate(s["inlay"]):
        q = step(i["d"] - .08, i["d"] + .08, edge) * (1 if i["q"] is None else (t.line(i["q"], i["w"]) if i["w"] else t.shape(i["q"], i["holes"]))[b])
        for c in i["cuts"]: q = q * (1 - t.line(c, .78)[b])
        if q.max() < .5: continue
        L, n = pieces(full(q)); col = nacre(t, L, n, seed * 31 + j * 7 + 5, i["turn"], i["hue"], i["dim"], i["kind"] or kind)[b]; into = edt(np.pad(q > .5, 1))[1:-1, 1:-1].astype(F) / k
        lit = np.exp(-(into / .42) ** 2); ey, ex = np.gradient(t.blur(full(q), .3 * k)[b]); el = np.hypot(ex, ey) + 1e-6; way = np.clip((ex * .6 + ey * .8) / el, -1, 1)
        col = col * (1 + .22 * lit * way)[..., None] * (.90 + .16 * step(.2, .95, side))[..., None]; a = q[..., None]; pic = pic * (1 - a) + col * a
    for a, w in s["marks"]: a = t.line(a, w)[b][..., None] * .988; pic = pic * (1 - a) + dark * a
    # one polish over both, a mirror: a narrow streak of the window at the upper left with a hard edge, the depth of the lacquer right beside it, and far less of the room at the lower right
    see = lambda *v: N @ (np.array(v, F) / math.sqrt(sum(a * a for a in v))); hit = see(LEFT[0], LEFT[1], LEFT[2] + 1); streak = step(.982, .987, hit); beside = step(.90, .975, hit) * (1 - streak); room = step(.988, .993, see(.50, .62, 1.05)); on = step(1.0, 1.3, edge)
    pic = pic * (1 - .45 * beside * on)[..., None]; pic = pic + np.array([1, .99, .97], F) * (.92 * streak * on)[..., None] + rim * (.30 * room * on)[..., None]
    for a in s["gloss"]: a = t.shape(a)[b]; pic = pic * (1 - .35 * np.clip(t.blur(full(a), 1.6 * k)[b] * 1.6, 0, 1) * (1 - a))[..., None]; a = a[..., None] * .86; pic = pic * (1 - a) + (np.array([.94, .96, 1.], F) * .92 + main * .08) * a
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
    camera=[body(K_, soft(16, 18, 18, 14, 4), up=4), body(N_, "36,28 42,14 66,14 72,28", up=6, inlay=[face(4)]), body(N_, soft(2, 24, 104, 72, 13), up=9, inlay=[face(6, [curve("0,74 20,64 44,62"), curve("64,60 74,84 72,100"), curve("66,56 88,46 108,48"), "46,20 52,50"])]), body(K_, disc(54, 60, 31), up=9, inlay=[shell(disc(54, 60, 26), _spokes(54, 60, 10, 30, (-68, 38, 158)), [disc(54, 60, 17.5)])]), body(N_, disc(54, 60, 14.5), up=9), ],
    weather=[body(O, [at(66, 42, (40, 27)[i % 2], i * 18 - 90) for i in range(20)], up=7, inlay=[shell(disc(66, 42, 21), tee(curve("40,34 62,36 92,22"), curve("70,34 78,48 80,66")), kind="cream")]), body(N_, _at(curve(_cloud, True), .96, 48, 58), up=10, inlay=[face(5, [curve("22,40 36,56 34,92"), curve("78,38 66,58 72,92")])]), *[body(N_, rain(x, y, 6.6), up=4, inlay=[face(1.9, hue=u)]) for x, y, u in ((26, 97, .66), (48, 101, .56), (70, 97, .48))]],
    coffee=[body(B, disc(47, 92, 47, 12.1, n=90), up=5, inlay=[shell(disc(47, 91.6, 41.5, 9.6, n=90), [curve("16,80 18,92 10,104"), curve("58,88 64,98 62,106")])]), body(B, curve("80,38 98,36 104,52 94,68 74,72"), w=9.5, up=6), body(B, mir("41,30 39.5,56 31,78 19,91", 47, 4.9), up=12, inlay=[shell(mir("36,43 34,60 26.5,77 17,87", 47, 4.2) + [(83 - 36 * i / 12, 43 + 9.2 * math.sin(math.pi * i / 24)) for i in range(0, 25)], [curve("30,40 35,66 42,98"), curve("66,40 66,62 57,98")])]), body(B, disc(47, 30, 42, 10.8, n=90), up=4), body("cocoa", disc(47, 30.7, 36, 8, n=90), up=1.2, gloss=[[(47 + 31.5 * math.cos(a), 31 + 6.3 * math.sin(a)) for a in np.linspace(3.3, 5.1, 40)] + [(47 + (31.5 - 1.6 * math.sin(math.pi * (a - 3.3) / 1.8)) * math.cos(a), 31 + (6.3 - 1.25 * math.sin(math.pi * (a - 3.3) / 1.8)) * math.sin(a)) for a in np.linspace(5.1, 3.3, 40)]])],
    pets=[body(K_, curve("74,96 94,98 102,84 94,72 96,58 101,54"), w=11, up=7, inlay=[shell(curve("88,95 97,88 98,80 93,71 96,59 100,55"), ["84,88 104,80", "86,64 104,66"], w=5.6)]), body(K_, curve("30,52 74,52 80,70 88,92 86,104 18,104 16,92 24,70", True, 6), up=12, inlay=[shell(curve("38,56 66,56 66,72 52,90 38,72", True, 6), [curve("44,50 50,66 46,94")]), *[shell(disc(52 + d * 15, 105, 10.5, 10), [[(52 + d * 15 + e, 100), (52 + d * 15 + e, 108)] for e in (-3.4, 3.4)]) for d in (-1, 1)]], gloss=[curve("30.5,61 25.5,74 21.6,90 21,97 23.6,90 28.4,74.5", True, 8)]), body(K_, curve("16,30 14,8 18,3 34,13 52,11 70,13 86,3 90,8 88,30 86,44 72,58 52,62 32,58 18,44", True, 6), up=11, inlay=[*[shell(curve([(52 + d * 32, 20), (52 + d * 31, 10), (52 + d * 23, 17)], True, 5), kind="pink") for d in (-1, 1)], *[shell(curve([(52 + d * 27, 34), (52 + d * 17, 27), (52 + d * 8, 37), (52 + d * 17, 42)], True, 8), hue=.76, dim=.10) for d in (-1, 1)], shell("46,45 58,45 52,51", kind="pink", dim=.1)], gloss=[curve("20.6,43 21,31 26,23.4 36,18.4 52,16 60,16.4 52,17.8 38,20.8 28.6,25.8 23.8,33", True, 8)], marks=[([(52 + d * 17, 29), (52 + d * 17, 40)], 3.) for d in (-1, 1)])],
    games=[body(N_, curve("24,24 40,28 68,28 84,24 98,34 106,72 100,90 86,88 72,72 36,72 22,88 8,90 2,72 10,34", True, 8), up=11, inlay=[shell(curve("22,29 38,33 36,66 20,83 9,85 7,72 14,37", True, 6), ["2,62 40,56"]), shell(curve("86,29 70,33 72,66 88,83 99,85 101,72 94,37", True, 6), ["106,62 68,56"], turn=-.05)]), body(K_, "15,48 33,48", w=8, up=4), body(K_, "24,39 24,57", w=8, up=4), *[body(c, disc(x, y, 5), up=4) for x, y, c in ((84, 38, O), (93.6, 48, G), (74.4, 48, K_), (84, 58, B))]],
)
def _lune(x, y, r, u, v, q):
    """A disk with another disk taken out of it."""
    d = math.hypot(u - x, v - y); a = math.atan2(v - y, u - x); o = math.acos((d * d + r * r - q * q) / (2 * d * r)); i = math.acos((d * d + q * q - r * r) / (2 * d * q)); return [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(a + o, a + 2 * math.pi - o, 60)] + [(u + q * math.cos(t), v + q * math.sin(t)) for t in np.linspace(a + math.pi + i, a + math.pi - i, 40)]
def _bust(x, y, k, c, hair, cut, kind=None, face_=None):
    """Head and shoulders, no face: the face one plain piece of shell under the hair, and the collar."""
    f = lambda q: [(x + (a - 54) * k, y + (b - 54) * k) for a, b in P(q)]
    return [body(c, f(curve("8,106 10,86 26,72 54,68 82,72 98,86 100,106", n=8)), up=9, inlay=[shell(f("36,75 54,100 72,75 64,73 44,73"), [f(cut)], kind=kind)]), body(hair, f(disc(54, 35, 25, 30)), up=9, inlay=[shell(f(arc(54, 36, 22, 8, 172, 24, 26.4) + curve("33,34 40,30 52,28 62,20 70,28 75,36", n=6)), kind=face_ or "cream")])]
def _bubble(x0, y0, x1, y1, tail): return curve([(x0 + 8, y0 + 4), ((x0 + x1) / 2, y0), (x1 - 8, y0 + 4), (x1, (y0 + y1) / 2), (x1 - 8, y1 - 4), *P(tail), (x0 + 8, y1 - 4), (x0, (y0 + y1) / 2)], True, 8)
def _notched(x, y, w, h, r=6): return [(x, y), (x + w, y), *[(x + w - r * math.sin(a), y + h / 2 - r * math.cos(a)) for a in np.linspace(0, math.pi, 12)], (x + w, y + h), (x, y + h), *[(x + r * math.sin(a), y + h / 2 + r * math.cos(a)) for a in np.linspace(0, math.pi, 12)]]
_key = lambda q: turned(q, -45, 54, 54)
_boat = lambda q: turned(q, 45, 54, 54)

THINGS.update(
    phone=[body(O, curve("14,84 16,52 38,24 66,12 88,14 92,34 70,38 48,52 38,68 36,90", True), up=10, inlay=[face(4.6, [curve("8,66 26,60 50,72"), curve("44,10 52,34 66,50")])]), *[body(K_, turned(soft(x - 21, y - 15, 42, 30, 10), a, x, y), up=9, inlay=[face(4.8, [turned(curve([(x + e, y - 20), (x + e * .3, y), (x - e, y + 20)]), a, x, y)], .1)]) for x, y, a, e in ((85, 32, 62, 7), (30, 88, 28, -6))]],
    messages=[body(N_, curve("10,36 14,14 40,6 66,12 74,34 66,56 44,62 34,62 20,80 22,60 12,50", True, 8), up=9, inlay=[face(5, [curve("2,42 26,34 44,2")])]), body(O, curve("36,64 42,46 70,40 98,48 104,68 96,88 88,90 92,106 74,94 52,92 40,82", True, 8), up=9, inlay=[shell(disc(x, 68, 7.4), turn=u) for x, u in ((53, 0), (71, .22), (89, .44))])],
    mail=[body(B, soft(40, 78, 18, 28, 3), up=5), body(N_, "88,64 88,20", w=5, up=3), body(N_, soft(86, 12, 20, 15, 3), up=4, inlay=[face(2.6, kind="cream")]), body(O, [(6, 84), (6, 46), *arc(48, 46, 42, 180, 360, 30), (90, 46), (90, 84)], up=10, inlay=[shell(soft(16, 36, 64, 42, 3), ["14,34 44,60 52,60 82,34", "14,80 40,57", "82,80 56,57"])])],
    photos=[body(O, soft(2, 10, 104, 88, 10), up=8), body(K_, soft(13, 21, 82, 66, 4), up=2, inlay=[shell("16,24 92,24 92,84 16,84", tee(_ridge, _ridge2), [disc(72, 39, 9.8)], hue=.50, dim=-.12), shell(disc(72, 39, 9), kind="cream", dim=-.1), shell([*_ridge, (66, 84), (16, 84)], hue=.84), shell([*_ridge2, (92, 84), (67, 84)], hue=.70, dim=.08)])],
    maps=[body(G, "4,30 36,18 70,30 104,18 104,90 70,102 36,90 4,102", up=5, inlay=[face(4, ["36,10 36,100", "70,20 70,110"])]), body(O, curve([(56, 82), (44, 58), (34, 40), (38, 20), (56, 11), (74, 20), (78, 40), (68, 58)], True, 8), up=11, inlay=[shell(disc(56, 34, 10.5), kind="cream")])],
    calendar=[body(G, soft(6, 12, 96, 92, 12), up=9, inlay=[shell(soft(12, 18, 84, 22, 6), [curve("56,10 60,28 68,44")]), shell(curve("30,58 38,50 38,92", n=2), w=8.4, turn=.1), shell(P("54,54 80,54 64,92"), w=8.4, turn=.3)]), *[body(K_, soft(x, 2, 10, 24, 5), up=4.5) for x in (28, 70)]],
    clock=[*[body(K_, [(54 + d * 26, 88), (54 + d * 38, 104)], w=10) for d in (-1, 1)], *[body(O, turned(soft(54 - 17, -4, 34, 24, 12), d * 38, 54, 56), up=8, inlay=[face(4.5)]) for d in (-1, 1)], body(K_, disc(54, 56, 46, n=80), up=9, inlay=[shell(disc(54, 56, 37), [curve("12,46 38,50 54,56 66,96"), curve("54,56 74,44 98,46")])]), body(K_, "54,58 54,32", w=6, up=3), body(K_, "53,55 71,66", w=6, up=3), body(O, disc(54, 56, 5.6), up=4)],
    music=[body(K_, turned(soft(49, -14, 10, 60, 2), 40, 54, 70), up=4, inlay=[shell(turned([(54, y), (54.1, y)], 40, 54, 70), w=5.4) for y in (-2, 12, 26)]), body(K_, turned(soft(46, -26, 16, 18, 4), 40, 54, 70), up=5, inlay=[face(3.4)]), body(B, turned(curve([(54, 30), (72, 34), (76, 48), (70, 58), (80, 72), (82, 92), (66, 104), (42, 104), (26, 92), (28, 72), (38, 58), (32, 48), (36, 34)], True), 40, 54, 70), up=9, inlay=[face(5, [turned(curve([(50, 20), (56, 62), (48, 112)]), 40, 54, 70), turned(curve([(54, 66), (70, 70), (90, 62)]), 40, 54, 70)])]), body(K_, turned(disc(54, 62, 12), 40, 54, 70), up=3), body(K_, turned([(42, 90), (66, 90)], 40, 54, 70), w=6.4, up=4)],
    video=[body(K_, soft(6, 38, 96, 64, 6), up=8, inlay=[shell("42,50 42,90 78,70", [curve("38,76 54,70 62,54")])]), body(K_, turned(soft(6, 20, 96, 17, 3), -11, 8, 37), up=4, inlay=[shell(turned([(x, 23), (x + 15, 23), (x + 8, 34), (x - 7, 34)], -11, 8, 37)) for x in (24, 52, 80)])],
    browser=[body(B, soft(26, 96, 54, 10, 5), up=5), body(B, "53,86 53,100", w=8, up=4), body(B, [at(52, 46, 46, a) for a in range(-62, 121, 6)], w=6.5, up=4), body(N_, disc(50, 46, 38.5), up=16, inlay=[shell(curve("20,28 32,16 46,15 50,26 42,34 44,42 34,50 24,44 17,38", True, 6)), shell(curve("34,56 46,54 54,62 48,74 42,80 36,70", True, 6)), shell(curve("60,24 72,22 82,36 83,52 74,64 66,58 68,46 58,38", True, 6))])],
    files=[body(B, "8,16 38,14 48,24 100,24 100,96 8,96", up=6), body(K_, turned(soft(18, 20, 68, 60, 3), -4), up=2, inlay=[face(1.7, kind="pearl")]), body(B, curve("3,46 105,46 99,100 9,100", n=1) + [(9, 100)], up=9, inlay=[face(5.4, [curve("62,40 54,70 64,106")])])],
    settings=[body(B, cog(80, 80, 25, 8, .28), up=6, holes=[disc(80, 80, 6)], inlay=[shell(disc(80, 80, 14.5), [], [disc(80, 80, 8.5)], kind="cream")]), body(K_, cog(43, 43, 42, 9, .22), up=9, holes=[disc(43, 43, 11)], inlay=[shell(disc(43, 43, 28.5), _spokes(43, 43, 10, 32, (-100, 24, 150)), [disc(43, 43, 15)])])],
    store=[body(G, soft(11, 44, 86, 60, 3), up=7, inlay=[shell(soft(19, 58, 28, 42, 3), hue=.80), shell(soft(55, 60, 34, 24, 3), [curve("70,56 74,72 70,90")], hue=.54)]), body(O, [(12, 8), (96, 8), (107, 44), *[p for i in range(5) for p in arc(97 - 21.5 * i, 44, 10.7, 0, 180, 10)], (1, 44)], up=7, inlay=[shell([(13 + 17 * i, 12), (28 + 17 * i, 12), (23.5 + 21.5 * i - (0 if i < 4 else 2), 44), *arc(11.5 + 21.5 * i, 44, 7.6, 0, 180, 8), (3.9 + 21.5 * i + (1 if i == 0 else 0), 44)]) for i in (0, 2, 4)])],
    notes=[body(G, soft(8, 4, 74, 100, 8), up=8, inlay=[shell(soft(25, 10, 51, 88, 4), [curve("20,66 48,54 80,60")])], marks=[("17,10 17,98", 1.2)]), body(K_, turned(soft(82, 14, 13, 66, 4), 24, 88, 50), up=6, inlay=[shell(turned(soft(84.6, 17, 7.8, 22, 2.4), 24, 88, 50), kind="cream")]), body(B, turned("82.5,80 94.5,80 88.5,97", 24, 88, 50), up=4)],
    calculator=[*[body(K_, [(10, y), (98, y)], w=3.6, up=2) for y in (35, 54, 73)], *[body(K_, disc(x, y, 7.6, 9.2), up=5, inlay=[shell(disc(x, y, 5.6, 7.2))]) for y, xs in ((35, (24, 40, 84)), (54, (24, 68, 84)), (73, (24, 40, 56, 84))) for x in xs], body(B, soft(2, 14, 104, 80, 10), up=7, holes=[soft(13, 24, 82, 60, 4)], inlay=[shell(soft(5.4, 17.4, 97.2, 73.2, 7), ["60,10 64,30", "0,60 20,64", "88,80 94,96"], [soft(10, 21, 88, 66, 5)])])],
    health=[body(O, curve("54,100 24,74 6,46 10,20 30,8 46,14 54,26 62,14 78,8 98,20 102,46 84,74", True, 8), up=13, inlay=[face(6.5, tee(curve("54,12 45,36 56,66 50,106"), curve("54,72 82,58 108,46")))], marks=[("19,56 32,56 41,40 52,74 62,48 68,56 89,56", 4.4)])],
    contacts=_bust(54, 54, 1, G, K_, "28,99 84,69"),
    wallet=[body(B, soft(8, 14, 86, 40, 8), up=5, inlay=[]), body(K_, turned(soft(18, 10, 62, 36, 3), -5), up=2, inlay=[face(1.7, kind="pearl")]), body(B, soft(3, 26, 98, 74, 11), up=9, inlay=[face(5.5, [curve("44,20 36,60 48,106")])]), body(K_, soft(66, 51, 40, 24, 11), up=6, inlay=[shell(disc(80, 63, 6), kind="abalone")])],
    bank=[*[body(K_, soft(x, 40, 17, 50, 3), up=5, inlay=[face(3)]) for x in (11, 45.5, 80)], body(K_, soft(3, 88, 102, 14, 3), up=5, inlay=[]), body(K_, "54,4 105,33 105,42 3,42 3,33", up=6, inlay=[shell("54,10.5 92,33 16,33", [curve("40,8 48,24 42,40")])])],
    shopping=[body(K_, curve("42,40 42,22 50,12 66,12 74,22 74,40"), w=6, up=4), body(O, "12,34 96,34 104,98 100,103 8,103 4,98", up=9, inlay=[face(5.5, [curve("70,28 58,62 66,110"), curve("0,62 30,74 62,92")])]), body(K_, curve("32,54 32,26 40,14 60,14 68,26 68,54"), w=6.4, up=4)],
    food=[body(K_, disc(54, 54, 35), up=8, inlay=[shell(disc(54, 54, 30), _spokes(54, 54, 16, 34, (-70, 40, 165)), [disc(54, 54, 20.5)]), shell(disc(54, 54, 17.5), [curve("44,34 50,54 66,74")])]), body(O, "10,62 10,98", w=8, up=4), body(O, "3,8 6,8 7.5,32 9,8 11,8 12.5,32 14,8 17,8 18.5,44 13,56 13,66 7,66 7,56 1.5,44", up=3), body(O, "98,62 98,98", w=8, up=4), body(O, curve("102,66 94,66 91,40 94,14 102,6", n=8), up=4, inlay=[])],
    flights=[body(N_, _boat("48,40 48,62 4,78 4,68"), up=5, inlay=[face(2.8, [_boat(curve("30,40 26,62 30,84"))])]), body(N_, _boat("60,40 60,62 104,78 104,68"), up=5, inlay=[face(2.8, [_boat(curve("80,40 76,62 80,84"))])]), body(N_, _boat("54,82 74,98 74,104 54,99 34,104 34,98"), up=4, inlay=[face(2.6)]), body(N_, _boat(curve("54,2 62,14 63,40 61,72 57,98 51,98 47,72 45,40 46,14", True, 8)), up=10, inlay=[shell(_boat(curve("54,10 58,16 50,16", True, 5)), kind="cream"), *[shell(_boat(disc(54, y, 3)), kind="cream") for y in (34, 48, 62)]])],
    travel=[body(K_, curve("36,34 36,16 42,10 66,10 72,16 72,34"), w=7, up=4), body(B, soft(3, 28, 102, 72, 11), up=10, inlay=[face(5.5, tee(curve("40,20 52,60 46,106"), curve("44,72 70,60 110,68")))]), *[body(K_, soft(x, 26, 11, 76, 3), up=4, inlay=[shell(soft(x + 2.6, 56, 5.8, 13, 2))]) for x in (18, 79)]],
    car=[body(O, curve("4,76 4,56 18,50 32,28 50,22 70,24 84,46 100,52 105,64 104,78 98,82 10,82", True, 8), up=11, inlay=[shell(curve("27,50 38,32 52,29 52,50", n=4) + [(52, 50)]), shell(curve("57,29 67,31 77,48 57,50", n=4) + [(57, 50)]), shell(curve("9,60 40,58 72,58 100,60"), w=4.4, kind="cream")]), *[body(K_, disc(x, 81, 15), up=6, inlay=[shell(disc(x, 81, 7.6), kind="cream")]) for x in (28, 82)]],
    train=[body(K_, "80,42 80,18", w=11, up=5), body(K_, soft(70, 8, 20, 9, 3), up=4), body(G, soft(28, 36, 72, 34, 14), up=10, inlay=[face(5, [curve("52,30 58,52 50,76"), curve("76,30 74,50 82,76")])]), body(O, soft(6, 14, 34, 58, 4), up=7, inlay=[shell(soft(13, 22, 20, 20, 3), kind="cream")]), body(O, soft(0, 8, 46, 10, 4), up=4), body(K_, "4,68 98,68 108,88 88,80 4,80", up=5), *[body(K_, disc(x, y, r), up=6, inlay=[shell(disc(x, y, r - 5.5), kind="cream")]) for x, y, r in ((24, 86, 15), (57, 88, 13), (84, 88, 13))]],
    fitness=[body(K_, turned("8,54 100,54", -32), w=9, up=5), *[body(c, turned(soft(54 + d * x - w / 2, 54 - h / 2, w, h, 6), -32), up=7, inlay=[face(3.6)]) for d in (-1, 1) for x, w, h, c in ((41, 14, 38, K_), (27, 17, 58, N_))]],
    news=[body(K_, soft(16, 6, 86, 92, 5), up=4, inlay=[face(2.4, dim=.15)]), body(K_, soft(4, 14, 86, 90, 6), up=7, inlay=[face(4.5, [curve("0,66 40,62 94,70")])], marks=[("17,28 76,28", 7.5), ("17,44 42,44", 3.6), ("17,54 42,54", 3.6), ("17,76 76,76", 3.6), ("17,86 60,86", 3.6)]), body(N_, soft(50, 39, 29, 20, 2.5), up=3, inlay=[face(2.2, kind="abalone")])],
    books=[body(N_, soft(4, 74, 98, 28, 7), up=8, inlay=[shell(soft(20, 79, 62, 18, 3), [curve("56,70 52,88 58,104")])]), body(G, soft(12, 44, 84, 28, 7), up=8, inlay=[shell(soft(34, 49, 46, 18, 3), [])]), body(O, turned(soft(6, 14, 90, 28, 7), -4), up=8, inlay=[shell(turned(soft(18, 19, 60, 18, 3), -4), [curve("42,8 38,26 46,44")])])],
    recorder=[body(K_, soft(2, 18, 104, 74, 9), up=8, inlay=[shell(soft(11, 26, 86, 45, 6), [curve("46,20 54,34 50,42"), curve("50,60 58,66 56,76")], [soft(24, 39, 60, 22, 11)])]), *[body(N_, disc(x, 50, 8.6), up=4, inlay=[shell(disc(x, 50, 5.8), (), [disc(x, 50, 2.6)], kind="cream")]) for x in (36, 72)], body(K_, "28,92 34,76 74,76 80,92", up=3)],
    podcasts=[body(K_, curve("22,44 24,64 38,77 54,80 70,77 84,64 86,44"), w=7, up=4), body(K_, "54,80 54,98", w=7, up=4), body(K_, soft(30, 95, 48, 10, 5), up=5), body(O, soft(33, 2, 42, 66, 21), up=13, inlay=[face(5, tee(curve("28,34 52,28 80,36"), curve("50,30 58,50 52,72")))])],
    radio=[body(K_, "80,34 98,4", w=4.4, up=2.5), body(B, soft(2, 30, 104, 70, 11), up=9, inlay=[shell(disc(36, 65, 25), _spokes(36, 65, 10, 28, (-50, 80, 200)), [disc(36, 65, 13.4)], kind="cream"), shell(soft(68, 41, 30, 20, 3), [], hue=.62)], marks=[("86,40 86,62", 2.)]), body(K_, disc(36, 65, 11), up=6), *[body(K_, disc(x, 80, 7), up=5) for x in (75, 92)]],
    tv=[body(K_, "50,24 34,4", w=4.6, up=2.5), body(K_, "56,24 74,4", w=4.6, up=2.5), *[body(K_, a, w=7, up=4) for a in ("26,88 20,104", "82,88 88,104")], body(B, soft(2, 20, 104, 74, 13), up=9, inlay=[shell(soft(11, 29, 68, 56, 10), tee(curve("6,66 34,56 50,24"), curve("30,57 58,67 86,63")))]), *[body(K_, disc(92, y, 6), up=4, inlay=[shell(disc(92, y, 2.8), kind="cream")]) for y in (42, 60)]],
    translate=[body(N_, _bubble(2, 2, 66, 62, "30,62 16,78 20,60"), up=9, inlay=[shell("19,50 34,14 49,50", w=7), shell("25,38 43,38", w=6.4)]), body(O, _bubble(40, 40, 106, 98, "92,96 96,108 78,98"), up=9, inlay=[shell("73,48 75,53", w=6), shell("55,60 92,60", w=6), shell(curve("84,62 77,76 57,88"), w=6), shell(curve("63,62 71,76 91,88"), w=6)])],
    school=[body(K_, "26,44 26,76 40,84 54,87 68,84 82,76 82,44", up=8), body(K_, "54,12 107,38 54,66 1,38", up=5, inlay=[face(4, tee(curve("40,8 48,36 36,66"), curve("50,40 72,46 84,60")))]), body(O, "54,39 95,46 95,72", w=4.6, up=3), body(O, curve("95,68 101,82 100,96 90,96 89,82", True, 6), up=5, inlay=[face(2.4, kind="pearl")])],
    drawing=[body(B, curve("6,54 14,26 42,10 74,12 98,30 102,54 90,68 74,66 66,76 72,92 58,100 30,94 12,78", True, 8), up=9, holes=[disc(46, 80, 7)], inlay=[shell(curve([(x + r * q * math.cos(a), y + r * q * math.sin(a)) for a, q in zip(np.linspace(0, 2 * math.pi, 7)[:6], (1, .9, 1.04, .94, 1.05, .92))], True, 7), hue=h, kind=k, dim=.1) for x, y, r, h, k in ((24, 58, 9, None, "cream"), (32, 34, 10, .84, "abalone"), (55, 25, 9.4, .50, "abalone"), (78, 32, 9.4, .15, "pink"), (84, 52, 8, .34, "abalone"))]), body(K_, "100,6 70,66", w=7, up=4), body(O, curve("73,58 66,66 58,86 72,76 78,64", True, 6), up=4)],
    recipes=[body(G, soft(2, 22, 104, 76, 5), up=5), *[body(K_, [(54 + d * a, b) for a, b in curve("0,28 18,18 36,18 47,22", n=8) + [(47, 22), (47, 88)] + curve("47,88 36,84 18,84 0,94", n=8) + [(0, 94)]], up=6, inlay=[face(2.6)], marks=[] if d > 0 else [([(54 - 40, y), (54 - 13, y)], 3.4) for y in (38, 50, 62)]) for d in (-1, 1)], body(O, "92,4 78,58", w=7, up=5), body(O, turned(disc(74, 72, 11, 16), 14, 74, 72), up=6)],
    tickets=[body(N_, turned(_notched(14, 14, 86, 44, 7), 12), up=6, inlay=[face(4, kind="pearl")]), body(O, turned(_notched(6, 44, 96, 50, 8), -10), up=8, inlay=[face(5, [turned(curve("40,40 32,62 40,98"), -10)])], marks=[(turned([(74, y), (74, y + 3.4)], -10), 3.4) for y in (52, 61, 70, 79, 88)])],
    flashlight=[*[body(B, turned([at(54, 54, 27, a - 7.5), at(54, 54, 27, a + 7.5), *[at(54, 54, 60, a + 8.5 - i * 1.7) for i in range(11)]], -28), up=4, inlay=[face(.35, kind="cream")]) for a in (-29, 0, 29)], body(K_, turned(soft(0, 42, 52, 24, 7), -28), up=8, inlay=[shell(turned(soft(8, 47, 28, 14, 4), -28))]), body(N_, turned("44,42 60,30 72,30 72,78 60,78 44,66", -28), up=8, inlay=[shell(turned(soft(61, 34, 7, 40, 3), -28))])],
    compass=[body(B, disc(54, 9, 9), up=4, holes=[disc(54, 8, 4)]), body(B, disc(54, 60, 46, n=80), up=9, inlay=[shell(disc(54, 60, 37), [curve("14,48 40,54 60,94 63,104"), curve("48,58 74,48 94,52")])]), body(O, turned("54,28 62,60 46,60", 32, 54, 60), up=5), body(K_, turned("54,92 62,60 46,60", 32, 54, 60), up=5), body(B, disc(54, 60, 5), up=4)],
    scanner=[*[body(K_, [(54 + a * 46, 54 + b * 26), (54 + a * 46, 54 + b * 46), (54 + a * 26, 54 + b * 46)], w=8.4, up=5) for a in (-1, 1) for b in (-1, 1)], body(N_, soft(24, 18, 60, 72, 5), up=5, inlay=[face(3.6, [curve("20,70 50,64 90,74")])], marks=[("36,32 70,32", 4), ("36,42 60,42", 4), ("36,78 64,78", 4)]), body(O, "8,55 100,55", w=6.4, up=4)],
    passwords=[body(G, _key(soft(46, 48, 58, 12, 4)), up=6), body(G, _key("80,56 80,76 88,76 88,68 94,68 94,76 102,76 102,56"), up=5), body(G, _key(disc(28, 54, 28)), up=8, holes=[_key(disc(28, 54, 9))], inlay=[shell(_key(disc(28, 54, 23)), [_key(q) for q in _spokes(28, 54, 6, 28, (-60, 60, 195))], [_key(disc(28, 54, 13.4))])])],
    security=[body(K_, [(28, 60), (28, 34), *arc(54, 34, 26, 180, 360, 24), (80, 34), (80, 60)], w=12, up=7), body(O, soft(10, 46, 88, 58, 13), up=11, inlay=[face(6, [curve("4,82 32,70 50,42"), curve("60,70 78,78 88,110")])]), body(K_, disc(54, 70, 9), up=4), body(K_, "54,72 54,88", w=7, up=3)],
    assistant=[body(K_, disc(54, 94, 9), up=6), body(B, "54,30 54,12", w=11, up=6), body(B, disc(54, 10, 9), up=6), body(K_, mir("7,28 22,34 28,56 34,78 47,90", 54, 5), up=13, inlay=[shell(mir("4,37 16,41 22,58 28,76 36,84", 54, 4), [curve("48,30 44,60 34,94"), curve("60,30 66,56 64,94")])])],
    search=[body(B, "76,76 98,98", w=16, up=8), body(K_, disc(43, 43, 42, n=80), up=9, inlay=[shell(disc(43, 43, 32.5), [curve("6,56 40,52 62,8")])])],
    downloads=[body(G, "40,4 68,4 68,38 90,38 54,76 18,38 40,38", up=8, inlay=[face(5, [curve("46,0 54,30 44,60")])]), body(K_, "4,64 18,64 18,88 90,88 90,64 104,64 104,104 4,104", up=7, inlay=[shell("8,68 14,68 14,92 94,92 94,68 100,68 100,100 8,100", ["40,86 44,106", "93,91 101,101"])])],
    cloud=[body(N_, _at(curve(_cloud, True), .72, 68, 38), up=9, inlay=[face(4.6, [curve("74,16 66,36 76,60")])]), body(K_, _at(curve(_cloud, True), .84, 44, 68), up=10, inlay=[face(5, [curve("26,40 38,66 30,96"), curve("66,46 58,70 66,98")])])],
    home=[body(K_, soft(74, 8, 15, 34, 3), up=5, inlay=[face(3.6)]), body(G, soft(16, 46, 76, 58, 5), up=8, inlay=[shell(curve("43,103 43,76 54,65 65,76 65,103", n=6)), shell(soft(24, 66, 13, 16, 2)), shell(soft(71, 66, 13, 16, 2))]), body(O, "51,3 57,3 107,48 107,53 103,58 5,58 1,53 1,48", up=9, inlay=[face(5.4, [curve("56,0 44,28 48,62"), curve("44,37 74,41 104,32")])])],
    people=[*_bust(74, 46, .74, O, K_, "28,99 84,69", "cream"), *_bust(38, 62, .84, N_, B, "28,71 84,99", "pearl", "pink")],
    plants=[*[body(G, _petal(54, 70, l, w, a), up=7, inlay=[face(3.4, [turned(curve([(54, 74), (55.5, 70 - l * .5), (54, 66 - l)]), a, 54, 70)])]) for l, w, a in ((56, 13, -48), (56, 13, 48), (68, 14, 0))], body(K_, "30,72 78,72 71,104 37,104", up=8, inlay=[shell("37,84 71,84 67.5,99 40.5,99", [curve("50,80 56,92 52,104")], kind="cream")]), body(K_, soft(24, 64, 60, 14, 4), up=6)],
    sleep=[body(N_, _lune(48, 50, 46, 68, 38, 35), up=9, inlay=[face(5, [curve("0,40 24,48 44,44"), curve("44,70 50,86 46,104")])]), body(K_, _at(curve(_cloud, True), .60, 82, 74), up=7, inlay=[face(3.6, [curve("70,60 76,78 70,96")], kind="pearl")])],
    calm=[body(G, disc(54, 88, 52, 15, n=80), up=5, inlay=[]), *[body(O, _petal(54, 90, l, w, a), up=6, inlay=[face(2.8)]) for l, w, a in ((58, 12, -66), (58, 12, 66), (68, 14, -34), (68, 14, 34), (80, 15, 0), (46, 12, -22), (46, 12, 22))]],
    sports=[*[body(K_, [(54 + d * a, b) for a, b in curve("30,18 48,16 47,34 34,48 24,50")], w=7, up=4) for d in (-1, 1)], body(K_, "54,62 54,88", w=11, up=5), body(K_, soft(28, 86, 52, 18, 4), up=6, inlay=[shell(soft(42, 91, 24, 8, 2))]), body(B, mir("36,6 34,30 26,50 8,68", 54, 3), up=13, inlay=[shell(mir("30,17 28,32 21,48 8,61", 54, 3), [curve("46,10 40,40 50,72"), curve("66,10 70,34 62,70")])]), body(B, disc(54, 8, 37, 7, n=80), up=4), body("cocoa", disc(54, 8.4, 31, 4.4, n=80), up=1)],
    work=[body(K_, curve("38,36 38,18 44,12 64,12 70,18 70,36"), w=7, up=4), body(B, soft(3, 32, 102, 68, 9), up=9), body(K_, "3,34 105,34 105,52 66,68 42,68 3,52", up=7, inlay=[face(4.4, [curve("44,28 38,48 46,74")])]), body(B, soft(45, 58, 18, 18, 4), up=5, inlay=[face(3.4, kind="abalone")])],
    gifts=[body(G, soft(12, 48, 84, 56, 5), up=8, inlay=[shell(soft(44, 50, 20, 53, 1))]), body(G, soft(4, 32, 100, 24, 5), up=6, inlay=[shell(soft(43, 33.4, 22, 21, 1))]), *[body(O, [(54 + d * (a - 54), b) for a, b in curve("54,30 64,10 84,2 98,12 92,26 72,32", True, 7)], up=8, inlay=[shell([(54 + d * (a - 54), b) for a, b in curve("64,25 70,14 83,8.5 91,14 86,22 74,26", True, 7)])]) for d in (-1, 1)], body(O, soft(45, 20, 18, 17, 6), up=6)],
    tasks=[body(B, soft(8, 10, 92, 95, 10), up=8, inlay=[shell(soft(17, 21, 74, 76, 4), [curve("10,72 50,66 96,76")])], marks=[*[(f"26,{y} 32,{y + 6} 42,{y - 7}", 5.) for y in (40, 60, 82)], *[(f"52,{y} {x},{y}", 4.6) for y, x in ((40, 82), (60, 74), (82, 82))]]), body(K_, soft(32, 3, 44, 18, 6), up=7)],
    meetings=[body(O, _bubble(18, 0, 90, 46, "64,46 54,58 46,46"), up=9, inlay=[shell(disc(x, 23, 6)) for x in (36, 54, 72)]), *_bust(26, 78, .52, N_, K_, "28,99 84,69", "pearl", "pink"), *_bust(82, 78, .52, G, B, "28,71 84,99", "cream")],
)
_K = dict(abalone="camera weather photos games pets maps browser flights car train plants video tv settings compass cloud meetings radio security store", cream="coffee music home books recipes files wallet bank calculator drawing travel food sports school tickets podcasts assistant work shopping gifts", pink="health sleep calm people")
KIND = {j: k for k, v in _K.items() for j in v.split()}

STYLE = dict(name="Shell and Lacquer", has=tuple(THINGS), draw=draw, halo=.55, edge=.8)

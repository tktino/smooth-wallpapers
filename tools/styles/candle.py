"""Candlelight: every app is a thing cast in colored wax, and the thing is a candle. A small flame stands on it, and the wax glows from inside: warm and almost clear near the flame, then its full color, deep and cool at the foot.
Where a flame would mean something wrong, on a roof, a car, a book or a cat, a small light burns within instead. Rims are soft; here and there one run of melted wax has gone over the edge.
The first light is the flame, a weak second one comes from the upper left. One viewpoint for each thing.
  python3 -W ignore tools/styles/try.py candle <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, arc, soft
from stoneware import _swell, box, cog, mir, rain, ring

F = np.float32
# each wax: its foot, its full color, lit through, and almost clear beside the flame
WAX = dict(claret="#2E0614 #A3152F #F0503A #FFCB8A", amber="#6B2A06 #DB7E12 #FFB83C #FFF0B4", petrol="#04242E #0C6A78 #2FAFA6 #E9F2B4", moss="#17260C #56762A #A3B83E #FBEFA6", night="#0B1238 #2C4299 #6C86D8 #F6DFC0", plum="#200A2E #6E2C80 #C065A4 #FFD2A6",
           rose="#5C1C34 #CF5F7C #FF9E8C #FFE6BC", ivory="#A07C58 #E2CBA2 #FFE7B4 #FFF8DC", coffee="#180806 #57301C #B0622C #FFC878", ink="#0B0D18 #262C44 #5C5A66 #C9A27A")
STOPS = (0, .36, .68, 1.)
LEFT = np.array([-.52, -.60, .61], F); HALF = LEFT + np.array([0, 0, 1], F); HALF /= np.linalg.norm(HALF)


def wax(c, poly, up=9., holes=(), w=0, runs=(), cuts=(), glow=1., cool=1.):
    """One cast piece. up: how high its rounded body rises; w: a rod along a path, so wide; runs: melted wax gone over the rim, (path, width); cuts: lines pressed into it, (path, width); glow: how much of the light reaches it."""
    return dict(kind="wax", c=c, q=P(poly), up=up, holes=[P(h) for h in holes], w=w, runs=[(P(a), b) for a, b in runs], cuts=[(P(a), b) for a, b in cuts], glow=glow, cool=cool)
def flame(x, y, k=1., lean=0.): return dict(wax("ivory", [(x, y)]), kind="flame", up=k, glow=lean)                       # y: where its wick leaves the wax
def light(x, y, much=1., far=30.): return dict(wax("ivory", [(x, y)]), kind="light", up=far, glow=much)                   # a tea light within
def lit(poly, holes=()): return dict(wax("amber", poly, holes=holes), kind="lit")                                       # a pane with the light behind it
def on(S, x):
    """How high the topmost edge of a piece lies at x."""
    q = np.array(S["q"] + S["q"][:1]); a, b = q[:-1], q[1:]; m = (a[:, 0] - x) * (b[:, 0] - x) <= 0; a, b = a[m], b[m]; return float((a[:, 1] + (b[:, 1] - a[:, 1]) * (x - a[:, 0]) / np.where(b[:, 0] == a[:, 0], 1, b[:, 0] - a[:, 0])).min())
def crown(S, x, k=1.2, a=8.): y = on(S[0], x) + 1.6; return [*S, pool(x, y, a, a * .27, S[0]["c"]), flame(x, y, k)]
def pool(x, y, a, b, c, **k): return dict(wax(c, disc(x, y, a, b, 60), **k), kind="pool")                               # melted wax round the wick


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), w=s["w"] * k, up=s["up"] * k, holes=[f(h) for h in s["holes"]], runs=[(f(a), b * k) for a, b in s["runs"]], cuts=[(f(a), b * k) for a, b in s["cuts"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    e = [(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S if s["kind"] != "light" for x, y in s["q"] for d in (-1, 1)] + [(x + a * s["up"], y + b * s["up"]) for s in S if s["kind"] == "flame" for x, y in s["q"] for a, b in ((-6, 0), (6, 0), (0, -29))]
    q = np.array(e); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- casting
def ramp(c, g):
    s = [lin(v) for v in WAX[c].split()]; return np.stack([np.interp(g, STOPS, [v[i] for v in s]) for i in range(3)], -1).astype(F)


def lamps(S): return [(s["q"][0][0], s["q"][0][1] - (7 * s["up"] if s["kind"] == "flame" else 0), 1.12 if s["kind"] == "flame" else s["glow"], 37. * s["up"] ** .5 if s["kind"] == "flame" else s["up"]) for s in S if s["kind"] in ("flame", "light")]


def lay(t, s, L):
    k = t.k; n = t.n
    if s["kind"] == "light": return
    if s["kind"] == "flame": return burn(t, s)
    m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    for a, w in s["runs"]: m = np.maximum(m, np.maximum(t.line(a, w), t.shape(disc(*a[-1], w * .66))))
    if m.max() < .5: return
    if not s["w"] and s["kind"] == "wax" and s["up"] > 3: m = step(.38, .62, t.blur(m, 1.1 * k)) * step(0, .5, m)          # wax keeps no sharp corner
    ys, xs = np.nonzero(m > .5); e = round(6 * k); b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; A = m[b]; X, Y = t.x[b], t.y[b]
    full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - v.shape[0]), (b[1].start, t.W - b[1].start - v.shape[1]))); smooth = lambda v, w: t.blur(full(v), w * k)[b]
    f = _swell(A, k); u = s["up"] ** 2; z = np.sqrt(np.clip(u * (1 - np.exp(-f / u)), 0, None))
    for a, w in s["runs"]: h = np.maximum(t.line(a, w), t.shape(disc(*a[-1], w * .66)))[b]; z = z + .95 * np.sqrt(np.clip(_swell(h * A, k), 0, None))
    groove = np.zeros_like(A)
    for a, w in s["cuts"]: groove = np.maximum(groove, t.line(a, w)[b])
    z = smooth(z - .9 * smooth(groove, .35), .55) + .030 * n["mid"][b]
    gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + gx ** 2 + gy ** 2); N = np.stack([-gx / l, -gy / l, 1 / l], -1); edge = edt(np.pad(A > .5, 1))[1:-1, 1:-1].astype(F) / k
    g = np.zeros_like(A); face = np.zeros_like(A)
    for x, y, much, far in L:
        dx, dy = x - X, y - Y; d = np.hypot(dx, dy * .92); fall = much * np.exp(-(d / far) ** 1.25); g = 1 - (1 - g) * (1 - np.clip(fall, 0, .97)); q = np.maximum(np.sqrt(dx ** 2 + dy ** 2 + 160), 1); face = np.maximum(face, np.clip((N[..., 0] * dx + N[..., 1] * dy + N[..., 2] * 9) / q, 0, 1) * np.clip(fall * 1.5, 0, 1))
    g = np.clip(g * s["glow"], 0, 1); thin = np.exp(-edge / 2.6)
    down = (Y - Y[A > .5].min()) / max(float(np.ptp(Y[A > .5])), 1); side = np.clip(N @ LEFT, 0, 1)
    tone = .15 + .80 * g + .13 * side + .20 * thin * g - .17 * down * s["cool"] - .16 * thin * (1 - g) - .10 * step(.0, .75, -N[..., 0] * -.6 - N[..., 1] * -.6) * (1 - g) + .012 * n["soft"][b] + .007 * n["mid"][b] + .006 * n["fine"][b]
    if s["kind"] == "pool": tone = tone + (.16 if s["c"] != "coffee" else -.20)
    pic = ramp(s["c"], tone) * (1 - .40 * groove * (1 - .4 * g))[..., None]
    pic = pic + ramp(s["c"], np.clip(tone + .3, 0, 1)) * (.34 * face)[..., None]                                       # the flame shines on it from outside
    nh = np.clip(N @ HALF, 0, 1); pic = pic + np.array([1, .95, .88], F) * ((.05 * nh ** 9 + .17 * nh ** 46) * (1 - .5 * g))[..., None]
    if s["kind"] == "lit": d = np.exp(-edge / 3.); pic = lin("#FFF3B8") * (1 - d)[..., None] + lin("#FFA62E") * d[..., None]
    if s["kind"] == "pool": pic = pic * (1 - .30 * np.exp(-edge / .7))[..., None] + np.array([1, .9, .7], F) * (.42 * np.exp(-((edge - 1.5) / .5) ** 2) * step(-.2, .8, (Y - Y.mean()) / max(np.ptp(Y), 1) * -4))[..., None]
    pic = pic * (1 - .34 * np.exp(-(edge / .55) ** 2) * (1 - .5 * g))[..., None]                                          # a deep rim, for light grounds
    fall = np.clip(np.roll(t.blur(m, 1.5 * k), (round(1.5 * k), round(.7 * k)), (0, 1))[b] * 1.1, 0, 1) * (1 - A) * (0 if s["kind"] in ("lit", "pool") else 1); t.C[b] *= (1 - .60 * fall)[..., None]
    a = A[..., None]; t.C[b] = t.C[b] * (1 - a) + np.clip(pic, 0, 1.05) * a; t.A[b] = t.A[b] * (1 - A) + A


def burn(t, s):
    """Wick and flame."""
    (x, y), h, lean = s["q"][0], s["up"], s["glow"]; k = t.k; X, Y = (t.x - x) / h, (t.y - y) / h; bend = lean * np.clip(-Y / 29, 0, 1) ** 1.6 * 8; X = X - bend
    w = t.line([(x, y + 1.2 * h), (x + .1 * h, y - 3 * h), (x + .7 * h, y - 5.6 * h)], 1.7 * h); ember = np.exp(-np.hypot(X - .7, Y + 5.6) / 1.2)
    # the outline of a flame: round below, drawn out to a point above
    def body(y0, y1, r, p=.62): v = np.clip((Y - y1) / (y0 - y1), 0, 1); return r * (v ** p) * np.sqrt(np.clip(1 - v ** 5.5, 0, 1)) * 1.22
    def sheet(y0, y1, r, soft_): b = body(y0, y1, r); return step(-soft_, soft_, b - np.abs(X)) * step(y0 + .3, y0 - .3, Y) * step(y1 - .2, y1 + .8, Y)
    e = .5 / (k * h) * 2.2; out = sheet(-1.6, -29, 5.6, max(e, .32)); mid = sheet(-2.4, -23.5, 4.2, 1.0); core = sheet(-4.2, -17, 2.5, 1.2); low = np.exp(-((Y + 2.6) / 2.2) ** 2) * out
    pic = lin("#F9820E") * np.ones(t.x.shape + (3,), F); up = np.clip(-Y / 29, 0, 1); pic = pic * (1 - .30 * up[..., None] ** 2) + lin("#C93A06") * (.30 * up[..., None] ** 2)
    pic = pic * (1 - mid[..., None]) + lin("#FFCB3A") * mid[..., None]; pic = pic * (1 - core[..., None]) + lin("#FFF9DC") * core[..., None]; pic = pic * (1 - .55 * low[..., None]) + lin("#5A6FC4") * (.55 * low[..., None])
    a = out[..., None]; t.C = t.C * (1 - a) + pic * a; t.A = t.A * (1 - out) + out
    wa = w[..., None]; t.C = t.C * (1 - wa) + (lin("#2A1712") * (1 - ember[..., None]) + lin("#FF7A2A") * ember[..., None]) * wa; t.A = t.A * (1 - w) + w


def cast(t, S):
    L = lamps(S)
    for s in S: lay(t, s, L)
    return t


@lru_cache(4)
def whole(job): t = cast(Table(), fit(THINGS[job])); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
R, A_, T, M, N_, V, Q, I = "claret", "amber", "petrol", "moss", "night", "plum", "rose", "ivory"
_cloud = "22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82"

THINGS = dict(
    phone=crown(all_turned([wax(R, curve("5,54 7,38 27,23 62,15 97,23 117,38 119,54 104,54 97,49 84,47 62,46 40,47 27,49 20,54", True), runs=[(curve("52,17 47,27 47,37"), 7)]), *[p for x in (13, 111) for p in (wax(R, curve([(x - 23, 54), (x - 15, 47), (x + 15, 47), (x + 23, 54)], n=4) + arc(x, 67, 24, 0, 180, 24, 9)), wax(I, disc(x, 67, 21, 8), up=2.5), *[wax("ink", disc(x + a, 67 + b, 2.6, 1.7), up=1) for a, b in ((0, 0), (9.5, 0), (-9.5, 0), (5, 4), (-5, 4), (5, -4), (-5, -4))])]], -33), 52),
    messages=[wax(T, curve("38,4 66,7 78,26 72,46 50,55 33,54 17,68 20,51 5,41 3,20 16,8", True), runs=[(curve("22,9 20,18 21,29"), 7)]), pool(38, 8.6, 13, 3.4, T), flame(38, 8.6, 1.25), light(72, 70, .62, 26), wax(I, curve("66,40 94,44 107,60 103,80 90,89 95,107 75,94 54,93 38,81 36,60 46,45", True)), *[wax(R, disc(x, 69, 5), up=4) for x in (54, 71, 88)]],
    mail=[light(54, 50, .95, 34), wax(I, soft(3, 18, 102, 78, 9), cuts=[("4,95 43,57", 1.6), ("104,95 65,57", 1.6)]), wax(I, curve("9,18 54,17 99,18 106,22 104,28 84,47 64,63 54,67 44,63 24,47 4,28 2,22", True), glow=.92), wax(R, curve([at(54, 62, 14.5 + 1.6 * math.sin(a * 2.1), a * 30) for a in range(12)], True), up=5, glow=1.15, cuts=[(ring(54, 62, 8.6), 1.5)])],
    camera=[wax(R, soft(13, 17, 17, 16, 5), up=6), wax(N_, soft(34, 9, 42, 26, 8)), wax(N_, soft(2, 24, 104, 80, 15), runs=[(curve("83,27 85,36 84,50"), 7.5)]), pool(55, 11.5, 14, 3.2, N_), flame(55, 11.5, 1.25), light(54, 66, .62, 25), wax(I, disc(54, 65, 32, n=72), up=6), wax("ink", disc(54, 65, 25, n=60), up=3), wax("ink", disc(54, 65, 20, n=60), up=2), wax(T, disc(54, 65, 16.5, n=60), up=10, glow=.9), wax(A_, disc(57, 69, 7), up=4, glow=1.25), wax(I, turned(disc(47, 57.5, 4.4, 2.8), -38, 47, 57.5), up=2, glow=1.3)],
    clock=[*[wax(V, curve([(x, 84), (x - q, 103)]), w=11) for x, q in ((28, 8), (80, -8))], *[wax(A_, turned(arc(x, 27, 20, 180, 360) + [(x + 18, 32), (x - 18, 32)], q, x, 28)) for x, q in ((23, -38), (85, 38))], wax(V, soft(46, 7, 16, 14, 5)), wax(V, disc(54, 60, 45, n=72), runs=[(curve("70,20 74,30 73,42"), 7)]), wax(I, disc(54, 60, 33, n=60), up=4), *[wax("ink", disc(*at(54, 60, 26, a), 2.7), up=1.5) for a in range(0, 360, 90)], wax(R, "54,60 54,42", w=5.6), wax(R, "54,60 68,68", w=6.2), wax("ink", disc(54, 60, 4.4), up=3), pool(54, 8.6, 6.4, 2., V), flame(54, 8.6, 1.15)],
    weather=[light(72, 42, 1.25, 27), *[wax(A_, [at(72, 42, 22, a - 13), at(72, 42, 40, a - 2.5), at(72, 42, 40, a + 2.5), at(72, 42, 22, a + 13)], up=5) for a in range(0, 360, 36)], wax(A_, disc(72, 42, 24, n=60), up=11, glow=1.2), *[wax(T, rain(x, y, 6.8)) for x, y in ((25, 98), (50, 105), (75, 98))], wax(I, curve(_cloud, True), glow=.8)],
    settings=[wax(M, cog(45, 47, 45, 8), holes=[disc(45, 47, 12)], cuts=[(ring(45, 47, 25), 2)], runs=[(curve("58,14 61,24 60,34"), 7)]), flame(45, 3.5, 1.2), light(87, 88, .55, 20), wax(A_, cog(87, 88, 23, 7, .27), holes=[disc(87, 88, 7.5)], up=7)],
    music=[wax(V, "33,26 33,88", w=11), wax(V, "100,13 100,80", w=11), wax(V, curve([(27.5, 22), (64, 14), (105.5, 5)], n=8) + curve([(105.5, 29), (64, 38), (27.5, 46)], n=8), runs=[(curve("84,14 85,32 84,45"), 7)]), *[wax(V, turned(disc(x, y, 23, 17), -18, x, y), up=11) for x, y in ((21, 90), (88, 82))], pool(96, 8.4, 8.4, 2.4, V), flame(96, 8.4, 1.3)],
    coffee=[wax(Q, disc(46, 97, 47, 10), up=5), wax(Q, curve("76,46 97,42 105,58 98,75 74,81"), w=12), wax(Q, mir("40,30 40,54 36,78 28,95", 45, 6), runs=[(curve("22,38 21,49 22,62"), 8)]), wax(Q, disc(45, 31, 41, 12.5, n=72), holes=[disc(45, 31, 33, 8.4)], up=4), pool(45, 31.5, 33.5, 8.8, "coffee"), flame(45, 32, 1.45)],
    home=[light(54, 78, .85, 36), wax(I, soft(76, 8, 16, 42, 4), up=6), wax(I, soft(13, 46, 82, 61, 6)), wax(R, "50,1 58,1 109,52 107,61 99,65 9,65 1,61 -1,52", runs=[([(30, 60), (30, 71)], 7), ([(84, 60), (84, 68)], 6)], glow=.85), wax(R, arc(38, 84, 11, 180, 360) + [(49, 107), (27, 107)], up=4, glow=.7), lit(soft(61, 73, 24, 21, 3)), wax(R, "73,73 73,94", w=2.8, up=1.4, glow=.5), wax(R, "61,83.5 85,83.5", w=2.8, up=1.4, glow=.5), lit(disc(54, 38, 8.4)), wax(R, "54,30 54,46", w=2.4, up=1.2, glow=.5), wax(R, "46,38 62,38", w=2.4, up=1.2, glow=.5)],
    pets=[light(50, 70, 1., 34), wax(A_, curve("76,96 96,98 104,82 95,68 100,54"), w=12), wax(A_, curve("30,50 24,72 14,92 18,105 54,107 88,105 92,90 82,70 74,50", True), cuts=[(curve("42,107 41,92 44,84"), 1.7), (curve("62,107 63,92 60,84"), 1.7)]), wax(I, curve("52,58 64,62 66,76 52,86 38,76 40,62", True), up=5), wax(A_, curve("21,34 16,12 19,2 27,4 42,14 52,15 62,14 77,4 85,2 88,12 83,34 82,50 68,62 52,65 36,62 22,50", True), up=12), *[wax(Q, turned("-5,8 0,-7 5,8", a, 0, 0) and [(x + p, 17 + r) for p, r in turned([(-4.6, 7), (0, -8), (4.6, 7)], a, 0, 0)], up=3) for x, a in ((25, -16), (79, 16))], *[wax("ink", disc(x, 38, 4.6, 5.8), up=3) for x in (38, 66)], *[wax(I, disc(x - 1.5, 36, 1.4), up=1) for x in (38, 66)], wax(R, curve("48,46 56,46 54,50 52,51.5 50,50", True), up=2.4), *[wax("ink", curve([(52, 51), (52 + d * 2, 55), (52 + d * 7, 55)]), w=1.5, up=1) for d in (-1, 1)]],
    plants=[wax(M, curve("40,66 24,65 18,56 18,42"), w=13), wax(M, curve("68,56 84,55 90,46 90,32"), w=13), wax(M, soft(36, 12, 36, 74, 18), up=14, cuts=[(curve("45,20 43,44 45,80"), 1.8), (curve("63,20 65,44 63,80"), 1.8), ("54,18 54,80", 1.8)], runs=[]), pool(54, 13.6, 9, 2.7, M), flame(54, 13.6, 1.3), wax(R, mir("28,84 26,96 21,108", 54, 4)), wax(R, soft(20, 76, 68, 15, 6), up=7, runs=[([(74, 88), (74, 98)], 7)])],
)
STYLE = dict(name="Candlelight", has=tuple(THINGS), draw=draw, halo=.95)

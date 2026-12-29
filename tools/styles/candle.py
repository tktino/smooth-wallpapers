"""Candlelight: every app is a thing cast in colored wax, and the thing is a candle. A small flame stands on it, and the wax glows from inside: warm and almost clear near the flame, then its full color, deep and cool at the foot.
Its wick always stands in a small pool. Five things go without, because a flame would mean something wrong there: car, airplane, newspaper and people. They glow from within, and wax runs down them. Runs are real drops, with their own light edge and shadow.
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
           rose="#5C1C34 #CF5F7C #FF9E8C #FFE6BC", ivory="#A07C58 #E2CBA2 #FFE7B4 #FFF8DC", coffee="#180806 #57301C #B0622C #FFC878", water="#3673A8 #6FB2DC #B6E2F0 #F4FAEC", ink="#0B0D18 #262C44 #5C5A66 #C9A27A")
STOPS = (0, .36, .68, 1.)
LEFT = np.array([-.52, -.60, .61], F); HALF = LEFT + np.array([0, 0, 1], F); HALF /= np.linalg.norm(HALF)


def wax(c, poly, up=9., holes=(), w=0, runs=(), cuts=(), glow=1., cool=1.):
    """One cast piece. up: how high its rounded body rises; w: a rod along a path, so wide; runs: melted wax gone over the rim, (path, width); cuts: lines pressed into it, (path, width); glow: how much of the light reaches it."""
    return dict(kind="wax", c=c, q=P(poly), up=up, holes=[P(h) for h in holes], w=w, runs=[(P(a), b) for a, b in runs], cuts=[(P(a), b) for a, b in cuts], glow=glow, cool=cool)
def flame(x, y, k=1., lean=0.): return dict(wax("ivory", [(x, y)]), kind="flame", up=1.2 * k, glow=lean)                 # y: where its wick leaves the wax
def light(x, y, much=1., far=30.): return dict(wax("ivory", [(x, y)]), kind="light", up=far, glow=much)                   # a tea light within
def lit(poly, holes=()): return dict(wax("amber", poly, holes=holes), kind="lit")                                       # a pane with the light behind it
def on(S, x):
    """How high the topmost edge of a piece lies at x."""
    q = np.array(S["q"] + S["q"][:1]); a, b = q[:-1], q[1:]; m = (a[:, 0] - x) * (b[:, 0] - x) <= 0; a, b = a[m], b[m]; return float((a[:, 1] + (b[:, 1] - a[:, 1]) * (x - a[:, 0]) / np.where(b[:, 0] == a[:, 0], 1, b[:, 0] - a[:, 0])).min())
def crown(S, x, k=1.15, a=8., i=0): y = on(S[i], x) + 2.2; return [*S, pool(x, y, a, a * .28, S[i]["c"]), flame(x, y, k)]   # a pool on the top edge of piece i, and the flame in it
def drip(c, path, w, **k): return dict(wax(c, path, up=w * .8, w=w, **k), kind="run")                                    # a run of melted wax that ends in a drop
def pool(x, y, a, b, c, **k):
    """The hollow round the wick: a light lip, and in it wax that has melted."""
    if a < 20: a, b = a * 1.22, a * 1.22 * max(b / a, .34)
    return dict(wax(c, disc(x, y, a, b, 60), **k), kind="pool")


def moved(S, f, k=1.): return [dict(s, q=f(s["q"]), w=s["w"] * k, up=s["up"] * k, holes=[f(h) for h in s["holes"]], runs=[(f(a), b * k) for a, b in s["runs"]], cuts=[(f(a), b * k) for a, b in s["cuts"]]) for s in S]
def all_turned(S, deg, x=54, y=54): return moved(S, lambda q: turned(q, deg, x, y))
def fit(S, size=102):
    e = [(x + d * s["w"] / 2, y + d * s["w"] / 2) for s in S if s["kind"] != "light" for x, y in s["q"] for d in (-1, 1)] + [(x + a * s["up"], y + b * s["up"]) for s in S if s["kind"] == "flame" for x, y in s["q"] for a, b in ((-6, 0), (6, 0), (0, -29))] + [(a[-1][0] + d * w * .62, a[-1][1] + w * .8) for s in S for a, w in s["runs"] for d in (-1, 1)] + [(s["q"][-1][0], s["q"][-1][1] + s["w"] * .8) for s in S if s["kind"] == "run"]
    q = np.array(e); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- casting
def ramp(c, g):
    s = [lin(v) for v in WAX[c].split()]; return np.stack([np.interp(g, STOPS, [v[i] for v in s]) for i in range(3)], -1).astype(F)


def lamps(S): return [(s["q"][0][0], s["q"][0][1] - (7 * s["up"] if s["kind"] == "flame" else 0), 1.24 if s["kind"] == "flame" else s["glow"], 42. * s["up"] ** .5 if s["kind"] == "flame" else s["up"]) for s in S if s["kind"] in ("flame", "light")]


def lay(t, s, L):
    k = t.k; n = t.n
    if s["kind"] == "light": return
    if s["kind"] == "flame": return burn(t, s)
    m = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"], s["holes"])
    if s["kind"] == "run": (x, y), w = s["q"][-1], s["w"]; m = np.maximum.reduce([t.line(s["q"], w * .74), t.shape(disc(x, y, w * .60, w * .74)), t.shape(disc(x, y - w * .55, w * .47, w * .6))])
    if m.max() < .5: return
    if not s["w"] and s["kind"] == "wax" and s["up"] > 3: m = step(.38, .62, t.blur(m, 1.1 * k)) * step(0, .5, m)          # wax keeps no sharp corner
    ys, xs = np.nonzero(m > .5); e = round(6 * k); b = np.s_[max(ys.min() - e, 0):ys.max() + e, max(xs.min() - e, 0):xs.max() + e]; A = m[b]; X, Y = t.x[b], t.y[b]
    full = lambda v: np.pad(v, ((b[0].start, t.H - b[0].start - v.shape[0]), (b[1].start, t.W - b[1].start - v.shape[1]))); smooth = lambda v, w: t.blur(full(v), w * k)[b]
    f = _swell(A, k); u = s["up"] ** 2; z = np.sqrt(np.clip(u * (1 - np.exp(-f / u)), 0, None))
    groove = np.zeros_like(A)
    for a, w in s["cuts"]: groove = np.maximum(groove, t.line(a, w)[b])
    z = smooth(z - .9 * smooth(groove, .35), .55) + .030 * n["mid"][b]
    gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + gx ** 2 + gy ** 2); N = np.stack([-gx / l, -gy / l, 1 / l], -1); edge = edt(np.pad(A > .5, 1))[1:-1, 1:-1].astype(F) / k
    g = np.zeros_like(A); face = np.zeros_like(A)
    for x, y, much, far in L:
        dx, dy = x - X, y - Y; d = np.hypot(dx, dy * .92); fall = much * np.exp(-(d / far) ** 1.25); g = 1 - (1 - g) * (1 - np.clip(fall, 0, .97)); q = np.maximum(np.sqrt(dx ** 2 + dy ** 2 + 160), 1); face = np.maximum(face, np.clip((N[..., 0] * dx + N[..., 1] * dy + N[..., 2] * 9) / q, 0, 1) * np.clip(fall * 1.5, 0, 1))
    g = np.clip(g * s["glow"] * (.42 if s["c"] == "ink" else 1), 0, 1); thin = np.exp(-edge / 2.6)
    down = (Y - Y[A > .5].min()) / max(float(np.ptp(Y[A > .5])), 1); side = np.clip(N @ LEFT, 0, 1)
    tone = .15 + .80 * g + .13 * side + .20 * thin * g - .17 * down * s["cool"] - .16 * thin * (1 - g) - .10 * step(.0, .75, -N[..., 0] * -.6 - N[..., 1] * -.6) * (1 - g) + .012 * n["soft"][b] + .007 * n["mid"][b] + .006 * n["fine"][b]
    if s["kind"] == "pool": cx, cy = (Y[A > .5].min() + Y[A > .5].max()) / 2, X[A > .5].mean(); ry, rx = max(np.ptp(Y[A > .5]) / 2, .1), max(np.ptp(X[A > .5]) / 2, .1); far = np.hypot((X - cy) / rx, (Y - cx) / ry); small = rx < 20; tone = tone - .20 if s["c"] == "coffee" else (.44 if s["c"] == "ivory" else .56) + .30 * np.exp(-(far / .42) ** 2) - .10 * far
    if s["kind"] == "run": tone = tone + .13
    pic = ramp(s["c"], tone) * (1 - .40 * groove * (1 - .4 * g))[..., None]
    pic = pic + ramp(s["c"], np.clip(tone + .3, 0, 1)) * (.34 * face)[..., None]                                       # the flame shines on it from outside
    nh = np.clip(N @ HALF, 0, 1); pic = pic + np.array([1, .95, .88], F) * ((.05 * nh ** 9 + .17 * nh ** 46) * (1 - .5 * g))[..., None]
    if s["kind"] == "lit": d = np.exp(-edge / 3.); pic = lin("#FFF3B8") * (1 - d)[..., None] + lin("#FFA62E") * d[..., None]
    if s["kind"] == "pool":
        lip = step(.74, .84, far) if small else step(.93, .96, far); up = np.clip(-(Y - cx) / ry, -1, 1); inner = np.exp(-((far - (.70 if small else .91)) / (.09 if small else .03)) ** 2); pic = pic * (1 - .34 * inner * (.55 + .45 * up))[..., None] + np.array([1, .95, .82], F) * (.60 * np.exp(-((far - .52) / .10) ** 2) * step(-.15, -.75, up) * step(.2, .7, (X - cy) / rx))[..., None]      # the wall throws a shade, the melted wax a gloss
        if s["c"] != "coffee": pic = pic * (1 - lip)[..., None] + ramp(s["c"], np.clip(.97 - .10 * up, 0, 1)) * lip[..., None]
    pic = pic * (1 - .34 * np.exp(-(edge / .55) ** 2) * (1 - .5 * g))[..., None]                                          # a deep rim, for light grounds
    if s["kind"] == "run":                                                                                               # thick: light along its left side, one clear spot on the drop, and it grows out of the rim
        (x, y), w = s["q"][-1], s["w"]; pic = pic + ramp(s["c"], np.clip(tone + .42, 0, 1)) * (.55 * np.exp(-((edge - .26 * w * .74) / (.13 * w)) ** 2) * step(.1, .6, -N[..., 0]))[..., None] + np.array([1, .96, .88], F) * (.62 * np.exp(-(((X - x + .20 * w) / (.13 * w)) ** 2 + ((Y - y + .18 * w) / (.20 * w)) ** 2)))[..., None]; A = A * step(s["q"][0][1] - .3 * w, s["q"][0][1] + .55 * w, Y)
        sh = np.clip(np.roll(t.blur(m, .8 * k), (round(1.1 * k), round(1.3 * k)), (0, 1))[b], 0, 1) * (1 - A) * step(s["q"][0][1], s["q"][0][1] + w, Y); t.C[b] *= (1 - .42 * sh)[..., None]
    fall = np.clip(np.roll(t.blur(m, 1.5 * k), (round(1.5 * k), round(.7 * k)), (0, 1))[b] * 1.1, 0, 1) * (1 - A) * (0 if s["kind"] in ("lit", "pool") else 1); t.C[b] *= (1 - .60 * fall)[..., None]
    a = A[..., None]; t.C[b] = t.C[b] * (1 - a) + np.clip(pic, 0, 1.05) * a; t.A[b] = t.A[b] * (1 - A) + A
    for a, w in s["runs"]: lay(t, drip(s["c"], a, w, glow=s["glow"], cool=s["cool"]), L)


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
R, A_, T, M, N_, V, Q, I, W_ = "claret", "amber", "petrol", "moss", "night", "plum", "rose", "ivory", "water"
_cloud = "22,80 7,75 2,60 13,47 26,46 35,31 53,28 68,38 73,49 90,49 102,61 98,75 84,81 54,82"
def _at(q, k, x, y): return [((a - 54) * k + x, (b - 54) * k + y) for a, b in P(q)]
def _bust(x, y, k, c, d, runs=(), hair="coffee"):
    """Head and shoulders without a face: x, y the middle of the head."""
    f = lambda q: [((a - 54) * k + x, (b - 28) * k + y) for a, b in P(q)]; return [wax(c, f(curve("6,107 8,84 24,68 42,61 66,61 84,68 100,84 102,107", True, 6)), up=11 * k ** .5, runs=[(f(a), b * k) for a, b in runs]), wax(I, f(curve("40,52 68,52 72,64 54,76 36,64", True)), up=6 * k), wax(d, f(disc(54, 29, 22, 25)), up=13 * k ** .5), wax(hair, f(arc(54, 29, 25, 172, 368, 30, 28) + curve([(76, 27), (68, 19), (56, 21), (43, 17), (34, 24), (30, 33)], n=5)), up=8 * k ** .5, glow=.75)]
def _ticket(x, y, w, h): return soft(x, y, w, h, 5)[:14] + [p for p in arc(x + w * .7, y + h, 5.4, 0, -180, 9)] + soft(x, y, w, h, 5)[14:] + [p for p in arc(x + w * .7, y, 5.4, 180, 0, 9)]
def _petal(x, y, l, w, a, c, **k): return wax(c, turned(curve([(x, y), (x - w, y - l * .45), (x - w * .5, y - l * .85), (x, y - l), (x + w * .5, y - l * .85), (x + w, y - l * .45)], True), a, x, y), **k)
_two = lambda x: 108 - x

THINGS = dict(
    phone=crown(all_turned([wax(R, curve("5,54 7,38 27,23 62,15 97,23 117,38 119,54 104,54 97,49 84,47 62,46 40,47 27,49 20,54", True)), *[p for x in (13, 111) for p in (wax(R, curve([(x - 23, 54), (x - 15, 47), (x + 15, 47), (x + 23, 54)], n=4) + arc(x, 67, 24, 0, 180, 24, 9)), wax(I, disc(x, 67, 21, 8), up=2.5), *[wax("ink", disc(x + a, 67 + b, 2.6, 1.7), up=1) for a, b in ((0, 0), (9.5, 0), (-9.5, 0), (5, 4), (-5, 4), (5, -4), (-5, -4))])]], -33) + [drip(R, curve("33,26 32,34 32,45"), 7.4)], 52),
    messages=[*crown([wax(T, curve("38,4 66,7 78,26 72,46 50,55 33,54 17,68 20,51 5,41 3,20 16,8", True), runs=[(curve("17,10 15,22 15,36"), 7.4)])], 40, 1.2, 12), light(72, 70, .62, 26), wax(I, curve("66,40 94,44 107,60 103,80 90,89 95,107 75,94 54,93 38,81 36,60 46,45", True)), *[wax(R, disc(x, 69, 5), up=4) for x in (54, 71, 88)]],
    mail=[wax(I, soft(3, 18, 102, 80, 9), cuts=[("4,97 40,60", 1.6), ("104,97 68,60", 1.6)], glow=.8), wax(I, curve("9,18 54,17 99,18 106,22 104,28 84,48 64,66 54,70 44,66 24,48 4,28 2,22", True), glow=.72), wax(R, curve([at(54, 68, 17.5 + 1.7 * math.sin(a * 2.1), a * 30) for a in range(12)], True), up=6, glow=.62, runs=[(curve("62,78 63,85 63,92"), 7)]), pool(54, 65.5, 11, 5.4, R), flame(54, 66, 1.16)],
    camera=[wax(R, soft(13, 17, 17, 16, 5), up=6, glow=.7), *crown([wax(N_, soft(34, 9, 42, 26, 8))], 55, 1.25, 14), wax(N_, soft(2, 24, 104, 80, 15), runs=[(curve("92,25 93,36 92,50"), 7.4)]), wax(I, disc(54, 65, 32, n=72), up=6), wax("ink", disc(54, 65, 25, n=60), up=3), wax("ink", disc(54, 65, 20, n=60), up=2), wax(T, disc(54, 65, 16.5, n=60), up=10, glow=.9), wax(A_, disc(57, 69, 7), up=4, glow=1.25), wax(I, turned(disc(47, 57.5, 4.4, 2.8), -38, 47, 57.5), up=2, glow=1.3)],
    photos=[light(74, 44, .8, 26), wax(W_, soft(12, 20, 84, 72, 4), up=4, glow=.45), wax(A_, disc(74, 46, 9.5), up=6, glow=1.3), wax(M, curve("6,94 22,68 36,52 52,68 74,96", n=6), up=9), wax(T, curve("28,96 50,79 70,64 88,75 106,96", n=6), up=9), *crown([wax(V, soft(2, 10, 104, 90, 11), holes=[soft(17, 26, 74, 58, 5)], runs=[(curve("22,11 22,22 22,35"), 7)])], 54, 1.15, 9)],
    maps=[wax(I, "3,38 37,26 71,38 105,26 105,94 71,106 37,94 3,106", up=6, cuts=[("37,26 37,94", 1.7), ("71,38 71,106", 1.7)], runs=[(curve("10,37 10,46 10,55"), 6.4)]), wax(T, curve("8,76 22,68 31,75 31,87 8,96", True), up=3), wax(M, curve("77,82 88,76 100,74 100,86 77,96", True), up=3), *crown([wax(R, arc(56, 32, 26, 155, 385, 30) + [(58.5, 86), (53.5, 86)], up=11)], 56, 1.1, 8), wax(I, disc(56, 32, 10.5), up=4)],
    calendar=[*crown([wax(R, soft(5, 14, 98, 92, 10))], 54, 1.15, 10), wax(I, soft(10, 40, 88, 61, 7), up=5), drip(R, "20,36 20,54", 7), *[wax(A_, [(x, 24), (x, 6)], w=8, up=6) for x in (22, 86)], wax(R, "38,61 46,54 46,90", w=7.6, up=4), wax(R, "60,54.5 80,54.5 68,90", w=7.6, up=4)],
    clock=[*[wax(V, curve([(x, 84), (x - q, 103)]), w=11) for x, q in ((28, 8), (80, -8))], *[wax(A_, turned(arc(x, 27, 20, 180, 360) + [(x + 18, 32), (x - 18, 32)], q, x, 28)) for x, q in ((23, -38), (85, 38))], *crown([wax(V, soft(45, 7, 18, 15, 5))], 54, 1.15, 7.4), wax(V, disc(54, 60, 45, n=72), runs=[(curve("82,27 87,38 88,51"), 7)]), wax(I, disc(54, 60, 33, n=60), up=4), *[wax("ink", disc(*at(54, 60, 26, a), 2.7), up=1.5) for a in range(0, 360, 90)], wax(R, "54,60 54,42", w=5.6), wax(R, "54,60 68,68", w=6.2), wax("ink", disc(54, 60, 4.4), up=3)],
    weather=[*crown([wax(A_, disc(72, 42, 25, n=60), up=11, glow=.74)], 72, 1.15, 8.4), *[wax(A_, [at(72, 42, 23, a - 13), at(72, 42, 41, a - 2.5), at(72, 42, 41, a + 2.5), at(72, 42, 23, a + 13)], up=5, glow=.6) for a in (-140, -48, -12, 24)], *[wax(W_, rain(x, y, 7.2), glow=1.2, cool=.4) for x, y in ((25, 98), (50, 105), (75, 98))], wax(I, curve(_cloud, True), glow=.8, runs=[(curve("19,47 17,54 17,64"), 7)])],
    settings=[*crown([wax(M, cog(45, 47, 45, 8), holes=[disc(45, 47, 12)], cuts=[(ring(45, 47, 25), 2)], runs=[(curve("72,16 74,25 74,36"), 7.4)])], 45, 1.2, 7), light(87, 88, .55, 20), wax(A_, cog(87, 88, 23, 7, .27), holes=[disc(87, 88, 7.5)], up=7)],
    store=[light(54, 80, .7, 40), wax(I, soft(10, 38, 88, 68, 6)), lit(soft(18, 58, 40, 28, 4)), wax(N_, soft(67, 56, 21, 50, 5), up=5, glow=.7), wax(A_, disc(72, 82, 2.6), up=2), *[wax((R, I)[i % 2], [(13 + 16.4 * i, 14), (29.4 + 16.4 * i, 14), (43.2 + 21.6 * i - 21.6 + .4, 42)] + arc(11 + 21.6 * i, 42, 11, 0, 180, 14), up=9) for i in range(5)], *crown([wax(R, soft(8, 4, 92, 14, 6), up=8)], 54, 1.15, 9), drip(R, "99,46 99,62", 7)],
    notes=[wax(I, soft(4, 14, 76, 91, 8), cuts=[([(14, y), (l, y)], 2) for y, l in ((48, 66), (64, 56), (80, 66))], glow=.9), wax(T, soft(2, 10, 80, 22, 8), runs=[("12,26 12,42", 7)]), *all_turned([wax(A_, soft(68, 28, 19, 70, 4), up=8, cuts=[("74.5,30 74.5,90", 1.2), ("80.5,30 80.5,90", 1.2)]), wax(R, soft(67, 90, 21, 13, 5), up=7), wax(I, "68,31 87,31 79.5,10 75.5,10", up=6)], 14, 77, 60), pool(88.4, 11, 4.4, 1.9, I), flame(88.4, 11, 1.15)],
    calculator=[*crown([wax(N_, soft(12, 4, 84, 104, 13), runs=[("20,8 20,20", 6.6)])], 54, 1.15, 10), lit(soft(28, 16, 58, 19, 5)), *[wax(R if i == 2 and j == 2 else (A_ if i == 2 else I), soft(21 + 23.5 * i, 43 + 20 * j, 19, 15, 6), up=5) for i in range(3) for j in range(3)]],
    games=[*crown([wax(V, curve("22,26 40,29 54,31 68,29 86,26 101,42 108,74 98,90 84,82 72,69 54,67 36,69 24,82 10,90 0,74 7,42", True), up=13)], 54, 1.25, 9), wax(I, "19,48 41,48", w=8.6, up=5), wax(I, "30,37 30,59", w=8.6, up=5), *[wax(c, disc(x, y, 5.8), up=5) for x, y, c in ((78, 38, A_), (89, 48, R), (67, 48, I), (78, 58, T))], drip(V, "100,48 101,68", 7)],
    health=[wax(R, curve("54,24 66,8 86,6 102,20 103,44 84,74 54,103 24,74 5,44 6,20 22,6 42,8", True, 8), up=14, runs=[(curve("86,10 88,20 88,32"), 7.4)]), wax(I, "19,55 35,55 44,38 55,72 65,55 89,55", w=6, up=4), pool(54, 24.5, 9, 3, R), flame(54, 24.5, 1.25)],
    contacts=[light(54, 62, .9, 34), *_bust(54, 28, 1, T, I, [(curve("20,72 16,80 15,93"), 8), (curve("86,71 89,77 90,86"), 7)])],
    wallet=[wax(I, turned(soft(40, 12, 52, 40, 4), 6, 60, 40), up=5), wax(A_, disc(83, 26, 10), up=5), *crown([wax(M, soft(3, 30, 102, 72, 13), up=11, runs=[("16,32 16,50", 7.4)])], 32, 1.2, 10), wax(M, soft(66, 51, 42, 30, 12), up=9), wax(A_, disc(80, 66, 5.4), up=4)],
    bank=[light(54, 66, .8, 32), wax(N_, soft(12, 42, 84, 44, 3), up=4, glow=.7), *[wax(I, [(x, 48), (x, 82)], w=13, up=8) for x in (16, 41.5, 66.5, 92)], *crown([wax(I, "46,7 62,7 106,31 106,42 2,42 2,31", up=10)], 54, 1.15, 8), wax(A_, disc(54, 27, 6), up=4), wax(I, soft(5, 82, 98, 11, 4), up=6), wax(N_, soft(0, 92, 108, 14, 5), up=7), drip(I, "7,36 7,54", 6.6)],
    shopping=[wax(R, curve("28,44 28,14 38,-2 54,-8 70,-2 80,14 80,44"), w=7.4), wax(Q, curve("10,40 16,33 54,30 92,33 98,40 103,68 105,98 100,105 54,107 8,105 3,98 5,68", True), up=12, runs=[(curve("88,40 90,52 90,66"), 8)]), pool(54, 40, 40, 7.4, Q), flame(54, 40.5, 1.3)],
    food=[*[wax("ink", curve([(54 + d * 42, 54), (54 + d * 58, 53), (54 + d * 58, 70), (54 + d * 42, 69)]), w=8.6) for d in (-1, 1)], wax(R, mir("45,42 45,70 44,92 40,102", 54, 5), up=13), wax(I, curve("5,42 14,31 34,24 54,22 74,24 94,31 103,42", n=8) + arc(54, 42, 49, 0, 180, 30, 5), runs=[(curve("82,34 86,43 86,56"), 7.4)]), *crown([wax(A_, mir("9,8 9,16 7,24", 54, 2), up=6)], 54, 1.2, 9)],
    flights=[light(54, 50, 1., 40), *all_turned([wax(T, "50,40 3,64 2,75 50,66 58,66 106,75 105,64 58,40", up=7), wax(T, "49,88 32,100 33,108 54,103 75,108 76,100 59,88", up=6), wax(I, curve("54,0 63,12 65,40 61,80 56,107 52,107 47,80 43,40 45,12", True), up=10), lit(curve("47,18 54,12 61,18 60,25 48,25", True)), *[lit(disc(x, y, 1.9)) for x in (48.5, 59.5) for y in (36, 45, 54, 63)]], 38), drip(T, "80,91 80,109", 7), drip(T, "16,40 16,52", 6)],
    travel=[wax(R, curve("38,30 37,10 44,4 64,4 71,10 70,30"), w=9), pool(54, 1.4, 8, 2.3, R), wax(A_, soft(4, 24, 100, 80, 14), up=12), *[wax(R, soft(x, 23, 13, 82, 3), up=5) for x in (20, 75)], *[wax(I, soft(x + 1.5, 52, 10, 13, 3), up=3) for x in (20, 75)], *[wax("ink", soft(x, 101, 14, 7, 3), up=4) for x in (14, 80)], flame(54, 1.8, 1.2), drip(A_, "54,26 54,46", 8)],
    car=[light(54, 56, 1., 40), wax(R, curve("15,56 26,28 40,14 70,14 85,28 97,56", n=6), up=10), lit(curve("27,50 35,31 44,23 51,23 51,50", n=3)), lit(curve("58,50 58,23 68,23 78,31 87,50", n=3)), wax(R, curve("3,60 12,48 32,46 80,46 100,52 107,64 105,80 92,86 14,86 2,78", True), up=12, runs=[("54,47 54,66", 7.4)]), lit(disc(102, 62, 4.4, 5)), wax(I, "36,74 74,74", w=4.4, up=3), *[q for x in (26, 83) for q in (wax("ink", disc(x, 86, 17), up=8), wax(I, disc(x, 86, 7.4), up=4))], drip(R, "17,54 14,68", 6.4)],
    train=[light(82, 46, .8, 22), *crown([wax("ink", "12,20 36,20 32,46 17,46", up=8)], 24, 1.25, 11), wax(M, soft(4, 40, 72, 40, 17), up=13, cuts=[("40,40 40,80", 2)]), wax(A_, disc(53, 40, 8, 7), up=5), wax(R, soft(62, 24, 41, 58, 5), up=9), lit(soft(71, 34, 23, 20, 4)), wax(R, soft(56, 13, 53, 13, 6), up=7, runs=[("102,20 102,37", 6.6)]), wax(A_, disc(7, 58, 5.4, 7), up=4, glow=1.3), wax("ink", soft(2, 76, 104, 11, 5), up=5), *[q for x, y, a in ((20, 93, 14), (50, 93, 14), (85, 90, 18)) for q in (wax(R, disc(x, y, a), up=7), wax(A_, disc(x, y, a * .42), up=4))]],
    fitness=[wax(N_, curve("28,56 26,30 32,14 54,9 76,14 82,30 80,56"), w=13), pool(54, 4.4, 8.6, 2.5, N_), wax(N_, curve("54,38 78,44 92,62 90,86 76,103 54,105 32,103 18,86 16,62 30,44", True), up=16, runs=[(curve("28,49 25,60 25,72"), 8)]), wax(A_, disc(54, 75, 19), up=5, cuts=[(ring(54, 75, 12), 1.8)]), flame(54, 4.8, 1.25)],
    news=[light(50, 40, 1., 42), *all_turned([wax(I, soft(20, 12, 84, 92, 7), up=8, glow=.7), wax(I, soft(6, 5, 86, 98, 7), up=9), wax(N_, "18,19 80,19", w=9, up=4), wax(R, soft(16, 34, 34, 34, 4), up=5), *[wax(N_, q, w=4, up=2) for q in ("59,38 80,38", "59,50 80,50", "59,62 80,62", "18,80 80,80", "18,91 64,91")]], -9), drip(I, "95,24 95,42", 7.4), drip(R, "30,64 30,78", 6)],
    books=[wax(N_, soft(4, 78, 98, 26, 7), up=9), wax(I, soft(88, 82, 16, 18, 2), up=3, cuts=[("90,88 104,88", 1), ("90,94 104,94", 1)]), wax(M, soft(12, 51, 92, 26, 7), up=9), wax(I, soft(8, 55, 16, 18, 2), up=3, cuts=[("8,61 22,61", 1), ("8,67 22,67", 1)]), *crown([wax(R, soft(8, 24, 88, 26, 7), up=9, runs=[("26,27 26,58", 8)])], 52, 1.25, 13), wax(I, soft(82, 28, 16, 18, 2), up=3, cuts=[("84,34 98,34", 1), ("84,40 98,40", 1)]), *[wax(A_, [(x, y), (x, y + 18)], w=4, up=3) for x, y in ((66, 28), (74, 28), (40, 55), (92, 55), (20, 82), (70, 82))]],
    recorder=[*crown([wax(T, soft(2, 6, 104, 98, 14), runs=[("12,10 12,28", 7)])], 54, 1.15, 10), wax("coffee", "18,21 88,21", w=3, up=1.5), *[q for x, a, h, u in ((34, 30, 25, 14), (83, 0, 15, 11)) for q in (wax("coffee", disc(x, 42, h, n=60), up=3), wax(I, disc(x, 42, u), up=5), *[wax("coffee", disc(*at(x, 42, u * .57, a + b), u * .21), up=1.5) for b in (0, 120, 240)])], *[wax(c, soft(11 + 17 * i, 80, 14, 15, 4), up=5) for i, c in enumerate((R, I, I))], lit(soft(66, 78, 31, 18, 4)), wax(R, "79,94 88,83", w=2.6, up=1.4)],
    podcasts=[wax(V, curve("26,102 30,95 54,92 78,95 82,102 54,106", True), up=6), wax(A_, "54,78 54,96", w=9), wax(A_, curve("20,42 24,64 38,77 54,80 70,77 84,64 88,42"), w=7.6), *crown([wax(V, soft(32, 1, 44, 68, 21), up=13, cuts=[([(32, y), (54, y + 3), (76, y)], 1.8) for y in (18, 27, 36)], runs=[])], 54, 1.25, 10), wax(I, soft(30, 46, 48, 9, 4), up=5), drip(V, "38,14 37,33", 7)],
    radio=[wax("ink", "82,30 100,4", w=3.6, up=2), wax(R, disc(100, 4, 4.6), up=3), *crown([wax(A_, soft(2, 28, 104, 76, 15), up=11, runs=[("13,32 13,50", 7.4)])], 40, 1.25, 11), wax(I, disc(36, 66, 25), up=6, cuts=[(ring(36, 66, 17), 1.7), (ring(36, 66, 9), 1.7)]), lit(soft(70, 39, 29, 14, 4)), wax(R, "90,40 90,52", w=2.6, up=1.4), wax(R, disc(85, 78, 13), up=6), wax(I, "85,78 90,70", w=3, up=2)],
    tv=[*[wax(A_, [(x, 86), (x - q, 104)], w=9) for x, q in ((26, 7), (82, -7))], wax(W_, soft(12, 32, 62, 50, 8), up=4, glow=.45), wax(A_, disc(58, 47, 7), up=4, glow=1.4), wax(N_, curve("8,86 24,66 40,58 56,70 78,86", n=6), up=6, glow=.5), *crown([wax(M, soft(2, 20, 104, 74, 15), holes=[soft(14, 33, 58, 47, 9)])], 54, 1.2, 11), *[wax(A_, disc(89, y, 5.6), up=5) for y in (43, 60)], drip(M, "20,23 20,42", 7)],
    translate=[*crown([wax(Q, curve("34,2 60,5 70,24 64,44 44,52 28,51 13,65 16,48 2,38 1,18 14,6", True), glow=.68)], 36, 1.15, 10), *[wax(I, q, w=5.4, up=3) for q in ("20,42 34,13 48,42", "26,33 42,33")], wax(N_, curve("72,42 98,46 108,62 104,82 92,90 97,107 78,95 58,94 42,83 39,62 50,47", True), up=10), *[wax(I, q, w=4.8, up=3) for q in ("73,49 73,54", "55,60 92,60", curve("83,61 76,74 57,86"), curve("64,61 71,74 90,86"))]],
    school=[wax(N_, curve("26,48 26,78 38,89 54,92 70,89 82,78 82,48", n=6), up=9), wax(N_, "50,13 58,13 107,38 107,43 58,69 50,69 1,43 1,38", up=6, glow=1.1), wax(A_, curve("54,41 82,46 95,54 95,76"), w=4), wax(A_, curve("91,74 99,74 104,97 95,100 86,97", True), up=5), pool(54, 40, 13, 6, N_), flame(54, 40.6, 1.3), drip(N_, "30,56 30,73", 7)],
    drawing=[wax(I, curve("50,12 82,18 103,40 101,70 83,80 68,79 62,88 66,100 48,106 18,95 2,70 4,38 22,18", True), holes=[disc(80, 62, 8)]), *[wax(c, disc(x, y, a, a * .88), up=6) for x, y, a, c in ((25, 44, 11, R), (21, 69, 10.5, T), (41, 86, 10.5, M), (79, 38, 10, V))], wax(A_, disc(50, 29, 14, 11), up=6, runs=[(curve("54,37 55,45 55,53"), 7)]), pool(50, 27, 9.6, 5.6, A_), flame(50, 27.6, 1.2)],
    recipes=[*[wax(A_, turned(q, 24, 78, 40), w=4.6, up=3, glow=.55) for q in (curve("76,40 60,12 64,-12 78,-18 92,-12 96,12 80,40"), curve("77,40 71,10 73,-10 78,-18 83,-10 85,10 79,40"))], wax(A_, turned([(78, 34), (78, 60)], 24, 78, 40), w=9), wax(T, mir("48,42 46,66 34,88 22,100", 54, 6), up=13, runs=[(curve("20,54 21,64 23,76"), 8)]), wax(T, disc(54, 42, 50, 13, n=72), holes=[disc(54, 42, 42, 9)], up=4), pool(54, 42.5, 42.5, 9.4, I), flame(40, 43, 1.4)],
    music=[wax(V, "33,26 33,88", w=11), wax(V, "100,13 100,80", w=11), *crown([wax(V, curve([(27.5, 22), (64, 14), (105.5, 5)], n=8) + curve([(105.5, 29), (64, 38), (27.5, 46)], n=8), glow=1.1)], 90, 1.2, 9), drip(V, "62,30 62,51", 7.4), *[wax(V, turned(disc(x, y, 23, 17), -18, x, y), up=11, cool=.5) for x, y in ((21, 90), (88, 82))]],
    coffee=[wax(Q, disc(46, 97, 47, 10), up=5), wax(Q, curve("76,46 97,42 105,58 98,75 74,81"), w=12), wax(Q, mir("40,30 40,54 36,78 28,95", 45, 6), glow=1.12, runs=[(curve("20,40 20,52 22,66"), 8.4)]), wax(Q, disc(45, 31, 41, 12.5, n=72), holes=[disc(45, 31, 33, 8.4)], up=4, glow=1.1), pool(45, 31.5, 33.5, 8.8, "coffee"), flame(45, 32, 1.4)],
    tickets=[light(38, 76, .9, 30), light(44, 44, .5, 38), wax(V, turned(_ticket(8, 14, 90, 42), -14, 50, 40), up=6, cuts=[(turned([(71, y), (71, y + 4)], -14, 50, 40), 2) for y in (24, 32, 40)]), drip(V, "91,27 91,47", 7), wax(A_, turned(_ticket(8, 54, 94, 46), 6, 57, 76), up=7, cuts=[(turned([(74, y), (74, y + 4)], 6, 57, 76), 2) for y in (64, 72, 80, 88)]), wax(R, turned(curve([at(42, 78, (6, 12)[i % 2], i * 36 - 90) for i in range(10)], True, 3), 6, 57, 76), up=4), drip(A_, "98,66 98,82", 7)],
    flashlight=[wax(N_, soft(34, 48, 40, 60, 9), up=12, cuts=[("34,92 74,92", 2), ("34,98 74,98", 2)]), wax(R, soft(47, 60, 14, 20, 7), up=6), wax(N_, curve("24,22 26,36 36,50 72,50 82,36 84,22", n=6), up=11), wax(A_, mir("37,14 37,24", 54, 9), up=8, runs=[(curve("78,28 79,38 79,50"), 8)]), wax(A_, disc(54, 14, 37, 10, n=72), holes=[disc(54, 14, 30, 7)], up=4), pool(54, 14.4, 30.5, 7.3, I), flame(54, 15, 1.5)],
    compass=[wax(M, ring(54, 9, 8.4), w=6.4), pool(54, 1.6, 7, 2.2, M), wax(M, disc(54, 61, 46, n=72), holes=[disc(54, 61, 33, n=48)], runs=[(curve("88,31 93,42 95,55"), 7)]), wax(I, disc(54, 61, 34), up=5), *[wax("ink", [at(54, 61, 29, a), at(54, 61, 25, a)], w=3.4, up=1.4) for a in range(0, 360, 90)], wax(R, turned("54,35 62.5,61 45.5,61", 38, 54, 61), up=5), wax(N_, turned("54,87 62.5,61 45.5,61", 38, 54, 61), up=5), wax(A_, disc(54, 61, 4.4), up=3), flame(54, 2, 1.2)],
    scanner=[light(54, 56, .7, 28), *crown([wax(I, soft(20, 12, 68, 84, 7), up=6, cuts=[([(31, y), (l, y)], 2) for y, l in ((30, 66), (40, 76), (72, 76), (82, 60))])], 54, 1.2, 10), *[wax(N_, [(54 + a * 48, 54 + b * 24), (54 + a * 48, 54 + b * 43)] + [(54 + a * 43, 54 + b * 48), (54 + a * 28, 54 + b * 48)], w=10, glow=.45) for a in (-1, 1) for b in (-1, 1)], wax(R, "5,56 103,56", w=10, glow=1.2), drip(R, "82,58 82,74", 7)],
    passwords=crown(all_turned([wax(A_, disc(54, 30, 29, n=60), holes=[disc(54, 30, 13)], up=11), wax(A_, soft(46, 50, 16, 62, 6), up=9), wax(A_, soft(58, 84, 18, 10, 4), up=7), wax(A_, soft(58, 99, 14, 10, 4), up=7), wax(R, disc(54, 57, 13, 6), up=6)], -42), 34, 1.2, 9) + [drip(A_, "17,30 17,48", 8)],
    security=[wax(A_, curve("30,54 30,28 40,13 54,9 68,13 78,28 78,54"), w=13), pool(54, 4.2, 9, 2.6, A_), wax(T, soft(7, 48, 94, 60, 15), up=12, runs=[("20,51 20,70", 8)]), wax(A_, soft(40, 59, 28, 38, 12), up=6), wax("ink", disc(54, 72, 5.6), up=2), wax("ink", "52,72 56,72 58.4,88 49.6,88", up=2), flame(54, 4.6, 1.25)],
    assistant=[wax(R, curve("30,20 30,-4 40,-16 54,-20 68,-16 78,-4 78,20"), w=6.6), lit(soft(22, 28, 64, 62, 10)), wax(I, soft(40, 72, 28, 20, 4), up=7, glow=1.2), pool(54, 72.5, 13.4, 3.6, I), flame(54, 73, 1.1), *[wax(R, [(x, 26), (x, 92)], w=7) for x in (20, 88)], wax(R, curve("12,32 20,22 38,12 70,12 88,22 96,32 54,34", True, 4), up=9, runs=[("78,26 78,44", 7)]), wax(R, soft(10, 88, 88, 19, 7), up=9), wax(A_, disc(54, 97.5, 5), up=4)],
    search=[wax(V, "76,76 98,98", w=19), wax(A_, "72,72 78,78", w=14), wax(W_, disc(43, 43, 32), up=6, glow=.62, cool=.3), *crown([wax(A_, disc(43, 43, 42, n=72), holes=[disc(43, 43, 29, n=48)], runs=[(curve("8,40 8,52 11,66"), 7)])], 43, 1.2, 9), wax("ivory", turned(curve("22,40 26,28 38,21"), 0), w=4, up=2, glow=1.4)],
    downloads=[wax(N_, curve("9,66 9,96 16,103 92,103 99,96 99,66"), w=13), *crown([wax(M, "40,4 68,4 68,40 88,40 54,82 20,40 40,40", up=11)], 54, 1.25, 12), drip(M, "76,42 76,58", 8)],
    cloud=[*crown([wax(I, _at(curve(_cloud, True), .74, 70, 30), glow=.9)], 70, 1.15, 9), wax(W_, _at(curve(_cloud, True), .92, 47, 71), runs=[(_at("84,60 86,68 86,78", .92, 47, 71), 8)], glow=.95)],
    home=[light(54, 78, .85, 36), *crown([wax(A_, soft(75, 8, 18, 42, 4), up=6, glow=.8)], 84, 1., 8), wax(I, soft(13, 46, 82, 61, 6)), wax(R, "50,1 58,1 109,52 107,61 99,65 9,65 1,61 -1,52", glow=.85), drip(R, [(26, 60), (26, 76)], 7), drip(R, [(90, 60), (90, 71)], 6), wax(R, arc(42, 84, 11, 180, 360) + [(53, 107), (31, 107)], up=4, glow=.7), lit(soft(62, 73, 24, 21, 3)), wax(R, "74,74 74,93", w=2.8, up=1.4, glow=.5), lit(disc(54, 37, 8.6))],
    people=[light(50, 70, .9, 36), *_bust(76, 26, .84, Q, I, [(curve("88,74 92,81 92,92"), 8)], "amber"), *_bust(36, 40, .90, N_, I, [(curve("22,71 18,79 17,93"), 8)])],
    pets=[light(50, 74, .8, 32), wax(A_, curve("76,96 96,98 104,82 95,68 100,54"), w=12), wax(A_, curve("30,50 24,72 14,92 18,105 54,107 88,105 92,90 82,70 74,50", True), cuts=[(curve("42,107 41,92 44,84"), 1.7), (curve("62,107 63,92 60,84"), 1.7)]), wax(I, curve("52,58 64,62 66,76 52,86 38,76 40,62", True), up=5), wax(A_, curve("21,34 16,12 19,2 27,4 42,14 52,15 62,14 77,4 85,2 88,12 83,34 82,50 68,62 52,65 36,62 22,50", True), up=12, glow=.82), *[wax(Q, [(x + p, 17 + r) for p, r in turned([(-4.6, 7), (0, -8), (4.6, 7)], a, 0, 0)], up=3) for x, a in ((25, -16), (79, 16))], *[wax("ink", disc(x, 38, 4.6, 5.8), up=3) for x in (38, 66)], *[wax(I, disc(x - 1.5, 36, 1.4), up=1) for x in (38, 66)], wax(R, curve("48,46 56,46 54,50 52,51.5 50,50", True), up=2.4), *[wax("ink", curve([(52, 51), (52 + d * 2, 55), (52 + d * 7, 55)]), w=1.5, up=1) for d in (-1, 1)], pool(52, 16.4, 10, 3.2, A_), flame(52, 16.8, 1.1)],
    plants=[wax(M, curve("40,66 24,65 18,56 18,42"), w=13), wax(M, curve("68,56 84,55 90,46 90,32"), w=13), wax(M, soft(36, 12, 36, 74, 18), up=14, cuts=[(curve("45,20 43,44 45,80"), 1.8), (curve("63,20 65,44 63,80"), 1.8), ("54,18 54,80", 1.8)]), pool(54, 13.6, 9, 2.7, M), flame(54, 13.6, 1.25), wax(R, mir("28,84 26,96 21,108", 54, 4)), wax(R, soft(20, 76, 68, 15, 6), up=7), drip(R, [(76, 86), (76, 100)], 7)],
    sleep=[*crown([wax(A_, arc(50, 46, 44, 24, 284, 60) + arc(65, 38, 35, 225, 76, 44)[1:-1], up=11, runs=[(curve("12,34 11,44 12,57"), 8)])], 44, 1.2, 9), wax(W_, _at(curve(_cloud, True), .66, 70, 78), up=8, glow=1.1)],
    calm=[wax(M, disc(54, 90, 54, 16), up=6, cuts=[("54,90 4,94", 1.4), ("54,90 30,106", 1.4), ("54,90 80,106", 1.4), ("54,90 104,94", 1.4)]), *[_petal(54, 88, l, w, a, Q, up=6) for l, w, a in ((50, 11, -76), (50, 11, 76), (57, 13, -50), (57, 13, 50), (58, 13, -24), (58, 13, 24), (56, 13, 0))], pool(54, 66, 15, 5, A_), flame(54, 66.6, 1.35), *[_petal(54, 91, l, w, a, Q, up=6, glow=1.1) for l, w, a in ((40, 11, -62), (40, 11, 62), (35, 12, -30), (35, 12, 30), (28, 12, 0))]],
    sports=[*[wax(A_, curve([(54 + d * 32, 18), (54 + d * 50, 16), (54 + d * 50, 36), (54 + d * 28, 50)]), w=8.6) for d in (-1, 1)], wax(A_, "46,64 62,64 60,88 48,88", up=7), wax(R, soft(26, 84, 56, 22, 6), up=9), wax(I, soft(42, 90, 24, 10, 3), up=3), wax(A_, mir("37,10 36,34 25,58 13,70", 54, 4), up=13, runs=[(curve("78,18 78,30 76,42"), 8)]), wax(A_, disc(54, 10, 38, 9, n=72), holes=[disc(54, 10, 31, 6)], up=4), pool(54, 10.4, 31.5, 6.3, A_), flame(54, 11, 1.4)],
    work=[wax("ink", curve("36,30 37,17 45,12 63,12 71,17 72,30"), w=9), pool(54, 9.4, 8, 2.3, "ink"), wax(R, soft(2, 26, 104, 78, 13), up=12, runs=[("94,30 94,48", 8)]), wax(R, curve("2,34 10,26 98,26 106,34 104,58 96,64 12,64 4,58", n=3), up=8), wax(A_, soft(44, 54, 20, 21, 5), up=6), wax("ink", disc(54, 64, 3.4), up=2), flame(54, 9.8, 1.2)],
    gifts=[light(54, 60, .5, 30), wax(T, soft(11, 46, 86, 60, 7), up=10), wax(R, soft(45, 46, 18, 60, 2), up=5), wax(T, soft(4, 36, 100, 22, 7), up=8, runs=[("18,50 18,68", 8)]), wax(R, soft(44, 36, 20, 22, 2), up=5), *[wax(R, [(54 + d * a, b) for a, b in curve("0,33 10,16 29,6 45,15 40,30 19,38", True)], up=9, holes=[[(54 + d * a, b) for a, b in curve("16,28 28,18 35,21 28,29", True)]]) for d in (-1, 1)], *crown([wax(R, disc(54, 27, 10.4, 11), up=8)], 54, 1.2, 7.6)],
    files=[*crown([wax(A_, curve("6,92 6,20 9,14 34,13 42,17 47,26 97,26 102,31 102,92", n=3), up=8)], 22, 1.2, 9), wax(I, turned(soft(18, 32, 76, 50, 4), -2), up=5), wax(I, turned(soft(20, 37, 76, 50, 4), 1), up=5), wax(A_, curve("1,50 5,45 103,45 107,50 104,98 98,104 10,104 4,98", True, 4), up=10), wax(R, soft(34, 66, 40, 14, 4), up=5), drip(A_, "94,48 94,66", 8)],
    video=[wax(N_, soft(4, 42, 100, 64, 9), up=9), *[wax((I, N_)[i % 2], [(5 + 19.6 * i, 40), (24.6 + 19.6 * i, 40), (24.6 + 19.6 * i, 56), (5 + 19.6 * i, 56)], up=5) for i in range(5)], *crown(all_turned([wax(I, soft(2, 18, 102, 19, 5), up=7)], -13, 6, 38), 84, 1.15, 9), *all_turned([wax(N_, [(16 + 34 * i, 18.4), (33 + 34 * i, 18.4), (26 + 34 * i, 36.6), (9 + 34 * i, 36.6)], up=5) for i in range(3)], -13, 6, 38), wax(R, disc(11, 38, 5), up=4), wax(A_, curve("45,65 47,64 67,78 67,82 47,97 45,96", True, 4), up=6, glow=1.3), drip(N_, "94,60 94,78", 7)],
    browser=[wax(A_, curve("30,104 34,97 54,94 74,97 78,104 54,107", True), up=6), wax(A_, "54,88 54,98", w=9), wax(A_, arc(52, 50, 46, -70, 118, 40), w=8), *crown([wax(T, disc(50, 48, 40, n=72), up=17)], 50, 1.25, 9), wax(M, curve("18,28 28,17 40,20 40,32 31,37 35,48 28,56 17,46 13,37", True), up=5), wax(M, curve("60,17 73,21 83,36 79,44 67,38 58,30", True), up=5), wax(M, curve("50,48 66,48 72,58 62,74 54,78 50,64", True), up=5), drip(T, "15,58 17,74", 7)],
    tasks=[*all_turned([wax(A_, soft(8, 12, 92, 96, 11), up=9), wax(I, soft(18, 24, 72, 76, 5), up=4), *[wax(M, [(25, y), (31, y + 6), (41, y - 7)], w=5.6, up=3) for y in (42, 63)], wax(R, soft(26, 78, 13, 13, 4), up=3), *[wax("ink", [(50, y), (80, y)], w=4, up=2) for y in (42, 63, 85)]], -5), *crown([wax(R, soft(33, 5, 38, 20, 7), up=8)], 52, 1.2, 10), drip(A_, "95,22 95,40", 7)],
    meetings=[*_bust(54, 12, .60, T, I, hair="ink"), *_bust(19, 34, .62, V, I, hair="claret"), *_bust(89, 34, .62, R, I), wax("ink", soft(44, 88, 20, 20, 6), up=6), wax(N_, disc(54, 86, 54, 16, n=72), up=9), wax(I, mir("9,72 9,86", 54, 3), up=6), pool(54, 72, 8.6, 2.5, I), flame(54, 72.4, .95), drip(N_, "16,94 16,106", 7)],
)
STYLE = dict(name="Candlelight", has=tuple(THINGS), draw=draw, halo=.95)

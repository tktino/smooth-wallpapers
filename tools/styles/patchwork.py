"""Patchwork: every app is a plump cushion in the shape of the thing, pieced from scraps of printed cotton, filled and quilted. Each scrap is its own cloth, the seams are pulled in between them, a line of stitches dents the filling, and a dark piping runs round the outside."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from pebbles import P, at, curve, disc, lin, step, turned

F = np.float32; M, K = 864, 8.
INKS = dict(red="#CC3F38", coral="#EA7655", orange="#E88B34", mustard="#E6AC32", butter="#F5D67F", cream="#F5E9CF", white="#FBF7EC", leaf="#8FB44F", pine="#2F7D5B", teal="#2A9295", sky="#8AC3DE", blue="#3A6AB8", navy="#26375F", plum="#7D4A8C", lilac="#B79CD6", pink="#F2AAB4", rose="#D8557C", brown="#8C5838", tan="#D2A673", gray="#8E94A3", night="#231E33")
LAMP = np.array([-.46, -.60, .66], F); LAMP /= np.linalg.norm(LAMP)


# ---- what it is sewn from. A cloth is written "color print": plain, dots, check, stripe, pin, flower, leaf, cross
def cushion(cloth, poly, scraps=(), quilt=(), pipe="navy", puff=1., holes=(), echo=0, w=2.7, a=0, thread="cream"):
    """One filled piece. scraps: (cloth, outline) or (cloth, path, width), laid in order; quilt: lines of stitches; echo: a line of stitches so far inside the edge."""
    q = P(poly); lines = [P(v) for v in quilt] + ([inset(q, echo)] if echo else []); return dict(kind="cushion", cloth=cloth, q=q, scraps=[(s[0], P(s[1]), *s[2:]) for s in scraps], quilt=lines, pipe=pipe, puff=puff, holes=[P(h) for h in holes], w=w, a=a, thread=thread)


def cord(path, w=2.4, c="navy"): return dict(kind="cord", c=c, q=P(path), w=w)
def button(x, y, r, c="cream", thread="red", holes=4): return dict(kind="button", c=c, q=[(x, y)], r=r, thread=thread, holes=holes)
def stitch(path, c="cream", w=.75): return dict(kind="stitch", c=c, q=P(path), w=w)


def inset(q, d):
    """The outline drawn again, d further in."""
    p = _along(list(q) + [q[0]], .8)[:-1]; t = np.roll(p, -3, 0) - np.roll(p, 3, 0); n = np.stack([-t[:, 1], t[:, 0]], 1) / (np.hypot(*t.T)[:, None] + 1e-6); s = np.sign(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])); v = p + n * d * s
    v = np.array([u for u in v if np.min(np.hypot(*(p - u).T)) > d * .96]); return [tuple(u) for u in v] + [tuple(v[0])]


def _along(q, every):
    p = np.array(q, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], max(2, int(l[-1] / every) + 1)); return np.stack([np.interp(t, l, p[:, i]) for i in (0, 1)], 1)


def moved(S, f, k=1.):
    """Everything set elsewhere: f takes points and gives points, k is how much larger it gets."""
    return [dict(s, q=f(s["q"]), **({"w": s["w"] * k} if "w" in s else {}), **({"r": s["r"] * k} if "r" in s else {}), **({"scraps": [(c[0], f(c[1]), *(v * k for v in c[2:])) for c in s["scraps"]], "quilt": [f(v) for v in s["quilt"]], "holes": [f(v) for v in s["holes"]]} if s["kind"] == "cushion" else {})) for s in S]


def all_turned(S, deg, x=54, y=54): return [dict(s, **({"a": s["a"] + deg} if "a" in s else {})) for s in moved(S, lambda q: turned(q, deg, x, y))]


def fit(S, size=102):
    """So large that it fills the icon and leaves room for the halo."""
    q = np.array([(x + d * (s.get("r") or s["w"] / 2), y + d * (s.get("r") or s["w"] / 2)) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; return moved(S, lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p], k)


# ---- the cloth
class Table:
    """What it is laid out on: w by h units, k dots a unit."""
    def __init__(s, w=108, h=108, k=K):
        s.w, s.h, s.k = w, h, k; s.W, s.H = round(w * k), round(h * k); s.y, s.x = (np.mgrid[0:s.H, 0:s.W].astype(F) + .5) / k; s.C, s.A = np.zeros((s.H, s.W, 3), F), np.zeros((s.H, s.W), F); s.fy, s.fx = np.fft.fftfreq(s.H)[:, None], np.fft.rfftfreq(s.W)[None]; g = np.random.default_rng(3); n = g.normal(0, 1, (s.H, s.W)).astype(F); s.n = {}
        for name, (a, b) in dict(soft=(6 * k, 6 * k), mid=(1.7 * k, 1.7 * k), fine=(.10 * k, .10 * k), weft=(.10 * k, 1.6 * k), warp=(1.6 * k, .10 * k)).items(): v = s.blur(np.roll(n, len(name) * 97, 1), a, b); s.n[name] = v / v.std()

    def blur(s, a, r, rx=None): return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * np.pi ** 2 * ((r * s.fy) ** 2 + ((r if rx is None else rx) * s.fx) ** 2)), a.shape).astype(F)
    def shape(s, q, holes=()):
        im = Image.new("L", (s.W * 2, s.H * 2)); d = ImageDraw.Draw(im); d.polygon([(x * s.k * 2, y * s.k * 2) for x, y in q], fill=255)
        for h in holes: d.polygon([(x * s.k * 2, y * s.k * 2) for x, y in h], fill=0)
        return np.asarray(im.resize((s.W, s.H), Image.BOX), F) / 255

    def line(s, q, w, dash=None):
        """A line w units wide; dash: how long a stitch is and how long the gap."""
        im = Image.new("L", (s.W * 2, s.H * 2)); d = ImageDraw.Draw(im); k = s.k * 2; p = _along(q, .12); r = w * k / 2
        for i, (x, y) in enumerate(p):
            if dash is None or (i * .12) % sum(dash) < dash[0]: d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=255)
        return np.asarray(im.resize((s.W, s.H), Image.BOX), F) / 255

    def lay(s, c, a): a = np.clip(a, 0, 1); s.C = s.C * (1 - a[..., None]) + c * a[..., None]; s.A = s.A * (1 - a) + a
    def shadow(s, m, r=2.2, much=.5, dx=.7, dy=1.2): s.C *= (1 - much * np.clip(np.roll(s.blur(m, r * s.k), (round(dy * s.k), round(dx * s.k)), (0, 1)) * 1.3, 0, 1) * (1 - m))[..., None]

    def cloth(s, name, a, seed, u=0., v=0.):
        """Printed cotton: the print is a lighter or a deeper tone of its own ground."""
        c, _, kind = name.partition(" "); c = INKS.get(c, c); g = lin(c); lum = float(g @ np.array([.21, .72, .07])); two = g * .72 if lum > .42 else g + (lin("#FFF6E2") - g) * (.24 if lum > .08 else .15); r = np.random.default_rng(seed * 7 + 1); a = math.radians(a + r.uniform(-7, 7)); X, Y = s.x + u, s.y + v; x, y = X * math.cos(a) + Y * math.sin(a) + r.uniform(0, 9), -X * math.sin(a) + Y * math.cos(a) + r.uniform(0, 9); e = .10
        cell = lambda z: (z % 1 - .5)
        if kind == "dots": n = 4.6; i = np.floor(y / n); m = step(1.0 + e, 1.0 - e, np.hypot(cell(x / n + .5 * (i % 2)) * n, cell(y / n) * n))
        elif kind == "check": n = 5.2; m = .5 * step(-e, e, (np.abs(cell(x / n)) - .25) * n) + .5 * step(-e, e, (np.abs(cell(y / n)) - .25) * n)
        elif kind == "stripe": n = 5.; m = step(-e, e, (np.abs(cell(x / n)) - .29) * n)
        elif kind == "pin": n = 2.7; m = .85 * step(.32 + e, .32 - e, np.abs(cell(x / n)) * n)
        elif kind == "cross": n = 4.4; i = np.floor(y / n); p, q = np.abs(cell(x / n + .5 * (i % 2)) * n), np.abs(cell(y / n) * n); m = step(.34 + e, .34 - e, np.minimum(p, q)) * step(1.2 + e, 1.2 - e, np.maximum(p, q))
        elif kind in ("flower", "leaf"):
            n = 7.2 if kind == "flower" else 6.; i = np.floor(y / n); sh = x / n + .5 * (i % 2); j = np.floor(sh); d = np.sin(i * 12.9 + j * 78.2) * 43758.5; d = d - np.floor(d); p, q = cell(sh) * n + (d - .5) * 1.2, cell(y / n) * n + (d * 7 % 1 - .5) * 1.2
            if kind == "flower": t, l = np.arctan2(q, p) + d * 6, np.hypot(p, q); m = step(-e, e, 1.25 + .62 * np.cos(5 * t) - l) * step(.42 - e, .42 + e, l)
            else: t = d * 6.28; p, q = p * np.cos(t) + q * np.sin(t), q * np.cos(t) - p * np.sin(t); m = step(-.12, .12, 1 - (p / 2.1) ** 2 - (q / .85) ** 2) * step(.0, .24, np.abs(q) - .04)
        else: m = np.zeros_like(s.x)
        z = 2 * math.pi / max(.46, 3.7 / s.k); weave = 1 + .055 * np.sin(z * x) * np.sin(z * y) + .040 * s.n["weft"] + .040 * s.n["warp"] + .02 * s.n["fine"] + .03 * s.n["mid"]
        return (g + (two - g) * m[..., None]) * weave[..., None]


# ---- sewing
def _dome(t, m, r):
    """How high a filling rises between edges that hold it down."""
    x = (t.blur(m, r * t.k) - .47) * 1.9; e = np.minimum(.07 * np.logaddexp(0, x / .07), 1); return np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1))


def _held(t, edge):
    """Around everything that is sewn down the cloth puckers, straight away from the seam. Gives how far that is and how it lies."""
    n = max(4, t.W // 216); e = edge[:t.H // n * n, :t.W // n * n].reshape(t.H // n, n, t.W // n, n).max((1, 3)); y, x = np.nonzero(e); h, w = e.shape
    if not len(y): return np.full((t.H, t.W), 99., F), np.zeros((t.H, t.W), F)
    if len(y) > 2600: i = np.linspace(0, len(y) - 1, 2600).astype(int); y, x = y[i], x[i]
    Y, X = np.mgrid[0:h, 0:w]; best, who = np.full((h, w), 1e9, F), np.zeros((h, w), int)
    for i in range(0, len(y), 130):
        d = (Y[..., None] - y[i:i + 130]) ** 2 + (X[..., None] - x[i:i + 130]) ** 2; j = d.argmin(-1); v = np.take_along_axis(d, j[..., None], -1)[..., 0]; c = v < best; best = np.where(c, v, best); who = np.where(c, i + j, who)
    p = t.n["mid"][::n, ::n][:h, :w][y, x]; up = lambda a: np.asarray(Image.fromarray(a.astype(F)).resize((t.W, t.H), Image.BICUBIC)); return up(np.sqrt(best) * n / t.k), t.blur(up(p[who]), .22 * t.k)


def _lit(t, H, amb=.36, sun=.90):
    gy, gx = np.gradient(H); gx, gy = gx * t.k, gy * t.k; n = np.sqrt(1 + gx * gx + gy * gy); return amb + sun * np.clip((-gx * LAMP[0] - gy * LAMP[1] + LAMP[2]) / n, 0, 1), gx, gy


def sew(t, S, seed=0):
    for i, o in enumerate(S, seed * 41 + 1):
        if o["kind"] == "cord":
            m = t.line(o["q"], o["w"]); H = _dome(t, m, o["w"] * .30) * o["w"] * .42; L, *_ = _lit(t, H); d = np.abs(((t.x + t.y) / 1.15) % 1 - .5) * 2; t.shadow(m, 1.2, .42, .4, .8); t.lay(lin(INKS.get(o["c"], o["c"])) * (L * (1.12 - .22 * step(.75, 1, d)))[..., None], m); continue
        if o["kind"] == "stitch":
            m = t.line(o["q"], o["w"], (2.1, 1.1)); t.shadow(m, .4, .5, .15, .3); t.lay(lin(INKS.get(o["c"], o["c"])) * _lit(t, _dome(t, m, .22) * .3)[0][..., None], m); continue
        if o["kind"] == "button":
            (x, y), r = o["q"][0], o["r"]; d = np.hypot(t.x - x, t.y - y); m = step(.09, -.09, d - r); H = .9 * step(r, r * .82, d) - .55 * step(r * .78, r * .60, d); c = lin(INKS.get(o["c"], o["c"])) * _lit(t, t.blur(H, .16 * t.k), .46, .80)[0][..., None]; g = r * .27; pts = [(x + a * g, y + b * g) for a, b in ((-1, -1), (1, 1), (1, -1), (-1, 1))][:o["holes"]]
            for p in pts: c = c * (1 - .75 * step(.09, -.09, np.hypot(t.x - p[0], t.y - p[1]) - r * .13))[..., None]
            for p, q in zip(pts[::2], pts[1::2]): l = t.line([p, q], r * .15); c = c * (1 - l[..., None]) + lin(INKS.get(o["thread"], o["thread"])) * l[..., None]
            t.shadow(m, 1.0, .6, .5, .9); t.lay(c + (.30 * np.exp(-((t.x - x + r * .62) ** 2 + (t.y - y + r * .62) ** 2) / (r * .20) ** 2))[..., None], m); continue
        m = t.shape(o["q"], o["holes"]); parts = [(o["cloth"], m)]
        for s in o["scraps"]:
            n = (t.shape(s[1]) if len(s) < 3 else t.line(s[1], s[2])) * m; parts = [(c, p * (1 - n)) for c, p in parts] + [(s[0], n)]
        ys, xs = np.nonzero(m > .5); size = math.sqrt(len(ys)) / t.k; small = min(np.ptp(ys), np.ptp(xs)) / t.k; edge = np.zeros(m.shape, bool); H = _dome(t, m, max(1.2, small * .17)) * small * .20 * o["puff"]
        for c, p in parts:
            b = p > .5; e = (b[1:, 1:] != b[:-1, 1:]) | (b[1:, 1:] != b[1:, :-1]); edge[1:, 1:] |= e; r = min(2.6, max(.7, size * .07)); z = .55 * _dome(t, p, r * .55) + .45 * _dome(t, p, r * 1.6); H += z * p * r * 1.05 * o["puff"]
        H = np.where(m > .02, H, 0); seam = t.blur(edge.astype(F), .30 * t.k); seam = np.clip(seam / .32, 0, 1)
        dent = np.zeros_like(m)
        for q in o["quilt"]: l = t.line(q, .5); dent = np.maximum(dent, .62 * np.clip(t.blur(l, .55 * t.k) * 2.6, 0, 1) + .38 * np.clip(t.blur(l, 1.9 * t.k) * 6.5, 0, 1)); edge |= l > .5
        far, lies = _held(t, edge); H = H - 1.35 * dent * min(1, size / 26) + .27 * lies * np.exp(-far / 2.8) * step(0, .8, far) + .10 * t.n["mid"] * step(1, 5, far) * .6
        L, gx, gy = _lit(t, t.blur(H, .13 * t.k)); near = 1 - .56 * seam - .24 * np.clip(dent, 0, 1); pic = np.zeros((*m.shape, 3), F); full = np.zeros_like(m)
        for j, (c, p) in enumerate(parts):
            if p.max() > .1: pic += t.cloth(c, o["a"] + (0, 34, -22, 61, 12, -47)[j % 6], i * 17 + j, .5 * gx, .5 * gy) * p[..., None]; full += p
        pic = pic / np.maximum(full, 1e-3)[..., None] * (L * near)[..., None]; pic = pic * (1 + (np.array([.05, .0, -.07], F) * ((L - .95) * 1.6)[..., None]))
        for q in o["quilt"]: l = t.line(q, .62, (1.9, 1.15)); under = np.clip(np.roll(t.blur(l, .16 * t.k), round(.2 * t.k), 0) - l, 0, 1); pic = pic * (1 - .45 * under[..., None]); pic = pic * (1 - l[..., None]) + lin(INKS.get(o["thread"], o["thread"])) * (.62 + .42 * np.clip(L, 0, 1.1))[..., None] * l[..., None]
        whole = m
        if o["pipe"]:
            rim = np.zeros_like(m)
            for q in [o["q"], *o["holes"]]: rim = np.maximum(rim, t.line(list(q) + [q[0]], o["w"]))
            whole = np.maximum(m, rim)
        t.shadow(whole); t.lay(pic, m)
        if o["pipe"]: H = _dome(t, rim, o["w"] * .28) * o["w"] * .46; L = _lit(t, H, .52, .95)[0]; d = np.abs(((t.x * .8 + t.y) / 1.05) % 1 - .5) * 2; inner = np.clip(t.blur(rim, .8 * t.k) * 1.6, 0, 1) * m * (1 - rim); t.C *= (1 - .42 * inner)[..., None]; t.lay(lin(INKS.get(o["pipe"], o["pipe"])) * (L * (1.12 - .26 * step(.7, 1, d)))[..., None] + .012, rim)
    return t


@lru_cache(4)
def whole(job): t = sew(Table(), fit(THINGS[job])); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
def soft(x, y, w, h, r=8, n=7):
    """A box with round corners."""
    return [at(a, b, r, t) for a, b, s in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)) for t in np.linspace(s, s + 90, n)]


arc = lambda x, y, r, a, b, n=24, ry=None: [(x + r * math.cos(math.radians(t)), y + (ry or r) * math.sin(math.radians(t))) for t in np.linspace(a, b, n)]
wedge = lambda x, y, r, a, b: [(x, y)] + arc(x, y, r, a, b, 8)
band = lambda x, y, r0, r1, a, b: arc(x, y, r1, a, b) + arc(x, y, r0, b, a)
_cog = lambda x, y, r, n, d=.23: [p for i in range(n) for p in (at(x, y, r * (1 - d), 360 / n * (i - .34)), at(x, y, r * .97, 360 / n * (i - .23)), at(x, y, r, 360 / n * (i - .15)), at(x, y, r, 360 / n * (i + .15)), at(x, y, r * .97, 360 / n * (i + .23)), at(x, y, r * (1 - d), 360 / n * (i + .34)))]
_coil = lambda path, r, n: [(x + r * math.cos(2 * math.pi * n * i / 159), y + r * math.sin(2 * math.pi * n * i / 159)) for i, (x, y) in enumerate(np.stack([np.interp(np.linspace(0, 1, 160), np.linspace(0, 1, len(path)), np.array(path)[:, j]) for j in (0, 1)], 1))]
_petal = lambda x, y, r, a, b: [(x, y), at(x, y, r * .55, a), at(x, y, r * .90, a), at(x, y, r * 1.03, a + (b - a) * .25), at(x, y, r * 1.07, (a + b) / 2), at(x, y, r * 1.03, b - (b - a) * .25), at(x, y, r * .90, b), at(x, y, r * .55, b)]

THINGS = dict(
    phone=[cord([(22, 82)] + _coil(curve("24,90 34,100 54,104 76,100 98,88"), 3.4, 10), 2.4, "red"), *all_turned([cushion("red dots", curve("3,44 7,30 22,22 40,19 54,18 68,19 86,22 101,30 105,44 105,60 98,67 84,67 77,60 74,48 54,45 34,48 31,60 24,67 10,67 3,60", True), [("coral check", "34,0 74,0 74,70 34,70"), ("butter", "0,56 40,56 40,80 0,80"), ("butter", "68,56 110,56 110,80 68,80")], [curve("8,40 26,29 54,26 82,29 100,40")], "navy")], -38)],
    messages=[cushion("teal dots", curve("8,10 40,4 70,8 78,22 78,46 70,60 44,63 34,64 14,80 18,62 6,54 3,34", True), [("teal check", "0,0 36,0 32,90 0,90"), ("sky flower", "56,0 90,0 90,28 54,32")], echo=5), cushion("mustard flower", curve("44,46 74,40 98,46 105,60 104,80 98,90 100,104 84,94 58,96 42,90 37,74 37,58", True), [("butter dots", "72,30 110,30 110,110 76,110")], echo=5), *[button(x, 70, 5.6, "red", "cream") for x in (53, 71, 89)]],
    mail=[cushion("brown pin", "46,66 62,66 62,106 46,106", pipe="navy", w=2.4), cushion("blue dots", curve("26,16 60,14 92,16") + curve("99,20 104,32 104,44") + [(104, 72), (26, 72)], [("blue check", "26,0 58,0 58,80 26,80")], (), "navy"), cushion("sky", curve("4,72 3,42 8,24 22,15 36,24 41,42 40,72"), quilt=[curve("10,66 9,42 14,29 22,24 30,29 35,42 34,66")], thread="blue"), button(22, 50, 4, "mustard", "navy", 2), cushion("white", soft(52, 38, 38, 26, 3), quilt=["54,41 71,54 88,41"], thread="red", pipe="navy", w=1.8), cord("84,30 84,2", 3, "red"), cushion("red", soft(84, -2, 20, 14, 3), pipe="navy", w=2)],
    camera=[cord(curve("12,42 6,12 54,-6 102,12 96,42"), 4.4, "brown"), cushion("mustard", soft(18, 24, 18, 14, 4)), cushion("coral check", "40,32 46,16 72,16 78,32", puff=.8), cushion("red flower", soft(4, 30, 100, 68, 13), [("cream dots", "0,48 110,48 110,82 0,82"), ("coral check", "0,82 110,82 110,110 0,110")], quilt=["8,54 100,54", "8,76 100,76"], thread="coral"), cushion("butter check", disc(54, 64, 29), [("teal", disc(54, 64, 20))], quilt=[disc(54, 64, 13) + [(67, 64)]]), button(54, 64, 7.4, "navy", "sky"), button(90, 40, 4.4, "butter", "navy", 2)],
    browser=[cord(curve("82,26 92,4 104,8 90,30"), 3.6, "red"), cushion("blue dots", disc(54, 56, 49, n=72), puff=1.15, scraps=[("sky check", "0,0 54,0 54,42 0,42"), ("blue flower", "0,74 110,74 110,120 0,120"), ("leaf leaf", curve("14,28 26,14 44,14 50,24 42,34 44,44 32,52 22,46 12,46", True)), ("leaf check", curve("62,38 72,24 88,26 104,44 104,62 92,72 86,88 74,88 72,70 60,60", True)), ("butter flower", curve("24,64 40,66 46,76 38,92 30,96 24,84", True))], quilt=[curve("54,8 54,104"), curve("38,10 22,32 20,56 22,80 38,102"), curve("70,10 86,32 88,56 86,80 70,102"), curve("8,38 54,44 100,38"), curve("8,76 54,82 100,76")])],
    photos=[cushion("butter dots", soft(3, 10, 102, 88, 7), [("sky check", soft(15, 22, 78, 64, 2)), ("sky", "15,22 54,22 50,50 15,50"), ("lilac flower", "15,68 36,36 60,68"), ("plum dots", "42,70 68,42 93,68 93,76 42,76"), ("leaf leaf", curve("15,66 34,60 56,68 78,64 93,68") + [(93, 86), (15, 86)]), ("pine check", curve("15,80 40,74 60,80 93,74") + [(93, 86), (15, 86)])], pipe="red"), button(77, 35, 7, "mustard", "red")],
    calendar=[cord(curve("30,26 26,6 34,2 38,10 36,26"), 3.4, "brown"), cord(curve("72,26 70,6 78,2 82,10 78,26"), 3.4, "brown"), cushion("cream dots", soft(9, 18, 90, 86, 8), [("red flower", "0,0 110,0 110,41 0,41"), ("butter check", "78,82 110,82 110,110 78,110"), ("red", disc(54, 60, 12.5) + [(66.5, 60)], 7.6), ("red", curve("66.5,60 66,74 60,86 48,94"), 7.6)]), button(33, 30, 4.6, "cream", "red"), button(75, 30, 4.6, "cream", "red"), stitch("15,45 93,45", "red")],
    music=[cushion("brown check", soft(12, 82, 74, 24, 6), [("tan pin", "0,95 110,95 110,110 0,110")]), cord(curve("84,94 98,96 99,84"), 3.4, "gray"), button(99, 82, 4.6, "red", "cream", 2), cushion("navy", disc(46, 79, 31, 5.5), pipe="plum", w=2, puff=.6), cord(curve("34,58 24,68 28,80 40,80"), 7.5, "mustard"), cushion("mustard dots", P("25,55 38,64") + curve("38,64 62,70 94,60 102,40", n=6) + curve("102,40 70,2 30,10 24,34 25,55", n=6), [("coral flower", "20,60 0,0 52,0 34,60"), ("coral flower", "35,62 74,30 74,80 48,80")]), cushion("butter dots", turned(disc(68, 33, 40, 26, 60), 38, 68, 33), [("plum", turned(disc(70, 34, 28, 16, 60), 38, 70, 34))], [turned(disc(71, 35, 15, 7.5), 38, 71, 35) + [turned([(86, 35)], 38, 71, 35)[0]]])],
    weather=[cushion("red dots", band(54, 72, 13, 51, 180, 360), [("mustard check", band(54, 72, 0, 41.5, 180, 360)), ("leaf flower", band(54, 72, 0, 32, 180, 360)), ("blue dots", band(54, 72, 0, 22.5, 180, 360))]), *[cushion("white", moved([dict(kind="cord", q=P(curve("2,88 0,76 8,68 16,68 20,58 32,58 38,67 46,72 46,84 38,91 12,92", True)), w=1)], lambda q, d=d: [(54 + d * (54 - a), b) for a, b in q])[0]["q"], (), [curve([(54 + d * (54 - a), b) for a, b in P("8,84 11,78 17,76 23,79 26,85")]), curve([(54 + d * (54 - a), b) for a, b in P("26,85 28,77 34,74 40,77 43,84")])], thread="sky") for d in (-1, 1)]],
    settings=[cushion("blue dots", _cog(45, 45, 45, 8), [((("blue dots", "sky check")[i % 2]), wedge(45, 45, 60, 45 * i - 22.5, 45 * i + 22.5)) for i in range(8)] + [("butter", disc(45, 45, 17))]), button(45, 45, 9, "red", "cream"), cushion("coral flower", _cog(86, 86, 23, 7), [("butter", disc(86, 86, 8.5))]), button(86, 86, 5, "navy", "cream", 2)],
    coffee=[cushion("red dots", "24,28 84,28 76,104 32,104", [("coral check", "20,20 90,20 90,46 20,46"), ("coral check", "20,84 90,84 90,110 20,110")]), cushion("butter check", curve("20,44 54,48 88,44", n=6) + curve("83,82 54,87 25,82", n=6), quilt=[curve("24,50 54,54 84,50"), curve("28,77 54,81 80,77")], thread="red"), cushion("brown", turned(disc(54, 65, 12, 9), -35, 54, 65), quilt=[turned(curve("43,65 50,61 58,69 65,65"), -35, 54, 65)], w=1.8), cushion("cream", soft(16, 16, 76, 14, 6), pipe="navy"), cushion("cream", "28,4 80,4 86,17 22,17", puff=.8)],
    pets=[cushion("leaf dots", curve("14,72 0,74 -4,82 8,84 18,82", True), w=2.2), *[cushion("leaf leaf", curve(q, True)) for q in ("20,76 16,94 22,102 36,102 40,92 40,78", "62,78 62,92 66,102 80,102 86,94 82,76")], cushion("leaf leaf", curve("78,74 88,58 88,44 96,34 108,34 116,42 116,54 108,62 102,76 90,86", True)), button(105, 45, 2.7, "night", "white", 0), stitch(curve("106,56 110,56 114,52"), "navy", 1.1), cushion("mustard dots", curve("6,78 8,52 24,30 48,22 72,30 88,52 90,78 48,84", True), [("orange flower", "0,20 30,20 34,52 0,60"), ("red check", "34,10 66,10 62,50 34,50"), ("butter flower", "66,10 100,10 100,60 62,50"), ("mustard dots", "0,58 34,51 40,90 0,90"), ("coral dots", "34,50 62,50 58,90 40,90"), ("orange check", "62,50 100,58 100,90 58,90")]), cushion("pine", curve("4,74 48,80 92,74 92,82 48,89 4,82", True, 6), pipe=None, puff=.7)],
)
STYLE = dict(name="Patchwork", has=tuple(THINGS), draw=draw, halo=.95)

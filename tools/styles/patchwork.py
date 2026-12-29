"""Patchwork: every app is a plump cushion in the shape of the thing, pieced from scraps of printed cotton, filled and quilted. Each scrap is its own cloth, the seams are pulled in between them, a line of stitches dents the filling, and a dark piping runs round the outside."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from chalks import box
from pebbles import P, at, curve, disc, lin, step, turned

F = np.float32; M, K = 864, 8.
INKS = dict(red="#CC3F38", coral="#EA7655", orange="#E88B34", mustard="#E6AC32", butter="#F5D67F", cream="#F5E9CF", white="#FBF7EC", leaf="#8FB44F", pine="#2F7D5B", teal="#2A9295", sky="#8AC3DE", blue="#3A6AB8", navy="#26375F", plum="#7D4A8C", lilac="#B79CD6", pink="#F2AAB4", rose="#D8557C", brown="#8C5838", tan="#D2A673", gray="#8E94A3", night="#231E33")
LAMP = np.array([-.46, -.60, .66], F); LAMP /= np.linalg.norm(LAMP)


# ---- what it is sewn from. A cloth is written "color print": plain, dots, check, stripe, pin, flower, leaf, cross
def cushion(cloth, poly, scraps=(), quilt=(), pipe="navy", puff=1., holes=(), echo=0, w=2.7, a=0, thread="cream", hollow=(), deep=1.):
    """One filled piece. scraps: (cloth, outline) or (cloth, path, width), laid in order; quilt: lines of stitches; echo: a line of stitches so far inside the edge; hollow: where it goes in, dark toward the middle; deep: how hard the quilting pulls."""
    q = P(poly); lines = [P(v) for v in quilt] + ([inset(q, echo)] if echo else []); return dict(kind="cushion", cloth=cloth, q=q, scraps=[(s[0], P(s[1]), *s[2:]) for s in scraps], quilt=lines, pipe=pipe, puff=puff, deep=deep, hollow=P(hollow) if hollow else [], holes=[P(h) for h in holes], w=w, a=a, thread=thread)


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
    return [dict(s, q=f(s["q"]), **({"w": s["w"] * k} if "w" in s else {}), **({"r": s["r"] * k} if "r" in s else {}), **({"scraps": [(c[0], f(c[1]), *(v * k for v in c[2:])) for c in s["scraps"]], "quilt": [f(v) for v in s["quilt"]], "holes": [f(v) for v in s["holes"]], "hollow": f(s["hollow"]) if s["hollow"] else []} if s["kind"] == "cushion" else {})) for s in S]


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
        ys, xs = np.nonzero(m > .5); size = math.sqrt(len(ys)) / t.k; small = min(np.ptp(ys) / t.k, np.ptp(xs) / t.k, 110); edge = np.zeros(m.shape, bool); H = _dome(t, m, max(1.2, small * .17)) * small * .20 * o["puff"]
        for c, p in parts:
            b = p > .5; e = (b[1:, 1:] != b[:-1, 1:]) | (b[1:, 1:] != b[1:, :-1]); edge[1:, 1:] |= e; r = min(3.2, max(.7, size * .08)); z = .55 * _dome(t, p, r * .55) + .45 * _dome(t, p, r * 1.6); H += z * p * r * 1.22 * o["puff"]
        H = np.where(m > .02, H, 0); seam = t.blur(edge.astype(F), .30 * t.k); seam = np.clip(seam / .32, 0, 1)
        dent = np.zeros_like(m)
        for q in o["quilt"]: l = t.line(q, .5); dent = np.maximum(dent, .62 * np.clip(t.blur(l, .55 * t.k) * 2.6, 0, 1) + .38 * np.clip(t.blur(l, 1.9 * t.k) * 6.5, 0, 1)); edge |= l > .5
        dent *= o["deep"]; far, lies = _held(t, edge); H = H - 1.35 * dent * min(1, size / 26) + .27 * o["deep"] * lies * np.exp(-far / 2.8) * step(0, .8, far) + .10 * t.n["mid"] * step(1, 5, far) * .6
        L, gx, gy = _lit(t, t.blur(H, .13 * t.k)); near = 1 - .56 * seam - .24 * np.clip(dent, 0, 1); pic = np.zeros((*m.shape, 3), F); full = np.zeros_like(m)
        for j, (c, p) in enumerate(parts):
            if p.max() > .1: pic += t.cloth(c, o["a"] + (0, 34, -22, 61, 12, -47)[j % 6], i * 17 + j, 1.5 * np.tanh(gx * .75), 1.5 * np.tanh(gy * .75)) * p[..., None]; full += p
        pic = pic / np.maximum(full, 1e-3)[..., None] * (L * near)[..., None]; pic = pic * (1 + (np.array([.05, .0, -.07], F) * ((L - .95) * 1.6)[..., None]))
        for q in o["quilt"]: l = t.line(q, .62, (1.9, 1.15)) * o["deep"]; under = np.clip(np.roll(t.blur(l, .16 * t.k), round(.2 * t.k), 0) - l, 0, 1); pic = pic * (1 - .45 * under[..., None]); pic = pic * (1 - l[..., None]) + lin(INKS.get(o["thread"], o["thread"])) * (.62 + .42 * np.clip(L, 0, 1.1))[..., None] * l[..., None]
        if o["hollow"]: pic = pic * (1 - .86 * np.clip(t.blur(t.shape(o["hollow"]), 3.4 * t.k) * 1.15, 0, 1))[..., None]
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
_cog = lambda x, y, r, n, d=.24: [at(x, y, r * q, 360 / n * (i + a)) for i in range(n) for a, q in ((-.29, 1 - d), (-.19, 1), (.19, 1), (.29, 1 - d))]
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
    music=[cushion("brown check", soft(12, 82, 74, 24, 6), [("tan pin", "0,95 110,95 110,110 0,110")]), cord(curve("84,94 98,96 99,84"), 3.4, "gray"), button(99, 82, 4.6, "red", "cream", 2), cushion("navy", disc(46, 79, 31, 5.5), pipe="plum", w=2, puff=.6), cord(curve("34,58 24,68 28,80 40,80"), 7.5, "mustard"), cushion("mustard dots", P("25,55 38,64") + curve("38,64 62,70 94,60 102,40", n=6) + curve("102,40 70,2 30,10 24,34 25,55", n=6), [("coral flower", "20,60 0,0 52,0 34,60"), ("coral flower", "35,62 74,30 74,80 48,80")]), cushion("butter dots", turned(disc(68, 33, 40, 26, 60), 38, 68, 33), [("plum", turned(disc(70, 34, 28, 16, 60), 38, 70, 34))], hollow=turned(disc(71, 35, 21, 11), 38, 71, 35))],
    weather=[cushion("red dots", band(54, 72, 13, 51, 180, 360), [("mustard check", band(54, 72, 0, 41.5, 180, 360)), ("leaf flower", band(54, 72, 0, 32, 180, 360)), ("blue dots", band(54, 72, 0, 22.5, 180, 360))]), *[cushion("white", moved([dict(kind="cord", q=P(curve("2,88 0,76 8,68 16,68 20,58 32,58 38,67 46,72 46,84 38,91 12,92", True)), w=1)], lambda q, d=d: [(54 + d * (54 - a), b) for a, b in q])[0]["q"], (), [curve([(54 + d * (54 - a), b) for a, b in P("8,84 11,78 17,76 23,79 26,85")]), curve([(54 + d * (54 - a), b) for a, b in P("26,85 28,77 34,74 40,77 43,84")])], thread="sky") for d in (-1, 1)]],
    settings=[cushion("blue dots", _cog(45, 45, 46, 8), [("sky check", disc(45, 45, 27)), ("butter", disc(45, 45, 16))]), button(45, 45, 9, "red", "cream"), cushion("coral flower", _cog(86, 86, 24, 7, .28), [("butter", disc(86, 86, 9))]), button(86, 86, 5, "navy", "cream", 2)],
    coffee=[cushion("red dots", "24,28 84,28 76,104 32,104", [("coral check", "20,20 90,20 90,46 20,46"), ("coral check", "20,84 90,84 90,110 20,110")]), cushion("butter check", curve("20,44 54,48 88,44", n=6) + curve("83,82 54,87 25,82", n=6), quilt=[curve("24,50 54,54 84,50"), curve("28,77 54,81 80,77")], thread="red"), cushion("brown", turned(disc(54, 65, 12, 9), -35, 54, 65), quilt=[turned(curve("43,65 50,61 58,69 65,65"), -35, 54, 65)], w=1.8), cushion("cream", soft(16, 16, 76, 14, 6), pipe="navy"), cushion("cream", "28,4 80,4 86,17 22,17", puff=.8)],
    pets=[cushion("leaf dots", curve("14,72 0,74 -4,82 8,84 18,82", True), w=2.2), *[cushion("leaf leaf", curve(q, True)) for q in ("20,76 16,94 22,102 36,102 40,92 40,78", "62,78 62,92 66,102 80,102 86,94 82,76")], cushion("leaf leaf", curve("78,74 88,58 88,44 96,34 108,34 116,42 116,54 108,62 102,76 90,86", True)), button(105, 45, 2.7, "night", "white", 0), stitch(curve("106,56 110,56 114,52"), "navy", 1.1), cushion("mustard dots", curve("6,78 8,52 24,30 48,22 72,30 88,52 90,78 48,84", True), [("orange flower", "0,20 30,20 34,52 0,60"), ("red check", "34,10 66,10 62,50 34,50"), ("butter flower", "66,10 100,10 100,60 62,50"), ("mustard dots", "0,58 34,51 40,90 0,90"), ("coral dots", "34,50 62,50 58,90 40,90"), ("orange check", "62,50 100,58 100,90 58,90")]), cushion("pine", curve("4,74 48,80 92,74 92,82 48,89 4,82", True, 6), pipe=None, puff=.7)],
)
_mir = lambda q, x=54: [(2 * x - a, b) for a, b in P(q)]
_pillow = lambda x, y, r, a=0: turned(curve([(x - r, y - r), (x, y - r * .88), (x + r, y - r)], n=5)[:-1] + curve([(x + r, y - r), (x + r * .88, y), (x + r, y + r)], n=5)[:-1] + curve([(x + r, y + r), (x, y + r * .88), (x - r, y + r)], n=5)[:-1] + curve([(x - r, y + r), (x - r * .88, y), (x - r, y - r)], n=5)[:-1], a, x, y)
_ticket = lambda x, y, w, h: [(x, y), (x + w, y)] + arc(x + w, y + h / 2, h * .17, 270, 90, 10) + [(x + w, y + h), (x, y + h)] + arc(x, y + h / 2, h * .17, 90, -90, 10)
_sock = lambda x, y, c, d: [cushion(c, [(x + a * .9, y + b * .9) for a, b in curve("0,0 16,0 16,20 28,29 28,38 18,41 6,37 0,27", True, 6)], [(d, [(x - 2, y - 4), (x + 20, y - 4), (x + 20, y + 7), (x - 2, y + 7)]), (d, disc(x + 25, y + 32, 9))], w=2.2)]
_key = lambda c, d: [cushion(c, "50,52 59,52 59,78 70,78 70,86 64,86 64,90 70,90 70,99 50,99", w=2.3), cushion(d, disc(54.5, 38, 17), holes=[disc(54.5, 35, 6.5)], w=2.3)]
_ball = [at(54, 54, 17, 72 * i - 90) for i in range(5)]


def limb(cloth, a, b, w=10, pipe="navy", r=2.2, **k):
    """A stuffed roll from a to b."""
    t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); return cushion(cloth, arc(*a, w / 2, t + 90, t + 270, 9) + arc(*b, w / 2, t - 90, t + 90, 9), pipe=pipe, w=r, **k)


def _friend(x, cloth, skin, hair, trousers, d):
    """One of two, seen from the front; d: on which side the free arm hangs."""
    return [limb(trousers, (x - 7, 82), (x - 7, 102), 12), limb(trousers, (x + 7, 82), (x + 7, 102), 12), limb("brown", (x - 9, 104), (x - 6, 104), 9), limb("brown", (x + 6, 104), (x + 9, 104), 9), limb(cloth, (x + d * 13, 52), (x + d * 21, 74), 9), cushion(cloth, curve([(x - 14, 46), (x, 43), (x + 14, 46), (x + 17, 66), (x + 16, 84), (x, 87), (x - 16, 84), (x - 17, 66)], True)), cushion(skin, disc(x, 24, 17.5), [(hair, disc(x - d * 3, 9, 23, 15))])]


THINGS.update(
    maps=[cushion("leaf flower", disc(54, 88, 52, 19), [("mustard check", "-2,60 34,60 26,112 -2,112"), ("pine dots", "80,60 110,60 110,112 72,112"), ("sky", curve("104,74 80,84 60,92 30,96 20,108"), 6)]), cushion("red dots", curve("54,92 44,72 26,54 20,34 30,12 54,2 78,12 88,34 82,54 64,72", True), [("coral check", "54,-4 100,-4 100,100 54,100"), ("cream", disc(54, 34, 14))])],
    clock=[cushion("brown check", "38,34 41,-4 67,-4 70,34", quilt=["54,0 54,20"]), cushion("brown check", "38,74 41,112 67,112 70,74", quilt=["54,90 54,108"]), button(92, 54, 5, "red", "cream", 0), cushion("mustard dots", disc(54, 54, 36), [("cream", disc(54, 54, 27))]), *[cord([at(54, 54, 20.5, a), at(54, 54, 23, a)], 3, "red") for a in (0, 90, 180, 270)], cord("54,54 54,37", 3.8, "navy"), cord("54,54 66,61", 3.8, "navy"), button(54, 54, 4, "red", "cream", 0)],
    video=[cushion("blue dots", soft(6, 46, 96, 58, 6), [("sky check", "68,40 110,40 110,110 68,110")], ["14,58 60,58", "14,92 60,92"]), cushion("butter", "28,64 48,75 28,87", pipe="navy", w=2), cushion("cream", "6,32 102,32 102,47 6,47", [("navy", [(x, 48), (x + 12, 31)], 8.5) for x in (13, 36, 59, 82)]), *all_turned([cushion("cream", "6,15 102,15 102,30 6,30", [("navy", [(x + 12, 31), (x, 14)], 8.5) for x in (13, 36, 59, 82)])], -13, 8, 30), button(13, 32, 4.4, "red", "cream", 2)],
    files=[*[limb("brown", (x, 98), (x, 106), 8) for x in (24, 84)], cushion("brown dots", soft(10, 2, 88, 98, 6)), *[v for i, (c, b) in enumerate((("red flower", "cream"), ("butter check", "red"), ("teal dots", "mustard"))) for v in (cushion(c, soft(17, 8 + 30 * i, 74, 26, 4), w=2.2), button(54, 21 + 30 * i, 6, b, "navy", 2))]],
    store=[cushion("cream", "22,40 22,2 42,2 42,40", quilt=["27,10 37,10", "27,17 37,17", "27,24 34,24"], thread="red", w=2.2), limb("brown", (72, 26), (72, 36), 8), cushion("butter dots", soft(50, 2, 46, 23, 6), [("cream", soft(56, 7, 34, 13, 2))]), cushion("red dots", "14,74 24,34 86,34 96,74", [("coral check", "20,62 100,62 100,80 0,80")]), *[button(33 + 14 * i - r, 44 + 13 * r, 4.8, ("butter", "cream")[r], "navy", 2) for r in range(2) for i in range(4)], cushion("red flower", soft(4, 72, 102, 32, 6)), cushion("coral check", soft(14, 79, 82, 18, 3), w=2), button(55, 88, 4.6, "butter", "navy", 2)],
    notes=[cord(curve("62,98 70,86 76,100 84,88 90,100 98,90 106,94"), 3, "blue"), *all_turned([cord("50,62 50,30", 3, "brown"), cushion("butter pin", curve("50,38 39,24 37,2 44,-18 54,-30 60,-10 62,12 58,30", True), [("cream", "20,-40 80,-40 80,-8 20,2")], [curve("51,34 51,6 54,-24")], thread="red", w=2.3)], 38, 50, 62), cushion("navy", soft(18, 48, 32, 14, 4), pipe="plum"), cushion("teal dots", curve("12,64 22,58 46,58 56,64 62,84 58,102 34,106 10,102 6,84", True), [("cream", soft(18, 72, 32, 20, 4))])],
    calculator=[cushion("teal dots", soft(14, 2, 80, 104, 10), [("teal check", "0,36 110,36 110,110 0,110")]), cushion("butter", soft(23, 11, 62, 20, 4), w=2.2), *[button(34 + 20 * i, 47 + 16 * r, 6.4, "red" if i == 2 else "cream", "cream" if i == 2 else "navy") for r in range(4) for i in range(3)]],
    games=[cushion("plum dots", curve("24,24 40,29 68,29 84,24 100,36 109,70 104,88 92,88 76,70 54,67 32,70 16,88 4,88 -1,70 8,36", True), [("lilac check", "39,0 69,0 69,110 39,110")]), cushion("butter", "20,38 30,38 30,45 37,45 37,55 30,55 30,62 20,62 20,55 13,55 13,45 20,45", w=2, pipe="navy"), *[button(83 + 9.4 * a, 50 + 9.4 * b, 4.8, c, "cream", 0) for a, b, c in ((0, -1, "red"), (1, 0, "mustard"), (0, 1, "leaf"), (-1, 0, "sky"))], *[limb("navy", (x, 42), (x + 5, 42), 4, None) for x in (45, 58)]],
    health=[cushion("red dots", curve("54,28 62,13 80,5 98,13 105,35 96,60 77,83 54,102 31,83 12,60 3,35 10,13 28,5 46,13", True), [("coral check", "54,0 110,0 110,54 54,54"), ("rose flower", "0,50 54,54 54,110 0,110"), ("red check", "54,54 110,50 110,110 54,110")]), cord("14,52 34,52 42,36 54,72 64,42 70,52 94,52", 3.6, "cream")],
    contacts=[limb("tan", (38, 56), (17, 74), 10), limb("tan", (70, 56), (91, 74), 10), *[limb("cream pin", (x, 88), (x, 100), 10) for x in (44, 64)], *[limb("red", (x, 104), (x + d * 5, 104), 10) for x, d in ((44, -1), (64, 1))], cushion("blue flower", curve("40,44 54,41 68,44", n=5) + curve("76,66 86,92", n=5) + curve("54,97 22,92", n=5) + curve("32,66 40,44", n=5), [("sky check", "0,82 110,82 110,110 0,110")]), button(54, 58, 3.4, "cream", "red", 2), button(54, 70, 3.4, "cream", "red", 2), *[cushion("brown", disc(54 + d * x, y, r), w=2) for d in (-1, 1) for x, y, r in ((25, 30, 7), (28, 41, 6.4), (29, 51, 5.4))], *[button(54 + d * 29, 57, 3.4, "red", "cream", 0) for d in (-1, 1)], cushion("tan", disc(54, 23, 22), [("brown", curve("28,26 34,18 54,12 74,18 80,26 84,-6 24,-6", True))])],
    wallet=[cushion("rose dots", curve("92,42 104,60 107,84 95,102 54,107 13,102 1,84 4,60 16,42"), [("pink flower", "36,30 72,30 78,110 30,110")]), limb("mustard", (18, 38), (90, 38), 13), button(46, 27, 7, "mustard", "brown", 0), button(61, 27, 7, "mustard", "brown", 0), button(76, 97, 12, "butter", "brown", 4), button(96, 91, 14.5, "mustard", "brown", 4)],
    bank=[*[limb(("mustard dots", "butter check")[i % 2], (18 + (i % 2) * 2, 98 - 13.5 * i), (46 + (i % 2) * 2, 98 - 13.5 * i), 14) for i in range(7)], *[limb(("butter check", "mustard dots")[i % 2], (66 - (i % 2) * 2, 98 - 13.5 * i), (94 - (i % 2) * 2, 98 - 13.5 * i), 14) for i in range(4)], cushion("orange dots", disc(56, 80, 26), [("butter", disc(56, 80, 15))])],
    shopping=[limb("tan dots", (36, 38), (24, -6), 15, quilt=["20,-2 29,2", "23,8 32,12", "26,18 35,22"], thread="brown"), cushion("leaf dots", curve("48,40 44,20 34,2 48,6 56,-10 64,4 78,2 68,20 64,40"), quilt=[curve("55,34 56,16 56,2")]), cord(curve("80,92 88,40 94,4 108,0"), 5, "brown"), cushion("teal dots", soft(20, 30, 62, 64, 8), [("teal check", "50,20 90,20 90,100 50,100"), ("butter flower", "10,66 90,66 90,100 10,100")]), cushion("coral check", curve("16,30 86,30", n=4) + curve("86,46 70,54 51,57 32,54 16,46", n=5)), button(51, 49, 4.6, "cream", "red"), limb("brown", (28, 97), (28, 103), 8), cushion("navy", disc(76, 96, 13), [("butter", disc(76, 96, 6))])],
    food=[cushion("blue dots", "10,66 98,66 86,96 22,96", [("sky check", "0,82 110,82 110,110 0,110")]), cushion("red", curve("6,62 14,40 32,27 54,23 76,27 94,40 102,62", n=8) + [(54, 70)], [("butter check", q, 7.5) for q in ("20,18 46,72", "44,14 70,72", "68,14 94,72", "88,18 58,72", "64,12 32,72", "40,14 10,70")], puff=1.1), limb("butter dots", (7, 65), (101, 65), 13)],
    flights=all_turned([cushion("sky check", "50,36 -6,74 -6,86 50,72"), cushion("sky check", "58,36 114,74 114,86 58,72"), limb("mustard", (24, 58), (24, 74), 9), limb("mustard", (84, 58), (84, 74), 9), cushion("blue dots", "52,88 30,102 30,110 52,104"), cushion("blue dots", "56,88 78,102 78,110 56,104"), cushion("white dots", curve("54,-8 63,2 66,24 65,70 59,104 54,112 49,104 43,70 42,24 45,2", True), [("red", "30,-20 80,-20 80,8 30,8"), ("red check", "30,82 80,82 80,120 30,120")], ["54,16 54,78"], thread="blue")], 42),
    travel=[cushion("butter pin", disc(56, 102, 52, 10)), cord("46,52 40,102", 5, "brown"), cord("66,100 98,62", 4, "brown"), cord("74,74 100,100", 4, "brown"), cushion("blue stripe", curve("62,90 72,92 84,82 94,58", n=6) + curve("103,62 92,88 78,101 62,99", n=6)), *all_turned([cushion("red dots", arc(48, 52, 47, 180, 360, 30) + [p for i in range(5) for p in arc(48 + 47 - 9.4 - 18.8 * i, 52, 9.4, 0, 180, 7, 5)], [("cream", [(48, 0)] + curve([(48, 3), (48 + a * .72, 26), (48 + a, 62)]) + curve([(48 + b, 62), (48 + b * .72, 26), (48, 3)])) for a, b in ((-28.2, -9.4), (9.4, 28.2))]), button(48, 4, 5, "mustard", "red", 0)], -9, 48, 60)],
    car=[cushion("teal dots", curve("3,82 2,54 8,28 18,16 34,13", n=5) + curve("70,13 86,16 97,32 104,54 107,66 105,84", n=5) + [(98, 88), (8, 88)], [("cream", "-4,0 112,0 112,52 -4,52")]), *[cushion("sky", q, w=2.2) for q in (soft(12, 24, 22, 20, 4), soft(40, 24, 22, 20, 4), "68,24 84,24 95,44 68,44")], cord("5,53 103,53", 3, "red"), button(100, 65, 5, "butter", "navy", 0), limb("brown", (56, 63), (62, 63), 4, None), *[v for x in (27, 82) for v in (cushion("navy", disc(x, 88, 15), [("gray", disc(x, 88, 8.5))]), button(x, 88, 4.4, "cream", "red", 2))]],
    train=[cord("54,16 38,6 54,-3 70,6 54,16", 3, "gray"), cord("38,-4 70,-4", 3.6, "gray"), cushion("red dots", soft(16, 14, 76, 82, 13), [("cream", "0,0 110,0 110,58 0,58"), ("mustard", "0,58 110,58 110,64 0,64")]), cushion("butter", soft(34, 18, 40, 9, 3), w=1.8), cushion("sky", soft(23, 31, 62, 22, 5), [("sky check", "54,20 100,20 100,60 54,60")], w=2.2), button(54, 78, 9, "butter", "red", 0), button(28, 80, 4, "orange", "red", 0), button(80, 80, 4, "orange", "red", 0), limb("brown", (15, 97), (93, 97), 11), cord("28,105 80,105", 3.4, "gray")],
    fitness=all_turned([limb("gray", (24, 54), (84, 54), 13), *[v for d in (-1, 1) for v in (cushion("sky check", soft(54 + d * 45 - 8, 32, 16, 44, 6)), cushion("blue dots", soft(54 + d * 31 - 9, 18, 18, 72, 7)))], cushion("red", soft(45, 46, 18, 16, 4), w=2)], -32),
    news=[cord(curve("14,46 12,10 54,-10 96,10 94,46"), 5, "brown"), *all_turned([cushion("cream", "24,0 78,0 78,60 24,60", [("red", "30,6 72,6 72,14 30,14"), ("sky check", "30,20 48,20 48,36 30,36")], ["53,22 72,22", "53,29 72,29"], thread="navy", w=2.2)], 9, 54, 40), cushion("mustard check", soft(4, 38, 100, 66, 13), [("mustard dots", "54,30 110,30 110,110 54,110")]), cushion("brown dots", curve("3,40 105,40", n=4) + curve("104,60 84,74 54,80 24,74 4,60", n=6)), button(54, 70, 6, "butter", "red")],
    books=[*[v for x, y, w, c, d in ((6, 76, 96, "blue dots", "sky check"), (12, 50, 84, "red flower", "coral check"), (4, 24, 90, "mustard dots", "butter check")) for v in (cushion(c, soft(x, y, w, 26, 8), [(d, box(x + 10, y - 2, 10, 32)), ("cream pin", box(x + 32, y + 6.5, w, 13))]),)], cord(curve("66,38 70,50 64,62 70,74"), 4, "red")],
    recorder=[cushion("orange dots", soft(2, 16, 104, 86, 8), [("cream", "0,74 110,74 110,110 0,110")]), cord("14,62 34,70 74,70 94,62", 2.4, "brown"), *[v for x in (29, 79) for v in (cushion("butter check", disc(x, 44, 22), [("navy", disc(*at(x, 44, 12.5, a), 5)) for a in (18 + x, 138 + x, 258 + x)]), button(x, 44, 4.4, "red", "cream", 2))], *[button(22 + 16 * i, 88, 5, c, "navy", 2) for i, c in enumerate(("red", "teal", "teal"))], limb("navy", (72, 88), (92, 88), 6, None)],
    podcasts=[cord(arc(54, 42, 34, -8, 188), 5, "mustard"), limb("mustard", (54, 78), (54, 96), 9), cushion("red dots", disc(54, 99, 30, 9)), cushion("blue dots", soft(31, -2, 46, 66, 23), [("sky check", "20,-10 90,-10 90,30 20,30"), ("butter", "20,30 90,30 90,37 20,37")]), button(54, 49, 4.6, "red", "cream", 2)],
    radio=[*[limb("brown", (x, 103), (x, 106), 9) for x in (26, 82)], cushion("brown dots", [(12, 102)] + arc(54, 44, 42, 180, 360) + [(96, 102)], [("tan check", "0,68 110,68 110,110 0,110")]), cushion("butter", [(26, 61)] + arc(54, 41, 28, 180, 360) + [(82, 61)], [("coral", [(x, 6), (x, 64)], 5) for x in (40, 54, 68)], w=2.2), cushion("cream", disc(54, 85, 11), w=2.2), cord("54,85 60,79", 2.4, "red"), button(28, 85, 6, "mustard", "red", 2), button(80, 85, 6, "mustard", "red", 2)],
    tv=[*[limb("brown", a, b, 7) for a, b in (((34, 80), (30, 98)), ((74, 80), (78, 98)), ((22, 80), (12, 105)), ((86, 80), (96, 105)))], cushion("mustard dots", soft(2, 14, 104, 70, 13), [("orange check", "80,0 110,0 110,110 80,110")]), cushion("sky", soft(11, 23, 64, 52, 11), [("butter", "24,0 37,0 37,100 24,100"), ("leaf", "37,0 50,0 50,100 37,100"), ("rose", "50,0 63,0 63,100 50,100"), ("blue", "63,0 90,0 90,100 63,100")], w=2.4), button(92, 36, 6, "cream", "red"), button(92, 54, 6, "cream", "red")],
    translate=[cushion("coral dots", _pillow(33, 34, 34, -9), [("cream", turned("10,52 24,13 38,52", -9, 33, 34), 7), ("cream", turned("15,41 33,41", -9, 33, 34), 6)]), cushion("blue dots", _pillow(74, 72, 35, 7), [("cream", turned(q, 7, 74, 72), 6) for q in ("73,47 76,55", "54,61 94,61", curve("84,62 77,76 68,86 55,94"), curve("64,62 71,76 80,86 93,94"))])],
    school=all_turned([cushion("red", disc(54, 99, 9), w=2.2), limb("brown check", (54, 34), (54, 2), 15), cushion("mustard dots", curve("36,46 42,36 54,33 66,36 72,46 77,70 92,88 97,96", n=6) + curve("54,100 11,96", n=4) + curve("16,88 31,70 36,46", n=6), [("butter check", "0,80 110,80 110,110 0,110")]), cushion("red", soft(38, 30, 32, 9, 4), w=2)], 17),
    drawing=[*all_turned([cushion("red", "48,66 60,66 60,6 54,-8 48,6", [("cream", "40,-20 70,-20 70,8 40,8"), ("red", "50,-20 58,-20 57,-1 51,-1")], w=2.2)], -20, 54, 84), *all_turned([limb("mustard", (54, 74), (54, 24), 8), cushion("rose", curve("54,-14 62,2 61,16 54,22 47,16 46,2", True)), limb("gray", (50, 22), (58, 22), 7)], 2, 54, 84), *all_turned([cushion("blue", "48,66 60,66 60,8 54,-6 48,8", [("cream", "40,-20 70,-20 70,10 40,10"), ("blue", "50,-20 58,-20 57,1 51,1")], w=2.2)], 23, 54, 84), cushion("teal check", "22,48 86,48 80,106 28,106", [("butter dots", "0,64 110,64 110,86 0,86")]), limb("teal", (22, 48), (86, 48), 9)],
    recipes=[cushion("white", curve("20,62 4,46 6,24 26,16 38,2 54,-2 70,2 82,16 102,24 104,46 88,62", True), [("cream dots", "-4,0 34,0 40,70 -4,70"), ("cream dots", "112,0 74,0 68,70 112,70")], [curve("38,60 34,44 36,30"), curve("54,60 54,40 54,22"), curve("70,60 74,44 72,30")], thread="red"), cushion("red check", curve("18,60 54,66 90,60", n=5) + curve("88,96 54,102 20,96", n=5))],
    tickets=[*all_turned([cushion("mustard dots", _ticket(6, 22, 92, 48), quilt=["76,26 76,66"], thread="red")], -24, 54, 50), *all_turned([cushion("coral dots", _ticket(4, 48, 98, 50), [("cream", soft(14, 57, 54, 32, 3))], ["78,52 78,94"]), button(41, 73, 7.5, "red", "cream")], -8, 54, 70)],
    flashlight=[cushion("butter check", "62,24 112,0 112,52 62,34", pipe="mustard"), cushion("leaf dots", curve("14,106 18,94 34,88 54,86 74,88 90,94 94,106", n=6)), cushion("red dots", "36,96 43,42 65,42 72,96", [("cream", "20,54 90,54 90,68 20,68"), ("cream", "20,81 90,81 90,92 20,92")]), cushion("butter", soft(43, 18, 22, 22, 2)), cushion("red", "37,20 54,0 71,20"), limb("navy", (39, 41), (69, 41), 7, "plum")],
    compass=[cushion("mustard check", disc(78, 32, 30), quilt=[disc(78, 32, 21) + [(99, 32)]], thread="red"), limb("orange", (62, 44), (70, 52), 9), cushion("mustard dots", disc(44, 66, 42), [("cream", disc(44, 66, 31))]), *[cord([at(44, 66, 24, a), at(44, 66, 27, a)], 3, "navy") for a in (0, 90, 180, 270)], cushion("red", turned("44,42 51,66 37,66", 34, 44, 66), w=1.6), cushion("blue", turned("44,90 51,66 37,66", 34, 44, 66), w=1.6), button(44, 66, 4, "butter", "navy", 0)],
    scanner=[cushion("blue check", "72,38 92,28 92,98 72,107"), cushion("blue", "72,38 78,16 92,28"), cushion("sky dots", "14,38 72,38 72,107 14,107"), cushion("white dots", "14,38 23,15 80,15 72,38"), limb("cream", (25, 10), (79, 10), 11), cushion("white", soft(21, 54, 44, 38, 3), [("night", [(x, 59), (x, 87)], w) for x, w in ((27, 3.4), (33, 2), (39, 4.4), (45.5, 2), (51.5, 4), (58.5, 2.6))], w=2)],
    passwords=[*all_turned(_key("mustard dots", "mustard check"), 26, 54, 22), *all_turned(_key("teal dots", "teal check"), -20, 54, 22), *all_turned([cushion("red", soft(45, 34, 19, 34, 5), w=2.2), button(54.5, 56, 4, "cream", "red", 2)], 66, 54, 22), cord(disc(54, 20, 17) + [(71, 20)], 4.4, "orange")],
    security=[cushion("blue dots", curve("6,18 30,16 54,3 78,16 102,18", n=6) + curve("102,18 100,54 84,84 54,106 24,84 8,54 6,18", n=8), [("sky check", "54,-5 110,-5 110,110 54,110")], echo=6), cushion("mustard", disc(54, 50, 21), w=2.4), cord([(54, 46), (54, 47)], 11), cord([(54, 47), (54, 60)], 5.5)],
    assistant=[*[cord(arc(54, 60, r, a, a + 34), 4, "red") for r, a in ((55, 196), (55, 310))], limb("brown", (54, 34), (54, 24), 9), button(54, 20, 9, "red", "cream", 0), cushion("mustard dots", arc(54, 80, 43, 180, 360), [("butter check", arc(54, 80, 60, 180, 238, 8) + [(54, 80), (54, 80)])], [curve("25,72 30,57 43,46")], thread="red"), cushion("blue dots", soft(4, 78, 100, 19, 8))],
    search=[*[limb("brown", (52, 58), q, 7) for q in ((54, 106), (20, 104), (86, 104))], *all_turned([limb("navy", (3, 40), (9, 40), 15, "plum"), cushion("red dots", soft(8, 30, 28, 20, 3)), cushion("mustard", soft(32, 27, 12, 26, 3)), cushion("blue dots", soft(42, 24, 48, 32, 4), [("sky check", "66,0 100,0 100,100 66,100")]), cushion("mustard", soft(86, 20, 14, 40, 4)), cushion("sky", disc(101, 40, 5, 18), w=2.2)], -20, 52, 50), button(52, 58, 6, "mustard", "red", 2)],
    downloads=[cushion("brown", "12,58 96,58 96,80 12,80", puff=.4), cushion("red dots", "40,-4 68,-4 68,30 86,30 54,68 22,30 40,30", [("coral check", "54,-10 100,-10 100,80 54,80")]), cushion("tan check", "10,66 98,66 92,106 16,106", [("tan dots", "54,50 110,50 110,110 54,110")]), cushion("tan dots", "10,66 -4,52 24,54 38,66"), cushion("tan dots", "98,66 112,52 84,54 70,66"), cushion("butter", soft(45, 80, 18, 13, 3), w=2)],
    cloud=[*_sock(20, 60, "red stripe", "cream"), *_sock(60, 60, "teal stripe", "butter"), cushion("white", curve("20,62 4,54 2,38 16,28 26,28 32,10 50,2 68,8 76,20 94,20 106,34 104,52 90,62 54,64", True), [("sky dots", "-4,48 30,42 60,52 112,40 112,80 -4,80"), ("sky check", "68,-4 112,-4 112,44 74,50")], [curve("28,40 34,28 46,24 56,32")], thread="blue"), *[limb("brown", (x, 57), (x, 65), 5, "navy", 1.6) for x in (24, 32, 64, 72)]],
    home=[cushion("brown check", "72,4 86,4 86,34 72,34"), cushion("cream dots", "15.4,50 92.6,50 95,105.4 54,106.6 13,105.4"), *[cushion("butter", soft(x, 64, 17, 19, 2), quilt=[[(x + 8.5, 64), (x + 8.5, 83)]], thread="brown", w=2.2) for x in (20, 71)], cushion("teal", [(43, 106), (43, 76)] + arc(54, 76, 11, 180, 360, 9) + [(65, 106)], w=2.4), button(60, 90, 2.4, "mustard", "red", 0), cushion("red dots", "26,12 82,12 108,54 0,54", [("coral check", "20,0 44,0 34,34 0,34"), ("red flower", "44,0 70,0 72,34 34,34"), ("coral check", "24,34 58,34 60,60 18,60"), ("coral flower", "86,34 110,34 110,60 88,60")])],
    people=[limb("mustard dots", (36, 50), (92, 47), 10), limb("teal dots", (72, 50), (16, 47), 10), *_friend(31, "mustard dots", "tan", "brown", "blue check", -1), *_friend(77, "teal dots", "#A8693F", "night", "red check", 1), limb("tan", (89, 50), (94, 55), 9), limb("#A8693F", (19, 50), (14, 55), 9)],
    plants=[limb("pine", (54, 84), (54, 50), 8), cushion("leaf leaf", curve("52,78 40,62 22,58 14,64 24,78 40,82", True), quilt=[curve("48,77 34,70 20,65")]), cushion("leaf leaf", curve("56,74 68,58 86,54 94,60 84,74 68,78", True), quilt=[curve("60,73 74,66 88,61")]), cushion("mustard dots", [p for i in range(12) for p in (at(54, 28, 24, 30 * i - 15), at(54, 28, 33, 30 * i - 8), at(54, 28, 36, 30 * i), at(54, 28, 33, 30 * i + 8))], quilt=[[at(54, 28, 18, a), at(54, 28, 27, a)] for a in range(15, 375, 30)], thread="red"), cushion("brown check", disc(54, 28, 16)), cushion("coral dots", "26,86 82,86 76,112 32,112", [("coral check", "54,70 110,70 110,120 54,120")]), limb("red", (25, 86), (83, 86), 11)],
    sleep=[cushion("brown", soft(-2, 22, 14, 82, 6)), cushion("brown", soft(98, 48, 13, 56, 6)), cushion("tan", soft(8, 78, 94, 16, 3)), cushion("white dots", curve("12,72 12,52 22,46 40,48 48,58 48,74", True)), cushion("rose dots", curve("34,64 48,48 72,44 96,50", n=6) + curve("101,60 101,92", n=4) + curve("66,95 32,92", n=4) + [(32, 76)], [("butter check", "50,30 72,30 70,66 48,68"), ("sky dots", "72,30 110,30 110,66 70,66"), ("teal flower", "20,72 50,68 52,110 20,110"), ("pink", "50,68 74,66 76,110 52,110"), ("mustard check", "74,66 110,66 110,110 76,110")])],
    calm=[limb("brown check", (12, 100), (12, 44), 11), limb("brown check", (96, 100), (96, 44), 11), cord("14,58 28,68", 3, "tan"), cord("94,58 80,68", 3, "tan"), limb("white", (28, 66), (40, 70), 12), cushion("red stripe", curve("20,60 34,74 54,79 74,74 88,60", n=6) + curve("80,82 66,94 54,97 42,94 28,82 20,60", n=6), [("butter check", "44,60 66,60 66,110 44,110")]), cushion("leaf dots", curve("14,46 -4,40 -6,22 6,6 24,4 36,18 34,38", True), quilt=[curve("14,40 14,26 18,16")]), cushion("pine flower", curve("94,46 112,40 114,22 102,6 84,4 72,18 74,38", True), quilt=[curve("94,40 94,26 90,16")])],
    sports=[cushion("white", disc(54, 54, 51, n=72), [("navy dots", _ball)] + [("navy dots", [at(54, 54, z, 72 * i - 90 + a) for z, a in ((37, 0), (45, 20), (60, 18), (60, -18), (45, -20))]) for i in range(5)], [[at(54, 54, 17, 72 * i - 90), at(54, 54, 37, 72 * i - 90)] for i in range(5)] + [[at(54, 54, 45, 72 * i - 70), at(54, 54, 43.5, 72 * i - 54), at(54, 54, 45, 72 * i - 38)] for i in range(5)], thread="gray")],
    work=[cord(curve("26,78 34,96 52,102 70,96 78,78"), 4, "brown"), cushion("mustard dots", arc(50, 72, 43, 180, 360), [("butter check", "38,0 62,0 62,90 38,90")], [curve("20,66 21,52 28,42"), curve("80,66 79,52 72,42")], thread="red"), cushion("orange", band(50, 72, 36, 49, 226, 314)), cushion("orange dots", curve("2,66 50,69 92,67 112,79 108,87 90,82 50,83 2,79", True)), button(50, 54, 6.5, "red", "cream")],
    gifts=[cushion("lilac stripe", curve("14,54 94,54", n=3) + curve("94,98 74,105 54,107 34,105 14,98", n=5), [("pink flower", "38,40 70,40 70,110 38,110")]), cushion("lilac dots", curve("6,46 54,40 102,46", n=5) + curve("102,60 54,66 6,60", n=5), [("pink", "38,30 70,30 70,70 38,70")]), *[cushion("rose dots", [(54 + d * (a - 54), b) for a, b in curve("56,36 66,14 84,0 100,6 100,24 84,36", True)], quilt=[[(54 + d * (a - 54), b) for a, b in curve("62,33 78,20 92,16")]]) for d in (-1, 1)], *[cushion("rose dots", [(54 + d * (a - 54), b) for a, b in P("55,38 66,38 80,64 71,62 66,69")]) for d in (-1, 1)], cushion("rose", disc(54, 34, 9, 8))],
    tasks=[cushion("teal dots", soft(10, 8, 88, 98, 8)), cushion("white", soft(19, 20, 70, 78, 3), w=2.2), cushion("mustard", soft(35, 0, 38, 20, 6)), button(54, 9, 4, "cream", "red", 0), *[v for y in (39, 61) for v in (cord([(27, y - 1), (32, y + 6), (43, y - 8)], 5, "pine"), stitch([(52, y), (81, y)], "navy", 2))], button(35, 83, 6.4, "red", "cream"), stitch("52,83 74,83", "navy", 2)],
    meetings=[*[cushion(c, disc(54 + 44 * a, 54 + 44 * b, 15), quilt=[disc(54 + 44 * a, 54 + 44 * b, 9) + [(63 + 44 * a, 54 + 44 * b)]]) for a, b, c in ((0, -1, "teal dots"), (1, 0, "mustard dots"), (0, 1, "teal dots"), (-1, 0, "mustard dots"))], cushion("red dots", disc(54, 54, 35), [("coral check", "54,0 110,0 110,54 54,54"), ("coral check", "0,54 54,54 54,110 0,110")]), cushion("cream", turned(box(44, 43, 20, 25), 14, 54, 55), quilt=[turned("48,50 60,50", 14, 54, 55), turned("48,57 60,57", 14, 54, 55)], thread="navy", w=2), button(75, 42, 5.5, "butter", "navy", 0), button(32, 66, 5.5, "butter", "navy", 0)],
)
STYLE = dict(name="Patchwork", has=tuple(THINGS), draw=draw, halo=.95)

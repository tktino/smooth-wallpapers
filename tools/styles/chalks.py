"""Drawn on Dark, drawn anew: colored chalk on slate, by lamplight. The light falls from the upper left. The lit side of a thing is drawn with the broad side of the stick, two or three colors are rubbed into each other with a finger, and the shadow side is left to the stone. Each thing lies on its own piece of slate, broken closely along its outline."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from pebbles import P, at, blur, curve, disc, lin, rough, step, turned

M = 864
WHITE, CREAM, YELLOW, OCHER, ORANGE, RED, ROSE, PINK, VIOLET, BLUE, SKY, TEAL, GREEN, LIME, BROWN, TAN, GRAY = "#F6F1E4", "#F2DFB4", "#FBCF4B", "#D99A3A", "#F48A3C", "#E8503F", "#F08A94", "#F7B9B4", "#A884DA", "#4C86E0", "#8CC8F0", "#3DB8AE", "#58AE5C", "#A9D35C", "#A9683F", "#D9A878", "#AEB8C2"
NIGHT = lin("#2B3A78")


# ---- what the hand does
def side(c, poly, dark=None, light=None, a=-38, press=.80, round=1., holes=(), wipe=1., band=5.2, size=None, glow=1.):
    """An area laid with the broad side of the stick. dark, light: what is rubbed in on the shadow side and set on the lit side."""
    return dict(kind="side", c=c, q=P(poly), dark=dark, light=light, a=a, press=press, round=round, holes=[P(h) for h in holes], wipe=wipe, band=band, size=size, glow=glow)


def edge(c, path, w=1.8, press=.95, wipe=0., taper=.35, wild=.22):
    """A line with the edge of the stick."""
    return dict(kind="edge", c=c, q=P(path), w=w, press=press, wipe=wipe, taper=taper, wild=wild)


def was(path, w=1.1):
    """A line that was put right and wiped, and still shows a little."""
    return dict(kind="edge", c="#C9CFD2", q=P(path), w=w, press=.34, wipe=0., taper=.1, wild=.2, faint=True)


ring = lambda x, y, r, ry=None, a=0, b=360, n=40: [(x + r * math.cos(math.radians(a + (b - a) * i / n)), y + (ry or r) * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
box = lambda x, y, w, h, deg=0, X=None, Y=None: turned([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], deg, x + w / 2 if X is None else X, y + h / 2 if Y is None else Y)
all_turned = lambda S, deg, x=54, y=54: [dict(s, q=turned(s["q"], deg, x, y), **({"holes": [turned(h, deg, x, y) for h in s["holes"]], "a": s["a"] + deg} if s["kind"] == "side" else {})) for s in S]


# ---- the stone and its tooth
def _roll(r, k): return np.roll(rough(r), (k * 211 % M, k * 397 % M), (0, 1))


@lru_cache(None)
def tooth():
    """What the chalk catches on: grain, and fine scratches along the cleavage."""
    a = .80 * rough(.10) + .52 * rough(.20) + .22 * rough(.6); s = blur(np.random.default_rng(5).normal(0, 1, (M, M)).astype(np.float32), 1); s = np.stack([np.roll(s, i * 2 // 5, 0).take(range(i, i + M), 1, mode="wrap") for i in range(0, 40, 2)]).mean(0); a = a + .28 * s / s.std(); return (a / a.std()).astype(np.float32)


def grown(m, r):
    """A form made larger all round by r units."""
    k = r * M / 108; f = np.minimum(np.arange(M), M - np.arange(M)).astype(np.float32); d = (np.hypot(f[None], f[:, None]) <= k).astype(np.float32); return np.fft.irfft2(np.fft.rfft2((m > .5).astype(np.float32)) * np.fft.rfft2(d), (M, M)) > .5


def filled(q, holes=()):
    im = Image.new("L", (M * 2, M * 2)); d = ImageDraw.Draw(im); d.polygon([(x * M / 54, y * M / 54) for x, y in q], fill=255)
    for h in holes: d.polygon([(x * M / 54, y * M / 54) for x, y in h], fill=0)
    return np.asarray(im.resize((M, M), Image.BOX), np.float32) / 255


def drawn_line(q, w, taper, wild, seed):
    """The mark of a stick pulled along a path: never quite the same width."""
    p = np.array(q, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(6, int(l[-1] / .35)); t = np.linspace(0, l[-1], n); x, y = np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1]); g = np.random.default_rng(seed); no = lambda s: np.interp(t, np.linspace(0, l[-1], max(3, int(l[-1] / s) + 2)), g.normal(0, 1, max(3, int(l[-1] / s) + 2)))
    x, y = x + wild * .8 * no(9), y + wild * .8 * no(9); r = w / 2 * (1 + .16 * no(4)); e = np.minimum(t, l[-1] - t) / max(1e-6, min(l[-1] * .3, w * 3)); r = r * (1 - taper + taper * np.clip(e, 0, 1)); im = Image.new("L", (M * 2, M * 2)); d = ImageDraw.Draw(im); k = M / 54
    for a, b, c in zip(x, y, r): c = max(c, .2); d.ellipse([(a - c) * k, (b - c) * k, (a + c) * k, (b + c) * k], fill=255)
    return np.asarray(im.resize((M, M), Image.BOX), np.float32) / 255


# ---- a picture
def render(S, dust=1.):
    """Chalk layer, how much of the stone it covers, and the form of all of it."""
    K = M / 108; C = np.zeros((M, M, 3), np.float32); A = np.zeros((M, M), np.float32); U = np.zeros((M, M), np.float32); yy, xx = (np.mgrid[0:M, 0:M].astype(np.float32) + .5) / K; catch = lambda p, soft=.42: step(-soft, soft, tooth() + (p * 3.5 - 1.55))

    def lay(c, a): nonlocal C, A; a = np.clip(a, 0, 1); C = C * (1 - a[..., None]) + (c if c.ndim > 1 else c[None, None]) * a[..., None]; A = A * (1 - a) + a
    for i, o in enumerate(S):
        seed = i * 17 + int(abs(o["q"][0][0]) * 7) + 3
        if o["kind"] == "edge":
            m = drawn_line(o["q"], o["w"], o["taper"], o["wild"], seed); m = step(.32, .68, blur(m, .14 * K) + .10 * _roll(.3, seed))
            if o["wipe"]: w = step(.05, .4, blur(m, .6 * K)) * o["wipe"]; C *= (1 - .92 * w)[..., None]; A *= 1 - .92 * w
            c = lin(o["c"]); lay(c, m * catch(o["press"] + .06 * _roll(2.2, seed)) * (.55 if o.get("faint") else .97))
            if o.get("faint"): lay(c, blur(m, .9 * K) * .10)
            else: U = np.maximum(U, m)
            continue
        raw = filled(o["q"], o["holes"]); m = step(.30, .70, blur(raw, .30 * K) + .11 * _roll(.45, seed) + .07 * _roll(1.6, seed)); U = np.maximum(U, raw)
        q = np.array(o["q"]); size = o["size"] or max(3., min(np.ptp(q[:, 0]), np.ptp(q[:, 1]))); r = size * .20 * K; h = blur(raw, max(2, r)); gy, gx = np.gradient(h); L = np.clip(.60 + o["round"] * 1.15 * (gx * .60 + gy * .74) * r * 1.9, 0, 1); L = np.clip(L + .05 * _roll(5, seed), 0, 1)
        if o["wipe"]: w = step(.04, .42, blur(raw, .55 * K)) * o["wipe"]; C *= (1 - .96 * w)[..., None]; A *= 1 - .96 * w
        c = lin(o["c"]); dark = lin(o["dark"]) if o["dark"] else c * .42 + NIGHT * .30; light = lin(o["light"]) if o["light"] else c * .38 + lin(CREAM) * .66
        # rubbed in with a finger: soft, thin, no grain
        lay(dark * (1 - L[..., None]) + c * L[..., None], m * (.34 + .40 * L) * (.88 + .12 * _roll(3, seed)) * step(0, 1, blur(raw, .9 * K) * 1.25))
        # the broad side of the stick, stroke beside stroke
        t = math.radians(o["a"]); v = (yy - 54) * math.cos(t) - (xx - 54) * math.sin(t); f = v / o["band"] + .16 * _roll(9, seed) + .05 * _roll(3, seed); n = np.floor(f).astype(int); g = np.random.default_rng(seed).normal(0, 1, 97); f = f - n; w1 = np.random.default_rng(seed + 1).normal(0, 1, 1024); z = (v + .5 * _roll(9, seed)) * 3.1 + 400; s = (np.interp(z % 1023, np.arange(1024), w1)).astype(np.float32) * .085 + g[n % 97] * .075 - .20 * (np.abs(f - .5) * 2) ** 7 + .05 * (f - .5)
        mix = step(.18, .62, L + .10 * _roll(2.5, seed + 1) + s * .8)[..., None]; lay(dark * (1 - mix) + c * mix, m * catch(o["press"] * (.42 + .72 * L) + s) * .97)
        # the light, set last and pressed hard
        if o["glow"]: t = math.radians(o["a"] + 24); v = (yy * math.cos(t) - xx * math.sin(t)) / o["band"] * 1.5 + .2 * _roll(7, seed); s = .16 * np.sin(v * 6.283); lay(light, m * catch(np.clip((L - .66) * 2.5, 0, .9) * o["glow"] + s * (L > .66)) * step(.66, .80, L) * .92)
    if dust:      # what falls from the stick
        g = np.random.default_rng(len(S) * 13 + 5); im = Image.new("L", (M, M)); d = ImageDraw.Draw(im); yb = np.nonzero((U > .5).any(1))[0].max() / K; row = np.nonzero((U[int((yb - 9) * K):] > .5).any(0))[0]; x0, x1 = row.min() / K, row.max() / K; cs = [lin(s["c"]) for s in S if s["kind"] == "side"] or [lin(WHITE)]; under = 1 - step(.1, .5, blur(U, .4 * K))
        for c in (cs[0], cs[len(cs) // 2], lin(WHITE)):
            im.paste(0, (0, 0, M, M))
            for _ in range(46):
                x, y, r = g.uniform(x0 - 1, x1 + 1), yb + abs(g.normal(0, 2.1)) - .6, g.uniform(.10, .34); d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=int(g.uniform(110, 230)))
            lay(c, np.asarray(im, np.float32) / 255 * under * dust)
    return C, A, U


def outlines(m):
    """The outer lines round a form, walked along the sides of the points; holes are left out. Three units of the picture are one step."""
    b = np.pad(m[1::3, 1::3], 1); H = np.argwhere(b & ~np.roll(b, 1, 0)); seen, out = set(), []
    for y0, x0 in H:
        if (y0, x0) in seen: continue
        x, y, dx, dy, o = x0, y0, 1, 0, []            # the form lies to the right of the way
        while True:
            if dx == 1: seen.add((y, x))
            o.append((x, y)); x, y = x + dx, y + dy
            ahead_left = b[(y - 1 if dx == 1 or dy == -1 else y), (x if dx == 1 or dy == 1 else x - 1)]; ahead_right = b[(y if dx == 1 or dy == 1 else y - 1), (x if dx == 1 or dy == -1 else x - 1)]
            if ahead_left: dx, dy = dy, -dx
            elif not ahead_right: dx, dy = -dy, dx
            if (x, y, dx, dy) == (x0, y0, 1, 0): break
        q = np.array(o, float); area = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)) / 2
        if area > 60: out.append((q - 1) * 3 * 108 / M)
    return out


def stone(U):
    """The piece of slate under a drawing: broken off in straight splinters along the outline, the break lighter than the face."""
    K = M / 108; near = grown(np.maximum(U, np.roll(U, int(1.3 * K), 0)), 5.6); near = ~grown(~near, 1.9); g = np.random.default_rng(int(near.sum()) % 9973); face, body = Image.new("L", (M * 2, M * 2)), Image.new("L", (M * 2, M * 2)); cut = Image.new("L", (M * 2, M * 2), 128); F, B, D = ImageDraw.Draw(face), ImageDraw.Draw(body), ImageDraw.Draw(cut)
    for q in outlines(near):
        l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([q, q[:1]]), axis=0).T))]; t = [0.]
        while t[-1] < l[-1] - 5: t.append(t[-1] + g.choice([g.uniform(2.2, 4.5), g.uniform(4.5, 9)]))
        t = np.array(t[:-1] if l[-1] - t[-1] < 2 else t); w = np.vstack([q, q[:1]]); v = np.stack([np.interp(t, l, w[:, i]) for i in (0, 1)], -1); e = np.stack([np.interp((t + 1.5) % l[-1], l, w[:, i]) - np.interp((t - 1.5) % l[-1], l, w[:, i]) for i in (0, 1)], -1); n = np.stack([-e[:, 1], e[:, 0]], -1); n = n / np.maximum(np.hypot(*n.T), 1e-6)[:, None]
        v = np.clip(v - n * g.uniform(-.3, .7, (len(v), 1)), .8, 107.2); u = v + n * g.uniform(.9, 2.5, (len(v), 1)); k = 2 * K; B.polygon([tuple(a * k) for a in v], fill=255); F.polygon([tuple(a * k) for a in u], fill=255)
        for i in range(len(v)):
            a, b = v[i], v[(i + 1) % len(v)]; c, d = u[(i + 1) % len(v)], u[i]; m = b - a; m = np.array([m[1], -m[0]]) / max(1e-6, math.hypot(*m)); lit = 128 + 74 * float(m @ np.array([-.60, -.80])) + g.normal(0, 17); D.polygon([tuple(z * k) for z in (a, b, c + n[(i + 1) % len(v)], d + n[i])], fill=int(np.clip(lit, 70, 235)))
    small = lambda im: np.asarray(im.resize((M, M), Image.BOX), np.float32) / 255
    a = np.maximum(small(body), step(.3, .7, blur(grown(U, 1.5).astype(np.float32), .2 * K))); rim = np.clip(a - np.maximum(small(face), grown(U, .9)), 0, 1) * (a > 0); a = a.copy(); a[:3] = a[-3:] = 0; a[:, :3] = a[:, -3:] = 0
    flat = lin("#262D37") * (1 + .10 * _roll(6, 1) + .08 * _roll(1.2, 2) + .12 * tooth())[..., None]; e = lin("#A3AFBC") * np.clip(small(cut) * 1.75 - .12 + .09 * tooth() + .08 * _roll(.7, 4), .22, 1.5)[..., None]; return flat * (1 - rim[..., None]) + e * rim[..., None], a


def fit(S, size=93.5):
    """Set the drawing so that it fills the icon, slate included."""
    q = np.array([v for s in S if not s.get("faint") for v in s["q"]]); w = max([s.get("w", 0) for s in S]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; f = lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 53.4) for x, y in p]; return [dict(s, q=f(s["q"]), **({"holes": [f(h) for h in s["holes"]]} if "holes" in s else {}), **({"w": s["w"] * k} if "w" in s else {})) for s in S]


@lru_cache(4)
def whole(job):
    S = fit(THINGS[job]); C, A, U = render(S); base, a = stone(U); A = np.minimum(A, a); out = base * (1 - A[..., None]) + C * a[..., None]; return np.clip(out, 0, 1) ** (1 / 2.2), a


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(np.float32); n = [Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS) for i in range(4)] if px != M else [Image.fromarray(im[..., i]) for i in range(4)]; q = np.stack([np.asarray(v) for v in n], -1); al = np.clip(q[..., 3:], 0, 1); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
def _coil(a, b, n, r, sag=0):
    """A coiled cord from a to b."""
    o = []
    for i in range(n * 14 + 1): t = i / (n * 14); w = t * n * 2 * math.pi; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); o.append((a[0] + dx * t + r * .8 * math.sin(w) * dx / l + r * (1 - math.cos(w)) * -dy / l, a[1] + dy * t + sag * math.sin(math.pi * t) + r * .8 * math.sin(w) * dy / l + r * (1 - math.cos(w)) * dx / l))
    return o


def _cog(x, y, r, n, tooth_, turn=0):
    o = []
    for i in range(n):
        for d, q in ((-.27, 0), (-.17, 1), (.17, 1), (.27, 0), (.5, 0)): o.append(at(x, y, r + tooth_ * q, turn + (i + d) * 360 / n))
    return o


def _horn(x, y, rx, ry, seed=0):
    """The scalloped mouth of a horn: ten petals."""
    return [(x + rx * (1 + .07 * abs(math.sin(math.radians(t * 5 - 90)))) * math.cos(math.radians(t)), y + ry * (1 + .07 * abs(math.sin(math.radians(t * 5 - 90)))) * math.sin(math.radians(t))) for t in range(0, 360, 3)]


_dog = curve("36,50 30,62 27,78 26,96 24,104 40,107 60,107 76,106 88,103 90,92 84,76 76,62 70,48", True)
THINGS = dict(
    phone=all_turned([was(curve("4,50 14,30 34,21 54,19 78,22")), side(RED, curve("10,56 12,42 26,32 54,28 82,32 96,42 98,56 90,58 76,52 66,44 54,42 42,44 32,52 18,58", True), dark="#8E2B5A", light="#FFC08A"), *[v for x, d in ((19, 8), (89, -8)) for v in all_turned([side("#D8433F", box(x - 9, 48, 18, 13), dark="#7A2452", light="#FFB48A"), side(ORANGE, curve([(x - 19, 66), (x - 15, 58), (x, 56), (x + 15, 58), (x + 19, 66), (x + 18, 73), (x, 75), (x - 18, 73)], True), dark="#A03A48", light="#FFE0A0"), side("#5A2A58", disc(x, 73, 17, 4.4), dark="#2E1C44", light="#C080A0", a=0), *[edge(PINK, [(x + k, 73), (x + k + .2, 73.1)], 1.7, taper=0) for k in (-9, -3, 3, 9)]], d, x, 60)], edge("#FFE0B0", curve("24,39 38,34.5 54,33 68,34")  , 2)], -38) + [edge(SKY, _coil((90, 42), (68, 106), 9, 4.6), 2.5, wild=.1, wipe=.8)],
    messages=[side("#7F9BD0", "88,56 112,50 110,60 114,66 104,70 90,68", dark="#4B4E9A"), side("#6E8CC8", curve("46,44 34,24 34,2 42,-10 52,6 62,28 64,46", True), dark="#44428C", a=66), side("#A9BFE8", curve("26,46 34,38 46,40 62,46 82,52 94,58 88,68 70,75 50,72 36,62", True), dark="#5C5AA8", light=WHITE), side("#9FD8CF", curve("18,38 24,30 34,31 40,40 42,54 36,60 28,52", True), dark="#6A5CB8", light="#F4E9FF"), side("#C6D6F2", curve("48,50 58,22 78,0 98,-10 94,6 90,18 84,30 76,42 66,56 56,62", True), dark="#6568B4", light=WHITE, a=-58), *[edge("#4A4C92", curve(q), 1.5) for q in ("62,52 76,28 94,4", "68,52 82,34 90,20", "57,54 66,30 80,10")], side(YELLOW, "19,39 8,43 20,45", dark=ORANGE), edge("#1E2438", "26,38.5 26.4,38.6", 3.6), side(CREAM, "-10,46 18,42 22,64 -6,68", dark=TAN, light=WHITE, round=.6, a=-10), edge("#B8794A", "-9,47 9,57 17,43", 1.5), side(RED, disc(8.4, 56.4, 3.6))],
    mail=[side(BROWN, "46,66 62,66 63,112 45,112", dark="#5A3560", light="#F0B884", a=84), *[edge(GREEN, curve(q), 2.6) for q in ("40,112 38,104 33,99", "46,112 44,102 47,95", "64,112 66,102 72,97", "70,112 71,106 78,104")], side("#5FA6EC", curve("34,66 34,36 38,24 50,18 88,18 100,24 104,36 104,66"), dark="#3A3F9C", light="#D6F0FF", a=-8), side(TEAL, curve("4,68 4,38 8,25 19,19 30,25 34,38 34,68"), dark="#2A5A94", light="#D2FFF0", a=80), side("#1F2A44", curve("10,38 13,29 19,26 25,29 28,38"), round=.2, press=.6, glow=0), side(CREAM, "10,22 34,12 40,28 16,38", dark=TAN, light=WHITE, a=-22, round=.5), edge("#B8794A", "11,23 26,27 34,13", 1.3), edge(CREAM, "9,54 29,54", 2), side(RED, "78,42 84,42 84,6 102,6 102,20 84,20", dark="#8E2B5A", light=PINK, round=.8), edge(CREAM, "81,44 81.3,44.2", 4)],
    camera=[was("2,22 2,96 40,98"), side("#8C5A44", curve("4,30 8,25 100,25 104,30 104,92 100,97 8,97 4,92", True), dark="#4A3068", light="#F2B07C", a=-6), side(GRAY, "3,25 105,25 100,14 8,14", dark="#5B6398", light=WHITE, a=0, round=.7), side(GRAY, "40,14 68,14 65,2 43,2", dark="#5B6398", light=WHITE), side("#8FD6F4", "46,11 62,11 61,5 47,5", dark=BLUE, glow=.6, wipe=.6), side(RED, "82,14 94,14 93,7 83,7", dark="#8E2B5A"), side("#C75B4A", "24,32 84,32 84,92 24,92", dark="#6A2A5A", light=PINK, a=0, round=.7), *[edge("#5A2448", q, 1.9) for q in ("28,36 80,36 80,88 28,88 28,36", "32,40 76,40 76,84 32,84 32,40")], side(YELLOW, disc(54, 62, 22), dark="#A8623A", light=WHITE), side("#26304E", disc(54, 62, 16.5), dark="#26304E", glow=0, press=.75), side(BLUE, disc(54, 62, 13.5), dark="#4A3AA0", light="#C6F2FF", a=30), edge(WHITE, ring(54, 62, 8.5, None, 195, 262), 2.8), side("#F6C96A", disc(13.5, 40, 4.6), dark=OCHER), *[edge("#D98A5E", q, 1.3, press=.6) for q in ("9,52 9,90", "19,56 18,92", "90,34 91,90", "98,34 98,88")]],
    browser=[side(BLUE, disc(54, 66, 43), dark="#3A2F96", light="#A8E4FF", a=-30), side(GREEN, curve("22,50 30,38 44,34 52,40 46,50 50,58 40,64 36,76 28,70 24,60", True), dark="#1F6A78", light="#F4F0A0"), side(LIME, curve("60,58 74,52 88,56 90,68 80,76 78,90 68,96 62,84 64,72 56,66", True), dark="#2A7A6A", light="#FFF6B8"), side(GREEN, curve("34,88 44,86 50,94 42,102 34,98", True), dark="#1F6A78"), *[edge(WHITE, curve(q), 2.6, press=.7) for q in ("16,74 28,80 40,78", "54,44 66,42 80,46", "70,102 80,96 88,88")], side(BROWN, curve("34,16 54,20 78,14 72,25 56,28 40,26", True), dark="#5A3068", light=TAN, a=0), edge("#E0B080", "55,18 55,-22", 2), side(WHITE, curve("58,-18 74,-6 80,10 58,14"), dark=ROSE, light=WHITE, a=70), side(RED, curve("51,-12 42,0 36,12 51,14"), dark="#8E2B5A", light=PINK, a=80), edge(SKY, curve("22,28 30,24 38,27 46,30 56,31 66,29 76,26 86,30"), 2.6)],
    photos=[side(CREAM, turned("-2,24 68,24 68,84 -2,84", -14, 34, 56), dark="#9A8AC0", light=WHITE, a=-14, round=.6), side("#F7A66A", turned("5,31 61,31 61,77 5,77", -14, 34, 56), dark="#C44A70", light="#FFE9A0", a=-14, round=.6, wipe=.7), side(YELLOW, disc(28, 45, 7.5), light=WHITE), side("#6A56B0", turned("5,77 5,62 20,50 33,60 44,52 61,64 61,77", -14, 34, 56), dark="#3A2F80", a=30), side(WHITE, turned("37,24 109,24 109,86 37,86", 9, 74, 55), dark="#8E9AD0", light=WHITE, a=9, round=.6), side("#7CC6F2", turned("44,31 102,31 102,79 44,79", 9, 74, 55), dark="#5A7AD8", light=WHITE, a=9, round=.6, wipe=.7), side("#5A78C8", turned("44,68 60,44 71,58 82,48 102,69 102,79 44,79", 9, 74, 55), dark="#3F3A98", light="#E6F0FF", a=50), side(GREEN, turned("44,79 44,69 63,64 84,70 102,66 102,79", 9, 74, 55), dark="#1F6A78", light="#F0F4A0", a=9), side(RED, turned("70,70 74.5,61 79,70", 9, 74, 55), glow=0), edge(WHITE, turned("56,54 60,46 63.5,52", 9, 74, 55), 2.2)],
    calendar=[edge("#C9A070", "54,6 40,20", 1.6), edge("#C9A070", "54,6 68,20", 1.6), side(GRAY, disc(54, 4, 4)), side("#C9B78E", "14,24 98,20 101,104 16,108", dark="#6A5A98", a=0, round=.4), side(CREAM, curve("10,40 98,38 98,82 92,88 80,92 76,104 10,104"), dark="#B49AC0", light=WHITE, a=-10, round=.55), side("#D9C49A", curve("98,80 88,82 80,88 76,104 88,98 95,90"), dark="#8A6A90", light=WHITE, a=40), side(RED, "10,20 98,18 98,40 10,42", dark="#8E2B5A", light="#FFB48A", a=-2, round=.7), *[edge(CREAM, [(x, 28), (x + 7, 27.8)], 2.6) for x in (22, 36, 50, 64, 78)], edge("#3A56B8", curve("36,52 60,50 62,51 54,66 46,94"), 7.2, taper=.1), edge("#3A56B8", "42,71 61,70", 4)],
    music=[edge(OCHER, curve("88,33 100,44 100,60 88,70 76,72"), 5.6, taper=.1), side(YELLOW, curve("38,-10 60,4 78,22 92,28 94,36 82,42 66,48 46,62"), dark="#A8483C", light="#FFF6C8", a=28), *[edge("#A85E2E", curve(q), 1.5) for q in ("48,-3 70,20 88,31", "56,14 74,27 88,33", "56,42 74,38 88,35")], side(OCHER, _horn(31, 26, 27, 37, 1), dark="#A8483C", light="#FFF6C8", a=-60, wipe=1), *[edge("#8E3A3C", [(37 + 5 * math.cos(math.radians(t)), 27 + 7 * math.sin(math.radians(t))), (31 + 25 * math.cos(math.radians(t)), 26 + 34 * math.sin(math.radians(t)))], 1.7, press=.8) for t in range(18, 378, 36)], side("#7A2E4A", disc(35, 27, 12, 17), dark="#3A1C54", light=ORANGE, a=-60, wipe=.85), side("#2A3150", disc(48, 78, 40, 7.5), dark="#2A3150", light=SKY, glow=.8, a=0), edge(SKY, ring(48, 78, 28, 4.8, 170, 300), 1.2), side(RED, disc(48, 77.5, 9, 2.6)), edge(GRAY, "78,70 64,77", 2.6), side(BROWN, "6,84 90,84 94,108 2,108", dark="#5A2A58", light="#F4B47C", a=2, round=.8), edge("#F4B47C", "10,101 86,101", 1.6), side(YELLOW, disc(48, 94.5, 5, 3.8), dark=OCHER), edge(GRAY, "93,94 104,94 104,103", 2.6), side(RED, disc(104, 105, 4.2))],
    weather=[side(YELLOW, disc(80, 24, 19), dark=ORANGE, light=WHITE), *[edge(YELLOW, [at(80, 24, 23, a), at(80, 24, 32, a)], 3.2) for a in (-112, -80, -48, -16, 16, 44)], *[side(c, curve(q), dark=d, light=l, a=a) for c, d, l, q, a in (("#5B8CE8", "#3A2F96", "#C6E8FF", "2,62 6,42 22,26 50,20 36,36 28,50 26,60 14,56", -50), (CREAM, "#9A8AC0", WHITE, "26,60 28,48 36,34 50,20 46,40 46,59 36,55", -70), (RED, "#8E2B5A", "#FFC08A", "46,59 46,40 50,20 58,36 64,50 66,57 56,54", 85), (CREAM, "#9A8AC0", WHITE, "66,57 64,46 58,32 50,20 72,28 84,42 86,54 76,52", 60), ("#5B8CE8", "#3A2F96", "#C6E8FF", "86,54 84,42 74,30 50,20 80,22 98,38 104,52 96,49", 40))], edge(BROWN, "50,20 49,11", 3), edge("#D99A5E", curve("51,56 53,82 55,98 62,104 70,100 70,92"), 3.8, taper=.1), *[side(SKY, curve([(x, y - 7), (x + 3.6, y + 1), (x, y + 5), (x - 3.6, y + 1)], True), dark=BLUE, light=WHITE) for x, y in ((14, 78), (30, 90), (84, 72), (94, 90), (34, 72))]],
    settings=[was(_cog(42, 44, 34, 11, 9, 8)), side(OCHER, _cog(41, 45, 33, 11, 9, 0), dark="#7A3A60", light="#FFF0A8", holes=[disc(41, 45, 8)]), *[side("#1E2530", [at(41, 45, 13, a - 17), at(41, 45, 25, a - 21), at(41, 45, 26.5, a), at(41, 45, 25, a + 21), at(41, 45, 13, a + 17)], round=0, press=.3, glow=0) for a in (45, 117, 189, 261, 333)], edge("#FFF0A8", ring(41, 45, 30, None, 170, 300), 2), side("#7F94C8", _cog(85, 85, 18, 8, 8, 8), dark="#4A3A90", light=WHITE, holes=[disc(85, 85, 5)]), edge("#4A3A90", ring(85, 85, 11.5), 1.8), side(RED, _cog(88, 32, 9, 7, 6, 10), dark="#8E2B5A", light="#FFC08A", holes=[disc(88, 32, 3)])],
    coffee=[*[edge(c, curve(q), 4.4, press=.52, taper=.7) for c, q in ((WHITE, "36,26 30,16 40,6 34,-8"), (PINK, "52,24 47,12 58,0 51,-14"), (WHITE, "67,26 63,16 72,6 67,-6"))], side("#5C86DC", curve("-4,88 14,80 50,77 88,80 106,88 88,99 50,104 14,99", True), dark="#3A2F96", light="#D6F0FF", a=0), side("#3A4A98", curve("20,87 50,83 80,87 70,94 50,96 30,94", True), a=0, press=.6, glow=0), side(TEAL, curve("86,42 100,40 106,50 100,64 80,72 80,64 92,58 96,50 86,50", True), dark="#2A5A94", light="#D2FFF0"), side(TEAL, curve("12,36 50,42 90,36 88,56 78,76 66,88 50,91 34,88 22,76 14,56"), dark="#2F3F94", light="#D8FFF0", a=70), edge(CREAM, curve("14,54 24,60 34,55 44,62 54,56 64,62 74,55 86,55"), 3), side(CREAM, disc(51, 37, 40, 12), dark=TAN, light=WHITE, a=0, round=.6), side("#7A4026", disc(51, 38, 34.5, 8.8), dark="#4A2040", light="#E8A468", a=0, wipe=.9), edge("#F2C48C", ring(51, 38.5, 24, 5, 160, 330), 2)],
    pets=[side("#B8703E", curve("80,98 94,96 104,84 106,72 111,72 112,88 102,103 84,107", True), dark="#5A2A58", light="#FFCF90"), side("#C98048", _dog, dark="#5F2F62", light="#FFD79A", a=70), side(CREAM, curve("42,58 56,60 64,70 62,86 58,104 46,104 40,86 37,70", True), dark="#A890B8", light=WHITE, a=80), side("#C98048", curve("66,82 78,76 90,86 92,100 84,107 64,107 60,98", True), dark="#5F2F62", light="#FFD79A"), side(CREAM, curve("30,100 42,98 46,107 28,108", True), dark="#A890B8"), side(CREAM, curve("58,100 76,99 80,107 56,108", True), dark="#A890B8"), side("#D08A50", curve("28,24 36,8 52,2 70,8 78,24 76,42 66,54 52,58 38,54 29,42", True), dark="#6A3466", light="#FFDCA0", a=-60), side(WHITE, curve("48,4 57,4 60,22 66,36 64,48 53,55 41,48 39,36 45,22", True), dark="#B49AC8", light=WHITE, a=80), side("#7A4030", curve("30,14 20,16 11,32 10,50 18,58 27,50 32,34", True), dark="#4A2050", light="#E09A68", a=80), side("#7A4030", curve("76,14 86,16 95,32 96,50 88,58 79,50 74,34", True), dark="#4A2050", light="#E09A68", a=80), *[v for x in (39.5, 66.5) for v in (side("#1E1A2C", disc(x, 29.5, 3.5, 3.9), dark="#1E1A2C", glow=0, press=1, round=0), side(WHITE, disc(x - 1.1, 28.2, 1.2), press=1, round=0))], side("#2A2238", curve("46,37 60,37 57,43 53,45.5 49,43", True), glow=.5, light=GRAY), edge("#3A2238", curve("53,45 53,50 49,52.5 44,50.5 42.5,47.5"), 1.7), edge("#3A2238", curve("53,50 57,52.5 62,50.5 63.5,47.5"), 1.7), side(ROSE, curve("50,51 57,51 57,58 53.5,61 50,58", True)), edge(RED, curve("37,58 46,63 58,63 69,57"), 5, taper=.1, wipe=.8), side(YELLOW, disc(53, 68, 4.6), dark=ORANGE, light=WHITE)],
)
STYLE = dict(name="Drawn on Dark", has=tuple(THINGS), draw=draw, halo=.95)

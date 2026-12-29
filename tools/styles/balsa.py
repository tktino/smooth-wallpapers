"""Balsa Glider: every app is built the way model airplanes were built at the kitchen table. Pale balsa ribs and stringers, an edge of dark spruce, colored tissue doped tight over the frame, so that the ribs show through against the light. Bays without tissue are open. Glue, thread, a bead or a rubber band holds the rest."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import icons

C_ = dict(red="#DB2318", orange="#F27A12", yellow="#FFC728", green="#4AA548", lime="#A3CB3A", teal="#17A09A", blue="#2C74D2", sky="#7CC6EE", navy="#2A4480", violet="#7E55C0", pink="#F0709A", cream="#F8E6BE", white="#FBF5E6", balsa="#EBC88C", spruce="#643A1F", dark="#33241C", rubber="#B5553A", glue="#E8A53C")
rgb = lambda c: np.array([int(C_.get(c, c)[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


# ---- outlines
def curve(P, n=14, closed=False):
    """A smooth line through its points."""
    P = np.asarray(P, float); Q = np.vstack([P[-1:], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + ([] if closed else [P[-1:]]))
def oval(x, y, rx, ry=None, a=0, b=360, turn=0, n=72):
    t = np.radians(np.linspace(a, b, n, endpoint=b - a < 360)); return tilted(np.c_[x + rx * np.cos(t), y + (ry or rx) * np.sin(t)], turn, (x, y))
def tilted(P, a, at=(54, 54)): a = math.radians(a); P = np.asarray(P, float) - at; return P @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + at
def box(x0, y0, x1, y1, r=0):
    if not r: return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    return np.vstack([oval(x, y, r, r, a, a + 90, n=8) for x, y, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270))])
def band(P, w0, w1=None):
    """The outline of a strip along a line."""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * np.linspace(w0, w1 or w0, len(P))[:, None]; return np.vstack([P + n, (P - n)[::-1]])
def across(poly, a, step, off=0):
    """Straight ribs over the whole outline, at an angle, step apart."""
    q = np.asarray(poly, float); m = (q.max(0) + q.min(0)) / 2; R = np.linalg.norm(q - m, axis=1).max() + 4; d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); n = np.array([-d[1], d[0]]); return [(m + n * v - d * R, m + n * v + d * R) for v in np.arange(off - step * math.ceil(R / step), R, step)]


@lru_cache(4)
def fibers(h, w, seed):
    """Tissue against the light: short fibers in every direction, and the clouds the dope leaves."""
    g = np.random.default_rng(seed); im = Image.new("L", (w, h), 128); d = ImageDraw.Draw(im)
    for _ in range(h * w // 420): x, y, a, l = g.uniform(0, w), g.uniform(0, h), g.uniform(0, math.pi), g.uniform(8, 34); c = int(g.choice([92, 108, 150, 168])); b = a + g.uniform(-.5, .5); m = (x + math.cos(a) * l / 2, y + math.sin(a) * l / 2); d.line([(x, y), m, (m[0] + math.cos(b) * l / 2, m[1] + math.sin(b) * l / 2)], fill=c)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 128 - 1; n = np.asarray(Image.fromarray(g.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32)).resize((w, h), 3)); return f * .34 + n * .034
@lru_cache(4)
def n_(h, w, seed): return np.asarray(Image.fromarray(np.random.default_rng(seed + 50).normal(0, 1, (6, 6)).astype(np.float32)).resize((w, h), 3))
@lru_cache(4)
def grain(seed): g = np.random.default_rng(seed); return np.asarray(Image.fromarray(g.normal(0, 1, (64, 40)).astype(np.float32)).resize((40, 1024), 3)) * .6 + g.normal(0, .5, (1, 40))


def blurred(m, r):
    """Three running means one after the other, close to a bell curve of width r."""
    n = max(1, round((math.sqrt(4 * r * r + 1) - 1) / 2)); m = m.astype(np.float32)
    for ax in (0, 1):
        m = np.moveaxis(m, ax, 0)
        for _ in range(3): c = np.cumsum(np.pad(m, ((n + 1, n), (0, 0)), mode="edge"), 0, dtype=np.float64); m = ((c[2 * n + 1:] - c[:-2 * n - 1]) / (2 * n + 1)).astype(np.float32)
        m = np.moveaxis(m, 0, ax)
    return m


class Bench:
    """Things are laid one upon the other, light from the upper left and from behind. k: pixels for a unit."""
    def __init__(s, w=108, h=108, k=8, seed=1, pad=10):
        s.k, s.pad, s.seed = k, pad, seed; s.H, s.W = round((h + 2 * pad) * k), round((w + 2 * pad) * k); s.A = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.n = 0
    def soft(s, m, r): return blurred(m, r * s.k)
    def px(s, P): return (np.asarray(P, float)[:, :2] + s.pad) * s.k
    def mask(s, *polys, holes=()):
        im = Image.new("L", (s.W * 2, s.H * 2)); d = ImageDraw.Draw(im); [d.polygon([tuple(v) for v in s.px(P) * 2], fill=255) for P in polys]; [d.polygon([tuple(v) for v in s.px(P) * 2], fill=0) for P in holes]; return np.asarray(im.resize((s.W, s.H), Image.BOX), np.float32) / 255
    def lay(s, m, col, shade=.34, high=1.2):
        """Something on top of the rest; it throws its shadow on what lies there, never on the ground."""
        if shade: q = round(high * s.k * .6); s.A *= (1 - shade * np.roll(s.soft(m, high * .7), (q, q), (0, 1)) * (1 - m))[..., None]
        a = m + s.a * (1 - m); s.A = np.where(a[..., None] > 1e-4, (col * m[..., None] + s.A * (s.a * (1 - m))[..., None]) / np.maximum(a, 1e-4)[..., None], 0); s.a = a

    # ---- wood
    def along(s, P, w):
        """For every point near a line: how far along, how far to the side, and the direction there."""
        P = s.px(P); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-3]; P = P[keep]; r = w * s.k + 3; x0, y0 = np.maximum(np.floor(P.min(0) - r), 0).astype(int); x1, y1 = np.minimum(np.ceil(P.max(0) + r), (s.W, s.H)).astype(int); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); best = np.full(X.shape, 1e9, np.float32); S, V, DX, DY = (np.zeros(X.shape, np.float32) for _ in range(4)); L = 0; n = len(P) - 1
        for i in range(n):
            a, b = P[i], P[i + 1]; l = np.linalg.norm(b - a); d = (b - a) / l; u = (X - a[0]) * d[0] + (Y - a[1]) * d[1]; v = (Y - a[1]) * d[0] - (X - a[0]) * d[1]; c = np.clip(u, 0, l); e = np.hypot(u - c, v); t = e < best; best[t] = e[t]; S[t] = (L + u)[t]; V[t] = (np.sign(v) * e)[t]; DX[t], DY[t] = d; L += l
        return (slice(y0, y1), slice(x0, x1)), S, V, DX, DY, L
    def thick(s, m, c, d):
        """The side of a part: it looks out below it and to the right."""
        n = max(1, round(d * s.k * .7)); a = m
        for i in range(1, n + 1): a = np.maximum(a, np.roll(m, (i, i), (0, 1)))
        s.lay(a, c * np.linspace(.52, .60, s.H)[:, None, None] * np.ones((1, s.W, 1), np.float32), .30, 1.2)
    def stick(s, P, w=3., c="balsa", closed=False, shade=.34, high=1.3, ends=True):
        """A strip of wood with square edges and cut ends. w: how wide it is."""
        P = np.asarray(P, float); P = np.vstack([P, P[:2]]) if closed else P; s.n += 1; sl, S, V, DX, DY, L = s.along(P, w / 2); r = w * s.k / 2; m = np.clip(r - np.abs(V) + .5, 0, 1) * (1 if closed else np.clip(S + .5, 0, 1) * np.clip(L - S + .5, 0, 1)); q = V / r; b = np.clip((np.abs(q) - .52) / .48, 0, 1) * np.sign(q)
        g = grain(s.seed); t = g[(S / s.k * 5 + s.n * 97).astype(int) % 1024, np.clip((q + 1) * 14 + s.n * 5 % 12, 0, 39).astype(int)]; lit = 1.02 + .34 * b * (DY * .55 - DX * .83) + .085 * t; base = rgb(c); dark = base.sum() < 330
        if not closed and ends: e = np.minimum(S, L - S) / s.k; lit = lit - .20 * np.clip(1 - e / .55, 0, 1)
        col = base * lit[..., None] + (13 if dark else 6) * np.clip(-q, 0, 1)[..., None]; M = np.zeros((s.H, s.W), np.float32); M[sl] = m; F = np.zeros_like(s.A); F[sl] = col.clip(0, 255); s.thick(M, base, min(.34 * w, 1.3)); s.lay(M, F, shade, high)
    def edge(s, P, w=3.2, c="spruce", closed=True, **k): s.stick(P, w, c, closed, **k)
    def sheet(s, poly, c="balsa", holes=(), rim=1.1, a=0, high=1.6):
        """A part sawn from sheet wood, with round holes to make it light."""
        m = s.mask(poly, holes=holes); s.n += 1; Y, X = np.mgrid[0:s.H, 0:s.W] / s.k; a = math.radians(a); u, v = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a); t = grain(s.seed)[(u * 5 + s.n * 97).astype(int) % 1024, (v * 3.1 + s.n * 7).astype(int) % 40]; h = s.soft(m, .5); gy, gx = np.gradient(h); lit = 1.02 + .085 * t + (gx + gy) * s.k * .22; s.thick(m, rgb(c), 1.2); s.lay(m, (rgb(c) * lit[..., None]).clip(0, 255), high=high)
        if rim: [s.edge(q, rim, "spruce", shade=.15, high=.5) for q in (poly, *holes)]

    # ---- tissue
    def tissue(s, poly, c, ribs=(), holes=(), w=2.4, thin=.86, patches=(), taut=1., shade=.22, light=1.):
        """Paper over ribs. It rises over each rib and sinks between them; the ribs stand dark in it, for the light comes from behind. patches: more tissue on top of it, (outline, color)."""
        m = s.mask(poly, holes=holes); im = Image.new("L", (s.W * 2, s.H * 2)); d = ImageDraw.Draw(im)
        for r in ribs: P = s.px(r) * 2; d.line([tuple(v) for v in P], fill=255, width=round(w * s.k * 2), joint="curve")
        R = np.asarray(im.resize((s.W, s.H), Image.BOX), np.float32) / 255; rim = 1 - m; up = np.maximum(R, rim); f = fibers(s.H, s.W, s.seed); base = np.ones((s.H, s.W, 1), np.float32) * rgb(c)
        for q, pc in patches: pm = s.mask(q)[..., None]; e = np.clip(pm - s.soft(pm[..., 0], .45)[..., None], 0, 1); base = base * (1 - pm * .92) + rgb(pc) * pm * .92; base *= 1 - .9 * e
        h = s.soft(up, 1.5); gy, gx = np.gradient(h); slope = (gx + gy) * s.k * taut; far = s.soft(up, 3.2); X = (np.arange(s.W)[None] + np.arange(s.H)[:, None] * .75) / s.k; tense = .030 * np.sin(X * 1.05 + 3 * n_(s.H, s.W, s.seed)) * np.clip(1.2 - 2 * far, 0, 1); shine = .10 * np.exp(-(((X - 62) / 9) ** 2)) + .06 * np.exp(-(((X - 84) / 4) ** 2)); y = np.linspace(-1, 1, s.H)[:, None]
        lit = light * (1.12 - .30 * far - .06 * y) + .62 * slope + f + tense; col = base * lit[..., None]; col = col + (255 - col) * (np.clip(.16 * np.clip(1 - far * 1.7, 0, 1) + shine, 0, .5) * np.clip(rgb(c).min() / 90, .45, 1))[..., None]; r_ = s.soft(R, .28)[..., None]; col = col * (1 - r_ * np.array([.30, .38, .44], np.float32)); s.lay(m * thin, col.clip(0, 255), shade)
    def wing(s, poly, c, ribs=(), rim=3.2, edge="spruce", **k): s.tissue(poly, c, ribs, **k); s.edge(poly, rim, edge)

    # ---- small things
    def ball(s, x, y, r, c, a=1., gloss=.75, high=1.4):
        Y, X = np.mgrid[0:s.H, 0:s.W] / s.k - s.pad; dx, dy = (X - x) / r, (Y - y) / r; d = np.hypot(dx, dy); m = np.clip((1 - d) * r * s.k + .5, 0, 1); z = np.sqrt(np.clip(1 - d * d, 0, 1)); l = np.clip(-.46 * dx - .56 * dy + .69 * z, 0, 1); col = rgb(c) * (.50 + .62 * l)[..., None] * (1 - .25 * np.clip(d - .7, 0, 1) / .3)[..., None]; col = col + (255 - col) * (gloss * np.exp(-((dx + .36) ** 2 + (dy + .42) ** 2) / .035))[..., None]; s.lay(m * a, col.clip(0, 255), .4, high)
    def glue(s, *P, r=1.7): [s.ball(x, y, r, "glue", .92, .9, .7) for x, y in P]
    def thread(s, P, c="dark", w=1.): s.stick(P, w, c, shade=.2, high=.8, ends=False)
    def band_(s, P, w=2., c="rubber", closed=True): s.stick(P, w, c, closed, shade=.4, high=1., ends=False)
    def picture(s): return Image.fromarray(np.dstack([s.A.clip(0, 255), s.a * 255]).round().astype(np.uint8), "RGBA")


# ---- the things
def phone(s):                                                # a receiver from the side: a bent hull, both cups open toward its hollow
    t = lambda P: tilted(P, -38, (54, 54)); arc = t(oval(54, 88, 46, 46, 218, 322, n=40)); hull = band(arc, 9); s.band_(t(curve([(16, 74), (20, 92), (34, 98), (46, 90), (54, 98), (66, 106), (78, 98), (88, 106)], 10)), 3, closed=False)
    s.tissue(hull, "red", [(hull[i], hull[-1 - i]) for i in range(5, 38, 6)], patches=[(np.vstack([hull[17:24], hull[-24:-17]]), "cream")]); s.edge(hull)
    for x in (14, 94):
        cup = t([(x - 14, 50), (x + 14, 50), (x + 19, 74), (x - 19, 74)]); s.wing(cup, "red", [t([(x + u, 50), (x + u * 1.36, 74)]) for u in (-7, 0, 7)]); s.stick(t([(x - 21, 76), (x + 21, 76)]), 6, "balsa"); s.glue(*t([(x - 14, 51), (x + 14, 51)]))


def messages(s):                                             # a speech bubble, frontal: a hoop with a tail, three beads on a thread
    a = np.radians(np.linspace(128, 128 + 336, 80)); q = np.c_[54 + 50 * np.cos(a), 45 + 38 * np.sin(a)]; q = np.vstack([q, [(18, 103)]]); s.wing(q, "sky", across(q, 90, 16.5), patches=[(box(-4, 62, 112, 110), "blue")]); s.thread([(5, 45), (103, 45)]); [s.ball(x, 45, 7.4, c) for x, c in ((30, "white"), (54, "yellow"), (78, "white"))]


def camera(s):                                               # frontal: a box hull, the lens a former with holes
    q = box(3, 27, 105, 95, 7); h = np.array([(34, 27), (41, 12), (67, 12), (74, 27)], float); s.wing(h, "cream", [((54, 12), (54, 27))]); s.stick([(16, 21), (28, 21)], 7, "red"); s.wing(q, "orange", across(q, 90, 14.5), patches=[(box(0, 44, 108, 78), "cream")])
    c = (54, 61); s.sheet(oval(*c, 29), "balsa", [oval(*c, 17)] + [oval(c[0] + 23 * math.cos(v), c[1] + 23 * math.sin(v), 3) for v in np.radians(range(0, 360, 45))], rim=1.6); s.tissue(oval(*c, 17), "blue", [((37, 61), (71, 61)), ((54, 44), (54, 78))], w=2); s.edge(oval(*c, 17), 2.4); s.ball(*c, 5.4, "dark"); s.ball(92, 38, 4.4, "yellow")


def maps(s):                                                 # a pin, frontal, over a hoop that lies in the meadow
    s.tissue(oval(54, 95, 34, 10), "green", across(oval(54, 95, 34, 10), 90, 14)); s.edge(oval(54, 95, 34, 10), 2.8); a = np.radians(np.linspace(152, 388, 60)); q = np.vstack([np.c_[54 + 35 * np.cos(a), 38 + 35 * np.sin(a)], [(54, 97)]]); hole = oval(54, 38, 14)
    s.tissue(q, "red", [((54 + 14 * math.cos(v), 38 + 14 * math.sin(v)), (54 + 62 * math.cos(v), 38 + 62 * math.sin(v))) for v in np.radians(range(-150, 210, 40))] + [((54, 52), (54, 97))], holes=[hole]); s.edge(q); s.edge(hole, 5, "balsa"); s.edge(oval(54, 38, 11.3), 1.4)


def clock(s):                                                # an alarm clock, frontal; its face is a drum skin over spokes
    for z in (-1, 1): s.stick([(54 + z * 24, 86), (54 + z * 36, 105)], 6, "balsa"); q = tilted(np.vstack([oval(54, 14, 17, 15, 180, 360), [(37, 14)]]), z * 38, (54, 58)); s.wing(q, "red", [tuple(tilted([(54 + u * .3, 14), (54 + u, -3)], z * 38, (54, 58))) for u in (-9, 0, 9)], rim=2.8)
    f = oval(54, 60, 39); s.tissue(f, "white", [((54, 60), (54 + 40 * math.cos(v), 60 + 40 * math.sin(v))) for v in np.radians(range(0, 360, 30))], w=2); s.edge(f, 8, "teal"); s.edge(oval(54, 60, 43), 2.2); s.edge(oval(54, 60, 35), 1.8); s.stick([(54, 64), (54, 33)], 5, "dark"); s.stick([(51, 58), (74, 72)], 5, "dark"); s.ball(54, 60, 5, "red")


def music(s):                                                # two notes, frontal: the beam is a short wing
    s.stick([(34, 86), (34, 18)], 5.4, "spruce"); s.stick([(92, 74), (92, 8)], 5.4, "spruce"); q = np.array([(32, 16), (94, 4), (94, 27), (32, 39)], float); s.wing(q, "violet", [((x, 0), (x, 44)) for x in (44.5, 57, 69.5, 82)], patches=[(np.array([(32, 27.5), (94, 15.5), (94, 27), (32, 39)]), "pink")])
    for x, y in ((20, 88), (78, 76)): o = oval(x, y, 18, 13, turn=-22); s.wing(o, "violet", across(o, 68, 9))


def browser(s):                                              # a globe on its stand, seen from a little above; all its hoops share one axis
    c = np.array([52., 47.]); R = 38; M = rot(-20, 18)
    def on(lat, lon): lat, lon = np.radians(lat), np.radians(lon); P = np.stack([np.cos(lat) * np.sin(lon), np.sin(lat) * np.ones_like(lon), np.cos(lat) * np.cos(lon)], -1) @ M.T; return P
    def line(lat, lon): P = on(np.asarray(lat, float), np.asarray(lon, float)); return [q[:, :2] * (1, -1) * R + c for q in runs(P)]
    s.edge(oval(54, 99, 24, 7), 4, "balsa"); s.edge(oval(54, 99, 26.4, 8.6), 1.6); s.stick([(54, 88), (54, 99)], 6, "spruce"); ribs = [l for a in range(0, 360, 30) for l in line(np.linspace(-90, 90, 40), np.full(40, a))] + [l for b in (-40, 0, 40) for l in line(np.full(90, b), np.linspace(0, 360, 90))]
    land = [curve(p, 8, True) for p in ([(24, 24), (44, 14), (58, 22), (54, 36), (42, 40), (38, 52), (28, 42)], [(56, 50), (72, 46), (76, 58), (64, 72), (56, 64)], [(70, 20), (84, 30), (82, 40), (70, 34)])]; s.tissue(oval(*c, R), "sky", ribs, w=1.7, patches=[(l, "green") for l in land]); s.edge(oval(*c, R), 3)
    a = math.radians(-20); s.stick(oval(*c, 45, 45, -72, 104), 5, "balsa"); p = np.array([math.sin(math.radians(20)), -math.cos(math.radians(20))]); s.stick([c + p * 36, c + p * 48], 2.6, "dark"); s.ball(*(c + p * 48), 4.2, "red")


def weather(s):                                              # sun, cloud, three beads of rain, frontal
    for v in np.radians(range(0, 360, 36)): s.stick([(42 + 30 * math.cos(v), 40 + 30 * math.sin(v)), (42 + 40 * math.cos(v), 40 + 40 * math.sin(v))], 4.6, "spruce")
    o = oval(42, 40, 25); s.wing(o, "yellow", [((42, 40), (42 + 26 * math.cos(v), 40 + 26 * math.sin(v))) for v in np.radians(range(0, 360, 45))])
    q = np.vstack([oval(41, 71, 14, 14, 90, 262, n=20), oval(60, 57, 18, 18, 190, 318, n=24), oval(85, 67, 18, 18, 272, 450, n=24)]); [s.thread([(x, 85), (x, y)]) for x, y in ((46, 97), (64, 102), (82, 97))]; s.wing(q, "white", across(q, 90, 11.5), patches=[(box(20, 73, 112, 90), "sky")]); [s.ball(x, y, 4.8, "blue") for x, y in ((46, 98), (64, 103), (82, 98))]


def settings(s):                                             # a cog, frontal: teeth from sheet wood, spokes, tissue in every second bay
    P = []
    for i in range(8):
        for d, r in ((-15, 40), (-10.5, 52), (10.5, 52), (15, 40)): v = math.radians(i * 45 + d); P.append((54 + r * math.cos(v), 54 + r * math.sin(v)))
    for i in range(8): p = [(54 + r * math.cos(v), 54 + r * math.sin(v)) for r, v in [(12, math.radians(i * 45))] + [(33, math.radians(i * 45 + d)) for d in np.linspace(0, 45, 8)] + [(12, math.radians(i * 45 + 45))]]; s.tissue(p, "teal" if i % 2 else "yellow", w=2, shade=0)
    for i in range(8): v = math.radians(i * 45); s.stick([(54 + 13 * math.cos(v), 54 + 13 * math.sin(v)), (54 + 34 * math.cos(v), 54 + 34 * math.sin(v))], 3, "spruce")
    s.sheet(P, "balsa", [oval(54, 54, 32)], rim=2.6); s.sheet(oval(54, 54, 15), "balsa", [oval(54, 54, 6.5)], rim=2.2); s.glue(*[(54 + 33.5 * math.cos(v), 54 + 33.5 * math.sin(v)) for v in np.radians(range(0, 360, 45))])


def flights(s):                                              # a glider, straight from above
    t = lambda P: tilted(P, 38, (54, 54)); X = lambda P: np.c_[108 - np.asarray(P, float)[:, 0], np.asarray(P, float)[:, 1]]; tail = curve([(54, 94), (40, 95), (33, 101), (40, 106), (54, 105)], 8); full = np.vstack([tail, X(tail)[::-1]]); s.wing(t(full), "red", [t([(x, 92), (x, 110)]) for x in (43, 54, 65)], rim=2.6)
    s.stick(t([(54, 4), (54, 108)]), 6, "spruce"); w = np.vstack([[(54, 28)], curve([(16, 29), (2, 31), (-6, 36), (-8, 42), (-5, 48), (4, 52), (16, 53)], 8), [(54, 55)]]); full = np.vstack([w, X(w)[::-1]]); s.tissue(t(full), "cream", [t([(x, 24), (x, 58)]) for x in range(-1, 112, 11)], w=2.6, patches=[(t(box(-10, 20, 16, 60)), "red"), (t(box(92, 20, 118, 60)), "red")]); s.edge(t(full), 3); s.stick(t([(-5, 38), (54, 37), (113, 38)]), 2.4, "balsa")
    s.band_(t([(48, 25), (60, 58)]), 2.4, closed=False); s.band_(t([(60, 25), (48, 58)]), 2.4, closed=False); s.ball(*t([(54, 4)])[0], 6, "yellow")


def home(s):                                                 # a house, frontal; the door is an open bay
    s.wing(box(74, 8, 87, 40), "red", [((74, 24), (87, 24))], rim=2.6); q = box(14, 48, 94, 103); door = box(24, 66, 46, 103); win = box(58, 62, 82, 82); s.tissue(q, "cream", across(q, 90, 13.3), holes=[door, win]); s.edge(q); s.stick([(24, 104), (24, 66), (46, 66), (46, 104)], 3.6, "balsa"); s.edge(win, 3.6, "balsa"); s.thread([(70, 62), (70, 82)], w=1.6); s.thread([(58, 72), (82, 72)], w=1.6)
    r = np.array([(54, 6), (106, 52), (2, 52)], float); s.wing(r, "red", [((54, 6), (54 + u, 52)) for u in (-34, -17, 0, 17, 34)], rim=4, patches=[(np.array([(54, 6), (71, 52), (37, 52)]), "yellow")]); s.glue((54, 8), (5, 51), (103, 51)); s.ball(42, 86, 2.6, "red")


def pets(s):                                                 # a long dog from the side: his body is a hull with formers
    s.stick(curve([(10, 56), (3, 46), (5, 32)]), 4.4, "spruce")
    for x in (22, 76): s.stick([(x + 5, 74), (x + 7, 96)], 6, "spruce")
    q = curve([(8, 60), (18, 49), (44, 50), (70, 48), (80, 56), (82, 70), (70, 79), (44, 76), (18, 79), (9, 72)], 10, True); s.wing(q, "orange", [((x, 40), (x, 90)) for x in (19, 30, 41, 52, 63, 73)], patches=[(box(35, 40, 47, 90), "cream")])
    for x in (17, 70): s.stick([(x, 76), (x, 98)], 7, "balsa"); s.stick([(x - 4, 98), (x + 8, 98)], 5, "spruce")
    h = curve([(66, 52), (66, 30), (76, 20), (88, 24), (104, 36), (106, 43), (96, 47), (86, 46), (80, 58)], 10, True); s.wing(h, "orange", [((78, 16), (76, 60)), ((92, 20), (90, 50))]); s.band_([(65, 52), (82, 57)], 4, "teal", closed=False); e = curve([(74, 22), (64, 28), (57, 44), (62, 54), (71, 50), (77, 34)], 10, True); s.wing(e, "red", [((74, 22), (62, 54))], rim=2.6); s.ball(87, 32, 2.8, "dark"); s.ball(105, 38, 4, "dark")


def rot(roll, tip): a, b = math.radians(roll), math.radians(tip); return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
def runs(P):
    """The parts of a line that look toward us."""
    o, q = [], []
    for p in P:
        if p[2] > -.02: q.append(p)
        elif q: o.append(q); q = []
    return [np.array(q) for q in o + [q] if len(q) > 1]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job):
    """Built with room around it, then moved into the middle of its picture."""
    s = Bench(seed=1 + sum(map(ord, job)) % 97, pad=16); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.a > .04); a, b, c, d = x.min(), y.min(), x.max(), y.max(); assert min(a, b) > 0 and c < s.W - 1 and d < s.H - 1, f"{job}: runs off the bench"
    r = max(c - a, d - b) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Balsa Glider", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)

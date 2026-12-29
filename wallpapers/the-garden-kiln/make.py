"""A small brick kiln at the edge of a garden, and what a potter made, on a plank before it. By day it is cold and its iron door stands open; at night it is being fired.
The pots are glazed with tools/styles/stoneware.py, as the icons are; four dots of the finished picture are one unit. The kiln is built, not painted: a vault with a length, turned a little to the right
and seen a little from above, so every brick of its side has a place along the arch and along the length. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
from functools import lru_cache
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image, ImageDraw
from two import both, fine
import stoneware as Z
from stoneware import P, Table, arc, coil, curve, disc, dot, lin, mir, moved, pot, soft, step

F = np.float32; SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}; SUN = np.array([-.52, .60, .61]); SUN /= np.linalg.norm(SUN)
TURN, DOWN = math.radians(31), math.radians(10)            # how far the kiln is turned, how far we look down on it
EX = (math.cos(TURN), -math.sin(TURN) * math.sin(DOWN)); EZ = (-math.sin(TURN), -math.cos(TURN) * math.sin(DOWN)); UP = math.cos(DOWN)     # on the picture: along its front, along its length, up
HW, WALL, RISE, LONG = 40, 44, 34, 58; DW, SILL, SPRING, TOP = 16, 10, 27, 42; AX, AY = 82, 116       # half its width, its wall, its vault, its length; the door; where its foot stands on its own sheet
FRONT, SIDE, ABOVE = (math.sin(TURN), 0, math.cos(TURN)), (-math.cos(TURN), 0, math.sin(TURN)), (0, 1, 0)
sun = lambda n: float(np.clip(np.dot(n, SUN), 0, 1))
at3 = lambda X, h, z=0.: (AX + X * EX[0] + z * EZ[0], AY + X * EX[1] + z * EZ[1] - h * UP)
over = lambda a, c, m: a * (1 - m[..., None]) + c * m[..., None]
hsh = lambda a, b, q: (lambda v: (v - np.floor(v)).astype(F))(np.sin(a * 127.1 + b * 311.7 + q * 74.7) * 43758.5453)
srgb = lambda c: tuple(int(v) for v in np.clip(np.asarray(c, float), 0, 1) ** (1 / 2.2) * 255 + .5)


# ---- brick
def bricks(t, U, V, seed, bw=9.6, bh=4.3, joint=.5):
    """Laid bricks at the places U along a course and V across the courses: their color, and how far they stand out."""
    V = V / bh + .05 * t.n["soft"]; row = np.floor(V); u = U / bw + (row % 2) * .5 + .02 * t.n["mid"]; c = np.floor(u); fu, fv = u - c, V - row; d = np.minimum(np.minimum(fu, 1 - fu) * bw, np.minimum(fv, 1 - fv) * bh) + .10 * t.n["mid"]; r1, r2 = hsh(c, row, seed), hsh(c, row, seed + 7)
    face = step(joint * .4, joint * 1.5, d); a = lin("#A8573B"); m = a * np.ones_like(t.C)
    for q, w in (("#86402E", step(.5, 1, r1)), ("#C58156", step(.70, 1, r2)), ("#54332B", .7 * step(.93, .97, r1))): m = over(m, lin(q), w)
    m = m * (1 + .20 * (r2 - .5) + .08 * t.n["mid"] + .06 * t.n["fine"])[..., None]
    return m * face[..., None] + lin("#B8A488") * (.74 + .07 * t.n["fine"])[..., None] * (1 - face[..., None]), face * (.85 + .3 * r1) + .05 * t.n["fine"]


def kiln(k, fired):
    """Its own sheet: color in even daylight, what it covers, and where fire shows."""
    t = Table(168, 126, k); n, x, y = t.n, t.x, t.y; fire = np.zeros_like(x); amb, dif = .40, .92; W = lambda q: [at3(*p) for p in q]
    def put(c, h, l, m, ao=1.):
        gy, gx = np.gradient(t.blur(h.astype(F), .16 * k)); rel = np.clip(1 + (gx * .55 + gy * .75) * k * .20, .5, 1.5); t.lay(c * (np.asarray(amb + dif * l) * rel * ao)[..., None], m)
    prof = lambda X: WALL + RISE * np.sqrt(np.clip(1 - (X / HW) ** 2, 0, 1)); flat = lambda z=0.: (lambda X: (X, (AY + X * EX[1] + z * EZ[1] - y) / UP))((x - AX - z * EZ[0]) / EX[0]); long = lambda X: (lambda z: (z, (AY + X * EX[1] + z * EZ[1] - y) / UP))((x - AX - X * EX[0]) / EZ[0])
    # the step it stands on
    b, l_ = HW + 3.5, LONG + 3.5; z, h = long(-b); c, r = bricks(t, z, h, 3, 10, 4.3); put(c, r, sun(SIDE), t.shape(W([(-b, 0, -3.5), (-b, 8.6, -3.5), (-b, 8.6, l_), (-b, 0, l_)])), .55 + .45 * step(0, 6, h)); X, h = flat(-3.5); c, r = bricks(t, X, h, 4, 10, 4.3); put(c, r, sun(FRONT), t.shape(W([(-b, 0, -3.5), (b, 0, -3.5), (b, 8.6, -3.5), (-b, 8.6, -3.5)])), .55 + .45 * step(0, 6, h)); put(lin("#AE7A5C") * (1 + .1 * n["mid"])[..., None], n["fine"] * .03, sun(ABOVE), t.shape(W([(-b, 8.6, -3.5), (b, 8.6, -3.5), (b, 8.6, l_), (-b, 8.6, l_)])))
    # side and roof: every place on it is a place s along the arch and z along the length
    an = np.linspace(180, 0, 181); S_ = np.array([(-HW, v) for v in np.linspace(0, WALL, 60)][:-1] + [(HW * math.cos(math.radians(a)), WALL + RISE * math.sin(math.radians(a))) for a in an]); A = np.array([at3(*p) for p in S_]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(S_, axis=0).T))]; cr = A[:, 0] * EZ[1] - A[:, 1] * EZ[0]; e = int(np.argmin(cr) if cr[60] < cr[0] else np.argmax(cr)); sg = np.sign(cr[e] - cr[0]); here = (x * EZ[1] - y * EZ[0]) * sg
    along = np.interp(here, cr[:e + 1] * sg, s[:e + 1]).astype(F); fx, fy = np.interp(along, s, A[:, 0]), np.interp(along, s, A[:, 1]); z = ((x - fx) * EZ[0] + (y - fy) * EZ[1]) / (EZ[0] ** 2 + EZ[1] ** 2); nx, nh = np.where(S_[:, 1] < WALL, -1, S_[:, 0] / HW ** 2), np.where(S_[:, 1] < WALL, 0, (S_[:, 1] - WALL) / RISE ** 2); q = np.hypot(nx, nh); nx, nh = nx / q, nh / q; li = np.clip(nx * -np.dot(SIDE, SUN) + nh * SUN[1], 0, 1); li = np.interp(along, s, li)
    m = t.shape([*map(tuple, A[:e + 1]), *[(a + LONG * EZ[0], c_ + LONG * EZ[1]) for a, c_ in A[:e + 1][::-1]]]); c, r = bricks(t, z + 3, along.astype(F), 1); put(c * (1 - .16 * step(.2, 1.4, n["soft"]))[..., None], r, li, m, (.62 + .38 * step(6, 20, along)) * (1 - .25 * step(LONG - 5, LONG, z)))
    eye = t.shape([tuple(np.array(at3(-HW, 31, 27)) + (a * abs(EZ[0]) * 1.25, a * EZ[1] * -.1 + v_)) for a, v_ in disc(0, 0, 2.7)]); t.lay(lin("#1A1210") * np.ones_like(t.C), eye); fire = np.maximum(fire, eye)
    # the front, its two arches, the soot
    X, h = flat(); m = t.shape(W([(p[0], p[1]) for p in S_] + [(HW, 0)])); c, r = bricks(t, X, h, 2); rr = np.sqrt((X / HW) ** 2 + (np.clip(h - WALL, 0, None) / RISE) ** 2); a = np.arctan2(np.clip(h - WALL, 0, None) / RISE, X / HW); c1, r1 = bricks(t, a * 38, np.full_like(X, 20.), 11, 4.4, 40); rim = step(.862, .875, rr) * (h > WALL); groove = np.exp(-((rr - .866) / .008) ** 2) * (h > WALL); c = over(c, c1, rim) * (1 - .45 * groove)[..., None]; r = r * (1 - rim) + r1 * rim
    ang = np.where(h > SPRING, np.arctan2((h - SPRING) / (TOP - SPRING), X / DW) * 17, np.where(X > 0, h - SPRING, 17 * math.pi - (h - SPRING))); door = lambda d, z=0., n_=30: [(-DW - d, SILL - (d > 0) * 0), *[(-(DW + d) * math.cos(v), SPRING + (TOP - SPRING + d) * math.sin(v)) for v in np.linspace(0, math.pi, n_)], (DW + d, SILL)]; D = lambda d, z=0.: t.shape([at3(a_, b_, z) for a_, b_ in door(d)])
    c2, r2 = bricks(t, ang, np.full_like(X, 20.), 13, 4.3, 40); o = D(6.4); g = np.clip(D(7.) - o, 0, 1); c = over(c, c2 * 1.06, o) * (1 - .45 * g)[..., None]; r = r * (1 - o) + r2 * o
    soot = np.exp(-(X / (11 + .25 * np.clip(h - TOP, 0, 40))) ** 2) * np.exp(-np.clip(h - TOP - 3, 0, None) / 12) * step(SPRING - 4, TOP, h) * np.clip(1 + .3 * n["soft"] + .15 * n["mid"], 0, 1.3); put(c * (1 - .80 * np.clip(soot, 0, 1))[..., None], r, sun(FRONT), m, .62 + .38 * step(6, 20, h))
    for a_ in (-28,) if not fired else (-28, 28): e_ = t.shape([at3(a_ + p[0], 33 + p[1]) for p in disc(0, 0, 2.6)]); t.lay(lin("#1A1210") * np.ones_like(t.C), e_); fire = np.maximum(fire, e_)
    # the opening: as thick as the wall is
    O = D(0); c, r = bricks(t, x * 1.6, h, 17, 8, 4.3); put(c, r, sun(SIDE) * .85, O, .55 + .45 * step(TOP, SPRING, h)); sill = t.shape(W([(-DW, SILL, 0), (DW, SILL, 0), (DW, SILL, 11), (-DW, SILL, 11)])) * O; put(lin("#A5735A") * (1 + .1 * n["mid"])[..., None], n["fine"] * .02, sun(ABOVE) * .7, sill); deep = D(0, 11) * O; X2, h2 = flat(40); c, r = bricks(t, X2, h2, 19); back = np.exp(-np.clip(h2 - 6, 0, None) / 22)
    t.lay(c * (.045 + .10 * back * r)[..., None], deep); shelf = t.shape(W([(-DW, 25, 14), (DW, 25, 14), (DW, 26.8, 14), (-DW, 26.8, 14)])) * deep; t.lay(lin("#8D7A63") * .42 * np.ones_like(t.C), shelf); t.lay(lin("#8D7A63") * .20 * np.ones_like(t.C), t.shape(W([(-DW, 25, 14), (DW, 25, 14), (DW, 25, 34), (-DW, 25, 34)])) * deep * (1 - shelf))
    iron = lin("#55524F") * (1 + .10 * n["mid"] + .10 * n["fine"])[..., None]; iron = over(iron, lin("#7A4A32"), .45 * step(1.1, 2.0, n["mid"] + .5 * n["fine"]))
    def leaf(M_, l, edge=None):
        """The iron door: its plate, two bands, a ring to pull."""
        plate = [(-DW + 1 if fired else -DW, SILL + 1), *door(0)[1:-1], (DW, SILL + 1)]
        if edge: t.lay(iron * (amb + dif * .25), t.shape([tuple(np.array(M_(*p)) + edge) for p in plate])); t.lay(iron * (amb + dif * .25), t.shape([M_(*plate[-1]), tuple(np.array(M_(*plate[-1])) + edge), tuple(np.array(M_(DW, SPRING)) + edge), M_(DW, SPRING)]))
        m_ = t.shape([M_(*p) for p in plate]); lip = m_ - t.shape([M_(p[0] * .90, SILL + 1 + (p[1] - SILL - 1) * .93 + .9) for p in plate]); put(iron, 1.4 * np.clip(lip, 0, 1) + .05 * n["mid"], l, m_)
        for v in (17, 31): b_ = t.shape([M_(-DW, v - 1.6), M_(DW * .93, v - 1.6), M_(DW * .93, v + 1.6), M_(-DW, v + 1.6)]); put(iron * .60, 1.4 * b_, l, b_ * m_)
        for u, v in [(u, v) for u in (-11, 0, 11) for v in (17, 31)]: b_ = t.shape(disc(*M_(u, v), .75)); put(iron * 1.5, b_, l, b_)
        a_, b_ = M_(9.5, 24); q_ = t.line(disc(a_, b_, 2.2, 2.6) + [disc(a_, b_, 2.2, 2.6)[0]], .75); put(iron * .35, q_, l, q_); return m_
    if fired:
        rag = .5 * n["mid"] + .5 * n["soft"]; gap = np.clip(O - t.shape([(lambda q_: (q_[0], q_[1]))(at3(a_ * .945, SILL + 1.1 + (b_ - SILL) * .945)) for a_, b_ in door(0)]), 0, 1); fire = np.maximum(fire, gap * np.clip(.16 + .30 * rag + .80 * (1 - step(12, 40, h)), .05, 1)); t.lay(lin("#2A1510") * np.ones_like(t.C), O); keep = 1 - gap; C0, A0 = t.C.copy(), t.A.copy(); leaf(lambda u, v: at3(u * .945, SILL + 1.1 + (v - SILL) * .945), sun(FRONT)); t.C = C0 * (1 - (O * keep)[..., None]) + t.C * (O * keep)[..., None]; t.A = A0; e_ = t.shape(disc(*at3(0, 24.4), 2.3)); t.lay(lin("#1A1210") * np.ones_like(t.C), e_); fire = np.maximum(fire, e_)
    else:
        op = math.radians(112); ds = (-math.cos(op) * EX[0] - math.sin(op) * EZ[0], -math.cos(op) * EX[1] - math.sin(op) * EZ[1]); hx, hy = at3(DW + 1.2, SILL); M_ = lambda u, v: (hx + (u + DW) * ds[0], hy + (u + DW) * ds[1] - (v - SILL) * UP); cast = np.clip(np.roll(t.blur(t.shape([M_(*p) for p in door(0)]), 1.6 * k), round(3 * k), 1), 0, 1) * m * (1 - O); t.C *= (1 - .45 * cast)[..., None]; leaf(M_, .74, (2.1, -.35))
        for v in (17, 31): q_ = t.line([at3(DW - 1, v), at3(DW + 3, v)], 2.4); put(iron * .7, q_, .4, q_)
    # the chimney, on the far half of the roof
    def block(a_, z0, z1, h0, h1, seed, plain=None):
        for face, (U, V), pts, l in ((SIDE, long(-a_), [(-a_, h0, z0), (-a_, h1, z0), (-a_, h1, z1), (-a_, h0, z1)], sun(SIDE)), (FRONT, flat(z0), [(-a_, h0, z0), (a_, h0, z0), (a_, h1, z0), (-a_, h1, z0)], sun(FRONT))): c, r = bricks(t, U, V, seed, 7.4, 4.1) if plain is None else (lin(plain) * (1 + .08 * n["mid"] + .05 * n["fine"])[..., None], n["fine"] * .03); put(c * (1 - .35 * step(h1 - 12, h1, V))[..., None] if plain is None else c, r, l, t.shape(W(pts)), .70 + .30 * step(h0, h0 + 7, V))
    block(7.6, 32, 47, float(prof(np.array(7.6))) - 1, 99, 23); block(9.4, 30, 49, 98, 102, 0, "#A48C70"); put(lin("#B09A7E") * np.ones_like(t.C), n["fine"] * .02, sun(ABOVE), t.shape(W([(-9.4, 102, 30), (9.4, 102, 30), (9.4, 102, 49), (-9.4, 102, 49)]))); t.lay(lin("#1C1512") * np.ones_like(t.C), t.shape(W([(-5.4, 102, 34.5), (5.4, 102, 34.5), (5.4, 102, 44.5), (-5.4, 102, 44.5)])))
    return t, fire


# ---- what grows
def dabs(t, items, ground):
    """Many small shapes, one over the other: (outline, color)."""
    k = 2 * t.k; im = Image.new("RGB", (t.W * 2, t.H * 2), srgb(ground)); mk = Image.new("L", im.size); d, e = ImageDraw.Draw(im), ImageDraw.Draw(mk)
    for q, c in items: q = [(a * k, b * k) for a, b in q]; d.polygon(q, fill=srgb(c)); e.polygon(q, fill=255)
    return (np.asarray(im.resize((t.W, t.H), Image.BOX), F) / 255) ** 2.2, np.asarray(mk.resize((t.W, t.H), Image.BOX), F) / 255


def leafy(g, spots, color, size, many):
    """Leaves of round clumps, lit from the upper left. spots: (x, y, r, ry)."""
    c = lin(color); out = []
    for x, y, r, ry in spots:
        for _ in range(int(many * r * ry / size ** 2)):
            a, q = g.uniform(0, 6.283), math.sqrt(g.uniform(0, 1.08)); u, v = q * math.cos(a), q * math.sin(a); l = .62 + .50 * np.clip(-.55 * u - .70 * v, -.7, 1) + g.normal(0, .13); s = size * g.uniform(.7, 1.3); w = g.uniform(0, 3.14); p = [(x + u * r + s * (math.cos(b) * math.cos(w) - .55 * math.sin(b) * math.sin(w)), y + v * ry + s * (math.cos(b) * math.sin(w) + .55 * math.sin(b) * math.cos(w))) for b in np.linspace(0, 6.283, 7)[:-1]]; out.append((y + v * ry * .4 + g.uniform(-1, 1), p, c * max(l, .16) * np.array([1 + .16 * max(l - .6, 0), 1, 1 - .15 * max(l - .6, 0)])))
    return [(p, c) for _, p, c in sorted(out, key=lambda q: q[0])]


def daisy(g, x, y, r):
    out = []; tilt = .62
    for i in range(9): a = i * 40 + g.uniform(-5, 5); q = [(0, -.12), (.55, -.20), (1, -.09), (1, .09), (.55, .20), (0, .12)]; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); out.append(([(x + r * (u * ca - v * sa), y + r * tilt * (u * sa + v * ca)) for u, v in q], lin("#EDE8DA") * (.74 + .22 * (sa < 0) + g.uniform(-.05, .05))))
    return out + [(disc(x, y - .05 * r, r * .30, r * .24, 10), lin("#E0A528"))]


def clover(g, x, y, r):
    out = []; c = lin(("#4F8A48", "#5C9650", "#477F45")[g.integers(3)])
    for a in np.array([-90, 30, 150]) + g.uniform(-20, 20):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); f = lambda q: [(x + r * (u * ca - v * sa), y + .7 * r * (u * sa + v * ca)) for u, v in q]; out += [(f([(0, 0), (.45, -.42), (.85, -.44), (1.02, -.2), (.93, 0), (1.02, .2), (.85, .44), (.45, .42)]), c * g.uniform(.8, 1.1)), (f([(.42, -.30), (.70, 0), (.42, .30), (.55, 0)]), c * 1.55)]
    return out


# ---- what the potter made
def jug(x, y, s, a="cobalt", b="cream", seed=3): return moved([coil(curve("183,192 196,186 208,189 210.5,203 204,216 193,222"), 6.4, a, b, run=.5), pot(mir("8,177 7.4,190 10,200 18,212 20.5,224 18,238 12.5,246.6", 178, 2), a, b, run=.42, foot=.12, bow=2, rings=5, how="one", at_=.34, drops=.62, seed=seed), pot(curve("165.5,174.5 171,177 178,177.6 187,177 187,181 178,182.6 170,181", True), a, None, run=1.4), pot(disc(178.4, 177.4, 6.4, 1.5), "night", None, run=1.4, flat=1)], lambda q: [((u - 178) * s + x, (v - 248) * s + y) for u, v in q], s)
def open_(x, y, s, half, a, b, inside="iron", **o): h = P(half); r, t = h[0]; f = h[-1][0]; return moved([pot(mir(half, 0, f * .17), a, b, **{"bow": r * .16, **o}), pot(disc(0, t, r + .4, r * .17), a, None, run=1.4), pot(disc(0, t + .3, r * .84, r * .12), inside, None, run=1.4, flat=1)], lambda q: [(u * s + x, v * s + y - f * .17 * s) for u, v in q], s)
bowl = lambda x, y, s, a="teal", b="celadon", **o: open_(x, y, s, "15,-16 13.6,-8 8.6,-3 6.6,0", a, b, "pine", **{"run": .46, "foot": .17, "how": "slant", "lean": .14, "seed": 6, **o})
beaker = lambda x, y, s, a="honey", b=None, **o: open_(x, y, s, "7.4,-22 7.4,-12 6.4,-5 5.4,0", a, b, **{"run": .62, "seed": 5, **o})
crock = lambda x, y, s, a="moss", b="cream", **o: open_(x, y, s, "11,-34 12.5,-30 18,-21 17.6,-10 12,0", a, b, **{"run": .44, "foot": .12, "lap": "pine", "seed": 9, **o})
flask = lambda x, y, s, a="coral", b="cream", **o: open_(x, y, s, "4.4,-44 3.4,-38 3.8,-30 10,-20 12,-11 8,0", a, b, **{"run": .52, "foot": .10, "how": "slant", "lean": -.10, "seed": 11, **o})
def lidded(x, y, s, a="plum", b="rose"): return moved([pot(mir("7,-29 10.8,-22 10.6,-10 7.6,0", 0, 1.3), a, b, run=.40, foot=.12, bow=1.8, lap="ox", seed=7), pot(mir("1.6,-34.6 6,-33 8.6,-29.4", 0, 1.5), a, None, run=1.4), dot(0, -36, 2.4, "honey")], lambda q: [(u * s + x, (v - 1.3) * s + y) for u, v in q], s)


PLACES = {
    "tall": dict(kiln=(106, 268, 1.), hedge=241, lawn=284, names=(342, 356), plank=(152, 264, 264), logs=(4, 262, 5, 4), log=3.7, trees=[], far=[(-6, 214, 30, 17), (34, 222, 26, 12), (176, 222, 34, 13), (222, 214, 32, 19), (262, 206, 34, 27)], big=None,
                 pots=lambda: [*jug(170, 266.4, .64), *bowl(193, 266.8, .78), *flask(212, 266.2, .76), *lidded(231, 266.4, .78), *beaker(250, 267, .74)], stand=((170, 9), (193, 5), (212, 7), (231, 7), (250, 5)), smoke=[(84, 160), (80, 152), (68, 146), (50, 142), (32, 134), (20, 121), (14, 106)], still=.80),
    "wide": dict(kiln=(226, 192, .90), hedge=168, lawn=204, names=(224, 240), plank=(282, 390, 189), logs=(72, 188, 9, 4), log=3.5, trees=[(480, 190)], far=[(-6, 144, 40, 18), (44, 151, 36, 12), (112, 146, 40, 16), (176, 152, 34, 11), (312, 151, 40, 13), (372, 146, 40, 17), (430, 152, 34, 12), (520, 146, 44, 20)], big=(414, 197),
                 pots=lambda: [*jug(297, 191.2, .58), *bowl(318, 191.6, .68), *flask(335, 191, .70), *lidded(352, 191.2, .70), *beaker(367, 191.8, .64), *beaker(380, 191.8, .54, "sky", "cream", foot=.16, run=.4, seed=2)], stand=((297, 8), (318, 5), (335, 7), (352, 7), (367, 4), (380, 3)), smoke=[(207, 95), (203, 89), (190, 86), (168, 85), (142, 81), (120, 71), (102, 58)], still=.72)}


@lru_cache(1)
def scene(name, scale, fired):
    """Everything in even daylight, on its own; what stands before the sky; how near it is; where fire shows; and the pots alone."""
    o = PLACES[name]; W, H = SIZE[name]; k = 4 * scale; t = Table(W / 4, H / 4, k); n, x, y = t.n, t.x, t.y; g = np.random.default_rng(12); near, fire, wares = np.zeros_like(t.A), np.zeros_like(t.A), np.zeros_like(t.A); hy, lawn = o["hedge"], o["lawn"]; kx, ky, z = o["kiln"]; w = t.w
    def lay(c, m, d=None):
        t.lay(c if np.ndim(c) == 3 else c * np.ones_like(t.C), m)
        if d is not None: near[:] = near * (1 - m) + d * m
    def sheet(s, x0, y0):
        """What was made on a sheet of its own, brought to its place."""
        X, Y = round(x0 * k), round(y0 * k); a, b, c, d = max(X, 0), max(Y, 0), min(X + s.W, t.W), min(Y + s.H, t.H); return np.s_[b:d, a:c], np.s_[b - Y:d - Y, a - X:c - X]
    # trees far off, then the hedge
    c, m = dabs(t, [(curve([(a + v * 1.0 * (1 + .10 * math.sin(3 * q + a)) * math.cos(q), b + u * .98 * (1 + .10 * math.sin(4 * q + b)) * math.sin(q)) for q in np.linspace(0, 6.283, 16)[:-1]], True, 4), lin("#6F978F")) for a, b, v, u in o["far"]] + leafy(g, o["far"], "#86AC9C", 1.25, 1.3), lin("#7FA39A")); m = np.maximum(m, step(hy - 18, hy - 14, y)); lay(over(np.full_like(c, 1) * lin("#7FA39A"), c, np.clip(m, 0, 1)), np.clip(t.blur(m, .3 * k), 0, 1) * (y > 20), .14)
    line = [(a, hy - 13 + 2.2 * math.sin(a * .13) + 1.4 * math.sin(a * .31 + 1), g.uniform(7, 10), g.uniform(6.5, 9)) for a in np.arange(-6, w + 8, 7.)]; line += [(a + 3, hy - 6 + g.uniform(-1, 1), 8, 7) for a in np.arange(-6, w + 8, 7.)]; c, m = dabs(t, leafy(g, line, "#4E8348", 1.05, 1.5), lin("#2C5232")); lay(c, np.clip(np.maximum(m, step(hy - 8, hy - 7, y)), 0, 1), .26)
    # the ground: lawn, and trodden earth round the kiln
    fall = np.clip((y - hy) / (t.h - hy), 0, 1); wide_ = t.blur(np.roll(n["mid"], 311, 1), 5.5 * k, 26 * k); wide_ = wide_ / wide_.std(); a0, a1 = o["names"]; calm = step(a1, a0 - 22, y); blade = t.blur(np.roll(n["fine"], 57, 0), .9 * k, .12 * k); blade = blade / blade.std()
    green = lin("#4B6E3C") + (lin("#7C9A47") - lin("#4B6E3C")) * (np.clip(.42 + .55 * wide_, 0, 1) * calm)[..., None]; green = green * (1 + (.03 + .085 * calm) * blade - .30 * step(.30, 1, fall) + .010 * n["soft"] - .22 * calm * np.clip(-.3 - wide_, 0, 1))[..., None]; lay(green, step(hy - 1, hy + 1, y), None); near = np.where(y > hy, .30 + .62 * np.clip((y - hy) / (.5 * t.h), 0, 1), near).astype(F)
    ex = kx + (30 if name == "tall" else 40); rad = ((x - ex) / (132 if name == "tall" else 188)) ** 2 + ((y - (ky - 5)) / (lawn - ky + 6)) ** 2; earth = step(1.05, .90, rad + .035 * n["mid"] + .03 * blade + .04 * n["soft"]); grit = t.blur(n["fine"], .16 * k); grit = grit / grit.std(); lay(lin("#A08C68") * (1 + .07 * n["mid"] + .08 * grit - .18 * step(1.3, 2.4, grit) + .08 * wide_)[..., None], earth * (y > hy))
    # shadows on the ground go to the right and away
    def shade(q, much, r): m_ = np.clip(t.blur(t.shape(q), r * k), 0, 1) * step(hy - 1, hy + 1, y); t.C *= (1 - much * m_)[..., None]
    p = lambda X, h, zz: (kx + z * (X * EX[0] + zz * EZ[0]), ky + z * (X * EX[1] + zz * EZ[1] - h * UP)); q = [p(-43, 0, -4), p(43, 0, -4), p(43, 0, 62)]; r = p(43, 0, -4); shade([r, (r[0] + 58 * z, r[1] - 13 * z), (r[0] + 40 * z, r[1] - 24 * z), (r[0] - 50 * z, r[1] - 12 * z)], .52, 1.6); shade([p(-46, -1.5, -6), p(46, -1.5, -6), p(46, 3, -6), p(-46, 3, -6)], .55, 1.1); shade([p(-46, -1, -6), p(-46, 4, -6), p(-46, 4, 64), p(-46, -1, 64)], .45, 1.1)
    # wood for the fire
    lx, ly, cols, rows = o["logs"]; R = o["log"]; logs = Table(cols * 2 * R + 24, rows * 1.8 * R + 26, k); ox, oy = 8., rows * 1.8 * R + 14
    for j in range(rows):
        for i in reversed(range(cols - (j % 2))):
            cx, cy = ox + R + i * 2 * R + (j % 2) * R + g.uniform(-.3, .3), oy - R - j * 1.76 * R + g.uniform(-.3, .3); rr = R * g.uniform(.90, 1.04); ph = g.uniform(0, 6); out = [(cx + rr * (1 + .05 * math.sin(3 * a + ph)) * math.cos(a), cy + rr * (1 + .05 * math.sin(2 * a + ph)) * math.sin(a)) for a in np.linspace(0, 6.283, 30)[:-1]]
            for d in np.linspace(5, .5, 5): logs.lay(lin("#5B4534") * (.62 + .10 * logs.n["mid"] + .12 * np.clip((cy - logs.y) / rr, -1, 1))[..., None], logs.shape([(a - .52 * d, b - .16 * d) for a, b in out]))
            logs.lay(lin("#4A3629") * (1 + .2 * logs.n["mid"])[..., None], logs.shape(out)); D = np.hypot(logs.x - cx + .3 * logs.n["soft"], logs.y - cy) / rr; tone = g.uniform(.82, 1.08); logs.lay(lin("#C79A63") * (tone * (1 - .16 * (np.sin(D * 19 + ph) > .3) - .22 * step(.1, 0, D) - .20 * step(.6, 1, D) + .05 * logs.n["mid"] + .10 * np.clip((cx - logs.x) / rr, -1, 1)) * .80)[..., None], logs.shape([(cx + (a - cx) * .87, cy + (b - cy) * .87) for a, b in out]))
    shade([(lx - 2, ly - 2), (lx + cols * 2 * R + 20, ly - 6), (lx + cols * 2 * R + 6, ly + 2), (lx, ly + 2)], .55, 1.3); own, his = sheet(logs, lx - ox, ly - oy); a = logs.A[his][..., None]; t.C[own] = t.C[own] * (1 - a) + logs.C[his]; t.A[own] = np.maximum(t.A[own], logs.A[his]); near[own] = np.where(logs.A[his] > .5, .50, near[own])
    # a small apple tree
    for tx, ty in o["trees"]:
        shade([(tx - 8, ty - 1), (tx + 60, ty - 12), (tx + 66, ty - 4), (tx + 10, ty + 4)], .45, 2.4); trunk = curve([(tx - 5.5, ty + 1), (tx - 3.6, ty - 14), (tx - 4.4, ty - 28), (tx - 12, ty - 46)], n=8) + curve([(tx - 7, ty - 48), (tx - 1, ty - 33), (tx + 6, ty - 48)], n=6) + curve([(tx + 12, ty - 46), (tx + 3.6, ty - 27), (tx + 3.4, ty - 13), (tx + 7, ty + 1.5)], n=8); lay(lin("#6B5440") * (np.clip(.95 - .055 * (x - tx + 3), .45, 1.25) * (1 + .16 * np.roll(n["warp"], 77, 0) * .5 + .08 * n["mid"]))[..., None], t.shape(trunk), .48)
        spots = [(tx + a, ty - b, r_, r_ * .82) for a, b, r_ in ((-22, 48, 15), (24, 50, 15), (0, 52, 17), (-12, 64, 16), (13, 66, 16), (1, 78, 14), (-26, 60, 11), (28, 63, 11))]; c, m = dabs(t, [(disc(a, b, r_ * .92, v * .92, 20), lin("#2F5230")) for a, b, r_, v in spots] + leafy(g, spots, "#5C8E45", 1.35, 1.7), lin("#2F5230")); lay(c, m, .48)
        for a, b in ((-24, 47), (-4, 52), (22, 49), (-15, 67), (11, 72)): ax, ay = tx + a, ty - b; e = t.shape(disc(ax, ay, 1.9, 1.8)); lay(lin("#A8382C") * (1.0 - .16 * (x - ax + .5) - .14 * (y - ay))[..., None].clip(.3, 1.5), e, .49)
    # the kiln
    s, f = kiln(k * z, fired); own, his = sheet(s, kx - AX * z, ky - AY * z); a = s.A[his][..., None]; t.C[own] = t.C[own] * (1 - a) + s.C[his]; t.A[own] = np.maximum(t.A[own], s.A[his]); near[own] = near[own] * (1 - s.A[his]) + .56 * s.A[his]; fire[own] = f[his]; fire = fire.astype(F)
    # the plank: its top seen from above, its edge, two bricks below, and their shadow
    x0, x1, py = o["plank"]; top = [(x0 + 3, py - .4), (x1 - 1, py - .4), (x1 + 1, py + 4.6), (x0, py + 4.6)]; edge = [(x0, py + 4.5), (x1 + 1, py + 4.5), (x1 + 1, py + 8.4), (x0, py + 8.4)]; shade([(x0 + 1, py + 9), (x1 + 16, py + 4), (x1 + 14, py + 14), (x0 + 6, py + 16.5)], .62, 1.3); feet = [x0 + 9, x1 - 24] + ([(x0 + x1) / 2 - 8] if x1 - x0 > 120 else [])
    for fx in feet: c, r = bricks(t, x - fx + 1, y - py - 8, 31, 16, 8); lay(c * (.62 - .25 * step(py + 11, py + 8, y))[..., None], t.shape(soft(fx, py + 8, 15, 7.6, .7)), .60)
    grain = t.blur(n["fine"], .13 * k, 8 * k); grain = grain / grain.std(); wood = lin("#B08A5E") * (1 + .13 * grain + .05 * n["mid"])[..., None]; lay(wood * 1.05, t.shape(top), .60); lay(wood * (.62 - .16 * step(py + 5, py + 8.4, y) + .35 * np.exp(-((y - py - 4.8) / .35) ** 2))[..., None], t.shape(edge), .60)
    on = t.shape(top); base = py + 2.6
    for cx, r in o["stand"]: t.C *= (1 - .72 * np.clip(t.blur(t.shape(disc(cx + 1.6, base + .2, r * 1.04, 1.5)), .45 * k) * 1.2, 0, 1) * on)[..., None]; t.C *= (1 - .42 * np.clip(t.blur(t.shape([(cx - r * .3, base + .9), (cx + r * 1.0, base + .9), (cx + r * 2.6, py - .6), (cx + r * .8, py - .6)]), .7 * k), 0, 1) * on)[..., None]
    if o["big"]: bx, by = o["big"]; shade([(bx - 14, by - 1), (bx + 34, by - 7), (bx + 36, by - 2), (bx + 8, by + 1.5)], .55, 1.2); t.C *= (1 - .6 * np.clip(t.blur(t.shape(disc(bx + 1, by - 1, 14, 2.4)), .7 * k), 0, 1))[..., None]
    for group in [(o["pots"](), .63)] + ([(crock(*o["big"], .88), .66)] if o["big"] else []):
        S_ = group[0]; q = np.array([p_ for s_ in S_ for p_ in s_["q"]]); X0, Y0 = np.floor(q.min(0) - 9); X1, Y1 = np.ceil(q.max(0) + 9); v = Table(X1 - X0, Y1 - Y0, k); [Z.lay(v, s_, i) for i, s_ in enumerate(moved(S_, lambda p_: [(a - X0, b - Y0) for a, b in p_]))]; own, his = sheet(v, X0, Y0); a = v.A[his][..., None]; t.C[own] = t.C[own] * (1 - a) + v.C[his]; t.A[own] = np.maximum(t.A[own], v.A[his]); near[own] = near[own] * (1 - v.A[his]) + group[1] * v.A[his]; wares[own] = np.maximum(wares[own], v.A[his])
    # grass at the edge of the earth, clover and daisies, none where the names are
    behind = [(x0, x1 + 2, py + 16), (lx - 2, lx + cols * 2 * R + 2, ly + 1.5)] + ([(o["big"][0] - 15, o["big"][0] + 15, o["big"][1] + 1)] if o["big"] else []) + [(tx - 6, tx + 7, ty + 1) for tx, ty in o["trees"]]; out = []
    for _ in range(int(w * 7)):
        gx, gy = g.uniform(-3, w + 3), lawn - 9 + (a0 - lawn + 4) * g.uniform(0, 1) ** 1.7; e = ((gx - ex) / (132 if name == "tall" else 188)) ** 2 + ((gy - (ky - 5)) / (lawn - ky + 6)) ** 2
        if e < .97 or any(a - 3 < gx < b + 3 and gy < c_ for a, b, c_ in behind): continue
        l = g.uniform(2.2, 4.6) * (.7 + .5 * (gy - lawn + 9) / 60); b = g.uniform(-1.3, 1.3); s_ = float(wide_[min(max(int(gy * k), 0), t.H - 1), min(max(int(gx * k), 0), t.W - 1)]); c = (lin("#577F3E") + (lin("#93AC52") - lin("#577F3E")) * np.clip(.35 + .5 * s_, 0, 1)) * g.uniform(.84, 1.05); fade = np.clip((a0 - 4 - gy) / 22, 0, 1)
        if g.uniform() < fade: out.append((gy, [([(gx - .32, gy), (gx + b * .4 - .22, gy - l * .55), (gx + b, gy - l), (gx + b * .4 + .22, gy - l * .55), (gx + .32, gy)], c)]))
    zone = (hy + 9, a0 - 6); spots = []
    for i in range(600):
        gx, gy = g.uniform(4, w - 4), g.uniform(*zone)
        if all((gx - a) ** 2 + ((gy - b) * 1.8) ** 2 > 74 for a, b in spots) and ((gx - ex) / (132 if name == "tall" else 188)) ** 2 + ((gy - ky + 5) / (lawn - ky + 6)) ** 2 > 1.12 and not any(a - 5 < gx < b + 5 and gy < c_ + 3 for a, b, c_ in behind): spots.append((gx, gy))
    for i, (gx, gy) in enumerate(spots[:30 if name == "tall" else 46]): out.append((gy + 2, daisy(g, gx, gy, g.uniform(1.6, 2.2) * (.55 + .45 * (gy - hy) / (a0 - hy))) if i % 3 == 0 else [q_ for _ in range(3) for q_ in clover(g, gx + g.uniform(-3, 3), gy + g.uniform(-1.4, 1.4), g.uniform(1.3, 1.9) * (.55 + .45 * (gy - hy) / (a0 - hy)))]))
    c, m = dabs(t, [q_ for _, s_ in sorted(out, key=lambda q_: q_[0]) for q_ in s_], lin("#577F3E")); m = m * step(hy, hy + 2, y); lay(c, m); t.A = np.maximum(t.A, step(hy - 1, hy + 1, y)); return t, near, fire, wares


def sky(t, i, name):
    y = np.clip(t.y / PLACES[name]["hedge"], 0, 1)[..., None]; g = np.random.default_rng(7)
    if i == 1: s = step(.56, 1.0, y); return (lin("#386C9A") * (1 - s) + lin("#B4CFCF") * s) * (1 + .010 * t.n["soft"])[..., None]
    c = (lin("#0E1730") * (1 - y) + lin("#2C3763") * y) * (1 + .012 * t.n["soft"])[..., None]; w, h = t.w, t.h
    for _ in range(int(w * .20)):
        sx, sy = g.uniform(4, w - 4), g.uniform(4, PLACES[name]["hedge"] - 34); quiet = .02 * h < sy < .245 * h and .05 * w < sx < .95 * w; a = g.uniform(.25, .85) * (.16 if quiet else 1); r = np.s_[max(int((sy - 2) * t.k), 0):int((sy + 2) * t.k), max(int((sx - 2) * t.k), 0):int((sx + 2) * t.k)]; c[r] += (np.array([1., .95, .82], F) * (a * np.exp(-((t.x[r] - sx) ** 2 + (t.y[r] - sy) ** 2) / .16))[..., None]).astype(F)
    return c


def paint(name, i, scale):
    o = PLACES[name]; t, near, fire, wares = scene(name, scale, i == 3); k, x, y = t.k, t.x, t.y; A = np.clip(t.A, 0, 1); c = t.C; back = sky(t, i, name)
    if i == 1: pic = back * (1 - A[..., None]) + c * np.array([1.04, 1., .93], F); return fine(np.clip(pic, 0, 1).astype(F), .005), A, np.clip(near, 0, 1)
    kx, ky, z = o["kiln"]; l = (c @ np.array([.21, .72, .07], F))[..., None]; n = (c * .70 + l * .30) * np.array([.115, .165, .35], F); warm = np.array([1., .50, .16], F)
    # firelight: on the ground before the door, on what stands near, and a rim on the sides of the pots that face it
    dx, dy = kx + 7 * z, ky + 5 * z; n = n + c * warm * (.62 * np.exp(-((x - dx - 6) / (34 * z)) ** 2 - ((y - dy) / (11 * z)) ** 2) * (1 - wares) + .22 * np.exp(-((x - dx - 20) / (80 * z)) ** 2 - ((y - dy + 6) / (30 * z)) ** 2))[..., None]
    left = np.clip(wares - np.roll(t.blur(wares, .8 * k), round(1.7 * k), 1), 0, 1) * wares; n = n + (c * 1.6 + .10) * warm * (left * 1.25 * np.exp(-np.clip(x - dx - 30 * z, 0, None) / (78 * z)))[..., None]
    pic = back * (1 - A[..., None]) + n; hot = np.array([1., .50, .13], F) * fire[..., None] + np.array([.0, .20, .16], F) * np.clip(fire * 1.6 - .8, 0, 1)[..., None]; pic = pic * (1 - np.clip(fire * 1.4, 0, 1))[..., None] + hot
    body = np.clip(A, 0, 1); glow = .70 * t.blur(fire, 1.2 * k * z) + 1.05 * t.blur(fire, 4.5 * k * z) + 1.5 * t.blur(fire, 13 * k * z); glow[:round(3 * k)] = 0; pic = pic + (warm * (np.clip(glow, 0, 2) * .62 * (.25 + .75 * body))[..., None]) * (.45 + 1.6 * np.clip(c, 0, .5))
    p = curve(o["smoke"], n=14); L = len(p); veil = np.zeros_like(A)
    for j, (a, b) in enumerate(p): u = j / (L - 1); r = (1.6 + 6.2 * u) * z; q = np.s_[max(int((b - 4 * r) * k), 0):int((b + 4 * r) * k), max(int((a - 4 * r) * k), 0):int((a + 4 * r) * k)]; veil[q] = 1 - (1 - veil[q]) * (1 - .085 * (1 - u) ** 1.1 * np.exp(-(((x[q] - a) / r) ** 2 + ((y[q] - b) / r / .8) ** 2)))
    veil = veil * np.clip(.85 + .25 * t.n["soft"], .3, 1.3); pic = over(pic, np.array([.17, .20, .33], F) * np.ones_like(pic), np.clip(veil, 0, 1)); return fine(np.clip(pic, 0, 1).astype(F), .005), A, np.clip(near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "The Garden Kiln", "about": "A small brick kiln in a garden, with glazed pots on a plank. At night it is being fired, and it glows round its door.", "added": "2026-12-29", "tags": ["kiln", "pottery", "garden", "brick", "fire", "glow", "stars", "cozy", "day and night"]}, paint, {"tall": .2475, "wide": .244}, over=1.5, jobs=1, quality=92)

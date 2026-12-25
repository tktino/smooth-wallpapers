"""Writes live.json: a blackboard whose chalk drawings move: a whale, a moon, a paper boat and stars. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.2, 13), 0, 38, 205, 95)
FLOOR, WALL, FRAME, BOARD, DESK, BOOK, PAGE, APPLE, LEAF, CHALK, BRASS, GLOBE, WAX, PAPER = range(14)
WD, LO, HI = 2.62, 1.12, 3.86                                    # half the width of the board, its lower and upper edge


def parts(x, y, z):
    yield np.maximum(y, z - 6.4), DESK
    yield z + 1.7, WALL
    mid, half = (LO + HI) / 2, (HI - LO) / 2
    out = np.maximum(np.abs(x) - WD - 0.16, np.abs(y - mid) - half - 0.16)
    yield np.maximum(np.maximum(out, -np.maximum(np.abs(x) - WD, np.abs(y - mid) - half)), np.abs(z + 1.58) - 0.13), FRAME
    yield box(x, y - mid, z + 1.62, WD + 0.02, half + 0.02, 0.06), BOARD
    yield box(x, y - LO + 0.20, z + 1.36, WD + 0.2, 0.04, 0.17, 0.01), FRAME
    c = None
    for i, a in enumerate((-1.9, -1.55, -0.2, 0.9, 1.3, 2.1)):
        e = np.maximum(np.hypot(y - LO + 0.12, z + 1.30) - 0.045, np.abs(x - a) - 0.13)
        c = e if c is None else np.minimum(c, e)
    yield c, CHALK
    yield box(x - 0.42, y - LO + 0.08, z + 1.32, 0.22, 0.07, 0.09, 0.02), BRASS + 20
    # on the desk: books, an apple, a globe, a candle, a sheet of paper
    d, w = None, None
    for bx, by, bz, a, h, b in ((-1.75, 0.13, 0.35, 0.72, 0.13, 0.50), (-1.68, 0.38, 0.32, 0.64, 0.12, 0.46), (-1.80, 0.60, 0.34, 0.56, 0.10, 0.42)):
        cover = np.maximum(box(x - bx, y - by, z - bz, a, h, b, 0.02), -box(x - bx - 0.03, y - by, z - bz - 0.06, a, h - 0.028, b))
        d = cover if d is None else np.minimum(d, cover)
        e = box(x - bx, y - by, z - bz, a - 0.045, h - 0.026, b - 0.035)
        w = e if w is None else np.minimum(w, e)
    yield d, BOOK
    yield w, PAGE
    r = np.hypot(x + 1.78, z - 0.40)
    yield ball(x + 1.78, y - 0.95, z - 0.40, 0.27, 0.25, 0.27) + 0.10 * np.exp(-(r / 0.10) ** 2) * (y > 0.95), APPLE
    yield np.minimum(stick(x, y, z, (-1.78, 1.12, 0.40), (-1.72, 1.32, 0.40), 0.018), ball(*spin(x + 1.60, y - 1.29, 25), z - 0.40, 0.12, 0.035, 0.06)), LEAF
    yield ball(x - 1.95, y - 0.80, z - 0.25, 0.44), GLOBE
    s, h = spin(x - 1.95, y - 0.80, 23)
    yield np.minimum(np.maximum(np.hypot(np.hypot(s, h) - 0.52, z - 0.25) - 0.03, -s - 0.1), turned(np.hypot(x - 1.95, z - 0.25), y, [(0, 0.32), (0.06, 0.32), (0.12, 0.12), (0.30, 0.05)], False)), BRASS
    r = np.hypot(x - 0.62, z - 0.55)
    yield candle(x, y, z, (0.62, 0.10, 0.55), 0.66, 0.12), WAX
    yield np.minimum(turned(r, y, [(0, 0.34), (0.05, 0.36), (0.09, 0.30), (0.11, 0.16)], False), stick(x, y, z, (0.62, 0.7, 0.55), (0.62, 0.86, 0.55), 0.012)), BRASS
    X, Z = spin(x + 0.30, z - 1.35, -8)
    yield box(X, y - 0.012, Z, 0.62, 0.014, 0.42), PAPER
    yield stick(x, y, z, (0.35, 0.05, 1.75), (1.05, 0.05, 1.35), 0.035, 0.03), LEAF + 20


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#8A5636", "#4E6A5A", "#8A5A34", "#1E4038", "#8A5636", "#3A5E8A", "#F0DFB8", "#D8343C", "#4A9A52", "#FFF6EC", "#D8A040", "#3A7AB8", "#FFF2D8", "#F8EED8"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 10 + ["#E8B04A"] * 20])[m].copy()
    emit = np.zeros_like(base)
    t = m == DESK
    base = np.where(t[:, None], base * (planks(z, x, 0.62, 3.2) * (0.8 + 0.3 * rough(x * 2, z * 8)))[:, None], base)
    w = m == WALL
    wood = w & (y < 1.0)
    base = np.where(w[:, None], base * (2.3 if NIGHT else 3.2) * (0.90 + 0.16 * rough(x * 3, y * 3))[:, None], base)
    base = np.where(wood[:, None], rgb("#7A4E30") * planks(x, y, 0.36, 9)[:, None] * 1.2, base)
    base = np.where(((m == FRAME) | (m == BRASS + 20))[:, None], base * grain(p, 0.6)[:, None], base)
    b = m == BOARD
    smear = 0.85 + 0.55 * np.clip(rough(x * 0.8 + 0.6 * y, y * 2.2, 0.0, 4) - 0.35, 0, 1)
    base = np.where(b[:, None], base * (1.5 if NIGHT else 1.2) * smear[:, None] + 0.004, base)
    s = m == BOOK
    base = np.where(s[:, None], np.stack([rgb(c) for c in ("#7A2E54", "#2F5E7A", "#C08A34")])[np.clip(((y - 0.0) / 0.255).astype(int), 0, 2)] * (0.85 + 0.25 * rough(x * 9, y * 9))[:, None], base)
    base = np.where((m == PAGE)[:, None], base * (0.78 + 0.3 * (np.modf(np.abs(y * 34))[0] < 0.6))[:, None], base)
    a = m == APPLE
    base = np.where(a[:, None], mix(rgb("#D8343C"), rgb("#F2B84A"), np.clip(rough(x * 5, y * 2, z * 5) * 3 - 1.5, 0, 1)), base)
    g = m == GLOBE
    base = np.where((g & (rough(x * 3.2 + 3, y * 3.2, z * 3.2, 3) > 0.52))[:, None], rgb("#7AAE5A"), base)
    q = m == PAPER
    X, Z = spin(x + 0.30, z - 1.35, -8)
    ink = q & (np.abs(np.modf(np.abs(Z * 7.5 + 20))[0] - 0.5) < 0.12) & (np.abs(X) < 0.5) & (np.abs(Z) < 0.33) & (chance(np.floor(X * 9), np.floor(Z * 7.5)) > 0.2)
    base = np.where(ink[:, None], rgb("#6A6A8A"), base)
    wax = m == WAX
    emit = np.where(wax[:, None], rgb("#FFB45A") * (0.5 * np.exp(-np.clip(0.76 - y, 0, 2) * 3.2))[:, None], emit)
    return dict(base=base, emit=emit, gloss=t * 0.25 + (m == BRASS) * 0.8 + a * 0.5 + g * 0.2, thin=wax * 0.3)


scene = Scene(parts, surface, [((-8.2, -0.02, -1.72), (8.2, 6.8, 6.5))], fade([(0, "#22303A"), (1, "#182430")]), sun=(0.35, 0.58, 0.74), warm="#B4C8D8", bright=0.62, cool="#4E7078", dim=0.60, lamps=[((0.62, 1.35, 1.1), "#FFB04A", 2.4), ((-3.4, 3.0, 2.4), "#FFB860", 1.7), ((3.4, 3.0, 2.4), "#FFB860", 1.7)])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 2, 26)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)


def chalk(w, h, draw, seed=0):
    """A drawing as chalk leaves it: draw(u, v) gives how far each pixel is from a line; the grain of the board shows."""
    v, u = np.mgrid[0:h, 0:w].astype(float)
    d = draw(u, v)
    grain_ = chance(u + seed * 7, v, seed)
    on = (d < 0.62) & (grain_ > 0.10) | (d < 1.15) & (grain_ > 0.72)
    return ["".join("x" if c else "." for c in r) for r in on]


def line(u, v, pts):
    d = 99
    for (a, b), (c, e) in zip(pts, pts[1:]):
        t = np.clip(((u - a) * (c - a) + (v - b) * (e - b)) / max(1e-6, (c - a) ** 2 + (e - b) ** 2), 0, 1)
        d = np.minimum(d, np.hypot(u - a - (c - a) * t, v - b - (e - b) * t))
    return d


def whale(k):
    def draw(u, v):
        t = np.linspace(0, 1, 13)
        lift = [0, -3, 0, 3][k]
        back_ = [(4, 21), (6, 13), (13, 7), (23, 6), (32, 10), (40, 16), (47, 16 + lift * 0.6), (52, 10 + lift)]
        belly = [(4, 21), (9, 26), (18, 28), (28, 26), (37, 22), (47, 20 + lift * 0.6), (52, 10 + lift)]
        d = np.minimum(line(u, v, back_), line(u, v, belly))
        d = np.minimum(d, line(u, v, [(52, 10 + lift), (48, 5 + lift), (54, 6 + lift), (58, 3 + lift), (57, 9 + lift), (52, 10 + lift)]))
        d = np.minimum(d, np.hypot(u - 11, v - 17) - 0.6)
        d = np.minimum(d, line(u, v, [(5, 22), (11, 22), (15, 20)]))
        d = np.minimum(d, line(u, v, [(20, 24), (22, 31 - lift * 0.5), (27, 25)]))
        for i in range(4):
            d = np.minimum(d, line(u, v, [(12 + i * 4, 25.5), (14 + i * 4, 23)]))
        return d
    return chalk(62, 36, draw, 1)


def spray(k):
    def draw(u, v):
        h = [2, 5, 8, 6][k]
        return np.minimum(line(u, v, [(8, 12), (8, 12 - h), (4, 10 - h), (2, 13 - h)]), line(u, v, [(8, 12 - h), (12, 10 - h), (14, 13 - h)]))
    return chalk(17, 14, draw, 2)


boat = chalk(34, 30, lambda u, v: np.min([line(u, v, [(3, 19), (31, 19), (25, 27), (9, 27), (3, 19)]), line(u, v, [(17, 19), (17, 3), (28, 16), (17, 16)]), line(u, v, [(17, 6), (8, 16), (17, 16)])], 0), 3)
wave = chalk(150, 9, lambda u, v: np.abs(v - 4.5 - 2.6 * np.sin(u * 6.28319 / 15)) * 0.72, 4)
moon = chalk(26, 28, lambda u, v: np.where(np.hypot(u - 18, v - 12) < 9.4, 9, np.minimum(np.abs(np.hypot(u - 12, v - 14) - 10.5), 9)) * 1.0, 5)
moon = chalk(26, 28, lambda u, v: np.minimum(np.where(np.hypot(u - 18, v - 11) > 9.0, np.abs(np.hypot(u - 12, v - 14) - 10.5), 9), np.where(np.hypot(u - 12, v - 14) < 10.5, np.abs(np.hypot(u - 18, v - 11) - 9.0), 9)), 5)
star_ = chalk(13, 13, lambda u, v: line(u, v, [(6 + 5.4 * math.sin(6.28319 * 2 * k / 5), 6.3 - 5.4 * math.cos(6.28319 * 2 * k / 5)) for k in range(6)]), 6)
C = shot.cell * 0.93
at_ = lambda x, y: tuple(round(v, 1) for v in shot.spot(x, y, -1.55))
W_, Y_, P_, B_ = "#F4F6EE", "#FFE08A", "#FFB0C4", "#A8DCF4"
wx, wy = at_(-0.25, 2.62)
swim = [move("x", 12, 0, 16, 0, -16, 0), move("y", 6, -5, 5, -5), move("turn", 6, -4, 4, -4, phase=0.25)]
layers += frames([whale(0), whale(1), whale(0), whale(3)], {"x": B_}, C, 2, 0.41, shot.at, (wx, wy), moves=swim)
layers += frames([spray(0), spray(1), spray(2), spray(3)], {"x": W_}, C, 2, 0.41, shot.at, (wx, wy), (0.5 + 19 / 17 * 0.98, 1 + 13 / 14), moves=swim)
wave_x = 15 * C
for i, (y, t, c, off_) in enumerate(((1.42, 4, B_, 0), (1.62, 6, W_, 6))):
    a, b = at_(0, y)
    s = 1 if i else -1
    rows = [r[(15 if s > 0 else 0):(135 if s > 0 else 120)] for r in wave]
    layers.append(pixels(rows, {"x": c}, C, 0.41, shot.at, (a, b), moves=[move("x", t, -s * wave_x / 2, s * wave_x / 2, ease="line") if False else move("x", t, -5, 5, -5, phase=0.3 * i)], alpha=0.9 if i == 0 else 0.6))
bx, by = at_(1.42, 1.98)
layers.append(pixels(boat, {"x": Y_}, C, 0.41, shot.at, (bx, by), (0.5, 0.9), moves=[move("turn", 4, -7, 7, -7), move("y", 4, -3, 2, -3, phase=0.25), move("x", 12, -6, 6, -6)]))
mx, my = at_(-1.95, 3.32)
layers.append(pixels(moon, {"x": Y_}, C, 0.41, shot.at, (mx, my), moves=[move("turn", 8, -9, 9, -9)]))
for i, (x, y, c) in enumerate(((-1.2, 3.55, W_), (0.35, 3.52, P_), (1.10, 3.05, W_), (2.02, 3.48, Y_), (-2.15, 2.45, P_), (2.18, 2.72, B_))):
    layers.append(pixels(star_, {"x": c}, C, 0.41, shot.at, at_(x, y), moves=[move("turn", (6, 8, 12)[i % 3], -22, 22, -22, phase=i * 0.23 % 1), move("scale", (3, 4, 6)[i % 3], 0.8, 1.1, 0.8, phase=i * 0.29 % 1), move("alpha", (3, 4, 6)[i % 3], 1, 0.45, 1, phase=i * 0.29 % 1)]))
for i in range(6):                                               # dust from the chalk
    a, b = at_(-1.9 + 0.8 * i, LO)
    layers.append(pixels(["x"], {"x": "#FFFFFF"}, shot.cell, 0.45, shot.at, (a, b), moves=[move("y", 8, 0, 34, phase=i * 0.618 % 1, ease="line"), move("x", 8, 0, 6, -4, phase=i * 0.618 % 1), move("alpha", 8, (0, 0), (0.1, 0.8), (1, 0), phase=i * 0.618 % 1)]))
fx, fy = shot.spot(0.62, 0.86, 0.55)
layers += halo(shot.at, [(round(fx, 1), round(fy - 8, 1), 105)], "#FFB45A", 0.30)
layers += burning(shot.at, (round(fx, 1), round(fy + 3, 1)), shot.cell, 0.8, 0.2, 0.45)
write(__file__, layers + [shot.under("#2E2028" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=1)

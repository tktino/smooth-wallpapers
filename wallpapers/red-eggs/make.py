"""Writes live.json: the night of Orthodox Easter: red eggs, a kulich and candles; behind them a white cathedral like the one in Vladimir. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L, A, C, W, UP, DOWN = 12, (0.5, 0.66), 5 / 3, 486, 184, 164
SHARE = (0.5, UP / (UP + DOWN))
# ---- the cathedral, in metres: white stone, rounded gables, five golden domes like helmets
WALL, DOME, CROSS, TREE, GRASS = range(5)
DOMES = ((0, 0, 3.5, 25.0, 4.2), (-9.6, 8, 2.15, 22.0, 2.7), (9.6, 8, 2.15, 22.0, 2.7), (-9.6, -8, 2.15, 22.0, 2.7), (9.6, -8, 2.15, 22.0, 2.7))
BAY = 6.2
VIEW = 24


def gable(q):
    k = (np.modf(np.abs(q) / BAY + 0.5)[0] - 0.5) * BAY
    return 16.2 + 2.9 * np.sqrt(np.clip(1 - (k / (BAY * 0.48)) ** 2, 0, 1))


def church(X, y, Z):
    x, z = spin(X, Z, VIEW)
    yield y + 0.2 * np.sin(X * 0.1), GRASS
    d = np.maximum(np.abs(x) - 15.5, np.abs(z) - 15.5)
    yield np.maximum(d, y - np.maximum(gable(x), gable(z))) * 0.6, WALL
    yield np.maximum(d - 0.5, np.abs(y - 0.6) - 0.6), WALL
    a, b = np.abs(x), np.abs(z)
    for p, q in ((a, b), (b, a)):                                # half round pillars between the bays
        k = np.abs(p - np.clip(np.round(p / BAY - 0.5) + 0.5, 0.5, 2.5) * BAY)
        yield np.maximum(np.hypot(k, q - 15.4) - 0.42, y - 15.8), WALL
    for cx, cz, r0, top, big in DOMES:
        r = np.hypot(x - cx, z - cz)
        yield tube(r, y - top / 2 - 7, r0, top / 2 - 7), WALL
        yield tube(r, y - top + 0.25, r0 + 0.35, 0.3), WALL
        h = big / 4.2
        yield turned(r, y - top, [(0, r0 + 0.2), (0.5 * h, big * 0.98), (1.6 * h, big), (3.2 * h, big * 0.80), (4.7 * h, big * 0.42), (5.7 * h, big * 0.13), (6.5 * h, 0.12)]), DOME
        t = top + 6.4 * h
        yield ball(x - cx, y - t, z - cz, 0.42 * h ** 0.5), CROSS
        # the cross with three bars; the lowest one leans, its left end up. It faces the viewer
        u, w = X - (cx * math.cos(math.radians(VIEW)) - cz * math.sin(math.radians(VIEW))), Z - (cz * math.cos(math.radians(VIEW)) + cx * math.sin(math.radians(VIEW)))
        s = 0.55 + 0.45 * h
        for p, q in (((0, 0), (0, 4.6)), ((-1.35, 3.0), (1.35, 3.0)), ((-0.65, 3.85), (0.65, 3.85)), ((-0.8, 1.75), (0.8, 1.2))):
            yield stick(u, y - t, w, (p[0] * s, p[1] * s, 0), (q[0] * s, q[1] * s, 0), 0.19), CROSS
    k = np.round(X / 7.5)
    out_ = np.where(np.abs(k) < 3, 9.0, 0.0)
    h = 4.5 + 4.5 * chance(k, 2)
    yield (ball(X - k * 7.5, y - h, Z - 9 - 6 * chance(k, 1), 4.3, h, 4.3) + 1.3 * (rough(X * 0.7, y * 0.7, Z * 0.7, 3) - 0.5) + out_) * 0.6, TREE
    yield (box(np.abs(X) - 61, y - 1.6, Z - 9, 39, 2.2, 1.5, 0.8) + 1.2 * (rough(X * 0.6, y * 0.6, Z * 0.6, 3) - 0.5)) * 0.6, TREE


def stone(p, n, m):
    X, y, Z = p.T
    x, z = spin(X, Z, VIEW)
    base = np.stack([rgb(c) for c in ("#F1E9DC", "#F0B030", "#FFC94A", "#2B4A34", "#26402E")])[m].copy()
    w = m == WALL
    base = np.where(w[:, None], base * (0.86 + 0.2 * rough(x * 0.6, y * 0.6, z * 0.6))[:, None], base)
    front = np.abs(z) > np.abs(x)
    q = np.where(front, x, z)
    k = (np.modf(np.abs(q) / BAY + 0.5)[0] - 0.5) * BAY
    body = w & (np.maximum(np.abs(x), np.abs(z)) > 15.2) & (y < 19.5)
    # a belt of small blind arches, slender windows above it, the portal in the middle
    f = (np.modf(np.abs(q) / 1.03)[0] - 0.5) * 1.03
    belt = body & (np.abs(y - 8.4) < 1.3)
    dark = belt & (np.abs(f) < 0.33) & (y < 9.0 + np.sqrt(np.clip(0.11 - f * f, 0, 1)))
    edge = body & ((np.abs(y - 9.85) < 0.16) | (np.abs(y - 6.95) < 0.13) | (np.abs(np.hypot(k, np.maximum(y - 16.0, 0)) - 2.35) < 0.14) & (y > 16.0))
    base = np.where((dark | edge)[:, None], base * 0.45, base)
    win = body & (np.abs(k) < 0.52) & (y > 11) & (y < 14.6 + np.sqrt(np.clip(0.27 - k * k, 0, 1)))
    frame = body & (np.abs(k) < 0.95) & (y > 10.6) & (y < 14.9 + np.sqrt(np.clip(0.9 - k * k, 0, 1))) & ~win
    base = np.where(frame[:, None], base * 0.7, base)
    r = np.hypot(q, np.maximum(y - 4.0, 0))
    door = body & front & (r < 1.45)
    ring = body & front & (r < 3.0) & ~door
    base = np.where(ring[:, None], base * (0.55 + 0.45 * (np.sin(r * 12) > 0))[:, None], base)
    glow = np.where(win[:, None], rgb("#FFC25A") * 0.95, np.where(door[:, None], rgb("#FFB24A") * (0.55 + 0.35 * (np.abs(q) > 0.12))[:, None], 0))
    for cx, cz, r0, top, big in DOMES:                           # the drums have a ring of windows
        near = w & (np.hypot(x - cx, z - cz) < r0 + 0.2) & (y > 17.5) & (y < top - 0.8)
        t = np.arctan2(z - cz, x - cx) / 6.28319 * 10
        slit = near & (np.abs(np.modf(np.abs(t))[0] - 0.5) < 0.13) & (y > top - 4.4) & (y < top - 1.3)
        glow = np.where(slit[:, None], rgb("#FFC25A") * 0.8, glow)
    gold = m == DOME
    base = np.where(gold[:, None], base * (0.86 + 0.2 * (np.abs(np.modf(np.abs(y * 0.9))[0] - 0.5) > 0.1))[:, None], base)
    base = np.where((m == TREE)[:, None], base * (0.4 + 1.1 * rough(X * 1.4, y * 1.4, Z * 1.4))[:, None], base)
    return dict(base=base, metal=(gold | (m == CROSS)) * 0.8, emit=glow, size=4.0)


night = fade([(0, "#7A6A9A"), (0.15, "#4A4C8C"), (0.45, "#222A60"), (1, "#121738")])
yard = Scene(church, stone, [((-90, -0.5, -20), (90, 18, 22)), ((-23, 0, -23), (23, 36.5, 23))], night, sun=(-0.5, 0.42, 0.76), warm="#FFDDAA", bright=0.95, cool="#6878C8", dim=0.5, steps=130)
KC, FOOT = 4.7, 6
far, seen, _ = yard.picture(W, UP - FOOT, (0, 5, 130), (0, 0, 0), KC, (0.5, 1), sharp=3)

# ---- the table, in decimetres
CLOTH, EGG, BREAD, ICING, BOWL, WAX, BRASS, STRAW = range(8)
EGGS = [(0.62, 0.92, 0.95, 20), (1.32, 0.94, 1.02, -30), (0.95, 0.95, 0.42, 80), (1.62, 0.92, 0.45, 10), (0.36, 0.90, 0.40, 60), (1.02, 1.32, 0.72, 5), (-0.35, 0.27, 2.15, 25), (-1.12, 0.27, 1.75, -40), (0.42, 0.27, 2.45, -15), (2.05, 0.27, 2.0, 60)]
CANDLES = [(-0.18, -0.85, 2.3), (-2.25, 0.35, 1.7), (2.55, -0.65, 2.0)]


def egg(x, y, z, turn):
    u, v = spin(x, z, turn)
    k = 1 - 0.16 * np.clip(u / 0.37, -1, 1)                       # one end is sharper
    return ball(u, y / k, v / k, 0.37, 0.27, 0.27) * 0.8


def parts(x, y, z):
    fold = 0.02 * np.sin(x * 1.5 + np.sin(z * 1.1) * 1.5)
    yield box(x, y + 0.1 - fold, z - 0.6, 14, 0.09, 2.95, 0.03), CLOTH
    yield np.maximum(np.abs(z - 3.55 - 0.05 * np.sin(x * 5) * np.clip(-y, 0, 1)) - 0.03, np.maximum(y, -5 - y)) * 0.9, CLOTH
    d = None
    for a, b, c, t in EGGS:
        v = egg(x - a, y - b, z - c, t)
        d = v if d is None else np.minimum(d, v)
    yield d, EGG
    # kulich: a tall round loaf under white icing that runs down
    r, a = np.hypot(x + 1.18, z - 0.2), np.arctan2(z - 0.2, x + 1.18)
    yield turned(r, y, [(0, 0.66), (0.06, 0.70), (1.2, 0.73), (1.45, 0.80), (1.7, 0.76), (1.95, 0.5), (2.05, 0.1)]), BREAD
    drip = 1.46 - 0.26 * np.clip(np.sin(a * 7 + np.sin(a * 3)), -0.2, 1) - 0.08 * np.sin(a * 13)
    yield np.maximum(turned(r, y - 0.05, [(1.0, 0.75), (1.2, 0.77), (1.45, 0.84), (1.7, 0.80), (1.95, 0.54), (2.06, 0.1)]), drip - y) * 0.8, ICING
    # a wooden bowl with young wheat
    r, a = np.hypot(x - 1.0, z - 0.65), np.arctan2(z - 0.65, x - 1.0)
    yield np.maximum(turned(r, y, [(0, 0.5), (0.08, 0.55), (0.3, 0.88), (0.6, 1.1), (0.72, 1.14)]), -turned(r, y - 0.08, [(0.1, 0.4), (0.3, 0.76), (0.6, 0.99), (0.9, 1.05)])), BOWL
    for k, (many, R, lean, h) in enumerate(((40, 0.98, 0.30, 0.52), (34, 0.86, 0.12, 0.60))):
        w = 6.28319 / many
        i = np.round((a + k * 0.07) / w)
        b = (a + k * 0.07 - i * w) * r
        t = np.clip((y - 0.5) / h, 0, 1)
        yield np.maximum(np.hypot(r - R - lean * t ** 1.6 * (0.6 + 0.8 * chance(i, k)), b - (chance(i, k, 3) - 0.5) * 0.25 * t) - 0.04 * (1 - t) - 0.006, np.maximum(y - 0.5 - h * (0.7 + 0.5 * chance(i, k, 5)), 0.4 - y)) * 0.6, STRAW
    for cx, cz, h in CANDLES:
        r = np.hypot(x - cx, z - cz)
        yield turned(r, y, [(0, 0.34), (0.05, 0.36), (0.1, 0.2), (0.2, 0.1), (0.32, 0.12), (0.42, 0.2), (0.5, 0.2)]), BRASS
        yield turned(r, y, [(0.45, 0.085), (0.6, 0.085), (h - 0.05, 0.075), (h, 0.045)]), WAX


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F4F0EA", "#C4101E", "#B8702E", "#FFFAF0", "#8A5228", "#E2A23C", "#E2A83A", "#6FB43E")])[m].copy()
    g = rough(x * 3, y * 3, z * 3)
    base = np.where((m == EGG)[:, None], base * (0.75 + 0.45 * g)[:, None], base)
    base = np.where((m == BREAD)[:, None], mix(rgb("#D8964A"), rgb("#8A4418"), g * 0.9 + 0.2 * np.abs(np.modf(y * 2.5)[0] - 0.5)), base)
    base = np.where((m == BOWL)[:, None], base * (0.6 + 0.8 * rough(np.hypot(x - 1, z - 0.65) * 6, y * 12, 0))[:, None], base)
    band = (m == BOWL) & (np.abs(y - 0.5) < 0.09)
    base = np.where((band & (np.sin(np.arctan2(z - 0.65, x - 1.0) * 18) > -0.2))[:, None], rgb("#E8B04A"), base)
    # sugar pearls on the icing, and the letters that stand for "Christ is risen"
    i, j = np.floor(x * 11), np.floor(z * 11)
    dot = (m == ICING) & (n[:, 1] > 0.3) & (np.hypot(x * 11 - i - 0.5, z * 11 - j - 0.5) < 0.42) & (chance(i, j, 2) < 0.4)
    hue = np.stack([rgb(c) for c in ("#D8283A", "#F2B62E", "#4A8AD0", "#5AA84A")])[(chance(i, j, 7) * 3.99).astype(int)]
    base = np.where(dot[:, None], hue, base)
    u, v = x + 1.18, y - 0.72
    ex = (np.abs(v) < 0.27) & (np.minimum(np.abs(u + 0.25 - v * 0.62), np.abs(u + 0.25 + v * 0.62)) < 0.062)
    a, b = u - 0.13, np.abs(np.abs(v) - 0.135)
    ve = (np.abs(v) < 0.27) & ((np.abs(a) < 0.055) | (a > 0) & (np.abs(np.hypot(a * 0.72, np.abs(v) - 0.135) - 0.11) < 0.034))
    base = np.where(((m == BREAD) & (z > 0.4) & (ex | ve))[:, None], rgb("#FFF6E6"), base)
    c = m == CLOTH
    drop = c & (z > 3.45)
    # cross stitch: eight-pointed stars and lozenges, in little squares
    s = 0.066
    k = np.abs(np.floor(((np.modf(np.abs(x) / 1.32 + 0.5)[0] - 0.5) * 1.32) / s + 0.5))
    h = np.abs(np.floor((y + 0.86) / s + 0.5))
    star = ((k + h <= 5) & (np.minimum(k, h) <= 1 + (k + h < 5))) & (k + h != 2) | (np.abs(k - 10) + h <= 2) & (np.abs(k - 10) + h != 1)
    line = np.isin(h, (8,)) | (h == 10) & (np.floor(x / s) % 2 == 0)
    base = np.where((drop & (star | line))[:, None], rgb("#C01C2C"), base)
    base = np.where(c[:, None], base * (0.95 + 0.05 * np.sin(x * 55) * np.sin((z + y) * 55))[:, None], base)
    top = np.zeros(len(p), F)
    for cx, cz, high in CANDLES:
        top = np.maximum(top, np.where(np.hypot(x - cx, z - cz) < 0.2, np.clip((y - high + 0.8) / 0.8, 0, 1), 0))
    base = base + rgb("#FFB45A") * (top ** 2 * 0.9 * (m == WAX))[:, None]
    return dict(base=base, metal=(m == BRASS) * 0.95, gloss=(m == EGG) * 1.0 + (m == ICING) * 0.5 + (m == BOWL) * 0.4, thin=np.isin(m, (WAX, STRAW)) * 0.7)


K = 44
EY = 4.4
table = Scene(parts, surface, [((-14, -5.1, -2.4), (14, 2.6, 3.8))], night, sun=(-0.4, 0.6, 0.7), warm="#FFCF9C", bright=0.55, cool="#6E78C0", dim=0.5, lamps=[((x, h + 0.25, z + 0.25), "#FFA648", 1.9) for x, z, h in CANDLES])
pic, cover, _ = table.picture(W, UP + DOWN, (0, EY, 14), (0, 0.8, 0), K, SHARE)
spot = lambda x, y, z: (x * 14 / (14 - z) * K * C, -((y - EY) * 14 / (14 - z) + EY - 0.8) * K * C)
edge = int(np.where((cover[:, :4] > 0.5).all(1))[0].min())        # where the table begins
low = UP - FOOT
shift = edge - low + 2
back, there = np.zeros_like(pic), np.zeros_like(cover)
a, b = max(0, shift), min(len(pic), low + shift)
back[a:b], there[a:b] = far[a - shift:b - shift], seen[a - shift:b - shift]
k = cover[..., None]
both = np.where(there[..., None] > 0.5, pic * k + back * (1 - k), pic)
mask = (cover > 0.5) | (there > 0.5)
sheet = Sheet([(both, mask)], keep=("#FFE9A8", "#D8202E", "#FFD25A", "#6FB43E"))
layers = sheet.cut(sheet.rows(both, mask), C, 0.3, A, (0, 0), SHARE)
flames, shine = [], []
for i, (x, z, h) in enumerate(CANDLES):
    u, v = spot(x, h + 0.02, z)
    shine.append((u, v - 14, 110))
    flames += burning(A, (u, v + 4), C, 0.85, i * 0.29)
layers = [*stars(80, 7, 0.4), *layers, *halo(A, shine), *flames, path(rect(-2000, DOWN * C - 2, 4000, 900), "#7A6E86", 0.3, A)]
write(__file__, layers, ["#0D1230", "#1B2252", "#3A3E7C", "#6A5E92"], [0, 0.26, 0.42, 0.56], L, still=1)

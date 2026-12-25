"""Writes live.json: The second of February by the sea: baskets of white and blue flowers on the sand, small boats that carry offerings out, candles in the sand. The goddess is not shown. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.70), (0, 3.6, 14), 0, 40, 200, 142, wide=460)
SAND, WICKER, PETAL, LEAF, WAX, SHELL, MIRROR, GOLD, RIBBON, BOTTLE = range(10)
r = np.random.RandomState(8)
BASKETS = [(-1.35, 4.6, 0.95, 0.42), (1.65, 3.7, 0.80, 0.36), (1.05, 5.9, 0.62, 0.30)]
FLOWERS = []
for u, w, s, h in BASKETS:
    n = int(34 * s)
    for i in range(n):
        q = (i + 0.5) / n
        FLOWERS.append((u + s * 0.88 * math.sqrt(q) * math.cos(i * 2.4), h + 0.34 * s * (1 - q) + 0.05 * r.rand(), w + s * 0.88 * math.sqrt(q) * math.sin(i * 2.4), 0.17 + 0.05 * r.rand(), i))
STREWN = [(-3.0 + 6.2 * ((i * 0.618) % 1), 0.0, 3.2 + 4.2 * ((i * i * 0.382 + 0.1) % 1), 0.11, 40 + i) for i in range(16)]
FLOWERS += [f for f in STREWN if all(math.hypot(f[0] - b[0], f[2] - b[1]) > b[2] + 0.15 for b in BASKETS)]
FL = np.array(FLOWERS, F)
CANDLES = [(-0.10, 3.45, 0.42), (0.18, 3.75, 0.30), (-0.42, 3.80, 0.36), (2.75, 4.7, 0.38), (-2.75, 3.6, 0.40)]


def low_(x, z):
    return 0.13 * (z - 3.0) * (z < 3.0) + 0.05 * (rough(x * 1.2, z * 1.2) - 0.5)


def flower(X, Y, Z, s, i):
    """An open flower with two rings of petals."""
    R_ = np.hypot(X, Z)
    a = np.arctan2(Z, X) + i
    d = np.maximum(np.abs(Y - 0.55 * R_ * R_ / s) - 0.10 * s, R_ - s * (0.78 + 0.26 * np.abs(np.cos(a * 3))))
    e = np.maximum(np.abs(Y - 0.16 * s - 1.1 * R_ * R_ / s) - 0.09 * s, R_ - 0.66 * s * (0.74 + 0.28 * np.abs(np.cos(a * 3 + 1.5))))
    return np.minimum(np.minimum(d, e), ball(X, Y - 0.22 * s, Z, 0.17 * s)) * 0.6


def nearest(x, y, z):
    d = (x[:, None] - FL[:, 0]) ** 2 + ((y[:, None] - FL[:, 1]) * 0.8) ** 2 + (z[:, None] - FL[:, 2]) ** 2
    return d.argmin(1)


def parts(x, y, z):
    yield (y - low_(x, z)) * 0.9, SAND
    b = v = None
    for u, w, s, h in BASKETS:
        rr = np.hypot(x - u, z - w)
        a = np.arctan2(z - w, x - u)
        g = 0.018 * np.sin(a * 20 * s + 3.14159 * np.floor(y * 13)) + 0.012 * np.sin(y * 82)
        d = np.maximum(np.abs(rr - s * (0.78 + 0.26 * np.clip(y / h, 0, 1)) - g) - 0.035, np.abs(y - h * 0.5) - h * 0.5)
        d = np.minimum(d, np.hypot(rr - s * 1.05, y - h) - 0.055)
        c = np.maximum(rr - s * 0.98, np.abs(y - h * 0.9 - 0.26 * s * np.clip(1 - rr / s, 0, 1)) - 0.05)
        q = np.maximum(np.abs(rr - s * 0.93) - 0.035, np.abs(y - h * 0.50) - 0.055)
        for k in (-1, 1):
            A, B = spin(x - u - k * 0.15, y - h * 0.5, k * 25)
            q = np.minimum(q, np.maximum(np.abs(np.hypot(A / 0.15, B / 0.08) - 1) * 0.08 - 0.022, np.abs(z - w - s * 0.98) - 0.03))
        b, v, t = (d, c, q) if b is None else (np.minimum(b, d), np.minimum(v, c), np.minimum(t, q))
    yield b * 0.7, WICKER
    yield v, LEAF
    yield t * 0.8, RIBBON
    f = np.full(x.shape, 9.0, F)
    near = (z > 2.6) & (y < 1.3)
    f = np.where(near, f, np.maximum(2.75 - z, y - 1.15))
    if near.any():
        i = nearest(x[near], y[near], z[near])
        q = FL[i]
        f[near] = flower(x[near] - q[:, 0], y[near] - q[:, 1] - 0.02, z[near] - q[:, 2], q[:, 3], q[:, 4])
    yield f, PETAL
    yield np.min([tube(np.hypot(x - u, z - w), y - h / 2, 0.075, h / 2, 0.02) for u, w, h in CANDLES], 0), WAX
    # shells, a mirror and a perfume bottle
    s = None
    for u, w, t_, k in ((0.35, 6.75, 20, 0.24), (-2.65, 6.3, -30, 0.22), (2.55, 6.3, 60, 0.20)):
        A, B = spin(x - u, z - w, t_)
        a = np.arctan2(A, B + k)
        R_ = np.hypot(A, B + k)
        d = np.maximum(np.abs(y - 0.05 - 0.32 * k * np.clip(1 - ((R_ - k) / k) ** 2, 0, 1)) - 0.02 - 0.010 * np.cos(a * 22), np.maximum(R_ - 1.9 * k, np.abs(a) * k - 0.95 * k))
        s = d if s is None else np.minimum(s, d)
    yield s * 0.6, SHELL
    A, B = spin(x + 0.15, z - 5.45, 32)
    o = np.hypot(A / 0.26, B / 0.32)
    yield np.maximum((o - 0.95) * 0.26, np.abs(y - 0.06) - 0.02), MIRROR
    yield np.minimum(np.maximum((np.abs(o - 1.0) - 0.12) * 0.26, np.abs(y - 0.06) - 0.035), stick(A, y, B, (0, 0.05, 0.34), (0, 0.05, 0.78), 0.05, 0.04)), GOLD


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#EED9A8", "#D09A54", "#FFFFFF", "#4E9A4A", "#F4F8FF", "#F8D8C8", "#C8E4F4", "#E8B840", "#3A80D8", "#A8D4F0")])[m].copy()
    s = m == SAND
    c = base * (0.82 + 0.28 * rough(x * 4, z * 4, 0.0, 4))[:, None] * (0.95 + 0.08 * chance(np.floor(x * 24), np.floor(z * 15)))[:, None]
    wet = np.clip((2.9 + 0.25 * np.sin(x * 1.1) + 0.15 * np.sin(x * 2.7) - z) * 1.6, 0, 1)
    c = mix(c, c * V(0.60, 0.56, 0.52), wet)
    base = np.where(s[:, None], c, base)
    w = m == WICKER
    base = np.where(w[:, None], base * (0.66 + 0.5 * ((np.floor(y * 13) + np.floor(np.arctan2(z - 4.5, x) * 16)) % 2))[:, None], base)
    f = m == PETAL
    if f.any():
        i = nearest(x[f], y[f], z[f])
        q = FL[i]
        k = chance(q[:, 4], np.round(q[:, 0] * 3))
        col = np.stack([rgb(c) for c in ("#FFFFFF", "#8AB8F4", "#4A7EDC", "#FFF2C8")])[np.digitize(k, (0.52, 0.74, 0.92))]
        R_ = np.hypot(x[f] - q[:, 0], z[f] - q[:, 2]) / q[:, 3]
        col = np.where((R_ < 0.24)[:, None], rgb("#F8C840"), col * (0.72 + 0.34 * np.clip(R_, 0, 1))[:, None])
        base[f] = col
    return dict(base=base, gloss=np.where(s, 0.45 * wet, np.where((m == MIRROR) | (m == GOLD) | (m == SHELL), 0.6, 0.05)))


scene = Scene(parts, surface, [((-8.5, -0.9, 0.0), (8.5, 1.35, 11.5))], fade([(0, "#E8F4F8"), (0.35, "#80C4F0"), (1, "#2470CC")]), sun=(-0.42, 0.62, 0.55), warm="#FFF2D8", bright=1.25, cool="#A8C8F4", dim=0.82, water=-0.22, deep="#1A8AB8", ripple=1.8, lamps=[((-0.1, 0.8, 3.7), "#FFB060", 1.3), ((2.6, 0.8, 4.8), "#FFB060", 1.2), ((-2.6, 0.8, 3.8), "#FFB060", 1.2)] if kit.MOOD == "night" else [])


def back(o, d):                                                  # a green headland, far out
    x, y, ok = far_away(d)
    t = -1.2 + 5.2 * np.clip((x - 6) / 26, 0, 1) ** 0.6 * (0.7 + 0.7 * rough(x / 7, 2.0, 0.0, 4))
    c = mix(rgb("#6A9C94"), rgb("#A8C8A4"), rough(x * 0.7, y * 1.3, 0.0, 4))
    return layer([(far(c), ok & (y < t) & (y > -1.6) & (x > 6))])


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
pic = tint(pic, wet, "#1470B0", "#6ED0E4", 0.66)
sheet = Sheet([(pic, mask)], 88)
C = shot.cell
layers = [] if kit.MOOD != "night" else [*stars(30, 12, 0.4)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.25)
# ---- small wooden boats, blue and white, heaped with flowers: they go out and rock on the waves
HULL, RIM, HEAP, GREEN, FLAG_, MAST = range(6)
BF = []
for i in range(24):
    q, a = math.sqrt((i + 0.5) / 24), i * 2.4
    BF.append((1.0 * q * math.cos(a), 0.22 + 0.27 * (1 - q * q) + 0.04 * r.rand(), 0.34 * q * math.sin(a), 0.13, i))
BA = np.array(BF, F)


def boat(col, stripe):
    def q(x, y, z):
        t = np.clip(np.abs(x) / 1.42, 0, 1)
        w = 0.46 * (1 - t ** 2.6)
        keel, rail = -0.30 + 0.42 * t ** 2.6, 0.20 + 0.34 * t ** 2.4
        s = np.clip((y - keel) / (rail - keel), 0, 1)
        d = np.maximum(np.abs(z) - np.maximum(w, 0.01) * s ** 0.6, np.maximum(y - rail, np.maximum(keel - y, np.abs(x) - 1.40)))
        d = np.maximum(d, -np.maximum(np.abs(z) - np.maximum(w - 0.06, 0), 0.02 - y))
        yield d * 0.6, HULL
        yield np.maximum(np.maximum(np.abs(np.abs(z) - np.maximum(w, 0.01)) - 0.045, np.abs(y - rail) - 0.03), np.abs(x) - 1.40) * 0.6, RIM
        yield ball(x, y - 0.12, z, 1.02, 0.27, 0.36), GREEN
        i = ((x[:, None] - BA[:, 0]) ** 2 + (y[:, None] - BA[:, 1]) ** 2 + (z[:, None] - BA[:, 2]) ** 2).argmin(1)
        f = BA[i]
        yield (ball(x - f[:, 0], y - f[:, 1], z - f[:, 2], 0.165, 0.12, 0.165) + 0.036 * np.cos(np.arctan2(y - f[:, 1], x - f[:, 0]) * 5 + f[:, 4])) * 0.8, HEAP
        yield stick(x, y, z, (1.16, 0.2, 0), (1.16, 1.35, 0), 0.028), MAST
        yield np.maximum(np.abs(z - 0.03 * np.sin(x * 14)) - 0.018, np.maximum(np.abs(x - 0.90) - 0.24, np.abs(y - 1.16) - 0.16)), FLAG_
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (col, stripe, "#FFFFFF", "#4E9A4A", "#FFFFFF", "#9A6A40")])[m].copy()
        h = m == HULL
        k = np.clip((y + 0.30 - 0.42 * np.clip(np.abs(x) / 1.42, 0, 1) ** 2.6) / 0.5, 0, 1)
        base = np.where((h & (k > 0.62) & (k < 0.82))[:, None], rgb(stripe), base)
        base = np.where((h & (np.abs(np.modf(np.abs(k * 5))[0] - 0.5) > 0.44))[:, None], base * 0.78, base)
        i = ((x[:, None] - BA[:, 0]) ** 2 + (y[:, None] - BA[:, 1]) ** 2 + (z[:, None] - BA[:, 2]) ** 2).argmin(1)
        b = chance(BA[i, 4], 3.0)
        base = np.where((m == HEAP)[:, None], np.stack([rgb(c) for c in ("#FFFFFF", "#8AB8F4", "#FFE48A")])[np.digitize(b, (0.55, 0.86))], base)
        base = np.where(((m == FLAG_) & (np.hypot(x - 0.90, y - 1.16) < 0.09))[:, None], rgb("#3A80D8"), base)
        return dict(base=base, gloss=np.where(h, 0.3, 0.05))
    return Scene(q, f, [((-1.5, -0.35, -0.6), (1.5, 1.45, 0.6))], fade([(0, "#E8F4F8"), (1, "#2470CC")]), sun=(-0.42, 0.62, 0.55), warm="#FFF2D8", bright=1.2, cool="#A8C8F4", dim=0.82)


KIND = [("#2E7CD0", "#FFFFFF"), ("#F8FAFF", "#2E8AD8"), ("#3AB0C0", "#FFFFFF")]
PL = [(-1.35, -1.2, 0, 8), (1.75, -3.6, 1, 6), (-2.9, -7.5, 2, 8), (0.55, -11.0, 0, 6), (4.0, -9.0, 1, 8)]
ART = []
for u, w, k, _ in PL:
    s = 14 / (14 - w)
    v = Shot(shot.at, (0, 1.9, 14), 0, 40 * s, round(62 * s) + 2, round(17 * s) + 2, wide=round(128 * s) + 2)
    a, b, _ = v.take(boat(*KIND[k]))
    ART.append((v, a, b > 0.5))
bs = Sheet([(a, b) for _, a, b in ART], 60)
kit.OWN.update(bs.ink.values())
for i in sorted(range(len(PL)), key=lambda i: PL[i][1]):
    u, w, k, t = PL[i]
    v, a, b = ART[i]
    X, Y = shot.spot(u, -0.20, w)
    s = 14 / (14 - w)
    ph = i * 0.38 % 1
    layers.append(lone(bs.rows(a, b), bs.ink, C, 0.27, shot.at, (round(X, 1), round(Y, 1)), v.hold, moves=[move("y", 4, 0, -5 * s, 0, phase=ph), move("turn", t, -3, 3, -3, phase=ph), move("x", 24, -10 * s, 10 * s, -10 * s, phase=ph)]))
    layers.append(pixels(["..xxxxxxxxxxxx.xxxx....", "xxxx.xxxxx..xxxxxxxxxxxx"], {"x": "#FFFFFF"}, C * s * 1.7, 0.271, shot.at, (round(X, 1), round(Y + 3 * s, 1)), alpha=0.85, moves=[move("x", 24, -10 * s, 10 * s, -10 * s, phase=ph), move("scale", 4, 1, 1.08, 1, phase=ph)]))
# the waves on the beach: foam that comes and goes
def foam(seed, wide=230, high=11):
    rows = []
    for j in range(high):
        q = []
        for i in range(wide):
            a = 6.28319 * i / wide
            e = 4.0 + 1.8 * math.sin(a * 3 + seed) + 1.3 * math.sin(a * 7 + seed * 2)
            v = float(chance(i, j, seed))
            q.append("w" if j > e + 3.2 and j < e + 5.4 else "v" if j > e and j <= e + 3.2 and v < 0.30 + 0.13 * (j - e) else ".")
        rows.append("".join(q))
    return rows
for i, (z, t, a) in enumerate(((2.35, 8, 17), (1.55, 6, 11), (0.6, 8, 8))):
    X, Y = shot.spot(0, -0.12, z)
    F_ = foam(1.3 + i * 2)
    W_ = 230 * C
    for k in (-1, 0, 1):
        layers.append(pixels(F_, {"w": "#FFFFFF", "v": "#C8F0F8"}, C, 0.28, shot.at, (round(k * (W_ - 0.0), 1), round(Y, 1)), moves=[move("y", t, -a * 0.5, a, -a * 0.5, phase=i * 0.33), move("alpha", t, 0.75, 1, 0.75, phase=i * 0.33)]))
# what stands on the sand is drawn once more, in front of the foam
yy = np.arange(mask.shape[0])
Y0, Y1 = (shot.up + shot.spot(0, 0, q)[1] / C for q in (0.0, 3.1))
things = Scene(lambda x, y, z: (q for i, q in enumerate(parts(x, y, z)) if i), surface, scene.boxes, fade([(0, "#E8F4F8"), (1, "#2470CC")]))
_, stand, _ = shot.take(things)
band_ = ((yy > Y0 - 8) & (yy < Y1 + 10))[:, None]
layers += shot.cut(sheet, sheet.rows(pic, (stand > 0.5) & band_), 0.285)
for i in range(14):
    a, b = shot.spot(-6 + 12 * ((i * 0.618) % 1), -0.2, -2 - 16 * ((i * i * 0.382 + 0.1) % 1))
    layers.append(pixels(["xxx"], {"x": "#FFFFFF"}, C, 0.26, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", (3, 4)[i % 2], 0, 0.95, 0, phase=i * 0.38 % 1)]))
for i, (u, w, h) in enumerate(CANDLES):
    a, b = shot.spot(u, h + 0.02, w)
    if kit.MOOD == "night" and i in (0, 3, 5):
        layers += halo(shot.at, [(round(a, 1), round(b - 6, 1), 66)], "#FFB860", 0.32, every=3, levels=2)
    layers += burning(shot.at, (round(a, 1), round(b, 1)), C, 0.42, phase=i * 0.38 % 1)
GULL = [["w.....w", ".wwkww.", "...w..."], [".......", "wwwkwww", "...w..."], ["...k...", ".wwwww.", "w.....w"], [".......", "wwwkwww", "...w..."]]
for i, (y, p) in enumerate(((-196, 0.0), (-206, 0.06))):
    layers += frames(GULL, {"w": "#FFFFFF", "k": "#8A94A8"}, C, 1.0, 0.2, shot.at, (0, y), moves=[move("x", 24, 215, -215, phase=0.55 + p, ease="line"), move("y", 8, 8, -8, 8, phase=i * 0.4)])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#2470CC", "#569EE4", "#9CD0F2", "#E8F4F8"], [0, 0.32, 0.50, 0.62], L, still=2.4)
